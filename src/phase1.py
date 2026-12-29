"""Phase 1: full-archive descriptive comparison; never writes borrower-level data."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv

SOURCES = {
    "accepted": "accepted_2007_to_2018Q4.csv.gz",
    "rejected": "rejected_2007_to_2018Q4.csv.gz",
}
COLS = {
    "accepted": {"date": "issue_d", "dti": "dti", "employment": "emp_length", "state": "addr_state", "zip": "zip_code", "score": "fico_range_low"},
    "rejected": {"date": "Application Date", "dti": "Debt-To-Income Ratio", "employment": "Employment Length", "state": "State", "zip": "Zip Code", "score": "Risk_Score"},
}
MARKERS = ["", "na", "n/a", "null", "nan", "none", "#n/a"]
DTI_BOUNDS = np.array([10, 20, 30, 40, 50, 100], dtype=float)
BINS = {
    "dti": ["[0,10)", "[10,20)", "[20,30)", "[30,40)", "[40,50)", "[50,100)", "100+"],
    "employment": ["<1 year", "1-4 years", "5-9 years", "10+ years"],
    "region": ["Northeast", "Midwest", "South", "West", "Other US territory"],
    "zip_first_digit": list("0123456789"),
}
REGIONS = {
    "Northeast": "CT ME MA NH RI VT NJ NY PA",
    "Midwest": "IN IL MI OH WI IA KS MN MO NE ND SD",
    "South": "DE DC FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX",
    "West": "AZ CO ID MT NV NM UT WY AK CA HI OR WA",
    "Other US territory": "AS GU MP PR VI",
}
STATE_TO_REGION = {s: c for c, states in REGIONS.items() for s in states.split()}
EMPLOYMENT_MAP = {"< 1 year": "<1 year", "<1 year": "<1 year", "0": "<1 year", "10+ years": "10+ years", "10": "10+ years"}
for i in range(1, 10):
    for s in (str(i), f"{i} year", f"{i} years"):
        EMPLOYMENT_MAP[s] = "1-4 years" if i <= 4 else "5-9 years"
NUMBER = r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$"
SCORE_SWITCH = "2013-11-05"
YEARS = list(range(2007, 2019))
MISSING, INVALID = "missing", "invalid"

def checksum(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def clean(a):
    a = pc.utf8_trim_whitespace(a)
    return pc.if_else(pc.is_in(pc.utf8_lower(a), value_set=pa.array(MARKERS)), pa.scalar(None, pa.string()), a)

def missing_count(a):
    return clean(a).null_count

def number(a, percent=False):
    """Bare numeric or explicit trailing percent; both are percentage points for DTI."""
    t = clean(a)
    if percent:
        t = pc.replace_substring_regex(t, pattern=r"\s*%$", replacement="")
    ok = pc.fill_null(pc.match_substring_regex(t, NUMBER), False)
    p = pc.cast(pc.if_else(ok, t, pa.scalar(None, pa.string())), pa.float64())
    return pc.if_else(pc.fill_null(pc.is_finite(p), False), p, pa.scalar(None, pa.float64()))

def map_category(a, mapping):
    t = clean(a)
    keys = pa.array(list(mapping.keys()))
    vals = pa.array(list(mapping.values()))
    ix = pc.index_in(t, value_set=keys)
    b = pc.take(vals, ix)
    return pc.if_else(pc.is_null(t), MISSING, pc.fill_null(b, INVALID))

def dti_bins(a):
    t = clean(a)
    p = number(t, percent=True)
    valid = pc.fill_null(pc.and_(pc.is_finite(p), pc.greater_equal(p, 0)), False)
    # Fixed coarse bins deliberately retain the upper tail.
    arr = p.to_numpy(zero_copy_only=False)
    idx = np.searchsorted(DTI_BOUNDS, arr, side="right")
    out = pc.take(pa.array(BINS["dti"]), pa.array(idx))
    return pc.if_else(pc.is_null(t), MISSING, pc.if_else(valid, out, INVALID))

def zip_bins(a):
    t = pc.utf8_lower(clean(a))
    ok = pc.fill_null(pc.match_substring_regex(t, r"^\d{3}(?:xx)?$"), False)
    first = pc.utf8_slice_codeunits(t, 0, 1)
    return pc.if_else(pc.is_null(t), MISSING, pc.if_else(ok, first, INVALID))

def year_date(a, source):
    t = clean(a)
    fmt = "%b-%Y" if source == "accepted" else "%Y-%m-%d"
    d = pc.cast(pc.strptime(t, format=fmt, unit="s", error_is_null=True), pa.date32())
    y = pc.year(d)
    ok = pc.fill_null(pc.and_(pc.greater_equal(y, 2007), pc.less_equal(y, 2018)), False)
    return d, pc.if_else(ok, y, pa.scalar(None, pa.int64()))

def accepted_rows(batch):
    ids = clean(batch.column(batch.schema.get_field_index("id")))
    ok = pc.fill_null(pc.match_substring_regex(ids, r"^\d+$"), False)
    excluded = batch.filter(pc.invert(ok))
    if excluded.num_rows:
        ei = clean(excluded.column(excluded.schema.get_field_index("id")))
        known = pc.fill_null(pc.match_substring_regex(ei, r"^(?:Total amount funded in policy code [12]:|Loans that do not meet the credit policy$)"), False)
        rest_empty = all(missing_count(excluded.column(i)) == excluded.num_rows for i, n in enumerate(excluded.schema.names) if n != "id")
        if not pc.all(known).as_py() or not rest_empty:
            raise ValueError("Unrecognized non-loan record encountered. Stop and review source format.")
    return batch.filter(ok), excluded.num_rows

def grouped(year, values=None):
    y = pc.fill_null(year, -1)
    if values is None:
        table = pa.table({"year": y, "one": pa.array(np.ones(len(y), dtype=np.int8))})
        return [(int(r["year"]), int(r["one_sum"])) for r in table.group_by("year").aggregate([("one", "sum")]).to_pylist()]
    table = pa.table({"year": y, "category": values})
    return [(int(r["year"]), r["category"], int(r["category_count"])) for r in table.group_by(["year", "category"]).aggregate([("category", "count")]).to_pylist()]

def score_regime(d, score):
    """Separate dictionary-described eras; never map to FICO or Vantage values."""
    from datetime import date
    switch = pa.scalar(date.fromisoformat(SCORE_SWITCH), type=pa.date32())
    era = pc.if_else(pc.less(d, switch), "before_2013_11_05", pc.if_else(pc.greater(d, switch), "after_2013_11_05", "on_2013_11_05"))
    raw = clean(score)
    parsed = number(raw)
    # No score range assumption; flag presence and numeric parsability only.
    status = pc.if_else(pc.is_null(raw), "missing", pc.if_else(pc.is_null(parsed), "non_numeric", "numeric"))
    return pc.fill_null(era, "unknown_date"), status

def scan(path: Path, source: str, block_size=16*1024*1024):
    if path.name != SOURCES[source] or not path.is_file():
        raise FileNotFoundError(f"Expected original file {SOURCES[source]}")
    before_stat = path.stat()
    digest = checksum(path)
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
        columns = next(csv.reader(f))
    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate column names")
    needed = set(COLS[source].values()) | ({"id", "application_type", "fico_range_high", "policy_code", "loan_amnt", "title"} if source == "accepted" else {"Amount Requested", "Loan Title", "Policy Code"})
    if not needed <= set(columns):
        raise ValueError("Required source columns missing")
    reader = pacsv.open_csv(str(path), read_options=pacsv.ReadOptions(block_size=block_size),
        parse_options=pacsv.ParseOptions(newlines_in_values=True, ignore_empty_lines=True),
        convert_options=pacsv.ConvertOptions(column_types={c: pa.string() for c in columns},
            strings_can_be_null=True, null_values=[""]))
    n = raw = foot = 0
    missing = Counter({c: 0 for c in columns})
    counts, datecounts, scorecounts, score_by_year, policycounts, fmtcounts = (Counter() for _ in range(6))
    low = high = None
    for i, batch in enumerate(reader, 1):
        raw += batch.num_rows
        if source == "accepted":
            batch, ex = accepted_rows(batch)
            foot += ex
        if not batch.num_rows:
            continue
        n += batch.num_rows
        for c, a in zip(columns, batch.columns):
            missing[c] += missing_count(a)
        get = lambda s: batch.column(batch.schema.get_field_index(s))
        c = COLS[source]
        date, year = year_date(get(c["date"]), source)
        minmax = pc.min_max(date).as_py()
        if minmax["min"] is not None:
            low = min(low, minmax["min"]) if low else minmax["min"]
            high = max(high, minmax["max"]) if high else minmax["max"]
        for y, num in grouped(year):
            datecounts[y] += num
        variables = {
            "dti": dti_bins(get(c["dti"])),
            "employment": map_category(pc.utf8_lower(get(c["employment"])), EMPLOYMENT_MAP),
            "region": map_category(pc.utf8_upper(get(c["state"])), STATE_TO_REGION),
            "zip_first_digit": zip_bins(get(c["zip"])),
        }
        for name, val in variables.items():
            for y, category, num in grouped(year, val):
                counts[y, name, category] += num
        # Record literal DTI format, not individual values.
        dti = clean(get(c["dti"]))
        fmt = pc.if_else(pc.is_null(dti), "missing", pc.if_else(pc.fill_null(pc.ends_with(dti, "%"), False), "percent_suffix", "other_nonblank"))
        for y, label, num in grouped(year, fmt):
            fmtcounts[y, label] += num
        policy = clean(get("policy_code" if source == "accepted" else "Policy Code"))
        policy = pc.if_else(pc.is_null(policy), "missing", pc.if_else(pc.is_in(policy, value_set=pa.array(["1","1.0"])), "code_1", pc.if_else(pc.is_in(policy, value_set=pa.array(["2","2.0"])), "code_2", "other_code")))
        for y, label, num in grouped(year, policy):
            policycounts[y, label] += num
        if source == "rejected":
            era, status = score_regime(date, get(c["score"]))
            tab = pa.table({"era": era, "status": status})
            for row in tab.group_by(["era","status"]).aggregate([("status","count")]).to_pylist():
                scorecounts[row["era"],row["status"]] += row["status_count"]
            for y, label, num in grouped(year, status):
                score_by_year[y,label] += num
        if i % 30 == 0:
            print(f"{source}: {n:,} archive records audited", flush=True)
    if not n or raw != n + foot or sum(datecounts.values()) != n:
        raise ValueError("Row reconciliation failed")
    after_stat = path.stat()
    if (after_stat.st_size, after_stat.st_mtime_ns) != (before_stat.st_size, before_stat.st_mtime_ns):
        raise ValueError("Source changed during audit")
    for field in BINS:
        assert sum(v for (y,f,b),v in counts.items() if f == field) == n
    if source == "rejected" and sum(scorecounts.values()) != n:
        raise ValueError("Score era reconciliation failed")
    audit = {"filename": path.name, "sha256": digest, "compressed_bytes": before_stat.st_size,
        "source_records_excluding_header_and_blank_lines": raw, "record_count": n,
        "recognized_nonloan_summary_records": foot, "column_count": len(columns), "columns": columns,
        "date_field": COLS[source]["date"], "date_precision": "month (funding)" if source == "accepted" else "day (application)",
        "min_parsed_date": low.isoformat() if low else None, "max_parsed_date": high.isoformat() if high else None,
        "missing_or_invalid_or_out_of_window_dates": datecounts[-1],
        "missing_definition": "blank/whitespace or case-insensitive NA, N/A, NULL, NaN, NONE, #N/A; no claim these are all source-specific sentinels"}
    print(f"{source}: {n:,} records reconciled", flush=True)
    return audit, missing, counts, datecounts, fmtcounts, policycounts, scorecounts, score_by_year

def overlap(p, q):
    """Sum of minima of distributions on the same bins, not individual support."""
    p, q = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
    if (p < 0).any() or (q < 0).any(): raise ValueError("Negative counts")
    if p.sum() == 0 or q.sum() == 0: return float("nan")
    return float(np.minimum(p/p.sum(), q/q.sum()).sum())

def write_csv(out, name, rows):
    pd.DataFrame(rows).to_csv(out / name, index=False, float_format="%.10g")

def analyze(accepted, rejected, out):
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError("Use an empty output directory for a new run")
    out.mkdir(parents=True, exist_ok=True)
    results = {s: scan(p,s) for s,p in [("accepted",Path(accepted)),("rejected",Path(rejected))]}
    audit = {s: v[0] for s,v in results.items()}
    audit["literal_shared_columns"] = sorted(set(audit["accepted"]["columns"]) & set(audit["rejected"]["columns"]))
    (out/"archive_audit.json").write_text(json.dumps(audit, indent=2)+"\n")
    miss_rows=[]; year_rows=[]; bin_rows=[]; cmp_rows=[]; quality_rows=[]; score_rows=[]; scoreyear=[]
    for s,(a,missing,c,years,fmt,policy,score,sy) in results.items():
        for name in a["columns"]:
            miss_rows.append({"source":s,"column":name,"n_records":a["record_count"],"n_missing":missing[name],"missing_share":missing[name]/a["record_count"]})
        for yr in YEARS+[-1]:
            year_rows.append({"source":s,"year":yr,"records":years[yr]})
            for metric, v in [("dti_format",fmt),("policy_code",policy)]:
                for (_,label) in sorted({(0,k[1]) for k in v}):
                    quality_rows.append({"source":s,"year":yr,"diagnostic":metric,"category":label,"records":v[yr,label]})
        for era in ("before_2013_11_05","on_2013_11_05","after_2013_11_05","unknown_date"):
            if s=="rejected":
                for label in ("missing","numeric","non_numeric"):
                    score_rows.append({"era":era,"recorded_score_status":label,"records":score[era,label]})
        if s=="rejected":
            for yr in YEARS+[-1]:
                for label in ("missing","numeric","non_numeric"):
                    scoreyear.append({"year":yr,"recorded_score_status":label,"records":sy[yr,label]})
        for yr in YEARS+[-1]+["ALL_DATED"]:
            for f,bins in BINS.items():
                get = lambda b: sum(c[y,f,b] for y in YEARS) if yr=="ALL_DATED" else c[yr,f,b]
                valid = sum(get(b) for b in bins)
                total = valid+get(MISSING)+get(INVALID)
                for b in bins+[MISSING,INVALID]:
                    cnt=get(b)
                    bin_rows.append({"source":s,"year":yr,"field":f,"band":b,"records":cnt,"all_records":total,"valid_records":valid,
                        "share_valid":cnt/valid if valid and b in bins else None,"share_all":cnt/total if total else None})
    for yr in YEARS+["ALL_DATED"]:
        for f,bins in BINS.items():
            group={}
            for s in SOURCES:
                c=results[s][2]
                get=lambda b: sum(c[y,f,b] for y in YEARS) if yr=="ALL_DATED" else c[yr,f,b]
                counts=np.array([get(b) for b in bins],dtype=np.int64)
                group[s]=(counts, int(counts.sum()),get(MISSING),get(INVALID))
            a,an,am,ai=group["accepted"]; r,rn,rm,ri=group["rejected"]
            focus = {"dti":[3,4,5,6],"employment":[0]}.get(f)
            ap=float(a[focus].sum()/an) if an and focus else None
            rp=float(r[focus].sum()/rn) if rn and focus else None
            cmp_rows.append({"year":yr,"field":f,"accepted_valid":an,"rejected_valid":rn,"accepted_missing":am,"rejected_missing":rm,
                "accepted_invalid":ai,"rejected_invalid":ri,"binned_overlap":overlap(a,r),
                "focus_definition": "DTI >= 30 percentage points" if f=="dti" else "<1 year employment" if f=="employment" else "",
                "accepted_focus_share":ap,"rejected_focus_share":rp,"rejected_minus_accepted_pp":100*(rp-ap) if ap is not None and rp is not None else None})
    for name,rows in [("missingness.csv",miss_rows),("year_counts.csv",year_rows),("band_distributions.csv",bin_rows),
        ("comparison_by_year.csv",cmp_rows),("format_and_policy_audit.csv",quality_rows),("rejected_score_eras.csv",score_rows),("rejected_score_availability_by_year.csv",scoreyear)]:
        write_csv(out,name,rows)
    print(f"Saved aggregate tables to {out.name}; no row-level output",flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accepted",required=True,type=Path)
    parser.add_argument("--rejected",required=True,type=Path)
    parser.add_argument("--out",type=Path,default=Path("reports/tables"))
    args=parser.parse_args()
    analyze(args.accepted,args.rejected,args.out)

if __name__=="__main__":
    main()

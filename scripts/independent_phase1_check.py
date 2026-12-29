"""Independently audit published Phase 1 aggregates with pandas, not phase1 code.

Only aggregate claim comparisons are written. Raw records stay in memory.
Run with LENDINGCLUB_DATA_DIR set to the authorized archive directory.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YEARS = list(range(2007, 2019))
MISSING = {"", "na", "n/a", "null", "nan", "none", "#n/a"}
BANDS = {
    "dti": ["[0,10)", "[10,20)", "[20,30)", "[30,40)", "[40,50)", "[50,100)", "100+"],
    "employment": ["<1 year", "1-4 years", "5-9 years", "10+ years"],
    "region": ["Northeast", "Midwest", "South", "West", "Other US territory"],
    "zip_first_digit": list("0123456789"),
}
REGIONS = dict((state, region) for region, states in {
    "Northeast": "CT ME MA NH RI VT NJ NY PA",
    "Midwest": "IN IL MI OH WI IA KS MN MO NE ND SD",
    "South": "DE DC FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX",
    "West": "AZ CO ID MT NV NM UT WY AK CA HI OR WA",
    "Other US territory": "AS GU MP PR VI",
}.items() for state in states.split())
EMP = {"< 1 year": "<1 year", "<1 year": "<1 year", "0": "<1 year", "10": "10+ years", "10+ years": "10+ years"}
for i in range(1, 10):
    for label in (str(i), f"{i} year", f"{i} years"):
        EMP[label] = "1-4 years" if i < 5 else "5-9 years"


def clean(s):
    s = s.str.strip()
    return s.mask(s.str.lower().isin(MISSING))


def numeric(s, percent=False):
    if percent:
        s = s.str.replace(r"\s*%$", "", regex=True)
    valid = s.str.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?").fillna(False)
    n = pd.to_numeric(s.where(valid), errors="coerce")
    return n.where(np.isfinite(n))


def scan(path, source):
    before = path.stat()
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    counts, missing, dates, formats, policies, eras, scoreyears = (Counter() for _ in range(7))
    raw = kept = removed = 0
    low = high = None
    cols = ["issue_d", "dti", "emp_length", "addr_state", "zip_code"] if source == "accepted" else ["Application Date", "Debt-To-Income Ratio", "Employment Length", "State", "Zip Code"]
    for chunk in pd.read_csv(path, dtype=str, keep_default_na=False, chunksize=100000):
        raw += len(chunk)
        columns = list(chunk.columns)
        chunk = chunk.apply(clean)
        if source == "accepted":
            isloan = chunk.id.str.fullmatch(r"\d+").fillna(False)
            footer = chunk.loc[~isloan]
            known = footer.id.str.match(r"^(?:Total amount funded in policy code [12]:|Loans that do not meet the credit policy$)").fillna(False)
            if not known.all() or not footer.drop(columns="id").isna().all().all():
                raise ValueError("Unrecognized accepted summary record")
            removed += len(footer)
            chunk = chunk.loc[isloan]
        kept += len(chunk)
        missing.update(chunk.isna().sum().to_dict())
        date = pd.to_datetime(chunk[cols[0]], format="%b-%Y" if source == "accepted" else "%Y-%m-%d", errors="coerce")
        if date.notna().any():
            low = min(low, date.min()) if low is not None else date.min()
            high = max(high, date.max()) if high is not None else date.max()
        year = date.dt.year.where(date.dt.year.between(2007, 2018), -1).fillna(-1).astype(int)
        dates.update(year.value_counts().to_dict())
        dti = numeric(chunk[cols[1]], True)
        db = pd.Series(pd.cut(dti, [0, 10, 20, 30, 40, 50, 100, np.inf], right=False, labels=BANDS["dti"]).astype(object), index=chunk.index)
        db = db.fillna("invalid").mask(chunk[cols[1]].isna(), "missing")
        fields = {"dti": db}
        for field, s, mapping in [("employment", chunk[cols[2]].str.lower(), EMP), ("region", chunk[cols[3]].str.upper(), REGIONS)]:
            fields[field] = s.map(mapping).fillna("invalid").mask(s.isna(), "missing")
        z = chunk[cols[4]].str.lower()
        fields["zip_first_digit"] = z.str[0].where(z.str.fullmatch(r"\d{3}(?:xx)?").fillna(False), "invalid").mask(z.isna(), "missing")
        def accumulate(target, labels):
            target.update(pd.DataFrame({"year": year, "label": labels}).value_counts().to_dict())
        for field, labels in fields.items():
            temp = Counter()
            accumulate(temp, labels)
            counts.update({(y, field, b): n for (y, b), n in temp.items()})
        fmt = pd.Series(np.where(chunk[cols[1]].str.endswith("%").fillna(False), "percent_suffix", "other_nonblank"), index=chunk.index).mask(chunk[cols[1]].isna(), "missing")
        accumulate(formats, fmt)
        p = chunk["policy_code" if source == "accepted" else "Policy Code"]
        pl = p.map({"1": "code_1", "1.0": "code_1", "2": "code_2", "2.0": "code_2"}).fillna("other_code").mask(p.isna(), "missing")
        accumulate(policies, pl)
        if source == "rejected":
            score = chunk.Risk_Score
            status = pd.Series(np.where(numeric(score).notna(), "numeric", "non_numeric"), index=chunk.index).mask(score.isna(), "missing")
            era = pd.Series(np.select([date < "2013-11-05", date > "2013-11-05", date == "2013-11-05"], ["before_2013_11_05", "after_2013_11_05", "on_2013_11_05"], default="unknown_date"), index=chunk.index)
            eras.update(pd.DataFrame({"era": era, "status": status}).value_counts().to_dict())
            accumulate(scoreyears, status)
        if raw % 1000000 == 0:
            print(f"Independent {source}: {raw:,} source records", flush=True)
    after = path.stat()
    assert (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns)
    return dict(counts=counts, missing=missing, dates=dates, formats=formats, policies=policies, eras=eras, scoreyears=scoreyears,
                raw=raw, kept=kept, removed=removed, columns=columns, low=low.date().isoformat(), high=high.date().isoformat(), sha256=h.hexdigest(), size=before.st_size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", type=Path, default=ROOT / "reports/tables")
    parser.add_argument("--out", type=Path, default=ROOT / "reports/tables/phase1_independent_claims.csv")
    args = parser.parse_args()
    data = Path(os.environ["LENDINGCLUB_DATA_DIR"])
    results = {s: scan(data / f"{s}_2007_to_2018Q4.csv.gz", s) for s in ("accepted", "rejected")}
    claims = []
    def check(label, reported, actual):
        if pd.isna(reported) and pd.isna(actual):
            passed = True
        elif isinstance(reported, (float, int, np.number)) and isinstance(actual, (float, int, np.number)):
            passed = math.isclose(reported, actual, rel_tol=6e-10, abs_tol=6e-9) if not float(reported).is_integer() else reported == actual
        else:
            passed = reported == actual
        claims.append(dict(claim=label, reported_value=reported, recomputed_value=actual, status="PASS" if passed else "FAIL"))
    def count(source, year, field, band):
        c = results[source]["counts"]
        return sum(c[y, field, band] for y in YEARS) if str(year) == "ALL_DATED" else c[int(year), field, band]
    def valid(s, y, f):
        return sum(count(s, y, f, b) for b in BANDS[f])
    def ratio(a, b):
        return a / b if b else float("nan")
    def focus(s, y, f):
        bands = BANDS[f][3:] if f == "dti" else BANDS[f][:1]
        return ratio(sum(count(s, y, f, b) for b in bands), valid(s, y, f))
    def overlap(y, f):
        return sum(min(ratio(count("accepted", y, f, b), valid("accepted", y, f)), ratio(count("rejected", y, f, b), valid("rejected", y, f))) for b in BANDS[f])
    audit = json.loads((args.tables / "archive_audit.json").read_text())
    for s, r in results.items():
        for key, actual in {"source_records_excluding_header_and_blank_lines": r["raw"], "record_count": r["kept"], "recognized_nonloan_summary_records": r["removed"], "column_count": len(r["columns"]), "compressed_bytes": r["size"], "sha256": r["sha256"], "min_parsed_date": r["low"], "max_parsed_date": r["high"], "missing_or_invalid_or_out_of_window_dates": r["dates"][-1]}.items():
            check(f"archive_audit/{s}/{key}", audit[s][key], actual)
    for name in ("missingness", "year_counts", "band_distributions", "comparison_by_year", "format_and_policy_audit", "rejected_score_eras", "rejected_score_availability_by_year", "band_differences_by_year"):
        table = pd.read_csv(args.tables / (name + ".csv"), dtype={"year": str, "band": str})
        for i, row in table.iterrows():
            s, y, f = row.get("source"), row.get("year"), row.get("field")
            r = results.get(s)
            expected = {}
            if name == "missingness":
                expected = dict(n_records=r["kept"], n_missing=r["missing"][row.column], missing_share=r["missing"][row.column] / r["kept"])
            elif name == "year_counts":
                expected = dict(records=r["dates"][int(y)])
            elif name == "band_distributions":
                n = count(s, y, f, row.band)
                v = valid(s, y, f)
                total = v + count(s, y, f, "missing") + count(s, y, f, "invalid")
                expected = dict(records=n, all_records=total, valid_records=v, share_valid=ratio(n, v) if row.band in BANDS[f] else float("nan"), share_all=ratio(n, total))
            elif name == "comparison_by_year":
                expected = {f"{src}_{k}": valid(src, y, f) if k == "valid" else count(src, y, f, k) for src in results for k in ("valid", "missing", "invalid")}
                expected["binned_overlap"] = overlap(y, f)
                for src in results:
                    expected[f"{src}_focus_share"] = focus(src, y, f) if f in ("dti", "employment") else float("nan")
                expected["rejected_minus_accepted_pp"] = 100 * (expected["rejected_focus_share"] - expected["accepted_focus_share"])
            elif name == "format_and_policy_audit":
                expected = dict(records=r["formats" if row.diagnostic == "dti_format" else "policies"][int(y), row.category])
            elif name == "rejected_score_eras":
                expected = dict(records=results["rejected"]["eras"][row.era, row.recorded_score_status])
            elif name == "rejected_score_availability_by_year":
                expected = dict(records=results["rejected"]["scoreyears"][int(y), row.recorded_score_status])
            else:
                for src in results:
                    n, v = count(src, y, f, row.band), valid(src, y, f)
                    expected.update({f"records_{src}": n, f"valid_records_{src}": v, f"share_valid_{src}": ratio(n, v)})
                expected["rejected_minus_accepted_pp"] = 100 * (expected["share_valid_rejected"] - expected["share_valid_accepted"])
            for key, actual in expected.items():
                check(f"{name}/{i}/{key}", row[key], actual)
    def sensitivity(s):
        return ratio(sum(count(s, "ALL_DATED", "dti", b) for b in BANDS["dti"][3:6]), sum(count(s, "ALL_DATED", "dti", b) for b in BANDS["dti"][:6]))
    def availability(era):
        c = results["rejected"]["eras"]
        return ratio(c[era, "numeric"], sum(c[era, k] for k in ("numeric", "missing", "non_numeric")))
    facts = dict(accepted_records=results["accepted"]["kept"], rejected_records=results["rejected"]["kept"], total_records=sum(r["kept"] for r in results.values()))
    for s in results:
        facts[f"dti_{s}_ge30"] = focus(s, "ALL_DATED", "dti")
        facts[f"employment_{s}_lt1"] = focus(s, "ALL_DATED", "employment")
        facts[f"{s}_dti_100plus_share"] = ratio(count(s, "ALL_DATED", "dti", "100+"), valid(s, "ALL_DATED", "dti"))
        facts[f"dti_ge30_excluding_100plus_{s}"] = sensitivity(s)
    facts.update(dti_gap_pp=100 * (facts["dti_rejected_ge30"] - facts["dti_accepted_ge30"]),
                 employment_gap_pp=100 * (facts["employment_rejected_lt1"] - facts["employment_accepted_lt1"]),
                 dti_ge30_excluding_100plus_gap_pp=100 * (sensitivity("rejected") - sensitivity("accepted")),
                 rejected_dti_invalid=count("rejected", "ALL_DATED", "dti", "invalid"))
    facts["rejected_dti_invalid_share"] = facts["rejected_dti_invalid"] / results["rejected"]["kept"]
    gaps = [100 * (focus("rejected", y, "dti") - focus("accepted", y, "dti")) for y in YEARS]
    facts.update(dti_gap_min_pp=min(gaps), dti_gap_max_pp=max(gaps))
    facts.update({f"employment_overlap_{y}": overlap(y, "employment") for y in (2009, 2010, 2011)})
    facts.update({f"score_numeric_{era}_share": availability(f"{era}_2013_11_05") for era in ("before", "after")})
    reported = json.loads((args.tables / "summary_facts.json").read_text())
    for key, value in reported.items():
        if key == "overlap":
            for field, v in value.items():
                check(f"summary_facts/overlap/{field}", v, overlap("ALL_DATED", field))
        else:
            check(f"summary_facts/{key}", value, facts[key])
    refs = {"accepted": (2260701, 33, 2260668, 10.89, 10.79, 8.99), "rejected": (27648741, 0, 27648741, 34.60, 28.76, 86.13)}
    for s, ref in refs.items():
        actual = (results[s]["raw"], results[s]["removed"], results[s]["kept"], round(100 * focus(s, "ALL_DATED", "dti"), 2), round(100 * sensitivity(s), 2), round(100 * focus(s, "ALL_DATED", "employment"), 2))
        for label, reported_value, recomputed in zip(("source_records", "removed", "kept", "dti_ge30_pct", "dti_ge30_below100_pct", "employment_lt1_pct"), ref, actual):
            check(f"master_reference/{s}/{label}", reported_value, recomputed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(claims)
    frame.to_csv(args.out, index=False)
    print(frame.status.value_counts().to_string(), flush=True)
    if (frame.status != "PASS").any():
        print(frame[frame.status != "PASS"].to_string(index=False))
        raise SystemExit("Gate A failed: independent mismatches remain")


if __name__ == "__main__":
    main()

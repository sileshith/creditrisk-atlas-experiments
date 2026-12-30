from pathlib import Path
import json
import math

import numpy as np
import pandas as pd
import pyarrow as pa
import pytest

from src.phase1 import (BINS, SOURCES, accepted_rows, clean, dti_bins, map_category,
    EMPLOYMENT_MAP, STATE_TO_REGION, overlap, score_regime, year_date, zip_bins)

ROOT = Path(__file__).resolve().parents[1]
T = ROOT/"reports"/"tables"

def test_missing_tokens():
    assert clean(pa.array(["", " NA ", "n/a", "0", None, "  10% "])).to_pylist() == [None, None, None, "0", None, "10%"]

def test_dti_percentage_points_and_open_tail():
    assert dti_bins(pa.array(["10", "10%", " 30% ", "0", "-1%", "bad", None, "100", "9999%"])).to_pylist() == [
        "[10,20)", "[10,20)", "[30,40)", "[0,10)", "invalid", "invalid", "missing", "100+", "100+"]

def test_employment_bands_and_unknown():
    assert map_category(pa.array(["< 1 year", "1 year", "4 years", "5 years", "10+ years", "0", "18 years", "n/a"]), EMPLOYMENT_MAP).to_pylist() == [
        "<1 year","1-4 years","1-4 years","5-9 years","10+ years","<1 year","invalid","missing"]

def test_geography_coarsened():
    assert zip_bins(pa.array(["001xx","941XX","941","94123","abc",None])).to_pylist() == ["0","9","9","invalid","invalid","missing"]
    assert map_category(pa.array(["CA","NY","TX","MN","PR","??",None]),STATE_TO_REGION).to_pylist() == [
        "West","Northeast","South","Midwest","Other US territory","invalid","missing"]

def test_date_precision_and_out_of_window():
    _,a=year_date(pa.array(["Dec-2018","Jan-2019","bad",None]),"accepted")
    _,r=year_date(pa.array(["2013-11-04","2013-11-05","2013-11-06","2018-12-31"]),"rejected")
    assert a.to_pylist()==[2018,None,None,None]
    assert r.to_pylist()==[2013,2013,2013,2018]

def test_score_boundary_never_converts_score_family():
    d,_=year_date(pa.array(["2013-11-04","2013-11-05","2013-11-06",None]),"rejected")
    era,status=score_regime(d,pa.array(["700","bad",None,"700"]))
    assert era.to_pylist()==["before_2013_11_05","on_2013_11_05","after_2013_11_05","unknown_date"]
    assert status.to_pylist()==["numeric","non_numeric","missing","numeric"]

def test_recognized_summary_exclusion_only():
    batch=pa.record_batch([pa.array(["1","Total amount funded in policy code 1: 123"]),pa.array(["Jan-2007",None])],names=["id","issue_d"])
    kept,n=accepted_rows(batch)
    assert kept.num_rows==1 and n==1
    bad=pa.record_batch([pa.array(["mystery"]),pa.array([None],type=pa.string())],names=["id","issue_d"])
    with pytest.raises(ValueError): accepted_rows(bad)

def test_overlap_properties():
    assert overlap([1,3],[2,6])==1
    assert overlap([1,0],[0,4])==0
    assert overlap([2,2],[3,1])==pytest.approx(.75)
    assert math.isnan(overlap([0,0],[1,2]))
    with pytest.raises(ValueError): overlap([-1,2],[1,2])

def test_archive_and_missingness_reconcile():
    audit=json.loads((T/"archive_audit.json").read_text())
    miss=pd.read_csv(T/"missingness.csv")
    y=pd.read_csv(T/"year_counts.csv")
    for s in SOURCES:
        a=audit[s]
        assert a["filename"]==SOURCES[s]
        assert len(a["sha256"])==64
        assert a["source_records_excluding_header_and_blank_lines"]==a["record_count"]+a["recognized_nonloan_summary_records"]
        assert y[y.source==s].records.sum()==a["record_count"]
        assert y[(y.source==s)&(y.year==-1)].records.sum()==a["missing_or_invalid_or_out_of_window_dates"]
        m=miss[miss.source==s]
        assert list(m.column)==a["columns"]
        assert len(m)==a["column_count"] and (m.n_missing<=m.n_records).all()
        assert np.allclose(m.missing_share,m.n_missing/m.n_records)

def test_band_totals_denominators_and_comparison():
    b=pd.read_csv(T/"band_distributions.csv")
    c=pd.read_csv(T/"comparison_by_year.csv")
    y=pd.read_csv(T/"year_counts.csv")
    for (s,yr,f),g in b.groupby(["source","year","field"]):
        yy=y[y.source==s]
        expected=yy[yy.year!=-1].records.sum() if yr=="ALL_DATED" else yy[yy.year==int(yr)].records.sum()
        assert g.records.sum()==expected
        assert g.all_records.nunique()==1 and g.all_records.iloc[0]==expected
        valid=g[g.band.isin(BINS[f])]
        assert valid.records.sum()==g.valid_records.iloc[0]
        if valid.records.sum(): assert valid.share_valid.sum()==pytest.approx(1,abs=1e-8)
    for _,row in c.iterrows():
        p=b[(b.year==row.year)&(b.field==row.field)]
        a=p[p.source=="accepted"].set_index("band").loc[BINS[row.field],"records"]
        r=p[p.source=="rejected"].set_index("band").loc[BINS[row.field],"records"]
        assert a.sum()==row.accepted_valid and r.sum()==row.rejected_valid
        assert overlap(a,r)==pytest.approx(row.binned_overlap,abs=1e-8)
        if row.field in {"dti","employment"}:
            bins=BINS[row.field][3:] if row.field=="dti" else [BINS[row.field][0]]
            assert 100*(r.loc[bins].sum()/r.sum()-a.loc[bins].sum()/a.sum())==pytest.approx(row.rejected_minus_accepted_pp,abs=1e-7)

def test_score_counts_only_and_reconciled():
    score=pd.read_csv(T/"rejected_score_eras.csv"); year=pd.read_csv(T/"rejected_score_availability_by_year.csv")
    audit=json.loads((T/"archive_audit.json").read_text())
    assert score.records.sum()==year.records.sum()==audit["rejected"]["record_count"]
    assert set(score.columns)=={"era","recorded_score_status","records"}
    assert set(score.recorded_score_status)=={"missing","numeric","non_numeric"}
    assert len(pd.read_csv(T/"comparison_by_year.csv").field.unique())==4

def test_band_differences_reproduced_from_counts():
    p=pd.read_csv(T/"band_differences_by_year.csv")
    assert set(p.field)==set(BINS)
    assert len(p)==(12+1)*sum(len(v) for v in BINS.values())
    accepted=p.records_accepted/p.valid_records_accepted
    rejected=p.records_rejected/p.valid_records_rejected
    assert np.allclose(p.rejected_minus_accepted_pp,100*(rejected-accepted),atol=1e-7)

def test_calculated_summary_and_report_notebook():
    import nbformat
    s=json.loads((T/"summary_facts.json").read_text())
    c=pd.read_csv(T/"comparison_by_year.csv")
    p=c[(c.year=="ALL_DATED")&(c.field=="dti")].iloc[0]
    assert s["dti_gap_pp"]==pytest.approx(p.rejected_minus_accepted_pp)
    assert s["total_records"]==sum(s[k] for k in ("accepted_records","rejected_records"))
    nb=nbformat.read(ROOT/"notebooks"/"01_archive_comparison.ipynb",as_version=4)
    nbformat.validate(nb)
    code=[cell for cell in nb.cells if cell.cell_type=="code"]
    assert code and all(x.execution_count is not None for x in code)
    assert not any(out.output_type=="error" for cell in code for out in cell.outputs)
    from src.figure_validation import validate_figures
    catalog=json.loads((T/"part_d"/"figure_validation.json").read_text())
    validate_figures(ROOT/"reports"/"figures",catalog)

"""Small made-up fixtures test eligibility boundaries, not archive findings."""
import pandas as pd
from src.cohort_bridge import masks, categorize, PARTS

def test_eligibility_boundaries_and_status_exclusions():
    frame=pd.DataFrame({'issue_d':['Dec-2008','Jan-2009','Jun-2015','Jul-2015','Jan-2013','Jan-2014'], 'term':['36 months',' 36 month','036 months','36 months','60 months','36 months'], 'loan_status':['Fully Paid','Charged Off','Fully Paid','Fully Paid','Fully Paid','Does not meet the credit policy. Status:Fully Paid']})
    _,window,eligible,resolved=masks(frame)
    assert window.tolist()==[False,True,True,False,True,True]
    assert eligible.tolist()==[False,True,True,False,False,True]
    assert resolved.tolist()==[False,True,True,False,False,False]

def test_five_half_open_periods():
    dates=pd.Series(pd.to_datetime(['2009-01-01','2012-12-01','2013-01-01','2013-07-01','2014-01-01','2014-07-01','2015-06-01']))
    assert [int((dates.ge(a)&dates.lt(b)).sum()) for _,a,b in PARTS]==[2,1,1,1,2]

def test_phase1_bands_missing_invalid_and_upper_tail():
    f=pd.DataFrame({'dti':['','-1','30%','100','abc'],'emp_length':['','unknown','< 1 year','10+ years','2 years'],'addr_state':['CA']*5,'zip_code':['900xx']*5})
    c=categorize(f,'accepted')
    assert c['dti'].tolist()==['missing','invalid','[30,40)','100+','invalid']
    assert c['employment'].tolist()==['missing','invalid','<1 year','10+ years','1-4 years']

def test_saved_aggregate_reconciliation_and_overlap():
    from pathlib import Path
    import numpy as np
    t=Path(__file__).resolve().parents[1]/'reports/tables/cohort_bridge'
    d=pd.read_csv(t/'distributions.csv',dtype={'year':str,'band':str})
    for _,g in d.groupby(['group','year','field']):
        assert g.records.sum()==g.total.iloc[0]
        good=g[~g.band.isin(['missing','invalid'])]
        assert good.records.sum()==g.valid.iloc[0]
        assert np.isclose(g.share_all.sum(),1)
        assert np.isclose(good.share_valid.sum(),1)
    c=pd.read_csv(t/'comparisons.csv')
    assert c.binned_overlap.between(0,1).all()
    for _,g in c.groupby(['comparison','year','field']):
        a=g.left_count/g.left_valid
        b=g.right_count/g.right_valid
        assert np.isclose(np.minimum(a,b).sum(),g.binned_overlap.iloc[0])
        assert np.allclose(100*(b-a),g.right_minus_left_pp,rtol=0,atol=1e-12)
    assert (pd.read_csv(t/'gate_b.csv').status=='PASS').all()
    assert (d[(d.year=='2015')&(d.group!='accepted_all')].coverage=='January to June').all()

"""Build the Part B review document solely from saved aggregate evidence."""
import json
from pathlib import Path
import pandas as pd

def markdown(frame):
    lines=['| '+' | '.join(frame.columns)+' |','| '+' | '.join(['---']*len(frame.columns))+' |']
    lines += ['| '+' | '.join(map(str,row))+' |' for row in frame.itertuples(index=False,name=None)]
    return '\n'.join(lines)

T=Path('reports/tables/cohort_bridge')
v=json.loads((T/'validation.json').read_text())
gate=pd.read_csv(T/'gate_b.csv')
funnel=pd.read_csv(T/'funnel.csv')
d=pd.read_csv(T/'distributions.csv',dtype={'year':str})
c=pd.read_csv(T/'comparisons.csv',dtype={'year':str})
text='''# Part B: Cohort bridge

This bridge separates differences associated with the date window from additional differences associated with Atlas eligibility. These are descriptive differences, not causal effects.

## Eligibility reproduced from Atlas

The source was read directly from the supplied gzip archives. Atlas code was inspected but not executed or imported. The implementation follows the staging term parser, cohort_mask, canonical terminal-status filter and partition_dates, with research_protocol.json supplying the documented boundaries. The provenance table records SHA-256 values of these reference files and split_design.json.

Retain numeric accepted loan identifiers after excluding recognized summary records, as verified in Part A. Parse issue month and contractual term. Select January 2009 through June 2015, then contractual term 36 months, then only Fully Paid or Charged Off. Legacy policy statuses and unresolved or other statuses are excluded. No feature-completeness filter is applied. Atlas's latest-origination age proxy does not establish a verified observation cutoff.

## Funnel and Gate B

'''
text+=markdown(funnel)+'\n\n'+markdown(gate)
text+='\n\nEvery required cohort and period count matches Atlas. Excluded statuses are individually enumerated in [excluded_statuses.csv](../reports/tables/cohort_bridge/excluded_statuses.csv).\n\n## Four groups\n\n'
text+='| Group | Records | DTI at least 30%, valid values | Employment under one year, valid values |\n|---|---:|---:|---:|\n'
for group,n in v['groups'].items():
 p=d[(d.group==group)&(d.year=='ALL')]
 dt=p[(p.field=='dti')&p.band.isin(['[30,40)','[40,50)','[50,100)','100+'])]
 em=p[(p.field=='employment')&(p.band=='<1 year')]
 text+=f'| {group} | {n:,} | {100*dt.records.sum()/dt.valid.iloc[0]:.2f}% | {100*em.records.iloc[0]/em.valid.iloc[0]:.2f}% |\n'
text+='''
The all-accepted group covers the whole archive. The other groups share the calendar window, with 2015 covering January through June only. For all accepted loans, 2015 remains a full available year. Record counts are not approval rates. Accepted dates describe funding months and rejected dates describe application days, which are different events. The rejected file has no loan term, so a term-matched rejected cohort cannot be constructed. No repayment outcomes are assigned to rejected applications.

## Date-window and eligibility differences

The following differences are the right group minus the left group, computed directly from integer counts. DTI is the share of valid records with DTI at least 30%. Employment is the share of valid records recorded as under one year.

| Comparison | DTI difference, percentage points | Employment difference, percentage points |
|---|---:|---:|
'''
for label in c.comparison.unique():
 p=c[(c.comparison==label)&(c.year=='ALL')]
 dt=p[(p.field=='dti')&p.band.isin(['[30,40)','[40,50)','[50,100)','100+'])].right_minus_left_pp.sum()
 em=p[(p.field=='employment')&(p.band=='<1 year')].right_minus_left_pp.iloc[0]
 text+=f'| {label} | {dt:+.4f} | {em:+.4f} |\n'
text+='''
The first comparison describes the date-window difference. The second describes the additional Atlas term and status difference within that window. Their values do not identify the effect of a lending rule or establish default risk. The DTI gap may partly reflect lending rules. Employment length is a data quality warning, not a population finding.

## Distribution overlap

Overlap is the sum of the smaller valid-bin shares in the two groups. It describes similarity on the retained Phase 1 bins, not individual matching, joint support or model transferability.

'''
text+=markdown(c[c.year=='ALL'].groupby(['comparison','field'],sort=False).binned_overlap.first().reset_index())
text+='\n\nValidation: '+v['tests']+'. Release scope: '+v['release_verification']+'. Whitespace: '+v['whitespace_check']+'. '+v['repeatability']+'\n'
text+='''

## Complete evidence and limits

- [Annual and pooled distributions](../reports/tables/cohort_bridge/distributions.csv) contain record counts, missing and invalid counts, denominators, DTI and employment bands, and broad geographic coverage. The coverage column labels partial 2015 windows explicitly. Missing and invalid values remain separate categories.
- [Annual and pooled comparisons](../reports/tables/cohort_bridge/comparisons.csv) contain count-based percentage-point differences and overlap for the date window, Atlas rules, and accepted versus rejected comparisons.
- [Gate B checks](../reports/tables/cohort_bridge/gate_b.csv), [funnel](../reports/tables/cohort_bridge/funnel.csv), and [provenance and split counts](../reports/tables/cohort_bridge/validation.json) provide reproducibility evidence.

Geography is restricted to broad coverage checks. No numerical risk scores enter the comparisons. The archives do not establish unique-person counts, common application timing, equivalent measurement or outcomes for rejected people. The Atlas cohort has already passed LendingClub approval and additionally conditions on observed final status. Neither broad overlap nor the cohort bridge establishes representativeness for real rejected applicants.

Run locally with LENDINGCLUB_DATA_DIR set, using a new output directory:

    python -m src.cohort_bridge --atlas PATH_TO_READ_ONLY_ATLAS --out NEW_OUTPUT_DIRECTORY

The report builder reads verified aggregates from reports/tables/cohort_bridge. Tests use labeled made-up fixtures and saved aggregates. No models are fitted in Part B. Part C remains on hold pending independent review and explicit approval.
'''
Path('docs/PART_B_COHORT_BRIDGE.md').write_text(text)

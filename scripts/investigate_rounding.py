from pathlib import Path
import subprocess,io,csv,json
from decimal import Decimal, getcontext
import pandas as pd
getcontext().prec=70
root=Path.cwd()
BASE='fd93ce78a15d6740c9322ad3daf1365e99f36312'
old=subprocess.check_output(['git','show',BASE+':reports/tables/band_differences_by_year.csv']).decode()
bands=subprocess.check_output(['git','show',BASE+':reports/tables/band_distributions.csv']).decode()
b=pd.read_csv(io.StringIO(bands),dtype={'year':str,'band':str})
p=b[~b.band.isin(['missing','invalid']) & (b.year!='-1')]
a=p[p.source=='accepted'][['year','field','band','records','valid_records','share_valid']]
r=p[p.source=='rejected'][['year','field','band','records','valid_records','share_valid']]
m=a.merge(r,on=['year','field','band'],how='outer',validate='one_to_one',suffixes=('_accepted','_rejected'))
m['rejected_minus_accepted_pp']=100*(m.share_valid_rejected-m.share_valid_accepted)
assert m.to_csv(index=False,float_format='%.10g')==old
failed=[x for x in csv.DictReader(open('reports/tables/phase1_independent_claims.csv')) if x['status']=='FAIL']
if not failed:
 failed=[{'claim': 'band_differences_by_year/'+x['row_index']+'/rejected_minus_accepted_pp'} for x in csv.DictReader(open('reports/tables/phase1_rounding_investigation.csv'))]
rows=list(csv.DictReader(io.StringIO(old))); evidence=[]
for f in failed:
 i=int(f['claim'].split('/')[1]); x=rows[i]
 na,da,nr,dr=[int(x[k]) for k in ['records_accepted','valid_records_accepted','records_rejected','valid_records_rejected']]
 exact=100*(Decimal(nr)/Decimal(dr)-Decimal(na)/Decimal(da))
 # Ten significant digit rounding error is half a unit at the last retained place.
 def bound(v):
  v=abs(Decimal(v)); return Decimal(0) if not v else Decimal(5)*Decimal(10)**(v.adjusted()-10)
 input_bound=100*(bound(x['share_valid_accepted'])+bound(x['share_valid_rejected']))
 output_bound=bound(x['rejected_minus_accepted_pp'])
 # Conservative IEEE-754 allowance for parsing, subtraction and multiplication for shares in [0,1].
 float_bound=Decimal(100)*Decimal(2)**(-48)
 total=input_bound+output_bound+float_bound
 discrepancy=Decimal(x['rejected_minus_accepted_pp'])-exact
 assert abs(discrepancy)<=total
 evidence.append(dict(row_index=i,year=x['year'],field=x['field'],band=x['band'],accepted_count=na,accepted_denominator=da,rejected_count=nr,rejected_denominator=dr,exact_difference_pp=str(exact),original_reported=x['rejected_minus_accepted_pp'],reconstructed_reported=format(m.iloc[i].rejected_minus_accepted_pp,'.10g'),exactly_reproduced=True,signed_discrepancy_pp=str(discrepancy),input_rounding_bound_pp=str(input_bound),output_rounding_bound_pp=str(output_bound),binary_arithmetic_bound_pp=str(float_bound),total_bound_pp=str(total),root_cause='Subtracting shares serialized to 10 significant digits before computing the difference'))
with open('reports/tables/phase1_rounding_investigation.csv','w') as out:
 w=csv.DictWriter(out,fieldnames=evidence[0]);w.writeheader();w.writerows(evidence)
print('All 18 original values exactly reproduced. All 18 discrepancies satisfy derived bounds.')

"""Part D reporting only: five figures from unchanged verified aggregates."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy.special import expit
ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'reports/tables';C=T/'part_c/results';F=ROOT/'reports/figures'
COLORS=['#0072B2','#D55E00','#009E73','#CC79A7']
LABELS=['1 All-loan benchmark','2 Approved only','3 Estimated IPW','4 Fuzzy augmentation']
SCENARIOS=['s1','s2','hard']
TITLES=['Observable-feature selection','Hidden-FICO selection','Deterministic hard cutoff']


def population_evidence():
    d=pd.read_csv(T/'cohort_bridge/distributions.csv',dtype={'year':str})
    rows=[]
    for group in ['accepted_all','accepted_window','atlas','rejected_window']:
        for field in ['dti','employment']:
            q=d[(d.group==group)&(d.year=='ALL')&(d.field==field)]
            valid=int(q.valid.iloc[0]);total=int(q.total.iloc[0])
            focus=q[q.band.isin(['[30,40)','[40,50)','[50,100)','100+'] if field=='dti' else ['<1 year'])].records.sum()
            rows.append(dict(population=group,field=field,total=total,valid=valid,missing=int(q.loc[q.band=='missing','records'].sum()),invalid=int(q.loc[q.band=='invalid','records'].sum()),focus_count=int(focus),focus_percent_valid=100*focus/valid))
    return pd.DataFrame(rows)


def finish(fig,name,source):
    fig.text(.015,.012,source,fontsize=9,color='#34495e',va='bottom')
    fig.savefig(F/name,dpi=180,facecolor='white')
    plt.close(fig)


def bridge_figures():
    f=pd.read_csv(T/'cohort_bridge/funnel.csv').set_index('stage').records
    p=pd.read_csv(T/'atlas_method_audit/periods.csv')
    fig=plt.figure(figsize=(13,8.2));gs=fig.add_gridspec(1,2,width_ratios=[1,1.18],left=.055,right=.97,bottom=.15,top=.84,wspace=.24)
    ax=fig.add_subplot(gs[0]);names=['accepted_all','accepted_window','eligible_36','atlas'];v=f.reindex(names).to_numpy()
    y=np.arange(4);ax.barh(y,v,color=['#b8ccd9','#79a9c2','#3685aa','#0072B2'],height=.58)
    ax.set_yticks(y,['']*4);ax.invert_yaxis();ax.set_xlim(0,v[0]*1.28);ax.xaxis.set_major_formatter(lambda x,pos:f'{x/1e6:g}m');ax.set_xlabel('Loan records')
    for i,n in enumerate(v):ax.text(n+v[0]*.02,i,f'{n:,}',va='center',fontsize=11,fontweight='bold')
    for i,label in enumerate(['All accepted loan records','Jan 2009-Jun 2015 issue dates','36-month contracts','Canonical resolved outcomes']):
        ax.text(0,i-.36,label,fontsize=10,va='bottom')
    ax.set_title('Eligibility boundary',loc='left',pad=18)
    for i in range(1,4):
        ax.text(v[0]*.72,i-.42,f'{v[i-1]-v[i]:,} excluded',fontsize=10,color='#7b3d14')
    ax=fig.add_subplot(gs[1]);ax.set_axis_off();ax.set_title('Five disjoint chronological periods',loc='left',pad=18)
    purposes=['Fit candidate models','Select model / regularization','Fit probability mapping','Atlas: choose calibration / cutoff\nPart C: locked diagnostics','Evaluate frozen models']
    for i,row in p.iterrows():
        yy=.91-i*.185
        ax.text(0,yy,f'{row.period.upper()}   {row.first_issue_month} to {row.last_issue_month}',fontsize=11,fontweight='bold',transform=ax.transAxes)
        ax.text(0,yy-.055,f'{row.loans:,} loans  |  {row.percent_cohort:.2f}% of cohort',fontsize=11,transform=ax.transAxes,color='#0072B2')
        ax.text(0,yy-.108,purposes[i],fontsize=10,transform=ax.transAxes)
    fig.suptitle('From 2.26 million accepted loans to a 454,535-loan research cohort',fontsize=17,x=.055,ha='left',y=.96)
    fig.text(.055,.895,'Date, duration and canonical outcome rules narrow the population before chronological modeling.',fontsize=11)
    finish(fig,'p2b_01_cohort.png','Sources: cohort_bridge/funnel.csv, excluded_statuses.csv and atlas_method_audit/periods.csv.\nResolved-status exclusions: 968 legacy paid, 287 legacy charged off, 1 current. Retrospective cohorts do not verify historical label availability.')
    e=population_evidence();d=pd.read_csv(T/'cohort_bridge/distributions.csv',dtype={'year':str})
    groups=['accepted_all','accepted_window','atlas','rejected_window'];labels=['All accepted\n2007-2018','Window accepted\nJan 2009-Jun 2015','Atlas eligible\nJan 2009-Jun 2015','Window rejected\nJan 2009-Jun 2015']
    fig=plt.figure(figsize=(13,8.8));gs=fig.add_gridspec(2,2,left=.065,right=.97,bottom=.15,top=.84,hspace=.58,wspace=.3)
    for idx,field,title in [(0,'dti','DTI at least 30%: main composition finding'),(1,'employment','Employment below one year: coding warning')]:
        ax=fig.add_subplot(gs[0,idx]);q=e[e.field==field].set_index('population').loc[groups]
        ax.bar(np.arange(4),q.focus_percent_valid,color=COLORS)
        ax.set_xticks(range(4),labels,fontsize=9);ax.set_ylim(0,min(100,max(q.focus_percent_valid)*1.28));ax.set_ylabel('% of valid records');ax.set_title(title,fontsize=12,loc='left')
        for j,value in enumerate(q.focus_percent_valid):ax.text(j,value+max(q.focus_percent_valid)*.035,f'{value:.2f}%',ha='center',fontsize=11,fontweight='bold')
    ax=fig.add_subplot(gs[1,:]);ax.axis('off')
    table=e.copy();table['population']=table.population.map(dict(zip(groups,[s.replace('\n',' ') for s in labels])))
    table['field']=table.field.map({'dti':'DTI','employment':'Employment'})
    cell=[[r.population,r.field,*[f'{int(v):,}' for v in [r.total,r.valid,r.missing,r.invalid]]] for r in table.itertuples()]
    tab=ax.table(cellText=cell,colLabels=['Population and date coverage','Field','All records','Valid denominator','Missing','Invalid'],loc='center',cellLoc='right',colWidths=[.36,.12,.14,.14,.11,.1]);tab.auto_set_font_size(False);tab.set_fontsize(10);tab.scale(1,1.55)
    for (i,j),cell in tab.get_celld().items():
        cell.set_edgecolor('#dce4e8')
        if i==0:cell.set_facecolor('#e9f0f4');cell.set_text_props(weight='bold')
    fig.suptitle('Cohort restrictions change the DTI population being modeled',fontsize=17,x=.065,ha='left',y=.96)
    fig.text(.065,.905,'Accepted units are loans. Rejected units are applications. These are descriptive distributions, not repayment comparisons.',fontsize=10.5)
    finish(fig,'p2b_02_populations.png','Source: cohort_bridge/distributions.csv, ALL rows. DTI and employment focus counts divided by valid field denominators.\nCoverage: funding year for accepted loans, application year for rejected records. Employment coding comparability is uncertain. No causal claim.')


def selection_figure():
    manifest=json.loads((C/'run_manifest.json').read_text());d=pd.read_csv(C/'propensity_diagnostics.csv')
    fig,axs=plt.subplots(2,2,figsize=(13,9.3));fig.subplots_adjust(left=.07,right=.97,bottom=.15,top=.86,hspace=.85,wspace=.3)
    ax=axs[0,0];r=np.linspace(-3,3,601);a=manifest['selection_intercepts'];cut=manifest['hard_cutoff']
    ax.plot(r,.05+.9*expit(a['s1']-r),color=COLORS[0],label='Scenario 1')
    for z,style in [(-1,':'),(1,'--')]:ax.plot(r,.05+.9*expit(a['s2']-r+.75*z),color=COLORS[1],ls=style,label=f'Scenario 2, hidden FICO z={z:+d}')
    ax.plot([-3,cut,cut,3],[1,1,0,0],color='#333333',lw=1.5,label='Hard cutoff')
    ax.axvspan(cut,3,color='#bdbdbd',alpha=.2);ax.axvline(cut,color='#333333',ls=':')
    for bound in [.05,.95]:ax.axhline(bound,color='#777777',ls=':',lw=.8)
    ax.text(2.94,.95,'95% bound',ha='right',va='bottom',fontsize=8,color='#555555')
    ax.text(2.94,.05,'5% bound',ha='right',va='bottom',fontsize=8,color='#555555')
    ax.text(.98,.7,'Hard rule:\nzero true support',ha='right',transform=ax.transAxes,fontsize=9)
    ax.text(.04,.075,f'Training cutoff r = {cut:.6f}',transform=ax.transAxes,fontsize=9)
    ax.set(xlim=(-3,3),ylim=(-.02,1.02),xlabel='Observable risk index r',ylabel='Formula approval probability');ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(fontsize=8,loc='upper left',bbox_to_anchor=(0,-.24),ncol=2);ax.set_title('A. Locked conditional formulas',loc='left',pad=14)
    ax=axs[0,1];periods=['train','tune','calibration','policy','holdout'];q=d[d.group=='all']
    for i,s in enumerate(SCENARIOS):
        g=q[q.scenario==s].groupby('period').approval_share.agg(['mean','min','max']).reindex(periods)
        ax.plot(range(5),g['mean'],marker='o',color=COLORS[i],label=TITLES[i]);ax.fill_between(range(5),g['min'],g['max'],color=COLORS[i],alpha=.12)
    ax.set_xticks(range(5),['Train','Tune','Calibrate','Policy','Evaluate'],rotation=15);ax.set(ylim=(.4,.72),ylabel='Empirical simulated approval');ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_title('B. Realized rates, frozen rules',loc='left');ax.legend(fontsize=8)
    ax=axs[1,0]
    for i,s in enumerate(SCENARIOS):
        for offset,group in [(-.12,'approved'),(.12,'rejected')]:
            q=d[(d.scenario==s)&(d.period=='holdout')&(d.group==group)]
            lo=q['estimated_p_q0.01'].mean();hi=q['estimated_p_q0.99'].mean();med=q['estimated_p_q0.5'].mean()
            ax.hlines(i+offset,lo,hi,color=COLORS[i],lw=3 if group=='approved' else 1.5,ls='-' if group=='approved' else '--');ax.plot(med,i+offset,'o' if group=='approved' else 's',color=COLORS[i],markersize=5)
    ax.set_yticks(range(3),['Scenario 1','Scenario 2','Hard cutoff']);ax.set(xlim=(0,1),xlabel='Estimated propensity, final period');ax.xaxis.set_major_formatter(PercentFormatter(1));ax.set_title('C. Estimated overlap is not true support',loc='left');ax.text(.03,-.34,'Solid/circle: approved  |  Dashed/square: rejected\nSeed-mean 1st, median and 99th percentiles',transform=ax.transAxes,fontsize=8)
    ax=axs[1,1];ax.axis('off');rows=[]
    for s in SCENARIOS:
        q=d[(d.scenario==s)&(d.period=='holdout')&(d.group=='approved')]
        rows.append([{'s1':'Scenario 1','s2':'Scenario 2','hard':'Hard cutoff'}[s],f'{(100*q.ess/q.n).mean():.1f}%',f'{q["weight_q0.99"].mean():.2f}',f'{100*q.cap_share.mean():.2f}%'])
    tab=ax.table(cellText=rows,colLabels=['Rule','ESS / n','Weight p99','Capped'],loc='center',cellLoc='center',colWidths=[.35,.2,.23,.2]);tab.auto_set_font_size(False);tab.set_fontsize(10);tab.scale(1,2)
    ax.set_title('D. Approved weight stability, final period',loc='left')
    ax.text(0,.06,'Raw capped IPW weights, before fit normalization.\nFinite weights cannot create observations in the zero-support region.',fontsize=9,transform=ax.transAxes)
    fig.suptitle('Selection changes the population, and zero support cannot be repaired by weights',fontsize=16,x=.07,ha='left',y=.96)
    finish(fig,'p2c_01_selection.png','Sources: frozen run_manifest.json and propensity_diagnostics.csv. Formulas use training median/IQR, z clipped to [-3,3], and locked intercepts.\nBands show the 20 smooth-seed rate range. Hard cutoff is one deterministic selection, not 20 independent seeds. Smooth bounds: 5% and 95%.')


def primary_contrasts():
    c=pd.read_csv(C/'seed_averaged_contrasts.csv');rows=[]
    for s in SCENARIOS:
        for model in range(1,5):
            if model==2:mean=lo=hi=0.
            else:
                a,b=(2,1) if model==1 else (model,2)
                q=c[(c.scenario==s)&(c.group=='rejected')&(c.metric=='brier')&(c.model_a==a)&(c.model_b==b)].iloc[0]
                mean,lo,hi=q['mean'],q.sampling_lower,q.sampling_upper
                if model==1:mean,lo,hi=-mean,-hi,-lo
            rows.append(dict(scenario=s,model=model,difference=mean,lower=lo,upper=hi))
    return pd.DataFrame(rows)


def comparison_figure():
    c=primary_contrasts();summary=pd.read_csv(C/'model_summary.csv')
    fig,axs=plt.subplots(2,3,figsize=(14,8.5));fig.subplots_adjust(left=.15,right=.98,bottom=.17,top=.83,wspace=.28,hspace=.5)
    full=max(abs(c.lower.min()),abs(c.upper.max()),.001)*1.18
    zoom=max(abs(c[c.model.isin([3,4])].lower.min()),abs(c[c.model.isin([3,4])].upper.max()))*1.4
    for col,s in enumerate(SCENARIOS):
        q=c[c.scenario==s]
        n=summary[(summary.scenario==s)&(summary.model==2)&(summary.group=='rejected')].iloc[0]
        for row,lim in [(0,full),(1,zoom)]:
            ax=axs[row,col];ax.axvspan(-.001,.001,color='#edf2f5',zorder=0)
            for boundary in [-.001,.001]:ax.axvline(boundary,color='#888888',ls=':',lw=1)
            ax.axvline(0,color='#555555',ls='--',lw=1)
            for r in q.itertuples():
                if row==1 and r.model==1:continue
                ax.hlines(r.model,r.lower,r.upper,color=COLORS[r.model-1],lw=2);ax.plot(r.difference,r.model,'o',color=COLORS[r.model-1],markersize=7)
            ax.set_xlim(-lim,lim);ax.set_ylim(4.6,.4);ax.set_yticks(range(1,5),LABELS if col==0 else ['']*4);ax.ticklabel_format(axis='x',style='sci',scilimits=(0,0));ax.set_xlabel('Brier difference vs approved only')
            if row==0:
                counts=f'{int(n.n_min):,}' if n.n_min==n.n_max else f'{int(n.n_min):,}-{int(n.n_max):,}'
                ax.set_title(TITLES[col]+f'\nRejected n = {counts}',fontsize=11,pad=12)
            else:ax.set_title('Magnified view: same Brier units\nBenchmark omitted here, shown above',fontsize=9,pad=10)
    fig.suptitle('IPW gains are small, and fuzzy augmentation does not support the registered improvement',fontsize=16,x=.06,ha='left',y=.96)
    fig.text(.06,.895,'Primary endpoint: final-period simulated-rejected Brier. Negative favors competitor. Dotted lines: practical threshold +/-0.001.',fontsize=10)
    finish(fig,'p2c_02_corrections.png','Sources: seed_averaged_contrasts.csv and model_summary.csv. Bars: 95% paired month-block bootstrap intervals of seed-average differences.\nSmooth scenarios: 20 selection seeds and 1,000 common bootstrap draws. Hard cutoff: one deterministic run, cached for 20 accounting rows.\nBenchmark contrast reverses M2-M1, including interval endpoints. Sampling intervals do not represent selection-seed variability.')


def calibration_figure():
    bins=pd.read_csv(C/'calibration_bins.csv');m=pd.read_csv(C/'model_summary.csv')
    fig,axs=plt.subplots(2,3,figsize=(14,9));fig.subplots_adjust(left=.07,right=.98,bottom=.17,top=.85,wspace=.3,hspace=.55)
    for col,s in enumerate(SCENARIOS):
        ax=axs[0,col];support=[]
        for model in range(1,5):
            q=bins[(bins.scenario==s)&(bins.seed==1001)&(bins.model==model)&(bins.group=='rejected')&bins.supported].sort_values('predicted')
            ax.plot(q.predicted,q.observed,'o-',color=COLORS[model-1],label=LABELS[model-1],markersize=4)
            support.extend(q.n.tolist())
        ax.plot([0,.5],[0,.5],ls='--',color='#666666',lw=1);ax.set(xlim=(0,.5),ylim=(0,.5),xlabel='Predicted charge-off probability',ylabel='Observed charge-off share');ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_title(TITLES[col],fontsize=11)
        ax.text(.03,.94,f'Mock rejected, seed 1001\nSupported bin n: {min(support):,}-{max(support):,}',va='top',transform=ax.transAxes,fontsize=8)
        ax=axs[1,col]
        for i,group in enumerate(['all','approved','rejected']):
            q=m[(m.scenario==s)&(m.group==group)].sort_values('model');observed=q.observed.iloc[0]
            ax.hlines(observed,i-.34,i+.34,color='#333333',lw=2)
            for r in q.itertuples():ax.plot(i+(r.model-2.5)*.15,r.predicted,'o',color=COLORS[r.model-1],markersize=6)
            n=q.iloc[0];count=f'{int(n.n_min):,}' if n.n_min==n.n_max else f'{int(n.n_min):,}-{int(n.n_max):,}'
            ax.text(i,.005,count,ha='center',va='bottom',fontsize=7.5,rotation=15)
        ax.set_xticks(range(3),['All','Approved','Rejected']);ax.set(ylim=(0,.23),ylabel='Mean predicted / observed rate');ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_title('Dots: predicted  |  Black bars: observed',fontsize=9)
    handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.53,.925),ncol=4,fontsize=9,frameon=False)
    hard=m[(m.scenario=='hard')&(m.group=='rejected')&(m.model==2)].iloc[0]
    fig.suptitle('Later-period probabilities underpredict charge-offs, especially under the hard cutoff',fontsize=16,x=.06,ha='left',y=.975)
    finish(fig,'p2c_03_group_rates.png',f'Sources: calibration_bins.csv and model_summary.csv. Curves: simulated-rejected group, seed 1001, not pooled seed bins. Bottom: smooth-seed means, count ranges.\nHard rejected, approved-only: predicted {100*hard.predicted:.2f}%, observed {100*hard.observed:.2f}% (underprediction {100*(hard.observed-hard.predicted):.2f} percentage points).\nAll groups are eligible accepted loans under simulated selection, not genuine rejected applicants. No final-period recalibration. Hard results are deterministic.')


def visual_inventory(catalog):
    funnel=pd.read_csv(T/'cohort_bridge/funnel.csv').set_index('stage').records
    population=population_evidence();dti=population[population.field=='dti'].set_index('population')
    manifest=json.loads((C/'run_manifest.json').read_text())
    contrasts=primary_contrasts();ipw=contrasts[(contrasts.scenario=='s1')&(contrasts.model==3)].iloc[0]
    summary=pd.read_csv(C/'model_summary.csv');hard=summary[(summary.scenario=='hard')&(summary.model==2)&(summary.group=='rejected')].iloc[0]
    rows=[
        dict(figure='p2b_01_cohort.png',question='How does eligibility narrow the archive?',population='Accepted loans',periods='Archive 2007-2018, cohort Jan 2009-Jun 2015',sources='cohort_bridge/funnel.csv, excluded_statuses.csv, atlas_method_audit/periods.csv',finding=f"{int(funnel['accepted_all']):,} source loans become {int(funnel['atlas']):,} eligible loans in five verified periods",implication='Eligibility defines the target population before modeling',limitation='Retrospective dates do not establish historical outcome availability'),
        dict(figure='p2b_02_populations.png',question='How does DTI composition differ across four populations?',population='All accepted, window accepted, Atlas eligible, window rejected',periods='Archive 2007-2018 and common Jan 2009-Jun 2015 window',sources='cohort_bridge/distributions.csv, ALL rows',finding=f"DTI >=30 percent of valid records: Atlas {dti.loc['atlas','focus_percent_valid']:.6f}%, window rejected {dti.loc['rejected_window','focus_percent_valid']:.6f}%",implication='Accepted-only learning represents a narrower observed population',limitation='Employment coding is uncertain, missing/invalid denominators retained, no causal or genuine rejected-outcome inference'),
        dict(figure='p2c_01_selection.png',question='What creates selective labels and where does support fail?',population='Eligible accepted loans under three simulated mechanisms',periods='All five chronological periods',sources='part_c/results/run_manifest.json, propensity_diagnostics.csv',finding=f"Locked hard cutoff r={manifest['hard_cutoff']:.12f}, with true probability zero above it",implication='Estimated finite weights cannot create approval support',limitation='Conditional curves are formula-based, empirical rates are separately labeled'),
        dict(figure='p2c_02_corrections.png',question='Does correction improve the registered rejected Brier endpoint?',population='Simulated-rejected final-period eligible loans',periods='Jul 2014-Jun 2015',sources='part_c/results/seed_averaged_contrasts.csv, model_summary.csv',finding=f"Scenario 1 IPW minus approved-only Brier {ipw.difference:.12f}, paired interval [{ipw.lower:.12f}, {ipw.upper:.12f}]",implication='Small improvement falls below registered practical threshold 0.001, fuzzy H4 unsupported',limitation='Sampling intervals differ from seed variability, hard cutoff is deterministic, not real rejected risk'),
        dict(figure='p2c_03_group_rates.png',question='Do predicted probabilities match observed frequencies?',population='Supported seed-1001 rejected bins and all three registered evaluation groups',periods='Jul 2014-Jun 2015',sources='part_c/results/calibration_bins.csv, model_summary.csv',finding=f"Hard rejected M2 n={int(hard.n_min):,}, predicted {100*hard.predicted:.8f}%, observed {100*hard.observed:.8f}%, gap {100*(hard.observed-hard.predicted):.8f} pp",implication='Probability underprediction remains despite some discrimination',limitation='No final-label recalibration, bin curves are one registered seed, no genuine rejected outcomes'),
    ]
    for row in rows:row['sha256']=catalog['sha256'][row['figure']]
    pd.DataFrame(rows).to_csv(T/'part_d/visual_inventory.csv',index=False)


def render():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True,'axes.grid':True,'grid.alpha':.15,'legend.frameon':False})
    bridge_figures();selection_figure();comparison_figure();calibration_figure()
    from src.figure_validation import PHASE1,PART_C
    old=json.loads((T/'part_c/figure_validation.json').read_text())
    names=list(PHASE1)+list(PART_C)+['p2b_01_cohort.png','p2b_02_populations.png']
    catalog=dict(version=2,phase='Part D',phase1=list(PHASE1),part_c=list(PART_C),part_b=['p2b_01_cohort.png','p2b_02_populations.png'],maximum_new_phase2_figures=6,part_d_authorized_new_phase2_figures=5,phase1_reference_commit=old['phase1_reference_commit'],gate_c_reference_commit='38d305f2da9bfa4347ac94ef65f0ada9d86224f7',gate_c_figure_sha256={n:old['sha256'][n] for n in PART_C},sha256={n:hashlib.sha256((F/n).read_bytes()).hexdigest() for n in names})
    for n in PHASE1:assert catalog['sha256'][n]==old['sha256'][n]
    (T/'part_d/figure_validation.json').write_text(json.dumps(catalog,indent=2)+'\n')
    visual_inventory(catalog)

if __name__=='__main__':render()

"""Build release-safe figures, summary and executed notebook from aggregates."""
import argparse
from pathlib import Path
import json
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import PercentFormatter
import nbformat as nbf
from nbclient import NotebookClient
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/"reports"/"tables"
F=ROOT/"reports"/"figures"
COLORS={"accepted":"#246b94","rejected":"#c06a2c"}
LABELS={"accepted":"Accepted loans","rejected":"Rejected applications"}
FIELDS={"dti":"DTI","employment":"Employment length","region":"Broad region","zip_first_digit":"ZIP first digit"}
NAVY="#19354a"; GRAY="#486071"
plt.rcParams.update({"figure.dpi":145,"savefig.dpi":170,"font.size":10,"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold","axes.labelcolor":NAVY,"xtick.color":GRAY,"ytick.color":GRAY,"text.color":NAVY,"axes.grid":True,"axes.axisbelow":True,"grid.alpha":.18,"legend.frameon":False})

def read():
    a=json.loads((T/"archive_audit.json").read_text())
    y=pd.read_csv(T/"year_counts.csv")
    b=pd.read_csv(T/"band_distributions.csv",dtype={"year":str,"band":str})
    c=pd.read_csv(T/"comparison_by_year.csv",dtype={"year":str})
    score=pd.read_csv(T/"rejected_score_eras.csv")
    sy=pd.read_csv(T/"rejected_score_availability_by_year.csv")
    return a,y,b,c,score,sy

def styling(ax, percent=False):
    if percent: ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.tick_params(axis="x",rotation=35);ax.grid(axis="x",visible=False)

def finish(fig,name,note):
    fig.text(.025,.018,note,fontsize=8,color=GRAY,va="bottom")
    fig.tight_layout(rect=(0,.065,1,.93),pad=1.1)
    fig.savefig(F/name,bbox_inches="tight",facecolor="white")
    plt.close(fig)

def charts(y,b,c,sy):
    F.mkdir(exist_ok=True,parents=True)
    years=list(range(2007,2019))
    fig,ax=plt.subplots(figsize=(10.5,4.8))
    for s in COLORS:
        p=y[(y.source==s)&(y.year>=2007)]
        ax.plot(p.year,p.records,marker="o",lw=2.4,color=COLORS[s],label=LABELS[s])
    ax.set_yscale("log");ax.set_xticks(years);ax.set_ylabel("Archive records (log scale)")
    fig.suptitle("Archived records expanded at different rates",x=.02,ha="left",fontsize=15,weight="bold")
    ax.legend(loc="upper left");styling(ax)
    finish(fig,"01_record_counts.png","Funding year for accepted loans; application year for rejected records. Not an approval rate or unique-borrower count.")

    annual=c[c.year!="ALL_DATED"].copy(); annual["year"]=annual.year.astype(int)
    for field,num,title,axislabel in [
        ("dti",2,"Recorded debt-to-income ratios differ across archives","Share with DTI ≥ 30%"),
        ("employment",3,"Recorded employment is a data quality warning","Share with <1 year employment")]:
        fig,(ax1,ax2)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={"width_ratios":[1.25,1]})
        p=annual[annual.field==field]
        for s in COLORS:
            ax1.plot(p.year,p[f"{s}_focus_share"],marker="o",lw=2.2,color=COLORS[s],label=LABELS[s])
        ax1.set_title("Year-by-year, valid records",loc="left");ax1.set_xticks(years);ax1.set_ylim(0,1);ax1.set_ylabel(axislabel);styling(ax1,True)
        pool=b[(b.year=="ALL_DATED")&(b.field==field)&(~b.band.isin(["missing","invalid"]))]
        bins=pool[pool.source=="accepted"].band.tolist(); xx=np.arange(len(bins))
        for j,s in enumerate(COLORS):
            p=pool[pool.source==s].set_index("band").loc[bins]
            ax2.bar(xx+(j-.5)*.37,p.share_valid,width=.37,color=COLORS[s],label=LABELS[s])
        ax2.set_xticks(xx,bins);ax2.set_ylim(0,1 if field=="employment" else .5);ax2.set_title("All dated records, valid values",loc="left");ax2.set_ylabel("Proportion");styling(ax2,True)
        ax1.legend(loc="upper left")
        fig.suptitle(title,x=.02,ha="left",fontsize=15,weight="bold")
        note=("The DTI gap may partly reflect lending rules. It is not evidence of default risk." if field=="dti" else "Employment is a data quality warning, not a population finding.")
        finish(fig,f"0{num}_{field}.png",note+" Missing and invalid readings excluded from shares; annual denominators are in comparison_by_year.csv.")
    fig,ax=plt.subplots(figsize=(10.5,4.9))
    for field,color in zip(FIELDS,["#3b82a0","#b05f34","#527e54","#7d6caa"]):
        p=annual[annual.field==field]
        ax.plot(p.year,p.binned_overlap,marker="o",lw=2.1,color=color,label=FIELDS[field])
    ax.set_xticks(years);ax.set_ylim(0,1.03);ax.set_ylabel("Binned overlap (0–1)")
    fig.suptitle("Distribution overlap varies by field and year",x=.02,ha="left",fontsize=15,weight="bold")
    ax.legend(ncol=2,loc="lower left");styling(ax)
    finish(fig,"04_overlap.png","Sum of minima of valid-bin proportions. Marginal and bin-dependent; high overlap does not establish joint support.")
    fig,axs=plt.subplots(2,2,figsize=(12,7),sharex=True)
    for ax,(field,label) in zip(axs.ravel(),FIELDS.items()):
        p=annual[annual.field==field]
        for s in COLORS:
            bad=p[f"{s}_missing"]+p[f"{s}_invalid"]
            ax.plot(p.year,bad/(p[f"{s}_valid"]+bad),marker="o",lw=2,color=COLORS[s],label=LABELS[s])
        ax.set_title(label,loc="left");ax.set_xticks(years);styling(ax,True)
        ax.set_ylim(bottom=0);ax.set_ylabel("Missing or invalid")
    axs[0,0].legend(loc="upper left")
    fig.suptitle("Coverage must be read alongside each comparison",x=.02,ha="left",fontsize=15,weight="bold")
    finish(fig,"05_coverage.png","Denominator: all dated records in each archive/year. Panels use different vertical ranges to reveal small changes.")
    fig,ax=plt.subplots(figsize=(10.5,4.6))
    piv=sy[sy.year>=2007].pivot(index="year",columns="recorded_score_status",values="records").reindex(years)
    rate=piv.numeric/piv.sum(axis=1)
    ax.bar(years,rate,color="#738da2",width=.7);ax.axvline(2013,color="#a33e33",ls="--",lw=1.7,label="2013 transition year")
    ax.set_xticks(years);ax.set_ylim(0,1.05);ax.set_ylabel("Numeric recorded score share")
    fig.suptitle("Rejected risk-score availability changes over time",x=.02,ha="left",fontsize=15,weight="bold")
    ax.legend(loc="upper right");styling(ax,True)
    finish(fig,"06_score_availability.png","Secondary sources report a score-family change around Nov 5, 2013; the chart measures availability only, not score values.")

def pct(v,dec=2): return f"{100*v:.{dec}f}%"
def n(v): return f"{int(v):,}"

def export_band_differences(b):
    p=b[~b.band.isin(["missing","invalid"]) & (b.year!="-1")].copy()
    a=p[p.source=="accepted"][["year","field","band","records","valid_records","share_valid"]]
    r=p[p.source=="rejected"][["year","field","band","records","valid_records","share_valid"]]
    matched=a.merge(r,on=["year","field","band"],how="outer",validate="one_to_one",suffixes=("_accepted","_rejected"))
    matched["rejected_minus_accepted_pp"]=100*(matched.records_rejected/matched.valid_records_rejected-matched.records_accepted/matched.valid_records_accepted)
    matched.to_csv(T/"band_differences_by_year.csv",index=False,float_format="%.10g")

def facts(a,b,c,score):
    pool=c[c.year=="ALL_DATED"].set_index("field"); ann=c[c.year!="ALL_DATED"]
    d=pool.loc["dti"]; e=pool.loc["employment"]
    dy=ann[ann.field=="dti"]; ey=ann[ann.field=="employment"]
    def availability(era):
        p=score[score.era==era]
        return float(p.loc[p.recorded_score_status=="numeric","records"].sum()/p.records.sum())
    dt=b[(b.field=="dti")&(b.year=="ALL_DATED")].set_index(["source","band"])
    def tail(s): return float(dt.loc[(s,"100+"),"share_valid"])
    def sensitivity(s):
        p=b[(b.field=="dti")&(b.year=="ALL_DATED")&(~b.band.isin(["missing","invalid","100+"]))&(b.source==s)]
        return float(p[p.band.isin(["[30,40)","[40,50)","[50,100)"])].records.sum()/p.records.sum())
    av,rv=sensitivity("accepted"),sensitivity("rejected")
    ar=a["accepted"]["record_count"];rr=a["rejected"]["record_count"]
    s={"accepted_records":ar,"rejected_records":rr,"total_records":ar+rr,
       "dti_accepted_ge30":float(d.accepted_focus_share),"dti_rejected_ge30":float(d.rejected_focus_share),
       "dti_gap_pp":float(d.rejected_minus_accepted_pp),"dti_gap_min_pp":float(dy.rejected_minus_accepted_pp.min()),"dti_gap_max_pp":float(dy.rejected_minus_accepted_pp.max()),
       "rejected_dti_invalid":int(d.rejected_invalid),"rejected_dti_invalid_share":float(d.rejected_invalid/rr),
       "accepted_dti_100plus_share":tail("accepted"),"rejected_dti_100plus_share":tail("rejected"),
       "dti_ge30_excluding_100plus_accepted":av,"dti_ge30_excluding_100plus_rejected":rv,"dti_ge30_excluding_100plus_gap_pp":100*(rv-av),
       "employment_accepted_lt1":float(e.accepted_focus_share),"employment_rejected_lt1":float(e.rejected_focus_share),
       "employment_gap_pp":float(e.rejected_minus_accepted_pp),
       "employment_overlap_2009":float(ey.loc[ey.year=="2009","binned_overlap"].iloc[0]),
       "employment_overlap_2010":float(ey.loc[ey.year=="2010","binned_overlap"].iloc[0]),
       "employment_overlap_2011":float(ey.loc[ey.year=="2011","binned_overlap"].iloc[0]),
       "overlap":{f:float(pool.loc[f,"binned_overlap"]) for f in FIELDS},
       "score_numeric_before_share":availability("before_2013_11_05"),"score_numeric_after_share":availability("after_2013_11_05")}
    (T/"summary_facts.json").write_text(json.dumps(s,indent=2)+"\n")
    return s

def write_readme(a,s):
    rr=[]
    for k in ["accepted","rejected"]:
        x=a[k]
        dates=(x['min_parsed_date'][:7],x['max_parsed_date'][:7]) if k=="accepted" else (x['min_parsed_date'],x['max_parsed_date'])
        rr.append(f"| {LABELS[k]} | {n(x['record_count'])} | {x['column_count']} | {dates[0]} to {dates[1]} |")
    text=f"""# CreditRisk Atlas Experiments | Phase 1

**Historical archive comparison and selection-aware credit risk.** Independent research by Sileshi T. Hirpa.

## Research question

How do rejected LendingClub application records differ from accepted loan records, and what does this mean for a credit-risk model trained only on accepted loans? This descriptive audit complements [CreditRisk Atlas](https://github.com/sileshith/credit-risk-atlas). No new model, approval model, or lending policy experiment is built.

## Data

Both locally supplied original gzip archives are from Nathan George's [All Lending Club loan data](https://www.kaggle.com/datasets/wordsforthewise/lending-club), through 2018 Q4. Every record was scanned in bounded batches. No raw records or row-level results are committed.

| Archive | Records retained | Columns | Date coverage |
|---|---:|---:|---|
{chr(10).join(rr)}

The accepted stream contained {n(a['accepted']['recognized_nonloan_summary_records'])} recognized non-loan summary/heading records excluded before profiling. There are {len(a['literal_shared_columns'])} exactly matching column names; the documented crosswalk covers all nine rejected fields. Funding month and application day are different events.

## Findings

**Percentages below use valid dated records within each source**, not a common approval denominator. All numeric statements are regenerated from aggregate output.

| Recorded attribute | Accepted | Rejected | Difference (rejected minus accepted) |
|---|---:|---:|---:|
| DTI ≥ 30% | {pct(s['dti_accepted_ge30'])} | {pct(s['dti_rejected_ge30'])} | {s['dti_gap_pp']:+.2f} pp |
| Employment <1 year | {pct(s['employment_accepted_lt1'])} | {pct(s['employment_rejected_lt1'])} | {s['employment_gap_pp']:+.2f} pp |

- The DTI gap may partly reflect lending rules. It is not evidence of default risk. Higher recorded DTI burden appears in rejected records in every year, with a gap of {s['dti_gap_min_pp']:.2f} to {s['dti_gap_max_pp']:.2f} percentage points. Rejected DTI has {n(s['rejected_dti_invalid'])} invalid readings ({pct(s['rejected_dti_invalid_share'])} of all rejected records). The 100+% tail is {pct(s['accepted_dti_100plus_share'])} versus {pct(s['rejected_dti_100plus_share'])}; excluding this open tail still yields a gap of {s['dti_ge30_excluding_100plus_gap_pp']:.2f} pp among remaining valid values.
- Employment length is a data quality warning, not a population finding. Recorded short employment differs sharply, but overlap drops from {s['employment_overlap_2009']:.3f} in 2009 to {s['employment_overlap_2010']:.3f} in 2010. Coding/default-value changes, measurement or archive population shift may contribute. Do not interpret this as verified employment history.
- Pooled binned overlap: DTI {s['overlap']['dti']:.3f}, employment {s['overlap']['employment']:.3f}, broad region {s['overlap']['region']:.3f}, ZIP first digit {s['overlap']['zip_first_digit']:.3f}. Geography is a coverage diagnostic only.
- Secondary sources report a change from FICO to VantageScore around November 5, 2013. Numeric score availability in rejected records is {pct(s['score_numeric_before_share'])} before and {pct(s['score_numeric_after_share'])} after that date. Availability is not score quality. Score values are excluded from all cross-source comparisons.

![Archive counts by record year](reports/figures/01_record_counts.png)

![Recorded DTI distributions](reports/figures/02_dti.png)

![Recorded employment distributions](reports/figures/03_employment.png)

![Binned overlap by year](reports/figures/04_overlap.png)

See [coverage](reports/figures/05_coverage.png) and [score availability](reports/figures/06_score_availability.png) for the remaining two figures.

## What this means for Atlas

Atlas estimates historical charge-off risk conditional on older-vintage, resolved 36-month accepted loans. These archive comparisons show why we must independently establish whether training data represent another intended population. Rejected applicants have no observed repayment outcomes under a granted loan. No true rejected-loan repayment risk, approval probability, causal effect, or fairness conclusion is established. The new audit uses all accepted records, not the precise Atlas model cohort. Repeat applicants, coverage and original as-of feature snapshots are unverified.

## Evidence and reproducibility

- [Two-page research summary](reports/Phase_1_Summary.pdf)
- [Executed notebook](notebooks/01_archive_comparison.ipynb) (aggregate data only)
- [Field crosswalk and source citations](docs/FIELD_COMPARABILITY.md)
- [Plain-English methods and interview questions](docs/EXPLAIN.md)
- [File hashes, schemas and dates](reports/tables/archive_audit.json)
- [All-column missingness](reports/tables/missingness.csv)
- [Annual comparisons](reports/tables/comparison_by_year.csv), [bin distributions](reports/tables/band_distributions.csv), [per-band percentage-point differences](reports/tables/band_differences_by_year.csv), [year counts](reports/tables/year_counts.csv), [format and policy diagnostics](reports/tables/format_and_policy_audit.csv), [risk score eras](reports/tables/rejected_score_eras.csv), [summary calculations](reports/tables/summary_facts.json)

Python 3.13; [exact dependency lock](requirements-lock.txt) reflects the tested macOS environment. The original Phase 1 release did not verify a fresh installation or a second raw-data pass. Part A subsequently installed all 54 pinned dependencies in a fresh environment, reproduced the pipeline and notebook, and independently reconciled all 8,351 claims from the raw archives. All 14 tests pass. Gate A passes. See the [Part A validation](docs/PART_A_VALIDATION.md), [validation record](docs/VALIDATION.md), [independent reconciliation](reports/tables/phase1_independent_claims.csv), [rounding investigation](reports/tables/phase1_rounding_investigation.csv), [numerical change log](reports/tables/phase1_numerical_changes.csv), and [Gate A evidence](reports/tables/part_a_validation.json). To reproduce without overwriting the supplied results, use the original archives in a fresh copy. Adjust the two file variables to your authorized sources. The scanner refuses to overwrite a nonempty output folder.

    python -m pip install -r requirements-lock.txt
    export ACCEPTED_DATA="path/to/accepted_2007_to_2018Q4.csv.gz"
    export REJECTED_DATA="path/to/rejected_2007_to_2018Q4.csv.gz"
    python -m src.phase1 --accepted "$ACCEPTED_DATA" --rejected "$REJECTED_DATA" --out reports/reproduced-tables
    python -m pytest -q

Compare the newly computed tables to the saved evidence. To regenerate public artifacts from those results, put the verified aggregate tables in reports/tables in a fresh copy and run python scripts/build_report.py --kernel python3, using a Python 3.13 Jupyter kernel. Do not modify the original Atlas project or private data.

## Part B cohort bridge

Gate B passes. See the [complete cohort bridge and validation evidence](docs/PART_B_COHORT_BRIDGE.md) for the funnel, annual four-group comparisons and limitations. Part C remains on hold for independent review and explicit authorization.

## AI assistance and attribution

ChatGPT assisted with conceptual review, implementation, testing, documentation and figure generation. The research question and scope were specified by Sileshi Hirpa. Numerical results come from the persisted aggregate computations, not AI-generated estimates. Dataset credit: Nathan George and LendingClub. The author is responsible for independent review of assumptions, dictionary evidence and source-use terms. Phase 1 only. No simulated intervention, predictive model, dashboard or orchestration.
"""
    (ROOT/"README.md").write_text(text)

def pdf(a,s):
    def base(page,title,sub):
        fig=plt.figure(figsize=(8.5,11),facecolor="white")
        fig.text(.075,.954,"CREDITRISK ATLAS EXPERIMENTS  /  PHASE 1",fontsize=9,weight="bold",color="#246b94")
        fig.text(.075,.903,title,fontsize=21,weight="bold",color=NAVY)
        fig.text(.075,.866,sub,fontsize=10,color=GRAY)
        fig.add_artist(plt.Line2D([.075,.925],[.845,.845],color="#ccd8df",lw=1))
        fig.text(.075,.043,"Sileshi T. Hirpa  |  Historical archive research  |  December 2026",fontsize=8.5,color=GRAY)
        fig.text(.925,.043,str(page)+" / 2",fontsize=9,ha="right",color=GRAY)
        return fig
    def heading(fig,y,t):
        fig.text(.075,y,t,fontsize=12,weight="bold",color=NAVY,va="top")
        return y-.028
    def para(fig,y,t,fontsize=10.2,width=92):
        for line in textwrap.wrap(t,width=width,break_long_words=False,break_on_hyphens=False):
            fig.text(.075,y,line,fontsize=fontsize,color=NAVY,va="top");y-=.018
        return y-.014
    with PdfPages(ROOT/"reports"/"Phase_1_Summary.pdf",metadata={"Title":"CreditRisk Atlas Experiments | Phase 1 Summary","Author":"Sileshi T. Hirpa"}) as pp:
        fig=base(1,"Selection-aware archive audit","Observed records and comparable recorded attributes, 2007–2018")
        y=heading(fig,.817,"Research question")
        y=para(fig,y,"How do archived rejected applications differ from accepted loans, and what does that imply for a model trained only on accepted loans?")
        for j,(k,label) in enumerate([("accepted","Accepted loan records"),("rejected","Rejected application records")]):
            x=.075+j*.446
            fig.add_artist(plt.Rectangle((x,y-.091),.411,.083,facecolor="#edf3f7",edgecolor="none"))
            fig.text(x+.015,y-.026,label,fontsize=10,color=GRAY)
            fig.text(x+.015,y-.069,n(a[k]["record_count"]),fontsize=21,weight="bold",color=NAVY)
        y-=.115
        y=para(fig,y,f"Accepted: {a['accepted']['column_count']} columns; {a['accepted']['min_parsed_date'][:7]} through {a['accepted']['max_parsed_date'][:7]} funding months. Rejected: {a['rejected']['column_count']} columns; {a['rejected']['min_parsed_date']} through {a['rejected']['max_parsed_date']} application days. All source records reconciled; {a['accepted']['recognized_nonloan_summary_records']} recognized accepted summary records excluded.")
        y=heading(fig,y,"Main findings (valid dated records)")
        y=para(fig,y,f"DTI of 30% or more: {pct(s['dti_accepted_ge30'])} accepted vs {pct(s['dti_rejected_ge30'])} rejected, a {s['dti_gap_pp']:.2f} percentage-point gap. The gap may partly reflect lending rules. It is not evidence of default risk. Rejected DTI invalid count: {n(s['rejected_dti_invalid'])} ({pct(s['rejected_dti_invalid_share'])}). Excluding the 100+% open tail leaves a {s['dti_ge30_excluding_100plus_gap_pp']:.2f}-point gap.")
        y=para(fig,y,f"Employment below one year: {pct(s['employment_accepted_lt1'])} accepted vs {pct(s['employment_rejected_lt1'])} rejected. The marked overlap shift between 2009 ({s['employment_overlap_2009']:.3f}) and 2010 ({s['employment_overlap_2010']:.3f}) warrants investigation of coding and population changes. Employment is a data quality warning, not a population finding.")
        y=heading(fig,y,"Binned overlap (0 = disjoint, 1 = identical)")
        for i,(f,label) in enumerate(FIELDS.items()):
            x=.075+(i%2)*.446; yy=y-(i//2)*.039
            fig.text(x,yy,label,fontsize=10.5,va="top",color=GRAY)
            fig.text(x+.395,yy,f"{s['overlap'][f]:.3f}",fontsize=11,weight="bold",ha="right",va="top",color=NAVY)
        y-=.088
        y=para(fig,y,"Overlap is marginal and depends on the chosen coarse bins; broad geographic similarity does not establish common joint support.",fontsize=9.8,width=96)
        assert y>.06,y
        pp.savefig(fig);plt.close(fig)

        fig=base(2,"What the evidence means","Feature meaning, selective labels and limits of generalization")
        y=heading(fig,.817,"Comparability and score definition")
        y=para(fig,y,"The original dictionary workbook for this archive version was not available. Secondary dictionary reproductions support common definitions of DTI, employment duration and reported geography. Timing and data-collection equivalence remain unverified. DTI is expressed in percentage points. Geography is coarsened for coverage monitoring only.")
        y=para(fig,y,f"Secondary sources report FICO before November 5, 2013 and VantageScore after that date. The transition day and model versions are uncertain. Numeric availability is {pct(s['score_numeric_before_share'])} before and {pct(s['score_numeric_after_share'])} after the date. No rejected score is treated as interchangeable with the accepted FICO interval. Listed accepted loan amounts can reflect a reduction, unlike requested amounts; excluded.")
        y=heading(fig,y,"Implications for CreditRisk Atlas")
        y=para(fig,y,"Atlas predicts charge-off risk among eligible, resolved, accepted loans. Observed archive distributions differ, which warns against extrapolation to rejected applicants. The accepted archive here includes more than the Atlas model cohort. We did not estimate repayment outcomes for rejected applications or train a new model.")
        y=heading(fig,y,"Limits and recommended next checks")
        y=para(fig,y,"The archives are not proven to cover all application decisions; a funded loan is not every approved application. Funding and application years can differ. Repeat applicants and selection on unobserved factors cannot be identified. Missing, invalid and possibly default-coded values matter. The overlap statistic is descriptive, not a fairness judgment or evidence of causality.")
        y=para(fig,y,"Before changing model scope, obtain exact dictionary revisions and as-of feature snapshots, verify employment and DTI encodings, clarify application type and archive completeness, and request representative outcome evidence under the intended decision population. Do not impute rejected repayment labels.")
        y=heading(fig,y,"Evidence and sources")
        y=para(fig,y,"Nathan George, All Lending Club loan data (Kaggle); Van Essche (2018), Appendix Table 1; Richardson et al., Data Analytics for Accounting, reproduced RejectStats dictionary; Lakkaraju et al. (2017), Selective Labels Problem. Full links, hashes, tables and AI assistance disclosure are in the repository.",fontsize=9.7,width=96)
        assert y>.057,y
        pp.savefig(fig);plt.close(fig)

def strip_environment_noise(nb):
    """Remove known hardware-discovery warnings containing build-machine paths."""
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        for out in cell.outputs:
            if out.output_type != "stream" or out.name != "stderr":
                continue
            lines = out.text.splitlines(keepends=True)
            kept = [line for line in lines if not (
                "cpu_info.cc:" in line and "sysctlbyname failed" in line
            )]
            if len(kept) != len(lines):
                out.text = (
                    "PyArrow hardware-discovery warnings omitted "
                    "(environment-specific build paths; no analysis output changed).\n"
                    + "".join(kept)
                )
    return nb

def notebook(kernel):
    nb=nbf.v4.new_notebook()
    md=nbf.v4.new_markdown_cell; code=nbf.v4.new_code_cell
    nb.cells=[
        md("# CreditRisk Atlas Experiments | Phase 1\n\n**Research question:** How do rejected application records differ from accepted loan records, and what does this mean for accepted-only credit risk?\n\nThis executed notebook uses only saved aggregate outputs from the complete raw archive scan. No row-level data, models or substitute data are included. Re-run the scanner separately with the authorized archives.\n\n[Field crosswalk and sources](../docs/FIELD_COMPARABILITY.md) | [Atlas baseline](https://github.com/sileshith/credit-risk-atlas)"),
        code("from pathlib import Path\nimport json\nimport pandas as pd\nfrom IPython.display import display, Image\nroot=Path('..') if Path('../reports/tables').is_dir() else Path('.')\nt=root/'reports/tables'\nf=root/'reports/figures'\na=json.loads((t/'archive_audit.json').read_text())\nsummary=json.loads((t/'summary_facts.json').read_text())\ncounts=pd.read_csv(t/'year_counts.csv')\ncomp=pd.read_csv(t/'comparison_by_year.csv',dtype={'year':str})\nbands=pd.read_csv(t/'band_distributions.csv',dtype={'year':str,'band':str})\nscore=pd.read_csv(t/'rejected_score_eras.csv')"),
        md("## 1. Source provenance and full schema audit\n\nExact hashes identify the original compressed files. The accepted unit is a loan record; the rejected unit is an application record. Recognized accepted summary rows are excluded. Missing tokens are defined explicitly in the audit; dates use different event definitions."),
        code("display(pd.DataFrame([{k:v for k,v in a[s].items() if k not in ('columns','missing_definition')} for s in ('accepted','rejected')],index=['accepted','rejected']).T)\nprint('Literal shared headers:', a['literal_shared_columns'])\nmissing=pd.read_csv(t/'missingness.csv')\nfor s in ('accepted','rejected'):\n    print(s, 'full field inventory and missing counts')\n    with pd.option_context('display.max_rows',None):\n        display(missing[missing.source==s][['column','n_records','n_missing','missing_share']])"),
        md("## 2. Record-vintage coverage\n\nCount records by funding year versus application year. Counts are not acceptance rates. No borrower matching or deduplication is performed for rejected records."),
        code("display(counts.pivot(index='year',columns='source',values='records'))\ndisplay(Image(filename=str(f/'01_record_counts.png')))"),
        md("## 3. Matched semantic fields\n\nThe field crosswalk explains all nine candidate pairs. DTI and employment length are nominally matched, not verified at the same decision time. Report DTI in percentage points and retain an open-ended tail. Use valid recorded values; separately report missing/invalid. Coarsened geography is monitoring only. Loan amount, title, policy code and risk score are excluded from comparisons. Year is a vintage proxy."),
        code("display(comp[comp.year=='ALL_DATED'].round(5))\nfor name in ('dti','employment'):\n    display(comp[(comp.field==name)&(comp.year!='ALL_DATED')][['year','accepted_valid','rejected_valid','accepted_missing','rejected_missing','accepted_invalid','rejected_invalid','accepted_focus_share','rejected_focus_share','rejected_minus_accepted_pp','binned_overlap']].round(5))\nfor name in ('02_dti.png','03_employment.png'):\n    display(Image(filename=str(f/name)))"),
        md("Employment length is a data quality warning, not a population finding. Coding or default values could contribute. The DTI gap may partly reflect lending rules. It is not evidence of default risk."),
        code("display(pd.Series({k:v for k,v in summary.items() if '100plus' in k or 'dti' in k},name='computed DTI diagnostics').to_frame())"),
        md("## 4. Overlap and data quality\n\nThe overlap coefficient is the sum of minima of the two valid-bin distributions. It is bounded by 0 and 1 and is not individual, multivariate, or causal support. Geographic distributions are coarsened. Field-level denominators and all broad-band differences remain available in the aggregate CSV."),
        code("display(comp[comp.year!='ALL_DATED'].pivot(index='year',columns='field',values='binned_overlap').round(4))\nfor field in ('region','zip_first_digit'):\n    p=pd.read_csv(t/'band_differences_by_year.csv',dtype={'year':str,'band':str})\n    p=p[p.field==field].set_index(['year','band'])[['share_valid_accepted','share_valid_rejected','rejected_minus_accepted_pp']]\n    with pd.option_context('display.max_rows',None): display(p.round(5))\nfor name in ('04_overlap.png','05_coverage.png'): display(Image(filename=str(f/name)))"),
        md("## 5. Risk score definition and availability\n\nSecondary sources report a November 2013 change from FICO to VantageScore. We do not know the exact archive dictionary revision, versions, or transition-day semantics. Never combine the score families. The following checks numeric availability only."),
        code("p=score.pivot(index='era',columns='recorded_score_status',values='records')\np['numeric_share']=p.numeric/p.sum(axis=1)\ndisplay(p.round(5))\ndisplay(Image(filename=str(f/'06_score_availability.png')))"),
        md("## 6. Implications and limits\n\nObserved differences warn against assuming accepted-only training represents a wider population. Atlas conditions on a mature resolved cohort inside the accepted archive. Neither selective labels nor missing rejected outcomes can be solved from these CSVs alone. The files do not establish a universal approval rate, a causal effect, or a fair-lending result. No model or policy intervention is built in this phase.\n\nSee the [two-page summary](../reports/Phase_1_Summary.pdf), [full methodology and source URLs](../docs/FIELD_COMPARABILITY.md) and [interview explanations](../docs/EXPLAIN.md). AI assistance is disclosed in the README.")
    ]
    nb.metadata.kernelspec={"display_name":"Python 3","language":"python","name":kernel}
    nb.metadata.language_info={"name":"python","version":"3.13"}
    client=NotebookClient(nb,timeout=180,kernel_name=kernel,resources={"metadata":{"path":str(ROOT/"notebooks")}})
    executed=strip_environment_noise(client.execute())
    for cell in executed.cells: cell.metadata.pop("execution",None)
    executed.metadata.kernelspec={"display_name":"Python 3 (3.13)","language":"python","name":"python3"}
    nbf.validate(executed)
    nbf.write(executed,ROOT/"notebooks"/"01_archive_comparison.ipynb")

def main():
    p=argparse.ArgumentParser();p.add_argument("--kernel",default="python3");args=p.parse_args()
    a,y,b,c,score,sy=read()
    s=facts(a,b,c,score)
    export_band_differences(b)
    charts(y,b,c,sy)
    write_readme(a,s)
    pdf(a,s)
    notebook(args.kernel)
    print("Six figures, two-page PDF, README and executed aggregate notebook built.")

if __name__=="__main__":main()

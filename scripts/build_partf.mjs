// Reporting only. No raw records, predictions or fitted models are opened.
import fs from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const ROOT=process.cwd();
const SKILL=process.env.PRESENTATION_SKILL_DIR;
if(!SKILL || !process.env.RUNTIME_NODE_MODULES) throw Error('Set presentation skill and bundled runtime paths');
const {Presentation,PresentationFile}=await import(pathToFileURL(path.join(process.env.RUNTIME_NODE_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs')).href).catch(async()=>await import(pathToFileURL(path.join(process.env.RUNTIME_NODE_MODULES,'@oai/artifact-tool')).href));
const {makeSpeakerNotesParagraphs,applyPresentationChartFont,finalizePresentation,resolvePresentationFont}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(pathToFileURL(path.join(SKILL,'container_tools/native_layout_slots.mjs')).href);
const D=JSON.parse(await fs.readFile('reports/tables/part_f/content.json','utf8'));
const C={ink:'#17324D',teal:'#087F8C',blue:'#3569A5',orange:'#B45D21',purple:'#74579A',muted:'#526778',grid:'#D7E1E7',paper:'#FFFFFF',pale:'#EDF4F6'};
const family=resolvePresentationFont();
const presentation=Presentation.create({slideSize:{width:1280,height:720}});
presentation.theme.defaultFont=family;
const master=presentation.masters.add('Research body');
const layout=presentation.layouts.add('Research finding');layout.setParentLayoutId(master.id);
const title=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:{left:52,top:35,width:1170,height:57},style:{typeface:family,fontSize:'30pt',color:C.ink,bold:true,insets:0}});
const subtitle=defineLayoutSlot(layout,{name:'Subtitle',type:'subtitle',index:1,position:{left:54,top:105,width:1170,height:55},style:{typeface:family,fontSize:'17pt',color:C.muted,insets:0}});
addSlideNumber(master,{position:{left:1200,top:678,width:28,height:20},style:{typeface:family,fontSize:'10pt',color:C.muted,insets:0}});
const pages=[];const chartSources={};let charts=0;
function text(s,name,t,x,y,w,h,size=18,color=C.ink,bold=false){const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});a.text=t;a.text.style={typeface:family,fontSize:`${size}pt`,color,bold,insets:0,verticalAlignment:'top'};return a;}
function box(s,name,x,y,w,h,fill=C.pale){return s.shapes.add({name,geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0}});}
function line(s,name,x,y,w,h,color=C.grid,width=1){return s.shapes.add({name,geometry:'line',position:{left:x,top:y,width:w,height:h},line:{style:'solid',fill:color,width}});}
function page(t,sub,source){const s=presentation.slides.add({layoutId:layout.id});s.background.fill=C.paper;fillLayoutSlot(s,title,t);fillLayoutSlot(s,subtitle,sub);text(s,'Sources footer',source,54,669,1110,32,10,C.muted);pages.push(s);return s;}
function notes(s,cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources});}
const labels=['All-loan benchmark','Approved only','Estimated IPW','Fuzzy augmentation'];
const sn=['Visible features','Hidden FICO','Hard cutoff'];
function chart(s,type,config,source){for(const series of config.series??[]){for(const key of ['values','xValues'])if(series[key])series[key]=series[key].map(v=>v===null?null:Number(v.toPrecision(12)));}if(type==='scatter')for(const series of config.series??[])series.smooth=false;const ch=s.charts.add(type,{chartFill:C.paper,plotAreaFill:C.paper,chartLine:{style:'solid',fill:'none',width:0},plotAreaLine:{style:'solid',fill:'none',width:0},...config});applyPresentationChartFont(ch,{typeface:family});++charts;if(type==='scatter')chartSources[`ppt/slides/charts/chart${charts}.xml`]=source;return ch;}
const axis={textStyle:{typeface:family,fontSize:'12pt',color:C.muted},line:{style:'solid',fill:C.grid,width:1},majorGridlines:{style:'solid',fill:C.grid,width:1}};

// Slide one combines the required title and the explicitly requested findings.
{
const s=page('CreditRisk Atlas Experiments','Mapping population selection, credit risk and uncertainty in lending decisions.','Source: CreditRisk Atlas Experiments, preregistered design and independently verified results');
text(s,'Author','Sileshi T. Hirpa',55,173,900,32,18,C.teal,true);
text(s,'Research question','Do standard corrections help\nwhen approval hides outcomes?',55,242,1100,100,30,C.ink,true);
line(s,'Finding separator',55,376,1160,0);
text(s,'Principal answer','Weighting helped slightly.\nFuzzy added no observed outcomes.',55,407,1120,92,25,C.ink);
text(s,'Decision implication','Validate calibration.',55,544,1110,70,21,C.teal,true);
notes(s,[
'This project asks whether a credit scorecard can learn about people whose repayment outcomes an approval decision hides. I first checked the source archives and independently reconstructed the original Atlas cohort. I then simulated selection among loans that LendingClub had already approved. That makes the hidden outcomes available for evaluation while keeping them away from restricted model development.',
'Estimated inverse probability weighting produced small improvements in probability accuracy. Those improvements stayed below the registered practical threshold. Fuzzy augmentation did not support the registered improvement hypothesis. A deterministic cutoff exposed a more basic problem: weighting cannot create evidence in a region where nobody can receive approval. These findings motivate careful validation of support and calibration. They do not establish real rejected-applicant risk or business savings.'
],['docs/PHASE2_PLAN.md, hypotheses and approval mechanisms','reports/tables/part_c/results/hypotheses.csv','docs/REFERENCES.md, verified methodology references']);
}
{
const s=page('Approval decisions determine which outcomes we observe','Selective labels limit what a scorecard can learn about the wider applicant population','Source: Lakkaraju and others, The Selective Labels Problem, and Atlas data audit');
const blocks=[['Applications',60,290],['Approved loans',500,205],['Rejected applications',500,430]];
blocks.forEach(([label,x,y],i)=>{box(s,'Population block '+i,x,y,340,100,i===2?'#F7EEE8':C.pale);text(s,'Population label '+i,label,x+18,y+32,310,40,21,C.ink,true);});
line(s,'Application fork input',400,340,50,0,C.teal,3);line(s,'Application fork',450,255,0,225,C.muted,2);line(s,'Approved branch',450,255,50,0,C.teal,3);line(s,'Rejected branch',450,480,50,0,C.orange,3);
text(s,'Observed branch','Repayment outcomes\ncan be recorded',900,213,310,95,23,C.teal,true);
text(s,'Missing branch','Repayment outcomes\nare absent from the archive',900,435,310,130,23,C.orange,true);
text(s,'Simulation boundary','Our experiment hides accepted-loan outcomes during development, then opens final outcomes after model lock.',60,587,1130,69,21);
notes(s,[
'Selective labels means that an earlier decision determines whose outcome becomes visible. For lending, an approved loan can generate a repayment history. A rejected application in these archives has no observed repayment outcome. Comparing the observed approved borrowers with rejected applicants therefore cannot tell us what those rejected applicants would have repaid.',
'The diagram separates the real missing-outcome problem from our experiment. Every experimental record comes from an accepted loan. We simulate an approval decision and hide selected outcomes during development. The isolated ingestion process can read final status to establish eligibility and maintain a private outcome vault. Restricted scorecards cannot access hidden outcomes. We open final evaluation labels only after a global development lock. The simulation helps test methods under explicit assumptions, but it cannot replace genuine evidence about rejected applicants.'
],['docs/PART_C_ACCESS_CLARIFICATION.md','docs/ATLAS_METHOD_AUDIT.md, historical outcome availability limitations','https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf']);
}
{
const s=page('Eligibility narrows the archive to a chronological cohort','Resolved loans with the registered term and issue window define the analytical population','Source: Independently verified cohort funnel, split membership and Part D reproduction');
text(s,'Funnel schematic','Schematic flow. Box widths do not represent counts.',55,165,480,23,12,C.muted);
const stages=['Accepted records kept','Issue window','36-month term','Canonical final status'];
for(let i=0;i<4;i++){const y=190+i*97;box(s,'Funnel step '+i,55,y,460-i*33,76,i===3?'#D7EBEC':C.pale);text(s,'Funnel label '+i,stages[i],70,y+10,310,25,16);text(s,'Funnel count '+i,D.funnel[i],70,y+38,310,31,22,C.teal,true);}
text(s,'Status exclusions',`${D.excluded} noncanonical or unresolved statuses excluded`,55,593,470,48,14,C.muted);
for(let i=0;i<5;i++){const p=D.periods[i],y=183+i*87;line(s,'Period rule '+i,570,y+74,650,0);text(s,'Period name '+i,p.label,570,y,200,26,19,C.ink,true);text(s,'Period dates '+i,p.dates,570,y+29,340,26,16,C.muted);text(s,'Period count '+i,p.n,1080,y,140,30,21,C.teal,true);text(s,'Period purpose '+i,p.purpose,920,y+34,300,28,15,C.muted);}
notes(s,[
'The funnel prevents us from treating the entire archive as the modeling population. It starts with retained accepted-loan records, applies the issue window and term restriction, then keeps the documented canonical final statuses. The resulting cohort exactly matches original Atlas membership. The rejected archive remains outside experimental model fitting.',
'The periods run forward in issue time. Training alone fits preprocessing and model coefficients in this experiment. Tuning chooses regularization. Calibration fits the probability adjustment. The policy period supplies frozen diagnostics rather than another selection opportunity. Final evaluation compares locked models. This differs from the original Atlas final refit, which combined training and tuning. Chronological separation helps reveal changes over time, but historical feature availability and outcome maturity remain incompletely verified. The evaluation period has already appeared in Atlas reports, so it is not newly untouched.'
],['reports/tables/cohort_bridge/funnel.csv','reports/tables/atlas_method_audit/periods.csv','docs/PHASE2_PLAN.md, chronological access boundaries','notebooks/02_cohort_bridge.ipynb']);
}
{
const s=page('The Atlas cohort represents a narrower DTI population','Share with debt-to-income ratio at least 30%, among valid recorded DTI values','Source: Cohort bridge, original Phase 1 bins and independently reproduced counts');
chart(s,'bar',{position:{left:42,top:185,width:800,height:375},categories:D.population.map(x=>x.label),series:[{name:'DTI at least 30%',values:D.population.map(x=>x.value),valuesFormatCode:'0.00%',fill:C.teal}],hasLegend:false,barOptions:{direction:'bar',grouping:'clustered',gapWidth:70},xAxis:{...axis},yAxis:{...axis,min:0,max:.35,numberFormatCode:'0%'},dataLabels:{showValue:true,showCategoryName:false,showSeriesName:false,showLegendKey:false,numberFormatCode:'0.00%',numberFormatSourceLinked:false,position:'outEnd',textStyle:{fontSize:'16pt',color:C.ink}}},'Cohort bridge distributions.csv, year ALL, dti. Sum original bands at least 30, divide by valid records. All available dates for all accepted, Jan 2009 to Jun 2015 for other populations.');
text(s,'Interpretation heading','Different boundaries,\ndifferent composition',880,209,330,70,24,C.ink,true);
text(s,'Interpretation','The date window and eligibility rules each narrow the observed population.\n\nEmployment differences are a coding and data-quality warning.',880,316,330,185,19,C.muted);
const den=D.population.map(p=>`${p.label}: valid ${p.valid} of ${p.n}`).join('\n');
text(s,'Denominators',den,55,564,1140,76,12,C.muted);
notes(s,[
'Debt-to-income ratio measures recorded debt payments relative to income. The chart preserves the original bins and valid-value denominators. All accepted loans cover the complete archive. The other populations share the cohort issue window, although rejected applications use application dates rather than funding dates.',
'The Atlas share is lower than the wider accepted population and the corresponding rejected-application population. These are descriptive differences. Eligibility and lending policy can influence the composition, and the data do not establish a causal explanation or rejected-applicant default risk. Missing and invalid DTI observations stay in the total counts but outside the valid-value denominator. The rejected file has no comparable loan term. Employment differences warrant particular caution because recorded categories and coding conventions differ. A loan record and an application are different units, so archive counts cannot yield a real approval rate.'
],['reports/tables/cohort_bridge/distributions.csv, year ALL and field dti','notebooks/02_cohort_bridge.ipynb, DTI comparison and missingness','docs/FIELD_COMPARABILITY.md']);
}
{
const s=page('Selection rules test observable and hidden information','Frozen training rules generate mock approvals. Scorecards exclude hidden FICO features','Source: Preregistered formulas, locked selection parameters and leakage-tested implementation');
const x=[...Array.from({length:61},(_,i)=>-3+i/10),D.params.cutoff,D.params.cutoff+1e-8].sort((a,b)=>a-b),expit=z=>1/(1+Math.exp(-z));
const series=[{name:'Visible features',values:x.map(r=>.05+.9*expit(D.params.a1-r)),line:{style:'solid',fill:C.teal,width:3}},{name:'Hidden FICO z = -1',values:x.map(r=>.05+.9*expit(D.params.a2-r-.75)),line:{style:'solid',fill:C.orange,width:2}},{name:'Hidden FICO z = +1',values:x.map(r=>.05+.9*expit(D.params.a2-r+.75)),line:{style:'solid',fill:C.blue,width:2}},{name:'Hard cutoff',xValues:[-3,D.params.cutoff,D.params.cutoff,3],values:[1,1,0,0],line:{style:'solid',fill:C.purple,width:2}},{name:'Lower smooth bound',values:x.map(()=>.05),line:{style:'solid',fill:C.grid,width:1}},{name:'Upper smooth bound',values:x.map(()=>.95),line:{style:'solid',fill:C.grid,width:1}}].map(q=>({...q,xValues:q.xValues??x,smooth:false,marker:{symbol:'none'},valuesFormatCode:'0%'}));
chart(s,'scatter',{position:{left:45,top:181,width:690,height:365},series,hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:'12pt'}},scatterOptions:{style:'line'},xAxis:{...axis,min:-3,max:3,title:'Observable risk index'},yAxis:{...axis,min:0,max:1,numberFormatCode:'0%',title:'Mock approval probability'}},'docs/PHASE2_PLAN.md and run_manifest.json, frozen selection_intercepts and hard_cutoff. Conditional formula curves, not empirical rates.');
text(s,'Four scorecards heading','Same WoE logistic family',790,190,420,35,23,C.ink,true);
const methods=['All-loan benchmark: all labels','Approved only: available labels','Estimated IPW: reweighted labels','Fuzzy: predicted fractional labels'];
methods.forEach((m,i)=>{text(s,'Method '+i,m,790,249+i*63,420,53,18,i===2?C.teal:C.ink);});
text(s,'Mechanism parameters',`Smooth bounds ${D.lower}% to ${D.upper}%. Training cutoff ${D.cutoff}. Curves are formula-derived.`,55,540,1160,24,12,C.muted);
 text(s,'Support warning','Smooth rules retain a chance of approval. Beyond the hard cutoff, true approval probability is zero.',55,565,1160,65,21,C.orange,true);
notes(s,[
'The horizontal axis is an observable risk index fixed before evaluation. The smooth scenarios preserve probability support. The hidden-information scenario also uses standardized FICO in its selection rule, while both the scorecard and estimated propensity model remain blind to it. These curves come from formulas and locked training parameters. They are conditional curves rather than empirical approval rates.',
'All scorecards use the same Weight of Evidence logistic family. The all-loan benchmark can use labels that a real rejected population would not supply. Approved-only fitting uses the available outcomes. Estimated inverse probability weighting gives more influence to approved observations that were less likely to enter training. Fuzzy augmentation creates good and bad copies using approved-only predictions. Those fractional labels supply no independent observed information. Under a hard cutoff, finite estimated weights cannot recover evidence in the zero-support region.'
],['docs/PHASE2_PLAN.md, exact weights, smooth bounds and training target','reports/tables/part_c/results/run_manifest.json, selection parameters','src/partc/core.py, selection and scorecard estimators','reports/figures/p2c_01_selection.png, validated full selection and support exhibit']);
}
{
const s=page('Weighting gains were practically small','Calibrated Brier difference versus approved-only fitting. Lower is better. Final mock-rejected group','Source: Frozen paired contrasts, seed-averaged results and model/group counts');
const min=-.004,max=.001,plotX=310,plotW=820;
function xp(v){return plotX+(v-min)/(max-min)*plotW;}
text(s,'Column models','Scorecard',56,178,230,30,16,C.muted,true);
for(let j=0;j<3;j++){
 const c=D.comparisons[j],y0=223+j*124;
 text(s,'Scenario '+j,sn[j],55,y0-9,220,30,17,C.ink,true);
 text(s,'Group count '+j,`n = ${c.n[0]}${c.n[0]===c.n[1]?'':' to '+c.n[1]}`,55,y0+24,240,44,12,C.muted);
 for(const m of c.models){const y=y0+(m.model-1)*23;
  text(s,'Scorecard row '+j+' '+m.model,labels[m.model-1],283,y-7,200,22,12,C.muted);
 }
 // Native chart contains full interval geometry as separate editable series.
 const sc=c.models.flatMap(m=>[{name:labels[m.model-1]+' paired interval',xValues:[m.lower,m.upper],values:[5-m.model,5-m.model],line:{style:'solid',fill:[C.ink,C.muted,C.teal,C.orange][m.model-1],width:2},marker:{symbol:'none'}},{name:labels[m.model-1]+' mean',xValues:[m.delta],values:[5-m.model],line:{style:'solid',fill:'none',width:0},marker:{symbol:m.model===2?'square':'circle',size:6,fill:[C.ink,C.muted,C.teal,C.orange][m.model-1]}}]);
 sc.push({name:'Zero reference',xValues:[0,0],values:[.5,4.5],line:{style:'solid',fill:C.muted,width:1},marker:{symbol:'none'}},{name:'Practical threshold',xValues:[-.001,-.001],values:[.5,4.5],line:{style:'solid',fill:C.teal,width:1},marker:{symbol:'none'}});
 chart(s,'scatter',{position:{left:477,top:y0-24,width:360,height:115},series:sc,hasLegend:false,scatterOptions:{style:'lineWithMarkers'},xAxis:{...axis,min,max,visible:j===2,numberFormatCode:'0.000',majorUnit:.002},yAxis:{visible:false,min:.5,max:4.5,majorGridlines:null}},'seed_averaged_contrasts.csv, '+c.scenario+' rejected brier. Model 1 minus 2 reverses saved 2 minus 1, including interval endpoints. Models 3 and 4 minus 2 use saved direction.');
 chart(s,'scatter',{position:{left:853,top:y0-24,width:364,height:115},series:sc.slice(2,8).concat([sc[8]]),hasLegend:false,scatterOptions:{style:'lineWithMarkers'},xAxis:{...axis,min:-.0003,max:.00003,visible:j===2,numberFormatCode:'0.00000',majorUnit:.00015},yAxis:{visible:false,min:.5,max:4.5,majorGridlines:null}},'seed_averaged_contrasts.csv, '+c.scenario+' rejected brier. Magnified models 2 through 4, same saved means and paired intervals. Benchmark excluded only from this explicitly magnified panel.');
}
text(s,'Threshold annotation',`Full scale, practical threshold -${D.threshold}`,490,167,350,30,12,C.teal,true);text(s,'Magnified heading','Magnified correction differences',865,167,340,30,12,C.ink,true);
text(s,'Threshold fraction',`Primary IPW gain: ${D.primary_fraction}% of the practical threshold`,55,573,1155,28,17,C.teal,true);
text(s,'Main interpretation','IPW: small improvement. Fuzzy hypothesis: unsupported.',55,610,1155,35,23,C.ink,true);
text(s,'Uncertainty scope','95% paired intervals, 20 smooth selection seeds, 1,000 paired month-block resamples. Hard cutoff is deterministic.',55,648,1155,23,11,C.muted);
// Numeric companion table remains editable and supplies exact means and bounds.
notes(s,[
'The Brier score is the mean squared error of a probability prediction. Lower values indicate more accurate probabilities. Each comparison uses the same evaluation observations and paired resampling, so differences isolate the comparison more precisely than unrelated intervals would. The benchmark comparison reverses the saved approved-only-minus-benchmark contrast, including both interval endpoints.',
'Estimated weighting improves the primary endpoint in the smooth scenarios, but the gains are much smaller than the registered practical threshold. Fuzzy augmentation does not support its registered improvement hypothesis. Its predicted fractional outcomes add no independent observed label information, and matching frozen maps and regularization have a stationary-solution property. Sampling intervals differ from variation across selection seeds. The hard-cutoff results are a deterministic diagnostic, with repeated accounting rows rather than independent selections. Improvements there cannot establish reliable extrapolation into the region without approval support.'
],['reports/tables/part_c/results/seed_averaged_contrasts.csv, rejected calibrated brier','reports/tables/part_c/results/model_summary.csv, rejected n_min and n_max','docs/PHASE2_PLAN.md, practical threshold and paired issue-month bootstrap','reports/figures/p2c_02_corrections.png, validated full and magnified comparison']);
}
{
const s=page('Approved-only probabilities underpredicted charge-off','Predicted and observed charge-off rates among final-period mock-rejected loans','Source: Frozen calibrated model summaries and registered evaluation groups');
chart(s,'bar',{position:{left:48,top:190,width:790,height:365},categories:sn,series:[{name:'Predicted, approved-only',values:D.rates.map(r=>r.predicted),valuesFormatCode:'0.00%',fill:C.blue},{name:'Observed charge-off',values:D.rates.map(r=>r.observed),valuesFormatCode:'0.00%',fill:C.orange}],hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:'13pt'}},barOptions:{direction:'column',grouping:'clustered',gapWidth:95},xAxis:{...axis},yAxis:{...axis,min:0,max:.22,numberFormatCode:'0%'},dataLabels:{showValue:true,showCategoryName:false,showSeriesName:false,showLegendKey:false,numberFormatCode:'0.00%',numberFormatSourceLinked:false,position:'outEnd',textStyle:{fontSize:'14pt'}}},'model_summary.csv, model 2, rejected group. Smooth scenarios use means across selection seeds. Hard cutoff is deterministic.');
text(s,'Calibration gap',`${D.gap} pp`,890,220,310,70,40,C.orange,true);
text(s,'Calibration gap meaning','Hard-cutoff underprediction',890,296,310,65,21,C.ink,true);
text(s,'Lending implication','Monitor probability accuracy\nand support by segment.',890,396,310,95,22,C.teal,true);
text(s,'Calibration populations',D.comparisons.map((c,j)=>`${sn[j]}: n = ${c.n[0]===c.n[1]?c.n[0]:c.n.join(' to ')}`).join('   '),55,573,1160,45,12,C.muted);
text(s,'Interpretation boundary','Retrospective resolved-loan charge-off. Simulated rejection. Previously reported evaluation period.',55,631,1160,28,14,C.muted);
notes(s,[
'Discrimination and calibration answer different questions. A score can rank borrowers reasonably while assigning probabilities that are systematically too low. Here the chart compares mean calibrated predictions with observed charge-off rates for mock-rejected accepted loans. It preserves the final evaluation population and does not fit a new calibration rule to those outcomes.',
'The deterministic cutoff has the largest displayed underprediction. A lender could use this type of diagnostic to monitor calibration by segment and ask whether the development population supplies enough support. The experiment does not identify real rejected-applicant risk, a fixed-horizon default probability, business savings or causal policy benefits. Historical feature timing and outcome availability remain incompletely verified. Different loans cannot reliably identify repeat borrowers. The final period has already been reported. These limitations require genuinely prospective outcome evidence before an operational interpretation.'
],['reports/tables/part_c/results/model_summary.csv, model 2 and rejected group','reports/tables/part_c/results/calibration_bins.csv, supported diagnostic bins','reports/figures/p2c_03_group_rates.png, validated full calibration and group exhibit','docs/ATLAS_METHOD_AUDIT.md, limitations']);
}
{
const s=page('Validate prospectively before using the findings in policy','The next study needs documented decision-time information and independently observed outcomes','Source: Atlas methodology audit, preregistered limitations and verified experiment');
const steps=[['Establish outcome access','Document whose outcomes can be observed and which populations remain unsupported.'],['Verify historical timing','Confirm feature availability, outcome maturity and repeat-borrower handling.'],['Lock a prospective evaluation','Prespecify calibration and practical criteria before observing new evaluation outcomes.'],['Assess policy value','Evaluate policy costs, governance and fairness with appropriate data and approvals.']];
steps.forEach(([h,b],i)=>{let y=194+i*100;line(s,'Next step rule '+i,55,y+78,1158,0);text(s,'Next step heading '+i,h,55,y,390,40,23,C.ink,true);text(s,'Next step detail '+i,b,484,y,720,67,21,C.muted);});
text(s,'Scope disclosure','Independent research with disclosed AI assistance. No FICO affiliation or production-readiness claim.',55,620,1150,30,14,C.teal);
notes(s,[
'The appropriate next step is stronger evidence rather than a claim that reject inference solves the missing-label problem. A prospective study should document decision-time features and outcome access before development begins. It should identify where approval support exists and where conclusions depend on extrapolation. Any broader outcome collection needs appropriate authorization and governance.',
'The design should preserve a locked evaluation and assess calibration under future population change. It should also address repeat borrowers and verify that historical outcomes were available when development would have occurred. Statistical accuracy alone cannot demonstrate economic value. A separate policy analysis would require costs, constraints and governance that this experiment does not estimate. I would describe the project as a reproducible investigation of selection bias with honest negative findings. AI assistance supported coding and drafting, with checks and independent reviews. The project has no FICO affiliation.'
],['docs/ATLAS_METHOD_AUDIT.md, ranked gaps and recommended fixes','docs/VALIDATION.md, verified results and remaining limitations','docs/REFERENCES.md, primary methodological sources']);
}

const build=path.join(ROOT,'private/part_f_build');await fs.mkdir(build,{recursive:true});
const candidate=path.join(build,'candidate.pptx');await(await PresentationFile.exportPptx(presentation)).save(candidate);
execFileSync(process.env.RUNTIME_PYTHON,['scripts/style_partf_workbooks.py',candidate,family]);
await fs.writeFile(path.join(build,'chart_sources.json'),JSON.stringify(chartSources,null,2));
const finalPath=path.join(build,'validated',`deck-${Date.now()}.pptx`);await fs.mkdir(path.dirname(finalPath),{recursive:true});
await finalizePresentation({workspaceDir:build,candidatePath:candidate,finalPath,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),explicitTotalSlideCount:8,layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--cover-role','cover','--approved-heading-slide','1'],fontPolicy:{basis:'design',families:[family]},requiredNativeChartOwnerSlides:[4,5,6,7],requiredNativeTableOwnerSlides:[],materializeLiteralChartWorkbooks:true,chartSources,requiredVerbatimHeadings:[{slide:1,text:'Mapping population selection, credit risk and uncertainty in lending decisions.'}],verifyArtifactToolImport:true,receiptPath:path.join(build,path.basename(finalPath)+'.validation.json')});
await fs.copyFile(finalPath,path.resolve(ROOT,process.env.PART_F_OUTPUT??'reports/Executive_Walkthrough.pptx'));
await fs.copyFile(path.join(build,path.basename(finalPath)+'.validation.json'),path.join(build,'finalization-latest.json'));
await fs.writeFile(path.join(build,'authoring.json'),JSON.stringify({slides:8,font:family,charts,notes:pages.map(s=>String(s.speakerNotes.text))}));
console.log('Created eight-slide editable presentation');

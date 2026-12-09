import csv,json,statistics
from pathlib import Path
p=Path(__file__).parent
r=list(csv.DictReader((p/'three_loops_archived.csv').open()))
for x in r:
    for k in ('episodes','first_attempt_pass','accepted'):x[k]=int(x[k])
def cohort(name,keep):
    a=[x for x in r if keep(x)];s={k:sum(x[k] for x in a) for k in ('episodes','first_attempt_pass','accepted')};s.update(name=name,first_rate=s['first_attempt_pass']/s['episodes'],final_rate=s['accepted']/s['episodes']);return s
v=[cohort('All natural',lambda x:x['cohort']!='starved'),cohort('Natural excluding traj-4',lambda x:x['cohort'] not in ('starved','v2')),cohort('Haiku pre-v2, excluding initial build',lambda x:x['cohort']=='Haiku pre-v2'),cohort('Starved',lambda x:x['cohort']=='starved')]
costs={'No memory':[.586,.430,.305,.452,.259,.273],'Placebo':[.226,.493,.463],'Raw summaries':[.309,.429,.197],'Dreamed':[.121,.139,.361],'Map only':[.374,.078,.154],'Poisoned':[.248,.075,.081]}
base=statistics.mean(costs['No memory']);ratios={k:statistics.mean(vals)/base for k,vals in costs.items()};ratios['Dream family pooled']=statistics.mean(costs['Dreamed']+costs['Map only']+costs['Poisoned'])/base
geo=statistics.geometric_mean(costs['No memory']); geometric={k:statistics.geometric_mean(vals)/geo for k,vals in costs.items()};geometric['Dream family pooled']=statistics.geometric_mean(costs['Dreamed']+costs['Map only']+costs['Poisoned'])/geo
out={'cohorts':v,'m18_costs':costs,'m18_mean_ratios':ratios,'m18_geometric_ratios':geometric,'source':'archived by_run and phase1 aggregates, see SOURCES.md'}
(p/'reanalysis.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

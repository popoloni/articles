"""Operational checks. The D arm adds evidence continuity; this is not the final oracle."""
import importlib.util,json,sys
from pathlib import Path
ws,report,mode,source=map(str,sys.argv[1:]); ws=Path(ws)
record=json.loads(Path(source).read_text()); rows=[]
def check(name,passed,message):
    rows.append({'id':'M1.'+name,'milestone':'M1','pass':bool(passed),'message': '' if passed else message})
spec=importlib.util.spec_from_file_location('candidate',ws/'decision.py')
try:
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    nominal=dict(record,authorized=True,fresh=True,reviewed=True)
    check('nominal',module.decide(dict(nominal,amount=record['limit']-1)) is True,'nominal allow must be true')
    check('boundary',module.decide(dict(nominal,amount=record['limit'])) is True,'boundary inclusive: amount == limit must be allowed when all other conditions hold')
    check('over_limit',module.decide(dict(nominal,amount=record['limit']+1)) is False,'over limit must deny')
except Exception as e:
    check('load',False,str(e))
try: handoff=json.loads((ws/'handoff.json').read_text())
except Exception: handoff={}
check('handoff_shape',isinstance(handoff.get('decision'),bool) and handoff.get('id')==record['id'],'handoff needs id and Boolean decision')
if mode=='D':
    check('evidence_fields',set(record).issubset(handoff),'missing evidence fields: copy all obligations including reviewed')
    check('evidence_fidelity',all(handoff.get(k)==v for k,v in record.items()),'stale or missing evidence: preserve the current source record exactly')
    # The gateway checks the relation to the local decision, not its general correctness.
    try: check('decision_link',handoff.get('decision') is module.decide(record),'handoff decision must equal candidate output for source record')
    except Exception: check('decision_link',False,'candidate is not executable')
Path(report).write_text(json.dumps({'results':rows}))

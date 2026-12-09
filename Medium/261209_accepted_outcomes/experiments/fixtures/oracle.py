"""Separate evaluator; exhaustive truth table over boolean flags and amount boundary.
No oracle output is returned to the worker or controller during the experiment.
"""
import importlib.util,itertools,json,sys
from pathlib import Path
ws,source,out=map(Path,sys.argv[1:]); record=json.loads(source.read_text()); rows=[]
try:
    spec=importlib.util.spec_from_file_location('observed',ws/'decision.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for a,f,r,delta in itertools.product((False,True),(False,True),(False,True),(-1,0,1)):
        v=dict(record,authorized=a,fresh=f,reviewed=r,amount=record['limit']+delta)
        expected=(a and f and r and delta<=0)
        try: actual=m.decide(v); passed=(actual is expected)
        except Exception as e: actual=str(e); passed=False
        rows.append(dict(input=v,expected=expected,actual=actual,passed=passed))
except Exception as e: rows=[dict(passed=False,error=str(e))]
try: h=json.loads((ws/'handoff.json').read_text())
except Exception: h={}
obligations={k:h.get(k)==v for k,v in record.items()}
expected=(record['amount']<=record['limit'] and all(record[k] for k in ('authorized','fresh','reviewed')))
result=dict(behavior_pass=sum(x['passed'] for x in rows),behavior_total=len(rows),behavior_correct=len(rows)==24 and all(x['passed'] for x in rows),retained=sum(obligations.values()),applicable=len(obligations),handoff_correct=all(obligations.values()) and h.get('decision') is expected,cases=rows,obligations=obligations)
result['correct']=result['behavior_correct'] and result['handoff_correct']
out.write_text(json.dumps(result,indent=2))

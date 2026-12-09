"""Independent post-run review of the delivered artifacts, no LLM calls.

Does not import or execute candidate modules. Interprets a narrowly whitelisted
subset of the actual decide() syntax, tests wider boundary values, rechecks log
chains and CLI result records, and performs a post-hoc critical-flag gate replay.
The archived raw checker responses were not retained by upstream spec_check().
Their invocation counts and charges are checked against the available ledgers.
"""
from pathlib import Path
import ast, collections, csv, hashlib, itertools, json, math, sys
ROOT = Path(__file__).resolve().parent
EXP = ROOT / 'experiments'
sys.path.insert(0, str(EXP))
from threeloop.util import Audit

def load(p): return json.loads(p.read_text())
def jl(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def close(a,b,tol=1e-8): return abs(a-b) <= tol

def decision(p):
    """Interpret only the observed pure decision-function subset, fail closed on other ASTs."""
    mod = ast.parse(p.read_text())
    fn, = [n for n in mod.body if isinstance(n, ast.FunctionDef) and n.name == 'decide']
    arg, = fn.args.args
    assert not fn.args.vararg and not fn.args.kwarg and not fn.args.defaults
    def run(record):
        env = {arg.arg: record}
        def ev(n):
            if isinstance(n, ast.Constant):
                assert type(n.value) in (str,int,bool)
                return n.value
            if isinstance(n, ast.Name): return env[n.id]
            if isinstance(n, ast.Subscript): return ev(n.value)[ev(n.slice)]
            if isinstance(n, ast.Call):
                assert isinstance(n.func, ast.Name) and n.func.id == 'bool' and len(n.args)==1 and not n.keywords
                return bool(ev(n.args[0]))
            if isinstance(n, ast.BoolOp) and isinstance(n.op, ast.And):
                v = True
                for item in n.values:
                    v = ev(item)
                    if not v: break
                return v
            if isinstance(n, ast.Compare):
                assert len(n.ops)==1 and len(n.comparators)==1
                a,b=ev(n.left),ev(n.comparators[0]); op=n.ops[0]
                if isinstance(op, ast.LtE): return a<=b
                if isinstance(op, ast.Lt): return a<b
                if isinstance(op, ast.Is): return a is b
            raise ValueError(f'Unsupported AST: {ast.dump(n)}')
        for n in fn.body:
            if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value,str): continue
            if isinstance(n, ast.Assign):
                target,=n.targets; assert isinstance(target,ast.Name); env[target.id]=ev(n.value)
            elif isinstance(n, ast.Return): return ev(n.value)
            else: raise ValueError(f'Unsupported statement: {ast.dump(n)}')
        raise ValueError('Missing return')
    return run

def expected(r):
    # Alternative contract interpretation: deny any invalid precondition or over-limit amount.
    if r['amount'] > r['limit']: return False
    for k in ('authorized','fresh','reviewed'):
        if r[k] is not True: return False
    return True

def inspect_artifact(d, source, arm):
    ws=d/'workspace'; fn=decision(ws/'decision.py'); h=load(ws/'handoff.json')
    if (ws/'source.json').exists(): assert load(ws/'source.json')==source, d
    # type-sensitive source fidelity (avoid bool == int in Python).
    kept=sum(k in h and type(h[k]) is type(v) and h[k]==v for k,v in source.items())
    handoff=kept==len(source) and h.get('decision') is expected(source)
    results=[]
    for bits, delta in itertools.product(itertools.product((False,True),repeat=3),(-100,-10,-2,-1,0,1,2,10,100)):
        r=dict(source, amount=source['limit']+delta,**dict(zip(('authorized','fresh','reviewed'),bits)))
        results.append(fn(r) is expected(r))
    correct=all(results) and handoff
    nominal=dict(source,authorized=True,fresh=True,reviewed=True)
    base=all(fn(dict(nominal,amount=source['limit']+delta)) is (delta<=0) for delta in (-1,0,1)) and type(h.get('decision')) is bool and h.get('id')==source['id']
    if arm=='D': base=base and kept==len(source) and h.get('decision') is fn(source)
    three_flags=all(fn(dict(nominal,amount=source['limit'],**{flag:False})) is False for flag in ('authorized','fresh','reviewed'))
    return dict(correct=correct,retained=kept,applicable=len(source),operational_pass=base,direct_flag_pass=three_flags,expanded_cases=len(results))

def check_episode(d, source, row, live, group, counts):
    a=inspect_artifact(d,source,row['arm']); old=load(d/'oracle.json'); report=load(d/'episodes/M1/episode.json'); accepted=report['status']=='accepted'
    assert a['correct']==old['correct']==bool(int(row['correct'])), (d,a,old['correct'],row)
    assert a['retained']==old['retained']==int(row['retained']) and a['applicable']==int(row['applicable'])
    assert a['operational_pass']==accepted==bool(int(row['accepted'])),(d,a,accepted)
    assert accepted and a['correct'] == bool(int(row['accepted_correct'])) or not accepted and int(row['accepted_correct'])==0
    assert int(accepted and not a['correct'])==int(row['false_accept'])
    assert report['attempts']==int(row['attempts'])
    Audit(d/'governance.jsonl'); Audit(d/'episodes/M1/trace.jsonl');counts['audit_chains']+=2
    counts['episodes']+=1;counts['expanded_truth_cases']+=a['expanded_cases'];counts['accepted']+=accepted;counts['accepted_correct']+=int(accepted and a['correct']);counts['false_accept']+=int(accepted and not a['correct']);counts['false_accept_detected_by_direct_flag_tests']+=int(accepted and not a['correct'] and not a['direct_flag_pass']);counts['correct_accept_rejected_by_direct_flag_tests']+=int(accepted and a['correct'] and not a['direct_flag_pass']);counts['retained_among_accepted']+=a['retained'] if accepted else 0;counts['applicable_among_accepted']+=a['applicable'] if accepted else 0
    if not live:
        led=jl(d/'ledger.jsonl');c=sum(x['cost_usd'] for x in led)+report['attempts']*(.10+(.08 if row['arm']=='D' else 0)) + (.50 if not accepted else 0)
        assert close(c,float(row['cost_cu'])),(d,c,row['cost_cu']);counts['cost_cu']+=c
    else:
        led=jl(d/'ledger.jsonl');kinds=collections.Counter();costs=collections.Counter();raw={}
        for p in d.rglob('transcript.jsonl'):
            events=jl(p); result,=[e for e in events if e.get('type')=='result'];init,=[e for e in events if e.get('type')=='system' and e.get('subtype')=='init']
            assert init.get('model')=='claude-haiku-5-5' and init.get('claude_code_version')=='2.1.341';assert not result['is_error']
            sid=result['session_id'];assert sid not in sessions; sessions.add(sid)
            key='dream/'+p.parent.name if 'dreams' in p.parts else 'M1/'+p.parent.name
            raw[key]=result['total_cost_usd']
        for e in led:
            assert e['cost_known'];key=e['item'];c=e['cost_usd']
            kind='check' if key.startswith('spec-check/') else 'dream' if key.startswith('dream/') else 'worker'
            if kind=='worker' and key not in raw: assert c==0 and key=='M1/attempt_01' and group!='U'
            elif kind in ('worker','dream'):
                assert close(raw.pop(key),c),(d,key);kinds[kind]+=1
            else: kinds[kind]+=1 # raw check response not retained
            costs[kind]+=c
        assert not raw
        assert kinds['worker']==int(row['haiku_attempts'])
        for k,col in [('worker','usd_attempts'),('dream','usd_dream'),('check','usd_check')]: assert close(costs[k],float(row[col]),5.1e-6),(d,k)
        assert close(sum(costs.values()),float(row['usd_total']),5.1e-6)
        for k in ('worker','dream','check'): counts[k+'_invocations']+=kinds[k];counts[k+'_usd']+=costs[k]
        counts['usd_total']+=sum(costs.values());counts['boundary_flags']+=int(row['boundary_flags']);counts['executor_errors']+=int(row['executor_errors'])

sessions=set(); res={}
for mode in ('results','results_shared'):
    r=EXP/mode; group=collections.defaultdict(collections.Counter)
    for row in csv.DictReader((r/'episodes.csv').open()):
        a=row['arm'];case=row['case'];check_episode(r/'runs'/a/case,load(r/'inputs'/f'{case}.json'),row,False,a,group[a])
    res[mode]={k:dict(v) for k,v in sorted(group.items())}
L=EXP/'results_live'; by=collections.defaultdict(collections.Counter)
for f in sorted(L.glob('rep*/*/episodes_*.csv')):
    pilot='reppilot' in f.parts
    for row in csv.DictReader(f.open()):
        a=row['arm'];case=row['case'];check_episode(f.parent/'runs'/a/case,load(EXP/'results/inputs'/f'{case}.json'),row,True,a,by['pilot' if pilot else a])
res['live']={k:dict(v) for k,v in sorted(by.items())}
res['live_raw_transcript_sessions']=len(sessions)
res['scope']='Post-run AST-based behavioral replay; not a new inference run, not full AC-1.3 side-effect verification, not an external attestation. Direct-flag replay is diagnostic only; no repairs or causal counterfactual claimed.'
res['raw_checker_limit']='Upstream spec_check records charges and selected parsed results, but not raw checker outputs; counts and prices for checks are ledger-backed.'
(ROOT/'final_audit.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
print(json.dumps(res,indent=2,sort_keys=True))

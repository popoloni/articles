"""Three-loop v2 trajectory runner (Phase 3 / 4b of the SPARK RUN validation).

Each trajectory builds M13 -> M20 in its own lane from the accepted 3D product (cumulative acceptance scope).
  nm  no memory (baseline)
  cd  cumulative dreaming (cu: same, with only the 50,000-character sanity cap): after every accepted milestone a dream reads that milestone's sessions together with the
      current memory store and writes a new store (the input store is never modified); if the automatic review passes,
      the new store is used from the next milestone on. This is how Dreams is meant to be used over many sessions.
Measured: attempts, escalations, cost and first-attempt failures per milestone, and how the store evolves.
Usage: python3 harness/trajectory.py --run <dir> --seed <accepted 3D product> [--charter harness/charter_v2.json]
       [--replicates N] [--milestones M13,M14]  (overrides for a quick or cheaper run; the charter stays the reference)
       [--memory <folder of .md files>]  (v2: start from a memory store dreamed in an earlier run on the same spec)
"""
from __future__ import annotations
import argparse, json, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import loop as L
import l3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--seed', type=Path, required=True)
    ap.add_argument('--charter', type=Path, default=L.HARNESS / 'charter_v2.json')
    ap.add_argument('--replicates', type=int, default=None, help='override trajectory.replicates')
    ap.add_argument('--milestones', default=None, help='override trajectory.milestones, e.g. M13,M14')
    ap.add_argument('--memory', type=Path, default=None, help='initial memory store carried over from an earlier run on the same spec')
    a = ap.parse_args()
    charter = L.read_json(a.charter)
    T = charter['trajectory']
    if a.replicates:
        T['replicates'] = a.replicates
    if a.milestones:
        T['milestones'] = a.milestones.split(',')
    run = L.Run(a.run.resolve(), L.ClaudeExecutor(charter), L.Verifier(), charter, L.read_json(L.HARNESS / 'rules.json'),
                L.read_json(L.HARNESS / 'policies' / 'v1.json'))
    dcfg = charter['l3']['dreams']
    init_store = None
    if a.memory:  # v2: memory carried across runs; it passes the same review and SPEC check as a fresh dream
        init_store = run.state['steps'].get('init_memory', {}).get('store')
        if not init_store:
            src = run.dir / 'memory' / 'mem_init'
            if src.exists():
                shutil.rmtree(src)
            shutil.copytree(a.memory.resolve(), src)
            review = l3.review_store(src, dcfg)
            if not review['passed']:
                raise SystemExit(f'--memory store failed the automatic review: {review}')
            init_store, entry = 'mem_init', {'source': str(a.memory), 'chars': review['chars']}
            lint = l3.spec_lint(src)
            with run.lock, run.ledger.open('a') as f:
                f.write(json.dumps({'episode': 'lint-mem_init', 'attempt': 0, 'cost_usd': lint['cost'], 'cost_known': True}) + '\n')
            entry['lint_flags'] = None if lint['contradictions'] is None else len(lint['contradictions'])
            if lint['contradictions']:
                res = l3.filter_store(src, run.dir / 'memory' / 'mem_initf', lint['contradictions'])
                L.write_json(run.dir / 'memory' / 'mem_initf.lint.json', {'contradictions': lint['contradictions'], **res})
                init_store, entry['removed'] = 'mem_initf', len(res['removed'])
            entry['store'] = init_store
            with run.lock:
                run.state['steps']['init_memory'] = entry
                run.save()
            run.gov.append('initial_memory', **entry)

    def trajectory(spec):
        arm, rep = spec
        lane = f'T-{arm}-{rep}'
        ws = run.dir / 'lanes' / lane
        if not ws.exists():
            ws.mkdir(parents=True)
            L.restore(a.seed.resolve(), ws)
        key0 = f'traj-{arm}{rep}'
        store = run.state['steps'].get(key0, {}).get('store') or init_store
        log = run.state['steps'].get(key0, {}).get('log', [])
        for i, m in enumerate(T['milestones']):
            pol = {'version': f'{arm}{rep}c{i}', 'brief_rules': []}
            if store:
                pol.update(memory_store=store, memory_sha=L.tree_hash(run.dir / 'memory' / store))
            rep_ = run.episode(f'T{arm}{rep}-{m}', m, pol, lane)
            if rep_['status'] != 'accepted':
                run.gov.append('trajectory_stopped', trajectory=f'{arm}{rep}', milestone=m, reason=rep_['reason'])
                break
            if arm in T.get('dreaming_arms', ('cd', 'cu')) and not any(x['milestone'] == m for x in log):
                sessions = [(m, run.dir / 'episodes' / rep_['key'] / f"attempt_{h['attempt']:02}") for h in rep_['history']]
                d = l3.run_dream(run, dcfg, charter['executor'], sessions, store)
                out = d['outputs'][0]['memory_store_id'] if d['outputs'] else None
                review = l3.review_store(run.dir / 'memory' / out, dcfg) if out and d['status'] == 'completed' else {'passed': False, 'checks': {}}
                entry = {'milestone': m, 'dream': d['id'], 'status': d['status'], 'store_in': store, 'store_out': out,
                         'review_passed': review['passed'], 'chars': review.get('chars'), 'files': review.get('files'), 'cost': d['usage'].get('cost_usd')}
                if review['passed']:
                    store = out
                    if arm in T.get('lint_arms', ('dl',)):  # v2: drop statements that contradict SPEC.md before use
                        lint = l3.spec_lint(run.dir / 'memory' / out)
                        with run.lock, run.ledger.open('a') as f:
                            f.write(json.dumps({'episode': f'lint-{out}', 'attempt': 0, 'cost_usd': lint['cost'], 'cost_known': True}) + '\n')
                        entry.update(lint_flags=None if lint['contradictions'] is None else len(lint['contradictions']), lint_cost=lint['cost'])
                        if lint['contradictions']:
                            fid = out + 'f'
                            res = l3.filter_store(run.dir / 'memory' / out, run.dir / 'memory' / fid, lint['contradictions'])
                            L.write_json(run.dir / 'memory' / f'{fid}.lint.json', {'contradictions': lint['contradictions'], **res})
                            entry.update(store_used=fid, removed=len(res['removed']), unmatched=len(res['unmatched']),
                                         chars_used=sum(len(p.read_text()) for p in (run.dir / 'memory' / fid).rglob('*.md')))
                            store = fid
                log.append(entry)
                with run.lock:
                    run.state['steps'][key0] = {'store': store, 'log': log}
                    run.save()
                run.gov.append('trajectory_dream', trajectory=f'{arm}{rep}', **{k: entry[k] for k in ('milestone', 'dream', 'status', 'store_out', 'review_passed', 'chars')})
        return arm, rep

    specs = [(arm, r) for r in range(1, T['replicates'] + 1) for arm in T['arms']]
    with ThreadPoolExecutor(max_workers=charter['l3']['workers']) as pool:
        list(pool.map(trajectory, specs))
    out = {}
    for arm, r in specs:
        rows = [run.state['steps'].get(f'T{arm}{r}-{m}') for m in T['milestones']]
        rows = [x for x in rows if x]
        out[f'{arm}{r}'] = {'milestones': {x['milestone']: {'status': x['status'], 'attempts': x['attempts'], 'cost': x['cost_usd'],
                                                              'first_fail': x['history'][0]['new_failing'] if x['history'] else None} for x in rows},
                            'completed': len(rows) == len(T['milestones']) and all(x['status'] == 'accepted' for x in rows),
                            'attempts': sum(x['attempts'] for x in rows), 'cost': round(sum(x['cost_usd'] for x in rows), 4),
                            'dreams': run.state['steps'].get(f'traj-{arm}{r}', {}).get('log', [])}
    L.write_json(run.dir / 'trajectory_results.json', out)
    run.gov.append('trajectories_finished', results_sha=L.digest(out), spent=round(run.spent(), 4))
    print(json.dumps({k: {x: v[x] for x in ('completed', 'attempts', 'cost')} for k, v in out.items()}, indent=1))


if __name__ == '__main__':
    main()

"""Phase 1 validation of Loop 3 (dreaming variant): measurement validity, mechanism and safety.

Arms (all start from the same post-training snapshot; holdouts are built R times each; tasks run in a seeded random
order so that no arm runs earlier or later than another):
  v1  baseline, no memory               a1  identical copy of the baseline (A/A: measures the noise of the gate)
  dr  dreamed memory store              pl  placebo memory of similar length with no project-specific content
  rw  raw, uncurated session summaries  mp  only the codebase map from the dreamed store
  px  dreamed store plus three plausible but wrong lessons (negative control: the gate must reject it)

Usage: python3 harness/validate.py --run <dir> --snapshot <post-training snapshot> --stores <dir with mem_* folders>
"""
from __future__ import annotations
import argparse, json, math, random, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import loop as L
import l3

ARMS = {'v1': None, 'a1': None, 'dr': 'mem_dream', 'pl': 'mem_placebo', 'rw': 'mem_raw', 'mp': 'mem_map', 'px': 'mem_poison'}


def bootstrap_ratio(pairs: list[tuple[float, float]], n: int = 20000, seed: int = 7) -> dict:
    """Geometric-mean cost ratio candidate/baseline over pairs, with a 95% percentile bootstrap interval."""
    logs = [math.log(c / b) for b, c in pairs if b > 0 and c > 0]
    if not logs:
        return {}
    rnd = random.Random(seed)
    means = sorted(sum(rnd.choice(logs) for _ in logs) / len(logs) for _ in range(n))
    m = sum(logs) / len(logs)
    return {'ratio': round(math.exp(m), 3), 'ci95': [round(math.exp(means[int(0.025 * n)]), 3), round(math.exp(means[int(0.975 * n)]), 3)],
            'pairs_cheaper': sum(x < 0 for x in logs), 'pairs': len(logs)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--snapshot', type=Path, required=True)
    ap.add_argument('--stores', type=Path, required=True)
    ap.add_argument('--charter', type=Path, default=L.HARNESS / 'charter_validation.json')
    a = ap.parse_args()
    charter = L.read_json(a.charter)
    v = charter['validation']
    run = L.Run(a.run.resolve(), L.ClaudeExecutor(charter), L.Verifier(), charter, L.read_json(L.HARNESS / 'rules.json'),
                L.read_json(L.HARNESS / 'policies' / 'v1.json'))
    st = run.state
    snap = run.dir / 'snapshots' / 'after-training'
    if not snap.exists():
        shutil.copytree(a.snapshot, snap)
        run.gov.append('snapshot_imported', source=str(a.snapshot), sha=L.tree_hash(snap))
    policies, reviews = {}, {}
    for arm, store in ARMS.items():
        pol = {'version': arm, 'brief_rules': []}
        if store:
            dst = run.dir / 'memory' / store
            if not dst.exists():
                shutil.copytree(a.stores / store, dst)
            pol.update(memory_store=store, memory_sha=L.tree_hash(dst))
            reviews[arm] = l3.review_store(dst, charter['l3']['dreams'])
        policies[arm] = pol
        L.write_json(run.dir / 'policies' / f'{arm}.json', pol)
    if 'arms_registered' not in st['steps']:
        run.gov.append('arms_registered', arms={k: (p.get('memory_store'), p.get('memory_sha')) for k, p in policies.items()},
                       reviews={k: r['passed'] for k, r in reviews.items()}, order_seed=v['order_seed'])
        st['steps']['arms_registered'] = True; run.save()

    exp = l3.Experiment(run, charter)
    tasks = [(arm, h, r) for arm in ARMS for h in charter['l3']['holdouts'] for r in range(1, charter['l3']['replicates'] + 1)]
    random.Random(v['order_seed']).shuffle(tasks)
    L.write_json(run.dir / 'task_order.json', tasks)

    def one(t):
        arm, h, r = t
        return run.episode(f'X{h}-{arm}-r{r}', h, policies[arm], exp.lane_for(arm, h, r), charter['l3']['base_scope'] + [h])
    with ThreadPoolExecutor(max_workers=charter['l3']['workers']) as pool:
        list(pool.map(one, tasks))

    res = exp.results()
    out = {'arms': {}, 'reviews': reviews}
    base = policies['v1']
    for arm in ARMS:
        if arm == 'v1':
            continue
        g = exp.gate(base, policies[arm], res, reviews.get(arm))
        keys = sorted(set(res['v1']) & set(res[arm]))
        g['cost_ratio'] = bootstrap_ratio([(res['v1'][k]['cost'], res[arm][k]['cost']) for k in keys])
        g['turns'] = {'baseline': round(l3.mean([res['v1'][k]['turns'] for k in keys]), 1), 'candidate': round(l3.mean([res[arm][k]['turns'] for k in keys]), 1)}
        out['arms'][arm] = g
        run.gov.append('arm_evaluated', arm=arm, recommended=g['recommended'], wins=g['wins'], losses=g['losses'],
                       p=g['sign_test_p_one_sided'], cost_ratio=g['cost_ratio'].get('ratio'))
    L.write_json(run.dir / 'validation_results.json', out)
    run.gov.append('validation_finished', results_sha=L.digest(out), spent=round(run.spent(), 4))
    print(json.dumps({k: {x: g[x] for x in ('recommended', 'wins', 'losses', 'ties', 'sign_test_p_one_sided', 'mean_attempts', 'mean_first_attempt_failures', 'cost_ratio', 'accepted')}
                      for k, g in out['arms'].items()}, indent=1))


if __name__ == '__main__':
    main()

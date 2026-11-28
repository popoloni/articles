"""Retrospective analysis of Loop 2 (progress control) over every logged run.

For each episode: first-attempt outcome, final outcome, how it was reached (retry with feedback, repair strategy,
rollback), regressions seen, escalation reason. Runs with an artificially starved per-call budget are reported apart.
Usage: python3 verification/l2_retrospective.py <runs dir> [run names...]
"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

root = Path(sys.argv[1])
names = sys.argv[2:] or sorted(p.name for p in root.iterdir() if (p / 'state.json').exists())
STARVED = {'starved-3d-cap015', 'starved-3d-cap006-escalated', 'starved3-3d', 'starved4-3d', 'starved-3d-aborted-cap006'}
eps = []
for name in names:
    st = json.loads((root / name / 'state.json').read_text())['steps']
    for k, v in st.items():
        if not isinstance(v, dict) or 'history' not in v:
            continue
        h = v['history']
        if not h:
            continue
        strategies = [x['strategy'] for x in h]
        eps.append({
            'run': name, 'episode': k, 'starved': name in STARVED, 'status': v['status'], 'reason': v['reason'], 'attempts': v['attempts'],
            'first_pass': not h[0]['failing'], 'used_repair': 'repair' in strategies,
            'accepted_by_repair': v['status'] == 'accepted' and h[-1]['strategy'] == 'repair',
            'rollbacks': sum(1 for x in h[:-1] if not x['improved']) + (0 if h[-1]['improved'] or not h[-1]['failing'] else 1),
            'regressions_seen': sum(bool(x['regressions']) for x in h),
            'swap': any(x['regressions'] and not x['improved'] and set(x['failing']) != set(y['failing']) for y, x in zip(h, h[1:])),
            'first_fail_classes': h[0]['failing_classes'], 'cost': v['cost_usd'],
        })


def summary(group):
    n = len(group)
    if not n:
        return {}
    acc = [e for e in group if e['status'] == 'accepted']
    rescued = [e for e in acc if not e['first_pass']]
    later = [e for e in group if not e['first_pass']]
    return {
        'episodes': n, 'accepted': len(acc), 'first_attempt_pass': sum(e['first_pass'] for e in group),
        'rescued_by_loop2': len(rescued), 'rescue_rate_when_attempt1_failed': f"{len(rescued)}/{len(later)}",
        'rescued_by_repair_strategy': sum(e['accepted_by_repair'] for e in group),
        'repair_used': sum(e['used_repair'] for e in group),
        'escalated': {r: c for r, c in Counter(e['reason'] for e in group if e['status'] != 'accepted').items()},
        'episodes_with_rollback': sum(e['rollbacks'] > 0 for e in group),
        'episodes_with_regressions': sum(e['regressions_seen'] > 0 for e in group),
        'failure_swaps': sum(e['swap'] for e in group),
        'acceptance_single_shot_vs_loop2': f"{sum(e['first_pass'] for e in group)}/{n} -> {len(acc)}/{n}",
    }


out = {'natural': summary([e for e in eps if not e['starved']]), 'starved_budget': summary([e for e in eps if e['starved']]),
       'by_run': {n: summary([e for e in eps if e['run'] == n]) for n in names},
       'first_attempt_failure_classes_natural': Counter(c for e in eps if not e['starved'] and not e['first_pass'] for c in e['first_fail_classes']),
       'escalations': [{k: e[k] for k in ('run', 'episode', 'reason', 'attempts')} for e in eps if e['status'] != 'accepted']}
print(json.dumps(out, indent=1, default=dict))

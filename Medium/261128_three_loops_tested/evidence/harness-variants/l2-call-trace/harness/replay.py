"""Loop 2 experiment: replay real failing states with plain feedback versus feedback that adds the test's hook-call trace.

Each case restarts from the exact workspace of an earlier failed attempt; the start state is verified first and its
failures are the first feedback. The arm is fixed per process by the environment: FEEDBACK_TRACE=1 adds the trace.
LEGACY_MESSAGES=1 restores the original (ambiguous) message of AC-15.3 in both arms, reproducing run A.
Usage: FEEDBACK_TRACE=0|1 LEGACY_MESSAGES=1 python3 harness/replay.py --run <dir> --arm plain|trace
"""
from __future__ import annotations
import argparse, json, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import loop as L

CASES = {  # name: (milestone, start snapshot, why it is interesting)
    'c15': ('M15', '/home/claude/sparkrun-runs/overflow-l3/episodes/M15-v1/attempt_01/snapshot', 'ambiguous failure message; run A escalated here'),
    'c14': ('M14', '/home/claude/sparkrun-runs/overflow-l3/episodes/M14-v1/attempt_01/snapshot', 'spec misreading (glitch speed cap); run A needed the repair strategy'),
    'c13': ('M13', '/home/claude/sparkrun-runs/overflow-l3b/episodes/M13-v1/attempt_01/snapshot', 'clear message (missing debug helper); control case'),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--arm', choices=['plain', 'trace'], required=True)
    ap.add_argument('--charter', type=Path, default=L.HARNESS / 'charter_l2.json')
    a = ap.parse_args()
    assert (os.environ.get('FEEDBACK_TRACE') == '1') == (a.arm == 'trace'), 'environment does not match the arm'
    charter = L.read_json(a.charter)
    run = L.Run(a.run.resolve(), L.ClaudeExecutor(charter), L.Verifier(), charter, L.read_json(L.HARNESS / 'rules.json'),
                L.read_json(L.HARNESS / 'policies' / 'v1.json'))
    pol = {'version': a.arm, 'brief_rules': []}
    tasks = [(c, r) for r in range(1, charter['l2_experiment']['replicates'] + 1) for c in CASES]

    def one(t):
        c, r = t
        m, snap, _ = CASES[c]
        lane = f'{c}-r{r}'
        ws = run.dir / 'lanes' / lane
        if not ws.exists():
            ws.mkdir(parents=True)
            L.restore(Path(snap), ws)
        return run.episode(f'R{c}-{a.arm}-r{r}', m, pol, lane, preverify=True)
    with ThreadPoolExecutor(max_workers=charter['l2_experiment']['workers']) as pool:
        reps = list(pool.map(one, tasks))
    out = {r['key']: {'status': r['status'], 'reason': r['reason'], 'attempts': r['attempts'], 'cost': r['cost_usd']} for r in reps}
    L.write_json(run.dir / 'replay_results.json', out)
    run.gov.append('replay_finished', arm=a.arm, results_sha=L.digest(out))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()

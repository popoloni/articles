"""Operator review after a Loop 3 run whose gate decision was affected by a harness defect.

What it does (all recorded in the run's hash-chained governance log):
1. Recomputes the gate for a candidate from the stored, unchanged experiment results with the corrected harness code,
   and records the finding next to the original decision (the original evaluation file is kept as it was).
2. If the recomputed gate recommends the candidate, the operator promotes it and the promotion path runs for real:
   the candidate builds the integration milestones in its own lane, starting from the same post-training snapshot
   as the main lane did, and the full acceptance suite runs on that product.

Usage: python3 harness/operator_review.py --run <dir> --candidate v2 --finding "<text>" [--charter harness/charter_l3.json]
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

import loop as L
import l3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--candidate', required=True)
    ap.add_argument('--finding', required=True)
    ap.add_argument('--charter', type=Path, default=L.HARNESS / 'charter_l3.json')
    a = ap.parse_args()
    charter = L.read_json(a.charter)
    run = L.Run(a.run.resolve(), L.ClaudeExecutor(charter), L.Verifier(), charter, L.read_json(L.HARNESS / 'rules.json'),
                L.read_json(L.HARNESS / 'policies' / 'v1.json'))
    st, base = run.state, run.state['baseline_policy']
    cand = L.read_json(run.dir / 'policies' / f'{a.candidate}.json')
    exp = l3.Experiment(run, charter)
    review = st['steps'].get('learn_dream', {}).get('review') if cand.get('memory_store') else None
    if 'operator_review' not in st['steps']:
        ev = exp.gate(base, cand, exp.results(), review)
        L.write_json(run.dir / f'evaluation_{a.candidate}_recomputed.json', ev)
        run.gov.append('operator_review', candidate=a.candidate, finding=a.finding, original_recommended=False,
                       recomputed_recommended=ev['recommended'], checks=ev['checks'], evaluation_sha=L.digest(ev))
        st['steps']['operator_review'] = {'candidate': a.candidate, 'recommended': ev['recommended']}; run.save()
    if not st['steps']['operator_review']['recommended']:
        print('recomputed gate does not recommend the candidate; nothing promoted'); return
    if 'operator_promotion' not in st['steps']:
        run.gov.append('policy_promoted_by_operator_review', policy=a.candidate, policy_sha=L.digest(cand), lane='promo')
        promo = run.dir / 'lanes' / 'promo'
        if not promo.exists():
            promo.mkdir(parents=True)
            L.restore(run.dir / 'snapshots' / 'after-training', promo)
        st['steps']['operator_promotion'] = {'policy': a.candidate, 'lane': 'promo'}; run.save()
    reps = {}
    for m in charter['l3']['integration']:
        reps[m] = run.episode(f'{m}-{a.candidate}-promo', m, cand, 'promo')
        if reps[m]['status'] != 'accepted':
            break
    product = run.dir / f'product-{a.candidate}'
    L.snapshot(run.lane('promo'), product)
    final = run.verifier.run(product, L.MILESTONES, run.dir / f'final_verify_{a.candidate}.json')
    summary = {'policy': a.candidate, 'lane': 'promo', 'final_acceptance': final['summary'],
               'episodes': {k: {x: v[x] for x in ('status', 'reason', 'attempts', 'cost_usd')} for k, v in reps.items()},
               'spent_usd_total_run': round(run.spent(), 4)}
    L.write_json(run.dir / f'summary_{a.candidate}.json', summary)
    run.gov.append('promotion_path_finished', policy=a.candidate, final=final['summary'], summary_sha=L.digest(summary))
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()

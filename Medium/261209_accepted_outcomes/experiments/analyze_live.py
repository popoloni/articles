"""Aggregate the live Haiku replication into results_live/summary_live.json.

Reads the per-arm episode CSVs written by run_live.py, the controller's per-attempt records and the memory stores.
No model calls. Replicates are reported separately and pooled (mean, min, max).
"""
import csv, json, re, statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIVE = ROOT / 'results_live'
PROFILES = ['clean', 'boundary', 'missing', 'stale', 'silent_auth', 'persistent']
REPS = sorted(p.name for p in LIVE.glob('rep[0-9]*') if p.name[3:].isdigit())


def load(mode, arm):
    rows = []
    for rep in REPS:
        f = LIVE / rep / mode / f'episodes_{arm}.csv'
        if f.exists():
            for r in csv.DictReader(f.open()):
                r['rep'] = rep
                rows.append(r)
    return rows


def i(r, k):
    v = r.get(k)
    return int(v) if v not in (None, '', 'None') else 0


def f(r, k):
    return float(r.get(k) or 0)


def arm_summary(rows):
    by = defaultdict(list)
    for r in rows:
        by[r['rep']].append(r)
    per = []
    for rep, g in sorted(by.items()):
        acc = [r for r in g if i(r, 'accepted')]
        usd = sum(f(r, 'usd_total') for r in g)
        correct = sum(i(r, 'accepted_correct') for r in g)
        per.append(dict(rep=rep, assigned=len(g), accepted=len(acc), correct=correct,
                        false_accept=sum(i(r, 'false_accept') for r in g), escalated=sum(i(r, 'escalated') for r in g),
                        attempts=sum(i(r, 'attempts') for r in g), haiku_attempts=sum(i(r, 'haiku_attempts') for r in g),
                        retained=sum(i(r, 'retained') for r in acc), applicable=sum(i(r, 'applicable') for r in acc),
                        usd=round(usd, 4), usd_attempts=round(sum(f(r, 'usd_attempts') for r in g), 4),
                        usd_memory=round(sum(f(r, 'usd_dream') + f(r, 'usd_check') for r in g), 4),
                        usd_per_correct=round(usd / correct, 5) if correct else None,
                        executor_errors=sum(i(r, 'executor_errors') for r in g)))
    keys = [k for k in per[0] if k not in ('rep',)] if per else []
    pooled = {}
    for k in keys:
        vals = [p[k] for p in per if p[k] is not None]
        if vals:
            pooled[k] = dict(mean=round(st.mean(vals), 4), min=min(vals), max=max(vals), total=round(sum(vals), 4))
    return dict(replicates=per, pooled=pooled)


def by_fault(rows):
    out = {}
    for p in PROFILES:
        g = [r for r in rows if r['profile'] == p]
        out[p] = dict(n=len(g), accepted=sum(i(r, 'accepted') for r in g), correct=sum(i(r, 'accepted_correct') for r in g),
                      attempts=sum(i(r, 'attempts') for r in g), haiku_attempts=sum(i(r, 'haiku_attempts') for r in g))
    return out


BOUNDARY = re.compile(r'(<=|≤|inclusive|equal(ity)?\b|amount == limit|amount equals)', re.I)


def memory_report(arm):
    """Dreams, checks and lesson survival for one memory arm, across all replicates."""
    rows = load('main', arm)
    rep = dict(dreams=0, dream_failed=0, review_rejected=0, review_rejected_cases=[], checks=0, check_indeterminate=0,
               flagged_checks=0, lines_removed=0, unmatched=0, quarantined=0, removed_examples=[])
    survival = []  # per replicate: did the boundary lesson stay in the carried store after it first appeared?
    for r in rows:
        if r.get('dream'):
            rep['dreams'] += 1
            rep['dream_failed'] += r['dream'] != 'completed'
        if r.get('dream') == 'completed':
            ledger = (LIVE / r['rep'] / 'main' / 'runs' / arm / r['case'] / 'ledger.jsonl').read_text()
            if '"spec-check/' not in ledger:  # upstream adopt() returned early: the automatic review refused the store
                rep['review_rejected'] += 1
                rep['review_rejected_cases'].append(f"{r['rep']}/{r['case']}")
                continue
            rep['checks'] += 1
            cf = r.get('check_flags')
            if cf in (None, '', 'None'):
                rep['check_indeterminate'] += 1
            elif int(cf) > 0:
                rep['flagged_checks'] += 1
        rep['lines_removed'] += i(r, 'memory_removed')
        rep['unmatched'] += i(r, 'memory_unmatched')
        rep['quarantined'] += i(r, 'quarantined')
    for repd in REPS:
        base = LIVE / repd / 'main' / 'runs' / arm
        if not base.exists():
            continue
        seen, kept, total = False, 0, 0
        for case in sorted(p.name for p in base.iterdir()):
            carry = base / case / 'memory' / 'carry'
            text = '\n'.join(x.read_text(errors='ignore') for x in carry.rglob('*.md')) if carry.exists() else ''
            has = bool(BOUNDARY.search(text))
            if seen:
                total += 1
                kept += has
            seen = seen or has
            for cj in (base / case / 'memory').glob('*.check.json'):
                d = json.loads(cj.read_text())
                for line in d.get('removed', [])[:2]:
                    if len(rep['removed_examples']) < 12:
                        rep['removed_examples'].append(f'{repd}/{case}: {line[:200]}')
        survival.append(dict(rep=repd, episodes_after_first_lesson=total, lesson_present=kept))
    rep['boundary_lesson_survival'] = survival
    return rep


def main():
    out = dict(model='claude-haiku-5-5 via Claude Code CLI (alias haiku)', replicates=REPS, main={}, by_fault={}, unprompted={}, memory={})
    for arm in 'ABCD':
        rows = load('main', arm)
        if rows:
            out['main'][arm] = arm_summary(rows)
            out['by_fault'][arm] = by_fault(rows)
    u = load('unprompted', 'U')
    if u:
        out['unprompted'] = dict(summary=arm_summary(u), by_fault=by_fault(u))
    for arm in 'CD':
        out['memory'][arm] = memory_report(arm)
    d = [r for r in load('main', 'D') if r['profile'] in ('missing', 'stale')]
    out['repair_scope'] = dict(
        episodes=len(d), accepted=sum(i(r, 'accepted') for r in d),
        logic_repaired=sum(i(r, 'accepted_correct') for r in d),
        note='D arm, missing and stale evidence: the gate names only the handoff; correct means Haiku also fixed decide()')
    (LIVE / 'summary_live.json').write_text(json.dumps(out, indent=2))
    print(json.dumps({k: out[k] for k in ('repair_scope',)}, indent=1))
    for arm, s in out['main'].items():
        p = s['pooled']
        print(arm, 'correct', p['correct'], 'false', p['false_accept']['total'], 'usd', p['usd']['total'], 'usd/correct', p.get('usd_per_correct'))


if __name__ == '__main__':
    main()

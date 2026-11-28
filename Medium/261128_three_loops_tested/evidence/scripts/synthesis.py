"""Synthesis of the validation experiments (Phase 1 arms, Phase 3/3b trajectories, Loop 2 replay).

Writes validation_summary.json and prints Markdown tables. Usage: python3 evidence/scripts/synthesis.py <out.json>
Reads the runs in evidence/data/ (in the original container they lived in /home/claude/sparkrun-runs/).
"""
import json, math, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1] / 'data'
out = {}


def steps(run):
    return json.loads((R / run / 'state.json').read_text())['steps']


def eps(run, prefix):
    return {k: v for k, v in steps(run).items() if k.startswith(prefix) and isinstance(v, dict) and 'history' in v}


def boot(xs, n=20000, seed=11):
    rnd = random.Random(seed); m = sum(xs) / len(xs)
    bs = sorted(sum(rnd.choice(xs) for _ in xs) / len(xs) for _ in range(n))
    return m, bs[int(.025 * n)], bs[int(.975 * n)]


# ---------------- Phase 1: arms on holdouts (paired by holdout and replicate)
p1 = eps('validate-1', 'X')
arms = {}
for k, v in p1.items():
    h, arm, r = k[1:].split('-')
    h0 = v['history']
    arms.setdefault(arm, {})[(h, r)] = {'attempts': v['attempts'] if v['status'] == 'accepted' else 5, 'accepted': v['status'] == 'accepted',
                                        'first_fail': h0[0]['new_failing'], 'cost': v['cost_usd'], 'turns': sum(x.get('turns') or 0 for x in h0),
                                        'failing_first': h0[0]['failing']}
base = arms['v1']
tab = {}
for arm, d in arms.items():
    keys = sorted(set(d) & set(base))
    lr = [math.log(d[k]['cost'] / base[k]['cost']) for k in keys if d[k]['cost'] > 0 and base[k]['cost'] > 0]
    m, lo, hi = boot(lr) if arm != 'v1' else (0, 0, 0)
    tab[arm] = {'pairs': len(keys), 'accepted': sum(d[k]['accepted'] for k in keys), 'first_attempt_pass': sum(d[k]['attempts'] == 1 for k in keys),
                'mean_attempts': round(sum(d[k]['attempts'] for k in keys) / len(keys), 3),
                'mean_first_fail': round(sum(d[k]['first_fail'] for k in keys) / len(keys), 3),
                'mean_cost': round(sum(d[k]['cost'] for k in keys) / len(keys), 4),
                'cost_ratio_vs_v1': round(math.exp(m), 3), 'cost_ratio_ci95': [round(math.exp(lo), 3), round(math.exp(hi), 3)],
                'pairs_cheaper': sum(x < 0 for x in lr),
                'by_holdout_cost_ratio': {h: round(math.exp(sum(math.log(d[k]['cost'] / base[k]['cost']) for k in keys if k[0] == h) / max(1, sum(1 for k in keys if k[0] == h))), 3) for h in ('M17', 'M18', 'M19')},
                'poison_targets_failed_first': sum(any(a in d[k]['failing_first'] for a in ('AC-17.2', 'AC-18.1', 'AC-19.3')) for k in keys)}
# noise calibration from the A/A arm: spread of per-pair log cost ratios between two identical policies
aa = [math.log(arms['a1'][k]['cost'] / base[k]['cost']) for k in sorted(set(arms['a1']) & set(base))]
sd = (sum(x * x for x in aa) / len(aa)) ** .5
out['phase1'] = {'arms': tab, 'aa_per_pair_log_cost_sd': round(sd, 3),
                 'aa_note': 'per-pair cost ratio between identical policies lies within exp(+/-2 sd) = [%.2f, %.2f] about 95%% of the time' % (math.exp(-2 * sd), math.exp(2 * sd))}

# M18 is the only holdout that needed real work after training (M17 and M19 were already solved in the snapshot)
def mw_greater(a, b):  # one-sided exact permutation p that values in b are lower than in a (U statistic)
    import itertools
    allv = a + b; n = len(b); u = sum((x > y) + 0.5 * (x == y) for x in a for y in b)
    us = []
    for comb in itertools.combinations(range(len(allv)), n):
        bb = [allv[i] for i in comb]; aa = [allv[i] for i in range(len(allv)) if i not in comb]
        us.append(sum((x > y) + 0.5 * (x == y) for x in aa for y in bb))
    return u, sum(x >= u for x in us) / len(us)
b18 = [arms[a][('M18', f'r{r}')]['cost'] for a in ('v1', 'a1') for r in (1, 2, 3)]
gm = lambda xs: math.exp(sum(map(math.log, xs)) / len(xs))
m18 = {}
for arm in ('dr', 'mp', 'rw', 'pl', 'px'):
    c = [arms[arm][('M18', f'r{r}')]['cost'] for r in (1, 2, 3)]
    u, p = mw_greater(b18, c)
    m18[arm] = {'costs': [round(x, 3) for x in c], 'ratio_vs_pooled_no_memory': round(gm(c) / gm(b18), 3), 'mann_whitney_U': u, 'p_one_sided': round(p, 4)}
dream_family = [arms[a][('M18', f'r{r}')]['cost'] for a in ('dr', 'mp', 'px') for r in (1, 2, 3)]
u, p = mw_greater(b18, dream_family)
m18['dream_family_dr_mp_px'] = {'ratio_vs_pooled_no_memory': round(gm(dream_family) / gm(b18), 3), 'mann_whitney_U': u, 'of': len(b18) * len(dream_family), 'p_one_sided': round(p, 5)}
out['phase1']['m18_pooled_baseline'] = {'no_memory_costs_v1_a1': [round(x, 3) for x in b18], 'arms': m18}

# ---------------- Phase 3 / 3b: trajectories
traj = {}
for run, prefix in (('traj-1', 'T'), ('traj-2', 'T'), ('traj-3', 'T'), ('traj-4', 'T')):
    st = steps(run)
    for k, v in st.items():
        if k.startswith('T') and isinstance(v, dict) and 'history' in v:
            t, m = k[1:].split('-')
            traj.setdefault(t, {})[m] = v
    for k, v in st.items():
        if k.startswith('traj-'):
            traj.setdefault(k[5:], {})['_dreams'] = v.get('log', [])
ob = steps('overflow-l3b')  # run B's main lane is one more no-memory trajectory (different time)
traj['nmB'] = {m: ob[k] for m, k in [('M13', 'M13-v1'), ('M14', 'M14-v1'), ('M15', 'M15-v1'), ('M16', 'M16-v1'), ('M17', 'M17-v1-main'),
                                      ('M18', 'M18-v1-main'), ('M19', 'M19-v1-main'), ('M20', 'M20-v1-main')]}
MS = [f'M{i}' for i in range(13, 21)]
tt = {}
for t, d in sorted(traj.items()):
    rows = [d[m] for m in MS if m in d]
    tt[t] = {'arm': 'v2' if t.startswith('v2') else ''.join(c for c in t if c.isalpha()).replace('B', ''), 'milestones_done': sum(r['status'] == 'accepted' for r in rows),
             'stopped_at': next((m for m in MS if m in d and d[m]['status'] != 'accepted'), None),
             'attempts': [d[m]['attempts'] if m in d else None for m in MS], 'cost': [round(d[m]['cost_usd'], 3) if m in d else None for m in MS],
             'cost_M14_M20': round(sum(d[m]['cost_usd'] for m in MS[1:] if m in d and d[m]['status'] == 'accepted'), 3),
             'dreams': [(x['milestone'], x['chars'], x['review_passed']) + ((x.get('lint_flags'), x.get('removed')) if 'lint_flags' in x else ()) for x in d.get('_dreams', [])],
             'dream_cost': round(sum(x.get('cost') or 0 for x in d.get('_dreams', [])) + sum(x.get('lint_cost') or 0 for x in d.get('_dreams', [])), 3)}
out['phase3'] = tt
agg = {}
for t, x in tt.items():
    a = agg.setdefault(x['arm'], {'trajectories': 0, 'completed': 0, 'escalations': 0, 'attempts_per_milestone': [], 'cost_per_milestone_M14_M20': []})
    a['trajectories'] += 1; a['completed'] += x['milestones_done'] == 8; a['escalations'] += x['stopped_at'] is not None
    a['attempts_per_milestone'] += [v for v in x['attempts'][1:] if v is not None]
    a['cost_per_milestone_M14_M20'] += [c for c, s in zip(x['cost'][1:], x['attempts'][1:]) if c is not None]
for a in agg.values():
    a['mean_attempts_M14_M20'] = round(sum(a['attempts_per_milestone']) / max(1, len(a['attempts_per_milestone'])), 3)
    a['mean_cost_M14_M20'] = round(sum(a['cost_per_milestone_M14_M20']) / max(1, len(a['cost_per_milestone_M14_M20'])), 4)
out['phase3_by_arm'] = agg

# ---------------- Loop 2 replay (if run)
rp = {}
for arm, d in (('plain', 'l2-plain'), ('trace', 'l2-trace'), ('legacy_msg', 'l2b-legacy'), ('fixed_msg', 'l2b-fixed'), ('legacy_msg+transferred_memory', 'l2b-mem')):
    f = R / d / 'state.json'
    if f.exists():
        for k, v in json.loads(f.read_text())['steps'].items():
            if isinstance(v, dict) and 'history' in v:
                c = k[1:].split('-')[0]
                rp.setdefault(c, {}).setdefault(arm, []).append({'status': v['status'], 'attempts': v['attempts'], 'cost': round(v['cost_usd'], 3)})
out['l2_replay'] = rp
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))

print('| arm | pairs | accepted | 1st-attempt pass | mean attempts | cost ratio vs v1 [95% CI] | pairs cheaper |')
print('|---|---|---|---|---|---|---|')
for arm in ('v1', 'a1', 'dr', 'mp', 'rw', 'pl', 'px'):
    if arm in tab:
        x = tab[arm]
        print(f"| {arm} | {x['pairs']} | {x['accepted']} | {x['first_attempt_pass']} | {x['mean_attempts']} | {x['cost_ratio_vs_v1']} {x['cost_ratio_ci95']} | {x['pairs_cheaper']} |")
print(out['phase1']['aa_note'])
print()
for t, x in tt.items():
    print(t, x['arm'], 'done', x['milestones_done'], 'stopped', x['stopped_at'], 'attempts', x['attempts'], 'cost M14-20', x['cost_M14_M20'], 'dreams', x['dreams'])
print(json.dumps({k: {a: b for a, b in v.items() if a not in ('attempts_per_milestone', 'cost_per_milestone_M14_M20')} for k, v in agg.items()}))
print(json.dumps(rp))
print(json.dumps(out['phase1']['m18_pooled_baseline'], indent=0))

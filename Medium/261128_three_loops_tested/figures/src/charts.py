"""Render Figures 3-8 from the evidence (matplotlib; uses the Inter font when installed).

Usage: python3 figures/src/charts.py   (run from the article folder or anywhere: paths are relative to this file)
"""
import json, math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle
for f in fm.findSystemFonts():
    if 'Inter' in f: fm.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Inter', 'font.size': 12, 'axes.edgecolor': '#cccccc', 'axes.labelcolor': '#666666',
                     'xtick.color': '#666666', 'ytick.color': '#666666', 'axes.spines.top': False, 'axes.spines.right': False})
INK, MUTED, GREY, GREY2, GREY3, ACC, ACC_L, RED, GRID = '#191919', '#666666', '#c9c9c9', '#9a9a9a', '#6b6b6b', '#257de0', '#9cc3f0', '#ec4647', '#ececec'
HERE = Path(__file__).resolve().parent
EVIDENCE, OUT = HERE.parents[1] / 'evidence' / 'analysis', HERE.parent
D = json.load(open(EVIDENCE / 'validation_summary.json'))

def title(fig, t, sub):
    h = fig.get_figheight()
    fig.text(0.04, 1 - 0.28 / h, t, fontsize=17, fontweight='bold', color=INK, va='top')
    fig.text(0.04, 1 - 0.68 / h, sub, fontsize=11.5, color=MUTED, va='top')

def source(fig, s):
    fig.text(0.04, 0.02, s, fontsize=9.5, color=MUTED)

# ---------- fig03: trajectory grid
P = D['phase3']
groups = [('No memory', 'nm', ['nm1', 'nm2', 'nm3', 'nmB']), ('Dreams, 10 KB cap', 'cd', ['cd1', 'cd2', 'cd3']),
          ('Dreams, no cap', 'cu', ['cu1', 'cu2', 'cu3']), ('Dreams + SPEC check', 'dl', ['dl1', 'dl2', 'dl3']),
          ('Three-loop v2', 'v2', ['v21', 'v22', 'v23'])]
MS = [f'M{i}' for i in range(13, 21)]
fig = plt.figure(figsize=(11, 7.6), dpi=200)
title(fig, 'Every stall happened at M14, on the same test message',
      'Each row is one run building M13 to M20 on top of the same 3D game. Cells show the attempts each milestone needed.')
ax = fig.add_axes([0.25, 0.13, 0.7, 0.69])
rows = []
for gname, arm, ts in groups:
    for t in ts: rows.append((gname, t))
n = len(rows)
shade = {1: '#e3e3e3', 2: '#b5b5b5', 3: '#7d7d7d', 4: '#555555'}
y = 0; ylabels = []; gstarts = []
prev = None
for gname, t in rows:
    if gname != prev: gstarts.append((y, gname)); prev = gname
    x = P[t]
    for j, m in enumerate(MS):
        a = x['attempts'][j]
        if a is None: continue
        stalled = x['stopped_at'] == m
        col = RED if stalled else shade.get(a, '#555555')
        ax.add_patch(Rectangle((j + 0.06, n - y - 1 + 0.08), 0.88, 0.84, color=col, lw=0))
        if stalled: ax.text(j + 0.5, n - y - 0.5, 'stalled', ha='center', va='center', fontsize=9, color='white', fontweight='bold')
        elif a > 1: ax.text(j + 0.5, n - y - 0.5, str(a), ha='center', va='center', fontsize=10, color='white' if a >= 3 else INK)
    y += 1
ax.set_xlim(0, 8); ax.set_ylim(0, n)
ax.set_xticks([j + 0.5 for j in range(8)]); ax.set_xticklabels(MS); ax.xaxis.tick_top()
ax.set_yticks([]); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
for ystart, gname in gstarts:
    cnt = sum(1 for g, _ in rows if g == gname)
    fig.text(0.235, 0.13 + 0.69 * (n - ystart - cnt / 2) / n, gname, ha='right', va='center', fontsize=12,
             color=ACC if gname == 'Three-loop v2' else INK, fontweight='bold' if gname == 'Three-loop v2' else 'normal')
    if ystart: ax.axhline(n - ystart, color='white', lw=6)
# legend
lx = 0.25
for lab, col in [('1 attempt', shade[1]), ('2', shade[2]), ('3', shade[3]), ('stalled (escalated)', RED)]:
    fig.patches.append(Rectangle((lx, 0.068), 0.014, 0.022, transform=fig.transFigure, color=col))
    fig.text(lx + 0.02, 0.079, lab, fontsize=10, color=MUTED, va='center'); lx += 0.07 + 0.008 * len(lab)
source(fig, 'Haiku agents, 16 trajectories, 28 Nov 2026. Blank = never reached. v2 uses a test message that names the field it reads.')
fig.savefig(OUT / '04_stalls_at_m14.png'); plt.close(fig)

# ---------- fig04: loop 2 bar
fig = plt.figure(figsize=(11, 3.6), dpi=200)
title(fig, 'Loop 2 turned 82% first-try success into 97%', '180 milestone episodes across all runs, v2 excluded.')
ax = fig.add_axes([0.04, 0.24, 0.92, 0.28])
parts = [('Passed on the first attempt', 147, GREY), ('Rescued by Loop 2 (retry, rollback, repair)', 28, ACC), ('Stalled and escalated', 5, RED)]
x0 = 0
for lab, v, col in parts:
    ax.barh(0, v, left=x0, color=col, height=0.8, edgecolor='white', linewidth=2)
    x0 += v
ax.set_xlim(0, 180); ax.axis('off')
ax.text(147 / 2, 0, '147 passed first try', ha='center', va='center', color=INK, fontsize=12)
ax.text(147 + 14, -0.62, '28 rescued by Loop 2', ha='center', va='top', color=ACC, fontsize=12, fontweight='bold')
ax.text(177.5, 0.62, '5 stalled: all caused by\nambiguous test messages', ha='right', va='bottom', color=RED, fontsize=11)
source(fig, 'Natural runs: initial Loop 3 runs, Phase 1, trajectories. Rescue rate when attempt 1 failed: 28 of 33.')
fig.savefig(OUT / '03_loop2.png'); plt.close(fig)

# ---------- fig05: the M14 trap replays
fig = plt.figure(figsize=(11, 5.2), dpi=200)
title(fig, 'Naming the field the test reads fixed the trap every time',
      'Share of AC-14.2 failures resolved, from real failed states (replays plus trajectories).')
ax = fig.add_axes([0.36, 0.14, 0.56, 0.66])
bars = [('Original message', 10, 16, GREY2), ('Original message + call trace', 2, 4, GREY),
        ('Message names endless.glitchSpeed', 8, 8, ACC), ('Original message + memory\ndreamed in another run', 6, 6, ACC_L)]
for i, (lab, k, nn, col) in enumerate(bars[::-1]):
    ax.barh(i, k / nn * 100, color=col, height=0.62)
    ax.text(k / nn * 100 + 1.5, i, f'{k}/{nn}', va='center', fontsize=12, color=INK, fontweight='bold' if col == ACC else 'normal')
    fig.text(0.345, 0.14 + 0.66 * (i + 0.5) / 4 - 0.005, lab, ha='right', va='center', fontsize=12, color=INK)
ax.set_xlim(0, 110); ax.set_ylim(-0.5, 3.5); ax.set_yticks([])
ax.set_xticks([0, 25, 50, 75, 100]); ax.set_xticklabels(['0%', '25%', '50%', '75%', '100%'])
ax.grid(axis='x', color=GRID); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
source(fig, 'Fisher exact, fixed vs original message: p = 0.06. Haiku executors, 28 Nov 2026.')
fig.savefig(OUT / '05_one_line_fix.png'); plt.close(fig)

# ---------- fig06: phase 1 M18 dot plot
M = D['phase1']['m18_pooled_baseline']
rowsd = [('No memory (two identical copies)', M['no_memory_costs_v1_a1'], False), ('Placebo text, same length', M['arms']['pl']['costs'], False),
         ('Raw session summaries', M['arms']['rw']['costs'], False), ('Dreamed memory', M['arms']['dr']['costs'], True),
         ('Codebase map only', M['arms']['mp']['costs'], True), ('Dreamed + 3 false lessons', M['arms']['px']['costs'], True)]
gm = lambda xs: math.exp(sum(map(math.log, xs)) / len(xs))
base = gm(rowsd[0][1])
fig = plt.figure(figsize=(11, 5.6), dpi=200)
title(fig, 'Memories born from a dream cut the cost of real work to about 0.4x',
      'Cost per episode on M18, the only held-out task that needed real work. Tick = geometric mean.')
ax = fig.add_axes([0.33, 0.14, 0.56, 0.68])
for i, (lab, xs, fam) in enumerate(rowsd[::-1]):
    col = ACC if fam else GREY2
    ax.scatter(xs, [i] * len(xs), s=70, color=col, alpha=0.85, zorder=3, edgecolors='white', linewidths=1)
    g = gm(xs); ax.plot([g, g], [i - 0.28, i + 0.28], color=col if fam else GREY3, lw=3, zorder=4)
    fig.text(0.32, 0.14 + 0.68 * (i + 0.5) / 6 - 0.003, lab, ha='right', va='center', fontsize=12, color=INK, fontweight='bold' if fam else 'normal')
    r = g / base
    fig.text(0.9, 0.14 + 0.68 * (i + 0.5) / 6 - 0.003, f'{r:.2f}x', ha='left', va='center', fontsize=12, color=INK if fam else MUTED, fontweight='bold' if fam else 'normal')
ax.axvline(base, color=GREY3, ls=(0, (4, 4)), lw=1.2, zorder=2)
ax.text(base + 0.005, 5.62, 'no-memory mean', fontsize=10, color=MUTED, va='bottom')
ax.set_xlim(0, 0.62); ax.set_ylim(-0.5, 5.9); ax.set_yticks([])
ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]); ax.set_xticklabels(['$0', '$0.10', '$0.20', '$0.30', '$0.40', '$0.50', '$0.60'])
ax.grid(axis='x', color=GRID); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
source(fig, 'Phase 1, 3 replicates per arm (6 without memory). Dream-derived vs no memory: 48 of 54 pairs cheaper, Mann-Whitney p = 0.006.')
fig.savefig(OUT / '06_memory_ingredients.png'); plt.close(fig)

# ---------- fig07: contradictions in used stores
L = json.load(open(EVIDENCE / 'memory_lint_used_stores.json'))
cu = [len(v['contradictions']) for k, v in L.items() if k.startswith('cu') and v['contradictions'] is not None]
dl = [len(v['contradictions']) for k, v in L.items() if k.startswith('dl') and v['contradictions'] is not None]
import random
rnd = random.Random(3)
fig = plt.figure(figsize=(11, 4.4), dpi=200)
title(fig, 'Unchecked dreams carried two SPEC contradictions each; the check cut it to 0.3',
      'Statements contradicting the spec, per memory actually used by an agent (re-checked after the runs).')
ax = fig.add_axes([0.3, 0.24, 0.6, 0.53])
for i, (lab, xs, col) in enumerate([('Dreams + SPEC check\n(10 memories)', dl, ACC), ('Dreams, no check\n(24 memories)', cu, GREY2)]):
    jit = [i + rnd.uniform(-0.18, 0.18) for _ in xs]
    ax.scatter(xs, jit, s=60, color=col, alpha=0.8, edgecolors='white', linewidths=1, zorder=3)
    mu = sum(xs) / len(xs); ax.plot([mu, mu], [i - 0.32, i + 0.32], color=ACC if col == ACC else GREY3, lw=3, zorder=4)
    ax.text(mu, i + 0.38, f'mean {mu:.1f}', ha='center', va='bottom', fontsize=11, color=INK)
    fig.text(0.29, 0.24 + 0.53 * (i + 0.5) / 2, lab, ha='right', va='center', fontsize=12, color=INK)
ax.set_xlim(-0.4, 5.6); ax.set_ylim(-0.5, 1.7); ax.set_yticks([])
ax.set_xticks(range(6)); ax.grid(axis='x', color=GRID); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
ax.set_xlabel('contradictions per memory', fontsize=11)
source(fig, 'Same Haiku checker for filtering and measuring, so this comparison favours the check somewhat. Permutation test p < 0.001.')
fig.savefig(OUT / '07_dream_contradictions.png'); plt.close(fig)

# ---------- fig08: cost per completed trajectory
order = [('No memory', ['nm2', 'nm3', 'nmB']), ('10 KB cap', ['cd1', 'cd2']), ('No cap', ['cu1', 'cu2', 'cu3']), ('+ SPEC check', ['dl2']), ('v2', ['v21', 'v22', 'v23'])]
fig = plt.figure(figsize=(11, 5.4), dpi=200)
title(fig, 'Memory saves on agents, dreams cost it back: v2 roughly breaks even',
      'Cost of M14 to M20 per completed trajectory: agent work plus dreaming and checking.')
ax = fig.add_axes([0.08, 0.2, 0.88, 0.6])
x = 0; ticks = []; labs = []
for gname, ts in order:
    xs = []
    for t in ts:
        e = P[t]['cost_M14_M20']; o = P[t].get('dream_cost') or 0
        ax.bar(x, e, color=GREY, width=0.75)
        ax.bar(x, o, bottom=e, color=ACC, width=0.75)
        ax.text(x, e + o + 0.03, f'${e + o:.2f}', ha='center', va='bottom', fontsize=9.5, color=INK)
        xs.append(x); x += 1
    ticks.append(sum(xs) / len(xs)); labs.append(gname); x += 0.8
ax.set_xticks(ticks); ax.set_xticklabels(labs, fontsize=12)
ax.set_ylim(0, 2.3); ax.set_yticks([0, 0.5, 1, 1.5, 2]); ax.set_yticklabels(['$0', '$0.50', '$1.00', '$1.50', '$2.00'])
ax.grid(axis='y', color=GRID); ax.set_axisbelow(True); ax.tick_params(axis='x', length=0)
fig.patches.append(Rectangle((0.08, 0.06), 0.014, 0.025, transform=fig.transFigure, color=GREY)); fig.text(0.1, 0.072, 'agent work', fontsize=10.5, color=MUTED, va='center')
fig.patches.append(Rectangle((0.2, 0.06), 0.014, 0.025, transform=fig.transFigure, color=ACC)); fig.text(0.22, 0.072, 'dreaming + SPEC check', fontsize=10.5, color=MUTED, va='center')
source(fig, 'API-equivalent cost reported by Claude Code, Haiku. The no-memory outlier ($1.91) is the original run B.')
fig.savefig(OUT / '08_cost.png'); plt.close(fig)
print('ok')

"""Re-check the evidence behind every number in the article. No model calls.

1. Frozen hashes: the scripted manifest (both repair modes) and the live manifest still match the code.
2. Seven controller modules match their upstream Git blob IDs.
3. Scripted runs: 96 unique episodes per mode; summary.json equals the sums over episodes.csv.
4. Live run: every expected episode exists; summary_live.json equals a fresh aggregation of the episode files;
   every live episode verdict matches the oracle record stored beside it.
"""
from pathlib import Path
import csv, hashlib, json, subprocess, sys

ROOT = Path(__file__).resolve().parent
EXP = ROOT / 'experiments'


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p): b = p.read_bytes(); return hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()


def check_scripted(results: Path, label: str):
    man = json.loads((results / 'before_run_manifest.json').read_text())
    for p, h in man['sha256'].items():
        assert sha(EXP / p) == h, (label, p)
    for p, h in man['verified_upstream_blobs'].items():
        assert blob(EXP / 'threeloop' / p) == h, (label, p)
    assert man['model_calls'] == 0
    rows = list(csv.DictReader((results / 'episodes.csv').open()))
    summary = json.loads((results / 'summary.json').read_text())
    assert len(rows) == 96 and len({(r['arm'], r['case']) for r in rows}) == 96, label
    for arm in summary['results']:
        g = [r for r in rows if r['arm'] == arm['arm']]
        assert len(g) == 24
        for col in ['accepted', 'false_accept', 'attempts', 'audit_chains', 'first_try_correct']:
            assert sum(int(r[col]) for r in g) == arm[col], (label, arm['arm'], col)
        assert sum(int(r['accepted_correct']) for r in g) == arm['correct']
        assert abs(sum(float(r['cost_cu']) for r in g) - arm['cost_cu']) < 1e-8
    assert sum(int(r['audit_chains']) for r in rows) == 192
    return len(man['verified_upstream_blobs'])


def check_live():
    live = EXP / 'results_live'
    man = json.loads((live / 'live_manifest.json').read_text())
    for p, h in man['sha256'].items():
        assert sha(EXP / p) == h, ('live', p)
    expected = {('main', 'A'): 1, ('main', 'B'): 5, ('main', 'C'): 5, ('main', 'D'): 5, ('unprompted', 'U'): 5}
    n = 0
    for (mode, arm), reps in expected.items():
        found = [p for p in live.glob(f'rep[0-9]*/{mode}/episodes_{arm}.csv') if p.parts[-3][3:].isdigit()]
        assert len(found) == reps, (mode, arm, len(found))
        for f in found:
            rows = list(csv.DictReader(f.open()))
            assert len(rows) == 24, f
            for r in rows:
                o = json.loads((f.parent / 'runs' / arm / r['case'] / 'oracle.json').read_text())
                assert int(o['correct']) == int(r['correct']) and o['retained'] == int(r['retained']), (f, r['case'])
                n += 1
    before = (live / 'summary_live.json').read_text()
    subprocess.run([sys.executable, str(EXP / 'analyze_live.py')], check=True, capture_output=True)
    assert (live / 'summary_live.json').read_text() == before, 'summary_live.json differs from a fresh aggregation'
    return n


if __name__ == '__main__':
    k = check_scripted(EXP / 'results', 'named repair')
    check_scripted(EXP / 'results_shared', 'shared repair')
    n = check_live()
    print(f'PASS: {k} upstream modules match their Git blobs; scripted runs (named and shared repair) reproduce their '
          f'summaries from 96 episodes each with 192 audit chains; {n} live episodes match their oracle records and '
          f'summary_live.json matches a fresh aggregation; all frozen hashes hold.')

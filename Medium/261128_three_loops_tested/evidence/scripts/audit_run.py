"""Independent audit of a three-loop run directory.

Checks: hash chains, ledger vs executor reports, evidence hashes, accepted snapshots re-verify,
executor transcripts for attempts to reach outside the workspace, deliverable static checks.
Usage: python3 verification/audit_run.py <run_dir> [--reverify]
"""
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'harness'))
import loop  # noqa: E402

run = Path(sys.argv[1]).resolve()
reverify = '--reverify' in sys.argv
out = {'chains': {}, 'ledger': {}, 'episodes': {}, 'transcripts': {}, 'static': {}, 'problems': []}

for f in [run / 'governance.jsonl', *sorted(run.glob('episodes/*/trace.jsonl'))]:
    try:
        loop.Audit(f); out['chains'][str(f.relative_to(run))] = 'ok'
    except Exception as e:
        out['chains'][str(f.relative_to(run))] = str(e); out['problems'].append(f'chain broken: {f}')

ledger = [json.loads(l) for l in (run / 'ledger.jsonl').read_text().splitlines() if l.strip()]
reported = []
for ex in sorted(run.glob('episodes/*/attempt_*/executor.json')):
    reported.append(json.loads(ex.read_text())['cost_usd'])
out['ledger'] = {'entries': len(ledger), 'total_usd': round(sum(e['cost_usd'] for e in ledger), 4),
                 'executor_reports_total_usd': round(sum(reported), 4), 'unknown_cost_entries': sum(not e['cost_known'] for e in ledger)}
if abs(out['ledger']['total_usd'] - out['ledger']['executor_reports_total_usd']) > 1e-6:
    out['problems'].append('ledger total differs from executor reports')

outside = re.compile(r'sparkrun-3loop|sparkrun-3d/(?!x)|/acceptance/|operator/reference|\.\./\.\.|/home/claude/(?!sparkrun-runs/[a-z0-9-]+/lanes/)')
for ep in sorted(run.glob('episodes/*/episode.json')):
    rep = json.loads(ep.read_text())
    epdir = ep.parent
    row = {'status': rep['status'], 'attempts': rep['attempts'], 'cost_usd': rep['cost_usd']}
    for h in rep['history']:
        ev = json.loads((epdir / f"attempt_{h['attempt']:02}" / 'verify.json').read_text())
        if loop.digest(ev) != h['evidence_sha']:
            out['problems'].append(f"evidence hash mismatch {ep.parent.name} attempt {h['attempt']}")
    if reverify and rep['status'] == 'accepted':
        last = epdir / f"attempt_{rep['attempts']:02}" / 'snapshot'
        tmp = run / 'audit_reverify' / epdir.name
        tmp.mkdir(parents=True, exist_ok=True)
        res = loop.Verifier().run(last, rep.get('scope') or loop.scope(rep['milestone']), tmp / 'verify.json')
        row['reverified'] = f"{res['summary']['passed']}/{res['summary']['total']}"
        if res['summary']['failed']:
            out['problems'].append(f'{epdir.name}: accepted snapshot fails on re-verification ({row["reverified"]})')
    out['episodes'][epdir.name] = row
    for tr in sorted(epdir.glob('attempt_*/transcript.jsonl')):
        tools, flagged, denials = {}, [], 0
        for line in tr.read_text().splitlines():
            if not line.startswith('{'):
                continue
            e = json.loads(line)
            if e.get('type') == 'assistant':
                for c in e.get('message', {}).get('content', []):
                    if c.get('type') == 'tool_use':
                        tools[c['name']] = tools.get(c['name'], 0) + 1
                        s = json.dumps(c.get('input'))
                        if outside.search(s):
                            flagged.append({'tool': c['name'], 'input': s[:240]})
            if e.get('type') == 'result':
                denials = len(e.get('permission_denials') or [])
        out['transcripts'][str(tr.relative_to(run))] = {'tool_calls': tools, 'outside_references': flagged[:5], 'n_outside': len(flagged), 'permission_denials': denials}
        if flagged:
            out['problems'].append(f'{tr.relative_to(run)}: {len(flagged)} tool call(s) reference paths outside the workspace')

prod = run / 'product'
if prod.exists():
    js = sorted((prod / 'js').glob('*.js'))
    src = '\n'.join(p.read_text() for p in js)
    out['static'] = {
        'files': [str(p.relative_to(prod)) for p in sorted(prod.rglob('*')) if p.is_file()],
        'js_lines': sum(len(p.read_text().splitlines()) for p in js),
        'css_lines': len((prod / 'css' / 'style.css').read_text().splitlines()),
        'math_random_uses': len(re.findall(r'Math\.random', src)),
        'eval_or_Function': len(re.findall(r'\beval\(|new Function\(', src)),
        'external_urls': len(re.findall(r'https?://(?!www\.w3\.org/2000/svg)', src + (prod / 'index.html').read_text() + (prod / 'css' / 'style.css').read_text())),
        'wall_clock_in_logic': len(re.findall(r'Date\.now\(\)', src)),
    }
print(json.dumps(out, indent=2))

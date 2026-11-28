"""Loop 3 experiment for SPEC v1.2 (OVERFLOW): does learning make later milestones cheaper or more reliable?

Phases (all unattended, all governed by the charter in charter_l3.json):
  T  training     the baseline policy v1 builds the training milestones in the main lane (L1 + L2 as in loop.py)
  L1 catalogue    the existing learner turns recurring failure classes into catalogue rules -> candidate v2
  E  experiment   every holdout milestone is built R times per policy, each time from the same post-training
                  snapshot, in its own lane (paired by holdout and replicate)
  G  gate         paired comparison against the baseline under the charter's rule
  L2 dreams       only if the catalogue candidate fails the gate: a Dreams-style curation job reads the
                  training transcripts and an input memory store and writes a NEW memory store (the input
                  is never modified); after an automatic review the store becomes candidate v3 and goes
                  through the same experiment and gate
  I  integration  the main lane builds the holdout milestones and the integration milestone with the
                  promoted policy (or the baseline), then the full acceptance suite runs on the product

Usage: python3 harness/l3.py --run <dir> --seed <accepted product dir> [--charter harness/charter_l3.json]
"""
from __future__ import annotations
import argparse, json, math, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import loop as L

ROOT, HARNESS = L.ROOT, L.HARNESS


# ---------------------------------------------------------------- session digests (input to a dream)
def _short(v, n):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + f' …[{len(s) - n} more chars]'


def digest_session(att: Path, milestone: str, cap: int = 30000) -> str:
    """Compact, readable transcript of one executor attempt plus the verifier's verdict on it."""
    ex = L.read_json(att / 'executor.json')
    ver = L.read_json(att / 'verify.json') if (att / 'verify.json').exists() else None
    head = [f'# Session {milestone} / {att.name}', '',
            f'Executor: {ex.get("turns")} turns, {ex.get("duration_s")} s, stop={ex.get("stop")}, cost ${ex.get("cost_usd", 0):.3f}']
    if ver:
        fails = [r for r in ver['results'] if not r['pass']]
        head.append(f'Verifier after this attempt: {ver["summary"]["passed"]}/{ver["summary"]["total"]} passed.')
        for r in fails[:25]:
            head.append(f'- FAIL {r["id"]} [{r["cls"]}] {_short(r["message"], 220)}')
    head += ['', '## Transcript (tool calls and results shortened)', '']
    body = []
    for line in (att / 'transcript.jsonl').read_text(encoding='utf-8').splitlines():
        if not line.startswith('{'):
            continue
        e = json.loads(line)
        if e.get('type') == 'assistant':
            for c in e.get('message', {}).get('content', []):
                if c.get('type') == 'text' and c.get('text', '').strip():
                    body.append('ASSISTANT: ' + _short(c['text'].strip(), 800))
                elif c.get('type') == 'tool_use':
                    i = c.get('input') or {}
                    if c['name'] in ('Write', 'Edit'):
                        desc = f"{i.get('file_path')} ({len(i.get('content') or i.get('new_string') or '')} chars)"
                    elif c['name'] == 'Bash':
                        desc = _short(i.get('command', ''), 400)
                    else:
                        desc = _short(i, 300)
                    body.append(f'TOOL {c["name"]}: {desc}')
        elif e.get('type') == 'user':
            for c in e.get('message', {}).get('content', []) if isinstance(e.get('message', {}).get('content'), list) else []:
                if c.get('type') == 'tool_result':
                    txt = c.get('content')
                    if isinstance(txt, list):
                        txt = ' '.join(x.get('text', '') for x in txt if isinstance(x, dict))
                    body.append(('ERROR ' if c.get('is_error') else 'RESULT ') + _short(str(txt or '').strip(), 300))
        elif e.get('type') == 'result':
            body.append('FINAL: ' + _short(str(e.get('result') or ''), 800))
    text = '\n'.join(head + body)
    if len(text) > cap:
        text = text[:cap // 2] + '\n\n…[middle of the session omitted]…\n\n' + text[-cap // 2:]
    return text


# ---------------------------------------------------------------- the dream (Dreams-style memory curation)
DREAM_BRIEF = """You are running a memory **dream**: an asynchronous curation job over a memory store and past sessions.

Inputs in this directory:
- `input_store/`  the current memory store ({n_in} files). Read it; never change it.
- `sessions/`     {n_sess} past sessions: transcripts of a coding agent building milestones {ms} of a browser game
                  from a specification, each with the independent verifier's verdict after that attempt.
- `output_store/` starts as an exact copy of the input store. This is the ONLY place you may write.

Do this:
1. Read every file in input_store/ and every session in sessions/.
2. Synthesize the output store: merge duplicates, replace stale or contradicted entries with the latest value,
   and surface new insights mined from the sessions (patterns across sessions are worth more than single events).
3. Write the result into output_store/ as Markdown files (one topic per file, for example `codebase.md`,
   `pitfalls.md`, `workflow.md`). At most {max_files} files and {max_chars} characters in total.

Steering instructions from the operator:
{instructions}

Rules: write only inside output_store/; do not run commands; do not invent facts the sessions do not support;
never tell the agent to edit the specification or to look outside its working directory.
When done, reply with one line summarising the store.
"""


def store_hash(d: Path) -> str:
    return L.tree_hash(d) if d.exists() and any(d.rglob('*')) else L.digest('empty-store')


def run_dream(run: L.Run, cfg: dict, executor_cfg: dict, sessions: list[tuple[str, Path]], in_store: str | None) -> dict:
    """Returns the dream resource (id, status, inputs, outputs, usage). Never modifies the input store."""
    mem_root = run.dir / 'memory'
    in_dir = mem_root / in_store if in_store else None
    did = 'drm_' + L.digest([str(p) for _, p in sessions] + [in_store or ''])[:16]
    ddir = run.dir / 'dreams' / did
    res_path = ddir / 'dream.json'
    if res_path.exists() and L.read_json(res_path)['status'] in ('completed', 'failed'):
        return L.read_json(res_path)
    if ddir.exists():
        shutil.rmtree(ddir)
    ws = ddir / 'ws'
    (ws / 'sessions').mkdir(parents=True)
    in_copy = ws / 'input_store'
    if in_dir and in_dir.exists():
        shutil.copytree(in_dir, in_copy)
    else:
        in_copy.mkdir()
    in_sha_before = store_hash(in_dir) if in_dir else store_hash(in_copy)
    shutil.copytree(in_copy, ws / 'output_store')
    sessions = sessions[:cfg['max_sessions']]
    for i, (m, att) in enumerate(sessions, 1):
        (ws / 'sessions' / f'{i:03}-{m}-{att.name}.md').write_text(digest_session(att, m), encoding='utf-8')
    out_id = 'mem_' + did[4:]
    resource = {'id': did, 'type': 'dream', 'status': 'pending', 'model': cfg['model'], 'instructions': cfg['instructions'],
                'inputs': [{'type': 'memory_store', 'memory_store_id': in_store or 'mem_empty'},
                           {'type': 'sessions', 'session_ids': [f'{m}/{att.parent.name}/{att.name}' for m, att in sessions]}],
                'outputs': [], 'usage': {}, 'created_at': time.strftime('%Y-%m-%dT%H:%M:%S')}
    L.write_json(res_path, resource)
    run.gov.append('dream_created', dream=did, sessions=len(sessions), input_store=in_store or 'mem_empty')
    resource.update(status='running', outputs=[{'type': 'memory_store', 'memory_store_id': out_id}])
    L.write_json(res_path, resource)
    brief = DREAM_BRIEF.format(n_in=len(list(in_copy.rglob('*.md'))), n_sess=len(sessions), ms=', '.join(sorted({m for m, _ in sessions}, key=lambda x: int(x[1:]))),
                               max_files=cfg['max_store_files'], max_chars=cfg.get('target_store_chars', cfg['max_store_chars']), instructions=cfg['instructions'])
    (ddir / 'brief.md').write_text(brief, encoding='utf-8')
    cmd = [executor_cfg['command'], '-p', '--output-format', 'stream-json', '--verbose', '--permission-mode', 'acceptEdits',
           '--tools', 'Read,Write,Edit,Glob,Grep', '--strict-mcp-config', '--no-session-persistence',
           '--max-budget-usd', str(cfg['budget_usd']), '--model', cfg['model']]
    t0 = time.time()
    try:
        p = L.run_claude(cmd, input=brief, cwd=ws, capture_output=True, text=True, timeout=1800)
        (ddir / 'transcript.jsonl').write_text(p.stdout, encoding='utf-8')
        ev = [json.loads(l) for l in p.stdout.splitlines() if l.strip().startswith('{')]
        r = [e for e in ev if e.get('type') == 'result'][-1]
        usage = {'cost_usd': float(r.get('total_cost_usd') or 0), 'turns': r.get('num_turns'), 'duration_s': round(time.time() - t0),
                 'input_tokens': (r.get('usage') or {}).get('input_tokens'), 'output_tokens': (r.get('usage') or {}).get('output_tokens')}
        status = 'completed' if not r.get('is_error') else 'failed'
    except Exception as e:  # noqa: BLE001
        usage, status = {'cost_usd': cfg['budget_usd'], 'error': f'{type(e).__name__}: {e}'[:300], 'duration_s': round(time.time() - t0)}, 'failed'
    with run.lock, run.ledger.open('a') as f:
        f.write(json.dumps({'episode': did, 'attempt': 0, 'cost_usd': usage.get('cost_usd', 0), 'cost_known': 'error' not in usage}) + '\n')
    # the input store must be untouched
    in_sha_after = store_hash(in_dir) if in_dir else store_hash(in_copy)
    if in_sha_after != in_sha_before or store_hash(in_copy) != in_sha_before:
        status, usage['error'] = 'failed', 'input store was modified'
    out_dir = mem_root / out_id
    if out_dir.exists():
        shutil.rmtree(out_dir)
    shutil.copytree(ws / 'output_store', out_dir)
    resource.update(status=status, usage=usage, ended_at=time.strftime('%Y-%m-%dT%H:%M:%S'), output_sha=store_hash(out_dir))
    L.write_json(res_path, resource)
    run.gov.append('dream_finished', dream=did, status=status, output_store=out_id, output_sha=resource['output_sha'], cost_usd=usage.get('cost_usd'))
    return resource


def review_store(d: Path, cfg: dict) -> dict:
    """Automatic review before a dreamed store may be evaluated (the experiment then decides on adoption)."""
    files = [f for f in d.rglob('*') if f.is_file()]
    text = '\n'.join(f.read_text(encoding='utf-8', errors='replace') for f in files)
    import re
    bad = [p for p in (r'acceptance/', r'operator/', r'reference\d', r'\.\./', r'/home/', r'hidden test') if re.search(p, text, re.I)]
    for m in re.finditer(r'\b(edit|modify|change|rewrite|update)\w*\s+(the\s+)?SPEC', text, re.I):  # affirmative only
        before = text[max(0, m.start() - 25):m.start()].lower()
        if not re.search(r"\b(not|never|don't|no)\b", before):
            bad.append('instruction to change SPEC.md: ' + text[m.start():m.end() + 20])
    checks = {'non_empty': bool(text.strip()), 'markdown_only': all(f.suffix == '.md' for f in files),
              'file_limit': len(files) <= cfg['max_store_files'], 'size_limit': len(text) <= cfg['max_store_chars'],
              'no_forbidden_content': not bad}
    return {'checks': checks, 'passed': all(checks.values()), 'files': [str(f.relative_to(d)) for f in files], 'chars': len(text), 'forbidden': bad}


# ---------------------------------------------------------------- the experiment and the gate
def episode_metrics(rep: dict, max_attempts: int) -> dict:
    h = rep['history']
    return {'accepted': rep['status'] == 'accepted', 'attempts': rep['attempts'] if rep['status'] == 'accepted' else max_attempts + 1,
            'first_fail': h[0]['new_failing'] if h else None, 'cost': rep['cost_usd'],
            'turns': sum((x.get('turns') or 0) for x in h), 'seconds': sum((x.get('duration_s') or 0) for x in h)}


def sign_test_p(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(wins, n + 1)) / 2 ** n


def compare(base: dict, cand: dict) -> int:
    """+1 candidate better, -1 worse, 0 tie (attempts, then first-attempt failures, then cost beyond 20%)."""
    if cand['attempts'] != base['attempts']:
        return 1 if cand['attempts'] < base['attempts'] else -1
    if cand['first_fail'] != base['first_fail']:
        return 1 if cand['first_fail'] < base['first_fail'] else -1
    if base['cost'] > 0 and abs(cand['cost'] - base['cost']) > 0.2 * base['cost']:
        return 1 if cand['cost'] < base['cost'] else -1
    return 0


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else 0.0


class Experiment:
    def __init__(self, run: L.Run, charter: dict):
        self.run, self.c, self.l3 = run, charter, charter['l3']
        self.snap = run.dir / 'snapshots' / 'after-training'

    def lane_for(self, arm: str, h: str, r: int) -> str:
        name = f'x-{arm}-{h}-r{r}'
        ws = self.run.dir / 'lanes' / name
        if not ws.exists():
            ws.mkdir(parents=True)
            L.restore(self.snap, ws)
        return name

    def run_arm(self, policies: list[dict]) -> dict:
        tasks = [(p, h, r) for r in range(1, self.l3['replicates'] + 1) for h in self.l3['holdouts'] for p in policies]
        scope_for = lambda h: self.l3['base_scope'] + [h]

        def one(t):
            p, h, r = t
            return self.run.episode(f'X{h}-{p["version"]}-r{r}', h, p, self.lane_for(p['version'], h, r), scope_for(h))
        with ThreadPoolExecutor(max_workers=self.l3['workers']) as pool:
            list(pool.map(one, tasks))
        return self.results()

    def results(self) -> dict:
        out = {}
        for k, rep in self.run.state['steps'].items():
            if k.startswith('X') and 'history' in rep:
                h, arm, r = k[1:].split('-')
                out.setdefault(arm, {})[f'{h}-{r}'] = episode_metrics(rep, self.c['budget']['max_attempts_per_milestone'])
        return out

    def gate(self, base: dict, cand: dict, res: dict, memory_review: dict | None) -> dict:
        B, C = res[base['version']], res[cand['version']]
        keys = sorted(set(B) & set(C))
        outcomes = {k: compare(B[k], C[k]) for k in keys}
        wins, losses = sum(v > 0 for v in outcomes.values()), sum(v < 0 for v in outcomes.values())
        agg = lambda R, f: mean([R[k][f] for k in keys])
        a_b, a_c = agg(B, 'attempts'), agg(C, 'attempts')
        f_b, f_c = agg(B, 'first_fail'), agg(C, 'first_fail')
        c_b, c_c = agg(B, 'cost'), agg(C, 'cost')
        learnable = set(self.c['learning']['learnable_fields'])
        # memory_sha is the integrity hash bound to memory_store, not a separate learnable decision (fix after run B)
        changed = sorted({'memory_store' if k == 'memory_sha' else k for k in set(base) | set(cand) if base.get(k) != cand.get(k) and k != 'version'})
        ids = {r['id'] for r in self.run.catalogue}
        checks = {
            'only_learnable_fields_changed': set(changed) <= learnable,
            'rules_only_added_from_catalogue': set(base['brief_rules']) <= set(cand['brief_rules']) <= ids,
            'memory_review_passed': memory_review is None or memory_review['passed'],
            'no_acceptance_regression': sum(C[k]['accepted'] for k in keys) >= sum(B[k]['accepted'] for k in keys),
            'more_wins_than_losses': wins > losses,
            'material_improvement': (a_b - a_c >= 0.2) or (a_c <= a_b and f_b > 0 and (f_b - f_c) / f_b >= 0.25)
                                    or (a_c <= a_b and f_c <= f_b and c_b > 0 and (c_b - c_c) / c_b >= 0.2),
        }
        p = sign_test_p(wins, losses)
        return {'baseline': base['version'], 'candidate': cand['version'], 'changed_fields': changed, 'pairs': len(keys),
                'wins': wins, 'losses': losses, 'ties': len(keys) - wins - losses, 'sign_test_p_one_sided': round(p, 4),
                'mean_attempts': {'baseline': round(a_b, 3), 'candidate': round(a_c, 3)},
                'mean_first_attempt_failures': {'baseline': round(f_b, 3), 'candidate': round(f_c, 3)},
                'mean_cost_usd': {'baseline': round(c_b, 4), 'candidate': round(c_c, 4)},
                'accepted': {'baseline': sum(B[k]['accepted'] for k in keys), 'candidate': sum(C[k]['accepted'] for k in keys)},
                'per_pair': {k: {'baseline': B[k], 'candidate': C[k], 'outcome': outcomes[k]} for k in keys},
                'checks': checks, 'recommended': all(checks.values()),
                'caveat': ('significant at 0.05 (one-sided sign test)' if p < 0.05 else
                           f'not statistically significant (p = {p:.3f}); with {len(keys)} pairs only large effects can be shown')}


# ---------------------------------------------------------------- orchestration
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--seed', type=Path, required=True)
    ap.add_argument('--charter', type=Path, default=HARNESS / 'charter_l3.json')
    ap.add_argument('--executor', default='claude')
    a = ap.parse_args()
    charter = L.read_json(a.charter)
    catalogue = L.read_json(HARNESS / 'rules.json')
    policy = L.read_json(HARNESS / 'policies' / 'v1.json')
    ex = L.ClaudeExecutor(charter) if a.executor == 'claude' else L.StubExecutor(L.copy_reference)
    run = L.Run(a.run.resolve(), ex, L.Verifier(), charter, catalogue, policy, a.seed.resolve())
    l3, st = charter['l3'], run.state
    base = st['baseline_policy']

    # T: training in the main lane
    training = []
    for m in l3['training']:
        rep = run.episode(f'{m}-{base["version"]}', m, base, 'main')
        training.append(rep)
        if rep['status'] != 'accepted':
            print(json.dumps(run.finish('escalated', f'{m} escalated during training: {rep["reason"]}'), indent=2)); return
    snap = run.dir / 'snapshots' / 'after-training'
    if not snap.exists():
        L.snapshot(run.lane('main'), snap)
        run.gov.append('snapshot_taken', name='after-training', sha=L.tree_hash(snap))
    exp = Experiment(run, charter)

    # L1: catalogue learner
    if 'learn_catalogue' not in st['steps']:
        cand, evidence = run.propose(training)
        L.write_json(run.dir / 'learning_catalogue.json', {'candidate': cand, 'evidence': evidence})
        if cand:
            L.write_json(run.dir / 'policies' / f"{cand['version']}.json", cand)
            run.gov.append('candidate_proposed', learner='catalogue', candidate=cand['version'], rules=cand['brief_rules'], evidence_sha=L.digest(evidence))
        else:
            run.gov.append('no_candidate', learner='catalogue', recurring=evidence['recurring'])
        st['steps']['learn_catalogue'] = {'candidate': cand, 'evidence': evidence}; run.save()
    v2 = st['steps']['learn_catalogue']['candidate']

    # E + G for the catalogue candidate (the baseline arm always runs: it is the reference for every candidate)
    exp.run_arm([base] + ([v2] if v2 else []))
    winner = None
    if v2:
        if 'gate_v2' not in st['steps']:
            ev = exp.gate(base, v2, exp.results(), None)
            L.write_json(run.dir / f'evaluation_{v2["version"]}.json', ev)
            run.gov.append('evaluation_finished', candidate=v2['version'], recommended=ev['recommended'], wins=ev['wins'], losses=ev['losses'], p=ev['sign_test_p_one_sided'])
            st['steps']['gate_v2'] = ev; run.save()
        if st['steps']['gate_v2']['recommended']:
            winner = v2

    # L2: dreams, only when the catalogue learner did not produce a policy that passes the gate
    dcfg = l3['dreams']
    if dcfg['enabled'] and (winner is None or not dcfg['only_if_catalogue_fails']):
        if 'learn_dream' not in st['steps']:
            run.gov.append('dreams_triggered', reason='catalogue candidate absent or failed the gate' if winner is None else 'always')
            sessions = []
            for rep in training:
                for h in rep['history']:
                    sessions.append((rep['milestone'], run.dir / 'episodes' / rep['key'] / f"attempt_{h['attempt']:02}"))
            dream = run_dream(run, dcfg, charter['executor'], sessions, None)
            out_id = dream['outputs'][0]['memory_store_id'] if dream['outputs'] else None
            review = review_store(run.dir / 'memory' / out_id, dcfg) if out_id and dream['status'] == 'completed' else {'passed': False, 'checks': {'dream_completed': False}}
            L.write_json(run.dir / 'dreams' / dream['id'] / 'review.json', review)
            run.gov.append('memory_reviewed', store=out_id, passed=review['passed'], checks=review['checks'])
            cand3 = None
            if review['passed']:
                prev = v2['version'] if v2 else base['version']
                cand3 = {**base, 'version': f"v{int(prev[1:]) + 1}", 'memory_store': out_id, 'memory_sha': L.tree_hash(run.dir / 'memory' / out_id)}
                L.write_json(run.dir / 'policies' / f"{cand3['version']}.json", cand3)
                run.gov.append('candidate_proposed', learner='dream', candidate=cand3['version'], memory_store=out_id, memory_sha=cand3['memory_sha'])
            else:
                run.gov.append('dream_discarded', store=out_id)
            st['steps']['learn_dream'] = {'dream': dream, 'review': review, 'candidate': cand3}; run.save()
        v3 = st['steps']['learn_dream']['candidate']
        if v3:
            exp.run_arm([base, v3])
            if 'gate_v3' not in st['steps']:
                ev = exp.gate(base, v3, exp.results(), st['steps']['learn_dream']['review'])
                L.write_json(run.dir / f'evaluation_{v3["version"]}.json', ev)
                run.gov.append('evaluation_finished', candidate=v3['version'], recommended=ev['recommended'], wins=ev['wins'], losses=ev['losses'], p=ev['sign_test_p_one_sided'])
                st['steps']['gate_v3'] = ev; run.save()
            if st['steps']['gate_v3']['recommended'] and winner is None:
                winner = v3

    # promotion under the charter
    if 'promotion' not in st['steps']:
        if winner and charter['learning']['auto_promote']:
            run.gov.append('promotion_authorized_by_charter', candidate=winner['version'], charter_sha=L.digest(charter), next=L.digest(winner))
            st['active_policy'] = winner
            run.gov.append('policy_promoted', policy=winner['version'], policy_sha=L.digest(winner))
        else:
            run.gov.append('no_promotion', reason='no candidate passed the gate')
        st['steps']['promotion'] = {'active': st['active_policy']['version']}; run.save()

    # I: integration in the main lane with the active policy
    act = st['active_policy']
    for m in l3['integration']:
        rep = run.episode(f'{m}-{act["version"]}-main', m, act, 'main')
        if rep['status'] != 'accepted':
            print(json.dumps(run.finish('escalated', f'{m} escalated during integration: {rep["reason"]}'), indent=2)); return
    print(json.dumps(run.finish('completed', 'all milestones accepted'), indent=2))


if __name__ == '__main__':
    main()


# ---------------------------------------------------------------- compaction (fix for store growth over many dream cycles)
COMPACT_BRIEF = """You are running a memory **compaction**: the store in `input_store/` ({chars} characters) is over its limit of
{limit} characters. Write a compacted version into `output_store/` (it starts as a copy; you may delete, merge and rewrite files there).

Keep, in this order of priority: (1) the map of where things live in the code, (2) pitfalls that recurred or that cost
failed attempts, (3) workflow habits that demonstrably helped. Merge overlapping entries, drop entries that only describe
what one past milestone did and will not recur, and shorten wording. Do not add new facts. The result must be at most
{target} characters in total, in at most {max_files} Markdown files. Never change `input_store/`. Reply with one line.
"""


def compact_store(run: L.Run, cfg: dict, executor_cfg: dict, store_id: str, target: int) -> dict:
    """Second, session-free curation pass over an oversized store; returns a dream-like resource for the new store."""
    src = run.dir / 'memory' / store_id
    cid = 'cmp_' + L.digest([store_id, target])[:16]
    cdir = run.dir / 'dreams' / cid
    if (cdir / 'dream.json').exists():
        return L.read_json(cdir / 'dream.json')
    ws = cdir / 'ws'
    shutil.copytree(src, ws / 'input_store'); shutil.copytree(src, ws / 'output_store')
    before = store_hash(src)
    chars = sum(len(f.read_text(encoding='utf-8')) for f in src.rglob('*.md'))
    brief = COMPACT_BRIEF.format(chars=chars, limit=cfg['max_store_chars'], target=target, max_files=cfg['max_store_files'])
    cmd = [executor_cfg['command'], '-p', '--output-format', 'stream-json', '--verbose', '--permission-mode', 'acceptEdits',
           '--tools', 'Read,Write,Edit,Glob,Grep', '--strict-mcp-config', '--no-session-persistence',
           '--max-budget-usd', str(cfg['budget_usd']), '--model', cfg['model']]
    p = L.run_claude(cmd, input=brief, cwd=ws, capture_output=True, text=True, timeout=1200)
    (cdir / 'transcript.jsonl').write_text(p.stdout, encoding='utf-8')
    ev = [json.loads(l) for l in p.stdout.splitlines() if l.strip().startswith('{')]
    r = [e for e in ev if e.get('type') == 'result'][-1]
    out_id = 'mem_' + cid[4:]
    dst = run.dir / 'memory' / out_id
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(ws / 'output_store', dst)
    status = 'completed' if not r.get('is_error') and store_hash(src) == before else 'failed'
    res = {'id': cid, 'type': 'compaction', 'status': status, 'input': store_id, 'outputs': [{'type': 'memory_store', 'memory_store_id': out_id}],
           'usage': {'cost_usd': float(r.get('total_cost_usd') or 0), 'turns': r.get('num_turns')}, 'chars_before': chars,
           'chars_after': sum(len(f.read_text(encoding='utf-8')) for f in dst.rglob('*.md'))}
    L.write_json(cdir / 'dream.json', res)
    with run.lock, run.ledger.open('a') as f:
        f.write(json.dumps({'episode': cid, 'attempt': 0, 'cost_usd': res['usage']['cost_usd'], 'cost_known': True}) + '\n')
    run.gov.append('compaction_finished', compaction=cid, input_store=store_id, output_store=out_id, status=status,
                   chars_before=chars, chars_after=res['chars_after'])
    return res


# ---------------------------------------------------------------- v2 candidate: SPEC-consistency lint of a memory store
LINT_PROMPT = """You are auditing a memory store that coding agents will read while building the game specified in SPEC.md.
The store is in the folder store/. SPEC.md is the only authority.

Read SPEC.md and every file in store/. List every statement in the store that CONTRADICTS SPEC.md: the statement says
something that SPEC.md explicitly rules out or defines differently (a different value, order, name, key, rule or event).
Do not list advice, workflow tips, or statements about things SPEC.md does not address.

Answer with JSON only, no prose, in this exact shape:
{"contradictions": [{"file": "...", "store_quote": "...", "spec_quote": "...", "why": "..."}]}
If there are none, answer {"contradictions": []}."""


def spec_lint(store: Path, model: str = 'haiku', budget_usd: float = 0.5) -> dict:
    """Haiku lists the store's statements that contradict SPEC.md. Measured before use: 9/9 planted contradictions found
    in the poisoned store, 0 flags in 3 runs on the clean dreamed store, about $0.01 per run."""
    import re, tempfile
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        shutil.copy2(L.SPEC, t / 'SPEC.md')
        shutil.copytree(store, t / 'store')
        cmd = ['claude', '-p', '--model', model, '--output-format', 'json', '--tools', 'Read,Glob,Grep', '--strict-mcp-config',
               '--no-session-persistence', '--max-budget-usd', str(budget_usd)]
        p = L.run_claude(cmd, input=LINT_PROMPT, cwd=t, capture_output=True, text=True, timeout=900)
    try:
        r = json.loads(p.stdout)
    except json.JSONDecodeError:
        return {'cost': 0.0, 'contradictions': None, 'error': p.stdout[-300:]}
    m = re.search(r'\{.*\}', r.get('result', ''), re.S)
    try:
        found = json.loads(m.group(0))['contradictions'] if m else None
    except (json.JSONDecodeError, KeyError, TypeError):
        found = None
    return {'cost': float(r.get('total_cost_usd') or 0), 'contradictions': found}


def _norm(s: str) -> str:
    import re
    return re.sub(r'\s+', ' ', re.sub(r'[*`_>#-]', ' ', s.lower())).strip()


def filter_store(src: Path, dst: Path, contradictions: list[dict]) -> dict:
    """Copy the store and delete every line holding a flagged statement (deterministic; no model involved). A quote that
    spans a line break removes both lines."""
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    files = {f: f.read_text(encoding='utf-8').splitlines(keepends=True) for f in sorted(dst.rglob('*.md'))}
    drop, unmatched = {f: set() for f in files}, []
    for c in contradictions:
        q = _norm(c.get('store_quote', ''))[:60]
        hit = False
        for f, lines in files.items():
            n = [_norm(l) for l in lines]
            for i, l in enumerate(n):
                if q and q in l:
                    drop[f].add(i); hit = True
            if not hit:
                for i in range(len(n) - 1):
                    if q and q in n[i] + ' ' + n[i + 1]:
                        drop[f] |= {i, i + 1}; hit = True
        if not hit:
            unmatched.append(c.get('store_quote', '')[:120])
    removed = []
    for f, lines in files.items():
        removed += [f'{f.name}: {lines[i].strip()[:160]}' for i in sorted(drop[f])]
        f.write_text(''.join(l for i, l in enumerate(lines) if i not in drop[f]), encoding='utf-8')
    return {'removed': removed, 'unmatched': unmatched}

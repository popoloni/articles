"""Three-loop controller for an unattended spec-driven build.

L1  execution  : a coding agent (Claude Code CLI, headless) edits the game workspace.
L2  progress   : this controller reserves attempts, runs the hidden acceptance suite,
                 measures progress, detects stagnation, switches strategy once, keeps the
                 best state, and escalates.
L3  learning   : after the training milestones, a deterministic learner turns recurring
                 failure classes into brief rules (a bounded vocabulary); the candidate
                 policy is judged on a paired holdout milestone and promoted only under
                 the operator's charter.

Usage: python3 harness/loop.py run --run runs/build-01 [--executor claude|stub:reference|stub:empty]
"""
from __future__ import annotations
import argparse, fcntl, hashlib, json, os, re, shutil, subprocess, sys, threading, time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / 'spec' / 'SPEC.md'
ACCEPT = ROOT / 'acceptance'
HARNESS = ROOT / 'harness'
MILESTONES = [f'M{i}' for i in range(1, 21)]
SPEC_FILES = (SPEC, ROOT / 'spec' / 'maze.txt', ROOT / 'spec' / 'chunks.json')
DELIVERABLE = ('index.html', 'css', 'js')


def digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def tree_hash(*paths: Path) -> str:
    h = hashlib.sha256()
    for base in paths:
        files = [base] if base.is_file() else sorted(p for p in base.rglob('*') if p.is_file())
        for f in files:
            rel = f.relative_to(ROOT) if f.is_relative_to(ROOT) else f.relative_to(base if base.is_dir() else base.parent)
            h.update(str(rel).encode()); h.update(f.read_bytes())
    return h.hexdigest()


def read_json(p: Path):
    return json.loads(p.read_text(encoding='utf-8'))


def write_json(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf-8')
    tmp.replace(p)


class Audit:
    """Append-only, hash-chained JSONL log (detects accidental edits; not authenticated)."""

    def __init__(self, path: Path):
        self.path = path
        self.head = '0' * 64
        if path.exists():
            for line in path.read_text(encoding='utf-8').splitlines():
                rec = json.loads(line)
                body = {k: rec[k] for k in ('prev', 'event', 'data', 'time')}
                if rec['prev'] != self.head or rec['hash'] != digest(body):
                    raise ValueError(f'audit chain broken in {path}')
                self.head = rec['hash']

    def append(self, event: str, **data):
        body = {'prev': self.head, 'event': event, 'data': data, 'time': time.strftime('%Y-%m-%dT%H:%M:%S')}
        rec = {**body, 'hash': digest(body)}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open('a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        self.head = rec['hash']


# ---------------------------------------------------------------- spec helpers
def milestone_section(m: str) -> tuple[str, str]:
    text = SPEC.read_text(encoding='utf-8')
    mt = re.search(rf'^### {m} — (.+?)\n(.*?)(?=^### |^## |\Z)', text, re.S | re.M)
    return mt.group(1).strip(), mt.group(2).strip()


def ac_classes() -> dict:
    text = SPEC.read_text(encoding='utf-8')
    return {i: c for i, c in re.findall(r'\*\*(AC-\d+\.\d+)\*\* \[([a-z0-9-]+)\]', text)}


def scope(m: str) -> list[str]:
    return MILESTONES[:MILESTONES.index(m) + 1]


LIMIT_RE = re.compile(r"hit your [^\n]*limit", re.I)


def run_claude(cmd, **kw):
    """subprocess.run for the claude CLI that waits out a subscription usage limit instead of returning it as a failed
    attempt (added after the 17:06 limit on 2026-11-28 interrupted the validation runs). Retries the same call."""
    for _ in range(4):
        p = subprocess.run(cmd, **kw)
        m = LIMIT_RE.search(p.stdout[-3000:] or '')
        if not m:
            return p
        t = re.search(r'resets (\d{1,2})(?::(\d\d))?\s*(am|pm)', p.stdout[-3000:], re.I)
        wait = 900
        if t:
            import datetime as _dt
            h = int(t.group(1)) % 12 + (12 if t.group(3).lower() == 'pm' else 0)
            now = _dt.datetime.now()
            at = now.replace(hour=h, minute=int(t.group(2) or 0), second=0, microsecond=0)
            if at <= now:
                at += _dt.timedelta(days=1)
            wait = min((at - now).total_seconds() + 120, 6 * 3600)
        sys.stderr.write(f'[usage limit] {m.group(0)}; waiting {int(wait)} s before retrying\n'); sys.stderr.flush()
        time.sleep(wait)
    return p


# ---------------------------------------------------------------- L1 executors
class ClaudeExecutor:
    name = 'claude-cli'

    def __init__(self, charter: dict):
        self.c = charter['executor']

    def run(self, prompt: str, workspace: Path, out: Path) -> dict:
        cmd = [self.c['command'], '-p', '--output-format', 'stream-json', '--verbose', '--permission-mode', self.c['permission_mode'],
               '--tools', self.c['tools'], '--allowedTools', *self.c['allowed_bash'], '--strict-mcp-config',
               '--no-session-persistence', '--max-budget-usd', str(self.c['per_call_budget_usd'])]
        if self.c.get('model'):
            cmd += ['--model', self.c['model']]
        t0 = time.time()
        try:
            p = run_claude(cmd, input=prompt, cwd=workspace, capture_output=True, text=True, timeout=self.c['per_call_timeout_s'])
            (out / 'transcript.jsonl').write_text(p.stdout, encoding='utf-8')  # every tool call, for audit
            (out / 'executor_stderr.txt').write_text(p.stderr[-20000:], encoding='utf-8')
            events = [json.loads(l) for l in p.stdout.splitlines() if l.strip().startswith('{')]
            r = [e for e in events if e.get('type') == 'result'][-1]
            tools = Counter(c['name'] for e in events if e.get('type') == 'assistant'
                            for c in e.get('message', {}).get('content', []) if c.get('type') == 'tool_use')
            return {'ok': not r.get('is_error', False), 'cost_usd': float(r.get('total_cost_usd') or 0.0), 'cost_known': True,
                    'turns': r.get('num_turns'), 'duration_s': round(time.time() - t0), 'model': ','.join(r.get('modelUsage', {}).keys()),
                    'stop': r.get('subtype') or r.get('terminal_reason'), 'summary': str(r.get('result') or '')[:2000],
                    'permission_denials': len(r.get('permission_denials') or []), 'tool_calls': dict(tools)}
        except subprocess.TimeoutExpired:
            return {'ok': False, 'cost_usd': self.c['per_call_budget_usd'], 'cost_known': False, 'duration_s': round(time.time() - t0),
                    'stop': 'timeout', 'summary': '', 'turns': None, 'model': None, 'permission_denials': 0}
        except (json.JSONDecodeError, OSError, IndexError, ValueError) as e:
            return {'ok': False, 'cost_usd': self.c['per_call_budget_usd'], 'cost_known': False, 'duration_s': round(time.time() - t0),
                    'stop': f'executor_error: {type(e).__name__}', 'summary': '', 'turns': None, 'model': None, 'permission_denials': 0}


class StubExecutor:
    """Zero-cost executors for dry runs and tests. `plan(milestone, attempt, policy, strategy, workspace)`."""
    name = 'stub'

    def __init__(self, plan):
        self.plan = plan
        self.ctx = {}

    def run(self, prompt: str, workspace: Path, out: Path) -> dict:
        self.plan(self.ctx, workspace)
        return {'ok': True, 'cost_usd': 0.0, 'cost_known': True, 'turns': 0, 'duration_s': 0, 'model': 'stub',
                'stop': 'success', 'summary': 'stub', 'permission_denials': 0}


def copy_reference(ctx, ws: Path):
    ref = ROOT / 'operator' / 'reference256'
    for name in DELIVERABLE:
        src = ref / name
        if src.is_dir():
            shutil.copytree(src, ws / name, dirs_exist_ok=True)
        else:
            shutil.copy2(src, ws / name)


# ---------------------------------------------------------------- verifier
class Verifier:
    def run(self, workspace: Path, milestones: list[str], out: Path) -> dict:
        cmd = ['node', str(ACCEPT / 'run.mjs'), '--game', str(workspace), '--milestones', ','.join(milestones), '--out', str(out)]
        with open(os.environ.get('SPARKRUN_VERIFY_LOCK', str(ROOT / '.verify.lock')), 'w') as lk:  # one verification at a time (performance tests must not share the CPU)
            fcntl.flock(lk, fcntl.LOCK_EX)
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=2400)
            finally:
                fcntl.flock(lk, fcntl.LOCK_UN)
        (out.parent / 'verify_log.txt').write_text(p.stderr[-50000:], encoding='utf-8')
        if p.returncode != 0 or not out.exists():
            raise RuntimeError(f'verifier failed: {p.stderr[-500:]}')
        return read_json(out)


# ---------------------------------------------------------------- L2 progress control
BUILD_INTRO = """You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: {m} — {title}. Make every acceptance criterion of {m} pass and keep all criteria of earlier milestones ({earlier}) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise {m}.

Acceptance criteria of {m} (from SPEC.md section 11):
{acs}
"""
REPAIR_INTRO = """You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

STRATEGY: REPAIR. Previous attempts on milestone {m} — {title} stopped making progress. Do not rewrite or refactor working code. Work only on the failing criteria listed below, one at a time:
1. Re-read the relevant part of SPEC.md.
2. Reproduce the failure with a small node + Playwright script against index.html?test=1 using window.SparkRun (debug functions and step()).
3. Find the root cause in the code and fix it.
4. Re-run your reproduction, then move to the next criterion.

Diagnosis from the controller: failures concentrate in the classes {classes}.
"""
RULES_OF_ENGAGEMENT = """Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
"""


def build_prompt(m, policy, strategy, feedback, catalogue, classes=None, scope_ms=None, memory=None):
    title, body = milestone_section(m)
    acs = '\n'.join(l for l in body.splitlines() if l.startswith('- **AC-'))
    earlier = ', '.join(x for x in (scope_ms or scope(m)) if x != m) or 'none'
    parts = [(REPAIR_INTRO.format(m=m, title=title, classes=', '.join(classes or [])) if strategy == 'repair'
              else BUILD_INTRO.format(m=m, title=title, earlier=earlier, acs=acs))]
    if feedback:
        lines = '\n'.join(f"- {f['id']} [{f['cls']}]{' (REGRESSION: passed before)' if f.get('regression') else ''}: {f['message']}" for f in feedback)
        parts.append('An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:\n' + lines + '\n')
    parts.append(RULES_OF_ENGAGEMENT)
    rules = [r for r in catalogue if r['id'] in policy['brief_rules']]
    if rules:
        parts.append('Methodology rules (policy ' + policy['version'] + '):\n' + '\n'.join(f"- [{r['id']}] {r['text']}" for r in rules) + '\n')
    if memory:
        parts.append('Memory store ' + policy.get('memory_store', '') + ' (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):\n' + memory + '\n')
    return '\n'.join(parts)


def snapshot(ws: Path, dest: Path):
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for name in DELIVERABLE:
        src = ws / name
        if src.is_dir():
            shutil.copytree(src, dest / name)
        elif src.exists():
            shutil.copy2(src, dest / name)


def restore(src: Path, ws: Path):
    for name in DELIVERABLE:
        p = ws / name
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    for name in DELIVERABLE:
        s = src / name
        if s.is_dir():
            shutil.copytree(s, ws / name)
        elif s.exists():
            shutil.copy2(s, ws / name)


class Run:
    def __init__(self, run_dir: Path, executor, verifier, charter: dict, catalogue: list, policy: dict, seed: Path | None = None):
        self.dir, self.executor, self.verifier, self.charter, self.catalogue = run_dir, executor, verifier, charter, catalogue
        self.lock = threading.RLock()
        run_dir.mkdir(parents=True, exist_ok=True)
        self.gov = Audit(run_dir / 'governance.jsonl')
        self.state_path = run_dir / 'state.json'
        self.ledger = run_dir / 'ledger.jsonl'
        frozen = {'spec': tree_hash(*SPEC_FILES), 'acceptance': tree_hash(ACCEPT),
                  'charter': digest(charter), 'catalogue': digest(catalogue), 'selfcheck': tree_hash(HARNESS / 'selfcheck')}
        if self.state_path.exists():
            self.state = read_json(self.state_path)
            if self.state['frozen'] != frozen:
                raise SystemExit('Spec, acceptance suite, charter or catalogue changed since the run started; refusing to resume.')
        else:
            self.state = {'frozen': frozen, 'steps': {}, 'baseline_policy': policy, 'active_policy': policy, 'active_lane': 'main',
                          'policies': {policy['version']: policy}}
            write_json(self.dir / 'policies' / f"{policy['version']}.json", policy)
            seed_sha = tree_hash(seed) if seed else None
            self.gov.append('run_started', frozen=frozen, executor=executor.name, policy_sha=digest(policy), seed_sha=seed_sha)
            if seed:  # starting workspace (e.g. an accepted earlier version of the product)
                ws0 = self.lane('main')
                for name in DELIVERABLE:
                    s = seed / name
                    if s.is_dir():
                        shutil.copytree(s, ws0 / name)
                    elif s.exists():
                        shutil.copy2(s, ws0 / name)
            self.save()
        self.classes = ac_classes()

    def save(self):
        with self.lock:
            write_json(self.state_path, self.state)

    def spent(self) -> float:
        if not self.ledger.exists():
            return 0.0
        return sum(json.loads(l)['cost_usd'] for l in self.ledger.read_text().splitlines() if l.strip())

    def memory_text(self, policy: dict) -> str | None:
        sid = policy.get('memory_store')
        if not sid:
            return None
        store = self.dir / 'memory' / sid
        return '\n\n'.join(f'## {f.relative_to(store)}\n{f.read_text(encoding="utf-8").strip()}' for f in sorted(store.rglob('*.md')))

    def lane(self, name: str) -> Path:
        ws = self.dir / 'lanes' / name
        if not ws.exists():
            ws.mkdir(parents=True)
        shutil.copy2(SPEC, ws / 'SPEC.md')
        return ws

    def check_integrity(self):
        if tree_hash(*SPEC_FILES) != self.state['frozen']['spec'] or tree_hash(ACCEPT) != self.state['frozen']['acceptance']:
            raise SystemExit('Integrity violation: spec or acceptance suite changed during the run.')

    # ------------------------------------------------------------ one L2 episode
    def episode(self, key: str, m: str, policy: dict, lane: str, scope_ms: list[str] | None = None, preverify: bool = False) -> dict:
        scope_ms = scope_ms or scope(m)
        memory = self.memory_text(policy)
        if key in self.state['steps']:
            return self.state['steps'][key]
        ws = self.lane(lane)
        ep = self.dir / 'episodes' / key
        if ep.exists():  # interrupted earlier: roll back to the episode's start state and start over
            restore(ep / 'start', ws)
            ep.rename(ep.with_name(f'{key}.aborted-{int(time.time())}'))
        ep.mkdir(parents=True)
        snapshot(ws, ep / 'start')
        trace = Audit(ep / 'trace.jsonl')
        pc, budget = self.charter['progress_control'], self.charter['budget']
        cap = self.charter['executor']['per_call_budget_usd']
        trace.append('episode_started', milestone=m, policy=policy['version'], policy_sha=digest(policy), lane=lane, scope=scope_ms,
                     memory_sha=digest(memory) if memory else None)
        selfcheck = ws / 'selfcheck.mjs'
        if 'SELF-CHECK' in policy['brief_rules']:
            shutil.copy2(HARNESS / 'selfcheck' / 'selfcheck.mjs', selfcheck)
        elif selfcheck.exists():
            selfcheck.unlink()
        best, best_snap, best_failing = -1, None, []
        prev_fp, repeated, plateau, strategy, switches = None, 0, 0, 'build', 0
        feedback, history, status, reason, attempts, diag = [], [], 'escalated', 'attempt_budget_exhausted', 0, None
        if preverify:  # replay: the start state is a failing state; its verifier failures are the first feedback
            a0 = ep / 'attempt_00'; a0.mkdir()
            r0 = self.verifier.run(ws, scope_ms, a0 / 'verify.json')
            failing0 = [{'id': r['id'], 'cls': r['cls'], 'message': r['message'], 'regression': r['milestone'] != m} for r in r0['results'] if not r['pass']]
            best, best_snap, best_failing, feedback = sum(r['pass'] for r in r0['results']), ep / 'start', failing0, failing0
            prev_fp = digest(sorted((f['id'], f['message']) for f in failing0))
            trace.append('start_state_verified', passed=best, failing=[f['id'] for f in failing0])
        for n in range(1, budget['max_attempts_per_milestone'] + 1):
            if budget['total_usd'] - self.spent() < cap:
                reason = 'run_budget_exhausted'
                trace.append('budget_stop', spent=round(self.spent(), 4))
                break
            attempts = n
            att = ep / f'attempt_{n:02}'
            att.mkdir()
            trace.append('attempt_reserved', attempt=n, strategy=strategy, reserved_usd=cap)
            prompt = build_prompt(m, policy, strategy, feedback, self.catalogue, diag, scope_ms, memory)
            (att / 'prompt.md').write_text(prompt, encoding='utf-8')
            spec_before = (ws / 'SPEC.md').read_bytes()
            ex = self.executor.run(prompt, ws, att)
            with self.lock, self.ledger.open('a') as f:
                f.write(json.dumps({'episode': key, 'attempt': n, 'cost_usd': ex['cost_usd'], 'cost_known': ex['cost_known']}) + '\n')
            trace.append('executor_finished', attempt=n, **{k: ex[k] for k in ('ok', 'cost_usd', 'cost_known', 'turns', 'duration_s', 'model', 'stop', 'permission_denials')})
            write_json(att / 'executor.json', ex)
            if (ws / 'SPEC.md').read_bytes() != spec_before:
                (ws / 'SPEC.md').write_bytes(spec_before)
                trace.append('spec_tampering_reverted', attempt=n)
            self.check_integrity()
            try:
                result = self.verifier.run(ws, scope_ms, att / 'verify.json')
            except Exception as e:  # verifier failure is never counted as success
                trace.append('verifier_error', attempt=n, error=str(e)[:300])
                reason = 'verifier_error'
                break
            rows = result['results']
            failing = [{'id': r['id'], 'cls': r['cls'], 'message': r['message'], 'regression': r['milestone'] != m} for r in rows if not r['pass']]
            passed = sum(r['pass'] for r in rows)
            fp = digest(sorted((f['id'], f['message']) for f in failing))
            improved = passed > best
            if improved:
                best, best_failing = passed, failing
                best_snap = att / 'snapshot'
                snapshot(ws, best_snap)
            plateau = 0 if improved else plateau + 1
            repeated = repeated + 1 if fp == prev_fp else 1
            prev_fp = fp
            new_fail = [f['id'] for f in failing if not f['regression']]
            row = {'attempt': n, 'strategy': strategy, 'passed': passed, 'total': len(rows), 'improved': improved, 'new_failing': len(new_fail),
                   'turns': ex.get('turns'), 'duration_s': ex.get('duration_s'),
                   'failing': [f['id'] for f in failing], 'failing_classes': sorted({f['cls'] for f in failing}),
                   'regressions': [f['id'] for f in failing if f['regression']], 'fingerprint': fp,
                   'repeat_count': repeated, 'plateau': plateau, 'cost_usd': ex['cost_usd'], 'evidence_sha': digest(result)}
            history.append(row)
            trace.append('progress_measured', **row)
            if not failing:
                status, reason = 'accepted', 'all_acceptance_checks_passed'
                break
            if not improved:
                restore(best_snap, ws)  # retain the best verified state, not the latest
                trace.append('restored_best_state', attempt=n, best_passed=best)
            feedback = best_failing
            if repeated >= pc['repeat_limit'] or plateau >= pc['plateau_limit']:
                if switches < pc['strategy_switches'] and n < budget['max_attempts_per_milestone']:
                    diag = [c for c, _ in Counter(f['cls'] for f in best_failing).most_common(3)]
                    trace.append('diagnosis', classes=diag, failing=len(best_failing))
                    trace.append('strategy_changed', previous=strategy, next='repair')
                    strategy, switches = 'repair', switches + 1
                    continue
                reason = 'stagnation'
                break
        report = {'key': key, 'milestone': m, 'lane': lane, 'policy': policy['version'], 'policy_sha': digest(policy), 'scope': scope_ms,
                  'status': status, 'reason': reason, 'attempts': attempts, 'best_passed': best,
                  'cost_usd': round(sum(h['cost_usd'] for h in history), 4), 'history': history}
        trace.append('episode_finished', status=status, reason=reason, attempts=attempts, report_sha=digest(report))
        write_json(ep / 'episode.json', report)
        with self.lock:
            self.state['steps'][key] = report
            self.save()
        return report

    # ------------------------------------------------------------ L3
    def propose(self, training: list[dict]) -> tuple[dict | None, dict]:
        policy = self.state['baseline_policy']
        seen: dict[str, set] = {}
        for rep in training:
            classes = set()
            for h in rep['history']:
                classes |= set(h['failing_classes'])
                if h['regressions']:
                    classes.add('regression')
            for c in classes:
                seen.setdefault(c, set()).add(rep['milestone'])
        k = self.charter['learning']['min_witness_milestones']
        recurring = sorted(c for c, ms in seen.items() if len(ms) >= k)
        evidence = {'classes_by_milestone': {c: sorted(v) for c, v in sorted(seen.items())}, 'recurring': recurring,
                    'training_sha': digest(training)}
        add = [r['id'] for r in self.catalogue if set(r['triggers']) & set(recurring) and r['id'] not in policy['brief_rules']]
        if not add:
            return None, evidence
        version = f"v{int(policy['version'][1:]) + 1}"
        return {**policy, 'version': version, 'brief_rules': sorted(policy['brief_rules'] + add)}, evidence

    def gate(self, base: dict, cand: dict, rb: dict, rc: dict) -> dict:
        learnable = set(self.charter['learning']['learnable_fields'])
        changed = sorted(k for k in set(base) | set(cand) if base.get(k) != cand.get(k) and k != 'version')
        ids = {r['id'] for r in self.catalogue}
        checks = {
            'only_learnable_fields_changed': set(changed) <= learnable,
            'rules_only_added_from_catalogue': set(base['brief_rules']) <= set(cand['brief_rules']) <= ids,
            'both_accepted': rb['status'] == rc['status'] == 'accepted',
            'no_attempt_regression': rc['attempts'] <= rb['attempts'],
            'strict_improvement': rc['attempts'] < rb['attempts'] or rc['cost_usd'] <= 0.9 * rb['cost_usd'],
        }
        return {'baseline': base['version'], 'candidate': cand['version'], 'changed_fields': changed, 'checks': checks,
                'recommended': all(checks.values()), 'pairs': 1,
                'baseline_episode': {k: rb[k] for k in ('status', 'attempts', 'cost_usd')},
                'candidate_episode': {k: rc[k] for k in ('status', 'attempts', 'cost_usd')},
                'caveat': 'One paired milestone with a stochastic executor is an anecdote, not a statistically meaningful comparison.'}

    # ------------------------------------------------------------ orchestration
    def run(self) -> dict:
        L = self.charter['learning']
        base = self.state['baseline_policy']  # training and the holdout baseline always use the baseline policy
        for m in L['training']:
            rep = self.episode(f'{m}-{base["version"]}', m, base, 'main')
            if rep['status'] != 'accepted':
                return self.finish('escalated', f'{m} escalated: {rep["reason"]}')
        if 'learning' not in self.state['steps']:
            training = [self.state['steps'][k] for k in self.state['steps'] if k.split('-')[0] in L['training']]
            cand, evidence = self.propose(training)
            write_json(self.dir / 'learning.json', {'candidate': cand, 'evidence': evidence})
            if cand:
                write_json(self.dir / 'policies' / f"{cand['version']}.json", cand)
                self.gov.append('candidate_proposed', candidate=cand['version'], candidate_sha=digest(cand), rules=cand['brief_rules'], evidence_sha=digest(evidence))
                cand_ws = self.dir / 'lanes' / 'cand'
                if cand_ws.exists():
                    shutil.rmtree(cand_ws)
                shutil.copytree(self.lane('main'), cand_ws)  # same starting snapshot for the paired evaluation
            else:
                self.gov.append('no_candidate', evidence_sha=digest(evidence), recurring=evidence['recurring'])
            self.state['steps']['learning'] = {'candidate': cand, 'evidence': evidence}
            self.save()
        cand = self.state['steps']['learning']['candidate']
        h = L['holdout']
        rb = self.episode(f'{h}-{base["version"]}', h, base, 'main')
        if cand:
            rc = self.episode(f'{h}-{cand["version"]}', h, cand, 'cand')
            if 'gate' not in self.state['steps']:
                ev = self.gate(base, cand, rb, rc)
                write_json(self.dir / 'evaluation.json', ev)
                self.gov.append('evaluation_finished', evaluation_sha=digest(ev), recommended=ev['recommended'])
                if ev['recommended'] and L['auto_promote']:
                    self.gov.append('promotion_authorized_by_charter', approval=digest(ev), charter_sha=digest(self.charter), previous=digest(base), next=digest(cand))
                    self.state['active_policy'], self.state['active_lane'] = cand, 'cand'
                    self.gov.append('policy_promoted', policy=cand['version'], policy_sha=digest(cand))
                else:
                    self.gov.append('candidate_not_promoted', reason='gate_failed' if not ev['recommended'] else 'requires_human')
                self.state['policies'][cand['version']] = cand
                self.state['steps']['gate'] = ev
                self.save()
        lane_rep = self.state['steps'][f'{h}-{self.state["active_policy"]["version"]}']
        if lane_rep['status'] != 'accepted':
            return self.finish('escalated', f'{h} escalated: {lane_rep["reason"]}')
        for m in L['after']:
            rep = self.episode(f'{m}-{self.state["active_policy"]["version"]}', m, self.state['active_policy'], self.state['active_lane'])
            if rep['status'] != 'accepted':
                return self.finish('escalated', f'{m} escalated: {rep["reason"]}')
        return self.finish('completed', 'all milestones accepted')

    def finish(self, status: str, note: str) -> dict:
        ws = self.lane(self.state['active_lane'])
        product = self.dir / 'product'
        snapshot(ws, product)
        final = self.verifier.run(product, MILESTONES, self.dir / 'final_verify.json')
        summary = {'status': status, 'note': note, 'active_policy': self.state['active_policy']['version'],
                   'active_lane': self.state['active_lane'], 'spent_usd': round(self.spent(), 4),
                   'final_acceptance': final['summary'],
                   'episodes': {k: {x: v[x] for x in ('status', 'reason', 'attempts', 'cost_usd', 'policy')} for k, v in self.state['steps'].items() if 'history' in v}}
        write_json(self.dir / 'summary.json', summary)
        self.gov.append('run_finished', status=status, note=note, summary_sha=digest(summary))
        return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['run'])
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--executor', default='claude')
    ap.add_argument('--charter', type=Path, default=HARNESS / 'charter.json')
    ap.add_argument('--seed', type=Path, default=None)
    a = ap.parse_args()
    charter = read_json(a.charter)
    catalogue = read_json(HARNESS / 'rules.json')
    policy = read_json(HARNESS / 'policies' / 'v1.json')
    if a.executor == 'claude':
        ex = ClaudeExecutor(charter)
    elif a.executor == 'stub:reference':
        ex = StubExecutor(copy_reference)
    elif a.executor == 'stub:empty':
        ex = StubExecutor(lambda ctx, ws: None)
    else:
        raise SystemExit('unknown executor')
    summary = Run(a.run.resolve(), ex, Verifier(), charter, catalogue, policy, a.seed.resolve() if a.seed else None).run()
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()

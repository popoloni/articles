"""Unit tests for the three-loop controller, with zero-cost fake executors and verifiers."""
import copy, json, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import loop  # noqa: E402

CHARTER = json.loads((Path(__file__).parent / 'charter_unit.json').read_text())  # fixed unit-test charter, independent of the live run charter
CATALOGUE = json.loads((loop.HARNESS / 'rules.json').read_text())
V1 = {'version': 'v1', 'brief_rules': []}
CLS = loop.ac_classes()


class FakeExecutor:
    name = 'fake'

    def __init__(self, cost=1.0, action=None, before=None):
        self.calls, self.cost, self.action, self.before = [], cost, action, before

    def run(self, prompt, ws, out):
        self.calls.append(prompt)
        n = len(self.calls)
        if self.before:
            self.before(ws, n)
        (ws / 'js').mkdir(exist_ok=True)
        (ws / 'js' / 'game.js').write_text(f'// attempt {n}\n')
        if self.action:
            self.action(ws, n)
        return {'ok': True, 'cost_usd': self.cost, 'cost_known': True, 'turns': 1, 'duration_s': 0, 'model': 'fake',
                'stop': 'success', 'summary': '', 'permission_denials': 0}


class FakeVerifier:
    """failing(ws, milestones, call_no) -> {ac_id: message}"""

    def __init__(self, failing):
        self.failing, self.calls = failing, 0

    def run(self, ws, milestones, out):
        self.calls += 1
        bad = self.failing(ws, milestones, self.calls)
        rows = [{'id': i, 'milestone': 'M' + i.split('-')[1].split('.')[0], 'cls': c, 'title': '', 'pass': i not in bad, 'message': bad.get(i, ''), 'ms': 1}
                for i, c in CLS.items() if 'M' + i.split('-')[1].split('.')[0] in milestones]
        res = {'summary': {'total': len(rows), 'passed': sum(r['pass'] for r in rows)}, 'results': rows}
        out.write_text(json.dumps(res))
        return res


def make_run(tmp, executor, verifier, charter=None):
    return loop.Run(Path(tmp) / 'run', executor, verifier, charter or copy.deepcopy(CHARTER), CATALOGUE, V1)


class EpisodeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def test_accepted_first_attempt(self):
        r = make_run(self.tmp, FakeExecutor(), FakeVerifier(lambda *a: {}))
        rep = r.episode('M1-v1', 'M1', V1, 'main')
        self.assertEqual((rep['status'], rep['attempts']), ('accepted', 1))
        loop.Audit(r.dir / 'episodes' / 'M1-v1' / 'trace.jsonl')  # chain verifies

    def test_stagnation_switches_to_repair_once_then_escalates(self):
        ex = FakeExecutor()
        r = make_run(self.tmp, ex, FakeVerifier(lambda *a: {'AC-1.6': 'tick changed'}))
        rep = r.episode('M1-v1', 'M1', V1, 'main')
        self.assertEqual((rep['status'], rep['reason'], rep['attempts']), ('escalated', 'stagnation', 3))
        self.assertEqual([h['strategy'] for h in rep['history']], ['build', 'build', 'repair'])
        self.assertIn('STRATEGY: REPAIR', ex.calls[2])
        self.assertIn('AC-1.6 [timing]: tick changed', ex.calls[1])

    def test_progress_keeps_going_until_accepted(self):
        fails = [{'AC-1.4': 'a', 'AC-1.5': 'b', 'AC-1.6': 'c'}, {'AC-1.5': 'b', 'AC-1.6': 'c'}, {'AC-1.6': 'c'}, {}]
        r = make_run(self.tmp, FakeExecutor(), FakeVerifier(lambda ws, ms, n: fails[n - 1]))
        rep = r.episode('M1-v1', 'M1', V1, 'main')
        self.assertEqual((rep['status'], rep['attempts']), ('accepted', 4))
        self.assertTrue(all(h['strategy'] == 'build' for h in rep['history']))

    def test_worse_attempt_is_rolled_back_to_best_state(self):
        fails = [{'AC-1.4': 'a'}, {'AC-1.4': 'a', 'AC-1.5': 'b'}, {}]
        r = make_run(self.tmp, FakeExecutor(), FakeVerifier(lambda ws, ms, n: fails[n - 1]))
        ex_ws = r.lane('main')
        r.episode('M1-v1', 'M1', V1, 'main')
        events = [json.loads(l)['event'] for l in (r.dir / 'episodes' / 'M1-v1' / 'trace.jsonl').read_text().splitlines()]
        self.assertIn('restored_best_state', events)
        self.assertEqual((ex_ws / 'js' / 'game.js').read_text(), '// attempt 3\n')

    def test_rollback_content(self):
        fails = [{'AC-1.4': 'a'}, {'AC-1.4': 'a', 'AC-1.5': 'b'}, {}]
        seen = {}
        ex = FakeExecutor(before=lambda ws, n: seen.setdefault(n, (ws / 'js' / 'game.js').read_text() if (ws / 'js' / 'game.js').exists() else None))
        r = make_run(self.tmp, ex, FakeVerifier(lambda ws, ms, n: fails[n - 1]))
        r.episode('M1-v1', 'M1', V1, 'main')
        self.assertEqual(seen[3], '// attempt 1\n')  # attempt 2 was worse, so attempt 3 started from attempt 1's state

    def test_run_budget_stop(self):
        ch = copy.deepcopy(CHARTER); ch['budget']['total_usd'] = 20
        r = make_run(self.tmp, FakeExecutor(cost=9), FakeVerifier(lambda *a: {'AC-1.4': 'x'}), ch)
        rep = r.episode('M1-v1', 'M1', V1, 'main')
        self.assertEqual((rep['status'], rep['reason']), ('escalated', 'run_budget_exhausted'))
        self.assertLessEqual(r.spent(), 20)

    def test_spec_tampering_is_reverted(self):
        def tamper(ws, n):
            (ws / 'SPEC.md').write_text('hacked')
        r = make_run(self.tmp, FakeExecutor(action=tamper), FakeVerifier(lambda *a: {}))
        r.episode('M1-v1', 'M1', V1, 'main')
        self.assertEqual((r.lane('main') / 'SPEC.md').read_text(), loop.SPEC.read_text())
        self.assertIn('spec_tampering_reverted', (r.dir / 'episodes' / 'M1-v1' / 'trace.jsonl').read_text())

    def test_interrupted_episode_restarts_from_its_start_snapshot(self):
        r = make_run(self.tmp, FakeExecutor(), FakeVerifier(lambda *a: {}))
        ws = r.lane('main')
        (ws / 'index.html').write_text('before')
        ep = r.dir / 'episodes' / 'M1-v1'
        loop.snapshot(ws, ep / 'start')
        (ws / 'index.html').write_text('half-written')
        r2 = make_run(self.tmp, FakeExecutor(), FakeVerifier(lambda *a: {}))
        r2.episode('M1-v1', 'M1', V1, 'main')
        self.assertTrue(any(p.name.startswith('M1-v1.aborted-') for p in (r.dir / 'episodes').iterdir()))

    def test_resume_refuses_changed_charter(self):
        make_run(self.tmp, FakeExecutor(), FakeVerifier(lambda *a: {}))
        ch = copy.deepcopy(CHARTER); ch['budget']['total_usd'] = 999
        with self.assertRaises(SystemExit):
            make_run(self.tmp, FakeExecutor(), FakeVerifier(lambda *a: {}), ch)


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.r = make_run(tempfile.mkdtemp(), FakeExecutor(), FakeVerifier(lambda *a: {}))

    @staticmethod
    def rep(m, classes, regressions=()):
        return {'milestone': m, 'history': [{'failing_classes': classes, 'regressions': list(regressions)}, {'failing_classes': [], 'regressions': []}]}

    def test_recurring_class_in_two_milestones_adds_rules(self):
        cand, ev = self.r.propose([self.rep('M1', ['timing']), self.rep('M2', ['timing', 'dom']), self.rep('M3', [])])
        self.assertEqual(ev['recurring'], ['timing'])
        self.assertEqual((cand['version'], cand['brief_rules']), ('v2', ['R-TIME']))

    def test_single_milestone_evidence_is_not_enough(self):
        cand, ev = self.r.propose([self.rep('M1', ['ai', 'ai']), self.rep('M2', []), self.rep('M3', ['dom'])])
        self.assertIsNone(cand)

    def test_regressions_enable_self_check(self):
        cand, _ = self.r.propose([self.rep('M2', ['rules'], ['AC-1.3']), self.rep('M3', ['ai'], ['AC-2.1'])])
        self.assertIn('SELF-CHECK', cand['brief_rules'])
        self.assertIn('R-REGRESS', cand['brief_rules'])

    def test_gate(self):
        v2 = {'version': 'v2', 'brief_rules': ['R-TIME']}
        ok = self.r.gate(V1, v2, {'status': 'accepted', 'attempts': 3, 'cost_usd': 9}, {'status': 'accepted', 'attempts': 1, 'cost_usd': 4})
        self.assertTrue(ok['recommended'])
        same = self.r.gate(V1, v2, {'status': 'accepted', 'attempts': 1, 'cost_usd': 4}, {'status': 'accepted', 'attempts': 1, 'cost_usd': 3.9})
        self.assertFalse(same['recommended'])
        cheaper = self.r.gate(V1, v2, {'status': 'accepted', 'attempts': 1, 'cost_usd': 4}, {'status': 'accepted', 'attempts': 1, 'cost_usd': 3.5})
        self.assertTrue(cheaper['recommended'])
        sneaky = self.r.gate(V1, {'version': 'v2', 'brief_rules': ['R-TIME'], 'max_attempts': 9}, {'status': 'accepted', 'attempts': 3, 'cost_usd': 9}, {'status': 'accepted', 'attempts': 1, 'cost_usd': 4})
        self.assertFalse(sneaky['recommended'])
        made_up = self.r.gate(V1, {'version': 'v2', 'brief_rules': ['R-INVENTED']}, {'status': 'accepted', 'attempts': 3, 'cost_usd': 9}, {'status': 'accepted', 'attempts': 1, 'cost_usd': 4})
        self.assertFalse(made_up['recommended'])


class EndToEndTests(unittest.TestCase):
    def test_full_run_learns_promotes_and_finishes(self):
        tmp = tempfile.mkdtemp()
        ex = FakeExecutor()
        state = {'first': {}}

        def failing2(ws, ms, n):
            m = ms[-1]
            key = (m, ws.name)
            if ex.calls and '[R-TIME]' in ex.calls[-1]:
                return {}
            first = {'M1': 'AC-1.6', 'M2': 'AC-2.11', 'M3': 'AC-3.8', 'M4': 'AC-4.4'}
            if m in first and key not in state['first'] and ws.name != 'product':
                state['first'][key] = True
                return {first[m]: 'off by one tick'}
            return {}
        r = make_run(tmp, ex, FakeVerifier(failing2))
        summary = r.run()
        self.assertEqual(summary['status'], 'completed')
        self.assertEqual(summary['active_policy'], 'v2')
        ev = json.loads((r.dir / 'evaluation.json').read_text())
        self.assertTrue(ev['recommended'])
        self.assertEqual((ev['baseline_episode']['attempts'], ev['candidate_episode']['attempts']), (2, 1))
        gov = [json.loads(l)['event'] for l in (r.dir / 'governance.jsonl').read_text().splitlines()]
        self.assertEqual(gov, ['run_started', 'candidate_proposed', 'evaluation_finished', 'promotion_authorized_by_charter', 'policy_promoted', 'run_finished'])
        self.assertIn('M5-v2', summary['episodes'])
        self.assertTrue((r.dir / 'product' / 'js' / 'game.js').exists())
        # resuming a finished run re-uses every recorded step
        calls = len(ex.calls)
        make_run(tmp, ex, FakeVerifier(failing2)).run()
        self.assertEqual(len(ex.calls), calls)

    def test_no_recurring_failures_means_no_candidate(self):
        tmp = tempfile.mkdtemp()
        r = make_run(tmp, FakeExecutor(), FakeVerifier(lambda *a: {}))
        summary = r.run()
        self.assertEqual((summary['status'], summary['active_policy']), ('completed', 'v1'))
        self.assertIn('no_candidate', (r.dir / 'governance.jsonl').read_text())
        self.assertNotIn('M4-v2', summary['episodes'])


if __name__ == '__main__':
    unittest.main()

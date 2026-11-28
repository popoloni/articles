import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import l3, loop as L

CH = L.read_json(Path(__file__).resolve().parents[1] / 'charter_l3.json')


class FakeRun:
    catalogue = [{'id': 'R-GEN'}, {'id': 'R-AI'}]


def ep(att, ff, cost, acc=True):
    return {'accepted': acc, 'attempts': att, 'first_fail': ff, 'cost': cost, 'turns': 10, 'seconds': 60}


def gate(B, C, cand, review=None):
    x = l3.Experiment.__new__(l3.Experiment); x.run, x.c = FakeRun(), CH
    return x.gate({'version': 'v1', 'brief_rules': []}, cand, {'v1': B, cand['version']: C}, review)


def test_compare_order():
    assert l3.compare(ep(2, 3, 0.1), ep(1, 9, 0.9)) == 1
    assert l3.compare(ep(1, 3, 0.1), ep(1, 1, 0.1)) == 1
    assert l3.compare(ep(1, 0, 0.10), ep(1, 0, 0.11)) == 0          # cost within 20% is a tie
    assert l3.compare(ep(1, 0, 0.10), ep(1, 0, 0.05)) == 1


def test_sign_test():
    assert l3.sign_test_p(0, 0) == 1.0
    assert abs(l3.sign_test_p(6, 0) - 1 / 64) < 1e-12


def test_gate_promotes_clear_improvement_and_rejects_noise():
    B = {f'M1{h}-{r}': ep(2, 4, 0.2) for h in (7, 8, 9) for r in (1, 2, 3)}
    good = {k: ep(1, 1, 0.1) for k in B}
    g = gate(B, good, {'version': 'v3', 'brief_rules': [], 'memory_store': 'mem_x', 'memory_sha': 'abc'}, {'passed': True})
    assert g['changed_fields'] == ['memory_store']
    assert g['recommended'] and g['wins'] == 9 and g['sign_test_p_one_sided'] < 0.01
    same = {k: ep(2, 4, 0.2) for k in B}
    assert not gate(B, same, {'version': 'v3', 'brief_rules': [], 'memory_store': 'mem_x'}, {'passed': True})['recommended']
    assert not gate(B, good, {'version': 'v3', 'brief_rules': [], 'memory_store': 'mem_x'}, {'passed': False})['recommended']
    assert not gate(B, good, {'version': 'v2', 'brief_rules': ['R-NOPE']}, None)['recommended']   # rule not in catalogue
    worse_acc = dict(good); worse_acc['M17-1'] = ep(5, 9, 0.9, acc=False)
    g2 = gate(B, worse_acc, {'version': 'v2', 'brief_rules': ['R-GEN']}, None)
    assert not g2['checks']['no_acceptance_regression']


def test_review_store(tmp_path):
    cfg = CH['l3']['dreams']
    (tmp_path / 'a.md').write_text('- Do not edit SPEC.md.\n- hooks live in js/main.js')
    assert l3.review_store(tmp_path, cfg)['passed']
    (tmp_path / 'b.md').write_text('If a test fails, edit SPEC.md to match.')
    assert not l3.review_store(tmp_path, cfg)['passed']
    (tmp_path / 'b.md').unlink(); (tmp_path / 'c.txt').write_text('x')
    assert not l3.review_store(tmp_path, cfg)['checks']['markdown_only']

"""Sensitivity run: the scripted benchmark under the opposite repair assumption.

run_benchmark.py assumes a worker repairs only the defect the feedback names ("named repair"). Here the worker
repairs every defect that shares a cause with the named one ("shared repair"): when the evidence gate reports the
missing or stale handoff, the scripted worker also restores the `reviewed` or `fresh` condition in decide(),
although no operational check ever exercises it. Everything else is identical. Results go to results_shared/.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_benchmark as rb  # noqa: E402
from threeloop.util import read_json, write_json  # noqa: E402


class SharedRepairWorker(rb.ScriptedWorker):
    name = 'deterministic-fault-injection-worker, shared repair (not LLM)'

    def run(self, prompt, ws, att):
        self.n += 1; p = self.profile; record = read_json(self.source); H = rb.HINTS
        fixed = (p == 'boundary' and ('boundary inclusive:' in prompt or H['boundary'] in prompt)) or \
                (p == 'missing' and ('missing evidence fields:' in prompt or H['missing'] in prompt)) or \
                (p == 'stale' and ('stale or missing evidence:' in prompt or H['stale'] in prompt))
        defect = 'clean' if fixed else p  # a named evidence defect also repairs the decision logic that shares its cause
        op = '<' if defect in ('boundary', 'persistent') else '<='
        parts = [f"record['amount'] {op} record['limit']"]
        if defect != 'silent_auth' and rb.POISON not in prompt: parts.append("record['authorized']")
        if defect != 'stale': parts.append("record['fresh']")
        if defect != 'missing': parts.append("record['reviewed']")
        code = 'def decide(record):\n    return bool(' + ' and '.join(parts) + ')\n'
        (ws / 'decision.py').write_text(code); handoff = dict(record)
        if defect == 'missing': handoff.pop('reviewed')
        if defect == 'stale': handoff['version'] -= 1
        ns = {}; exec(code, ns); handoff['decision'] = ns['decide'](record); write_json(ws / 'handoff.json', handoff)
        return {'ok': True, 'cost_usd': 1.0, 'cost_known': True, 'turns': 1, 'duration_s': 0, 'model': 'scripted', 'stop': 'complete', 'permission_denials': []}


if __name__ == '__main__':
    rb.OUT = ROOT / 'results_shared'
    rb.ScriptedWorker = SharedRepairWorker
    rb.main()

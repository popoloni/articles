"""Re-run the judges on finished runs without calling any model (see amendment 1 of PREREGISTRATION.md).

    python3 rejudge.py OUT_DIR
Keeps the agent's cost, time and turns from agent.json; replaces the verdict fields in judge.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_examples import CONDITIONS, JUDGES  # noqa: E402

out = Path(sys.argv[1])
for run in sorted(out.glob("*-[0-9][0-9]")):
    if not (run / "judge.json").exists():
        continue
    cond = run.name.rsplit("-", 1)[0]
    kind = CONDITIONS[cond][0]
    verdict = JUDGES["brownfield"].judge(run) if kind == "brownfield" else JUDGES["greenfield"].judge(run, kind)
    agent = json.loads((run / "agent.json").read_text())
    verdict.update(cost_usd=agent["cost_usd"], seconds=agent["seconds"], turns=agent["turns"], outside_paths=agent["outside_paths"], rc=agent["rc"])
    (run / "judge.json").write_text(json.dumps(verdict, indent=1))
    print(run.name, "re-judged")

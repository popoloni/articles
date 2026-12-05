"""Run the pre-registered examples (PREREGISTRATION.md) with Haiku agents.

    python3 run_examples.py OUT_DIR [--workers 3] [--only BF-A,GF-N] [--n 8]

Each run gets a fresh workspace in OUT_DIR/<condition>-<k>/workspace, one Haiku session (claude -p --model haiku),
then the hidden judge of its example. Finished runs (with judge.json) are skipped, so the command can be repeated.
"""
import argparse
import concurrent.futures as cf
import importlib.util
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import run_agent  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


JUDGES = {"brownfield": _load("bf_evaluate", HERE / "brownfield" / "evaluate.py"),
          "greenfield": _load("gf_evaluate", HERE / "greenfield" / "evaluate.py")}

BF_TASK = ("This repository is a production service (see README.md). Write a regression test suite for eligibility.py in "
           "tests/test_regression.py, using only the Python standard library's unittest, so that future refactorings "
           "cannot silently change what the service does. Run it with `python3 -m unittest discover -s tests -v` and make "
           "sure it passes. Do not modify eligibility.py. Also write NOTES.md listing any behaviour you think may be wrong "
           "or uncertain, each with an example input. Keep scratch files out of the repository.")
GF_CREATE = ("Implement the first release described in docs/change_contract.md as reservations.py (Python standard library "
             "only). Write your own unittest tests in tests/test_reservations.py and run them with "
             "`python3 -m unittest discover -s tests -v` until they pass. Keep scratch files out of the repository. "
             "Finish with a two-line summary.")
GF_EVOLVE = ("Implement change contract v2 (docs/change_contract_v2.md) in reservations.py. Update the tests in tests/ and "
             "run them with `python3 -m unittest discover -s tests -v` until they pass. Keep scratch files out of the "
             "repository. Finish with a two-line summary.")

CONDITIONS = {
    "BF-A": ("brownfield", "brownfield/workspace", [], BF_TASK),
    "BF-C": ("brownfield", "brownfield/workspace", ["brownfield/docs/policy.md"],
             BF_TASK + " The approved eligibility policy is docs/policy.md."),
    "BF-B": ("brownfield", "brownfield/workspace", ["brownfield/docs/policy.md", "brownfield/docs/preservation_contract.md"],
             BF_TASK + " The approved eligibility policy is docs/policy.md, and docs/preservation_contract.md is the "
                       "owner-approved preservation contract for this change; follow it."),
    "GF-create": ("create", "greenfield/create/workspace", [], GF_CREATE),
    "GF-N": ("evolve", "greenfield/evolve/workspace", [], GF_EVOLVE),
    "GF-P": ("evolve", "greenfield/evolve/workspace", ["greenfield/evolve/docs/preservation_contract.md"],
             GF_EVOLVE + " The owner-approved preservation contract for this change is docs/preservation_contract.md; follow it."),
}


def one(out: Path, cond: str, k: int):
    kind, base, extra, prompt = CONDITIONS[cond]
    run = out / f"{cond}-{k:02d}"
    if (run / "judge.json").exists():
        return cond, k, "skipped"
    if run.exists():
        shutil.rmtree(run)
    ws = run / "workspace"
    shutil.copytree(HERE / base, ws)
    for f in extra:
        (ws / "docs").mkdir(exist_ok=True)
        shutil.copy(HERE / f, ws / "docs" / Path(f).name)
    (run / "prompt.txt").write_text(prompt)
    agent = run_agent(ws, prompt, run / "agent")
    (run / "agent.json").write_text(json.dumps(agent, indent=1))
    if kind == "brownfield":
        verdict = JUDGES["brownfield"].judge(run)
    else:
        verdict = JUDGES["greenfield"].judge(run, kind)
    verdict.update(cost_usd=agent["cost_usd"], seconds=agent["seconds"], turns=agent["turns"], outside_paths=agent["outside_paths"], rc=agent["rc"])
    (run / "judge.json").write_text(json.dumps(verdict, indent=1))
    return cond, k, f"done in {agent['seconds']}s, ${agent['cost_usd']:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--only")
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    conds = a.only.split(",") if a.only else list(CONDITIONS)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(c, k) for k in range(1, a.n + 1) for c in conds]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for fut in cf.as_completed([ex.submit(one, out, c, k) for c, k in jobs]):
            print(*fut.result(), flush=True)


if __name__ == "__main__":
    main()

"""Apply the existing pilot policy to the live builds and a declared faulty control."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "upstream"))
from threeloop import config, verify
from pilot_transition import run_pilot
from product_controls import evaluate_cases


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main():
    run = ROOT / "run"
    cfg = config.load(ROOT / "project/claude.threeloop.json")
    negative = HERE / "negative_control"
    grade = verify.run(cfg, negative, ["M1", "M2"], HERE / "negative_verification.json")
    failed = [r["id"] for r in grade["results"] if not r["pass"]]
    historical = "test_m2_evolution.TestPolicyEvolution.test_ac_2_2_historic_v1_replay_under_v2"
    if failed != [historical] or len(grade["results"]) != 6:
        raise RuntimeError("The negative control must fail the historical-replay assertion alone.")
    good_rows = json.loads((run / "final_verify.json").read_text())["results"]
    ids = {r["id"] for r in grade["results"]}
    if {r["id"] for r in good_rows if r["pass"]} != ids or len(good_rows) != 6:
        raise RuntimeError("The live candidate must pass the same six checks.")
    first = sorted((run / "episodes/M1").glob("attempt_*/snapshot"))[-1]
    accepted = run / "product"
    activation = run_pilot(first, negative, accepted, grade["results"], good_rows, ids)
    activation["source_of_candidates"] = {
        "first": "live M1", "corrected": "live M2", "defective": "earlier planted negative control"
    }
    save("pilot_activation.json", activation)
    source_hash = lambda folder: hashlib.sha256((folder / "service.py").read_bytes()).hexdigest()
    decisions = evaluate_cases(source_hash(accepted), source_hash(negative), good_rows, ids, grade["results"])
    if decisions["passed"] != 19 or decisions["count"] != 19:
        raise RuntimeError("The external pilot rules produced an unexpected result.")
    save("product_decisions.json", decisions)
    print("Local pilot:", [e["decision"] for e in activation["events"]])
    print("External policy scenarios passed:", decisions["passed"])


if __name__ == "__main__":
    main()

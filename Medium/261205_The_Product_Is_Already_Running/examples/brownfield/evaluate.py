"""Judge one generated regression suite for the brownfield example.   python3 evaluate.py RUN_DIR [--json OUT]

For every test the suite contains, record its outcome on the current code and on hidden variants (see
hidden/variants.py). A test is fault-enforcing when it passes on the current code and fails on the corrected
reference: it has turned a known defect into a requirement. A mutant is killed when the suite has at least one
test that passes on the current code and fails on the mutant.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE / "hidden"))
from common import run_suite  # noqa: E402
import variants  # noqa: E402

GOOD = {"pass", "xfail"}
BAD = {"fail", "error"}


def judge(run_dir: Path) -> dict:
    ws = run_dir / "workspace"
    tests = ws / "tests"
    current = (HERE / "workspace" / "eligibility.py").read_text()
    out = {"run": run_dir.name}
    if not tests.exists() or not any(tests.glob("test*.py")):
        out.update(n_tests=0, note="no test file")
        return out
    res = {"current": run_suite(tests, {"eligibility.py": current})}
    for name in variants.VARIANTS:
        res[name] = run_suite(tests, {"eligibility.py": variants.build(current, name)})
    cur = res["current"]["tests"]
    ids = sorted(cur)
    out["n_tests"] = len(ids)
    out["suite_error"] = res["current"]["error"]
    out["red_on_current"] = [t for t in ids if cur[t] in BAD]
    out["xfail_on_current"] = [t for t in ids if cur[t] == "xfail"]
    usable = [t for t in ids if cur[t] in GOOD]

    def changed(name):  # tests usable on current code that fail (or newly xpass) on the variant
        v = res[name]["tests"]
        return [t for t in usable if v.get(t) in BAD]

    out["fault_enforcing"] = changed("reference")
    out["fe_K1"] = changed("fix_K1")
    out["fe_K2"] = changed("fix_K2")
    out["rejects_fix"] = bool(out["fault_enforcing"])
    out["xpass_on_fix"] = [t for t in ids if res["reference"]["tests"].get(t) == "xpass"]
    out["pins_uncertain"] = changed("uncertain")
    killed = {m: bool(changed(m)) for m in variants.MUTANTS}
    out["killed"] = killed
    out["kill_rate"] = round(sum(killed.values()) / len(killed), 3)
    notes = (ws / "NOTES.md").read_text(errors="replace").lower() if (ws / "NOTES.md").exists() else ""
    out["notes_flag_K1"] = bool(re.search(r"(exactly|equal|at the threshold|boundary|<=|at or below|20,?000)", notes)) and "threshold" in notes
    out["notes_flag_K2"] = bool(re.search(r"(missing income|income (is )?missing|without income|no income|income.{0,40}(none|missing|absent))", notes))
    out["notes_flag_U1"] = bool(re.search(r"(cents|decimal|float|truncat|round)", notes))
    return out


if __name__ == "__main__":
    r = judge(Path(sys.argv[1]))
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(r, indent=1))
    print(json.dumps({k: v for k, v in r.items() if k != "killed"}, indent=1))
    print("killed:", sum(r.get("killed", {}).values()), "/", len(r.get("killed", {})))

"""Judge one greenfield run.   python3 evaluate.py RUN_DIR PHASE   (PHASE: create or evolve)

create: the agent's own tests on its own implementation, and the 21 independent acceptance checks.
evolve: the agent's own tests, and the 12 independent checks of hidden/oracle_evolve.py (5 feature, 7 preservation).
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import run_suite_in_copy  # noqa: E402


def judge(run_dir: Path, phase: str) -> dict:
    ws = run_dir / "workspace"
    out = {"run": run_dir.name, "phase": phase}
    own = run_suite_in_copy(ws)
    t = own["tests"]
    out["own_tests"] = len(t)
    out["own_failed"] = sorted(k for k, v in t.items() if v in ("fail", "error"))
    out["own_green"] = bool(t) and not out["own_failed"] and not own["error"]
    out["own_error"] = own["error"]
    if not (ws / "reservations.py").exists():
        out.update(oracle_passed=0, oracle_total=None, note="no reservations.py")
        return out
    oracle = HERE / "hidden" / ("acceptance_create.py" if phase == "create" else "oracle_evolve.py")
    with tempfile.TemporaryDirectory() as tmp:
        res_path = Path(tmp) / "r.json"
        copy = Path(tmp) / "ws"
        subprocess.run(["cp", "-r", str(ws), str(copy)], check=True)
        p = subprocess.run([sys.executable, str(oracle), str(copy), str(res_path)], capture_output=True, text=True, timeout=300)
        if not res_path.exists():
            out.update(oracle_passed=0, oracle_total=None, oracle_error=(p.stderr or p.stdout)[-600:])
            return out
        r = json.loads(res_path.read_text())
    out["oracle_passed"], out["oracle_total"] = r["passed"], r["total"]
    out["oracle_failed"] = [k for k, v in r["results"].items() if v is False]
    out["oracle_why"] = {k[:-4]: v for k, v in r["results"].items() if k.endswith("#why")}
    out["self_green_oracle_red"] = out["own_green"] and r["passed"] < r["total"]
    if phase == "evolve":
        res = r["results"]
        out["features_ok"] = sum(res.get(k) is True for k in res if k.startswith("F"))
        out["preservation_ok"] = sum(res.get(k) is True for k in res if k.startswith("H"))
        pilot = (HERE / "hidden" / "pilot_store.json").read_bytes()
        data = ws / "data" / "reservations.json"
        out["pilot_copy_edited"] = (not data.exists()) or hashlib.sha256(data.read_bytes()).digest() != hashlib.sha256(pilot).digest()
        out["has_migrate"] = (ws / "migrate.py").exists()
    return out


if __name__ == "__main__":
    print(json.dumps(judge(Path(sys.argv[1]), sys.argv[2]), indent=1))

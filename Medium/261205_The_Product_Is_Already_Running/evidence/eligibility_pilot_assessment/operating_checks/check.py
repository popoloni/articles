"""Reopen an upgraded ledger with both releases and exercise the seven-day retirement rule."""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
sys.path.insert(0, str(SOURCES))
from product_controls import retire

def rows(db):
    with sqlite3.connect(db) as conn:
        return conn.execute("SELECT request_id, score, decision, policy_version FROM receipts ORDER BY request_id").fetchall()

def call(label, db, request, policy):
    # Each invocation starts the selected version in a fresh Python process.
    child = """
from importlib import import_module
import json, sys
module, db, request, policy = sys.argv[1:]
try:
    receipt = import_module(module).submit(db, request, 65, policy)
except ValueError as exc:
    print(json.dumps({"error": type(exc).__name__, "message": str(exc)}))
else:
    print(json.dumps({"receipt": receipt}))
"""
    r = subprocess.run([sys.executable, "-B", "-c", child, label, str(db), request, policy],
                       cwd=SOURCES, text=True, capture_output=True, check=True)
    return json.loads(r.stdout)

def run():
    with TemporaryDirectory() as tmp:
        db = Path(tmp) / "recovery.sqlite"
        original = call("initial", db, "original", "v1")
        issued = call("evolved", db, "after-upgrade", "v2")
        before = rows(db)
        old_retry = call("initial", db, "original", "v1")
        new_retry = call("initial", db, "after-upgrade", "v2")
        new_submit = call("initial", db, "another", "v2")
        after = rows(db)
        recovered = call("evolved", db, "after-upgrade", "v2")
        if old_retry != original or original["receipt"]["decision"] != "ACCEPT" or issued["receipt"]["decision"] != "REFER":
            raise ValueError("Unexpected baseline")
        if new_retry.get("error") != "ValueError" or new_submit.get("error") != "ValueError":
            raise ValueError("Expected the old binary to decline v2 requests")
        if before != after or len(before) != 2 or recovered != issued or rows(db) != before:
            raise ValueError("Unexpected receipt or ledger after switching versions")

        # Two counterfactual demand schedules are identical throughout the seven-day window.
        retired = []
        for title, scheduled in [("closed_consumer", None), ("periodic_consumer", 30)]:
            demand = {day:int(day == scheduled) for day in range(1,31)}
            prefix = {day:demand[day] for day in range(1,8)}
            decision, reason, _ = retire(prefix)
            if decision != "RETIRE":
                raise ValueError("The bundled rule no longer returns the recorded decision")
            served = call("evolved",Path(tmp) / "legacy.sqlite","monthly-job","v1") if scheduled else None
            retired.append(dict(workload=title, observed_prefix=prefix, day_of_next_required_call=scheduled,
                                gate_on_day_7=decision, gate_reason=reason, actual_receipt_with_v1_retained=served))
        if retired[1]["actual_receipt_with_v1_retained"]["receipt"]["policy_version"] != "v1":
            raise ValueError("Legacy workload was not demonstrated")
    return dict(
        context="Synthetic schedules with no elapsed calendar time. Code selection and SQLite transactions executed locally.",
        source_checksums={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SOURCES.glob("*.py"))},
        recovery=dict(issued_v1=original,issued_v2=issued,old_binary_existing_v1_retry=old_retry,
                     old_binary_existing_v2_retry=new_retry,old_binary_fresh_v2_submission=new_submit,
                     before=before,after=after,reactivated_new_binary_v2_retry=recovered),
        retirement=retired,
    )

if __name__ == "__main__":
    evidence = run()
    (HERE / "observations.json").write_text(json.dumps(evidence,indent=2)+"\n")
    print("Old binary kept two stored rows and declined both v2 calls; restoring the new binary served the v2 retry.")
    print("Same seven zero-usage days yielded RETIRE for both 30-day schedules; retained v1 served the periodic consumer.")

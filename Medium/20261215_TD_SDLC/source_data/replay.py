"""Finite-domain check of the trusted TD-SDLC v0.1 eligibility example, Python 3.11+.

python3 -I -B -S replay.py path/to/examples/eligibility --out new-results.json

Use a fresh output name. Runs only the pinned fixtures and unittest suite plus one
deliberate mutation in temporary directories. There is no sandbox or live model.
Exit 0 means the specified positive and negative controls reproduced as expected.
"""
import argparse
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
import tempfile

PIN = "815b300078f4d3faac1a5c4cf82438b7468eb62b056d358b38ec74faa20d8efa"
SCORES = range(101)

# Synthetic challenge only. An erroneous write treats zero like an absent value.
# The return path continues to use the original version read before that write.
MUTATION = '''            if not stored_score:
                db.execute("UPDATE receipts SET policy_version = ? WHERE request_id = ?",
                           (policy_version, request_id))
            policy_version = stored_version'''

RUN_FIXED = """
import json, sys, unittest
class Result(unittest.TestResult):
    def addSuccess(self, test):
        passed.append(test.id())
passed = []
r = Result()
unittest.defaultTestLoader.discover('tests', pattern=sys.argv[1]).run(r)
print(json.dumps(dict(passed_ids=sorted(passed), failed_ids=sorted(t.id() for t, _ in r.failures),
     total=r.testsRun, other=len(r.errors)+len(r.skipped)+len(r.unexpectedSuccesses)+len(r.expectedFailures))))
"""


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def inputs(root):
    paths = ["contract/checks.json", "contract/SPEC.md",
             "fixtures/v1.py", "fixtures/v2.py", "fixtures/v2_fault.py"]
    paths += [p.relative_to(root).as_posix() for p in (root/"contract/hidden_tests").glob("*.py")]
    files = {path: (root/path).read_bytes() for path in paths}
    hashes = {path: sha256(value).hexdigest() for path, value in files.items()}
    require(sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest() == PIN,
            "Expected the original v0.1 fixtures, contract and tests.")
    return files


def fixed_tests(workspace, service, inventory, m1_only=False):
    pattern = "test_m1*.py" if m1_only else "test_*.py"
    ids = inventory["M1"] + ([] if m1_only else inventory["M2"])
    cp = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", RUN_FIXED, pattern],
                        cwd=workspace, capture_output=True, text=True, timeout=90, check=True,
                        env=dict(os.environ, THREELOOP_WORKSPACE=str(service.parent)))
    r = json.loads(cp.stdout)
    require(r["total"] == len(ids) and not r.pop("other")
            and sorted(r["passed_ids"] + r["failed_ids"]) == sorted(ids),
            "Unexpected fixed test inventory or execution errors.")
    return dict(passed=len(r["passed_ids"]), **r)


def ledger(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        return {rid: [score, decision, version] for rid, score, decision, version in
                db.execute("SELECT request_id, score, decision, policy_version FROM receipts")}


def expected(prefix, version, cutoff):
    return {f"{prefix}{s}": {"request_id": f"{prefix}{s}",
            "decision": "ACCEPT" if s >= cutoff else "REFER", "policy_version": version}
            for s in SCORES}


def rows(receipts):
    return {key: [score, value["decision"], value["policy_version"]]
            for score, (key, value) in enumerate(receipts.items())}


def sweep(work, baseline, candidate):
    db = work/"ledger.sqlite"
    v1 = runpy.run_path(str(baseline))["submit"]
    v2 = runpy.run_path(str(candidate))["submit"]
    old = expected("H", "v1", 60)
    fresh = expected("N", "v2", 70)
    initial = {rid: v1(db, rid, score, "v1") for score, rid in enumerate(old)}
    require(initial == old and ledger(db) == rows(old), "v1 setup mismatch")
    new = {rid: v2(db, rid, score, "v2") for score, rid in enumerate(fresh)}
    before = ledger(db)
    require(all(before.get(rid) == row for rid, row in rows(old).items()),
            "Fresh issue changed existing v1 records")
    returned = {rid: v2(db, rid, score, "v2") for score, rid in enumerate(old)}
    after = ledger(db)
    require(set(before) == set(after) == set(old) | set(fresh), "Unexpected ledger keys")
    require(all(before[k] == after[k] for k in fresh), "A retry changed a fresh v2 record")
    wrong = [i for i, rid in enumerate(old) if returned[rid] != old[rid]]
    changed = [i for i, rid in enumerate(old) if before[rid] != after[rid]]
    failures = sorted(set(wrong) | set(changed))
    example = None
    if failures:
        rid = f"H{failures[0]}"
        example = dict(request_id=rid, expected_receipt=old[rid], actual_receipt=returned[rid],
                       stored_before=before[rid], stored_after=after[rid])
    return dict(total_per_check=len(SCORES), initial_v1_ok=len(old),
                fresh_v2_receipt_and_row_ok=sum(new[k] == fresh[k] and before[k] == r
                                                 for k, r in rows(fresh).items()),
                retry_decision_only_ok=sum(returned[k]["decision"] == old[k]["decision"] for k in old),
                retry_receipt_ok=len(old)-len(wrong), retry_row_ok=len(old)-len(changed),
                retry_receipt_and_row_ok=len(old)-len(failures), first_counterexample=example)


def run(root, work):
    src = inputs(root)
    inv = json.loads(src["contract/checks.json"])
    (work/"tests").mkdir()
    for path, content in src.items():
        if path.startswith("contract/hidden_tests/"):
            (work/"tests"/Path(path).name).write_bytes(content)
    fixed = src["fixtures/v2.py"]
    marker = b"            policy_version = stored_version"
    require(fixed.count(marker) == 1, "Mutation site changed")
    variants = {"v1": src["fixtures/v1.py"], "v2_fault": src["fixtures/v2_fault.py"],
                "v2_repaired": fixed, "synthetic_zero": fixed.replace(marker, MUTATION.encode())}
    result = {}
    for label, code in variants.items():
        file = work/label/"service.py"
        file.parent.mkdir()
        file.write_bytes(code)
        test = fixed_tests(work, file, inv, label == "v1")
        failures = [inv["M2"][1]] if label == "v2_fault" else []
        require(test["failed_ids"] == failures, f"Unexpected fixed-suite result for {label}")
        result[label] = dict(sha256=sha256(code).hexdigest(), fixed_suite=test)
        if label == "v1":
            continue
        p = sweep(file.parent, work/"v1/service.py", file)
        result[label]["sweep"] = p
        target = {"v2_fault": (91, 0, 0, 0), "v2_repaired": (101, 101, 101, 101),
                  "synthetic_zero": (101, 101, 100, 100)}[label]
        require(p["fresh_v2_receipt_and_row_ok"] == 101 and
                (p["retry_decision_only_ok"], p["retry_receipt_ok"], p["retry_row_ok"],
                 p["retry_receipt_and_row_ok"]) == target, f"Unexpected sweep result for {label}")
    return dict(scope="Pinned synthetic eligibility fixtures only. All integer scores 0 through 100. "
                      "Per variant, issue 101 real v1 records, issue 101 fresh v2 records and retry "
                      "each v1 record once under v2. Compare returned receipts and SQLite snapshots. "
                      "No concurrency, multi-retry histories or production data in this sweep.",
                synthetic_zero="Injected only in a temporary v2 copy. A falsey stored score causes "
                               "a version rewrite while the first replay returns the prior receipt.",
                row_order=["score", "decision", "policy_version"], inputs_sha256=PIN, cases=result)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("eligibility", type=Path)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    root = opt.eligibility.resolve()
    if opt.out.exists() or opt.out.resolve().is_relative_to(root):
        cli.error("Use a new report path outside the example.")
    with tempfile.TemporaryDirectory() as temp:
        report = run(root, Path(temp).resolve())
    with opt.out.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
        file.write("\n")
    for label, case in report["cases"].items():
        fixed = case["fixed_suite"]
        line = f"{label}  fixed {fixed['passed']}/{fixed['total']}"
        if "sweep" in case:
            line += f"  history intact {case['sweep']['retry_receipt_and_row_ok']}/101"
        print(line)

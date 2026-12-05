"""Exercise the case's release policy against a real local selector and SQLite ledger."""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from product_controls import Approval, DECISION_DATE, EvidenceReport, PILOT, release


# Each service invocation resolves the selector itself and verifies the selected
# module's content. The child never receives a caller-selected candidate path.
SUBMIT_ACTIVE = """
import hashlib, importlib.util, json, sys
from pathlib import Path

root, request_id, score, version = json.load(sys.stdin)
root = Path(root)
selected = (root / "active").read_text().strip()
source = root / "versions" / selected / "service.py"
if hashlib.sha256(source.read_bytes()).hexdigest() != selected:
    raise RuntimeError("Selected service bytes differ from their registered digest.")
spec = importlib.util.spec_from_file_location("service", source)
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)
receipt = service.submit(str(root / "pilot.sqlite"), request_id, score, version)
print(json.dumps({"active_digest": selected, "receipt": receipt}))
"""


def _require(condition, message):
    if not condition:
        raise RuntimeError("Local activation exercise failed: " + message)


def _select(root, candidate):
    pending = root / "active.next"
    pending.write_text(candidate + "\n", encoding="ascii")
    pending.replace(root / "active")


def _submit(root, key, version):
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", SUBMIT_ACTIVE],
        input=json.dumps([str(root), key, 65, version]), cwd=root,
        capture_output=True, text=True, timeout=15, check=True,
    )
    return json.loads(result.stdout)


def _rows(root):
    ledger = root / "pilot.sqlite"
    with closing(sqlite3.connect(f"{ledger.as_uri()}?mode=ro", uri=True)) as db:
        return [list(row) for row in db.execute(
            "SELECT request_id,score,decision,policy_version FROM receipts ORDER BY request_id")]


def run_pilot(first_dir, bad_dir, good_dir, native_bad_rows, native_good_rows, required_ids):
    """Drive the release decision, active selector and service against one local database."""
    with TemporaryDirectory(prefix="three-loop-synthetic-pilot-") as temporary:
        root = Path(temporary)
        hashes = {}
        for label, directory in [("first", first_dir), ("defective", bad_dir), ("corrected", good_dir)]:
            data = (Path(directory) / "service.py").read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            target = root / "versions" / digest
            target.mkdir(parents=True, exist_ok=True)
            (target / "service.py").write_bytes(data)
            hashes[label] = digest
        first, bad, good = (hashes[key] for key in ("first", "defective", "corrected"))
        _require(len(set(hashes.values())) == 3, "three distinct service builds are required")

        _select(root, first)  # The existing synthetic M1 pilot is pre-authorized setup.
        original = _submit(root, "R17", "v1")
        expected_old = {"request_id": "R17", "decision": "ACCEPT", "policy_version": "v1"}
        _require(original == {"active_digest": first, "receipt": expected_old}, "unexpected M1 receipt")
        baseline = _rows(root)
        _require(baseline == [["R17", 65, "ACCEPT", "v1"]], "unexpected initial ledger")

        bad_report = EvidenceReport(bad, tuple(dict(row) for row in native_bad_rows))
        good_report = EvidenceReport(good, tuple(dict(row) for row in native_good_rows))
        events = []
        scenarios = [
            ("failed_candidate", bad, bad_report, bad, "HOLD", "failed_checks"),
            ("stale_approval", good, good_report, bad, "HOLD", "approval_candidate"),
            ("corrected_and_approved", good, good_report, good, "RELEASE", "pilot_release_authorized"),
        ]
        for label, candidate, report, approved, expected, expected_reason in scenarios:
            before = (root / "active").read_text().strip()
            rows_before = _rows(root)
            approval = Approval(approved, "pilot-owner", PILOT, DECISION_DATE)
            decision, reason, evidence = release(candidate, PILOT, report, required_ids, approval)
            if decision == "RELEASE":
                _select(root, candidate)
            after = (root / "active").read_text().strip()
            rows_after = _rows(root)
            _require((decision, reason) == (expected, expected_reason), label)
            _require(before == first and after == (good if expected == "RELEASE" else first),
                     "selector after " + label)
            _require(rows_before == rows_after == baseline, "receipt state after " + label)
            events.append({"case": label, "decision": decision, "reason": reason,
                           "candidate": candidate, "approval_candidate": approval.candidate,
                           "evidence_candidate": report.candidate_hash, "failed_checks": evidence["failed"],
                           "active_before": before, "active_after": after,
                           "rows_before": rows_before, "rows_after": rows_after})

        replay = _submit(root, "R17", "v2")
        after_replay = _rows(root)
        _require(replay == {"active_digest": good, "receipt": original["receipt"]}, "historical retry")
        _require(after_replay == baseline, "historical retry changed stored fields")
        fresh = _submit(root, "R18", "v2")
        expected_new = {"request_id": "R18", "decision": "REFER", "policy_version": "v2"}
        _require(fresh == {"active_digest": good, "receipt": expected_new}, "fresh v2 request")
        final = _rows(root)
        _require(final == [*baseline, ["R18", 65, "REFER", "v2"]], "final ledger")
        return {
            "status": "passed", "scope": "Local synthetic pilot; M1 active by fixture authorization",
            "service_hashes": hashes, "first": original, "baseline": baseline, "events": events,
            "retry_after_activation": replay, "rows_after_retry": after_replay,
            "fresh_after_activation": fresh, "final_rows": final, "final_active_digest": good,
        }

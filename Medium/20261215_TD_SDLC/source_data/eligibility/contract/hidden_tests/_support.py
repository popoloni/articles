"""Exercise the candidate's public receipt API in a new interpreter on each call."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path


SUBMIT_ONCE = """
import json
import sys

workspace, db_path, request_id, score, version = json.load(sys.stdin)
sys.path.insert(0, workspace)
from service import submit

try:
    result = submit(db_path, request_id, score, version)
except ValueError as error:
    print(json.dumps({"status": "conflict", "exception": str(error)}))
else:
    print(json.dumps({"status": "ok", "receipt": result}))
"""


class ReceiptCase(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="eligibility-receipts-")
        self.addCleanup(self.temporary.cleanup)
        self.database = Path(self.temporary.name) / "receipts.sqlite"
        self.workspace = Path(os.environ.get("THREELOOP_WORKSPACE", os.getcwd())).resolve()

    def submit_once(self, request_id, score, version):
        """Use the workspace selected by the upstream verifier, separate from fixture storage."""
        payload = [str(self.workspace), str(self.database), request_id, score, version]
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-c", SUBMIT_ONCE],
            cwd=self.temporary.name,
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=10,
        )
        detail = f"submit(request_id={request_id!r}, score={score}, policy_version={version!r})"
        self.assertEqual(result.returncode, 0, f"{detail} failed in a fresh process: {result.stderr[-1000:]}")
        try:
            return json.loads(result.stdout)
        except (TypeError, ValueError) as error:
            self.fail(f"{detail} did not produce a readable receipt: {error}; output={result.stdout[-500:]!r}")

    def assert_receipt(self, response, request_id, decision, version, message):
        expected = {"request_id": request_id, "decision": decision, "policy_version": version}
        self.assertEqual(response, {"status": "ok", "receipt": expected}, message)

    def rows(self):
        """Read the documented durable representation independently of the candidate."""
        self.assertTrue(self.database.is_file(), "The service must create the named SQLite receipt ledger.")
        with closing(sqlite3.connect(self.database)) as connection:
            return connection.execute(
                "SELECT request_id, score, decision, policy_version FROM receipts ORDER BY request_id"
            ).fetchall()

    def install_v1_snapshot(self):
        """An independent golden ledger using the documented first-release schema."""
        historical = [
            ("R17", 65, "ACCEPT", "v1"),
            ("R40", 55, "REFER", "v1"),
        ]
        with closing(sqlite3.connect(self.database)) as connection:
            connection.execute(
                "CREATE TABLE receipts ("
                "request_id TEXT PRIMARY KEY, score INTEGER NOT NULL, "
                "decision TEXT NOT NULL, policy_version TEXT NOT NULL)"
            )
            connection.executemany("INSERT INTO receipts VALUES (?, ?, ?, ?)", historical)
            connection.commit()
        return historical

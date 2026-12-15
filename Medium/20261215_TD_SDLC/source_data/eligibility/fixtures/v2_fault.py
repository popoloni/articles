"""Store an eligibility receipt and replay the original decision on retry."""

from contextlib import closing
from pathlib import Path
import sqlite3


THRESHOLDS = {"v1": 60, "v2": 70}


def submit(
    db_path: str | Path, request_id: str, score: int, policy_version: str
) -> dict[str, str]:
    """Record a request, or return its receipt if the same request is retried."""
    if policy_version not in THRESHOLDS:
        raise ValueError("Unknown policy version")

    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            """CREATE TABLE IF NOT EXISTS receipts (
                request_id TEXT PRIMARY KEY,
                score INTEGER NOT NULL,
                decision TEXT NOT NULL,
                policy_version TEXT NOT NULL
            )"""
        )
        row = db.execute(
            "SELECT score, decision, policy_version FROM receipts WHERE request_id = ?",
            (request_id,),
        ).fetchone()

        if row is None:
            decision = "ACCEPT" if score >= THRESHOLDS[policy_version] else "REFER"
            db.execute(
                "INSERT INTO receipts (request_id, score, decision, policy_version) "
                "VALUES (?, ?, ?, ?)",
                (request_id, score, decision, policy_version),
            )
        else:
            stored_score, decision, stored_version = row
            if stored_score != score:
                raise ValueError("Request ID already belongs to a different score")
            if stored_version != policy_version:
                decision = "ACCEPT" if score >= THRESHOLDS[policy_version] else "REFER"
                db.execute(
                    "UPDATE receipts SET decision = ?, policy_version = ? WHERE request_id = ?",
                    (decision, policy_version, request_id),
                )

    return {"request_id": request_id, "decision": decision, "policy_version": policy_version}

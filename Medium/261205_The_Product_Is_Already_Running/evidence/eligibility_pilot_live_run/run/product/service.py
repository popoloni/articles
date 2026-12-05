"""Issue durable eligibility receipts for the pilot."""

import sqlite3
from contextlib import closing


def submit(db_path, request_id, score, policy_version):
    """Issue a receipt, or return the original receipt for a matching retry."""
    if policy_version not in ("v1", "v2"):
        raise ValueError("Unsupported policy version")
    if type(score) is not int or not 0 <= score <= 100:
        raise ValueError("Score must be an integer from 0 through 100")

    with closing(sqlite3.connect(db_path)) as db, db:
        # Serialize the lookup and insert even when two processes submit at once.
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
            threshold = 60 if policy_version == "v1" else 70
            decision = "ACCEPT" if score >= threshold else "REFER"
            db.execute(
                """INSERT INTO receipts (request_id, score, decision, policy_version)
                   VALUES (?, ?, ?, ?)""",
                (request_id, score, decision, policy_version),
            )
        else:
            original_score, decision, policy_version = row
            if score != original_score:
                raise ValueError("Request ID already has a receipt for a different score")

    return {
        "request_id": str(request_id),
        "decision": decision,
        "policy_version": policy_version,
    }

"""Issue durable eligibility receipts for fictional accounts."""

import sqlite3
from contextlib import closing


_THRESHOLDS = {"v1": 60, "v2": 70}


def submit(db_path, request_id: str, score: int, policy_version: str) -> dict[str, str]:
    """Return the original receipt for this ID, or record its first decision."""
    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS receipts (
                request_id TEXT PRIMARY KEY,
                score INTEGER NOT NULL,
                decision TEXT NOT NULL,
                policy_version TEXT NOT NULL
            )
            """
        )
        original = connection.execute(
            "SELECT score, decision, policy_version FROM receipts WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if original is None:
            if policy_version not in _THRESHOLDS:
                raise ValueError(f"Unsupported policy version: {policy_version}")
            decision = "ACCEPT" if score >= _THRESHOLDS[policy_version] else "REFER"
            connection.execute(
                "INSERT INTO receipts (request_id, score, decision, policy_version) "
                "VALUES (?, ?, ?, ?)",
                (request_id, score, decision, policy_version),
            )
        else:
            original_score, decision, policy_version = original
            if score != original_score:
                raise ValueError("The request ID already has a different score")

    return {
        "request_id": request_id,
        "decision": decision,
        "policy_version": policy_version,
    }

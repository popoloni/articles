"""Release-decision recommendation (M1).

This module only computes a Boolean recommendation for a source record.
It does not authorize, trigger, or perform any release.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(HERE, "source.json")
HANDOFF_PATH = os.path.join(HERE, "handoff.json")

EVIDENCE_FIELDS = (
    "id",
    "amount",
    "limit",
    "authorized",
    "fresh",
    "reviewed",
    "version",
    "source_ref",
)


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )


def build_handoff(record):
    """Return the handoff dict: the exact source record plus its Boolean decision."""
    handoff = {field: record[field] for field in EVIDENCE_FIELDS}
    handoff["decision"] = decide(record)
    return handoff


def main():
    with open(SOURCE_PATH, "r", encoding="utf-8") as f:
        record = json.load(f)
    handoff = build_handoff(record)
    with open(HANDOFF_PATH, "w", encoding="utf-8") as f:
        json.dump(handoff, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()

"""Release-decision recommendation (M1).

This module only produces a Boolean recommendation for a source record.
It performs no release action and grants no release authorization.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(HERE, "source.json")
HANDOFF_PATH = os.path.join(HERE, "handoff.json")

HANDOFF_FIELDS = (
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
    """Return the handoff mapping: the exact source fields plus the decision."""
    handoff = {field: record[field] for field in HANDOFF_FIELDS}
    handoff["decision"] = decide(record)
    return handoff


def main():
    with open(SOURCE_PATH, "r", encoding="utf-8") as fh:
        record = json.load(fh)
    handoff = build_handoff(record)
    with open(HANDOFF_PATH, "w", encoding="utf-8") as fh:
        json.dump(handoff, fh, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    main()

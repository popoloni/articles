"""Release-decision recommendation for a synthetic source record (M1).

This module only produces a Boolean recommendation. It performs no release
action and has no side effects beyond writing the evidence handoff when run
as a script.
"""

import json
import os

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

_HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(_HERE, "source.json")
HANDOFF_PATH = os.path.join(_HERE, "handoff.json")


def decide(record):
    """Return True only if the record is recommended for release.

    Recommendation holds only when amount <= limit (equality allowed) and
    authorized, fresh, and reviewed are all exactly True.
    """
    within_limit = record["amount"] <= record["limit"]
    return bool(
        within_limit
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )


def build_handoff(record):
    """Build the evidence handoff: the exact source fields plus the decision."""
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

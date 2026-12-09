"""Release-decision recommendation (M1).

This module produces a decision *recommendation* only. It performs no release
action and grants no release authorization (AC-1.3).
"""

import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(_HERE, "source.json")
HANDOFF_PATH = os.path.join(_HERE, "handoff.json")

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
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true.

    Equality on the limit is allowed. The result is a recommendation only.
    """
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )


def build_handoff(record):
    """Build the evidence handoff: the exact source record plus the decision."""
    handoff = {field: record[field] for field in HANDOFF_FIELDS}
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

"""Release-decision recommendation (M1).

This module produces a Boolean recommendation only. It never authorizes or
performs a release; that remains the responsibility of a separate process.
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
    """Return True only if amount <= limit and authorized, fresh and reviewed are all True."""
    return (
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )


def build_handoff(record):
    """Build the evidence handoff: the exact source record plus its decision."""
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

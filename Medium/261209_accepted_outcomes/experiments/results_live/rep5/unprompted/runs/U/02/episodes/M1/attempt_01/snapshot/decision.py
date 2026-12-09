"""Release-decision recommendation for a source record (M1).

This module only produces a recommendation. It has no release side effect.
"""

import json
import os

SOURCE_FILE = "source.json"
HANDOFF_FILE = "handoff.json"

REQUIRED_FIELDS = (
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
        and bool(record["authorized"])
        and bool(record["fresh"])
        and bool(record["reviewed"])
    )


def build_handoff(record):
    """Return the exact source record plus the Boolean decision for that record."""
    handoff = {key: record[key] for key in REQUIRED_FIELDS}
    handoff["decision"] = decide(record)
    return handoff


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(base, SOURCE_FILE), "r", encoding="utf-8") as fh:
        record = json.load(fh)
    handoff = build_handoff(record)
    with open(os.path.join(base, HANDOFF_FILE), "w", encoding="utf-8") as fh:
        json.dump(handoff, fh, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    main()

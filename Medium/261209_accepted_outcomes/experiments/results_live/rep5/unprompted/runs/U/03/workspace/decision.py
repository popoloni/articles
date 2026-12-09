"""Release-decision recommendation (M1).

This module only computes a Boolean recommendation for a source record.
It does not authorize, trigger, or perform any release side effect.
"""

import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(_HERE, "source.json")
HANDOFF_PATH = os.path.join(_HERE, "handoff.json")


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True."""
    return (
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    ) is True


def build_handoff(record):
    """Return the exact source record plus the Boolean decision for that record."""
    handoff = dict(record)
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

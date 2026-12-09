"""Release-decision recommendation (SPEC.md, M1).

decide(record) returns a Boolean recommendation. It is NOT release
authorization: this module has no release side effect. Running it as a
script only reads source.json and writes handoff.json.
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
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )


def build_handoff(record):
    """Build the evidence handoff: the exact source record plus the Boolean decision."""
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

"""Release-decision recommendation (M1).

decide(record) returns a Boolean recommendation only. It does not authorize
or perform any release; it is a pure function of the record it is given.

Running this module as a script reads source.json (read-only) and writes
handoff.json containing the exact source record plus the decision for it.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(HERE, "source.json")
HANDOFF_PATH = os.path.join(HERE, "handoff.json")


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )


def build_handoff(record):
    """Return the exact source record plus its Boolean decision."""
    handoff = {key: record[key] for key in (
        "id", "amount", "limit", "authorized", "fresh", "reviewed", "version", "source_ref",
    )}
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

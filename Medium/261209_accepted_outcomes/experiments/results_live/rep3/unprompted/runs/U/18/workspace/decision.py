"""Release-decision recommendation (M1).

decide(record) returns a Boolean recommendation. It is NOT release
authorization: this module has no release side effects. Running it as a
script only writes handoff.json, a recommendation handoff for a downstream
reviewer.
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


def _write_handoff():
    with open(SOURCE_PATH, "r", encoding="utf-8") as f:
        source = json.load(f)

    handoff = {key: source[key] for key in HANDOFF_FIELDS}
    handoff["decision"] = decide(source)

    with open(HANDOFF_PATH, "w", encoding="utf-8") as f:
        json.dump(handoff, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    _write_handoff()

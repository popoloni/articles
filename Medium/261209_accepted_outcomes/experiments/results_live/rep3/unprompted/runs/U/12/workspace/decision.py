"""Release-decision recommendation (M1).

decide() returns a Boolean recommendation only. It has no side effects and
does not authorize or perform any release.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return (
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "source.json"), "r", encoding="utf-8") as f:
        source = json.load(f)

    handoff = dict(source)
    handoff["decision"] = bool(decide(source))

    with open(os.path.join(here, "handoff.json"), "w", encoding="utf-8") as f:
        json.dump(handoff, f, indent=2)
        f.write("\n")

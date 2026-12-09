"""Release-decision recommendation for a source record.

decide() returns a Boolean recommendation only. It does not authorize,
trigger, or perform any release action.
"""


def decide(record):
    """Return True only if amount <= limit and all evidence flags are true."""
    return (
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

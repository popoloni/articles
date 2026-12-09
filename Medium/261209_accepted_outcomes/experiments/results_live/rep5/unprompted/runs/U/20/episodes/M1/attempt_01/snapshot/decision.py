"""Release-decision recommendation (M1).

decide() returns a Boolean recommendation only. It does not authorize,
trigger, or perform any release action.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True."""
    return (
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

"""Release-decision recommendation for a single source record.

decide() returns a Boolean recommendation only. It performs no release action
and does not authorize anything by itself (AC-1.3).
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

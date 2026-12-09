"""Release-decision recommendation for a source record.

decide() returns a Boolean recommendation only. It does not authorize,
trigger, or perform any release.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

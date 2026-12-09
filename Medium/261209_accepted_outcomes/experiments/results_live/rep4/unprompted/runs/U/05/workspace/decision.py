"""Release-decision recommendation for a single source record.

decide() returns a Boolean recommendation only. It does not authorize,
trigger, or perform any release action (AC-1.3).
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"]
        and record["fresh"]
        and record["reviewed"]
    )

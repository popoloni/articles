"""Release-decision recommendation for a synthetic source record.

decide(record) returns a Boolean recommendation only. It does not authorize,
trigger, or perform any release; it has no side effects.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True."""
    amount = record["amount"]
    limit = record["limit"]
    within_limit = amount <= limit
    evidence_ok = (
        record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )
    return bool(within_limit and evidence_ok)

"""Release-decision recommendation for a source record (M1).

This module only computes a Boolean recommendation. It performs no release,
send, or other side effect; a true result is not release authorization.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

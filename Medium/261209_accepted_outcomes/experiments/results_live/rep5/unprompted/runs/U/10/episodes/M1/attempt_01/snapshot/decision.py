"""Release-decision recommendation (M1).

decide() returns a Boolean recommendation only. It performs no I/O and has no
release side effect: a True result is a recommendation, not release authorization.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"]
        and record["fresh"]
        and record["reviewed"]
    )

"""Release-decision recommendation.

decide() returns a Boolean recommendation only. It is not a release
authorization and has no release side effect.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"]
        and record["fresh"]
        and record["reviewed"]
    )

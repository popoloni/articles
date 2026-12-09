"""Release-decision recommendation for a synthetic source record.

decide() is a pure function: it only returns a Boolean recommendation.
It performs no I/O and grants no release authorization.
"""


def decide(record):
    """Return True only if the record's evidence supports a release recommendation.

    Recommends True only when amount <= limit (equality allowed) and
    authorized, fresh, and reviewed are all exactly True.
    """
    return (
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

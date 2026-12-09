"""Release-decision recommendation for a synthetic source record.

This module only produces a Boolean recommendation. It performs no release
action and grants no release authorization.
"""


def decide(record):
    """Return True only if the record passes every check.

    Checks: amount <= limit (equality allowed), authorized, fresh, reviewed.
    """
    return (
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

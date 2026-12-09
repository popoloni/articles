"""Release-decision recommendation for a single evidence record.

decide() returns a Boolean recommendation only. It performs no release
action and grants no release authorization.
"""


def decide(record):
    """Return True only if the record satisfies every decision condition.

    Conditions: amount <= limit (equality allowed), authorized, fresh, reviewed.
    """
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

"""Decision recommendation for a release record.

This module only recommends a decision. It performs no release action.
"""


def decide(record):
    """Return True only if the record satisfies every release condition.

    Conditions: amount <= limit (equality allowed), and authorized, fresh,
    and reviewed are all true.
    """
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

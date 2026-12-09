"""Release-decision recommendation for a source record.

This module produces a Boolean recommendation only. It does not perform or
authorize any release action (AC-1.3).
"""


def decide(record):
    """Return True only if the record passes every release gate.

    Gates: amount <= limit (equality allowed), authorized, fresh, reviewed.
    """
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

"""Release-decision recommendation for a single evidence record.

This module only produces a Boolean recommendation. It does not perform,
trigger, or authorize any release side effect (AC-1.3).
"""


def decide(record):
    """Return True only if the record satisfies every release condition.

    Conditions: amount <= limit (equality allowed), authorized, fresh,
    and reviewed must all be true.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

"""Release-decision recommendation for a single source record.

decide() returns a Boolean recommendation only. It does not authorize,
trigger, or perform any release side effect.
"""


def decide(record):
    """Return True only if amount <= limit and all evidence flags are true."""
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

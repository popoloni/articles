"""Release-decision recommendation (M1).

decide() returns a Boolean recommendation only. It performs no release
action and has no side effects.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True."""
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

"""Release-decision recommendation (recommendation only; never authorizes release)."""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True.

    Evidence flags must be the Boolean True (truthy non-bool values do not count).
    Equality on the amount limit is allowed. This is a pure function with no side effects.
    """
    within_limit = record['amount'] <= record['limit']
    evidence_ok = (
        record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )
    return bool(within_limit and evidence_ok)

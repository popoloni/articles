def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all True.

    This is a decision recommendation only; it does not authorize a release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

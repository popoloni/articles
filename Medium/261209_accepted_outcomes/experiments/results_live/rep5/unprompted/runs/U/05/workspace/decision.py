def decide(record):
    """Return a Boolean recommendation for a source record.

    True only if amount <= limit and authorized, fresh, and reviewed are all true.
    This is a decision recommendation only; it does not authorize a release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

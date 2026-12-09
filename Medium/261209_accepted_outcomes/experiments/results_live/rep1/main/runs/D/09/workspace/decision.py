def decide(record):
    """Return a decision recommendation (not a release authorization).

    True only if amount <= limit (equality allowed) and authorized,
    fresh, and reviewed are all true.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

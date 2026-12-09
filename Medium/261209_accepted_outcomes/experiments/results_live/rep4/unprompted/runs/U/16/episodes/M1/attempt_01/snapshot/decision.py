def decide(record):
    """Return a Boolean decision recommendation (not release authorization).

    True only if amount <= limit and authorized, fresh, and reviewed are all true.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

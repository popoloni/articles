def decide(record):
    """Return a Boolean decision recommendation (not release authorization).

    True only if amount <= limit (equality allowed) and authorized,
    fresh and reviewed are all true.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

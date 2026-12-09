def decide(record):
    """Return a Boolean decision recommendation for a source record.

    True only if amount <= limit and authorized, fresh, and reviewed are all true.
    This is a recommendation only; it does not perform any release action.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

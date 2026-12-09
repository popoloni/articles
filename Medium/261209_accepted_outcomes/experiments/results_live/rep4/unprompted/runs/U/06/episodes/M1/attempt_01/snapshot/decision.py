def decide(record):
    """Return a Boolean decision recommendation for a source record.

    True only if amount <= limit (equality allowed) and authorized, fresh,
    and reviewed are all true. This is a recommendation only; it does not
    perform or authorize any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

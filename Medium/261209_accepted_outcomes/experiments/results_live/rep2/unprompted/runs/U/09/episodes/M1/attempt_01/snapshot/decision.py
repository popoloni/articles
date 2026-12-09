def decide(record):
    """Return a Boolean release-decision recommendation for a source record.

    True only if amount <= limit (equality allowed) and the record is
    authorized, fresh, and reviewed. This is a recommendation only; it does
    not perform or authorize any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

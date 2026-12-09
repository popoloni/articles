def decide(record):
    """Return a Boolean decision recommendation for a release record.

    True only if amount <= limit (equality allowed) and the record is
    authorized, fresh, and reviewed. This is a recommendation only; it
    does not perform or authorize any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

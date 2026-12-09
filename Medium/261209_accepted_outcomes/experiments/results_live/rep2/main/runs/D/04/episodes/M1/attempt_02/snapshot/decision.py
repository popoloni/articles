def decide(record):
    """Return a Boolean recommendation for a release record.

    True only if amount <= limit (equality allowed) and the record is
    authorized, fresh, and reviewed. This is a recommendation only; it does
    not authorize or perform any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

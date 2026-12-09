def decide(record):
    """Return True only if the record is a go recommendation.

    A true result requires amount <= limit (equality allowed) and that
    authorized, fresh, and reviewed are all true. This is a recommendation
    only; it does not authorize or trigger any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

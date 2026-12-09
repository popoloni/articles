def decide(record):
    """Return True only if the record is a go-recommendation.

    Requires amount <= limit (equality allowed), and authorized, fresh and
    reviewed all true. This is a recommendation only; it authorizes no release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

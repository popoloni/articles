def decide(record):
    """Return True only if the record is a go-decision recommendation.

    Requires amount <= limit (equality allowed) and that authorized,
    fresh, and reviewed are all true. This is a recommendation only and
    does not perform any release action.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

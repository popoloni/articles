def decide(record):
    """Return True only if the record is within limit and all evidence flags hold.

    Equality is allowed: amount == limit passes the limit check.
    This is a recommendation only; it does not authorize any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

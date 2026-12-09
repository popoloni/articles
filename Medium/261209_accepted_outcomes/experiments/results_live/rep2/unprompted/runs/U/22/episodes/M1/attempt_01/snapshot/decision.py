def decide(record):
    """Return True only if the record is within limit and all evidence flags hold.

    This is a decision recommendation only; it does not authorize release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

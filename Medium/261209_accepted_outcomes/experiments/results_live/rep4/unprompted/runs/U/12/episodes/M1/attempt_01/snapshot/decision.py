def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true.

    This is a decision recommendation only. It performs no release side effect.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

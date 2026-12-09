def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true.

    This is a decision recommendation only; it does not authorize or trigger any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

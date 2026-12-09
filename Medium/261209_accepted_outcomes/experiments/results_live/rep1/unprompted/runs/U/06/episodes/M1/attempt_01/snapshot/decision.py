def decide(record):
    """Return a Boolean recommendation (not release authorization).

    True only if amount <= limit (equality allowed) and the authorized,
    fresh, and reviewed evidence flags are all true.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

def decide(record):
    """Return a Boolean decision recommendation for a release record.

    True only if amount <= limit (equality allowed) and the authorized,
    fresh, and reviewed evidence flags are all true. This is a recommendation
    only; it does not perform any release side effect.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

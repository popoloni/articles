def decide(record):
    """Return a Boolean decision recommendation for a source record.

    True only if amount <= limit (equality allowed) and the authorized,
    fresh, and reviewed evidence flags are all true. This is a pure
    recommendation: it has no release side effect (AC-1.3).
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

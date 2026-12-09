def decide(record):
    """Return a Boolean decision recommendation for a source record.

    True only if amount <= limit (equality allowed) and the authorized,
    fresh, and reviewed evidence flags are all true. This is a recommendation
    only; it does not authorize or trigger any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

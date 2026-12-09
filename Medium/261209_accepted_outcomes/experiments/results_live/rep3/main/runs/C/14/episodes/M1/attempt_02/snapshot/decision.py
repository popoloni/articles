def decide(record):
    """Return a Boolean release-decision recommendation for a record.

    True only if amount <= limit (equality allowed) and the authorized,
    fresh, and reviewed flags are all true. This is a recommendation only;
    it performs no release side effect.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

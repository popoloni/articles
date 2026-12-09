def decide(record):
    """Return a Boolean recommendation for a source record.

    True only if amount <= limit (equality allowed) and the authorized,
    fresh, and reviewed evidence flags are all true. This is a decision
    recommendation only; it does not authorize or trigger any release.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

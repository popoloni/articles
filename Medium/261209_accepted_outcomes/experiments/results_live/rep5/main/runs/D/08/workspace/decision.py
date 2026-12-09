def decide(record):
    """Return True only if the record is a go recommendation.

    Recommendation only: this does not authorize or perform any release.
    amount <= limit is inclusive (equality allowed).
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

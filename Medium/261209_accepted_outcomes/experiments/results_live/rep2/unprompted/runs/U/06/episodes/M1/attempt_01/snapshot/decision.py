def decide(record):
    """Return True only if the record is a recommendation to release.

    Recommendation only: this function has no side effects and does not
    authorize a release.
    """
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

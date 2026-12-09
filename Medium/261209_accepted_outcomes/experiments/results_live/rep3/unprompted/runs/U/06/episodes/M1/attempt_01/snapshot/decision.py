"""Release-decision recommendation for a source record.

This module only produces a Boolean recommendation. It performs no release
action and does not authorize release.
"""


def decide(record):
    """Return True only if the record's amount is within limit and all
    evidence flags (authorized, fresh, reviewed) are true. Equality is allowed.
    """
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

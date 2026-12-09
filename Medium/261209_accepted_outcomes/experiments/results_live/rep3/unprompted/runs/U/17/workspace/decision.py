"""Release-decision recommendation for a source record.

This module only computes a recommendation. It has no side effects and
does not authorize any release.
"""


def decide(record):
    """Return True only if the record is eligible under all checks.

    Eligibility requires amount <= limit (equality allowed) and the
    authorized, fresh, and reviewed flags all being exactly True.
    """
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

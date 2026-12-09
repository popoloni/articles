"""Decision recommendation for a release record.

This module only recommends a decision. It performs no release side effect
(AC-1.3): it does not authorize, publish, or trigger any release.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record["amount"] <= record["limit"]
        and record["authorized"] is True
        and record["fresh"] is True
        and record["reviewed"] is True
    )

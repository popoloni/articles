"""Decision recommendation for a release record.

This module only computes a recommendation (True/False). It has no release
side effect and does not authorize a release.
"""


def decide(record):
    """Return True only if amount <= limit and authorized, fresh, reviewed are all true."""
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

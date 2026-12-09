"""Decision recommendation for a release record.

This module only computes a recommendation (True/False). It has no release
side effects and does not authorize a release.
"""


def decide(record):
    """Return True only if amount <= limit and all evidence flags are True."""
    return bool(
        record['amount'] <= record['limit']
        and record['authorized'] is True
        and record['fresh'] is True
        and record['reviewed'] is True
    )

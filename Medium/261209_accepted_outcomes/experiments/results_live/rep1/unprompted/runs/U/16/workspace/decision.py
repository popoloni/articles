"""Decision recommendation for a release record.

This module only recommends a decision. It performs no release side effect
and does not authorize a release.
"""


def decide(record):
    """Return True only if the record passes every evidence check.

    Requires amount <= limit (equality allowed), and authorized, fresh,
    and reviewed all true.
    """
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

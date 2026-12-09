"""Release-decision recommendation (M1).

decide() returns a Boolean recommendation only. It has no side effects and
does not authorize a release.
"""


def decide(record):
    """Return True only if amount <= limit and all evidence flags are true."""
    return bool(
        record['amount'] <= record['limit']
        and record['authorized']
        and record['fresh']
        and record['reviewed']
    )

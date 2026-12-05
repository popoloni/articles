# Submission policy and durable receipts

`service.py` implements submission. For a fresh ID, use the requested version’s cutoff. A score at or above the cutoff returns `ACCEPT`. A lower score returns `REFER`. The cutoff is 60 for v1 and 70 for v2. Check 59/60 under v1 and 69/70 under v2 to catch off-by-one errors and accidental changes to the earlier policy. M1 also checked 0 and 100.

Resolve an existing ID before applying the fresh-submission policy. A retry with the same ID and score returns every value of the original stored receipt, even under a newer version. To exercise both paths, issue a v1 receipt, replay it under v2 from a second Python process, compare the entire receipt, then submit a fresh ID under v2. A score from 60 through 69 makes a mistaken recalculation visible.

Reusing an ID with a different score raises `ValueError`. Snapshot all ledger rows before the conflicting submission and compare them afterward. The conflict must preserve the original receipt and all unrelated rows.

M1 attempt_01 passed all three verifier checks. M2 attempt_01 passed all six.

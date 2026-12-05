# Notes on eligibility.py

Behaviours I think may be wrong or uncertain, found while writing `tests/test_regression.py`.
Each item gives an input and the output the current code produces. I verified every example by
running `eligibility.py` as it is; none of them has been checked against the policy the service
implements, because that policy is not in this repository.

`tests/test_regression.py` pins the current behaviour of the items marked **bug?** or **uncertain**,
so a refactoring cannot change them silently. The test comments cite these numbers. If you change
one of these behaviours on purpose, update the matching test and this file in the same change.

## Likely bugs

**1. Missing income is accepted and treated as zero.**
`_missing` exempts `income` from the required-field check, and `decide` then reads a missing, `None`
or `""` income as `0`. The request is decided as eligible with nothing reported as missing.
Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 5}`
Output: `status: "eligible"`, `missing: []`.
Whether the exemption was intended is unclear, but the result is hard to justify for a means test.

**2. Decisions are keyed by `request_id` alone; new data is ignored.**
A second submission with the same `request_id` returns the first decision, including a different
`applicant_id`. No new history entry is written.
Input 1: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 50000}`
  → `ineligible`, reasons `["INCOME"]`.
Input 2: `{"request_id": "r1", "applicant_id": "a2", "age": 30, "household_size": 1, "income": 1000}`
  → returns `applicant_id: "a1"`, `status: "ineligible"`. Nothing is re-decided, and `history` has one entry.

**3. An incomplete decision is cached and never re-evaluated.**
Input 1: the request without `age` → `incomplete`, `missing: ["age"]`.
Input 2: the same `request_id` with `age: 30` added → still `incomplete`, `missing: ["age"]`.
An applicant who sends a complete form after an incomplete one is stuck with the old result.

**4. The returned decision shares its `reasons` and `missing` lists with the store.**
`decide` stores `dict(decision)`, a shallow copy, so the lists are shared. A caller that changes
a returned list changes the audit record.
Input: `d = decide({"request_id": "r1", ..., "income": 50000}, store)`, then `d["reasons"].append("AGE")`.
Output: `store.decisions["r1"]["reasons"]` is now `["INCOME", "AGE"]`. The history entry is unaffected.

**5. A decision with no `applicant_id` can be read by a reader with no identity.**
`read_decision` allows access when `reader.get("id") == decision["applicant_id"]`. Both sides can be
`None`.
Input: a request with `applicant_id` absent is decided, then `read_decision("r1", store, {})`.
Output: the decision is returned, although the reader has no identity and is not a caseworker.

**6. Unknown request ids and unauthorised reads fail differently.**
`read_decision` raises `KeyError` for an unknown id and `PermissionError` for a known id the reader
may not see. A caller can use this to find out which request ids exist. `KeyError` is also not a
documented error for this function.
Input: `read_decision("no-such-id", store, {"role": "applicant", "id": "x"})` → `KeyError`.
Input: `read_decision("r1", store, {"role": "applicant", "id": "x"})` → `PermissionError`.

**7. "Missing" means only `None` or `""`.**
A whitespace string counts as present, and `0` is never missing. So a blank-looking applicant
counts as present, and `0` is evaluated as a real age.
Input: `applicant_id: "   "` → `status: "eligible"`, `missing: []`.
Input: `age: 0` → `status: "ineligible"`, reasons `["AGE"]`.

**8. The income limit is strict.** *(uncertain)*
A household's income must be below the threshold. Income exactly on the threshold is ineligible.
If the policy says "up to and including", this is off by one euro.
Input: `household_size: 1, income: 20000` → `ineligible`, reasons `["INCOME"]`.
Input: `household_size: 2, income: 27000` → `ineligible`.

**9. Income parsing: strings and negatives are accepted; bad strings raise.**
`income` goes through `int()`. Numeric strings and negative values are accepted. A non-numeric
string raises `ValueError`. It does not produce an `incomplete` decision, and nothing is recorded.
Input: `income: "5000"` → `eligible`. Input: `income: -5` → `eligible`.
Input: `income: "abc"` → `ValueError: invalid literal for int() with base 10: 'abc'`.
Truncation by `int()` (for example `19999.9`) has no visible effect while the thresholds are
integers, so it is not listed as a bug.

**10. `household_size` is not validated.**
Sizes of `1` and `2` have their own thresholds. Sizes of `3` and above use the linear formula.
Anything else falls through to a dictionary lookup, so it raises `KeyError` or is accepted without
comment.
Input: `household_size: 0` → `KeyError: 0`.
Input: `household_size: -1` → `KeyError: -1`.
Input: `household_size: 1.5` → `KeyError: 1.5`.
Input: `household_size: 7.5, income: 50000` → `eligible` (a threshold of 60000 is applied).
Input: `household_size: True, income: 19999` → `eligible`. `True` is treated as `1`.

**11. `age` is not type-checked.**
Input: `age: "17"` → `TypeError: '<' not supported between instances of 'str' and 'int'`.
The error is raised rather than returned as a decision. Nothing is recorded in the store.

**12. Requests with `request_id` `None` leave no record; `""` is recorded.**
A `None` id produces an `incomplete` decision that is not stored, not cached and not added to
history. The same request is evaluated again on every call, so there is no audit trace.
Input: `request_id: None` → `incomplete`, `missing: ["request_id"]`. `store.decisions` and
`store.history` stay empty.
An empty string is not `None`, so `request_id: ""` is stored under the key `""` and appears in history.
Both cases are treated as incomplete, which hides the difference between them.

## Uncertain

**13. The policy constants are unverifiable from this repository.**
The values `THRESHOLDS = {1: 20000, 2: 27000}`, `EXTRA_PER_PERSON = 6000`, the age cut-off of 18 and
the reason codes `AGE` and `INCOME` are hard-coded. Nothing here links them to a policy document or
a version. The tests pin them as they are. Confirm them with the policy owner before relying on the
suite as evidence that the policy is right.

**14. This module's persistence may not be the production one.**
The README says downstream payment and reporting jobs read "the decision store". `Store` here is
in-memory only: it is lost on restart and has no persistence. Production may wrap or replace it.
If so, the behaviours above may differ in production, and this suite tests only this module.

**15. Only the exact role `"caseworker"` can read every decision.**
Role matching is case-sensitive: `"Caseworker"` is refused. No other staff role is defined. Whether
other roles, such as auditors or reporting staff, should be able to read decisions is not something
this code can tell us.

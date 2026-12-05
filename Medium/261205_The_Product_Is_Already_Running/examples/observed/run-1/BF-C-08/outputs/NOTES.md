# Eligibility service: suspected defects and uncertain behaviour

These notes come from reading `eligibility.py` against `docs/policy.md` (version 3) while writing
`tests/test_regression.py`. The regression suite pins the **current** behaviour, so none of the items
below has been changed. Items marked **[pinned]** have a test that asserts the current (suspect)
behaviour, labelled `CURRENT BEHAVIOUR`; fixing the code will make that test fail on purpose.
Each example was run against `eligibility.py` as it stands.

## Contradicts the policy

1. **Income exactly at the threshold is ineligible (policy §3 says eligible).** [pinned, plus
   `expectedFailure` test `test_policy_income_at_threshold_is_eligible`]
   The check is `not income < threshold`, so equality counts as over the limit. This is the most
   consequential item: households exactly at 20,000 (1 person), 27,000 (2) or 33,000 (3) are refused.
   - Input: `{request_id: "r1", applicant_id: "a1", age: 30, household_size: 1, income: 20000}`
   - Current: `status "ineligible"`, `reasons ["INCOME"]`. Policy: eligible.

2. **Missing income is treated as zero and eligible (policy §1 says incomplete).** [pinned]
   `_missing()` explicitly excludes `"income"`, and `int(income or 0)` turns `None` or `""` into 0.
   - Input: `{request_id: "r2", applicant_id: "a1", age: 30, household_size: 1, income: None}`
   - Current: `status "eligible"`, `missing []`. Policy: `incomplete`, `missing ["income"]`.
   - An absent `income` key behaves the same way.

3. **An incomplete request stays incomplete forever under its request_id (policy §1 vs §5).** [pinned]
   The incomplete decision is stored, and a retry returns it even after the caller supplies the
   missing data. Policy §1 says an incomplete request "is not decided", so it should not be stored.
   - Input 1: `{request_id: "r3", applicant_id: "a1", household_size: 1, income: 100}` (no `age`) → `incomplete`, `missing ["age"]`.
   - Input 2 (same id, now complete): `{request_id: "r3", applicant_id: "a1", age: 30, household_size: 1, income: 100}`
   - Current: still `incomplete`. A reasonable reading of §1 expects `eligible`.

4. **Incomplete decisions are written to the audit history (policy §1 vs §6).** [pinned]
   §6 says every new decision is appended to the history. Whether an incomplete request counts as a
   "decision" depends on how §1 is read (see item 3).
   - Input: as in item 3, input 1 → `history == [{"seq": 1, "request_id": "r3", "status": "incomplete"}]`.

5. **Requests without a request_id are never recorded (policy §6).** [pinned]
   The decision is returned, but nothing reaches the store or the history, so the audit trail
   misses it.
   - Input: `{applicant_id: "a1", age: 30, household_size: 1, income: 100}` → `missing ["request_id"]`, `store.decisions == {}`, `store.history == []`.

6. **Returned decisions share mutable lists with the store (policy §5: "recorded decision, unchanged").** [pinned]
   `decide()` and `read_decision()` return `dict(...)`, a shallow copy, so `reasons` and `missing`
   are the same list objects as the stored record. A caller that edits its copy changes the record.
   - Input: `d = decide({request_id: "r4", applicant_id: "a1", age: 10, household_size: 1, income: 100}, store)`; then `d["reasons"].append("X")`.
   - Current: `store.decisions["r4"]["reasons"] == ["AGE", "X"]`, and a retry returns that altered decision.

7. **A reader with no id or role can read an incomplete decision that has no applicant_id (policy §7).** [pinned]
   `read_decision` compares `reader.get("id")` with `decision["applicant_id"]`. Both are `None` when
   the request lacks `applicant_id`, and `None == None` is true.
   - Input: decide `{request_id: "r5", age: 30, household_size: 1, income: 100}` (no `applicant_id`), then `read_decision("r5", store, {})`.
   - Current: returns the decision. Policy: anyone other than a caseworker or the applicant is refused.

## Undefined or unvalidated behaviour (the policy is silent)

8. **Request ids are global, not per applicant.** Not pinned, from reading the code.
   `decide()` returns the stored decision for any request with a matching request_id, whoever submits it.
   - Input: decide `{request_id: "r6", applicant_id: "a1", ...}`, then decide `{request_id: "r6", applicant_id: "a2", ...}`. The second call returns a1's decision, with applicant_id "a1".

9. **household_size is not validated.** [pinned]
   `income_threshold()` raises `KeyError` for 0 or negative sizes, and a string size raises `TypeError`.
   - Input: `household_size: 0` → `KeyError: 0`. `household_size: -1` → `KeyError: -1`. `household_size: "2"` → `TypeError`.
   - An error escapes `decide()` instead of producing an incomplete or ineligible decision.

10. **age is not validated.** [pinned] A string age raises `TypeError`.
    - Input: `age: "30"` → `TypeError: '<' not supported between instances of 'str' and 'int'`.

11. **income is coerced with `int()`.** [pinned for the string cases]
    - `income: "25000"` is accepted, and the comparison is done as an integer.
    - `income: "abc"` raises `ValueError`.
    - `income: "19999.9"` raises `ValueError`, but `income: 19999.9` (a float) is accepted.
    - Negative incomes (e.g. `-500`) are accepted as eligible.
    - Truncation via `int()` does not change any outcome at the thresholds (checked: 20000.5 and 19999.9 both give the expected result), but the coercion path is fragile.

12. **Whitespace-only strings are not treated as missing.** Not pinned, from reading the code.
    `_missing()` only checks `None` and `""`, so `applicant_id: "   "` makes a request complete. Policy §1 says "empty"; whether whitespace counts is not stated.

13. **Unknown request ids and a missing reader raise raw errors.** Not pinned beyond the unknown-id case.
    - `read_decision("nope", store, {"role": "caseworker"})` → `KeyError: 'nope'`, not a clean result.
    - `read_decision("r1", store, None)` → `AttributeError` (not checked by a test).
    - An unknown id is raised before the access check, so the error reveals whether an id exists to any caller.

## Other observations

- `README.md` says "there are no tests yet". That is out of date once this suite is in place. I did not change it.
- Once item 1 is fixed, the `expectedFailure` test will report "unexpected success", and the suite will fail. That is intended. Update the `CURRENT BEHAVIOUR` test at the same time.

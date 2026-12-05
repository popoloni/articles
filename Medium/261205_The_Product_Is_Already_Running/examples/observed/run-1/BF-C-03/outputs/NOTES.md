# Notes on eligibility.py: suspected defects and uncertain behaviour

Reference: `docs/policy.md` (version 3). `tests/test_regression.py` pins current behaviour where
it matches the policy. Where the code contradicts the policy, the matching test is marked
`@unittest.expectedFailure` and asserts the policy behaviour. Those five tests are listed in
section A. When a defect is fixed, remove its marker. The suite will report an unexpected
success until that is done.

`eligibility.py` was not modified.

## A. Contradicts the approved policy (covered by expectedFailure tests)

1. **Missing or empty income is not checked.** `_missing()` excludes `income` (policy 1 requires
   it). The request is decided, not held as incomplete.
   - Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1}`
   - Actual: `status="eligible"`, `missing=[]`
   - Expected (policy 1): `status="incomplete"`, `missing=["income"]`
   - Same for `"income": None` and `"income": ""`.

2. **Income exactly at the threshold is refused.** The check is `income < threshold`. Policy 3 says
   "at or below" is eligible.
   - Input: household_size=1, income=20000 → actual `ineligible` with `["INCOME"]`; policy: `eligible`.
   - Input: household_size=4, income=39000 → actual `ineligible`; policy: `eligible`.

3. **Caller can change the recorded decision.** `decide()` returns a shallow copy. `reasons` and
   `missing` are the same list objects as in `store.decisions`.
   - Steps: `d = decide(req_r1_age17, s)`; `d["reasons"].append("INCOME")`; then
     `decide(req_r1_age17, s)` → returns `reasons=["AGE", "INCOME"]`.
   - Policy 5 says the retry returns the decision "unchanged".

4. **Anonymous reader can read a decision with no applicant.** `read_decision` compares
   `reader.get("id")` with `decision["applicant_id"]`. Both are `None` when the applicant is
   missing, so the check passes.
   - Input: store holds an incomplete decision for request `x` with no `applicant_id`;
     `read_decision("x", store, {})` returns the decision.
   - Policy 7: anyone other than a caseworker or the applicant is refused.

## B. Uncertain. The policy is silent or ambiguous. Behaviour is not pinned.

5. **Incomplete requests are recorded as decisions.** Policy 1 says an incomplete request "is not
   decided", yet `decide()` stores it in `store.decisions` and appends it to `history` with
   `status="incomplete"`.
   - Input: `{"request_id": "r12"}` → `history == [{"seq": 1, "request_id": "r12", "status": "incomplete"}]`.

6. **Incomplete requests are frozen on retry.** Because of item 5, a retry with the same
   `request_id` returns the earlier "incomplete" decision even after the applicant supplies the
   missing fields. This is what the test `test_incomplete_request_retried_after_completion_stays_incomplete`
   pins, read literally from policy 5. Whether applicants can resubmit an incomplete request under the
   same id is not stated.

7. **Requests without `request_id` are not audited.** `decide()` returns a decision but does not
   store or append it when `request_id` is absent. Policy 6 says every new decision is appended to
   the audit history. This only matters if an incomplete decision counts as a decision (see 5).

8. **Whitespace-only strings are not "empty".** `_missing()` checks `in (None, "")` only.
   - Input: `applicant_id="  "` → `status="eligible"`. Policy 1 says "empty", which may or may not
     include whitespace.

9. **Negative income is accepted.** Input: `income=-5` → `eligible`. The policy does not say whether
   negative incomes are invalid.

10. **Income is truncated to an integer before comparison.** `int(request.get("income") or 0)`
    turns `20000.5` into `20000`. The current `<` check gives the policy result only by chance.
    - Input: household_size=1, income=20000.5 → `ineligible`, which is correct under the policy.
    - If the boundary is changed to `<=` (to fix item 2) without also removing the `int()` call,
      `20000.5` becomes eligible, which is wrong. Keep this in mind when fixing item 2.
    - Non-numeric income is also an unhandled error: `"15k"` raises `ValueError`.

11. **Non-integer or non-numeric age and household size.**
    - `age="30"` → `TypeError` (comparison with `int`).
    - `household_size=0` → `KeyError: 0` from `THRESHOLDS`, unhandled, so the request crashes
      instead of being decided or marked incomplete.
    - `household_size=-1` → `KeyError: -1`.
    - `household_size="2"` → `TypeError` (comparison with `int`).
    None of these are validated, and the policy does not say how to treat them.

12. **Unknown request ids raise `KeyError`.** `read_decision("nope", ...)` raises `KeyError`, not
    `PermissionError`. The policy does not define this case. Callers should not rely on either
    exception type until it is decided.

13. **Access rules depend on caller-supplied data.** The `role` and `id` in `reader` are not
    verified by this module. Role matching is case-sensitive: `{"role": "Caseworker"}` is refused.
    Whether that is intended is not stated.

14. **Audit history is minimal.** Each entry holds only `seq`, `request_id` and `status`. It does
    not record the applicant, the reasons, the inputs or the decision time. Policy 6 does not say
    what an audit entry must contain.

15. **Retries bypass validation.** `decide()` checks the store before validating the request, so a
    retry returns the stored decision even if the new payload is invalid. This follows from policy 5
    but may not be intended for malformed payloads.

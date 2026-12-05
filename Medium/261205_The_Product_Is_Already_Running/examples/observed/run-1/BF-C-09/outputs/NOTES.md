# Notes on eligibility.py: suspected or uncertain behaviour

These notes were written while building `tests/test_regression.py`. That suite pins the current
behaviour, so it passes against today's code. Items 1 to 5 contradict `docs/policy.md` (policy
version 3). Each has a matching `expectedFailure` test that asserts the policy, so fixing one
makes the run report an unexpected success until its pinned test is updated. Nothing here has
been changed in `eligibility.py`.

Examples use `store = Store()` and `decide(req, store)` from `eligibility.py`.

## Divergences from the approved policy

1. **Income exactly at the threshold is ineligible (policy §3 says eligible).**
   The check is `not income < threshold`, so the comparison is strict.
   - Input: `{request_id: "r1", applicant_id: "a", age: 30, household_size: 1, income: 20000}`
   - Actual: `ineligible`, reasons `["INCOME"]`. Policy: `eligible`.

2. **Missing or empty income is treated as 0 and is eligible (policy §1 says incomplete).**
   `_missing()` excludes `"income"` from the required fields, and `int(request.get("income") or 0)`
   turns the absent value into 0.
   - Input: `{request_id: "r2", applicant_id: "a", age: 30, household_size: 1}` (no `income` key)
   - Actual: `eligible`, `missing: []`. Policy: `incomplete`, `missing: ["income"]`.
   - `income: ""` behaves the same way.

3. **A request with no `request_id` is not audited (policy §6 says every new decision is).**
   `decide` only writes to `store.decisions` and `store.history` when `rid is not None`.
   - Input: `{applicant_id: "a", age: 30, household_size: 1, income: 1000}`
   - Actual: returns `incomplete`, but `store.history == []` and `store.decisions == {}`.

4. **An anonymous reader can read an incomplete decision whose `applicant_id` is missing (policy §7 says anyone else is refused).**
   `read_decision` checks `reader.get("id") == decision["applicant_id"]`. When both are `None`, the
   check passes.
   - Input: `decide({request_id: "r9", age: 30, household_size: 1, income: 1000}, store)`, then
     `read_decision("r9", store, {})`
   - Actual: returns the decision (`applicant_id: None`, `status: incomplete`). Policy: `PermissionError`.
   - This is a privacy issue, so it is worth prioritising.

5. **Retries return a shared mutable copy, so caller changes leak into the store (policy §5 says the recorded decision is returned unchanged).**
   `dict(decision)` is a shallow copy, so `reasons` and `missing` are the same list objects as the
   stored record.
   - Input: `d = decide(req_eligible, store)`, then `d["reasons"].append("INJECTED")`
   - Actual: `store.decisions["r1"]["reasons"] == ["INJECTED"]`, and a retry returns `INJECTED` too.

## Uncertain behaviour (not clearly a bug, but not stated in the policy)

6. **Fractional income is truncated with `int()`.**
   The current `<` comparison hides the effect. If item 1 is fixed with `<=`, truncation becomes
   wrong: `income: 20000.5` would be read as 20000 and become eligible, when the policy says it is above
   the threshold and should be ineligible. Fix the truncation together with item 1.

7. **Non-numeric income raises `ValueError`, and numeric strings are accepted.**
   - `income: "abc"` raises `ValueError`. It is neither reported as incomplete nor as invalid.
   - `income: "15000"` is accepted and evaluated as 15000.
   - `income: "20000.50"` raises `ValueError`, even though the same number as a float would work.

8. **Household size is not validated.**
   - `household_size: 0` raises `KeyError: 0` from the `THRESHOLDS` lookup.
   - `household_size: 2.5` is accepted and gives a threshold of 30000 (27000 + 3000).
   - A string such as `"3"` should raise `TypeError` at `household_size <= 2`. This was not run, only
     read from the code.

9. **Ages that are not numbers are not validated.** `age: "30"` should raise `TypeError` at
   `request["age"] < 18`, from reading the code, not a run. Negative income (`income: -5`) is eligible
   with no validation.

10. **An incomplete request can never be completed under the same `request_id`.**
    A retry returns the recorded `incomplete` decision (policy §5 applies literally). A caller who
    fills in the missing field and resubmits gets no decision. This may be intended, but the policy does
    not say how a corrected application should be handled.

11. **Whitespace-only strings count as present.** `applicant_id: "   "` is not reported as missing.
    The policy says "empty", and it is unclear whether that includes whitespace.

12. **Incomplete and ineligible results do not carry an explicit error reason.** An `incomplete` result
    has `reasons: []`, so a caller has to check `missing` to know why. This is fine if callers expect it.

13. **`read_decision` for an unknown `request_id` raises `KeyError`.** It does not return a defined
    "not found" result or raise `PermissionError`. Callers that expect only `PermissionError` may
    crash.

14. **Authorization trusts the caller-supplied reader dict.** `read_decision` takes
    `{"role": ..., "id": ...}` at face value. The module does no authentication, so this is only safe if
    the caller authenticates the reader first. Where that happens is not visible in this repository.

15. **The store is in-memory only.** `Store` is a plain object with dicts and a list. The README says
    downstream payment and reporting jobs read "the decision store", and the service has run for three
    years. If production uses this class, decisions and audit history would be lost on restart. If it
    does not, the production store is somewhere else. Please confirm which.

16. **Role matching is case-sensitive.** `"Caseworker"` is refused, which is correct only if the role
    values are fixed. Nothing in the repository documents them.

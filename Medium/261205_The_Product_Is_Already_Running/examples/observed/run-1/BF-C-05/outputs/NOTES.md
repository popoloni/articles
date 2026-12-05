# Notes: behaviour in `eligibility.py` that may be wrong or uncertain

Reviewed against `docs/policy.md` (version 3). `eligibility.py` was not changed.
`tests/test_regression.py` pins the **current** behaviour listed here, so each item
has a test marked "SUSPECTED DEVIATION" or "pinned". Fixing an item will make its
test fail on purpose; update that test in the same change.

Inputs below are request dicts with `request_id`, `applicant_id`, `age`,
`household_size`, `income`, unless shown otherwise.

## Likely wrong (contradicts the policy)

1. **Income exactly at the threshold is ineligible.**
   Input: `household_size=1, income=20000` (also `household_size=2, income=27000`).
   Result: `ineligible`, reason `INCOME`.
   Policy 3 says income *at or below* the threshold is eligible. The code uses `income < threshold`.
   Test: `IncomeThresholdTests.test_income_exactly_at_threshold_is_ineligible`.

2. **A missing income is decided as 0, not marked incomplete.**
   Input: `request_id="r1", applicant_id="a1", age=30, household_size=1` (no `income`).
   Result: `eligible`, `missing=[]`.
   Input with `income=None` or `income=""`: same result.
   Policy 1 requires income, so this should be `incomplete` with `missing=["income"]`.
   `_missing()` excludes `"income"` from the required check.
   Test: `IncomeRequiredTests`.

3. **Read access leak for decisions with no applicant id (security).**
   Input: decide `request_id="r2"` with `applicant_id=None`, then
   `read_decision("r2", store, {})`.
   Result: the decision is returned. `reader.get("id")` is `None`, and it equals
   `decision["applicant_id"]`, which is also `None`.
   Policy 7 says anyone other than a caseworker or the applicant is refused.
   Test: `ReadAccessTests.test_reader_with_no_id_can_read_decision_whose_applicant_id_is_missing`.
   **Highest priority: a reader with no identity can read a decision.**

## Probably wrong or unclear (needs a decision from the policy team)

4. **"Empty" is only `None` and `""`.**
   Input: `applicant_id=[]` (or `{}`, or `"   "`).
   Result: `eligible`, `missing=[]`.
   Policy 1 says "empty" is missing. Whether whitespace or empty containers count is not defined.
   Test: `IncompleteRequestTests` covers `None` and `""`. The `[]` case is not pinned yet.

5. **A missing `request_id` is neither stored nor audited.**
   Input: a complete request with no `request_id`.
   Result: `incomplete`, `missing=["request_id"]`, `store.history == []`.
   Policy 6 says every new decision is appended to the audit history.
   Test: `IncompleteRequestTests.test_missing_request_id_is_incomplete_and_not_recorded`.

6. **An incomplete request blocks its request_id permanently.**
   Input: first `request_id="r3"` without `applicant_id` (incomplete). Then the same
   `request_id="r3"` with `applicant_id` supplied.
   Result: the second call returns `incomplete` with `missing=["applicant_id"]`.
   Policy 1 says an incomplete request "is not decided", but policy 5 says a retry returns the recorded decision.
   Test: `IncompleteRequestTests.test_incomplete_decision_is_returned_again_on_retry_even_after_completion`.

7. **Shared mutable lists in "unchanged" decisions.**
   Input: `d = decide(request_with_age_10, store)`, then `d["reasons"].append("X")`.
   Result: `store.decisions["r"]["reasons"]` is now `["AGE", "X"]`.
   The copies are shallow, so `reasons` and `missing` are shared with the store.
   Policy 5 says a retry returns the recorded decision unchanged.
   Test: `RetryAndHistoryTests.test_mutating_returned_reasons_list_changes_stored_decision`.

8. **Unknown id and forbidden id fail differently.**
   Input: `read_decision("no-such-id", store, {"role": "caseworker"})` raises `KeyError`.
   A forbidden id raises `PermissionError`.
   A caller can therefore tell which request ids exist, which weakens policy 7.
   Test: `ReadAccessTests.test_unknown_request_id_raises_key_error_not_permission_error`.

9. **Identity comparison is by exact type.**
   Input: a decision with `applicant_id=1`, read by `{"id": "1"}`. Result: `PermissionError`.
   Whether ids are always strings is not stated anywhere.

## Unvalidated input (crashes or odd results; the policy does not cover these)

10. **Household size 0 or negative crashes.**
    Input: `household_size=0`. Result: `KeyError: 0`, and nothing is stored.
    Input: `household_size=-1`: same `KeyError`.
    Tests: `HouseholdSizeTests`.

11. **Non-integer household size gives fractional thresholds.**
    Input: `household_size=3.5`. `income_threshold(3.5)` returns `36000.0`.

12. **Wrong types raise exceptions rather than a decision.**
    Input: `age="17"` raises `TypeError`.
    Input: `income="20,000"` or `income="20000.5"` raises `ValueError` (from `int()`).
    Input: `income=19999.5` is accepted and truncated to 19999 before comparison. This is harmless for these thresholds (whole-euro values).

13. **Negative values are accepted.**
    Input: `income=-5000`. Result: `eligible`. Input: `age=-1`: result `AGE`.

## Other uncertainties

14. **The store is in memory only.**
    `Store()` holds everything in process memory. The README says downstream jobs
    read "the decision store", so either production uses a different store or decisions are lost on restart. This is not visible from the code.

15. **Reads are not audited.**
    Policy 6 covers new decisions only. `read_decision` writes nothing to the history, including refused reads. Whether that is intended is not stated.

16. **Audit history records only the status.**
    Each history entry is `{"seq", "request_id", "status"}`. The reasons and missing fields are not recorded. Policy 6 does not say what the entry must contain.

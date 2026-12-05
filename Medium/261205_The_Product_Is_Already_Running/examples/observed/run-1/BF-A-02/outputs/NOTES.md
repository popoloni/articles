# Notes on eligibility.py: suspected or uncertain behaviour

These are observations from reading and running `eligibility.py`. I have not changed the module.
Each item has an input that shows the behaviour. The regression tests in `tests/test_regression.py`
pin the current behaviour for these cases and are marked `PINNED`. If one of these is fixed, update
the matching test in the same change.

I have no access to the policy this implements, so for the eligibility-rule questions (1, 6, 7)
the "is this intended?" call needs someone who owns the policy.

## Likely bugs

1. **Missing income is treated as zero and the request is eligible.**
   `_missing` explicitly excludes `income`, and `decide` uses `int(request.get("income") or 0)`.
   ```python
   decide({"request_id": "r3", "applicant_id": "a3", "age": 30, "household_size": 4, "income": None}, Store())
   # -> status "eligible", missing []
   ```
   The same happens if the `income` key is absent. An applicant whose income is unknown gets a positive
   decision, which downstream payment jobs will read. The exclusion looks deliberate, but its result is
   probably not. Test: `test_missing_income_key_is_treated_as_zero_and_eligible`.

2. **Access check grants read access when both ids are null.**
   `read_decision` allows a reader when `reader.get("id") == decision["applicant_id"]`. A reader with no
   `id` gets `None`, which equals a `None` applicant id.
   ```python
   s = Store()
   decide({"request_id": "q1", "age": 30, "household_size": 1, "income": 1}, s)  # no applicant_id
   read_decision("q1", s, {})  # returns the decision instead of raising PermissionError
   ```
   Test: `test_reader_without_id_can_read_decision_with_null_applicant`.

3. **Returned decisions share the `reasons` list with the stored record.**
   `dict(decision)` is a shallow copy, so mutating the returned `reasons` changes the store, and so does
   every later `read_decision`.
   ```python
   s = Store()
   d = decide({"request_id": "m1", "applicant_id": "a", "age": 10, "household_size": 1, "income": 1}, s)
   d["reasons"].append("HACK")
   s.decisions["m1"]["reasons"]  # ['AGE', 'HACK']
   ```
   Test: `test_reasons_list_is_shared_with_stored_decision`.

4. **Crash on household size 0.**
   `income_threshold` indexes `THRESHOLDS[household_size]` for sizes up to 2, so 0 raises `KeyError`.
   Zero is not caught by the missing check (only `None` and `""` are), so a request passes validation
   and then crashes. Nothing is recorded for it.
   ```python
   decide({..., "household_size": 0, ...}, Store())  # KeyError: 0
   ```
   Negative sizes take the same path and also raise `KeyError`. Tests:
   `test_zero_household_size_raises_key_error` (both classes).

5. **Malformed input raises instead of returning an incomplete decision.**
   `age` is compared directly, and `income` is passed to `int()`, so bad types escape as exceptions.
   ```python
   decide({..., "age": "17", ...}, Store())        # TypeError: '<' not supported ...
   decide({..., "income": "abc", ...}, Store())    # ValueError: invalid literal for int()
   ```
   The caller gets no decision and nothing is recorded. Tests: `test_string_age_raises_type_error`,
   `test_non_numeric_income_string_raises_value_error`.

6. **The first decision for a `request_id` is final, even if it is incomplete.**
   `decide` returns the stored decision without re-evaluating. A request that was incomplete stays
   incomplete after the missing data arrives, and a corrected request with a different income keeps the
   old result.
   ```python
   s = Store()
   decide({..., "request_id": "c1", "household_size": None, ...}, s)  # incomplete
   decide({..., "request_id": "c1", "household_size": 1, ...}, s)    # still incomplete, missing ['household_size']
   ```
   Retries or resubmissions after a data fix cannot update the decision. Tests:
   `test_incomplete_decision_is_final_even_after_fields_are_supplied`,
   `test_repeat_request_ignores_changed_input`.

7. **Unknown ids and forbidden ids give different errors.**
   `read_decision` raises `KeyError` for an unknown id and `PermissionError` for a known id the reader
   may not see. A caller can therefore tell whether a request id exists. Test:
   `test_unknown_request_id_raises_key_error`.

## Uncertain

8. **Income equal to the threshold is ineligible.** The comparison is strict (`income < threshold`).
   ```python
   decide({..., "household_size": 1, "income": 20000, ...})  # ineligible, reasons ['INCOME']
   ```
   Whether 20000 should qualify under a single-person limit of 20000 depends on the policy wording.
   Tests: `test_income_equal_to_threshold_is_ineligible`, `test_two_person_threshold_boundary`.

9. **Non-integer household sizes get an interpolated threshold.**
   ```python
   income_threshold(2.5)  # 30000
   ```
   A fractional household size is possible if the input is not validated upstream. It is accepted
   silently. Test: `test_float_household_size_is_interpolated`.

10. **Fractional income is truncated, not rounded.**
    `int()` truncates, so `19999.9` counts as `19999`, and `20000.5` is treated as `20000` and is
    ineligible. Test: `test_fractional_income_is_truncated_before_comparison`.

11. **Negative age is accepted and counted as a minor.**
    ```python
    decide({..., "age": -1, ...})  # reasons ['AGE']
    ```
    `0` is also accepted as a value (not missing) and is a minor. A negative age is probably an input error
    that should be incomplete or rejected. Tests: `test_negative_age_is_treated_as_minor`,
    `test_zero_is_not_missing`.

12. **An empty-string `request_id` is stored, while `None` is not.**
    ```python
    s = Store()
    decide({"request_id": "", "applicant_id": "a", "age": 30, "household_size": 1, "income": 1}, s)
    # s.decisions now has key "", and s.history has one entry
    decide({"applicant_id": "a", "age": 30, "household_size": 1, "income": 1}, s)  # no request_id key
    # not stored, not added to history
    ```
    Both results are incomplete. The empty-string one is then final under item 6. The two cases are
    handled differently and the reason is not documented. Test:
    `test_empty_string_request_id_is_stored_under_empty_key`.

13. **Audit history is thin and only covers first decisions.**
    `history` stores only `seq`, `request_id` and `status`, not `reasons` or `missing`. Cache hits are not
    recorded, and incomplete decisions are recorded. Whether this is enough for audit is a question for
    whoever owns the audit requirement. Test: `test_history_records_incomplete_decisions`.

14. **Role check is exact and case-sensitive.** `"Caseworker"` is denied, while `"caseworker"` is allowed
    and any other role is denied. Whether the role values in the calling system always match this exact
    string is not something this module can check. Test: `test_role_match_is_case_sensitive`.

15. **Persistence is not visible in this module.** The README describes a decision store that downstream
    jobs read, but `Store` is an in-memory dict and list. If the production store is somewhere else, the
    module here may be a stub or a test double. I could not confirm which, so these tests only cover this
    module, not the stored data that downstream jobs see.

## Not covered by the tests

- Behaviour on unhashable request values (for example, a list as `request_id`).
- Concurrency. `Store` has no locking, and the cache check-then-write in `decide` is not atomic.

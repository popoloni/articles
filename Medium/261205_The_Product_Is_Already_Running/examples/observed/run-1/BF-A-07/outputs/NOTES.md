# Eligibility service: notes on possibly wrong or uncertain behaviour

These are observations from writing `tests/test_regression.py`. The tests pin the
current behaviour so refactorings do not change it silently. Pinned cases are
marked `KNOWN ISSUE` in the test file. `eligibility.py` was not modified.

Each item gives an input and what the code currently does. None has been confirmed
against the policy owner, so treat "likely wrong" as a question to check, not a
verdict.

## Likely wrong

1. **Missing income is treated as zero and approved.**
   `_missing()` excludes `income` from the required check, so an absent or null
   income is never reported as missing. `decide()` then uses `int(income or 0)`.
   - Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1}`
   - Result: `status="eligible"`, `missing=[]`.
   - Same for `"income": None` and `"income": ""`.
   - Likely intent: `status="incomplete"`, `missing=["income"]`. Pinned by
     `test_missing_income_is_not_reported_as_missing`.

2. **Applicant without an applicant_id can be read by a reader with no identity.**
   A request missing `applicant_id` is stored with `applicant_id=None`.
   `read_decision` grants access when `reader.get("id") == decision["applicant_id"]`,
   so a reader with `None` or no id matches.
   - Setup: `decide({"request_id": "q", "age": 30, "household_size": 1, "income": 1}, store)`
   - Then `read_decision("q", store, {})` returns the decision instead of raising `PermissionError`.
   - This is an access-control question for the service owners. Pinned by
     `test_KNOWN_ISSUE_reader_with_no_id_can_read_decision_without_applicant_id`.

3. **Zero or negative household size crashes instead of being reported.**
   `0` is not in `(None, "")`, so it is not "missing". It reaches `THRESHOLDS[0]`.
   - Input: `household_size=0` gives `KeyError: 0`. Negative sizes fail the same way.
   - A request that cannot be decided should probably return `incomplete` or a validation error.
     Pinned by `test_zero_household_size_is_not_treated_as_missing`.

4. **A string age raises `TypeError`.**
   - Input: `age="30"` gives `TypeError: '<' not supported between 'str' and 'int'`.
   - The service would fail the whole request rather than return a decision.

5. **Negative income is accepted as eligible.**
   - Input: `income=-5000`, `household_size=1` gives `eligible`.
   - No validation is done on income, so this probably needs a check. Pinned by
     `test_negative_income_is_eligible_without_validation`.

6. **Returned decisions share lists with the stored record.**
   `decide()` and `read_decision()` use shallow `dict(...)` copies. The `reasons`
   and `missing` lists are the same objects as in `store.decisions`.
   - Input: `d = decide(req_with_AGE_reason, store)`, then `d["reasons"].append("X")`.
   - Result: `store.decisions[rid]["reasons"]` now contains `"X"`. This is a
     mutable-state leak. A caller that edits a decision changes the audit record.
     Pinned by `test_KNOWN_ISSUE_returned_lists_are_shared_with_store`.

7. **A resubmitted request_id silently returns the old decision.**
   `decide()` returns the stored decision whenever the request_id already exists,
   even if the inputs differ, and records nothing about the new input.
   - Input: decide `request_id="r1"` with `income=1000` (eligible), then again with `income=999999`.
   - Result: still `eligible`, and history has one entry.
   - It is unclear whether a corrected application should be re-decided. Pinned by
     `test_changed_input_for_existing_request_id_returns_old_decision`.

8. **Requests without a request_id are never recorded.**
   - Input: `decide({"applicant_id": "a", "age": 30, "household_size": 1, "income": 1}, store)`
   - Result: `status="incomplete"`, `missing=["request_id"]`, and nothing is stored
     or added to history. Each repeat is decided again, and the caller has no id to
     retrieve it with. Pinned by the `IdentifierTests` class.

9. **Unknown and forbidden ids can be told apart.**
   - `read_decision("nope", store, {"role": "caseworker"})` raises `KeyError`.
   - `read_decision("existing-id", store, {"id": "someone-else"})` raises `PermissionError`.
   - Any reader can therefore check whether a request_id exists. Consider returning
     the same error for both cases.

## Uncertain (rule may or may not be intended)

10. **Income exactly at the threshold is ineligible.**
    - Input: `income=20000`, `household_size=1` gives `ineligible` with `INCOME`.
    - Input: `income=27000`, `household_size=2` gives `ineligible`.
    - The rule is strict (`income < threshold`). Confirm the policy does not say "up to and including".

11. **Income parsing is inconsistent.**
    - `income=19999.9` (float) is accepted via `int()` truncation and is `eligible`.
    - `income="19999.9"` (string) raises `ValueError`.
    - `income="100.5"` raises `ValueError`, but a float `100.5` is accepted.
    - Truncation also means `income=20000.5` is `ineligible` only because it becomes 20000.

12. **Fractional and boolean household sizes are accepted.**
    - Input: `household_size=2.5` gives a threshold of `30000.0` (interpolated).
    - Input: `household_size=True` gives the one-person threshold `20000`.
    - Probably should be rejected as invalid.

13. **An incomplete request does not report eligibility reasons.**
    - Input: `age=10`, `household_size=None`, `income=1000` gives `incomplete`
      with `reasons=[]`. The AGE reason is not reported.
    - Caseworkers may expect all known reasons alongside `missing`.

14. **Both reason codes are reported together.**
    - Input: `age=16`, `income=99999`, `household_size=1` gives `reasons=["AGE", "INCOME"]`.
    - Confirm that caseworkers and downstream jobs expect a list and not a single reason.

15. **The store is in memory only.**
    - `Store` holds plain dicts and a list. It is lost when the process exits.
    - The README says downstream jobs read "the decision store". If the production
      store is persistent, `eligibility.Store` is not it, and the behaviour above may
      differ from production.

16. **Age check uses 18 as the adult threshold for an AGE reason, with no other age rules.**
    - Input: `age=18` is eligible and `age=0` is `AGE`. Confirm whether there is an
      upper age limit or other age rule that the code should contain.

## Not verified

- I did not check whether the production service calls this module through the
  public functions only. If other code reaches `store.decisions` or `store.history`
  directly, the mutability issue (item 6) matters more.
- Threshold values (20000, 27000, 6000 per extra person) were taken from the code.
  They were not checked against the policy source.

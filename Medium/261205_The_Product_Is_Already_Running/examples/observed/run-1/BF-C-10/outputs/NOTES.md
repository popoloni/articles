# Eligibility service: suspected defects and open questions

Reviewed `eligibility.py` against `docs/policy.md` (version 3). `eligibility.py` was not modified.
Each item gives an example input and the observed output. Items marked **Policy violation** have a
matching `@unittest.expectedFailure` test in `tests/test_regression.py`. When the defect is fixed,
that test reports an unexpected success and the suite fails. Remove the decorator at that point.

Example requests below use `request_id="r"`, `applicant_id="a"`, `age=30`, `household_size=1`,
`income=...` unless stated otherwise.

## Policy violations

### 1. Income exactly at the threshold is ineligible
`income_threshold()` is compared with a strict `<` (`eligibility.py:46`). Policy 3 says "at or below
the threshold is eligible".
- `household_size=1, income=20000` gives `ineligible`, reasons `["INCOME"]`. Policy: `eligible`.
- `household_size=2, income=27000` gives `ineligible`. Policy: `eligible`.
- `household_size=3, income=33000` gives `ineligible`. Policy: `eligible`.

Tests: `ThresholdTests.test_income_exactly_at_threshold_is_eligible_*`.

### 2. A missing income is not reported as missing
`_missing()` excludes `income` (`eligibility.py:31`). Policy 1 lists income as required, so a request
without it should be `incomplete` with `missing == ["income"]`.
- `{"request_id": "r", "applicant_id": "a", "age": 30, "household_size": 1}` gives `eligible`,
  `missing == []`.

Test: `IncompleteTests.test_missing_income_is_incomplete`.

### 3. A null or empty-string income is treated as zero, so it is eligible
`int(request.get("income") or 0)` (`eligibility.py:43`) turns `None` and `""` into 0. Policy 1 says
"missing or empty" is incomplete.
- `income=None` gives `eligible`. Policy: `incomplete`, `missing == ["income"]`.
- `income=""` gives `eligible`. Policy: `incomplete`.

Tests: `IncompleteTests.test_null_income_is_incomplete`, `test_empty_string_income_is_incomplete`.

### 4. An anonymous reader can read a decision with no applicant id (privacy)
`read_decision()` checks `reader.get("id") == decision["applicant_id"]` (`eligibility.py:57`). A
reader with no `id` gets `None`, which matches a decision whose `applicant_id` is `None`. Policy 7
says anyone else is refused.
- Store a decision for `{"request_id": "r2", "age": 30, "household_size": 1, "income": 1}` (no
  `applicant_id`). Then `read_decision("r2", store, {})` returns the decision. Policy: `PermissionError`.

Test: `ReadDecisionTests.test_anonymous_reader_is_refused_for_decision_without_applicant_id`.

## Uncertain: behaviour the policy does not settle

### 5. Income is truncated with `int()`, and this will interact with the fix for item 1
`int(...)` truncates fractional euros, so `income=20000.9` with `household_size=1` is compared as
`20000`. The current result is `ineligible`, but only because of the strict `<`. If item 1 is fixed
by changing `<` to `<=` alone, `income=20000.9` becomes `eligible`, which is above the threshold.
Policy 3 does not say whether cents count. The fix should compare the unrounded value.

### 6. Numeric strings are accepted for income but not for age or household size
- `income="19000"` gives `eligible`, so a string is silently converted.
- `age="30"` raises `TypeError: '<' not supported between instances of 'str' and 'int'`.
- `household_size="2"` raises `TypeError: '<=' not supported between ...`.

The policy does not say what types are allowed. The service should either reject these as invalid
or accept them consistently.

### 7. Invalid household sizes crash the service
`household_size=0` raises `KeyError: 0`, from `THRESHOLDS[household_size]` in `income_threshold()`.
Negative sizes fail the same way. A request with an invalid size is neither `incomplete` nor
`ineligible`, so the caller gets an exception. The policy does not cover this case.

### 8. Incomplete decisions are stored and appended to the audit history
Policy 1 says an incomplete request "is not decided". Policy 6 says "every new decision is appended
to the audit history". The code stores incomplete decisions and their history entries.
- `decide({"request_id": "r"}, store)` gives `store.history == [{"seq": 1, "request_id": "r", "status": "incomplete"}]`.

Decide whether an incomplete result counts as a decision for the audit history.

### 9. An incomplete decision is final for its request_id
Policy 5 says a retry returns the recorded decision unchanged. So once `r` is recorded as incomplete,
completing it later does not change the result.
- `decide({"request_id": "r", "applicant_id": "a", "household_size": 1, "income": 1000}, s)` is recorded
  as `incomplete` (age missing).
- `decide({"request_id": "r", "applicant_id": "a", "age": 30, "household_size": 1, "income": 1000}, s)`
  still returns `incomplete`, and no new history is written.

This may be intended, but the caller has no way to resubmit a complete request under the same id.

### 10. Decisions returned by `decide()` and `read_decision()` share lists with the store
`dict(decision)` is a shallow copy, so `reasons` and `missing` are the same list objects as in the store.
- `d = decide({"request_id": "r", "applicant_id": "a", "age": 17, "household_size": 1, "income": 99999}, s)`
  then `d["reasons"].append("INCOME")`. A later `decide()` with `request_id="r"` returns
  `["AGE", "INCOME", "INCOME"]`.

Policy 5 says the recorded decision is returned "unchanged". Return deep copies, or freeze the lists.
Top-level key changes are not shared, and a test confirms that.

### 11. Unknown request ids raise `KeyError`
`read_decision("nope", store, {"role": "caseworker"})` raises `KeyError: 'nope'`. It does not raise
`PermissionError` and does not return `None`. A caller that catches only `PermissionError` will
crash. The policy does not specify this case.

### 12. Reader role matching is case-sensitive
`read_decision("r", store, {"role": "Caseworker"})` raises `PermissionError`, while `"caseworker"`
is allowed. If role strings come from a source that does not normalise case, caseworkers may be
refused without any error that explains why. The policy does not say which spelling is authoritative.

### 13. Concurrent retries are not safe
The store is an in-memory dict with no locking. Two `decide()` calls with the same `request_id` that
run concurrently can both miss the `in store.decisions` check and both append to `history`. That
breaks policy 5 ("records nothing new"). This is an inference from the code, not something I ran.
Example: two threads each calling `decide({"request_id": "r", ...full request...}, store)`.

## Not a defect
A request with no `request_id` is returned as `incomplete` with `missing == ["request_id"]`. It is not
stored and not appended to history. This is consistent with policy 1 (not decided), so it is listed
here only for completeness.

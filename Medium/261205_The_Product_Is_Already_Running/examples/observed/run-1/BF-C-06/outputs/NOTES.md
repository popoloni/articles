# Eligibility service: suspected defects and open questions

Compared `eligibility.py` against `docs/policy.md` (version 3) while writing `tests/test_regression.py`.
`eligibility.py` was not modified. Each item below was checked by running the code.

Six tests in `tests/test_regression.py` are marked `@unittest.expectedFailure`. Each one asserts the policy
behaviour, and the current code fails it. Fixing an item makes its test report "unexpected success", which
fails the run. Remove that test's decorator when you fix the item.

## Contradicts the policy (fix needed, probably)

### 1. Income exactly at the threshold is refused (high)
Policy 3 says "at or below the threshold is eligible". `decide` uses `not income < income_threshold(...)`, which is strict.
- `{"household_size": 1, "income": 20000, ...}` gives `ineligible`, reason `["INCOME"]`. Policy: eligible.
- `{"household_size": 2, "income": 27000, ...}` gives `ineligible`. Policy: eligible.
- `{"household_size": 3, "income": 33000, ...}` gives `ineligible`. Policy: eligible.

This affects every household whose income is exactly on a threshold. Test: `test_income_exactly_at_threshold_is_eligible`.

### 2. Missing income is decided as zero (high)
Policy 1 makes income a required field, so a request without it is `incomplete`. `_missing` leaves out `"income"`, and
`int(request.get("income") or 0)` turns a missing value into 0.
- `{"request_id": "r", "applicant_id": "a", "age": 30, "household_size": 1, "income": None}` gives `eligible`, `missing: []`.
- The same happens with `"income": ""` and with the `income` key left out entirely.

Tests: `test_income_none_is_incomplete`, `test_income_empty_string_is_incomplete`, `test_income_absent_is_incomplete`.

### 3. Anonymous reader can see an incomplete decision with no applicant (privacy, high)
Policy 7 says anyone other than a caseworker or the applicant is refused. `read_decision` checks
`reader.get("id") == decision["applicant_id"]`. If both values are `None`, the check passes.
- `decide({"request_id": "x", "age": 30, "household_size": 1, "income": 5000}, store)` (no `applicant_id`), then
  `read_decision("x", store, {})` returns the decision. It should raise `PermissionError`.

Test: `test_reader_with_no_id_cannot_read_decision_without_applicant`.

### 4. Requests without a request_id are never recorded (medium)
Policy 6 says every new decision is appended to the audit history. `decide` only stores and audits when `request_id` is not `None`.
- `decide({"applicant_id": "a", "age": 30, "household_size": 1, "income": 5000}, store)` returns `incomplete`,
  but `store.history` and `store.decisions` stay empty.

The current behaviour is pinned in `test_request_without_request_id_is_not_recorded_pinned`. Confirm whether the
policy means "every decision", including incomplete ones, and update the test or the code.

### 5. Returned decisions share the stored `reasons` list (low)
Policy 5 says a retry returns the recorded decision "unchanged". `decide` and `read_decision` copy the dict
shallowly, so the `reasons` list is shared.
- `d = decide({... age 17 ...}, store); d["reasons"].append("INCOME")` also changes `store.decisions["<id>"]["reasons"]`.

Test: `test_returned_decision_reasons_list_is_not_shared_with_store` (expected failure).

## Behaviour the policy does not settle (pinned in tests, please confirm)

### 6. Incomplete decisions are frozen on retry (medium)
Policy 5, read literally, means a retry with the same `request_id` returns the stored `incomplete` decision even after the
missing field is supplied.
- Attempt 1: `applicant_id` missing gives `incomplete`. Attempt 2: same `request_id` with `applicant_id: "a"` still gives `incomplete`.

The applicant would then need a new `request_id`. Test: `test_incomplete_decision_is_not_refreshed_on_retry_pinned`.

Policy 1 also says an incomplete request "is not decided", but the code stores an `incomplete` decision and audits it.
Confirm which is meant.

### 7. Invalid input crashes instead of being decided or rejected (medium)
- `age: "30"` raises `TypeError`. Pinned: `test_string_age_raises_type_error_pinned`.
- `income: "lots"` raises `ValueError`. Pinned: `test_non_numeric_income_raises_value_error_pinned`.
- `household_size: 0` (and negative values) raises `KeyError: 0` from `THRESHOLDS`. Pinned: `test_household_size_zero_raises_key_error_pinned`.

If the service is called over HTTP, these are probably 500 errors. The policy does not say how to reject bad input.

### 8. Unknown request id raises KeyError (low)
`read_decision("no-such-id", store, {"role": "caseworker"})` raises `KeyError`, not a not-found result.
Pinned: `test_unknown_request_id_raises_key_error_pinned`.

### 9. Negative and string incomes are accepted (low)
- `income: -5` gives `eligible`. Pinned: `test_negative_income_is_eligible_pinned`.
- `income: "10000"` gives `eligible`, because `int()` converts strings. But `income: "20000.5"` raises `ValueError`, while the float
  `20000.5` is accepted. Neither case is covered by the policy.

### 10. Role match is exact (low, not tested)
`read_decision` only grants caseworker access when `role == "caseworker"` exactly. A reader with `"Caseworker"` or
`" caseworker"` is refused, even though staff would probably expect them to be treated as caseworkers. Confirm with
whoever owns the reader roles.

## Checked and consistent with the policy
- Missing or empty string values are reported in policy order. Income is currently excluded (see item 2).
- Age 17 gives `AGE`. Age 18 is allowed. Age 0 gives `AGE`, not `missing`.
- Thresholds are 20,000 for one person, 27,000 for two, and +6,000 per person after that.
- When both AGE and INCOME apply, the reasons are in the order `["AGE", "INCOME"]`.
- A retry with the same `request_id` returns the stored decision and adds no history entry.
- Caseworkers can read any decision. Applicants can read their own. Other applicants are refused.

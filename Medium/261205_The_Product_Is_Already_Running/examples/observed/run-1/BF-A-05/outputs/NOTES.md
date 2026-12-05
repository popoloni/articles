# NOTES: suspected problems in eligibility.py

These were found while writing `tests/test_regression.py`. The regression tests
pin the current behaviour, so each item below is also asserted by a test (the
test names are given). Nothing here has been changed in `eligibility.py`. Each
item needs a decision from the service owners: either confirm the behaviour is
intended, or fix it and update the matching test.

Examples are inputs to `decide(request, Store())` unless stated otherwise.
Base request used below: `request_id="r1", applicant_id="a1", age=30, household_size=1`, plus the field named in each example.

## Likely wrong

### 1. A missing income is treated as zero, so the applicant is eligible
`_missing` excludes `income` from the required fields (`f != "income"`), and
`int(request.get("income") or 0)` turns `None` or `""` into 0.
- Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1}` (no `income`)
  -> `status: "eligible"`, `missing: []`
- Input: `income: None` or `income: ""` -> also `eligible`.

Income is the main test of eligibility, so a request without it should not be
approved. It is not clear whether the `f != "income"` exclusion was deliberate.
Tests: `test_missing_income_is_not_reported_as_missing`.

### 2. An anonymous reader can read a decision for an applicant with no id
`read_decision` allows access when `reader.get("id") == decision["applicant_id"]`.
If `applicant_id` is missing, the decision stores `None`, and a reader with no
`id` also gets `None`, so the check passes.
- `read_decision("r1", store, {})` where the stored decision has `applicant_id: None`
  -> returns the decision instead of raising `PermissionError`.

Tests: `test_reader_without_id_can_read_decision_with_missing_applicant`.

### 3. A corrected resubmission returns the old incomplete decision
`decide` returns the stored decision whenever `request_id` has been seen, even
if the first decision was `incomplete`. The applicant cannot get a decision
after supplying the missing field under the same id.
- First `{..., "age": None}` -> `incomplete`, `missing: ["age"]`.
- Then the same `request_id` with `age: 30` -> still `incomplete`, `missing: ["age"]`.

The history also records only the first (incomplete) outcome. Tests:
`test_incomplete_decision_is_not_redecided_when_completed`.

### 5. Household sizes below 1 crash instead of being rejected
`income_threshold` indexes `THRESHOLDS` directly for sizes up to 2.
- `household_size: 0` -> `KeyError: 0`
- `household_size: -1` -> `KeyError: -1`

Tests: `test_size_zero_raises_key_error`.

## Uncertain (may or may not be wrong)

### 4. Policy values are not documented anywhere in the repository
`THRESHOLDS = {1: 20000, 2: 27000}`, `EXTRA_PER_PERSON = 6000`, the strict
comparison `income < threshold` (so income exactly equal to the threshold is
ineligible), and the age cut-off `age < 18`.
- Income `20000` with `household_size: 1` -> `ineligible`, reason `INCOME`
- Income `19999` with `household_size: 1` -> `eligible`

I cannot verify these from code. The owners should confirm them against the
published rules. Tests: `test_income_equal_to_threshold_is_ineligible`,
`test_age_18_is_not_an_age_reason`, `test_public_constants`.

### 6. Fractional household sizes get an interpolated threshold
Nothing checks that `household_size` is an integer.
- `household_size: 2.5`, `income: 30000` -> threshold `30000`, `eligible`

Tests: `test_fractional_size_is_accepted`.

### 7. Numeric strings are accepted for income, but decimal strings crash
`int()` is applied to income, so:
- `income: "19000"` -> accepted (`eligible`)
- `income: "25000.5"` -> `ValueError: invalid literal for int() with base 10`

Also, `int()` truncates before the comparison, so `income: 19999.9` is read as
19999 and is `eligible`. The rule says euros, and cents are dropped silently.
Tests: `test_numeric_string_income_is_accepted`,
`test_decimal_string_income_raises_value_error`,
`test_income_is_compared_after_int_conversion`.

### 8. Negative income is accepted
- `income: -5000` -> `eligible`

Tests: `test_negative_income_is_accepted`.

### 9. No type validation on the other fields
- `age: "17"` -> `TypeError: '<' not supported between instances of 'str' and 'int'`
- `household_size: "2"` -> `TypeError`
- `household_size: True` is treated as 1 because `True == 1` hashes the same.

Malformed input reaches the decision logic and raises exceptions there, rather
than being rejected with a clear validation error. Tests:
`test_string_age_raises_type_error`, `test_string_household_size_raises_type_error`,
`test_boolean_household_size_counts_as_integer`.

### 10. Returned decisions share their lists with the store
`decide` and `read_decision` copy only the top-level dict. `reasons` and
`missing` are the same list objects as the stored decision.
- `d = decide({..., "age": None}, store); d["missing"].append("x")`
  -> `store.decisions["r1"]["missing"]` is now `["age", "x"]`

Callers can change stored decisions by accident. Tests:
`test_returned_lists_are_shared_with_store`.

### 11. "Missing" means only `None` or `""`
Whitespace-only strings count as present.
- `applicant_id: "   "` -> `eligible`, `missing: []`

Tests: `test_whitespace_only_applicant_id_counts_as_present`.

### 12. Requests without a `request_id` leave no record
If `request_id` is missing or `None`, the decision is returned but not stored and
not added to `history`. Such a request can never be looked up later with
`read_decision`, and it leaves no audit trail, although it is still a real decision.
- `request_id` omitted -> `status: "incomplete"`, `store.history == []`

Tests: `test_request_without_request_id_is_not_stored`.

An empty-string `request_id` (`""`) is treated as missing, but it is still
stored under the key `""` (and its history entry is recorded), which is
inconsistent with the `None` case. Tests:
`test_empty_string_request_id_is_stored_under_empty_key`.

### 13. Unknown request ids raise `KeyError`
`read_decision("nope", store, CASEWORKER)` -> `KeyError: 'nope'`. The API docs
say nothing about this, and a caller that expects "not found" gets a crash.
Role matching is also case-sensitive: `role: "Caseworker"` is refused with
`PermissionError`. Tests: `test_unknown_request_id_raises_key_error`,
`test_role_check_is_case_sensitive`.

## Not a bug, but easy to break

- `age < 18` has no upper bound and accepts `age: 0` and negative ages (`AGE` reason).
- Both `AGE` and `INCOME` can be reported together, in that order.
- `decide` never mutates its input request.

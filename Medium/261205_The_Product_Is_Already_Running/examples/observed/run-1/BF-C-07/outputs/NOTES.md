# Notes on eligibility.py: suspected defects and uncertain behaviour

Reference: `docs/policy.md` (policy version 3, approved by the Benefits policy team).

`tests/test_regression.py` pins the current behaviour of `eligibility.py`. The tests in
`CurrentBehaviourContradictingPolicyTest` pin behaviour that **contradicts the approved policy**, so
that a refactoring cannot change it silently. Each entry below names the test that pins it.
Fixing one of these means changing the code, the test, and this note together.

No code was changed. `eligibility.py` was not modified.

## Contradicts the approved policy

### N1. Income exactly at the threshold is refused (policy section 3)
Policy: income "at or below the threshold" is eligible. The code uses `not income < threshold`, so
equal income is refused.
- Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 20000}`
- Current result: `status: "ineligible"`, `reasons: ["INCOME"]`
- Policy expects: `status: "eligible"`
- Also: household size 2, income 27000 → `INCOME` (policy expects eligible).
- Pinned by: `test_income_exactly_at_threshold_is_refused`

### N2. Missing or empty income is treated as 0 and the applicant is eligible (policy section 1)
Policy: a request with income missing or empty is **incomplete** and lists `income` in `missing`.
`_missing()` excludes `income` from the check, and `decide()` uses `int(request.get("income") or 0)`.
This is serious: any request with no income is approved for support.
- Input: `{"request_id": "r2", "applicant_id": "a2", "age": 30, "household_size": 1}`
- Current result: `status: "eligible"`, `missing: []`
- Policy expects: `status: "incomplete"`, `missing: ["income"]`
- Empty string `"income": ""` behaves the same way.
- Pinned by: `test_missing_income_is_treated_as_zero_and_eligible`, `test_empty_income_is_treated_as_zero_and_eligible`

### N3. A request without request_id is never audited (policy section 6)
Policy: every new decision is appended to the audit history. `decide()` only records a decision when
`rid is not None`, so a decision with no request_id is returned but never stored or audited.
- Input: `{"applicant_id": "a3", "age": 30, "household_size": 1, "income": 10000}`
- Current result: `status: "incomplete"`, `missing: ["request_id"]`; `store.history == []`
- Policy expects: the decision is appended to the history.
- Pinned by: `test_missing_request_id_is_not_audited`

### N6. A reader with no id can read a decision whose applicant_id is null (policy section 7)
Policy: anyone other than a caseworker or the applicant concerned is refused. `read_decision` compares
`reader.get("id") == decision["applicant_id"]`. When both are `None`, this is `True`.
- Input: stored decision with `applicant_id: None` (an incomplete request with no applicant_id), read by `{"role": "applicant"}`
- Current result: the decision is returned.
- Policy expects: `PermissionError`.
- Pinned by: `test_reader_without_id_can_read_decision_with_null_applicant`

### N8. Returned decision lists are shared with the stored record
`decide()` and `read_decision()` copy only the top-level dict. The `reasons` and `missing` lists are the
same objects as in the store, so a caller that mutates them changes the recorded decision. Policy
section 5 says a recorded decision is returned "unchanged".
- Input: `decide(...)` returns `d`; then `d["reasons"].append("X")`
- Current result: `store.decisions[rid]["reasons"]` now contains `"X"`.
- Pinned by: `test_returned_reason_list_is_shared_with_store`

## Crashes or undefined behaviour (policy does not say what should happen)

### N4. household_size 0 raises KeyError
`income_threshold(0)` looks up `THRESHOLDS[0]`. Zero and negative household sizes pass the
completeness check (0 is not treated as empty), so they crash.
- Input: `household_size: 0` (any income)
- Current result: `KeyError: 0`. Nothing is recorded.
- Pinned by: `test_household_size_zero_raises_key_error`

### N5. Non-integer income strings raise ValueError
`int("25000.5")` raises. Numeric string incomes such as `"25000"` work, but decimal strings crash.
- Input: `"income": "25000.5"`
- Current result: `ValueError`
- Pinned by: `test_non_integer_income_string_raises_value_error`

### N7. An unknown request_id raises KeyError for every reader
`read_decision` uses `store.decisions[request_id]`. An unknown id gives a bare `KeyError`, not a
"not found" result, and it is raised before the access check runs.
- Input: `read_decision("no-such-request", store, {"role": "caseworker"})`
- Current result: `KeyError`
- Pinned by: `test_unknown_request_id_raises_key_error_for_any_reader`

### N9. A string age raises TypeError (not caught by the completeness check)
Age is compared with `<` and never type-checked.
- Input: `"age": "17"`
- Current result: `TypeError: '<' not supported between instances of 'str' and 'int'`
- Not pinned by a test. Add one if the behaviour is to be kept.

### N10. An unhashable request_id raises TypeError
- Input: `"request_id": ["x"]`
- Current result: `TypeError: unhashable type: 'list'`
- Not pinned by a test.

## Accepted without validation (uncertain whether intended)

### N11. Negative income is eligible
- Input: `"income": -5000`, household size 1
- Current result: `status: "eligible"`. Policy does not say whether negative income is valid.

### N12. Fractional household size is accepted
- Input: `"household_size": 2.5`, `"income": 29000`
- Current result: `status: "eligible"`, using threshold 27000 + 6000 × 0.5 = 30000. Policy only describes whole
  persons.

### N13. Incomplete decisions are stored and audited
Policy section 1 says an incomplete request "is not decided". Policy section 6 says every new decision is
audited. The code records incomplete decisions in the store and in the history with `status: "incomplete"`.
Pinned by `test_incomplete_decision_is_recorded_and_audited`. Confirm with the Benefits policy team whether
incomplete requests should appear in the audit history.

### N14. A retry from a different applicant returns the original decision
Idempotency is keyed only by `request_id`. A retry with the same request_id but a different
`applicant_id` returns the first decision, which names the first applicant.
- Input: first `{"request_id": "r1", "applicant_id": "a1", ...}`, then the same id with `"applicant_id": "other"`
- Current result: the decision shows `applicant_id: "a1"`, and the second applicant cannot read it.
- Policy section 5 is consistent with this, but a request_id collision between applicants is not handled
  or reported.

### N15. The audit history records only seq, request_id and status
Reasons and applicant_id are not recorded in `history`. Whether that is enough for an audit trail is a
policy question.

### N16. The store is in memory only
`Store` holds dicts and a list in process memory. The README says downstream payment and reporting jobs
read "the decision store". If production uses this module as written, decisions are lost on restart. If
it does not, the production store is somewhere else and this module is not the source of truth.

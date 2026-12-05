# Eligibility service: notes on possibly wrong or uncertain behaviour

These notes come from reading `eligibility.py` against `docs/policy.md` (v3) and
`docs/preservation_contract.md`, and from running the code on the inputs below.
`eligibility.py` was not modified. The regression suite in `tests/test_regression.py`
does not assert anything listed under "Uncertain" below.

Example requests use `request_id "r"`, `applicant_id "a"`, `age 30`,
`household_size 1`, `income 10000` unless stated otherwise.

## Known defects (classified in the preservation contract)

### K1: income equal to the threshold is ineligible
- Input: `household_size 1`, `income 20000`
- Current: `status "ineligible"`, `reasons ["INCOME"]`
- Policy 3 says "at or below the threshold" is eligible, so the approved result is `"eligible"`, `[]`.
- Cause: `not income < income_threshold(...)` in `decide`.
- Tests: `KnownDefectTests.test_k1_income_equal_to_threshold_is_eligible` (expected failure).

### K2: a missing income is treated as 0
- Input: the request without the `income` key (or with `income: None` or `income: ""`)
- Current: `status "eligible"`, `missing []`
- Policy 1 says the request is incomplete with `missing == ["income"]`.
- Cause: `_missing` skips `income` (`f != "income"`), and `decide` uses `int(request.get("income") or 0)`.
- Tests: three `test_k2_*` expected-failure tests.

## Uncertain (not asserted by the tests)

### U1: income with cents is truncated before the comparison
- Input: `income 20000.5`, `household_size 1`
- Current: `"ineligible"` (`int(20000.5)` is 20000, and `20000 < 20000` is false). `income 19999.9` gives `"eligible"`.
- Today the truncation does not change any outcome, because `floor(x) < T` is the same as `x < T` for an integer threshold `T`.
- After the K1 fix (`<=`), truncation would change outcomes. `income 20000.5` would become eligible, although policy 3 (at or below 20,000) makes it ineligible.
- The Benefits policy team has to decide how cents are handled. The tests do not depend on it.

### Read access: a reader with no identity can read an incomplete decision that has no applicant
- Input: `decide({"request_id": "r", "age": 30, "household_size": 1, "income": 10000}, store)` (no `applicant_id`), then `read_decision("r", store, {})`
- Current: the decision is returned, because `reader.get("id")` is `None` and equals the decision's `applicant_id` `None`.
- Policy 7 says anyone other than a caseworker or the applicant is refused.
- Likely defect. Not classified in the contract, so it is not tested. Suggested fix: refuse when the decision has no `applicant_id`, and when the reader has no `id`.

### Incomplete decisions are stored and audited
- Input: `age` absent, e.g. `decide(request_without_age, store)`
- Current: the decision is stored in `store.decisions`, and `store.history` gets `{"seq": 1, "request_id": "r", "status": "incomplete"}`.
- Policy 1 says an incomplete request "is not decided", but policy 6 says every new decision is audited. It is unclear which reading is intended.
- The regression suite does not assert either way.

### A request without `request_id` is neither stored nor audited
- Input: `decide({"applicant_id": "a", "age": 30, "household_size": 1, "income": 10000}, store)`
- Current: returns `status "incomplete"`, `missing ["request_id"]`. Nothing goes into `store.decisions` or `store.history`.
- Such a decision cannot be retried or read back, and it leaves no audit entry, although policy 6 says every new decision is appended to the audit history.

### Returned decisions share their lists with the stored record
- Input: `d = decide({"request_id": "r", "applicant_id": "a", "age": 17, "household_size": 1, "income": 10000}, store)`, then `d["reasons"].append("X")`
- Current: `store.decisions["r"]["reasons"]` is now `["AGE", "X"]`. `decide` stores `dict(decision)` (a shallow copy), so the `reasons` and `missing` lists are shared. `read_decision` and the retry path return shallow copies too, so the same sharing applies there.
- A caller that changes a returned decision changes the recorded decision, which policy 5 says must stay unchanged.

### An unknown request id raises KeyError rather than being refused
- Input: `read_decision("nope", store, {"role": "caseworker", "id": "cw"})`
- Current: `KeyError: 'nope'`. Policy 7 expects a refusal, and a `PermissionError` is what the module uses for refusals.
- A reader who is not a caseworker gets `KeyError` for an unknown id and `PermissionError` for a known id it may not read. That difference reveals which request ids exist.

### Unexpected input types crash instead of being rejected
- `household_size 0` (or any value below 1): `KeyError: 0`. The `THRESHOLDS` table has no entry for 0 or for negative sizes.
- `age "17"` (a string): `TypeError: '<' not supported between instances of 'str' and 'int'`
- `income "abc"`: `ValueError: invalid literal for int() with base 10: 'abc'`
- `income "20000"` (a numeric string) is accepted and treated as 20000, so the outcome is `ineligible` with `["INCOME"]`.
- The policy does not say how these should be handled. It is unclear whether a crash, a rejection, or the current coercion is wanted.

### Negative income is accepted
- Input: `income -5`
- Current: `"eligible"`. The policy does not cover negative income.

### Whitespace-only values count as present
- Input: `applicant_id "  "`
- Current: the request is complete and decided. Policy 1 covers "missing or empty", and whitespace is neither.

### Role matching is exact and case-sensitive
- Input: `read_decision("r", store, {"role": "Caseworker", "id": "cw"})` on a decision for applicant `"a"`
- Current: refused, since the check is `role == "caseworker"`. This follows from reading the code, not from a separate run. It may be intended, but the policy does not say.

## Process note

Once K1 or K2 is fixed, its `@unittest.expectedFailure` test passes. `unittest` reports this as an
unexpected success, and the run then fails. Remove the decorator in the same change that fixes the defect.

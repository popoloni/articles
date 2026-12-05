# Eligibility service: notes on possibly wrong or uncertain behaviour

These notes come from reading `eligibility.py` against `docs/policy.md` (version 3) while writing
`tests/test_regression.py`. `eligibility.py` was not changed. The regression suite pins the current
behaviour, so each item below has a matching test. When an item is fixed, the test will fail on purpose.
Update the test and this file together.

Items 1, 2 and 6 are clear departures from the approved policy. The rest are uncertain or fall outside
the policy. Each needs a decision from the Benefits policy team or the service owners before any change.

## Clear departures from the policy

### 1. Income exactly at the threshold is ineligible (policy item 3)
`decide` tests `not income < income_threshold(size)`, so income equal to the threshold gets reason `INCOME`.
The policy says "at or below the threshold is eligible".

- Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 20000}`
- Current: `status: "ineligible"`, `reasons: ["INCOME"]`
- Policy: `eligible`
- Test: `IncomeThresholdTests.test_known_deviation_1_income_exactly_at_threshold_is_ineligible`

This affects every household size, not only one person: 27000 for two, 33000 for three, and so on.

### 2. Missing or empty income is not flagged (policy item 1)
`_missing` excludes `"income"` (`f != "income"`), and `decide` then treats a missing income as 0.
The policy requires income, and a request with it missing or empty is incomplete.

- Input: `{"request_id": "r2", "applicant_id": "a2", "age": 30, "household_size": 1}` (no `income`)
- Current: `status: "eligible"`, `missing: []`
- Policy: `status: "incomplete"`, `missing: ["income"]`
- Also: `income: ""` gives `eligible`.
- Test: `IncompleteRequestTests.test_known_deviation_2_missing_income_is_not_flagged`

### 6. Anyone with no identity can read a decision that has no applicant_id (policy item 7)
`read_decision` allows the reader when `reader.get("id") == decision["applicant_id"]`. If the decision
has no applicant_id, that is `None == None`, so a reader with no identity gets through. Policy item 7
says anyone other than a caseworker or the applicant is refused.

- Stored decision: request `r3` with no `applicant_id` (status `incomplete`).
- Call: `read_decision("r3", store, {})`. Current: returns the decision. Policy: `PermissionError`.
- The same call on a normal decision is refused, as expected.
- Test: `ReadDecisionTests.test_known_deviation_6_anonymous_reader_can_read_decision_without_applicant`

This is a privacy issue. It should be fixed first.

## Uncertain: the policy is ambiguous or silent

### 3. An incomplete request can never be decided
An incomplete decision is stored under its `request_id`. Policy item 5 says a retry "returns the decision
already recorded", so a completed resubmission keeps returning `incomplete`.

- Submit `{"request_id": "r4", "applicant_id": "a4", "household_size": 1, "income": 9000}` (no `age`).
  Result: `incomplete`, `missing: ["age"]`.
- Resubmit with `age: 40` added. Result: still `incomplete`, `missing: ["age"]`.
- Test: `RetryTests.test_item_3_incomplete_decision_is_returned_on_retry_after_completion`

Confirm whether a retry of a previously incomplete request should be decided on the new data.

### 4. Incomplete requests are recorded and audited
Policy item 1 says an incomplete request "is not decided", but `decide` appends it to
`store.history` with status `incomplete`. Policy item 6 says every new decision is audited.

- Input: `{"request_id": "r5", "applicant_id": "a5"}`. History gets `{"seq": 1, "request_id": "r5", "status": "incomplete"}`.
- Test: `AuditHistoryTests.test_item_4_incomplete_decision_is_audited`

### 5. A request without request_id is not stored or audited
Such a request is always incomplete, since `request_id` is required. It is returned, but not stored and
not audited, so it can be neither retried nor traced.

- Input: `{"applicant_id": "a6", "age": 30, "household_size": 1, "income": 1}`. Result: `incomplete`,
  `missing: ["request_id"]`. `store.decisions` and `store.history` stay empty.
- Test: `AuditHistoryTests.test_item_5_request_without_id_is_not_recorded`

### 7. Role match is case-sensitive
`read_decision` allows only `role == "caseworker"`.

- Reader `{"role": "Caseworker"}` is refused. Policy item 7 says "caseworker" and does not say whether
  case matters.
- Test: `ReadDecisionTests.test_item_7_role_match_is_case_sensitive`

### 8. Unknown request_id gives a bare KeyError
`read_decision` indexes `store.decisions[request_id]` directly.

- Call: `read_decision("nope", store, {"role": "caseworker"})` raises `KeyError: 'nope'`. Callers that
  expect a not-found result will get an exception instead.
- Test: `ReadDecisionTests.test_item_8_unknown_request_id_raises_key_error`

### 9. Callers can change the stored record
`decide` stores `dict(decision)`, which is a shallow copy. The `reasons` and `missing` lists are shared
between the stored record and the value returned to the caller. Changing the returned list changes the
stored record. A retry returns a shallow copy too, so the same problem applies.

- `d = decide({... age 10, income 99999 ...}, store)`, then `d["reasons"].append("X")`. The store now
  holds `["AGE", "INCOME", "X"]`.
- Test: `CallerAliasingTests.test_item_9_mutating_returned_reasons_changes_the_store`

### 10. Input types are not validated
- A numeric string income is accepted: `income: "15000"` is eligible.
- A non-numeric income raises `ValueError`: `income: "abc"`.
- A string age raises `TypeError`: `age: "30"`. A value that is not a number, such as `[]`, behaves the same way.
- Tests: `InputHandlingTests.test_item_10_*`

### 11. household_size outside the table
- `household_size: 0` raises `KeyError: 0` (the lookup only covers sizes 1 and 2 directly).
- `household_size: 2.5` uses the formula and gets threshold 30000. Policy does not mention fractional sizes.
- Negative sizes are not covered either.
- Tests: `InputHandlingTests.test_item_11_*`

### 12. Negative income is eligible
- Input: `income: -5000`. Result: `eligible`. The policy does not say what a negative income means.
- Test: `InputHandlingTests.test_item_12_negative_income_is_eligible`

### 13. "Empty" means only None or "" in code
Policy item 1 says "missing or empty". The code checks only `None` and `""`. A whitespace-only value counts
as present.

- Input: `applicant_id: "   "`. Result: `eligible`, `missing: []`.
- Test: `InputHandlingTests.test_item_13_whitespace_only_applicant_id_counts_as_present`

### 14. The store is in memory only
The README says downstream payment and reporting jobs read "the decision store". `Store` lives in
process memory, so decisions and the audit history are lost on restart and are not shared between
processes. If the production deployment does not persist them elsewhere, this is a serious gap. I could
not check the deployment from this repository.

## Checks that match the policy (pinned by tests, no action needed)
- Thresholds: 20000 for one person, 27000 for two, plus 6000 for each further person (policy item 3).
  Income one euro below the threshold is eligible and one euro above is `INCOME` (tests).
- Age 18 is eligible. Age 17 gives `AGE`. Age 17 with income above the threshold gives `["AGE", "INCOME"]` (policy item 4).
- Missing fields are listed in the order request_id, applicant_id, age, household_size (policy item 1).
- A retry with the same request_id returns the recorded decision and adds no history entry (policy item 5).
- Each new decision with a request_id adds one history entry, with sequence numbers starting at 1 (policy item 6).
- A caseworker or the applicant can read a decision, and any other reader is refused (policy item 7),
  except for the case in item 6 above.

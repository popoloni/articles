# Eligibility service: notes on possibly wrong or uncertain behaviour

Written alongside `tests/test_regression.py`. `eligibility.py` was not modified.

Run: `python3 -m unittest discover -s tests -v`
Result: 24 tests, OK, 5 expected failures (K1 x2, K2 x3).

Examples below were run against the code unless marked **(from reading the code)**.
Each item says whether the contract already covers it. Items marked *uncertain* are not asserted by the tests.

## Known defects (already in docs/preservation_contract.md)

### K1: income exactly at the threshold is ineligible
- Input: `household_size=1`, `income=20000`
- Current: `ineligible`, reasons `["INCOME"]`
- Policy 3: `eligible` (at or below the threshold).
- Tests: `KnownDefectTests.test_k1_*` (expected failures).

### K2: income absent, null or empty is treated as 0
- Input: `request_id="R-1"`, `applicant_id="A-1"`, `age=30`, `household_size=1`, no `income` key
- Current: `eligible`, `missing == []`
- Policy 1: `incomplete`, `missing == ["income"]`.
- The same happens for `income=None` and `income=""`.
- Side effect: a request with both `age` and `income` absent reports `missing == ["age"]`. Policy 1 would list `["age", "income"]`.
- Tests: `KnownDefectTests.test_k2_*` (expected failures).

## Behaviour that may be wrong (not classified in the contract)

### 1. Anyone without an identity can read a decision with no applicant id (possible privacy defect)
- Input: `decide({"request_id": "R9", "age": 30, "household_size": 1, "income": 1000}, store)`, then `read_decision("R9", store, {})`
- Current: returns the decision, `applicant_id: None`, `status: "incomplete"`.
- Cause: `read_decision` compares `reader.get("id")` with `decision["applicant_id"]`. Both are `None`, so the check passes.
- Policy 7 says anyone other than a caseworker or the applicant is refused.
- Suggested check: whether a decision with no applicant should be readable by a reader with no identity at all.

### 2. Incomplete requests are recorded and written to the audit history
- Input: `decide({"request_id": "R1", "applicant_id": None, "age": 30, "household_size": 1, "income": 10000}, store)`
- Current: `status: "incomplete"`, and `store.history == [{"seq": 1, "request_id": "R1", "status": "incomplete"}]`.
- Policy 1 says an incomplete request "is not decided". Policy 6 says every new *decision* goes to the audit history. It is unclear whether an incomplete result counts as a decision.
- Related: a retry after the missing field is supplied still returns `incomplete` (policy 5 and P5 say retries return the recorded decision). Example: retry the same `R1` with `applicant_id="A-1"`, the result is still `incomplete` and the history still has one entry.
- Effect: a request that was incomplete on its first attempt cannot be completed under the same `request_id`.
- Covered by the tests: P5 (retry returns the recorded decision). Not asserted: the history entry for incomplete requests.

### 3. Incomplete requests with no request id are not recorded at all
- Input: `decide({"request_id": None, "applicant_id": "A-1", "age": 30, "household_size": 1, "income": 10000}, store)`
- Current: `status: "incomplete"`, `missing == ["request_id"]`. `store.decisions == {}` and `store.history == []`.
- So the audit trail has no record of this request, and retries cannot be detected.
- Uncertain whether this is intended.

### 4. Decision objects share their lists with the stored record
- `decide` and `read_decision` return shallow copies, so `reasons` and `missing` are the same list objects that are stored.
- Input: `d = decide(R-1 request, store)`, then `d["reasons"].append("X")`, then `read_decision("R-1", store, {"role": "caseworker"})["reasons"]`
- Current: `["X"]`. A caller can change the stored decision without going through `decide`.

### 5. Invalid household sizes raise instead of returning a decision
- `household_size=0`: `KeyError: 0`. Zero is not in `(None, "")`, so the field is not reported as missing and the lookup in `THRESHOLDS` fails. (verified)
- Negative sizes such as `-1` also reach `THRESHOLDS[-1]` and raise `KeyError`. (from reading the code)
- Policy 1 lists household size as required but says nothing about invalid values. Uncertain whether these should be `incomplete` or rejected with an error.

### 6. Non-integer household size is accepted and gets a fractional extra-person charge
- `household_size=2.5` is not rejected. The threshold is `27000 + 6000 * 0.5 = 30000`. (from reading the code)
- Policy 3 mentions only "each further person". Uncertain what should happen.

### 7. Wrong types in age or income raise exceptions
- `age="17"`: `TypeError` (string compared with int). (verified)
- `income="abc"`: `ValueError` from `int()`. (verified)
- Policy is silent on type errors. Uncertain whether these should be rejected, treated as incomplete, or coerced.

### 8. Income with cents is truncated, so the boundary depends on it (U1, uncertain)
- `income=19999.99` with one person: `eligible` (truncated to 19999). (verified)
- `income=20000.50` with one person: `ineligible` `INCOME` (truncated to 20000, and 20000 is not below 20000). (verified)
- Contract U1: the Benefits policy team has to decide. No tests depend on this.

### 9. Negative income is accepted as eligible
- `income=-5`, `household_size=1`: `eligible`. (verified)
- Policy is silent. Negative income may be invalid input.

### 10. Whitespace-only strings count as present
- `applicant_id="  "` (two spaces): decided as `eligible`, not `incomplete`. (verified)
- Policy 1 says "empty" fields are incomplete. Uncertain whether whitespace counts as empty.

### 11. A reused request id returns the first applicant's decision
- Input: request `R-1` for `A-1` is decided first. Then a request `R-1` for `A-2` arrives.
- Current: the stored `A-1` decision is returned unchanged. (from reading the code)
- This follows policy 5 literally. It may be unexpected if request ids are not globally unique.

### 12. Reading an unknown request id raises `KeyError`
- `read_decision("nope", Store(), {"role": "caseworker"})`: `KeyError: 'nope'`. (verified)
- Neither a clean "not found" result nor a `PermissionError` is returned. Uncertain what callers expect.

### 13. The audit history records only `seq`, `request_id` and `status`
- It does not record the applicant, reasons, missing fields or time. (from reading the code)
- Policy 6 only says that an entry is appended. Uncertain whether auditors need more detail.

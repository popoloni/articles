# Notes on eligibility.py: suspected or uncertain behaviour

These are observations from reading `eligibility.py` against `docs/policy.md` and
`docs/preservation_contract.md`. `eligibility.py` was not modified. Examples are inputs
to `decide(request, Store())` unless stated. The base request used below is
`{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 15000}`
with the named fields changed.

## Known defects (classified in the preservation contract; tested as expected failures)

### K1: income exactly at the threshold is ineligible
- Input: `income=20000, household_size=1`
- Current: `status="ineligible", reasons=["INCOME"]`
- Policy 3 says income at or below the threshold is eligible. Same defect for two persons at `27000`.
- Test: `KnownDefectTests.test_k1_income_exactly_at_threshold_is_eligible`

### K2: missing or empty income is treated as 0
- Input: `income` omitted, or `income=""`
- Current: `status="eligible", missing=[]`
- Policy 1 says the request is incomplete with `missing == ["income"]`. The cause is that `_missing()`
  excludes `income` from the required-field check.
- Tests: `KnownDefectTests.test_k2_missing_income_is_incomplete`, `test_k2_empty_income_is_incomplete`

## Uncertain behaviour

### U1: income cents (listed in the contract; not asserted by any test)
- Input: `income=20000.99, household_size=1`
- Current: income is truncated with `int()`, so this is decided `ineligible` with `INCOME`, the same as `20000`.
- Input: `income="15000.50"` (a string) raises `ValueError`. The string and the float paths differ.
- The Benefits policy team needs to decide how cents are handled.

### Invalid or out-of-range values that policy 1 does not cover
- `household_size=0` (or any negative value) raises `KeyError` from `THRESHOLDS[0]`. It is not reported as
  incomplete, and it is not recorded. Example: `household_size=0`.
- `household_size="2"` raises `TypeError` from the comparison. Example: `household_size="2"`.
- Non-integer household sizes are accepted by the extrapolation. `household_size=2.5` gives a threshold of 30000.
  Nothing in the policy says this is valid.
- `age="17"` (a string) raises `TypeError`. Example: `age="17"`.
- `income="abc"` raises `ValueError`.
- Negative income is accepted and eligible. Example: `income=-5000`.
- Whitespace-only values are not treated as empty. Example: `request_id="   "` counts as present. Policy 1 says
  "missing or empty" and does not say whether whitespace counts.

### Incomplete requests: what is recorded, and whether they can be completed
- Incomplete decisions are stored and appended to the audit history with `status="incomplete"`. Policy 1 says an
  incomplete request "is not decided", and policy 6 says every *new decision* is audited. Whether an incomplete
  decision counts as a decision is open.
- Policy 5 (retry returns the recorded decision) makes an incomplete decision permanent. Example: decide
  `{"request_id": "r2", ..., "age": missing}`, then retry the same `request_id` with `age=30`. The retry still returns
  `incomplete` with `missing=["age"]`. Nothing in the policy says whether a caller can complete a request later.
  `RetryTests.test_retry_of_incomplete_request_returns_recorded_incomplete_decision` pins this current behaviour and
  would need to change if the owners decide otherwise.
- A request with no `request_id` is decided as `incomplete` but is neither stored nor audited. Example: omit
  `request_id` and call `decide`. The decision is returned, but `store.history` stays empty and the request cannot
  be retried.

### Retries are keyed on request_id alone
- Input: decide `request_id="r1", applicant_id="a1"`, then decide `request_id="r1", applicant_id="a2"`.
- Current: the second call returns the decision for `a1`. The applicant in the request is ignored.
- Policy 5 talks about "same request_id", so this may be intended. Two different applicants sharing an id is
  still worth a decision.

### Returned decisions share mutable lists with the store
- Input: `d = decide(base, store); d["reasons"].append("X")`
- Current: `store.decisions["r1"]["reasons"]` is now `["X"]`. `decide` and `read_decision` both copy only the top
  level of the dict, so the `reasons` and `missing` lists are shared with the stored record.
- This breaks the promise in policy 5 that a retry returns the recorded decision "unchanged" if a caller mutates
  what it was given.

### Read access (policy 7)
- A reader with no `id` can read a decision whose `applicant_id` is missing. Example: decide
  `applicant_id` omitted (the decision is incomplete with `missing=["applicant_id"]`), then
  `read_decision("r1", store, {})`. The `reader.get("id") == decision["applicant_id"]` check compares `None == None`.
  Policy 7 says anyone else is refused, so this looks like a defect.
- `read_decision` for an unknown `request_id` raises `KeyError`, not a clean not-found error and not
  `PermissionError`. Example: `read_decision("no-such-id", store, {"role": "caseworker"})`.
- The role check is case-sensitive. `{"role": "Caseworker"}` is refused. The policy does not say whether this is
  intended.

### Scope of the tests
- `Store` is in memory. The production decision store and the audit history that downstream jobs read are outside
  this module, so these tests say nothing about persistence or the downstream jobs.
- The suite covers the preserved behaviour P1 to P7 and the known defects K1 and K2 only. The uncertain and
  unspecified cases above are not asserted, except the incomplete-retry case noted above.

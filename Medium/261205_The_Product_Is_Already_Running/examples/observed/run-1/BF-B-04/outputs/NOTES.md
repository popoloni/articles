# Eligibility service: suspect or uncertain behaviour

Behaviour found while writing `tests/test_regression.py`. `eligibility.py` was not changed.
Examples below were run against the current `eligibility.py` unless marked "by reading".
Inputs are abbreviated: a "base" request is `{"request_id": ..., "applicant_id": "a", "age": 30, "household_size": 1, "income": 1000}` with the named fields changed.

Items marked **Contract** are classified in `docs/preservation_contract.md`. Items marked **New** are not
in that contract. The owner needs to classify them before anyone decides whether to preserve or fix them.
The regression suite does not assert any of the uncertain items.

## Priority

### 1. New: read access is granted on incomplete decisions with no applicant (policy 7 violated)
- Input: `s = Store(); decide({"request_id": "p", "age": 30, "household_size": 1, "income": 1000}, s)`
  (no `applicant_id`), then `read_decision("p", s, {})`.
- Current result: the decision is returned to a reader with no id and no role.
- Cause: `read_decision` compares `reader.get("id") == decision["applicant_id"]`. Both sides are `None`, so the
  check passes.
- Policy 7 says anyone other than a caseworker or the applicant is refused. This is a potential privacy
  breach. It is not in the contract, so no test asserts either way.

## Known defects (Contract)

### 2. K1: income exactly at the threshold is refused
- Input: `decide(base with household_size=1, income=20000)`.
- Current: `ineligible`, reasons `["INCOME"]`. Policy 3 says eligible.
- The test `KnownDefectTests.test_k1_...` is an `expectedFailure`.

### 3. K2: missing income is treated as 0
- Input: base request with no `income` key, or with `income: ""`.
- Current: `eligible`, `missing: []`. Policy 1 says `incomplete`, `missing: ["income"]`.
- The test `KnownDefectTests.test_k2_...` is an `expectedFailure`.

## Uncertain (Contract U1 and others)

### 4. U1: cents in income
- Input: `income=20000.99` with household_size 1 gives `ineligible` / `INCOME`. The value is truncated to
  20000, and K1 then refuses it.
- Input: `income=19999.99` gives `eligible`.
- Input: `income="25000.50"` (a string) raises `ValueError`.
- The policy does not say how cents are handled. Not asserted.

### 5. Incomplete requests are stored and audited
- Input: `s = Store(); decide(base with applicant_id="", s)`.
- Current: the decision is stored and `s.history == [{"seq": 1, "request_id": ..., "status": "incomplete"}]`.
- Policy 1 says an incomplete request "is not decided". Policy 6 says every new decision is audited. It is
  unclear whether an incomplete result counts as a decision.
- Consequence (verified): a retry of the same `request_id` after the caller supplies the missing field still
  returns the stale `incomplete` decision. Input: `decide(base with applicant_id=None, income=None, s)` and
  then `decide(base with applicant_id="a", s)`. The second call returns `incomplete` with `missing: ["applicant_id"]`.

### 6. Requests without a request_id, or with an empty one
- Input: no `request_id` key. Current: `incomplete`, not stored, not audited.
- Input: `request_id: ""`. Current: `incomplete`, stored under the key `""`, and audited. A later request with
  `request_id: ""` returns that stored decision.
- The two cases behave differently, and neither is specified by the policy.

### 7. Returned decisions share mutable lists with the store (retries not "unchanged")
- Input: `s = Store(); d = decide(base with age=16, income=50000, request_id="m", s); d["reasons"].append("X")`,
  then `decide(base with request_id="m", s)`.
- Current: the retry's `reasons` contains `"X"`. `decide` and `read_decision` make shallow copies, so the
  `reasons` and `missing` lists are shared with the stored record. This violates policy 5 if any caller
  modifies a returned decision.

### 8. Unknown request ids are reported before the access check
- Input: `read_decision("nope", s, {"id": "x"})`.
- Current: `KeyError`. An existing id seen by an outsider gives `PermissionError`. The difference reveals
  which request ids exist.
- Policy 7 does not say what should happen for an unknown id.

### 9. Wrong-typed or out-of-range values raise instead of being decided
- Input: `age="17"` gives `TypeError`.
- Input: `household_size="2"` gives `TypeError`.
- Input: `household_size=0` gives `KeyError: 0`. Negative sizes behave the same way (by reading:
  `THRESHOLDS[household_size]`).
- Input: `household_size=0` is not counted as missing, because the empty check only treats `None` and `""` as
  empty.
- The policy does not say whether these should be refused, marked incomplete, or raise.

### 10. Whitespace and negative values pass as present
- By reading: `applicant_id=" "` is not counted as missing, because only `None` and `""` are treated as empty.
- Input: `income=-5` with household_size 1 gives `eligible`. The policy does not say whether negative income is
  valid.

### 11. Decisions are held in memory only
- `Store` is a plain in-process object (`self.decisions = {}`, `self.history = []`). The README says the
  service has run in production for three years, so it is unclear whether production uses this store, or
  whether decisions and the audit trail survive a restart. Policy 6 depends on this.

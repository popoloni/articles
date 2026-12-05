# Eligibility service: suspected defects and open questions

Reviewed `eligibility.py` against `docs/policy.md` (version 3). `eligibility.py` was not modified.
Each item gives an input and the observed output, reproduced by calling `decide()` or `read_decision()`
directly. Items 1 to 5 contradict the approved policy. Items 7 onward are uncertain and need a decision
from the Benefits policy team or the service owners.

Items 1 to 5 are pinned in `tests/test_regression.py` (`KnownDeviationTests`). The pinned tests assert the
current output, and the policy tests are marked `expectedFailure`.

## Contradicts the policy

### 1. Missing or empty income is decided as eligible (high)

`_missing()` skips `income` (`f != "income"`), so the incomplete check never catches it. `income` is then
read as `int(None or 0)`, which is 0.

- Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1}`
- Output: `status="eligible"`, `missing=[]`
- Policy 1 requires `status="incomplete"` and `missing=["income"]`.
- `income: None` and `income: ""` behave the same way.

Eligible decisions for applicants with no income declared would flow to the payment job.

### 2. Income exactly at the threshold is ineligible (high)

The check is `if not income < income_threshold(...)`, which is true when income is greater than or equal to
the threshold. Policy 3 says "at or below" is eligible.

- Input: `household_size=1, income=20000` gives `status="ineligible"`, `reasons=["INCOME"]`. Policy: eligible.
- Input: `household_size=2, income=27000` gives the same result. Policy: eligible.
- `income=19999` and `income=20000.5` give the results the policy expects.

### 3. Decisions without a request_id are not audited (medium)

`decide()` only appends to `store.history` when `rid is not None`. Policy 6 says every new decision is
appended.

- Input: `{"applicant_id": "a1", "age": 30, "household_size": 1, "income": 5000}` gives
  `status="incomplete"` and `store.history == []`.

### 4. The returned decision shares lists with the stored record (medium)

`decide()` stores `dict(decision)`, a shallow copy, so `reasons` and `missing` are the same list objects in
the store and in the caller's result. Policy 5 says a retried request returns the recorded decision
unchanged, and this breaks that.

- Input: `d = decide({... age 10, income 1 ...}, s)`, then `d["reasons"].append("X")`.
- Output: the stored record now has `reasons == ["AGE", "X"]`, and a retry returns it.

### 5. A reader with no id can read decisions with no applicant (medium)

`read_decision()` allows the read when `reader.get("id") == decision["applicant_id"]`. If both are `None`,
the check passes. A decision has `applicant_id=None` when the request omitted it, which makes it incomplete.

- Input: `decide({"request_id": "r9", "age": 30, "household_size": 1, "income": 5000}, s)`, then
  `read_decision("r9", s, {})`.
- Output: the decision is returned. Policy 7 says anyone other than a caseworker or the applicant concerned is
  refused.

### 6. Missing income is also a bug in the threshold path (see 1 and 2)

Items 1 and 2 are the two places where income is handled incorrectly. This item is a reminder that both
need fixing together, since the threshold tests only cover complete requests.

## Uncertain: policy is silent or ambiguous

### 7. Incomplete decisions are stored and then locked in by retry

Policy 1 says an incomplete request "is not decided", but `decide()` stores the incomplete decision and
appends it to history as `status="incomplete"`. Policy 5 then returns that stored decision on any retry with the
same `request_id`.

- Input: first call `{"request_id": "q", "age": 30, "household_size": 1, "income": 5000}` (no applicant_id),
  then the same id again with `applicant_id: "a"` added.
- Output for both calls: `status="incomplete"`, `missing=["applicant_id"]`. The corrected retry is ignored.

Should an incomplete request be stored at all? If not, a caseworker cannot fix the request and resubmit it
under the same id.

### 8. Household sizes that are not 1, 2 or a positive whole number

- `household_size=0` and `household_size=-1` raise `KeyError` from `THRESHOLDS[...]`.
- `household_size=2.5` gives a threshold of `30000.0`, which is what the formula produces but is probably not
  meant for a fractional household.
- The policy does not define what a valid household size is. Should these be rejected as incomplete or
  invalid?

### 9. "Empty" means only None or "" here

`_missing()` treats only `None` and `""` as empty.

- Input: `applicant_id="   "` (whitespace only) is decided normally, with no missing fields.
- `0` for age, household size or income is not missing.
- Policy 1 says "empty". Does that include whitespace, and is `0` a real value?

### 10. Invalid or unusual types raise exceptions or are accepted silently

- `age="30"` raises `TypeError` when compared with 18.
- `income="25000.50"` raises `ValueError` from `int()`, while `income="25000"` is accepted.
- `income=-5000` is accepted and gives `eligible`.
- `int(income)` truncates fractions, so `income=19999.9` is treated as 19999. The result is right here, but the
  truncation is not documented.
- No validation exists for an age that is negative or implausibly large.

Should there be a validation step that returns `incomplete` or raises an error for bad types?

### 11. Unknown request ids reveal themselves to unauthorised readers

- `read_decision("nope", s, {"id": "x"})` raises `KeyError`.
- `read_decision("k", s, {"id": "x"})`, where `k` exists and belongs to someone else, raises `PermissionError`.

An outsider can tell which request ids exist from the exception type. Policy 7 does not say whether this is
acceptable.

### 12. Reader identity is trusted without checking

`read_decision()` trusts the reader dict as given. `{"role": "caseworker"}` is enough to read any decision.
The module does not authenticate readers. This may be intended if the caller handles authentication, but
the contract is not written down.

### 13. The store is in memory only

`Store` holds decisions and history in plain Python dicts and lists, and nothing persists them. README.md says
downstream payment and reporting jobs read the decision store, so either a different backend is used in
production or the decisions are lost on restart. This needs checking outside this repository.

### 14. Concurrent retries are not safe

`decide()` checks `rid in store.decisions` and then writes, which is not atomic. Two concurrent requests with
the same `request_id` can both find nothing, both decide, and both append to history. Whether the service
calls `decide()` from multiple threads or processes is not visible in this repository.

## Not checked

- Whether production uses this module as-is, or a copy or wrapper. Only `eligibility.py`, `README.md` and
  `docs/policy.md` were available.
- The docstring says `read_decision(request_id, store, reader)` returns the decision to an allowed reader.
  It does not mention what happens for an unknown id, which is item 11.

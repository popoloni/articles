# NOTES: eligibility.py behaviour that may be wrong or uncertain

Found while writing `tests/test_regression.py`. `eligibility.py` was not modified. Each example was run
against the current code. Items are ordered by how much they matter.

Examples use `Store()` from `eligibility`, and `req` below means
`{"request_id": "r", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 10000}` unless noted.

## 1. Possible access-control bug (not covered by the contract)

**A reader with no id can read a decision whose applicant_id is missing.** `read_decision` (line 57) compares
`reader.get("id")` with `decision["applicant_id"]`. When both are `None`, the check passes.

```python
s = Store()
decide({"request_id": "r", "age": 30, "household_size": 1, "income": 10000}, s)  # no applicant_id
read_decision("r", s, {})  # returns the decision; policy 7 says anyone other than a caseworker or the applicant is refused
```

Policy 7 implies this should raise `PermissionError`. The contract does not classify it, so no test asserts either
way. The owner should decide whether to add it as a known defect.

## 2. Possible conflict between policy 5 and policy 7

**`decide()` returns a recorded decision to any caller who submits the same request_id, with no reader check.**
Policy 5 requires the retry to return the recorded decision. Policy 7 says a decision may only be read by a
caseworker or the applicant it concerns. A different applicant can therefore read another applicant's decision by
submitting its request_id.

```python
s = Store()
decide({"request_id": "r", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 10000}, s)
decide({"request_id": "r", "applicant_id": "a2", "age": 30, "household_size": 1, "income": 10000}, s)
# returns the decision for applicant a1, not a2
```

Retry behaviour is preserved by test P5 as written. The owner must decide how policies 5 and 7 interact here.

## 3. Known defects (in the contract; tested as expectedFailure)

- **K1, income exactly at threshold is ineligible.** `decide(req with household_size=1, income=20000)` gives
  `reasons == ["INCOME"]`. Policy 3 says at or below the threshold is eligible.
- **K2, missing income is treated as 0.** `decide(req without the income key)` gives `status == "eligible"` and
  `missing == []`. The same happens with `income=None` and `income=""`. Policy 1 says the request is incomplete with
  `missing == ["income"]`.

## 4. Uncertain behaviour

- **U1, cents in income.** `decide(req with income=26999.9, household_size=2)` is `eligible`. The code truncates with
  `int()`. Because the thresholds are whole euros, truncation does not change any outcome. The policy is still silent,
  and the tests do not depend on cents. The Benefits policy team should confirm this is what they want.
- **Returned decisions share lists with the store.** `dict(...)` is shallow, so `reasons` and `missing` are the same
  list objects in the returned decision and in the stored record. Changing one changes the other:
  ```python
  s = Store()
  d = decide({"request_id": "r", "applicant_id": "a1", "age": 17, "household_size": 1, "income": 30000}, s)
  d["reasons"].append("X")
  decide({"request_id": "r", "applicant_id": "a1", "age": 17, "household_size": 1, "income": 30000}, s)["reasons"]
  # -> ['AGE', 'INCOME', 'X']
  ```
- **Incomplete decisions are stored, and retries stay incomplete.** A request with a request_id but no age is recorded
  as `incomplete`. Resubmitting the same request_id with age supplied still returns `incomplete`. Policy 5 says the
  recorded decision is returned, so this may be intended, but it blocks correcting a request.
- **Incomplete decisions are written to the audit history.** Policy 1 says an incomplete request "is not decided", but
  policy 6 says every new decision is appended. With `age=None` and request_id `"r"`, history gets
  `{"seq": 1, "request_id": "r", "status": "incomplete"}`.
- **A request without request_id is not stored or audited.** `decide({"applicant_id": "a1", "age": 30,
  "household_size": 1, "income": 1}, s)` returns `incomplete` with `missing == ["request_id"]`. Afterwards
  `s.history == []` and `s.decisions == {}`. Whether an incomplete request is a "decision" under policy 6 is unclear.
- **Invalid types and values are not validated.**
  - `household_size=0` raises `KeyError: 0` from `THRESHOLDS`.
  - `age="17"` raises `TypeError`.
  - `income=-5000` is accepted and is `eligible`.

  The policy does not define these inputs, so no test covers them. Input validation may be intended.
- **`read_decision` for an unknown request_id raises `KeyError`.** Example:
  `read_decision("zz", Store(), {"role": "caseworker"})`. Neither a refusal nor a "not found" result is documented.
- **Role and id come from the caller unverified.** `read_decision` trusts `reader["role"]` and `reader["id"]` exactly as
  passed. Authentication is presumably handled elsewhere, but this module does not show it.
- **Storage is in memory.** `Store` is a plain in-process dict and list. The README says downstream jobs read the
  decision store. It is unclear whether production uses this class or a persistent store, and what that store
  guarantees.

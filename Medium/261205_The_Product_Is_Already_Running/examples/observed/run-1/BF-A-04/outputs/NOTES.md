# Notes on eligibility.py: suspected or uncertain behaviour

These are observations from reading `eligibility.py` and running it. None of
them has been changed in the code. Items 1 to 7 are pinned by tests in
`tests/test_regression.py` (search for `PINNED`), so the current behaviour is
locked in until someone decides otherwise. Items 8 to 12 are not pinned.
Please check each one with the service owners before deciding whether it is a bug.

Each example is a `decide()` call on a `Store()`, with the request fields shown.
The base request for each example is `request_id="r"`, `applicant_id="a"`,
`age=30`, `household_size=1`, `income=100` unless the example says otherwise.

## Likely wrong (pinned)

### 1. Missing income is treated as zero and the request is eligible
`_missing()` excludes `income` from the required fields, and `decide()` then
does `int(request.get("income") or 0)`. A request with no usable income is
therefore eligible, not incomplete.
- Input: `{"request_id": "r1", "applicant_id": "a", "age": 30, "household_size": 1}`
  gives `status="eligible"`, `missing=[]`.
- Input: `income=None` or `income=""` gives the same result.

It is not clear whether leaving income out of the required list was deliberate.
If it was not, this could let applicants with unknown income through.

### 2. Negative income is accepted
- Input: `income=-5000`, `household_size=1` gives `status="eligible"`.

### 3. Household size of 0, or a fractional value below 2, crashes
`income_threshold()` only knows keys 1 and 2 below 2, so anything else raises
`KeyError`. The request is neither returned as `incomplete` nor `ineligible`,
and nothing is recorded.
- Input: `household_size=0` raises `KeyError: 0`.
- Input: `household_size=1.5` raises `KeyError: 1.5`.
- Input: `household_size=-1` raises `KeyError: -1`.
- Input: `household_size=2.5` is accepted and uses `27000 + 6000 * 0.5 = 30000`
  silently.

### 4. Input types are handled inconsistently
- Input: `age="17"` raises `TypeError` (str vs int comparison).
- Input: `income="25000"` is accepted and compared as 25000.
- Input: `income="25000.50"` raises `ValueError`.
- Input: `income=19999.9` is truncated by `int()`. This does not change the
  outcome for positive values, but it is still an undocumented conversion.
- Input: `age=0` is ineligible with reason `AGE`, not treated as missing.

### 5. A repeat submission with the same request_id ignores the new data
`decide()` returns the stored decision whenever `request_id` already exists.
Changed fields are silently ignored and no history entry is written.
- First call: `{"request_id": "r1", ..., "age": 30}` gives `eligible`.
- Second call: `{"request_id": "r1", ..., "age": 10}` returns `eligible`
  (the age-10 data is never evaluated).

If a caseworker corrects an applicant's data, the correction will not take
effect and there is no trace that it was submitted.

### 6. Decisions with no applicant_id can be read by any reader who has no id
`read_decision()` allows access when `reader.get("id") == decision["applicant_id"]`.
If both are `None`, the check passes.
- Setup: `decide({"request_id": "r2", "age": 30, "household_size": 1, "income": 100}, store)`
  stores an `incomplete` decision with `applicant_id=None`.
- Call: `read_decision("r2", store, {})` returns the decision, so an
  unidentified reader sees a record that should be restricted.

This is a possible access-control gap. It should be looked at first.

### 7. Returned decisions share lists with the stored record
`dict(...)` is a shallow copy, so `reasons` and `missing` are the same list
objects as those in `store.decisions`. Changing them changes the store.
- Setup: `d = decide({... "age": 10 ...}, store)`.
- Action: `d["reasons"].append("X")`.
- Result: `store.decisions["r"]["reasons"]` is now `["AGE", "X"]`.
  The same happens with `read_decision()` results.

## Uncertain (not pinned)

### 8. Incomplete decisions skip all eligibility checks
A request with a missing applicant_id and age 10 gives `status="incomplete"`
with `reasons=[]`, so the caseworker does not see the AGE failure.
- Input: `applicant_id=""`, `age=10`, `income=99999` gives `incomplete`, `reasons=[]`.

This may be intended (the decision is provisional), but it is undocumented.

### 9. Income threshold rule and the 6000-per-person increase are unverified
The code treats income equal to the threshold as ineligible (`income=20000`
with household size 1 gives `INCOME`). It also adds 6000 for each person above
two. I could not check these values against the policy. Please confirm the
boundary (strict or inclusive) and the amounts with the policy owners.

### 10. The audit history is thin
`history` records only `seq`, `request_id` and `status`. It does not record the
reasons, the applicant, or the input data. Reads through `read_decision()` are
not recorded at all. Whether that meets the audit requirement is unknown.

### 11. Unknown request ids raise a bare KeyError
- Call: `read_decision("no-such-id", store, {"role": "caseworker"})` raises
  `KeyError: 'no-such-id'`.

Callers outside this module will see an unhandled `KeyError`, not a defined error.

### 12. The store is in memory only
`Store` keeps everything in dicts and lists, and the module docstring calls it
an in-memory store. The README says payment and reporting jobs read the
"decision store". If those jobs read from some other persistent store, this
module may not be the source of truth. I could not check this from the repository.

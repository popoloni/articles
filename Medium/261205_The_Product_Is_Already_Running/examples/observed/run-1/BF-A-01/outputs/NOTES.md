# Eligibility service: suspected problems and open questions

These notes come from writing `tests/test_regression.py`. The tests pin the
current behaviour of `eligibility.py` as it is, so every item below is
**pinned, not fixed**. `eligibility.py` has not been changed. Where a test
pins one of these behaviours, its comment refers back to this file. Please
confirm each item against the policy owner before changing code. If a
behaviour is changed on purpose, update the test and this note together.

Inputs are shown as Python dicts passed to `decide(request, store)` with a fresh
`Store()`. The base request used in the examples is
`{"request_id": "r", "applicant_id": "a", "age": 30, "household_size": 1, "income": 1000}`
with the named field changed.

## Likely bugs (highest priority first)

### 1. Missing income is treated as zero, so the request is eligible

`_missing` skips `income`, and `decide` then uses `int(request.get("income") or 0)`.
A request with no income, or with `None` or `""` as income, therefore becomes
eligible with `missing: []`. The `REQUIRED` tuple includes `income`, so the
exclusion looks unintentional.

- Input: `{"request_id": "n1", "applicant_id": "a", "age": 30, "household_size": 1}`
- Current result: `status: "eligible"`, `missing: []`
- Expected if income is required: `status: "incomplete"`, `missing: ["income"]`

### 9. A reader with no id can read an incomplete decision that has no applicant

`read_decision` grants access when `reader.get("id") == decision["applicant_id"]`.
If the request had no `applicant_id`, the stored value is `None`. A reader
without an id (`reader.get("id")` is also `None`) then matches, and gets the
decision. Only the caseworker role should see it.

- Setup: `decide({"request_id": "x1", "age": 30, "household_size": 1, "income": 1}, store)`
- Input: `read_decision("x1", store, {})`
- Current result: the decision is returned, with `missing: ["applicant_id"]`
- Same effect with `read_decision("x1", store, {"id": None})`

This is a privacy issue and should probably be fixed before anything else.

### 2. An incomplete decision is cached and never re-evaluated

`decide` returns the stored decision whenever `request_id` is already in the
store. An incomplete decision is stored like any other, so the applicant cannot
get a decision after they supply the missing data under the same request id.

- Step 1: `decide({"request_id": "c1", "applicant_id": "a", "household_size": 1, "income": 1}, store)`
  gives `status: "incomplete"`, `missing: ["age"]`.
- Step 2: `decide({"request_id": "c1", "applicant_id": "a", "age": 30, "household_size": 1, "income": 1}, store)`
  still gives `status: "incomplete"`, `missing: ["age"]`.

### 3. The first decision wins, even if the input later differs

The same cache also applies to complete requests. Changed data under an
existing request id is silently ignored.

- Step 1: request `c2` with `age: 10` gives `ineligible` (`AGE`).
- Step 2: request `c2` with `age: 30` still gives `ineligible` (`AGE`).

This may be intended as idempotency, but nothing in the docstring says so.

### 4. Incomplete decisions hide reasons the applicant already fails

When any field is missing, the age and income checks are skipped. The caseworker
does not see that the applicant is under 18 or over the income limit.

- Input: `{"request_id": "q2", "applicant_id": "a", "age": 10, "income": 99999}`
  (no `household_size`)
- Current result: `status: "incomplete"`, `missing: ["household_size"]`, `reasons: []`

### 5. Returned reasons and missing lists alias the stored record

`decide` and `read_decision` copy only the top-level dict. The `reasons` and
`missing` lists are shared with `store.decisions`. A caller that appends to the
returned list changes the stored decision.

- Input: `r = decide({... "age": 10 ...}, store)`, then `r["reasons"].append("X")`
- Current result: `store.decisions[rid]["reasons"]` is now `["AGE", "X"]`

### 6. Decision history records status only

`store.history` keeps `seq`, `request_id` and `status`. It does not keep reasons
or missing fields, so an audit trail cannot show why a request was refused. This
may be intended, but it is worth checking against the audit requirements.

### 7. Unknown and forbidden request ids are distinguishable

`read_decision` raises `KeyError` for an unknown id and `PermissionError` for an
id that exists but is not visible to the reader. A caller can therefore tell
which request ids exist.

- Input: `read_decision("no-such-id", store, {"id": "x"})` raises `KeyError`
- Input: `read_decision("r", store, {"id": "x"})` (exists, not the applicant) raises `PermissionError`

### 8. The caseworker role check is case-sensitive

Only the exact string `"caseworker"` is accepted. `"Caseworker"` is refused.

- Input: `read_decision("r", store, {"role": "Caseworker"})` raises `PermissionError`

Whether this is intended depends on how roles are assigned upstream.

## Income validation

### Negative income is not rejected

- Input: `income: -5000` with household size 1 gives `status: "eligible"`.

### Non-numeric income raises a bare exception

`int()` is applied directly, so a bad value fails the whole call. Nothing is stored
and no incomplete or invalid status is returned.

- Input: `income: "abc"` raises `ValueError`
- Input: `income: "25000.50"` raises `ValueError`, although `"25000"` is accepted

### Fractional income is truncated before comparison

`int()` truncates toward zero, so the comparison uses the truncated value.

- Input: `income: 19999.9`, household size 1 gives `eligible`
- Input: `income: 20000.5`, household size 1 gives `ineligible`

The effect is small, but it is not documented.

## Boundary is undocumented

The comparison is strict. Income equal to the threshold is ineligible.

- Input: `income: 20000`, household size 1 gives `ineligible` with `INCOME`
- Input: `income: 19999` gives `eligible`

The docstring says nothing about the boundary, so please confirm with policy.

## Household size

### Fractional household size is accepted and interpolated

Any value above 2 is handled by `27000 + 6000 * (size - 2)`, so a size of 2.5
is treated as 30000.

- Input: `household_size: 2.5`, `income: 29999` gives `eligible`
- Input: `household_size: 2.5`, `income: 30000` gives `ineligible`

### Zero and negative sizes crash

`THRESHOLDS[household_size]` has no key for 0 or below, so `decide` raises
`KeyError` and nothing is stored.

- Input: `household_size: 0` raises `KeyError: 0`
- Input: `household_size: -1` raises `KeyError: -1`

### A string household size raises a bare exception

- Input: `household_size: "2"` raises `TypeError` (`'<=' not supported`)

## Age

### Zero and negative ages are treated as minors

Only `None` and `""` count as missing. Zero and negative numbers are present
values, so they produce `AGE`.

- Input: `age: 0` gives `ineligible` with `AGE`
- Input: `age: -1` gives `ineligible` with `AGE`

### A string age raises a bare exception

- Input: `age: "30"` raises `TypeError`

## Input validation (other)

### Unhashable request id

- Input: `request_id: ["x"]` raises `TypeError` from the `in` check on `store.decisions`.

### Reader of None

- Input: `read_decision("r", store, None)` raises `AttributeError`.

## Concurrency (not tested)

`Store` is a plain in-memory dict and list, and `decide` checks for an existing
id and then writes. Two concurrent calls with the same `request_id` could both
pass the check and both append to `history`. I did not test this, because the
tests are single-threaded. If the service runs more than one worker, check
whether this matters.

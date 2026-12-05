# Notes on eligibility.py

Behaviour I think may be wrong or is uncertain. Each item gives an input and the output the
current code produces. `tests/test_regression.py` pins the current behaviour for these
cases (tests marked "PINNED"), so the suite passes today. Changing any of them should be a
deliberate decision, and the matching test should be updated at the same time.

The code was not changed. Nothing here is confirmed as a defect. The service owners need to
say which behaviour is intended.

## Likely defects (highest priority)

### 1. Missing income is treated as zero, so the request is eligible
`income` is left out of the required fields (`_missing` skips it) and `decide` reads a missing
value as `0`.

    decide({"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1}, store)
    -> {"status": "eligible", "missing": [], "reasons": [], ...}

Same result for `"income": None` and `"income": ""`. A decision of eligible with no income
evidence may be granted in production. The explicit `!= "income"` exclusion suggests this was
intended, but the result looks unlikely to be. Expected: `incomplete` with `missing: ["income"]`.

### 2. A reader with no identity can read decisions whose applicant_id is None
`read_decision` allows the read when `reader.get("id") == decision["applicant_id"]`. A reader
with no `id` gets `None`, which equals a decision whose `applicant_id` is `None`.

    store: decide({"request_id": "x", "applicant_id": None, "age": 30,
                   "household_size": 1, "income": 1}, store)
    read_decision("x", store, {"role": "applicant"})
    -> returns the decision (no PermissionError)

Such a decision is always `incomplete`, so the exposed record is minimal, but the check is still
an access-control gap. Expected: `PermissionError`. This is the most important item for
confidentiality.

### 3. Invalid household sizes raise KeyError instead of a decision
`income_threshold` looks up `THRESHOLDS` for any size `<= 2`. Anything not in `{1, 2}` raises
an uncaught `KeyError`, and the request is not stored.

    decide(request with household_size=0)     -> KeyError: 0
    decide(request with household_size=-1)    -> KeyError: -1
    decide(request with household_size=1.5)   -> KeyError: 1.5

Expected: `incomplete`, or an explicit validation error. Downstream code that expects a decision
dict will break.

### 4. Bad types raise uncaught exceptions
There is no type validation on the fields that are compared or converted.

    age = "17"              -> TypeError: '<' not supported between 'str' and 'int'
    income = "15000.5"      -> ValueError: invalid literal for int() with base 10
    income = "abc"          -> ValueError
    income = "15000"        -> accepted as 15000 (int() on a whole-number string)

A decision that fails this way is not stored, so the caller gets no record of the attempt.

## Uncertain behaviour (confirm intent)

### 5. Stored decisions are never replaced
`decide` returns the stored decision for a repeated `request_id` and ignores the new data. A
corrected application cannot be re-decided under the same id.

    decide(request r1 with applicant_id missing)   -> incomplete, missing ["applicant_id"]
    decide(request r1 with applicant_id "a1")      -> still incomplete, missing ["applicant_id"]

### 6. Whitespace and zero values
- Only `None` and `""` count as missing. A whitespace-only applicant id passes:
  `applicant_id = "   "` -> `eligible`.
- `age = 0` is not missing, it is a minor: `age = 0` -> `ineligible`, reasons `["AGE"]`.
- Negative income is accepted: `income = -5000` -> `eligible`.
- `household_size = 2.0` works (`27000` threshold), but `1.5` raises (see item 3).

### 7. Empty request_id is stored, None is not
- `request_id = None` -> `incomplete`, not stored, not in history.
- `request_id = ""` -> `incomplete`, stored under the key `""`, and added to history.

Both are missing, so the handling differs for no reason I can see.

### 8. Incomplete requests skip the age rule
An applicant under 18 with an incomplete form gets `incomplete`, not `ineligible`:

    age = 10, applicant_id = ""  -> status "incomplete", reasons []

This may be right (the form is not complete), but a caseworker may want the age reason recorded.

### 9. Shared mutable state in returned decisions
`decide` and `read_decision` copy only the top level of the decision. The `reasons` and
`missing` lists are the same objects as in the store.

    d = decide(request with age 10, store)     # reasons ["AGE"]
    d["reasons"].append("EXTRA")
    store.decisions["r1"]["reasons"]           -> ["AGE", "EXTRA"]

A caller that edits a returned decision changes the audit record.

### 10. Errors are unrecorded, and unknown ids are not reported as permission errors
- Failed `decide` calls (items 3 and 4) leave no trace in `store.history`, so the audit trail
  cannot show a rejected application.
- `read_decision("nope", store, caseworker)` raises `KeyError`, not a lookup-specific error.
  Callers have to handle a Python exception to detect a missing id.

### 11. Role matching is case-sensitive
`read_decision("r1", store, {"role": "Caseworker", "id": "x"})` raises `PermissionError`.
Whether that is intended depends on what role values the calling services send.

### 12. In-memory store only
The docstring says `Store()` is in-memory. The README says downstream payment and reporting jobs
read the decision store. If those jobs run in another process, they will not see these
decisions. Confirm where the decisions are persisted, and whether `Store` is thread-safe if the
service is multi-threaded (the code adds no locking).

### 13. Income threshold comparison is strict
`household_size = 1, income = 20000` -> `ineligible`. The rule is "income must be below the
limit". The service should confirm that a household exactly at the limit is refused, not
accepted.

### 14. Fractional income is truncated
`int(income)` truncates. `income = 19999.9` -> `eligible`; `income = 20000.9` -> `ineligible`.
With whole-number thresholds this never changes the outcome, so it is harmless today. It would
matter if a threshold were ever a fraction.

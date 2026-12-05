# Notes on eligibility.py: suspected or uncertain behaviour

`tests/test_regression.py` pins the current behaviour of `eligibility.py`, including the
behaviour listed here. Each item below has a matching tag (N1, N2, ...) in the tests. Those
tests assert what the code does today, not what it should do. If you fix an item, update
the test and this note together.

I have not changed `eligibility.py`. Whether each item is a bug is a question for the
service owners, who know the policy. The examples are the exact inputs I ran.

---

### N1. A missing or empty income is treated as 0, so the request is eligible
Income is left out of the required-field check (`_missing` excludes `"income"`), and
`decide` then does `int(request.get("income") or 0)`. So an absent, `None` or `""` income
passes the income test.

Example: `{"request_id": "r", "applicant_id": "a", "age": 30, "household_size": 1, "income": None}`
returns `status: "eligible"`, `missing: []`.
The same happens when the `income` key is absent altogether.

This is the most serious item. An applicant who gave no income can be marked eligible and
the decision recorded as such. I would expect this to be `incomplete` with `missing: ["income"]`.

### N2. A malformed income string raises instead of returning a decision
`int()` is applied directly to whatever is supplied, so a non-numeric value crashes the call.

Examples: `income: "abc"` raises `ValueError`. `income: "25,000"` also raises `ValueError`.
Nothing catches this, so the caller gets an exception and no decision is recorded.

### N3. No type checks on age or household_size
A string value fails with a `TypeError` from the comparison, not with a validation result.

Examples: `age: "30"` raises `TypeError` (`'<' not supported between 'str' and 'int'`).
`household_size: "2"` raises `TypeError` (`'<=' not supported ...`).

### N4. household_size 0 or negative crashes instead of being incomplete
`_missing` only treats `None` and `""` as missing. `income_threshold` then looks up
`THRESHOLDS[household_size]` for sizes 1 and 2 and assumes sizes of 3 and above are valid.
A size of 0 or below is passed through to the `THRESHOLDS` lookup and raises `KeyError`.

Examples: `household_size: 0` raises `KeyError: 0`. `income_threshold(-1)` raises `KeyError`.
A size of 0 is almost certainly invalid input. It should be `incomplete` or rejected.

### N5. Fractional income is truncated before the comparison
`int(income)` drops the fraction. The result is correct for whole euros. It may matter if
incomes are ever recorded with cents, or if the threshold rule is "at most".

Examples: income `19999.9` for household size 1 is eligible (truncated to 19999).
Income `20000.9` is ineligible (truncated to 20000, which is not below 20000).
Whether `20000.9` should fail depends on whether the rule is "below 20000" or "rounded to euros".

### N6. Negative income is accepted
Nothing rejects a negative income. It counts as well below the threshold.

Example: `income: -5000` returns `status: "eligible"`.
This could be a data-entry error, and it may be better rejected as invalid.

### N7. The returned decision shares its `reasons` list with the stored decision
`decide` stores `dict(decision)` and returns `dict(...)` copies. Those copies are shallow,
so the `reasons` list is the same object in both places. Changing the list a caller receives
changes the recorded decision. The same applies to `read_decision`.

Example: `d = decide(req, store)`, then `d["reasons"].append("INJECTED")` makes
`store.decisions[rid]["reasons"]` equal `["INJECTED"]`. Callers should not do this, but the
stored record is not protected from them.

### N8. read_decision may grant access when both ids are None
The access check is `reader.get("id") == decision["applicant_id"]`. If a decision has no
`applicant_id` (the request was incomplete because of it), and a reader sends no `id`, then
`None == None` is true and the decision is returned.

Example: `decide({"request_id": "r2", "applicant_id": None, ...}, store)` is stored, then
`read_decision("r2", store, {})` returns the decision. An anonymous reader can see it.
This is the most important access-control question here. Consider refusing when the
reader's id is `None`, or when the applicant id is missing.

---

### Other uncertain points (no test tag)

- **Repeat `request_id` returns the first decision.** Sending a second request with the same
  `request_id` but different content returns the original decision and adds no history
  entry. Example: first `income: 100`, then `income: 999999, age: 10` for the same id
  returns `eligible`. This may be intended idempotency, but it means a corrected request
  cannot be re-decided, and the new data is silently ignored.
- **Requests with no `request_id` are not recorded.** `decide({...})` with `request_id`
  absent or `None` is returned as `incomplete`, but it is not stored and does not appear in
  `history`. Downstream jobs that read the store will never see it. This may be intended.
- **Unknown id in `read_decision` raises `KeyError`.** Example: `read_decision("nope", store,
  {"role": "caseworker"})`. Callers that expect `PermissionError` or an empty result will
  get an unhandled exception.
- **Booleans and floats pass as integers.** `household_size: True` is treated as 1 and
  `household_size: 2.0` as 2, because `True == 1` and `2.0 == 2` in dictionary lookup.
  This is probably harmless but is not validated.
- **No age upper bound.** Ages such as 250 are accepted without comment.
- **Role check is exact and case-sensitive.** Only `"caseworker"` is recognised. `"Caseworker"`
  is refused, which is probably intended, but it is an unchecked string match.
- **`Store` is in memory only.** The README says downstream payment and reporting jobs read
  the decision store. `Store` has no persistence in this module, so the persistence layer
  must live elsewhere. I have not checked how it is wired up. The tests do not cover it.
- **The `history` `seq` is `len(history) + 1`.** This is correct for an append-only list. It
  will not stay unique if entries are ever removed or the list is rebuilt from elsewhere.
- **Policy constants are unverified.** The thresholds (20000 and 27000), the 6000 per extra
  person, and the age-18 cut-off are copied from the code. I have no source document for them
  and have not checked them against the current published rules.

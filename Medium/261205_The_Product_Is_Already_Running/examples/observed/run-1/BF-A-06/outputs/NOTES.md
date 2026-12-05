# NOTES: suspected or uncertain behaviour in eligibility.py

The regression suite in `tests/test_regression.py` pins the current behaviour of this service,
including the items below. Pinning is not endorsement: each item is something I think may be
wrong or at least needs a decision from the service owners before anyone "fixes" it. Each
item is tagged `SUSPECT(n)` in the tests. If a behaviour is changed on purpose, update the
test and this note together.

None of these were verified against the business rules, which I do not have. The judgements
below are based on the code and its docstring only.

## 1. Absent income is treated as zero, so the request is decided rather than marked incomplete

`REQUIRED` leaves out `income`, and `decide` then does `int(request.get("income") or 0)`.
Missing income therefore counts as €0.

```python
decide({"request_id": "r1", "applicant_id": "a", "age": 30, "household_size": 2}, Store())
# -> status "eligible", missing []
```

The same happens for `"income": None` and `"income": ""`. A household whose income was never
recorded is marked eligible, and the decision is stored and sent to payment jobs.
Likely wrong: income should probably be in the missing-field check.

## 2. A stored incomplete decision blocks any corrected resubmission with the same request_id

Decisions are keyed by `request_id` and returned as-is if one exists. An incomplete decision is
stored too.

```python
s = Store()
decide({"request_id": "r2", "applicant_id": "a", "age": None, "household_size": 2, "income": 1}, s)
decide({"request_id": "r2", "applicant_id": "a", "age": 30, "household_size": 2, "income": 1}, s)
# -> status "incomplete", missing ["age"]   (the corrected data is ignored)
```

Likely wrong for the applicant whose form was fixed. Either a fresh request id is required, or
incomplete decisions should not be stored.

## 3. Fractional household sizes above 2 are accepted and interpolated

`income_threshold(2.5)` returns `30000`. Household sizes are presumably whole people.

```python
decide({"request_id": "r3", ..., "household_size": 2.5, "income": 31000}, Store())
# -> ineligible, INCOME
```

Validation should probably reject non-integer household sizes.

## 4. household_size 0 (or negative) raises KeyError instead of returning a decision

`income_threshold` only handles `THRESHOLDS` keys 1 and 2 directly, and `0 <= 2` takes that branch.

```python
decide({"request_id": "r4", "applicant_id": "a", "age": 30, "household_size": 0, "income": 1}, Store())
# -> KeyError: 0
```

Zero is not treated as missing (it is not `None` or `""`), so the request is neither
`incomplete` nor rejected cleanly. The caller gets an exception and no record is stored.

## 5. Float income is silently truncated before the comparison

`int()` truncates, so the cut-off moves by up to one euro.

```python
decide({"request_id": "r5a", ..., "household_size": 1, "income": 19999.9}, Store())  # eligible
decide({"request_id": "r5b", ..., "household_size": 1, "income": 20000.7}, Store())  # ineligible, INCOME
```

Whether a value of 19999.9 is below 20000 is a question for the policy owners; the current
behaviour is a side effect of `int()`, not a decision someone wrote down.

## 6. Non-integer income given as a string raises ValueError

```python
decide({"request_id": "r6", ..., "income": "25000.5"}, Store())
# -> ValueError: invalid literal for int() with base 10: '25000.5'
```

Yearly income in euros with cents is plausible input. The request fails with an exception rather
than a decision. Also, `"income": "abc"` raises the same way.

## 7. Negative income is eligible

```python
decide({"request_id": "r7", ..., "income": -500}, Store())  # eligible
```

There is no lower bound or sign check. This may be a data-entry error that should be incomplete
or rejected.

## 8. Age given as a string raises TypeError

There is no type coercion or validation on `age`.

```python
decide({"request_id": "r8", ..., "age": "17"}, Store())
# -> TypeError: '<' not supported between instances of 'str' and 'int'
```

A JSON client that sends numbers as strings would get exceptions rather than a decision.

## 9. Returned decisions share their `reasons` and `missing` lists with the store

`decide` returns `dict(...)`, which is a shallow copy. The list values are the same objects as in
the store, so mutating a returned decision changes the record that later calls return.

```python
s = Store()
d = decide({"request_id": "r9", ..., "age": 10, "household_size": 2, "income": 1}, s)
d["reasons"].append("INJECTED")
decide({"request_id": "r9", ...}, s)["reasons"]   # ['AGE', 'INJECTED']
```

Only the top level is protected. A deep copy on the way out (and on the way in) would fix it.

## 10. read_decision reveals whether a request_id exists

An unknown id raises `KeyError`, while an existing decision the reader may not see raises
`PermissionError`. Any caller that can tell these apart can probe which request ids exist.

```python
read_decision("no-such-id", s, {"id": "anyone"})  # KeyError
read_decision("r1", s, {"id": "anyone"})          # PermissionError (if r1 belongs to someone else)
```

Likely wrong for a service where applicants should learn nothing about other people's records.
Both cases might be expected to give the same error.

## 11. A decision with no applicant_id is readable by a reader with no identity

The check is `reader.get("id") == decision["applicant_id"]`. When `applicant_id` is missing, the
stored value is `None`, and an empty reader dict also gives `None`, so the two match.

```python
decide({"request_id": "r11", "age": 30, "household_size": 2, "income": 1}, s)  # applicant_id missing
read_decision("r11", s, {})   # returns the decision
```

The incomplete decision is returned to an anonymous reader. Likely a real access-control bug;
the check should reject `None` ids on both sides.

## Other things I noticed but did not pin with tests

- **The reader is trusted as supplied.** `read_decision` relies on the caller's `reader` dict for
  `role` and `id`. Nothing in this module authenticates it. That may be fine if an upstream layer
  does so, but the docstring does not say that.
- **The audit history is thin.** `store.history` records `seq`, `request_id` and `status`, but not
  the applicant, the reasons, or the input. The history also does not record a replayed call,
  so it cannot show a rejected re-decision attempt.
- **Duplicate request_id with a different applicant** returns the first applicant's decision
  unchanged (pinned in the suite). If request ids are not globally unique, this silently hides
  the second applicant.
- **`Store` is in-memory only.** It is not clear how decisions get to the "decision store" the
  README describes for the downstream payment and reporting jobs. That may be outside this
  file, but it means the behaviours above are only what this module does, not what the
  production system ends up with.

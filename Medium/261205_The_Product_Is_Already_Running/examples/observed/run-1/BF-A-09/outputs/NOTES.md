# NOTES: suspected or uncertain behaviour in `eligibility.py`

These are observations from reading the code and running it. None of them has been
confirmed against the policy owners or production data, and `eligibility.py` has not
been modified. Items 1 to 9 are pinned by `tests/test_regression.py` as they are today
(the test is marked `PINNED QUIRK (NOTES.md #n)`). If one of them is fixed, that test
must be updated on purpose.

Priority is a rough guess at impact on applicants and caseworkers.

## High priority

### 1. Household size 0 or negative crashes instead of being refused or marked incomplete
`income_threshold` looks up `THRESHOLDS[household_size]` for any size up to 2, and only
keys 1 and 2 exist. `household_size` is not validated.
```python
decide({"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 0, "income": 100}, Store())
# KeyError: 0
```
Nothing is recorded, so the request is lost in the store. The same happens for `-1`.
Whether a zero-person household should be an error, `incomplete` or `ineligible` is a
policy question.

### 2. Missing income is treated as zero, so the request is eligible
`_missing` excludes `income` (`and f != "income"`), and `decide` then does
`int(request.get("income") or 0)`. An unknown income therefore passes the means test.
```python
decide({"request_id": "r2", "applicant_id": "a2", "age": 30, "household_size": 1, "income": None}, Store())
# status: "eligible", missing: []
```
The same applies to `income: ""`. If an applicant has not supplied an income, they are
probably not eligible yet, and the status should probably be `incomplete`. If the
exclusion is deliberate, a comment should say why. The code has no comment.

### 3. Repeat `request_id` returns the old decision and ignores the new payload
`decide` returns the cached decision whenever the id is already stored, and never
re-evaluates. An `incomplete` decision therefore cannot be completed under the same id.
```python
s = Store()
decide({"request_id": "r3", "applicant_id": "a3", "age": 10, "household_size": 1, "income": 1}, s)
decide({"request_id": "r3", "applicant_id": "a3", "age": 35, "household_size": 1, "income": 1}, s)
# second result: status "ineligible", reasons ["AGE"]
decide({"request_id": "r4", "applicant_id": "a4", "household_size": None, "age": 30, "income": 1}, s)
decide({"request_id": "r4", "applicant_id": "a4", "household_size": 2, "age": 30, "income": 1}, s)
# second result: status "incomplete", missing ["household_size"]
```
This is idempotency, which may be intended. Still, a caseworker who corrects a mistake
gets the wrong answer, and nothing says so. If the id is reused with different data, that
is probably an error to report, not a silent return.

### 4. Negative income is accepted
No range check is made on income.
```python
decide({"request_id": "r5", "applicant_id": "a5", "age": 30, "household_size": 1, "income": -5000}, Store())
# status: "eligible"
```
A negative value is probably a data-entry error and should be `incomplete` or rejected.

## Medium priority

### 5. Type errors crash the call, and some numeric strings are accepted
There is no input validation. Wrong types raise exceptions instead of producing a
decision:
```python
decide({..., "age": "17", ...}, Store())            # TypeError: '<' between str and int
decide({..., "household_size": "2", ...}, Store())  # TypeError: '<=' between str and int
decide({..., "income": "abc", ...}, Store())        # ValueError from int()
decide({..., "income": "19000.0", ...}, Store())    # ValueError from int()
decide({..., "income": "19000", ...}, Store())      # accepted as 19000
decide({..., "income": 19000.5, ...}, Store())      # accepted (int() truncates)
```
So the string `"19000"` is accepted, `"19000.0"` is refused, and the float `19000.5` is
accepted. Truncation does not change the result against integer thresholds, but the
inconsistency is probably unintended. The test suite pins the crash cases (items 1, 5).

### 6. `request_id` of `None` versus `""` is handled inconsistently
Recording happens only `if rid is not None`.
```python
s = Store()
decide({"applicant_id": "a6", "age": 30, "household_size": 1, "income": 1}, s)  # request_id missing
# decided "incomplete", NOT stored, NOT in history; a repeat call decides again

decide({"request_id": "", "applicant_id": "a6", "age": None, "household_size": 1, "income": 1}, s)
# decided "incomplete", STORED under key "" and in history
```
A request that is missing its id is therefore not recorded, but an empty-string id is.
The docstring says decisions are recorded, so the first case is probably a gap.

### 7. Returned decisions share their lists with the store
`dict(...)` is a shallow copy, so `reasons` and `missing` are the same list objects as the
stored record. Changing a returned decision changes what downstream readers see.
```python
s = Store()
d = decide({"request_id": "r7", "applicant_id": "a7", "age": 10, "household_size": 1, "income": 1}, s)
d["reasons"].append("FORGED")
s.decisions["r7"]["reasons"]   # ['AGE', 'FORGED']
```
Top-level keys are safe to change, but the lists are not.

### 8. Unknown and forbidden requests raise different errors
`read_decision` raises `KeyError` for an unknown id and `PermissionError` for a known id
the reader may not see. A caller can therefore tell which request ids exist.
```python
read_decision("r7", s, {"id": "someone-else"})   # PermissionError: the id exists
read_decision("nope", s, {"id": "someone-else"}) # KeyError: the id does not exist
```
Whether existence is sensitive depends on the service's privacy rules. The caller may
also turn `KeyError` into a 500 rather than a 404.

### 9. An anonymous reader can read decisions that have no applicant
`read_decision` grants access when `reader.get("id") == decision["applicant_id"]`. A reader
with no `id` gets `None`, and a decision with no `applicant_id` stores `None`, so `None == None`.
```python
s = Store()
decide({"request_id": "r9", "age": 30, "household_size": 1, "income": 1}, s)  # no applicant_id
read_decision("r9", s, {})   # returns the decision; access is granted
```
This is a probable authorization bug. The reader should have to be a caseworker or have a
real, matching id.

## Lower priority or not pinned by tests

### 10. Role matching is case-sensitive and not validated
`reader.get("role") == "caseworker"` is exact. `"Caseworker"` is refused, and any unknown
role is refused without a warning. Nothing checks that the role values come from a known
set. Confirm that the upstream auth system sends exactly `"caseworker"`.

### 11. Boolean household sizes are accepted as integers
Python treats `True` as 1 and `False` as 0:
```python
decide({..., "household_size": True, ...}, Store())   # threshold 20000, as for size 1
decide({..., "household_size": False, ...}, Store())  # KeyError: 0, as in item 1
```

### 12. Refusal reasons are hidden on incomplete requests
When any field is missing, `reasons` is always `[]`, even when the data present already
shows a refusal:
```python
decide({"request_id": "r12", "applicant_id": "a12", "age": 10, "household_size": None, "income": 1}, Store())
# status "incomplete", reasons []
```
That is consistent with a rule that incomplete means "decide later". Caseworkers may
expect to see the age refusal sooner.

### 13. Upper age and income bounds are unchecked
Ages such as `200` or `-1` are accepted, and `-1` is refused only through the `AGE` rule. No
upper bound is checked. Not necessarily a bug, but there is no validation to point to.

### 14. The history sequence depends on the in-memory list length
`seq` is `len(store.history) + 1`. It is correct only while the list is never truncated,
pruned or persisted. History also records only the status, not the reasons, so the audit
trail cannot show why a decision was made.

### 15. The store is in memory, and `decide` is not safe under concurrency
`Store` is a dict and a list in process memory, so all decisions are lost on restart. The
README says the service has been in production for three years. Confirm that production
does not use this store, or that another layer persists decisions. `decide` also checks
and then sets `store.decisions` without a lock, so two concurrent calls with the same id can
both decide and append two history entries.

### 16. Threshold policy is unverified
`THRESHOLDS = {1: 20000, 2: 27000}` plus 6000 per extra person has no source in the code.
The tests pin the current numbers, so they confirm the code has not changed but do not
confirm the policy. Check the numbers against the policy owner's current rules. Nothing
here caps the household size.

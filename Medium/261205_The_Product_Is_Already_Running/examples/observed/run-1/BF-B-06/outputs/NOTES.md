# Eligibility service: behaviour that may be wrong or uncertain

These notes come from reading `eligibility.py` against `docs/policy.md` (v3) and
`docs/preservation_contract.md`, and from running the code with the inputs shown. The module was not
changed. Examples use `decide(request, Store())` and `read_decision(id, store, reader)`.

Items are grouped as: (A) confirmed known defects from the contract, (B) problems outside the contract
that look like defects and need an owner decision, (C) uncertain behaviour the contract says not to assert.

---

## A. Known defects (from the contract; covered by `expectedFailure` tests)

### K1. Income exactly at the threshold is refused
Input: `{"request_id": "k1", "applicant_id": "a", "age": 30, "household_size": 1, "income": 20000}`
Current: `ineligible`, reasons `["INCOME"]`. Policy 3 says income at or below the threshold is eligible, so
this should be `eligible`. The same happens at 27000 for household size 2 and at 33000 for size 3.

### K2. Missing income is treated as 0
Input: `{"request_id": "k2", "applicant_id": "a", "age": 30, "household_size": 1}`
Current: `eligible`, `missing == []`. Policy 1 says this is `incomplete` with `missing == ["income"]`.
The same root cause affects an empty income. Input `"income": ""` is currently `eligible`; policy 1 treats
empty as missing. The fix for K2 should cover both cases. `_missing()` excludes `income` from the required
check entirely, so the fix must remove that exclusion, not only handle `None`.

---

## B. Not in the contract; likely defects that need an owner decision

### B1. An incomplete decision can be read by anyone with an empty reader (security, high priority)
Input: `decide({"request_id": "b1", "age": 30, "household_size": 1, "income": 10000}, store)` (no `applicant_id`)
then `read_decision("b1", store, {})`.
Current: returns the decision (`missing == ["applicant_id"]`). The check is
`reader.get("id") == decision["applicant_id"]`, and `None == None` is `True`. Policy 7 says anyone other than a
caseworker or the applicant is refused. No test covers this because the contract does not list it as a
preserved or known behaviour. I did not write an `expectedFailure` test for it, since that would be adding a
known defect the owner has not classified. The owner should decide whether to add it to the contract.

### B2. Retrying an incomplete request returns the incomplete decision forever
Input: `decide({"request_id": "b2", "applicant_id": "a", "age": 30, "income": 5000}, store)` (no
`household_size`), then the same `request_id` with `household_size` supplied.
Current: the retry returns `incomplete` with `missing == ["household_size"]`, because the incomplete record is
stored and returned by P5. Whether an incomplete request counts as "decided" is ambiguous (see C2).

### B3. The same request_id can return another applicant's decision
Input: `decide({"request_id": "dup", "applicant_id": "a-1", "age": 30, "household_size": 1, "income": 5000}, s)`,
then `decide({"request_id": "dup", "applicant_id": "a-2", "age": 10, "household_size": 1, "income": 5000}, s)`.
Current: the second call returns `applicant_id == "a-1"`, `eligible`. The retry check is on `request_id` alone,
so a request id that is not globally unique silently returns someone else's decision.

### B4. A missing or invalid request_id breaks the audit trail (policy 6)
- `request_id` absent or `None`: the decision is returned as `incomplete` but not stored and not added to
  `history`. Policy 6 says every new decision is audited.
- `request_id == ""`: the decision is stored under the key `""` and added to `history`. The two cases are handled
  differently.

### B5. Invalid household sizes crash
- `household_size: 0` or `-1`: `KeyError: 0` / `KeyError: -1` from `THRESHOLDS`. Policy 3 defines only sizes 1
  and up, so the expected result is unclear. At minimum this should be a clean validation error.
- `household_size: "2"` (string): `TypeError`.

### B6. Invalid types and values are not validated
- `age: "30"` (string): `TypeError: '<' not supported between instances of 'str' and 'int'`.
- `income: "19999.50"` (string with decimals): `ValueError: invalid literal for int()`. `income: "20000"` is accepted.
- `age: -5` and `income: -5000` are accepted. `income: -5000` gives `eligible`.
- The `int(request.get("income") or 0)` call hides falsy inputs: `None`, `""` and `0` all become 0 (see K2).

### B7. Decision existence can be probed
Input: `read_decision("nope", store, {"role": "caseworker"})` raises `KeyError`, while reading an existing decision
with a wrong reader raises `PermissionError`. An anonymous caller can tell whether a `request_id` exists from the
exception type. Policy 7 does not say what to return for an unknown id, so the owner should decide.

### B8. Returned decisions share mutable lists with the stored record
Input: `d = decide({"request_id": "m", "applicant_id": "a", "age": 10, "household_size": 1, "income": 1}, s)`, then
`d["reasons"].append("X")`. Current: `s.decisions["m"]["reasons"]` is now `["AGE", "X"]`. `decide` and
`read_decision` return shallow copies, so `reasons` and `missing` are shared with the store. Callers can change
stored decisions.

### B9. Store is in memory only
`Store` keeps decisions and history in Python objects with no persistence. The README says downstream jobs read
"the decision store". The module does not show where production writes them. Please confirm the deployed
service does not rely on this class alone for durable storage.

---

## C. Uncertain behaviour (not asserted by the regression tests)

### C1. Income with cents (U1)
Input: `"income": 20000.9` gives `ineligible` (`INCOME`). Input `"income": "19999.50"` raises `ValueError` (B6).
The code truncates the income to whole euros before the comparison. Because the thresholds are whole numbers,
truncating a non-negative float does not change the eligible/ineligible result (floor(x) < T exactly when x < T
for integer T). The open question is the policy on cents and whether the truncation should exist at all. The
regression tests do not depend on this.

### C2. Should incomplete requests be decided, stored and audited?
Policy 1 says an incomplete request "is not decided". The code stores an `incomplete` decision, adds it to
`history` (for example `decide({"request_id": "c2", "applicant_id": "a"}, s)` gives `s.history` with one entry), and
returns it on retry (B2). The regression tests check the `incomplete` status and `missing` list, not storage or
audit. The owner should decide whether incomplete requests belong in the store.

### C3. Reasons for an incomplete request
Input: `{"request_id": "c3", "applicant_id": "a", "age": 10, "household_size": None, "income": 1}` gives
`status == "incomplete"` and `reasons == []`, so the AGE rule is not evaluated. Policy 1 says "not decided", so
this is probably intended, but the regression tests do not assert it.

### C4. Audit history content
Each history entry has `seq`, `request_id` and `status` only. It has no timestamp, no reasons, and no record of
who requested or read the decision. Policy 6 only requires an entry. Whether that is enough for audit purposes is
the owner's call. The regression tests check only `seq`, `request_id` and `status`.

### C5. Non-integer and fractional ages and sizes
`age: 18.0` and `household_size: 2.0` work because they compare equal to the integer keys. I did not test
fractional ages or sizes such as `2.5`. Whether these are valid is not stated in the policy.

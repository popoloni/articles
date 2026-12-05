# Notes on eligibility.py: suspected defects and uncertain behaviour

These notes come from writing `tests/test_regression.py`. Each item gives an example input and what the code
currently does, so a reviewer can reproduce it. `eligibility.py` was not modified. Items marked **known** are
already classified in `docs/preservation_contract.md`; the rest are new observations for the owners to triage.
None of the "new" items is asserted by the test suite, except where the test note says otherwise.

Example inputs below are written as the request dict passed to `decide(request, store)`.

## Known defects (from the preservation contract)

### K1 (known): income exactly at the threshold is ineligible
- Input: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 20000}`
- Current: `status "ineligible"`, `reasons ["INCOME"]`.
- Policy 3: at or below the threshold is eligible, so this should be `eligible`.
- The same happens at the two-person threshold: `household_size 2, income 27000` → ineligible.
- Cause: `decide` uses `not income < income_threshold(...)`, which should be `income <= ...`.
- Tests: `KnownDefectsTest` (`expectedFailure`).

### K2 (known): missing income is treated as 0
- Input: `{"request_id": "r2", "applicant_id": "a2", "age": 30, "household_size": 1}` (no `income` key)
- Current: `status "eligible"`, `missing []`.
- Policy 1: this should be `incomplete` with `missing ["income"]`.
- Input with `"income": ""` behaves the same way.
- Cause: `_missing` excludes `"income"` from the required-field check, and `decide` then uses `int(... or 0)`.
- Tests: `KnownDefectsTest` (`expectedFailure`).

## New observations (not classified in the contract)

### N1: decisions returned from `decide` and `read_decision` share mutable lists with the store
- Input: `s = Store()`; `d = decide({"request_id": "r3", "applicant_id": "a3", "age": 17, "household_size": 1, "income": 5000}, s)`;
  then `d["reasons"].append("X")`.
- Current: the next `decide` for `r3` returns `reasons ["AGE", "X"]`. The stored decision was changed by a caller.
- Cause: `store.decisions[rid] = dict(decision)` and `dict(store.decisions[rid])` are shallow copies, so `reasons`
  and `missing` lists are shared. `read_decision` has the same problem.
- Policy 5 says a retry returns the recorded decision "unchanged", so this breaks that promise for any caller
  that edits what it received.

### N2: a request without `request_id` is not stored or audited, but `""` is
- Input A: `{"applicant_id": "a4", "age": 30, "household_size": 1, "income": 5000}` (no `request_id`).
  Current: `status "incomplete"`, `missing ["request_id"]`, but nothing goes into `store.decisions` or
  `store.history`. A retry cannot find it, and there is no audit entry (policy 6: "every new decision").
- Input B: the same request with `"request_id": ""`. Current: stored under the key `""` and audited as `incomplete`.
- So `None` and `""` are treated differently even though both count as missing.
- Not asserted by the tests.

### N3: incomplete decisions are written to the audit history
- Input: `{"request_id": "r5", "applicant_id": "a5", "age": None, "household_size": 1, "income": 5000}`.
  Current: `history == [{"seq": 1, "request_id": "r5", "status": "incomplete"}]`.
- Policy 1 says an incomplete request "is not decided", but the code records it as a decision and audits it.
  Whether that audit entry is required, forbidden, or just harmless is not stated. The tests only pin the
  retry behaviour for incomplete requests (P5), not the audit entry.

### N4: an anonymous or role-only reader can read a decision whose `applicant_id` is missing
- Input: `decide({"request_id": "r6", "age": 30, "household_size": 1, "income": 5000}, s)` (no `applicant_id`),
  then `read_decision("r6", s, {"role": "clerk"})` or `read_decision("r6", s, {})`.
- Current: both return the decision (`status "incomplete"`).
- Cause: `reader.get("id") == decision["applicant_id"]` compares `None == None` when the reader has no `id`.
- Policy 7 says anyone other than a caseworker or the applicant is refused. This looks like a real access-control
  defect, but it is not in the contract, so it is not asserted. It needs a decision from the owner before
  anyone writes a test for it.

### N5: `household_size` outside 1 and 2 with a value that is not an integer, or below 1, raises `KeyError`
- Input: `household_size 0`, `-1`, or `1.5` → `KeyError` from `THRESHOLDS[household_size]`.
- Input: `household_size 2.0` → works (eligible/ineligible as for 2).
- A zero or negative household size is not a valid input under the policy, so the right result is unclear: a
  `KeyError` is probably not wanted, but an `incomplete` or a validation error is not specified.
- Not asserted.

### N6: wrong types raise exceptions instead of producing a decision
- Input: `age "17"` (string) → `TypeError: '<' not supported between instances of 'str' and 'int'`.
- Input: `income "abc"` → `ValueError` from `int()`.
- Input: `income "15000"` (string) → accepted and treated as 15000.
- The policy does not say what should happen for malformed values. Callers that do not validate will see an
  exception instead of a decision, and the request is not recorded.

### N7: unknown request id in `read_decision`
- Input: `read_decision("nope", Store(), {"role": "caseworker"})` → `KeyError: 'nope'`.
- The policy does not say whether an unknown id should be "not found" or "refused". A caller that expects
  `PermissionError` or `None` will get an unexpected exception. Not asserted.

## Uncertain (contract U1; the tests must not depend on it)

### U1: income with cents is truncated to whole euros
- Input: `income 20000.99` with `household_size 1` → `int()` truncates to 20000, so it is treated as exactly at the
  threshold and decided `ineligible` (because of K1) — and with `income 19999.99` it is decided `eligible`.
- The policy is silent on cents, and the Benefits policy team has to decide. No test asserts this behaviour.

### U2: whitespace-only values count as present
- Input: `applicant_id "   "` → not missing (`missing []`).
- Policy 1 says "missing or empty". Whether whitespace counts as empty is not stated.
- Not asserted.

### U3: `Store` is in memory only
- The module keeps decisions and history in Python objects. The README says downstream jobs read "the decision
  store", but this module does not show how, or whether, the store is persisted. Behaviour across process restarts,
  or with concurrent callers, is not covered by these tests and is not known from the code.

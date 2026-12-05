# Notes on eligibility.py: suspected and uncertain behaviour

Written alongside `tests/test_regression.py`. Each item gives the behaviour, an example input,
and what the current code returns. The examples were run against the current `eligibility.py`.

Items marked **known defect** are already classified in `docs/preservation_contract.md` and are
covered by `expectedFailure` tests. They are repeated here only for completeness. The other
items are not covered by the policy or the contract, so the regression tests do not assert them.

## Known defects (from the preservation contract)

- **K1, income exactly at the threshold is refused.** Policy 3 says "at or below" is eligible.
  Example: `household_size=1, income=20000` gives `ineligible` with `["INCOME"]`.
  Same for household size 2 at 27000.
- **K2, missing or empty income is decided as 0.** Policy 1 says it is incomplete with
  `missing == ["income"]`. Example: `income` absent (or `None`, or `""`) gives `eligible`
  with `missing == []`. `_missing()` excludes `income` from its check.

## Uncertain: not asserted by the tests

1. **Income cents are truncated (U1).** `int(request.get("income") or 0)` drops the cents
   before the comparison. Example: `household_size=1, income=19999.99` gives `eligible`.
   The policy is silent, so the Benefits policy team has to decide the rule.

2. **Household size 0 or below crashes.** `income_threshold` looks up `THRESHOLDS` directly.
   Example: `household_size=0` raises `KeyError: 0`, and `household_size=-1` raises
   `KeyError: -1`. Nothing is recorded, so the request is lost without a decision. The
   policy does not say what to return, but it should probably be `incomplete` or a
   validation error, not an exception.

3. **Wrong types can crash or pass silently.**
   - `age="17"` raises `TypeError` at the comparison with 18.
   - `income="15k"` raises `ValueError` from `int()`.
   - `income="15000"` is accepted, because `int()` parses it.
   - `income=-5000` gives `eligible`. There is no check for negative income.

4. **An incomplete request is stored, and a retry returns the incomplete result.** Policy 1
   says an incomplete request "is not decided", but `decide` records it under its
   `request_id` and appends it to the history. Example: first call with `age` missing and
   `request_id="R3"` gives `incomplete` with `missing == ["age"]`. A second call with the
   same `request_id` and `age=40` still returns `incomplete`. Under policy 5 the retry
   should get the recorded result, but a caseworker may expect a retry to decide the request
   once the data is complete. This needs a policy decision.

5. **A request with no `request_id` is never recorded.** Example: two identical calls with
   `request_id` absent both return `incomplete` with `missing == ["request_id"]`, and
   `store.history` stays empty. Policy 6 says every new decision goes into the audit history,
   and policy 5 says a retry should return the recorded decision. Neither can apply here.
   Whether an incomplete decision counts as a "decision" for policy 6 is unclear.

6. **Access check treats two missing ids as equal (probable defect).** `read_decision` grants
   access when `reader.get("id") == decision["applicant_id"]`. If both are `None`, access is
   granted. Example: `decide({"request_id": "R9", "age": 30, "household_size": 1,
   "income": 1}, store)` stores a decision with `applicant_id=None`. Then
   `read_decision("R9", store, {})` returns the decision. Policy 7 says "anyone else is
   refused", so this is probably wrong. It is not covered by the contract, so no test asserts
   it either way.

7. **Unknown request id raises `KeyError`.** Example: `read_decision("nope", store,
   {"role": "caseworker"})` raises `KeyError: 'nope'`. Policy 7 does not say what should
   happen for a missing decision. A `KeyError` is not a refusal, and a caller may not handle
   it.

8. **Returned decisions share lists with the stored record.** `decide` and `read_decision`
   return shallow copies (`dict(...)`), so the `reasons` and `missing` lists are shared with
   the stored decision. Example: `d = decide(req_with_age_17, store)`, then
   `d["reasons"].append("X")`. A later `decide(same request_id, store)` returns
   `reasons == ["AGE", "X"]`. A caller that changes a returned decision silently changes the
   recorded one, which would break the "unchanged" rule in policy 5. A deep copy would fix it,
   but this is a behaviour change, so it is listed here and not fixed.

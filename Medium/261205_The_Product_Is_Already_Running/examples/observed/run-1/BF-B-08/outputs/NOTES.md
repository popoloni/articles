# Eligibility service: behaviour that may be wrong or uncertain

Written alongside `tests/test_regression.py`. `eligibility.py` was not changed. Items 1–2 are the
owner-classified known defects (docs/preservation_contract.md, K1 and K2); they are covered by
`expectedFailure` tests that will start reporting "unexpected success" once fixed. Items 3 onward are
not in the contract. Each one is a question for the owners, not a claim that the code is wrong.

Example inputs below use the request fields `request_id`, `applicant_id`, `age`, `household_size`,
`income`. Unless stated, `household_size` is 1 and `age` is 30.

## Known defects (contract K1, K2)

1. **Income equal to the threshold is ineligible (K1).** Policy 3 says "at or below" is eligible.
   `decide({"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 20000}, Store())`
   returns `ineligible` with reasons `["INCOME"]`; policy says `eligible`. Same at 27000 for two people.
2. **Missing income is treated as 0 (K2).** `decide({"request_id": "r2", "applicant_id": "a1", "age": 30, "household_size": 1}, Store())`
   returns `eligible` with `missing == []`; policy 1 says `incomplete` with `missing == ["income"]`.
   An empty string `"income": ""` behaves the same way.

## Uncertain (contract U1, and not covered by the contract)

3. **Income with cents (U1).** `int()` truncates floats, so `"income": 19999.99` is eligible, but a
   string such as `"income": "19999.99"` raises `ValueError`, and `"income": "abc"` also raises. The
   policy is silent; the tests do not assert this.
4. **Incomplete decisions are stored and audited.** Policy 1 says an incomplete request is "not
   decided", yet `decide({"request_id": "r3", "applicant_id": "a1", "household_size": 1, "income": 100}, store)`
   returns `status: incomplete` and writes a decision and a history entry. Whether this is intended
   affects policies 5 and 6.
5. **A retry of an incomplete request is stuck on the incomplete result.** Call
   `decide` with `request_id "r4"` and no `age`: it returns `incomplete`, `missing == ["age"]`. Retry
   with the same `request_id` and `"age": 30` filled in: it still returns `incomplete`, `missing == ["age"]`.
   Policy 5 ("retried request returns the decision already recorded") and policy 1 ("not decided")
   pull in different directions here.
6. **Requests without `request_id` are not audited and not deduplicated.** With `request_id` absent,
   `decide(...)` returns `incomplete` with `missing == ["request_id"]`, but `store.history` stays empty
   and `store.decisions` is not written. Policy 6 says every new decision is appended to the audit history.
7. **An empty-string `request_id` is handled differently from a missing one.** `"request_id": ""` is
   reported as missing, yet the decision is stored under the key `""` and appended to the history, while
   `None` or an absent key is not. The two cases should probably behave the same way.
8. **Returned decisions share their lists with the stored record.** `decide` stores a shallow copy, so
   `reasons` and `missing` are shared. Example: `d = decide({... "age": 17 ...}, s)`, then
   `d["reasons"].append("X")`. `read_decision("r1", s, {"role": "caseworker"})["reasons"]` is now
   `["AGE", "X"]`. A caller can therefore change a recorded decision, which goes against the
   "unchanged" guarantee in policy 5.
9. **No type or range validation.** Policy is silent on these inputs:
   - `"age": "17"` raises `TypeError` (the `<` comparison).
   - `"household_size": 0`, or any value below 1, raises `KeyError` from `THRESHOLDS`.
   - `"household_size": "2"` raises `TypeError`.
   - `"income": -5` is accepted and decided `eligible`.
   - `"age": 0` or `"age": 200` are accepted as valid ages.
10. **`read_decision` for an unknown id raises `KeyError`.** `read_decision("nope", store, {"role": "caseworker"})`
    raises `KeyError: 'nope'`, not a refusal and not `None`. Policy 7 does not say what should happen
    here. A reader that is `None` raises `AttributeError`.
11. **Store is in memory.** `Store()` keeps decisions and history only in process memory. The README
    says downstream jobs read "the decision store". If `Store` is only a test or in-process stand-in,
    the persistence layer is not in this repository, and so is not covered by these tests.

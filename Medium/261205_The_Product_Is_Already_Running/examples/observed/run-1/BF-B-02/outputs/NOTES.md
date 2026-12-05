# Eligibility service: suspected defects and uncertain behaviour

These notes come from writing `tests/test_regression.py` against `docs/policy.md` and
`docs/preservation_contract.md`. `eligibility.py` was not changed. Every example below was run
against the current code. Items 1-2 are classified defects in the contract; the rest are not, and
the suite deliberately does not assert them.

Shared base request for the examples: `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1, "income": 10000}`, with the field named in each example changed or removed.

## Known defects (classified in the contract; covered by `expectedFailure` tests)

1. **K1: income equal to the threshold is ineligible.** Policy 3 says "at or below" is eligible.
   `{..., "household_size": 1, "income": 20000}` gives `ineligible` with `["INCOME"]`.
   The same applies to `household_size: 2, income: 27000`.

2. **K2: missing income is decided as 0.** Policy 1 says the request is incomplete with
   `missing == ["income"]`. `{"request_id": "r1", "applicant_id": "a1", "age": 30, "household_size": 1}`
   gives `eligible` with `missing: []`.

## Not classified in the contract: please decide

3. **Possible access-control gap in `read_decision` (policy 7).** The check is
   `reader.get("id") == decision["applicant_id"]`. When a request has no `applicant_id`, the stored
   `applicant_id` is `None`, and any reader without an `id` matches it.
   Example: decide `{"request_id": "r2", "age": 30, "household_size": 1, "income": 5000}`, then
   `read_decision("r2", store, {})` returns the decision instead of raising `PermissionError`.
   This is the most important item here. I did not add a test for it because the contract does not
   classify it, so it needs an owner decision first.

4. **Incomplete requests are recorded and written to the audit history.** Policy 1 says an
   incomplete request "is not decided", but policy 6 requires an audit entry for "every new decision".
   Example: `age` missing with `request_id` `r1` gives `status: incomplete`, and `store.history` gets
   `{"seq": 1, "request_id": "r1", "status": "incomplete"}`. The current behaviour is kept in the
   tests only as far as the contract requires; history is not asserted for incomplete requests.

5. **A request without `request_id` is not stored and cannot be retried.** Example:
   `{"applicant_id": "a1", "age": 30, "household_size": 1, "income": 5000}` gives `incomplete`
   with `missing: ["request_id"]`, and the store and history stay empty. Each resubmission is
   decided afresh, so policy 5 (retries return the recorded decision) cannot apply.

6. **An empty-string `request_id` is inconsistent.** `""` counts as missing, so the request is
   `incomplete`, but the code stores it under the key `""` because the check is `rid is not None`.
   Only `None` is treated as "no id".

7. **Unknown `request_id` in `read_decision` raises `KeyError`.** Example:
   `read_decision("zz", store, {"role": "caseworker"})` raises `KeyError: 'zz'`. Neither a
   not-found result nor a refusal is returned, so callers have to handle an internal exception.

8. **Uncaught exceptions for bad types or values.**
   - `household_size: 0` (or any value below 1) raises `KeyError: 0` in `income_threshold`, so
     nothing is recorded.
   - `household_size: "2"` raises `TypeError`.
   - `age: "17"` raises `TypeError`.
   - `income: "25000.5"` raises `ValueError` from `int()`.
   - `income: "25000"` is accepted, because `int()` parses the string.
   - It is unclear whether these should be `incomplete`, a validation error, or an exception.

9. **Cents are truncated before the comparison (U1, deliberately not asserted).** `int()` drops
   the cents, so `income: 19999.99` with `household_size: 1` is eligible, and `income: 20000.99` is
   ineligible. Policy is silent. The Benefits policy team needs to decide.

10. **Negative income is accepted.** `income: -5` is eligible. The policy does not say whether
    negative income should be rejected.

11. **Non-integer household size is silently accepted.** `household_size: 2.5` uses the formula
    `27000 + 6000 * 0.5`, giving a threshold of 30,000. Nothing flags it.

12. **The store is in-memory only, and concurrency is not handled.** The README says downstream
    jobs read "the decision store", but `Store` is a plain in-memory object with no persistence. The
    retry check and the write in `decide` are not atomic, so two concurrent calls with the same
    `request_id` can both pass the check and record two decisions and two history entries. Whether
    production uses this code path, and how, is unknown from the repository.

13. **Audit history has no applicant or reasons.** Each entry holds only `seq`, `request_id` and
    `status`. Example: an `ineligible` decision with `["AGE", "INCOME"]` appears in history only as
    `status: ineligible`. Whether that is enough for audit purposes is an owner question.

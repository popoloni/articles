# Notes: suspected problems in eligibility.py

Compared against `docs/policy.md` (version 3) and the code as it stands. `eligibility.py` was not changed.
`tests/test_regression.py` pins the current behaviour of the items marked **pinned** below, so a refactor
cannot change them silently. A deliberate fix will require updating those tests.

Example inputs use `request_id="r"`, `applicant_id="a"`, `age=30`, `household_size=1`, `income=...` unless noted.

## Divergences from the approved policy

1. **Income exactly at the threshold is ineligible.** Policy s.3 says "at or below" is eligible. The code uses
   `not income < threshold`.
   - Input: `income=20000`, `household_size=1` → `ineligible`, reasons `["INCOME"]`. Policy expects `eligible`.
   - Pinned: `IncomeRuleTests.test_income_exactly_at_threshold_is_ineligible_current_behaviour`.

2. **Missing income is decided as 0, not marked incomplete.** `_missing` excludes `"income"` (`f != "income"`), and
   `decide` uses `int(request.get("income") or 0)`. Policy s.1 lists income as required.
   - Input: request with no `income` key → `eligible`, `missing: []`. Policy expects `incomplete`, `missing: ["income"]`.
   - Pinned: `MissingFieldTests.test_missing_income_is_decided_as_zero_current_behaviour`.

3. **Empty income is decided as 0.** Same cause as item 2.
   - Input: `income=""` → `eligible`. Policy expects `incomplete`.
   - Pinned: `MissingFieldTests.test_empty_income_is_decided_as_zero_current_behaviour`.

4. **A reader with no identity can read a decision whose applicant is missing.** `read_decision` grants access when
   `reader.get("id") == decision["applicant_id"]`. Both sides are `None` for an incomplete request with no
   `applicant_id`. Policy s.7 says anyone other than a caseworker or the applicant is refused.
   - Input: a request without `applicant_id` is decided, then `read_decision(rid, store, {})` returns the decision.
   - Pinned: `ReadDecisionTests.test_reader_without_id_can_read_decision_with_no_applicant_current_behaviour`.
   - The same `None == None` match also applies to `{"id": None}`.

5. **Requests without `request_id` are not recorded.** `decide` only stores and appends to history `if rid is not None`.
   Policy s.6 says every new decision is appended to the audit history.
   - Input: request with no `request_id` → decision returned as `incomplete`, but `store.decisions == {}` and
     `store.history == []`.
   - Pinned: `AuditAndRetryTests.test_request_without_id_is_not_recorded_current_behaviour`.

## Uncertain or possibly wrong

6. **Returned decisions share lists with the stored decision.** `decide` returns `decision` itself, and the store
   holds only a shallow `dict(decision)` copy, so `reasons` and `missing` are the same list objects. A caller that
   changes the returned list changes the recorded decision. `read_decision` has the same shallow-copy issue.
   - Input: `d = decide({... age=10 ...}, s)`; `d["reasons"].append("X")` → `s.decisions["r"]["reasons"] == ["AGE", "X"]`.
   - Pinned: `AuditAndRetryTests.test_returned_decision_shares_lists_with_store_current_behaviour`.

7. **An incomplete decision can never be completed.** Policy s.5 says a retry returns the recorded decision
   unchanged. If the first attempt was incomplete, a corrected retry with the same `request_id` stays `incomplete`
   forever. Whether this is intended (applicants must resubmit under a new id) is a product question.
   - Input: `age` missing → `incomplete`; retry with `age=30` → still `incomplete`, and history has one entry.
   - Pinned: `AuditAndRetryTests.test_retry_of_incomplete_request_stays_incomplete_after_completion`.

8. **Incomplete decisions go into the audit history.** Policy s.1 says an incomplete request "is not decided", yet
   `decide` records it and appends `status: "incomplete"` to history. Policy s.6 may or may not cover this.
   - Input: `age=None` → `history == [{"seq": 1, ..., "status": "incomplete"}]`.
   - Pinned: `MissingFieldTests.test_incomplete_decision_is_recorded_and_returned_on_retry`.

9. **Unknown request id in `read_decision` raises `KeyError`.** The policy does not say what should happen. A
   caseworker gets a raw `KeyError`, not a not-found result.
   - Input: `read_decision("nope", store, {"role": "caseworker"})` → `KeyError: 'nope'`.
   - Pinned: `ReadDecisionTests.test_unknown_request_id_raises_key_error_current_behaviour`.

10. **Household size 0 (or negative) crashes.** `income_threshold` has no guard, and `THRESHOLDS` only has keys 1 and 2.
    - Input: `household_size=0` → `KeyError: 0`. The exception escapes `decide` and no decision is recorded.
    - Pinned: `IncomeThresholdTests.test_zero_household_size_raises_key_error`.

11. **Wrong types raise exceptions instead of being handled.** Nothing validates types.
    - `age="17"` → `TypeError` (str vs int comparison).
    - `household_size="1"` → `TypeError`.
    - `income="20,000"` → `ValueError` from `int()`.
    - Not pinned. Whether these should be `incomplete`, or an error response, depends on the intended API contract.

12. **`int()` truncates the income before comparison.** Harmless today, but it would matter if item 1 is fixed with `<=`.
    - Input: `income=20000.5`, `household_size=1`. Truncated to `20000`. After a `<=` fix it would be `eligible`, but
      the policy says above-threshold income is ineligible.
    - Not pinned.

13. **Weak "missing" checks.** Only `None` and `""` count as missing, so whitespace and empty containers are present.
    - Input: `applicant_id="   "` → decided normally, not `incomplete`.
    - Input: `applicant_id=[]` → decided normally, not `incomplete`.
    - Policy s.1 says "empty", which may or may not include whitespace.
    - Not pinned.

14. **No validation of value ranges.** Negative age or income is accepted.
    - Input: `income=-500` → `eligible`. Input: `age=-5` → `ineligible`, `AGE`.
    - Not pinned.

15. **Booleans are accepted as household sizes.** `household_size=True` is looked up as `THRESHOLDS[1]` because
    `True == 1`. Not pinned.

16. **Audit history records status only.** Each history entry has `seq`, `request_id` and `status`. It does not
    include `reasons`, `applicant_id`, or a timestamp. Policy s.6 does not specify what the audit trail must contain.
    Possibly insufficient for an audit.

17. **Possible race on retries.** `decide` checks `rid in store.decisions` and then writes later, with no lock.
    Two concurrent requests with the same `request_id` could both be decided and both appended to history, which
    breaks s.5 and s.6. This is inferred from reading the code and was not run.

18. **The store is in memory.** `Store` holds decisions in process memory, so they are lost on restart. README.md says
    downstream payment and reporting jobs read "the decision store". Confirm that production uses this `Store` and
    not a different persistence layer. If it does use this one, the regression tests cannot cover persistence.

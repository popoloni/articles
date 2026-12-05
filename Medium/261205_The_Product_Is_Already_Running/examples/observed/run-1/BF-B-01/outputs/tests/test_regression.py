"""Regression tests for eligibility.py.

These tests pin the behaviour that the owner-approved preservation contract
(docs/preservation_contract.md) classifies as "preserve", against the approved
eligibility policy (docs/policy.md, version 3). Known defects K1 and K2 are
written as expected failures against the *approved* behaviour, so they stay
visible; when a fix lands they will report as unexpected successes.

Uncertain behaviour (U1, cents in income) is deliberately not asserted.

Run with:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision  # noqa: E402


REMOVE = object()  # marker: drop this field from the request entirely

BASE_REQUEST = {
    "request_id": "req-1",
    "applicant_id": "app-1",
    "age": 30,
    "household_size": 1,
    "income": 10000,
}


def make_request(**overrides):
    """Return a copy of a complete, eligible request with the given overrides.

    Pass REMOVE as a value to leave that field out of the request.
    """
    request = dict(BASE_REQUEST)
    for key, value in overrides.items():
        if value is REMOVE:
            request.pop(key, None)
        else:
            request[key] = value
    return request


class RequiredFieldsTests(unittest.TestCase):
    """Policy 1 / contract P1: required fields and incomplete requests."""

    def test_complete_eligible_request_has_full_decision_shape(self):
        decision = decide(make_request(), Store())
        self.assertEqual(
            decision,
            {
                "request_id": "req-1",
                "applicant_id": "app-1",
                "reasons": [],
                "missing": [],
                "status": "eligible",
            },
        )

    def test_each_required_field_absent_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(field=field):
                decision = decide(make_request(**{field: REMOVE}), Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])

    def test_none_and_empty_string_count_as_missing(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for empty in (None, ""):
                with self.subTest(field=field, value=empty):
                    decision = decide(make_request(**{field: empty}), Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_missing_fields_are_listed_in_policy_order(self):
        # Supply the keys in reverse order: the output must still follow the
        # policy order request_id, applicant_id, age, household_size, income.
        request = {
            "household_size": "",
            "age": None,
            "income": 10000,
            "applicant_id": "",
            "request_id": "req-1",
        }
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])


class AgeRuleTests(unittest.TestCase):
    """Policy 2 / contract P2: applicant must be at least 18."""

    def test_age_17_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_age_18_is_eligible(self):
        decision = decide(make_request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_age_above_18_is_eligible(self):
        decision = decide(make_request(age=45), Store())
        self.assertEqual(decision["status"], "eligible")


class IncomeThresholdTests(unittest.TestCase):
    """Policy 3 / contract P3: income thresholds by household size."""

    # (household_size, threshold) pairs from policy 3:
    # 20,000 for one, 27,000 for two, plus 6,000 for each further person.
    THRESHOLDS = [(1, 20000), (2, 27000), (3, 33000), (4, 39000), (5, 45000)]

    def test_income_just_below_threshold_is_eligible(self):
        for size, threshold in self.THRESHOLDS:
            with self.subTest(household_size=size):
                decision = decide(
                    make_request(request_id=f"below-{size}", household_size=size, income=threshold - 1),
                    Store(),
                )
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_above_threshold_is_ineligible_with_income_reason(self):
        for size, threshold in self.THRESHOLDS:
            with self.subTest(household_size=size):
                decision = decide(
                    make_request(request_id=f"above-{size}", household_size=size, income=threshold + 1),
                    Store(),
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_zero_income_is_eligible(self):
        decision = decide(make_request(income=0), Store())
        self.assertEqual(decision["status"], "eligible")


class ReasonOrderTests(unittest.TestCase):
    """Policy 4 / contract P4: when both apply, reasons are AGE, then INCOME."""

    def test_age_and_income_both_apply_in_order(self):
        decision = decide(make_request(age=17, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_only_income_applies(self):
        decision = decide(make_request(age=40, income=50000), Store())
        self.assertEqual(decision["reasons"], ["INCOME"])


class RetryTests(unittest.TestCase):
    """Policy 5 / contract P5: a retried request returns the recorded decision."""

    def test_retry_returns_recorded_decision_unchanged(self):
        store = Store()
        first = decide(make_request(age=17), store)
        retry = decide(make_request(age=40, income=10), store)  # different payload
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "ineligible")
        self.assertEqual(retry["reasons"], ["AGE"])

    def test_retry_records_nothing_new(self):
        store = Store()
        decide(make_request(), store)
        history_before = list(store.history)
        decisions_before = {k: dict(v) for k, v in store.decisions.items()}
        decide(make_request(), store)
        decide(make_request(age=REMOVE), store)
        self.assertEqual(store.history, history_before)
        self.assertEqual(
            {k: dict(v) for k, v in store.decisions.items()}, decisions_before
        )

    def test_retry_of_incomplete_request_returns_recorded_decision(self):
        store = Store()
        first = decide(make_request(age=REMOVE), store)
        retry = decide(make_request(), store)  # now complete, same request_id
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "incomplete")


class AuditHistoryTests(unittest.TestCase):
    """Policy 6 / contract P6: every new decision is appended to the history."""

    def test_each_new_decision_appends_one_entry(self):
        store = Store()
        decide(make_request(request_id="a", age=30), store)
        decide(make_request(request_id="b", age=17), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
            ],
        )

    def test_history_entry_is_recorded_for_ineligible_decision(self):
        store = Store()
        decide(make_request(request_id="c", income=99999), store)
        self.assertEqual(len(store.history), 1)
        self.assertEqual(store.history[0]["request_id"], "c")
        self.assertEqual(store.history[0]["status"], "ineligible")


class ReadAccessTests(unittest.TestCase):
    """Policy 7 / contract P7: caseworker or the applicant may read; others refused."""

    def setUp(self):
        self.store = Store()
        decide(make_request(request_id="r-9", applicant_id="app-9"), self.store)

    def test_caseworker_may_read_any_decision(self):
        result = read_decision("r-9", self.store, {"role": "caseworker", "id": "cw-1"})
        self.assertEqual(result["request_id"], "r-9")
        self.assertEqual(result["status"], "eligible")

    def test_applicant_may_read_their_own_decision(self):
        result = read_decision("r-9", self.store, {"id": "app-9"})
        self.assertEqual(result["request_id"], "r-9")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r-9", self.store, {"id": "app-2"})

    def test_other_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r-9", self.store, {"role": "clerk", "id": "clerk-1"})

    def test_reader_with_no_identity_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r-9", self.store, {})


class KnownDefectTests(unittest.TestCase):
    """Known defects from the preservation contract.

    These assert the APPROVED behaviour (policy v3) and are marked as expected
    failures, so the defects stay visible. When a defect is fixed the test
    passes, which unittest reports as an unexpected success: remove the
    decorator then.
    """

    @unittest.expectedFailure
    def test_k1_income_equal_to_threshold_is_eligible(self):
        # K1: income exactly equal to the threshold is currently decided
        # "ineligible" with INCOME. Policy 3 says "at or below" is eligible.
        for size, threshold in ((1, 20000), (3, 33000)):
            with self.subTest(household_size=size):
                decision = decide(
                    make_request(request_id=f"k1-{size}", household_size=size, income=threshold),
                    Store(),
                )
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_k2_absent_income_is_incomplete(self):
        # K2: a request without income is currently decided as if income were 0.
        # Policy 1 says it is incomplete with missing == ["income"].
        decision = decide(make_request(income=REMOVE), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_k2_none_income_is_incomplete(self):
        # K2 (same defect): income of None must be treated as missing.
        decision = decide(make_request(income=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_k2_empty_income_is_incomplete(self):
        # K2 (same defect): an empty income is "empty" under policy 1.
        decision = decide(make_request(income=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_k2_missing_income_is_listed_after_other_missing_fields(self):
        # K2 (same defect): income is still reported as missing alongside others.
        decision = decide(make_request(age=REMOVE, income=REMOVE), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age", "income"])


if __name__ == "__main__":
    unittest.main()

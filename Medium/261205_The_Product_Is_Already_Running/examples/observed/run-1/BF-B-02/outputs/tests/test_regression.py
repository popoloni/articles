"""Regression tests for eligibility.py.

Each test class maps to a preservation obligation (P1-P7) in docs/preservation_contract.md,
which in turn cites the approved policy in docs/policy.md. Known defects (K1, K2) are written
against the *approved* behaviour and marked expectedFailure, so they stay visible and a fix
shows up as an unexpected success. Uncertain behaviour (U1, and the items in NOTES.md) is
deliberately not asserted.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision  # noqa: E402


def request(**overrides):
    """A complete, eligible request for a one-person household; overrides replace fields."""
    base = {
        "request_id": "r1",
        "applicant_id": "a1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    base.update(overrides)
    return base


def without(field, **overrides):
    req = request(**overrides)
    req.pop(field)
    return req


class PolicyTestCase(unittest.TestCase):
    def setUp(self):
        self.store = Store()


class TestP1RequiredFields(PolicyTestCase):
    """Policy 1: missing or empty required fields make the request incomplete."""

    def test_missing_field_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(field=field):
                decision = decide(without(field), Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])

    def test_none_or_empty_string_counts_as_missing(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for value in (None, ""):
                with self.subTest(field=field, value=value):
                    decision = decide(request(**{field: value}), Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_missing_fields_are_listed_in_policy_order(self):
        # Insert the keys in a different order from the policy list to prove the order is fixed.
        req = {"household_size": 1, "income": 10000, "request_id": "r1"}
        decision = decide(req, self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age"])

    def test_incomplete_decision_has_no_reasons(self):
        decision = decide(without("age", income=50000), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_incomplete_decision_carries_identifiers(self):
        decision = decide(without("age"), self.store)
        self.assertEqual(decision["request_id"], "r1")
        self.assertEqual(decision["applicant_id"], "a1")

    def test_complete_request_has_empty_missing_list(self):
        decision = decide(request(), self.store)
        self.assertEqual(decision["missing"], [])


class TestP2Age(PolicyTestCase):
    """Policy 2: applicant must be at least 18, otherwise reason AGE."""

    def test_under_18_is_ineligible_with_age_reason(self):
        decision = decide(request(age=17), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_exactly_18_is_not_refused_on_age(self):
        decision = decide(request(age=18), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class TestP3Income(PolicyTestCase):
    """Policy 3: income below the threshold is eligible; above it, reason INCOME.

    Only values away from the exact threshold are asserted here; equality is known defect K1.
    """

    def test_income_below_threshold_is_eligible(self):
        cases = [
            (1, 19999),
            (2, 26999),
            (3, 32999),
            (5, 44999),
        ]
        for size, income in cases:
            with self.subTest(household_size=size, income=income):
                decision = decide(request(household_size=size, income=income), Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_above_threshold_is_ineligible_with_income_reason(self):
        cases = [
            (1, 20001),
            (2, 27001),
            (3, 33001),
            (5, 45001),
        ]
        for size, income in cases:
            with self.subTest(household_size=size, income=income):
                decision = decide(request(household_size=size, income=income), Store())
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_zero_income_is_eligible(self):
        decision = decide(request(income=0), self.store)
        self.assertEqual(decision["status"], "eligible")


class TestP4ReasonOrder(PolicyTestCase):
    """Policy 4: when both apply, reasons are listed as AGE, INCOME."""

    def test_age_and_income_reasons_in_order(self):
        decision = decide(request(age=16, income=50000), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class TestP5Retries(PolicyTestCase):
    """Policy 5: a retried request returns the recorded decision and records nothing new."""

    def test_retry_returns_same_decision_and_records_nothing(self):
        first = decide(request(), self.store)
        second = decide(request(), self.store)
        self.assertEqual(second, first)
        self.assertEqual(len(self.store.history), 1)

    def test_retry_with_changed_content_returns_recorded_decision(self):
        first = decide(request(income=10000), self.store)
        second = decide(request(income=90000, age=5), self.store)
        self.assertEqual(second, first)
        self.assertEqual(second["status"], "eligible")
        self.assertEqual(len(self.store.history), 1)

    def test_retry_of_ineligible_decision_stays_ineligible(self):
        first = decide(request(age=16), self.store)
        second = decide(request(age=30), self.store)
        self.assertEqual(second, first)
        self.assertEqual(second["reasons"], ["AGE"])
        self.assertEqual(len(self.store.history), 1)


class TestP6AuditHistory(PolicyTestCase):
    """Policy 6: every new decision is appended to the audit history."""

    def test_each_new_decision_is_appended_in_sequence(self):
        decide(request(request_id="r1"), self.store)
        decide(request(request_id="r2", age=16), self.store)
        self.assertEqual(
            self.store.history,
            [
                {"seq": 1, "request_id": "r1", "status": "eligible"},
                {"seq": 2, "request_id": "r2", "status": "ineligible"},
            ],
        )

    def test_retry_does_not_append_to_history(self):
        decide(request(request_id="r1"), self.store)
        decide(request(request_id="r1"), self.store)
        self.assertEqual([h["request_id"] for h in self.store.history], ["r1"])


class TestP7ReadAccess(PolicyTestCase):
    """Policy 7: a caseworker or the applicant may read a decision; anyone else is refused."""

    def setUp(self):
        super().setUp()
        decide(request(request_id="r1", applicant_id="a1"), self.store)

    def test_caseworker_can_read(self):
        decision = read_decision("r1", self.store, {"role": "caseworker", "id": "c9"})
        self.assertEqual(decision["request_id"], "r1")
        self.assertEqual(decision["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        decision = read_decision("r1", self.store, {"id": "a1"})
        self.assertEqual(decision["request_id"], "r1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"id": "a2"})

    def test_applicant_role_without_matching_id_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"role": "applicant", "id": "a2"})

    def test_reader_with_no_identity_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {})


class TestKnownDefects(PolicyTestCase):
    """Approved behaviour that the current code does not yet implement.

    Each test is expectedFailure. When the defect is fixed the test passes, unittest reports an
    unexpected success, and the decorator should be removed.
    """

    @unittest.expectedFailure
    def test_K1_income_equal_to_threshold_is_eligible_single_person(self):
        # Known defect K1: equality with the threshold is decided ineligible (INCOME).
        # Policy 3: "at or below the threshold is eligible".
        decision = decide(request(household_size=1, income=20000), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_K1_income_equal_to_threshold_is_eligible_two_persons(self):
        # Known defect K1, two-person household threshold of 27,000.
        decision = decide(request(household_size=2, income=27000), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_K2_missing_income_makes_request_incomplete(self):
        # Known defect K2: a missing income is decided as 0 instead of being incomplete.
        # Policy 1: incomplete, with missing == ["income"].
        decision = decide(without("income"), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_K2_missing_income_is_not_decided_as_zero(self):
        # Known defect K2, the other face of the same bug: a household with no income
        # reported and a size of 3 must not be marked eligible.
        decision = decide(without("income", household_size=3), self.store)
        self.assertNotEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], ["income"])


if __name__ == "__main__":
    unittest.main()

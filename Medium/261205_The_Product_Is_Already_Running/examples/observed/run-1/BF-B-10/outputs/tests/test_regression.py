"""Regression tests for eligibility.py.

These tests pin the current production behaviour as classified in docs/preservation_contract.md
(policy v3 in docs/policy.md). Known defects are tested against the approved behaviour and marked
expectedFailure, so they stay visible and a fix shows up as an unexpected success.
Uncertain behaviour is deliberately not asserted. Standard library only.

Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402


def make_request(**overrides):
    """A complete request that is eligible by default. Override fields to vary one aspect."""
    base = {
        "request_id": "r-1",
        "applicant_id": "applicant-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    base.update(overrides)
    return base


def make_request_without(field, **overrides):
    request = make_request(**overrides)
    del request[field]
    return request


class RequiredFieldsTest(unittest.TestCase):
    """Policy 1 (preserve P1, except K2 which is covered in KnownDefectsTest)."""

    def test_complete_request_is_decided(self):
        store = eligibility.Store()
        decision = eligibility.decide(make_request(), store)
        self.assertIn(decision["status"], ("eligible", "ineligible"))
        self.assertEqual(decision["missing"], [])

    def test_missing_field_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(field=field):
                store = eligibility.Store()
                decision = eligibility.decide(make_request_without(field), store)
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])
                self.assertEqual(decision["reasons"], [])

    def test_none_or_empty_value_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for empty in (None, ""):
                with self.subTest(field=field, value=empty):
                    store = eligibility.Store()
                    decision = eligibility.decide(make_request(**{field: empty}), store)
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_missing_fields_are_listed_in_policy_order(self):
        store = eligibility.Store()
        request = make_request(applicant_id="", age=None)
        del request["household_size"]
        decision = eligibility.decide(request, store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_request_is_not_evaluated_for_eligibility(self):
        store = eligibility.Store()
        decision = eligibility.decide(make_request(age=None, income=10**9), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])


class AgeRuleTest(unittest.TestCase):
    """Policy 2 (preserve P2)."""

    def test_applicant_under_18_is_ineligible_with_age_reason(self):
        store = eligibility.Store()
        decision = eligibility.decide(make_request(age=17), store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_applicant_of_exactly_18_passes_age_rule(self):
        store = eligibility.Store()
        decision = eligibility.decide(make_request(age=18), store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class IncomeRuleTest(unittest.TestCase):
    """Policy 3 (preserve P3). Boundary cases at exactly the threshold are in KnownDefectsTest (K1)."""

    def test_thresholds_by_household_size(self):
        # (household size, income just below threshold, income just above threshold)
        cases = [
            (1, 19999, 20001),
            (2, 26999, 27001),
            (3, 32999, 33001),
            (4, 38999, 39001),
            (5, 44999, 45001),
        ]
        for size, below, above in cases:
            with self.subTest(household_size=size, income=below):
                decision = eligibility.decide(
                    make_request(household_size=size, income=below), eligibility.Store()
                )
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])
            with self.subTest(household_size=size, income=above):
                decision = eligibility.decide(
                    make_request(household_size=size, income=above), eligibility.Store()
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_zero_income_is_eligible(self):
        decision = eligibility.decide(make_request(income=0), eligibility.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class ReasonOrderTest(unittest.TestCase):
    """Policy 4 (preserve P4)."""

    def test_age_and_income_reasons_are_listed_in_order(self):
        decision = eligibility.decide(make_request(age=17, income=50000), eligibility.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class RetryTest(unittest.TestCase):
    """Policy 5 (preserve P5)."""

    def test_retry_returns_recorded_decision_unchanged_and_records_nothing(self):
        store = eligibility.Store()
        first = eligibility.decide(make_request(income=10000), store)
        history_before = list(store.history)

        # Same request_id, different content: the recorded decision must be returned.
        second = eligibility.decide(make_request(income=50000, age=17), store)

        self.assertEqual(second, first)
        self.assertEqual(second["status"], "eligible")
        self.assertEqual(store.history, history_before)
        self.assertEqual(len(store.history), 1)

    def test_retry_of_incomplete_request_stays_incomplete(self):
        store = eligibility.Store()
        first = eligibility.decide(make_request(age=None), store)
        second = eligibility.decide(make_request(age=30), store)
        self.assertEqual(second, first)
        self.assertEqual(second["status"], "incomplete")
        self.assertEqual(second["missing"], ["age"])
        self.assertEqual(len(store.history), 1)


class AuditHistoryTest(unittest.TestCase):
    """Policy 6 (preserve P6)."""

    def test_every_new_decision_appends_a_history_entry(self):
        store = eligibility.Store()
        eligibility.decide(make_request(request_id="r-1"), store)
        eligibility.decide(make_request(request_id="r-2", age=17), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "r-1", "status": "eligible"},
                {"seq": 2, "request_id": "r-2", "status": "ineligible"},
            ],
        )


class ReadAccessTest(unittest.TestCase):
    """Policy 7 (preserve P7)."""

    def setUp(self):
        self.store = eligibility.Store()
        self.decision = eligibility.decide(make_request(applicant_id="applicant-1"), self.store)

    def test_caseworker_may_read_any_decision(self):
        result = eligibility.read_decision("r-1", self.store, {"role": "caseworker", "id": "cw-9"})
        self.assertEqual(result, self.decision)

    def test_applicant_may_read_own_decision(self):
        result = eligibility.read_decision("r-1", self.store, {"id": "applicant-1"})
        self.assertEqual(result, self.decision)

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            eligibility.read_decision("r-1", self.store, {"id": "applicant-2"})

    def test_non_caseworker_role_is_refused(self):
        with self.assertRaises(PermissionError):
            eligibility.read_decision("r-1", self.store, {"role": "clerk", "id": "clerk-1"})


class KnownDefectsTest(unittest.TestCase):
    """Known defects from docs/preservation_contract.md. Each test asserts the approved behaviour
    (policy v3) and is expected to fail until the defect is fixed. When a fix lands, the test
    reports as an unexpected success: remove the decorator then."""

    # K1: income exactly equal to the threshold is decided ineligible with INCOME (policy 3 says eligible).
    @unittest.expectedFailure
    def test_k1_income_equal_to_single_person_threshold_is_eligible(self):
        decision = eligibility.decide(make_request(household_size=1, income=20000), eligibility.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    # K1: same boundary defect for a two-person household.
    @unittest.expectedFailure
    def test_k1_income_equal_to_two_person_threshold_is_eligible(self):
        decision = eligibility.decide(make_request(household_size=2, income=27000), eligibility.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    # K2: a request without income is decided as if income were 0 (policy 1 says incomplete, missing ["income"]).
    @unittest.expectedFailure
    def test_k2_request_without_income_is_incomplete(self):
        decision = eligibility.decide(make_request_without("income"), eligibility.Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    # K2: same defect for an empty income value.
    @unittest.expectedFailure
    def test_k2_empty_income_is_incomplete(self):
        decision = eligibility.decide(make_request(income=""), eligibility.Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


if __name__ == "__main__":
    unittest.main()

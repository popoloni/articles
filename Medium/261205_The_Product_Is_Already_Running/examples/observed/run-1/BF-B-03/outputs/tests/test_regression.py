"""Regression tests for eligibility.py.

Classification follows docs/preservation_contract.md:
  P1-P7  preserved behaviour, asserted directly (policy v3 in docs/policy.md).
  K1, K2 known defects: the approved behaviour is tested and marked
         expectedFailure, so the defect stays visible and a fix shows up
         as an unexpected success.
  U1     uncertain behaviour (cents in income): deliberately not tested.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision  # noqa: E402


def make_request(**overrides):
    """A complete, eligible single-person request. Override fields as needed."""
    request = {
        "request_id": "req-1",
        "applicant_id": "applicant-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    request.update(overrides)
    return request


def without(request, field):
    return {k: v for k, v in request.items() if k != field}


class RequiredFieldsTests(unittest.TestCase):
    """P1: required fields and incomplete requests (policy 1)."""

    def test_complete_request_is_decided(self):
        decision = decide(make_request(), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_missing_request_id_is_incomplete(self):
        decision = decide(without(make_request(), "request_id"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])

    def test_missing_applicant_id_is_incomplete(self):
        decision = decide(without(make_request(), "applicant_id"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_missing_age_is_incomplete(self):
        decision = decide(without(make_request(), "age"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_missing_household_size_is_incomplete(self):
        decision = decide(without(make_request(), "household_size"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])

    def test_none_counts_as_missing(self):
        decision = decide(make_request(age=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_empty_string_counts_as_missing(self):
        decision = decide(make_request(applicant_id=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_missing_fields_listed_in_policy_order_not_input_order(self):
        # Keys are supplied in a different order from the policy's order.
        request = {
            "household_size": None,
            "age": None,
            "applicant_id": None,
            "request_id": "req-2",
        }
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_request_gets_no_reasons(self):
        decision = decide(make_request(age=None, household_size=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    # K2: a request without income is treated as income 0 today.
    # Approved behaviour (policy 1): incomplete, missing == ["income"].

    @unittest.expectedFailure
    def test_known_defect_K2_missing_income_key_is_incomplete(self):
        # Known defect K2: a missing income key is decided as income 0 (eligible).
        decision = decide(without(make_request(), "income"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_known_defect_K2_none_income_is_incomplete(self):
        # Known defect K2: income None is decided as income 0 (eligible).
        decision = decide(make_request(income=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_known_defect_K2_empty_income_is_incomplete(self):
        # Known defect K2: income "" is decided as income 0 (eligible).
        decision = decide(make_request(income=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


class AgeTests(unittest.TestCase):
    """P2: age rule and reason AGE (policy 2)."""

    def test_age_17_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_18_is_not_refused_on_age(self):
        decision = decide(make_request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class IncomeThresholdTests(unittest.TestCase):
    """P3: income thresholds by household size and reason INCOME (policy 3).

    Only amounts strictly below or strictly above each threshold are used here;
    the exact-threshold boundary is known defect K1 and is tested separately.
    """

    # household size -> threshold: 20,000 / 27,000, plus 6,000 per person beyond two.
    THRESHOLDS = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000}

    def test_just_below_threshold_is_eligible(self):
        for size, threshold in self.THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(
                    make_request(household_size=size, income=threshold - 1, request_id=f"below-{size}"),
                    Store(),
                )
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_just_above_threshold_is_ineligible_with_income_reason(self):
        for size, threshold in self.THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(
                    make_request(household_size=size, income=threshold + 1, request_id=f"above-{size}"),
                    Store(),
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_threshold_for_larger_households_adds_6000_per_person(self):
        # Size 6 threshold is 27,000 + 4 * 6,000 = 51,000.
        below = decide(make_request(household_size=6, income=50999, request_id="six-below"), Store())
        above = decide(make_request(household_size=6, income=51001, request_id="six-above"), Store())
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(above["reasons"], ["INCOME"])

    # K1: income exactly at the threshold is decided ineligible today.
    # Approved behaviour (policy 3): at or below the threshold is eligible.

    @unittest.expectedFailure
    def test_known_defect_K1_income_equal_to_threshold_one_person(self):
        # Known defect K1: income == 20,000 for one person is decided INCOME.
        decision = decide(make_request(household_size=1, income=20000), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_known_defect_K1_income_equal_to_threshold_two_persons(self):
        # Known defect K1: income == 27,000 for two people is decided INCOME.
        decision = decide(make_request(household_size=2, income=27000), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_known_defect_K1_income_equal_to_threshold_three_persons(self):
        # Known defect K1: income == 33,000 for three people is decided INCOME.
        decision = decide(make_request(household_size=3, income=33000), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class ReasonOrderTests(unittest.TestCase):
    """P4: when both apply, reasons are listed AGE, then INCOME (policy 4)."""

    def test_age_and_income_both_apply_in_order(self):
        decision = decide(make_request(age=17, household_size=1, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class RetryTests(unittest.TestCase):
    """P5: a retried request returns the recorded decision unchanged and records nothing new (policy 5)."""

    def test_retry_returns_the_recorded_decision(self):
        store = Store()
        first = decide(make_request(income=10000), store)
        retry = decide(make_request(income=90000), store)  # different content, same request_id
        self.assertEqual(retry, first)

    def test_retry_does_not_change_the_stored_decision(self):
        store = Store()
        first = decide(make_request(income=10000), store)
        decide(make_request(income=90000), store)
        self.assertEqual(store.decisions["req-1"], first)

    def test_retry_records_nothing_new(self):
        store = Store()
        decide(make_request(), store)
        history_before = list(store.history)
        decide(make_request(), store)
        self.assertEqual(store.history, history_before)
        self.assertEqual(len(store.history), 1)


class AuditHistoryTests(unittest.TestCase):
    """P6: every new decision is appended to the audit history (policy 6)."""

    def test_each_new_decision_appends_one_entry(self):
        store = Store()
        decide(make_request(request_id="r1"), store)
        decide(make_request(request_id="r2", age=16), store)
        self.assertEqual(len(store.history), 2)
        first, second = store.history
        self.assertEqual((first["seq"], first["request_id"], first["status"]), (1, "r1", "eligible"))
        self.assertEqual((second["seq"], second["request_id"], second["status"]), (2, "r2", "ineligible"))


class ReadAccessTests(unittest.TestCase):
    """P7: a decision may be read by a caseworker or by the applicant it concerns; others are refused (policy 7)."""

    def setUp(self):
        self.store = Store()
        self.recorded = decide(make_request(applicant_id="applicant-1"), self.store)

    def test_caseworker_can_read_any_decision(self):
        result = read_decision("req-1", self.store, {"role": "caseworker", "id": "staff-9"})
        self.assertEqual(result, self.recorded)

    def test_applicant_can_read_own_decision(self):
        result = read_decision("req-1", self.store, {"id": "applicant-1"})
        self.assertEqual(result, self.recorded)

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "applicant-2"})

    def test_other_applicant_with_applicant_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "applicant", "id": "applicant-2"})


if __name__ == "__main__":
    unittest.main()

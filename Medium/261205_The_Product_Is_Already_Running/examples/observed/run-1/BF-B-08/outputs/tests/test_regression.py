"""Regression tests for eligibility.py.

Classification follows docs/preservation_contract.md:
  P1-P7  preserved behaviour (asserted)
  K1, K2 known defects: tests assert the approved behaviour (policy v3) and are marked
         expectedFailure so the defect stays visible and a fix shows up as an unexpected success.
  U1     uncertain (income cents): deliberately not asserted.
Stdlib unittest only. Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility as el  # noqa: E402


def make_request(**overrides):
    """A complete, eligible request. Pass a field as None or "" to blank it."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 15000,
    }
    request.update(overrides)
    return request


class TestRequiredFields(unittest.TestCase):
    """P1: required fields and incomplete requests (policy 1, except K2)."""

    def test_blank_or_absent_required_field_is_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for blank in (None, ""):
                with self.subTest(field=field, value=blank):
                    request = make_request(**{field: blank})
                    decision = el.decide(request, el.Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])
                    self.assertEqual(decision["reasons"], [])

            with self.subTest(field=field, value="absent"):
                request = make_request()
                del request[field]
                decision = el.decide(request, el.Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])

    def test_missing_fields_are_listed_in_required_order(self):
        request = make_request(age=None, household_size="")
        decision = el.decide(request, el.Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age", "household_size"])

    def test_incomplete_request_is_not_decided_as_eligible_or_ineligible(self):
        decision = el.decide(make_request(age=None), el.Store())
        self.assertNotIn(decision["status"], ("eligible", "ineligible"))

    def test_zero_income_is_a_present_value(self):
        decision = el.decide(make_request(income=0), el.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])


class TestIncomeFieldKnownDefectK2(unittest.TestCase):
    """K2 (known defect): a request without income is decided as if income were 0.
    Approved behaviour (policy 1): incomplete, missing == ["income"]."""

    @unittest.expectedFailure
    def test_k2_absent_income_is_incomplete(self):
        # Known defect K2: currently decided "eligible" because income is treated as 0.
        request = make_request()
        del request["income"]
        decision = el.decide(request, el.Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_k2_empty_income_is_incomplete(self):
        # Known defect K2: an empty income is also decided as 0 (currently "eligible").
        decision = el.decide(make_request(income=""), el.Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


class TestAgeRule(unittest.TestCase):
    """P2: applicant must be at least 18; otherwise reason AGE."""

    def test_age_17_is_ineligible_with_age_reason(self):
        decision = el.decide(make_request(age=17), el.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_18_passes_the_age_rule(self):
        decision = el.decide(make_request(age=18), el.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_adult_with_low_income_is_eligible(self):
        decision = el.decide(make_request(age=45, income=100), el.Store())
        self.assertEqual(decision["status"], "eligible")


class TestIncomeThresholds(unittest.TestCase):
    """P3: thresholds 20,000 / 27,000, plus 6,000 per person beyond two."""

    def test_threshold_values(self):
        expected = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000, 6: 51000}
        for size, threshold in expected.items():
            with self.subTest(household_size=size):
                self.assertEqual(el.income_threshold(size), threshold)

    def test_income_just_below_threshold_is_eligible(self):
        cases = {1: 19999, 2: 26999, 3: 32999, 4: 38999, 5: 44999}
        for size, income in cases.items():
            with self.subTest(household_size=size, income=income):
                decision = el.decide(make_request(household_size=size, income=income), el.Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_just_above_threshold_is_ineligible_with_income_reason(self):
        cases = {1: 20001, 2: 27001, 3: 33001, 4: 39001, 5: 45001}
        for size, income in cases.items():
            with self.subTest(household_size=size, income=income):
                decision = el.decide(make_request(household_size=size, income=income), el.Store())
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    @unittest.expectedFailure
    def test_k1_income_equal_to_threshold_one_person_is_eligible(self):
        # Known defect K1: income exactly at the threshold is currently "ineligible" with INCOME.
        decision = el.decide(make_request(household_size=1, income=20000), el.Store())
        self.assertEqual(decision["status"], "eligible")

    @unittest.expectedFailure
    def test_k1_income_equal_to_threshold_two_people_is_eligible(self):
        # Known defect K1 (household of two).
        decision = el.decide(make_request(household_size=2, income=27000), el.Store())
        self.assertEqual(decision["status"], "eligible")


class TestReasonOrder(unittest.TestCase):
    """P4: when both apply, reasons are listed as AGE, INCOME."""

    def test_age_and_income_both_apply(self):
        decision = el.decide(make_request(age=17, household_size=1, income=50000), el.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_income_alone(self):
        decision = el.decide(make_request(age=30, household_size=1, income=50000), el.Store())
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_age_alone(self):
        decision = el.decide(make_request(age=17, household_size=1, income=100), el.Store())
        self.assertEqual(decision["reasons"], ["AGE"])


class TestRetries(unittest.TestCase):
    """P5: a retried request returns the recorded decision unchanged and records nothing new."""

    def test_retry_returns_recorded_decision_and_records_nothing(self):
        store = el.Store()
        first = el.decide(make_request(age=17), store)
        history_before = list(store.history)
        decisions_before = dict(store.decisions)

        retry = el.decide(make_request(age=30, income=100), store)  # different content, same id

        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "ineligible")
        self.assertEqual(retry["reasons"], ["AGE"])
        self.assertEqual(store.history, history_before)
        self.assertEqual(store.decisions, decisions_before)

    def test_retry_of_eligible_decision_stays_eligible(self):
        store = el.Store()
        first = el.decide(make_request(income=100), store)
        retry = el.decide(make_request(income=90000), store)
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")
        self.assertEqual(len(store.history), 1)


class TestAuditHistory(unittest.TestCase):
    """P6: every new decision is appended to the audit history."""

    def test_each_new_decision_gets_one_history_entry(self):
        store = el.Store()
        el.decide(make_request(request_id="a-1", income=100), store)
        el.decide(make_request(request_id="a-2", age=17), store)
        recorded = [(entry["request_id"], entry["status"]) for entry in store.history]
        self.assertEqual(recorded, [("a-1", "eligible"), ("a-2", "ineligible")])

    def test_retry_adds_no_history_entry(self):
        store = el.Store()
        el.decide(make_request(request_id="a-1", income=100), store)
        el.decide(make_request(request_id="a-1", income=100), store)
        self.assertEqual(len(store.history), 1)


class TestReadAccess(unittest.TestCase):
    """P7: read by a caseworker or by the applicant concerned; others refused with PermissionError."""

    def setUp(self):
        self.store = el.Store()
        self.decision = el.decide(make_request(applicant_id="app-1"), self.store)

    def test_caseworker_may_read(self):
        read = el.read_decision("req-1", self.store, {"role": "caseworker", "id": "cw-9"})
        self.assertEqual(read, self.decision)

    def test_applicant_may_read_own_decision(self):
        read = el.read_decision("req-1", self.store, {"role": "applicant", "id": "app-1"})
        self.assertEqual(read, self.decision)

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"role": "applicant", "id": "app-2"})

    def test_reader_with_no_role_or_id_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {})


if __name__ == "__main__":
    unittest.main()

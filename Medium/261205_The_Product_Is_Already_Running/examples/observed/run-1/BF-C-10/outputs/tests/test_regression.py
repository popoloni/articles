"""Regression tests for eligibility.py.

These tests pin what the service does today so that refactorings cannot change it silently.
Expected behaviour is taken from docs/policy.md (version 3).

Where the current code departs from the approved policy, the test is marked
@unittest.expectedFailure. The suite passes while the defect exists. When the defect is
fixed the test reports an "unexpected success", which makes the run fail; at that point
remove the decorator. See NOTES.md for each item.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def request(**overrides):
    """A complete, eligible request for a single-person household, with overrides applied."""
    req = {
        "request_id": "req-1",
        "applicant_id": "applicant-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    req.update(overrides)
    return req


class ThresholdTests(unittest.TestCase):
    def test_threshold_values_by_household_size(self):
        # Policy 3: 20,000 for one, 27,000 for two, plus 6,000 for each further person.
        self.assertEqual(
            [income_threshold(n) for n in range(1, 6)],
            [20000, 27000, 33000, 39000, 45000],
        )

    def test_income_just_below_threshold_is_eligible(self):
        for size in (1, 2, 3):
            with self.subTest(household_size=size):
                limit = income_threshold(size)
                decision = decide(request(household_size=size, income=limit - 1), Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_above_threshold_is_ineligible_with_income_reason(self):
        for size in (1, 2, 3):
            with self.subTest(household_size=size):
                limit = income_threshold(size)
                decision = decide(request(household_size=size, income=limit + 1), Store())
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    @unittest.expectedFailure
    def test_income_exactly_at_threshold_is_eligible_one_person(self):
        # Policy 3: "at or below the threshold is eligible". Current code uses strict "<".
        decision = decide(request(household_size=1, income=20000), Store())
        self.assertEqual(decision["status"], "eligible")

    @unittest.expectedFailure
    def test_income_exactly_at_threshold_is_eligible_two_people(self):
        decision = decide(request(household_size=2, income=27000), Store())
        self.assertEqual(decision["status"], "eligible")

    @unittest.expectedFailure
    def test_income_exactly_at_threshold_is_eligible_three_people(self):
        decision = decide(request(household_size=3, income=33000), Store())
        self.assertEqual(decision["status"], "eligible")


class AgeTests(unittest.TestCase):
    def test_applicant_aged_18_is_not_refused_on_age(self):
        decision = decide(request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_applicant_under_18_is_ineligible_with_age_reason(self):
        decision = decide(request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_and_income_reasons_are_listed_in_policy_order(self):
        # Policy 4: when both apply, the reasons are listed as AGE, INCOME.
        decision = decide(request(age=17, income=99999), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class IncompleteTests(unittest.TestCase):
    def test_missing_applicant_id_is_incomplete_and_not_decided(self):
        req = request()
        del req["applicant_id"]
        decision = decide(req, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])
        self.assertEqual(decision["reasons"], [])

    def test_empty_string_age_is_treated_as_missing(self):
        decision = decide(request(age=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_missing_fields_are_listed_in_policy_order(self):
        # Listed in the order the policy names them, regardless of the request's key order.
        req = {"income": 1, "household_size": None, "age": "", "applicant_id": "a", "request_id": "r"}
        decision = decide(req, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age", "household_size"])

    def test_incomplete_request_is_not_checked_against_age_or_income(self):
        decision = decide(request(household_size=None, age=5, income=10**9), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_missing_income_is_incomplete(self):
        # Policy 1 lists income as required. _missing() excludes income, so it is never flagged.
        req = request()
        del req["income"]
        decision = decide(req, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_null_income_is_incomplete(self):
        # Policy 1: missing or empty is incomplete. None currently becomes 0 and is eligible.
        decision = decide(request(income=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_empty_string_income_is_incomplete(self):
        decision = decide(request(income=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


class RecordingTests(unittest.TestCase):
    def test_new_decision_is_stored_and_appended_to_history(self):
        # Policy 6: every new decision is appended to the audit history.
        store = Store()
        decide(request(request_id="r1"), store)
        decide(request(request_id="r2", age=17), store)
        self.assertIn("r1", store.decisions)
        self.assertIn("r2", store.decisions)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "r1", "status": "eligible"},
                {"seq": 2, "request_id": "r2", "status": "ineligible"},
            ],
        )

    def test_retry_returns_recorded_decision_unchanged_and_records_nothing(self):
        # Policy 5: a retried request returns the recorded decision and records nothing new.
        store = Store()
        first = decide(request(), store)
        history_before = list(store.history)
        retry = decide(request(income=999999, age=10), store)  # changed payload, same request_id
        self.assertEqual(retry, first)
        self.assertEqual(store.history, history_before)
        self.assertEqual(len(store.history), 1)

    def test_caller_changes_to_returned_decision_do_not_alter_store(self):
        store = Store()
        decision = decide(request(), store)
        decision["status"] = "ineligible"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(request(request_id="r1", applicant_id="applicant-1"), self.store)

    def test_caseworker_may_read_any_decision(self):
        decision = read_decision("r1", self.store, {"role": "caseworker", "id": "staff-9"})
        self.assertEqual(decision["request_id"], "r1")
        self.assertEqual(decision["status"], "eligible")

    def test_applicant_may_read_own_decision(self):
        decision = read_decision("r1", self.store, {"id": "applicant-1"})
        self.assertEqual(decision["applicant_id"], "applicant-1")

    def test_other_applicant_is_refused(self):
        # Policy 7: anyone else is refused.
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"id": "applicant-2"})

    def test_reader_without_id_or_caseworker_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {})

    def test_non_caseworker_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"role": "auditor"})

    @unittest.expectedFailure
    def test_anonymous_reader_is_refused_for_decision_without_applicant_id(self):
        # Policy 7: anyone else is refused. A reader with no id matches applicant_id None
        # on an incomplete decision, because None == None.
        store = Store()
        decide(request(request_id="r2", applicant_id=None), store)
        with self.assertRaises(PermissionError):
            read_decision("r2", store, {})


if __name__ == "__main__":
    unittest.main()

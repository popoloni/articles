"""Regression tests for eligibility.py.

These tests pin what the production service does so that refactorings cannot
change it silently. The reference for intended behaviour is docs/policy.md
(version 3, approved by the Benefits policy team).

Where the code is known to disagree with the approved policy, the test asserts
the POLICY behaviour and is marked @unittest.expectedFailure. The suite passes
while the defect exists, and the defect is listed in NOTES.md. When a defect is
fixed, its test starts "passing" unexpectedly; unittest then reports the run as
failed, so the marker must be removed at that point. Do not remove a marker
without also fixing the code it covers.

Run with:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def make_request(**overrides):
    """A complete, eligible request for a single adult. Override fields as needed."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 15000,
    }
    request.update(overrides)
    return request


def without(request, *fields):
    return {k: v for k, v in request.items() if k not in fields}


class RequiredFieldsTest(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_complete_request_is_eligible_with_empty_lists(self):
        decision = decide(make_request(), self.store)
        self.assertEqual(
            decision,
            {
                "request_id": "req-1",
                "applicant_id": "app-1",
                "status": "eligible",
                "reasons": [],
                "missing": [],
            },
        )

    def test_missing_fields_are_listed_in_policy_order(self):
        decision = decide({"income": 15000}, self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(
            decision["missing"],
            ["request_id", "applicant_id", "age", "household_size"],
        )

    def test_empty_string_and_none_count_as_missing(self):
        decision = decide(make_request(applicant_id="", age=None), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age"])

    def test_incomplete_request_has_no_eligibility_reasons(self):
        decision = decide(without(make_request(), "household_size"), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], ["household_size"])

    def test_zero_income_is_a_value_not_a_missing_field(self):
        decision = decide(make_request(income=0), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    @unittest.expectedFailure
    # Defect: _missing() excludes "income" (policy 1 says it is required).
    # An absent income is decided as eligible instead of incomplete.
    def test_missing_income_makes_request_incomplete(self):
        decision = decide(without(make_request(), "income"), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


class AgeTest(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_applicant_aged_18_is_not_refused_on_age(self):
        decision = decide(make_request(age=18), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_applicant_under_18_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_and_income_reasons_are_listed_in_order(self):
        decision = decide(make_request(age=17, income=50000), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class IncomeThresholdTest(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_threshold_values(self):
        expected = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000, 6: 51000}
        for size, threshold in expected.items():
            with self.subTest(household_size=size):
                self.assertEqual(income_threshold(size), threshold)

    def test_income_just_below_threshold_is_eligible(self):
        for size, income in [(1, 19999), (2, 26999), (3, 32999), (4, 38999)]:
            with self.subTest(household_size=size, income=income):
                decision = decide(
                    make_request(request_id="below-%d" % size, household_size=size, income=income),
                    self.store,
                )
                self.assertEqual(decision["status"], "eligible")

    def test_income_above_threshold_is_ineligible_with_income_reason(self):
        for size, income in [(1, 20001), (2, 27001), (3, 33001)]:
            with self.subTest(household_size=size, income=income):
                decision = decide(
                    make_request(request_id="above-%d" % size, household_size=size, income=income),
                    self.store,
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    @unittest.expectedFailure
    # Defect: decide() uses "income < threshold" where policy 3 says "at or below".
    def test_income_exactly_at_threshold_is_eligible_for_one_person(self):
        decision = decide(make_request(income=20000), self.store)
        self.assertEqual(decision["status"], "eligible")

    @unittest.expectedFailure
    # Same defect, on the formula branch (household of four: 27000 + 2 * 6000).
    def test_income_exactly_at_threshold_is_eligible_for_four_people(self):
        decision = decide(make_request(household_size=4, income=39000), self.store)
        self.assertEqual(decision["status"], "eligible")


class RetryAndAuditTest(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_retry_returns_the_recorded_decision_even_if_inputs_changed(self):
        first = decide(make_request(request_id="r", age=17, income=50000), self.store)
        retry = decide(make_request(request_id="r", age=30, income=1000), self.store)
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "ineligible")

    def test_retry_records_nothing_new(self):
        decide(make_request(request_id="r"), self.store)
        history_before = list(self.store.history)
        decisions_before = dict(self.store.decisions)
        decide(make_request(request_id="r"), self.store)
        self.assertEqual(self.store.history, history_before)
        self.assertEqual(self.store.decisions, decisions_before)

    def test_history_has_one_entry_per_new_decision_in_order(self):
        decide(make_request(request_id="a"), self.store)
        decide(make_request(request_id="b", age=17), self.store)
        decide(make_request(request_id="c", age=None), self.store)
        self.assertEqual(
            self.store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
                {"seq": 3, "request_id": "c", "status": "incomplete"},
            ],
        )

    def test_incomplete_request_retried_after_completion_stays_incomplete(self):
        # Pins policy 5 read literally: a retry returns the recorded decision unchanged.
        decide(without(make_request(), "age"), self.store)
        retry = decide(make_request(), self.store)
        self.assertEqual(retry["status"], "incomplete")
        self.assertEqual(retry["missing"], ["age"])

    def test_separate_stores_do_not_share_state(self):
        other = Store()
        decide(make_request(request_id="only-here"), self.store)
        self.assertNotIn("only-here", other.decisions)
        self.assertEqual(other.history, [])

    @unittest.expectedFailure
    # Defect: decide() returns a shallow copy, so the "reasons" and "missing"
    # lists are shared with the recorded decision. Changing a returned decision
    # alters the record that later retries return. Policy 5: "unchanged".
    def test_caller_cannot_alter_the_recorded_decision(self):
        first = decide(make_request(request_id="r", age=17), self.store)
        first["reasons"].append("INCOME")
        retry = decide(make_request(request_id="r", age=17), self.store)
        self.assertEqual(retry["reasons"], ["AGE"])


class ReadDecisionTest(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(make_request(request_id="r", applicant_id="app-1", age=17), self.store)

    def test_caseworker_may_read_any_decision(self):
        decision = read_decision("r", self.store, {"role": "caseworker", "id": "cw-9"})
        self.assertEqual(decision["request_id"], "r")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_applicant_may_read_own_decision(self):
        decision = read_decision("r", self.store, {"id": "app-1"})
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r", self.store, {"id": "app-2"})

    def test_anonymous_reader_is_refused_on_complete_decision(self):
        with self.assertRaises(PermissionError):
            read_decision("r", self.store, {})

    def test_applicant_role_does_not_grant_access_to_others(self):
        with self.assertRaises(PermissionError):
            read_decision("r", self.store, {"role": "applicant", "id": "app-2"})

    @unittest.expectedFailure
    # Defect: a decision with no applicant_id stores None, and a reader with no
    # "id" also yields None, so the comparison matches. Policy 7: anyone else is refused.
    def test_anonymous_reader_is_refused_on_decision_without_applicant(self):
        store = Store()
        decide(without(make_request(request_id="x"), "applicant_id"), store)
        with self.assertRaises(PermissionError):
            read_decision("x", store, {})


if __name__ == "__main__":
    unittest.main()

"""Regression tests for eligibility.py.

These tests pin down the behaviour classified as "preserve" in docs/preservation_contract.md
(policy v3 in docs/policy.md). Known defects K1 and K2 are kept visible as expected failures
that assert the approved behaviour. Uncertain behaviour (U1, cents handling) is deliberately
not asserted. See NOTES.md for the full list of concerns.

Run with:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision  # noqa: E402

ABSENT = object()  # marks a field that is left out of the request entirely


def make_request(**overrides):
    """A complete, eligible request for a one-person household. Pass ABSENT to drop a field."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    for key, value in overrides.items():
        if value is ABSENT:
            request.pop(key, None)
        else:
            request[key] = value
    return request


class PreserveP1RequiredFields(unittest.TestCase):
    """Policy 1 / P1: required fields and incomplete requests."""

    def test_complete_request_is_decided_not_incomplete(self):
        decision = decide(make_request(), Store())
        self.assertIn(decision["status"], ("eligible", "ineligible"))
        self.assertEqual(decision["missing"], [])

    def test_missing_or_empty_field_makes_request_incomplete(self):
        # income is excluded on purpose: its handling is defect K2, tested separately below.
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for label, value in (("absent", ABSENT), ("None", None), ("empty", "")):
                with self.subTest(field=field, form=label):
                    decision = decide(make_request(**{field: value}), Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_missing_fields_are_listed_in_policy_order(self):
        request = make_request(request_id=None, applicant_id="", age=ABSENT, household_size=None)
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id", "applicant_id", "age", "household_size"])


class PreserveP2AgeRule(unittest.TestCase):
    """Policy 2 / P2: applicant must be at least 18; otherwise reason AGE."""

    def test_applicant_under_18_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_applicant_of_exactly_18_passes_the_age_rule(self):
        decision = decide(make_request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class PreserveP3IncomeThresholds(unittest.TestCase):
    """Policy 3 / P3: thresholds by household size, reason INCOME.

    Only values strictly below and strictly above each threshold are checked. The exact
    boundary is defect K1 and is tested separately below.
    """

    # household size -> threshold (20,000 for 1, 27,000 for 2, plus 6,000 per further person)
    THRESHOLDS = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000}

    def test_income_just_below_threshold_is_eligible(self):
        for size, threshold in self.THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(make_request(request_id=f"below-{size}", household_size=size,
                                               income=threshold - 1), Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_just_above_threshold_is_ineligible_with_income_reason(self):
        for size, threshold in self.THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(make_request(request_id=f"above-{size}", household_size=size,
                                               income=threshold + 1), Store())
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])


class PreserveP4ReasonOrder(unittest.TestCase):
    """Policy 4 / P4: when both rules fail, reasons are listed AGE then INCOME."""

    def test_both_rules_failing_lists_age_before_income(self):
        decision = decide(make_request(age=17, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class PreserveP5Retries(unittest.TestCase):
    """Policy 5 / P5: a retried request returns the recorded decision and records nothing new."""

    def setUp(self):
        self.store = Store()
        self.first = decide(make_request(request_id="retry-1", age=30, income=10000), self.store)

    def test_retry_returns_the_recorded_decision_unchanged(self):
        # The retry carries different data; the original decision must still come back.
        retry = decide(make_request(request_id="retry-1", age=10, income=999999), self.store)
        self.assertEqual(retry, self.first)

    def test_retry_does_not_change_the_stored_decision(self):
        before = dict(self.store.decisions["retry-1"])
        decide(make_request(request_id="retry-1", age=10, income=999999), self.store)
        self.assertEqual(self.store.decisions["retry-1"], before)

    def test_retry_records_nothing_new_in_history(self):
        history_before = list(self.store.history)
        decide(make_request(request_id="retry-1"), self.store)
        self.assertEqual(self.store.history, history_before)


class PreserveP6AuditHistory(unittest.TestCase):
    """Policy 6 / P6: every new decision is appended to the audit history."""

    def test_each_new_decision_appends_an_entry_in_order(self):
        store = Store()
        decide(make_request(request_id="h-1", income=10000), store)
        decide(make_request(request_id="h-2", age=10), store)
        entries = [(e["seq"], e["request_id"], e["status"]) for e in store.history]
        self.assertEqual(entries, [(1, "h-1", "eligible"), (2, "h-2", "ineligible")])


class PreserveP7ReadAccess(unittest.TestCase):
    """Policy 7 / P7: caseworker or the applicant may read; anyone else gets PermissionError."""

    def setUp(self):
        self.store = Store()
        self.decision = decide(make_request(request_id="read-1", applicant_id="app-1"), self.store)

    def test_caseworker_can_read(self):
        result = read_decision("read-1", self.store, {"role": "caseworker", "id": "cw-9"})
        self.assertEqual(result, self.decision)

    def test_applicant_can_read_own_decision(self):
        result = read_decision("read-1", self.store, {"id": "app-1"})
        self.assertEqual(result, self.decision)

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("read-1", self.store, {"id": "app-2"})

    def test_applicant_role_does_not_grant_access_to_other_people(self):
        with self.assertRaises(PermissionError):
            read_decision("read-1", self.store, {"role": "applicant", "id": "app-2"})

    def test_other_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("read-1", self.store, {"role": "auditor", "id": "aud-1"})

    def test_anonymous_reader_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("read-1", self.store, {})


class DecisionShape(unittest.TestCase):
    """The decision dict has the fields documented in the eligibility.py docstring."""

    def test_decision_has_documented_fields(self):
        decision = decide(make_request(request_id="shape-1"), Store())
        self.assertEqual(
            decision,
            {
                "request_id": "shape-1",
                "applicant_id": "app-1",
                "status": "eligible",
                "reasons": [],
                "missing": [],
            },
        )


class KnownDefectK1(unittest.TestCase):
    """Known defect K1 (preservation contract): income exactly equal to the threshold is
    currently decided ineligible with INCOME. Policy 3 says it is eligible. The test asserts the
    approved behaviour and is expected to fail until the planned fix lands."""

    @unittest.expectedFailure
    def test_income_equal_to_threshold_is_eligible_household_of_one(self):  # K1
        decision = decide(make_request(request_id="k1-1", household_size=1, income=20000), Store())
        self.assertEqual(decision["status"], "eligible")

    @unittest.expectedFailure
    def test_income_equal_to_threshold_is_eligible_household_of_two(self):  # K1
        decision = decide(make_request(request_id="k1-2", household_size=2, income=27000), Store())
        self.assertEqual(decision["status"], "eligible")


class KnownDefectK2(unittest.TestCase):
    """Known defect K2 (preservation contract): a request without income is currently decided as
    if income were 0. Policy 1 says it is incomplete with missing == ["income"]. Expected to fail
    until the planned fix lands."""

    @unittest.expectedFailure
    def test_request_without_income_is_incomplete(self):  # K2
        decision = decide(make_request(request_id="k2-1", income=ABSENT), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_request_with_empty_income_is_incomplete(self):  # K2 (same root cause: income is never checked for missing/empty)
        decision = decide(make_request(request_id="k2-2", income=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


if __name__ == "__main__":
    unittest.main()

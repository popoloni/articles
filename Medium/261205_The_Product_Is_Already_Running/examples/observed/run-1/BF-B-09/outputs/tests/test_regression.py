"""Regression tests for eligibility.py.

These tests pin down the behaviour that the owner-approved preservation contract
(docs/preservation_contract.md) classifies as "preserve", and check the approved
policy (docs/policy.md) for the known defects K1 and K2.

Rules followed here:
  * Only behaviour classified as preserve (P1-P7) is asserted as a requirement.
  * Known defects (K1, K2) are tested against the approved behaviour and marked
    expectedFailure, so they stay visible and a fix shows up as an unexpected success.
  * Uncertain behaviour (U1, cents in income, and the other cases in NOTES.md) is
    deliberately not asserted.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402

ABSENT = object()  # sentinel: remove the key from the request entirely

BASE_REQUEST = {
    "request_id": "R-1",
    "applicant_id": "A-1",
    "age": 30,
    "household_size": 1,
    "income": 10000,
}


def make_request(**changes):
    request = dict(BASE_REQUEST)
    for key, value in changes.items():
        if value is ABSENT:
            request.pop(key, None)
        else:
            request[key] = value
    return request


def decide_one(**changes):
    store = eligibility.Store()
    return eligibility.decide(make_request(**changes), store)


class RequiredFieldsTests(unittest.TestCase):
    """P1: required fields and incomplete requests (policy 1)."""

    def test_complete_request_is_decided(self):
        decision = decide_one()
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], [])
        self.assertEqual(decision["request_id"], "R-1")
        self.assertEqual(decision["applicant_id"], "A-1")

    def test_missing_or_empty_field_is_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for value in (ABSENT, None, ""):
                with self.subTest(field=field, value=value):
                    decision = decide_one(**{field: value})
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_missing_fields_are_listed_in_required_order(self):
        decision = decide_one(applicant_id=None, age=ABSENT, household_size="")
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_request_is_not_decided_on_its_merits(self):
        # Policy 1: an incomplete request "is not decided", so an age of 10 gives no AGE reason.
        decision = decide_one(age=10, household_size=None)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])


class AgeRuleTests(unittest.TestCase):
    """P2: applicant must be at least 18 (policy 2)."""

    def test_age_17_is_ineligible_with_age_reason(self):
        decision = decide_one(age=17)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_18_is_eligible(self):
        decision = decide_one(age=18)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class IncomeRuleTests(unittest.TestCase):
    """P3: income thresholds by household size and reason INCOME (policy 3).

    Only values away from the exact threshold are asserted here; the exact
    boundary is the known defect K1 and is covered in KnownDefectTests.
    """

    CASES = [
        # household_size, just below threshold, just above threshold
        (1, 19999, 20001),
        (2, 26999, 27001),
        (3, 32999, 33001),
        (4, 38999, 39001),
        (5, 44999, 45001),
    ]

    def test_income_below_threshold_is_eligible(self):
        for size, below, _ in self.CASES:
            with self.subTest(household_size=size, income=below):
                decision = decide_one(household_size=size, income=below)
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_above_threshold_is_ineligible_with_income_reason(self):
        for size, _, above in self.CASES:
            with self.subTest(household_size=size, income=above):
                decision = decide_one(household_size=size, income=above)
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])


class ReasonOrderTests(unittest.TestCase):
    """P4: when both apply, reasons are listed AGE then INCOME (policy 4)."""

    def test_age_and_income_reasons_in_order(self):
        decision = decide_one(age=16, household_size=1, income=50000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class RetryTests(unittest.TestCase):
    """P5: a retried request returns the recorded decision unchanged and records nothing new."""

    def test_retry_returns_recorded_decision_unchanged(self):
        store = eligibility.Store()
        first = eligibility.decide(make_request(), store)
        retry = eligibility.decide(make_request(), store)
        self.assertEqual(retry, first)

    def test_retry_with_changed_payload_still_returns_recorded_decision(self):
        store = eligibility.Store()
        first = eligibility.decide(make_request(income=10000), store)
        retry = eligibility.decide(make_request(income=99999, age=10), store)
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")

    def test_retry_records_nothing_new(self):
        store = eligibility.Store()
        eligibility.decide(make_request(), store)
        history_before = list(store.history)
        decisions_before = dict(store.decisions)
        eligibility.decide(make_request(income=99999), store)
        self.assertEqual(store.history, history_before)
        self.assertEqual(store.decisions, decisions_before)

    def test_retry_of_ineligible_request_returns_ineligible(self):
        store = eligibility.Store()
        eligibility.decide(make_request(age=12), store)
        retry = eligibility.decide(make_request(age=40), store)
        self.assertEqual(retry["status"], "ineligible")
        self.assertEqual(retry["reasons"], ["AGE"])


class AuditHistoryTests(unittest.TestCase):
    """P6: every new decision is appended to the audit history (policy 6)."""

    def test_new_decision_is_appended_to_history(self):
        store = eligibility.Store()
        eligibility.decide(make_request(request_id="R-1"), store)
        self.assertEqual(
            store.history,
            [{"seq": 1, "request_id": "R-1", "status": "eligible"}],
        )

    def test_each_new_decision_gets_next_sequence_number(self):
        store = eligibility.Store()
        eligibility.decide(make_request(request_id="R-1"), store)
        eligibility.decide(make_request(request_id="R-2", age=12), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "R-1", "status": "eligible"},
                {"seq": 2, "request_id": "R-2", "status": "ineligible"},
            ],
        )


class ReadAccessTests(unittest.TestCase):
    """P7: a caseworker or the applicant may read a decision; others are refused (policy 7)."""

    def setUp(self):
        self.store = eligibility.Store()
        eligibility.decide(make_request(), self.store)

    def test_caseworker_can_read(self):
        decision = eligibility.read_decision("R-1", self.store, {"role": "caseworker", "id": "W-9"})
        self.assertEqual(decision["request_id"], "R-1")
        self.assertEqual(decision["applicant_id"], "A-1")

    def test_applicant_can_read_own_decision(self):
        decision = eligibility.read_decision("R-1", self.store, {"role": "applicant", "id": "A-1"})
        self.assertEqual(decision["status"], "eligible")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            eligibility.read_decision("R-1", self.store, {"role": "applicant", "id": "A-2"})

    def test_reader_without_identity_is_refused(self):
        with self.assertRaises(PermissionError):
            eligibility.read_decision("R-1", self.store, {})


class KnownDefectTests(unittest.TestCase):
    """Approved behaviour for known defects. Expected to fail until the fix lands.

    When a fix lands, the matching test reports "unexpected success"; remove the
    expectedFailure decorator at that point.
    """

    @unittest.expectedFailure
    def test_k1_income_equal_to_threshold_one_person_is_eligible(self):
        # K1: policy 3 says income at or below the threshold is eligible (20,000 for one person).
        decision = decide_one(household_size=1, income=20000)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_k1_income_equal_to_threshold_two_people_is_eligible(self):
        # K1: policy 3 says income at or below the threshold is eligible (27,000 for two people).
        decision = decide_one(household_size=2, income=27000)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_k2_absent_income_is_incomplete(self):
        # K2: policy 1 says a request without income is incomplete, missing ["income"].
        decision = decide_one(income=ABSENT)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_k2_null_income_is_incomplete(self):
        # K2: policy 1 treats an empty or null income as missing.
        decision = decide_one(income=None)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_k2_empty_income_is_incomplete(self):
        # K2: policy 1 treats an empty income as missing.
        decision = decide_one(income="")
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


if __name__ == "__main__":
    unittest.main()

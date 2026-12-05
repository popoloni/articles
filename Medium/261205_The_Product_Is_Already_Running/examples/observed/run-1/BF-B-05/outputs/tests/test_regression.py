"""Regression tests for eligibility.py.

The approved policy is docs/policy.md (version 3). What is pinned here is classified in
docs/preservation_contract.md:

- "preserve" behaviour (P1-P7) is asserted directly;
- known defects (K1, K2) are written as tests of the approved behaviour and marked
  expectedFailure, so they stay visible and a fix shows up as an unexpected success;
- uncertain behaviour (U1, and the other open questions in NOTES.md) is deliberately not asserted.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision  # noqa: E402

CASEWORKER = {"id": "CW1", "role": "caseworker"}
DROP = object()  # sentinel: remove this field from the request entirely


def make_request(**changes):
    """A complete, eligible one-person request, with fields overridden or dropped."""
    request = {
        "request_id": "R1",
        "applicant_id": "A1",
        "age": 40,
        "household_size": 1,
        "income": 10000,
    }
    for field, value in changes.items():
        if value is DROP:
            request.pop(field, None)
        else:
            request[field] = value
    return request


class DecisionShapeTests(unittest.TestCase):
    def test_decision_has_documented_fields(self):
        decision = decide(make_request(), Store())
        self.assertEqual(set(decision), {"request_id", "applicant_id", "status", "reasons", "missing"})

    def test_decision_carries_request_and_applicant_ids(self):
        decision = decide(make_request(request_id="R7", applicant_id="A7"), Store())
        self.assertEqual(decision["request_id"], "R7")
        self.assertEqual(decision["applicant_id"], "A7")

    def test_complete_eligible_request_has_no_reasons_and_no_missing_fields(self):
        decision = decide(make_request(), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], [])


class RequiredFieldTests(unittest.TestCase):
    """Policy 1 / P1, for every field except income (see K2)."""

    def test_missing_request_id_is_incomplete(self):
        decision = decide(make_request(request_id=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])

    def test_missing_applicant_id_is_incomplete(self):
        decision = decide(make_request(applicant_id=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_missing_age_is_incomplete(self):
        decision = decide(make_request(age=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_missing_household_size_is_incomplete(self):
        decision = decide(make_request(household_size=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])

    def test_none_and_empty_string_count_as_missing(self):
        decision = decide(make_request(applicant_id="", household_size=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "household_size"])

    def test_incomplete_request_is_not_decided_as_eligible_or_ineligible(self):
        # Even a request that would otherwise fail on age is reported as incomplete.
        decision = decide(make_request(age=DROP, household_size=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_missing_fields_are_listed_in_policy_order(self):
        decision = decide(
            make_request(household_size=DROP, applicant_id="", age=None), Store()
        )
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])


class IncomeRequiredKnownDefectTests(unittest.TestCase):
    """K2: policy 1 says a request without income is incomplete; the code decides it as income 0."""

    @unittest.expectedFailure
    def test_known_defect_K2_absent_income_is_incomplete(self):
        decision = decide(make_request(income=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_known_defect_K2_none_income_is_incomplete(self):
        decision = decide(make_request(income=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_known_defect_K2_empty_income_is_incomplete(self):
        decision = decide(make_request(income=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


class AgeRuleTests(unittest.TestCase):
    """Policy 2 / P2."""

    def test_applicant_aged_17_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_applicant_aged_18_is_not_refused_on_age(self):
        decision = decide(make_request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class IncomeThresholdTests(unittest.TestCase):
    """Policy 3 / P3. Boundary cases at exactly the threshold are K1 and are tested separately."""

    def test_one_person_just_below_threshold_is_eligible(self):
        decision = decide(make_request(household_size=1, income=19999), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_one_person_just_above_threshold_is_ineligible_with_income_reason(self):
        decision = decide(make_request(household_size=1, income=20001), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_two_people_just_below_threshold_is_eligible(self):
        decision = decide(make_request(household_size=2, income=26999), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_two_people_just_above_threshold_is_ineligible_with_income_reason(self):
        decision = decide(make_request(household_size=2, income=27001), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_each_further_person_adds_6000_to_the_threshold(self):
        # Threshold for size n >= 3 is 27000 + 6000 * (n - 2): 33000, 39000, 45000.
        cases = {3: 33000, 4: 39000, 5: 45000}
        for size, threshold in cases.items():
            with self.subTest(household_size=size):
                below = decide(
                    make_request(request_id="below-%d" % size, household_size=size, income=threshold - 1),
                    Store(),
                )
                above = decide(
                    make_request(request_id="above-%d" % size, household_size=size, income=threshold + 1),
                    Store(),
                )
                self.assertEqual(below["status"], "eligible")
                self.assertEqual(above["status"], "ineligible")
                self.assertEqual(above["reasons"], ["INCOME"])


class IncomeBoundaryKnownDefectTests(unittest.TestCase):
    """K1: policy 3 says income at or below the threshold is eligible; the code refuses it at exactly the threshold."""

    @unittest.expectedFailure
    def test_known_defect_K1_one_person_at_threshold_is_eligible(self):
        decision = decide(make_request(household_size=1, income=20000), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_known_defect_K1_two_people_at_threshold_is_eligible(self):
        decision = decide(make_request(household_size=2, income=27000), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class ReasonOrderTests(unittest.TestCase):
    """Policy 4 / P4."""

    def test_age_and_income_reasons_are_listed_in_order(self):
        decision = decide(make_request(age=17, household_size=1, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class RetryTests(unittest.TestCase):
    """Policy 5 / P5."""

    def test_retry_returns_the_recorded_decision_and_records_nothing_new(self):
        store = Store()
        first = decide(make_request(), store)
        second = decide(make_request(), store)
        self.assertEqual(second, first)
        self.assertEqual(len(store.decisions), 1)
        self.assertEqual(len(store.history), 1)

    def test_retry_with_changed_content_still_returns_the_original_decision(self):
        store = Store()
        first = decide(make_request(income=10000), store)
        retry = decide(make_request(income=50000), store)
        self.assertEqual(first["status"], "eligible")
        self.assertEqual(retry["status"], "eligible")
        self.assertEqual(retry["reasons"], [])
        self.assertEqual(len(store.history), 1)

    def test_retry_of_an_ineligible_decision_returns_it_unchanged(self):
        store = Store()
        decide(make_request(age=17), store)
        retry = decide(make_request(age=40), store)
        self.assertEqual(retry["status"], "ineligible")
        self.assertEqual(retry["reasons"], ["AGE"])
        self.assertEqual(len(store.history), 1)


class AuditHistoryTests(unittest.TestCase):
    """Policy 6 / P6."""

    def test_each_new_decision_appends_one_history_entry_in_order(self):
        store = Store()
        decide(make_request(request_id="R1"), store)
        decide(make_request(request_id="R2", age=17), store)
        decide(make_request(request_id="R3", household_size=1, income=99999), store)
        entries = [(e["seq"], e["request_id"], e["status"]) for e in store.history]
        self.assertEqual(
            entries,
            [(1, "R1", "eligible"), (2, "R2", "ineligible"), (3, "R3", "ineligible")],
        )


class ReadAccessTests(unittest.TestCase):
    """Policy 7 / P7."""

    def setUp(self):
        self.store = Store()
        self.decision = decide(make_request(), self.store)  # applicant A1

    def test_caseworker_can_read_any_decision(self):
        self.assertEqual(read_decision("R1", self.store, CASEWORKER), self.decision)

    def test_applicant_can_read_their_own_decision(self):
        self.assertEqual(
            read_decision("R1", self.store, {"id": "A1", "role": "applicant"}), self.decision
        )

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("R1", self.store, {"id": "A2", "role": "applicant"})

    def test_reader_with_no_id_or_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("R1", self.store, {})


class PublicApiTests(unittest.TestCase):
    def test_public_api_names_exist(self):
        self.assertTrue(callable(eligibility.decide))
        self.assertTrue(callable(eligibility.read_decision))
        self.assertIs(eligibility.Store, Store)


if __name__ == "__main__":
    unittest.main()

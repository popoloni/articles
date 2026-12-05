"""Regression tests for eligibility.py.

These tests pin the behaviour classified as "preserve" in docs/preservation_contract.md (policy v3,
docs/policy.md). Known defects K1 and K2 are written against the approved policy and marked
expectedFailure, so they stay visible and a fix shows up as an unexpected success. Uncertain behaviour
(U1: how cents are handled) is deliberately not asserted. See NOTES.md for other suspect behaviour.

Run from the repository root with:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from eligibility import Store, decide, read_decision  # noqa: E402


def make_request(drop=(), **overrides):
    """A complete, eligible request unless overridden. Fields named in `drop` are removed entirely."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 1000,
    }
    request.update(overrides)
    for field in drop:
        del request[field]
    return request


class CompleteRequestTests(unittest.TestCase):
    def test_complete_eligible_request(self):
        decision = decide(make_request(), Store())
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


class RequiredFieldTests(unittest.TestCase):
    """Policy 1 (P1). Income is excluded here: its handling is known defect K2."""

    def test_missing_field_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(field=field, case="absent"):
                decision = decide(make_request(drop=(field,)), Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])

    def test_empty_field_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for empty in (None, ""):
                with self.subTest(field=field, value=empty):
                    decision = decide(make_request(**{field: empty}), Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_incomplete_request_gets_no_reasons(self):
        # Under 18 and missing a field: not decided, so no AGE reason.
        decision = decide(make_request(drop=("applicant_id",), age=17), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_missing_fields_listed_in_policy_order(self):
        # Dict keys are supplied in reverse order; the listed order must still be the policy order.
        request = {
            "income": 1000,
            "household_size": "",
            "age": None,
            "applicant_id": "",
            "request_id": None,
        }
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(
            decision["missing"], ["request_id", "applicant_id", "age", "household_size"]
        )


class AgeRuleTests(unittest.TestCase):
    """Policy 2 (P2)."""

    def test_applicant_under_18_is_ineligible_with_age(self):
        decision = decide(make_request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_applicant_of_18_is_not_refused_on_age(self):
        decision = decide(make_request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class IncomeThresholdTests(unittest.TestCase):
    """Policy 3 (P3). Incomes are chosen one euro either side of each threshold, so the exact
    boundary (known defect K1) is not asserted here."""

    THRESHOLDS = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000, 6: 51000}

    def test_income_below_threshold_is_eligible(self):
        for size, threshold in self.THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(
                    make_request(household_size=size, income=threshold - 1), Store()
                )
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_above_threshold_is_ineligible_with_income(self):
        for size, threshold in self.THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(
                    make_request(household_size=size, income=threshold + 1), Store()
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_zero_income_is_eligible(self):
        decision = decide(make_request(income=0), Store())
        self.assertEqual(decision["status"], "eligible")


class ReasonOrderTests(unittest.TestCase):
    """Policy 4 (P4)."""

    def test_age_and_income_reasons_listed_in_order(self):
        decision = decide(make_request(age=16, household_size=1, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class RetryTests(unittest.TestCase):
    """Policy 5 (P5)."""

    def test_retry_returns_recorded_decision_and_records_nothing(self):
        store = Store()
        first = decide(make_request(), store)
        history_before = list(store.history)
        decisions_before = dict(store.decisions)

        second = decide(make_request(), store)

        self.assertEqual(second, first)
        self.assertEqual(store.history, history_before)
        self.assertEqual(store.decisions, decisions_before)

    def test_retry_with_changed_body_returns_original_decision(self):
        store = Store()
        first = decide(make_request(age=16), store)
        self.assertEqual(first["reasons"], ["AGE"])
        history_before = list(store.history)

        retry = decide(make_request(age=30, income=1000), store)

        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "ineligible")
        self.assertEqual(store.history, history_before)


class AuditHistoryTests(unittest.TestCase):
    """Policy 6 (P6)."""

    def test_every_new_decision_is_appended_to_history(self):
        store = Store()
        decide(make_request(request_id="a"), store)
        decide(make_request(request_id="b", age=16), store)
        decide(make_request(request_id="c", household_size=1, income=50000), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
                {"seq": 3, "request_id": "c", "status": "ineligible"},
            ],
        )


class ReadAccessTests(unittest.TestCase):
    """Policy 7 (P7): a caseworker or the applicant may read a decision; anyone else is refused."""

    def setUp(self):
        self.store = Store()
        self.decision = decide(make_request(), self.store)

    def test_caseworker_can_read_any_decision(self):
        got = read_decision("req-1", self.store, {"role": "caseworker", "id": "cw-7"})
        self.assertEqual(got, self.decision)

    def test_applicant_can_read_own_decision(self):
        got = read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(got, self.decision)

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "app-2"})

    def test_applicant_role_with_other_id_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "applicant", "id": "app-2"})

    def test_other_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "auditor", "id": "aud-1"})

    def test_reader_without_id_is_refused_for_complete_decision(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {})


class KnownDefectTests(unittest.TestCase):
    """Known defects from docs/preservation_contract.md. Each test states the approved behaviour and is
    expected to fail until the defect is fixed. When a fix lands, the test reports as an unexpected
    success: remove the decorator then."""

    @unittest.expectedFailure
    def test_k1_income_equal_to_threshold_is_eligible(self):
        # Known defect K1: income exactly at the threshold is decided ineligible/INCOME; policy 3 says
        # "at or below the threshold is eligible". Fix planned.
        decision = decide(make_request(household_size=1, income=20000), Store())
        self.assertEqual(decision["status"], "eligible")
        decision = decide(make_request(request_id="req-2", household_size=2, income=27000), Store())
        self.assertEqual(decision["status"], "eligible")

    @unittest.expectedFailure
    def test_k2_missing_income_makes_request_incomplete(self):
        # Known defect K2: a request without income is decided as if income were 0; policy 1 says it is
        # incomplete with missing == ["income"]. Fix planned.
        request = make_request(drop=("income",))
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])
        decision = decide(make_request(request_id="req-2", income=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


if __name__ == "__main__":
    unittest.main()

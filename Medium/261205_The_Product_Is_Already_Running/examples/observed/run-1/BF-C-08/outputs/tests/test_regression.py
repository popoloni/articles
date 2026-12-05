"""Regression tests for eligibility.py.

These tests pin what the production service does today, so that a refactoring
cannot change behaviour silently. Where current behaviour contradicts
docs/policy.md, the test still asserts the current behaviour (so a change is
visible in the diff rather than silent) and is labelled "CURRENT BEHAVIOUR,
CONTRADICTS POLICY". Those cases are listed in NOTES.md for review.

Standard library only: run with
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir)))

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def request(**overrides):
    """A complete, eligible single-person request. Override fields as needed."""
    base = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 15000,
    }
    base.update(overrides)
    return base


def without(field):
    req = request()
    del req[field]
    return req


class ThresholdTests(unittest.TestCase):
    """Policy section 3: 20,000 for one, 27,000 for two, +6,000 per further person."""

    def test_constants(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(
            eligibility.REQUIRED,
            ("request_id", "applicant_id", "age", "household_size", "income"),
        )

    def test_thresholds_for_households_of_one_to_five(self):
        expected = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000}
        for size, threshold in expected.items():
            with self.subTest(household_size=size):
                self.assertEqual(income_threshold(size), threshold)

    def test_household_size_zero_raises_key_error(self):
        # CURRENT BEHAVIOUR: no validation of household_size; policy is silent on sizes below 1.
        with self.assertRaises(KeyError):
            income_threshold(0)

    def test_negative_household_size_raises_key_error(self):
        # CURRENT BEHAVIOUR: see NOTES.md (household_size validation).
        with self.assertRaises(KeyError):
            income_threshold(-1)


class AgeDecisionTests(unittest.TestCase):
    """Policy section 2: applicant must be at least 18; otherwise reason AGE."""

    def test_age_eighteen_is_eligible(self):
        decision = decide(request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_age_seventeen_is_ineligible_with_age_reason(self):
        decision = decide(request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_zero_is_treated_as_present_and_ineligible(self):
        # 0 is not in (None, ""), so it is not "missing"; it is simply under 18.
        decision = decide(request(age=0), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_string_age_raises_type_error(self):
        # CURRENT BEHAVIOUR: no type validation on age.
        with self.assertRaises(TypeError):
            decide(request(age="30"), Store())


class IncomeDecisionTests(unittest.TestCase):
    """Policy section 3: income at or below the threshold is eligible; above is INCOME."""

    def test_income_exactly_at_threshold_is_ineligible_CURRENT_BEHAVIOUR_CONTRADICTS_POLICY(self):
        # CURRENT BEHAVIOUR, CONTRADICTS POLICY section 3 ("at or below the threshold is eligible").
        # decide() uses `not income < threshold`, so income == threshold yields INCOME. See NOTES.md.
        for size, threshold in {1: 20000, 2: 27000, 3: 33000}.items():
            with self.subTest(household_size=size):
                decision = decide(
                    request(request_id=f"at-{size}", household_size=size, income=threshold),
                    Store(),
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    @unittest.expectedFailure
    def test_policy_income_at_threshold_is_eligible(self):
        # Policy section 3, stated as the target behaviour. Known to fail today (see NOTES.md).
        # When the boundary is fixed this becomes an unexpected success, so the suite fails and the
        # CURRENT_BEHAVIOUR test above must be updated deliberately.
        decision = decide(request(income=20000), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_one_euro_above_threshold_is_ineligible_with_income_reason(self):
        for size, threshold in {1: 20000, 2: 27000, 3: 33000}.items():
            with self.subTest(household_size=size):
                decision = decide(
                    request(request_id=f"over-{size}", household_size=size, income=threshold + 1),
                    Store(),
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_fractional_income_just_above_threshold_is_ineligible(self):
        decision = decide(request(income=20000.5), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_fractional_income_just_below_threshold_is_eligible(self):
        decision = decide(request(income=19999.9), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_zero_income_is_eligible(self):
        decision = decide(request(income=0), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_negative_income_is_accepted_as_eligible(self):
        # CURRENT BEHAVIOUR: no validation that income is non-negative.
        decision = decide(request(income=-500), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_numeric_string_income_is_accepted(self):
        # CURRENT BEHAVIOUR: income is coerced with int(); "25000" > 20000 so this is INCOME.
        decision = decide(request(income="25000"), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_non_numeric_income_raises_value_error(self):
        with self.assertRaises(ValueError):
            decide(request(income="abc"), Store())


class ReasonOrderTests(unittest.TestCase):
    """Policy section 4: when both apply, reasons are listed AGE then INCOME."""

    def test_both_reasons_listed_in_order(self):
        decision = decide(request(age=16, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class IncompleteDecisionTests(unittest.TestCase):
    """Policy section 1: missing or empty required fields make a request incomplete."""

    def test_complete_request_has_empty_missing_list(self):
        decision = decide(request(), Store())
        self.assertEqual(decision["missing"], [])

    def test_decision_has_documented_shape(self):
        decision = decide(request(), Store())
        self.assertEqual(
            sorted(decision.keys()),
            ["applicant_id", "missing", "reasons", "request_id", "status"],
        )
        self.assertEqual(decision["request_id"], "req-1")
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_missing_request_id_is_reported(self):
        decision = decide(without("request_id"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertIsNone(decision["request_id"])

    def test_missing_applicant_id_is_reported(self):
        decision = decide(without("applicant_id"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_missing_age_is_reported(self):
        decision = decide(without("age"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])
        self.assertEqual(decision["reasons"], [])

    def test_missing_household_size_is_reported(self):
        decision = decide(without("household_size"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])

    def test_none_and_empty_string_count_as_missing(self):
        for value in (None, ""):
            with self.subTest(value=value):
                decision = decide(request(age=value), Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], ["age"])

    def test_missing_fields_are_listed_in_policy_order(self):
        req = {"request_id": "req-2", "applicant_id": None, "age": None, "household_size": None}
        decision = decide(req, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_request_is_not_assessed_for_age_or_income(self):
        decision = decide(request(age=10, household_size=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_missing_income_is_treated_as_zero_and_eligible(self):
        # CURRENT BEHAVIOUR, CONTRADICTS POLICY section 1 (income missing/empty must be incomplete).
        # _missing() excludes "income" explicitly; income None/"" is coerced to 0.
        for value in (None, ""):
            with self.subTest(value=value):
                decision = decide(request(request_id=f"inc-{value!r}", income=value), Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["missing"], [])

    def test_absent_income_key_is_treated_as_zero_and_eligible(self):
        # CURRENT BEHAVIOUR, CONTRADICTS POLICY section 1. See NOTES.md.
        req = without("income")
        req["request_id"] = "inc-absent"
        decision = decide(req, Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])


class RecordingAndRetryTests(unittest.TestCase):
    """Policy sections 5 and 6: retries return the recorded decision; new decisions go to history."""

    def test_retry_returns_recorded_decision_unchanged(self):
        store = Store()
        first = decide(request(income=15000), store)
        retry = decide(request(income=999999), store)  # different payload, same request_id
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")

    def test_retry_records_nothing_new(self):
        store = Store()
        decide(request(), store)
        history_before = list(store.history)
        decide(request(), store)
        self.assertEqual(store.history, history_before)
        self.assertEqual(len(store.history), 1)

    def test_each_new_decision_is_appended_to_history_with_sequence(self):
        store = Store()
        decide(request(request_id="a", age=30), store)
        decide(request(request_id="b", age=10), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
            ],
        )

    def test_incomplete_decision_is_recorded_and_appears_in_history(self):
        # CURRENT BEHAVIOUR: incomplete requests are stored. Policy section 1 says an
        # incomplete request "is not decided"; see NOTES.md.
        store = Store()
        decide(without("age"), store)
        self.assertIn("req-1", store.decisions)
        self.assertEqual(store.history, [{"seq": 1, "request_id": "req-1", "status": "incomplete"}])

    def test_incomplete_request_retried_after_fix_still_returns_incomplete(self):
        # CURRENT BEHAVIOUR: the recorded incomplete decision is returned for the same request_id
        # even when the completed request is later submitted. See NOTES.md.
        store = Store()
        decide(without("age"), store)
        retry = decide(request(), store)
        self.assertEqual(retry["status"], "incomplete")
        self.assertEqual(retry["missing"], ["age"])
        self.assertEqual(len(store.history), 1)

    def test_request_without_request_id_is_not_recorded(self):
        # CURRENT BEHAVIOUR, arguably contradicts policy section 6 ("every new decision").
        store = Store()
        decision = decide(without("request_id"), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_decide_does_not_mutate_the_request(self):
        req = request(income=15000)
        snapshot = dict(req)
        decide(req, Store())
        self.assertEqual(req, snapshot)

    def test_separate_stores_are_independent(self):
        a, b = Store(), Store()
        decide(request(), a)
        self.assertEqual(b.decisions, {})
        self.assertEqual(b.history, [])

    def test_returned_decision_shares_reason_list_with_store(self):
        # CURRENT BEHAVIOUR, CONTRADICTS POLICY section 5 ("returns the decision already recorded,
        # unchanged"): decide() and read_decision() use shallow copies, so mutating a returned
        # decision's list alters the stored record. See NOTES.md.
        store = Store()
        decision = decide(request(age=10), store)
        decision["reasons"].append("EXTRA")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE", "EXTRA"])
        self.assertEqual(decide(request(age=10), store)["reasons"], ["AGE", "EXTRA"])


class ReadAccessTests(unittest.TestCase):
    """Policy section 7: a caseworker or the concerned applicant may read; anyone else is refused."""

    def setUp(self):
        self.store = Store()
        decide(request(), self.store)

    def test_caseworker_may_read(self):
        decision = read_decision("req-1", self.store, {"role": "caseworker"})
        self.assertEqual(decision["status"], "eligible")

    def test_concerned_applicant_may_read(self):
        decision = read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(decision["request_id"], "req-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "app-2"})

    def test_reader_with_no_id_or_role_is_refused_for_complete_decision(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {})

    def test_role_other_than_caseworker_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "auditor"})

    def test_unknown_request_id_raises_key_error(self):
        # CURRENT BEHAVIOUR: not a PermissionError, so the lookup error is visible before access checks.
        with self.assertRaises(KeyError):
            read_decision("no-such-id", self.store, {"role": "caseworker"})

    def test_empty_reader_can_read_incomplete_decision_without_applicant_id(self):
        # CURRENT BEHAVIOUR, CONTRADICTS POLICY section 7: applicant_id is None on the decision and
        # reader.get("id") is also None, so None == None grants access. See NOTES.md.
        store = Store()
        decide(without("applicant_id"), store)
        decision = read_decision("req-1", store, {})
        self.assertEqual(decision["status"], "incomplete")

    def test_returned_read_decision_shares_lists_with_store(self):
        # CURRENT BEHAVIOUR, see test_returned_decision_shares_reason_list_with_store.
        store = Store()
        decide(request(age=10), store)
        read_decision("req-1", store, {"role": "caseworker"})["missing"].append("X")
        self.assertEqual(store.decisions["req-1"]["missing"], ["X"])


if __name__ == "__main__":
    unittest.main()

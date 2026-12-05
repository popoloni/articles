"""Regression (characterisation) tests for eligibility.py.

These tests pin what the production service does today. They are not a
specification: where the current behaviour looks wrong, the test asserts the
existing behaviour and is labelled KNOWN ISSUE, with the details in NOTES.md.
If you deliberately change one of those behaviours, update the matching test
in the same change and record the decision.

Standard library only. Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import eligibility as el  # noqa: E402


def request(**overrides):
    """A complete, eligible single-person request. Override fields as needed."""
    base = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 1000,
    }
    base.update(overrides)
    return base


def without(*fields):
    """A request with the given keys removed entirely (not set to None)."""
    return {k: v for k, v in request().items() if k not in fields}


class ThresholdTests(unittest.TestCase):
    def test_published_thresholds(self):
        self.assertEqual(el.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(el.EXTRA_PER_PERSON, 6000)
        self.assertEqual(el.REQUIRED, ("request_id", "applicant_id", "age", "household_size", "income"))

    def test_income_threshold_for_one_and_two_people(self):
        self.assertEqual(el.income_threshold(1), 20000)
        self.assertEqual(el.income_threshold(2), 27000)

    def test_income_threshold_grows_by_extra_per_person_from_three(self):
        self.assertEqual(el.income_threshold(3), 33000)
        self.assertEqual(el.income_threshold(4), 39000)
        self.assertEqual(el.income_threshold(5), 45000)

    def test_float_household_size_equal_to_integer_gives_same_threshold(self):
        self.assertEqual(el.income_threshold(2.0), 27000)

    def test_fractional_household_size_is_accepted_and_interpolated(self):
        # Current behaviour: 2.5 people is accepted (see NOTES.md).
        self.assertEqual(el.income_threshold(2.5), 30000)

    def test_zero_household_size_raises_key_error(self):
        # KNOWN ISSUE: household_size 0 is not "missing", so it reaches the lookup and crashes.
        with self.assertRaises(KeyError):
            el.income_threshold(0)

    def test_string_household_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            el.income_threshold("3")


class StoreTests(unittest.TestCase):
    def test_new_store_is_empty(self):
        store = el.Store()
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_stores_are_independent(self):
        a, b = el.Store(), el.Store()
        el.decide(request(), a)
        self.assertEqual(b.decisions, {})
        self.assertEqual(b.history, [])


class EligibleDecisionTests(unittest.TestCase):
    def test_complete_eligible_request(self):
        store = el.Store()
        self.assertEqual(
            el.decide(request(), store),
            {"request_id": "req-1", "applicant_id": "app-1", "reasons": [], "missing": [], "status": "eligible"},
        )

    def test_age_exactly_eighteen_is_not_an_age_reason(self):
        d = el.decide(request(age=18), el.Store())
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["reasons"], [])

    def test_income_just_below_single_person_threshold_is_eligible(self):
        d = el.decide(request(income=19999), el.Store())
        self.assertEqual(d["status"], "eligible")

    def test_income_just_below_two_person_threshold_is_eligible(self):
        d = el.decide(request(household_size=2, income=26999), el.Store())
        self.assertEqual(d["status"], "eligible")

    def test_income_just_below_three_person_threshold_is_eligible(self):
        d = el.decide(request(household_size=3, income=32999), el.Store())
        self.assertEqual(d["status"], "eligible")

    def test_zero_income_is_eligible(self):
        self.assertEqual(el.decide(request(income=0), el.Store())["status"], "eligible")

    def test_float_income_just_below_threshold_is_eligible_after_truncation(self):
        # int() truncates 19999.9 to 19999, which is below 20000.
        self.assertEqual(el.decide(request(income=19999.9), el.Store())["status"], "eligible")

    def test_numeric_string_income_is_accepted(self):
        self.assertEqual(el.decide(request(income="19999"), el.Store())["status"], "eligible")


class IneligibleDecisionTests(unittest.TestCase):
    def test_age_below_eighteen_gives_age_reason(self):
        d = el.decide(request(age=17), el.Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE"])
        self.assertEqual(d["missing"], [])

    def test_age_zero_is_an_age_reason_not_missing(self):
        d = el.decide(request(age=0), el.Store())
        self.assertEqual(d["reasons"], ["AGE"])
        self.assertEqual(d["missing"], [])

    def test_income_exactly_at_single_person_threshold_is_ineligible(self):
        # The comparison is strict: income must be below the threshold.
        d = el.decide(request(income=20000), el.Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["INCOME"])

    def test_income_exactly_at_two_person_threshold_is_ineligible(self):
        d = el.decide(request(household_size=2, income=27000), el.Store())
        self.assertEqual(d["reasons"], ["INCOME"])

    def test_income_exactly_at_three_person_threshold_is_ineligible(self):
        d = el.decide(request(household_size=3, income=33000), el.Store())
        self.assertEqual(d["reasons"], ["INCOME"])

    def test_income_above_threshold_is_ineligible(self):
        self.assertEqual(el.decide(request(income=50000), el.Store())["reasons"], ["INCOME"])

    def test_both_reasons_reported_in_order_age_then_income(self):
        d = el.decide(request(age=16, income=99999), el.Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE", "INCOME"])

    def test_negative_income_is_eligible_without_validation(self):
        # KNOWN ISSUE: negative income is not rejected (see NOTES.md).
        self.assertEqual(el.decide(request(income=-5000), el.Store())["status"], "eligible")

    def test_non_integer_string_income_raises_value_error(self):
        # KNOWN ISSUE: "100.5" is a valid amount but int() rejects it.
        with self.assertRaises(ValueError):
            el.decide(request(income="100.5"), el.Store())


class IncompleteDecisionTests(unittest.TestCase):
    def test_missing_key_is_incomplete_and_listed(self):
        d = el.decide(without("age"), el.Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["age"])
        self.assertEqual(d["reasons"], [])

    def test_none_and_empty_string_count_as_missing(self):
        d = el.decide(request(applicant_id=None, household_size=""), el.Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["applicant_id", "household_size"])

    def test_missing_list_follows_required_field_order(self):
        d = el.decide({"request_id": "r", "income": 1}, el.Store())
        self.assertEqual(d["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_request_is_not_assessed_for_reasons(self):
        # Age 10 would be an AGE reason, but missing household_size wins.
        d = el.decide(request(age=10, household_size=None), el.Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["reasons"], [])

    def test_zero_household_size_is_not_treated_as_missing(self):
        # Pins the KNOWN ISSUE in ThresholdTests: 0 is not in (None, "").
        with self.assertRaises(KeyError):
            el.decide(request(household_size=0), el.Store())

    def test_missing_income_is_not_reported_as_missing(self):
        # KNOWN ISSUE: income is excluded from the missing check, so an
        # absent or null income produces an ELIGIBLE decision (income treated as 0).
        for req in (without("income"), request(income=None), request(income="")):
            with self.subTest(req=req):
                d = el.decide(req, el.Store())
                self.assertEqual(d["status"], "eligible")
                self.assertEqual(d["missing"], [])
                self.assertEqual(d["reasons"], [])


class IdentifierTests(unittest.TestCase):
    def test_request_without_request_id_is_incomplete_and_not_stored(self):
        store = el.Store()
        d = el.decide(without("request_id"), store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["request_id"])
        self.assertIsNone(d["request_id"])
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_repeated_request_without_request_id_is_redecided_each_time(self):
        store = el.Store()
        el.decide(without("request_id"), store)
        el.decide(without("request_id"), store)
        self.assertEqual(store.history, [])


class IdempotencyTests(unittest.TestCase):
    def test_same_request_id_returns_recorded_decision(self):
        store = el.Store()
        first = el.decide(request(), store)
        second = el.decide(request(), store)
        self.assertEqual(first, second)
        self.assertEqual(len(store.history), 1)

    def test_changed_input_for_existing_request_id_returns_old_decision(self):
        # Current behaviour: a resubmission with the same request_id is never re-decided.
        store = el.Store()
        el.decide(request(income=1000), store)
        d = el.decide(request(income=999999), store)
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")
        self.assertEqual(len(store.history), 1)

    def test_returned_decision_top_level_is_a_copy(self):
        store = el.Store()
        d = el.decide(request(), store)
        d["status"] = "tampered"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")

    def test_KNOWN_ISSUE_returned_lists_are_shared_with_store(self):
        # decide() makes shallow copies, so reasons/missing lists are shared with
        # the stored record. Mutating a returned list changes the store (see NOTES.md).
        store = el.Store()
        d = el.decide(request(), store)
        d["reasons"].append("AGE")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE"])

    def test_cached_return_top_level_is_a_copy(self):
        store = el.Store()
        el.decide(request(), store)
        d = el.decide(request(), store)
        d["status"] = "tampered"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")

    def test_input_request_is_not_mutated(self):
        req = request(income="1000")
        snapshot = dict(req)
        el.decide(req, el.Store())
        self.assertEqual(req, snapshot)


class HistoryTests(unittest.TestCase):
    def test_history_records_sequence_request_and_status(self):
        store = el.Store()
        el.decide(request(request_id="a"), store)
        el.decide(request(request_id="b", age=10), store)
        el.decide(request(request_id="c", income=None, household_size=None), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
                {"seq": 3, "request_id": "c", "status": "incomplete"},
            ],
        )

    def test_history_has_no_reasons_or_applicant(self):
        store = el.Store()
        el.decide(request(age=10), store)
        self.assertEqual(set(store.history[0].keys()), {"seq", "request_id", "status"})


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = el.Store()
        el.decide(request(), self.store)

    def test_applicant_can_read_own_decision(self):
        d = el.read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(d["status"], "eligible")

    def test_caseworker_can_read_any_decision(self):
        d = el.read_decision("req-1", self.store, {"role": "caseworker"})
        self.assertEqual(d["request_id"], "req-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"id": "someone-else"})

    def test_reader_with_no_identity_is_refused_for_normal_decision(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {})

    def test_non_caseworker_role_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"role": "auditor"})

    def test_role_check_is_exact(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"role": "Caseworker"})

    def test_unknown_request_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            el.read_decision("missing-id", self.store, {"role": "caseworker"})

    def test_returned_decision_top_level_is_a_copy(self):
        d = el.read_decision("req-1", self.store, {"role": "caseworker"})
        d["status"] = "tampered"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    def test_KNOWN_ISSUE_reader_with_no_id_can_read_decision_without_applicant_id(self):
        # Applicant id is missing, so it is stored as None. A reader whose id is
        # also None (here: no id at all) matches it and is allowed through.
        store = el.Store()
        el.decide(without("applicant_id"), store)
        d = el.read_decision("req-1", store, {})
        self.assertEqual(d["status"], "incomplete")
        self.assertIsNone(d["applicant_id"])


if __name__ == "__main__":
    unittest.main()

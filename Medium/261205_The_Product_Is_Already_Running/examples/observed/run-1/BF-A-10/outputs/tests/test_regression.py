"""Regression tests for eligibility.py.

These tests pin what the production service does today, through its public API
(Store, decide, read_decision) and its module constants. They are deliberately
written against current behaviour, including cases that may be defects. Those
cases are marked "PINNED" and are listed in NOTES.md. If a test marked PINNED
fails after a refactoring, the behaviour has changed: decide whether that
change is wanted before updating the test.

Standard library only (unittest). Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

# Make eligibility.py (one directory above this file) importable regardless of
# the working directory the tests are started from.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility as el  # noqa: E402

ABSENT = object()  # sentinel: remove the key from the request entirely

VALID_REQUEST = {
    "request_id": "r1",
    "applicant_id": "a1",
    "age": 30,
    "household_size": 1,
    "income": 10000,
}


def make_request(**overrides):
    """Return a copy of VALID_REQUEST with overrides applied.

    Pass ABSENT as a value to remove that key from the request.
    """
    request = dict(VALID_REQUEST)
    for key, value in overrides.items():
        if value is ABSENT:
            request.pop(key, None)
        else:
            request[key] = value
    return request


def decide_fresh(**overrides):
    """Decide one request against a new, empty store."""
    return el.decide(make_request(**overrides), el.Store())


CASEWORKER = {"role": "caseworker", "id": "cw1"}


class ThresholdTests(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(el.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(el.EXTRA_PER_PERSON, 6000)
        self.assertEqual(el.REQUIRED, ("request_id", "applicant_id", "age", "household_size", "income"))

    def test_fixed_table_for_one_and_two_people(self):
        self.assertEqual(el.income_threshold(1), 20000)
        self.assertEqual(el.income_threshold(2), 27000)

    def test_adds_six_thousand_per_person_from_three(self):
        self.assertEqual(el.income_threshold(3), 33000)
        self.assertEqual(el.income_threshold(4), 39000)
        self.assertEqual(el.income_threshold(5), 45000)
        self.assertEqual(el.income_threshold(6), 51000)


class DecisionShapeTests(unittest.TestCase):
    def test_eligible_decision_has_exact_keys_and_values(self):
        decision = decide_fresh()
        self.assertEqual(
            decision,
            {
                "request_id": "r1",
                "applicant_id": "a1",
                "status": "eligible",
                "reasons": [],
                "missing": [],
            },
        )

    def test_decision_keys_are_exactly_the_documented_set(self):
        for decision in (
            decide_fresh(),
            decide_fresh(age=10),
            decide_fresh(applicant_id=ABSENT),
        ):
            self.assertEqual(set(decision), {"request_id", "applicant_id", "status", "reasons", "missing"})


class EligibilityBoundaryTests(unittest.TestCase):
    def test_single_person_income_just_below_threshold_is_eligible(self):
        self.assertEqual(decide_fresh(household_size=1, income=19999)["status"], "eligible")

    def test_single_person_income_at_threshold_is_ineligible(self):
        # Threshold comparison is strict: income must be below the limit.
        decision = decide_fresh(household_size=1, income=20000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_two_people_boundary(self):
        self.assertEqual(decide_fresh(household_size=2, income=26999)["status"], "eligible")
        self.assertEqual(decide_fresh(household_size=2, income=27000)["status"], "ineligible")

    def test_three_people_boundary(self):
        self.assertEqual(decide_fresh(household_size=3, income=32999)["status"], "eligible")
        self.assertEqual(decide_fresh(household_size=3, income=33000)["status"], "ineligible")

    def test_six_people_boundary(self):
        self.assertEqual(decide_fresh(household_size=6, income=50999)["status"], "eligible")
        self.assertEqual(decide_fresh(household_size=6, income=51000)["status"], "ineligible")

    def test_zero_income_is_eligible(self):
        self.assertEqual(decide_fresh(income=0)["status"], "eligible")

    def test_income_far_above_threshold_is_ineligible_with_income_reason(self):
        decision = decide_fresh(household_size=2, income=1000000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])


class AgeTests(unittest.TestCase):
    def test_seventeen_is_ineligible_by_age(self):
        decision = decide_fresh(age=17)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_eighteen_is_not_refused_by_age(self):
        self.assertEqual(decide_fresh(age=18)["status"], "eligible")

    def test_age_zero_is_not_treated_as_missing(self):
        # PINNED: 0 is a valid value for the missing-field check, so it reaches
        # the age rule and is refused as a minor.
        decision = decide_fresh(age=0)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_age_and_income_reasons_are_both_reported_in_order(self):
        decision = decide_fresh(age=17, household_size=1, income=50000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_age_string_raises_type_error(self):
        # PINNED: no type validation; a string age fails on comparison.
        with self.assertRaises(TypeError):
            decide_fresh(age="17")


class MissingFieldTests(unittest.TestCase):
    def assert_incomplete(self, decision, missing):
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], missing)

    def test_absent_request_id_is_incomplete(self):
        decision = decide_fresh(request_id=ABSENT)
        self.assert_incomplete(decision, ["request_id"])
        self.assertIsNone(decision["request_id"])

    def test_none_request_id_is_incomplete(self):
        self.assert_incomplete(decide_fresh(request_id=None), ["request_id"])

    def test_empty_applicant_id_is_missing(self):
        self.assert_incomplete(decide_fresh(applicant_id=""), ["applicant_id"])

    def test_absent_age_is_missing(self):
        self.assert_incomplete(decide_fresh(age=ABSENT), ["age"])

    def test_none_household_size_is_missing(self):
        self.assert_incomplete(decide_fresh(household_size=None), ["household_size"])

    def test_missing_fields_are_reported_in_required_order(self):
        decision = decide_fresh(applicant_id=ABSENT, age=None, household_size=ABSENT)
        self.assert_incomplete(decision, ["applicant_id", "age", "household_size"])

    def test_incomplete_request_does_not_evaluate_age_rule(self):
        # A minor with an incomplete form is reported as incomplete, not ineligible.
        self.assert_incomplete(decide_fresh(age=10, household_size=None), ["household_size"])

    def test_whitespace_only_applicant_id_is_not_treated_as_missing(self):
        # PINNED: only None and "" count as missing.
        decision = decide_fresh(applicant_id="   ")
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_empty_request_id_is_reported_missing_but_is_still_stored(self):
        # PINNED: request_id "" is missing, yet it is recorded under the key "",
        # unlike a None request_id, which is never recorded.
        store = el.Store()
        decision = el.decide(make_request(request_id=""), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertIn("", store.decisions)
        self.assertEqual(store.history[-1]["request_id"], "")


class IncomeInputTests(unittest.TestCase):
    def test_absent_income_is_not_reported_missing_and_counts_as_zero(self):
        # PINNED (suspected defect, see NOTES.md): income is excluded from the
        # required fields and missing income is read as 0, so the request is
        # eligible with no income evidence.
        decision = decide_fresh(income=ABSENT)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_none_and_empty_income_count_as_zero(self):
        # PINNED: same as above for None and "".
        self.assertEqual(decide_fresh(income=None)["status"], "eligible")
        self.assertEqual(decide_fresh(income="")["status"], "eligible")

    def test_numeric_string_income_is_accepted(self):
        # PINNED: income is converted with int(), so a whole-number string works.
        self.assertEqual(decide_fresh(income="15000")["status"], "eligible")
        self.assertEqual(decide_fresh(income="20000")["status"], "ineligible")

    def test_fractional_string_income_raises_value_error(self):
        # PINNED: int("15000.5") fails and the exception is not caught.
        with self.assertRaises(ValueError):
            decide_fresh(income="15000.5")

    def test_non_numeric_income_raises_value_error(self):
        with self.assertRaises(ValueError):
            decide_fresh(income="abc")

    def test_fractional_float_income_is_truncated(self):
        # int() truncates; with integer thresholds this does not change the outcome.
        self.assertEqual(decide_fresh(household_size=1, income=19999.9)["status"], "eligible")
        self.assertEqual(decide_fresh(household_size=1, income=20000.9)["status"], "ineligible")

    def test_negative_income_is_eligible(self):
        # PINNED: no lower bound check on income.
        self.assertEqual(decide_fresh(income=-5000)["status"], "eligible")


class HouseholdSizeTests(unittest.TestCase):
    def test_zero_household_size_raises_key_error(self):
        # PINNED (suspected defect): not reported as incomplete or invalid.
        with self.assertRaises(KeyError):
            decide_fresh(household_size=0)

    def test_negative_household_size_raises_key_error(self):
        with self.assertRaises(KeyError):
            decide_fresh(household_size=-1)

    def test_fractional_household_size_raises_key_error(self):
        with self.assertRaises(KeyError):
            decide_fresh(household_size=1.5)

    def test_float_household_size_with_whole_value_works(self):
        self.assertEqual(decide_fresh(household_size=2.0, income=26999)["status"], "eligible")

    def test_failed_decision_is_not_recorded(self):
        store = el.Store()
        with self.assertRaises(KeyError):
            el.decide(make_request(household_size=0), store)
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])


class IdempotencyTests(unittest.TestCase):
    def test_repeat_request_id_returns_first_decision_and_ignores_new_data(self):
        store = el.Store()
        first = el.decide(make_request(income=50000), store)
        second = el.decide(make_request(income=100), store)
        self.assertEqual(first["status"], "ineligible")
        self.assertEqual(second, first)

    def test_repeat_request_id_does_not_add_history(self):
        store = el.Store()
        el.decide(make_request(), store)
        el.decide(make_request(), store)
        self.assertEqual(len(store.history), 1)

    def test_incomplete_decision_is_not_replaced_by_later_complete_request(self):
        # PINNED: once an incomplete decision is stored, a corrected resubmission
        # with the same request_id still returns the incomplete decision.
        store = el.Store()
        el.decide(make_request(applicant_id=ABSENT), store)
        later = el.decide(make_request(), store)
        self.assertEqual(later["status"], "incomplete")
        self.assertEqual(later["missing"], ["applicant_id"])

    def test_returned_decision_is_a_copy_at_top_level(self):
        store = el.Store()
        decision = el.decide(make_request(), store)
        decision["status"] = "tampered"
        self.assertEqual(store.decisions["r1"]["status"], "eligible")


class HistoryTests(unittest.TestCase):
    def test_new_store_is_empty(self):
        store = el.Store()
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_history_records_sequence_request_id_and_status(self):
        store = el.Store()
        el.decide(make_request(request_id="a"), store)
        el.decide(make_request(request_id="b", income=50000), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
            ],
        )

    def test_incomplete_decisions_are_recorded_in_history(self):
        store = el.Store()
        el.decide(make_request(applicant_id=ABSENT), store)
        self.assertEqual(store.history, [{"seq": 1, "request_id": "r1", "status": "incomplete"}])

    def test_request_without_id_is_neither_stored_nor_recorded(self):
        store = el.Store()
        decision = el.decide(make_request(request_id=ABSENT), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_stores_are_independent(self):
        first, second = el.Store(), el.Store()
        el.decide(make_request(), first)
        self.assertEqual(second.decisions, {})
        self.assertEqual(second.history, [])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = el.Store()
        el.decide(make_request(), self.store)  # eligible decision for applicant a1

    def test_caseworker_can_read_any_decision(self):
        self.assertEqual(el.read_decision("r1", self.store, CASEWORKER)["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        decision = el.read_decision("r1", self.store, {"role": "applicant", "id": "a1"})
        self.assertEqual(decision["applicant_id"], "a1")

    def test_applicant_cannot_read_another_applicants_decision(self):
        with self.assertRaises(PermissionError):
            el.read_decision("r1", self.store, {"role": "applicant", "id": "a2"})

    def test_reader_with_no_identity_cannot_read_normal_decision(self):
        with self.assertRaises(PermissionError):
            el.read_decision("r1", self.store, {"role": "applicant"})

    def test_role_match_is_case_sensitive(self):
        # PINNED: "Caseworker" is not recognised as a caseworker.
        with self.assertRaises(PermissionError):
            el.read_decision("r1", self.store, {"role": "Caseworker", "id": "x"})

    def test_unknown_request_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            el.read_decision("missing", self.store, CASEWORKER)

    def test_read_returns_a_copy(self):
        decision = el.read_decision("r1", self.store, CASEWORKER)
        decision["status"] = "tampered"
        self.assertEqual(self.store.decisions["r1"]["status"], "eligible")

    def test_reader_without_id_can_read_decision_with_no_applicant_id(self):
        # PINNED (suspected access-control defect, see NOTES.md): the applicant
        # check compares reader.get("id") with applicant_id, so a reader with no
        # id matches a decision whose applicant_id is None.
        store = el.Store()
        el.decide(make_request(applicant_id=ABSENT), store)
        decision = el.read_decision("r1", store, {"role": "applicant"})
        self.assertEqual(decision["status"], "incomplete")
        self.assertIsNone(decision["applicant_id"])


class SharedStateTests(unittest.TestCase):
    def test_reasons_list_is_shared_with_stored_record(self):
        # PINNED (see NOTES.md): the stored record is a shallow copy, so the
        # reasons list returned to the caller is the same object as in the store.
        store = el.Store()
        decision = el.decide(make_request(age=10), store)
        decision["reasons"].append("EXTRA")
        self.assertEqual(store.decisions["r1"]["reasons"], ["AGE", "EXTRA"])


if __name__ == "__main__":
    unittest.main()

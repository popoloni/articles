"""Regression tests for eligibility.py.

These tests pin the behaviour the production service has today, so that a refactoring
cannot change it silently. Where the current behaviour looks wrong or uncertain, the test
still asserts what the code does now and is marked "PINNED" with a pointer to NOTES.md.
If you deliberately change one of those behaviours, update the test and the notes together.

Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision, income_threshold  # noqa: E402


def make_request(**overrides):
    """A complete, valid request for a single adult household of one, well under the threshold."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 35,
        "household_size": 1,
        "income": 1000,
    }
    request.update(overrides)
    return request


class ConstantsTests(unittest.TestCase):
    def test_published_constants(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(
            eligibility.REQUIRED,
            ("request_id", "applicant_id", "age", "household_size", "income"),
        )


class IncomeThresholdTests(unittest.TestCase):
    def test_thresholds_for_small_households(self):
        self.assertEqual(income_threshold(1), 20000)
        self.assertEqual(income_threshold(2), 27000)

    def test_each_person_above_two_adds_6000(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(5), 45000)
        self.assertEqual(income_threshold(10), 27000 + 6000 * 8)

    def test_float_household_size_is_interpolated(self):
        # PINNED: non-integer household sizes are accepted (see NOTES.md).
        self.assertEqual(income_threshold(2.0), 27000)
        self.assertEqual(income_threshold(2.5), 30000)

    def test_zero_household_size_raises_key_error(self):
        # PINNED: household_size 0 is not treated as missing and is not validated (see NOTES.md).
        with self.assertRaises(KeyError):
            income_threshold(0)


class DecideEligibilityTests(unittest.TestCase):
    def decide_one(self, **overrides):
        return decide(make_request(**overrides), Store())

    def test_complete_eligible_request(self):
        decision = self.decide_one()
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], [])
        self.assertEqual(decision["request_id"], "req-1")
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_decision_has_exactly_the_documented_keys(self):
        self.assertEqual(
            set(self.decide_one()),
            {"request_id", "applicant_id", "reasons", "missing", "status"},
        )

    def test_income_just_below_single_person_threshold_is_eligible(self):
        self.assertEqual(self.decide_one(income=19999)["status"], "eligible")

    def test_income_equal_to_threshold_is_ineligible(self):
        # The comparison is strict (income < threshold), so equality is ineligible.
        decision = self.decide_one(income=20000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_two_person_threshold_boundary(self):
        self.assertEqual(self.decide_one(household_size=2, income=26999)["status"], "eligible")
        decision = self.decide_one(household_size=2, income=27000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_five_person_threshold_boundary(self):
        self.assertEqual(self.decide_one(household_size=5, income=44999)["status"], "eligible")
        self.assertEqual(self.decide_one(household_size=5, income=45000)["status"], "ineligible")

    def test_age_17_is_ineligible_with_age_reason(self):
        decision = self.decide_one(age=17)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_18_is_not_an_age_failure(self):
        self.assertEqual(self.decide_one(age=18)["status"], "eligible")

    def test_both_reasons_are_reported_in_order(self):
        decision = self.decide_one(age=10, income=50000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_negative_age_is_treated_as_minor(self):
        # PINNED: negative ages are accepted without validation (see NOTES.md).
        self.assertEqual(self.decide_one(age=-1)["reasons"], ["AGE"])

    def test_income_string_is_coerced_to_int(self):
        self.assertEqual(self.decide_one(income="19999")["status"], "eligible")
        self.assertEqual(self.decide_one(income="20000")["status"], "ineligible")

    def test_fractional_income_is_truncated_before_comparison(self):
        # PINNED: int() truncates, so 19999.9 counts as 19999 (see NOTES.md).
        self.assertEqual(self.decide_one(income=19999.9)["status"], "eligible")
        self.assertEqual(self.decide_one(income=20000.5)["status"], "ineligible")

    def test_non_numeric_income_string_raises_value_error(self):
        # PINNED: malformed income raises instead of producing an incomplete decision (see NOTES.md).
        with self.assertRaises(ValueError):
            self.decide_one(income="abc")

    def test_string_age_raises_type_error(self):
        # PINNED: a string age is not validated and raises (see NOTES.md).
        with self.assertRaises(TypeError):
            self.decide_one(age="17")

    def test_zero_household_size_raises_key_error(self):
        # PINNED: household_size 0 passes the missing check and crashes (see NOTES.md).
        with self.assertRaises(KeyError):
            self.decide_one(household_size=0)

    def test_missing_income_key_is_treated_as_zero_and_eligible(self):
        # PINNED: income is deliberately excluded from the missing check, and an absent
        # or None income is counted as 0, so the request is eligible (see NOTES.md).
        request = make_request()
        del request["income"]
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_none_income_is_treated_as_zero_and_eligible(self):
        # PINNED: see test_missing_income_key_is_treated_as_zero_and_eligible.
        self.assertEqual(self.decide_one(income=None)["status"], "eligible")


class MissingFieldTests(unittest.TestCase):
    def test_none_value_is_missing(self):
        decision = decide(make_request(age=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])
        self.assertEqual(decision["reasons"], [])

    def test_empty_string_is_missing(self):
        decision = decide(make_request(applicant_id=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_absent_keys_are_missing_in_required_order(self):
        decision = decide({"request_id": "req-2", "income": 5}, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])

    def test_zero_is_not_missing(self):
        # A zero age is a value, so it is not missing; it is a minor (see NOTES.md).
        decision = decide(make_request(age=0), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["missing"], [])

    def test_incomplete_request_does_not_evaluate_reasons(self):
        decision = decide(make_request(age=10, household_size=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], ["household_size"])

    def test_missing_request_id_is_incomplete_and_not_stored(self):
        store = Store()
        decision = decide(make_request(request_id=None), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertIsNone(decision["request_id"])
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])


class RecordingTests(unittest.TestCase):
    def test_decision_is_recorded_by_request_id(self):
        store = Store()
        decision = decide(make_request(), store)
        self.assertEqual(store.decisions["req-1"], decision)

    def test_history_records_sequence_request_and_status(self):
        store = Store()
        decide(make_request(request_id="a"), store)
        decide(make_request(request_id="b", income=50000), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
            ],
        )

    def test_history_records_incomplete_decisions(self):
        store = Store()
        decide(make_request(age=None), store)
        self.assertEqual(store.history, [{"seq": 1, "request_id": "req-1", "status": "incomplete"}])

    def test_repeat_request_returns_stored_decision_and_is_not_recorded_again(self):
        store = Store()
        first = decide(make_request(), store)
        second = decide(make_request(), store)
        self.assertEqual(first, second)
        self.assertEqual(len(store.history), 1)

    def test_repeat_request_ignores_changed_input(self):
        # PINNED: the first decision for a request_id is final (see NOTES.md).
        store = Store()
        decide(make_request(income=50000), store)
        decision = decide(make_request(income=1000), store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_incomplete_decision_is_final_even_after_fields_are_supplied(self):
        # PINNED: see test_repeat_request_ignores_changed_input (see NOTES.md).
        store = Store()
        decide(make_request(household_size=None), store)
        decision = decide(make_request(household_size=1), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])

    def test_empty_string_request_id_is_stored_under_empty_key(self):
        # PINNED: "" is recorded, unlike None which is not (see NOTES.md).
        store = Store()
        decision = decide(make_request(request_id=""), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertIn("", store.decisions)
        self.assertEqual(len(store.history), 1)


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(make_request(), self.store)  # req-1, applicant app-1

    def test_caseworker_can_read_any_decision(self):
        decision = read_decision("req-1", self.store, {"role": "caseworker"})
        self.assertEqual(decision["request_id"], "req-1")
        self.assertEqual(decision["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        decision = read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_other_applicant_is_denied(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "someone-else"})

    def test_reader_with_no_role_or_id_is_denied(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {})

    def test_role_match_is_case_sensitive(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "Caseworker"})

    def test_other_roles_are_denied(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "auditor"})

    def test_unknown_request_id_raises_key_error(self):
        # PINNED: a missing id raises KeyError, while an existing id the reader may not see
        # raises PermissionError, so the two cases can be told apart (see NOTES.md).
        with self.assertRaises(KeyError):
            read_decision("no-such-request", self.store, {"role": "caseworker"})

    def test_reader_without_id_can_read_decision_with_null_applicant(self):
        # PINNED: None == None grants access to a reader with no id (see NOTES.md).
        store = Store()
        decide(make_request(request_id="req-x", applicant_id=None), store)
        decision = read_decision("req-x", store, {})
        self.assertEqual(decision["status"], "incomplete")

    def test_returned_decision_is_a_copy_of_the_top_level_dict(self):
        decision = read_decision("req-1", self.store, {"role": "caseworker"})
        decision["status"] = "changed"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    def test_reasons_list_is_shared_with_stored_decision(self):
        # PINNED: the copies are shallow, so the reasons list is shared (see NOTES.md).
        store = Store()
        returned = decide(make_request(age=10), store)
        returned["reasons"].append("TAMPERED")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE", "TAMPERED"])


if __name__ == "__main__":
    unittest.main()

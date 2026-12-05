"""Regression tests for eligibility.py.

These tests pin down what the production eligibility service currently does.
They are characterisation tests: where the current behaviour looks questionable,
the test asserts the current behaviour and is tagged with a note ID (N1, N2, ...)
that refers to NOTES.md. If you change one of those behaviours on purpose, update
the test and the note together.

Run with:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

# Make the module under test importable however the suite is launched.
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def request(**overrides):
    """A complete, clearly eligible request, with optional field overrides."""
    base = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 35,
        "household_size": 1,
        "income": 10000,
    }
    base.update(overrides)
    return base


def without(field):
    """A complete request with one field removed entirely."""
    req = request()
    del req[field]
    return req


class PublicConstantsTest(unittest.TestCase):
    """The policy constants are part of the contract; changing them changes decisions."""

    def test_thresholds_table(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})

    def test_extra_per_person(self):
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)

    def test_required_fields_in_order(self):
        self.assertEqual(
            eligibility.REQUIRED,
            ("request_id", "applicant_id", "age", "household_size", "income"),
        )


class IncomeThresholdTest(unittest.TestCase):

    def test_household_of_one(self):
        self.assertEqual(income_threshold(1), 20000)

    def test_household_of_two(self):
        self.assertEqual(income_threshold(2), 27000)

    def test_each_person_beyond_two_adds_6000(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(5), 45000)
        self.assertEqual(income_threshold(6), 51000)

    def test_large_household_scales_linearly(self):
        self.assertEqual(income_threshold(10), 27000 + 6000 * 8)

    def test_zero_household_raises_key_error(self):
        # N4: household_size 0 is not treated as missing and crashes.
        with self.assertRaises(KeyError):
            income_threshold(0)

    def test_negative_household_raises_key_error(self):
        # N4: negative household sizes crash the same way.
        with self.assertRaises(KeyError):
            income_threshold(-1)


class DecideEligibleTest(unittest.TestCase):

    def test_eligible_single_adult(self):
        decision = decide(request(), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], [])

    def test_decision_carries_request_and_applicant_ids(self):
        decision = decide(request(request_id="R9", applicant_id="A9"), Store())
        self.assertEqual(decision["request_id"], "R9")
        self.assertEqual(decision["applicant_id"], "A9")

    def test_decision_has_exactly_expected_keys(self):
        decision = decide(request(), Store())
        self.assertEqual(
            set(decision), {"request_id", "applicant_id", "reasons", "missing", "status"}
        )

    def test_age_exactly_eighteen_is_not_an_age_reason(self):
        decision = decide(request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertNotIn("AGE", decision["reasons"])

    def test_age_seventeen_is_ineligible_for_age(self):
        decision = decide(request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_income_just_below_single_threshold_is_eligible(self):
        decision = decide(request(income=19999), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_income_exactly_at_single_threshold_is_ineligible(self):
        # The comparison is strict: income must be below the threshold.
        decision = decide(request(income=20000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_income_boundary_for_household_of_two(self):
        self.assertEqual(decide(request(household_size=2, income=26999), Store())["status"], "eligible")
        self.assertEqual(decide(request(household_size=2, income=27000), Store())["status"], "ineligible")

    def test_income_boundary_for_household_of_five(self):
        self.assertEqual(decide(request(household_size=5, income=44999), Store())["status"], "eligible")
        self.assertEqual(decide(request(household_size=5, income=45000), Store())["status"], "ineligible")

    def test_zero_income_is_eligible(self):
        self.assertEqual(decide(request(income=0), Store())["status"], "eligible")

    def test_fractional_income_is_truncated_before_comparison(self):
        # N5: int() truncates, so 19999.9 passes but 20000.9 is treated as 20000 and fails.
        self.assertEqual(decide(request(income=19999.9), Store())["status"], "eligible")
        self.assertEqual(decide(request(income=20000.9), Store())["status"], "ineligible")

    def test_income_given_as_numeric_string_is_accepted(self):
        self.assertEqual(decide(request(income="19999"), Store())["status"], "eligible")
        self.assertEqual(decide(request(income="20000"), Store())["status"], "ineligible")

    def test_negative_income_is_eligible(self):
        # N6: negative income is not rejected.
        self.assertEqual(decide(request(income=-5000), Store())["status"], "eligible")

    def test_age_and_income_both_fail_gives_both_reasons_in_order(self):
        decision = decide(request(age=16, income=30000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class DecideIncompleteTest(unittest.TestCase):

    def test_missing_request_id_is_incomplete(self):
        decision = decide(without("request_id"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])

    def test_missing_applicant_id_is_incomplete(self):
        decision = decide(without("applicant_id"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_missing_age_is_incomplete(self):
        decision = decide(without("age"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_missing_household_size_is_incomplete(self):
        decision = decide(without("household_size"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])

    def test_none_value_counts_as_missing(self):
        decision = decide(request(age=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_empty_string_counts_as_missing(self):
        decision = decide(request(applicant_id=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_missing_list_follows_required_field_order(self):
        decision = decide({}, Store())
        self.assertEqual(decision["missing"], ["request_id", "applicant_id", "age", "household_size"])

    def test_incomplete_decision_has_no_reasons(self):
        decision = decide(request(age=5, household_size=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_missing_income_does_not_make_request_incomplete(self):
        # N1: income is deliberately excluded from REQUIRED-field checks.
        decision = decide(without("income"), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_none_income_is_treated_as_zero_and_is_eligible(self):
        # N1: a None income is silently treated as 0 and so passes the income test.
        decision = decide(request(income=None), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_empty_string_income_is_treated_as_zero_and_is_eligible(self):
        # N1: same as None.
        decision = decide(request(income=""), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_non_numeric_income_raises_value_error(self):
        # N2: a malformed income crashes instead of being reported as incomplete/invalid.
        with self.assertRaises(ValueError):
            decide(request(income="abc"), Store())

    def test_formatted_income_string_raises_value_error(self):
        # N2: thousands separators are not accepted.
        with self.assertRaises(ValueError):
            decide(request(income="25,000"), Store())

    def test_zero_household_size_raises_instead_of_incomplete(self):
        # N4: household_size 0 is not in the missing check, so it crashes.
        with self.assertRaises(KeyError):
            decide(request(household_size=0), Store())

    def test_string_household_size_raises_type_error(self):
        # N3: no type validation on household_size.
        with self.assertRaises(TypeError):
            decide(request(household_size="2"), Store())

    def test_string_age_raises_type_error(self):
        # N3: no type validation on age.
        with self.assertRaises(TypeError):
            decide(request(age="30"), Store())

    def test_age_zero_is_treated_as_under_18(self):
        self.assertEqual(decide(request(age=0), Store())["reasons"], ["AGE"])


class DecideStoreTest(unittest.TestCase):

    def test_decision_is_recorded_by_request_id(self):
        store = Store()
        decision = decide(request(request_id="R1"), store)
        self.assertEqual(store.decisions["R1"], decision)

    def test_history_appends_one_entry_per_new_decision(self):
        store = Store()
        decide(request(request_id="R1"), store)
        decide(request(request_id="R2", age=10), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "R1", "status": "eligible"},
                {"seq": 2, "request_id": "R2", "status": "ineligible"},
            ],
        )

    def test_incomplete_decisions_are_recorded_too(self):
        store = Store()
        decide(request(request_id="R3", age=None), store)
        self.assertIn("R3", store.decisions)
        self.assertEqual(store.history[-1], {"seq": 1, "request_id": "R3", "status": "incomplete"})

    def test_repeat_request_id_returns_original_decision(self):
        # The first decision for a request_id is final. Later requests with the
        # same id are not re-evaluated, even if their content differs.
        store = Store()
        first = decide(request(request_id="R1", income=100), store)
        second = decide(request(request_id="R1", income=999999, age=10), store)
        self.assertEqual(first, second)
        self.assertEqual(second["status"], "eligible")

    def test_repeat_request_id_does_not_add_history(self):
        store = Store()
        decide(request(request_id="R1"), store)
        decide(request(request_id="R1"), store)
        self.assertEqual(len(store.history), 1)

    def test_request_without_id_is_incomplete_and_not_recorded(self):
        store = Store()
        decision = decide({}, store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_request_with_none_id_is_not_recorded(self):
        store = Store()
        decide(request(request_id=None), store)
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_stores_are_independent(self):
        a, b = Store(), Store()
        decide(request(request_id="R1"), a)
        self.assertNotIn("R1", b.decisions)
        self.assertEqual(b.history, [])

    def test_returned_decision_is_a_copy_of_the_top_level_dict(self):
        store = Store()
        decision = decide(request(request_id="R1"), store)
        decision["status"] = "tampered"
        self.assertEqual(store.decisions["R1"]["status"], "eligible")

    def test_mutating_returned_reasons_list_changes_stored_decision(self):
        # N7: the copy is shallow, so the reasons list is shared with the store.
        store = Store()
        decision = decide(request(request_id="R1"), store)
        decision["reasons"].append("INJECTED")
        self.assertEqual(store.decisions["R1"]["reasons"], ["INJECTED"])


class ReadDecisionTest(unittest.TestCase):

    def setUp(self):
        self.store = Store()
        decide(request(request_id="R1", applicant_id="app-1"), self.store)

    def test_caseworker_can_read_any_decision(self):
        decision = read_decision("R1", self.store, {"role": "caseworker"})
        self.assertEqual(decision["request_id"], "R1")

    def test_applicant_can_read_own_decision(self):
        decision = read_decision("R1", self.store, {"id": "app-1"})
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("R1", self.store, {"id": "app-2"})

    def test_anonymous_reader_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("R1", self.store, {})

    def test_role_match_is_case_sensitive(self):
        with self.assertRaises(PermissionError):
            read_decision("R1", self.store, {"role": "Caseworker"})

    def test_other_roles_are_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("R1", self.store, {"role": "applicant"})

    def test_unknown_request_id_raises_key_error(self):
        # Behaviour to keep: an unknown id is a KeyError, not an empty result.
        with self.assertRaises(KeyError):
            read_decision("missing", self.store, {"role": "caseworker"})

    def test_returned_decision_is_a_copy(self):
        decision = read_decision("R1", self.store, {"role": "caseworker"})
        decision["status"] = "tampered"
        self.assertEqual(self.store.decisions["R1"]["status"], "eligible")

    def test_anonymous_reader_can_read_decision_with_no_applicant_id(self):
        # N8: when applicant_id is missing, both it and an absent reader id are None,
        # so None == None grants access to any caller that sends no id.
        store = Store()
        decide(request(request_id="R2", applicant_id=None), store)
        decision = read_decision("R2", store, {})
        self.assertEqual(decision["status"], "incomplete")


if __name__ == "__main__":
    unittest.main()

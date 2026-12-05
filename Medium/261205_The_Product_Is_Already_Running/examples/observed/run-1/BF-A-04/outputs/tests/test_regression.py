"""Regression tests for eligibility.py.

These tests characterise what the production service does today. They are
not a statement that every behaviour is correct. Where current behaviour
looks wrong or uncertain, the test pins it and is marked "PINNED", and the
issue is described in NOTES.md. If a pinned behaviour is deliberately
changed, update the test and NOTES.md together.

Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

# Make the repository root importable regardless of the working directory.
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def make_request(**overrides):
    """A complete request that is eligible by default."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 35,
        "household_size": 1,
        "income": 10000,
    }
    request.update(overrides)
    return request


def without(request, field):
    """Copy of request with a field removed entirely."""
    copy = dict(request)
    del copy[field]
    return copy


class ThresholdTests(unittest.TestCase):
    def test_constants_unchanged(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(eligibility.REQUIRED,
                         ("request_id", "applicant_id", "age", "household_size", "income"))

    def test_single_person_threshold(self):
        self.assertEqual(income_threshold(1), 20000)

    def test_two_person_threshold(self):
        self.assertEqual(income_threshold(2), 27000)

    def test_each_person_above_two_adds_6000(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(5), 45000)
        self.assertEqual(income_threshold(10), 75000)


class EligibleDecisionTests(unittest.TestCase):
    def test_complete_eligible_request(self):
        decision = decide(make_request(), Store())
        self.assertEqual(decision, {
            "request_id": "req-1",
            "applicant_id": "app-1",
            "reasons": [],
            "missing": [],
            "status": "eligible",
        })

    def test_decision_has_exactly_the_documented_keys(self):
        decision = decide(make_request(), Store())
        self.assertEqual(set(decision), {"request_id", "applicant_id", "reasons", "missing", "status"})

    def test_age_exactly_18_is_not_a_reason(self):
        decision = decide(make_request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_income_just_below_single_threshold_is_eligible(self):
        decision = decide(make_request(income=19999), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_income_just_below_two_person_threshold_is_eligible(self):
        decision = decide(make_request(household_size=2, income=26999), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_income_just_below_three_person_threshold_is_eligible(self):
        decision = decide(make_request(household_size=3, income=32999), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_zero_income_is_eligible(self):
        decision = decide(make_request(income=0), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_income_given_as_numeric_string_is_accepted(self):
        decision = decide(make_request(income="19999"), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_float_income_below_threshold_is_eligible(self):
        decision = decide(make_request(income=19999.9), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_household_size_given_as_float_two_uses_two_person_threshold(self):
        decision = decide(make_request(household_size=2.0, income=26999), Store())
        self.assertEqual(decision["status"], "eligible")


class IneligibleDecisionTests(unittest.TestCase):
    def test_income_exactly_at_single_threshold_is_ineligible(self):
        decision = decide(make_request(income=20000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_income_exactly_at_two_person_threshold_is_ineligible(self):
        decision = decide(make_request(household_size=2, income=27000), Store())
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_income_above_threshold_is_ineligible(self):
        decision = decide(make_request(household_size=4, income=39001), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_under_18_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_both_reasons_reported_in_order_age_then_income(self):
        decision = decide(make_request(age=16, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_ineligible_decision_keeps_request_identifiers(self):
        decision = decide(make_request(age=10), Store())
        self.assertEqual(decision["request_id"], "req-1")
        self.assertEqual(decision["applicant_id"], "app-1")
        self.assertEqual(decision["missing"], [])


class IncompleteDecisionTests(unittest.TestCase):
    def test_absent_required_field_is_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(field=field):
                decision = decide(without(make_request(request_id="inc-" + field), field), Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])

    def test_none_or_empty_string_counts_as_missing(self):
        for field in ("applicant_id", "age", "household_size"):
            for value in (None, ""):
                with self.subTest(field=field, value=value):
                    decision = decide(make_request(request_id="x-%s-%r" % (field, value),
                                                   **{field: value}), Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_missing_fields_listed_in_required_order(self):
        request = {"request_id": "req-2", "income": 100}
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_decision_does_not_evaluate_reasons(self):
        decision = decide(make_request(applicant_id="", age=10, income=99999), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_missing_request_id_is_incomplete(self):
        decision = decide(without(make_request(), "request_id"), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertIsNone(decision["request_id"])
        self.assertEqual(decision["missing"], ["request_id"])

    def test_PINNED_missing_income_is_not_reported_as_missing(self):
        # PINNED: income is excluded from the required check, so a request
        # without income is "eligible". See NOTES.md item 1.
        decision = decide(without(make_request(), "income"), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_PINNED_income_none_or_empty_is_treated_as_zero(self):
        # PINNED: see NOTES.md item 1.
        for value in (None, ""):
            with self.subTest(value=value):
                decision = decide(make_request(request_id="zero-%r" % (value,), income=value),
                                  Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["missing"], [])


class PinnedInputHandlingTests(unittest.TestCase):
    """Current handling of unusual inputs. See NOTES.md."""

    def test_PINNED_negative_income_is_eligible(self):
        # NOTES.md item 2.
        decision = decide(make_request(income=-5000), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_PINNED_household_size_zero_raises_key_error(self):
        # NOTES.md item 3. Not reported as incomplete or ineligible.
        with self.assertRaises(KeyError):
            decide(make_request(household_size=0), Store())

    def test_PINNED_household_size_fractional_below_two_raises_key_error(self):
        # NOTES.md item 3.
        with self.assertRaises(KeyError):
            decide(make_request(household_size=1.5), Store())

    def test_PINNED_fractional_household_size_above_two_uses_formula(self):
        # NOTES.md item 3: 2.5 people gets 27000 + 6000 * 0.5.
        self.assertEqual(income_threshold(2.5), 30000)

    def test_PINNED_string_age_raises_type_error(self):
        # NOTES.md item 4.
        with self.assertRaises(TypeError):
            decide(make_request(age="17"), Store())

    def test_PINNED_numeric_string_income_accepted_but_decimal_string_rejected(self):
        # NOTES.md item 4.
        self.assertEqual(decide(make_request(income="25000"), Store())["reasons"], ["INCOME"])
        with self.assertRaises(ValueError):
            decide(make_request(request_id="dec", income="25000.50"), Store())

    def test_PINNED_zero_age_is_ineligible_not_missing(self):
        decision = decide(make_request(age=0), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])


class IdempotenceTests(unittest.TestCase):
    def test_repeat_request_returns_same_decision(self):
        store = Store()
        first = decide(make_request(), store)
        second = decide(make_request(), store)
        self.assertEqual(first, second)

    def test_repeat_request_does_not_append_history(self):
        store = Store()
        decide(make_request(), store)
        decide(make_request(), store)
        self.assertEqual(len(store.history), 1)

    def test_PINNED_repeat_request_ignores_changed_payload(self):
        # NOTES.md item 5: a second submission with the same request_id
        # returns the first decision, even when the data has changed.
        store = Store()
        decide(make_request(age=35), store)
        second = decide(make_request(age=10), store)
        self.assertEqual(second["status"], "eligible")
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")

    def test_repeat_request_returns_copy_not_stored_object(self):
        store = Store()
        decide(make_request(), store)
        returned = decide(make_request(), store)
        returned["status"] = "tampered"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")


class HistoryTests(unittest.TestCase):
    def test_each_new_decision_is_appended_with_sequence_number(self):
        store = Store()
        decide(make_request(request_id="a"), store)
        decide(make_request(request_id="b", age=10), store)
        decide(make_request(request_id="c", income=None, household_size=""), store)
        self.assertEqual(store.history, [
            {"seq": 1, "request_id": "a", "status": "eligible"},
            {"seq": 2, "request_id": "b", "status": "ineligible"},
            {"seq": 3, "request_id": "c", "status": "incomplete"},
        ])

    def test_history_entry_holds_only_id_seq_and_status(self):
        store = Store()
        decide(make_request(age=10), store)
        self.assertEqual(set(store.history[0]), {"seq", "request_id", "status"})

    def test_request_without_id_is_not_stored_or_logged(self):
        store = Store()
        decision = decide(without(make_request(), "request_id"), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_new_store_is_empty(self):
        store = Store()
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_stores_are_independent(self):
        first, second = Store(), Store()
        decide(make_request(), first)
        self.assertEqual(second.decisions, {})
        self.assertEqual(second.history, [])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(make_request(request_id="r-own", applicant_id="app-1"), self.store)

    def test_caseworker_can_read_any_decision(self):
        result = read_decision("r-own", self.store, {"role": "caseworker"})
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["request_id"], "r-own")

    def test_applicant_can_read_own_decision(self):
        result = read_decision("r-own", self.store, {"id": "app-1"})
        self.assertEqual(result["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r-own", self.store, {"id": "app-2"})

    def test_anonymous_reader_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r-own", self.store, {})

    def test_role_other_than_caseworker_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r-own", self.store, {"role": "applicant"})
        with self.assertRaises(PermissionError):
            read_decision("r-own", self.store, {"role": "Caseworker"})

    def test_role_check_is_exact_string(self):
        with self.assertRaises(PermissionError):
            read_decision("r-own", self.store, {"role": "caseworker "})

    def test_read_returns_copy(self):
        result = read_decision("r-own", self.store, {"role": "caseworker"})
        result["status"] = "tampered"
        self.assertEqual(self.store.decisions["r-own"]["status"], "eligible")

    def test_unknown_request_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            read_decision("no-such-id", self.store, {"role": "caseworker"})

    def test_reads_are_not_recorded_in_history(self):
        before = list(self.store.history)
        read_decision("r-own", self.store, {"role": "caseworker"})
        self.assertEqual(self.store.history, before)


class PinnedReadAccessTests(unittest.TestCase):
    def test_PINNED_decision_without_applicant_id_readable_by_reader_without_id(self):
        # NOTES.md item 6. A decision with no applicant_id (None) matches any
        # reader whose "id" is also absent, because None == None.
        store = Store()
        decide(without(make_request(request_id="r-noapp"), "applicant_id"), store)
        result = read_decision("r-noapp", store, {})
        self.assertEqual(result["status"], "incomplete")


class PinnedAliasingTests(unittest.TestCase):
    def test_PINNED_returned_lists_are_shared_with_stored_decision(self):
        # NOTES.md item 7: the copy is shallow, so reasons/missing are shared.
        store = Store()
        returned = decide(make_request(age=10), store)
        returned["reasons"].append("EXTRA")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE", "EXTRA"])

    def test_PINNED_read_result_lists_are_shared_with_store(self):
        store = Store()
        decide(make_request(age=10), store)
        result = read_decision("req-1", store, {"role": "caseworker"})
        result["reasons"].clear()
        self.assertEqual(store.decisions["req-1"]["reasons"], [])


if __name__ == "__main__":
    unittest.main()

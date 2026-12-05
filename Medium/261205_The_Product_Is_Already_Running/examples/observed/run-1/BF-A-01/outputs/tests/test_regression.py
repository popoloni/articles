"""Regression tests for eligibility.py.

These are characterisation tests: they pin what the production service does
today, including behaviour that may be wrong. Each test that pins questionable
behaviour says so in a comment and refers to a numbered entry in NOTES.md.
If you deliberately change the behaviour, update the test and the note together.

Standard library only. Run with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

# Make the module under test importable regardless of the working directory.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def make_request(**overrides):
    """A complete, eligible request for a single adult with income 1000."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 1000,
    }
    request.update(overrides)
    return request


class ThresholdTests(unittest.TestCase):
    def test_published_thresholds_for_one_and_two_people(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)

    def test_income_threshold_for_small_households(self):
        self.assertEqual(income_threshold(1), 20000)
        self.assertEqual(income_threshold(2), 27000)

    def test_each_person_beyond_two_adds_extra_per_person(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(5), 45000)
        self.assertEqual(income_threshold(6), 51000)

    def test_required_fields_order_is_pinned(self):
        self.assertEqual(
            eligibility.REQUIRED,
            ("request_id", "applicant_id", "age", "household_size", "income"),
        )


class DecideEligibleTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_complete_eligible_request(self):
        result = decide(make_request(), self.store)
        self.assertEqual(
            result,
            {
                "request_id": "req-1",
                "applicant_id": "app-1",
                "reasons": [],
                "missing": [],
                "status": "eligible",
            },
        )

    def test_decision_has_exactly_the_documented_keys(self):
        result = decide(make_request(), self.store)
        self.assertEqual(
            set(result), {"request_id", "applicant_id", "reasons", "missing", "status"}
        )

    def test_age_exactly_eighteen_is_not_an_age_reason(self):
        result = decide(make_request(request_id="age-18", age=18), self.store)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["reasons"], [])

    def test_age_seventeen_is_ineligible_with_age_reason(self):
        result = decide(make_request(request_id="age-17", age=17), self.store)
        self.assertEqual(result["status"], "ineligible")
        self.assertEqual(result["reasons"], ["AGE"])

    def test_age_zero_is_treated_as_minor_not_missing(self):
        # Pins current behaviour: 0 is a present value, so it is not "missing".
        result = decide(make_request(request_id="age-0", age=0), self.store)
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["reasons"], ["AGE"])
        self.assertEqual(result["status"], "ineligible")

    def test_negative_age_is_treated_as_minor(self):
        # Pins current behaviour (see NOTES.md: input validation).
        result = decide(make_request(request_id="age-neg", age=-1), self.store)
        self.assertEqual(result["reasons"], ["AGE"])

    def test_float_age_below_eighteen_is_minor(self):
        result = decide(make_request(request_id="age-f", age=17.9), self.store)
        self.assertEqual(result["reasons"], ["AGE"])

    def test_string_age_raises_type_error(self):
        # Pins current behaviour (NOTES.md: input validation).
        with self.assertRaises(TypeError):
            decide(make_request(request_id="age-str", age="30"), self.store)
        self.assertEqual(self.store.decisions, {})


class DecideIncomeTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_one_person_just_below_threshold_is_eligible(self):
        result = decide(make_request(request_id="i1a", household_size=1, income=19999), self.store)
        self.assertEqual(result["status"], "eligible")

    def test_one_person_at_threshold_is_ineligible(self):
        # Pins the strict comparison (income must be below the threshold).
        # See NOTES.md: boundary is undocumented.
        result = decide(make_request(request_id="i1b", household_size=1, income=20000), self.store)
        self.assertEqual(result["status"], "ineligible")
        self.assertEqual(result["reasons"], ["INCOME"])

    def test_two_people_boundary(self):
        below = decide(make_request(request_id="i2a", household_size=2, income=26999), self.store)
        at = decide(make_request(request_id="i2b", household_size=2, income=27000), self.store)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(at["reasons"], ["INCOME"])

    def test_three_people_boundary(self):
        below = decide(make_request(request_id="i3a", household_size=3, income=32999), self.store)
        at = decide(make_request(request_id="i3b", household_size=3, income=33000), self.store)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(at["reasons"], ["INCOME"])

    def test_six_people_boundary(self):
        below = decide(make_request(request_id="i6a", household_size=6, income=50999), self.store)
        at = decide(make_request(request_id="i6b", household_size=6, income=51000), self.store)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(at["reasons"], ["INCOME"])

    def test_fractional_income_is_truncated_before_comparison(self):
        # Pins int() truncation: 19999.9 becomes 19999 and is eligible;
        # 20000.5 becomes 20000 and is ineligible. See NOTES.md.
        eligible = decide(make_request(request_id="f1", household_size=1, income=19999.9), self.store)
        ineligible = decide(make_request(request_id="f2", household_size=1, income=20000.5), self.store)
        self.assertEqual(eligible["status"], "eligible")
        self.assertEqual(ineligible["status"], "ineligible")

    def test_numeric_string_income_is_accepted(self):
        result = decide(make_request(request_id="s1", household_size=1, income="25000"), self.store)
        self.assertEqual(result["reasons"], ["INCOME"])

    def test_non_numeric_income_raises_value_error(self):
        # Pins current behaviour (NOTES.md: income validation).
        with self.assertRaises(ValueError):
            decide(make_request(request_id="s2", income="abc"), self.store)
        self.assertEqual(self.store.decisions, {})

    def test_negative_income_is_accepted_as_eligible(self):
        # Pins current behaviour (NOTES.md: negative income is not rejected).
        result = decide(make_request(request_id="neg", income=-5000), self.store)
        self.assertEqual(result["status"], "eligible")

    def test_missing_income_is_eligible_not_incomplete(self):
        # Pins current behaviour (NOTES.md #1): income is excluded from the
        # missing-field check and treated as 0, so a request with no income is
        # eligible. This is the highest-risk pinned behaviour.
        request = make_request(request_id="no-income")
        del request["income"]
        result = decide(request, self.store)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["missing"], [])

    def test_none_and_empty_string_income_are_eligible(self):
        # Pins current behaviour (NOTES.md #1): None and "" both become 0.
        none_result = decide(make_request(request_id="inc-none", income=None), self.store)
        empty_result = decide(make_request(request_id="inc-empty", income=""), self.store)
        self.assertEqual(none_result["status"], "eligible")
        self.assertEqual(empty_result["status"], "eligible")


class DecideReasonTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_age_and_income_reasons_are_both_reported_in_order(self):
        result = decide(make_request(request_id="both", age=16, household_size=1, income=50000), self.store)
        self.assertEqual(result["reasons"], ["AGE", "INCOME"])
        self.assertEqual(result["status"], "ineligible")


class DecideMissingFieldTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_missing_age_is_incomplete(self):
        request = make_request(request_id="m-age")
        del request["age"]
        result = decide(request, self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["age"])
        self.assertEqual(result["reasons"], [])

    def test_empty_string_counts_as_missing(self):
        result = decide(make_request(request_id="m-app", applicant_id=""), self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["applicant_id"])

    def test_none_counts_as_missing(self):
        result = decide(make_request(request_id="m-hh", household_size=None), self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["household_size"])

    def test_missing_fields_are_listed_in_required_order(self):
        result = decide({"request_id": "m-all"}, self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_decision_suppresses_reasons(self):
        # Pins current behaviour (NOTES.md #4): an under-18 applicant with a
        # missing household size gets no AGE reason.
        result = decide(
            {"request_id": "m-hide", "applicant_id": "a", "age": 10, "income": 99999},
            self.store,
        )
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["household_size"])
        self.assertEqual(result["reasons"], [])

    def test_missing_request_id_is_not_stored(self):
        result = decide({"applicant_id": "a", "age": 30, "household_size": 1, "income": 1}, self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["request_id"])
        self.assertIsNone(result["request_id"])
        self.assertEqual(self.store.decisions, {})
        self.assertEqual(self.store.history, [])

    def test_unhashable_request_id_raises_type_error(self):
        # Pins current behaviour (NOTES.md: input validation).
        with self.assertRaises(TypeError):
            decide(make_request(request_id=["x"]), self.store)

    def test_zero_is_a_usable_request_id(self):
        result = decide(make_request(request_id=0), self.store)
        self.assertEqual(result["status"], "eligible")
        self.assertIn(0, self.store.decisions)


class DecideHouseholdSizeTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_household_size_zero_raises_key_error(self):
        # Pins current behaviour (NOTES.md: input validation).
        with self.assertRaises(KeyError):
            decide(make_request(request_id="hh0", household_size=0), self.store)
        self.assertEqual(self.store.decisions, {})

    def test_negative_household_size_raises_key_error(self):
        with self.assertRaises(KeyError):
            decide(make_request(request_id="hh-1", household_size=-1), self.store)

    def test_string_household_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            decide(make_request(request_id="hh-s", household_size="2"), self.store)

    def test_float_household_size_two_point_zero_uses_two_person_threshold(self):
        result = decide(make_request(request_id="hh2f", household_size=2.0, income=26999), self.store)
        self.assertEqual(result["status"], "eligible")

    def test_fractional_household_size_uses_interpolated_threshold(self):
        # Pins current behaviour (NOTES.md: fractional household size accepted).
        # 2.5 people -> 27000 + 6000 * 0.5 = 30000.
        self.assertEqual(income_threshold(2.5), 30000)
        below = decide(make_request(request_id="hhf-a", household_size=2.5, income=29999), self.store)
        at = decide(make_request(request_id="hhf-b", household_size=2.5, income=30000), self.store)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(at["reasons"], ["INCOME"])


class DecideIdempotencyAndCacheTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_repeated_request_returns_the_first_decision(self):
        first = decide(make_request(request_id="dup", age=30), self.store)
        second = decide(make_request(request_id="dup", age=30), self.store)
        self.assertEqual(first, second)

    def test_changed_input_for_same_request_id_is_ignored(self):
        # Pins current behaviour (NOTES.md #3): the first decision wins even if
        # the later request carries different data.
        decide(make_request(request_id="dup2", age=10), self.store)
        second = decide(make_request(request_id="dup2", age=30), self.store)
        self.assertEqual(second["status"], "ineligible")
        self.assertEqual(second["reasons"], ["AGE"])

    def test_incomplete_decision_is_never_re_evaluated(self):
        # Pins current behaviour (NOTES.md #2): an incomplete decision is stored
        # and returned on every later submission with the same request_id, even
        # once the missing field is supplied.
        first = decide({"request_id": "inc-cache", "applicant_id": "a", "household_size": 1, "income": 1}, self.store)
        self.assertEqual(first["status"], "incomplete")
        second = decide(make_request(request_id="inc-cache", age=30), self.store)
        self.assertEqual(second["status"], "incomplete")
        self.assertEqual(second["missing"], ["age"])

    def test_repeat_submission_does_not_add_history(self):
        decide(make_request(request_id="hist-dup"), self.store)
        decide(make_request(request_id="hist-dup"), self.store)
        self.assertEqual(len(self.store.history), 1)

    def test_returned_top_level_dict_is_a_copy(self):
        result = decide(make_request(request_id="copy-top"), self.store)
        result["status"] = "tampered"
        self.assertEqual(self.store.decisions["copy-top"]["status"], "eligible")

    def test_returned_lists_alias_the_stored_record(self):
        # Pins current behaviour (NOTES.md #5): only the top-level dict is
        # copied, so mutating the returned reasons list changes the store.
        result = decide(make_request(request_id="alias", age=10), self.store)
        result["reasons"].append("INJECTED")
        self.assertEqual(self.store.decisions["alias"]["reasons"], ["AGE", "INJECTED"])


class HistoryTests(unittest.TestCase):
    def test_new_store_is_empty(self):
        store = Store()
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_history_records_sequence_request_and_status(self):
        store = Store()
        decide(make_request(request_id="h-1"), store)
        decide(make_request(request_id="h-2", age=10), store)
        decide({"request_id": "h-3", "applicant_id": "a"}, store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "h-1", "status": "eligible"},
                {"seq": 2, "request_id": "h-2", "status": "ineligible"},
                {"seq": 3, "request_id": "h-3", "status": "incomplete"},
            ],
        )

    def test_history_entries_do_not_include_reasons(self):
        # Pins current behaviour (NOTES.md #6): history keeps status only.
        store = Store()
        decide(make_request(request_id="h-r", age=10), store)
        self.assertEqual(set(store.history[0]), {"seq", "request_id", "status"})


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(make_request(request_id="r-1", applicant_id="app-1"), self.store)

    def test_caseworker_can_read_any_decision(self):
        result = read_decision("r-1", self.store, {"role": "caseworker"})
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["applicant_id"], "app-1")

    def test_applicant_can_read_own_decision(self):
        result = read_decision("r-1", self.store, {"id": "app-1"})
        self.assertEqual(result["request_id"], "r-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r-1", self.store, {"id": "app-2"})

    def test_reader_with_no_role_or_id_is_refused_when_applicant_is_set(self):
        with self.assertRaises(PermissionError):
            read_decision("r-1", self.store, {})

    def test_role_check_is_case_sensitive(self):
        # Pins current behaviour (NOTES.md #8).
        with self.assertRaises(PermissionError):
            read_decision("r-1", self.store, {"role": "Caseworker"})

    def test_id_comparison_is_type_strict(self):
        store = Store()
        decide(make_request(request_id="r-int", applicant_id="7"), store)
        with self.assertRaises(PermissionError):
            read_decision("r-int", store, {"id": 7})

    def test_unknown_request_id_raises_key_error(self):
        # Pins current behaviour (NOTES.md #7): unknown ids raise KeyError
        # while existing-but-forbidden ids raise PermissionError, so the
        # difference reveals which request ids exist.
        with self.assertRaises(KeyError):
            read_decision("no-such-id", self.store, {"role": "caseworker"})

    def test_reader_none_raises_attribute_error(self):
        # Pins current behaviour (NOTES.md: input validation).
        with self.assertRaises(AttributeError):
            read_decision("r-1", self.store, None)

    def test_returned_decision_is_a_top_level_copy(self):
        result = read_decision("r-1", self.store, {"role": "caseworker"})
        result["status"] = "tampered"
        self.assertEqual(self.store.decisions["r-1"]["status"], "eligible")

    def test_reader_without_id_can_read_incomplete_decision_with_no_applicant(self):
        # Pins current behaviour (NOTES.md #9, serious): when applicant_id is
        # missing, the stored value is None, and a reader with no id also
        # compares as None, so access is granted.
        store = Store()
        decide({"request_id": "no-app", "age": 30, "household_size": 1, "income": 1}, store)
        result = read_decision("no-app", store, {})
        self.assertEqual(result["missing"], ["applicant_id"])

    def test_reader_with_explicit_none_id_can_read_it_too(self):
        store = Store()
        decide({"request_id": "no-app-2", "age": 30, "household_size": 1, "income": 1}, store)
        result = read_decision("no-app-2", store, {"id": None})
        self.assertEqual(result["request_id"], "no-app-2")


if __name__ == "__main__":
    unittest.main()

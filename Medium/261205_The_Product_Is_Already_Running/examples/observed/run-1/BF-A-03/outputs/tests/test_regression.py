"""Regression tests for eligibility.py.

These are characterisation tests: they record what the production service does
today so that refactoring cannot change it silently. Where current behaviour
looks questionable, the test still asserts it (marked "PINNED") and the comment
points to the matching entry in NOTES.md. If you change such a behaviour on
purpose, update the test and NOTES.md in the same change. Do not loosen an
assertion just to make a refactoring pass.

Run with: python3 -m unittest discover -s tests -v
"""

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import eligibility as el  # noqa: E402


def make_request(**overrides):
    """A complete request for a single eligible applicant, with overrides applied."""
    req = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 1000,
    }
    req.update(overrides)
    return req


def decide_fresh(**overrides):
    """Decide one request in a new store, so earlier cached decisions cannot interfere."""
    return el.decide(make_request(**overrides), el.Store())


def drop(request, *fields):
    """Return a copy of the request with the given keys removed."""
    out = copy.deepcopy(request)
    for field in fields:
        del out[field]
    return out


class IncomeThresholdTests(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(el.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(el.EXTRA_PER_PERSON, 6000)
        self.assertEqual(el.REQUIRED, ("request_id", "applicant_id", "age", "household_size", "income"))

    def test_thresholds_for_one_and_two_people(self):
        self.assertEqual(el.income_threshold(1), 20000)
        self.assertEqual(el.income_threshold(2), 27000)

    def test_each_person_beyond_two_adds_6000(self):
        self.assertEqual(el.income_threshold(3), 33000)
        self.assertEqual(el.income_threshold(4), 39000)
        self.assertEqual(el.income_threshold(5), 45000)
        self.assertEqual(el.income_threshold(6), 51000)


class DecisionRuleTests(unittest.TestCase):
    def setUp(self):
        self.store = el.Store()

    def decide(self, **overrides):
        return el.decide(make_request(**overrides), self.store)

    def test_complete_eligible_request_returns_exact_shape(self):
        self.assertEqual(
            self.decide(),
            {
                "request_id": "req-1",
                "applicant_id": "app-1",
                "reasons": [],
                "missing": [],
                "status": "eligible",
            },
        )

    def test_extra_request_fields_are_ignored(self):
        result = self.decide(household_type="single", postcode="0000")
        self.assertEqual(result["status"], "eligible")

    def test_decide_does_not_modify_the_request(self):
        req = make_request(income=50000)
        before = copy.deepcopy(req)
        el.decide(req, self.store)
        self.assertEqual(req, before)

    def test_age_17_is_ineligible(self):
        result = self.decide(age=17)
        self.assertEqual(result["status"], "ineligible")
        self.assertEqual(result["reasons"], ["AGE"])

    def test_age_18_is_not_an_age_reason(self):
        self.assertEqual(self.decide(age=18)["status"], "eligible")

    def test_age_zero_is_present_and_ineligible(self):
        # PINNED: 0 is not treated as missing. See NOTES.md item 7 (the
        # missing-field check only treats None and "" as absent).
        result = self.decide(age=0)
        self.assertEqual(result["status"], "ineligible")
        self.assertEqual(result["missing"], [])

    def test_income_just_below_threshold_is_eligible(self):
        cases = [(1, 19999), (2, 26999), (3, 32999), (4, 38999)]
        for size, income in cases:
            with self.subTest(household_size=size, income=income):
                store = el.Store()
                result = el.decide(make_request(household_size=size, income=income), store)
                self.assertEqual(result["status"], "eligible")

    def test_income_at_threshold_is_ineligible(self):
        # PINNED: the comparison is strict (income < threshold). See NOTES.md item 8.
        cases = [(1, 20000), (2, 27000), (3, 33000), (4, 39000)]
        for size, income in cases:
            with self.subTest(household_size=size, income=income):
                store = el.Store()
                result = el.decide(make_request(household_size=size, income=income), store)
                self.assertEqual(result["status"], "ineligible")
                self.assertEqual(result["reasons"], ["INCOME"])

    def test_income_above_threshold_reports_income(self):
        result = self.decide(income=20001)
        self.assertEqual(result["reasons"], ["INCOME"])

    def test_fractional_income_is_truncated_before_comparison(self):
        # PINNED: int() truncates, so 19999.9 is compared as 19999. See NOTES.md item 9.
        self.assertEqual(decide_fresh(income=19999.9)["status"], "eligible")
        self.assertEqual(decide_fresh(income=20000.5)["status"], "ineligible")

    def test_age_and_income_reasons_are_both_reported_in_order(self):
        result = self.decide(age=17, income=50000)
        self.assertEqual(result["status"], "ineligible")
        self.assertEqual(result["reasons"], ["AGE", "INCOME"])

    def test_numeric_string_income_is_accepted(self):
        # PINNED: int() parses numeric strings. See NOTES.md item 9.
        self.assertEqual(decide_fresh(income="5000")["status"], "eligible")
        self.assertEqual(decide_fresh(income="50000")["status"], "ineligible")

    def test_negative_income_is_accepted(self):
        # PINNED: no lower bound is enforced on income. See NOTES.md item 9.
        self.assertEqual(self.decide(income=-5)["status"], "eligible")

    def test_non_numeric_income_raises_value_error(self):
        # PINNED: bad input is not reported as incomplete; it raises. See NOTES.md item 9.
        with self.assertRaises(ValueError):
            self.decide(income="abc")

    def test_non_numeric_age_raises_type_error(self):
        # PINNED: bad input is not reported as incomplete; it raises. See NOTES.md item 11.
        with self.assertRaises(TypeError):
            self.decide(age="17")

    def test_household_size_zero_raises_key_error(self):
        # PINNED: unsupported household sizes raise KeyError. See NOTES.md item 10.
        with self.assertRaises(KeyError):
            self.decide(household_size=0)

    def test_fractional_household_size_below_three_raises_key_error(self):
        # PINNED: see NOTES.md item 10.
        with self.assertRaises(KeyError):
            self.decide(household_size=1.5)

    def test_fractional_household_size_of_three_or_more_is_accepted(self):
        # PINNED: see NOTES.md item 10.
        self.assertEqual(self.decide(household_size=7.5, income=50000)["status"], "eligible")

    def test_boolean_household_size_is_treated_as_one(self):
        # PINNED: True compares equal to 1 and is used as a dict key. See NOTES.md item 10.
        self.assertEqual(decide_fresh(household_size=True, income=19999)["status"], "eligible")
        self.assertEqual(decide_fresh(household_size=True, income=20000)["status"], "ineligible")


class MissingFieldTests(unittest.TestCase):
    def setUp(self):
        self.store = el.Store()

    def test_missing_age_is_incomplete(self):
        result = el.decide(drop(make_request(), "age"), self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["age"])
        self.assertEqual(result["reasons"], [])

    def test_missing_fields_are_reported_in_required_order(self):
        req = make_request(applicant_id=None, age="", household_size=None)
        result = el.decide(req, self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_request_does_not_run_the_rules(self):
        req = make_request(age=10, household_size=None, income=50000)
        result = el.decide(req, self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["reasons"], [])

    def test_missing_request_id_is_incomplete_and_not_recorded(self):
        # PINNED: a None request_id is never stored or cached. See NOTES.md item 12.
        result = el.decide(drop(make_request(), "request_id"), self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["request_id"])
        self.assertIsNone(result["request_id"])
        self.assertEqual(self.store.decisions, {})
        self.assertEqual(self.store.history, [])

    def test_missing_request_id_is_reevaluated_on_every_call(self):
        req = drop(make_request(), "request_id")
        el.decide(req, self.store)
        el.decide(req, self.store)
        self.assertEqual(self.store.history, [])

    def test_empty_string_counts_as_missing(self):
        result = el.decide(make_request(applicant_id=""), self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], ["applicant_id"])

    def test_whitespace_string_counts_as_present(self):
        # PINNED: only None and "" count as missing. See NOTES.md item 7.
        result = el.decide(make_request(applicant_id="   "), self.store)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["missing"], [])

    def test_missing_income_key_is_not_reported_as_missing(self):
        # PINNED: income is exempt from the missing check, so an absent income
        # produces an eligible decision with no missing fields. See NOTES.md item 1.
        result = el.decide(drop(make_request(), "income"), self.store)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["missing"], [])

    def test_income_none_or_empty_is_treated_as_zero(self):
        # PINNED: None and "" income are read as 0 and pass the income rule. See NOTES.md item 1.
        for value in (None, ""):
            with self.subTest(income=value):
                result = el.decide(make_request(income=value), el.Store())
                self.assertEqual(result["status"], "eligible")
                self.assertEqual(result["missing"], [])


class HistoryAndIdempotencyTests(unittest.TestCase):
    def setUp(self):
        self.store = el.Store()

    def test_history_numbers_decisions_in_sequence(self):
        for rid, income in (("a", 1000), ("b", 50000), ("c", 2000)):
            el.decide(make_request(request_id=rid, income=income), self.store)
        self.assertEqual(
            self.store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
                {"seq": 3, "request_id": "c", "status": "eligible"},
            ],
        )

    def test_history_records_incomplete_decisions(self):
        el.decide(drop(make_request(), "age"), self.store)
        self.assertEqual(self.store.history, [{"seq": 1, "request_id": "req-1", "status": "incomplete"}])

    def test_repeat_request_returns_stored_decision_without_new_history(self):
        first = el.decide(make_request(income=50000), self.store)
        second = el.decide(make_request(income=50000), self.store)
        self.assertEqual(first, second)
        self.assertEqual(len(self.store.history), 1)

    def test_repeat_request_id_ignores_new_data(self):
        # PINNED: decisions are keyed by request_id alone; a second submission
        # with the same id and different data gets the old decision back.
        # See NOTES.md item 2.
        el.decide(make_request(applicant_id="app-1", income=50000), self.store)
        second = el.decide(make_request(applicant_id="app-2", income=1000), self.store)
        self.assertEqual(second["status"], "ineligible")
        self.assertEqual(second["applicant_id"], "app-1")
        self.assertEqual(len(self.store.history), 1)

    def test_incomplete_decision_is_kept_when_request_is_later_completed(self):
        # PINNED: an incomplete decision is cached for that request_id forever.
        # See NOTES.md item 3.
        el.decide(drop(make_request(), "age"), self.store)
        result = el.decide(make_request(), self.store)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(len(self.store.history), 1)

    def test_empty_request_id_is_stored_under_empty_key(self):
        # PINNED: "" is not None, so it is recorded. See NOTES.md item 12.
        el.decide(make_request(request_id=""), self.store)
        self.assertEqual(list(self.store.decisions), [""])
        self.assertEqual(self.store.history[0]["request_id"], "")

    def test_returned_top_level_changes_do_not_reach_the_store(self):
        result = el.decide(make_request(income=50000), self.store)
        result["status"] = "eligible"
        self.assertEqual(self.store.decisions["req-1"]["status"], "ineligible")

    def test_returned_reason_lists_are_shared_with_the_store(self):
        # PINNED: the stored record shares its reasons list with the caller's
        # copy, so mutating a returned list changes the audit record.
        # See NOTES.md item 4.
        result = el.decide(make_request(income=50000), self.store)
        result["reasons"].append("TAMPERED")
        self.assertEqual(self.store.decisions["req-1"]["reasons"], ["INCOME", "TAMPERED"])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = el.Store()
        el.decide(make_request(income=50000), self.store)  # req-1, applicant app-1, ineligible

    def test_caseworker_can_read_any_decision(self):
        result = el.read_decision("req-1", self.store, {"role": "caseworker", "id": "cw-9"})
        self.assertEqual(result["status"], "ineligible")
        self.assertEqual(result["reasons"], ["INCOME"])

    def test_applicant_can_read_their_own_decision(self):
        result = el.read_decision("req-1", self.store, {"role": "applicant", "id": "app-1"})
        self.assertEqual(result["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"role": "applicant", "id": "app-2"})

    def test_role_match_is_case_sensitive(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"role": "Caseworker"})

    def test_reader_with_no_identity_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {})

    def test_unknown_request_id_raises_key_error(self):
        # PINNED: an unknown id raises KeyError, not PermissionError. See NOTES.md item 6.
        with self.assertRaises(KeyError):
            el.read_decision("no-such-request", self.store, {"role": "caseworker"})

    def test_reader_without_id_can_read_decision_with_no_applicant(self):
        # PINNED: a decision whose applicant_id is None matches any reader with no id.
        # See NOTES.md item 5.
        el.decide({"request_id": "req-x", "age": 30, "household_size": 1, "income": 1}, self.store)
        result = el.read_decision("req-x", self.store, {})
        self.assertEqual(result["request_id"], "req-x")

    def test_read_returns_a_copy(self):
        result = el.read_decision("req-1", self.store, {"role": "caseworker"})
        result["status"] = "eligible"
        self.assertEqual(self.store.decisions["req-1"]["status"], "ineligible")


if __name__ == "__main__":
    unittest.main()

"""Regression tests for eligibility.py (production behaviour).

These are characterization tests: they pin what the service does today so that
refactoring cannot change it silently. Tests marked "PINNED QUIRK" assert
behaviour that may be wrong (see NOTES.md). If you fix one of those, update the
test deliberately and say so in the change description; do not just delete it.

Standard library only. Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def request(**overrides):
    """A complete, clearly eligible request; overrides replace individual fields."""
    base = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 35,
        "household_size": 2,
        "income": 15000,
    }
    base.update(overrides)
    return base


class IncomeThresholdTests(unittest.TestCase):
    def test_single_person_threshold(self):
        self.assertEqual(income_threshold(1), 20000)

    def test_two_person_threshold(self):
        self.assertEqual(income_threshold(2), 27000)

    def test_each_extra_person_adds_6000(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(5), 45000)
        self.assertEqual(income_threshold(10), 27000 + 6000 * 8)

    def test_constants_unchanged(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(eligibility.REQUIRED,
                         ("request_id", "applicant_id", "age", "household_size", "income"))

    def test_pinned_quirk_household_size_zero_raises(self):
        # PINNED QUIRK (NOTES.md #1): household_size 0 is not validated.
        with self.assertRaises(KeyError):
            income_threshold(0)

    def test_pinned_quirk_negative_household_size_raises(self):
        # PINNED QUIRK (NOTES.md #1)
        with self.assertRaises(KeyError):
            income_threshold(-1)


class AgeTests(unittest.TestCase):
    def test_age_17_gets_age_reason(self):
        d = decide(request(age=17), Store())
        self.assertEqual(d["reasons"], ["AGE"])
        self.assertEqual(d["status"], "ineligible")

    def test_age_18_is_not_refused_on_age(self):
        d = decide(request(age=18), Store())
        self.assertEqual(d["reasons"], [])
        self.assertEqual(d["status"], "eligible")

    def test_age_zero_is_not_treated_as_missing(self):
        # 0 is falsy but is a real value; only None and "" count as missing.
        d = decide(request(age=0), Store())
        self.assertEqual(d["missing"], [])
        self.assertEqual(d["reasons"], ["AGE"])
        self.assertEqual(d["status"], "ineligible")

    def test_pinned_quirk_string_age_raises(self):
        # PINNED QUIRK (NOTES.md #5): no type validation on age.
        with self.assertRaises(TypeError):
            decide(request(age="17"), Store())


class IncomeTests(unittest.TestCase):
    def test_income_equal_to_threshold_is_ineligible(self):
        d = decide(request(household_size=1, income=20000), Store())
        self.assertEqual(d["reasons"], ["INCOME"])
        self.assertEqual(d["status"], "ineligible")

    def test_income_one_below_threshold_is_eligible(self):
        d = decide(request(household_size=1, income=19999), Store())
        self.assertEqual(d["status"], "eligible")

    def test_two_person_boundary(self):
        self.assertEqual(decide(request(household_size=2, income=26999), Store())["status"],
                         "eligible")
        d = decide(request(household_size=2, income=27000), Store())
        self.assertEqual(d["reasons"], ["INCOME"])

    def test_three_person_boundary(self):
        self.assertEqual(decide(request(household_size=3, income=32999), Store())["status"],
                         "eligible")
        self.assertEqual(decide(request(household_size=3, income=33000), Store())["reasons"],
                         ["INCOME"])

    def test_numeric_string_income_is_accepted(self):
        d = decide(request(household_size=1, income="19000"), Store())
        self.assertEqual(d["status"], "eligible")

    def test_non_integer_string_income_raises(self):
        with self.assertRaises(ValueError):
            decide(request(income="abc"), Store())

    def test_decimal_string_income_raises(self):
        with self.assertRaises(ValueError):
            decide(request(income="19000.0"), Store())

    def test_pinned_quirk_missing_income_is_treated_as_zero(self):
        # PINNED QUIRK (NOTES.md #2): income is not in the required-fields check,
        # so None and "" become income 0 and the request is eligible.
        for value in (None, ""):
            with self.subTest(income=value):
                d = decide(request(income=value), Store())
                self.assertEqual(d["missing"], [])
                self.assertEqual(d["status"], "eligible")

    def test_pinned_quirk_negative_income_is_accepted(self):
        # PINNED QUIRK (NOTES.md #4): no range validation on income.
        d = decide(request(income=-5000), Store())
        self.assertEqual(d["status"], "eligible")


class MissingFieldTests(unittest.TestCase):
    def test_missing_fields_make_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for value in (None, ""):
                with self.subTest(field=field, value=value):
                    req = request(**{field: value})
                    d = decide(req, Store())
                    self.assertEqual(d["status"], "incomplete")
                    self.assertEqual(d["missing"], [field])

    def test_absent_key_counts_as_missing(self):
        req = request()
        del req["age"]
        d = decide(req, Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["age"])

    def test_missing_list_follows_required_order(self):
        d = decide({"request_id": "r", "income": 1}, Store())
        self.assertEqual(d["missing"], ["applicant_id", "age", "household_size"])

    def test_incomplete_decision_has_no_reasons_even_if_ineligible_data(self):
        # Age 10 would be refused, but the missing household size means only "incomplete".
        d = decide(request(age=10, household_size=None), Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["reasons"], [])

    def test_pinned_quirk_string_household_size_raises(self):
        # PINNED QUIRK (NOTES.md #5)
        with self.assertRaises(TypeError):
            decide(request(household_size="2"), Store())

    def test_pinned_quirk_household_size_zero_raises_from_decide(self):
        # PINNED QUIRK (NOTES.md #1)
        with self.assertRaises(KeyError):
            decide(request(household_size=0), Store())


class DecisionShapeTests(unittest.TestCase):
    def test_decision_keys(self):
        d = decide(request(), Store())
        self.assertEqual(set(d), {"request_id", "applicant_id", "reasons", "missing", "status"})
        self.assertEqual(d["request_id"], "req-1")
        self.assertEqual(d["applicant_id"], "app-1")

    def test_both_reasons_in_order(self):
        d = decide(request(age=16, household_size=1, income=50000), Store())
        self.assertEqual(d["reasons"], ["AGE", "INCOME"])
        self.assertEqual(d["status"], "ineligible")

    def test_request_is_not_mutated(self):
        req = request(age=17)
        snapshot = dict(req)
        decide(req, Store())
        self.assertEqual(req, snapshot)


class RecordingTests(unittest.TestCase):
    def test_decision_is_stored_by_request_id(self):
        s = Store()
        d = decide(request(), s)
        self.assertEqual(s.decisions["req-1"], d)

    def test_history_records_sequence_and_status(self):
        s = Store()
        decide(request(request_id="a"), s)
        decide(request(request_id="b", age=10), s)
        decide(request(request_id="c", age=None), s)
        self.assertEqual(s.history, [
            {"seq": 1, "request_id": "a", "status": "eligible"},
            {"seq": 2, "request_id": "b", "status": "ineligible"},
            {"seq": 3, "request_id": "c", "status": "incomplete"},
        ])

    def test_repeat_request_returns_cached_decision_and_is_not_rehistoried(self):
        s = Store()
        first = decide(request(), s)
        second = decide(request(), s)
        self.assertEqual(first, second)
        self.assertEqual(len(s.history), 1)

    def test_pinned_quirk_repeat_id_returns_stale_decision(self):
        # PINNED QUIRK (NOTES.md #3): the cache ignores the new payload entirely.
        s = Store()
        decide(request(age=10), s)
        d = decide(request(age=35), s)
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE"])

    def test_pinned_quirk_incomplete_decision_is_never_re_decided(self):
        # PINNED QUIRK (NOTES.md #3): resubmitting the completed form returns "incomplete".
        s = Store()
        decide(request(household_size=None), s)
        d = decide(request(household_size=2), s)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["household_size"])

    def test_pinned_quirk_request_without_id_is_not_recorded(self):
        # PINNED QUIRK (NOTES.md #6): a None request_id is decided but never stored,
        # so the same request is decided again on every call and never appears in history.
        s = Store()
        d = decide(request(request_id=None), s)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(s.decisions, {})
        self.assertEqual(s.history, [])

    def test_pinned_quirk_empty_request_id_is_recorded(self):
        # PINNED QUIRK (NOTES.md #6): "" passes the None check, so it is stored under "".
        s = Store()
        decide(request(request_id="", age=None), s)
        self.assertIn("", s.decisions)
        self.assertEqual(s.history[0]["request_id"], "")

    def test_stores_are_independent(self):
        a, b = Store(), Store()
        decide(request(), a)
        self.assertEqual(b.decisions, {})
        self.assertEqual(b.history, [])

    def test_returned_top_level_dict_is_a_copy(self):
        s = Store()
        d = decide(request(), s)
        d["status"] = "tampered"
        self.assertEqual(s.decisions["req-1"]["status"], "eligible")

    def test_pinned_quirk_reasons_list_is_shared_with_store(self):
        # PINNED QUIRK (NOTES.md #7): the copy is shallow, so mutating the
        # returned reasons/missing lists changes the stored decision.
        s = Store()
        d = decide(request(age=10), s)
        d["reasons"].append("FORGED")
        self.assertIn("FORGED", s.decisions["req-1"]["reasons"])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(request(), self.store)  # applicant "app-1", request "req-1"

    def test_caseworker_can_read_any_decision(self):
        d = read_decision("req-1", self.store, {"role": "caseworker", "id": "someone-else"})
        self.assertEqual(d["request_id"], "req-1")

    def test_applicant_can_read_own_decision(self):
        d = read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(d["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "app-2"})

    def test_role_check_is_case_sensitive(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "Caseworker", "id": "x"})

    def test_unknown_request_raises_key_error(self):
        with self.assertRaises(KeyError):
            read_decision("no-such", self.store, {"role": "caseworker"})

    def test_pinned_quirk_unknown_and_forbidden_differ(self):
        # PINNED QUIRK (NOTES.md #8): the error type reveals whether a request id exists.
        with self.assertRaises(KeyError):
            read_decision("no-such", self.store, {"id": "app-2"})
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "app-2"})

    def test_returned_decision_is_a_copy(self):
        d = read_decision("req-1", self.store, {"role": "caseworker"})
        d["status"] = "tampered"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    def test_pinned_quirk_anonymous_reader_sees_decision_with_no_applicant(self):
        # PINNED QUIRK (NOTES.md #9): reader.get("id") is None and the stored
        # applicant_id is None, so None == None grants access.
        s = Store()
        decide({"request_id": "orphan", "age": 30, "household_size": 1, "income": 1}, s)
        d = read_decision("orphan", s, {})
        self.assertEqual(d["request_id"], "orphan")


if __name__ == "__main__":
    unittest.main()

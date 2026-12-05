"""Regression tests for eligibility.py.

These are characterization tests: they pin what the production service does
today, so that a refactoring which changes behaviour fails loudly. Where the
current behaviour looks questionable, the test still asserts it and the
question is recorded in NOTES.md (referenced as "NOTES <n>"). If you
deliberately change one of those behaviours, update the test and NOTES.md
together.

Standard library only. Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision  # noqa: E402

_DROP = object()


def _req(**changes):
    """A complete, eligible request. Pass _DROP as a value to omit a field."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 35,
        "household_size": 1,
        "income": 10000,
    }
    for key, value in changes.items():
        if value is _DROP:
            request.pop(key, None)
        else:
            request[key] = value
    return request


CASEWORKER = {"role": "caseworker", "id": "cw-1"}


class ConstantsTests(unittest.TestCase):
    def test_public_constants(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(
            eligibility.REQUIRED,
            ("request_id", "applicant_id", "age", "household_size", "income"),
        )


class IncomeThresholdTests(unittest.TestCase):
    def test_thresholds_for_household_sizes(self):
        expected = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000, 6: 51000}
        for size, threshold in expected.items():
            with self.subTest(household_size=size):
                self.assertEqual(eligibility.income_threshold(size), threshold)

    def test_size_zero_raises_key_error(self):
        # NOTE 5: household sizes below 1 are not validated.
        with self.assertRaises(KeyError):
            eligibility.income_threshold(0)

    def test_fractional_size_is_accepted(self):
        # NOTE 6: 2.5 people gets 27000 + 6000 * 0.5.
        self.assertEqual(eligibility.income_threshold(2.5), 30000)


class DecisionEligibilityTests(unittest.TestCase):
    def test_complete_eligible_request(self):
        decision = decide(_req(), Store())
        self.assertEqual(decision, {
            "request_id": "req-1",
            "applicant_id": "app-1",
            "reasons": [],
            "missing": [],
            "status": "eligible",
        })

    def test_income_just_below_threshold_is_eligible(self):
        for size, threshold in ((1, 20000), (2, 27000), (3, 33000)):
            with self.subTest(household_size=size):
                decision = decide(
                    _req(household_size=size, income=threshold - 1), Store()
                )
                self.assertEqual(decision["status"], "eligible")

    def test_income_equal_to_threshold_is_ineligible(self):
        # The comparison is strict: income == threshold is ineligible.
        for size, threshold in ((1, 20000), (2, 27000), (3, 33000)):
            with self.subTest(household_size=size):
                decision = decide(
                    _req(household_size=size, income=threshold), Store()
                )
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_income_above_threshold_is_ineligible(self):
        decision = decide(_req(household_size=4, income=39001), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_age_17_is_ineligible(self):
        decision = decide(_req(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_18_is_not_an_age_reason(self):
        decision = decide(_req(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_age_zero_is_treated_as_present_and_underage(self):
        decision = decide(_req(age=0), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_negative_age_is_flagged_as_underage(self):
        decision = decide(_req(age=-3), Store())
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_no_upper_age_limit(self):
        decision = decide(_req(age=130), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_both_reasons_reported_in_order(self):
        decision = decide(_req(age=16, household_size=1, income=50000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_income_is_compared_after_int_conversion(self):
        # int() truncates toward zero, so 19999.9 is read as 19999.
        self.assertEqual(
            decide(_req(income=19999.9), Store())["status"], "eligible"
        )
        self.assertEqual(
            decide(_req(income=20000.0), Store())["status"], "ineligible"
        )

    def test_numeric_string_income_is_accepted(self):
        decision = decide(_req(income="19000"), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_decimal_string_income_raises_value_error(self):
        # NOTE 7: "25000.5" is rejected by int(), but "19000" is accepted.
        with self.assertRaises(ValueError):
            decide(_req(income="25000.5"), Store())

    def test_negative_income_is_accepted(self):
        # NOTE 8: no lower bound on income.
        decision = decide(_req(income=-5000), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_string_age_raises_type_error(self):
        # NOTE 9: types are not validated.
        with self.assertRaises(TypeError):
            decide(_req(age="17"), Store())

    def test_string_household_size_raises_type_error(self):
        with self.assertRaises(TypeError):
            decide(_req(household_size="2"), Store())

    def test_boolean_household_size_counts_as_integer(self):
        # True == 1 and hashes as 1, so it indexes THRESHOLDS[1].
        self.assertEqual(
            eligibility.income_threshold(True), eligibility.THRESHOLDS[1]
        )

    def test_whitespace_only_applicant_id_counts_as_present(self):
        # NOTE 11: only None and "" are treated as missing.
        decision = decide(_req(applicant_id="   "), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])


class MissingFieldTests(unittest.TestCase):
    def test_missing_request_id_is_incomplete(self):
        decision = decide(_req(request_id=_DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertIsNone(decision["request_id"])

    def test_missing_applicant_id_is_incomplete(self):
        decision = decide(_req(applicant_id=_DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])
        self.assertIsNone(decision["applicant_id"])

    def test_missing_age_is_incomplete(self):
        decision = decide(_req(age=_DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_missing_household_size_is_incomplete(self):
        decision = decide(_req(household_size=_DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])

    def test_none_and_empty_string_count_as_missing(self):
        for value in (None, ""):
            with self.subTest(value=value):
                decision = decide(_req(age=value), Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], ["age"])

    def test_missing_fields_listed_in_required_order(self):
        decision = decide(
            _req(age=None, household_size=_DROP, applicant_id=""), Store()
        )
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(
            decision["missing"], ["applicant_id", "age", "household_size"]
        )

    def test_incomplete_request_has_no_reasons(self):
        decision = decide(_req(age=_DROP, income=999999), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_missing_income_is_not_reported_as_missing(self):
        # NOTE 1: income is excluded from the required-field check, so a
        # request with no income is marked eligible.
        for changes in ({"income": _DROP}, {"income": None}, {"income": ""}):
            with self.subTest(changes=changes):
                decision = decide(_req(**changes), Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["missing"], [])
                self.assertEqual(decision["reasons"], [])

    def test_missing_income_with_underage_applicant_is_still_ineligible(self):
        decision = decide(_req(income=_DROP, age=16), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])


class StoreAndHistoryTests(unittest.TestCase):
    def test_decision_is_recorded_by_request_id(self):
        store = Store()
        decision = decide(_req(), store)
        self.assertEqual(store.decisions["req-1"], decision)

    def test_history_records_sequence_and_status(self):
        store = Store()
        decide(_req(request_id="a"), store)
        decide(_req(request_id="b", age=10), store)
        self.assertEqual(store.history, [
            {"seq": 1, "request_id": "a", "status": "eligible"},
            {"seq": 2, "request_id": "b", "status": "ineligible"},
        ])

    def test_incomplete_decisions_are_recorded(self):
        store = Store()
        decide(_req(age=_DROP), store)
        self.assertEqual(store.history, [
            {"seq": 1, "request_id": "req-1", "status": "incomplete"},
        ])

    def test_repeat_request_returns_stored_decision_unchanged(self):
        store = Store()
        first = decide(_req(), store)
        second = decide(_req(age=10, income=1), store)
        self.assertEqual(second, first)
        self.assertEqual(second["status"], "eligible")

    def test_repeat_request_does_not_append_history(self):
        store = Store()
        decide(_req(), store)
        decide(_req(), store)
        self.assertEqual(len(store.history), 1)

    def test_incomplete_decision_is_not_redecided_when_completed(self):
        # NOTE 3: a corrected resubmission with the same request_id gets the
        # stale incomplete decision back.
        store = Store()
        decide(_req(age=_DROP), store)
        resubmitted = decide(_req(), store)
        self.assertEqual(resubmitted["status"], "incomplete")
        self.assertEqual(resubmitted["missing"], ["age"])
        self.assertEqual(len(store.history), 1)

    def test_request_without_request_id_is_not_stored(self):
        # NOTE 12: no request_id means no record and no history entry.
        store = Store()
        decision = decide(_req(request_id=_DROP), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_empty_string_request_id_is_stored_under_empty_key(self):
        store = Store()
        decision = decide(_req(request_id=""), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertIn("", store.decisions)

    def test_returned_decision_is_a_top_level_copy(self):
        store = Store()
        decision = decide(_req(), store)
        decision["status"] = "tampered"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")

    def test_returned_lists_are_shared_with_store(self):
        # NOTE 10: only the top-level dict is copied, so the lists are shared.
        store = Store()
        decision = decide(_req(age=_DROP), store)
        decision["missing"].append("tampered")
        self.assertIn("tampered", store.decisions["req-1"]["missing"])

    def test_decide_does_not_mutate_request(self):
        request = _req(age=17)
        snapshot = dict(request)
        decide(request, Store())
        self.assertEqual(request, snapshot)

    def test_separate_stores_are_independent(self):
        first, second = Store(), Store()
        decide(_req(), first)
        self.assertEqual(second.decisions, {})
        self.assertEqual(second.history, [])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(_req(), self.store)

    def test_caseworker_can_read_any_decision(self):
        decision = read_decision("req-1", self.store, CASEWORKER)
        self.assertEqual(decision["request_id"], "req-1")
        self.assertEqual(decision["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        decision = read_decision(
            "req-1", self.store, {"role": "applicant", "id": "app-1"}
        )
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "applicant", "id": "app-2"})

    def test_unknown_role_without_matching_id_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "auditor", "id": "x"})

    def test_role_check_is_case_sensitive(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "Caseworker", "id": "x"})

    def test_reader_with_no_fields_is_refused_for_known_applicant(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {})

    def test_unknown_request_id_raises_key_error(self):
        # NOTE 13: a missing request surfaces as KeyError, not a not-found result.
        with self.assertRaises(KeyError):
            read_decision("no-such-request", self.store, CASEWORKER)

    def test_reader_without_id_can_read_decision_with_missing_applicant(self):
        # NOTE 2: applicant_id is None on the decision and reader.get("id") is
        # also None, so the equality check passes for an anonymous reader.
        store = Store()
        decide(_req(applicant_id=_DROP), store)
        decision = read_decision("req-1", store, {})
        self.assertEqual(decision["status"], "incomplete")

    def test_returned_decision_is_a_top_level_copy(self):
        decision = read_decision("req-1", self.store, CASEWORKER)
        decision["status"] = "tampered"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")


if __name__ == "__main__":
    unittest.main()

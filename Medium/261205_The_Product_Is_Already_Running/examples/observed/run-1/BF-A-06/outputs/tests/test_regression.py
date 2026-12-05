"""Regression tests for eligibility.py.

These are characterization tests: they pin what the production service does today so that
refactorings cannot change it silently. Where current behaviour looks wrong, the test still
pins it and is tagged SUSPECT(n); see NOTES.md for the numbered list and reasoning. If one of
those behaviours is deliberately changed, update the test and the note together.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def request(**overrides):
    """A complete, eligible-looking request. Override fields per test."""
    req = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 2,
        "income": 1000,
    }
    req.update(overrides)
    return req


class ModuleConstantsTests(unittest.TestCase):
    def test_public_constants(self):
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(
            eligibility.REQUIRED,
            ("request_id", "applicant_id", "age", "household_size", "income"),
        )


class IncomeThresholdTests(unittest.TestCase):
    def test_single_person(self):
        self.assertEqual(income_threshold(1), 20000)

    def test_two_people(self):
        self.assertEqual(income_threshold(2), 27000)

    def test_each_person_above_two_adds_6000(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(5), 45000)
        self.assertEqual(income_threshold(10), 27000 + 6000 * 8)

    def test_threshold_accepts_float_household_size_that_equals_an_int_key(self):
        self.assertEqual(income_threshold(2.0), 27000)
        self.assertEqual(income_threshold(1.0), 20000)

    def test_fractional_household_size_above_two_is_interpolated(self):
        # SUSPECT(3): household_size 2.5 is accepted and yields 27000 + 0.5 * 6000.
        self.assertEqual(income_threshold(2.5), 30000)

    def test_zero_household_size_raises_key_error(self):
        # SUSPECT(4): household_size 0 is not rejected by validation; it raises.
        with self.assertRaises(KeyError):
            income_threshold(0)


class DecideEligibleTests(unittest.TestCase):
    def test_eligible_request_is_eligible_with_no_reasons(self):
        decision = decide(request(), Store())
        self.assertEqual(
            decision,
            {
                "request_id": "req-1",
                "applicant_id": "app-1",
                "reasons": [],
                "missing": [],
                "status": "eligible",
            },
        )

    def test_decision_has_exactly_the_documented_keys(self):
        decision = decide(request(), Store())
        self.assertEqual(
            set(decision), {"request_id", "applicant_id", "reasons", "missing", "status"}
        )

    def test_adult_at_18_is_not_refused_on_age(self):
        decision = decide(request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertNotIn("AGE", decision["reasons"])

    def test_age_17_is_refused_on_age(self):
        decision = decide(request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_fractional_age_below_18_is_refused(self):
        decision = decide(request(age=17.9), Store())
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_age_zero_is_present_not_missing(self):
        # 0 is a real value, not "absent"; it is refused on age rather than marked incomplete.
        decision = decide(request(age=0), Store())
        self.assertEqual(decision["missing"], [])
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["status"], "ineligible")


class IncomeBoundaryTests(unittest.TestCase):
    def test_income_just_below_single_person_threshold_is_eligible(self):
        decision = decide(request(household_size=1, income=19999), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_income_equal_to_threshold_is_refused(self):
        # The comparison is strict: income must be below the threshold.
        decision = decide(request(household_size=1, income=20000), Store())
        self.assertEqual(decision["reasons"], ["INCOME"])
        self.assertEqual(decision["status"], "ineligible")

    def test_two_person_household_boundary(self):
        self.assertEqual(
            decide(request(request_id="a", household_size=2, income=26999), Store())["status"],
            "eligible",
        )
        self.assertEqual(
            decide(request(request_id="b", household_size=2, income=27000), Store())["reasons"],
            ["INCOME"],
        )

    def test_three_person_household_boundary(self):
        self.assertEqual(
            decide(request(request_id="a", household_size=3, income=32999), Store())["status"],
            "eligible",
        )
        self.assertEqual(
            decide(request(request_id="b", household_size=3, income=33000), Store())["reasons"],
            ["INCOME"],
        )

    def test_float_income_is_truncated_to_int_before_comparison(self):
        # SUSPECT(5): 19999.9 is truncated to 19999 and so passes; 20000.7 is truncated to
        # 20000 and fails. The truncation is silent and not documented.
        self.assertEqual(
            decide(request(request_id="a", household_size=1, income=19999.9), Store())["status"],
            "eligible",
        )
        self.assertEqual(
            decide(request(request_id="b", household_size=1, income=20000.7), Store())["reasons"],
            ["INCOME"],
        )

    def test_numeric_string_income_is_accepted(self):
        decision = decide(request(household_size=1, income="19999"), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_non_integer_string_income_raises(self):
        # SUSPECT(6): "25000.5" is a plausible yearly income but raises ValueError.
        with self.assertRaises(ValueError):
            decide(request(income="25000.5"), Store())

    def test_negative_income_is_eligible(self):
        # SUSPECT(7): no lower bound or sign check on income.
        decision = decide(request(income=-500), Store())
        self.assertEqual(decision["status"], "eligible")


class SuspectIncomeAbsenceTests(unittest.TestCase):
    """income is deliberately excluded from REQUIRED-field checks, so absent income is
    treated as 0 and the request is decided, not marked incomplete. SUSPECT(1)."""

    def test_missing_income_key_is_eligible_not_incomplete(self):
        req = request()
        del req["income"]
        decision = decide(req, Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_income_none_is_eligible_not_incomplete(self):
        decision = decide(request(income=None), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_empty_string_income_is_eligible_not_incomplete(self):
        decision = decide(request(income=""), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])


class MissingFieldTests(unittest.TestCase):
    def test_each_required_field_missing_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(field=field):
                req = request(request_id="m-" + field)
                del req[field]
                decision = decide(req, Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])
                self.assertEqual(decision["reasons"], [])

    def test_none_and_empty_string_count_as_missing(self):
        for field in ("applicant_id", "age", "household_size"):
            for absent in (None, ""):
                with self.subTest(field=field, value=absent):
                    req = request(request_id="m-%s-%r" % (field, absent))
                    req[field] = absent
                    decision = decide(req, Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])

    def test_missing_list_follows_required_field_order(self):
        decision = decide({}, Store())
        self.assertEqual(
            decision["missing"],
            ["request_id", "applicant_id", "age", "household_size"],
        )

    def test_incomplete_decision_has_no_eligibility_reasons_even_if_otherwise_ineligible(self):
        decision = decide(request(age=10, household_size=None), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_incomplete_decision_keeps_applicant_id_when_present(self):
        decision = decide({"request_id": "x", "applicant_id": "app-9"}, Store())
        self.assertEqual(decision["applicant_id"], "app-9")

    def test_missing_request_id_is_not_recorded(self):
        store = Store()
        decision = decide(request(request_id=None), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_missing_request_id_is_not_remembered_between_calls(self):
        store = Store()
        decide(request(request_id=None), store)
        decision = decide(request(request_id=None, age=10), store)
        self.assertEqual(decision["reasons"], [])  # still incomplete: nothing was stored
        self.assertEqual(decision["status"], "incomplete")


class ReasonOrderingTests(unittest.TestCase):
    def test_age_and_income_both_reported_in_order(self):
        decision = decide(request(age=16, household_size=1, income=50000), Store())
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])
        self.assertEqual(decision["status"], "ineligible")

    def test_only_income_reported_for_adult(self):
        decision = decide(request(age=40, household_size=1, income=50000), Store())
        self.assertEqual(decision["reasons"], ["INCOME"])


class DecideInputHandlingTests(unittest.TestCase):
    def test_request_is_not_mutated(self):
        req = request(age=10)
        snapshot = dict(req)
        decide(req, Store())
        self.assertEqual(req, snapshot)

    def test_decision_is_a_new_dict_each_time_for_new_request(self):
        store = Store()
        first = decide(request(request_id="a"), store)
        second = decide(request(request_id="b"), store)
        self.assertIsNot(first, second)

    def test_extra_request_fields_are_ignored(self):
        decision = decide(request(extra="whatever"), Store())
        self.assertNotIn("extra", decision)
        self.assertEqual(decision["status"], "eligible")

    def test_non_numeric_age_raises_type_error(self):
        # SUSPECT(8): age arrives as a string "17" and is compared to 18 without coercion.
        with self.assertRaises(TypeError):
            decide(request(age="17"), Store())


class StoreRecordingTests(unittest.TestCase):
    def test_new_store_is_empty(self):
        store = Store()
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_decision_is_recorded_by_request_id(self):
        store = Store()
        decision = decide(request(), store)
        self.assertEqual(store.decisions["req-1"], decision)

    def test_history_entry_records_seq_request_and_status(self):
        store = Store()
        decide(request(request_id="a"), store)
        decide(request(request_id="b", age=10), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
            ],
        )

    def test_history_records_incomplete_decisions_too(self):
        store = Store()
        decide(request(request_id="a", age=None), store)
        self.assertEqual(
            store.history, [{"seq": 1, "request_id": "a", "status": "incomplete"}]
        )

    def test_history_does_not_store_reasons(self):
        store = Store()
        decide(request(request_id="a", age=10), store)
        self.assertNotIn("reasons", store.history[0])


class IdempotencyTests(unittest.TestCase):
    def test_same_request_id_returns_stored_decision_without_new_history(self):
        store = Store()
        first = decide(request(), store)
        again = decide(request(), store)
        self.assertEqual(first, again)
        self.assertEqual(len(store.history), 1)

    def test_resubmitting_with_changed_content_returns_original_decision(self):
        store = Store()
        decide(request(age=30), store)
        second = decide(request(age=10), store)  # would be AGE if re-decided
        self.assertEqual(second["status"], "eligible")
        self.assertEqual(second["reasons"], [])
        self.assertEqual(len(store.history), 1)

    def test_stored_incomplete_decision_is_not_replaced_by_complete_resubmission(self):
        # SUSPECT(2): an incomplete request permanently blocks its request_id. A corrected
        # resubmission gets the stale "incomplete" result back.
        store = Store()
        decide(request(age=None), store)
        corrected = decide(request(age=30), store)
        self.assertEqual(corrected["status"], "incomplete")
        self.assertEqual(corrected["missing"], ["age"])
        self.assertEqual(len(store.history), 1)

    def test_duplicate_request_id_with_different_applicant_returns_first_applicant(self):
        store = Store()
        decide(request(applicant_id="app-1"), store)
        other = decide(request(applicant_id="app-2"), store)
        self.assertEqual(other["applicant_id"], "app-1")

    def test_stored_decision_is_copied_out_not_shared_at_top_level(self):
        store = Store()
        decide(request(), store)
        returned = decide(request(), store)
        returned["status"] = "tampered"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")

    def test_stored_decision_lists_are_shared_with_returned_decision(self):
        # SUSPECT(9): the copy is shallow, so mutating `reasons` or `missing` on a returned
        # decision alters the stored record.
        store = Store()
        first = decide(request(age=10), store)
        first["reasons"].append("INJECTED")
        self.assertEqual(decide(request(), store)["reasons"], ["AGE", "INJECTED"])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(request(request_id="r1", applicant_id="app-1"), self.store)

    def test_caseworker_can_read_any_decision(self):
        decision = read_decision("r1", self.store, {"role": "caseworker", "id": "staff-7"})
        self.assertEqual(decision["request_id"], "r1")

    def test_applicant_can_read_own_decision(self):
        decision = read_decision("r1", self.store, {"id": "app-1"})
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"id": "app-2"})

    def test_applicant_role_without_matching_id_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"role": "applicant", "id": "app-2"})

    def test_reader_with_no_identity_is_refused_for_normal_decision(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {})

    def test_permission_error_message_is_stable(self):
        with self.assertRaises(PermissionError) as ctx:
            read_decision("r1", self.store, {"id": "app-2"})
        self.assertEqual(str(ctx.exception), "reader may not see this decision")

    def test_returned_decision_is_a_copy(self):
        decision = read_decision("r1", self.store, {"role": "caseworker"})
        decision["status"] = "tampered"
        self.assertEqual(self.store.decisions["r1"]["status"], "eligible")

    def test_unknown_request_id_raises_key_error(self):
        # SUSPECT(10): an unknown id gives KeyError, while a known id the reader may not see gives
        # PermissionError. Callers can tell the two apart, which leaks whether an id exists.
        with self.assertRaises(KeyError):
            read_decision("no-such-id", self.store, {"role": "caseworker"})

    def test_unknown_request_id_is_distinct_from_permission_error(self):
        with self.assertRaises(KeyError):
            read_decision("no-such-id", self.store, {"id": "app-2"})
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"id": "app-2"})

    def test_reader_with_no_identity_can_read_decision_with_missing_applicant(self):
        # SUSPECT(11): a decision with applicant_id None matches any reader whose id is also
        # None, including an empty reader dict, so it is visible to anonymous readers.
        store = Store()
        decide({"request_id": "orphan", "age": 30, "household_size": 2, "income": 1}, store)
        decision = read_decision("orphan", store, {})
        self.assertEqual(decision["status"], "incomplete")
        self.assertIsNone(decision["applicant_id"])


if __name__ == "__main__":
    unittest.main()

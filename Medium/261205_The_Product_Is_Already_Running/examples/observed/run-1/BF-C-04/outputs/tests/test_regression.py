"""Regression tests for eligibility.py.

These tests pin what the production service does today, so that refactoring
cannot change it silently. Where current behaviour differs from the approved
policy in docs/policy.md, the test pins the CURRENT behaviour and is marked
"KNOWN DEVIATION <n>". Other pinned behaviour is marked "CURRENT BEHAVIOUR",
because the policy is silent or unclear there. <n> is the matching item in
NOTES.md. These tests are deliberate: if a fix changes the behaviour, the test
fails, and the fix must update the test and NOTES.md together.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import eligibility as E  # noqa: E402

BASE = {
    "request_id": "r1",
    "applicant_id": "a1",
    "age": 30,
    "household_size": 1,
    "income": 10000,
}


def req(*drop, **changes):
    """Return a copy of BASE with the given keys removed and changes applied."""
    r = dict(BASE)
    r.update(changes)
    for key in drop:
        del r[key]
    return r


class IncomeThresholdTests(unittest.TestCase):
    def test_threshold_values(self):
        expected = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000, 6: 51000, 8: 63000}
        for size, limit in expected.items():
            with self.subTest(household_size=size):
                self.assertEqual(E.income_threshold(size), limit)

    def test_income_one_euro_below_threshold_is_eligible(self):
        for size, limit in [(1, 20000), (2, 27000), (3, 33000), (6, 51000)]:
            with self.subTest(household_size=size):
                d = E.decide(req(household_size=size, income=limit - 1), E.Store())
                self.assertEqual(d["status"], "eligible")
                self.assertEqual(d["reasons"], [])

    def test_income_one_euro_above_threshold_is_ineligible(self):
        for size, limit in [(1, 20000), (2, 27000), (3, 33000), (6, 51000)]:
            with self.subTest(household_size=size):
                d = E.decide(req(household_size=size, income=limit + 1), E.Store())
                self.assertEqual(d["status"], "ineligible")
                self.assertEqual(d["reasons"], ["INCOME"])

    def test_known_deviation_1_income_exactly_at_threshold_is_ineligible(self):
        # KNOWN DEVIATION 1: policy item 3 says income AT OR BELOW the threshold
        # is eligible. The code tests `not income < threshold`, so equality is
        # treated as above the threshold and gets reason INCOME.
        for size, limit in [(1, 20000), (2, 27000), (3, 33000), (6, 51000)]:
            with self.subTest(household_size=size):
                d = E.decide(req(household_size=size, income=limit), E.Store())
                self.assertEqual(d["status"], "ineligible")
                self.assertEqual(d["reasons"], ["INCOME"])

    def test_zero_income_is_eligible(self):
        d = E.decide(req(income=0), E.Store())
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["reasons"], [])


class AgeTests(unittest.TestCase):
    def test_age_18_is_adult(self):
        self.assertEqual(E.decide(req(age=18), E.Store())["status"], "eligible")

    def test_age_17_is_ineligible_with_age_reason(self):
        d = E.decide(req(age=17), E.Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE"])

    def test_age_0_is_ineligible_with_age_reason(self):
        d = E.decide(req(age=0), E.Store())
        self.assertEqual(d["reasons"], ["AGE"])

    def test_age_and_income_reasons_are_listed_in_policy_order(self):
        d = E.decide(req(age=17, income=50000), E.Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE", "INCOME"])
        self.assertEqual(d["missing"], [])


class IncompleteRequestTests(unittest.TestCase):
    def test_each_required_field_missing_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(missing=field):
                d = E.decide(req(field), E.Store())
                self.assertEqual(d["status"], "incomplete")
                self.assertEqual(d["missing"], [field])
                self.assertEqual(d["reasons"], [])

    def test_none_and_empty_string_count_as_missing(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for empty in (None, ""):
                with self.subTest(field=field, value=empty):
                    d = E.decide(req(**{field: empty}), E.Store())
                    self.assertEqual(d["status"], "incomplete")
                    self.assertEqual(d["missing"], [field])

    def test_missing_fields_are_listed_in_policy_order(self):
        d = E.decide({"request_id": "r1"}, E.Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["applicant_id", "age", "household_size"])

    def test_decision_shape(self):
        d = E.decide(req(), E.Store())
        self.assertEqual(
            set(d),
            {"request_id", "applicant_id", "reasons", "missing", "status"},
        )
        self.assertEqual(d["request_id"], "r1")
        self.assertEqual(d["applicant_id"], "a1")

    def test_known_deviation_2_missing_income_is_not_flagged(self):
        # KNOWN DEVIATION 2: policy item 1 requires income, but the code
        # excludes it from the missing check and treats it as 0.
        for income in (None, ""):
            with self.subTest(income=income):
                d = E.decide(req(income=income), E.Store())
                self.assertEqual(d["status"], "eligible")
                self.assertEqual(d["missing"], [])
        d = E.decide(req("income"), E.Store())
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["missing"], [])


class RetryTests(unittest.TestCase):
    def setUp(self):
        self.store = E.Store()

    def test_retry_returns_recorded_decision_and_records_nothing_new(self):
        first = E.decide(req(age=17), self.store)
        history_before = list(self.store.history)
        retry = E.decide(req(age=40, income=1), self.store)  # different content, same request_id
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "ineligible")
        self.assertEqual(self.store.history, history_before)
        self.assertEqual(len(self.store.decisions), 1)

    def test_retry_returns_a_copy_of_the_top_level_decision(self):
        first = E.decide(req(), self.store)
        first["status"] = "changed"
        self.assertEqual(E.decide(req(), self.store)["status"], "eligible")

    def test_item_3_incomplete_decision_is_returned_on_retry_after_completion(self):
        # CURRENT BEHAVIOUR (uncertain, see NOTES.md item 3): the incomplete
        # decision is stored under the request_id, so a completed resubmission
        # returns it unchanged and the request can never be decided.
        d1 = E.decide(req("age"), self.store)
        self.assertEqual(d1["status"], "incomplete")
        d2 = E.decide(req(), self.store)
        self.assertEqual(d2["status"], "incomplete")
        self.assertEqual(d2["missing"], ["age"])


class AuditHistoryTests(unittest.TestCase):
    def setUp(self):
        self.store = E.Store()

    def test_each_new_decision_appends_one_entry_in_sequence(self):
        E.decide(req(request_id="r1", age=30), self.store)
        E.decide(req(request_id="r2", age=10), self.store)
        self.assertEqual(
            self.store.history,
            [
                {"seq": 1, "request_id": "r1", "status": "eligible"},
                {"seq": 2, "request_id": "r2", "status": "ineligible"},
            ],
        )

    def test_retry_does_not_append_to_history(self):
        E.decide(req(), self.store)
        E.decide(req(), self.store)
        self.assertEqual(len(self.store.history), 1)

    def test_item_4_incomplete_decision_is_audited(self):
        # CURRENT BEHAVIOUR (uncertain, see NOTES.md item 4): policy item 1
        # calls an incomplete request "not decided", yet it is recorded.
        E.decide(req("age"), self.store)
        self.assertEqual(
            self.store.history,
            [{"seq": 1, "request_id": "r1", "status": "incomplete"}],
        )

    def test_item_5_request_without_id_is_not_recorded(self):
        # CURRENT BEHAVIOUR (uncertain, see NOTES.md item 5): a decision with no
        # request_id is returned but not stored or audited.
        d = E.decide(req("request_id"), self.store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(self.store.decisions, {})
        self.assertEqual(self.store.history, [])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = E.Store()
        E.decide(req(), self.store)  # request r1 by applicant a1

    def test_caseworker_can_read_any_decision(self):
        d = E.read_decision("r1", self.store, {"role": "caseworker"})
        self.assertEqual(d["request_id"], "r1")
        self.assertEqual(d["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        d = E.read_decision("r1", self.store, {"id": "a1"})
        self.assertEqual(d["applicant_id"], "a1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            E.read_decision("r1", self.store, {"id": "someone-else"})

    def test_reader_with_no_identity_is_refused_for_a_normal_decision(self):
        with self.assertRaises(PermissionError):
            E.read_decision("r1", self.store, {})

    def test_item_7_role_match_is_case_sensitive(self):
        # CURRENT BEHAVIOUR (uncertain, see NOTES.md item 7): "Caseworker" is refused.
        with self.assertRaises(PermissionError):
            E.read_decision("r1", self.store, {"role": "Caseworker"})

    def test_returned_decision_is_a_copy_at_top_level(self):
        d = E.read_decision("r1", self.store, {"role": "caseworker"})
        d["status"] = "changed"
        self.assertEqual(self.store.decisions["r1"]["status"], "eligible")

    def test_item_8_unknown_request_id_raises_key_error(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 8): a bare KeyError, not a documented not-found error.
        with self.assertRaises(KeyError):
            E.read_decision("nope", self.store, {"role": "caseworker"})

    def test_known_deviation_6_anonymous_reader_can_read_decision_without_applicant(self):
        # KNOWN DEVIATION 6: when the decision has no applicant_id, the check
        # reader.get("id") == decision["applicant_id"] is None == None, so a
        # reader with no identity is allowed through. Policy item 7 says anyone
        # other than a caseworker or the applicant is refused.
        store = E.Store()
        E.decide(req("applicant_id"), store)
        d = E.read_decision("r1", store, {})
        self.assertEqual(d["status"], "incomplete")


class CallerAliasingTests(unittest.TestCase):
    def test_item_9_mutating_returned_reasons_changes_the_store(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 9): the returned decision shares
        # its reasons and missing lists with the stored record.
        store = E.Store()
        d = E.decide(req(age=10, income=99999), store)
        d["reasons"].append("X")
        self.assertEqual(store.decisions["r1"]["reasons"], ["AGE", "INCOME", "X"])


class InputHandlingTests(unittest.TestCase):
    # None of these inputs are specified by the policy. The tests pin current
    # behaviour so that a refactor cannot change it without notice.

    def test_item_10_numeric_string_income_is_accepted(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 10)
        d = E.decide(req(income="15000"), E.Store())
        self.assertEqual(d["status"], "eligible")

    def test_item_10_non_numeric_income_raises_value_error(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 10)
        with self.assertRaises(ValueError):
            E.decide(req(income="abc"), E.Store())

    def test_item_10_string_age_raises_type_error(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 10)
        with self.assertRaises(TypeError):
            E.decide(req(age="30"), E.Store())

    def test_item_11_household_size_zero_raises_key_error(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 11)
        with self.assertRaises(KeyError):
            E.decide(req(household_size=0), E.Store())

    def test_item_11_fractional_household_size_uses_formula(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 11): 2.5 gets the threshold 30000.
        self.assertEqual(E.decide(req(household_size=2.5, income=29000), E.Store())["status"], "eligible")
        self.assertEqual(E.decide(req(household_size=2.5, income=30001), E.Store())["status"], "ineligible")

    def test_item_12_negative_income_is_eligible(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 12)
        self.assertEqual(E.decide(req(income=-5000), E.Store())["status"], "eligible")

    def test_item_13_whitespace_only_applicant_id_counts_as_present(self):
        # CURRENT BEHAVIOUR (see NOTES.md item 13): policy item 1 says "empty".
        d = E.decide(req(applicant_id="   "), E.Store())
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["missing"], [])


if __name__ == "__main__":
    unittest.main()

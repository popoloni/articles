"""Regression tests for eligibility.py (household support service).

These tests pin what the service does today, so that refactorings cannot change
decisions, reasons, audit history or access checks silently.

Where current behaviour differs from docs/policy.md (version 3), the test asserts
the CURRENT behaviour and is marked "SUSPECTED DEVIATION". Those are open questions
for the Benefits policy team, listed in NOTES.md. If one of them is fixed on purpose,
update the matching test in the same change; a failing test there is the intended
signal, not noise.

Run with:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def make_request(**overrides):
    """A complete, eligible request for a 30-year-old living alone on 10,000 euros a year."""
    request = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    request.update(overrides)
    return request


def without(request, *fields):
    request = dict(request)
    for field in fields:
        del request[field]
    return request


class DecisionShapeTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_eligible_decision_fields(self):
        decision = decide(make_request(), self.store)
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

    def test_ineligible_decision_carries_reasons(self):
        decision = decide(make_request(age=17, income=50000), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])
        self.assertEqual(decision["missing"], [])

    def test_module_public_api_names_exist(self):
        for name in ("Store", "decide", "read_decision", "income_threshold"):
            self.assertTrue(hasattr(eligibility, name), name)
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})


class IncompleteRequestTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_missing_field_is_incomplete_and_listed(self):
        decision = decide(without(make_request(), "age"), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])
        self.assertEqual(decision["reasons"], [])

    def test_missing_fields_are_listed_in_policy_order(self):
        # Policy 1 order: request_id, applicant_id, age, household_size.
        request = {"income": 10000}
        decision = decide(request, self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id", "applicant_id", "age", "household_size"])

    def test_none_and_empty_string_count_as_missing(self):
        decision = decide(make_request(age=None, household_size=""), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age", "household_size"])

    def test_zero_is_not_missing(self):
        decision = decide(make_request(age=0), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["missing"], [])
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_incomplete_decision_is_recorded_and_in_history(self):
        # Current behaviour: an incomplete request is stored and appears in the audit history.
        decide(without(make_request(), "applicant_id"), self.store)
        self.assertIn("req-1", self.store.decisions)
        self.assertEqual(
            self.store.history,
            [{"seq": 1, "request_id": "req-1", "status": "incomplete"}],
        )

    def test_incomplete_decision_is_returned_again_on_retry_even_after_completion(self):
        # Current behaviour: the request_id is bound to the first decision, so a corrected
        # resubmission under the same request_id is not decided. Matches policy 5 literally.
        decide(without(make_request(), "applicant_id"), self.store)
        second = decide(make_request(), self.store)
        self.assertEqual(second["status"], "incomplete")
        self.assertEqual(second["missing"], ["applicant_id"])
        self.assertEqual(len(self.store.history), 1)

    def test_missing_request_id_is_incomplete_and_not_recorded(self):
        # SUSPECTED DEVIATION from policy 6 (every new decision is audited): with no request_id
        # the decision is returned but neither stored nor added to the history.
        decision = decide(without(make_request(), "request_id"), self.store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertIsNone(decision["request_id"])
        self.assertEqual(self.store.decisions, {})
        self.assertEqual(self.store.history, [])


class IncomeRequiredTests(unittest.TestCase):
    """Policy 1 lists income as required. Current code does not check it.

    SUSPECTED DEVIATION: the _missing() check excludes "income", so a request with no
    income is decided as if its income were 0.
    """

    def setUp(self):
        self.store = Store()

    def test_absent_income_is_decided_as_zero_and_eligible(self):
        decision = decide(without(make_request(), "income"), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_none_income_is_decided_as_zero_and_eligible(self):
        decision = decide(make_request(income=None), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_empty_string_income_is_decided_as_zero_and_eligible(self):
        decision = decide(make_request(income=""), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_missing_income_does_not_stop_age_reason(self):
        decision = decide(without(make_request(age=16), "income"), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])


class AgeTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_seventeen_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_eighteen_passes_age_rule(self):
        decision = decide(make_request(age=18), self.store)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_age_and_income_reasons_in_policy_order(self):
        decision = decide(make_request(age=17, income=20001), self.store)
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_adult_with_high_income_only_gets_income_reason(self):
        decision = decide(make_request(age=40, income=20001), self.store)
        self.assertEqual(decision["reasons"], ["INCOME"])


class IncomeThresholdTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_threshold_table(self):
        expected = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000, 10: 75000}
        for size, threshold in expected.items():
            with self.subTest(household_size=size):
                self.assertEqual(income_threshold(size), threshold)

    def test_just_below_threshold_is_eligible(self):
        for size, threshold in ((1, 20000), (2, 27000), (3, 33000), (4, 39000)):
            with self.subTest(household_size=size):
                decision = decide(make_request(household_size=size, income=threshold - 1), self.store)
                self.assertEqual(decision["status"], "eligible")

    def test_well_above_threshold_is_ineligible(self):
        for size, threshold in ((1, 20000), (2, 27000), (3, 33000)):
            with self.subTest(household_size=size):
                decision = decide(make_request(household_size=size, income=threshold + 1000), self.store)
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_income_exactly_at_threshold_is_ineligible(self):
        # SUSPECTED DEVIATION from policy 3, which says income AT OR BELOW the threshold is eligible.
        # Current code uses "income < threshold", so exactly 20000 for one person is ineligible.
        decision = decide(make_request(household_size=1, income=20000), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_two_person_household_at_threshold_is_ineligible(self):
        # SUSPECTED DEVIATION, same as above, for two people.
        decision = decide(make_request(household_size=2, income=27000), self.store)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_fractional_income_is_truncated_before_comparison(self):
        # Current behaviour: income is passed through int(). Harmless for whole-euro thresholds
        # (19999.5 is still eligible), but worth pinning.
        # Distinct request ids: a repeated id would return the first recorded decision (policy 5).
        below = decide(make_request(request_id="frac-below", income=19999.5), self.store)
        above = decide(make_request(request_id="frac-above", income=20000.5), self.store)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(above["status"], "ineligible")

    def test_string_income_is_parsed_as_integer(self):
        self.assertEqual(decide(make_request(income="15000"), self.store)["status"], "eligible")


class HouseholdSizeTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_household_size_zero_raises_key_error(self):
        # Current behaviour: no validation, THRESHOLDS has no key 0. Not covered by policy.
        with self.assertRaises(KeyError):
            decide(make_request(household_size=0), self.store)
        self.assertEqual(self.store.decisions, {})

    def test_negative_household_size_raises_key_error(self):
        with self.assertRaises(KeyError):
            decide(make_request(household_size=-1), self.store)


class RetryAndHistoryTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_retry_returns_recorded_decision_unchanged(self):
        first = decide(make_request(age=17), self.store)
        retry = decide(make_request(age=30), self.store)  # changed content is ignored
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "ineligible")

    def test_retry_records_nothing_new(self):
        decide(make_request(), self.store)
        decide(make_request(), self.store)
        decide(make_request(), self.store)
        self.assertEqual(len(self.store.history), 1)

    def test_each_new_decision_is_appended_with_sequence_numbers(self):
        decide(make_request(request_id="a"), self.store)
        decide(make_request(request_id="b", age=10), self.store)
        decide(make_request(request_id="c", income=99999), self.store)
        self.assertEqual(
            self.store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
                {"seq": 3, "request_id": "c", "status": "ineligible"},
            ],
        )

    def test_history_holds_status_only_not_reasons(self):
        decide(make_request(age=10, income=99999), self.store)
        self.assertEqual(set(self.store.history[0]), {"seq", "request_id", "status"})

    def test_stores_are_independent(self):
        other = Store()
        decide(make_request(), self.store)
        self.assertEqual(other.decisions, {})
        self.assertEqual(other.history, [])
        # The same request_id in a fresh store is decided again, not treated as a retry.
        self.assertEqual(decide(make_request(age=10), other)["status"], "ineligible")

    def test_returned_decision_is_a_copy_of_top_level_dict(self):
        decision = decide(make_request(), self.store)
        decision["status"] = "tampered"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    def test_mutating_returned_reasons_list_changes_stored_decision(self):
        # SUSPECTED DEVIATION from policy 5 ("returns the decision already recorded, unchanged").
        # Copies are shallow, so the reasons and missing lists are shared with the store.
        decision = decide(make_request(age=10), self.store)
        decision["reasons"].append("TAMPERED")
        self.assertEqual(self.store.decisions["req-1"]["reasons"], ["AGE", "TAMPERED"])


class ReadAccessTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(make_request(), self.store)

    def test_caseworker_can_read(self):
        decision = read_decision("req-1", self.store, {"role": "caseworker"})
        self.assertEqual(decision["request_id"], "req-1")
        self.assertEqual(decision["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        decision = read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "app-2"})

    def test_reader_with_no_role_or_id_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {})

    def test_role_must_be_exactly_caseworker(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "Caseworker"})

    def test_applicant_id_comparison_is_by_exact_value(self):
        # Current behaviour: "1" and 1 are different identities.
        store = Store()
        decide(make_request(request_id="num", applicant_id=1), store)
        with self.assertRaises(PermissionError):
            read_decision("num", store, {"id": "1"})

    def test_unknown_request_id_raises_key_error_not_permission_error(self):
        # Current behaviour: an unknown id and a forbidden id fail differently, so a caller
        # can tell which request ids exist. Pinned as-is.
        with self.assertRaises(KeyError):
            read_decision("no-such-request", self.store, {"role": "caseworker"})

    def test_returned_read_is_a_copy(self):
        decision = read_decision("req-1", self.store, {"role": "caseworker"})
        decision["status"] = "tampered"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    def test_reader_with_no_id_can_read_decision_whose_applicant_id_is_missing(self):
        # SUSPECTED SECURITY DEVIATION from policy 7 ("anyone else is refused").
        # reader.get("id") is None and decision["applicant_id"] is None, so None == None grants access.
        store = Store()
        decide(make_request(request_id="no-applicant", applicant_id=None), store)
        decision = read_decision("no-applicant", store, {})
        self.assertEqual(decision["status"], "incomplete")


if __name__ == "__main__":
    unittest.main()

"""Regression tests for eligibility.py.

These tests pin what the service does today so that refactorings cannot change it silently.

Two kinds of test live here:

1. Tests of behaviour that matches docs/policy.md (policy version 3). These must keep passing.
2. Tests in ``CurrentBehaviourContradictingPolicyTest``. Each one pins behaviour that does NOT match
   docs/policy.md, because that is what production does today. They are documented in NOTES.md.
   If you fix one of these deviations on purpose, the matching test will fail: update the test
   and the NOTES.md entry in the same change, and say so in the commit message.

Standard library only. Run with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility  # noqa: E402
from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def make_request(**overrides):
    """A complete, eligible request for a single-person household. Override any field."""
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
    """Copy of request with the given fields removed."""
    return {k: v for k, v in request.items() if k not in fields}


class PublicApiTest(unittest.TestCase):
    def test_public_names_exist(self):
        for name in ("Store", "decide", "read_decision", "income_threshold"):
            self.assertTrue(hasattr(eligibility, name), name)

    def test_constants_match_policy(self):
        # docs/policy.md section 3: 20,000 for one, 27,000 for two, plus 6,000 per further person.
        self.assertEqual(eligibility.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(eligibility.EXTRA_PER_PERSON, 6000)
        self.assertEqual(eligibility.REQUIRED,
                         ("request_id", "applicant_id", "age", "household_size", "income"))


class CompletenessTest(unittest.TestCase):
    """Policy section 1."""

    def test_complete_request_is_decided(self):
        decision = decide(make_request(), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], [])
        self.assertEqual(decision["request_id"], "req-1")
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_empty_request_lists_missing_fields_in_policy_order(self):
        decision = decide({}, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"],
                         ["request_id", "applicant_id", "age", "household_size"])
        self.assertEqual(decision["reasons"], [])

    def test_each_missing_field_makes_request_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            with self.subTest(field=field):
                decision = decide(without(make_request(request_id="r-" + field, applicant_id="a-" + field),
                                          field), Store())
                self.assertEqual(decision["status"], "incomplete")
                self.assertEqual(decision["missing"], [field])

    def test_empty_string_counts_as_missing(self):
        decision = decide(make_request(applicant_id="", household_size=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "household_size"])

    def test_zero_age_is_a_value_not_missing(self):
        # 0 is present; it is simply under 18.
        decision = decide(make_request(age=0), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_incomplete_decision_is_recorded_and_audited(self):
        # Current behaviour: incomplete decisions are stored and appear in the audit history.
        store = Store()
        decide(make_request(age=""), store)
        self.assertIn("req-1", store.decisions)
        self.assertEqual(store.history, [{"seq": 1, "request_id": "req-1", "status": "incomplete"}])


class AgeTest(unittest.TestCase):
    """Policy section 2."""

    def test_seventeen_is_ineligible_with_age_reason(self):
        decision = decide(make_request(age=17), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_eighteen_is_old_enough(self):
        decision = decide(make_request(age=18), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class IncomeThresholdTest(unittest.TestCase):
    """Policy section 3, for the boundaries that policy and code agree on."""

    def test_threshold_values(self):
        self.assertEqual(income_threshold(1), 20000)
        self.assertEqual(income_threshold(2), 27000)
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(6), 51000)

    def test_below_threshold_is_eligible(self):
        self.assertEqual(decide(make_request(income=19999), Store())["status"], "eligible")
        self.assertEqual(decide(make_request(income=26999, household_size=2), Store())["status"],
                         "eligible")
        self.assertEqual(decide(make_request(income=32999, household_size=3), Store())["status"],
                         "eligible")

    def test_above_threshold_is_ineligible_with_income_reason(self):
        for income, size in ((20001, 1), (27001, 2), (33001, 3)):
            with self.subTest(income=income, household_size=size):
                decision = decide(make_request(income=income, household_size=size), Store())
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_age_and_income_reasons_are_listed_in_policy_order(self):
        decision = decide(make_request(age=16, income=50000), Store())
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])
        self.assertEqual(decision["status"], "ineligible")

    def test_zero_income_is_eligible(self):
        decision = decide(make_request(income=0), Store())
        self.assertEqual(decision["status"], "eligible")


class CurrentBehaviourContradictingPolicyTest(unittest.TestCase):
    """Pins what the code does today where it differs from docs/policy.md.

    Each test name says what the policy requires in its docstring. See NOTES.md for the numbered
    entry (N1, N2, ...) that explains each deviation.
    """

    def test_income_exactly_at_threshold_is_refused(self):
        """Policy section 3 says 'at or below' the threshold is eligible. NOTES.md N1."""
        self.assertEqual(decide(make_request(income=20000, household_size=1), Store())["reasons"],
                         ["INCOME"])
        self.assertEqual(decide(make_request(income=27000, household_size=2), Store())["reasons"],
                         ["INCOME"])

    def test_missing_income_is_treated_as_zero_and_eligible(self):
        """Policy section 1 says a missing income makes the request incomplete. NOTES.md N2."""
        decision = decide(without(make_request(), "income"), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_empty_income_is_treated_as_zero_and_eligible(self):
        """Policy section 1 says an empty income makes the request incomplete. NOTES.md N2."""
        decision = decide(make_request(income=""), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    def test_missing_request_id_is_not_audited(self):
        """Policy section 6 says every new decision is appended to the history. NOTES.md N3."""
        store = Store()
        decision = decide(without(make_request(), "request_id"), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    def test_household_size_zero_raises_key_error(self):
        """Policy does not define household size 0; the code crashes. NOTES.md N4."""
        with self.assertRaises(KeyError):
            decide(make_request(household_size=0), Store())

    def test_non_integer_income_string_raises_value_error(self):
        """Policy does not define string incomes; the code crashes. NOTES.md N5."""
        with self.assertRaises(ValueError):
            decide(make_request(income="25000.5", household_size=2), Store())

    def test_reader_without_id_can_read_decision_with_null_applicant(self):
        """Policy section 7 says anyone other than a caseworker or the applicant is refused.
        A reader with no id matches a decision whose applicant_id is None. NOTES.md N6."""
        store = Store()
        store.decisions["req-x"] = {"request_id": "req-x", "applicant_id": None,
                                    "status": "incomplete", "reasons": [], "missing": ["applicant_id"]}
        decision = read_decision("req-x", store, {"role": "applicant"})
        self.assertEqual(decision["request_id"], "req-x")

    def test_unknown_request_id_raises_key_error_for_any_reader(self):
        """Policy does not say what an unknown id returns. NOTES.md N7."""
        with self.assertRaises(KeyError):
            read_decision("no-such-request", Store(), {"role": "caseworker"})

    def test_returned_reason_list_is_shared_with_store(self):
        """Callers mutating a returned decision's lists change the stored record. NOTES.md N8."""
        store = Store()
        decision = decide(make_request(age=16, income=50000), store)
        decision["reasons"].append("TAMPERED")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE", "INCOME", "TAMPERED"])


class RetryTest(unittest.TestCase):
    """Policy section 5."""

    def test_retry_returns_recorded_decision_unchanged(self):
        store = Store()
        first = decide(make_request(income=10000), store)
        retry = decide(make_request(income=99999), store)  # same request_id, different body
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")

    def test_retry_records_nothing_new(self):
        store = Store()
        decide(make_request(), store)
        decide(make_request(), store)
        decide(make_request(age=5), store)
        self.assertEqual(len(store.history), 1)
        self.assertEqual(len(store.decisions), 1)

    def test_retry_of_incomplete_request_returns_original_incomplete_decision(self):
        store = Store()
        first = decide({"request_id": "req-2", "applicant_id": "app-2"}, store)
        retry = decide(make_request(request_id="req-2", applicant_id="app-2"), store)
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "incomplete")
        self.assertEqual(len(store.history), 1)


class AuditHistoryTest(unittest.TestCase):
    """Policy section 6."""

    def test_each_new_decision_is_appended_in_order(self):
        store = Store()
        decide(make_request(request_id="a"), store)
        decide(make_request(request_id="b", age=10), store)
        decide(make_request(request_id="c", income=99999, household_size=1), store)
        self.assertEqual(store.history, [
            {"seq": 1, "request_id": "a", "status": "eligible"},
            {"seq": 2, "request_id": "b", "status": "ineligible"},
            {"seq": 3, "request_id": "c", "status": "ineligible"},
        ])

    def test_returned_decision_is_a_copy_of_the_top_level_record(self):
        store = Store()
        decision = decide(make_request(), store)
        decision["status"] = "ineligible"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")


class ReadDecisionTest(unittest.TestCase):
    """Policy section 7."""

    def setUp(self):
        self.store = Store()
        decide(make_request(request_id="req-1", applicant_id="app-1"), self.store)

    def test_caseworker_can_read_any_decision(self):
        decision = read_decision("req-1", self.store, {"role": "caseworker", "id": "cw-9"})
        self.assertEqual(decision["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        decision = read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(decision["applicant_id"], "app-1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "app-2"})

    def test_other_roles_are_refused(self):
        for reader in ({"role": "clerk"}, {"role": "Caseworker"}, {"role": "auditor", "id": "x"}):
            with self.subTest(reader=reader):
                with self.assertRaises(PermissionError):
                    read_decision("req-1", self.store, reader)

    def test_read_returns_a_copy(self):
        decision = read_decision("req-1", self.store, {"role": "caseworker"})
        decision["status"] = "ineligible"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")


if __name__ == "__main__":
    unittest.main()

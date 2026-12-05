"""Regression tests for eligibility.py.

These tests pin what the production eligibility service does today, so that
refactorings cannot change it silently. The reference for the intended
behaviour is docs/policy.md (version 3).

Three kinds of test are used:

* Plain tests: current behaviour that matches docs/policy.md. Must pass.
* ``test_known_*_current_behaviour``: current behaviour that does NOT match
  docs/policy.md (see NOTES.md). These pin today's output so any change is
  noticed. When the bug is fixed, these tests fail on purpose: update them to
  the policy behaviour and delete the matching expectedFailure test.
* ``@unittest.expectedFailure`` tests: the policy behaviour for the known bugs.
  They are expected to fail today. If one starts passing, unittest reports an
  "unexpected success", which makes the run fail, so the marker gets removed.

Standard library only. Run with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import eligibility as el  # noqa: E402


def request(**overrides):
    """A complete, eligible one-person request, with optional field overrides.

    Pass a value of None to remove a field from the request entirely.
    """
    base = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    for key, value in overrides.items():
        if value is None:
            base.pop(key, None)
        else:
            base[key] = value
    return base


def decide_one(**overrides):
    """Decide one request in a fresh store and return (decision, store)."""
    store = el.Store()
    return el.decide(request(**overrides), store), store


class IncomeThresholdTests(unittest.TestCase):
    """Policy 3: 20,000 for one, 27,000 for two, plus 6,000 per further person."""

    def test_thresholds_for_one_to_five_people(self):
        self.assertEqual(el.income_threshold(1), 20000)
        self.assertEqual(el.income_threshold(2), 27000)
        self.assertEqual(el.income_threshold(3), 33000)
        self.assertEqual(el.income_threshold(4), 39000)
        self.assertEqual(el.income_threshold(5), 45000)

    def test_constants(self):
        self.assertEqual(el.THRESHOLDS, {1: 20000, 2: 27000})
        self.assertEqual(el.EXTRA_PER_PERSON, 6000)
        self.assertEqual(
            el.REQUIRED, ("request_id", "applicant_id", "age", "household_size", "income")
        )


class EligibleAndIneligibleTests(unittest.TestCase):
    """Policies 2 and 3 for complete requests, where the code matches the policy."""

    def test_adult_well_below_threshold_is_eligible(self):
        decision, _ = decide_one(income=10000)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])
        self.assertEqual(decision["missing"], [])

    def test_age_18_is_allowed(self):
        decision, _ = decide_one(age=18, income=1)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_age_17_is_ineligible_with_age_reason(self):
        decision, _ = decide_one(age=17, income=1)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_income_just_below_threshold_is_eligible(self):
        decision, _ = decide_one(household_size=1, income=19999)
        self.assertEqual(decision["status"], "eligible")

    def test_income_fraction_above_threshold_is_ineligible(self):
        decision, _ = decide_one(household_size=1, income=20000.5)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_income_well_above_threshold_is_ineligible_with_income_reason(self):
        decision, _ = decide_one(household_size=1, income=50000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_two_person_household_threshold_applied(self):
        below, _ = decide_one(household_size=2, income=26999)
        above, _ = decide_one(household_size=2, income=27001)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(above["status"], "ineligible")
        self.assertEqual(above["reasons"], ["INCOME"])

    def test_three_person_household_gets_extra_allowance(self):
        below, _ = decide_one(household_size=3, income=32999)
        above, _ = decide_one(household_size=3, income=33001)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(above["status"], "ineligible")

    def test_large_household_threshold_applied(self):
        below, _ = decide_one(household_size=5, income=44999)
        above, _ = decide_one(household_size=5, income=45001)
        self.assertEqual(below["status"], "eligible")
        self.assertEqual(above["status"], "ineligible")

    def test_age_and_income_reasons_listed_in_policy_order(self):
        decision, _ = decide_one(age=16, household_size=1, income=90000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])

    def test_zero_income_is_eligible(self):
        decision, _ = decide_one(income=0)
        self.assertEqual(decision["status"], "eligible")

    def test_decision_echoes_ids_and_has_expected_keys(self):
        decision, _ = decide_one(request_id="abc", applicant_id="who")
        self.assertEqual(decision["request_id"], "abc")
        self.assertEqual(decision["applicant_id"], "who")
        self.assertEqual(
            set(decision), {"request_id", "applicant_id", "status", "reasons", "missing"}
        )


class IncompleteRequestTests(unittest.TestCase):
    """Policy 1: missing or empty fields make a request incomplete, listed in REQUIRED order."""

    def test_missing_request_id_is_incomplete(self):
        decision, _ = decide_one(request_id=None)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])
        self.assertEqual(decision["reasons"], [])

    def test_empty_applicant_id_is_incomplete(self):
        decision, _ = decide_one(applicant_id="")
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])

    def test_none_age_is_incomplete(self):
        decision, _ = decide_one(age=None)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["age"])

    def test_missing_household_size_is_incomplete(self):
        decision, _ = decide_one(household_size=None)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])

    def test_missing_fields_listed_in_policy_order(self):
        decision, _ = decide_one(request_id=None, age=None, household_size="")
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id", "age", "household_size"])

    def test_incomplete_request_is_not_evaluated_for_age(self):
        # Policy 1: an incomplete request is not decided, so no AGE reason is given.
        decision, _ = decide_one(age=10, applicant_id=None)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["reasons"], [])

    def test_incomplete_request_is_recorded_and_audited(self):
        decision, store = decide_one(age=None)
        self.assertIn("req-1", store.decisions)
        self.assertEqual(store.history, [
            {"seq": 1, "request_id": "req-1", "status": "incomplete"},
        ])


class IdempotencyAndAuditTests(unittest.TestCase):
    """Policies 5 and 6: retries return the recorded decision; new decisions are audited."""

    def test_retry_returns_recorded_decision_even_if_payload_changes(self):
        store = el.Store()
        first = el.decide(request(income=10000), store)
        retry = el.decide(request(income=90000), store)
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")

    def test_retry_records_nothing_new(self):
        store = el.Store()
        el.decide(request(), store)
        el.decide(request(), store)
        el.decide(request(), store)
        self.assertEqual(len(store.history), 1)
        self.assertEqual(len(store.decisions), 1)

    def test_each_new_decision_is_appended_in_sequence(self):
        store = el.Store()
        el.decide(request(request_id="a", income=1), store)
        el.decide(request(request_id="b", income=90000), store)
        self.assertEqual(store.history, [
            {"seq": 1, "request_id": "a", "status": "eligible"},
            {"seq": 2, "request_id": "b", "status": "ineligible"},
        ])

    def test_history_entry_holds_only_id_seq_and_status(self):
        store = el.Store()
        el.decide(request(), store)
        self.assertEqual(set(store.history[0]), {"seq", "request_id", "status"})

    def test_returned_decision_is_a_copy_of_the_stored_one_at_top_level(self):
        store = el.Store()
        decision = el.decide(request(), store)
        decision["status"] = "tampered"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")


class ReadDecisionTests(unittest.TestCase):
    """Policy 7: caseworkers and the applicant concerned may read; anyone else is refused."""

    def setUp(self):
        self.store = el.Store()
        el.decide(request(request_id="r-9", applicant_id="app-9", income=1), self.store)

    def test_caseworker_may_read(self):
        decision = el.read_decision("r-9", self.store, {"role": "caseworker"})
        self.assertEqual(decision["request_id"], "r-9")
        self.assertEqual(decision["applicant_id"], "app-9")

    def test_applicant_may_read_own_decision(self):
        decision = el.read_decision("r-9", self.store, {"id": "app-9"})
        self.assertEqual(decision["status"], "eligible")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("r-9", self.store, {"id": "someone-else"})

    def test_reader_with_no_role_or_id_is_refused_for_normal_decision(self):
        with self.assertRaises(PermissionError):
            el.read_decision("r-9", self.store, {})

    def test_unknown_request_id_raises_key_error(self):
        with self.assertRaises(KeyError):
            el.read_decision("missing", self.store, {"role": "caseworker"})


class KnownDeviationTests(unittest.TestCase):
    """Behaviour that contradicts docs/policy.md. See NOTES.md for each item.

    Each bug has a ``*_current_behaviour`` test that pins today's output and an
    expectedFailure test for the policy behaviour.
    """

    # Bug 1: income is exempt from the missing-field check, so an absent or
    # empty income is treated as 0 and the request is decided as eligible.
    def test_known_missing_income_current_behaviour(self):
        decision, _ = decide_one(income=None)
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    @unittest.expectedFailure
    def test_missing_income_is_incomplete_per_policy(self):
        decision, _ = decide_one(income=None)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_empty_income_is_incomplete_per_policy(self):
        decision, _ = decide_one(income="")
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    # Bug 2: the income check uses "not income < threshold", so income exactly
    # equal to the threshold is ineligible with reason INCOME.
    def test_known_income_at_threshold_current_behaviour(self):
        decision, _ = decide_one(household_size=1, income=20000)
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    @unittest.expectedFailure
    def test_income_at_threshold_is_eligible_per_policy(self):
        decision, _ = decide_one(household_size=1, income=20000)
        self.assertEqual(decision["status"], "eligible")

    @unittest.expectedFailure
    def test_two_person_income_at_threshold_is_eligible_per_policy(self):
        decision, _ = decide_one(household_size=2, income=27000)
        self.assertEqual(decision["status"], "eligible")

    # Bug 3: a request without request_id is decided but never reaches the audit history.
    def test_known_no_request_id_not_audited_current_behaviour(self):
        store = el.Store()
        decision = el.decide(request(request_id=None), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.history, [])

    @unittest.expectedFailure
    def test_decision_without_request_id_is_audited_per_policy(self):
        store = el.Store()
        el.decide(request(request_id=None), store)
        self.assertEqual(len(store.history), 1)

    # Bug 4: the returned decision shares its reasons/missing lists with the stored record.
    def test_known_mutating_returned_decision_alters_store_current_behaviour(self):
        store = el.Store()
        decision = el.decide(request(age=10, income=1), store)
        decision["reasons"].append("TAMPERED")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE", "TAMPERED"])

    @unittest.expectedFailure
    def test_recorded_decision_unchanged_by_caller_mutation_per_policy(self):
        store = el.Store()
        decision = el.decide(request(age=10, income=1), store)
        decision["reasons"].append("TAMPERED")
        self.assertEqual(el.decide(request(age=10, income=1), store)["reasons"], ["AGE"])

    # Bug 5: read_decision compares ids with ==, so a reader without an id matches
    # a decision whose applicant_id is None (which happens for incomplete requests).
    def test_known_anonymous_reader_sees_decision_without_applicant_current_behaviour(self):
        store = el.Store()
        el.decide(request(applicant_id=None), store)
        decision = el.read_decision("req-1", store, {})
        self.assertIsNone(decision["applicant_id"])

    @unittest.expectedFailure
    def test_anonymous_reader_refused_per_policy(self):
        store = el.Store()
        el.decide(request(applicant_id=None), store)
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", store, {})


if __name__ == "__main__":
    unittest.main()

"""Regression tests for eligibility.py.

These tests pin what the service does today so that refactorings cannot change it silently.

Two kinds of test appear here:

* Plain tests assert the current behaviour. Where that behaviour is known to diverge from the
  approved policy (docs/policy.md), the test name or comment says so and NOTES.md gives the
  details.
* ``expectedFailure`` tests assert the approved policy for those divergences. They are marked
  expected-failure so the suite passes now. When a divergence is fixed, its policy test starts
  passing, unittest reports an unexpected success, and the run fails. The matching pinned test
  must then be updated deliberately.

Run with: python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def request(**overrides):
    """A complete, eligible request unless overridden."""
    base = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 15000,
    }
    base.update(overrides)
    return base


def without(*fields):
    req = request()
    for f in fields:
        del req[f]
    return req


class IncomeThresholdTests(unittest.TestCase):
    def test_threshold_for_one_and_two_people(self):
        self.assertEqual(income_threshold(1), 20000)
        self.assertEqual(income_threshold(2), 27000)

    def test_each_further_person_adds_6000(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(5), 45000)

    def test_household_size_zero_raises_key_error(self):
        # Current behaviour: no validation of household_size. Not in policy; see NOTES.md.
        with self.assertRaises(KeyError):
            income_threshold(0)

    def test_fractional_household_size_is_accepted(self):
        # Current behaviour: 2.5 people gives 27000 + 3000. Not in policy; see NOTES.md.
        self.assertEqual(income_threshold(2.5), 30000)


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_complete_request_under_threshold_is_eligible(self):
        d = decide(request(income=19999), self.store)
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["reasons"], [])
        self.assertEqual(d["missing"], [])
        self.assertEqual(d["request_id"], "req-1")
        self.assertEqual(d["applicant_id"], "app-1")

    def test_decision_has_exactly_the_documented_keys(self):
        d = decide(request(), self.store)
        self.assertEqual(set(d), {"request_id", "applicant_id", "status", "reasons", "missing"})

    def test_age_17_is_ineligible_with_age_reason(self):
        d = decide(request(age=17), self.store)
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE"])

    def test_age_18_is_allowed(self):
        d = decide(request(age=18), self.store)
        self.assertEqual(d["status"], "eligible")

    def test_income_above_threshold_is_ineligible_with_income_reason(self):
        d = decide(request(household_size=1, income=20001), self.store)
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["INCOME"])

    def test_fractional_income_just_below_threshold_is_eligible(self):
        # Current behaviour: income is truncated with int() before comparison.
        d = decide(request(household_size=1, income=19999.9), self.store)
        self.assertEqual(d["status"], "eligible")

    def test_numeric_string_income_is_accepted(self):
        # Current behaviour: "15000" is converted with int(). Not in policy; see NOTES.md.
        d = decide(request(income="15000"), self.store)
        self.assertEqual(d["status"], "eligible")

    def test_non_numeric_income_raises_value_error(self):
        # Current behaviour: an unparseable income is not reported as incomplete or invalid.
        with self.assertRaises(ValueError):
            decide(request(income="abc"), self.store)

    def test_age_and_income_reasons_are_listed_in_policy_order(self):
        d = decide(request(age=16, household_size=1, income=50000), self.store)
        self.assertEqual(d["reasons"], ["AGE", "INCOME"])
        self.assertEqual(d["status"], "ineligible")

    def test_income_exactly_at_threshold_is_currently_ineligible(self):
        # CURRENT BEHAVIOUR. Contradicts policy §3 ("at or below" is eligible); see NOTES.md.
        d = decide(request(household_size=1, income=20000), self.store)
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["INCOME"])

    @unittest.expectedFailure
    def test_policy_income_exactly_at_threshold_is_eligible(self):
        d = decide(request(household_size=1, income=20000), self.store)
        self.assertEqual(d["status"], "eligible")

    def test_missing_income_is_currently_eligible(self):
        # CURRENT BEHAVIOUR. _missing() excludes income, and a missing income is read as 0.
        # Contradicts policy §1; see NOTES.md.
        d = decide(without("income"), self.store)
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["missing"], [])

    @unittest.expectedFailure
    def test_policy_missing_income_is_incomplete(self):
        d = decide(without("income"), self.store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["income"])

    def test_empty_income_is_currently_eligible(self):
        # CURRENT BEHAVIOUR. Same cause as the missing-income case; see NOTES.md.
        d = decide(request(income=""), self.store)
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["missing"], [])


class IncompleteRequestTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_missing_request_id_is_reported(self):
        d = decide(without("request_id"), self.store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["request_id"])
        self.assertEqual(d["reasons"], [])

    def test_missing_applicant_id_is_reported(self):
        d = decide(without("applicant_id"), self.store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["applicant_id"])

    def test_missing_age_and_household_size_listed_in_policy_order(self):
        d = decide(without("household_size", "age"), self.store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["age", "household_size"])

    def test_empty_string_counts_as_missing(self):
        d = decide(request(applicant_id="", age=""), self.store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["applicant_id", "age"])

    def test_none_counts_as_missing(self):
        d = decide(request(household_size=None), self.store)
        self.assertEqual(d["missing"], ["household_size"])

    def test_incomplete_request_is_not_decided_on_age(self):
        # An incomplete request is not decided, so a missing field must not produce AGE or INCOME.
        d = decide(without("applicant_id", "income"), self.store)
        self.assertEqual(d["reasons"], [])

    def test_incomplete_decision_is_recorded_in_store_and_history(self):
        decide(without("age"), self.store)
        self.assertIn("req-1", self.store.decisions)
        self.assertEqual(self.store.history, [{"seq": 1, "request_id": "req-1", "status": "incomplete"}])

    def test_request_without_request_id_is_not_recorded_in_history(self):
        # CURRENT BEHAVIOUR. Contradicts policy §6 (every new decision is audited); see NOTES.md.
        d = decide(without("request_id"), self.store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(self.store.history, [])
        self.assertEqual(self.store.decisions, {})

    @unittest.expectedFailure
    def test_policy_request_without_request_id_is_audited(self):
        decide(without("request_id"), self.store)
        self.assertEqual(len(self.store.history), 1)


class RetryAndHistoryTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def test_retry_returns_recorded_decision_unchanged(self):
        first = decide(request(income=15000), self.store)
        retry = decide(request(income=50000), self.store)  # changed payload, same request_id
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")

    def test_retry_records_nothing_new(self):
        decide(request(), self.store)
        decide(request(), self.store)
        decide(request(), self.store)
        self.assertEqual(len(self.store.history), 1)

    def test_each_new_decision_is_appended_with_sequence_numbers(self):
        decide(request(request_id="a"), self.store)
        decide(request(request_id="b", age=10), self.store)
        self.assertEqual(
            self.store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
            ],
        )

    def test_retry_of_incomplete_request_returns_recorded_incomplete_decision(self):
        decide(without("age"), self.store)
        retry = decide(request(), self.store)  # now complete, same request_id
        self.assertEqual(retry["status"], "incomplete")
        self.assertEqual(retry["missing"], ["age"])

    def test_returned_decision_is_a_copy_at_top_level(self):
        d = decide(request(), self.store)
        d["status"] = "tampered"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    def test_mutating_returned_reasons_currently_changes_stored_record(self):
        # CURRENT BEHAVIOUR. The copy is shallow, so the reasons list is shared with the store.
        d = decide(request(), self.store)
        d["reasons"].append("INJECTED")
        self.assertEqual(self.store.decisions["req-1"]["reasons"], ["INJECTED"])

    @unittest.expectedFailure
    def test_policy_retry_returns_decision_unaffected_by_caller_mutation(self):
        d = decide(request(), self.store)
        d["reasons"].append("INJECTED")
        retry = decide(request(), self.store)
        self.assertEqual(retry["reasons"], [])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        decide(request(request_id="r1", applicant_id="alice"), self.store)

    def test_caseworker_can_read_any_decision(self):
        d = read_decision("r1", self.store, {"role": "caseworker", "id": "cw-9"})
        self.assertEqual(d["applicant_id"], "alice")
        self.assertEqual(d["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        d = read_decision("r1", self.store, {"id": "alice"})
        self.assertEqual(d["request_id"], "r1")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"id": "bob"})

    def test_unknown_role_without_matching_id_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"role": "auditor"})

    def test_role_match_is_case_sensitive(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"role": "Caseworker"})

    def test_unknown_request_id_raises_key_error(self):
        # Current behaviour: a missing id raises KeyError, not a PermissionError or a not-found result.
        with self.assertRaises(KeyError):
            read_decision("nope", self.store, {"role": "caseworker"})

    def test_returned_read_is_a_copy(self):
        d = read_decision("r1", self.store, {"role": "caseworker"})
        d["status"] = "tampered"
        self.assertEqual(self.store.decisions["r1"]["status"], "eligible")

    def test_anonymous_reader_can_read_decision_with_missing_applicant_id(self):
        # CURRENT BEHAVIOUR. An incomplete decision has applicant_id None. A reader with no id
        # also gets None from reader.get("id"), so the two compare equal. Contradicts policy §7;
        # see NOTES.md.
        decide(without("applicant_id"), self.store)
        d = read_decision("req-1", self.store, {})
        self.assertEqual(d["status"], "incomplete")

    @unittest.expectedFailure
    def test_policy_anonymous_reader_is_refused(self):
        decide(without("applicant_id"), self.store)
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {})


class StoreTests(unittest.TestCase):
    def test_new_store_is_empty(self):
        s = Store()
        self.assertEqual(s.decisions, {})
        self.assertEqual(s.history, [])

    def test_stores_are_independent(self):
        a, b = Store(), Store()
        decide(request(), a)
        self.assertEqual(b.decisions, {})
        self.assertEqual(b.history, [])


if __name__ == "__main__":
    unittest.main()

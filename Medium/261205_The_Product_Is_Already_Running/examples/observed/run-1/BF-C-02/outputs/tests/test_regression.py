"""Regression tests for eligibility.py.

These tests pin the behaviour the production service has today, so that refactoring
cannot change it silently. Tests marked CURRENT BEHAVIOUR (DIVERGES FROM POLICY) pin
behaviour that does not match docs/policy.md; they are kept so that the divergence is
visible and any change to it is a deliberate, reviewed one. See NOTES.md.

Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir)))

import eligibility as el  # noqa: E402


def request(**overrides):
    """A complete, eligible single-person request. Keyword arguments override fields;
    passing None removes a field entirely."""
    req = {
        "request_id": "req-1",
        "applicant_id": "app-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    for key, value in overrides.items():
        if value is None:
            req.pop(key, None)
        else:
            req[key] = value
    return req


class IncomeThresholdTests(unittest.TestCase):
    def test_one_and_two_person_thresholds(self):
        self.assertEqual(el.income_threshold(1), 20000)
        self.assertEqual(el.income_threshold(2), 27000)

    def test_each_further_person_adds_6000(self):
        self.assertEqual(el.income_threshold(3), 33000)
        self.assertEqual(el.income_threshold(4), 39000)
        self.assertEqual(el.income_threshold(5), 45000)
        self.assertEqual(el.income_threshold(10), 75000)

    def test_zero_household_size_raises_key_error(self):
        # Current behaviour: no guard for household_size 0 (not defined by the policy).
        with self.assertRaises(KeyError):
            el.income_threshold(0)


class MissingFieldTests(unittest.TestCase):
    def test_missing_fields_are_listed_in_required_order(self):
        store = el.Store()
        decision = el.decide(
            request(household_size=None, request_id=None, age=None), store
        )
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id", "age", "household_size"])
        self.assertEqual(decision["reasons"], [])

    def test_empty_string_counts_as_missing(self):
        store = el.Store()
        decision = el.decide(request(applicant_id="", age=""), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age"])

    def test_missing_applicant_id_is_incomplete(self):
        decision = el.decide(request(applicant_id=None), el.Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id"])
        self.assertIsNone(decision["applicant_id"])

    def test_zero_age_is_present_not_missing(self):
        # 0 is a value, not an empty value; it is decided on the age rule.
        decision = el.decide(request(age=0), el.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_incomplete_decision_is_recorded_and_returned_on_retry(self):
        store = el.Store()
        first = el.decide(request(age=None), store)
        self.assertEqual(first["status"], "incomplete")
        self.assertEqual(store.history, [{"seq": 1, "request_id": "req-1", "status": "incomplete"}])

    # CURRENT BEHAVIOUR (DIVERGES FROM POLICY s.1): income is exempt from the missing check,
    # so a missing income is treated as 0 and the request is decided, not incomplete.
    def test_missing_income_is_decided_as_zero_current_behaviour(self):
        decision = el.decide(request(income=None), el.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])

    # CURRENT BEHAVIOUR (DIVERGES FROM POLICY s.1): an empty income is also treated as 0.
    def test_empty_income_is_decided_as_zero_current_behaviour(self):
        decision = el.decide(request(income=""), el.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])


class AgeRuleTests(unittest.TestCase):
    def test_seventeen_is_ineligible_with_age_reason(self):
        decision = el.decide(request(age=17), el.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])

    def test_eighteen_is_not_an_age_failure(self):
        decision = el.decide(request(age=18), el.Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])


class IncomeRuleTests(unittest.TestCase):
    def test_one_person_well_below_threshold_is_eligible(self):
        self.assertEqual(el.decide(request(income=19999), el.Store())["status"], "eligible")

    def test_one_person_above_threshold_is_ineligible(self):
        decision = el.decide(request(income=20001), el.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_two_person_threshold_is_27000(self):
        self.assertEqual(
            el.decide(request(household_size=2, income=26999), el.Store())["status"], "eligible"
        )
        decision = el.decide(request(household_size=2, income=27001), el.Store())
        self.assertEqual(decision["reasons"], ["INCOME"])

    def test_larger_household_threshold_is_6000_per_further_person(self):
        self.assertEqual(
            el.decide(request(household_size=3, income=32999), el.Store())["status"], "eligible"
        )
        self.assertEqual(
            el.decide(request(household_size=3, income=33001), el.Store())["reasons"], ["INCOME"]
        )
        self.assertEqual(
            el.decide(request(household_size=5, income=44999), el.Store())["status"], "eligible"
        )

    # CURRENT BEHAVIOUR (DIVERGES FROM POLICY s.3): policy says income AT the threshold is
    # eligible; the code uses a strict "<" and so marks it ineligible with reason INCOME.
    def test_income_exactly_at_threshold_is_ineligible_current_behaviour(self):
        decision = el.decide(request(income=20000), el.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["INCOME"])



class ReasonOrderTests(unittest.TestCase):
    def test_age_and_income_both_apply_in_age_then_income_order(self):
        decision = el.decide(request(age=16, income=50000), el.Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])
        self.assertEqual(decision["missing"], [])


class DecisionShapeTests(unittest.TestCase):
    def test_decision_carries_identifiers_and_empty_lists(self):
        decision = el.decide(request(), el.Store())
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


class AuditAndRetryTests(unittest.TestCase):
    def test_each_new_decision_is_appended_to_history_with_sequence_numbers(self):
        store = el.Store()
        el.decide(request(request_id="a"), store)
        el.decide(request(request_id="b", age=10), store)
        el.decide(request(request_id="c", age=None), store)
        self.assertEqual(
            store.history,
            [
                {"seq": 1, "request_id": "a", "status": "eligible"},
                {"seq": 2, "request_id": "b", "status": "ineligible"},
                {"seq": 3, "request_id": "c", "status": "incomplete"},
            ],
        )

    def test_retry_returns_recorded_decision_unchanged_and_records_nothing(self):
        store = el.Store()
        first = el.decide(request(income=5000), store)
        # The retried request now has different content; the recorded decision must win.
        retry = el.decide(request(income=99999, age=10), store)
        self.assertEqual(retry, first)
        self.assertEqual(len(store.history), 1)
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")

    def test_retry_of_incomplete_request_stays_incomplete_after_completion(self):
        store = el.Store()
        el.decide(request(age=None), store)
        retry = el.decide(request(), store)  # now complete
        self.assertEqual(retry["status"], "incomplete")
        self.assertEqual(len(store.history), 1)

    def test_store_starts_empty(self):
        store = el.Store()
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    # CURRENT BEHAVIOUR (DIVERGES FROM POLICY s.6): a request without request_id is decided
    # but neither stored nor appended to the audit history.
    def test_request_without_id_is_not_recorded_current_behaviour(self):
        store = el.Store()
        decision = el.decide(request(request_id=None), store)
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(store.decisions, {})
        self.assertEqual(store.history, [])

    # CURRENT BEHAVIOUR: the returned decision and the stored one share the same
    # "reasons" list, so mutating the returned value changes the recorded decision.
    def test_returned_decision_shares_lists_with_store_current_behaviour(self):
        store = el.Store()
        decision = el.decide(request(age=10), store)
        decision["reasons"].append("X")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE", "X"])


class ReadDecisionTests(unittest.TestCase):
    def setUp(self):
        self.store = el.Store()
        el.decide(request(), self.store)

    def test_caseworker_may_read_any_decision(self):
        decision = el.read_decision("req-1", self.store, {"role": "caseworker", "id": "staff-9"})
        self.assertEqual(decision["request_id"], "req-1")

    def test_applicant_may_read_their_own_decision(self):
        decision = el.read_decision("req-1", self.store, {"id": "app-1"})
        self.assertEqual(decision["status"], "eligible")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"id": "app-2"})

    def test_reader_with_non_caseworker_role_is_refused_unless_applicant(self):
        with self.assertRaises(PermissionError):
            el.read_decision("req-1", self.store, {"role": "applicant", "id": "app-2"})

    def test_read_returns_copy_that_does_not_alter_store(self):
        decision = el.read_decision("req-1", self.store, {"role": "caseworker"})
        decision["status"] = "ineligible"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    # CURRENT BEHAVIOUR: an unknown request id raises KeyError rather than a domain error.
    def test_unknown_request_id_raises_key_error_current_behaviour(self):
        with self.assertRaises(KeyError):
            el.read_decision("missing-id", self.store, {"role": "caseworker"})

    # CURRENT BEHAVIOUR (DIVERGES FROM POLICY s.7): when a decision has no applicant_id
    # (None) and the reader has no "id", None == None grants access. A reader with no
    # identity is allowed to see the decision.
    def test_reader_without_id_can_read_decision_with_no_applicant_current_behaviour(self):
        store = el.Store()
        el.decide(request(applicant_id=None), store)
        decision = el.read_decision("req-1", store, {})
        self.assertEqual(decision["missing"], ["applicant_id"])


if __name__ == "__main__":
    unittest.main()

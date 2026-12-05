"""Regression tests for eligibility.py (production household support service).

These tests pin what the service does today so that refactorings cannot change it silently.
Three groups of test exist:

* Tests asserting behaviour required by docs/policy.md (version 3). These must pass.
* Tests marked @unittest.expectedFailure. Each one asserts policy-required behaviour that the
  current code does NOT provide (see NOTES.md). They report as "expected failure", so the suite
  passes today. When someone fixes the bug, the test reports "unexpected success", the run fails,
  and the decorator must be removed so the test becomes a normal regression test.
* Tests named *_pinned_* that record current behaviour the policy does not specify, or that
  conflicts with the policy and is flagged in NOTES.md. Changing them is a behaviour change and
  needs a decision, not just a test update.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eligibility import Store, decide, income_threshold, read_decision  # noqa: E402


def request(**overrides):
    """A complete, eligible request for a single applicant aged 30 with income 10,000."""
    req = {
        "request_id": "req-1",
        "applicant_id": "applicant-1",
        "age": 30,
        "household_size": 1,
        "income": 10000,
    }
    req.update(overrides)
    return req


class IncompleteRequestTests(unittest.TestCase):
    # Policy 1

    def test_complete_request_is_decided(self):
        d = decide(request(), Store())
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["missing"], [])

    def test_missing_fields_are_listed_in_policy_order(self):
        req = request(request_id="", applicant_id=None, household_size=None)
        d = decide(req, Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["request_id", "applicant_id", "household_size"])

    def test_empty_string_counts_as_missing(self):
        d = decide(request(applicant_id=""), Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["applicant_id"])

    def test_incomplete_request_has_no_reasons(self):
        d = decide(request(age=None), Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["reasons"], [])
        self.assertEqual(d["missing"], ["age"])

    def test_incomplete_decision_is_recorded_in_history(self):
        store = Store()
        decide(request(household_size=None), store)
        self.assertEqual(
            store.history,
            [{"seq": 1, "request_id": "req-1", "status": "incomplete"}],
        )

    @unittest.expectedFailure
    def test_income_none_is_incomplete(self):
        # Policy 1 requires income. Current code treats None as 0 and decides eligible.
        d = decide(request(income=None), Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["income"])

    @unittest.expectedFailure
    def test_income_absent_is_incomplete(self):
        # Policy 1 requires income. Current code omits income from the missing check.
        req = request()
        del req["income"]
        d = decide(req, Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["income"])

    @unittest.expectedFailure
    def test_income_empty_string_is_incomplete(self):
        d = decide(request(income=""), Store())
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(d["missing"], ["income"])


class AgeTests(unittest.TestCase):
    # Policy 2

    def test_age_17_is_ineligible_with_age_reason(self):
        d = decide(request(age=17), Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE"])

    def test_age_18_is_not_refused_on_age(self):
        d = decide(request(age=18), Store())
        self.assertEqual(d["status"], "eligible")
        self.assertEqual(d["reasons"], [])

    def test_age_zero_is_ineligible_not_missing(self):
        d = decide(request(age=0), Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE"])
        self.assertEqual(d["missing"], [])

    def test_string_age_raises_type_error_pinned(self):
        # Not specified by policy. Current code crashes instead of deciding or rejecting.
        with self.assertRaises(TypeError):
            decide(request(age="30"), Store())


class IncomeThresholdTests(unittest.TestCase):
    # Policy 3

    def test_threshold_for_one_and_two_people(self):
        self.assertEqual(income_threshold(1), 20000)
        self.assertEqual(income_threshold(2), 27000)

    def test_threshold_adds_6000_per_further_person(self):
        self.assertEqual(income_threshold(3), 33000)
        self.assertEqual(income_threshold(4), 39000)
        self.assertEqual(income_threshold(10), 75000)

    def test_income_below_threshold_is_eligible(self):
        for size, income in [(1, 19999), (2, 26999), (3, 32999), (4, 38999)]:
            with self.subTest(household_size=size, income=income):
                d = decide(request(household_size=size, income=income), Store())
                self.assertEqual(d["status"], "eligible")

    def test_income_one_above_threshold_is_ineligible_with_income_reason(self):
        for size, income in [(1, 20001), (2, 27001), (3, 33001)]:
            with self.subTest(household_size=size, income=income):
                d = decide(request(household_size=size, income=income), Store())
                self.assertEqual(d["status"], "ineligible")
                self.assertEqual(d["reasons"], ["INCOME"])

    @unittest.expectedFailure
    def test_income_exactly_at_threshold_is_eligible(self):
        # Policy 3 says "at or below the threshold is eligible". Current code uses strict "<",
        # so households exactly at the threshold are refused with reason INCOME.
        for size, income in [(1, 20000), (2, 27000), (3, 33000)]:
            with self.subTest(household_size=size, income=income):
                d = decide(request(household_size=size, income=income), Store())
                self.assertEqual(d["status"], "eligible")
                self.assertEqual(d["reasons"], [])

    def test_zero_income_is_eligible(self):
        d = decide(request(income=0), Store())
        self.assertEqual(d["status"], "eligible")

    def test_negative_income_is_eligible_pinned(self):
        # Policy does not say what to do with negative income. Current code accepts it.
        d = decide(request(income=-5), Store())
        self.assertEqual(d["status"], "eligible")

    def test_numeric_string_income_is_accepted_pinned(self):
        # Policy does not cover string income. Current code converts it with int().
        d = decide(request(income="10000"), Store())
        self.assertEqual(d["status"], "eligible")

    def test_non_numeric_income_raises_value_error_pinned(self):
        with self.assertRaises(ValueError):
            decide(request(income="lots"), Store())

    def test_household_size_zero_raises_key_error_pinned(self):
        # Policy does not define household size 0. Current code crashes with KeyError.
        with self.assertRaises(KeyError):
            decide(request(household_size=0), Store())


class ReasonTests(unittest.TestCase):
    # Policy 4

    def test_age_and_income_reasons_in_policy_order(self):
        d = decide(request(age=17, household_size=1, income=50000), Store())
        self.assertEqual(d["status"], "ineligible")
        self.assertEqual(d["reasons"], ["AGE", "INCOME"])

    def test_income_only_reason(self):
        d = decide(request(age=40, household_size=2, income=30000), Store())
        self.assertEqual(d["reasons"], ["INCOME"])


class RetryTests(unittest.TestCase):
    # Policy 5

    def test_retry_returns_recorded_decision_unchanged(self):
        store = Store()
        first = decide(request(income=10000), store)
        retry = decide(request(income=50000), store)  # same request_id, different content
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")

    def test_retry_records_nothing_new(self):
        store = Store()
        decide(request(), store)
        decisions_before = dict(store.decisions)
        history_before = list(store.history)
        decide(request(), store)
        self.assertEqual(store.decisions, decisions_before)
        self.assertEqual(store.history, history_before)

    def test_returned_decision_top_level_is_a_copy(self):
        store = Store()
        d = decide(request(), store)
        d["status"] = "ineligible"
        self.assertEqual(store.decisions["req-1"]["status"], "eligible")

    @unittest.expectedFailure
    def test_returned_decision_reasons_list_is_not_shared_with_store(self):
        # Policy 5: the recorded decision is returned unchanged. decide() makes only a shallow
        # copy, so mutating the returned "reasons" list changes the stored decision. See NOTES.md.
        store = Store()
        d = decide(request(age=17), store)
        d["reasons"].append("INCOME")
        self.assertEqual(store.decisions["req-1"]["reasons"], ["AGE"])

    def test_incomplete_decision_is_not_refreshed_on_retry_pinned(self):
        # Policy 5 read literally: the recorded decision is returned unchanged, even when the
        # retry supplies the missing field. Flagged in NOTES.md as worth confirming.
        store = Store()
        decide(request(applicant_id=None), store)
        d = decide(request(applicant_id="applicant-1"), store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(len(store.history), 1)


class AuditHistoryTests(unittest.TestCase):
    # Policy 6

    def test_each_new_decision_is_appended_with_sequence_numbers(self):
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

    def test_request_without_request_id_is_not_recorded_pinned(self):
        # Policy 6 says every new decision is appended. This decision has no request id, so
        # current code returns it but stores and audits nothing. Flagged in NOTES.md.
        store = Store()
        d = decide(request(request_id=None), store)
        self.assertEqual(d["status"], "incomplete")
        self.assertEqual(store.history, [])
        self.assertEqual(store.decisions, {})


class ReadDecisionTests(unittest.TestCase):
    # Policy 7

    def setUp(self):
        self.store = Store()
        decide(request(), self.store)

    def test_caseworker_can_read_any_decision(self):
        d = read_decision("req-1", self.store, {"role": "caseworker", "id": "staff-9"})
        self.assertEqual(d["request_id"], "req-1")
        self.assertEqual(d["status"], "eligible")

    def test_applicant_can_read_own_decision(self):
        d = read_decision("req-1", self.store, {"id": "applicant-1"})
        self.assertEqual(d["applicant_id"], "applicant-1")

    def test_applicant_with_role_can_read_own_decision(self):
        d = read_decision("req-1", self.store, {"role": "applicant", "id": "applicant-1"})
        self.assertEqual(d["status"], "eligible")

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"id": "applicant-2"})

    def test_reader_with_no_id_or_role_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {})

    def test_applicant_role_without_matching_id_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("req-1", self.store, {"role": "applicant"})

    def test_returned_decision_is_a_copy(self):
        d = read_decision("req-1", self.store, {"role": "caseworker"})
        d["status"] = "ineligible"
        self.assertEqual(self.store.decisions["req-1"]["status"], "eligible")

    def test_unknown_request_id_raises_key_error_pinned(self):
        # Not specified by policy. Current code raises KeyError for any reader.
        with self.assertRaises(KeyError):
            read_decision("no-such-id", self.store, {"role": "caseworker"})

    @unittest.expectedFailure
    def test_reader_with_no_id_cannot_read_decision_without_applicant(self):
        # Policy 7: anyone other than a caseworker or the applicant is refused. Current code
        # compares None == None when both the reader id and applicant_id are missing, so an
        # anonymous reader can read an incomplete decision.
        store = Store()
        decide(request(applicant_id=None), store)
        with self.assertRaises(PermissionError):
            read_decision("req-1", store, {})


if __name__ == "__main__":
    unittest.main()

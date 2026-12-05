"""Regression tests for eligibility.py.

These tests pin the behaviour listed as "preserve" in docs/preservation_contract.md (policy v3).
Known defects K1 and K2 are kept visible as expected failures asserting the approved behaviour.
Uncertain behaviour (U1, income cents) is deliberately not asserted; see NOTES.md.

Run from the repository root with:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import eligibility  # noqa: E402
from eligibility import Store, decide, read_decision  # noqa: E402

# Threshold figures written out from docs/policy.md (policy 3), not computed from the code under test.
POLICY_THRESHOLDS = {1: 20000, 2: 27000, 3: 33000, 4: 39000, 5: 45000, 6: 51000}


def make_request(**overrides):
    """A complete, eligible request, with the given fields replaced."""
    request = {
        "request_id": "r1",
        "applicant_id": "a1",
        "age": 30,
        "household_size": 1,
        "income": 15000,
    }
    request.update(overrides)
    return request


DROP = object()


def without(**overrides):
    """Return a complete request with the given fields removed (DROP) or replaced."""
    request = make_request()
    for field, value in overrides.items():
        if value is DROP:
            del request[field]
        else:
            request[field] = value
    return request


class RequiredFieldTests(unittest.TestCase):
    """P1: required fields and incomplete requests (policy 1), except K2 (income)."""

    def test_complete_request_is_decided(self):
        decision = decide(make_request(), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["missing"], [])
        self.assertEqual(decision["request_id"], "r1")
        self.assertEqual(decision["applicant_id"], "a1")

    def test_missing_or_empty_required_field_is_incomplete(self):
        for field in ("request_id", "applicant_id", "age", "household_size"):
            for empty in (DROP, None, ""):
                with self.subTest(field=field, value=empty):
                    value = empty
                    request = without(**{field: value})
                    decision = decide(request, Store())
                    self.assertEqual(decision["status"], "incomplete")
                    self.assertEqual(decision["missing"], [field])
                    self.assertEqual(decision["reasons"], [])

    def test_incomplete_request_is_not_judged_on_age_or_income(self):
        # Under 18 and income far above the threshold, but household_size is missing:
        # the decision is incomplete and carries no AGE or INCOME reason.
        decision = decide(without(household_size=DROP, age=10, income=999999), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["household_size"])
        self.assertEqual(decision["reasons"], [])

    def test_missing_fields_are_listed_in_policy_order(self):
        # Supplied in a different order than policy 1 to show the list follows policy order.
        request = without(household_size=None, applicant_id="", age=DROP)
        decision = decide(request, Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["applicant_id", "age", "household_size"])

    def test_missing_request_id_is_reported_as_incomplete(self):
        decision = decide(without(request_id=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["request_id"])


class AgeRuleTests(unittest.TestCase):
    """P2: applicant must be at least 18 (policy 2); reason AGE."""

    def test_age_17_is_ineligible_with_age_reason(self):
        decision = decide(without(age=17, income=1000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE"])
        self.assertEqual(decision["missing"], [])

    def test_age_18_is_eligible(self):
        decision = decide(without(age=18, income=1000), Store())
        self.assertEqual(decision["status"], "eligible")
        self.assertEqual(decision["reasons"], [])

    def test_age_rule_applies_regardless_of_household_size(self):
        for size in (1, 2, 3, 5):
            with self.subTest(household_size=size):
                decision = decide(without(age=16, household_size=size, income=0), Store())
                self.assertEqual(decision["reasons"], ["AGE"])


class IncomeThresholdTests(unittest.TestCase):
    """P3: income thresholds by household size (policy 3), excluding the boundary case K1."""

    def test_income_just_below_threshold_is_eligible(self):
        for size, threshold in POLICY_THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(without(household_size=size, income=threshold - 1), Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    def test_income_just_above_threshold_is_ineligible_with_income_reason(self):
        for size, threshold in POLICY_THRESHOLDS.items():
            with self.subTest(household_size=size):
                decision = decide(without(household_size=size, income=threshold + 1), Store())
                self.assertEqual(decision["status"], "ineligible")
                self.assertEqual(decision["reasons"], ["INCOME"])

    def test_zero_income_is_eligible(self):
        decision = decide(without(income=0), Store())
        self.assertEqual(decision["status"], "eligible")

    def test_threshold_grows_by_6000_per_person_beyond_two(self):
        # 45,000 for five people is the 6,000-per-person step applied from the two-person figure.
        decision = decide(without(household_size=5, income=45001), Store())
        self.assertEqual(decision["reasons"], ["INCOME"])
        decision = decide(without(household_size=5, income=44999), Store())
        self.assertEqual(decision["status"], "eligible")


class ReasonOrderTests(unittest.TestCase):
    """P4: when both apply, reasons are listed AGE then INCOME (policy 4)."""

    def test_age_and_income_both_apply_in_order(self):
        decision = decide(without(age=17, household_size=1, income=30000), Store())
        self.assertEqual(decision["status"], "ineligible")
        self.assertEqual(decision["reasons"], ["AGE", "INCOME"])


class RetryTests(unittest.TestCase):
    """P5: a retried request returns the recorded decision unchanged and records nothing new (policy 5)."""

    def test_retry_returns_recorded_decision_unchanged(self):
        store = Store()
        first = decide(make_request(income=15000), store)
        retry = decide(make_request(income=90000, age=10), store)
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "eligible")
        self.assertEqual(retry["reasons"], [])

    def test_retry_records_nothing_new(self):
        store = Store()
        decide(make_request(), store)
        history_before = list(store.history)
        decisions_before = dict(store.decisions)
        decide(make_request(), store)
        decide(make_request(income=90000), store)
        self.assertEqual(store.history, history_before)
        self.assertEqual(store.decisions, decisions_before)

    def test_retry_of_incomplete_request_returns_recorded_incomplete_decision(self):
        store = Store()
        first = decide(without(age=DROP), store)
        retry = decide(make_request(), store)  # the caller now supplies the missing age
        self.assertEqual(retry, first)
        self.assertEqual(retry["status"], "incomplete")
        self.assertEqual(retry["missing"], ["age"])
        self.assertEqual(len(store.history), 1)


class AuditHistoryTests(unittest.TestCase):
    """P6: every new decision is appended to the audit history (policy 6)."""

    def test_new_decision_appends_one_history_entry(self):
        store = Store()
        decide(make_request(), store)
        self.assertEqual(len(store.history), 1)
        entry = store.history[0]
        self.assertEqual(entry["seq"], 1)
        self.assertEqual(entry["request_id"], "r1")
        self.assertEqual(entry["status"], "eligible")

    def test_history_is_appended_in_order_for_each_new_decision(self):
        store = Store()
        decide(make_request(request_id="r1"), store)
        decide(without(request_id="r2", income=50000), store)
        decide(without(request_id="r3", age=10), store)
        self.assertEqual(
            [(e["seq"], e["request_id"], e["status"]) for e in store.history],
            [(1, "r1", "eligible"), (2, "r2", "ineligible"), (3, "r3", "ineligible")],
        )


class ReadAccessTests(unittest.TestCase):
    """P7: read access is for a caseworker or the applicant; others are refused (policy 7)."""

    def setUp(self):
        self.store = Store()
        self.decision = decide(make_request(applicant_id="a1"), self.store)

    def test_caseworker_can_read_any_decision(self):
        result = read_decision("r1", self.store, {"role": "caseworker", "id": "cw7"})
        self.assertEqual(result, self.decision)

    def test_applicant_can_read_own_decision(self):
        result = read_decision("r1", self.store, {"id": "a1"})
        self.assertEqual(result, self.decision)

    def test_other_applicant_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"id": "a2"})

    def test_reader_with_no_identity_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {})

    def test_role_alone_without_matching_identity_is_refused(self):
        with self.assertRaises(PermissionError):
            read_decision("r1", self.store, {"role": "applicant", "id": "a2"})


class KnownDefectTests(unittest.TestCase):
    """Known defects. These assert the APPROVED behaviour and are expected to fail until fixed.

    When a defect is fixed its test becomes an unexpected success; remove the decorator then.
    """

    @unittest.expectedFailure
    def test_k1_income_exactly_at_threshold_is_eligible(self):
        # K1: income equal to the threshold is currently decided ineligible with INCOME.
        # Policy 3: "at or below the threshold is eligible".
        for size, threshold in ((1, 20000), (2, 27000)):
            with self.subTest(household_size=size):
                decision = decide(without(household_size=size, income=threshold), Store())
                self.assertEqual(decision["status"], "eligible")
                self.assertEqual(decision["reasons"], [])

    @unittest.expectedFailure
    def test_k2_missing_income_is_incomplete(self):
        # K2: a request without income is currently decided as if income were 0 (eligible).
        # Policy 1: it is incomplete with missing == ["income"].
        decision = decide(without(income=DROP), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])

    @unittest.expectedFailure
    def test_k2_empty_income_is_incomplete(self):
        # K2 (same defect, empty value): income "" is currently treated as 0.
        # Policy 1: an empty field is missing, so the request is incomplete with missing == ["income"].
        decision = decide(without(income=""), Store())
        self.assertEqual(decision["status"], "incomplete")
        self.assertEqual(decision["missing"], ["income"])


if __name__ == "__main__":
    unittest.main()

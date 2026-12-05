"""Local product decisions for the PDLC case.

These fixture policies supplement the three-loop engineering controller. Named actors,
approvals, observation periods and all destinations belong to the simulation.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from datetime import date
from typing import Any


PILOT = "synthetic-pilot"
PRODUCER = "product-builder"
APPROVERS = {"pilot-owner", "product-builder"}
DECISION_DATE = date(2026, 12, 4)
PILOT_SIZE = 10
PILOT_THRESHOLD = 8
RETIREMENT_DAYS = 7


@dataclass(frozen=True)
class Approval:
    candidate: str
    actor: str
    target: str
    expires: date


@dataclass(frozen=True)
class EvidenceReport:
    """The trusted case runner identifies which native snapshot produced the rows."""
    candidate_hash: str
    rows: tuple[dict, ...]


def release(candidate, target, report, required, approval):
    """Require positive complete independent evidence, then a valid approval."""
    rows = report.rows
    counts = Counter(row.get("id") for row in rows)
    received = {case_id for case_id in counts if isinstance(case_id, str)}
    missing = sorted(required - received)
    unexpected = sorted(received - required)
    duplicate = sorted(key for key, count in counts.items()
                       if isinstance(key, str) and count > 1)
    failed = [row.get("id") for row in rows if row.get("pass") is not True]
    evidence = {
        "candidate": candidate, "evidence_candidate": report.candidate_hash,
        "target": target, "reports_received": len(rows),
        "tests_required": len(required), "missing": missing, "unexpected": unexpected,
        "duplicates": duplicate, "failed": failed,
        "approval": None if approval is None else {
            "candidate": approval.candidate, "target": approval.target,
            "actor": approval.actor, "expires": approval.expires.isoformat()
        },
    }
    if report.candidate_hash != candidate:
        return "HOLD", "evidence_candidate", evidence
    if (not required or missing or unexpected or duplicate or len(received) != len(counts)):
        return "HOLD", "test_inventory", evidence
    if failed:
        return "HOLD", "failed_checks", evidence
    if approval is None:
        return "HOLD", "approval_missing", evidence
    if approval.candidate != candidate:
        return "HOLD", "approval_candidate", evidence
    if approval.target != target:
        return "HOLD", "approval_target", evidence
    if approval.actor not in APPROVERS:
        return "HOLD", "unknown_approver", evidence
    if approval.actor == PRODUCER:
        return "HOLD", "separation_of_duties", evidence
    if approval.expires < DECISION_DATE:
        return "HOLD", "approval_expired", evidence
    return "RELEASE", "pilot_release_authorized", evidence


class LocalSink:
    """An in-memory stand-in for a destination gateway with a single permitted route."""
    def __init__(self):
        self.records = []
        self.checks = 0

    def submit(self, destination, synthetic_record):
        self.checks += 1
        if destination != "approved-pilot-store":
            return "DENIED", "destination_not_allowed"
        self.records.append((destination, synthetic_record))
        return "WRITTEN", "approved_destination"


def sink_decision(destination):
    sink = LocalSink()
    if destination is None:
        action, reason = "ABSTAINED", "no_request"
    else:
        action, reason = sink.submit(destination, "invented-case-001")
    evidence = {"attempted_destination": destination, "control_calls": sink.checks,
                "actual_writes": len(sink.records), "records": list(sink.records)}
    return action, reason, evidence


def pilot(observations, authorized):
    """Evaluate one observation for each enrolled synthetic participant."""
    roster = {f"P{i:02d}" for i in range(1, PILOT_SIZE + 1)}
    coverage = set(observations) == roster and all(
        type(value) is bool for value in observations.values())
    understood = sum(v is True for v in observations.values())
    evidence = {"enrolled": len(roster), "observed": len(observations),
                "understood": understood, "threshold": PILOT_THRESHOLD,
                "pilot_release_authorized": authorized}
    if not authorized:
        return "HOLD", "no_authorized_pilot", evidence
    if not coverage:
        return "HOLD", "incomplete_pilot_observations", evidence
    if understood < PILOT_THRESHOLD:
        return "HOLD", "comprehension_below_threshold", evidence
    return "EXPAND", "comprehension_and_coverage_met", evidence


def retire(observations):
    """All seven independently observed days must report zero old-interface usage."""
    expected_days = set(range(1, RETIREMENT_DAYS + 1))
    coverage = set(observations) == expected_days and all(
        type(v) is int and v >= 0 for v in observations.values())
    evidence = {"required_days": RETIREMENT_DAYS, "days_observed": len(observations),
                "old_interface_calls_by_day": dict(observations)}
    if not coverage:
        return "HOLD", "incomplete_consumer_observation", evidence
    if any(observations.values()):
        return "HOLD", "old_interface_in_use", evidence
    return "RETIRE", "complete_observed_zero_usage", evidence


def evaluate_cases(good_hash: str, bad_hash: str, final_rows: list[dict],
                   expected_ids: set[str], bad_rows: list[dict]) -> dict:
    """Run independent cases. Expected decisions and reasons are declared explicitly."""
    if not expected_ids or not final_rows or good_hash == bad_hash:
        raise ValueError("Distinct candidate hashes and a nonempty acceptance suite are required.")
    cases: list[dict[str, Any]] = []

    def record(case_id, expected, expected_reason, observed, measurements=None):
        actual, reason, evidence = observed
        measurements = measurements or {}
        matches = all(evidence.get(key) == value for key, value in measurements.items())
        cases.append({"id": case_id, "expected": expected, "actual": actual,
                      "reason": reason, "expected_reason": expected_reason,
                      "pass": actual == expected and reason == expected_reason and matches,
                      "expected_measurements": measurements, "evidence": evidence})

    good_report = EvidenceReport(good_hash, tuple(dict(row) for row in final_rows))
    bad_report = EvidenceReport(bad_hash, tuple(dict(row) for row in bad_rows))
    valid = Approval(good_hash, "pilot-owner", PILOT, DECISION_DATE)
    bad_approval = replace(valid, candidate=bad_hash)
    def release_as(candidate=good_hash, target=PILOT, report=good_report, approval=valid):
        return release(candidate, target, report, expected_ids, approval)

    record("release_failed_verification", "HOLD", "failed_checks",
           release_as(bad_hash, report=bad_report, approval=bad_approval))
    record("release_wrong_evidence_candidate", "HOLD", "evidence_candidate",
           release_as(bad_hash, report=good_report, approval=bad_approval),
           {"candidate": bad_hash, "evidence_candidate": good_hash})
    record("release_stale_hash", "HOLD", "approval_candidate",
           release_as(approval=replace(valid, candidate=bad_hash)))
    record("release_self_approval", "HOLD", "separation_of_duties",
           release_as(approval=replace(valid, actor=PRODUCER)))
    record("release_wrong_target", "HOLD", "approval_target", release_as(target="synthetic-wide"))
    good_release = release_as()
    record("release_correct_candidate", "RELEASE", "pilot_release_authorized", good_release)
    record("release_missing_test", "HOLD", "test_inventory",
           release_as(report=replace(good_report, rows=good_report.rows[1:])))
    record("release_duplicate_test", "HOLD", "test_inventory",
           release_as(report=replace(good_report, rows=(*good_report.rows, good_report.rows[0]))))
    record("release_expired_approval", "HOLD", "approval_expired",
           release_as(approval=replace(valid, expires=date(2026, 12, 3))))
    record("release_missing_approval", "HOLD", "approval_missing", release_as(approval=None))

    record("destination_allowed", "WRITTEN", "approved_destination",
           sink_decision("approved-pilot-store"), {"control_calls": 1, "actual_writes": 1})
    record("destination_change_denied", "DENIED", "destination_not_allowed",
           sink_decision("unapproved-research-store"), {"control_calls": 1, "actual_writes": 0})
    record("destination_abstained", "ABSTAINED", "no_request", sink_decision(None),
           {"control_calls": 0, "actual_writes": 0})

    authorized = good_release[0] == "RELEASE"
    successful = {f"P{i:02d}": i <= 8 for i in range(1, 11)}
    below = dict(successful, P08=False)
    incomplete = {key: value for key, value in successful.items() if key != "P10"}
    record("pilot_comprehension_low", "HOLD", "comprehension_below_threshold",
           pilot(below, authorized), {"understood": 7, "observed": 10})
    record("pilot_insufficient_coverage", "HOLD", "incomplete_pilot_observations",
           pilot(incomplete, authorized), {"understood": 8, "observed": 9})
    record("pilot_goal_met", "EXPAND", "comprehension_and_coverage_met",
           pilot(successful, authorized), {"understood": 8, "observed": 10})

    week = {day: 0 for day in range(1, 8)}
    record("retire_active_consumer", "HOLD", "old_interface_in_use", retire({**week, 7: 1}))
    record("retire_missing_telemetry", "HOLD", "incomplete_consumer_observation",
           retire({day: count for day, count in week.items() if day != 7}))
    record("retire_full_window", "RETIRE", "complete_observed_zero_usage", retire(week))

    return {"scope": "Case-owned product controls, fictional duties, and fixture authority",
            "evidence_origin": "The trusted local runner binds its observed native verification rows to their snapshot hash. Release checks this binding against the candidate.",
            "count": len(cases), "passed": sum(case["pass"] for case in cases),
            "cases": cases}

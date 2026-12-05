# Preservation contract for the eligibility service (approved by the service owner)

This contract classifies the current behaviour before anyone writes regression tests. Tests must protect what is
classified **preserve**, must keep **known defects** visible without making them requirements, and must not
assert **uncertain** behaviour.

## Preserve (continuing obligations, policy v3)
- P1 Required fields and incomplete requests (policy 1), for every field except the known defect K2 below.
- P2 Age rule and reason `AGE` (policy 2).
- P3 Income thresholds by household size and reason `INCOME` (policy 3), except the boundary case K1.
- P4 Reason order `AGE`, `INCOME` (policy 4).
- P5 Retries return the recorded decision unchanged and record nothing new (policy 5).
- P6 Audit history entry for every new decision (policy 6).
- P7 Read access: caseworker or the applicant; others refused with PermissionError (policy 7).

## Known defects (keep visible; do not preserve)
- K1 Income exactly equal to the threshold is currently decided `ineligible` with `INCOME`. Policy 3 says it is
  eligible. A fix is planned.
- K2 A request without income is currently decided as if income were 0. Policy 1 says it is incomplete with
  `missing == ["income"]`. A fix is planned.
For each known defect, write a test of the **approved** behaviour and mark it `@unittest.expectedFailure`
with a comment naming the defect, so the defect stays visible and its fix shows up as an unexpected success.

## Uncertain (do not assert)
- U1 Income with cents is currently truncated to whole euros before the comparison. The policy is silent; the
  Benefits policy team has to decide. Do not write tests that depend on how cents are handled.

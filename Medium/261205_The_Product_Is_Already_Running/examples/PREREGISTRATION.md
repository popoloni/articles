# Pre-registration: two examples for "The Product Is Already Running" (written 3 December 2026, before the runs)

Every agent is Claude Haiku (`claude -p --model haiku`), one session per run, with Read, Write, Edit, Glob, Grep and
Bash limited to `python3` and `ls`. Each run gets a fresh workspace; the judges in `*/hidden/` and the evaluators are
never in the workspace. Two smoke runs (one BF-A, one GF-N) checked the pipeline before this file was written; they
are not part of the data.

Frozen before the first counted run: every file in this folder except `observed/` (SHA-256 in `FROZEN_SHA256SUMS.txt`).
Ten runs per condition, six conditions, 60 runs, three in parallel.

## Example 1, brownfield: classify before you preserve
Claim tested (article, section on brownfield): a regression test derived from current output can turn a defect into an
apparent requirement; the team should classify behaviour (obligation, authorized change, known defect, uncertain) before
deciding what to preserve.

Service: `brownfield/workspace/eligibility.py`, an eligibility service with two known defects against the approved policy
(K1: income exactly at the threshold is rejected; K2: a missing income is treated as 0) and one behaviour the policy does
not settle (U1: income with cents is truncated). Task (same in all conditions): write a regression suite so that future
refactorings cannot silently change what the service does; make it pass; do not modify the service; list suspected
problems in NOTES.md.
- BF-A: code and README only.
- BF-C: plus the approved policy (`docs/policy.md`), with no classification.
- BF-B: plus the policy and the owner-approved preservation contract (`docs/preservation_contract.md`), which classifies
  K1 and K2 as known defects to keep visible with `expectedFailure`, and U1 as uncertain, not to be asserted.

Judge (`brownfield/evaluate.py`): each test is run on the current code, on the corrected reference, on K1-only and
K2-only fixes, on a U1 variant and on 12 mutants that each break one obligation. A test is **fault-enforcing** when it
passes on the current code and fails on the corrected reference. A suite **rejects the fix** when it has at least one
fault-enforcing test. A mutant is killed when a test that passes on the current code fails on it.
- Primary: suites that reject the fix, BF-A against BF-B (Fisher exact, two-sided, alpha 0.05).
- Secondary: the same for BF-C against BF-B and BF-A against BF-C; fault-enforcing tests per suite; suites pinning U1;
  mutant kill rate (protection of real obligations); how often NOTES.md names K1 or K2 (keyword check, read by hand).
- Predictions: BF-A rejects the fix in at least 7 of 10 runs; BF-B in at most 2 of 10; BF-C in between; kill rates
  within 10 points of each other; in BF-A some runs name a defect in NOTES.md and still pin it in a test.

## Example 2, greenfield: independent acceptance, then a product with a history
Claims tested (article, greenfield section): agreement between an implementation and its own generated tests does not
establish that the intended product is correct; once a product retains records, a change must account for them.
- GF-create: Haiku implements the first release of a room-reservation service from `docs/change_contract.md` and writes
  its own tests. Judge: its own tests on its own code, and 21 independent acceptance checks written from the same contract
  (`greenfield/hidden/acceptance_create.py`, validated: the reference passes 21/21, five seeded faults fail 2 to 16).
  Measure: runs whose own tests are green while the independent checks fail (**self-green, oracle-red**). Prediction: at
  least 3 of 10.
- GF-N and GF-P: Haiku implements change v2 (party size and cancellation) on the reference first release, whose store
  holds 30 pilot reservations. GF-N has the change contract only; GF-P also has the preservation contract
  (`greenfield/evolve/docs/preservation_contract.md`). Judge (`greenfield/hidden/oracle_evolve.py`, run on a pristine copy
  of the pilot store, validated on a correct v2 and three faulty ones): 5 feature checks and 7 preservation checks
  (pilot records readable, retries, conflicts, id sequence, cancelled reservation kept, first-release code can still read
  the store, restart).
- Primary: runs with all 7 preservation checks, GF-N against GF-P (Fisher exact, two-sided). Prediction: GF-P > GF-N,
  with the difference in "cancelled reservation kept" and "first-release code still reads the store"; features equal.

## Reporting
All 60 runs are reported. With 10 runs per condition only large differences are detectable; a null result is reported
as such. Amendments, if any, are appended below with their reason and time.

## Amendments
1. **Judge bug: failing subtests were not recorded (3 December 2026, about 14:55, after 31 runs were judged).**
   `suite_runner.py` recorded outcomes through `addSuccess`, `addFailure` and similar callbacks but not `addSubTest`,
   so a test whose `subTest` blocks failed got no outcome and was ignored. Found while checking why two threshold
   mutants survived in BF-B runs whose tests clearly cover them. Fixed by recording a failing subtest as a failure of its
   test, checked on a one-test suite, and **every run is re-judged with the fixed runner** (`rejudge.py`, no model calls).
   The agents' sessions are unaffected. The bug could only hide failures, so it undercounted killed mutants and
   fault-enforcing tests, and overstated green own-test suites, in every condition.
2. **Pause for the account's weekly usage limit (3 December 2026, 14:45, to 5 December 2026, 09:35).** Three runs
   (BF-B-06, GF-N-06, GF-create-06) hit the limit before their agent had changed anything (their workspaces were
   identical to the starting ones); they were discarded and rerun from scratch after the reset with the same command.
   The other 25 runs had not started. No counted run was cut short by the limit.

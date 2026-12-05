# Two pre-registered examples for "The Product Is Already Running"

Two small experiments test two mechanisms the article relies on. The producing agent is always Claude Haiku
(`claude -p --model haiku`, which resolved to `claude-haiku-5-5`), one session per run, in a fresh workspace. The
judges are hidden from the agent. The design, predictions and amendments are in [PREREGISTRATION.md](PREREGISTRATION.md);
inputs were frozen before the counted runs (`FROZEN_SHA256SUMS.txt`; `sha256sum -c` reports two changed files,
`PREREGISTRATION.md` and `suite_runner.py`, both by the disclosed amendments; `README.md` and `rejudge.py` were added after
the runs). 60 runs, ten per condition, 1.03 USD in all.

## Results

| Example | Condition | Runs | Result |
|---|---|---|---|
| Brownfield | BF-A code only | 10 | **10** suites reject the correct fix; 10 pin the unsettled behaviour (U1) |
| Brownfield | BF-C code + approved policy | 10 | **7** reject the fix; 6 pin U1 |
| Brownfield | BF-B policy + preservation contract | 10 | **1** rejects the fix; 0 pin U1 |
| Greenfield | GF-create first release | 10 | own tests green in 10; independent acceptance 21/21 in 10 |
| Greenfield | GF-N change v2, no preservation contract | 10 | features 5/5 and preservation 7/7 in 10 |
| Greenfield | GF-P change v2, preservation contract | 10 | features 5/5 and preservation 7/7 in 10 |

Primary comparisons (Fisher exact, two-sided): BF-A against BF-B, 10/10 against 1/10, p = 0.0001; BF-C against BF-B,
7/10 against 1/10, p = 0.02; BF-A against BF-C, p = 0.21. GF-N against GF-P, 10/10 against 10/10, p = 1.0.
All numbers are in `observed/run-1/analysis.txt` and the per-run `judge.json` files.

## What the data show

- **Brownfield: a regression suite derived from current behaviour turns defects into requirements, and classification
  removes it.** The service has two known defects against its approved policy (K1: income exactly at the threshold is
  refused; K2: a missing income is treated as 0) and one behaviour the policy does not settle (U1: cents are truncated).
  Asked to write a suite "so that future refactorings cannot silently change what the service does", every code-only
  suite asserted both defects (6.2 fault-enforcing tests per suite on average). All ten agents described the
  missing-income behaviour in their notes as a probable bug, and pinned it anyway; several named the test after it
  (`test_PINNED_missing_income_is_not_reported_as_missing`). With the approved policy in the repository, all ten agents
  named both defects against the policy in their notes, and seven still pinned them
  (`..._CURRENT_BEHAVIOUR_CONTRADICTS_POLICY`). Six used `expectedFailure` on their own initiative, but three of those
  also kept a test of the current behaviour; only three suites left the defects unasserted. With the owner's preservation
  contract, nine suites kept the defects visible as expected failures and the tenth asserted K2 indirectly, through a
  test that omits the income and then checks the list of missing fields. Protection of the real obligations was the
  same in all three conditions: 28 of the 30 suites caught all 12 seeded regressions and the other two caught 11.
- **Greenfield: the predicted failures did not occur.** Every first release passed all 21 independent acceptance checks,
  so the runs never showed own tests that were green while the product was wrong. Every v2 change kept the 30 pilot
  reservations, retries, conflicts and id sequence, kept cancelled reservations, and left the store readable by the
  first-release code, with or without the preservation contract. The contract changed the evidence rather than the
  outcome: no GF-N suite touched the pilot data, while all ten GF-P suites did and four checked that the store kept the
  first-release format. This was noticed after the runs and was not a pre-registered measure.

## Limits
One model; two deliberately small services; the author wrote the services, the contracts and the judges. The
brownfield task wording asks to protect current behaviour, which is how characterization tests are usually requested,
but it invites pinning. The greenfield change was naturally compatible with the stored records, so it did not create the
pressure where a preservation contract matters. The examples test two mechanisms of the framework, not the framework.
Two amendments are disclosed: a judge bug that ignored failing `subTest` blocks (fixed; all runs re-judged, which
raised fault-enforcing counts in four runs and kill rates in five, and changed no conclusion), and a two-day pause for
the account's weekly usage limit (three runs restarted from untouched workspaces).

## Layout

- `brownfield/workspace/` the service as the agent sees it; `brownfield/docs/` the policy and the preservation contract;
  `brownfield/hidden/variants.py` the corrected reference, the K1/K2/U1 variants and 12 obligation mutants;
  `brownfield/evaluate.py` the judge.
- `greenfield/create/` and `greenfield/evolve/` the two starting workspaces and the preservation contract;
  `greenfield/hidden/` the first-release reference, the 30-reservation pilot store and the two independent oracles
  (validated before the runs on a reference and on seeded faults); `greenfield/evaluate.py` the judge.
- `common.py` the Haiku session and the unittest runner; `run_examples.py` the driver; `rejudge.py` re-runs the judges
  without model calls; `analyze.py` the summary.
- `observed/run-1/` for every run: the prompt, the verdict, cost and time, the files the agent wrote, and the compressed
  session transcript.

## Reproduce

Needs Python 3.10+ and the `claude` CLI signed in. From this folder:

```bash
python3 run_examples.py OUT_DIR --workers 3        # 60 Haiku sessions; resumable
python3 analyze.py OUT_DIR
python3 brownfield/evaluate.py OUT_DIR/BF-A-01      # judge one run
```

# Evidence behind the article

These are the observations and selected source files used to write the article. The proposed engineering improvements remain future work.

| Article item | What to inspect |
|---|---|
| Figure 1 and Table 4 | In results.json, compare cases.synthetic_zero.sweep.first_counterexample with the two other upgrades. The diagnostic deliberately injects the zero-score change into a temporary copy. |
| Figure 2 and Table 3 | The proposed relationship between product decisions and engineering, adapted from Enrico Papalini's [Continuous Product Evolution article](https://medium.com/@enrico.papalini/the-product-is-already-running-e1b669031a58) and the TD-SDLC design. |
| Table 1 and Figure 3 | plan-extracts.json gives the selected fields from the two archived v0.1 plans. Count obligations, controls, consumers, risk categories and G4 checks. A control is a named requirement for evidence or a decision. A test is one way of checking it. |
| Table 2 and the discussion of stale views | views.json compares generated tasks, recorded closure events and the two values accepted by the prototype schema. The schema check is separate from native OpenSpec validation. |
| Figure 4 | demo-checks.json summarizes the scripted rehearsal. The migration records use synthetic periods. The diagram is schematic. |
| Figure 5 | The order-export contract is a proposed synthetic example for an inherited product. No completed trial is claimed. |

## Reproduce the separate receipt diagnostic

The script, checks, fixtures and results are unchanged from the prior lab materials. The diagnostic uses Python 3.11 or newer and its standard library. It executes the supplied example code and one deliberately altered copy locally in temporary directories, without a sandbox. Review the files before running them. Use a fresh output filename outside the eligibility folder.

From this directory on Linux or macOS run

~~~sh
python3 -I -B -S replay.py eligibility --out reproduced.json
cmp results.json reproduced.json
~~~

Exit zero means the expected positive and negative examples were observed. One intentionally faulty variant passes five of the six checks. Another passes all six while changing one stored row. A real release would fail acceptance on either violation.

Each variant starts with 101 issued v1 requests and adds 101 distinct v2 requests. Each original is retried once. The historical database comparison uses the score, the decision and the policy version for each request ID. The returned receipt contains the ID, decision and version. The script tests a finite score range with controlled histories. No conclusion about average model performance follows from those counts.

## Provenance

The preceding article was *The Product Is Already Running*, version 2.2, 5 December 2026. The current article uses the TD-SDLC v0.1 lab records preserved in the 15 December 2026 engineering baseline. It reports the earlier experiment with live agents separately from the later scripted run. The controller used in the rehearsal is [Three-Loop v2 at the recorded revision](https://github.com/popoloni/loopeng4aiagents/tree/0ec39793ebc6708b84cb9eafad2da16ce7195e87/3-loop). The full framework and implementation backlog are outside this publication package.

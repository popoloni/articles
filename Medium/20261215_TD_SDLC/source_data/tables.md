# Tables in reading order

## Table 1. One deliverable, two different plans

| What the plan contains | First release | Upgrade |
|---|---|---|
| Product file to deliver | service.py | service.py |
| Risk tags in the brief | 0 | 0 |
| Risk categories in the graph | 2 | 3 |
| Applicable obligations | 3 | 4 |
| Required controls | 4 | 9 |
| Software checks at acceptance | 3 | 6 |
| Consumers requiring migration | 0 | 1 |

The upgrade adds five controls. Three apply to the software, one to operating records and one to migration.

## Table 2. Which record can answer the question?

| Question | Where I would look |
|---|---|
| Which rule did the owner approve? | The reviewed change and preservation contracts at a specific revision in Git. |
| Who depends on the old route? | The service inventory, caller observations and consumer owners, reconciled in the operational graph. |
| What actually passed? | The independent run for this exact build, including the test versions, results and exclusions. |
| Who authorized exposure? | The signed release decision with its environment, audience and limits. |
| What is serving users now? | The active deployment and operating records, checked against observed behavior. |

A dashboard can bring these answers together. Each answer needs a source, a revision or observation time, and an accountable owner.

## Table 3. Eight decisions for a change that reaches users

| Decision | What has to be established? | Evidence in the example |
|---|---|---|
| G0 Admit | Why undertake the change? | Owner's mandate for the cutoff. |
| G1 Baseline | What is affected or unresolved? | Active v1, receipts and consumer. |
| G2 Agree | Which promises will we test? | New rule, history and coexistence. |
| G3 Authorize | What may the agent do here? | Named tools, data and limits. |
| G4 Accept | Does this exact build qualify? | Independent checks and review. |
| G5 Release | May this build serve this group? | Separate, scoped release decision. |
| G6 Operate | What happened after activation? | Reconciled receipts and outcomes. |
| G7 Retire | Can the old path close now? | Proof for every consumer. |

G1 is computed from the baseline and the graph. A material change can reopen an earlier decision.

## Table 4. Three versions of the upgrade under the same checks

| Candidate | Fixed tests | Correct decisions | Complete receipts | Unchanged rows |
|---|---|---|---|---|
| Faulty recalculation | 5/6 | 91/101 | 0/101 | 0/101 |
| Repaired version | 6/6 | 101/101 | 101/101 | 101/101 |
| Planted zero bug | 6/6 | 101/101 | 101/101 | 100/101 |

The last three columns measure retries of v1 requests through v2. Each build also answered all 101 fresh v2 requests correctly and stored the expected new rows.

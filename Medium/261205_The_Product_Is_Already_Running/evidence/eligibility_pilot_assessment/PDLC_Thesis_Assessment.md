# What the eligibility pilot demonstrates

**Evidence assessment for *The Product Is Already Running* · 4 December 2026**

The article proposes organizing AI-native development around an authorized product transition. It connects the outcome a team seeks, the promises that must survive the change, the authority to act and evidence of what happened in use. The eligibility pilot demonstrates that a team can encode and exercise those relationships for one local transition. The comparative claim remains open. No team has yet taken a real product from discovery to an observed customer outcome and completed migration under the two competing ways of working.

## The result worth putting in the article

The new cutoff was 70. The old cutoff was 60. A request issued at 65 could therefore have a valid historical acceptance and a valid fresh referral. We extended the earlier example by running every permitted integer score from 0 through 100 against two separately generated upgrades and the deliberately faulty candidate. For historical requests we compared both the entire returned receipt and the stored SQLite row. A version-one program actually issued the records before the upgrade opened its database.

| Archived upgrade | Correct fresh v2 receipt and row | Original v1 receipt and row preserved on retry | Historical decision label changed | Only historical policy version changed |
|---|---:|---:|---:|---:|
| Live model build with learning | 101/101 | 101/101 | 0/101 | 0/101 |
| Separate model build without learning | 101/101 | 101/101 | 0/101 | 0/101 |
| Deliberate historical-replay defect | 101/101 | 0/101 | 10/101 | 91/101 |

The ten flips occurred at scores 60 through 69. At every other score, checking only ACCEPT or REFER on retry would have missed the change to the policy version. The old and the new policy happened to return the same label at those scores. All 101 historical records in the faulty arm acquired a false account of which policy had governed the original decision. This is direct evidence for the article’s distinction between delivering the intended change and preserving prior commitments. The sweep exhausts one input dimension for this sequential workload. Its units are 101 score values in each arm, two generated upgrades, one planted fault type and one product change. [Sweep results](score_sweep/score_results.json) · [Per-score observations](score_sweep/observations.jsonl)

## What the original and live runs add

| Evidence question | Observed result | Inference |
|---|---|---|
| Could a fresh-feature check discriminate between the planted defect and its repair? | Both passed. It caught 0 of 1 planted defect. | Correct handling of new demand can coexist with corrupted history. |
| What changed with the full preservation contract? | Ordinary CI and native L2 both scored the defect 5/6 and the repair 6/6. Each rejected the faulty snapshot and accepted the repair. | The additional detection is attributable to the assertion. L2 also recorded the failure, returned feedback and verified the retry. |
| Did live agents complete the transition? | With learning enabled, M1 passed 3/3 and M2 passed all 6/6 cumulative checks on their first attempts. The build without learning reached the same scores in the same attempt counts. | Both constructions are feasible. The comparison supplies no observed advantage in accuracy or attempts and cannot establish equivalence. |
| Did learning reach the next builder? | Two stores generated, reviewed and adopted. Two live reviews reported zero contradictions. The full first store appeared in the only subsequent milestone prompt, 1/1 eligible handoff. | Transport and adoption worked. The upgrade specification already stated the historical-replay obligation. No known bad lesson was given to the live reviewers. The earlier rejection of a planted lesson used a scripted reviewer. |
| Did verification and permission produce separate decisions? | Three attempts at a real local version switch. Failed tests held the faulty candidate. Stale approval held the correct candidate. Matching approval activated the correct candidate. | A verified build could still wait for release authority. Source digests and a real local selector bound the decision to the code served. The approving identities and entitlements were fixtures. |
| How broad was policy coverage? | 19/19 designed cases matched. Release had nine holds and one release. The data-destination control had one allowed write, one attempted denial with zero writes and one abstention with no control call. Expansion had two holds and one permission. Retirement had two holds and one permission. | The case exercises both permitted and refused actions. Rerunning the rules with the live builds reused the same 19 scenarios. The three local activation attempts are a related sequence. These counts cannot be added or used as an incident rate. |

The live run used separate ChatGPT sessions for building, curating memory and reviewing memory through a local adapter and the unmodified controller. The engineering verifier is deterministic. In the article, product-level progress also asks whether the investment is worthwhile and whether continuing duties have been met. The pilot supplied invented comprehension and usage data to exercise those decisions. It observed zero actual customers, production releases, authenticated organizational approvals or completed production retirements. Actual reviewer effort and billed model usage were unmeasured. [Engineering comparison](original_evidence/case/observed/validation/results.json) · [Live evidence audit](original_evidence/live/verification.json) · [Actual selector events](original_evidence/live/postrun/pilot_activation.json) · [Policy scenarios](original_evidence/live/postrun/product_decisions.json)

## Two further operating checks

**Switching back to the original service.** We created a v1 receipt, then issued a v2 receipt after the upgrade. We reopened the same ledger with the old implementation. It preserved both rows and served the v1 retry. Both v2 calls we tried failed, including a retry for a receipt that already existed. Switching back to the newer implementation restored that retry. The old service met its v1 contract. The experiment exposes a recovery requirement the six engineering checks did not address. Before rollout, an owner must decide how to serve or reconcile already-issued v2 requests during recovery, including how users learn what to do.

**Retiring a quiet interface.** Two synthetic 30-day demand schedules had identical first weeks. One consumer was finished. The other had a scheduled legacy operation on day 30. The bundled retirement rule received seven completely observed zero-usage days for each and returned RETIRE for both. With the interface retained, the periodic request successfully received its v1 decision from the actual service. Calendar time, consumer schedules and the future need were simulated. We observed the decision and the working call, with no production endpoint removal or outage. This provides a counterexample to a universal seven-day retirement rule. The article itself calls for understanding consumers, retention and operating obligations before closure. [Operating-check evidence](operating_checks/observations.json)

## Evidence still needed for the original thesis

| Product decision | Evidence present | Decisive missing observation |
|---|---|---|
| Choose a worthwhile change and its baseline, G0–G1 | The assignment specified a policy transition. A first service wrote the actual ledger inherited by both upgrades. | A team identifies a customer need or binding obligation, investigates the incumbent estate, compares alternatives, and can decide to stop or narrow investment. |
| Establish contracts and scope, G2–G3 | The supplied specification names the invariant. One in-memory control demonstrably refused a destination. | Independent discovery of the right obligations, a real applicability determination, and evidence that actual identities and tools enforce the authorization. |
| Accept and release, G4–G5 | Independent assertions inspected the delivered code and a local selector enforced matching approval. | A protected evidence path, actual accountable authority and an authorized change to a limited real audience. |
| Observe, recover and retire, G6–G7 | The selected code served old and new requests. The expansion and retirement rules responded to test inputs. | A real customer outcome, a rehearsed recovery objective, evidence across the slowest relevant consumer cycles and the actual closure of obsolete paths or privileges. |
| Learn across transitions | One reviewed store reached the next prompt. The Atlas guided which failures to challenge. | A later decision or measured outcome improves through that learning. A trial of operating knowledge should check who maintains it and when it becomes stale. |

**First, compare discovery.** Give two teams the same anonymized initial brief, records, consumer schedules and access to relevant stakeholders. One team uses its established process and one uses the proposed PDLC. Withhold a separately prepared inventory of material obligations. Have the service and control owners adjudicate disputed or newly discovered obligations without knowing the team label when practical. Count substantiated obligations discovered out of all adjudicated obligations, missed critical obligations, unnecessary blockers and reviewer minutes. Giving both teams the fully written preservation contract at the outset would answer a different question.

**Then, compare execution and operation.** Use the same agreed contracts, acceptance budget, permitted model and tools, release policy and hidden checks for both approaches. Pair comparable changes or randomize within type and team where feasible. Give each team different comparable changes to limit carryover. Keep normal mandatory approvals on both arms. Start with at least one greenfield case that can be adopted or stopped and one brownfield case that includes consumer migration. For this eligibility example, use a bounded real deployment and measure customer understanding against its pre-change baseline with a predefined scoring rule. Capture reviewer minutes and elapsed time per accepted change, missed unsafe promotions, unnecessary holds, preservation breaches per replayed historical record, recovery time and reconciliation, and verified consumer migrations out of those inventoried. Record incomplete observations and include legitimate releases to detect a process that blocks everything.

**Give the proposal a way to lose.** A material breach of a previously agreed obligation or an unsafe release is a failure for that change. If the established process discovers the same material obligations, preserves them equally well and produces the same customer outcome at lower review cost, the proposed adoption advantage loses support. If a critical consumer still needs the old path, classify the migration as open. If testing memory separately, compare repeated memory-on and memory-off runs on additional changes where prior work contains relevant knowledge beyond the current prompt. Include a maintained set of known accurate and inaccurate lessons before estimating reviewer performance.

**Size the study for the promised claim.** A two-case pilot can document feasibility across the two entry paths. It cannot measure a reliable population incident rate or establish economic superiority. As an illustration, even with zero failures, a one-sided exact 95% upper bound falls below 5% only after 59 independent comparable transitions at a common failure probability. This is a precision illustration for that one event rate. Choose the sample size for a comparative study after specifying a meaningful difference, the baseline rate or effort variability, and clustering by team or service. The engineered test cases here do not meet the independence and sampling assumptions. [NIST exact binomial limits](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm)

## Publication wording

> In a greenfield-to-brownfield eligibility case, two model-generated upgrades correctly applied a new policy and preserved the full historical receipt across all 101 permitted scores. A deliberately faulty upgrade passed the same 101 fresh-request checks while rewriting every historical receipt. Ordinary CI and the three-loop controller both detected the defect when given the preservation contract. The controller also carried reviewed memory into the next build, and a local release decision held a verified candidate until its approval matched. These observations demonstrate the mechanics of an authorized transition. The effect on discovery, customer outcomes and the cost of responsible product evolution remains a field question.

## Reproduce the new evidence

The assessment archive contains the original article PDF, selected records from the previous runs, the checked source snapshots and both new experiments. With Python 3.10 or newer and SQLite support, run the following from the extracted assessment folder.

```sh
python3 -B score_sweep/score_sweep.py
python3 -B operating_checks/check.py
```

The first command writes the sweep summary and raw observations. The second writes the operating checks. Both create temporary local databases and use the Python standard library. Neither command makes new model calls.

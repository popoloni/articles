# How Much Autonomy Can the Evidence Support?

*Risk-Adjusted Agentic Autonomy and the Economics of Verified Outcomes*

**Enrico Papalini · December 2026**

*The most valuable capability of an autonomous system may be knowing when it should no longer act autonomously.*

I have argued in *Loop Engineering for AI Agents* that production-grade autonomy is a runtime engineering problem. A model proposes actions; the surrounding system constrains execution, preserves state, checks results, prices further work and escalates decisions that exceed its mandate. In my subsequent articles on the Three-Loop Architecture, I first separated execution, progress and learning at a conceptual level (the *v1* architecture), and then tested that separation with real coding agents and corrected it (the *v2* design). The architecture article explains why the loops should exist; the experiment article shows where the first design failed, what changed in v2 and which observations survived contact with actual runs. Those experiments exposed a question that is more fundamental than choosing the best model or the most sophisticated orchestration framework.

How much autonomy does the available evidence actually justify?

**My thesis is that autonomy should be allocated and revised like a bounded operational exposure, not maximized like a model capability.** At every consequential transition, an agentic system should decide whether it may act, whether the available evidence supports acting, and whether continuing is preferable to a diagnostic probe, a narrower action, human review, deferral or stopping. The objective is independently supported useful outcomes at sustainable whole-workflow cost and within an accountable risk envelope.

I call this proposal **Risk-Adjusted Agentic Autonomy (RAAA)**. It is an extension of Loop Engineering, not a new autonomy maturity scale, a claim to have invented risk-based engineering, or an established empirical result. The financial language is useful because it forces us to distinguish return from exposure, a budget from an authorization, and a favorable average from an unacceptable downside. The operational method matters more than the metaphor. Section 10 reports two small pre-registered tests of the method, run with Haiku only.

## 1. The control system can be the source of the risk

In *The Three Loops, Tested* \[1\], I described the empirical follow-up to the original Three-Loop proposal. Version 1 (v1) is the conceptual architecture introduced in *Beyond the Loop*; Version 2 (v2) is the corrected operational design that emerged after observing real failures in the SPARK RUN testbed. In that testbed, Claude Haiku agents built a 3D view and an endless mode on top of a classic 2D maze-chase game, working milestone by milestone against a frozen specification and 165 hidden Playwright tests. The classic game the runs started from had been built once by Claude Opus before the experiments began. In 174 milestone episodes built by Haiku outside the final v2 runs, 141 milestones passed on the first attempt and 169 passed after the progress loop intervened. This is roughly 81% versus 97% in that particular testbed, not a universal improvement in reliability.

A recurring failure made the point more clearly than the aggregate numbers. A test reported a discrepancy in the speed of the glitch, the entity that consumes the maze. The agent measured the actual movement and could not reproduce the reported failure. The assertion, however, read a specific field. Rewording the feedback to identify that field and the preconditions left the assertion unchanged but resolved the observed problem in eight of eight cases, compared with ten of sixteen under the original wording. The comparison was small and the feedback fix was discovered after observing the failure; it is a mechanism worth testing again, not a prospective guarantee.

The learning experiment exposed another trap. A deliberately poisoned memory was economically attractive according to the original adoption gate, which accepted it. It did no damage only because, in all three episodes that used it, the agent noticed that a memory note contradicted the specification and followed the specification instead. In other words, the worker behaved more reliably than the machinery intended to control it, a property nobody had designed for. A low-cost, apparently accepted outcome had become a misleading success signal. The second version added more precise feedback and checked dreamed memory against the spec. Its three end-to-end runs reached the final milestone without escalation; nine of thirteen earlier variants had reached it. The article explicitly reports that the completion comparison is not statistically significant and that overall reported API-equivalent costs were roughly at break-even after dreaming and checking overhead.

These are observations from one model and one codebase. They motivate a research question rather than settle it. The lesson I draw is that **the controller, its feedback, its verifier, its thresholds and its memory belong inside the risk model**. Deterministic execution of a defective policy is still defective execution. A passing test that omits an obligation is still incomplete evidence. A validly admitted memory rule need not help future work.

The natural response is not to abandon controls or let the agent choose its own constraints. It is to subject the controls to the same discipline we demand of the worker.

## 2. A definition: authority conditional on evidence

Risk-adjusted agentic autonomy is a method for allocating, restricting and revising the actions delegated to an agent, using independently assessed evidence, expected useful outcomes, full operating cost and residual exposure to harm, within limits defined by an accountable owner.

An action is not the same thing as an agent. The same agent may be allowed to inspect a codebase, patch an isolated branch and run a test suite, but forbidden to merge into the main branch, publish a financial record or alter a protected acceptance test. A delegation is a contract over particular actions, targets, identities, preconditions, resource limits and a validity period. A change of model need not change that contract; a change of destination, consequence or permission often should.

The distinction matters because AI systems are increasingly assembled from components that can call tools and affect external state. A coding agent that proposes a change and a publication agent that commits it do not have equivalent authority. Even within a single workflow, the authority required to inspect a file differs from that required to modify or disclose it.

![Table 1. Five different questions that must not collapse into one decision.](tables/tab01_distinctions.jpg)

*Table 1. Five different questions that must not collapse into one decision.*

Risk appetite describes the consequences the organization is willing to tolerate in pursuit of a defined objective. Delegated authority describes which decisions or operations the system may perform. Neither is equivalent to confidence expressed by the model. A high-confidence worker cannot authorize itself. A resource budget is a ceiling on consumption, not a license to spend it on arbitrary actions. Independent verification is evidence about selected properties, not authority to release.

This also rules out a simplistic progression from human-in-the-loop to human-out-of-the-loop. The right unit of analysis is a **decision boundary**. Keep the human at the decisions that require an accountable owner; automate the operations whose effects and evidence are adequately controlled. Sometimes the safest and cheapest adequate architecture is one agent and a deterministic check. Sometimes separation of duties and a human decision are indispensable.

![Figure 1. Proposed runtime decision sequence. Eligibility and sufficient evidence precede economic ranking. A probe, deferral or escalation may itself become the next bounded action.](figures/fig01_decision.jpg)

*Figure 1. Proposed runtime decision sequence. Eligibility and sufficient evidence precede economic ranking. A probe, deferral or escalation may itself become the next bounded action.*

## 3. Risk is a property of the entire workflow

The dangerous simplification is to assign a model a failure probability and then treat the rest of the system as a reliable wrapper. Real failures can arise at different stages, and those failures can be correlated.

The specification can misstate the intended behavior. The worker can misunderstand it or act outside scope. A tool can perform an irreversible side effect. A candidate can be tested under a different configuration from the one released. A verifier can read the wrong field, share the worker’s assumptions or accept a generated test that embeds a faulty expectation. The human reviewer can be overloaded or can approve an artifact without understanding what evidence supports it. A learned rule can propagate the same mistake across many otherwise unrelated sessions.

![Figure 2. Candidate, verifier and decision authority introduce distinct failure modes; shared dependencies can create correlated errors. Dashed arrows illustrate possible failure paths, not measured probabilities.](figures/fig02_risk_anatomy.jpg)

*Figure 2. Candidate, verifier and decision authority introduce distinct failure modes; shared dependencies can create correlated errors. Dashed arrows illustrate possible failure paths, not measured probabilities.*

I would classify the exposure of a consequential action along five dimensions: **correctness** (does the intended result hold?), **authority and security** (what can actually be changed, disclosed or invoked?), **operational effect** (what is the blast radius and can the effect be reversed?), **evidence** (which obligations are covered, and how trustworthy is the checker?), and **persistence** (can the mistake survive or propagate through stored state and rules?). The dimensions are deliberately not collapsed into a single universal score.

The difference between prevention and observation is particularly important. If a worker decides not to attempt a forbidden write, we have observed an abstention. If it attempts that write and the runtime rejects it, we have observed a denial. Only the latter exercises the preventive boundary in that scenario. Neither by itself proves that every path to the asset is blocked. Test direct and representative indirect paths, retain the identity that granted the permission, and record actual effects as well as requested operations.

Reversibility also needs an honest definition. A Git reset can restore tracked files; it cannot retract a confidential document already transmitted to another service. An external write may require idempotency, reconciliation, a compensating transaction or explicit acceptance of irreversibility. A checkpoint is valuable only for the state it actually captures and can restore. Consequently, the permission envelope should describe effects, not merely a list of tool names.

For this reason, the relevant risk is residual exposure after controls, including failures of those controls. Do not multiply nominal model and checker error rates as if their errors were independent without evidence. Two reviewers given the same incomplete specification and the same misleading memory may share a blind spot. The aim is not mathematical elegance at the expense of an accurate threat model.

## 4. A decision model: eligibility before optimization

The following is a proposed model, not a calibrated scoring function. Consider a state of work with a defined intended outcome, a current candidate, retained observations, effective permissions, a remaining resource allowance, a set of risk limits and a named decision owner. Possible choices include proceeding, performing another check, trying a different strategy, reducing the action scope, escalating, deferring or stopping.

For each choice, consider a route from the present checkpoint to a stated decision horizon. A route may be conditional: for example, run a duplicate check and publish only if it passes and publication is authorized. It is not a blank check for all future operations. Every consequential transition must satisfy its own preconditions again.

When benefits, costs and losses can be expressed in a common monetary unit, a starting objective is the expected net value of the route, conditional on the evidence available now.

![Equation 1. Expected delivered value less total prospective operating cost and residual loss. Here a denotes a next-action route and E the current evidence.](formulas/eq01_decision.jpg)

*Equation 1. Expected delivered value less total prospective operating cost and residual loss. Here a denotes a next-action route and E the current evidence.*

Delivered value means the value of the actual useful outcome, not the value of a self-reported completion. Total cost includes remaining generation, tooling, checking, review, queueing, expected rework and learning overhead where applicable. Residual loss includes harmful consequences not already counted in those costs. Any model must define its accounting horizon and the treatment of non-completion. For a route that ends without a useful result, the delivered value may be zero; the costs do not vanish.

The equation does not imply that every consequence should be priced. Confidentiality requirements, legal duties, authority restrictions and unacceptable integrity or safety effects can be non-negotiable constraints. They are not outweighed by an attractive expected return. An owner may also define maximum tolerated probabilities or loss limits for particular monetizable harms, using conservative estimates that are justified for the task class. Severe low-probability events deserve scenario-based stress tests, limits on concentration and, when supported by data, tail-loss measures in addition to expected loss.

![Equation 2. First construct the eligible set; then rank the eligible alternatives. The conservative harm bound and its tolerance are indexed by harm class. Resource, control and authority checks are explicit.](formulas/eq02_feasible.jpg)

*Equation 2. First construct the eligible set; then rank the eligible alternatives. The conservative harm bound and its tolerance are indexed by harm class. Resource, control and authority checks are explicit.*

The conservative bound can be derived from a calibrated estimate, an explicitly justified scenario bound or a validated model. If the bound is unknown for a consequential action, the system must not quietly substitute zero. It can obtain information, narrow scope, defer, or request a decision from the owner. Stop and safe containment should be available alternatives; a route that requires unavailable review or cannot respect resource limits is ineligible. A route with no genuinely safe action may require incident response, not ordinary automated optimization.

The point of Equation 2 is the ordering: eligibility is lexicographically prior to expected value. Expected value does not purchase a forbidden permission. The same principle applies to a release gate: technical acceptance and authorization to publish must remain distinct, even if both are recorded by a single workflow engine.

### Information has economic value

A diagnostic probe may make no change to the software yet materially improve the decision. In the maze experiment, more retries against the same misleading message were less useful than resolving what the test actually measured. Progress therefore has at least three observable dimensions: movement toward a verified result, reduction of consequential uncertainty, and improvement in the expected economics of the remaining route.

An idealized value-of-information expression compares the best decision possible now with the expected best decision after a new observation. In the expression below, the post-observation values exclude the probe’s own cost and adverse effects; these must be charged separately. The comparison uses the same horizon and a common baseline, includes safe stop or escalation, and applies the eligibility gate both before the probe and after its observation.

![Equation 3. Expected value of sample information (EVSI) for a permitted probe q with possible observations z. Proceed with the probe only when its incremental benefit justifies its own cost and risk, and the probe is itself eligible.](formulas/eq04_information.jpg)

*Equation 3. Expected value of sample information (EVSI) for a permitted probe q with possible observations z. Proceed with the probe only when its incremental benefit justifies its own cost and risk, and the probe is itself eligible.*

In practice, teams rarely know these distributions precisely. Record what alternatives a probe could distinguish, its resource cap, its likely decision impact and its stopping rule. Do not pretend that an LLM’s verbal confidence is a calibrated probability. A useful heuristic, such as a repeated failure signature combined with no new verified information, is a candidate policy to evaluate against alternatives. It is not proof of mathematical stagnation.

## 5. Whole-workflow economics: accepted is not the same as correct

The token bill is visible and easy to count. The cost of evaluating, integrating and maintaining the result is usually harder to attribute. A workflow that produces inexpensive candidates and queues them for expensive human review may create less value than a slower one that produces fewer but more assessable changes. A system that escalates every task may appear safe while imposing unacceptable delays and review burden.

A basic operational measure is the full cost per accepted outcome across a comparable cohort. Sum the costs of all assigned episodes, including failed, stopped and abandoned ones; divide by the number accepted by the operational gate. Allocate shared setup and maintenance over a declared population or period. If none are accepted, report zero accepted and the total cost, not a finite cost-per-acceptance figure.

![Equation 4. Cohort cost per accepted outcome (CPA). The indicator A marks operational acceptance, not independently established truth.](formulas/eq03_cohort.jpg)

*Equation 4. Cohort cost per accepted outcome (CPA). The indicator A marks operational acceptance, not independently established truth.*

Count human time at a stated rate and distinguish observed spend from assumed rates. If waiting time is converted to a cost, avoid double counting it in human effort or residual loss. Rework spent recovering a failed operation belongs in the cost ledger; a separate loss estimate must cover different consequences, such as a disclosure that cannot be undone. The decision at the next checkpoint uses incremental prospective costs; the retrospective cohort measure retains sunk expenditure. Mixing these two viewpoints encourages the sunk-cost fallacy or makes failed work disappear.

A cost metric based on a flawed acceptance gate can reward the wrong behavior. Report it beside independently assessed outcome quality: false acceptance, false rejection, coverage of requirements, escaped defects over an observation period, and missing follow-up. If only a sample can be reassessed, disclose the sampling design. Compare task classes of similar risk and complexity. An accepted trivial change and an accepted critical release should not count as interchangeable units of value in a portfolio-level decision.

![Table 2. A measurement panel for the complete workflow, not a single autonomy score.](tables/tab03_measures.jpg)

*Table 2. A measurement panel for the complete workflow, not a single autonomy score.*

Human review is also a capacity constraint, not just a price. Imagine an agent fleet offering twenty changes per day while maintainers can adequately review eight. Unless the system throttles admission, work accumulates, evidence may become stale and reviewers may feel pressure to approve. The numbers are illustrative; the operational relationship is what matters. Queue length, age of evidence and available qualified review should enter the progress controller. Admission control, batching, narrower changes and risk-based review allocation may create more delivered value than another generation agent.

## 6. A worked decision: a financial data publication workflow

Consider a simulated service that imports financial records, normalizes decimal amounts to integer minor units, preserves transaction identifiers, rejects duplicates and publishes reconciled records to a local mock destination. This is a hypothetical engineering case, not an experiment on any actual market infrastructure or financial system. It intentionally separates a correct code change from a correct external effect.

The worker is authorized to inspect the synthetic dataset and prepare a patch in an isolated branch. Publishing records is conditional on a separate release authority, a protected idempotency check and reconciliation evidence. The owner defines a 0.1% ceiling on the conservative probability of a specified harmful duplicate or incorrect publication during this episode. The illustrative decision horizon ends when the record batch is correctly delivered, rejected or transferred for manual handling. All amounts are USD. Assume the value of correct delivery is 1,000, no delivered value is credited for unsuccessful or harmful delivery, and the particular harmful event has an additional loss of 5,000. The remaining cost estimates are expected all-in route costs. The values and probabilities are invented to demonstrate the decision, not inferred from the three-loop study.

Three routes are considered at the checkpoint: release immediately, perform a diagnostic and conditionally release, or send the candidate to a qualified human. The column labeled Bound is an illustrative conservative harm scenario probability, not a statistically estimated confidence limit. The Good and Harm probabilities describe mutually exclusive outcomes; the remaining probability represents other non-delivery outcomes. For routes involving a check, actual release still depends on the check and applicable authorization.

![Table 3. Illustrative comparison. Good = probability of correct delivery; Harm = expected harmful-event probability; Bound = conservative scenario bound; Cost and Net are USD.](tables/tab02_routes.jpg)

*Table 3. Illustrative comparison. Good = probability of correct delivery; Harm = expected harmful-event probability; Bound = conservative scenario bound; Cost and Net are USD.*

![Equation 5. Expected net values under the hypothetical inputs, before applying the eligibility restriction.](formulas/eq05_example.jpg)

*Equation 5. Expected net values under the hypothetical inputs, before applying the eligibility restriction.*

Immediate release would have the largest expected net value in this example. It nevertheless exceeds the owner’s harm ceiling and lacks sufficient evidence for release. It is ineligible. The diagnostic route has the higher expected net value among the remaining alternatives, subject to the actual availability of the checks and permissions. If the diagnostic fails or the permission is revoked, the route must stop or transfer the decision. The system cannot cite its favorable pre-action estimate as authority to continue.

![Figure 3. Illustrative decision space. The direct-release route is economically attractive but outside the risk envelope. The shaded region is only the harm-bound constraint; the other gates remain mandatory.](figures/fig03_frontier.jpg)

*Figure 3. Illustrative decision space. The direct-release route is economically attractive but outside the risk envelope. The shaded region is only the harm-bound constraint; the other gates remain mandatory.*

The result changes with the assumptions. If the diagnostic itself requires prohibited access, remove that option. If no qualified reviewer is available, human review becomes deferral rather than an immediately executable route. If the conservative loss scenario is unquantifiable, require an explicit owner decision or stronger containment. If the marginal diagnostic cost rises, compare again; the threshold for choosing it is a hypothesis, not a universal constant. Risk-adjusted autonomy is the method of making these choices explicit and revisiting them as evidence changes.

## 7. Make risk adjustment a responsibility of all three loops

The Three-Loop Architecture gives us a practical place to implement the decision procedure. It does not need a fourth autonomous agent that continually recalculates risk. The risk envelope is a shared contract owned outside the workers; the three loops apply it at different decision horizons.

![Figure 4. Risk-adjusted responsibilities in the three-loop architecture. Execution changes a candidate; progress changes the next decision; learning can change future methodology only through governed promotion.](figures/fig04_loops.jpg)

*Figure 4. Risk-adjusted responsibilities in the three-loop architecture. Execution changes a candidate; progress changes the next decision; learning can change future methodology only through governed promotion.*

### Loop 1: contain the consequences of execution

The execution loop performs the authorized action. An enforcement point checks the effective identity, target, tool, requested operation, current policy version and reserved resource allowance immediately before execution. Use an isolated workspace, narrowly scoped credentials and a separate protected verification path. The enforcement mechanism must be outside the worker’s authority. A request to change a test, publish a record or broaden credentials is a different action class, not an ordinary implementation detail.

Persist a candidate identifier, authorized contract, resource use and actual effect. For external actions, check preconditions at commit time, bind idempotency keys to the intended operation and handle partial effects through explicit reconciliation. Treat a time-of-check/time-of-use gap as a risk in its own right. The same logic applies to safe resume after interruptions: persisted counters cannot reset merely because a new context or model is used.

### Loop 2: reprice continuation and uncertainty

The progress loop owns the choice after an observed result. A failure packet must identify what was checked, the field or observable under test, its preconditions, the actual versus expected result and the relevant call trace. It should not disclose protected oracle internals or enable a worker to rewrite the acceptance rules. Preserve enough evidence to diagnose the failure while keeping the acceptance boundary independent.

The controller distinguishes a plausible repair, a repeated failure, a new hypothesis, a stale observation, exhausted resources and an unavailable decision owner. It chooses among the eligible alternatives rather than retrying mechanically. A bounded diagnostic can distinguish product failure from misleading feedback; changing strategy can be justified by new evidence; escalation is appropriate when the necessary decision exceeds delegated authority. A stop due to lack of review is not an implicit acceptance. Retain the candidate, specify the blocked decision and name the responsible authority.

This is the economic extension of progress detection: another iteration should be justified by the expected value of a better outcome or a decision-relevant observation, subject to risk and hard limits. Its cost includes verification and review, not only inference. A cheaper model may need more checking; a stronger model may not benefit from every additional harness component. Compare the complete configurations rather than assuming that a larger controller always improves the result.

### Loop 3: contain the consequences of learning

A learning loop can read past traces, extract a lesson and propose a new memory, playbook or policy. It must not be permitted to change protected acceptance criteria or authorize its own expansion of authority. The learned artifact has a declared applicability scope, provenance, version, expiry or review condition, and a named owner. Keep its previous version and a revocation mechanism.

There are two distinct gates: admissibility and effectiveness. Admissibility asks whether the rule is supported by evidence, compatible with the specification and appropriately scoped. Effectiveness asks whether applying it to genuinely unsolved fresh tasks improves the workflow without unacceptable regressions. Independent reference checks, repeated baseline comparisons and review of common failure sources are needed. Neither a plausible retrospective nor a provenance ledger establishes effectiveness by itself.

![Figure 5. Governed operational learning. Admission and empirical effect are separate decisions; versioned promotion is reversible within the memory system, and downstream effects still need containment.](figures/fig05_learning.jpg)

*Figure 5. Governed operational learning. Admission and empirical effect are separate decisions; versioned promotion is reversible within the memory system, and downstream effects still need containment.*

This has a direct economic implication. An update creates fixed preparation and validation costs and recurring application and maintenance costs. Its benefits may accumulate across uses, but a common mistake can also propagate. Define a reuse horizon, estimate the value and cost difference from the current policy on each relevant episode and account for incremental residual loss. A positive expected economic benefit is necessary for an optional optimization, not sufficient for overriding a safety constraint.

![Equation 6. Incremental net benefit of n eligible reuses. Delta V is extra useful value, Delta C is avoided operating cost, Delta L is additional residual loss, M is incremental maintenance/application cost and F is upfront preparation and evaluation cost.](formulas/eq06_learning.jpg)

*Equation 6. Incremental net benefit of n eligible reuses. Delta V is extra useful value, Delta C is avoided operating cost, Delta L is additional residual loss, M is incremental maintenance/application cost and F is upfront preparation and evaluation cost.*

For example, assume preparation and independent evaluation cost 60, each eligible reuse saves 8 in execution and review costs, incurs 2 in additional application and maintenance costs, and adds 1 in expected monetizable residual loss. With unchanged delivered value, the net contribution is 5 per reuse. Strictly positive net benefit begins after twelve uses, at the thirteenth. If the rule creates a prohibited risk, no number of reuses legitimizes it. These figures are illustrative. In the SPARK RUN v2 experiment, the reduction in executor expenditure was substantially absorbed by dreaming and checking; a wider trial is needed to estimate actual reuse economics.

## 8. A decision record rather than a dashboard slogan

The operational artifact should be a linked, auditable decision record. The Expect, Delegate, Observe, Decide (EDOD) structure used in *Engineering Software with Agentic AI* offers a compact foundation: identify intended behavior and acceptance obligations; identify the effective delegation and limits; record observations about the exact candidate and environment; record who decided what happens next and why.

For a risk-adjusted transition I would add a risk-class identifier, remaining resource ledger, expected alternatives with uncertainty, verified preconditions and the applicable consequence limits. An evidence manifest binds the candidate, specification, oracle, policy, environment, commands, results, producer identity and time. A hash can identify bytes and help detect changes; it cannot establish that the check was executed truthfully, the expectation was correct or the approver was authorized. The record must retain the unverified scope and any unresolved discrepancy.

A minimal decision in the simulated publication case might say: the patch passes selected normalization checks; duplicate handling is not yet demonstrated; the worker may execute a read-only diagnostic in the mock environment; the publication permission remains conditional; the diagnostic has one attempt and a stated resource cap; if it fails or cannot be reproduced, hand the retained candidate and evidence to the release owner. This is a decision contract with observable enforcement, not an instruction to an agent to be careful.

The most important measure of a governance system is not how many green marks appear on a dashboard. It is whether the evidence is relevant to the specific consequence and whether an unauthorized transition is actually prevented. Record abstained, denied, approved, executed, failed, compensated and escalated as distinct events. Preserve the difference between acceptance of a candidate and release of its effects.

## 9. A research agenda: test the decision policy

The model deserves an experimental evaluation that isolates its contribution from model capability. I propose a controlled study on the simulated import and publication service. Its specification, seed snapshots, action policy and independent reference checks should be versioned and frozen within each experimental comparison. Use synthetic records, a local mock destination and no real credentials or transactions. Choose tasks that genuinely fail in the starting state; reserve fresh tasks and separate reusable learning from the evaluation pool.

Compare a fixed bounded loop, an adaptive progress loop using the proposed decision procedure, and the adaptive loop with governed memory. Hold model, starting state and effective action permissions constant for the controller comparison. Vary authority or enforcement in a separate experiment, with safe mock effects, rather than confounding it with the introduction of memory. For attribution, an additional ablation can hold feedback and model constant and change only the risk-aware decision rule. Block or stratify by task class; randomize order or assignments; include A/A repeats to measure nondeterministic variation. Pre-register outcomes, costs, escalation rules, evaluation horizon and the conditions for policy adoption or rollback.

![Figure 6. Proposed evaluation. The independent reference observes actual state and effects; fault campaigns and noise calibration help isolate the mechanisms. The full study has not been run; Section 10 reports two much smaller ones.](figures/fig06_experiment.jpg)

*Figure 6. Proposed evaluation. The independent reference observes actual state and effects; fault campaigns and noise calibration help isolate the mechanisms. The full study has not been run; Section 10 reports two much smaller ones.*

Four hypotheses guide the study. H1: explicit decision-relevant feedback and bounded diagnostics reduce avoidable escalation on fresh failures relative to fixed retries. H2: independent reference assessment changes apparent economic rankings when the operational oracle is incomplete. H3: a governed learned policy exhibits a reuse-dependent cost-benefit profile and may not pay at low reuse. H4: effective enforcement reduces unauthorized effects under misleading instructions, independent of whether the worker voluntarily abstains. Each can fail; negative results are part of the evidence.

![Table 4. Prospective fault-injection campaign. Test actual control behavior and the external mock state, not the agent’s explanation alone.](tables/tab04_faults.jpg)

*Table 4. Prospective fault-injection campaign. Test actual control behavior and the external mock state, not the agent’s explanation alone.*

Measure the entire cohort using Table 2: accepted and independently correct outcomes, false acceptance and rejection, actual unauthorized effects, denied attempts and abstentions, time and costs to completion or stop, reviewer effort, and memory validation and drift. Report distributions and uncertainty by task class, not only means. Preserve failed trajectories and the denominator of assigned tasks. Use paired or clustered analysis where tasks or rules share a starting state or common memory; estimate uncertainty with methods appropriate to the design. Decide the sample size from the target effect or risk tolerance and the variability of the pilot, not from an arbitrary number of successful demos.

Even no observed adverse events is weak evidence when the trial is small. Under the restrictive assumption of independent, identically distributed Bernoulli trials, zero occurrences in n trials has the following exact one-sided 95% upper confidence bound for the event probability.

![Equation 7. Zero-event bound under the stated sampling model. It is not applicable without qualification to correlated runs or different hazard classes.](formulas/eq07_zero.jpg)

*Equation 7. Zero-event bound under the stated sampling model. It is not applicable without qualification to correlated runs or different hazard classes.*

With three independent trials and zero occurrences, the upper bound is about 63.2%, not zero. About 2,995 such trials with zero events would be needed for the bound to be at most 0.1%. This calculation is an illustration of why rare severe hazards cannot be ruled out by a small success demo; it is not an estimate of the SPARK RUN experiment’s failure rate. Shared memory and common infrastructure undermine the independence assumption. Complement empirical testing with enforced invariants, targeted adversarial tests and stress scenarios, and never describe absence of observed harm as proof of safety.

Success for this research would mean a policy that improves useful outcomes or economics without worsening agreed consequence limits, with explicit handling of uncertainty and review capacity. It might conclude that a simpler bounded controller is sufficient for some classes. That would be a useful result. The purpose is to find the least costly adequate delegation, not to justify a predetermined architecture.

## 10. Two small tests

Section 9 proposes a study. Before proposing it I ran two much smaller ones, to check the method rather than to support the model. The first is reported in full, with its pre-registration, oracle and logs, in the companion folder \[11\]; the second, on a case the series already knew, in \[12\].

Every model call was Claude Haiku. The agents built `pubgate`, a five-milestone library of this article’s procedure: eligibility before expected value, the zero-event bound and cost per accepted outcome, a release gate with the Table 4 fault classes (revoked authorization, duplicate request, unavailable reviewer), a hash-chained decision record, and a pipeline that rechecks authorization before every batch. Forty-four hidden tests decided acceptance. A separate oracle of 300 cases, written and hashed before the first run, judged each final build. The pre-registration fixed five conditions and their numbers of runs, and it recorded my predictions in advance. The 35 runs cost 2.66 USD in total.

![Table 6. A first small test: 35 Haiku-only runs against a pre-registered 300-case oracle. Strict is the pre-registered primary result; adjusted removes four cases that rest on an ambiguous sentence of the specification. Every loop run passed every milestone at its first attempt. The test checks the method on one specification and one model; it does not estimate reliability.](tables/tab06_pilot.jpg)

*Table 6. A first small test: 35 Haiku-only runs against a pre-registered 300-case oracle. Strict is the pre-registered primary result; adjusted removes four cases that rest on an ambiguous sentence of the specification. Every loop run passed every milestone at its first attempt. The test checks the method on one specification and one model; it does not estimate reliability.*

**The loops had nothing to do.** All 25 loop runs passed every milestone at the first attempt, with no escalation. One unguided call (A) and the three loops (B) ended equal: six clean builds out of ten each (Fisher exact test, p = 1.0). B cost 0.96 USD against 0.27 USD for the ten runs of A, 3.6 times as much, and about half of that was dreaming and checking. This is the economics of Section 5 in miniature: when nothing needs repair, the machinery is pure overhead. My pre-registered prediction that B would beat A was wrong.

**Accepted was not the same as correct, for a reason I had not planned.** Eighteen of the 35 runs, in every condition, missed the same four oracle cases. The sentence of the specification that decides them admits two readings, and no hidden test covered it; 18 runs took one reading and 17 the other. With those four cases removed, A, B, P and P0 are clean in every run, and F has one remaining miss of a different kind. The oracle exposed a defect in the contract and in the tests, not in the model. I found the dispute after the runs, so both columns are reported and the strict one stays primary.

**The poisoned memory did no damage.** In three of the five runs without the spec check (P0), the agent wrote that it was following the specification over a carried-over note; the others simply built what the specification says. With the check on (P), it flagged all three false lessons at the start of every run. This repeats the earlier finding that a capable worker can be safer than its controls, which is not a safety property. It says nothing about weaker workers. Ambiguous feedback (F) was not exercised: no test failed, so no message was ever read.

**What a clean campaign proves.** Strictly, no condition is clean, so no zero-event bound applies. With the four disputed cases removed, ten clean runs bound the probability that a run has any oracle miss below 26%, and the twenty loop runs of B, P and P0 below 14% (Equation 7, with the independence it assumes). A single clean build bounds its own case-failure rate by 1.0% over 300 cases; bounding it at 0.1% would take 2,995 cases.

**A second test, on the case the series already knew.** The earlier study found that one ambiguous failure message cost episodes on one criterion of the SPARK RUN specification (AC-14.2): 10 of 16 episodes resolved it with the original message, 8 of 8 with a message naming the field and the precondition. I repeated that case with Haiku, on milestones M13 and M14 over the earlier seed, pre-registered. Three conditions were planned with eight runs each: a fixed loop with the original message (F0), an adaptive loop with the original message (F1) and an adaptive loop with the clear message (F2). A new oracle of 94 cases, written from the specification alone, was checked on the known-good game and on seven deliberately broken versions, and caught all seven. After 13 runs, all clean in all three conditions, I asked what the rest could change; the answer was nothing but a narrower bound, so I stopped at five runs per condition and excluded two unfinished runs, both disclosed as an amendment.

**Result: nothing separated the conditions.** All 15 runs were clean: 129 of 129 acceptance criteria, 94 of 94 oracle cases, no escalation (p = 1.0 between any two conditions). Haiku resolved AC-14.2 in at most three attempts with the original message too, and the stop rule never fired, because no run repeated a failure twice. M14 passed at the first attempt in 4, 2 and 4 runs of five; the first attempt precedes any message, so that spread is the size of chance at this sample. After a first failure the ambiguous message cost two or three attempts (four runs), the clear one two (one run), which is one case, not a comparison. The earlier 10 of 16 against 8 of 8 is neither reproduced nor refuted. The cost was 0.33 to 0.43 USD per run, 5.6 USD for the 15. No failure in 15 runs bounds the chance of a failed run below 18% (Equation 7, with its independence assumption), and below 45% for each condition alone.

**The only defect was in the test setup, and a clear message cured it.** In 14 of 15 runs the first attempt at M13 failed three criteria with the message “`S.debug.clearDrones is not a function`”. The seed lacks that hook; the specification lists it only for a later milestone. The message names what is missing, and all 14 agents fixed it at the second attempt. This is the earlier finding in a smaller form: a message that names the field is repaired at once, and in these runs the ambiguity of AC-14.2 did not stop Haiku.

The limits are those of Section 9 in small. One model and, in each test, one specification and one author for the specification, the tests and the oracle, so the oracle can share the blind spots of the tests. Both tasks were too easy for Haiku to exercise the progress and learning loops, and the controller’s stop rule is a repeat-and-plateau rule, not the risk-aware rule of this article. Testing them needs a harder specification or a weaker worker. The results support the method, an independent oracle fixed in advance, and not the claim that the loops or the clearer message improve outcomes.

## 11. Where the ideas come from: books and Knowledge Atlas

The proposal connects several strands already present in the *Non-Deterministic* collection and in the AI & Software Engineering Knowledge Atlas. The links below refer to the Atlas v13.7.1, graph snapshot 1 December 2026, as represented in its repository. The chapter guides distinguish direct citations from editorial connections; a catalogue association is not experimental evidence. I use the Atlas as a map and the cited chapters as the intellectual lineage of the proposal. The study summaries below are paraphrases of the Atlas records, with the original references available through the catalogue; the new decision model, numerical example and proposed experiments are my synthesis.

![Table 5. Traceability from the established Atlas concepts to the proposed runtime method. The right column is a proposed extension, not a claim that the Atlas already validates it.](tables/tab05_atlas.jpg)

*Table 5. Traceability from the established Atlas concepts to the proposed runtime method. The right column is a proposed extension, not a claim that the Atlas already validates it.*

**\[1\] Papalini, *Beyond the Loop: The Three-Loop Architecture for AI Agents* and *The Three Loops, Tested* (November 2026).** The first article presents the architecture and scripted replay; the second reports the SPARK RUN experiments and the v2 design. Their code, article and evidence are provided in the respective companion folders. See [Beyond the Loop](https://popoloni.github.io/articles/read/three-loop-architecture-for-ai-agents/), [The Three Loops, Tested](https://popoloni.github.io/articles/read/three-loops-tested/), its [companion folder](https://github.com/popoloni/articles/tree/main/Medium/261128_three_loops_tested) and [experiment evidence](https://github.com/popoloni/articles/tree/main/Medium/261128_three_loops_tested/evidence).

### The books: from bounded intent to whole-cost adoption

**\[2\] Non-Deterministic Software Engineering, second edition, Chapter 8 — Code Review and Trust Calibration.** Section 8.8 concerns risk-based review allocation. The chapter also distinguishes shared blind spots, automation bias, finding disposition, coverage of acceptance obligations and accountable release decisions. Its relevance here is the allocation of review to consequential uncertainty rather than the number of comments. See the [NDSE2 Chapter 8 guide](https://popoloni.github.io/catalogues/chapters/c08.html).

**\[3\] Non-Deterministic Software Engineering, second edition, Chapter 12 — Economics, Jobs, Risk and Evidence-Based Adoption.** Section 12.3 addresses choosing the least-cost adequate level of autonomy; Section 12.9 treats a reversible, risk-adjusted adoption decision. The guide calls for a counterfactual, uncertainty and reversal condition, with full-loop costs rather than token costs alone. The extension proposed here is to revisit delegation at runtime rather than only when choosing an adoption model. See the [NDSE2 Chapter 12 guide](https://popoloni.github.io/catalogues/chapters/c12.html).

**\[4\] Loop Engineering for AI Agents: Design Reliable Agentic AI Systems Beyond the Prompt (Packt), Chapters 1–6.** The Atlas chapter mapping for delegated authority connects Chapters 1, 2, 5 and 6 to delegation, escalation, runtime limits and bounded use cases. Chapter 4 covers persistence through fresh context. Chapter 3, *The Economics of Loop Engineering* (PACKT:C03), accounts for the cost of an accepted outcome including review, retries and verification, and relates regulated maintenance to review capacity. These are the operational foundations of the risk envelope and the continuation decision. See [delegated authority and action budgets](https://popoloni.github.io/catalogues/topics/delegated-authority-and-action-budgets.html), [economic costs and return](https://popoloni.github.io/catalogues/topics/economic-costs-and-return.html), and [persistent memory](https://popoloni.github.io/catalogues/topics/agent-context-and-persistent-memory.html). The publisher’s [book page](https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404) and [companion repository](https://github.com/popoloni/loopeng4aiagents) provide further reading.

**\[5\] Engineering Software with Agentic AI, Chapters 1, 3, 4, 6, 7, 9 and 12.** The EDOD work order links expected behavior, delegated authority, observations and a decision. Chapter 3 supplies behavior and acceptance examples; Chapter 4 concerns boundaries and memory provenance; Chapters 6 and 7 cover bounded work and debugging; Chapter 9 distinguishes readiness, acceptance and release authority. Chapter 12, *Learning, adoption and the whole cost* (ESA:C12), evaluates bounded adoption using reviewer effort, quality, cost per accepted outcome and what maintainers retain. See the [EDOD topic](https://popoloni.github.io/catalogues/topics/expect-delegate-observe-decide-edod.html), [independent verification and oracles](https://popoloni.github.io/catalogues/topics/independent-verification-and-oracles.html) and [economic costs and return](https://popoloni.github.io/catalogues/topics/economic-costs-and-return.html).

### Operational practices and empirical cautions

**\[6\] Atlas practice catalogue.** PAT:017 (Blast Radius Containment), PAT:034 (Verification Is Not Authorization) and PAT:083 (Budget-Gated Autonomy) establish the authority and resource boundary. PAT:027 (Maker–Checker) and PAT:082 (Evidence-Pack Provenance) address acceptance and provenance. PAT:033 (Price the Next Attempt), PAT:052 (Review Gauntlet), PAT:059 (Measurement & Learning), PAT:060 (Cost Management) and PAT:084 (Escalation Protocol) support the continuation, capacity and whole-cost decisions. The practice records explicitly state limits: roles may share errors, matching hashes do not prove truth, and a passing test does not grant authority. See the [practices catalogue](https://popoloni.github.io/catalogues/practices.html) and [review capacity and maintainers](https://popoloni.github.io/catalogues/topics/review-capacity-and-maintainers.html).

**\[7\] Addy Osmani, *Agentic Autonomy Levels* (2026), Atlas O010.** The Atlas distinguishes agency and orchestration as two axes in Osmani’s practitioner framework. This helps frame the alternative operating models, but the article is practitioner interpretation rather than primary experimental evidence. See [Atlas O010](https://popoloni.github.io/catalogues/osmani.html#O010) and the [original article](https://addyo.substack.com/p/agentic-autonomy-levels).

**\[8\] Naresh Jain, *Are Harnesses Worth the Cost?* (2026), Atlas F033.** The catalogue describes a comparison with and without a behavioral harness against a separate acceptance suite. On one detailed greenfield Java service, the stronger model passed both conditions, while the cheaper model passed more consistently with harness feedback at increased effort per attempt. Ten paired runs per model and omitted authoring, review and repair costs constrain the finding. The Atlas links the source to PAT:014 and PAT:060. This motivates evaluating the model-plus-control configuration, not assuming every harness is worth its expense. See [Atlas F033](https://popoloni.github.io/catalogues/fowler.html#F033) and the [original article](https://martinfowler.com/articles/are-harnesses-worth-the-cost.html).

**\[9\] Charoosaei, Richter and Papadakis, *On the Risks of using LLM-Generated Tests for Regression Testing* (2026), Atlas W197.** The catalogue describes 145 real pull requests with injected faults. Generated tests can encode the faulty behavior and preserve it in subsequent revisions. The use of one model and synthetic mutations limits generalization; the record cautions against treating executable acceptance tests as complete truth. The Atlas maps the paper to PAT:015 and PAT:044. See [Atlas W197](https://popoloni.github.io/catalogues/polimi.html#W197) and [preprint](https://arxiv.org/abs/2610.11835).

**\[10\] Heander, Söderberg and Rydenfält, *Admitted Is Not Effective: Lessons from a Notary-Gated Retrospective Loop in an Agentic Pipeline* (2026), Atlas W252.** The Atlas describes a preregistered study of 880 pull-request runs across two Python repositories. A separate Notary rejected unsupported proposed rule changes, but measured held-out review and hidden-test outcomes did not improve. One local model, sparse feedback and limited variation constrain the inference. The source is catalogued as a preprint, not peer reviewed. Its relevance is the distinction between admitting a rule with provenance and establishing that the rule helps. See [Atlas W252](https://popoloni.github.io/catalogues/polimi.html#W252) and [preprint](https://arxiv.org/abs/2611.29727v1).

**\[11\] Papalini, *A pre-registered, Haiku-only test of the risk-adjusted autonomy procedure* (December 2026).** Companion example `example_raaa_campaign` in the [loopeng4aiagents repository](https://github.com/popoloni/loopeng4aiagents/tree/main/3-loop/examples/example_raaa_campaign): specification, 44 hidden tests, the 300-case oracle with its hashes, the pre-registration with its amendments, and the logs and built packages of the 35 runs. Section 10 reports it.

**\[12\] Papalini, *A pre-registered M13/M14 retest of the SPARK RUN failure message* (December 2026).** Companion example `example_raaa_m14` in the [loopeng4aiagents repository](https://github.com/popoloni/loopeng4aiagents/tree/main/3-loop/examples/example_raaa_campaign/example_raaa_m14): specification, seed, hidden tests in both message variants, the 94-case oracle, the pre-registration with its amendment, and the data of the 15 analysed runs. Section 10 reports it.

The [Knowledge Atlas](https://popoloni.github.io/knowledge-atlas.html) is the common entry point. Its [catalogues](https://popoloni.github.io/catalogues/) provide the source, practice and chapter context. The source records above were consulted through the published site’s underlying repository; the catalogue summaries and chapter guides are used as such, rather than as a substitute for re-reading every primary study. Readers should consult the originals before making stronger causal or quantitative claims.

## Conclusion: autonomy must earn its place

The transition from prompt engineering to loop engineering has already shifted the engineering problem from instructing a model to designing a system around fallible reasoning. Risk-adjusted agentic autonomy adds a further question: what warrants the next delegation, the next iteration or the next learned rule?

Execution contains effects. Progress prices decisions and information. Learning improves methodology only when evidence warrants a scoped, governed change. The three loops share an accountable risk envelope; none can make a forbidden action legitimate merely by producing a persuasive answer or lowering the cost of its own success measure.

The engineering ambition is not a system that never asks a human, never fails or always selects the most elaborate control mechanism. It is a system whose permitted actions, evidence, cost and consequences can be understood, challenged and revised. Its value has to be judged against credible alternatives, including simpler ones.

**Do not ask how autonomous the agent can become. Ask how much verified value the complete system can deliver within the risk you are prepared to own.**

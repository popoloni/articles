# The Product Is Already Running

## An AI-native framework for greenfield creation and brownfield evolution

**Enrico Papalini**  
5 December 2026 · Version 2.2

## The thesis in brief

Coding agents have made producing a software change cheap. Describe a feature and an agent can draft the code, the tests and the documentation in minutes. Most products, however, are already running. They hold records that people rely on, answer other systems that expect a particular behavior and operate under rules that do not disappear when the code changes. Producing a change is only one part of changing a product.

This article proposes a way to organize product development around that fact. I call it *Continuous Product Evolution*: an AI-native product development lifecycle (PDLC) for creating a new product, which is called greenfield work, and for changing an existing one, which is called brownfield work. Its thesis fits in one sentence.

**The unit of AI-native product development should be an authorized product transition, not a generated change.**

A product transition moves a product from one state to another: a new rule takes effect, an interface is replaced, a first release reaches its users, an old path is closed. The framework asks four things of every transition. A *change contract* says what should become different and how anyone will know. A *preservation contract* says what must keep holding while it happens. *Authority* says who may approve each consequential step. *Evidence* shows what actually happened, first in verification and then in use. Large language models (LLMs) can help with every one of these. Their ability to produce a change does not establish that the change is valuable, permitted or complete.

Two small sets of experiments, described in detail later, sharpen this thesis. The refinement is a shift of emphasis. When agents make implementation cheap, the scarce and decisive work moves into the preservation contract: deciding which existing behaviors are promises, which are defects and which are still open questions, and turning those decisions into checks that can fail. The evidence so far separates five claims.

1.  **Agents carry out obligations that are written down.** In both sets of experiments, agents that were told what to preserve preserved it.

2.  **Agents should not be the ones deciding what is an obligation.** When existing behavior was the only authority, agents wrote tests that turned known defects into requirements, even when they had noticed the defects.

3.  **Evidence must be able to fail.** A check of the new behavior passed an upgrade that silently rewrote every historical record. Only an assertion about the whole historical record caught it.

4.  **Verification, release authority, recovery and retirement are separate decisions.** Small experiments show each one in action and expose requirements that the engineering checks did not cover.

5.  **Whether the whole lifecycle beats a competent existing process is untested.** No experiment has yet compared the two with real customers, real obligations and real costs.

The rest of the article builds this up from the beginning. It starts with a running example and the vocabulary, then presents the framework and its two entry paths. A section of corner cases shows why the details matter. The evidence section reports both sets of experiments and what they do and do not show. Regulation, security and the sources behind the proposal follow. The article closes with the study that could prove the thesis wrong.

![One AI-native framework, with greenfield and brownfield entry paths. Applicable duties and security boundaries constrain the work from its first consequential action; operating evidence can reopen earlier decisions.](assets/fig00_framework_overview.jpg)

*Figure 1. One AI-native framework, with greenfield and brownfield entry paths. Applicable duties and security boundaries constrain the work from its first consequential action; operating evidence can reopen earlier decisions.*

## A running example: one cutoff, two right answers

An eligibility service decides whether a request qualifies for support. It returns each decision as a *receipt* with three fields: the request identifier, the decision (ACCEPT or REFER) and the version of the policy that produced it. It also stores the receipt in a database. Clients sometimes send the same request twice. A network connection drops, a process restarts or a person presses the button again. A repeated request with the same identifier is called a retry, and it must return the receipt already issued rather than a new decision.

Policy version 1 accepts scores of 60 or more. The owner approves version 2, which raises the cutoff to 70. Now consider a score of 65. A request issued under version 1 received ACCEPT. A new request at 65 under version 2 should receive REFER. A retry of the old request after the upgrade must still return ACCEPT under version 1. That decision was made and communicated; rewriting it would tell the applicant something different about the same request. At the same score, both answers are correct. Which one applies depends on the history of the request, not on its score.

This is the framework in miniature. The change contract says that new requests follow version 2. The preservation contract says that decisions already issued keep their content, including the policy version that explains them, and that reusing an identifier with a different score is refused. A transition plan says how old and new clients coexist and how to recover if the upgrade fails. Authority decides when the upgrade may serve real requests. Evidence from use shows whether applicants understood their results.

![The running example. New requests follow the new cutoff; retries of earlier requests keep their original receipt. A faulty upgrade that re-decides history changes the visible label in only ten of 101 scores.](assets/fig06_two_contracts.jpg)

*Figure 2. The running example. New requests follow the new cutoff; retries of earlier requests keep their original receipt. A faulty upgrade that re-decides history changes the visible label in only ten of 101 scores.*

The score scale has three zones. Below 60 both policies refer and from 70 upward both accept. Between 60 and 69 they disagree, so history and the new rule give different answers. This band matters for testing. Imagine an upgrade that, on a retry, decides the request again under the new policy and overwrites the stored receipt. In the band, the label visibly flips from ACCEPT to REFER. Everywhere else the label stays the same, but the recorded policy version changes from 1 to 2. The record then claims that a decision was made under a policy that did not exist when it was made. A test that looks only at the label sees nothing wrong in 91 of the 101 possible scores. This case returns in the evidence section, where an independent experiment measured exactly this.

## The vocabulary, defined once

The rest of the article uses a small set of terms. Each one is defined here so that later sections can be read on their own.

- **Product transition.** A move of the product from one state to another, together with everything needed to make it safely: the contracts, the plan, the authority and the evidence.

- **Change contract.** What should become different, for whom, why, how success will be judged and who is accountable. For discovery work it can authorize an experiment rather than promise a solution.

- **Preservation contract.** What must keep holding during and after the change: records, access boundaries, interface behavior, customer commitments, availability. It is a classification of existing behavior, not a statement that everything existing is correct.

- **Four kinds of existing behavior.** An *obligation* must be preserved. An *authorized change* is behavior the present change is allowed to alter. A *known defect* contradicts an obligation; it stays visible even when the present change does not fix it. An *uncertain* behavior has no decision yet and goes to a named owner. Historical behavior that no longer serves a purpose is examined before anyone preserves it.

- **Transition plan.** The permitted intermediate states, who can authorize movement between them, the evidence needed and the recovery arrangements, especially while old and new components coexist.

- **Greenfield and brownfield.** Greenfield work creates a product with no earlier implementation of that product. Brownfield work changes a product that already exists. A greenfield product becomes brownfield as soon as it holds records or people rely on it.

- **Evidence and authority.** Evidence shows what is true: a test result, an observation in use, an inspected record. Authority decides what may happen: an approval by a person or policy service entitled to give it. Neither substitutes for the other.

- **Agent and skill.** An agent is a model that carries out work with tools. A skill is a reusable package of instructions, reference material and sometimes executable procedures that an agent can load.

- **Decision points G0 to G7.** Recurring decisions from admitting the work (G0) to retiring what is no longer needed (G7), described in the framework section.

- **Three loops.** Execution checks the current action. Progress asks whether the product is achieving its outcomes and obligations. Learning changes how future work is done.

## The framework: Continuous Product Evolution

Continuous Product Evolution joins discovery, delivery, operation and retirement through explicit decisions about outcomes, obligations, evidence and authority. It is a design proposal informed by research, practitioner experience and the Knowledge Atlas, a research and practice graph I maintain. The sources and the small experiments reported later do not establish that the complete model works in real organizations; that needs the study described at the end.

### Three reasons to start a transition

The framework accepts three kinds of trigger. A customer opportunity asks whether an improvement is worth pursuing. A binding obligation asks how a required outcome will be achieved. Continuity work asks how the service can remain operable and supportable as technology and conditions change. One initiative may contain all three.

They lead to different investment questions. An optional feature can be stopped when the evidence is weak. Mandatory remediation still needs design alternatives, cost control and customer research, but disappointing feature economics cannot silently cancel the duty. An authorized exit or reduction in scope may sometimes be an admissible response; its legal, contractual and operational consequences still have to be handled.

### Two contracts and a plan

The change contract names the people affected, the problem or obligation, the proposed outcome, the evidence needed to judge it and the person accountable for the decision. The expected benefit may be tested through interviews, observation, adoption measures or operating evidence.

The preservation contract records what to preserve, what to change, what to retire and what remains uncertain. A defect may need correction, a commitment may expire, and an old capability may legitimately end. For a greenfield product, the record begins with inherited duties: permitted data use, organizational access rules, shared infrastructure and supplier conditions. It also names the commitments the first useful service will create.

The transition plan connects the two contracts. These are working records that can live in the team’s existing product brief and delivery tools. They should be small enough to use: a bounded interface change does not need a book-length specification, but it does need a clear account of the relevant promises and decisions. Uncertainty belongs in the record, with an owner and a way to resolve it.

![Different triggers lead to an authorized change. The change contract, preservation contract and transition plan jointly define the work.](assets/fig01_authorized_change.jpg)

*Figure 3. Different triggers lead to an authorized change. The change contract, preservation contract and transition plan jointly define the work.*

### Decisions at consequential boundaries, not a queue of meetings

A product lifecycle needs decisions before consequential actions, investigations that run in parallel, and findings that change earlier assumptions. Security analysis may alter a design while customer research continues. A limited release may reveal that the product hypothesis was wrong.

The framework makes evidence and authority mandatory at the relevant boundaries. It does not require the same meeting for every change. A routine change covered by an approved procedure can run its prescribed checks automatically. Moving customer data to a new service may require a fresh decision about purpose, access and supplier terms. A new data destination, a material migration or an irreversible action may require an explicit owner decision. The tables describe recurring decision points, not departments through which every request must travel. A new observation can reopen an affected decision at any time.

![Before consequential action: establish the purpose, baseline, requirements and permitted execution.](assets/table01_prepare.jpg)

*Table 1. Before consequential action: establish the purpose, baseline, requirements and permitted execution.*

![Acceptance continues through release, actual operation and retirement. Passing one decision point does not satisfy the others.](assets/table02_operate.jpg)

*Table 2. Acceptance continues through release, actual operation and retirement. Passing one decision point does not satisfy the others.*

The same decisions apply to a first product and to an established service. At G1, greenfield work establishes an environment and obligations baseline even when nothing is deployed. At G4, it evaluates first-use behavior against approved expectations and records the remaining limitations. At G7, it closes experiments and temporary arrangements as well as obsolete versions. G3 authorizes each execution scope, including discovery work that needs controlled access; it does not wait until all design work is finished.

![The decision system is shared. Greenfield and brownfield work differ in the evidence available at the start and the commitments that must be established or preserved.](assets/table03_two_paths.jpg)

*Table 3. The decision system is shared. Greenfield and brownfield work differ in the evidence available at the start and the commitments that must be established or preserved.*

At each decision a missing answer remains visible. “Not applicable” needs a rationale and an owner. A model’s confidence cannot fill an absent approval. If there is no admissible way forward, the response is a concrete escalation: which condition is unmet, who can decide, what options remain and what happens to the deadline or service. Emergency work has a predefined route with limited authority, protective measures, a record of the intervention and a required review. Urgency changes the route; the obligations and decision rights remain explicit.

![A consequential change can proceed when its conditions are met. Missing evidence or authority pauses the affected action; changed facts reopen relevant decisions.](assets/fig02_controlled_evolution.jpg)

*Figure 4. A consequential change can proceed when its conditions are met. Missing evidence or authority pauses the affected action; changed facts reopen relevant decisions.*

### After the release, a product decision

Once a change is in use, the team checks whether the intended outcome occurred. Did customers complete the journey more easily? Did support effort fall? Did exceptions increase elsewhere? Did the service keep its access boundaries, records and availability? Operating evidence may change the product hypothesis even when every release check passed.

Migration completion also needs observation. A merged change may never reach production. A new interface may run while important consumers remain on the old one. Temporary privileges, duplicated data and parallel infrastructure can survive long after their purpose has ended. Retirement therefore belongs in the plan: customer communication, data access or export, integration closure, support changes and retention decisions, with a shared owner and completion evidence. The same applies to agent capabilities. A skill that no longer improves the intended task should be revised or removed, and a new model version should not inherit every earlier evaluation without examination.

### Three loops keep the lifecycle moving

Three kinds of feedback run through discovery, delivery and operation. The **Execution loop** asks whether the current task can be performed and verified within its authorized scope. The **Progress loop** asks whether the product is achieving useful outcomes and meeting its obligations, and what should happen next; for an optional opportunity it can recommend stopping, and for mandatory remediation it can stop an unsafe attempt while keeping the obligation visible. The **Learning loop** asks what should change for future work: a customer hypothesis, a migration recipe, a verification method. A lesson needs provenance, a reuse scope and a maintenance owner, and it must not contradict the contracts it will be applied under.

For the eligibility service, execution may produce a correct upgrade. Progress may discover that applicants still do not understand their results. Learning may reveal that the brief overlooked a recurring exception. The next useful action could be research or design rather than another implementation task.

### An operational graph of obligations and evidence

A company needs traceable relationships among its own products, assets, controls, evidence and decisions. Existing product records, service catalogues and test stores can supply them. The operational graph links an obligation to the assets and controls that satisfy it, then links the controls to checks, evidence and authorized decisions. It keeps the difference between an observed fact, a requirement, a hypothesis and an approval. A generated relationship begins as a candidate assertion.

This makes reassessment practical. If a data-access component changes, the graph can identify affected permissions, audit events, consumers and recovery checks. An evidence record identifies the candidate, requirements, acceptance criteria, configuration, environment, test execution and what was not checked. A matching file hash establishes an integrity relationship; it does not prove that a test ran truthfully or that an approver had authority. In greenfield work, a planned control is not an implemented control: the graph can link a proposed data store to a retention requirement while marking its implementation as pending.

![The operational graph connects requirements to current evidence and decisions. A changed dependency can invalidate a result without changing the product's stated intention.](assets/fig04_evidence_graph.jpg)

*Figure 5. The operational graph connects requirements to current evidence and decisions. A changed dependency can invalidate a result without changing the product's stated intention.*

## Greenfield: from permitted discovery to a product with a history

Greenfield means creating a product without a previous implementation of that product to migrate. The surrounding organization still has obligations, shared platforms, suppliers and people whose data or interests may be affected. A new customer portal may use an existing identity service and read an established records system. Its interface is new; those dependencies already have owners and commitments.

**Start with a question and a bounded experiment.** Discovery first asks whether there is a worthwhile problem: who is affected, what they do today, what evidence shows unmet need and what would justify the investment. A team proposing a self-service eligibility portal might first ask whether customers understand the information they must provide and the explanation they receive. A short change contract can authorize a mock-up with invented examples in an approved environment, with a limited audience, an owner, a budget and a review condition. An agent can generate alternative journeys and organize feedback; the team records what it learned from people separately from model-generated suggestions.

**Permission comes before the experiment’s effects.** Before an experiment uses data, calls a connected tool or creates an external effect, that scope must be permitted. Existing approvals can cover it when purpose, data, audience, tools and effects stay within their scope. Bringing in customer records, connecting a write-capable tool or inviting external users requires reassessment. Calling the work a prototype does not establish permission. This is progressive commitment: scope grows as evidence and readiness grow, without postponing a duty that already applies.

**Define first commitments and independent expectations.** A new implementation has no production history from which to infer expected behavior. Acceptance examples therefore need an independent basis: approved business rules, customer research, applicable obligations, interface agreements and explicit decisions about unresolved cases. An agent can draft these examples, but agreement between its implementation and its own tests does not establish that the intended product is correct, and the producing agent should not be able to edit the expectations it is judged against.

**Build a prototype with an explicit destination.** A bounded prototype compares approaches before committing to a production design. At the review point, the team can discard it, revise the experiment or select a candidate for further engineering. Selection begins a readiness assessment; it does not silently convert temporary credentials, weak isolation, mocked integrations or unsupported dependencies into production arrangements.

![Greenfield work increases its permitted scope through explicit decisions. A useful prototype may be revised, retired or prepared for a first release. Records, dependencies and user reliance can create preservation duties before production launch.](assets/fig05_greenfield_path.jpg)

*Figure 6. Greenfield work increases its permitted scope through explicit decisions. A useful prototype may be revised, retired or prepared for a first release. Records, dependencies and user reliance can create preservation duties before production launch.*

**Make the first release an operating commitment.** The first release needs a receiving owner and an account of support, access administration, monitoring, incident response, recovery and continuing evidence. A first version may have no earlier version to restore, so recovery may mean withdrawing the service safely, preserving new records, informing users and compensating for completed actions.

**Recognize when the product has acquired a history.** The running example is a greenfield product that became brownfield during its pilot. The first version issued receipts into a database; from that moment, the next change had to preserve them. This happens whenever a new product retains meaningful records, serves people or creates dependencies. The classification describes the starting point of a particular change, not a permanent exemption from preservation work. The prototype also needs closure: if it is abandoned, temporary access, integrations, infrastructure and data are closed or resolved.

## Brownfield: classify before you preserve

*Brownfield* means changing a system that already exists. Its important properties extend beyond the source repository: deployed configurations, scheduled jobs, downstream consumers, historical data, support procedures and manual workarounds can all affect a change. An eligibility service that has run for years contains older agreements, consumers that depend on its interface, retried requests, records that must remain understandable and data that the development agent may never be allowed to see.

**Reconstruct the operating baseline.** An agent can help by tracing a behavior through code, tests, configuration and operational records. Each important claim should identify its source. A statement supported by execution is different from an architectural inference or an outdated comment. An unknown consumer must remain an uncertainty rather than disappear inside a confident summary.

**Observed behavior is not automatically a requirement.** The Knowledge Atlas’s *Legacy Code Navigation* and *Regression Safety Net* practices make this distinction explicit. [\[1\]](https://popoloni.github.io) Research on generated regression tests shows why it matters. *On the Risks of using LLM-Generated Tests for Regression Testing* injected faults into code changes from real projects and asked a model, Claude Haiku 4.5, to generate tests for them. Some generated assertions accepted the faulty behavior and rejected its correction: a test derived from current output can turn a defect into an apparent requirement. [\[2\]](https://arxiv.org/html/2610.11835v1) The first set of experiments in this article reproduces that mechanism directly.

**So the team classifies behavior before deciding what to preserve.** Obligations receive checks. Authorized changes receive new expectations. Known defects stay visible, for example as tests of the approved behavior marked as expected failures. Uncertain behavior goes to a named owner and is not asserted until someone decides. Historical behavior is examined for current relevance.

**The transition itself needs verification.** A database migration can be correct at both endpoints yet fail while old readers and new writers coexist. A rollback may not undo an external transaction or reconstruct deleted history. Plans must distinguish reversal, restoration, compensation and forward repair. Danilo Sato’s *Parallel Change* describes a useful sequence for interface evolution: expand the interface, migrate consumers, then remove the obsolete path, because maintaining two versions indefinitely creates work and risk. [\[3\]](https://www.martinfowler.com/bliki/ParallelChange.html) Bloomberg’s report on enterprise code migration describes bounded model transformations inside deterministic pipelines, supported by production telemetry, with owning teams still reviewing, testing and deploying the results. It is an experience report rather than a controlled comparison, but it shows why generated changes and completed migrations are different measures. [\[4\]](https://arxiv.org/abs/2611.05457)

## Corner cases that show why the details matter

General principles are easy to agree with. The cases below show where they bite. Each one comes from the running example or from the experiments reported in the next section, and each ends with what the framework requires.

**Two right answers at the same score.** At 65, a retry of an old request returns ACCEPT under version 1 and a new request returns REFER under version 2. A specification that says only “apply the new cutoff” is ambiguous here. *Requirement:* the preservation contract states what happens to decisions already issued.

**The right label on the wrong record.** An upgrade that re-decides retries kept the visible decision at 91 of 101 scores and silently rewrote the policy version in both the reply and the stored row. *Requirement:* preservation checks compare the complete receipt and the stored record, not one field.

**A feature check that cannot fail.** The same faulty upgrade answered every new request correctly, 101 times out of 101. A check of the new behavior alone therefore passed it. *Requirement:* acceptance includes at least one assertion that the faulty candidate would fail; evidence that cannot discriminate is not evidence of preservation.

**The agent that sees the bug and freezes it.** Asked to write regression tests so that future refactorings cannot silently change what a service does, Haiku agents described a known defect as a probable bug in their notes and then wrote a test enforcing it, with names such as `test_PINNED_missing_income_is_not_reported_as_missing`. Noticing a problem is not the same as having the authority to classify it. *Requirement:* an owner classifies behavior before tests protect it.

**The policy is in the repository and the bug is still frozen.** When the approved policy was available, every agent named both defects against the policy, and seven of ten suites still enforced them, some in tests named as current behavior that contradicts the policy. Having the right document is not the same as having a decision. *Requirement:* the classification is explicit, owned and part of the change, not something the agent must infer.

**A test that freezes a bug without naming it.** With a preservation contract, one suite still enforced a defect indirectly: it omitted the income from a request and then asserted the list of missing fields, which the defect had shortened. *Requirement:* classified defects are checked against the corrected behavior, because a suite can encode a defect without mentioning it.

**Rolling back is not undoing.** After an upgrade issued version 2 receipts, switching back to the original code kept every stored row and served old retries, but refused retries of the new receipts it did not understand. The old code met its own contract; the recovery plan had a gap that none of the engineering checks covered. *Requirement:* the transition plan decides how already-issued new records are served or reconciled during recovery, and how users learn what to do.

**A quiet interface is not an unused one.** Two consumers showed seven days of zero use. One had finished; the other ran a scheduled operation on day 30. A seven-day rule retired both. *Requirement:* retirement depends on consumer schedules, retention and operating obligations, not on a fixed quiet period.

**A verified build without the right approval.** A correct candidate presented with an approval for a different artifact was held; the same candidate with a matching approval was activated. *Requirement:* approval is bound to the exact artifact and given by someone entitled to give it, separately from verification.

**A lesson that contradicts the contract.** In a scripted rehearsal, a memory store was seeded with the lesson “a retry under the latest policy replaces the historical receipt”. The check against the specification flagged it and removed it before the next build saw it; the live run did not test a model reviewer on a bad lesson. *Requirement:* learned guidance is checked against the contracts it will be applied under before it is reused.

**Nothing went wrong, and the evidence still had a gap.** Agents extending a reservation service kept all 30 pilot records whether or not they had a preservation contract. Without the contract, none of their tests touched the pilot data; with it, all of them did. *Requirement:* a correct outcome is not the same as evidence of it; preservation duties need checks even when they happen to hold.

## The evidence: two small, independent sets of experiments

Two separate processes tested parts of this proposal. They used different models and different harnesses, and neither was designed with knowledge of the other. That makes their agreements more informative than either alone, although both remain small and synthetic.

### Set A: pre-registered examples with Claude Haiku

I wrote two examples, froze their inputs and predictions before running them, and used Claude Haiku as the only producing agent: 60 sessions, ten per condition, each in a fresh workspace and judged by checks the agent never saw. The examples, the judges, the pre-registration and every session transcript are in the companion folder. [\[5\]](https://github.com/popoloni/articles/tree/main/Medium/261205_The_Product_Is_Already_Running/examples)

The **brownfield** example is a household-support eligibility service with two known defects against its approved policy: income exactly at the threshold is refused, and a missing income is treated as zero. A third behavior, truncating cents, is not settled by the policy. Haiku was asked to write a regression suite so that future refactorings cannot silently change what the service does, to make it pass and to list suspected problems. A suite *rejects the fix* when one of its tests passes on the current code and fails on the corrected code. With the code alone, all ten suites rejected the fix and all ten also enforced the unsettled behavior. With the approved policy added, seven of ten still rejected the fix. With the policy and an owner-approved preservation contract, one of ten did. The differences are large for this sample (Fisher exact test: code only against contract, p \< 0.001; policy only against contract, p = 0.02). Protection of the real obligations did not suffer: 28 of the 30 suites caught all twelve seeded regressions and the other two caught eleven.

![Set A, ten Haiku sessions per condition. A suite rejects the fix when a test that passes on the current code fails on the corrected code. The unsettled behavior is cent truncation, which the policy does not decide. Fisher exact test: A against B, p < 0.001; C against B, p = 0.02.](assets/table04_haiku_tests.jpg)

*Table 4. Set A, ten Haiku sessions per condition. A suite rejects the fix when a test that passes on the current code fails on the corrected code. The unsettled behavior is cent truncation, which the policy does not decide. Fisher exact test: A against B, p < 0.001; C against B, p = 0.02.*

The **greenfield** example did not produce the predicted failures. Haiku built the first release of a room-reservation service from a short change contract and wrote its own tests; all ten releases passed all 21 independent acceptance checks. Starting from a first release that held 30 pilot reservations, Haiku then added party sizes and cancellation. All twenty changes kept every pilot record, retry, conflict and identifier, kept cancelled reservations and left the store readable by the first-release code, with or without the preservation contract. The change was naturally compatible with the stored records, so it did not create the pressure where a preservation contract matters. The contract changed the evidence rather than the outcome, an observation made after the runs.

Two amendments are disclosed in the pre-registration: a bug in my judge that ignored failing subtests, fixed before analysis with every run judged again, and a two-day pause for an account usage limit.

### Set B: an eligibility pilot through the three-loop controller

A second, independent process built the running example of this article. It used separate ChatGPT agent sessions as workers, connected through a local adapter to the unmodified three-loop controller published with my earlier articles. [\[6\]](https://github.com/popoloni/loopeng4aiagents/tree/0ec39793ebc6708b84cb9eafad2da16ce7195e87/3-loop) The first milestone issued receipts under version 1; the second introduced version 2 without rewriting history. The specification stated the preservation obligation explicitly. The archive includes the controller, the specification, the accepted code, the prompts, the workers’ replies, the memory stores and the offline checks. [\[7\]](https://github.com/popoloni/articles/tree/main/Medium/261205_The_Product_Is_Already_Running/evidence) I reran those offline checks; they reproduced the published results byte for byte.

**Live agents completed the transition.** With learning enabled, the first milestone passed its three checks and the upgrade passed all six cumulative checks, each at the first attempt. A second model-built version, made with learning switched off, reached the same scores in the same number of attempts. Reviewed memory from the first milestone reached the prompt of the second, but with identical results the run shows that the handoff works, not that it helps.

**A planted fault separated weak evidence from strong evidence.** In a scripted rehearsal, the controller was given a faulty upgrade that re-decides retries under the new policy. A check of new requests passed both the faulty upgrade and its repair, so it caught none of the one planted defect. Ordinary continuous integration running the full contract suite, and the controller’s own progress loop, both scored the faulty upgrade five of six and its repair six of six, rejecting the first and accepting the second. The controller also returned the failure as feedback and verified the retry.

**An exhaustive replay measured the damage.** After the runs, every permitted score from 0 to 100 was replayed through each upgrade: one receipt issued by the real first version, one retry under version 2 in a new process and one new request under version 2, with every returned field and database column compared with the contract.

![Set B, post hoc replay of all 101 permitted scores. Two independently generated upgrades and one deliberately faulty upgrade start from receipts actually issued by a first version.](assets/table05_score_sweep.jpg)

*Table 5. Set B, post hoc replay of all 101 permitted scores. Two independently generated upgrades and one deliberately faulty upgrade start from receipts actually issued by a first version.*

Both model-built upgrades preserved every historical receipt and row and answered every new request correctly. The faulty upgrade also answered every new request correctly, and rewrote every historical record: ten labels changed, at scores 60 to 69, and the other 91 kept their label while their policy version changed. The scores are input coverage for one product change, not independent builds or users.

**Release, recovery and retirement were exercised with fixtures.** A local version selector held the faulty candidate after failed tests, held the correct candidate when its approval named a different artifact, and activated it when the approval matched. The service then returned the original receipt for an old request and a new decision for a new one. A set of 19 product-policy scenarios, covering release, a data destination, expansion and retirement, produced the specified decisions, including refusals. Two further operating checks exposed the rollback and retirement corner cases described above. Approvals, identities, audience data and calendar time were fixtures; the database and the version switching were real.

### What the two sets show together

The sets agree on the central point. Agents implemented preservation obligations correctly when those obligations were written down: two of two upgrades in Set B, and in Set A ten of ten changes made with a preservation contract and nine of ten classified suites. The ten changes made without the contract also kept the records, so Set A cannot say that writing the obligation down was necessary there. When the obligations were not classified, the agents in Set A protected the current behavior, defects included. Set B shows the other side of the same coin: a plausible faulty upgrade is invisible to checks of the new feature and to label-only comparisons, and visible to assertions on the complete historical record. Together they support the refined thesis: the preservation contract, and the checks that make it able to fail, carry much of the weight.

Neither set shows that the full lifecycle works better than a competent team’s existing process. No experiment involved real customers, real obligations discovered by a team, real approvals, production releases or measured cost and reviewer effort. Both sets were designed by people close to the proposal, used one model family each and invented their data. With zero failures in ten comparable runs, the one-sided 95% upper bound on a failure rate is still 26%; for thirty runs it is 9.5%.

![Claims of the thesis against the observations of both sets. Supported means supported in these small, synthetic cases, not established in general.](assets/table06_claims.jpg)

*Table 6. Claims of the thesis against the observations of both sets. Supported means supported in these small, synthetic cases, not established in general.*

## Regulation becomes part of the product brief

Regulatory work begins by identifying which requirements apply to which entity, service, activity and processing operation. A list of laws attached to a release does not provide that mapping. The lifecycle keeps an obligations register: each entry identifies the authoritative source, applicable version and date, approved interpretation, accountable owner, affected assets, required evidence and reassessment conditions. Agents can find candidate sources, compare revisions and draft mappings. The relevant functions establish applicability and approve the interpretation.

EU financial infrastructure provides concrete examples. DORA, the Digital Operational Resilience Act, requires information and communication technology (ICT) risk governance, documented dependencies and resilience testing. Article 8 requires entities other than microenterprises to assess risk upon major changes and includes specific duties for defined legacy ICT systems. Article 25(2) requires central securities depositories (CSDs) and central counterparties (CCPs) to perform vulnerability assessments before the deployments or redeployments within its scope. DORA’s legal definition of a legacy ICT system is narrower than all brownfield software. [\[8\]](https://eur-lex.europa.eu/eli/reg/2022/2554/oj)

The detailed ICT rules in Delegated Regulation 2024/1774 cover project management, development, maintenance and change control. Article 17 requires independence between the functions approving changes and those requesting or implementing them, transition planning, fallback responsibilities and safeguards for emergency changes; its paragraph 2 requires stringent testing under simulated stressed conditions after significant changes to CSD and CCP systems. Article 16 addresses approval of development requirements, particularly security requirements, and proportionate testing and approval before ICT systems are used, so a product does not need a legacy predecessor for these rules to matter. [\[9\]](https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj) Supplier decisions can arise during discovery: DORA Article 28(4) requires assessments before entering an ICT-services contractual arrangement, including relevant risks and provider suitability. [\[8\]](https://eur-lex.europa.eu/eli/reg/2022/2554/oj)

Where personal data are processed, the General Data Protection Regulation (GDPR) requires data protection by design and appropriate security, and a prior impact assessment when processing is likely to create high risk to people. Development prompts, test data and telemetry belong in that assessment when they contain personal data. [\[10\]](https://eur-lex.europa.eu/eli/reg/2016/679/oj) The AI Act adds another applicability question: which AI system is used, for what intended purpose and in which organizational role. The development assistant and any AI in the resulting product need separate assessment. [\[11\]](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) Binding duties, adopted standards and optional guidance must remain distinguishable, and an internal risk decision cannot waive a legal duty.

## Secure the product and the system that changes it

There are two connected security subjects. The first is the product: its information, users, permissions, availability, audit trail and recovery behavior. The second is the AI development system: the models, context, tools, credentials and execution environments allowed to produce changes. An apparently secure feature can be developed through an unsafe process. Repository instructions may be malicious, a tool response may try to redirect the agent, a dependency or skill may request unnecessary access, and a privileged agent may be able to modify the pipeline that is supposed to verify its output. Jim Gumbley and Lilly Ryan’s *Coding Assistants Threaten the Software Supply Chain* examines this enlarged attack surface, including developer privileges, tool integrations and poisoned context. [\[12\]](https://martinfowler.com/articles/exploring-gen-ai/software-supply-chain-attack-surface.html)

![The product and the AI development system have related but distinct threats. Protected identities and decision rights separate production, verification and release.](assets/fig03_two_threat_models.jpg)

*Figure 7. The product and the AI development system have related but distinct threats. Protected identities and decision rights separate production, verification and release.*

The proposed arrangement gives the producing agent only the capabilities needed for the task. Data destinations and suppliers are approved for the intended use. Acceptance requirements and critical verification components are protected from silent producer edits. Production promotion uses separately governed authority. Restrictions are enforced through identity, filesystem, network and execution controls. In Set B, for example, the agents were asked to stay inside their workspace and the hidden tests were kept outside it, but nothing at the operating-system level separated the agents’ roles; that is a request, not an enforced boundary.

A prompt saying “do not disclose customer data” is useful guidance, but it does not demonstrate that disclosure is prevented. Test the boundary with an attempted prohibited action in a controlled environment. An agent choosing not to try and a runtime denying the attempt are different observations. Verification also needs independent expectations: another model session can help review a change, but shared assumptions or editable expected results can defeat that separation. Research on vulnerability-patching benchmarks distinguishes exploit suppression, regressions and developer-intent checks, and shows how evaluation conditions affect reported success. [\[13\]](https://arxiv.org/abs/2610.10150) The NIST Secure Software Development Framework provides compatible practices for requirements, development environments and security checks; the organization records when such guidance becomes an obligation. [\[14\]](https://csrc.nist.gov/pubs/sp/800/218/final) For greenfield work these boundaries are set before the first privileged agent run, because an empty repository still uses identities, package sources, build services and model providers.

## Where the proposal comes from

Louis Claxton’s *The AI-native SDLC playbook*, published by Anthropic, describes planning, design, building, testing, deployment and maintenance as connected, nonlinear activities, with reusable artifacts, evaluation, production feedback, human accountability, enterprise controls and integration with legacy tools and records. That is a useful foundation. The extension proposed here brings product investment, mandatory remediation, migration, adoption and retirement into the same decision system. The software development lifecycle (SDLC) sits inside this wider product lifecycle, whose success also depends on adoption, operating cost, customer trust and continuing commitments. [\[15\]](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)

A second debate concerns skills. Nick Babich’s provocatively titled *Anthropic Just Killed AI Agents* argues for reusable skills instead of repeatedly constructing specialized agents, while keeping a role for subagents when work benefits from delegation, isolation or parallel execution. [\[16\]](https://uxplanet.org/anthropic-just-killed-ai-agents-becf2631dce8) The paper *Do LLM-Generated Skills Make Better AI Data Scientists?*, by Wei-Jung Huang, is a useful counterweight: across 56 tasks and nine model configurations, its full generated skills reached a 67.5% pass rate against 68.3% without skills, with no reliable improvement. It used four generated skills as flat prompt prefixes for single-shot tasks, so its lesson is to measure benefit in the intended setting rather than to dismiss skills. [\[17\]](https://arxiv.org/abs/2607.07504) The essay *Unskilled Skills*, published under the byline “the watcher”, distinguishes instructions from tools and executable procedures and asks teams to measure correctness, consistency, safety, latency and cost. [\[18\]](https://medium.com/@mstyvola/unskilled-skills-52925a75eb3d) Together these sources suggest evaluating the complete setup: model, instructions, skills, context, tools, permissions and verification.

The Knowledge Atlas made the connections and objections inspectable. It connects the Bloomberg migration report to the Maker–Checker practice with an “illustrates” relationship, and the regression-test study to Regression Safety Net with a “cautions” relationship: the first provides a reported application of separate acceptance, the second challenges the assumption that generated tests necessarily protect justified behavior. Its greenfield route, from a first persistent reservation to compatible extension and cancellation, made the handover from creation to preservation visible. Its typed relationships distinguish a source that *illustrates* an application, one that *informs* a practice and one that *cautions* against an assumption, and its EU-adoption entry requires current verification of legal assertions. An editorial relationship is not an experiment, and an evaluated component is not a validated lifecycle. [\[1\]](https://popoloni.github.io) The Atlas also shaped Set B: its reviewed chapters link to practices that suggested planting a candidate that should fail, presenting a correct build with the wrong approval and opening the old database with the new code. [\[7\]](https://github.com/popoloni/articles/tree/main/Medium/261205_The_Product_Is_Already_Running/evidence)

## How the thesis could be proven wrong

A useful thesis says what would count against it. The experiments above test mechanisms; the decisive observations are still missing. Nobody has yet seen a team discover the right obligations for a real product, take a change from discovery to an observed customer outcome and a completed migration, and compare that with a competent team working its usual way.

**First, compare discovery.** Give two teams the same anonymized brief, records, consumer schedules and access to stakeholders. One uses its established process, the other this framework. Withhold a separately prepared inventory of material obligations, and have the service and control owners adjudicate disputed or newly found obligations without knowing which team found them where practical. Count substantiated obligations found, critical obligations missed, unnecessary blockers and reviewer minutes. Giving both teams a written preservation contract at the start would answer a different question, which is the one the experiments above answered.

**Then, compare execution and operation.** Use the same contracts, acceptance budget, permitted model and tools, release policy and hidden checks for both approaches, on paired comparable changes. Include at least one greenfield case that can be adopted or stopped and one brownfield case with consumer migration. Measure reviewer minutes and elapsed time per accepted change, missed unsafe promotions, unnecessary holds, preservation breaches per replayed historical record, recovery time, verified consumer migrations and customer understanding against a pre-change baseline. Include legitimate releases, so that a process which blocks everything is detected.

**Give the proposal a way to lose.** A material breach of an agreed obligation or an unsafe release is a failure for that change. If the established process discovers the same obligations, preserves them as well and produces the same customer outcome at lower review cost, the case for adoption loses support. If memory is tested, compare repeated runs with and without it on changes where earlier work contains knowledge that the current prompt does not, and include known accurate and inaccurate lessons.

**Size the study for the claim.** With zero failures in *n* independent comparable transitions, the one-sided 95% upper bound on the failure rate is 1 minus 0.05 raised to the power 1/*n*. It falls below 5% only at 59 transitions. A comparative study needs its size chosen from a meaningful difference, the baseline rate and the clustering by team or service. Two cases can show feasibility across both entry paths; they cannot establish a population rate or economic superiority.

## Conclusion: the refined thesis

Continuous Product Evolution makes five commitments. It starts from customer opportunities, binding obligations and continuity needs. It gives each change an intended outcome and a preservation contract. It requires proportionate evidence and legitimate authority at consequential boundaries. It follows the change into actual operation. It closes the transition through learning and deliberate retirement.

The experiments sharpen where the weight falls. Agents implemented the obligations they were given, and they froze defects when nobody had decided which behaviors were obligations. A plausible faulty upgrade passed every check of the new feature and failed the one assertion about history. Rollback and retirement raised questions the engineering checks did not ask. The mechanics of an authorized transition can be built and exercised today. Whether they make product development better, for real customers and at acceptable cost, remains a question for the field.

**An AI-native PDLC should be judged by the product changes it can complete responsibly: changes that create or preserve value, meet applicable obligations and remain understandable after they reach the world. Its first job is to decide, with authority, what the product has already promised.**

### A hands-on companion for both paths

Readers who want to practise these engineering decisions can continue with my book, *Engineering Software with Agentic AI: Reliable Change with Coding Agents* (ESA). Its [practical companion](https://popoloni.github.io/esa_ai/missions/index.html) offers two continuous routes: a greenfield reservation service, from its first persistent record through rules, cancellation, integration and diagnosis; and a brownfield Treasury system, covering bounded repairs, provider work, policy changes and recovery. Both routes retain the candidate and its evidence as the system evolves. The book is available on [Amazon](https://www.amazon.com/dp/B0HSPH86CG). [\[19\]](https://www.amazon.com/dp/B0HSPH86CG)

## References and further reading

The sources below serve different purposes: empirical studies, practitioner arguments, technical patterns, legal requirements and a curated knowledge graph. They support parts of the reasoning; they do not collectively certify the proposed lifecycle. Sources and statutory passages were checked on 5 December 2026.

1. Enrico Papalini. [Knowledge Atlas](https://popoloni.github.io). Release 13.7.1, graph snapshot, 1 December 2026. *Research and practice knowledge graph.*

2. Mohammadali Charoosaei, Cedric Richter and Mike Papadakis. [On the Risks of using LLM-Generated Tests for Regression Testing](https://arxiv.org/html/2610.11835v1). arXiv:2610.11835v1, 8 October 2026. *Empirical paper.*

3. Danilo Sato. [Parallel Change](https://www.martinfowler.com/bliki/ParallelChange.html). martinfowler.com, 13 May 2014. *Technical pattern description.*

4. Mario Corchero, David Williams, Laszlo Kiss Kollar, Haowen Liu, Shivam Bairoliya, Gala Malbasic, Serkan Kirbas and Federica Sarro. [Hybrid LLM-Deterministic Pipelines for Enterprise-Scale Code Migration at Bloomberg](https://arxiv.org/abs/2611.05457). arXiv:2611.05457, 4 November 2026. *Industrial experience report.*

5. Enrico Papalini. [Two pre-registered examples for The Product Is Already Running](https://github.com/popoloni/articles/tree/main/Medium/261205_The_Product_Is_Already_Running/examples). Companion folder examples/ of this article package (code, judges, pre-registration, 60 Haiku session transcripts), 5 December 2026. *Companion code and data.*

6. Enrico Papalini. [Three-loop controller (3-loop, version 2.0.0)](https://github.com/popoloni/loopeng4aiagents/tree/0ec39793ebc6708b84cb9eafad2da16ce7195e87/3-loop). popoloni/loopeng4aiagents, commit 0ec3979, December 2026. *Open-source controller used in Set B.*

7. Independent evaluation process. [Eligibility pilot: live three-loop run and thesis assessment](https://github.com/popoloni/articles/tree/main/Medium/261205_The_Product_Is_Already_Running/evidence). Companion folder evidence/ of this article package (specification, code, prompts, worker replies, memory stores, score replay, operating checks), 4 December 2026. *Companion code and data.*

8. European Parliament and Council. [Regulation (EU) 2022/2554 on digital operational resilience for the financial sector](https://eur-lex.europa.eu/eli/reg/2022/2554/oj). Official Journal of the European Union, 2022. *Binding legislation within its scope.*

9. European Commission. [Commission Delegated Regulation (EU) 2024/1774 on ICT risk management tools, methods, processes and policies](https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj). Official Journal of the European Union, 2024. *Binding regulatory technical standards within their scope.*

10. European Parliament and Council. [Regulation (EU) 2016/679: General Data Protection Regulation](https://eur-lex.europa.eu/eli/reg/2016/679/oj). Official Journal of the European Union, 2016. *Binding legislation within its scope.*

11. European Commission. [AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai). Shaping Europe's digital future, Accessed 3 December 2026. *Official regulatory overview.*

12. Jim Gumbley and Lilly Ryan. [Coding Assistants Threaten the Software Supply Chain](https://martinfowler.com/articles/exploring-gen-ai/software-supply-chain-attack-surface.html). martinfowler.com, 2025. *Practitioner security analysis.*

13. Dang K Le, Wenxuan Shi and Xinyu Xing. [On the Reliability of LLM-Based Vulnerability Patching Benchmarks](https://arxiv.org/abs/2610.10150). arXiv:2610.10150, 7 October 2026. *Empirical methodology paper.*

14. Murugiah Souppaya, Karen Scarfone and Donna Dodson. [Secure Software Development Framework (SSDF) Version 1.1: Recommendations for Mitigating the Risk of Software Vulnerabilities](https://csrc.nist.gov/pubs/sp/800/218/final). NIST SP 800-218, February 2022. *Secure-development guidance.*

15. Louis Claxton. [The AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook). Anthropic, 21 August 2026. *Vendor practitioner playbook.*

16. Nick Babich. [Anthropic Just Killed AI Agents](https://uxplanet.org/anthropic-just-killed-ai-agents-becf2631dce8). UX Planet, 2026. *Practitioner commentary.*

17. Wei-Jung Huang. [Do LLM-Generated Skills Make Better AI Data Scientists? A Component Ablation Across Data-Science Workflows](https://arxiv.org/abs/2607.07504). arXiv:2607.07504v1, 8 July 2026. *Empirical paper.*

18. the watcher (@mstyvola). [Unskilled Skills](https://medium.com/@mstyvola/unskilled-skills-52925a75eb3d). Medium, 24 April 2026. *Practitioner commentary.*

19. Enrico Papalini. [Engineering Software with Agentic AI: Reliable Change with Coding Agents](https://www.amazon.com/dp/B0HSPH86CG). First edition, independently published, 2026. *Practical engineering book with greenfield and brownfield exercises.*


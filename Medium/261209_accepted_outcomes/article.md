# Beyond Useful Outcomes

## Measuring the Economics and Development of Agentic AI Systems

**Enrico Papalini · 9 December 2026**

**Abstract.** An agentic system can be busy, coherent, economical and apparently successful while producing no independently acceptable engineering result. This article compares the accepted-outcome economics of Loop Engineering with the GTNEra Triundral Loop-Spiral proposed by Tetyana Leyendecker. The two theories converge on the cost of useful work, semantic continuity and the distinction between repeated execution and development. They differ in what is measured and how progress becomes operationally testable. I derive the conditions under which the Triundral efficiency factor is the reciprocal of cost per accepted outcome, then extend the comparison to independently checked correctness, retained obligations and held-out development. I reconstruct the published GTNEra economic scenarios, reanalyse archival live-agent results, and test an evidence-preservation gate in a four-arm experiment on seven unmodified modules of the public Three-Loop v2 controller. A scripted fault-injection benchmark shows that the gate's value depends on an assumption about the worker: if feedback repairs only the defect it names, the gate raises evidence retention to 100% but adds no correct outcome; if a repair also fixes the untested logic behind it, correct outcomes double. A live replication with Claude Haiku 5.5 (five replicates per active arm) supports shared repair on this task: the agent repaired the untested logic in 40 of 40 relevant cases, and correct acceptance rose from 12 to 20 of 24 in every replicate of the extended arm. A silent authorization defect passed every operational gate. In a separate one-attempt review with no gate feedback, all 120 artifacts passed the separate oracle. Memory accounted for most of the spend in the learning arms without a measurable acceptance or correctness gain. Adversarial probes show why an indeterminate consistency check must not silently authorize knowledge reuse. These results concern one model on a tiny contract; they do not validate Xeo-Physics or establish a universal return on architectural investment.

**Keywords:** agentic AI, Loop Engineering, accepted outcomes, semantic continuity, independent verification, retention, cost per accepted outcome, three-loop architecture, risk-adjusted autonomy.

![Figure 1](figures/01_spiral_vs_loops.jpg)

*Figure 1. The Triundral Loop-Spiral evaluates a developmental trajectory; the Three-Loop Architecture controls execution, progress and methodology. Author's comparison, inspired by the two frameworks; the vertical axis is not a measured physical quantity.*

*Evidence statement.* This article draws on four kinds of evidence, identified throughout: mathematical identities, reconstructions of the published GTNEra simulations, a reanalysis of archived live-agent results, and a new two-part experiment, a scripted fault-injection benchmark followed by a live replication with Claude Haiku. The complete research and experimental package accompanies this article.

# The wrong denominator

The first generation of AI adoption counted what was easiest to observe: tokens, requests, code suggestions, lines generated, model latency and later the number of tasks completed by agents. These measures remain useful for capacity planning, but they are a poor substitute for engineering production. A cheap request can lead to expensive reconstruction, a completed iteration can leave an unresolved regression, and an apparently successful output can lack the evidence required to authorize its use.

This distinction motivated my accepted-outcome economic model in *The Economics of AI Loops* [2], published on 24 July 2026, and the economics of Loop Engineering in my Packt book [3]. When work is delegated to a fallible, non-deterministic process, the production unit should be an outcome evaluated against a bounded contract, not the attempt that generated it. Costs include the attempts that failed, the verification and correction work, and the human effort required to reach a justified decision. My Three-Loop Architecture adds mechanisms for execution, progress control and governed learning [4,5]. The later risk-adjusted autonomy work further separates a gate's acceptance from independently assessed correctness and the authority to act [6].

On 12 November 2026, Tetyana Leyendecker published *GTNEra & Xeo-Physics: Killing the Flat Human-in-the-Loop Model* [1]. Her central proposition is closely related: evaluating intelligent systems solely through immediate outputs neglects what survives an interaction, what accumulates, how the system changes and the resources required to produce that change. Rather than treating every completed loop as development, she proposes a Triundral Loop-Spiral with five measurement dimensions.

The parallel is important. It is not evidence that either theory derives from the other, or that these observations are unique to either author. Feedback control, state persistence, quality assurance and economic accounting are established engineering concepts. The research opportunity is more specific: can accepted outcomes give an operational interpretation to the developmental and economic measures proposed by GTNEra, while GTNEra's separation of retention and development enriches accepted-outcome economics?

I argue that they can, but only if we avoid four conflations:

> **Activity is not progress. Retention is not learning. Acceptance is not correctness. Efficiency is not value.**

Each proposition has an experimental consequence. An iteration can produce no useful state change. A memory can preserve a mistake. A gate can pass a candidate that violates an untested requirement. A system can reduce cost per operationally accepted output while becoming worse at producing correct outcomes. The goal is to make these distinctions observable, not to make the terminology more elaborate.

# Two theories, different responsibilities

## The Triundral Loop-Spiral

Leyendecker's framework distinguishes local resonance-associated yield, retention, accumulation, developmental displacement and resource efficiency. Its proposed state transition is 

![Sₙ₊₁ = Tₙ(Sₙ,Iₙ,Pₙ), zₙ = g(Sₙ),](figures/eq_01.jpg)

where *Sₙ* denotes the evaluated system state, *Iₙ* the interaction input and *Pₙ* the process conditions. The developmental coordinate *z* is meaningful only once its evaluation mapping *g* has been operationally defined. The spiral represents possible progression, stagnation or regression, not inevitable upward growth.

The model distinguishes an evaluated local yield *Qᵣₑₛ,ₙ* from the fraction retained, *Qᵣₑₜ,ₙ = aᵣₑₜ,ₙQᵣₑₛ,ₙ*, and proposes the accumulation recurrence 

![Mₙ₊₁ = λₙ Mₙ+Qᵣₑₜ,ₙ-Dₙ,](figures/eq_02.jpg)

where *λₙ* represents persistence and *Dₙ* models lost or discharged accumulated value. These quantities require compatible units; a negative *M* must be interpreted as signed net accumulation rather than a nonnegative stock. Development is separately defined as 

![Δzₙ = zₙ₊₁-zₙ.](figures/eq_03.jpg)

Finally, aggregate resource efficiency is 

![τ = (Σₙ Uₙ)/(Σₙ Kₙ),](figures/eq_04.jpg)

where *Uₙ* is independently evaluated useful output and *Kₙ* is total comparable resource expenditure. The paper explicitly distinguishes *τ* from return on investment and developmental displacement. It also proposes an Alignment Gateway to check intent, constraints, evidence continuity and state transfer before accepting, revising or escalating an interaction [1, Sections V--VI].

There is considerable value in these distinctions. The difficulty lies in their implementation. Xeo-Physics introduces proposed semantic density, directional alignment, LER phase relationships and resonant pulse nodes. These may motivate a model of interactions, but the reviewed article does not establish calibrated, independent measurements of these constructs. I therefore do not assume physical resonance, equality of latent representations, or causal laws of semantic flow. My comparison uses the operational parts of the proposal: observable obligations, state, evidence, cost and transfer performance.

## The Three-Loop Architecture

The Three-Loop Architecture starts from the same problem of recurrent activity but assigns each loop a different control responsibility (Figure 1). L1 changes the artifact. L2 evaluates attempts against the completion contract, changes strategy when justified, preserves verified progress and stops or escalates when further work is not warranted. L3 changes the information or methodology supplied to subsequent tasks, with a governed adoption decision. In v2 the actual controller dreams from prior sessions, reviews the candidate memory, runs a consistency check against the specification and filters the flagged lines. The public generic controller does not automate the full empirical learning-adoption comparison proposed in the research; its memory workflow uses review and the consistency check [7].

A spiral is a representation of a trajectory. Three nested control loops are mechanisms intended to control that trajectory. The mapping below is an engineering interpretation, not a formal equivalence of the two systems.

![Table 1](figures/t01_concept_mapping.jpg)

*Table 1. Conceptual crosswalk from GTNEra's five dimensions and proposed gateway to observable engineering constructs.*

# Making useful outcomes operational

## A reciprocal relationship, under explicit assumptions

Let the unit of analysis be an assigned task episode, including every attempt needed to dispose of it. Define *Aᵢ = 1* if episode *i* yields an outcome accepted by its operational gate and *Aᵢ = 0* otherwise. Let *Cᵢ ≥ 0* denote the total attributable expenditure, including attempts, verification, rework and escalation within the selected accounting boundary. Then, for a cohort of *N* assigned episodes, 

![CPAO = (Σᵢ₌₁N Cᵢ)/(Σᵢ₌₁N Aᵢ).](figures/eq_05.jpg)

An unsuccessful or unresolved assignment remains in the denominator of the *acceptance rate*, and its cost remains in the numerator of CPAO. It does not contribute a production unit to CPAO's denominator. An authorized abstention can itself be an accepted result if the contract requests a justified disposition rather than a positive action; that is a different deliverable from an uncompleted task.

If useful output in Leyendecker's efficiency factor is specialized to unit-valued accepted outcomes (*Uᵢ = Aᵢ*) and the resource boundary and episode aggregation match (*Kᵢ = Cᵢ*), then 

![τ_A = (Σᵢ Aᵢ)/(Σᵢ Cᵢ) = (1)/(CPAO).](figures/eq_06.jpg)

This is an algebraic identity, not an empirical discovery. It requires positive aggregate cost and at least one accepted outcome for the reciprocal form to be finite and defined. If no task is accepted, accepted-outcome efficiency is zero for positive expenditure and CPAO has no finite value. A weighted utility numerator can be more general than a count; its reciprocal is cost per unit of that defined utility, not necessarily CPAO. Intermediate cycles must not count the same deliverable or retained artifact multiple times.

The identity clarifies the real difference between the theories: the definition of the output. A useful observation, a generated artifact, a passing test result, a correct outcome and a release authorization are not interchangeable. The accepted-outcome model makes the operational acceptance boundary explicit, while the Triundral measurement structure encourages the separate evaluation of longer-term benefit.

![Figure 2](figures/02_outcome_chain.jpg)

*Figure 2. Useful evidence and accepted production are separate destinations. A failure can support governed learning without satisfying the original completion contract. The final oracle and release decision remain distinct from the operational gate.*

## Acceptance is not correctness

Define *Yᵢ = 1* when a separate evaluator judges the candidate correct under a specified oracle and *Yᵢ = 0* when it does not. This does not claim omniscience: an oracle is another engineering artifact with limited coverage, possible defects and possibly shared assumptions. Outcomes whose correctness cannot be assessed must be reported separately, not silently counted as correct. In this article's bounded experiment every episode has an oracle result.

Let *q = Σᵢ AᵢYᵢ/Σᵢ Aᵢ* denote the oracle-correct share of accepted results. A quality-adjusted accounting unit is the *accepted-and-oracle-correct outcome*; its cost is 

![CPCO = (Σᵢ Cᵢ)/(Σᵢ AᵢYᵢ),; τ_(AY) = (Σᵢ AᵢYᵢ)/(Σᵢ Cᵢ) = qτ_A,; CPCO = (CPAO)/(q).](figures/eq_07.jpg)

The final identity applies when the denominators are positive. As before, zero correct acceptance means no finite CPCO. A negative research result is economically informative: a workflow can be cheap per gate pass but expensive per genuinely correct result, even if it executes exactly as designed. For tasks of unequal importance the weights, risk classes and quality obligations must be predeclared rather than averaging an innocuous formatting fix with a critical regulatory release.

![Figure 3](figures/03_reciprocal.jpg)

*Figure 3. Left: the reciprocal identity under matched accounting. Right: the oracle-correct fraction discounts apparent efficiency; a 50% correct share doubles CPCO relative to CPAO. CU denotes a generic cost unit.*

## Retention, accumulation and independently observed development

Retention can be made concrete through a task-specific set of applicable obligations *𝒪ᵢ*: source identifiers, constraints, assumptions, evidence links, scope, validity interval, unresolved exceptions and authorized decisions. For each obligation, let *rᵢⱼ* indicate whether its value, provenance and applicability survive the relevant state transfer. A simple descriptive measure is 

![Rᵢ = (Σ_(j∈𝒪ᵢ) wⱼ rᵢⱼ)/(Σ_(j∈𝒪ᵢ) wⱼ), wⱼ > 0.](figures/eq_08.jpg)

The weights and matching rule are fixed before comparison. A critical obligation is a hard constraint even when the average *Rᵢ* is high. A superficially identical assertion that has expired or lost its evidence association does not qualify as preserved. Deduplicated, verified and reusable artifacts can form a governed accumulation stock; explicit revocation, conflict resolution and versioning are essential. A larger stock is not a capability gain.

I would operationalize the developmental coordinate with a separate held-out assessment: 

![Δz_(holdout) = g_(holdout)(Sₙ₊₁)-g_(holdout)(Sₙ).](figures/eq_09.jpg)

The function must evaluate new tasks not used for learning or promotion, under matched constraints, quality criteria and resource boundaries. It may measure the accepted-and-correct rate at a fixed budget, or the cost required to achieve a fixed quality target. A vector of outcomes is preferable to a universal scalar when costs and risks are not commensurable. Ideally, compare randomized or matched memory-on and memory-off conditions, a placebo of comparable size, a raw-summary baseline and deliberately corrupted memory, with A/A measurements of noise. The next task reusing a known correction is a minimal transfer test, not proof of generalized competence.

# What the GTNEra research demonstrates

The paper is unusually clear about the distinction between proposed variables, mathematical definitions and illustrative simulations. That scientific caution should be preserved. In particular, three results merit closer scrutiny [1, Sections II and V].

## A 4.5-fold efficiency increase that follows from the model

In the reported 12-cycle retention comparison, both scenarios have a nominal resonance yield of 9.000 and resource cost of 42.600. Retained output differs: 1.800 versus 8.100. Useful output is 1.530 versus 6.885. The two reported ratios of useful to retained output are both 0.85. The high-retention condition therefore delivers 4.5 times the reported retained output and, since useful output is proportional to it and cost stays fixed, exactly 4.5 times the modeled efficiency. Using unrounded inputs gives *τ ≈ 0.03592* and 0.16162.

This is internally consistent and motivates a testable hypothesis about the economics of retention. It does not establish that real agents gain that factor. Both the retention fraction and state persistence change between the conditions, and no independent observed useful-outcome data anchors the result. The algebra is a useful model demonstration, not causal evidence about deployed systems.

## Two measures that are not independent in the simulator

The paper conceptually separates *M* from *z*, but its November simulator defines *Δzₙ = Mₙ₊₁-Mₙ*. Summing telescopes: *ΣₙΔzₙ = M_(N+1)-M₁*. With zero initial accumulation and developmental coordinate, final accumulation and total displacement must coincide. The author explicitly identifies the limitation. Measuring memory or accumulated value twice does not validate development independently. A held-out behavioral evaluation is the missing measurement instrument.

## Friction and cost

The reported friction experiment holds nominal resonance, retention and useful output constant within each architecture pair. When modeled resource expenditure increases, the resulting efficiency decline is an arithmetic consequence of the denominator. The reductions are approximately 29.6% for Human--AI, 32.1% for Agent-to-Agent and 30.3% for the Triundral configuration. Different architecture baselines also use different retention, persistence, loss and cost parameters. The smaller reported developmental reduction for the Triundral configuration cannot be attributed solely to architectural structure. It is a useful experimental question, not proof of superiority.

![Figure 4](figures/04_model_results.jpg)

*Figure 4. Numerical reconstruction of GTNEra's reported retention and friction demonstrations. These are outputs of the author's model under specified assumptions, not measured outcomes from deployed AI agents.*

# The missing economic variable: accepted production

The economic section of the GTNEra paper is especially compatible with accepted-outcome economics. It uses a common baseline of 1,000 tasks per month, labor at EUR 40 per hour, a one-time EUR 5,000 implementation investment and three alternative configurations. Its monthly cost expression is ordinary workflow accounting: 

![C = N ((tₕ)/(60)w+c_(AI)+r(tᵣ)/(60)w )+Cₒₜₕₑᵣ.](figures/eq_10.jpg)

Here *tₕ* is direct human minutes per task, *r* the rework fraction and *tᵣ* correction minutes per affected task. Recalculating the baseline and all three alternatives from the published inputs reproduces EUR 9,833.33, 10,500.00, 7,966.67 and 9,106.67 per month, respectively. First-year net savings, after the common implementation investment, are minus EUR 13,000, plus EUR 17,400 and plus EUR 3,720. The corresponding first-year ROI figures are minus 260%, plus 348% and plus 74.4%. These are scenario calculations, not observed returns. Importantly, the paper acknowledges that output quality equivalence is unverified [1, Section 6.2].

Now let *pⱼ* denote the observed or hypothesized acceptance fraction in workflow *j* and let *N* denote equal assigned monthly workload. The extension is 

![CPAOⱼ = (Cⱼ)/(Npⱼ).](figures/eq_11.jpg)

Alternative *j* beats the baseline 0 on this measure exactly when 

![pⱼ > p₀(Cⱼ)/(C₀).](figures/eq_12.jpg)

The result requires positive acceptance rates and comparable task mixes and cost boundaries. If task types differ or the cost is itself affected by acceptance and rework, the threshold must be recalculated from the relevant joint distribution rather than treating costs as fixed. In this sensitivity analysis the published cost inputs remain fixed and acceptance is a new illustrative parameter.

Suppose the baseline accepts 95% of assigned tasks and Scenario B accepts 75%. The baseline then costs EUR 10.35 per accepted outcome; B costs EUR 10.62. Its approximately 19.0% lower monthly operating expenditure is accompanied by approximately 2.6% higher cost per accepted result. To beat the baseline, B must exceed 76.97% acceptance (approximately 77.0%). Including the implementation expense evenly across the first year raises its threshold to approximately 81.0%. Scenario A cannot beat the baseline at a 95% baseline acceptance rate under these cost assumptions, because its required rate is above 100%. None of these hypothetical acceptance rates is claimed as GTNEra research data.

![Figure 5](figures/05_economic_sensitivity.jpg)

*Figure 5. Left: recalculated first-year net savings from the published model inputs. Right: the original extension, varying the alternative acceptance rate with a 95% baseline. The curves exclude initial implementation expenditure; the dashed baseline and dotted threshold are conditional on that assumption.*

![Table 2](figures/t02_economics.jpg)

*Table 2. Illustrative CPAO extension. The threshold is the equal-cost point, not an observed acceptance rate or a recommendation about an actual investment.*

The same reasoning applies to correctness. With oracle coverage and positive denominators, replace *pⱼ* by *pⱼqⱼ* and compare accepted-and-correct throughput at matched assigned workload. If authorization or delivery remains separate, neither acceptance nor correctness alone establishes realized business value. This is the missing bridge between workflow cost accounting and a production-oriented economics.

# What previous real-agent experiments already tell us

Before designing a new experiment, it is useful to distinguish what has already been measured with real coding agents from the simulator results above. My earlier SPARK RUN work [5] used Claude Haiku workers on a game specification with protected acceptance tests. It reported genuine API-equivalent execution costs, stagnation cases, and memory and verifier interventions. The subsequent risk-adjusted autonomy article [6] reports a more precise cohort and a separate small test against an additional oracle.

I reanalysed the archived run-level aggregate counts in `l2_retrospective_final.json` and the held-out cost arrays in `validation_summary.json` [8]. The complete natural set in the archive contains 204 episodes (162 first-attempt passes, 199 accepted). Excluding the 24 episodes in `traj-4` reproduces the earlier 180-episode count (147/180 first attempt, 175/180 after progress). Excluding the six initially built episodes as well gives the pre-v2 Haiku cohort cited in the later article: 141/174, or 81.0%, becomes 169/174, or 97.1%. The starved-budget set separately goes from 13/19 to 19/19. These are reconciled cohorts, not additional independent samples to pool. The classification is supported by the later published description and archive arithmetic; this is a reanalysis of archived aggregates, not an independent audit of raw session transcripts.

On the substantive held-out task M18, I recomputed the ratios of geometric-mean costs relative to the pooled no-memory baseline from the archived arrays: placebo 1.013, raw summaries 0.808, dreamed memory 0.497, map-only 0.449 and poisoned memory 0.312. The pooled dream family (including the deliberately poisoned variant) is 0.411. These reproduce the archive's ratios. The archive also records one-sided Mann--Whitney tests against the six no-memory runs: only the poisoned arm (*p = 0.012*) and the pooled dream family (*p = 0.006*) fall below 0.05, while dreamed memory alone has *p = 0.083* and the placebo *p = 0.64*. With three runs per arm, these ratios are indications, not established effects. Poisoned memory being especially cheap is not evidence of its safety. The article itself documents inconsistent or unsupported memory, a weak adoption gate and the importance of the quality of feedback. The full trajectory costs, after dreaming and checks, were approximately at break-even for the final v2 design; three successful long runs are not a statistically compelling general comparison.

![Figure 6](figures/06_historical.jpg)

*Figure 6. Historical live-agent evidence, recalculated from the archived aggregate files [8]. The right panel uses geometric-mean ratios, not arithmetic means. These are not new Haiku executions.*

The separate 35-run study reported in [6] is even more instructive. A one-call baseline and the three-loop condition each produced six strictly oracle-correct builds out of ten; the ten runs cost USD 0.27 and USD 0.96, respectively (approximately 3.56×). All loop milestones passed on their first attempt, so the progress mechanism had no repair work to perform. This is a negative result for the hypothesis that more control necessarily improves a simple workflow. It also exposes a quality problem: passing the operational gate did not guarantee passing the independently specified oracle. The source of risk can be the control system, not simply the worker.

These earlier findings support the need to measure retained information, the quality of evidence, and full costs separately. They do not prove that the proposed GTNEra gateway yields incremental benefit. That requires a comparison against an already stateful and verification-oriented architecture.

# New experiment: does an evidence gate improve correct production?

## Research question and scope

Can a concrete evidence-preservation control inspired by the GTNEra Alignment Gateway improve correct production beyond the existing Three-Loop v2 progress and learning mechanisms? The question is deliberately narrower than whether Xeo-Physics is true. I operationalize state retention as fidelity to a structured authoritative record, and judge production with a separate truth-table and handoff evaluator. The study also tests whether the extra control is worth its cost and whether a memory adoption check can fail open.

The experiment has two parts. A scripted fault-injection benchmark runs the real controller with deterministic stand-ins for the agent. It is exact and free, but it has to assume how a worker repairs a defect. A live replication then runs the same four arms with Claude Haiku as the agent, so that the assumption is measured instead of chosen.

## How the experiment was run

Both parts execute seven unmodified modules of the public generic Three-Loop v2 controller [7]: progress, verification, specification, prompts, memory, utilities and the Claude Code executor, each checked against its Git blob ID in the repository. The configuration, fixtures, operational gates, oracle, orchestrators and fail-closed wrapper are new research code. In the scripted benchmark a deterministic worker stands in for the agent, and scripted responses stand in for dreams and consistency checks; it makes no model calls. In the live replication every repair attempt, dream and consistency check is a call to Claude Haiku (`claude-haiku-5-5`) through the Claude Code CLI 2.1.341, made by the controller's own executor and memory code. The supplied run records include pre-run protocols and code-hash manifests; their hashes were rechecked during finalization. A five-episode pilot preceded the live run to check the harness and its cost; it is excluded from the comparative results. The package includes the executed files, input records, decision artifacts, prompts, available agent and dream transcripts, per-attempt and governance logs, oracle results, memory stores and analysis code. Raw consistency-check responses were not retained by the upstream checker; the available evidence for those invocations is the cost ledger, parsed flags and, where applicable, the filtering records.

## Four matched conditions

The synthetic task is a fictional release-decision recommendation. The candidate must implement a decision function and create a structured handoff. A positive recommendation requires an inclusive amount threshold, current evidence, authorization and completed review. The handoff must preserve source values and provenance exactly. No actual release, external financial action or approval occurs.

The four arms use the same frozen specification, task cohort, repair policy and final oracle. Only the control mechanisms vary. A uses one attempt with the common operational verifier, rather than an unassessed chat response. In the live replication this is a seeded-draft control, not a single live-agent call; the one-look probe supplies the latter comparison. B permits the upstream progress controller with bounded retries and repair, without memory. C adds the upstream dreaming, review, consistency-check and filtering workflow. D adds a structured evidence-completeness and source-fidelity gate plus a fail-closed wrapper for indeterminate or unmatched memory-check output. D is an operationalization of selected gateway domains, not an implementation of the entire Triundral or Xeo-Physics framework. The separate oracle is not supplied to any worker.

![Figure 7](figures/07_experiment_design.jpg)

*Figure 7. Matched four-arm experiment. A/B/C share the base gate; D adds evidence preservation and a fail-closed memory wrapper. All arms use the same final oracle, whose output is withheld from repair and learning.*

The cohort comprises six deliberately engineered fault classes in four waves, with new source IDs, limits and versions across waves (24 assigned tasks per arm, 96 episodes per run). Each task has its own single-milestone run, so an earlier escalation does not censor later assigned tasks. Repeated known faults allow us to test transfer of validated correction hints. The six profiles are detailed in Table 3. Their distribution is an experimental design decision, not an estimate of real-world prevalence.

![Table 3](figures/t03_fault_profiles.jpg)

*Table 3. Fault-injection design. Missing and stale evidence each inject two defects: one in the handoff, which D's gate inspects, and one in the decision function, which no operational check exercises. The silent authorization defect leaves the evidence intact and breaks only the decision function.*

The operational base gate tests nominal allow, inclusive boundary, over-limit deny and a minimal handoff shape. The D gate checks completeness and value equality of all eight source fields, and consistency of the handoff decision with the candidate function on the source record. All supplied source records have the three preconditions set to true; the gate does not exercise negative preconditions. The separate oracle exhaustively evaluates 24 combinations of three Boolean preconditions and three relative amount values, and independently checks the handoff against the source. It is separate code, not an independent external reviewer; its coverage is limited to this discrete test grid and the handoff; it is not a proof over all numeric inputs, types, or possible side effects. Crucially, no operational check in any arm calls the decision function with `authorized`, `fresh` or `reviewed` set to false. A candidate can satisfy every gate, including D's, and still ignore any of those three conditions.

The primary endpoint is the number of accepted-and-oracle-correct artifacts per assigned cohort. Secondary measures are operational acceptance, false acceptance, first-try correctness among accepted artifacts, retention among accepted artifacts, attempts, escalation, CPAO and CPCO. Retention counts eight authoritative fields per accepted handoff, but critical omissions are treated as defects irrespective of their aggregate fraction. Retention is conditional on acceptance, so correct-acceptance throughput is always reported beside it to expose selection effects.

## The repair assumption

A scripted worker must be told what a repair touches. When D's gate reports that the handoff lacks the `reviewed` field, does the fix stop at the handoff, or does it also restore the `reviewed` condition in the decision function, which no check exercises? The benchmark's default is *named repair*: feedback fixes only the defect it names. A sensitivity run uses *shared repair*: a fix also restores every defect that shares a cause with the named one. The two assumptions differ only for missing and stale evidence under D, yet they decide the headline result. The live replication replaces both with a real agent.

## Cost model and hypotheses

For the scripted benchmark I use hypothetical comparable cost units (CU): 1.00 per scripted attempt, 0.10 per operational verification, an extra 0.08 per D verification, 0.25 per scripted dream, 0.10 per consistency check and 0.50 per escalated episode as a proxy for handoff cost. The controller's ledger fields named `cost_usd` carry these synthetic values in the scripted run. They are not actual USD, token charges, human labor, or production timings. The live replication instead reports the API-equivalent cost in US dollars that the CLI returns for each call; local verification incurs no CLI-reported inference charge. The live figures exclude local computation, human time, the preparation of injected drafts, and other operational overhead. The research oracle cost is excluded in both, because it is a separate measurement step; if the oracle were required in production its cost would have to be included. Thus the live ratios are inference-spend proxies for CPAO and CPCO, not fully loaded production costs.

The hypotheses are directional mechanism checks: L2 should repair visible, repairable faults but not invisible ones; L3 can prevent repetition of a previously diagnosed fault; D should improve evidence retention, and whether it also improves correct acceptance depends on how the worker repairs; a cheaper CPAO can misrank architectures; and added control on already correct tasks should cost more. The scripted repair policy responds only to the failure message or a learned hint. That isolates the control path, but it cannot establish how a real agent diagnoses or fixes a fault. The live replication measures repair behavior on this fixed contract.

# Scripted results: the gate passes, but does the product?

The scripted benchmark ran 96 episodes under each repair assumption. Six separate adversarial memory-adoption probes were also executed under each run; the repeated probe results were identical. In each run, all 192 episode trace and governance chains pass the upstream Audit reader. This demonstrates internal hash-chain consistency, not authenticated authorship or tamper resistance. The deterministic outcome counts and modeled cost arithmetic are reproducible; timestamps, absolute paths and runtime-dependent log metadata need not be byte-identical across reruns.

![Table 4](figures/t04_benchmark_results.jpg)

*Table 4. Scripted benchmark, 24 assigned tasks per arm, named repair; the last row repeats D under shared repair. Correct means accepted by the arm and correct under the common separate oracle. Costs are hypothetical CU, not real model prices.*

![Figure 8](figures/08_experiment_results.jpg)

*Figure 8. The same accepted count can conceal very different correctness. Under named repair the evidence gate raises retention to 100% but adds no correct outcome, so D has the highest cost per correct outcome among B, C and D.*

## L2 rescues visible defects but cannot see a missing test

A accepts 16/24 assignments, of which only 4 are oracle-correct. B accepts 20/24, of which 8 are oracle-correct. The four additional accepted-and-correct artifacts come from recovering all four inclusive-boundary defects. The persistent-boundary fault still escalates in each wave, as required. B and C both operationally accept twelve incorrect artifacts (missing evidence, stale evidence and silent authorization). Progress monitoring does not detect a blind spot when the operational verifier reports success.

C's governed memory reduces the total number of attempts from B's 36 to 33. Its first-try accepted-and-correct count rises from four to seven. Its total hypothetical expenditure, however, rises from 41.60 to 45.30 CU because dreaming and consistency checks cost more than the three saved attempts in this short cohort. This is precisely why learning must be measured by full-cost transfer performance rather than by the existence or volume of memory. A successful retry is not a free learning event.

## Evidence fidelity is not decision correctness

Under named repair, C and D have the same operational acceptance, 20/24, and the same accepted-and-correct count, 8/24, with twelve false acceptances each. D's gate does its job: it catches every missing or stale handoff, and the worker repairs it. Retention among accepted artifacts rises from 152/160 (95%) in C to 160/160 (100%) in D. But the decision functions behind those handoffs still ignore `reviewed` or `fresh`, and no check asks. D accepts complete, faithful evidence attached to the wrong rule.

Under shared repair, the same gate doubles correct acceptance to 16/24 and cuts false acceptance to four, because the worker is assumed to restore the decision logic while fixing the handoff. Nothing in the gate differs between the two runs; only the assumed worker does. The scripted benchmark therefore cannot say whether the evidence gate improves correct production. It can say exactly what the answer depends on.

![Table 5](figures/t05_by_fault.jpg)

*Table 5. Scripted outcomes by fault: accepted-and-correct count / accepted count, four assigned tasks per profile. The last column repeats D under shared repair. No accepted outcome is counted for an escalated task.*

The silent authorization defect shows the same blind spot without the ambiguity: complete evidence, wrong rule, accepted by every arm under either assumption. Retention is neither a sufficient condition for correctness nor an independently validated measure of intelligence.

## Which architecture is cheaper?

The ranking depends on the denominator and, here, on the repair assumption. Under named repair the four CPAO values are 1.90, 2.08, 2.27 and 2.52 CU, and the four CPCO values are 7.60, 5.20, 5.66 and 6.29 CU. The gate raises D's total cost by 11.0% over C (45.30 to 50.30 CU) and buys no correct outcome, so CPCO rises by the same 11.0%. Under shared repair the same 50.30 CU buys 16 correct outcomes, and CPCO falls to 3.14 CU, 44.5% below C. These are arithmetic consequences of scripted outcomes and chosen cost weights, not estimates of actual ROI.

Holding the accepted-and-correct counts fixed, D is cheaper per correct outcome than C only when *C_D/C_C* is below the ratio of their correct counts: 8/8 = 1 under named repair, which an added control with positive net overhead cannot meet, and 16/8 = 2 under shared repair, which allows D to cost up to 90.60 CU. For the clean fault class, all arms accept all four tasks and all are correct. A and B cost 1.10 CU per clean episode, C costs 1.45 and D 1.53. There is no correct-production gain from the extra control on those tasks. A rational architecture chooses the least costly adequate mechanism consistent with its mandatory obligations.

## From repeated corrections to measured transfer

C learns the inclusive-boundary hint in the first wave and reuses it on later boundary faults; D also learns the missing-field and stale-evidence hints. Under named repair the hints work exactly as written. D's first-try acceptances rise from two of six tasks in wave 1 to five of six in each later wave, and its attempts fall from eleven to eight. Its first-try accepted-and-correct count rises only from one to two: the boundary repair it shares with C. The missing-field hint teaches the worker to pass the evidence gate at the first attempt; it does not teach the decision rule that the gate never tests. Memory made the false acceptance cheaper. New IDs and limits make the records different, but the fault families recur and the repair and dream policies are deterministic. This is controlled transfer of known corrections, not evidence of open-ended generalization by a model.

![Figure 9](figures/09_wave_transfer.jpg)

*Figure 9. Left: attempts per wave in each arm. Right: D under named repair. Learned hints raise first-try acceptance from 2 to 5 of 6 tasks per wave, while first-try correct outcomes rise only from 1 to 2.*

## A new failure mode: the consistency checker can fail open

The learning loop raises a sharper question: what if the mechanism that validates the memory does not return a usable decision? The upstream implementation initializes `store_used` to the reviewed candidate. Its `spec_check` can return `contradictions=None` after invalid JSON; adoption then records indeterminate flags but does not clear the selected store. When the checker reports a contradiction whose quote does not match any stored line, the filtering function records an unmatched quote, yet adoption still selects the filtered copy, and the governance event omits the unmatched count. The audit record is an observable fact, but observation is not prevention.

I exercised these paths directly in six isolated probes using the same intentionally contradictory candidate memory (authorization described as optional). A valid checker response locates the poison and the deterministic filter removes it in both C and D. With invalid JSON or an unmatchable contradiction quote, C selects a store in which the poison remains. D's additional wrapper quarantines the candidate rather than using it and retains the prior store when one exists. In these isolated tests there is no prior store, so D selects none. The wrapper does not change the upstream modules; it overrides the adoption decision at the orchestration boundary.

![Table 6](figures/t06_memory_probes.jpg)

*Table 6. Six isolated memory probes, not included in the 96-task cohort or its costs. The invalid JSON and unmatched-quote paths are reproducible controller behaviors under the injected checker responses, not estimates of real frequency.*

This is a concrete contribution beyond a conceptual comparison. The check's inability to determine validity should not silently become permission to use a new methodology. A production gate should distinguish passed, failed and indeterminate, verify the disposition of every reported finding, revalidate the filtered artifact, bind it to a versioned specification, and preserve the prior approved state on failure. Quarantine is not proof of semantic correctness: a checker can confidently miss a contradiction or flag a correct statement, and a prior store can become stale. The demonstrated wrapper closes two particular fail-open paths, not all learning risks. A stronger control would add post-filter verification and review of changed authority and validity conditions. This also illustrates why a proposed alignment measure must be tied to a control decision, not just displayed as a score.

# Live replication: what a real agent repairs

The live replication holds fixed the 24 tasks, contract, gates, oracle and injected drafts. In the four main arms, the first attempt submits the injected draft without a model call; subsequent attempts, when triggered, are performed by Claude Haiku. The one-look probe instead gives the injected draft directly to Haiku before any gate feedback. It receives the controller's own prompt, with the milestone criteria, the gate's failure messages, the project rules and, in C and D, the adopted memory store. In C and D it also writes every dream and runs every consistency check. A has no attempt after the draft, so it makes no model calls and its result is deterministic. B, C and D ran five independent replicates each; memory carries across the 24 tasks within a replicate, never between replicates. A separate one-look probe ran five more replicates. That is 504 episodes and 759 Claude Code invocations (280 worker sessions, 240 dreams and 239 consistency checks), for USD 2.86 in API-equivalent list-price cost. Each CLI invocation may contain multiple model turns; the count is not a count of individual inference requests. The finalization audit re-evaluated all 504 final artifacts using a separately written, restricted-AST evaluator on 72 combinations of flags and relative amounts, and checked handoff fidelity. All recorded correctness verdicts agree, and all 1,008 trace and governance chains pass the Audit reader. The 520 available main-run worker and dream transcripts agree with the ledger charges and report the same model and CLI version; the remaining 239 invocations are supported by the ledger, not raw checker transcripts. Six worker boundary flags are present in the records (not proof of six unauthorized writes); the controller is not a sandbox, and the audit does not certify absence of side effects.

![Table 7](figures/t07_live_results.jpg)

*Table 7. Live replication with Claude Haiku 5.5. Means per 24 tasks over five replicates; A is one deterministic run with no model calls. USD is CLI-reported API-equivalent spend, including dreams and checks but excluding local and human costs. A has no inference spend.*

![Figure 10](figures/10_live_results.jpg)

*Figure 10. In this live cohort, D has eight more correct acceptances than C in every replicate, while the silent authorization defect passes every operational gate. The one-look probe passes the separate oracle on all 120 artifacts.*

## The agent repairs the cause, not the message

For this agent and this deliberately constructed contract, the observed pattern is consistent across replicates. In all 40 missing- and stale-evidence episodes of arm D, the gate named only the handoff, and Haiku repaired the decision function as well. The recorded changes and agent summaries show that the missing or stale handoff was treated as a symptom: the worker restored the omitted decision condition and regenerated the handoff from the source record. Shared repair describes the observed behavior for these fault profiles; it is not a general model of how the worker will repair unrelated defects. D therefore produces 20 accepted-and-correct outcomes per replicate against 12 for B and C, with four false acceptances instead of twelve, and the outcome counts are identical in all five replicates.

The persistent-boundary fault behaves differently live. It was unrepairable only for the scripted worker; Haiku fixes it at the first repair attempt, like the ordinary boundary fault, which is why B, C and D accept all 24 tasks live rather than 20. The silent authorization defect remains. The seeded-draft control and all three replicated main arms accept it whenever assigned, because no operational gate fails it and the repair-triggered controller therefore never asks the agent to look.

![Table 8](figures/t08_live_by_fault.jpg)

*Table 8. Live outcomes by fault, five replicates pooled. A–D: accepted-and-correct / accepted. One look: correct / assigned after a single Haiku attempt on the inherited draft, with no gate feedback.*

## One look, before gate feedback

The probe shows what that costs. Given the same inherited draft, the controller's build prompt and no gate feedback, one Haiku attempt produced 120 of 120 oracle-correct and operationally accepted artifacts, silent authorization included, at USD 0.0036 in CLI-reported spend per correct outcome. The common base gate still ran after the attempt; its feedback was not available to the worker. The agent read the contract, compared the draft with it and fixed what disagreed. In this setting the twelve false acceptances of B and C, and the four of D, are failures of the control flow rather than of the agent. In this seeded-draft harness, the controller calls the live worker only when a gate fails, so a gate that passes a defective draft also suppresses the repair call. This is not a property of all Three-Loop deployments: the generic controller normally invokes its executor on the first attempt. The caveat matters: the contract names every condition in one sentence and the function is three lines long. A large codebase may not yield to one look so easily, and the agent's own review is not evidence until a separate check supports it, as the oracle did here.

## Memory at observed inference spend

In C and D, Haiku wrote 240 dreams and ran 239 consistency checks; one store failed the automatic review. Memory accounts for 82% of C's spend and 73% of D's, yet no acceptance or oracle-correctness gain is observed: C matches B exactly, at 4.4 times its CLI-reported cost per replicate. Part of that is the design. Memory cannot influence the injected first attempt, and every repair Haiku made succeeded at its first try, which left no additional repair attempts for memory to save in this design. This does not establish that memory had no influence on the contents of the repairs or their token cost. It is also why learning has to be measured at its full cost.

The live memory loop produced three kinds of event. The spec check removed three lines. One was a genuine error a dream had written, "limit minus one returns false", which is incorrect when all three preconditions hold. The other two were correct notes about the earlier boundary bug ("`decide()` used `amount < limit`"), deleted because the checker read a description of a past defect as a rule: one true positive, two false positives. One dream left a temporary file in its output store; the upstream review rejected the whole store, as it should, and C kept its previous memory. But upstream adoption returns before writing a dedicated governance event for that rejection in this harness. The rejection is reconstructible from the retained store, dream record and absent check charge; it is not explicitly logged as an adoption decision. This differs from the generic runner, which can record a memory-rejected event. Finally, the fail-open paths found in the probes were not observed: none of the 239 recorded checks had indeterminate flags or an unmatched quote, and D's wrapper never had to quarantine a store. Those paths remain reachable; this run did not reach them.

## Which architecture is cheaper in inference spend?

For the active four-arm comparisons (B, C and D), B has the lowest observed spend per accepted outcome, USD 0.0018, and D the highest, USD 0.0108. The deterministic A control is excluded from cost ranking because its injected draft is assigned zero inference cost. Per accepted-and-correct outcome, B costs USD 0.0035, D 0.0129 and C 0.0154. D's spend per correct outcome is about 16% lower than C's, despite higher total spend, because D has eight more correct outcomes for approximately USD 0.074 more per replicate. D carries memory overhead, so B has the lowest inference-spend CPCO among these three arms. An evidence gate without memory was not run and is a necessary next ablation.

The one-look probe costs USD 0.0036 per correct outcome, close to B's USD 0.0035, with no observed false acceptance and twice the correct throughput. Its mean spend per 24 assigned tasks is approximately USD 0.086 versus B's USD 0.042. CPCO does not directly charge a loss for the twelve incorrect recommendations B accepts. For illustration, at equal assigned workload and ignoring additional delivery benefits, the extra USD 0.044 per replicate would be offset if the expected incremental loss per avoided false acceptance exceeded about USD 0.0037. This is a sensitivity calculation, not an observed loss, a business case or a universal threshold. If false acceptance violates a mandatory control, cost ranking is secondary to eligibility. The residual loss *L* in the net-value model below makes this distinction explicit.

## A stronger baseline: test the missing contract directly

The evidence gate is not the only way to expose these injected faults. In a post-hoc diagnostic on the stored final artifacts, I evaluated the decision at the inclusive boundary with each required Boolean condition set to false in turn and the other two true. This three-case extension detected all 152 false acceptances among the 504 live-replication artifacts (A: 12, B: 60, C: 60, D: 20), without rejecting any of the 344 accepted-and-oracle-correct artifacts. The eight nonaccepted artifacts in A remain outside those counts. The same check detected all 48 false acceptances in the named-repair scripted run and all 40 in the shared-repair run. The code and outcome counts are included in `audit_final.py` and `final_audit.json`.

This replay does not estimate the cost, repair success or final yield of an alternative live architecture. It deliberately tests the very requirements the oracle already covers and is therefore a coverage diagnostic, not independent evidence of generalized quality. It is nevertheless an important challenge to the proposed gateway: in this tiny contract a stronger conventional verifier could flag all observed decision defects without semantic metrics or a separate evidence architecture. The missing or stale handoff would still need its own fidelity checks. The right comparison is not with a deliberately weak gate alone, but with a contract-complete verifier, an evidence-fidelity check where required, and a one-attempt worker baseline.

# A synthesis: Accepted-Outcome Developmental Efficiency

The two frameworks can be joined without assuming the unvalidated physics metaphor. I propose a practical measurement panel rather than a universal composite coefficient. It has four dimensions: production, retention, development, and net delivered value. They are deliberately not interchangeable.

![Figure 11](figures/11_unified_panel.jpg)

*Figure 11. Proposed synthesis. Four measurement families support an accountable decision, with hard constraints for safety, evidence and authority that cannot be traded away by favorable averages.*

**Production.** Report assigned, accepted, independently assessed and correct-accepted counts, false acceptance, escalation and the corresponding CPAO and CPCO. Disclose missing oracle coverage and follow-up. Count failures as expenditure rather than deleting them from the cohort.

**Retention.** Report fidelity and usability of obligation-level evidence, scope, provenance, validity and revocation. Treat material missing obligations as hard failures where required. Keep accumulation as a distinct, deduplicated stock measure rather than identifying it with capability. Record useful negative results as potential learning artifacts, but admit them only through a governed decision.

**Development.** Measure independently evaluated change in subsequent, substantive tasks. Freeze the task contract and oracle; use held-out tasks, A/A baselines, placebo and adversarial memory. Distinguish savings from quality improvements and include the full cost of acquiring, validating and maintaining the reusable state. In a non-deterministic system use replicated, matched comparisons and uncertainty intervals rather than a single favorable run.

**Economic value.** Let *Dᵢ* denote authorized and effective delivery of the relevant outcome, *vᵢ* its attributable gross benefit, and *L* residual loss not already accounted for in costs or benefits. An illustrative risk-adjusted accounting relationship is 

![Vₙₑₜ = 𝔼 [Σᵢ vᵢ AᵢYᵢDᵢ ]-𝔼 [Σᵢ Cᵢ ]-𝔼[L].](figures/eq_13.jpg)

Here *Yᵢ* represents the chosen correctness criterion, or a quality estimate if outcomes are only partially assessed. This expression is a decision model, not an observed business return. Benefits, loss and cost must have a common horizon and units, avoid double counting, and acknowledge uncertainty. Authorization, security and safety obligations constrain eligibility before ranking value. Human review is both a resource cost and a capacity constraint; the progress controller must be able to stop or escalate instead of producing more proposals than qualified reviewers can responsibly dispose of.

This panel provides the observable anchor for the developmental coordinate and efficiency metric proposed by GTNEra, while the Triundral distinction between retention, accumulation and development improves the interpretation of what the Three-Loop controller learns. The decisive architectural boundary is not between humans and agents, nor between a flat loop and a spiral. It is the boundary between a proposal, the evidence supporting a disposition, the authority to proceed, and the independently established outcome.

# What has been validated, and what remains open

There are four evidence levels in this article. First, the reciprocal identity and quality-adjustment relationships are mathematical consequences of stated definitions. They require no simulation and do not establish general causal claims. The GTNEra numerical reconstructions and the acceptance-rate sensitivity analysis are also arithmetic results conditional on published or hypothetical inputs. Second, the historical reanalysis reproduces aggregate counts and geometric-mean ratios from prior live-agent experiments. It is not a new inference run or an independent raw-session replication. Third, the scripted benchmark shows real progress, verification and memory orchestration exposing the specified faults, shows exactly how the gate's value depends on the repair assumption, and exposes two fail-open paths in the upstream adoption code. Fourth, the live replication measures that assumption for one agent: Claude Haiku 5.5 repaired causes, the gate's gain held in five of five replicates, and the one-look probe passed the oracle on all 120 artifacts. The post-hoc flag-check replay also exposes the missing baseline coverage.

The limitations are equally important. The test domain is tiny, synthetic and non-random: one contract, one three-line function, six engineered fault classes in fixed proportions and an injected first draft. The live run used one model, one CLI version and five replicates. Outcome counts did not vary across replicates, but this describes one model on a fixed cohort, not a random sample of tasks. Costs varied; the figure reports replicate ranges rather than confidence intervals. No significance tests are reported. The oracle is separately implemented and withheld from the worker, not independently authored. D bundles the evidence gate with memory and the fail-closed wrapper; an evidence gate without memory was not run. The wrapper was never activated live, and the three direct negative tests were evaluated only retrospectively. The seeded control is not a full live single-shot baseline; the one-look probe partially addresses that limitation. In the live design memory cannot influence the first attempt, which caps what it could show. The study does not validate semantic mass, resonance, LER phase, Xeo-Physics, or the commercial and institutional claims of the broader research program. No claim is made that the GTNEra simulator has been replicated or its proprietary method implemented.

## The next empirical study

The live replication answers one narrow question. A stronger study would keep the four-arm structure but move to several previously unseen repositories or document workflows, more than one model, and tasks in which one look is not enough. Freeze the specifications, hidden acceptance suites, oracle, initial snapshots, model versions and configuration; use matched tasks and fresh sessions across arms; randomize execution order or block on infrastructure and model drift. Use a strong conventional verifier that directly covers every testable critical obligation, and ablate the evidence gate, memory and the fail-closed wrapper separately. Include a live one-shot baseline for every task and the arm this study points to: an independent agent review of every draft the gate accepts, judged by its effect on false acceptance and by its cost. Assess transfer on tasks not seen during learning, use A/A runs to characterize noise, reassess a blinded sample against an independently authored oracle, and price the human review queue alongside inference. Publish manifests, configurations, transcripts and evaluation scripts, including negative results.

# Conclusion

The GTNEra Triundral Loop-Spiral is interesting because it makes a distinction that output-centered evaluation often loses: useful interactions may not survive, retained information may not accumulate into a usable state, and accumulation may not improve future capability. Its resource-efficiency factor is consistent with the economics of Loop Engineering and becomes mathematically reciprocal to CPAO when the measurement unit and cost boundary coincide.

The accepted-outcome theory adds an operational question: what qualifies as production? A task can be useful without satisfying the completion contract. A gate can accept an artifact without establishing correctness. Correctness alone is not authority to deliver it. The entire accounting changes when those boundaries are made explicit, and the experiment shows how. The scripted benchmark could only say that the evidence gate's value depends on how the worker repairs. The live worker repaired both defects in all relevant cases and the extended arm's gain repeated across five runs. The same agent, asked to inspect the draft before gate feedback, produced oracle-correct artifacts in all 120 probe episodes. A retrospective check also shows that three omitted, directly testable preconditions account for every observed false acceptance. In a repair-triggered harness, a gate decides not only what is accepted but also when anyone looks. And an unknown memory-check verdict still cannot be treated as permission to learn.

We do not need to choose between a developmental trajectory and an engineering controller. We need to instrument the former using observable outcomes and govern the latter using reliable evidence and explicit decision authority. The architecture should earn its complexity through results, not through its diagram.

> **Do not measure how much intelligence a system appears to produce. Measure what it can acceptably deliver, what it preserves, what it independently learns, and what that achievement costs.**

# Reproducibility and disclosures

The companion package includes the LaTeX source, compiled PDF, Medium-ready Markdown, JPEG figures, tables and equations with generation scripts, the historical aggregate data and reanalysis, the frozen synthetic contract, gate and oracle, seven hash-verified controller modules, both scripted runs with their probes, and the supplied live-run evidence (worker and dream transcripts, prompts, ledgers, memory stores and oracle verdicts; raw consistency-check responses were not retained). The finalization audit rechecked the frozen code hashes, re-aggregated the delivered evidence, replayed 701 final artifacts including the pilot over 72 test combinations each, and checked 528 available CLI transcripts and 1,402 episode audit chains. The live replication including the pilot records 770 Claude Code invocations and USD 2.91 in API-equivalent spend. These are archived run records, not independent service-provider attestations or new model calls during finalization. No release or financial action was intended or reported. The GTNEra text is cited, not redistributed, and the figures are original comparative illustrations. No affiliation, endorsement or joint research with GTNEra is implied.

# References

1. T. Leyendecker. *GTNEra & Xeo-Physics: Killing the Flat Human-in-the-Loop Model*. 12 November 2026. Research code PRG-2026-11-12-0001. Particularly Sections II, V and VI. [Original LinkedIn article](https://www.linkedin.com/pulse/gtnera-xeo-physics-killing-flat-human-in-the-loop-tetyana-leyendecker-rsice/). The analysis uses the full text supplied by the author for review; the live LinkedIn page could not be retrieved during finalization. Research lab: <https://gtnera.ai/classes/intro-to-human-ai.html>. The simulator and earlier theoretical annexes were not independently executed or validated here.

2. E. Papalini. *The Economics of AI Loops: Why Cheap Tokens Do Not Guarantee Cheap Outcomes*. 24 July 2026. [Medium article](https://medium.com/@enrico.papalini/the-economics-of-ai-loops-b79b34a6e4a0).

3. E. Papalini. *Loop Engineering for AI Agents*. Packt Publishing, 2026. Chapter 3 (economics), chapters 1, 4 and 6 (contracts, control patterns and choice of loop). [Publisher's product page](https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404).

4. E. Papalini. *Beyond the Loop: The Three-Loop Architecture for AI Agents*. 2026. [Architecture article and companion links](https://popoloni.github.io/articles/read/three-loop-architecture-for-ai-agents/).

5. E. Papalini. *The Three Loops for AI Agents, Tested*. November 2026. [Medium article](https://medium.com/@enrico.papalini/the-three-loops-for-ai-agents-tested-e5864ede3ad1). [Public companion and evidence](https://github.com/popoloni/articles/tree/main/Medium/261128_three_loops_tested).

6. E. Papalini. *How Much Autonomy Can the Evidence Support? Risk-Adjusted Agentic Autonomy and the Economics of Verified Outcomes*. December 2026. [Medium article](https://medium.com/@enrico.papalini/how-much-autonomy-can-the-evidence-support-8d7992f8547f).

7. E. Papalini. *Three loops for your own project (generic controller, v2)*. [Loop Engineering companion repository, 3-loop](https://github.com/popoloni/loopeng4aiagents/tree/0ec39793ebc6708b84cb9eafad2da16ce7195e87/3-loop). Seven modules of `3-loop/threeloop` (commit 0ec3979) are used unmodified and verified by Git blob ID; the manifests in the companion package record them.

8. E. Papalini. Archived analysis of SPARK RUN experiments. [L2 retrospective](https://github.com/popoloni/articles/blob/main/Medium/261128_three_loops_tested/evidence/analysis/l2_retrospective_final.json) (blob `4c76c38a888e302b54ec3e3957568a8a16d3ea9b`); [validation summary](https://github.com/popoloni/articles/blob/main/Medium/261128_three_loops_tested/evidence/analysis/validation_summary.json) (blob `6ae2b63753cecda4c53a3fd76f70b5d6119c5747`). Reanalysis data and script accompany this article.

# Further reading: from theory to practice

If this article has challenged how you measure the value of AI agents, my book ***Loop Engineering for AI Agents*** (Packt Publishing, 2026) takes the next step: designing bounded autonomous loops with explicit contracts, persistent state, independent verification and governed learning. Chapter 3 develops the economics of accepted outcomes. [Discover the book on Packt.](https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404)

Continue with my Three-Loop research series:

-   [**Beyond the Loop: The Three-Loop Architecture for AI Agents**](https://popoloni.github.io/articles/read/three-loop-architecture-for-ai-agents/) — the architecture that separates execution, progress control and governed learning.

-   [**The Three Loops for AI Agents, Tested**](https://medium.com/@enrico.papalini/the-three-loops-for-ai-agents-tested-e5864ede3ad1) — live-agent experiments, failure modes, and the lessons that shaped v2.

**Put the theory to work:** try the [open Three-Loop v2 companion controller](https://github.com/popoloni/loopeng4aiagents/tree/main/3-loop) on your own specification and acceptance tests. Measure accepted and independently checked outcomes, not just activity.

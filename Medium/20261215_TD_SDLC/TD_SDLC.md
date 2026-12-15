# All Six Tests Passed. One Record Changed.

*How TD-SDLC turns product commitments into work for AI agents, from the first release to a brownfield upgrade*

**Enrico Papalini**  
15 December 2026

I deliberately put a bug into a copy of an eligibility service. I wanted to know whether the tests I trusted to judge an AI agent’s work could catch it.

All six tests passed. So I tried every score the service allowed, from 0 to 100. Each request had a receipt saying whether the application was accepted or referred for review, and under which policy. I retried all 101 requests through the new version. Every receipt matched the original.

Then I opened the database.

![On a retry through policy v2, H0 returns the original REFER receipt under v1 while the stored policy version changes to v2.](assets/01_retry.jpg)

*Figure 1. A deliberately planted fault in a local experiment. The caller and the database now disagree about which policy governed the same request.*

The record for a score of zero now said that version 2 of the policy had produced the decision. Version 1 had made it. The caller still held a perfectly good receipt saying so.

The specification already required the stored record to survive a retry. The tests even checked the database. Their sample contained two historical scores, 55 and 65. Neither was zero.

**Who decides what evidence is strong enough to let an agent change a running product?**

My proposal is the **Transition-Driven Software Development Lifecycle**, or **TD-SDLC**. It takes an approved product change, follows its effects through the running system and derives the work, checks and decisions needed to move safely from one state to the next.

## Where the product decision meets the code

In [*The Product Is Already Running*](https://medium.com/@enrico.papalini/the-product-is-already-running-e1b669031a58), I proposed *Continuous Product Evolution*, a product development lifecycle (PDLC) organized around decisions to move a product from one state to another. A team might see a customer opportunity, have a duty to meet or need to keep an existing service running.

Suppose customers keep submitting the same application because they cannot tell whether it went through. A product manager might propose a receipt. The team can test the idea with a few users before committing to a service. A receipt also makes a promise. If I present it next month, you should be able to explain the decision you gave me today.

The experiment and the promise have different lifetimes. We can abandon the idea of a more elaborate receipt screen. We still owe an answer to anyone who already has a receipt.

![An opportunity, duty or continuity need leads to a product decision. Engineering compiles a plan, builds, verifies and observes a release. Evidence from use returns to the product owner.](assets/02_product_loop.jpg)

*Figure 2. The PDLC decides which commitment is worth making or must be honored. TD-SDLC derives the engineering work and returns evidence from use.*

The product team needs to know whether customers can now tell what happened to their application. Engineering needs to know whether a retry can silently replace a decision. I would expect the team to demonstrate both.

TD-SDLC connects them through a **transition package**. In its simplest form, it records the starting state, what should change, what must survive and how we expect to move between the two states. It names who can act and what proof they need. As the team works, it links the results, the release decision and any outstanding commitments to the exact revision under review.

A team can keep its backlog, its short iterations and its demos. I would change one habit. When a product owner accepts a story, ask which part of the transition that closes. Accepting a new screen tells us very little about whether we can remove the old one.

## A new product gets a history very quickly

When a team starts a greenfield project, I would begin with one question. *What is the first thing a user will be entitled to rely on?*

Take the fictional service in my experiment. A request carries an identifier and an integer score. The first policy accepts scores of 60 or more. Below 60, the application goes for review. The service returns a receipt with the identifier, decision and policy version.

The pilot inherits a restriction even with an empty database. Only synthetic requests may be used, and the work has to stay in the local lab. The first release creates three further expectations. Apply the cutoff correctly. Return the original receipt after a restart. Refuse an attempt to reuse an identifier with a different score, leaving the original untouched.

Before letting anyone depend on the pilot, I would simulate a dropped connection just after the database commits. The client never sees the reply. Restart the service, send the same request and count the records. There should be one. Now we have something worth demonstrating. We can discard the experiment, try a different explanation or authorize a limited pilot.

Suppose the first applicant scores 65 and receives `ACCEPT` under version 1. From that moment, the next version has a history to respect.

### The next request looks like a one-line change

The owner raises the cutoff to 70 for new version 2 requests. A different applicant with a score of 65 should now get `REFER`. If the first applicant retries through version 2, the answer must remain `ACCEPT` under version 1. During migration, an older client can still submit a new request explicitly under version 1.

![Both plans deliver service.py and declare zero risk tags. First release versus upgrade finds 2 versus 3 risk categories, 3 versus 4 obligations, 4 versus 9 controls, 3 versus 6 software checks and 0 versus 1 consumer to migrate.](assets/03_scope.jpg)

*Table 1. Counts from the two archived prototype plans. Both briefs named the same service and left the risk list empty. Their narrative requirements and operating baselines differed.*

In this table, a control is a rule that requires a check or a decision. For example, the migration control requires evidence from a consumer owner.

The same file appears on both plans. Only the second requires a decision from the owner of the monthly process that still calls version 1. That person may never open the file.

## How does that work get onto the plan?

In [his article about Agile, Jira and Confluence](https://medium.com/@balajibal/the-death-of-agile-jira-and-confluence-re-architecting-software-delivery-370044e5976a), Balaji Bal argues that teams can derive work from connected, versioned knowledge. A reader, Oleg Tyulin, raised the difficulty that interests me most. What happens when the person describing the feature leaves out the very fact that should trigger a control?

My answer is to start from the asset the team intends to change. In the prototype, those assets, dependencies, obligations and controls form an **operational knowledge graph**. A small Python component follows the reviewed links. I call it the **transition compiler**. It turns those links into a plan of work and checks. It also reports unresolved questions. The prototype follows these rules deterministically.

![The new cutoff adds three acceptance checks, one operating reconciliation and one consumer migration control. Missing migration proof keeps the old route available.](assets/04_compiler.jpg)

*Figure 3. One branch of the upgrade graph. Of the five extra controls, two require evidence that a coding agent cannot supply from the source file alone.*

Here is one actual path through the graph. The eligibility service carries an upgrade obligation. That obligation requires a history check. The check points to the specific test for retrying an earlier receipt. A separate link requires reconciliation after release. These links let a reviewer trace a failing test back to the promise that justified it.

Both briefs left their risk tags empty. The upgrade plan still identified historical integrity, interface compatibility and a simulated data restriction. Those facts came from the curated graph. No model inferred them from a blank field.

The compiler can find the monthly job when its owner has connected it to the service. Delete that relationship everywhere and the compiler can miss it too. I would compare the inventory with access logs and schedules, then ask the owners to explain any discrepancy. An agent could flag an unexplained caller. A person would still have to establish what that caller is entitled to rely on.

When the dependency is in doubt, the useful next task is to identify the caller. The team can investigate while retirement stays on hold. That distinction matters more to me than how many tickets the compiler generates.

## What I would give a coding agent

I would keep specification-driven development. It gives the team a precise place to settle what a retry means before anyone writes code. I would put two related agreements in that specification.

The **change contract** says that the new cutoff applies to fresh version 2 requests. The **preservation contract** says that a receipt already issued keeps its decision and policy version, both in the response and in storage. The transition plan adds the awkward interval in which the old and new clients have to work together.

For this job, I would let the agent edit `service.py` in a disposable workspace. It can use the approved examples and a local test database. I would keep the independent checks and signing keys outside its reach. The execution charter sets those limits, together with a deadline and a spending cap. A change to the expected answer goes back to the owner.

![Review the approved rule in Git, check dependencies against inventory and observations, inspect independent test records, confirm a scoped release decision and check which deployment is active.](assets/04b_authority.jpg)

*Table 2. The sources of authority in the proposed design. A versioned specification tells us what was agreed. Observing the service tells us whether it happened.*

The prototype represents product knowledge in Markdown with structured metadata. Python and NetworkX follow the links. It generates an [OpenSpec](https://github.com/Fission-AI/OpenSpec) change for review and uses SQLite to record lifecycle events. The default rehearsal evaluates policy in Python. Native [Open Policy Agent](https://www.openpolicyagent.org/) checks and enforced isolation belong to the next stage of the work.

Even a valid specification can drift. In a separate check, I changed the proposed OpenSpec wording to 75 and left the approved rule at 70. Both versions passed the prototype’s JSON schema. The structure was valid either way. A separate comparison has to establish that the numbers agree.

I saw the same danger in the generated task lists. The event log showed both transitions closed. The lists still showed 12 of 12 and 17 of 17 tasks pending. A manager consulting that board would have had a perfectly legible account of the wrong state.

## The agent finished. Who can say yes?

Inside the permitted work I use the [Three-Loop Engineering controller](https://github.com/popoloni/loopeng4aiagents/tree/0ec39793ebc6708b84cb9eafad2da16ce7195e87/3-loop). The **Execution** loop produces a candidate. The **Progress** loop tests it against a milestone and decides whether to advance, retry or escalate. The **Learning** loop proposes lessons for reuse and checks them against the specification.

A lesson such as *always use the latest policy* sounds reasonable until it reaches the retry path. What an agent remembers from one successful change can damage the next one.

![The eight decisions cover admission, baseline, agreement, scope of execution, acceptance, release, operation and retirement. Each uses different evidence.](assets/05_decisions.jpg)

*Table 3. These are decision points in the proposed lifecycle. A routine change can reuse an approved procedure. A new fact can send an upgrade back for review.*

I like [Jaroslaw Wasowski’s suggestion](https://levelup.gitconnected.com/spec-driven-development-code-review-for-ai-agent-prs-spec-review-evidence-pack-and-review-c75e1558d568) to begin an agent review with the approved intent and evidence. I would then compare two sets of changes. What did the agent change in the product? What changed in the tests, pipeline or instructions used to judge it? A deleted assertion in the second comparison can explain a perfect test report.

The reviewer should see the owner’s intent, a result for each criterion, the actual changes and anything left unchecked. The human accepting the build at G4 must be independent of its implementer. A different person decides at G5 whether to release those exact bytes. If someone edits the package after review, the earlier approval no longer applies.

This is also where I would vary the process with risk. Correcting a spelling mistake in help text may fit an existing procedure. Change the words that explain why an application was referred and I want the policy owner involved. A file extension cannot tell those two cases apart.

[Peng Qian describes](https://levelup.gitconnected.com/from-openspec-to-aidlc-how-i-improved-my-teams-ai-code-quality-023c7749c518) a useful distinction between approving a stage and continuing the work. A product manager agreeing to a specification should be able to close the laptop without starting an agent.

The local prototype already blocks a release if the candidate changes after approval or the approval is missing. Separate keys on one machine still leave the question of who controls them. Demonstrating independent human control remains part of the engineering work.

## I tested the test

I planted the first fault by making the upgrade recalculate old decisions under the new rule. At 65, the decision flipped. At 55, the label stayed `REFER`, but the policy version changed. Either was grounds to reject the build. The historical test caught the fault. An ordinary continuous integration job with that assertion could have caught it just as well.

So I made the problem harder. In a temporary copy of the repaired version, I treated a stored score of zero as if it were missing. On a retry, that branch wrote the new policy version into the database and returned the original version it had read a moment earlier.

I took three builds through the same independent replay. For each one, the first version issued a receipt for every integer score from 0 to 100. I sent 101 fresh requests under version 2, then retried each old request once and inspected the stored rows.

![The first fault passed five of six tests, matched 91 decision labels and preserved no complete receipts or rows. The repair passed six and preserved all 101. The planted zero bug passed six and returned all 101 receipts while preserving only 100 rows.](assets/06_sweep.jpg)

*Table 4. A correct decision means the label matches. A complete receipt also needs the right identifier and policy version. The last column checks the durable record separately.*

The first faulty build changed ten labels, the scores from 60 through 69, yet it rewrote the policy version on all 101 records. Comparing complete receipts exposed every error in that build. The very same comparison missed the second fault entirely.

The difference was where I looked. With the database check, the evidence covered what the next caller would inherit.

For this service, the acceptance rule fits in one sentence.

**For every valid score, retrying an issued request must return the original receipt and leave its stored row unchanged.**

The 101 scores are input cases in one service. They tell us nothing about how often an AI agent makes this mistake. In a larger system I would choose representative histories, generate additional cases and keep a known faulty version to check that the verifier can reject it. This experiment covered one retry per score. Concurrent requests and longer histories need their own tests.

I ran the replay as a separate diagnostic. My plan is to require an independent check of that property at G4. If the result is missing, acceptance stays on hold even when the six original tests pass.

## A quiet week can be a very bad test

Imagine looking at a dashboard seven days after the upgrade. The new route works. The old one has received no calls. Would you switch it off?

I would want to know when the old client is supposed to call. In this example it runs once a month. Seven days of silence is exactly what I would expect from a perfectly healthy consumer that still depends on version 1.

![In a monthly migration, seven quiet days leave the old route open. At day 30 the owner needs migration evidence. The new route and the original receipts continue after the old route closes.](assets/07_retirement.jpg)

*Figure 4. In the synthetic pilot, the consumer needs evidence covering 30 days. The time points are illustrative. Retiring a route leaves the duty to preserve issued decisions in place.*

I would ask a related question before the new service accepts its first request. How will we recover once it has accepted its thousandth? If the previous binary cannot read receipts already issued under version 2, simply reinstalling it can leave perfectly valid customers without a service. A recovery exercise should pause new writes, reconcile both sets of records and verify a compatible recovery build before reopening.

### How far the prototype got

An earlier experiment in *The Product Is Already Running* used live agents to build the service. The TD-SDLC rehearsal reported here used the actual Three-Loop controller with scripted implementation and learning responses. It passed 33 scenario checks and recorded 46 lifecycle events. It refused retirement on seven days of evidence and later accepted a simulated migration record covering the required period.

This brings us back to the product decision. A passing milestone tells the engineering team it can propose the next step. The product owner still has to choose whether to expand the pilot, narrow it or stop it, and account for any continuing obligations.

The rehearsal used simulated time for migration. It left the customer outcome explicitly *unmeasured*. To decide whether to expand the pilot, I would examine repeat submissions and ask users to explain their receipt. A fall in retries might mean they understood it. It might also mean they gave up.

## What if I inherit somebody else’s product?

My prototype built its own first release. For a brownfield team inheriting someone else’s system, the first challenge is establishing what actually runs. I would start with one decision that somebody relies on and work backwards from the evidence they can produce.

Consider an order export. Finance asks for a currency column. An analyst shows me last quarter’s CSV, the job that reads it and what breaks if we regenerate that file in a different format. I would take an authorized copy, record where it came from and have the owner confirm the baseline. Gaps in that history stay open.

There is a trap here. The old service may also let a former recipient download the file after access has been withdrawn. A test written to capture existing behavior can faithfully reproduce that mistake. If I promote the test straight into the acceptance suite, I have just made the defect a requirement.

![For a request to retrieve an existing export, verify current entitlement. Return identical bytes to an authorized recipient. Withhold the file for withdrawn or unknown permission, distinguish the reasons and retain the issued file.](assets/08_export.jpg)

*Figure 5. A proposed second case. The file keeps its historical content. The right to receive a copy depends on the decision at retrieval time.*

I would ask the owners to classify what we found. Preserving the original bytes is a commitment. The new column is an approved change for fresh exports. Disclosure after withdrawal is a defect. What happens if access changes halfway through a transfer is an open question that needs an owner.

### The first experiment I would run with a team

Take one upcoming change. Ask a developer and a product owner, separately, to name one thing that should still be true the morning after release. Where their answers differ, write the smallest example that would settle the disagreement. Then show that a deliberately wrong build fails it.

The larger question is still open. Does TD-SDLC catch more consequential mistakes than a good specification-driven process at a cost a team can afford? I would compare missed defects, unnecessary holds, review time and the hours spent keeping dependencies current.

When an applicant comes back with a receipt, I want to be able to explain why it says version 1. I also want the database to tell the same story.

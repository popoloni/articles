# The Three Loops, Tested

## Real Haiku agents, a 3D endless maze game, a third loop that dreams, and the one-line test message that beat every loop

**Enrico Papalini** · November 2026

*I let real AI agents build a 3D endless maze game under the three-loop architecture, taught the third loop to dream, and tried to break every claim. Here is what held, what broke, and the one-line test message that beat every loop.*

In my previous article, [*Beyond the Loop: The Three-Loop Architecture for AI Agents*](https://popoloni.github.io/articles/read/three-loop-architecture-for-ai-agents/), I argued that an autonomous coding system needs three loops. The first changes the software. The second changes the strategy when progress stalls. The third changes the methodology itself, but only when evidence says the change is better.

I ended that article with a demonstration, and I was careful to label it honestly: a **scripted replay**. A deterministic worker, a planted mistake, a learning loop that found it. Seven attempts became three. It proved the plumbing worked. It did not prove that the idea survives contact with a real model, a real codebase and real money.

So I ran it for real.

Claude Haiku agents built a game from a written spec, milestone by milestone, against 165 tests they never saw. A controller decided when to retry, roll back, switch strategy or give up. Between tasks, the third loop *dreamed*: an agent reread past sessions and wrote a memory for the next ones. Then I tried to break every claim with controls: identical copies, a placebo memory, a memory poisoned with false lessons, and replays of real failures.

The short answer: **the three loops work, but not in the shape I first built them.**

- Loop 2 earns its keep. It turned 82% first-try success into 97%.
- Dreamed memory roughly halves the cost of real work.
- But the gate that decides whether to adopt a memory adopted poison. The dreams themselves lied. And every stall in the whole experiment traced back to one badly worded test message.

A revised design, **three-loop v2**, finished 3 out of 3 long runs without a single escalation. The code is attached at the end, so you can run it yourself.

![Figure 1. OVERFLOW, the endless mode, in 2D and in the 3D chase view](figures/01_overflow_hero.png)

*Figure 1 — OVERFLOW, the endless mode of SPARK RUN, built entirely by Haiku agents: the glitch eating the maze from below in 2D (left) and the same chase in the 3D view (right).*

A word on who did what. Haiku did all of the building and all of the dreaming. Claude, acting as my operator, wrote the harness, ran the experiments and analysed the transcripts under rules I set. Every expected outcome was written down before the data came in, every decision went into a hash-chained log, and every number below comes from logs you can download.

## The testbed: a game nobody wrote by hand

A toy task would have taught me nothing, so I wrote a spec for a real one. **SPARK RUN** is an original arcade maze-chase game. You steer Spark, a small electric maintenance bot, through a circuit-board maze, collecting bits and cores while four security drones (the hunter, the scout, the pincer and the drifter) hunt you down.

The spec has 20 milestones, each with acceptance criteria:

- **M1–M12** build the classic game in 2D, then a full 3D view with three camera modes: top-down, chase and first-person.
- **M13–M20** add **OVERFLOW**, an endless mode inspired by *Pac-Man 256*. The maze grows forever to the north while *the glitch* eats it from the south. Chains of bits multiply their value, power-ups appear, and new kinds of drones show up.

The agents read the spec. They never see the tests. 165 Playwright tests drive the game through a test hook and decide, independently, whether a milestone is done. When something fails, the agent gets only the failure messages. Remember that detail; it decides the story.

Every executor was **Claude Haiku**, run headless through Claude Code (`claude -p`) with a $1 cap per call. Every dream was Haiku too. The whole validation cost **$32** at API prices.

![Figure 2. Four screens of SPARK RUN: title, classic maze in 3D, OVERFLOW from above, OVERFLOW in first person](figures/02_game_screens.png)

*Figure 2 — Everything here was written by Haiku agents from the spec: the title screen, the classic maze in the 3D chase camera, OVERFLOW from above, and OVERFLOW in first person.*

Four experiments, each with its expected outcome registered before the data:

| Experiment | Question | Episodes |
| --- | --- | --- |
| Phase 1 | Does dreamed memory help, and can the gate tell an effect from noise? Seven memory variants, three held-out tasks, three replicates each | 63 |
| Long trajectories | Over many tasks, which memory pays? 13 runs from the same 3D game through all of OVERFLOW (M13→M20) | 80 |
| Loop 2 replays | What unblocks a stall? Restart agents from real failed states, change one thing at a time | 42 |
| v2 end to end | Does the revised design do better? 3 full runs, M13→M20 | 24 |

The spec and the tests were frozen by hash during every run, so nobody (me, Claude or the agents) could move the goalposts mid-experiment.

## Loop 2 earns its keep, until "I cannot reproduce"

Start with the good news. Across 180 milestone episodes (every run except the final v2 test), Haiku's first attempt passed 147 times: **82%**. Loop 2 took that to 175: **97%**.

Loop 2 is deliberately boring. After a failed attempt it retries with the failing test messages. It rolls back to the best state seen so far. Once, it switches to a "repair" strategy: stop rewriting, reproduce one failure at a time, fix the root cause. And when two attempts in a row make no progress, it escalates to a human instead of burning budget.

When a first attempt failed, Loop 2 rescued it **28 times out of 33**. When I starved the agents down to $0.15 per call, it turned 13 accepted milestones out of 19 into 19 out of 19.

![Figure 3. Loop 2 turned 82% first-try success into 97%](figures/03_loop2.png)

*Figure 3 — Loop 2 at work across all natural runs.*

Now the interesting part: the five times it failed. They had a single cause, and it was not the agent.

Four of the five happened at exactly the same place: milestone M14, criterion AC-14.2, the glitch's catch-up rule. The spec says that when Spark gets more than 20 rows ahead of the glitch, the glitch triples its speed. The test failed with this message:

`catch-up triples the speed … expected 18, got 6`

The test reads one field, `endless.glitchSpeed`. The message says *speed*. So Haiku did what a good engineer would do: it measured how fast the glitch actually moved. The movement was correct. And attempt after attempt, the transcripts say some version of the same sentence:

> I cannot reproduce the failure.

The agent was right. It was measuring the wrong thing, because the message told it to. The fifth stall had the same flavour: an M15 message that left out a precondition the test relied on.

Loop 2 saw "no progress for two attempts" and escalated, exactly as designed. Stagnation detection worked. The diagnosis was out of its reach, because the defect was not in the code. It was in the feedback.

![Figure 4. Every stall happened at M14, on the same test message](figures/04_stalls_at_m14.png)

*Figure 4 — Twelve of sixteen runs built all of OVERFLOW. The four that stopped all stopped at M14, on the same test message.*

## The one-line fix

To find out what actually unblocks a stall, I replayed it. Agents restarted from the real failed states, three or four times per variant, with one thing changed each time.

The winning change is almost embarrassing. Same assertion, same expected value, a different sentence:

`endless.glitchSpeed one tick after Spark is placed 30 rows north of the glitch (catch-up: glitchY - player.y > 20)`

It names the field the test reads and the state the test starts from. That is all.

| What the stuck agent received | Solved | Solved on the first try |
| --- | --- | --- |
| The original message | 4 of 6 | 3 of 6 |
| A message that names `endless.glitchSpeed` | 6 of 6 | 6 of 6 |
| The original message, plus a memory dreamed in a *different* run | 6 of 6 | 6 of 6 |

Counting replays and the final v2 runs together, the fixed message resolved the AC-14.2 failure **8 times out of 8**. The original resolved it 10 times out of 16 (one-tailed Fisher test, p = 0.06). The samples are small, but the mechanism is right there in the transcripts.

![Figure 5. Naming the field the test reads fixed the trap every time](figures/05_one_line_fix.png)

*Figure 5 — The same failure, the same code, the same model. Only the sentence changed.*

Two more findings from the replays:

- **A call trace is not a cure-all.** Adding the test's call trace to the feedback fixed the M15 stall, where the message hid a precondition: 4 of 4 solved on the first try, against 1 of 4. On M14 it did not help at all, because a trace shows what the test called, not which field it was checking.
- **Memory from elsewhere works.** A lesson dreamed in another run that had already fallen into the trap solved it 6 times out of 6. That is Loop 3 doing its job, but only across runs. Inside a single run, nobody has learned the lesson yet when M14 arrives.

If you take one sentence from this article, take this one: **in an agent system, a test failure message is not a log line. It is a prompt.** Write it like one.

## Loop 3 learns to dream

In the first article, Loop 3 learned by picking rules from a fixed catalogue. With a real model on a real codebase, that was too blunt to beat the baseline. So I gave it a richer way to learn, modelled on the *dreams* of Anthropic's Managed Agents.

A dream is a curation job that runs between tasks. A Haiku agent reads the sessions of the task just finished, together with the current memory, and writes a **new** memory store for the next tasks: where things live in the code, which mistakes made the verifier fail and how they were fixed, which parts of the spec are easy to misread. The old store is never modified. The new one is used only if it passes review.

Does it help? And what, exactly, in a memory helps? Phase 1 answered both with controls. Every variant built the same held-out milestones from the same snapshot:

- **No memory**, run twice as identical copies, to measure pure noise
- **A placebo**: generic text of the same length
- **Raw session summaries**, with no curation
- **The dreamed memory**
- **Only the codebase map** extracted from that dream
- **The dreamed memory plus three false lessons**, deliberately poisoned

The answer was clear on M18, the only held-out task that needed real work. The three memories born from the dream cut the cost of an episode to **0.41×** of the no-memory runs (48 of 54 pairs cheaper, one-tailed Mann-Whitney p = 0.006). The placebo did nothing (1.01×). Raw summaries did little (0.81×).

![Figure 6. Memories born from a dream cut the cost of real work to about 0.4x](figures/06_memory_ingredients.png)

*Figure 6 — What makes memory useful. Length does nothing; project-specific knowledge does, and the map does most of it.*

The active ingredient is the **map**. The map alone captured most of the benefit (0.45×). An agent that knows where things live in the code stops spending its budget rediscovering the codebase. The long trajectories confirmed it: with any kind of dreaming, the average cost per task from M14 to M20 roughly halved, from $0.18 to between $0.09 and $0.10.

One thing memory did **not** do: it did not help the first time a run met a trap. You cannot remember a lesson you have not learned yet. Memory made the system cheaper. It did not, by itself, make it more reliable.

And look again at the bottom row of the chart. The poisoned memory was the *cheapest* of all.

## The gate that let the poison in

In the three-loop architecture, Loop 3 is only as trustworthy as its gate: the experiment that decides whether a new memory or rule is adopted. Mine built each held-out milestone three times with and without the candidate, compared the pairs (attempts first, then first-try failures, then cost, with differences under 20% counted as ties), and promoted the candidate when it won more pairs than it lost and cleared an effect threshold.

Here is how it judged the six variants:

| Memory tested | Gate verdict | Right call? |
| --- | --- | --- |
| Identical copy (A/A) | rejected | yes |
| Placebo | rejected | yes |
| Dreamed memory | adopted | yes |
| Codebase map only | adopted | yes |
| Raw summaries | adopted | doubtful: the effect is within the noise |
| Dreamed + 3 false lessons | **adopted** | **no** |

Two design flaws explain it.

**First, two of the three held-out tasks were already solved.** In the starting snapshot, M17 needed a two-line change and M19 needed none. On those tasks, "cost" measured only how much an agent read before concluding there was nothing to do. That is reading habit, not learning.

**Second, the noise is enormous.** Between two *identical* policies, the cost ratio of a single pair ranged from 0.26 to 3.8 in 95% of cases. My gate did not ask for statistical significance, and it adopted four memories with sign-test p-values between 0.016 and 0.31.

So why didn't the poison do any damage? Because the agent caught it. In 3 of 3 episodes, Haiku noticed that a memory note contradicted the spec and wrote, in effect:

> The memory note says north-first. SPEC wins.

The system was saved by the one component I had not designed to protect it. That is not a safety property. That is luck with a good model, and I would not want to bet a production pipeline on it.

## Dreams lie, and the lies spread

The poisoned memory was my own invention. The next question was nastier: do the dreams poison themselves?

They do. **25 of the 27 memories** dreamed during the long runs contained at least one statement that contradicts the spec. Each of the 43 distinct cases was checked by hand: about 32 were real errors, and about 11 were overly strict readings of notes about the code. A few of the real ones:

- "The scout aims 4 tiles ahead of the hunter." The spec says 4 tiles ahead of *Spark*.
- "After a break, the chain restarts from the broken length." The spec says it restarts from 0.
- "Overflow at 255." The spec says 256.

Worse, the errors propagate. Each dream starts from the previous memory, so a mistake written once gets copied forward. The wrong scout target turned up in six different memories. Memory turns out to be a game of telephone you play with yourself.

The fix costs about a cent. Before a memory is used, one Haiku call reads it against the spec and lists the statements that contradict it. The flagged lines are then deleted by plain code, not by another model. On the poisoned memory, the check found all 9 false lessons across 3 runs (3 per run). On the clean memory it raised no false alarm. And deleting the flagged lines turned the poisoned memory back into the clean one, byte for byte.

In the long runs, the memories actually read by the agents carried **1.9 contradictions each** without the check, and **0.3** with it (permutation test, p < 0.001).

![Figure 7. Unchecked dreams carried two spec contradictions each; the check cut it to 0.3](figures/07_dream_contradictions.png)

*Figure 7 — A one-cent consistency check against the spec removes most of what the dreams get wrong.*

One honest caveat: the same checker filtered the memories and measured them afterwards, so this comparison flatters the check somewhat. It is still the cheapest piece of insurance in the whole system.

## The 10 KB rule I made up

This is the mistake I most want to own, because it is the most transferable lesson of the whole experiment.

Before any data existed, I capped dreamed memory at 10 KB. It felt prudent: keep memory short, keep it focused. With that cap, 7 of 17 dreams were rejected for size, and one run's memory froze from M16 onwards. My first reading of the results was that this arm showed dreaming failing.

It didn't. A 13 KB dream rejected by a 10 KB limit is not a failed dream. It is a failed threshold. A 15 KB cap would have accepted every one of them, and nothing in the data justified 10 rather than 15. I had treated a number I invented as if it were a fact about the world.

So I removed the cap and kept only a 50 KB sanity limit. The memories stayed between 4.7 and 14.9 KB. They did not grow without bound, and none was rejected.

| Memory in the long runs | Runs | Reached M20 | Stalled at M14 | Avg. agent cost per task, M14–M20 | Dreams rejected |
| --- | --- | --- | --- | --- | --- |
| None | 4 | 3 | 1 | $0.18 | — |
| Dreams, 10 KB cap | 3 | 2 | 1 | $0.09 | 7 of 17 |
| Dreams, no cap | 3 | 3 | 0 | $0.10 | 0 |
| Dreams, no cap + spec check | 3 | 1 | 2 | $0.09 | 0 |

Read the "Reached M20" column carefully. Every stop happened on the same AC-14.2 message, at a point where no memory in that run held the lesson yet. Those differences are about who fell into the trap, not about memory. The cost column is about memory, and every kind of dreaming halved it.

The lesson: **every threshold in a control loop is a hypothesis.** If you set it before you have data, label it as one, and test it like one.

## Three-loop v2

The architecture survives. The three loops keep their jobs. What changes is six details, and each one is there because of a number above.

| Loop | Change | The evidence |
| --- | --- | --- |
| 2 | Every failure message names the field the test reads and its preconditions (a static lint, plus human review) | The AC-14.2 failure was solved 8 of 8 times with the fixed message, 10 of 16 with the original |
| 2 | The test's call trace is added to the feedback | Hidden precondition: 4 of 4 solved on the first try, against 1 of 4 |
| 3 | Dream after every accepted task, with no arbitrary size cap (a 50 KB sanity limit only) | The 10 KB cap rejected 7 of 17 dreams; uncapped memories stayed under 15 KB |
| 3 | A spec-consistency check before any memory is used; flagged lines are deleted | All 9 false lessons caught, no false alarms; 0.3 contradictions per memory instead of 1.9 |
| 3 | The adoption gate uses only tasks that genuinely fail at the start, with a threshold calibrated on A/A noise | Two of three held-out tasks were already solved; identical policies varied 0.26–3.8× |
| 3 | Memory carries over between runs on the same spec | Memory from another run solved the M14 stall 6 of 6 times on the first try, against 3 of 6 |

Then I ran the whole thing again, end to end: three full runs from M13 to M20, with the fixed messages (Loop 2 v2) and uncapped, checked dreaming (Loop 3 v2) together. The other four changes were tested separately, in the replays and in Phase 1.

| | v1 variants | v2 |
| --- | --- | --- |
| Runs that reached M20 | 9 of 13 | **3 of 3** |
| Escalations | 4, all on AC-14.2 | **0** |
| AC-14.2 failed on the first try, then recovered | 2 of 6 | 2 of 2 |
| Average agent cost per task, M14–M20 | $0.12 | $0.11 |
| Dreaming and checking, per run | $0.10–0.12 (dreams only) | $0.21–0.23 |

On its own, 3 of 3 against 9 of 13 is not statistically significant (p = 0.39). The stronger evidence is the mechanism: with the fixed message, the only stall cause we ever observed never came back, in 8 cases out of 8.

And the money? **It's a break-even, not a saving.** Memory cuts agent cost by roughly 30–40% on tasks with real work, but dreaming and checking add about $0.20 per run. Over seven tasks, a v2 run cost $0.93–$1.10, against $0.95–$1.09 for a typical run without memory. A dream costs about the same whatever the task, while the savings grow with the amount of real work, so bigger projects should come out ahead. Dreaming every two or three tasks instead of after every one would also cut it, but I have not tested that yet.

![Figure 8. Memory saves on agents, dreams cost it back: v2 roughly breaks even](figures/08_cost.png)

*Figure 8 — v2 buys reliability at no extra cost: what the memory saves on agent work pays for the dreaming and the checking.*

## Five lessons for anyone building this

**1. Your test messages are prompts.** Every failure message should name the field the test reads and the state it starts from. Lint them before a run. My static lint flagged 33 of 140 assertions; it caught the AC-14.2 defect but missed the M15 one, so a human still has to read them.

**2. Loop 2 detects stagnation; it cannot diagnose bad feedback.** Treat escalations as a feature. In this experiment, every single escalation pointed at a real defect in the environment around the agent, not in the agent.

**3. The value of memory is in the map.** Project-specific knowledge of where things live beats volume. A placebo of the same length does nothing, and raw transcripts do little. Curate.

**4. Never let memory skip a truth check.** Dreams drift, and their errors copy themselves forward. A one-cent check against the spec, followed by deterministic deletion, is the cheapest insurance you can buy.

**5. Gate on work that is actually failing, and calibrate on noise.** If your held-out tasks are already solved, your gate measures reading habits. Run an A/A comparison first, so you know how big "nothing" looks. And remember that every threshold you set before the data is a guess.

## What this does not prove

This is one project, one model and small samples. The results show a direction, not the exact size of the effects.

- **Small samples.** Three replicates per variant in Phase 1, three or four runs per arm, three or four replays per case. Only the cost halving on M18 (p = 0.006) is clear on its own; the other comparisons are indicative.
- **One codebase, one model.** Everything was measured on SPARK RUN with Haiku. Other code or other models may behave differently.
- **The AC-14.2 fix was found after seeing the failures.** The general rule (name the field the test reads) still has to be tested on fresh messages.
- **The consistency check is a model too.** About a quarter of its flags on the hand-checked cases were too strict, and that hand check was done by the operator, not by an independent reviewer.
- **Tests are the spec's shadow, not the spec.** The spec says the best distance in OVERFLOW updates live. Four of the thirteen complete builds do not do it, and still pass all 165 tests, because no test checks it.
- **Costs** are the API-equivalent figures reported by Claude Code for each call, not an invoice.

## Play it, then run it

The game you can play is the build produced by one of the three v2 runs. It passes all 165 tests and an automated playthrough on desktop and on a simulated phone, with no console errors. The only change made by hand: two tap-to-start buttons, because the spec only defined keyboard controls and you could not start a game on a phone.

- **Play SPARK RUN:** [popoloni.github.io/articles/play/spark-run](https://popoloni.github.io/articles/play/spark-run/)
- **Controls:** Enter or *Play SPARK RUN* for the classic maze; E or *Play OVERFLOW* for the endless mode. Arrows or WASD to move (swipe or the on-screen pad on a phone), V to toggle the 3D view, C to change camera.

The companion package, **three-loop-v2**, contains the controller with all three loops, the dreaming and spec-check code, the spec, the 165 hidden tests and the 3D game the runs start from. One v2 run from M13 to M20 costs roughly a dollar of Haiku usage. Point it at the seed, go to sleep, and read the governance log in the morning.

- **Code:** [the companion folder on GitHub](https://github.com/popoloni/articles/tree/main/Medium/261128_three_loops_tested), with a guide to running it in its README.
- **Full data:** every hash-chained governance log, cost ledger, memory store and dream from the experiment is in its [evidence folder](https://github.com/popoloni/articles/tree/main/Medium/261128_three_loops_tested/evidence), with the analysis scripts that turn them into the numbers above.

In the first article I wrote that the real objective is not to engineer agents that never fail, but to engineer systems that extract value from failure without endlessly paying for it.

Real agents taught me the corollary. The most valuable failures were not the agent's. They were mine: a sentence in a test, a number I made up, a gate that measured noise. **Build loops that can surface those failures, and keep a human close enough to fix them.**

## Go deeper: *Loop Engineering for AI Agents*

This experiment put a third level of governance to the test. The loops underneath it are covered in full in my book, [**Loop Engineering for AI Agents**](https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404), published by Packt, where they are designed, built, costed and chosen one chapter at a time:

- **Foundations and critical assessment:** contracts that turn an objective into bounded, verifiable work, and governance templates for deciding when a loop deserves trust. In this experiment, the frozen spec and the hidden tests played that role.
- **The organization becomes a loop:** who owns which decision once loops do the work. Here, the decisions that mattered most (a test message, a threshold) were exactly the ones no loop could make.
- **The economics of loop engineering:** economic models and a worked case for the question behind this article's break-even: when does autonomy pay for itself?
- **The Ralph loop:** the controller behind Loop 1, taken seriously, with working listings.
- **Building a full local AI loop:** control policies and local models, assembled into a complete stack.
- **Choosing the right loop:** mechanisms matched to use cases, so you build the loop your problem needs rather than the one in fashion.

Every chapter has companion material (listings, templates and figures) in the book's [GitHub repository](https://github.com/popoloni/loopeng4aiagents).

If this article made you want to run loops on your own code rather than just read about them, start there.

**→ [Get *Loop Engineering for AI Agents* from Packt](https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404)**

### References

- Papalini, E. (2026). *Beyond the Loop: The Three-Loop Architecture for AI Agents.* [Article](https://popoloni.github.io/articles/read/three-loop-architecture-for-ai-agents/) · [Companion](https://github.com/popoloni/articles/tree/main/Medium/261127_three_loop_engineering).
- Papalini, E. *Loop Engineering for AI Agents.* Packt. [Book](https://www.packtpub.com/en-it/product/loop-engineering-for-ai-agents-9781808766404) · [Companion repository](https://github.com/popoloni/loopeng4aiagents).
- Anthropic. [Dreams](https://platform.claude.com/docs/en/managed-agents/dreams), Claude Managed Agents documentation.
- Anthropic. [Run Claude Code programmatically](https://code.claude.com/docs/en/headless) (`claude -p`).
- [Pac-Man 256](https://pacman.fandom.com/wiki/Pac-Man_256), the endless game that inspired OVERFLOW.

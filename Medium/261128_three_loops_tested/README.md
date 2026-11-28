# The Three Loops, Tested: article and runnable companion

Companion for **The Three Loops, Tested** by Enrico Papalini (November 2026), the follow-up to [*Beyond the Loop: The Three-Loop Architecture for AI Agents*](../261127_three_loop_engineering/README.md).

The first article demonstrated the three-loop architecture with a scripted replay. This one runs it with real Claude Haiku agents. Working from a written spec, the agents build SPARK RUN, a 3D maze game, and then OVERFLOW, its endless mode. 165 hidden tests judge their work. A third loop *dreams* between tasks and writes the memory the next task reads. This folder holds everything needed to read, play, check and rerun it:

- **Read:** [`article.md`](article.md), or the reading copy on the [article site](https://popoloni.github.io/articles/read/three-loops-tested/).
- **Play:** the game built by a v2 run, at [popoloni.github.io/articles/play/spark-run](https://popoloni.github.io/articles/play/spark-run/), or open [`game/index.html`](game/index.html) locally.
- **Check:** every governance log, cost ledger, memory store and dream behind the numbers, in [`evidence/`](evidence/README.md).
- **Run:** the three-loop v2 controller, below.

## What's in this folder

```
article.md, article.html     the Medium draft, and a self-contained reading copy (./build_article.sh)
PUBLICATION.md               title, tags, figure and table placement, social copy, pre-publication checklist
figures/                     Figures 1–8 (PNG, 2x) · tables/ for Medium · src/ scripts that rebuild them
game/                        the finished game from one v2 run (passes all 165 tests); README lists the controls,
                             HAND_CHANGES.diff shows the only hand edit (tap-to-start buttons)
harness/                     the three-loop v2 controller
  loop.py                    L1 executor, L2 progress control, hash-chained governance log, cost ledger
  l3.py                      L3: dreams, store review, SPEC-consistency check, deterministic filtering (and the v1 gate)
  trajectory.py              runs v2 trajectories: build milestone by milestone, dream, check, carry the memory forward
  charter_v2.json            the operator's charter: model, tools, permissions, budgets, limits, dreaming settings
  charter.json, charter_l3.json, rules.json, policies/   v1 settings, kept for comparison and the unit tests
  selfcheck/, tests/         the self-check handed to the agent, and the controller's unit tests (no model calls)
spec/                        SPEC.md: 20 milestones with acceptance criteria, maze and chunk templates
acceptance/                  the 165 hidden Playwright tests (never shown to the agents) and their runner
seed/                        the 3D game after M1–M12, built by Haiku agents: the starting point of every run
examples/memory-after-M20/   the memory the v2 run had dreamed by the end, after the SPEC check
tools/feedback_lint.py       static check: does each test failure message name the field it reads?
evidence/                    the validation data, analyses, harness variants and scripts (see its README)
```

## The three loops in this controller

| Loop | Job | Where it lives |
| --- | --- | --- |
| **L1, execution** | A headless coding agent (`claude -p --model haiku`) edits the game in its own workspace | `harness/loop.py` → `ClaudeExecutor` |
| **L2, progress control** | Runs the hidden acceptance suite after every attempt. Retries with the failing test messages, rolls back to the best state, switches once to a REPAIR strategy and escalates after 2 attempts without progress | `harness/loop.py` → `Run.episode` |
| **L3, learning** | After every accepted milestone, a *dream* rereads that milestone's sessions and the current memory, then writes a new memory store. A SPEC-consistency check deletes any line that contradicts the spec, and the next milestone reads the checked memory | `harness/l3.py` → `run_dream`, `review_store`, `spec_lint`, `filter_store`; wired in `harness/trajectory.py` |

### The six v2 changes, and which ones are in this code

| Loop | v2 change | Here | Where |
| --- | --- | --- | --- |
| L2 | Failure messages name the field the test reads and its preconditions | yes (AC-14.2, the message behind 4 of 5 escalations) | `acceptance/m14.mjs`; lint your own suite with `tools/feedback_lint.py` |
| L2 | The test's call trace is added to the feedback | tested separately | `evidence/harness-variants/l2-call-trace` |
| L3 | Dream after every accepted milestone, with no arbitrary size cap | yes | `charter_v2.json` → `l3.dreams.max_store_chars` = 50,000. The dream brief still *asks* for about 10,000 characters (`target_store_chars`), but only stores above 50,000 are rejected |
| L3 | SPEC-consistency check before memory is used; flagged lines are deleted by plain code | yes | `l3.spec_lint`, `l3.filter_store` |
| L3 | Adoption gate on tasks that really fail at the start, with a threshold calibrated on A/A noise | a design rule derived from Phase 1 | the v1 gate is `l3.Experiment`. In v2 runs a dreamed store is adopted once it passes the automatic review and the SPEC check, as in the validated configuration |
| L3 | Memory carried across runs on the same spec | yes, `--memory` | `harness/trajectory.py`. The carried store goes through the same review and SPEC check as a fresh dream |

## Run it

### Requirements

- **Claude Code CLI** (`claude`), signed in with a subscription or an `ANTHROPIC_API_KEY`. The harness calls `claude -p` with `--model haiku`, `--tools`, `--allowedTools`, `--permission-mode acceptEdits`, `--strict-mcp-config`, `--no-session-persistence` and `--max-budget-usd`. The validation used Claude Code 2.1.332. If your plan hits a usage limit, the harness waits for the reset and retries the same call.
- **Python 3.10+**, standard library only (`pytest` for the unit tests).
- **Node.js 18+ and Playwright with Chromium**, for the acceptance suite.
- **Linux or macOS** (the verifier uses `fcntl`; on Windows use WSL).

```sh
npm install                      # playwright, from package.json
npx playwright install chromium
```

### Quick start

Run these from this folder. Keep run folders outside the repository, as below.

```sh
# 0. The finished game passes the whole suite (no model calls, about 2 minutes)
node acceptance/run.mjs --game game --out /tmp/game_check.json

# 1. Unit tests of the controller (no model calls)
python3 -m pytest -q harness/tests

# 2. Smoke run: one v2 trajectory, one milestone, dream and SPEC check included (about 10 minutes, $0.30)
python3 harness/trajectory.py --run ~/three-loop-runs/smoke --seed seed --replicates 1 --milestones M13

# 3. The full v2 experiment: 3 trajectories, M13 → M20
python3 harness/trajectory.py --run ~/three-loop-runs/v2 --seed seed

# 4. Start from a memory dreamed in an earlier run (v2: memory carried across runs)
python3 harness/trajectory.py --run ~/three-loop-runs/v2-carry --seed seed --replicates 1 --memory examples/memory-after-M20
```

Command 4 was run before publication. M13 was accepted on the second attempt, followed by a new dream and a clean SPEC check: $0.32 in 11 minutes.

- **Costs.** In the validation, one complete v2 trajectory (M13 → M20) cost $0.93–$1.10 at API prices: agent work plus about $0.20 of dreaming and checking. Three trajectories run in parallel. `charter_v2.json` caps a run at $10 in total and at $1 per agent call; set your own limits.
- **Interrupted?** Run the same command again. The run resumes from `state.json`, and refuses to resume if the spec, the tests, the charter or the overrides changed since it started.
- **Isolation.** The agents run `node` scripts on your machine. For an unattended run, use a container or a throwaway VM. They are told not to look outside their workspace and their tools are restricted, but nothing enforces that beyond Claude Code's own permissions, so keep run folders away from `acceptance/`. The harness does not pass `--bare`, so the agents also load your `~/.claude` settings, hooks and CLAUDE.md. Run from a clean user account if you want the same conditions as the experiment.

### Reading a run

| Path in the run folder | What it holds |
| --- | --- |
| `governance.jsonl` | every decision (attempts, rollbacks, strategy switches, escalations, dreams, checks), in a hash-chained log |
| `ledger.jsonl` | the cost of every agent, dream and check call |
| `trajectory_results.json` | per trajectory: completed or not, attempts and cost per milestone, the dream log |
| `lanes/T-v2-N/` | the game each trajectory built. Open `index.html` in a browser |
| `episodes/<key>/attempt_NN/` | the prompt, full agent transcript, verifier results and code snapshot of each attempt |
| `dreams/<id>/` | the dream brief, its transcript and its resource record |
| `memory/<store>/` | every memory store; `<store>f/` is the store after the SPEC check, and `<store>f.lint.json` lists what was removed and why |

### Using it on your own project

This is a research harness, and SPARK RUN is wired into it in a few places. Porting it takes an afternoon, not a config change:

1. **Spec.** `loop.py` reads milestones from `spec/SPEC.md` as headings `### M<n> — <title>`, and criteria as `**AC-n.m** [class]`. `MILESTONES`, `SPEC_FILES` and `DELIVERABLE` are at the top of `loop.py`.
2. **Acceptance runner.** Anything that accepts `--game <dir> --milestones M1,M2 --out results.json` and writes `{"results": [{"id", "milestone", "pass", "message", "cls"}]}` will do. Write the failure messages for the agent: name the field each assertion reads and the state it starts from. `tools/feedback_lint.py` flags the assertions that don't.
3. **Prompts.** `BUILD_INTRO`, `REPAIR_INTRO` and `RULES_OF_ENGAGEMENT` in `loop.py`, `DREAM_BRIEF` and `LINT_PROMPT` in `l3.py`, and `l3.dreams.instructions` in the charter all mention the game. Rewrite them for your product.
4. **Charter.** Set the model, tools, Bash allowlist, budgets and milestones in a copy of `charter_v2.json`. It is the operator's contract: the controller refuses to resume a run whose charter changed.

## Rebuilding the article assets

```sh
python3 figures/src/charts.py                          # Figures 3–8 from evidence/analysis (matplotlib)
node figures/src/shots.mjs game /tmp/spark-shots       # raw game screenshots (Playwright)
python3 figures/src/compose_screens.py /tmp/spark-shots figures   # Figures 1–2 (Pillow)
python3 figures/build_tables.py                        # table images for Medium (Python Playwright)
./build_article.sh                                     # article.html (Pandoc)
```

`charts.py` reproduces Figures 3–8 byte for byte from the evidence. The screenshots depend on the browser's rendering, so Figures 1–2 may differ by a few pixels.

## What the data does and does not show

- Loop 2 took first-try acceptance from 82% to 97% over 180 milestone episodes.
- Dreamed memory cut the cost of real work to about 0.4×.
- The SPEC check cut contradictions in the memory from 1.9 to 0.3 per store.
- v2 completed 3 of 3 trajectories, against 9 of 13 for the v1 variants.

The SPEC check is itself a Haiku call, so its flags vary from run to run. On the hand-checked cases, about a quarter of its flags hit notes about the code rather than real errors.

All of this is one project, one model (Haiku) and small samples. Only the cost reduction is significant on its own (p = 0.006); the rest is indicative. Treat it as a direction to test on your own work, not as a benchmark.

SPARK RUN is an original game written for this experiment. OVERFLOW is inspired by *Pac-Man 256*, but uses none of that game's names, characters, art, maze, sounds or text.

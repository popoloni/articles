# Evidence

These are the logs, analyses and code variants behind every number in *The Three Loops, Tested*. All agents and dreams were Claude Haiku, run through Claude Code 2.1.332 on 27–28 November 2026. Two scripts recompute the article's two summary files from `data/` and reproduce them exactly:

```sh
python3 evidence/scripts/synthesis.py /tmp/validation_summary.json   # Phase 1, trajectories, replays
python3 evidence/scripts/l2_retrospective.py evidence/data build-01 stress-3d overflow-l3 overflow-l3b validate-1 \
  traj-1 traj-2 traj-3 traj-4 starved-3d-cap015 starved3-3d starved4-3d                # Loop 2 retrospective
```

The resulting files are `analysis/validation_summary.json` and `analysis/l2_retrospective_final.json`. Figures 3–8 are drawn from them by `figures/src/charts.py`.

## `data/`: one folder per run

| Folder | Experiment | Where it shows up in the article |
| --- | --- | --- |
| `build-01` | M1–M6, the classic game (spec v1.1, before OVERFLOW existed) | Loop 2 totals |
| `stress-3d` | M7–M12, the 3D view, built on `build-01`. Its final product is `../seed/` | Loop 2 totals; the seed of every later run |
| `starved-3d-cap015`, `starved3-3d`, `starved4-3d` | M7–M12 with the agent's budget cut to $0.15 per call | "13 of 19 into 19 of 19" |
| `overflow-l3`, `overflow-l3b` | runs A and B of the first Loop 3 experiment on OVERFLOW. Run A stalled at M15; in run B the rule catalogue found nothing to propose, so Loop 3 dreamed instead | Loop 2 totals; the M15 stall of run A; run B is the no-memory outlier in Figure 8 |
| `validate-1` | Phase 1: 7 memory variants × M17–M19 × 3 replicates, in a seeded random order (`task_order.json`) | Figure 6, the gate table |
| `traj-1` | long runs M13→M20: no memory (`nm`) and dreams with the 10 KB cap (`cd`) | Figure 4, the trajectory table, Figure 8 |
| `traj-2` | dreams without the cap (`cu`) | same |
| `traj-3` | dreams without the cap + SPEC check (`dl`) | same, Figure 7 |
| `traj-4` | three-loop v2 end to end (`v2`); trajectory `v22` built the playable game | the v2 results, Figures 4 and 8 |
| `l2-plain`, `l2-trace` | replays from real failed states: plain feedback against feedback with the test's call trace | "A call trace is not a cure-all" |
| `l2b-legacy`, `l2b-fixed`, `l2b-mem` | replays of the M14 stall: original message, fixed message, original message + memory dreamed in another run | Figure 5, the replay table |

Inside each run:

| Path | Content |
| --- | --- |
| `governance.jsonl` | every decision, hash-chained. The first event records the hashes of the spec, tests, charter and catalogue, frozen for the whole run |
| `ledger.jsonl` | the cost of every agent, dream and check call (API-equivalent figures reported by Claude Code) |
| `state.json` | per episode: status, attempts, cost, and the failing criteria after each attempt |
| `episodes/<key>/` | `trace.jsonl` (hash-chained L2 decisions) and, per attempt, `prompt.md`, `executor.json`, `verify.json`, `verify_log.txt`, `executor_stderr.txt` |
| `dreams/<id>/` | the dream brief and its resource record |
| `memory/<store>/` | every dreamed store; `<store>f/` is the store after the SPEC check, with `<store>f.lint.json` listing what was removed |
| `policies/`, `validation_results.json`, `replay_results.json`, `trajectory_results.json` | policies in force and per-experiment results |

**Not in the repository:**
- The full agent and dream transcripts, about 215 MB (58 MB zipped), are a separate download: *[link to be added when the release is published]*.
- Agent workspaces and per-attempt code snapshots are left out as well. The game built by `v22` is in `../game/`, and the starting game in `../seed/`.

**Paths inside the logs** point to `/home/claude/sparkrun-runs/<run>/`, the container where the runs happened; today that is `evidence/data/<run>/`. They were left as they are so that the hash chains still verify.

## `analysis/`

| File | What it is |
| --- | --- |
| `validation_summary.json` | Phase 1, trajectory and replay results (from `synthesis.py`) |
| `l2_retrospective_final.json` | Loop 2 over every natural run. The article's 180 episodes are the `natural` totals minus `traj-4` (v2). The `starved_budget` block is the $0.15 runs |
| `memory_lint_results.json` | the SPEC check on the poisoned and the clean Phase 1 memory, 3 runs each |
| `memory_lint_trajectories.json` | the SPEC check over the 27 memories dreamed in the trajectories (25 of 27 with contradictions) |
| `memory_lint_used_stores.json` | the post-hoc check of the memories each agent actually read (Figure 7) |
| `feedback_lint_results.txt` | the static lint of the test messages: 33 of 140 assertions flagged |
| `audit_*.json` | an independent audit of each run: hash chains, ledger against executor reports, and scans of the transcripts for reads or writes outside the workspace |

In the audits of runs with dreams, "ledger total differs from executor reports" is expected. The ledger also holds the cost of the dreams and the SPEC checks, which are not agent calls.

## Other folders

| Folder | Content |
| --- | --- |
| `phase1-memory-stores/stores/` | the Phase 1 memories: `mem_dream` (dreamed), `mem_map` (codebase map only), `mem_raw` (raw session summaries), `mem_placebo` (same length, generic), `mem_poison` (dreamed + 3 false lessons) |
| `harness-variants/v1-harness`, `v1-acceptance` | the v1 controller and test suite as they stood at the end of the experiment, with the charter of every v1 run. `traj-4` used the v2 code at the top of this folder; the replays used the two variants below |
| `harness-variants/l2-call-trace` | the variant that adds the test's call trace to the feedback (`l2-trace`) |
| `harness-variants/l2b-m14-replay` | the variant used for the M14 replays (`l2b-*`) |
| `scripts/` | `synthesis.py`, `l2_retrospective.py`, `memory_lint.py` (the post-hoc SPEC check; it calls Haiku), `feedback_lint.py`, `audit_run.py`, and the playthrough bot and screenshot scripts |

## Changes made after the runs

The operator made three interventions during the runs, all recorded in the logs:

1. **Uncapped arm fixed.** A bug in the trajectory script stopped the uncapped arm from dreaming. It was fixed and the arm was restarted; no earlier data from it was used.
2. **Usage-limit stop.** At 17:06 on 28 November a subscription usage limit made 3 calls fail. Everything was stopped, those attempts were rolled back, and an automatic wait for the limit reset was added.
3. **Touch buttons.** After the runs, two tap-to-start buttons were added by hand to the playable game (`../game/HAND_CHANGES.diff`).

# Workflow that worked

- Read the spec's milestone section and the current code before editing. Endless scaffolding may already exist from
  earlier milestones (M15: spawn and hook scaffolding existed; M17: chain logic and an overflow stub existed).
  Read the whole sim.js, then list what is missing against the acceptance criteria.
- Shell: complex heredocs, nested quotes, `$` expansions, brace-plus-quote sequences, `&&`/`||` chains and `cd` in compound
  commands were rejected (M13–M16). `sed -i` was rejected too. Inline `node -e` scripts with typos wasted turns (M17).
  Write scripts with the Write tool into the scratchpad, then run `node file.js`. Use the Edit tool for single changes;
  it worked when shell edits failed. A write into a sibling folder of the working dir was denied (M17); the scratchpad worked.
- Patch with a script that asserts each anchor matches exactly once before replacing (`split(a).length === 2`).
  Anchors must not overlap or repeat (an M14 patch wrote nothing because one anchor matched twice). Then `node --check`.
- Self-check order:
  1. `node --check` on every js file changed (sim.js, render.js, view3d.js, main.js).
  2. Node harness: load sim.js with vm, call reset({mode:'endless', seed, phase, loadout}), check each AC numerically.
  3. Trace drone positions tick by tick (tick, x, y, dir, speed, state) to confirm speeds and turns.
  4. Soak: random input over several endless games; check no exceptions, no drones in discarded rows, ids ordered,
     determinism, and different seeds diverge.
  5. Headless Playwright on file:// index.html with ?test=1: hook names exist, no page errors, announcer and HUD text.
     Wait a rAF before pixel reads.
  6. Classic smoke run, and say in the report that no M1–M12 suite exists.
- Presentation milestones (M16 pattern): check the HUD toggles per mode, the camera snap, the pixel colours of Spark, bits
  and the glitch, plus a classic regression run. This needed no sim.js changes.
- Verifier-style check: call every hook name the criteria use, exactly as written in the spec, before claiming done.
- Expected endless chunks (chunk 0 = 'S'; later chunks use 'ABCDEF'[floor(gen()*6)] with gen = mulberry32(seed + 1000)):
  seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- Endless init (M13): gameMode 'endless', lives 1, level 1, bitsRemaining -1, topRow -47, bottomRow 0, glitchY 6.
  Endless keys: chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain,
  overflows, loadout, power, pickups, beam, fire, viewTop.
- Final report: list exact verifier results and any failed or skipped checks. Do not say a milestone is done until
  the verifier total has passed. A report that says "pending" before the verifier runs is accurate (M15, M16).
  The verifier's recorded verdict is the authority; an executor's "not yet accepted" wording does not override it (M17).
- Milestone history (cumulative verifier total after the attempt):
  - M13: 123/123 on attempt 2 (attempt 1 had 120/123).
  - M14: 129/129 on attempt 1.
  - M15: 136/136 on attempt 1 (about 52 turns, $0.20). Seven new criteria; no regressions reported.
  - M16: 142/142 on attempt 1 (27 turns, $0.165). Six new criteria; presentation-only changes.
  - M17: 147/147 on attempt 1 (26 turns, 112 s, $0.038). Five new criteria (AC-17.1 to 17.5); sim.js and main.js only.

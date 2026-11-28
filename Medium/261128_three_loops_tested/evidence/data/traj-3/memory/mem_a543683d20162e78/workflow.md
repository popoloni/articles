# Workflow that worked

- Read the milestone section and all of sim.js first. Endless scaffolding may exist from earlier milestones. List gaps per criterion.
- Use Edit for single changes. For scripted patches, assert each anchor matches exactly once before replacing.
- Shell rejected M13–M20 commands with heredocs, nested quotes, `$(...)`, `&&`/`||`/`;` chains, `cd` or `timeout` in
  compound commands, `sed -i`. Write scripts with the Write tool into the scratchpad and run one plain `node file.js`.

Self-check order:
1. `node --check` on every changed js file.
2. Node vm harness: reset({mode:'endless', seed, phase, loadout}); check each criterion numerically.
3. Trace drone positions tick by tick (tick, x, y, dir, speed, state).
4. Soak: random input over several endless games (no exceptions, no drones in discarded rows, deterministic, seeds
   diverge), plus one long game with freezeGlitch.
5. Determinism: two pages, each in a fresh browser context.
6. Timing: step() and 3D render() while playing.
7. Pickups: confirm collection by steering onto P tiles, not only debug.givePower.
8. Headless Playwright on file:// index.html?test=1: hook names exist, no page errors, announcer and HUD text.
9. Call every hook name the criteria use, exactly as written in SPEC, before claiming done.
10. Classic smoke run. Say that no M1–M12 suite exists.
11. Presentation milestones (M16): HUD per mode, camera, pixel colours, classic regression.
12. Integration milestones (M20): if checks pass on existing code, report it without editing.

Reporting:
- Give exact verifier totals and any failed or skipped checks. Don't call a milestone done until the verifier passes.
  The verifier is the authority; an executor's own headless run is not (M19).
- Verifier totals (attempt 1 unless noted): M13 123 (attempt 2; attempt 1 was 120/123), M14 129, M15 136 (~$0.20),
  M16 142 (~$0.17), M17 147 (26 turns, $0.038), M18 154 (34 turns, $0.166), M19 160 (25 turns, 116 s, $0.028),
  M20 165 (41 turns, 186 s, $0.040; no game-file edits).

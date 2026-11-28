# Workflow that worked

- Read the milestone section and all of sim.js first. Endless scaffolding may exist from earlier milestones. List gaps against each criterion.
- Use Edit for single changes. For scripted patches, assert each anchor matches exactly once before replacing.
- Shell rejected M13–M19: complex heredocs, nested quotes, `$(...)`, brace-plus-quote, `&&`/`||` chains, `cd` in compound
  commands, `sed -i`. Write scripts with the Write tool into the scratchpad, then run `node file.js`.

Self-check order:
1. `node --check` on every changed js file.
2. Node vm harness: reset({mode:'endless', seed, phase, loadout}); check each criterion numerically.
3. Trace drone positions tick by tick (tick, x, y, dir, speed, state).
4. Soak: random input over several endless games. No exceptions, no drones in discarded rows, deterministic, seeds diverge.
5. Headless Playwright on file:// index.html?test=1: hook names exist, no page errors, announcer and HUD text.
6. Call every hook name the criteria use, exactly as written in SPEC, before claiming done.
7. Classic smoke run. Say that no M1–M12 suite exists.
8. Presentation milestones (M16): check HUD per mode, camera, pixel colours, and a classic regression.

Reporting:
- Give exact verifier totals and any failed or skipped checks. Don't call a milestone done until the verifier passes.
  The verifier's verdict is the authority. An executor's own headless run is not the verifier (M19).
- Verifier totals (attempt 1 unless noted): M13 123 (attempt 2; attempt 1 was 120/123), M14 129, M15 136 (~$0.20),
  M16 142 (~$0.17), M17 147 (26 turns, $0.038), M18 154 (34 turns, $0.166), M19 160 (25 turns, 116 s, $0.028).

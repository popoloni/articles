# Workflow that worked

Reading the spec (SPEC.md ~73 KB; never `cat` it):
- `grep -n '^#'`, then `sed -n` only the needed ranges (M18: section 14 AC-18.x, roughly lines 694–830; loadout and hook lines. M19: AC-19.x near line 596, section 14 near line 694).
- Map each `AC-n.m` to its code: the exact observable field (base or effective) and the render path (2D render.js or 3D view3d.js).

Finding code: grep names first (`chain|overflow|viewTop|glitch|hud-|endless|pickup|power|bestDistance|KeyE|announc`), then read in ranges. Costs: M17 26 turns $0.032; M16 23 turns $0.095; M15 42 turns $0.288; M18 a1 37 turns $0.204; M18 a2 23 turns $0.027; M19 a1 23 turns $0.024.

Editing:
- Targeted Edits. Keep classic unchanged; guard new logic with `gameMode === 'endless'`.
- Avoid whole-file rewrites of render.js or sim.js.

Self-checks that caught real problems:
- Node script on the real js with a stub `window`; `window.SparkSim.create` for sim checks.
- Playwright on index.html over file://: one check per AC (pixels, fields, announcer, HUD shown in endless and hidden in classic); no page errors. For rendered ACs, sample the real pixel.
- Fresh reset per section; `reset({mode:'endless', seed:1, phase:'playing'})` for probes.
- Classic-after-endless diff; 3000 classic ticks against a fresh run; static greps (no external URLs, Math.random, eval).
- Before done: verifier-style pass over every AC and earlier milestones' checks.
- M19 a1 ran the Playwright check twice: the first run failed only on the agent's own field path (see pitfalls 15); after fixing the read, all checks passed and the 3D KeyE start was checked separately.

Pattern: attempts passed when the agent grepped for existing code and checked each AC's exact field and render path. Attempts that skipped a hook, the render path, or declared done early failed (M13, M14, M18 a1). Most of the endless state already existed by M19, so grep-first kept the work to the shell.

Soak and determinism (M20 a1, 165/165):
- One Playwright script with a mode argument (`soak`, `det`, `classic`, `timing`), run with `node`. Check `ERRORS: []` and no page errors.
- Soak: invulnerable, reset on game over, per-tick invariant checks, and a report of powerupsSeen and power types (see pitfalls 16).
- Determinism: per-tick state and camera hashes on fresh pages for two seeds, one flat and one with the chase camera.
- Static check: grep `js/` for `Math\.random|\beval\b|new Function|https?://` (no matches in M20).
- Hook surface: grep main.js for `SparkRun|getState|getCamera|step\(|render\(|debug|reset`.
- If the code already passes, change nothing and report the harness results.

Costs add: M20 a1 23 turns $0.024.

Tooling:
- Heredocs with braces or quotes were rejected (M19 a1 too). Write scripts with the Write tool; run `node <file>` alone (compound bash and `cd` need approval).
- Writes outside the working folder were refused (M17, M18 a2). Keep scripts inside it and delete them before finishing (M19 a1 removed its check scripts and listed the folder).

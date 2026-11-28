# Workflow that worked

Reading the spec (SPEC.md ~73 KB; never `cat` it):
- `grep -n '^#'`, then `sed -n` only the needed ranges (M18: section 14 AC-18.x, roughly lines 694–830; loadout and hook lines).
- Map each `AC-n.m` to its code: the exact observable field (base or effective) and the render path (2D render.js or 3D view3d.js).

Finding code: grep names first (`chain|overflow|viewTop|glitch|hud-|endless|pickup|power`), then read in ranges. Costs: M17 26 turns $0.032; M16 23 turns $0.095; M15 42 turns $0.288; M18 a1 37 turns $0.204; M18 a2 23 turns $0.027.

Editing:
- Targeted Edits. Keep classic unchanged; guard new logic with `gameMode === 'endless'`.
- Avoid whole-file rewrites of render.js or sim.js.

Self-checks that caught real problems:
- Node script on the real js with a stub `window`; `window.SparkSim.create` for sim checks.
- Playwright on index.html over file://: one check per AC (pixels, fields, announcer, HUD shown in endless and hidden in classic); no page errors. For rendered ACs, sample the real pixel.
- Fresh reset per section; `reset({mode:'endless', seed:1, phase:'playing'})` for probes.
- Classic-after-endless diff; 3000 classic ticks against a fresh run; static greps (no external URLs, Math.random, eval).
- Before done: verifier-style pass over every AC and earlier milestones' checks.

Pattern: attempts passed when the agent grepped for existing code and checked each AC's exact field and render path. Attempts that skipped a hook, the render path, or declared done early failed (M13, M14, M18 a1).

Tooling:
- Heredocs with braces or quotes were rejected. Write scripts with the Write tool; run `node <file>` alone (compound bash and `cd` need approval).
- Writes outside the working folder were refused (M17, M18 a2). Keep scripts inside it and delete them before finishing.

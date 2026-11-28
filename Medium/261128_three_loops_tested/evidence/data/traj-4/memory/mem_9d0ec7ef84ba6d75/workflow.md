# Workflow that worked

Reading the spec (SPEC.md ~73 KB; never `cat` it):
- Run `grep -n '^#'`, then `sed -n` only the needed ranges:
  - M13: 3, 14, AC-13.x, AC-20.4. M14: 14, AC-14.x. M15: 6, 7.5, 14.4–14.5.
  - M16: "M16 — Endless views" (AC-16.x). M17: 14 (AC-17.x), 14.10 (hooks), 7.11 (score).
- Map each `AC-n.m` to its code and note the exact observable field and whether it is base or effective.

Finding code: grep names first (`chain|overflow|viewTop|glitch|hud-|gameMode|endless`), then read in ranges. M17 took 26 turns, $0.032; M16 took 23 turns, $0.095; M15 took 42 turns, $0.288.

Editing:
- Targeted Edits. Keep classic unchanged; guard new logic with `gameMode === 'endless'`.
- Put new static data in its own js file loaded from index.html.
- Avoid whole-file rewrites of render.js or sim.js.

Self-checks that caught real problems:
- Node script loading the real js with a stub `window`; use `window.SparkSim.create` for sim checks.
- Playwright against index.html over file://: one check per AC (pixels, fields, announcer text, HUD shown in endless and hidden in classic), and no page errors (M17: `errors: []`).
- Probe with `reset({mode:'endless', seed:1, phase:'playing'})`; `ready` does not move the glitch or Spark.
- Fresh reset per section. Stress: 20,000 ticks per mode, no exceptions.
- Classic-after-endless diff; 3000 classic ticks against a fresh run.
- Static greps: no `https?://` outside SVG, no `Math.random`, no `eval`/`new Function`.
- Before reporting done, run a verifier-style check of every AC and rerun earlier milestones' checks.

Pattern across milestones: attempt 1 passed (M15, M16, M17) when the agent grepped for existing code and checked each AC's exact field. Failed or overclaimed attempts (M13, M14) skipped a hook call or declared completion before checking the field.

Tooling:
- Heredocs with braces or quotes were rejected: write scripts with the Write tool and run `node <file>` as one command. Keep check scripts out of `js/` and `index.html`.
- Compound bash (`&&`, `;`, pipes, `cd`, `$(...)`) triggers approval.
- A Write outside the working folder was refused (M17); keep scripts inside it.

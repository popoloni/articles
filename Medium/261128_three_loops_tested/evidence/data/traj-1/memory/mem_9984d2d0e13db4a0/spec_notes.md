# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- `SPEC.md` is the single source of truth. M13–M20 add endless mode OVERFLOW (section 14). Acceptance criteria are in section 11, grouped by id (AC-13.x generation, scoring, AC-14.x glitch, AC-15.x drones, AC-16.x endless views, AC-17.x chain scoring, AC-18.x power-ups). M16 starts at about line 569 ("### M16 — Endless views").
- AC tags matter: `[hook-contract]` ACs need the named debug hooks to exist; `[dom]` ACs check the rendered HUD/page; `[ai]` ACs check drone behaviour.
- The debug-hook table near `debug.eatBits(n)` (about line 143) lists the hook names the verifier calls. Check it, not only the ACs.
- A3: no network, no `http(s)://` URLs in `index.html`, `css/`, `js/` (the SVG namespace is the only exception). A5: gameplay randomness only from the seeded generator.
- Section 14.11: seven chunk templates (S, A–F), 16 rows x 27 characters each. Copy by script.
- Section 13.6: while the view is `3d` the scene draws every frame, including test mode; in `2d` nothing draws and `stats().draws` does not increase. 3D: `depth < 0.05` means no projection; `f = (H/2)/tan(fov/2)`.
- Drones (7.1–7.5): states `active`, `frightened`, `returning`, `asleep` (sleepers start asleep).
- Drone decision rule (7.5): at each tile centre an `active` or `returning` drone picks from walkable neighbours, excluding the reverse of its current `dir`, using the rule's distance criterion toward its target. Work the choice out per tile when writing expected paths.
- Targets as implemented in M15: hunter chases Spark's tile at speed 6.5; pincer reflects the hunter's position through the first drone; scout aims about 4 tiles ahead of the hunter.
- Chain (AC-17.2): entering an empty tile breaks the chain; cores and pickups neither add to nor break it.
- Power-ups (M18; implemented and accepted by the verifier 154/154, so check SPEC wording before changing):
  - Six types: laser, freeze, bomb, stealth, fire, magnet. Default loadout laser, freeze, bomb. An invalid loadout (wrong length, duplicate, unknown type) falls back to the default. Pickups cycle through the loadout.
  - A collected power lasts 360 playing ticks, emits `powerup`, and ends with `powerEnd`. Collecting another while one is active is a big bit: +60 ticks (cap 600), +50 score, chain +1, event `bigBit`.
  - Laser: a beam from Spark along its direction, up to 12 tiles, stopped by walls; drones in it are destroyed (+100, event `zapped`).
  - Freeze: every drone's speed is multiplied by 0.25.
- Glitch (M14, verified): starts at y=6, speed 2; does not move in `ready` or `paused`; moves speed/60 tiles per playing tick. Speed `min(6, 2 + 0.25 × floor(playTicks / 600))`. Catch-up ×3 when more than 20 tiles behind Spark. Contact when `glitchY − player.y < 0.5`: lives to 0, `death` with `cause:'glitch'`, phase `dying`; `invulnerable` does not block it.
- Check exact tick and event semantics in the spec before asserting.

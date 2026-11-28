# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- `SPEC.md` is the single source of truth. M13–M20 add endless mode OVERFLOW (section 14). ACs are in section 11, grouped by id (AC-13.x generation, AC-14.x glitch, AC-15.x drones, AC-16.x views, AC-17/18 chain and power-ups, AC-20.x soak). Find sections by grepping `### M` headers; line numbers drift.
- AC tags: `[hook-contract]` needs named debug hooks; `[dom]` checks rendered HUD/page; `[ai]` checks drone behaviour; `[quality]` is static.
- The debug-hook table near `debug.eatBits(n)` lists hook names the verifier calls. Check it, not only the ACs.
- A3: no network; no `http(s)://` in `index.html`, `css/`, `js/` (SVG namespace excepted). A5: gameplay randomness only from the seeded generator. AC-12.5 repeats the static rules: no `Math.random`, `eval`, `new Function`.
- Section 14.11: seven chunk templates (S, A–F), 16 rows x 27 characters. Copy by script.
- Section 13.6: in `3d` the scene draws every frame, including test mode; in `2d` nothing draws and `stats().draws` does not increase. 3D: `depth < 0.05` means no projection; `f = (H/2)/tan(fov/2)`.
- Drone states: `active`, `frightened`, `returning`, `asleep` (sleepers start asleep). Decision rule (7.5): at each tile centre an `active` or `returning` drone picks from walkable neighbours, excluding the reverse of `dir`, by the rule's distance criterion toward its target.
- M15 targets: hunter chases Spark's tile at speed 6.5; pincer reflects the hunter through the first drone; scout aims about 4 tiles ahead of the hunter.
- Glitch (M14): starts at y=6, speed 2; static in `ready` and `paused`; moves speed/60 tiles per playing tick, speed `min(6, 2 + 0.25 × floor(playTicks / 600))`. Catch-up ×3 when more than 20 tiles behind Spark. Contact when `glitchY − player.y < 0.5`: lives to 0, `death` with `cause:'glitch'`. `invulnerable` does not block it.
- `highScore` = max(stored, current score), live, stored in `localStorage`. Exclude it from classic-after-endless comparisons (AC-20.4).
- Chain: every eaten bit, big bits included, adds 1. "Pickups neither add nor break the chain" (AC-17.2) means ordinary power-up pickups.
- Power-ups (AC-18.1/18.2): collecting gives 360 ticks (`powerup` event). The timer counts only `playing` ticks and ends with `powerEnd`. Pickup type = `loadout[(j + k) % 3]`; default, custom and invalid loadouts are covered.
- M20 ACs: AC-20.1 soak invariants; AC-20.2 determinism; AC-20.3 `step(3600)` fast; AC-20.4 classic-after-endless equals fresh classic (minus `highScore`); AC-20.5 repeats AC-12.5.

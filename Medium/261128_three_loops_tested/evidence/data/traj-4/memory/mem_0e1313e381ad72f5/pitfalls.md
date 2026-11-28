# Pitfalls that failed the verifier or cost attempts

Most failures were wrong expectations in the agent's own checks, or a path the checks never touched. Derive each expected value from the spec rule and the real state.

1. Missing debug hook (M13 a1: 120/123). `S.debug.clearDrones` did not exist. Call every spec-named hook through `S.debug.<name>`.
2. Template parser off by one: skip the opening fence after "Template `X`:", check 27x16.
3. Derived values must match the tick (M14 a1: 128/129): `glitchSpeed` must show ×3 when applied.
4. Self-check passed, verifier failed (M14 a1, M18 a1). Check each AC's exact field, and for rendered ACs the real pixel, before claiming done.
5. Render read a getState-only field (M18 a1: 153/154). Renderers read internal state; grep the stored name (`pickupType`).
6. Harness errors (M15 a1): wrong hook path; hunter one tile from pinned Spark (put it on Spark's tile); faller wall-step against the 7.5 rule; glitch crept up and killed Spark (fresh reset per section).
7. Maze and timing: check the maze before asserting a tile ((13,-6) wall stops Spark at y=-5). Freeze the glitch for speed tests. Spark needs ~5 ticks to leave a tile.
8. Full-file rewrite caused a classic regression (M16): classic read static MAZE. Prefer targeted Edits; diff classic after any rewrite.
9. Earlier suites not rerun (M16, M17). Run classic-after-endless diff and the 3000-tick classic compare every milestone.
10. Re-implementing existing logic (M17, M18, M19): grep first. Only the missing piece (overflow at 256; the M18 render; the M19 KeyE start, overlays, announcer, persistence) needed new code.
11. Bad fixture (M17 a1): pick a bit with an empty neighbour, eat one first, then walk Spark in tick by tick.
12. `debug.setChain(n)` does not fire overflow; eat the bit that reaches 256.
13. Pickup order must be generation order (M18 a1), caught by re-reading the spec.
14. Soak: reset on game over so 20,000 ticks really run; check invariants per tick.
15. Wrong field path in your own probe (M19 a1, script failures only): `bestDistance` was read at the top level of getState(), where it is null, instead of under `endless`. Print the object's keys before asserting a field.
16. Soak never reached pickups (M20 a1): the first 20,000-tick soak showed `powerupsSeen: 0`, so pickup invariants were untested. Bias input toward the nearest power-up and require powerupsSeen > 0 (after the fix in the same attempt, 23 were seen).
17. Timing number from a dead game (M20 a1): a 3600-tick `step` at ~6.7 ms meant the game ended early and no ticks ran. Assert the tick counter advanced, and use invulnerable plus reset-on-game-over, before trusting a timing.
18. Harness quoting (M20 a1): an unquoted `${cam}` injected into `page.evaluate` failed with "chase is not defined". Pass strings JSON-encoded.
19. Determinism across pages (M20 a1): compare runs on fresh pages. A second run on the same page starts from different state at tick 0.
20. Reading suggests a gap is not proof: M20 a1 suspected classic reset misses the mode schedule, but `resetPositions()` calls `restartSchedule()`. Check with a probe before patching.

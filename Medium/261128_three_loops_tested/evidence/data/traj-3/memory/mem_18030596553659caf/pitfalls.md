# Pitfalls that failed the verifier or cost attempts

Sim and hook side:
1. Hook names: the verifier calls debug.* names exactly as the SPEC spells them. M13 attempt 1 scored 120/123
   ("clearDrones is not a function"). Grep sim.js and main.js for every name the criteria call. Endless setDrone(id, props);
   classic setDrone(name, ...). `debug.setPlayer` threw a TypeError in M17.
2. Endless drones in getState().drones need id, name, position, dir, state, target, speed. Refresh hunter target and speed there.
3. Classic reset() must clear endless drones and set endless to null.
4. Discarded rows must leave world.grid, not just be hidden, or setGlitch revives them. Glitch-reached drones go via droneLost.
5. A branch that exists is not finished. M17's overflow branch did not destroy or score drones. Read each body against its criterion.
6. UI text cannot come from sim.js. Use onAnnounce, wired to announce() in main.js, and check the text reaches #announcer.
7. A pickup during an active power is a bigBit (+60 ticks capped at 600, +50 score, chain +1), not a new power.
8. highScore differs between classic and endless runs (M15: 0 vs 30). Exclude it after checking the spec.

Test side (every harness failure in M18 and M19 was a test error, not a sim bug):
9. Off-by-one: "playTicks 600" is the state after 600 played ticks.
10. Spawn test drones only in generated rows (y <= -48 or y > 0 cannot move). Use glitchY 6 for normal tests.
11. The glitch moves NORTH: glitchY falls from 6. M19's check wrongly expected a rise.
12. A glitch north of Spark kills it (M16). setGlitch(-1000) discards every row (M17). Use realistic values.
13. Await one requestAnimationFrame after each step before reading pixels. Keep steps inside the window being checked (M17).
14. A sleeping drone on Spark's tile wakes at Manhattan distance <= 6 and kills.
15. Use a fresh game per power test: a bomb during an active freeze became a big bit and killed Spark (M18).
16. Fire trail tiles keep appearing while Spark moves. Check the first tile's expiry, or hold still.
17. Steering failure (M19): Spark stopped at the row -6 wall while heading up. The tiles and start (13,-2) were correct.
    Dump the tiles around Spark before editing sim.js.

Rule: when a check fails, first re-check the expectation against the spec and a state dump. Then edit sim.js.

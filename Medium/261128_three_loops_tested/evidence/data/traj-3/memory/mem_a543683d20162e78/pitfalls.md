# Pitfalls that failed the verifier or cost attempts

Sim and hook side:
1. Hook names: the verifier uses debug.* names exactly as SPEC spells them (M13 attempt 1: 120/123, "clearDrones is
   not a function"). Grep sim.js and main.js for every name the criteria call. Endless setDrone(id, props);
   classic setDrone(name, ...). debug.setPlayer threw a TypeError in M17.
2. Endless getState().drones need id, name, position, dir, state, target, speed. Refresh hunter target and speed there.
3. Classic reset() must clear endless drones and set endless to null.
4. Discarded rows must leave world.grid, not just be hidden, or setGlitch revives them. Glitch-reached drones go via droneLost.
5. A branch that exists is not finished. M17's overflow did not destroy or score drones. Check each body against its criterion.
6. UI text cannot come from sim.js. Use onAnnounce, wired to announce() in main.js; confirm it reaches #announcer.
7. A pickup during an active power is a bigBit (+60 ticks capped at 600, +50 score, chain +1), not a new power.
8. highScore differs between classic and endless runs (M15). Check the spec before touching it.

Test side (harness failures in M18–M20 were test errors, not sim bugs):
9. Off-by-one: "playTicks 600" is the state after 600 played ticks.
10. Spawn test drones only in generated rows (y <= -48 or y > 0 cannot move). Use glitchY 6 for normal tests.
11. The glitch moves NORTH: glitchY falls from 6 (M19 wrongly expected a rise).
12. The glitch kills Spark when it reaches north of him, even while invulnerable (M16, M20). setGlitch(-1000) discards
    every row (M17). Use realistic values.
13. Await one requestAnimationFrame after each step before reading pixels. Keep steps inside the window being checked.
14. A sleeping drone on Spark's tile wakes at Manhattan distance <= 6 and kills.
15. Use a fresh game per power test: a bomb during an active freeze became a big bit and killed Spark (M18).
16. Steering failure (M19): Spark stopped at the row -6 wall. Dump the tiles around Spark before editing sim.js.
17. Random input almost never reaches a P tile: 20,000 random ticks gave 0 pickups (M20). Steer onto pickups to test
    collection; debug.givePower only proves the effect.
18. Random play dies to the glitch fast (51 restarts in 20,000 ticks, M20). Freeze the glitch for one long game.
19. Two pages in one browser context share localStorage: a game-over highScore broke a determinism check (M20).
    Use a fresh context per page.
20. Timing taken at game over is not representative (M20: 20.7 ms). Time step() while playing.

Rule: when a check fails, re-check the expectation against the spec and a state dump first. Then edit sim.js.

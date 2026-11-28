# Pitfalls that failed the verifier or cost attempts

1. Missing or misnamed debug hook. M13 attempt 1 scored 120/123: AC-13.4/13.5/13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly.
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call, exactly as spelled in SPEC,
     and grep js/sim.js and js/main.js for each.
   - Endless setDrone takes an id: debug.setDrone(id, props). Classic setDrone(name, ...) is unchanged.
   - M17 hit a TypeError on `sim.debug.setPlayer`: confirm a name exists before a test uses it.
2. Endless drones must appear in getState().drones with id, name, position, dir, state, target, speed.
   Refresh hunter target and speed in getState, not only inside a tick (M15 self-check caught this). Classic output unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. Scope creep: implement only the current milestone's section. Drone movement and collisions belong to M15.
5. Discarded rows must be removed from world.grid, not only hidden, or a later setGlitch revives them (14.4).
6. Drones the glitch reaches must be removed and reported via droneLost.
7. Off-by-one in indexes: "playTicks 600" reads the state after 600 playing ticks. Check the wording before blaming the sim.
   M18: a timer expectation was off by one because one tick had already elapsed (359 + 60 = 419 was correct).
8. Bad test placement: spawnDrone in rows not yet generated (y <= -48 or y > 0) cannot move (M15). Keep test drones in
   generated rows; reset the glitch to 6 for normal tests.
9. Glitch north of Spark kills Spark (M16). In pixel tests put glitchY south of Spark, inside the view.
   setGlitch(-1000) discards every row, so no bits are visible (M17). Use realistic glitch values.
10. Pixel and camera samples read before a frame has run are stale (M16). Await one requestAnimationFrame after each step.
11. A sleeping drone on Spark's tile is not harmless: it wakes at Manhattan distance <= 6 and kills (15.3).
12. Classic-vs-endless equality check: highScore differs (a session best that a classic reset does not clear; M15 saw 0 vs 30).
    Exclude highScore after confirming the spec wording. Trace positions tick by tick before changing code.
13. A branch that exists is not a finished branch. M17 found the overflow branch present but not destroying or scoring drones.
    Read each branch body against each criterion.
14. UI text cannot be set from sim.js. M17 added an onAnnounce hook wired to announce() in main.js. Check the text reaches
    #announcer, not only that the sim emits the event.
15. Harness step counts can carry Spark into the next event. M17 step(12) ran into a second bit and restarted the chain.
    Keep steps to the window being checked.
16. Bit or space search in chunk 0 may need rows around -2 (M17). Widen the search range instead of assuming a pattern exists.
17. Pickups (M18): a pickup collected while a power is active is a big bit (+60 ticks capped at 600, +50 score, chain +1),
    not a new power. In the harness a bomb given during an active freeze became a big bit and Spark died.
    Use a fresh game for each power test.
18. Timed tiles (M18 fire): while Spark moves, new trail tiles keep appearing. Check the first tile's expiry, or hold still.
19. Pattern across M18: all three harness failures were test-side (tick offset, active power, moving trail), not sim bugs.
    Re-check the test's expectation before editing sim.js.

# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook = crashed criteria. M13 attempt 1 scored 120/123: AC-13.4/13.5/13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly.
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call, then grep js/sim.js and js/main.js for each.
   - Run this verifier-style check on the exact names as written in the spec. "Implemented and checked" is not "verifier-ready".
   - Endless setDrone takes an id: debug.setDrone(id, props). Classic setDrone(name, ...) is unchanged.
2. Endless drones must appear in getState().drones with id, name, position, dir, state, target, speed.
   Hunter target and speed must be refreshed in getState, not only inside a tick (M15 self-check caught this).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. Scope creep: each milestone's own spec section only. Drone movement and collisions belong to M15.
5. Discarded rows must be removed from world.grid, not only hidden, or a later setGlitch revives them (14.4).
6. Drones the glitch reaches must be removed and reported via droneLost.
7. Off-by-one in test indexes: "playTicks 600" reads the state after 600 playing ticks. Check the index against the
   spec wording before assuming the sim is wrong.
8. bestDistance is not persisted by default: load from localStorage at startup, save on gameOver (14.9).
9. Bad test placement: spawnDrone in rows not yet generated (y <= -48 or y > 0) cannot move (M15). Keep test drones
   inside generated rows, and reset the glitch to 6 for normal tests.
10. Glitch placed north of Spark kills Spark (M16). In pixel/visual tests put glitchY between Spark and the bottom of the
    view, and south of Spark, not north. A test that puts it at -70 with Spark at -60 gave a false "red Spark" reading.
11. Pixel and camera samples read before a frame has run are stale (M16). Await one requestAnimationFrame after each step
    before sampling canvas pixels or camera values.
12. Sleeping drone on Spark's tile is not harmless: it wakes at Manhattan distance <= 6 and kills (15.3).
13. Classic-vs-endless equality check: highScore differs (a session best a classic reset does not clear; M15 saw 0 vs 30).
    Exclude highScore from that comparison, after confirming the spec wording.
14. Wall-forced turns make distance-over-N-ticks smaller than speed x time (M15 read 4.5 tiles vs an expected 6.5).
    Trace positions tick by tick before changing code.

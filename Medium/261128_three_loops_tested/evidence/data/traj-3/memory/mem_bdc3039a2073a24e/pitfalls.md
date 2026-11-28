# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook = crashed criteria. M13 attempt 1 scored 120/123: AC-13.4/13.5/13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly.
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call, then grep js/sim.js and js/main.js for each.
   - Endless setDrone takes an id: debug.setDrone(id, props). Classic setDrone(name, ...) is unchanged.
2. Endless drones must appear in getState().drones with id, name, position, dir, state, target, speed.
   Hunter target and speed must be refreshed in getState, not only inside a tick (M15 self-check caught this).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. "Implemented and checked" is not "verifier-ready". M13 attempt 1 claimed done with 3 failures: its checks covered
   new behaviour, not the hook names the verifier calls. Run the verifier-style check on the exact names.
5. Scope creep: drone movement and collisions belong to M15. Keep each milestone to its own spec section.
6. Discarded rows must be removed from world.grid, not only hidden, or a later setGlitch revives them (14.4).
7. Drones the glitch reaches must be removed and reported via droneLost.
8. Off-by-one in test indexes: "playTicks 600" reads the state after 600 playing ticks. Check the index against the
   spec wording before assuming the sim is wrong.
9. bestDistance is not persisted by default: load from localStorage at startup, save on gameOver (14.9).
10. Bad test placement (M15): spawnDrone in rows not yet generated (y <= -48 or y > 0) cannot move. Setting the glitch
    far north removes every drone south of it. Keep test drones inside generated rows and reset the glitch to 6 for normal tests.
11. Sleeping drone on Spark's tile is not harmless: it wakes at Manhattan distance <= 6 and kills (15.3).
12. Classic-vs-endless equality check: highScore differs (a session best a classic reset does not clear; M15 saw 0 vs 30).
    Exclude highScore from that comparison, after confirming the spec wording.
13. Wall-forced turns make distance-over-N-ticks smaller than speed x time (M15 read 4.5 tiles vs an expected 6.5).
    Trace positions tick by tick before changing code.

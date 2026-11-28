# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook = crashed criteria. M13 attempt 1 scored 120/123: AC-13.4, 13.5, 13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly. Attempt 2 fixed it (123/123).
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call (section 11 and the milestone text),
     then grep js/sim.js and js/main.js for each one.
   - Endless setDrone takes an id: debug.setDrone(id, props). Classic setDrone(name, ...) is unchanged.
2. Endless drones must appear in getState().drones (id, name, position, dir, state, target, speed).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. M13 attempt 1 claimed "implemented and checked" while the verifier still had 3 failures. Its own checks covered the
   new behaviour, not the hook names the verifier calls. Run the verifier-style check on the exact hook names.
5. Scope creep: drone movement and collisions belong to M15. Keep each milestone to its own section of the spec.
6. Discarded rows must be removed from world.grid, not only hidden. Otherwise a later setGlitch can make them live again (14.4).
7. Drones lost to the glitch must be removed and reported (droneLost). A drone-lost check should accept any
   lost drone that matches the test id, not require exactly one loss: the glitch also takes drones north of it.
8. Off-by-one in test indexes: a check labelled "playTicks 600" must read the state after 600 playing ticks,
   i.e. seen[600] when seen[t] is recorded after the t-th step. Verify the index against the spec wording before
   assuming the sim is wrong.
9. bestDistance is not persisted by default. It must be loaded from localStorage at startup and saved on gameOver (14.9).

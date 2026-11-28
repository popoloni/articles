# Pitfalls that failed the verifier

1. Missing debug hook = crashed criteria. Attempt 1 scored 120/123: AC-13.4, 13.5, 13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly. Attempt 2 fixed it and scored 123/123.
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call (section 11 and the milestone text),
     then grep js/sim.js and js/main.js for each one.
   - Hooks needed for endless drones: debug.clearDrones(), debug.spawnDrone(type, x, y, dir?) returning the new id,
     debug.setDrone(id, props) (id-based for endless; classic setDrone(name, ...) is unchanged).
2. Endless drones must appear in getState().drones (id, name, position, dir, state, target, speed).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. Attempt 1 claimed "M13 is implemented and checked" while the verifier still had 3 failures. Its own checks covered the
   new behaviour, not the hook names the verifier calls. Run the verifier-style check on the exact hook names.
5. Scope creep: drone movement and collisions belong to M15. Attempt 2 only added spawning, hooks and state reporting.
   Keep each milestone to its own section of the spec.

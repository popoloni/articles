# Pitfalls that failed the verifier

1. Missing test hook crashes the whole criterion. Attempt 1 scored 120/123: AC-13.4, 13.5, 13.6 crashed with `S.debug.clearDrones is not a function`. Attempt 2 added `debug.clearDrones()` to sim.js and scored 123/123.
   - Fix pattern: the verifier calls hooks by name. Before finishing, grep every `debug.` and state key that the acceptance criteria mention and confirm each exists in sim.js's `debug` object and is exported through main.js's `window.SparkRun`.
   - `clearDrones` semantics that passed: in endless, empty the drone list with no events and no score change; in classic, do nothing.

2. Self-checks that pass can still miss hooks. Attempt 1 said "every M13 criterion passes" but its own script never called clearDrones. Cover every hook the criteria name, not only the ones you implemented.

3. Movement tests stopped at walls. Attempt 1's speed check stopped at a wall (1,-9) and measured nothing. Before asserting distance or speed, pick a start column that is open in the tile map, or read tiles with `endless.tileAt` first.

4. Template typos. Each of the seven templates must be 27 characters per row, 16 rows, with '#' on both edges. Check with a node script, then compare the templates to spec 14.11 character for character.

5. Spec examples are not outputs. Do not treat the illustrative chunk example in 14.10 as the seed-1 result. Use the reference sequences in codebase.md.

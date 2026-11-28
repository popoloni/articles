# Pitfalls that failed the verifier or wasted attempts

1. **Missing debug functions crash the verifier.** Grep the criteria for `debug.`; each name must exist.
   `clearDrones` must no-op outside endless.
2. **Copy spec algorithms verbatim.** A rewritten `mulberry32` was rejected. Use SPEC 14.2 and the 14.6 formula as written.
3. **Generate chunks in every phase.** Call `ensureChunks()` at the end of `tickOnce`, not only in `playing`.
4. **Tests need enough ticks.** ~20 ticks never reaches the generation threshold; drive Spark north.
5. **Wall stops are not bugs.** Chunk 0's wall at row -6 stops Spark and laser beams (after 3 tiles). Check the template.
6. **Shared-code regressions.** After touching the tick loop, generator or drones, re-run classic checks: AC-1.5/1.7
   start, AC-2.1 speed (7.5 tiles in 60 ticks), AC-3.8 scatter then chase, AC-3.2/3.3/3.4 chase targets and the
   AC-3.6 tie-break. M18 attempt 1 called classic "unchanged" without target checks and missed four failures.
7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`; guard classic-only helpers.
8. **Idle Spark dies to the glitch in long tests.** Keep Spark ~10 tiles ahead of `glitchY` or set `freezeGlitch`.
   `invulnerable` does not stop the glitch.
9. **Every gating flag must cover both tick paths.** M15 failed AC-15.3 (135/136). Fix (136/136): skip the endless
   drone update loop under `freezeDrones`, but keep targets and collisions running.
10. **Do not duplicate `refreshEndlessDerived`.** `refreshDerived` already calls it.
11. **Check your own expectations.** Wrong checks in M15, M17, M18: a score counting the bit eaten that tick,
    `drones.length === 0` after new chunks spawn, a chain-break check on an all-bit column, a timeout test
    extended by pickups on the path. Confirm against spec and template first.
12. **`[dom]` criteria read `textContent` of the spec's named id (M16).** Put the value in that element; labels go in sibling spans.
13. **Do not rewrite renderers for one failed check (M16 attempt 1):** 30 turns, $0.117, still failed.
14. **Pixel tests and hooks.** Wait a frame after `SparkRun.step()` before sampling canvas pixels. Events need a
    page hook to be announced (M17, M18). Guard event lookups in check scripts so one throw does not hide output.
15. **Duplicate function names silently shadow each other (M18: 150/154 to 154/154).** Declarations hoist in the IIFE,
    so an endless `function chaseTarget(d)` (~974) replaced the classic one (~414), breaking AC-3.2/3.3/3.4/3.6.
    Fix: rename the endless helper (`eChaseTarget`) and its call sites. Grep `function \w+` in `sim.js` for duplicates.
16. **Timer off-by-one on pickup (M18).** The collecting tick also decremented, so `ticksLeft` read 359; SPEC says 360.
    Skip the decrement on the collection tick only. `givePower` is not a tick and must clear that skip flag.
17. **Page hook lacks some helpers (M18).** `H.setFlags` was "not a function" in a page test. Check where it is exposed.
18. **`?test=1` stops the real-time loop (M19).** Checks of real-time behaviour (Spark moving, glitch advancing)
    must load the page without the flag and read `phase`, `tick` and `glitchY` after a short wait. Use the
    `?test=1` hook for everything else. M19 passed this check in 2D and 3D on `file://` with no page errors.

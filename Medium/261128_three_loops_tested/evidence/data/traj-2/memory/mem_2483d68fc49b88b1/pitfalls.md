# Pitfalls that failed the verifier or wasted attempts

1. **Missing debug functions crash the verifier.** Grep criteria for `debug.`; each name must exist. `clearDrones` no-ops outside endless.
2. **Copy spec algorithms verbatim.** A rewritten `mulberry32` was rejected. Use SPEC 14.2 and the 14.6 formula as written.
3. **Generate chunks in every phase.** Call `ensureChunks()` at the end of `tickOnce`, not only in `playing`.
4. **Tests need enough ticks.** ~20 ticks never reaches the generation threshold; drive Spark north.
5. **Wall stops are not bugs.** Chunk 0's wall at row -6 stops Spark and laser beams (after 3 tiles).
6. **Shared-code regressions.** After touching the tick loop, generator or drones, re-run classic checks: AC-1.5/1.7
   start, AC-2.1 speed (7.5 tiles in 60 ticks), AC-3.8 scatter then chase, AC-3.2/3.3/3.4 targets, AC-3.6 tie-break.
7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`; guard classic-only helpers.
8. **Idle Spark dies to the glitch in long tests.** Keep Spark ~10 tiles ahead of `glitchY` or set `freezeGlitch`.
   `invulnerable` does not stop the glitch. Long random-input runs restart after each glitch death (M20: 8 restarts in 20,000 ticks).
9. **Every gating flag must cover both tick paths.** M15 failed AC-15.3 (135/136). Fix: skip the endless drone update
   loop under `freezeDrones`, but keep targets and collisions running.
10. **Do not duplicate `refreshEndlessDerived`.** `refreshDerived` already calls it.
11. **Check your own expectations.** Wrong checks in M15, M17, M18: a score counting the bit eaten that tick,
    `drones.length === 0` after new chunks spawn, a chain-break check on an all-bit column, a timeout extended by pickups.
    Confirm against spec and template first.
12. **`[dom]` criteria read `textContent` of the spec's named id (M16).** Put the value there; labels go in sibling spans.
13. **Do not rewrite renderers for one failed check (M16 attempt 1):** 30 turns, $0.117, still failed.
14. **Pixel tests and hooks.** Wait a frame after `SparkRun.step()` before sampling canvas pixels. Events need a page
    hook to be announced (M17, M18). Guard event lookups so one throw does not hide output.
15. **Duplicate function names silently shadow each other (M18: 150/154 to 154/154).** An endless `function chaseTarget`
    replaced the classic one, breaking AC-3.2/3.3/3.4/3.6. Rename the endless helper (`eChaseTarget`). Grep `function \w+` in `sim.js`.
16. **Timer off-by-one on pickup (M18).** The collecting tick also decremented, so `ticksLeft` read 359; SPEC says 360.
    Skip the decrement on the collection tick only. `givePower` is not a tick and must clear that skip flag.
18. **`?test=1` stops the real-time loop (M19).** Check real-time behaviour (Spark moving, glitch advancing) on a page
    without the flag, reading `phase`, `tick`, `glitchY` after a short wait. Use the hook for everything else.
19. **Determinism checks need identical scripts (M20 passed).** Compare two fresh pages running the same seeded input
    script (state and camera hashes). Keep wall-clock reads out of the script.

# Pitfalls that failed the verifier

1. **Missing test-hook functions crash the verifier.** Attempt 1 scored 120/123: AC-13.4/13.5/13.6
   died with `S.debug.clearDrones is not a function`. Every `debug.*` name the tests call must exist.
   Grep the criteria for `debug.` and check each name before finishing. `clearDrones` must no-op outside endless.

2. **Copy spec algorithms verbatim.** Attempt 1 wrote its own `mulberry32`. It behaved the same but
   was not the SPEC 14.2 function, and the verifier rejected it. Use the spec's code exactly.

3. **Generate chunks in every phase.** SPEC 14.2 requires generation after every endless tick, not
   only while `playing`. The fix was calling `ensureChunks()` at the end of `tickOnce`.

4. **Tests need enough ticks.** About 20 ticks never reaches the generation threshold
   (`topRow > player.y - 40`). Drive Spark north long enough to trigger generation.

5. **Wall stops are not bugs.** Chunk 0's wall stops Spark, and lancers also stop at walls. Check
   the template first.

6. **Shared-code regressions.** Changes to the tick loop or generator affect classic mode. Run classic
   checks after any shared change: AC-1.5/1.7 start, AC-2.1 speed 7.5 tiles in 60 ticks, AC-3.8 scatter
   for 360 ticks then chase.

7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`.
   Classic-only debug helpers need guards so they do not break endless games.

8. **Idle Spark dies to the glitch in long tests (M14).** The glitch kills Spark within 0.5 tiles.
   Keep Spark about 10 tiles ahead of `glitchY`, or use `freezeGlitch` when the test is not about the glitch.

9. **`invulnerable` does not stop the glitch (M14).** `die('glitch')` ignores it. Do not use it to
   survive long tests.

10. **`freezeDrones` must also gate endless drones (M15, verifier 135/136).** AC-15.3 failed: an asleep
    sleeper on Spark's tile has distance 0, woke, and killed Spark. `endlessPlayingTick` called
    `updateEndlessDrone` without checking the flag; the classic path did check it. Fix (verifier 136/136):
    skip the drone update loop when `s.flags.freezeDrones`. Keep target computation and collisions running.
    SPEC 6 says frozen drones "do not move or change state, but targets are still computed."
    General rule: when a flag gates behaviour, check both the classic and the endless tick paths.

11. **Do not duplicate `refreshEndlessDerived`.** `refreshDerived` already calls it in endless mode.
    Attempt 2 added a second call, then removed it.

12. **Check your own test expectations.** In M15 attempt 1, two of its own checks were wrong: the
    score included a bit Spark ate that tick, and `drones.length === 0` fails because later chunks spawn
    drones. Confirm a failing check against the spec before changing the sim, and also check the test.

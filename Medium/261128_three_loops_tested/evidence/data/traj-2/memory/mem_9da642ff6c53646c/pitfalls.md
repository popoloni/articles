# Pitfalls that failed the verifier

1. **Missing test-hook functions crash the verifier.** Attempt 1 scored 120/123. AC-13.4/13.5/13.6
   all died with `S.debug.clearDrones is not a function`. Fix: add `debug.clearDrones()` in
   `js/sim.js`. It must be a no-op outside endless mode so the classic four-drone invariant holds.
   Rule: every `debug.*` name the tests call must exist. Grep the criteria for `debug.` and check each
   name exists before finishing.

2. **Not matching the spec byte for byte.** Attempt 1 wrote its own `mulberry32`. It behaved the same
   but was not the SPEC 14.2 function. Attempt 2 replaced it with the spec's exact code. Copy spec
   algorithms verbatim.

3. **Generation only in one phase.** SPEC 14.2 requires chunks to be generated after every endless
   tick, not only while `playing`. Attempt 2 fixed this by calling `ensureChunks()` at the end of
   `tickOnce`. Chunks must exist in every phase.

4. **Too few ticks in tests.** A test that runs only ~20 ticks never reaches the generation threshold
   (`topRow > player.y - 40`). Drive Spark north with input for long enough to trigger generation.

5. **Wall stops misread as bugs.** Spark stopping at (13,-5) is correct because of the wall in
   chunk 0. Check the template before calling a stop a bug.

6. **Shared-code regressions.** Changing the tick loop or generator affects classic mode. Attempt 1
   admitted it ran no regression pass and stopped at the endless checks. Attempt 2 added classic
   checks (AC-1.5/1.7 start, AC-2.1 speed 7.5 tiles in 60 ticks, AC-3.8 scatter 360 then chase).
   Run these whenever shared code changes.

7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`.
   Classic-only debug helpers need guards so they do not break an endless game.

8. **Idle Spark dies to the glitch in long tests (M14).** The glitch advances during play and kills
   Spark once it closes to within 0.5 tiles. The M14 speed-schedule test left Spark at y=-2 and
   failed 3 checks around tick 229. The sim was correct; the test was wrong. Fix: keep Spark
   about 10 tiles ahead of `glitchY` in long runs, or use `freezeGlitch` when the test is not about
   the glitch.

9. **`invulnerable` does not stop the glitch (M14).** `die('glitch')` ignores it. Do not use
   invulnerability to keep a test alive past the glitch.

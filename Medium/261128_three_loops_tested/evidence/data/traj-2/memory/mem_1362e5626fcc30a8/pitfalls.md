# Pitfalls that failed the verifier or wasted attempts

1. **Missing test-hook functions crash the verifier.** Every `debug.*` name the criteria call must exist.
   Grep the criteria for `debug.` and check each name before finishing. `clearDrones` must no-op outside endless.

2. **Copy spec algorithms verbatim.** A re-written `mulberry32` behaved the same but was rejected.
   Use the SPEC 14.2 code exactly. Same for the chain bit-value formula (SPEC 14.6).

3. **Generate chunks in every phase.** SPEC 14.2 requires generation after every endless tick, not only in
   `playing`. Fix: call `ensureChunks()` at the end of `tickOnce`.

4. **Tests need enough ticks.** About 20 ticks never reaches the generation threshold
   (`topRow > player.y - 40`). Drive Spark north until generation triggers.

5. **Wall stops are not bugs.** Chunk 0's wall stops Spark, and lancers stop at walls. Check the template first.

6. **Shared-code regressions.** Changes to the tick loop or generator affect classic mode. After any shared
   change, run classic checks: AC-1.5/1.7 start, AC-2.1 speed (7.5 tiles in 60 ticks), AC-3.8 scatter for
   360 ticks then chase.

7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`. Classic-only
   debug helpers need guards so they do not break endless games.

8. **Idle Spark dies to the glitch in long tests.** Keep Spark about 10 tiles ahead of `glitchY`, or set
   `freezeGlitch` when the test is not about the glitch.

9. **`invulnerable` does not stop the glitch.** `die('glitch')` ignores it. Do not use it to survive long tests.

10. **Every gating flag must cover both tick paths.** `freezeDrones` must also gate endless drones (M15 failed
    AC-15.3 at 135/136: a sleeper on Spark's tile woke and killed Spark). Fix (136/136): skip the endless drone
    update loop when `s.flags.freezeDrones`, but keep target computation and collisions running, as SPEC 6 says.

11. **Do not duplicate `refreshEndlessDerived`.** `refreshDerived` already calls it in endless mode.

12. **Check your own test expectations.** Several checks were wrong in M15 and M17: a score that included a
    bit eaten that tick, `drones.length === 0` after later chunks spawn drones, and a chain-break expectation
    while Spark was eating bits along an all-bit column. Confirm a failing check against the spec and the
    template before changing the sim, and check the test too.

13. **A `[dom]` criterion reads `textContent` of the id the spec names (M16, 141/142 twice).** AC-16.6 expected
    `#hud-chain` / `#hud-distance` to show numbers, but the ids sat on the static "chain"/"distance" labels.
    Fix (142/142): put the value in the named element and move the label into a sibling span. Before blaming
    the criterion, compare the spec sentence with the real element ids.

14. **Do not rewrite the renderers when the verifier fails one check (M16 attempt 1).** It rewrote `render.js` and
    `view3d.js` wholesale, took 30 turns ($0.117), and still failed only the HUD check. Fix the failing element.

15. **Canvas pixel tests read stale frames (M16).** The 2D canvas is drawn in the rAF loop. After synchronous
    `SparkRun.step()` calls, wait for a frame before sampling pixels.

16. **Pixel-test geometry (M16).** In first-person, Spark's centre can be behind the camera (`project` returns
    null, so the check proves nothing). A vertical glitch quad is edge-on from straight above. Drones may sit
    above the top camera's view. Place the scene inside the frame before judging a colour.

17. **Announcements need a hook (M17).** Sim events do not reach the page on their own. `announce` in main.js
    runs only from `onPhase`, so an `overflow` event was silent until an `onOverflow` hook was added. Any
    criterion that says "announces" or "shows" an event needs a page-side path, not just a sim event.

18. **A thrown error in a check script hides all output (M17).** A check that read `.value` of an undefined
    event crashed the script before anything printed. Guard event lookups and print each check as it runs.

# Pitfalls that cost verifier points (M13 and M14)

1. **Reported value must match the spec's named quantity (M14).** Attempt 1 moved the glitch correctly, but `glitchSpeed` reported the base speed (6) during catch-up. The spec's `v` includes the ×3, so AC-14.2 expected 18. Fix (attempt 2): compute the effective rate first, store it in `glitchSpeed`, and move by that same value. When a spec names a reported field, check what it reports, not only what the sim does.

2. **Missing debug hook crashes criteria (M13).** `S.debug.clearDrones is not a function` crashed AC-13.4 to 13.6. Fix: add it to the `debug` object in `js/sim.js`. Before finishing, grep every hook name the spec or verifier uses and confirm it exists on `sim.debug`.
   - In endless mode it empties the drone list with no events and no score change.
   - In classic mode it is a no-op, so the four classic drones stay (spec section 6).

3. **Classic-only code runs in endless mode (M13).** `debug.eatBits(n)` touched the empty classic tile array and threw a TypeError. Fix: return early when `gameMode === 'endless'`. Check every debug helper for this.

4. **Test expectations were wrong, not the sim (M13 and M14).** Work out the expected numbers from the code before writing them.
   - Spark moves before the glitch step on a tick, so use Spark's post-move `y` in catch-up and schedule checks.
   - Glitch death tests: a glitch placed more than 0.5 from Spark does not kill on the next tick. Place it within range, and check Spark's position first (it may already have moved).
   - The S template has a wall at (13, -6). An upward move from the start tile stops at y = -5. Placing the player on a wall tile (for example (6, -10)) makes movement tests fail. Pick open tiles from the template.
   - Template count is 7 (S plus A to F), not 6.
   - Overload: the countdown runs before the eat on the same tick, so after one eat `ticksLeft` is 360, not 359.
   - Glitch contact kills Spark. A long schedule test can hit the kill; attempt 1 accepted this as expected behaviour, with the death as its own check.

5. **Classic reset after an endless game (M13).** The only difference from a fresh classic state should be `highScore`, which keeps the endless score (spec 7.11). Any other diff is a real bug.

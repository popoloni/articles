# Pitfalls that cost verifier points (M13, two attempts)

1. **Missing debug hook crashes criteria.** Attempt 1 passed 120/123. AC-13.4, 13.5 and 13.6 crashed with `S.debug.clearDrones is not a function`. Fix: add `clearDrones()` to the `debug` object in `js/sim.js`.
   - In endless mode it empties the drone list with no events and no score change.
   - In classic mode it is a no-op, so the four classic drones stay (spec section 6).
   - Before finishing, grep the test hook names the spec or verifier uses and confirm each exists on `sim.debug`.

2. **Classic-only code runs in endless mode.** `debug.eatBits(n)` touched the empty classic tile array and threw a TypeError. Fix: return early when `gameMode === 'endless'`. Check every debug helper for this.

3. **Test expectations were wrong, not the sim.**
   - The S template has a wall at (13, -6). An upward move from the start tile stops at y = -5.
   - Placing the player on a wall tile (for example (6, -10)) makes movement tests fail. Pick open tiles from the template before writing a test.
   - Template count is 7 (S plus A to F), not 6.

4. **Tick ordering for overload.** The overload countdown runs before the eat on the same tick. After one eat, `ticksLeft` is 360, not 359. Work out the order from the tick code before writing the number.

5. **Classic reset after an endless game.** The only difference from a fresh classic state should be `highScore`, which keeps the endless score (spec 7.11). Any other diff is a real bug.

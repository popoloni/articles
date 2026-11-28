# Milestone status (from the sessions)

- M13 (endless world, spec section 14): done. Attempt 2 passed the verifier at 123/123. Attempt 1 passed 120/123, with failures caused by the missing `debug.clearDrones`.
- M14 (the glitch, spec 14.1–14.4): done. Attempt 2 passed the verifier at 129/129 after changing `glitchSpeed` to report the effective (×3 catch-up) speed. Attempt 1 reached 128/129; its AC-14.2 failure was the base-vs-effective speed mismatch, and it had wrongly reported M14 as already passing.
- Carry forward for M15 and later: build on `endless.js` and the endless branch of `sim.js` (`endlessTick()`). Keep the endless and classic paths separate, as in M13 and M14.
- The spec defines milestones M13–M20. Check which ones are implemented before editing, since the state of the code is what matters. M15–M20 have no session records yet.

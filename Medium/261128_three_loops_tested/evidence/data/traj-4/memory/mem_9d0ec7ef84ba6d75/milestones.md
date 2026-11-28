# Milestone status (from the sessions)

- M13 (endless world, spec 14): done. Attempt 2 passed 123/123. Attempt 1 passed 120/123 (missing `debug.clearDrones`).
- M14 (glitch, 14.1–14.4): done. Attempt 2 passed 129/129 after `glitchSpeed` reported ×3. Attempt 1 (128/129) wrongly claimed done.
- M15 (endless drones, 7.5 and 14.5): done. Attempt 1 passed 136/136. See drones.md.
- M16 (endless views, six ACs): done. Attempt 1 passed 142/142 (~23 turns, $0.095). Earlier suites not rerun.
- M17 (chain and overflow, AC-17.1–17.5): done. Attempt 1 passed 147/147 (26 turns, $0.032). Added `endlessOverflow()`, top-level getState chain/bestChain/overflows, "Overflow" announcer. Browser check: `#hud-chain` resets to 0 after overflow, no page errors. Earlier suites not rerun.
- Carry forward: build on `endlessEat`, `endlessOverflow`, `endlessTick()`. Keep endless and classic separate. Address endless drones by id.
- M18–M20: no session records yet. Grep the code for what already exists before editing (M17 found chain logic already present).

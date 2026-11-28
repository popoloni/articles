# Milestone status (from the sessions)

- M13 (endless world, spec 14): done. Attempt 2 passed 123/123.
- M14 (glitch): done. Attempt 2 passed 129/129 after `glitchSpeed` reported ×3.
- M15 (endless drones): done. Attempt 1 passed 136/136. See drones.md.
- M16 (endless views): done. Attempt 1 passed 142/142.
- M17 (chain and overflow): done. Attempt 1 passed 147/147.
- M18 (power-ups, AC-18.1–18.7): done. Attempt 1 verifier 153/154 (FAIL AC-18.7, 3D pickup colour; $0.204). Attempt 2 verifier 154/154 (23 turns, $0.027). See powerups.md.
- M19 (endless shell, AC-19.1–19.6): done. Attempt 1 verifier 160/160 (23 turns, $0.024). See codebase.md, "Shell (M19)".
- Carry forward: build on `endlessEat`, `endlessOverflow`, `endlessTick()`, `endlessPickups`. Keep endless and classic separate. Address endless drones by id.
- M20 (soak, determinism, timing, classic-after-endless; AC-20.1–20.5): done with NO code changes. Attempt 1 verifier 165/165 (23 turns, $0.024). Existing endless code already met all criteria; the work was a Playwright harness only. See workflow.md "Soak and determinism" and pitfalls 16–19.
- Pattern: when an AC is a soak/determinism/timing check, first confirm the harness exercises the feature (e.g. pickups), then edit nothing unless a check fails.

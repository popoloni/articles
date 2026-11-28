# Milestone status (from the sessions)

- M13 (endless world, spec 14): done. Attempt 2 passed 123/123. Attempt 1 passed 120/123 (missing `debug.clearDrones`).
- M14 (glitch, spec 14.1–14.4): done. Attempt 2 passed 129/129 after `glitchSpeed` reported the effective ×3 speed. Attempt 1 reached 128/129 and wrongly claimed M14 already passed.
- M15 (endless drones, spec 7.5 and 14.5): done. Attempt 1 passed 136/136 on the first try. Added chunk-marker spawning, hunter and sleeper AI, `debug.spawnDrone`, id-keyed `setDrone`. See drones.md.
- M16 (endless views, spec section "M16 — Endless views", six ACs): done. Attempt 1 passed 142/142 (about 23 turns, $0.095). Added 2D viewTop, 3D endless camera, glitch rendering, endless drone colours, and the HUD chain and distance readouts. The agent ran its own checks against the six ACs but did not rerun earlier milestone suites.
- Carry forward: build on `endless.js` and `endlessTick()`. Keep endless and classic paths separate. Test endless drones by id.
- M17–M20: no session records yet. The spec (SDD v1.2) defines M13–M20. Check the code for what is already implemented before editing.

# Verification and self-checks that caught real issues

- **Load check:** file:// load with no page errors; hooks are functions; read on-screen announcer text (M18 `Magnet`, M19 `OVERFLOW`).
- **Classic regression:** diff a classic reset against endless fields. Re-run after shared changes.
- **Random soak:** 20,000 ticks (M14, M20) or ~14,800 with overflows (M17). Each tick assert: Spark and drones on walkable tiles, `topRow ≤ player.y − 40`, discarded rows `null`, score never decreases, no errors. Freeze the glitch or bias input north. Force overflow if the soak must cover it (M20 did not).
- **Determinism:** two identical runs with the same inputs give identical traces; same for the page-level 3D camera.
- **Timing:** `step(3600)` (6 ms in M20); average 3D render (1.55 ms in M20). Call 2D and 3D draws directly.
- **Static rules:** grep `Math.random`, `eval(`, `new Function`, `https?://` in js/ and index.html; `node --check` each js file.
- **Chunk templates:** verify by script against the spec, not by eye.

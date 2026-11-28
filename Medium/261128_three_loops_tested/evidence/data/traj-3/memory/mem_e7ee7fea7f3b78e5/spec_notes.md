# Spec details that were easy to misread (SPEC.md v1.2, section 14 = endless OVERFLOW)

- **§14.2 mulberry32** must match the spec text exactly. Attempt 2 rewrote it to the spec form; output was unchanged, but the rewrite matches the text directly.
- **Chunks:** chunk 0 is template `S`; later chunks come from `mulberry32(seed + 1000)`. Generate chunks while `topRow > player.y − 40`, and log a `chunk` event for each.
- **Templates:** §14.11 gives 16 rows per template, with checked row widths. Verify your template strings against §14.11 with a script rather than by eye.
- **Drone markers** in templates become `.` tiles in the world.
- **Endless state:** `lives` 1, `level` 1, `bitsRemaining` −1, and the full `endless` object from §14.10 (keys include `chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain, overflows, loadout, power, pickups, beam, fire, viewTop`). Classic `reset()` gives `gameMode:'classic'` and `endless:null`.
- **Bit chain:** eating bits in endless mode uses a 10-point chain (verified by attempt 2's check).
- **Speed:** Spark moves 7.5 tiles/s in the classic and endless modes.
- **`highScore` under endless:** §7.11 implies endless scores can raise the high score live. Attempt 1 implemented that; attempt 2 chose not to let endless games write `highScore` so the classic reset matches exactly (AC-13.7). The verifier passed attempt 2. Attempt 2 flagged this as a judgement call; treat it as open and keep the choice consistent with AC-13.7.
- **No external resources:** the game must not use `Math.random`, `eval`, `new Function`, or `http(s)://` URLs. Attempts were checked with grep for these.

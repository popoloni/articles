# Spec details that were easy to misread

- **Chunk templates (SPEC §14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract them from the spec by script. Each block starts at a line `Template \`X\`:` and the fence is 3 lines later (not 2). An off-by-one here gave a false "template mismatch" in attempt 2.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after every tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **`debug.setPlayer` returns nothing.** Read position with `getState()` after calling it.
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s for classic). Attempt 2's first 7.5 check failed only because the harness window was wrong.

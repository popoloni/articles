# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, and Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Chunks are added while `topRow > player.y − 40`.
- **Overload:** the endless overload lasts 360 ticks.
- **Chain:** the chain breaks when Spark steps onto an emptied tile. Emit a `chainBroken` event with the chain length.
- **Turns:** turns happen at a tile centre. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** returns `null` for rows with y > 0.
- **Randomness:** all randomness must be seeded. `Math.random` is banned (AC-12.5).
- **Event and score rules:** debug helpers, such as `clearDrones`, must not emit events or change score.

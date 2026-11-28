# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, and Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Add chunks while `topRow > player.y − 40`.
- **Overload:** the endless overload lasts 360 ticks.
- **Chain:** the chain breaks when Spark steps onto an emptied tile. Emit `chainBroken` with the chain length.
- **Turns:** turns happen at a tile centre. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** returns `null` for rows with y > 0. Rows below `glitchY + 2` also return `null` (discarded by the glitch).
- **Randomness:** all randomness must be seeded. `Math.random` is banned (AC-12.5).
- **Debug helpers** (such as `clearDrones`) must not emit events or change score.

Glitch (§14.4, M14):
- `glitchY` starts at 6 and moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, multiplied by 3 while `glitchY − player.y > 20` (catch-up).
- The value reported as `glitchSpeed` in `getState` is the effective `v` including the ×3 during catch-up. This is the form that passed the verifier (M14 attempt 3). Re-read §14.4 and §14.10 for the exact wording before you edit.
- There is no setter for `playTicks`. To test the speed cap, step about 9600 playing ticks, with the glitch frozen during warm-up.
- Contact (implemented in M14, no verifier failure reported): when `glitchY − player.y < 0.5`, Spark dies with lives 0 and a `death` event `{ cause: 'glitch' }`. This ignores `invulnerable`. Dying then leads to gameOver after about 90 ticks.
- Drones the glitch passes emit `droneLost` (no endless drones exist before M15).
- M14 hooks: `setGlitch`, `freezeGlitch`, `setChain`.

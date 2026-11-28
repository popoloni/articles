# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- The spec is `SPEC.md` (single source of truth). Milestones M13–M20 add endless mode OVERFLOW (section 14). Acceptance criteria are in section 11; they are grouped by id like AC-13.x with categories such as generation, movement, scoring, glitch. M14 criteria are around SPEC line 550.
- Constraints: A3 — no network requests, no `http(s)://` URLs in `index.html`, `css/`, `js/` (the SVG namespace string is the only exception). A5 — gameplay randomness comes only from the seeded generator.
- Section 14.11 holds the seven chunk templates (S, A–F), each 16 rows of 27 characters; copy them by script, not by hand.
- 3D projection (around SPEC line 650): `depth < 0.05` means no projection; `f = (H/2)/tan(fov/2)`. Section 13.6: while the view is `3d` the scene is drawn every frame, including test mode; in `2d` nothing is drawn and `stats().draws` does not increase.
- Chunk generation runs after every tick and reset; a blocked Spark produces no new chunks (the wall at row -6 stopped generation in one check).
- Glitch (M14, AC-14.1/14.2), as implemented and verified: starts at y=6 with speed 2; does not move in `ready` or `paused`; moves speed/60 tiles per playing tick (2 tiles in the first 60 playing ticks). Speed rises by 0.25 every 600 playing ticks (2.25 at 600) and is capped at 6, i.e. `min(6, 2 + 0.25 × floor(playTicks / 600))`. Catch-up is ×3 while the glitch is more than 20 tiles behind Spark. Contact occurs when `glitchY − player.y < 0.5`: lives go to 0, a `death` event with `cause: 'glitch'` is emitted, the game enters `dying`, and `invulnerable` does not block it.
- Test expectations are easy to get wrong: check the spec's exact tick and event semantics before asserting.

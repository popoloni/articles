# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- The spec is `SPEC.md` (single source of truth). Milestones M13–M20 add endless mode OVERFLOW (section 14). Acceptance criteria are in section 11; they are grouped by id like AC-13.x with categories such as generation, movement, scoring.
- Constraints: A3 — no network requests, no `http(s)://` URLs in `index.html`, `css/`, `js/` (the SVG namespace string is the only exception). A5 — gameplay randomness comes only from the seeded generator.
- Section 14.11 holds the seven chunk templates (S, A–F), each 16 rows of 27 characters; copy them by script, not by hand.
- 3D projection (around SPEC line 650): `depth < 0.05` means no projection; `f = (H/2)/tan(fov/2)`.
- Chunk generation runs after every tick and reset; a blocked Spark produces no new chunks (the wall at row -6 stopped generation in one check).
- Test expectations are easy to get wrong: check the spec's exact tick and event semantics before asserting.

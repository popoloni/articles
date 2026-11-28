# Spec details that are easy to misread

- SPEC.md is SDD v1.2. Section 14 is the endless mode OVERFLOW; milestones M13–M20 are in it.
- 14.5: each chunk marker H, L, Z, F, W spawns an endless drone when the chunk is generated. Markers still become bits in tileAt.
- 14.10: the full endless object defines the state keys listed in codebase.md.
- Chunk generation: chunk 0 is always 'S'; later chunks use the 6-letter template pick from mulberry32(seed + 1000).
  Templates are taken from SPEC.md at build time, not retyped, to avoid mistyping.
- Projection (3D view): depth = d·forward; if depth < 0.05 there is no projection. Otherwise
  screenX = W/2 + f·xc/depth, screenY = H/2 − f·yc/depth, with f = (H/2)/tan(fov/2).
- Classic mode must keep its behaviour. Attempt 1 verified this with a classic-start check and a classic-after-endless equality check.

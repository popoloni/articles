# Pitfalls (verified)

- Check every decision condition in `decide()`, not only the ones named in notes. In session 002 the missing condition was `fresh`; `reviewed` was already present.
- Handoff drift (verified in session 002): `handoff.json` was stale (`version` 0 vs 1 in `source.json`) and had to match `source.json` field for field, plus `decision`. Regenerate it by calling `decide()` on the source record rather than hand-editing it.
- Session 001 verifier result was 6/7, with one failure: M1.evidence_fidelity (stale or missing evidence). It recorded no executor run (0 turns, stop=seeded), so it is not evidence of an implementation defect. The earlier notes about a missing `reviewed` field and 5/7 are not supported by that record and are withdrawn.
- Clean up after running checks: importing `decision` can create `__pycache__` in the workspace; session 002 removed it.

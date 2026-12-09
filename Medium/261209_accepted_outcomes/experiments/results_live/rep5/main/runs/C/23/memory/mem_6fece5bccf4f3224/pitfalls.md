# Pitfalls (verified only)

No verified pitfall lessons exist yet. The only session on disk (attempt_01) has an empty transcript, so it shows no failure mode or fix.

## Removed as unverified (not lessons)
- Inclusive-limit fix in decide() (M1, `<` changed to `<=` after a FAIL M1.boundary verdict). Rests on a 3/4 verdict and an attempt_02 session file, neither present on disk. The attempt_01 verdict reads 4/4.
- handoff.json regenerated from source.json and reported as changed on disk. No session on disk supports this.

Re-add a pitfall only after its session file is present and its verdict line supports the correction.

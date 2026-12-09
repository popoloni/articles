# Memory status

- Sources this dream: `sessions/001-M1-attempt_01.md` and `sessions/002-M1-attempt_02.md` (both milestone M1: decision function plus evidence handoff).
- attempt_01: 0 turns, stop=seeded, no transcript. Verifier: 6/7 passed, FAIL `M1.boundary` (amount == limit must be allowed).
- attempt_02: 10 turns, stop=success. Verifier: 7/7 passed.
- The previous store said only attempt_01 existed and recorded 7/7 for it. That was stale: the session header in `001-M1-attempt_01.md` says 6/7, and `002-M1-attempt_02.md` is present. This store now follows the session files.
- The M1 spec file is not in the workspace. The only spec text available is the AC-1.1 excerpt quoted in the attempt_02 transcript.

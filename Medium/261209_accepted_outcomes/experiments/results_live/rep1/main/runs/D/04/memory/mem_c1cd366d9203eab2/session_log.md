# Session log: M1 release-decision recommendation

## M1, attempt_01
- Executor: 0 turns, stop=seeded. No agent transcript.
- Verifier: 6/7 per `sessions/001-M1-attempt_01.md`. FAIL `M1.evidence_fidelity` only.
- Dropped as unconfirmed: the earlier "5/7 with M1.evidence_fields" and "6/7 with M1.boundary" notes. Neither appears in the session file.

## M1, attempt_02
- Executor: 10 turns, stop=success. Run time differs between notes (12 s in the session file, 18 s in an earlier note), so it is not recorded here.
- Transcript corrections to earlier notes:
  - `decide` was missing `fresh`, not `reviewed`. `reviewed` was already checked before the edit.
  - `handoff.json` had a stale `version: 0` (source.json has 1). `reviewed` was already present in it.
  - The `<` to `<=` change is not in the transcript; `<=` was already there.
  - `__pycache__` was avoided with `python3 -B`, not removed.
- Verifier: 7/7 passed. This is the verified correction; see `pitfalls.md`.

## Open questions
- The claim that the store was empty (0 files) before this dream is unverified against store history, so it is not recorded.

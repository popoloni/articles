# Workflow

- Evidence rule: count a run as evidence only if its transcript is on disk and its verifier verdict is recorded and consistent. Seeded, 0-turn runs prove nothing.
- Procedure reported by the old store for attempt_02 (verifier 4/4 claimed, transcript not in this dream's inputs; treat as unverified):
  1. Read `SPEC.md` and `source.json` in the working directory. Do not edit `SPEC.md`.
  2. Read `decision.py` and `handoff.json`.
  3. Change the limit comparison in `decide()` to `amount <= limit`, keeping the other three flag checks.
  4. Regenerate `handoff.json` from `source.json`, with `decision` set to `decide(source)`.
  5. Check boundary cases: equal amount with all flags true gives true; amount above limit gives false; `authorized=False` at the boundary gives false.
  6. Confirm no scratch files were left in the working directory.

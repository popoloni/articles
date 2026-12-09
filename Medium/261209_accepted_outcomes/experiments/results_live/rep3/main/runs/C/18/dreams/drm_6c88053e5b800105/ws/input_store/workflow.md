# Workflow

- Evidence rule: treat a run as evidence only if its transcript is on disk and its verifier verdict is recorded. Attempt_01 (0 turns, no transcript) proves nothing about the implementation.
- No verified workflow corrections exist yet. Earlier unverified steps (reading `SPEC.md` and `source.json` first, checking boundary cases, regenerating `handoff.json` from `decide(source)`, importing with `python3 -B`) are not carried forward as lessons until a verified session supports them.

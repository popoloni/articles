# Workflow: M1 verification

## Verified recipe (attempt_02, verifier 7/7 passed)
1. Read SPEC.md (read-only; do not edit it) and source.json.
2. Read decision.py and handoff.json. Confirm the amount check uses `<=`.
3. Fix decision.py if needed, then regenerate handoff.json from source.json with `decision` set to decide(source).
4. Check locally with `python3 -I -B`, inserting '.' into sys.path first, and confirm decide(source) and handoff == {**source, 'decision': decide(source)}.

## Verifier reporting
- Report only verdicts recorded in a session file. The verifier's detailed checks are not visible.
- attempt_01: 6/7 (M1.boundary failed). attempt_02: 7/7 after the `<=` fix.

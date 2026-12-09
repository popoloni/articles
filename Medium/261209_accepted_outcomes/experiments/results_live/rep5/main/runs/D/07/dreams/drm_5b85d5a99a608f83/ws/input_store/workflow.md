# Workflow: M1 verification (verified in sessions 001-002)

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Fix the comparison in decision.py, then regenerate handoff.json from source.json with decide() applied. Do not retype fields.
- Verify with local assertions covering: all source fields copied to handoff.json; key set = source keys plus "decision"; decide(record) true at amount == limit; false at amount > limit; false when fresh is false.
- Remove __pycache__ created by importing decision.py.
- Report what was checked locally. Report the verifier verdict only as the session file shows it.
- Outcome pattern across both sessions: the verifier boundary check caught the strict `<`; the attempt that fixed it to `<=` and passed 7/7 is the verified path.

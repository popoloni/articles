# Workflow: M1 verification (from session 002, verifier 7/7)

- Read SPEC.md and source.json before editing. Check decision.py and handoff.json against them.
- Fix decide() so it checks `amount <= limit`, `authorized`, `fresh`, and `reviewed`.
- Regenerate handoff.json from source.json rather than hand-editing it. Use `python3 -B` so no __pycache__ is created, or delete __pycache__ before finishing.
- Assert locally: every source.json field matches handoff.json in value and type; the only extra key is `decision`; boundary cases (amount == limit returns True, amount > limit returns False, any false flag returns False).
- Report what was checked locally. Session 002 did not run the hidden verifier.

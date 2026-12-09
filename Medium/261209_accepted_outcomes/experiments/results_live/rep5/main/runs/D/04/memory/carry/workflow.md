# Workflow: M1 verification (from session 002, verifier 7/7)

- Read SPEC.md and source.json before editing. Check decision.py and handoff.json against them.
- After editing decide(), assert the boundary cases directly: all flags true with amount == limit returns True; amount > limit returns False; authorized false returns False; reviewed false returns False.
- Regenerate handoff.json from source.json rather than hand-editing it, then assert every source.json field matches handoff.json.
- Remove __pycache__ before finishing.
- Report what was checked locally. Session 002 said the hidden verifier was not run.

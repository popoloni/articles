# Pitfalls (verified)

- Strict vs inclusive comparison: the spec's "equality is allowed" wording was missed in attempt 001, which failed verifier check M1.boundary (1 of 7 failed). Re-read boundary wording in the spec before writing comparisons.
- Attempt 001 recorded no executor run (0 turns, stop=seeded), so that failure carried no implementation evidence of its own.
- Handoff drift: `handoff.json` must match `source.json` field for field, plus `decision`. Regenerate it by calling `decide()` on the source record rather than hand-editing it.
- Inline `python3 -c` one-liners failed in attempt 002 because `importlib` was used without an import. Import the module you reference, or use a script file.

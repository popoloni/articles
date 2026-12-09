# Workflow

## Verified (attempt_02 transcript per prior store, verifier 7/7)
- Read the spec, source.json, and existing workspace files (SPEC.md, source.json, decision.py, handoff.json) before editing.
- Fix the code first, then regenerate derived outputs (handoff.json) from source.json by calling `decide()`, rather than hand-editing them.
- Import workspace modules with `sys.path.insert(0, '.')`, and remove `__pycache__` afterwards.
- The verifier's verdict, not the executor's self-checks, is the pass signal. After fixing, test the boundary (amount == limit with all flags true), one step above it, and each flag set to False.

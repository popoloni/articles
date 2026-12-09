# Workflow

## Verified
- The verifier's verdict, not the executor's self-checks, is the pass signal. Verify the AC-1.1 conditions and the boundary yourself.

## Unconfirmed leads (from notes; no supporting transcript in the sessions)
- Read SPEC.md, source.json, and existing workspace files before editing.
- Regenerate derived outputs from source.json rather than hand-editing them.
- Import workspace modules with `sys.path.insert(0, '.')`, and remove `__pycache__` before finishing.

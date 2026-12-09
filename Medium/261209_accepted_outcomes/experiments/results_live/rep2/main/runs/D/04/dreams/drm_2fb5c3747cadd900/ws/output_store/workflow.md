# Workflow (observed in M1 sessions)

- Read SPEC.md, source.json, and the existing workspace files before editing. Fix the code first, then regenerate derived outputs from source.json.
- Import workspace modules with `sys.path.insert(0, '.')` before importing, since the working directory may not be on sys.path.
- Remove `__pycache__` created by importing workspace modules before finishing.
- The executor's own self-checks are not the verifier's verdict. Verify each AC-1.1 condition and the boundary yourself, then rely on the verifier's result.

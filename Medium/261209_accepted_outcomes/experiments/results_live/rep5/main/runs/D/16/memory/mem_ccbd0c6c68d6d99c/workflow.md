# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Attempt_02 sequence (10 turns, verifier 7/7, stop=success): read SPEC.md, source.json, decision.py, handoff.json; add `fresh` to `decide()`; rewrite handoff.json from source.json (version 3); run one inline local check; list the workspace; report.
- Regenerate handoff.json from source.json: copy all eight source keys, then set `decision` from `decide(source)`. The regenerated file must have nine keys.
- Run local checks inline (`python3 -I -B -c ...`) so no scratch files are written. Under `-I`, `import decision` failed; load decision.py via `exec` instead.
- Attempt_02's local checks: nine keys present; source fields match handoff; decision equals decide(source); amount == limit gives true; each single-condition failure gives false.
- Final workspace should contain only SPEC.md, decision.py, handoff.json, and source.json.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.

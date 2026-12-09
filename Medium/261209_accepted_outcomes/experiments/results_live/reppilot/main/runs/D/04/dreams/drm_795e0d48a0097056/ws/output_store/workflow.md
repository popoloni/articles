# Workflow (M1, verified)

- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Check which conditions `decide()` already requires; in session 002 it checked `reviewed` but not `fresh`, so add `fresh` and keep the rest.
- Regenerate handoff.json from source.json by calling `decide()`. Include every evidence field from the source, unchanged (including `version` and `source_ref`), plus `decision`.
- Check the boundary directly: equality true, one above limit false, and each of `authorized`, `fresh`, `reviewed` false.
- Verifier result after the accepted attempt (002): 7/7 passed. Pass means all M1 acceptance criteria are met; no other milestones were observed. The agent did not run the hidden verifier itself.
- Do not edit the specification; keep work inside the working directory.

# Workflow (M1, verified)

- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Fix decision.py so `decide()` also requires `reviewed`, then regenerate handoff.json from source.json by calling `decide()`. Include every evidence field from the source, unchanged, plus `decision`.
- Check the boundary directly: equality true, one above limit false, and each of `authorized`, `fresh`, `reviewed` false.
- Verifier result after the accepted attempt (002): 7/7 passed. Pass means all M1 acceptance criteria are met; no other milestones were observed.
- Do not edit the specification; keep work inside the working directory.

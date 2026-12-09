# Pitfalls (corrections backed by session evidence)

## `decide(record)` must include `reviewed` (spec AC-1.1)

- Verified defect (attempt 01, verifier 5/7): `decide` ignored `reviewed`, which caused `M1.evidence_fields` and `M1.evidence_fidelity` to fail.
- Fix confirmed in attempt 02 (verifier 7/7): `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true.
- The equality case must be allowed (`amount <= limit`). Attempt 02's check showed equal gives true, one over gives false, one under gives true, and each of authorized/fresh/reviewed set false gives false. Attempt 02's transcript shows `<=` was already in place, so no `<` to `<=` change is recorded.

## Handoff must copy every evidence field and be regenerated from the source record

- Attempt 02 regenerated `handoff.json` from `source.json` by copying id, amount, limit, authorized, fresh, reviewed, version and source_ref, then adding `decision` from `decide()`. Nine fields total.
- The earlier attempt-02 handoff was missing `reviewed` and had been hand-edited from a stale record. Do not hand-edit; regenerate.
- Do not carry over example records (R12, R14) from notes. The source record is whatever `source.json` contains.

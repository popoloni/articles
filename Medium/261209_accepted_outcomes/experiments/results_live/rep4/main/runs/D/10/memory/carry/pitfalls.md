# Pitfalls (corrections backed by verifier results)

## `decide(record)` must check `reviewed` (spec AC-1.1)

- Verified: attempt 01's `decision.py` checked only `amount <= limit`, `authorized` and `fresh`. It ignored `reviewed`. The verifier reported FAIL `M1.evidence_fields` and FAIL `M1.evidence_fidelity`.
- Verified fix (attempt 02): `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true. The verifier then reported 7/7.
- Equality is allowed by the spec (`amount <= limit`). Attempt 02 checked this at the boundary: equal gave true, one over gave false, one under gave true.
- Before finishing, test: equal amount (true), one over limit (false), one under limit (true), and each of authorized, fresh and reviewed set to false (false).
- Note: the earlier store's claim that `<` caused an `M1.boundary` failure in attempt 01 is not supported by the session. Attempt 02's starting file already used `<=`.

## Handoff must be derived from the source record (M1)

- Verified: attempt 02 regenerated `handoff.json` by copying the fields of `source.json` (id, amount, limit, authorized, fresh, reviewed, version, source_ref) and adding `decision` from `decide()`. It did not hand-edit the file. The verifier reported 7/7.
- Attempt 01's handoff omitted `reviewed`, which is one cause of its evidence failures.
- Check that `decision` agrees with `decide()` on `source.json`, and that every source field, including `reviewed`, is present.

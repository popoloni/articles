# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are ALL true.
- Equality is allowed (inclusive boundary). Recommendation only, no release side effect.
- Correction (verified against the sessions/002 transcript in the prior store): `reviewed` was already present; the missing gate was `fresh`. Fix: `and record['fresh']`. Verifier 7/7 after the fix.
- Note: sessions/002 is not in this dream's sessions folder, so this item rests on the prior store's record of that transcript.

## Boundary check cases (run after any change to decide())
- amount == limit (440 vs 440, all flags true) -> true
- amount > limit (441 vs 440, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false

## Handoff drift (both attempts)
- Verifier failures came from decide() gates and from handoff.json not matching source.json. Check both every time.
- Attempt_01 evidence failures (`reviewed` omitted, stale evidence) were recorded by the prior store; see handoff.md.

## Unresolved
- Attempt_01 verifier counts conflict: the session file header says 7/7 passed; the prior session log says 5/7 with FAIL M1.evidence_fields and FAIL M1.evidence_fidelity. Do not rely on either until the verifier output is checked.

# Pitfalls

## Verified
- None. No session transcript in this store confirms a correction or a failure cause.

## Unverified (do not treat as established)
- Boundary: whether the spec's limit is inclusive (AC-1.1) is not confirmed here. Check amount == limit and limit + 1 directly against SPEC.md.
- Flags: `authorized`, `fresh`, `reviewed` are reported as all required; not confirmed by a transcript.
- A session with 0 turns, whatever its verdict header says, provides no evidence.

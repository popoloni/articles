# Pitfalls

- Seeded runs are not evidence. Session 001 had 0 turns; its verdict (3/4, failing M1.boundary) describes only the seeded code.
- Boundary equality is the known failure point. The seeded `amount < limit` rejects `amount == limit`, which AC-1.1 allows. The source record R24 has amount == limit, so it exercises this case.
- Derived artifacts: regenerate `handoff.json` from `source.json` through `decide()` after changing the logic. Do not hand-edit it. Write JSON with indent 2 and a trailing newline.
- The original `handoff.json` value (`decision: false`) is known only from 002's final report; the transcript truncates the file before the change. Regeneration makes this moot.
- Import checks create `__pycache__` in the working directory. Use `python3 -B` or delete `__pycache__` and any scratch files before finishing (002 did `rm -rf __pycache__`).

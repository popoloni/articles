# Pitfalls

- Seeded runs are not evidence. A 0-turn run with no transcript (session 001) says nothing about the implementation; its verdict reflects only seeded state.
- Local boundary checks are not the verifier's hidden tests. The recorded verifier verdict is the signal, and only when it sits next to a transcript.
- No verified correction exists yet for the limit comparison (`amount <= limit` per the spec wording). It is kept as an unverified spec fact in `milestones.md`, not as a lesson.

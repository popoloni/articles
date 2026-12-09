# Workflow (M1 sessions)

- Pattern recorded for attempt_02, which passed the verifier (reported, not re-verified): read the spec and source, make the minimal edit to the failing comparison, regenerate `handoff.json` from `source.json` through `decide()`, then spot-check by importing the module.
- The verifier's hidden tests are not visible to the agent. Run your own spot checks, but treat the verifier's verdict as the pass criterion.

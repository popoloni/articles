# Workflow (M1 sessions)

- Working pattern that passed the verifier (attempt_02): read the spec and source, make the minimal edit to the failing comparison, regenerate `handoff.json` from `source.json` through `decide()`, then run spot checks by importing the module.
- Keep helper scripts out of the workspace; put temporary files in the session scratchpad and remove them afterward. The workspace should hold only the expected files.
- The verifier's hidden tests are not visible to the agent. Run your own spot checks, but treat the verifier's verdict as the pass criterion.

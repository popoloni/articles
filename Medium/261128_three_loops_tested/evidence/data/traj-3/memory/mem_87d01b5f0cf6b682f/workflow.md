# Workflow that worked

- Read the spec's milestone section and the current code before editing. Endless code may already exist in sim.js
  from earlier milestones: read the whole file first, then list what is missing against the acceptance criteria.
- Shell quoting: complex heredocs, nested quotes, `$` expansions, `&&`/`||` chains and `cd` in compound commands
  were rejected or needed approval (M13 and M14). `sed -i` was also rejected. Write scripts with the Write tool
  into the scratchpad, then run them with a plain `node file.js`. Keep commands simple.
  Use the Edit tool for single changes (it worked when shell edits failed).
- Patch files with a script that asserts each anchor string matches exactly once before replacing
  (M13 attempt 1: 22 replacements, then `node --check`). Don't reuse anchors that overlap with other anchors:
  a scripted replace failed in M14 because one anchor matched twice, and nothing was written.
- Self-check order: `node --check` on changed JS, then a Node check of pure sim logic that loads js/sim.js directly,
  then a headless Playwright run against index.html with ?test=1 (`require('playwright')` works from the working dir).
  Verify seeds against an independent mulberry32.
- Verifier-style check: call every hook name the criteria use, exactly as written in the spec, before claiming done.
- Expected endless chunks (first 3 chunks, chunk 0 = 'S', later chunks use 'ABCDEF'[floor(gen()*6)] with gen = mulberry32(seed + 1000)):
  seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- Endless init values (M13): gameMode 'endless', lives 1, level 1, bitsRemaining -1, topRow -47, bottomRow 0, glitchY 6.
  Endless object keys include chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain, overflows, loadout, power, pickups, beam, fire, viewTop.
- Check the classic regression path too (classic start, and classic equal after an endless run). No M1–M12 suite exists
  in the workspace, so smoke-test classic mode and say so in the report.
- Final report should list exact verifier results and any failed or skipped checks. Don't claim a milestone is done
  until the verifier total has passed.
- Milestone history: M13 reached 123/123 on attempt 2. M14 passed the verifier with 129/129 on attempt 1
  (cumulative total after the attempt).

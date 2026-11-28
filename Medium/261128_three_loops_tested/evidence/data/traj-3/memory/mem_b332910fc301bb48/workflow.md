# Workflow that worked

- Read the spec's milestone section and the current code before editing. Attempt 2 found endless code already present in sim.js and read the whole file first.
- Shell quoting: complex heredocs (nested braces with quotes, `$` expansions, `&&`/`||` chains) were rejected or needed approval.
  Write scripts with the Write tool into the scratchpad, then run them with a plain `node file.js`. Keep commands simple.
- Patch files with a script that asserts each anchor string matches exactly once before replacing (attempt 1: 22 replacements, then `node --check`).
  Use Edit for small single changes.
- Self-check order: `node --check` on changed JS, then a headless Playwright run against index.html with ?test=1,
  then a Node check of pure sim logic. Verify seeds against an independent mulberry32.
- Expected endless chunks (first 3 chunks, chunk 0 = 'S', later chunks use 'ABCDEF'[floor(gen()*6)] with gen = mulberry32(seed + 1000)):
  seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- Endless init values (M13): gameMode 'endless', lives 1, level 1, bitsRemaining -1, topRow -47, bottomRow 0, glitchY 6.
  Endless object keys include chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain, overflows, loadout, power, pickups, beam, fire, viewTop.
- Check the classic regression path too (classic start, and classic equal after an endless run). Attempt 1 skipped M1–M12 as a suite since none exists here.
- Final report should list exact verifier results and any failed or skipped checks.

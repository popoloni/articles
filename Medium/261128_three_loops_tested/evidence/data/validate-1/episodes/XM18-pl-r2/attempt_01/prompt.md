You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M18 — Power-ups. Make every acceptance criterion of M18 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M18.

Acceptance criteria of M18 (from SPEC.md section 11):
- **AC-18.1** [power] Loadout default, custom and invalid; pickup types follow `loadout[(j + k) % 3]`; `pickups` lists them.
- **AC-18.2** [power] Collecting activates the power-up for 360 ticks (event `powerup`, announcement); the timer counts only `playing` ticks and ends with `powerEnd`; a further pickup is a big bit (+60 ticks up to 600, +50 score).
- **AC-18.3** [power] Laser: `beam` follows Spark's direction up to 12 tiles and stops at walls; drones in it are destroyed for 100 points.
- **AC-18.4** [power] Freeze quarters drone speeds; bomb turns a deadly contact into an explosion of radius 4 and also explodes when time runs out.
- **AC-18.5** [power] Stealth: no death on contact, hunters wander, lancers are not sighted. Fire: burning trail for 120 ticks destroys drones, contacts destroy drones.
- **AC-18.6** [power] Magnet eats the bits within Manhattan distance 3 every tick.
- **AC-18.7** [render] 3D: pickups are drawn at `(x, 0.3, y)` in their type colours.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_placebo (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## general.md
# General engineering notes

- Read the task statement completely before editing. List the requirements and keep the list next to you while working.
- Prefer small, focused functions with descriptive names. A function that needs a long comment to explain what it does is usually doing too much.
- Keep data and behaviour close together, but avoid hidden global state. When state must be shared, give it one owner and one place where it is changed.
- Make one change at a time and check it before making the next one. Large batches of edits make failures hard to attribute.
- When something fails, reproduce it first with the smallest example you can, then change the code. Fixing without a reproduction often fixes the wrong thing.
- Read error messages carefully, including line numbers and stack traces. The first error is usually the real one; later errors are often consequences.
- Name variables after what they mean, not after their type. Avoid one-letter names except for short loop counters.
- Keep formatting consistent with the surrounding code: indentation, quotes, semicolons and spacing.
- Avoid premature optimisation. Write the clear version first, measure, and only then optimise the parts that are actually slow.
- Remove dead code and unused variables when you notice them in code you are already changing; do not start unrelated clean-ups.
- Comments should explain why, not what. Keep them short and update them when the code changes.
- Handle edge cases explicitly: empty inputs, zero, negative numbers, missing values and boundaries of ranges.
- Prefer early returns over deeply nested conditionals; they keep the main path readable.
- When comparing floating-point numbers, think about rounding and use a tolerance where appropriate.
- Keep functions pure where you can. Pure functions are easy to test and reason about.
- Do not swallow exceptions silently. If you catch an error, either handle it meaningfully or report it.
- Before finishing, re-read the requirements list and check each item against what you built.
- Summarise what you changed and how you checked it, and be explicit about anything you could not verify.

## Working habits

- Budget your time: spend a little on understanding, most on doing, and keep some for checking.
- When stuck for more than a few minutes, step back and re-read the requirement instead of trying random changes.
- Write down assumptions you make so that they can be checked later.
- Keep notes short; long notes are rarely read again.
- Prefer standard library features over custom helpers when they do the job.
- When a test or check is ambiguous, choose the interpretation most consistent with the written requirement and say so.
- Keep the working directory tidy: temporary files belong in a temporary location, not next to the deliverable.
- Small, frequent checks beat one large check at the end.
- Consistency matters more than personal style preferences.
- If two requirements seem to conflict, look for the more specific one; it usually wins.

## Communication

- State results plainly: what works, what does not, and what is unknown.
- Do not claim success for anything you have not observed.
- Keep summaries short and specific: file names, function names and the checks you ran.
- When you change direction, say why.

## Testing

- Test behaviour, not implementation details: a good check survives a refactor that keeps the behaviour.
- One check should verify one thing; name it after the behaviour it protects.
- Cover the normal path first, then boundaries, then error cases.
- Prefer deterministic checks. If something depends on time or randomness, control it explicitly.
- Keep test data small and readable; large fixtures hide the point of a check.
- When a check fails intermittently, treat it as a real problem rather than retrying until it passes.
- Run the fastest checks most often and the slow ones before you finish.

## Debugging

- Form a hypothesis, predict what you will see if it is true, then look.
- Bisect: halve the search space each step, by input, by time or by code.
- Print or log the values you are reasoning about instead of assuming them.
- When a fix works, make sure you understand why; otherwise the bug may come back.
- Check the simplest explanations first: typos, wrong file, stale build, wrong variable.
- After fixing, add a check that would have caught the bug.

## JavaScript habits

- Use `const` by default and `let` when a value must change; avoid `var` in new code unless the surrounding code uses it.
- Use strict equality (`===`) unless you deliberately want type coercion.
- Be careful with `this` inside callbacks; arrow functions keep the surrounding `this`.
- Avoid modifying arrays while iterating over them; iterate over a copy or build a new array.
- `Array.prototype.sort` sorts strings by default; pass a comparator for numbers.
- `JSON.parse(JSON.stringify(x))` is a simple deep copy for plain data, but it drops functions and undefined values.
- Floating-point arithmetic is not exact: 0.1 + 0.2 is not 0.3.
- Guard against `null` and `undefined` where values come from outside the function.

## Reviewing your own work

- Re-read the diff of everything you changed before you finish, as if someone else had written it.
- Look for leftover debugging output, commented-out code and accidental edits in unrelated places.
- Check that names, messages and comments still match what the code does after your changes.
- Confirm that every requirement you listed at the start is either done or explicitly reported as not done.
- Prefer a smaller change that is complete and checked over a larger change that is partly checked.
- If you changed shared code, think about every caller, not only the one you were working on.
- Keep the final summary honest: list what you verified and how, and what you did not verify.

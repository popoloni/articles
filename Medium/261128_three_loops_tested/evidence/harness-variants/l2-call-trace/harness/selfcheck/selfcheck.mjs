// Public conformance kit for SPARK RUN. Derived from SPEC.md only (sections 3, 5.1, 6 and 10).
// It checks the contract shape and basic invariants; it is NOT the acceptance suite.
// Usage: node selfcheck.mjs   (run from the workspace directory)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');

const dir = process.cwd();
const spec = readFileSync(path.join(dir, 'SPEC.md'), 'utf8');
const maze = spec.match(/```\n(#{27}\n[\s\S]*?)```/)[1].replace(/\n$/, '').split('\n');
const problems = [];
const check = (cond, msg) => { if (!cond) problems.push(msg); };

const browser = await chromium.launch();
for (const test of [true, false]) {
  const page = await (await browser.newContext()).newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e.message || e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(pathToFileURL(path.join(dir, 'index.html')).href + (test ? '?test=1' : ''));
  const ok = await page.waitForFunction(() => window.SparkRun && typeof window.SparkRun.getState === 'function', null, { timeout: 5000 }).then(() => true, () => false);
  check(ok, `window.SparkRun.getState missing (${test ? 'test' : 'normal'} mode)`);
  if (!ok) continue;
  const r = await page.evaluate(({ maze, test }) => {
    const S = window.SparkRun, out = [];
    const fns = ['reset', 'step', 'input', 'key', 'getState'].filter(f => typeof S[f] !== 'function');
    const dbg = ['setPlayer', 'setDrone', 'setMode', 'eatBits', 'setScore', 'setFlags', 'kill'].filter(f => !S.debug || typeof S.debug[f] !== 'function');
    if (fns.length || dbg.length) return ['missing hook members: ' + fns.concat(dbg.map(d => 'debug.' + d)).join(', ')];
    out.push(['initial phase', S.getState().phase === 'title']);
    { const V = S.view3d, n = ['getView','setView','getCameraMode','setCameraMode','getCamera','project','render','pixel','stats'].filter(f => !V || typeof V[f] !== 'function'); if (n.length) out.push(['SparkRun.view3d members missing (SPEC 13.2): ' + n.join(', '), false]); }
    { const st = S.step(1); out.push(['step() must return the state object (SPEC 6)', !!st && typeof st.tick === 'number']); }
    if (!test) return out;
    let s = S.reset();
    const fields = ['phase', 'tick', 'level', 'score', 'highScore', 'lives', 'extraLifeAwarded', 'bitsEaten', 'bitsRemaining', 'maze', 'player', 'drones', 'mode', 'modeTicksLeft', 'overload', 'bonus', 'audio', 'reducedMotion', 'events'];
    out.push(['getState fields: missing ' + fields.filter(f => !(f in s)).join(', '), fields.every(f => f in s)]);
    out.push(['maze equals SPEC 5.1', JSON.stringify(s.maze.tiles) === JSON.stringify(maze)]);
    out.push(['bitsRemaining 233 after reset', s.bitsRemaining === 233]);
    out.push(['phase ready after reset', s.phase === 'ready']);
    out.push(['four drones in order hunter, scout, pincer, drifter', s.drones.map(d => d.name).join() === 'hunter,scout,pincer,drifter']);
    const t0 = s.tick; s = S.step(5); out.push(['step(5) advances tick by 5', s.tick - t0 === 5]);
    const copy = S.getState(); copy.player.x = 99; out.push(['getState returns a copy', S.getState().player.x !== 99]);
    S.reset({ phase: 'playing', seed: 2 }); S.debug.setFlags({ invulnerable: true });
    let bad = null;
    for (let i = 0; i < 5000 && !bad; i++) {
      if (i % 17 === 0) S.input(['up', 'left', 'down', 'right'][(i * 13) % 4]);
      if (i % 1500 === 1000) S.debug.eatBits(250);
      s = S.step(1);
      const n = s.maze.tiles.join('').split('').filter(c => c === '.' || c === 'o').length;
      if (n !== s.bitsRemaining) bad = `tick ${s.tick}: bitsRemaining ${s.bitsRemaining} but ${n} collectibles in maze.tiles`;
      const pc = s.maze.tiles[s.player.tileY]?.[s.player.tileX];
      if (!bad && !['.', 'o', ' '].includes(pc)) bad = `tick ${s.tick}: Spark on tile ${JSON.stringify(pc)} at (${s.player.tileX},${s.player.tileY})`;
      for (const d of s.drones) {
        const c = s.maze.tiles[d.tileY]?.[d.tileX];
        if (!bad && ['active', 'frightened', 'returning'].includes(d.state) && !['.', 'o', ' '].includes(c)) bad = `tick ${s.tick}: ${d.name} (${d.state}) on tile ${JSON.stringify(c)}`;
      }
    }
    out.push(['5000-tick soak invariants' + (bad ? ': ' + bad : ''), !bad]);
    return out;
  }, { maze, test });
  if (typeof r[0] === 'string') { problems.push(...r); continue; }
  for (const [name, pass] of r) check(pass, name);
  check(!errors.length, `${test ? 'test' : 'normal'} mode: console errors or exceptions: ${errors.slice(0, 2).join(' | ')}`);
}
await browser.close();
if (problems.length) { console.log('SELFCHECK FAILED:\n- ' + problems.join('\n- ')); process.exit(1); }
console.log('SELFCHECK OK');

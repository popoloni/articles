// Independent playability test (not part of the acceptance suite the loop was judged on).
// An autopilot plays real games through the public hook only: no debug functions, no invulnerability.
// Usage: node verification/bot.mjs <gameDir> [games=5] [maxTicks=40000]
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');

const dir = path.resolve(process.argv[2]);
const games = +(process.argv[3] || 5), maxTicks = +(process.argv[4] || 40000);
const browser = await chromium.launch();
const results = [];
for (let g = 0; g < games; g++) {
  const page = await (await browser.newContext()).newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e.message || e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(pathToFileURL(path.join(dir, 'index.html')).href + '?test=1');
  await page.waitForFunction(() => window.SparkRun && window.SparkRun.getState);
  const r = await page.evaluate(({ seed, maxTicks }) => {
    const S = window.SparkRun, W = 27;
    const DV = { up: [0, -1], left: [-1, 0], down: [0, 1], right: [1, 0] };
    const walk = (t, c, r) => r >= 0 && r < 29 && '. o'.includes(t[r][((c % W) + W) % W]);
    let s = S.reset({ seed, phase: 'playing' });
    const log = { deaths: 0, levelsCleared: 0, maxLevel: 1, dronesEaten: 0, bonuses: 0, phases: {} };
    let lastPhase = s.phase, lastEv = 0;
    for (let i = 0; i < maxTicks && s.phase !== 'gameOver'; i++) {
      if (s.phase === 'playing' && i % 2 === 0) {
        const t = s.maze.tiles, p = s.player;
        const danger = new Set(), prey = new Set();
        for (const d of s.drones) {
          if (d.state === 'active') for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) if (Math.abs(dx) + Math.abs(dy) <= 2) danger.add(((d.tileX + dx + W) % W) + ',' + (d.tileY + dy));
          if (d.state === 'frightened' && s.overload.ticksLeft > 90) prey.add(d.tileX + ',' + d.tileY);
        }
        const start = p.tileX + ',' + p.tileY, prev = { [start]: null }, q = [[p.tileX, p.tileY]];
        let goal = null;
        while (q.length && !goal) {
          const [c, r] = q.shift();
          for (const [k, [dx, dy]] of Object.entries(DV)) {
            const nc = ((c + dx) % W + W) % W, nr = r + dy, key = nc + ',' + nr;
            if (key in prev || !walk(t, nc, nr) || danger.has(key)) continue;
            prev[key] = [c + ',' + r, k];
            if (prey.has(key) || t[nr][nc] === '.' || t[nr][nc] === 'o' || (s.bonus && nc === s.bonus.tileX && nr === s.bonus.tileY)) { goal = key; break; }
            q.push([nc, nr]);
          }
        }
        if (goal) { let k = goal, dir = null; while (prev[k] && prev[k][0] !== start) k = prev[k][0]; dir = prev[k] && prev[k][1]; if (dir) S.input(dir); }
        else { // flee: step to the neighbour farthest from active drones
          let best = null, bd = -1;
          for (const [k, [dx, dy]] of Object.entries(DV)) {
            const nc = p.tileX + dx, nr = p.tileY + dy; if (!walk(t, nc, nr)) continue;
            const dd = Math.min(...s.drones.filter(d => d.state === 'active').map(d => Math.abs(d.tileX - nc) + Math.abs(d.tileY - nr)), 99);
            if (dd > bd) { bd = dd; best = k; }
          }
          if (best) S.input(best);
        }
      }
      s = S.step(1);
      if (s.phase !== lastPhase) {
        log.phases[s.phase] = (log.phases[s.phase] || 0) + 1;
        if (s.phase === 'dying') log.deaths++;
        if (s.phase === 'levelComplete') log.levelsCleared++;
        lastPhase = s.phase;
      }
      for (const e of s.events) if (e.tick > lastEv) { if (e.type === 'droneEaten') log.dronesEaten++; if (e.type === 'bonusEaten') log.bonuses++; }
      lastEv = s.tick;
      log.maxLevel = Math.max(log.maxLevel, s.level);
    }
    return { ...log, finalPhase: s.phase, score: s.score, ticks: s.tick, lives: s.lives };
  }, { seed: 100 + g, maxTicks });
  results.push({ game: g + 1, seed: 100 + g, ...r, errors: errors.length });
  console.error(JSON.stringify(results[results.length - 1]));
  await page.context().close();
}
await browser.close();
console.log(JSON.stringify(results, null, 2));
process.exit(0);

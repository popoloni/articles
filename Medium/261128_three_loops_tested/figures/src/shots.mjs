// Raw game screenshots for Figures 1 and 2 (Playwright + Chromium; the game runs in test mode, driven through window.SparkRun).
// Usage: node figures/src/shots.mjs game <raw output dir>   then   python3 figures/src/compose_screens.py <raw output dir> figures
import { createRequire } from 'module';
import path from 'node:path';
import { mkdirSync } from 'node:fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const dir = path.resolve(process.argv[2]), out = path.resolve(process.argv[3]);
mkdirSync(out, { recursive: true });
const url = 'file://' + dir + '/index.html?test=1';
const b = await chromium.launch();
async function page(vp, opts = {}) {
  const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 2, ...opts });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(url); await p.waitForTimeout(400);
  return { p, ctx, errs };
}
const S = (p, f, ...a) => p.evaluate(f, ...a);
// autopilot: head north, sidestep along corridors when blocked
async function runEndless(p, seed, ticks = 900) {
  await S(p, (seed) => { const R = window.SparkRun; R.reset({ mode: 'endless', seed, phase: 'playing' }); R.debug.setFlags({ invulnerable: true, freezeGlitch: true }); }, seed);
  await S(p, (ticks) => {
    const R = window.SparkRun; let flip = 0;
    const open = (x, y) => { const c = R.endless.tileAt(x, y); return c !== null && c !== '#'; };
    for (let i = 0; i < ticks; i++) {
      const s = R.getState(), q = s.player;
      const centred = Math.abs(q.x - Math.round(q.x)) < 1e-6 && Math.abs(q.y - Math.round(q.y)) < 1e-6;
      if (centred) {
        if (open(q.tileX, q.tileY - 1)) R.input('up');
        else if (q.dir === 'left' || q.dir === 'right') { const dx = q.dir === 'left' ? -1 : 1; if (!open(q.tileX + dx, q.tileY)) R.input(q.dir === 'left' ? 'right' : 'left'); }
        else { flip ^= 1; R.input(flip ? 'left' : 'right'); }
      }
      R.step(1);
    }
  }, ticks);
  return S(p, () => { const s = window.SparkRun.getState(); return { y: s.player.y, dir: s.player.dir, chain: s.endless.chain, dist: s.endless.distance, score: s.score, drones: s.drones.length, pickups: s.endless.pickups.length }; });
}
// 1. title
{ const { p, ctx } = await page({ width: 900, height: 900 });
  await S(p, () => window.SparkRun.reset({ phase: 'title' })); await p.waitForTimeout(300);
  await p.screenshot({ path: out + '/shot_title.png' }); await ctx.close(); }
// 2. classic 2D mid-game
{ const { p, ctx } = await page({ width: 900, height: 900 });
  await S(p, () => { const R = window.SparkRun; R.reset({ phase: 'playing', seed: 7 }); R.debug.setFlags({ invulnerable: true });
    const plan = [['left', 60], ['up', 40], ['right', 80], ['down', 30], ['left', 50]]; for (const [d, n] of plan) { R.input(d); R.step(n); } });
  await p.waitForTimeout(300); await p.screenshot({ path: out + '/shot_classic2d.png' }); await ctx.close(); }
// 3. classic 3D chase
{ const { p, ctx } = await page({ width: 900, height: 900 });
  await S(p, () => { const R = window.SparkRun; R.reset({ phase: 'playing', seed: 7 }); R.debug.setFlags({ invulnerable: true }); R.view3d.setView('3d'); R.view3d.setCameraMode('chase');
    const plan = [['left', 60], ['up', 40], ['right', 50]]; for (const [d, n] of plan) { R.input(d); R.step(n); } R.view3d.render(); });
  await p.waitForTimeout(300); await p.screenshot({ path: out + '/shot_classic3d_chase.png' }); await ctx.close(); }
// 4. overflow 2D with glitch close behind
{ const { p, ctx } = await page({ width: 900, height: 900 });
  const st = await runEndless(p, 3);
  await S(p, (y) => { window.SparkRun.debug.setGlitch(y + 6.5); window.SparkRun.step(1); }, st.y);
  await p.waitForTimeout(300); await p.screenshot({ path: out + '/shot_overflow2d.png' }); console.log('overflow2d', JSON.stringify(st)); await ctx.close(); }
// 5. overflow 3D top camera with glitch
{ const { p, ctx } = await page({ width: 900, height: 900 });
  const st = await runEndless(p, 3);
  await S(p, (y) => { const R = window.SparkRun; R.debug.setGlitch(y + 7); R.view3d.setView('3d'); R.view3d.setCameraMode('top'); R.reset; R.step(40); R.view3d.render(); }, st.y);
  await p.waitForTimeout(300); await p.screenshot({ path: out + '/shot_overflow3d_top.png' }); await ctx.close(); }
// 6/7. overflow 3D chase and first person: keep piloting until a long corridor opens ahead
for (const [mode, file, seed] of [['chase', 'shot_overflow3d_chase.png', 5], ['first', 'shot_overflow3d_first.png', 5]]) {
  const { p, ctx } = await page({ width: 900, height: 900 });
  await runEndless(p, seed, 700);
  await S(p, (mode) => { const R = window.SparkRun; R.view3d.setView('3d'); R.view3d.setCameraMode(mode); }, mode);
  const ok = await S(p, () => {
    const R = window.SparkRun; let flip = 0;
    const open = (x, y) => { const c = R.endless.tileAt(x, y); return c !== null && c !== '#'; };
    for (let i = 0; i < 900; i++) {
      const q = R.getState().player;
      const centred = Math.abs(q.x - Math.round(q.x)) < 1e-6 && Math.abs(q.y - Math.round(q.y)) < 1e-6;
      if (i > 60 && q.dir === 'up' && [1, 2, 3, 4, 5, 6].every(k => open(q.tileX, q.tileY - k))) { R.step(8); R.view3d.render(); return true; }
      if (centred) {
        if (open(q.tileX, q.tileY - 1)) R.input('up');
        else if (q.dir === 'left' || q.dir === 'right') { const dx = q.dir === 'left' ? -1 : 1; if (!open(q.tileX + dx, q.tileY)) R.input(q.dir === 'left' ? 'right' : 'left'); }
        else { flip ^= 1; R.input(flip ? 'left' : 'right'); }
      }
      R.step(1);
    }
    R.view3d.render(); return false;
  });
  await p.waitForTimeout(300); await p.screenshot({ path: out + '/' + file }); console.log(file, ok); await ctx.close();
}
// 8. phone
{ const ctx = await b.newContext({ ...devices['iPhone 13'] }); const p = await ctx.newPage(); await p.goto(url); await p.waitForTimeout(400);
  const st = await runEndless(p, 3);
  await S(p, (y) => { window.SparkRun.debug.setGlitch(y + 7); window.SparkRun.step(1); }, st.y);
  await p.waitForTimeout(300); await p.screenshot({ path: out + '/shot_phone.png' }); await ctx.close(); }
await b.close();

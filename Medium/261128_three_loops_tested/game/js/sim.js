/* SPARK RUN — simulation (no DOM, no wall-clock time). */
(function () {
  'use strict';

  var MAZE = [
    '###########################',
    '#............#............#',
    '#o###.######.#.######.###o#',
    '#.###.######.#.######.###.#',
    '#.........................#',
    '#.###.###.#######.###.###.#',
    '#.###.###.#######.###.###.#',
    '#.....###.........###.....#',
    '#####.#######.#######.#####',
    '#####.#######.#######.#####',
    '#####.###         ###.#####',
    '#####.### ###-### ###.#####',
    '#####.### #=====# ###.#####',
    '          #=====#          ',
    '#####.### #=====# ###.#####',
    '#####.### ####### ###.#####',
    '#####.###         ###.#####',
    '#####.#######.#######.#####',
    '#####.#######.#######.#####',
    '#.........................#',
    '#.###.###.#######.###.###.#',
    '#.###.###.#######.###.###.#',
    '#o....###.... ....###....o#',
    '###.#.###.#######.###.#.###',
    '###.#.###.#######.###.#.###',
    '#.....###.........###.....#',
    '#.###.###.#######.###.###.#',
    '#.........................#',
    '###########################'
  ];
  var W = 27, H = 29;
  var EPS = 1e-6;
  var DIRS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
  var OPP = { up: 'down', down: 'up', left: 'right', right: 'left' };
  var ORDER = ['up', 'left', 'down', 'right'];
  var NAMES = ['hunter', 'scout', 'pincer', 'drifter'];
  // Endless drone types (14.5): start direction and speed in tiles per second.
  var EDRONE_TYPES = ['hunter', 'sleeper', 'lancer', 'faller', 'sweeper'];
  var EDRONE_DIR = { hunter: 'left', sleeper: 'left', lancer: 'down', faller: 'down', sweeper: 'right' };
  var EDRONE_SPEED = { hunter: 6.5, sleeper: 6.5, lancer: 10, faller: 4, sweeper: 5 };
  var LANCER_RANGE = 12;
  var START = {
    hunter: { x: 13, y: 10, dir: 'left', state: 'active' },
    scout: { x: 13, y: 13, dir: 'up', state: 'docked' },
    pincer: { x: 11, y: 13, dir: 'up', state: 'docked' },
    drifter: { x: 15, y: 13, dir: 'up', state: 'docked' }
  };
  var CORNERS = { hunter: [24, -2], scout: [2, -2], pincer: [26, 30], drifter: [0, 30] };
  var GATE_EXIT = [13, 10];
  var DOCK_CENTRE = [13, 13];
  var BONUS_TILE = [13, 16];
  var PLAYER_START = [13, 22];
  var CHAIN = [150, 300, 600, 1200];
  var POWER_KINDS = ['laser', 'freeze', 'bomb', 'stealth', 'fire', 'magnet'];
  var POWER_TICKS = 360, POWER_MAX = 600, FIRE_TICKS = 120, BLAST_RADIUS = 4, BEAM_LENGTH = 12;
  var LOST_LIFE_RELEASE = [60, 180, 300];
  var IDLE_LIMIT = 240;
  var PHASES = ['title', 'ready', 'playing', 'paused', 'dying', 'levelComplete', 'gameOver'];

  function mulberry32(a) {
    a = a >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function speedTable(level) {
    if (level <= 1) return { spark: 7.5, sparkO: 8.0, drone: 7.0, fright: 4.5, tunnel: 3.5 };
    if (level <= 4) return { spark: 8.5, sparkO: 9.0, drone: 8.0, fright: 5.0, tunnel: 4.0 };
    return { spark: 9.0, sparkO: 9.0, drone: 8.5, fright: 5.5, tunnel: 4.5 };
  }
  function modeSchedule(level) {
    if (level <= 1) return [['scatter', 360], ['chase', 1320], ['scatter', 360], ['chase', 1320], ['scatter', 240], ['chase', -1]];
    if (level <= 4) return [['scatter', 300], ['chase', 1500], ['scatter', 300], ['chase', 1500], ['scatter', 180], ['chase', -1]];
    return [['scatter', 240], ['chase', 1800], ['scatter', 240], ['chase', -1]];
  }
  function overloadDuration(level) {
    if (level <= 1) return 420;
    if (level === 2) return 360;
    if (level === 3) return 300;
    if (level === 4) return 240;
    if (level === 5) return 180;
    if (level <= 8) return 120;
    return 60;
  }
  function releaseThresholds(level) {
    if (level <= 1) return [0, 30, 60];
    if (level === 2) return [0, 0, 40];
    return [0, 0, 0];
  }
  function bonusFor(level) {
    if (level <= 1) return ['Battery', 100];
    if (level === 2) return ['Capacitor', 300];
    if (level <= 4) return ['Resistor', 500];
    if (level <= 6) return ['Transistor', 700];
    if (level <= 8) return ['Diode', 1000];
    if (level <= 10) return ['Relay', 2000];
    if (level <= 12) return ['Coil', 3000];
    return ['Processor', 5000];
  }

  function wrapX(x) {
    x = x % W;
    if (x < 0) x += W;
    if (x >= W - EPS && x < W + EPS) x = 0;
    return x;
  }
  function wrapCol(c) { return ((c % W) + W) % W; }
  function isInt(v) { return Math.abs(v - Math.round(v)) < EPS; }
  function onCentre(e) { return isInt(e.x) && isInt(e.y); }
  function snap(e) {
    if (isInt(e.x)) e.x = Math.round(e.x);
    if (isInt(e.y)) e.y = Math.round(e.y);
    e.x = wrapX(e.x);
    if (isInt(e.x)) e.x = Math.round(e.x) % W;
  }
  function tileXOf(e) { return wrapCol(Math.round(e.x)); }
  function tileYOf(e) { return Math.round(e.y); }
  function round3(v) { return Math.round(v * 1000) / 1000; }

  function createSim(hooks) {
    hooks = hooks || {};
    var s = {
      seed: 1,
      phase: 'title',
      tick: 0,
      level: 1, score: 0, highScore: 0, lives: 3, extraLifeAwarded: false,
      bitsEaten: 0, bitsRemaining: 233,
      tiles: [],
      player: null,
      drones: [],
      mode: 'scatter', modeIndex: 0, modeTicksLeft: 360, modeFrozen: false,
      overload: { active: false, ticksLeft: 0, flashing: false, chainIndex: 0 },
      bonus: null,
      audio: { available: true, muted: false, lastSfx: null },
      reducedMotion: false,
      events: [],
      flags: { invulnerable: false, freezeDrones: false, freezeGlitch: false },
      phaseTicks: 0,
      idleTimer: 0,
      lostLife: false,
      resumeTicks: 0,
      rng: mulberry32(1),
      gameMode: 'classic',
      endless: null,
      bestDistance: 0
    };

    function emit(type, details) {
      var ev = { tick: s.tick, type: type };
      if (details) for (var k in details) ev[k] = details[k];
      s.events.push(ev);
      if (s.events.length > 50) s.events.splice(0, s.events.length - 50);
    }
    function sfx(name) {
      s.audio.lastSfx = name;
      if (hooks.onSfx) { try { hooks.onSfx(name, s.audio.muted); } catch (e) { /* ignore */ } }
    }
    function updateHigh() { if (s.score > s.highScore) s.highScore = s.score; }
    function setPhase(p) {
      var prev = s.phase;
      s.phase = p;
      s.phaseTicks = 0;
      emit('phase', { phase: p });
      if (p === 'gameOver') updateHigh();
      if (hooks.onPhase) { try { hooks.onPhase(p, prev, s); } catch (e) { /* ignore */ } }
    }
    function addScore(n) {
      s.score += n;
      if (s.gameMode !== 'endless' && !s.extraLifeAwarded && s.score >= 10000) {
        s.extraLifeAwarded = true;
        s.lives += 1;
        emit('extraLife', { lives: s.lives });
        sfx('extraLife');
      }
      updateHigh();
    }

    // Endless world (14.2): row y is rows[-y]; no column wrapping, rows above the
    // generated area or discarded below the glitch are null (not walkable).
    function endlessTile(x, y) {
      var E = s.endless;
      if (!E || x < 0 || x >= W || y > 0) return null;
      var n = -y;
      if (n >= E.rows.length) return null;
      if (y > E.glitchY + 2) return null;
      return E.rows[n][x];
    }
    function tileAt(c, r) {
      if (s.gameMode === 'endless') return endlessTile(c, r);
      if (r < 0 || r >= H) return '#';
      return s.tiles[r][wrapCol(c)];
    }
    function setTile(c, r, ch) {
      if (s.gameMode === 'endless') s.endless.rows[-r][c] = ch;
      else s.tiles[r][c] = ch;
    }
    // Classic tiles never hold 'P'; in the endless world pickups are walkable (14.2).
    function mazeWalkable(ch) { return ch === '.' || ch === 'o' || ch === ' ' || ch === 'P'; }
    function neighbourWalkable(e, dir) {
      var v = DIRS[dir];
      return mazeWalkable(tileAt(tileXOf(e) + v[0], tileYOf(e) + v[1]));
    }
    function moveBy(e, dir, step) {
      var v = DIRS[dir];
      e.x += v[0] * step;
      e.y += v[1] * step;
      snap(e);
    }
    function distToCentre(e) {
      var d;
      switch (e.dir) {
        case 'right': d = Math.ceil(e.x) - e.x; break;
        case 'left': d = e.x - Math.floor(e.x); break;
        case 'down': d = Math.ceil(e.y) - e.y; break;
        default: d = e.y - Math.floor(e.y); break;
      }
      return d < EPS ? 1 : d;
    }

    function restoreMaze() {
      if (s.gameMode === 'endless') {
        s.tiles = [];
        s.bitsRemaining = -1;
        s.bitsEaten = 0;
        return;
      }
      s.tiles = MAZE.map(function (row) { return row.split(''); });
      s.bitsRemaining = 0;
      for (var r = 0; r < H; r++) for (var c = 0; c < W; c++) {
        var ch = s.tiles[r][c];
        if (ch === '.' || ch === 'o') s.bitsRemaining++;
      }
      s.bitsEaten = 0;
    }

    function restartSchedule() {
      if (s.gameMode === 'endless') {
        s.modeIndex = 0;
        s.mode = 'chase';
        s.modeTicksLeft = -1;
        return;
      }
      if (s.modeFrozen) return;
      var sch = modeSchedule(s.level);
      s.modeIndex = 0;
      s.mode = sch[0][0];
      s.modeTicksLeft = sch[0][1];
    }

    function resetPositions() {
      if (s.gameMode === 'endless') {
        s.player = { x: 13, y: -2, dir: 'up', nextDir: null, moving: true, speed: 0 };
        s.drones = [];
      } else {
        s.player = { x: PLAYER_START[0], y: PLAYER_START[1], dir: 'left', nextDir: null, moving: true, speed: 0 };
        s.drones = NAMES.map(function (n) {
          var st = START[n];
          return { name: n, x: st.x, y: st.y, dir: st.dir, state: st.state, target: null, speed: 0 };
        });
      }
      s.overload = { active: false, ticksLeft: 0, flashing: false, chainIndex: 0 };
      s.bonus = null;
      s.idleTimer = 0;
      s.resumeTicks = 0;
      restartSchedule();
      refreshDerived();
    }

    // ---- speeds and targets ----
    function inTunnel(e) {
      var tx = tileXOf(e), ty = tileYOf(e);
      return ty === 13 && (tx <= 4 || tx >= 22);
    }
    function sparkSpeed() {
      var t = speedTable(s.level);
      return s.overload.active ? t.sparkO : t.spark;
    }
    function overdriveFactor() {
      if (s.gameMode === 'endless') return 1;
      if (s.bitsRemaining <= 10) return 1.10;
      if (s.bitsRemaining <= 20) return 1.05;
      return 1;
    }
    function droneSpeed(d) {
      var t = speedTable(s.level);
      switch (d.state) {
        case 'docked': return 0;
        case 'leaving': case 'entering': return 4.0;
        case 'returning': return 14.0;
        case 'frightened': return inTunnel(d) ? t.tunnel : t.fright;
        default:
          if (inTunnel(d)) return t.tunnel;
          if (d.name === 'hunter') return round3(t.drone * overdriveFactor());
          return t.drone;
      }
    }
    function hunterOverdrive(d) {
      return d.name === 'hunter' && d.state === 'active' && s.bitsRemaining <= 20;
    }
    function chaseTarget(d) {
      var p = s.player;
      var hx = tileXOf(p), hy = tileYOf(p);
      var v = DIRS[p.dir];
      switch (d.name) {
        case 'hunter': return { x: hx, y: hy };
        case 'scout': return { x: hx + 4 * v[0], y: hy + 4 * v[1] };
        case 'pincer': {
          var h = s.drones[0];
          return { x: 2 * hx - tileXOf(h), y: 2 * hy - tileYOf(h) };
        }
        default: {
          var dx = tileXOf(d) - hx, dy = tileYOf(d) - hy;
          if (Math.sqrt(dx * dx + dy * dy) > 6) return { x: hx, y: hy };
          return { x: CORNERS.drifter[0], y: CORNERS.drifter[1] };
        }
      }
    }
    function computeTarget(d) {
      if (d.state === 'returning') return { x: GATE_EXIT[0], y: GATE_EXIT[1] };
      if (d.state !== 'active') return null;
      if (s.mode === 'chase' || hunterOverdrive(d)) return chaseTarget(d);
      var c = CORNERS[d.name];
      return { x: c[0], y: c[1] };
    }
    function refreshDerived() {
      if (!s.player) return;
      if (s.gameMode === 'endless') {
        s.drones.forEach(function (d) { d.target = endlessTargetOf(d); d.speed = endlessSpeedOf(d); });
        s.player.speed = s.player.moving ? sparkSpeed() : 0;
        // renderers read the internal endless state: keep the pickup and beam lists current (14.10)
        s.endless.pickups = livePickups();
        s.endless.beam = laserBeam();
        return;
      }
      for (var i = 0; i < s.drones.length; i++) {
        var d = s.drones[i];
        d.target = computeTarget(d);
        d.speed = droneSpeed(d);
      }
      s.player.speed = s.player.moving ? sparkSpeed() : 0;
    }

    // ---- collectibles ----
    function removeCollectible(c, r) {
      s.tiles[r][c] = ' ';
      s.bitsEaten += 1;
      s.bitsRemaining -= 1;
      s.idleTimer = 0;
      if (s.bitsEaten === 60 || s.bitsEaten === 150) {
        var b = bonusFor(s.level);
        s.bonus = { name: b[0], value: b[1], tileX: BONUS_TILE[0], tileY: BONUS_TILE[1], ticksLeft: 540 };
        emit('bonusSpawn', { name: b[0], value: b[1] });
      }
    }
    function checkLevelComplete() {
      if (s.gameMode === 'endless') return false;
      if (s.bitsRemaining <= 0 && s.phase !== 'levelComplete') {
        s.bonus = null;
        endOverload();
        emit('levelComplete', { level: s.level });
        sfx('levelComplete');
        setPhase('levelComplete');
        return true;
      }
      return false;
    }
    function startOverload() {
      s.overload.active = true;
      s.overload.ticksLeft = s.gameMode === 'endless' ? 360 : overloadDuration(s.level);
      s.overload.flashing = s.overload.ticksLeft <= 120;
      s.overload.chainIndex = 0;
      s.drones.forEach(function (d) {
        if (d.state === 'active' || d.state === 'frightened') {
          d.state = 'frightened';
          d.dir = OPP[d.dir];
          d.reversed = true;
          d.charging = false;
        }
      });
    }
    function endOverload() {
      s.overload.active = false;
      s.overload.ticksLeft = 0;
      s.overload.flashing = false;
      s.drones.forEach(function (d) { if (d.state === 'frightened') d.state = 'active'; });
    }
    // ---- endless world: generation, chain and collection (14.2, 14.3, 14.6) ----
    function endlessTopRow() {
      return s.endless.rows.length ? 1 - s.endless.rows.length : 1;
    }
    function generateChunks() {
      var E = s.endless;
      while (endlessTopRow() > s.player.y - 40) {
        var j = E.chunks.length;
        var name = j === 0 ? 'S' : 'ABCDEF'[Math.floor(E.gen() * 6)];
        var parsed = window.SparkEndless.parse(name);
        var base = window.SparkEndless.CHUNK_ROWS * j;
        var k = 0; // the k-th 'P' of chunk j, row-major, holds loadout[(j + k) % 3] (14.7)
        for (var i = 0; i < parsed.rows.length; i++) {
          E.rows[base + parsed.rows.length - 1 - i] = parsed.rows[i];
          for (var pc = 0; pc < parsed.rows[i].length; pc++) {
            if (parsed.rows[i][pc] === 'P') {
              E.ptypes[pc + ',' + (-base - 15 + i)] = E.loadout[(j + k) % 3];
              k += 1;
            }
          }
        }
        E.chunks.push(name);
        // drones spawn at the markers, row-major (14.5); template row i is world row -16j - 15 + i
        for (var m = 0; m < parsed.markers.length; m++) {
          var mk = parsed.markers[m];
          spawnEndless(mk.name, mk.tileX, -base - 15 + mk.row, null);
        }
        emit('chunk', { index: j, template: name });
      }
    }
    function endlessOverflow() {
      var E = s.endless;
      emit('overflow', { chain: E.chain });
      var n = s.drones.length;
      s.drones = [];
      if (n) addScore(100 * n);
      E.overflows += 1;
      E.chain = 0;
      if (hooks.onAnnounce) { try { hooks.onAnnounce('Overflow'); } catch (e) { /* ignore */ } }
    }
    function endlessTileChange() {
      var E = s.endless, p = s.player;
      var tx = tileXOf(p), ty = tileYOf(p);
      if (tx === E.lastX && ty === E.lastY) return;
      var oldX = E.lastX, oldY = E.lastY;
      E.lastX = tx;
      E.lastY = ty;
      // fire (14.7): the tile Spark left burns for 120 ticks
      if (E.power && E.power.type === 'fire') {
        var burning = fireAt(oldX, oldY);
        if (burning) burning.ticksLeft = FIRE_TICKS;
        else E.fire.push({ x: oldX, y: oldY, ticksLeft: FIRE_TICKS });
      }
      if (endlessTile(tx, ty) === ' ' && E.chain > 0) {
        emit('chainBroken', { length: E.chain });
        E.chain = 0;
      }
    }
    // A bit eaten by Spark or by the magnet (14.6): chain +1 before the value is computed.
    function endlessEatBit(tx, ty) {
      var E = s.endless;
      E.chain += 1;
      if (E.chain > E.bestChain) E.bestChain = E.chain;
      var value = 10 * (1 + Math.floor((E.chain - 1) / 64));
      setTile(tx, ty, ' ');
      s.bitsEaten += 1;
      addScore(value);
      emit('bit', { tileX: tx, tileY: ty, value: value, chain: E.chain });
      sfx('bit');
      if (E.chain >= 256) endlessOverflow();
    }
    // ---- power-ups (14.7) ----
    function capitalise(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
    // Collecting a pickup (or givePower): a new power-up, or a big bit while one is active.
    function collectPower(type) {
      var E = s.endless;
      if (!E.power) {
        E.power = { type: type, ticksLeft: POWER_TICKS };
        emit('powerup', { power: type });
        sfx('bonus');
        if (hooks.onAnnounce) { try { hooks.onAnnounce(capitalise(type)); } catch (e) { /* ignore */ } }
        return;
      }
      E.power.ticksLeft = Math.min(POWER_MAX, E.power.ticksLeft + 60);
      addScore(50);
      E.chain += 1;
      if (E.chain > E.bestChain) E.bestChain = E.chain;
      emit('bigBit', { value: 50, chain: E.chain });
      sfx('bit');
      if (E.chain >= 256) endlessOverflow();
    }
    function fireAt(x, y) {
      var list = s.endless.fire;
      for (var i = 0; i < list.length; i++) if (list[i].x === x && list[i].y === y) return list[i];
      return null;
    }
    // Laser beam (14.7): walkable tiles from Spark's neighbour in its direction, up to 12.
    function laserBeam() {
      var E = s.endless;
      if (!E || !E.power || E.power.type !== 'laser') return [];
      var p = s.player, v = DIRS[p.dir], tx = tileXOf(p), ty = tileYOf(p), out = [];
      for (var k = 1; k <= BEAM_LENGTH; k++) {
        var x = tx + v[0] * k, y = ty + v[1] * k;
        if (!endlessWalkable(x, y)) break;
        out.push({ x: x, y: y });
      }
      return out;
    }
    function destroyDroneAt(i, ev, pts) {
      var d = s.drones[i];
      s.drones.splice(i, 1);
      emit(ev, { id: d.id });
      addScore(pts);
    }
    // Bomb explosion (14.7): every drone within Chebyshev distance 4 of Spark is destroyed.
    function bombExplode() {
      var p = s.player, ptx = tileXOf(p), pty = tileYOf(p);
      for (var i = s.drones.length - 1; i >= 0; i--) {
        var d = s.drones[i];
        if (Math.max(Math.abs(tileXOf(d) - ptx), Math.abs(tileYOf(d) - pty)) <= BLAST_RADIUS) {
          destroyDroneAt(i, 'blast', 100);
        }
      }
    }
    function endPower() {
      var E = s.endless, type = E.power.type;
      if (type === 'bomb') bombExplode();
      emit('powerEnd', { power: type });
      E.power = null;
    }
    // Magnet (14.7): every bit within Manhattan distance 3, row-major, eaten as by Spark.
    function magnetEat() {
      var p = s.player, tx = tileXOf(p), ty = tileYOf(p);
      for (var y = ty - 3; y <= ty + 3; y++) {
        for (var x = tx - 3; x <= tx + 3; x++) {
          if (Math.abs(x - tx) + Math.abs(y - ty) > 3) continue;
          if (endlessTile(x, y) === '.') endlessEatBit(x, y);
        }
      }
    }
    // Step (4) of an endless tick: effects of the active power-up and fire contacts.
    function powerEffects() {
      var E = s.endless, pw = E.power ? E.power.type : null, i, d;
      if (pw === 'laser') {
        var beam = laserBeam();
        for (i = s.drones.length - 1; i >= 0; i--) {
          d = s.drones[i];
          for (var b = 0; b < beam.length; b++) {
            if (beam[b].x === tileXOf(d) && beam[b].y === tileYOf(d)) { destroyDroneAt(i, 'zapped', 100); break; }
          }
        }
      }
      if (pw === 'magnet') magnetEat();
      for (i = s.drones.length - 1; i >= 0; i--) {
        d = s.drones[i];
        if (fireAt(tileXOf(d), tileYOf(d))) destroyDroneAt(i, 'burned', 100);
      }
    }
    // Power timer and fire timers (14.7, 14.4 order): the bomb explodes at 0.
    function powerCountdown() {
      var E = s.endless;
      if (E.power) {
        E.power.ticksLeft -= 1;
        if (E.power.ticksLeft <= 0) endPower();
      }
      for (var f = E.fire.length - 1; f >= 0; f--) {
        E.fire[f].ticksLeft -= 1;
        if (E.fire[f].ticksLeft <= 0) E.fire.splice(f, 1);
      }
    }
    function endlessEat() {
      var E = s.endless, p = s.player;
      var tx = tileXOf(p), ty = tileYOf(p);
      var ch = endlessTile(tx, ty);
      if (ch === '.') {
        endlessEatBit(tx, ty);
      } else if (ch === 'P') {
        var type = E.ptypes[tx + ',' + ty];
        setTile(tx, ty, ' ');
        collectPower(type);
      } else if (ch === 'o') {
        setTile(tx, ty, ' ');
        addScore(50);
        emit('core', { tileX: tx, tileY: ty });
        sfx('core');
        startOverload();
      }
    }

    function sparkEat() {
      if (s.gameMode === 'endless') { endlessEat(); return false; }
      var p = s.player;
      var tx = tileXOf(p), ty = tileYOf(p);
      var ch = s.tiles[ty] && s.tiles[ty][tx];
      if (ch === '.') {
        removeCollectible(tx, ty);
        addScore(10);
        emit('bit', { tileX: tx, tileY: ty });
        sfx('bit');
      } else if (ch === 'o') {
        removeCollectible(tx, ty);
        addScore(50);
        emit('core', { tileX: tx, tileY: ty });
        sfx('core');
        startOverload();
      }
      if (s.bonus && tx === s.bonus.tileX && ty === s.bonus.tileY) {
        var b = s.bonus;
        s.bonus = null;
        addScore(b.value);
        emit('bonusEaten', { name: b.name, value: b.value });
        sfx('bonus');
      }
      return checkLevelComplete();
    }

    // ---- movement ----
    function updateSpark() {
      var p = s.player;
      if (p.nextDir && p.nextDir === OPP[p.dir] && !onCentre(p)) {
        p.dir = p.nextDir;
        p.nextDir = null;
        p.moving = true;
      }
      var dist = sparkSpeed() / 60;
      var guard = 0;
      while (dist > EPS && guard++ < 8) {
        var step;
        if (onCentre(p)) {
          snap(p);
          if (p.nextDir && neighbourWalkable(p, p.nextDir)) {
            p.dir = p.nextDir;
            p.nextDir = null;
            p.moving = true;
          } else if (neighbourWalkable(p, p.dir)) {
            p.moving = true;
          } else {
            p.moving = false;
            break;
          }
          step = Math.min(dist, 1);
        } else {
          p.moving = true;
          step = Math.min(dist, distToCentre(p));
        }
        moveBy(p, p.dir, step);
        dist -= step;
      }
    }

    function chooseDir(d) {
      var tx = tileXOf(d), ty = tileYOf(d);
      var cands = [];
      for (var i = 0; i < 4; i++) {
        var k = ORDER[i];
        if (k === OPP[d.dir]) continue;
        var v = DIRS[k];
        if (mazeWalkable(tileAt(tx + v[0], ty + v[1]))) cands.push(k);
      }
      if (!cands.length) return OPP[d.dir];
      if (d.state === 'frightened') return cands[Math.floor(s.rng() * cands.length)];
      var t = computeTarget(d) || { x: tx, y: ty };
      d.target = t;
      var best = cands[0], bestD = Infinity;
      for (var j = 0; j < cands.length; j++) {
        var vv = DIRS[cands[j]];
        var nx = wrapCol(tx + vv[0]), ny = ty + vv[1];
        var dd = (nx - t.x) * (nx - t.x) + (ny - t.y) * (ny - t.y);
        if (dd < bestD) { bestD = dd; best = cands[j]; }
      }
      return best;
    }

    function updateDrone(d) {
      var dist = droneSpeed(d) / 60;
      var guard = 0;
      while (dist > EPS && guard++ < 10) {
        var step;
        if (d.state === 'docked') return;
        if (d.state === 'leaving') {
          if (Math.abs(d.x - DOCK_CENTRE[0]) > EPS) {
            d.dir = d.x < DOCK_CENTRE[0] ? 'right' : 'left';
            step = Math.min(dist, Math.abs(DOCK_CENTRE[0] - d.x));
          } else {
            d.x = DOCK_CENTRE[0];
            if (Math.abs(d.y - GATE_EXIT[1]) <= EPS) {
              d.y = GATE_EXIT[1]; d.state = 'active'; d.dir = 'left';
              return;
            }
            d.dir = d.y > GATE_EXIT[1] ? 'up' : 'down';
            step = Math.min(dist, Math.abs(d.y - GATE_EXIT[1]));
          }
          moveBy(d, d.dir, step);
          dist -= step;
          if (Math.abs(d.x - GATE_EXIT[0]) <= EPS && Math.abs(d.y - GATE_EXIT[1]) <= EPS) {
            d.x = GATE_EXIT[0]; d.y = GATE_EXIT[1]; d.state = 'active'; d.dir = 'left';
            return;
          }
          continue;
        }
        if (d.state === 'entering') {
          d.x = DOCK_CENTRE[0];
          d.dir = d.y < DOCK_CENTRE[1] ? 'down' : 'up';
          step = Math.min(dist, Math.abs(DOCK_CENTRE[1] - d.y));
          moveBy(d, d.dir, step);
          dist -= step;
          if (Math.abs(d.y - DOCK_CENTRE[1]) <= EPS) {
            d.y = DOCK_CENTRE[1]; d.state = 'leaving'; d.dir = 'up';
          }
          continue;
        }
        // active, frightened, returning
        if (onCentre(d)) {
          snap(d);
          if (d.state === 'returning' && tileXOf(d) === GATE_EXIT[0] && tileYOf(d) === GATE_EXIT[1]) {
            d.state = 'entering';
            d.dir = 'down';
            continue;
          }
          if (!(d.reversed && mazeWalkable(tileAt(tileXOf(d) + DIRS[d.dir][0], tileYOf(d) + DIRS[d.dir][1])))) {
            d.dir = chooseDir(d);
          } // else: a forced reversal (mode switch / overload) carries through this centre
          d.reversed = false;
          step = Math.min(dist, 1);
        } else {
          step = Math.min(dist, distToCentre(d));
        }
        moveBy(d, d.dir, step);
        dist -= step;
      }
    }

    // ---- release ----
    function release(d) {
      d.state = 'leaving';
      s.idleTimer = 0;
    }
    function releaseCheck() {
      var thr = releaseThresholds(s.level);
      for (var i = 0; i < 3; i++) {
        var d = s.drones[i + 1];
        if (d.state !== 'docked') continue;
        var ok = s.lostLife ? s.resumeTicks >= LOST_LIFE_RELEASE[i] : s.bitsEaten >= thr[i];
        if (ok) { release(d); continue; }
        break;
      }
      if (s.idleTimer >= IDLE_LIMIT) {
        for (var j = 1; j < 4; j++) {
          if (s.drones[j].state === 'docked') { release(s.drones[j]); break; }
        }
      }
    }

    // ---- mode schedule ----
    function scheduleTick() {
      if (s.modeFrozen || s.modeTicksLeft < 0) return;
      s.modeTicksLeft -= 1;
      if (s.modeTicksLeft <= 0) {
        var sch = modeSchedule(s.level);
        s.modeIndex = Math.min(s.modeIndex + 1, sch.length - 1);
        s.mode = sch[s.modeIndex][0];
        s.modeTicksLeft = sch[s.modeIndex][1];
        emit('modeChange', { mode: s.mode });
        s.drones.forEach(function (d) { if (d.state === 'active') { d.dir = OPP[d.dir]; d.reversed = true; } });
      }
    }

    // ---- collisions ----
    function die(cause) {
      if (cause === 'glitch') {
        s.lives = 0;
        emit('death', { cause: 'glitch', lives: 0 });
      } else if (s.gameMode === 'endless') {
        s.lives = 0;
        emit('death', { cause: cause || 'drone', lives: 0 });
      } else {
        s.lives -= 1;
        emit('death', { lives: s.lives });
      }
      sfx('death');
      endOverload();
      s.overload.chainIndex = 0;
      s.bonus = null;
      setPhase('dying');
    }
    function checkCollisions() {
      var p = s.player;
      var ptx = tileXOf(p), pty = tileYOf(p);
      for (var i = 0; i < 4; i++) {
        var d = s.drones[i];
        var dx = Math.abs(p.x - d.x); dx = Math.min(dx, W - dx);
        var dy = p.y - d.y;
        var hit = (ptx === tileXOf(d) && pty === tileYOf(d)) || (dx * dx + dy * dy < 0.36);
        if (!hit) continue;
        if (d.state === 'active') {
          if (!s.flags.invulnerable) { die(); return; }
        } else if (d.state === 'frightened') {
          var pts = CHAIN[Math.min(s.overload.chainIndex, CHAIN.length - 1)];
          d.state = 'returning';
          s.overload.chainIndex += 1;
          addScore(pts);
          emit('droneEaten', { name: d.name, points: pts });
          sfx('droneEaten');
        }
      }
    }

    // ---- tick ----
    // ---- endless drones (14.5) ----
    function spawnEndless(type, tx, ty, dir) {
      var E = s.endless;
      var d = {
        id: E.nextId, name: type,
        x: tx, y: ty,
        dir: DIRS.hasOwnProperty(dir) ? dir : EDRONE_DIR[type],
        state: type === 'sleeper' ? 'asleep' : 'active',
        target: null, speed: 0,
        reversed: false, charging: false
      };
      E.nextId += 1;
      s.drones.push(d);
      return d;
    }
    function sparkTile() { return { x: tileXOf(s.player), y: tileYOf(s.player) }; }
    function sparkStealth() { return !!(s.endless && s.endless.power && s.endless.power.type === 'stealth'); }
    function manhattanToSpark(d) {
      var h = sparkTile();
      return Math.abs(tileXOf(d) - h.x) + Math.abs(tileYOf(d) - h.y);
    }
    function endlessWalkable(c, r) { return mazeWalkable(tileAt(c, r)); }
    // Target (14.5): Spark's tile for an active hunter and an awake sleeper; with stealth the
    // target is the drone's own tile + 4 × its dir vector.
    function endlessTargetOf(d) {
      if (d.state !== 'active') return null;
      if (d.name !== 'hunter' && d.name !== 'sleeper') return null;
      if (sparkStealth()) {
        var v = DIRS[d.dir];
        return { x: tileXOf(d) + 4 * v[0], y: tileYOf(d) + 4 * v[1] };
      }
      return sparkTile();
    }
    // freeze (14.7): every drone's speed is multiplied by 0.25
    function droneSpeedMul() {
      return (s.endless && s.endless.power && s.endless.power.type === 'freeze') ? 0.25 : 1;
    }
    function endlessSpeedOf(d) {
      var m = droneSpeedMul();
      if (d.state === 'asleep') return 0;
      if (d.state === 'frightened') return 4 * m;
      if (d.name === 'lancer') return (d.charging || !onCentre(d)) ? EDRONE_SPEED.lancer * m : 0;
      return EDRONE_SPEED[d.name] * m;
    }
    // Sleeper wake rule (14.5): wake within Manhattan 6, sleep again beyond 12.
    function endlessWake(d) {
      if (d.name !== 'sleeper') return;
      var dist = manhattanToSpark(d);
      if (d.state === 'asleep' && dist <= 6) d.state = s.overload.active ? 'frightened' : 'active';
      else if (d.state === 'active' && dist > 12) d.state = 'asleep';
    }
    // Decision for an active faller/sweeper, or any drone chasing Spark or frightened (7.5).
    function endlessChoose(d) {
      var tx = tileXOf(d), ty = tileYOf(d), i, k, v, cands = [];
      if (d.state === 'active' && d.name === 'faller') {
        if (endlessWalkable(tx, ty + 1)) return 'down';
        if ((d.dir === 'left' || d.dir === 'right') && endlessWalkable(tx + DIRS[d.dir][0], ty)) return d.dir;
        if (endlessWalkable(tx - 1, ty)) return 'left';
        if (endlessWalkable(tx + 1, ty)) return 'right';
        return 'up';
      }
      if (d.state === 'active' && d.name === 'sweeper') {
        return endlessWalkable(tx + DIRS[d.dir][0], ty + DIRS[d.dir][1]) ? d.dir : OPP[d.dir];
      }
      for (i = 0; i < 4; i++) {
        k = ORDER[i];
        if (k === OPP[d.dir]) continue;
        v = DIRS[k];
        if (endlessWalkable(tx + v[0], ty + v[1])) cands.push(k);
      }
      if (!cands.length) return OPP[d.dir];
      if (d.state === 'frightened') return cands[Math.floor(s.rng() * cands.length)];
      var t = endlessTargetOf(d) || { x: tx, y: ty };
      var best = cands[0], bestD = Infinity;
      for (var j = 0; j < cands.length; j++) {
        var vv = DIRS[cands[j]];
        var nx = tx + vv[0], ny = ty + vv[1];
        var dd = (nx - t.x) * (nx - t.x) + (ny - t.y) * (ny - t.y);
        if (dd < bestD) { bestD = dd; best = cands[j]; }
      }
      return best;
    }
    // Moves a drone `dist` tiles along its route, choosing directions at tile centres.
    function endlessWander(d, dist) {
      var guard = 0;
      while (dist > EPS && guard++ < 12) {
        var step;
        if (onCentre(d)) {
          snap(d);
          var fwdOpen = endlessWalkable(tileXOf(d) + DIRS[d.dir][0], tileYOf(d) + DIRS[d.dir][1]);
          // a forced reversal (overload) carries through the next centre
          if (!(d.reversed && fwdOpen)) d.dir = endlessChoose(d);
          d.reversed = false;
          step = Math.min(dist, 1);
        } else {
          step = Math.min(dist, distToCentre(d));
        }
        moveBy(d, d.dir, step);
        dist -= step;
      }
    }
    // Lancer sighting (14.5): Spark on the same row or column within 12 tiles, clear between.
    function lancerSight(d) {
      if (sparkStealth()) return null;
      var h = sparkTile();
      var tx = tileXOf(d), ty = tileYOf(d);
      var dx = h.x - tx, dy = h.y - ty, sx = 0, sy = 0, n, dir;
      if (dy === 0 && dx !== 0) { n = Math.abs(dx); sx = dx > 0 ? 1 : -1; dir = dx > 0 ? 'right' : 'left'; }
      else if (dx === 0 && dy !== 0) { n = Math.abs(dy); sy = dy > 0 ? 1 : -1; dir = dy > 0 ? 'down' : 'up'; }
      else return null;
      if (n > LANCER_RANGE) return null;
      for (var k = 1; k < n; k++) if (!endlessWalkable(tx + sx * k, ty + sy * k)) return null;
      return dir;
    }
    function lancerStopped(d) {
      return !endlessWalkable(tileXOf(d) + DIRS[d.dir][0], tileYOf(d) + DIRS[d.dir][1]);
    }
    function lancerUpdate(d) {
      var step = EDRONE_SPEED.lancer * droneSpeedMul() / 60;
      if (!d.charging) {
        if (!onCentre(d)) {
          // not charging and between centres: finish the move to the next centre, then idle
          moveBy(d, d.dir, Math.min(step, distToCentre(d)));
          return;
        }
        snap(d);
        var aim = lancerSight(d);
        if (!aim) return;
        d.charging = true;
        d.dir = aim;
        d.reversed = false;
      }
      var dist = step, guard = 0;
      while (dist > EPS && guard++ < 12) {
        var st;
        if (onCentre(d)) {
          snap(d);
          if (lancerStopped(d)) { d.charging = false; return; }
          st = Math.min(dist, 1);
        } else {
          st = Math.min(dist, distToCentre(d));
        }
        moveBy(d, d.dir, st);
        dist -= st;
      }
      if (onCentre(d) && lancerStopped(d)) d.charging = false;
    }
    function endlessMove(d) {
      if (d.state === 'asleep') return;
      var m = droneSpeedMul();
      if (d.state === 'frightened') { endlessWander(d, 4 * m / 60); return; }
      if (d.name === 'lancer') { lancerUpdate(d); return; }
      endlessWander(d, EDRONE_SPEED[d.name] * m / 60);
    }
    // Spark–drone contacts (7.7 with 14.5 rules). Returns true when Spark died.
    function endlessCollide() {
      var p = s.player;
      var ptx = tileXOf(p), pty = tileYOf(p);
      for (var i = 0; i < s.drones.length; i++) {
        var d = s.drones[i];
        var dx = p.x - d.x, dy = p.y - d.y;
        var hit = (ptx === tileXOf(d) && pty === tileYOf(d)) || (dx * dx + dy * dy < 0.36);
        if (!hit) continue;
        if (d.state === 'active') {
          var pw = s.endless.power ? s.endless.power.type : null;
          if (pw === 'stealth') continue;                       // no contact death (14.7)
          if (pw === 'fire') { destroyDroneAt(i, 'burned', 100); i -= 1; continue; }
          if (pw === 'bomb') { endPower(); return false; }     // the explosion ends the bomb
          if (!s.flags.invulnerable) { die('drone'); return true; }
        } else if (d.state === 'frightened') {
          var pts = CHAIN[Math.min(s.overload.chainIndex, CHAIN.length - 1)];
          s.drones.splice(i, 1);
          i -= 1;
          s.overload.chainIndex += 1;
          addScore(pts);
          emit('droneEaten', { id: d.id, name: d.name, points: pts });
          sfx('droneEaten');
        }
      }
      return false;
    }

    function endlessTick() {
      var E = s.endless, p = s.player;
      // (1) Spark moves and collects
      updateSpark();
      endlessTileChange();
      endlessEat();
      // (2) drones wake, update and move; (3) Spark–drone collisions
      // freezeDrones: drones neither move nor change state (targets are still computed)
      if (!s.flags.freezeDrones) {
        for (var i = 0; i < s.drones.length; i++) {
          endlessWake(s.drones[i]);
          endlessMove(s.drones[i]);
        }
      }
      if (endlessCollide()) return;
      // (4) power-up effects, then the power-up, overload and fire timers count down
      powerEffects();
      powerCountdown();
      if (s.overload.active) {
        s.overload.ticksLeft -= 1;
        s.overload.flashing = s.overload.ticksLeft <= 120;
        if (s.overload.ticksLeft <= 0) endOverload();
      }
      // (5) the glitch moves, then glitch contacts (14.4)
      glitchTick();
      updateDistance();
      E.playTicks += 1;
    }

    // ---- glitch (14.4, 14.6) ----
    function glitchTick() {
      var E = s.endless, p = s.player;
      var v = Math.min(6, 2 + 0.25 * Math.floor(E.playTicks / 600));
      if (E.glitchY - p.y > 20) v *= 3;
      E.glitchSpeed = v;
      if (!s.flags.freezeGlitch) E.glitchY -= v / 60;
      // drones reached by the glitch are destroyed (15.7; no endless drones before M15)
      for (var i = s.drones.length - 1; i >= 0; i--) {
        var d = s.drones[i];
        if (E.glitchY - d.y < 0.5) {
          s.drones.splice(i, 1);
          emit('droneLost', { id: d.id });
        }
      }
      // contact: the glitch kills Spark, invulnerable or not
      if (E.glitchY - p.y < 0.5) die('glitch');
    }
    function updateDistance() {
      var E = s.endless;
      if (!E) return;
      var dist = Math.max(0, -2 - tileYOf(s.player));
      if (dist > E.distance) E.distance = dist;
      if (E.distance > s.bestDistance) s.bestDistance = E.distance;
    }

    function playingTick() {
      if (s.gameMode === 'endless') { endlessTick(); return; }
      s.idleTimer += 1;
      s.resumeTicks += 1;
      // overload countdown
      if (s.overload.active) {
        s.overload.ticksLeft -= 1;
        s.overload.flashing = s.overload.ticksLeft <= 120;
        if (s.overload.ticksLeft <= 0) endOverload();
      } else {
        scheduleTick();
      }
      // bonus countdown
      if (s.bonus) {
        s.bonus.ticksLeft -= 1;
        if (s.bonus.ticksLeft <= 0) {
          emit('bonusExpired', { name: s.bonus.name });
          s.bonus = null;
        }
      }
      updateSpark();
      if (sparkEat()) return;
      if (!s.flags.freezeDrones) releaseCheck();
      refreshDerived();
      if (!s.flags.freezeDrones) {
        for (var i = 0; i < 4; i++) updateDrone(s.drones[i]);
      }
      checkCollisions();
    }

    function tickOnce() {
      s.tick += 1;
      switch (s.phase) {
        case 'ready':
          s.phaseTicks += 1;
          if (s.phaseTicks >= 120) {
            s.idleTimer = 0;
            s.resumeTicks = 0;
            setPhase('playing');
          }
          break;
        case 'playing':
          playingTick();
          break;
        case 'dying':
          s.phaseTicks += 1;
          if (s.phaseTicks >= 90) {
            if (s.lives > 0) {
              s.lostLife = true;
              resetPositions();
              setPhase('ready');
            } else {
              setPhase('gameOver');
            }
          }
          break;
        case 'levelComplete':
          s.phaseTicks += 1;
          if (s.phaseTicks >= 120) {
            s.level += 1;
            s.lostLife = false;
            restoreMaze();
            resetPositions();
            setPhase('ready');
          }
          break;
        default:
          break;
      }
      if (s.gameMode === 'endless' && s.endless) generateChunks();
      refreshDerived();
      if (hooks.onTick) hooks.onTick(s);
    }

    // ---- public API ----
    function newEndless(seed, loadout) {
      var kinds = POWER_KINDS;
      var lo = ['laser', 'freeze', 'bomb'];
      if (Array.isArray(loadout) && loadout.length === 3 &&
          loadout.every(function (t) { return kinds.indexOf(t) >= 0; }) &&
          loadout[0] !== loadout[1] && loadout[0] !== loadout[2] && loadout[1] !== loadout[2]) {
        lo = loadout.slice();
      }
      return {
        gen: window.SparkEndless.mulberry32(seed + 1000),
        chunks: [],
        rows: [],                  // rows[-y] = array of 27 tile characters
        glitchY: 6, glitchSpeed: 2, playTicks: 0,
        distance: 0,
        chain: 0, bestChain: 0, overflows: 0,
        nextId: 1,                 // id of the next endless drone (14.5)
        loadout: lo, power: null,
        ptypes: {},                // 'x,y' -> power-up type of each generated pickup (14.7)
        fire: [],                  // burning tiles { x, y, ticksLeft } (14.7)
        lastX: 13, lastY: -2       // Spark's tile at the last check (for chain breaks)
      };
    }
    // Uncollected pickups on live rows, in generation order (chunk by chunk, row-major).
    function livePickups() {
      var E = s.endless, out = [], rows = window.SparkEndless.CHUNK_ROWS;
      for (var j = 0; j < E.chunks.length; j++) {
        var base = rows * j;
        if (-base - 15 > E.glitchY + 2) continue; // whole chunk discarded
        for (var i = 0; i < rows; i++) {
          var y = -base - 15 + i;
          for (var c = 0; c < W; c++) {
            if (endlessTile(c, y) === 'P') out.push({ x: c, y: y, type: E.ptypes[c + ',' + y] });
          }
        }
      }
      return out;
    }
    function endlessSnapshot() {
      var E = s.endless;
      return {
        chunks: E.chunks.slice(),
        topRow: endlessTopRow(),
        bottomRow: Math.min(0, Math.floor(E.glitchY + 2)),
        glitchY: E.glitchY, glitchSpeed: E.glitchSpeed, playTicks: E.playTicks,
        distance: E.distance, bestDistance: Math.max(s.bestDistance, E.distance),
        chain: E.chain, bestChain: E.bestChain, overflows: E.overflows,
        loadout: E.loadout.slice(),
        power: E.power ? { type: E.power.type, ticksLeft: E.power.ticksLeft } : null,
        pickups: livePickups(),
        beam: laserBeam(),
        // (the snapshot is computed fresh; the renderers see s.endless.pickups)
        fire: E.fire.map(function (f) { return { x: f.x, y: f.y, ticksLeft: f.ticksLeft }; }),
        viewTop: s.player.y - 20
      };
    }

    function reset(opts) {
      opts = opts || {};
      var num = function (v, d) { return (typeof v === 'number' && isFinite(v)) ? v : d; };
      s.seed = num(opts.seed, 1);
      s.rng = mulberry32(s.seed);
      var endless = opts.mode === 'endless';
      s.gameMode = endless ? 'endless' : 'classic';
      s.endless = endless ? newEndless(s.seed, opts.loadout) : null;
      s.level = endless ? 1 : Math.max(1, Math.floor(num(opts.level, 1)));
      s.lives = endless ? 1 : Math.floor(num(opts.lives, 3));
      s.score = Math.floor(num(opts.score, 0));
      s.extraLifeAwarded = s.score >= 10000;
      updateHigh();
      s.tick = 0;
      s.events = [];
      s.flags = { invulnerable: false, freezeDrones: false, freezeGlitch: false };
      s.modeFrozen = false;
      s.lostLife = false;
      s.audio.lastSfx = null;
      restoreMaze();
      resetPositions();
      if (endless) generateChunks();
      var ph = opts.phase;
      if (ph !== 'playing' && ph !== 'title') ph = 'ready';
      var prev = s.phase;
      s.phase = ph;
      s.phaseTicks = 0;
      if (hooks.onPhase) { try { hooks.onPhase(ph, prev, s); } catch (e) { /* ignore */ } }
      return getState();
    }

    function step(n) {
      if (n === undefined || n === null) n = 1;
      n = Math.max(0, Math.floor(Number(n) || 0));
      for (var i = 0; i < n; i++) tickOnce();
      return getState();
    }

    function input(dir) {
      if (dir === null || dir === undefined) { s.player.nextDir = null; return; }
      if (DIRS.hasOwnProperty(dir)) s.player.nextDir = dir;
    }

    function newGame() {
      reset({ seed: s.seed, phase: 'ready' });
      emit('phase', { phase: 'ready' });
    }
    // OVERFLOW (14.9): from the title, starts an endless game with seed 1 and the default loadout.
    function startEndless() {
      if (s.phase !== 'title') return;
      reset({ mode: 'endless', seed: 1, phase: 'ready' });
      emit('phase', { phase: 'ready' });
    }

    function togglePause() {
      if (s.phase === 'playing') setPhase('paused');
      else if (s.phase === 'paused') setPhase('playing');
    }
    function toggleMute() {
      s.audio.muted = !s.audio.muted;
      if (hooks.onMute) { try { hooks.onMute(s.audio.muted); } catch (e) { /* ignore */ } }
    }

    function key(code) {
      switch (code) {
        case 'ArrowUp': case 'KeyW': input('up'); break;
        case 'ArrowDown': case 'KeyS': input('down'); break;
        case 'ArrowLeft': case 'KeyA': input('left'); break;
        case 'ArrowRight': case 'KeyD': input('right'); break;
        case 'Enter': case 'Space': case 'NumpadEnter':
          if (s.phase === 'title') newGame();
          else if (s.phase === 'gameOver') {
            reset({ seed: s.seed, phase: 'title' });
            emit('phase', { phase: 'title' });
          }
          break;
        case 'KeyE': startEndless(); break;
        case 'KeyP': case 'Escape': togglePause(); break;
        case 'KeyM': toggleMute(); break;
        default: break;
      }
    }

    function copyEntity(e, extra) {
      var o = { x: wrapX(e.x), y: e.y, tileX: tileXOf(e), tileY: tileYOf(e), dir: e.dir };
      for (var k in extra) o[k] = extra[k];
      return o;
    }

    function getState() {
      refreshDerived();
      var p = s.player;
      return {
        phase: s.phase,
        tick: s.tick,
        level: s.level, score: s.score, highScore: s.highScore, lives: s.lives,
        extraLifeAwarded: s.extraLifeAwarded,
        bitsEaten: s.bitsEaten,
        bitsRemaining: s.bitsRemaining,
        maze: s.gameMode === 'endless'
          ? { width: W, height: null, tiles: [] }
          : { width: W, height: H, tiles: s.tiles.map(function (r) { return r.join(''); }) },
        gameMode: s.gameMode,
        endless: s.endless ? endlessSnapshot() : null,
        player: copyEntity(p, { nextDir: p.nextDir, moving: p.moving, speed: p.moving ? sparkSpeed() : 0 }),
        drones: s.drones.map(function (d) {
          var r = copyEntity(d, {
            state: d.state,
            target: d.target ? { x: d.target.x, y: d.target.y } : null,
            speed: d.speed
          });
          r.name = d.name;
          if (d.id !== undefined) r.id = d.id;
          return r;
        }),
        mode: s.mode,
        modeTicksLeft: s.modeTicksLeft,
        overload: { active: s.overload.active, ticksLeft: s.overload.ticksLeft, flashing: s.overload.flashing, chainIndex: s.overload.chainIndex },
        bonus: s.bonus ? { name: s.bonus.name, value: s.bonus.value, tileX: s.bonus.tileX, tileY: s.bonus.tileY, ticksLeft: s.bonus.ticksLeft } : null,
        audio: { available: s.audio.available, muted: s.audio.muted, lastSfx: s.audio.lastSfx },
        reducedMotion: s.reducedMotion,
        events: s.events.map(function (e) { return JSON.parse(JSON.stringify(e)); })
      };
    }

    var debug = {
      setPlayer: function (tx, ty, dir) {
        var p = s.player;
        p.x = wrapCol(Math.round(tx)); p.y = Math.round(ty);
        if (DIRS.hasOwnProperty(dir)) p.dir = dir;
        p.nextDir = null;
        p.moving = true;
        if (s.gameMode === 'endless') {
          s.endless.lastX = tileXOf(p);
          s.endless.lastY = tileYOf(p);
          generateChunks();
          updateDistance();
        }
        refreshDerived();
      },
      // Classic: setDrone(name, props). Endless: setDrone(id, props) (numeric id).
      setDrone: function (key, props) {
        var d = null;
        for (var i = 0; i < s.drones.length; i++) {
          var hit = typeof key === 'number' ? s.drones[i].id === key : s.drones[i].name === key;
          if (hit) { d = s.drones[i]; break; }
        }
        if (!d || !props) return;
        if (d.id !== undefined && typeof props.state === 'string' && props.state === 'frightened') d.charging = false;
        if (typeof props.tileX === 'number') d.x = wrapCol(Math.round(props.tileX));
        if (typeof props.tileY === 'number') d.y = Math.round(props.tileY);
        if (DIRS.hasOwnProperty(props.dir)) d.dir = props.dir;
        d.reversed = false;
        if (typeof props.state === 'string') d.state = props.state;
        refreshDerived();
      },
      setMode: function (mode) {
        if (mode !== 'scatter' && mode !== 'chase') return;
        s.mode = mode;
        s.modeFrozen = true;
        s.modeTicksLeft = -1;
        refreshDerived();
      },
      eatBits: function (n) {
        if (s.gameMode === 'endless') return;
        n = Math.max(0, Math.floor(Number(n) || 0));
        for (var r = 0; r < H && n > 0; r++) {
          for (var c = 0; c < W && n > 0; c++) {
            var ch = s.tiles[r][c];
            if (ch === '.' || ch === 'o') { removeCollectible(c, r); n--; }
          }
        }
        checkLevelComplete();
        refreshDerived();
      },
      setScore: function (n) {
        s.score = Math.floor(Number(n) || 0);
        updateHigh();
      },
      setFlags: function (flags) {
        if (!flags) return;
        if ('invulnerable' in flags) s.flags.invulnerable = !!flags.invulnerable;
        if ('freezeDrones' in flags) s.flags.freezeDrones = !!flags.freezeDrones;
        if ('freezeGlitch' in flags) s.flags.freezeGlitch = !!flags.freezeGlitch;
      },
      // Endless world only: sets the glitch front (14.6). No effect in the classic game.
      setGlitch: function (y) {
        if (s.gameMode !== 'endless' || !s.endless) return;
        var v = Number(y);
        if (!isFinite(v)) return;
        s.endless.glitchY = v;
        refreshDerived();
      },
      // Endless world only (14.10): sets the bit chain counter. No effect in the classic game.
      setChain: function (n) {
        if (s.gameMode !== 'endless' || !s.endless) return;
        var v = Math.max(0, Math.floor(Number(n) || 0));
        s.endless.chain = v;
        if (v > s.endless.bestChain) s.endless.bestChain = v;
        refreshDerived();
      },
      kill: function () {
        if (s.phase === 'title' || s.phase === 'gameOver' || s.phase === 'dying') return;
        die();
      },
      // Endless world only (14.10): spawns a drone centred on a tile; returns its id, or null.
      spawnDrone: function (type, tx, ty, dir) {
        if (s.gameMode !== 'endless' || !s.endless) return null;
        if (EDRONE_TYPES.indexOf(type) < 0) return null;
        var d = spawnEndless(type, wrapCol(Math.round(Number(tx))), Math.round(Number(ty)), dir);
        refreshDerived();
        return d.id;
      },
      // Endless world only (14.10): activates a power-up as if collected (big bit if one is active).
      givePower: function (type) {
        if (s.gameMode !== 'endless' || !s.endless) return;
        if (POWER_KINDS.indexOf(type) < 0) return;
        collectPower(type);
        refreshDerived();
      },
      // Endless world only: removes every drone silently. The classic game always
      // keeps its four drones, so there this is a no-op.
      clearDrones: function () {
        if (s.gameMode !== 'endless') return;
        s.drones = [];
        refreshDerived();
      }
    };

    // initial state: title
    restoreMaze();
    resetPositions();

    return {
      s: s,
      reset: reset, step: step, input: input, key: key, getState: getState, debug: debug,
      endless: {
        tileAt: function (x, y) { return endlessTile(Number(x), Number(y)); }
      },
      togglePause: togglePause, toggleMute: toggleMute, startEndless: startEndless,
      MAZE: MAZE, W: W, H: H
    };
  }

  window.SparkSim = { create: createSim, PHASES: PHASES };
})();

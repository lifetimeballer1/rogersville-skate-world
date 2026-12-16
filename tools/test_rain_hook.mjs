#!/usr/bin/env node
// Rain/Mend gaps: seeded rain hook + PR #18 weather compatibility, live
// interest bands, board_rack comfort wiring. Pure modules + static checks.
// Usage: node tools/test_rain_hook.mjs
import fs from 'node:fs';
import assert from 'node:assert';
import { seededRainRate, resolveRainRate, createRainHook } from '../web/rain_hook.js';
import { interestBandForScore, mendComfort, MEND_PIECES } from '../web/mend_building.js';

let n = 0;
const check = (name, fn) => { fn(); n++; console.log('ok -', name); };

check('day 1 is always dry', () => {
  for (let p = 0; p <= 1; p += 0.05) assert.equal(seededRainRate(12345, 1, p), 0);
});

check('seeded schedule is deterministic and bounded', () => {
  let wet = 0, total = 0;
  for (let day = 2; day <= 60; day++) {
    for (let p = 0; p <= 1; p += 0.02) {
      const r = seededRainRate(12345, day, p);
      assert.equal(r, seededRainRate(12345, day, p));
      assert.ok(r >= 0 && r <= 0.65, `rate ${r}`);
      if (r > 0) wet++;
      total++;
    }
  }
  assert.ok(wet > 0 && wet / total < 0.25, `wet fraction ${wet}/${total}`);
});

check('different seeds give different schedules', () => {
  const a = [], b = [];
  for (let day = 2; day <= 30; day++) { a.push(seededRainRate(1, day, 0.4)); b.push(seededRainRate(2, day, 0.4)); }
  assert.notDeepEqual(a, b);
});

check('override beats weather beats seeded (PR #18 shape)', () => {
  const weather = { rainRate: 0.65, windBoost: 0.35 }; // PR #18 weather state
  assert.equal(resolveRainRate({ override: 0.2, weather, seed: 1, day: 5, day01: 0.4 }), 0.2);
  assert.equal(resolveRainRate({ override: null, weather, seed: 1, day: 5, day01: 0.4 }), 0.65);
  assert.equal(resolveRainRate({ weather: () => weather, seed: 1, day: 5, day01: 0.4 }), 0.65);
  assert.equal(resolveRainRate({ weather: { rainRate: 2 }, seed: 1, day: 5, day01: 0.4 }), 1);
  // No/invalid weather falls back to the seeded schedule, never throws.
  assert.equal(resolveRainRate({ weather: null, seed: 1, day: 1, day01: 0.4 }), 0);
  assert.equal(resolveRainRate({ weather: () => { throw new Error('x'); }, seed: 1, day: 1, day01: 0.4 }), 0);
  assert.equal(resolveRainRate({ weather: {}, seed: 1, day: 1, day01: 0.4 }), 0);
});

check('hook: setRainRate pins, null releases, particles gather', () => {
  const hook = createRainHook({ seed: 99, maxParticles: 100 });
  assert.equal(hook.setRainRate(1), 1);
  for (let i = 0; i < 60; i++) hook.update(0.05, { day: 1, day01: 0, center: { x: 0, y: 0 } });
  let s = hook.summary();
  assert.equal(s.rate, 1); assert.ok(s.activeCount > 50 && s.raining, JSON.stringify(s));
  assert.equal(hook.setRainRate(null), null);
  for (let i = 0; i < 200; i++) hook.update(0.05, { day: 1, day01: 0, center: { x: 0, y: 0 } });
  s = hook.summary();
  assert.equal(s.rate, 0); assert.equal(s.activeCount, 0);
  assert.equal(hook.setRainRate(5), 1); // clamped
  assert.equal(hook.setRainRate(-1), 0);
});

check('hook follows PR #18 weather when no override', () => {
  const hook = createRainHook({ seed: 7, maxParticles: 50 });
  const rate = hook.update(0.05, { weather: () => ({ rainRate: 0.65 }), day: 3, day01: 0.5 });
  assert.equal(rate, 0.65);
});

check('live interest bands cover the 0..11 duskInterest scale', () => {
  assert.equal(interestBandForScore(0).label, 'Quiet');
  assert.equal(interestBandForScore(2).label, 'Quiet');
  assert.equal(interestBandForScore(4).label, 'Noticed'); // neutral score
  assert.equal(interestBandForScore(6).label, 'Moderate');
  assert.equal(interestBandForScore(8).label, 'Loud');
  assert.equal(interestBandForScore(11).label, 'Beacon');
  assert.match(interestBandForScore(11).line, /^Interest: Beacon\./);
  assert.equal(interestBandForScore(NaN).label, 'Quiet');
});

check('mend board_rack comfort exists (source of the live +1)', () => {
  assert.equal(MEND_PIECES.board_rack.comfort.board, 2);
  const c = mendComfort([{ type: 'board_rack', tier: 1 }]);
  assert.equal(c.byCategory.board, 2);
});

check('game.js wiring: probe, dusk band, board_rack comfort', () => {
  const game = fs.readFileSync(new URL('../web/game.js', import.meta.url), 'utf8');
  assert.match(game, /window\.__rsw\.setRainRate = /);
  assert.match(game, /weather: window\.__rsw\.weather/); // PR #18 seam
  assert.match(game, /band: band\.label, bandLine: band\.line/);
  assert.match(game, /text \+= ' ' \+ duskInterest\(\)\.bandLine;/);
  assert.match(game, /has\('board_rack'\)\) \{ score \+= 1; bits\.push\('board rack'\); \}/);
  assert.match(game, /tickRain\(dt\);/);
});

console.log(`ALL PASS (${n} checks)`);

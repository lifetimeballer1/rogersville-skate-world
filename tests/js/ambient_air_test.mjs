// Ambient air (VFX slice 3): counts, quality shed, mist sourcing.
// Run: node tests/js/ambient_air_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  AMBIENT_AIR_MAX, AMBIENT_KINDS, AMBIENT_QUALITY_CAPS,
  ambientBudget, mistAnchorsFromWater, phaseWeights, createAmbientAir,
} from '../../web/ambient_air.js';
import { normalizeWaterRecords } from '../../web/water_geometry.js';

let checks = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); checks++; };
const eq = (a, b, msg) => { assert.equal(a, b, msg); checks++; };

// ---- hard cap: every phase/weather/quality/dread combo stays in budget --
eq(AMBIENT_AIR_MAX, 250, 'pool hard cap is 250');
assert.deepEqual(AMBIENT_QUALITY_CAPS, [60, 150, 250]); checks++;
for (const quality of [0, 1, 2]) {
  for (const progress of [0, 0.25, 0.5, 0.75, 0.9, 1]) {
    for (const windBoost of [0, 0.35, 0.8, 1]) {
      for (const rainRate of [0, 0.65, 1]) {
        for (const dread of [0, 1]) {
          const b = ambientBudget({
            quality, progress, windBoost, rainRate, dread,
            weatherKind: rainRate > 0.8 ? 'storm' : 'clear',
            mistAvailability: 1, litLamps: 6, fireflyHabitat: 1,
          });
          ok(b.total <= AMBIENT_QUALITY_CAPS[quality],
            `q${quality} p${progress} w${windBoost} r${rainRate} total ${b.total} <= cap`);
          ok(b.total <= 250, 'never over 250 live on any tier');
          eq(b.total, AMBIENT_KINDS.reduce((s, k) => s + b[k], 0), 'total is sum');
          for (const k of AMBIENT_KINDS) {
            ok(Number.isInteger(b[k]) && b[k] >= 0, `${k} integer >= 0`);
          }
        }
      }
    }
  }
}

// ---- layer selection by phase/weather -----------------------------------
const day = ambientBudget({ quality: 2, progress: 0.25 });
ok(day.ash > 60, `light ash present by day (${day.ash})`);
ok(day.dust > 0, 'dust motes by day');
eq(day.moth, 0, 'no moths by day');
eq(day.firefly, 0, 'no fireflies by day');
eq(day.mist, 0, 'no mist without sourced water availability');

const nightNoLamps = ambientBudget({
  quality: 2, progress: 1, litLamps: 0, mistAvailability: 1, fireflyHabitat: 1,
});
eq(nightNoLamps.moth, 0, 'moths only around lit lamps');
ok(nightNoLamps.firefly > 20, 'fireflies at night');
ok(nightNoLamps.mist > 0, 'mist at night near real water');
ok(nightNoLamps.ash < day.ash * 0.25, 'ash is only a trace at night');

const nightLamps = ambientBudget({
  quality: 2, progress: 1, litLamps: 3, mistAvailability: 0, fireflyHabitat: 0,
});
ok(nightLamps.moth > 15, 'moths gather at lit lamps');
eq(nightLamps.mist, 0, 'no water availability, no mist, lamps or not');

const calm = ambientBudget({ quality: 2, progress: 0.5, windBoost: 0 });
const windy = ambientBudget({ quality: 2, progress: 0.5, windBoost: 0.8 });
ok(windy.leaf > calm.leaf * 3, `leaves ride the wind (${calm.leaf} -> ${windy.leaf})`);

const storm = ambientBudget({
  quality: 2, progress: 0.25, windBoost: 0.8, rainRate: 1, weatherKind: 'storm',
});
ok(storm.ash < day.ash * 0.3, 'rain washes ash out');
ok(storm.leaf > calm.leaf, 'storm still throws leaves');
const nightRain = ambientBudget({
  quality: 2, progress: 1, rainRate: 1, litLamps: 3, fireflyHabitat: 1,
});
eq(nightRain.firefly, 0, 'no fireflies in rain');
eq(nightRain.moth, 0, 'no moths in rain');

const sheltered = ambientBudget({
  quality: 2, progress: 0.25, shelter: 1, mistAvailability: 1,
});
eq(sheltered.total, 0, 'indoors: air layer fully sheltered');

// ---- governor shed: Q0 keeps ash/mist, drops garnish first --------------
const q0 = ambientBudget({
  quality: 0, progress: 1, litLamps: 4, mistAvailability: 1, fireflyHabitat: 1,
});
const q2 = ambientBudget({
  quality: 2, progress: 1, litLamps: 4, mistAvailability: 1, fireflyHabitat: 1,
});
ok(q0.total <= 60 && q0.total > 0, `Q0 (phone start) light but alive (${q0.total})`);
ok(q0.mist > 0, 'Q0 keeps creek mist');
ok(q0.firefly / Math.max(1, q2.firefly) < q0.mist / Math.max(1, q2.mist),
  'fireflies shed before mist');
const q0day = ambientBudget({ quality: 0, progress: 0.25 });
ok(q0day.ash >= 25, `Q0 day still shows light ash (${q0day.ash})`);
ok(q0day.total <= 60, 'Q0 day within cap');

// ---- phase weights --------------------------------------------------------
ok(phaseWeights(1).night > 0.99, 'progress 1 is night');
ok(phaseWeights(0.25).day > 0.9, 'progress .25 is day');
ok(phaseWeights('Night').night > 0.99, 'preset name works');
ok(phaseWeights(undefined).day > 0.9, 'missing progress defaults to day');

// ---- mist sourcing: synthetic geometry -----------------------------------
assert.deepEqual(mistAnchorsFromWater(null), []); checks++;
assert.deepEqual(mistAnchorsFromWater([]), []); checks++;
assert.deepEqual(mistAnchorsFromWater([{ id: 'x', kind: 'water_line', pts: [[0, 0]] }]), []);
checks++;

const creek = [{
  id: 'osm/way/test-creek', kind: 'water_line', water: 'stream',
  name: 'Test Creek', pts: [[0, 0], [100, 0], [100, 100]],
}];
const anchors = mistAnchorsFromWater(creek, { spacing: 15 });
ok(anchors.length >= 10, `creek anchors along centreline (${anchors.length})`);
for (const a of anchors) {
  eq(a.sourceId, 'osm/way/test-creek', 'every anchor carries its source');
  // Exactly on one of the two mapped segments (no decorative offset).
  const onSeg = (Math.abs(a.y) < 1e-9 && a.x >= 0 && a.x <= 100)
    || (Math.abs(a.x - 100) < 1e-9 && a.y >= 0 && a.y <= 100);
  ok(onSeg, `anchor on mapped centreline (${a.x},${a.y})`);
  eq(a.z, -a.y, 'world z is -map y');
  ok(a.width > 0, 'anchor carries channel width');
}
const nearOnly = mistAnchorsFromWater(creek, {
  spacing: 15, center: { x: 0, y: 0 }, radius: 40,
});
ok(nearOnly.length > 0 && nearOnly.length < anchors.length, 'radius filters anchors');
ok(nearOnly.every(a => Math.hypot(a.x, a.y) <= 40), 'all anchors inside radius');

const pond = [{
  id: 'osm/way/test-pond', kind: 'water_area', water: 'pond', name: '',
  pts: [[0, 0], [60, 0], [60, 40], [0, 40], [0, 0]],
}];
const pondAnchors = mistAnchorsFromWater(pond, { spacing: 12 });
ok(pondAnchors.length >= 4, 'pond anchors exist');
for (const a of pondAnchors) {
  eq(a.sourceId, 'osm/way/test-pond', 'pond anchor sourced');
  ok(a.x > 0 && a.x < 60 && a.y > 0 && a.y < 40,
    `pond anchor over mapped water (${a.x},${a.y})`);
}

// ---- mist sourcing: the real town -----------------------------------------
const town = JSON.parse(readFileSync(new URL('../../town.json', import.meta.url), 'utf8'));
const records = normalizeWaterRecords(town.water);
const realIds = new Set(records.map(r => r.id));
const firstCreek = records.find(r => r.name === 'First Creek');
ok(firstCreek, 'First Creek record exists');
const mid = firstCreek.pts[Math.floor(firstCreek.pts.length / 2)];
const townAnchors = mistAnchorsFromWater(town.water, {
  center: { x: mid[0], y: mid[1] }, radius: 230,
});
ok(townAnchors.length > 0, 'mist anchors on real town water');
ok(townAnchors.length <= 64, 'anchor set capped');
for (const a of townAnchors) {
  ok(realIds.has(a.sourceId), `anchor source ${a.sourceId} is a real water record`);
  ok(Math.hypot(a.x - mid[0], a.y - mid[1]) <= 230, 'anchor within radius');
}
ok(townAnchors.some(a => a.sourceName === 'First Creek'),
  'First Creek itself carries mist anchors');

// ---- live pool -------------------------------------------------------------
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x101822, 70, 470);
const air = createAmbientAir({
  THREE, scene, ground: () => 10, quality: 0,
  waterRecords: creek,
});
air.setLamps([
  { x: 6, y: 14.5, z: 0, lit: true },
  { x: -8, y: 14.5, z: 4, lit: false }, // dead lamp: no moths
]);
const env = {
  player: { x: 50, y: 12, z: 0 }, progress: 0.25,
  weather: { windBoost: 0.1, rainRate: 0, kind: 'clear' }, dread: 0.2,
};
let total = air.update(0.016, env);
let d = air.debug();
eq(d.drawCalls, 1, 'one draw call for the whole layer');
eq(d.poolMax, 250, 'pool max 250');
ok(total <= 60, `Q0 live total within phone cap (${total})`);
ok(d.counts.ash > 0, 'ash live by day at Q0');
const poolMesh = air.group.children[0];
eq(poolMesh.geometry.instanceCount, total, 'instanceCount matches live total');
ok(poolMesh.geometry.getAttribute('aCenter').count === 250, 'fixed 250 pool');

env.progress = 1;
env.weather = { windBoost: 0.05, rainRate: 0, kind: 'mist' };
env.fireflyHabitat = 1;
total = air.update(0.016, env);
d = air.debug();
ok(d.counts.moth > 0, 'moths at the one lit lamp');
ok(d.counts.mist > 0, 'mist over the creek at night');
ok(d.anchors > 0 && d.anchorSources.includes('osm/way/test-creek'),
  'live anchors sourced from the creek record');
ok(total <= 60, 'night Q0 still within cap');

// No water records -> mist can never spawn, whatever the weather says.
air.setWaterRecords(null);
total = air.update(0.016, env);
d = air.debug();
eq(d.counts.mist, 0, 'water records removed: mist gone');
eq(d.anchors, 0, 'no anchors without water');

// Quality ladder + immediate shed.
air.setWaterRecords(creek);
air.setQuality(2);
env.progress = 0.25;
env.weather = { windBoost: 0.8, rainRate: 0, kind: 'clear' };
total = air.update(0.016, env);
ok(total > 60 && total <= 250, `Q2 fuller but capped (${total})`);
eq(air.setQuality(0), 60, 'setQuality returns the cap');
ok(poolMesh.geometry.instanceCount <= 60, 'governor shed is immediate');
total = air.update(0.016, env);
ok(total <= 60, 'rebudgeted at Q0');

// Long run: positions stay finite, counts stay capped, no growth.
for (let f = 0; f < 600; f++) {
  env.progress = 0.25 + 0.75 * (f / 600);
  total = air.update(1 / 60, env);
  if (total > 60) assert.fail(`frame ${f} total ${total} over Q0 cap`);
}
checks++;
const centers = poolMesh.geometry.getAttribute('aCenter').array;
for (let i = 0; i < total * 3; i++) ok(Number.isFinite(centers[i]), 'finite positions');

air.setEnabled(false);
eq(air.update(0.016, env), 0, 'disabled layer draws nothing');
air.dispose();
eq(scene.children.includes(air.group), false, 'dispose removes group');

console.log(`ambient_air_test: PASS (${checks} checks)`);

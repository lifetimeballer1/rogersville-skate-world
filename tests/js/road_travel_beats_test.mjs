// Road + travel-beats guards (2026-12-18): the drive 1295 -> Strip must
// not pass through a building footprint, and searchable/landmark beats
// along it must never be more than 600 m apart (~25 s at car cruise).
// Run: node tests/js/road_travel_beats_test.mjs
import assert from 'node:assert';
import fs from 'node:fs';
import { createRoadRouter } from '../../web/road_route.js';
import { planLootPlaces, ROUTE_STOPS } from '../../web/loot_director.js';
import { roadClearance } from '../../web/loot_places.js';
import { GUIDE_DESTINATIONS } from '../../web/guided_start.js';

const read = (p) => JSON.parse(fs.readFileSync(new URL(p, import.meta.url), 'utf8'));
const town = read('../../town.json');
const corridor = read('../../data/game/layout_corridor.json');
const sites = read('../../data/game/base_sites.json').sites;

const router = createRoadRouter(town.roads);
const route = router.route({ x: 26, y: -630 }, { x: 2180, y: -2650 });
assert.equal(route.road, true, '1295->Strip must route on roads');
assert.ok(route.distance > 3400 && route.distance < 4000,
  `route ${route.distance.toFixed(0)} m`);

// Chainage of a point = distance along route to its nearest route sample.
const samples = [];
{
  let travelled = 0;
  for (let i = 1; i < route.path.length; i++) {
    const a = route.path[i - 1], b = route.path[i];
    const segLen = Math.hypot(b.x - a.x, b.y - a.y);
    const steps = Math.max(1, Math.floor(segLen / 5));
    for (let s = 0; s < steps; s++) {
      samples.push({
        x: a.x + (b.x - a.x) * s / steps,
        y: a.y + (b.y - a.y) * s / steps,
        chainage: travelled + segLen * s / steps,
      });
    }
    travelled += segLen;
  }
}
function chainageOf(x, y) {
  let best = null;
  for (const s of samples) {
    const d = Math.hypot(s.x - x, s.y - y);
    if (!best || d < best.d) best = { d, chainage: s.chainage };
  }
  return best;
}

// 1. No layout placement footprint contains the route polyline.
function inFootprint(p, x, y) {
  const th = p.yaw * Math.PI / 180, c = Math.cos(th), s = Math.sin(th);
  const dx = x - p.anchor[0], dy = y - p.anchor[1];
  // inverse of consumer rotation (world y = -z)
  const lx = dx * c - dy * s;
  const lz = dx * s + dy * c;
  return Math.abs(lx) <= p.footprint[0] / 2 && Math.abs(lz) <= p.footprint[1] / 2;
}
for (const sample of samples) {
  for (const p of corridor.placements) {
    if (Math.abs(p.anchor[0] - sample.x) > 60
        || Math.abs(p.anchor[1] - sample.y) > 60) continue;
    assert.ok(!inFootprint(p, sample.x, sample.y),
      `route enters ${p.id} (${p.modelId}) at chainage ${sample.chainage.toFixed(0)} m`);
  }
}
console.log('PASS route polyline clear of placement footprints');

// 2. Church guide/landmark/placement agree and sit off the road.
const church = corridor.placements.find(
  (p) => p.id === 'glb/authored/umc-51-turner-lindsey');
assert.deepEqual(church.anchor, [1065, -1091]);
assert.equal(GUIDE_DESTINATIONS.church.x, 1065);
assert.ok(roadClearance(1065, -1091, town.roads) > 20,
  'church must clear the Turner Lane ribbon with margin');
console.log('PASS church west of Turner Lane');

// 3. Route stops: off-asphalt, all placed by the planner across seeds,
//    home/Strip loot intact, cap respected.
for (const stop of ROUTE_STOPS) {
  assert.ok(roadClearance(stop.x, stop.y, town.roads) > 1.25,
    `route stop ${stop.label} at ${stop.x},${stop.y} on asphalt`);
}
for (const seed of [1, 2, 42, 777, 20261218]) {
  const places = planLootPlaces({
    buildings: town.buildings, roads: town.roads, cars: [],
    water: town.water, baseSites: sites,
    entrance: { x: 26, y: -630 }, routeStops: ROUTE_STOPS, seed, max: 60,
  });
  assert.ok(places.length <= 60, `seed ${seed}: cap`);
  const placedStops = places.filter((p) => ROUTE_STOPS.some(
    (s) => Math.hypot(s.x - p.x, s.y - p.y) < 1));
  assert.equal(placedStops.length, ROUTE_STOPS.length,
    `seed ${seed}: all route stops placed`);
  const near = (x, y) => places.filter(
    (p) => Math.hypot(p.x - x, p.y - y) <= 200).length;
  assert.ok(near(154, -683) >= 6, `seed ${seed}: home loot intact`);
  assert.ok(near(2180, -2650) >= 6, `seed ${seed}: Strip loot intact`);
  for (const site of sites) {
    assert.ok(near(site.centre_m[0], site.centre_m[1]) >= 6,
      `seed ${seed}: site ${site.id} keeps its 6-place guarantee`);
  }
  assert.ok(placedStops.every((p) => p.id.startsWith('route-stop-')
    && !p.locked && p.visualKind), `seed ${seed}: pinned ids, unlocked`);
}
console.log('PASS route stops placed, home/Strip intact');

// 4. Beat spacing: searchable places near the route + church landmark,
//    max chainage gap <= 600 m from spawn to Strip.
{
  const places = planLootPlaces({
    buildings: town.buildings, roads: town.roads, cars: [],
    water: town.water, baseSites: sites,
    entrance: { x: 26, y: -630 }, routeStops: ROUTE_STOPS, seed: 1, max: 60,
  });
  const beats = [0, route.distance];
  for (const p of places) {
    const { d, chainage } = chainageOf(p.x, p.y);
    if (d <= 60) beats.push(chainage);
  }
  beats.push(chainageOf(1065, -1091).chainage); // church landmark
  beats.sort((a, b) => a - b);
  let maxGap = 0;
  for (let i = 1; i < beats.length; i++) {
    maxGap = Math.max(maxGap, beats[i] - beats[i - 1]);
  }
  assert.ok(maxGap <= 600, `max beat gap ${maxGap.toFixed(0)} m > 600 m`);
  console.log(`PASS beat spacing: ${beats.length} beats, max gap ${maxGap.toFixed(0)} m`);
}

console.log('road_travel_beats PASS');

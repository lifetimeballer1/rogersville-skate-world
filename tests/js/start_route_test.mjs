import assert from 'node:assert';
import { START_1295, HOME_1205, FIRST_CACHE, FENCE_BLUEPRINT_AT, ROUTE_1295_TO_1205_M, learnBlueprint, canCraft, blueprintHint } from '../../web/start_route.js';
assert.ok(ROUTE_1295_TO_1205_M > 100 && ROUTE_1295_TO_1205_M < 180, 'short ride home');
assert.ok(Math.hypot(FIRST_CACHE.x-START_1295.x, FIRST_CACHE.y-START_1295.y) <= 30, 'cache near spawn');
assert.equal(canCraft('campfire', []), true);
assert.equal(canCraft('workbench', []), false);
let r = learnBlueprint([], 'workbench'); assert.equal(r.learnedNow, true);
r = learnBlueprint(r.learned, 'workbench'); assert.equal(r.chit, 5);
assert.match(blueprintHint('workbench'), /1205/);
console.log('start_route PASS');

// Slice 4: blueprints real — all 11 spawn, gating, dawn yields.
import { BLUEPRINTS, KNOWN_FROM_START, PIECE_BLUEPRINT, blueprintGate, dawnYield } from '../../web/start_route.js';
assert.equal(BLUEPRINTS.length, 11);
for (const b of BLUEPRINTS) assert.ok(b.at && Number.isFinite(b.at.x) && Number.isFinite(b.at.y), b.id + ' spawns');
// Rare (tier 2+) spawns are town/strip, far from the 1205 home: later than car parts.
for (const b of BLUEPRINTS.filter((x) => x.tier >= 2)) {
  assert.ok(Math.hypot(b.at.x - HOME_1205.x, b.at.y - HOME_1205.y) > 1500, b.id + ' is a town trip');
}
// No Day-1 soft-lock: basics + house pieces + barricade never gated.
for (const t of ['floor', 'wall', 'door', 'roof', 'barricade', 'campfire', 'bedroll', 'stash', ...KNOWN_FROM_START]) {
  assert.equal(blueprintGate(t, []).ok, true, t + ' known from start');
}
// Gated pieces/recipes locked with a cue naming blueprint + hint, unlocked when learned.
for (const [piece, bp] of Object.entries(PIECE_BLUEPRINT)) {
  const g = blueprintGate(piece, []);
  assert.equal(g.ok, false, piece + ' locked');
  assert.equal(g.blueprintId, bp);
  assert.match(g.message, /Locked — find the .+ blueprint \(.+\)/);
  assert.equal(blueprintGate(piece, [bp]).ok, true, piece + ' unlocked by ' + bp);
}
for (const id of ['brace_repair', 'temper_barrier', 'medkit', 'generator', 'road_wheels', 'beacon']) {
  assert.equal(blueprintGate(id, []).ok, false, id + ' locked');
  assert.equal(blueprintGate(id, [id]).ok, true, id + ' unlocked');
  assert.equal(canCraft(id, []), false);
  assert.equal(canCraft(id, [id]), true);
}
// Dawn yields: intact only, 2 each, capped +6 per resource.
assert.deepEqual(dawnYield([]), { food: 0, water: 0, gardens: 0, collectors: 0, line: '' });
assert.equal(dawnYield([{ type: 'garden_plot', hp: 50 }]).food, 2);
assert.equal(dawnYield([{ type: 'garden_plot', hp: 0 }, { type: 'water_collector', hp: 70 }]).water, 2);
const many = dawnYield(Array.from({ length: 9 }, () => ({ type: 'garden_plot', hp: 50 }))
  .concat(Array.from({ length: 9 }, () => ({ type: 'water_collector', hp: 70 }))));
assert.equal(many.food, 6); assert.equal(many.water, 6);
assert.match(many.line, /Dawn yield: \+6 food \(garden\) · \+6 water \(collector\)/);
console.log('blueprints_real PASS');

// Fence toolbox beside the road, not under the player's feet at spawn:
// outside the 4 m pickup radius, still a short walk from 1295.
{
  const d = Math.hypot(FENCE_BLUEPRINT_AT.x - START_1295.x, FENCE_BLUEPRINT_AT.y - START_1295.y);
  assert.ok(d > 6 && d < 14, 'fence toolbox off spawn feet, near 1295: ' + d);
  const fence = BLUEPRINTS.find((b) => b.id === 'fence_gate');
  assert.equal(fence.at, FENCE_BLUEPRINT_AT);
}
console.log('fence_toolbox_offset PASS');

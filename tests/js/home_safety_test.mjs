// Home layout safety: clear door swing and 1.2 m aisle, interior fixture
// colliders, live night-raid damage with tier/repair rules, rubble and reload.
// Run by pytest.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  createBaseHouseSite, HOME_1205_HOUSE_SPEC, HOME_INTERIOR_TYPES,
  homeFixtureSpots, homeInteriorBounds, homeDoorSwingRect,
  staticCollisionRects, doorRect,
} from '../../web/base_house_site.js';
import { createBaseSystem } from '../../web/base.js';
import { createNightRaid } from '../../web/night_raid.js';
import { normalizeProfile } from '../../web/survival_save.js';
import { tierMaxHp } from '../../web/base_tiers.js';

const spec = HOME_1205_HOUSE_SPEC;
const origin = spec.origin_m;
const sitesData = JSON.parse(fs.readFileSync('data/game/base_sites.json', 'utf8'));
const piecesData = JSON.parse(fs.readFileSync('data/game/base_pieces.json', 'utf8'));
const site = sitesData.sites.find((s) => s.id === spec.siteId);
assert.ok(site, '1205 base site data exists');
const inner = homeInteriorBounds(spec);
const spots = homeFixtureSpots(spec);
const interiorSpots = spots.filter((s) => s.zone === 'interior');

function cellFor(x, y) {
  return [Math.round(((x - origin[0]) / 2 - 0.5) * 4) / 4,
    Math.round(((y - origin[1]) / 2 - 0.5) * 4) / 4];
}
function rectOfSpot(s) {
  return { x0: s.x - 0.5, x1: s.x + 0.5, y0: s.y - 0.5, y1: s.y + 0.5 };
}
function overlap(a, b) {
  const EPS = 1e-9;
  return a.x0 < b.x1 - EPS && a.x1 > b.x0 + EPS && a.y0 < b.y1 - EPS && a.y1 > b.y0 + EPS;
}
function memStorage() {
  const m = new Map();
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => { m.set(k, String(v)); },
    removeItem: (k) => { m.delete(k); },
  };
}

// ---- 1. Door swing and 1.2 m aisle stay clear ------------------------------
const swing = homeDoorSwingRect(spec);
assert.ok(swing.x0 >= spec.body.x1 - 1e-9, 'swing starts at the east wall face');
assert.ok(swing.x1 <= spec.body.x1 + 1.35, 'swing stays on the front apron');
assert.ok(swing.y0 <= spec.door_scene[1] - 0.5 && swing.y1 >= spec.door_scene[1] + 0.5,
  'swing covers the door opening');
for (const s of spots) {
  assert.ok(!overlap(rectOfSpot(s), swing), s.id + ' keeps the front door swing clear');
}
for (const s of interiorSpots) {
  const aisle = { x0: spec.body.x1 - 2.0, x1: spec.body.x1 - 0.1, y0: spec.door_scene[1] - 0.6, y1: spec.door_scene[1] + 0.6 };
  assert.ok(!overlap(rectOfSpot(s), aisle), s.id + ' keeps the 1.2 m aisle clear');
}
const statics = staticCollisionRects(spec);
const eastS = statics.find((c) => c.id === 'house_wall_east_s');
const eastN = statics.find((c) => c.id === 'house_wall_east_n');
assert.ok(eastS && eastN, 'east wall segments exist');
assert.ok(Math.abs((eastN.y0 - eastS.y1) - 1.2) < 1e-9, 'front doorway is 1.2 m wide');
const door = doorRect(spec);
assert.ok(door.y0 <= eastS.y1 && door.y1 >= eastN.y0, 'closed door covers the 1.2 m gap');
const closedHouse = createBaseHouseSite({
  THREE, scene: new THREE.Scene(), spec, state: { doorOpen: false, openings: {} },
});
assert.ok(closedHouse.getColliders().some((c) => c.id === 'front_door'), 'closed door collides');
assert.equal(closedHouse.setDoorOpen(true).ok, true, 'closed door can open');
assert.ok(!closedHouse.getColliders().some((c) => c.id === 'front_door'), 'open door leaves the aisle passable');

// ---- 2. Home fixtures: colliders, tier damage, rubble, repair, save --------
async function baseWithHome() {
  const scene = new THREE.Scene();
  const house = createBaseHouseSite({
    THREE, scene: new THREE.Scene(), spec, state: { doorOpen: true, openings: {} },
  });
  const opts = {
    THREE, scene, sampleGround: () => 0,
    sitesData: { sites: [site] }, piecesData, siteId: spec.siteId,
    storage: memStorage(), getPlayerPos: () => ({ x: 0, y: 0 }), outsidePad: 0.22,
    validateExtra: (type, cell, rot, ctx) => house.validatePlacement(type, cell, rot, ctx),
  };
  const base = createBaseSystem(opts);
  assert.equal(await base.ready, true, 'base data loads');
  base.enter();
  const places = [
    ['workbench', 148, -683, 1], ['bedroll', 150, -680, 0],
    ...interiorSpots.map((s) => [s.type, s.x, s.y, 0]),
  ];
  for (const [type, x, y, rot] of places) {
    const r = base.tryPlace(type, cellFor(x, y), rot);
    assert.equal(r.ok, true, type + ' places: ' + (r.message || r.reason));
  }
  return { scene, house, base, opts };
}

function rectsFromColliders(colliders) {
  return colliders.map((c) => {
    const r = c.rect;
    return { x0: r.cx - r.w / 2, x1: r.cx + r.w / 2, y0: r.cy - r.d / 2, y1: r.cy + r.d / 2 };
  });
}
function worldSolidRects(base, house) {
  const out = rectsFromColliders(house.getColliders());
  for (const p of base.listPieces()) {
    if (!(p.hp > 0)) continue;
    const fp = base.footprint(p.type, p.cell, p.rot);
    if (fp) out.push({ x0: fp.cx - fp.hw, x1: fp.cx + fp.hw, y0: fp.cy - fp.hd, y1: fp.cy + fp.hd });
  }
  return out;
}
function collideAt(getRects) {
  return (x, y, r) => {
    let dx = 0, dy = 0, hit = false;
    for (let pass = 0; pass < 2; pass++) {
      let moved = false;
      for (const q of getRects()) {
        const cx = x + dx, cy = y + dy;
        if (cx < q.x0 - r || cx > q.x1 + r || cy < q.y0 - r || cy > q.y1 + r) continue;
        const inside = cx > q.x0 && cx < q.x1 && cy > q.y0 && cy < q.y1;
        if (inside) {
          const l = cx - q.x0, rr = q.x1 - cx, b = cy - q.y0, t = q.y1 - cy;
          const m = Math.min(l, rr, b, t);
          if (m === l) dx -= r + l;
          else if (m === rr) dx += r + rr;
          else if (m === b) dy -= r + b;
          else dy += r + t;
        } else {
          const qx = Math.max(q.x0, Math.min(cx, q.x1));
          const qy = Math.max(q.y0, Math.min(cy, q.y1));
          let nx = cx - qx, ny = cy - qy;
          const d = Math.hypot(nx, ny);
          if (d >= r) continue;
          if (d < 1e-9) { nx = 1; ny = 0; } else { nx /= d; ny /= d; }
          dx += nx * (r - d);
          dy += ny * (r - d);
        }
        hit = true; moved = true;
      }
      if (!moved) break;
    }
    return [dx, dy, hit];
  };
}
function homePiecesForRaid(base, spec) {
  const stand = { x: spec.body.x1 - 1.0, y: spec.door_scene[1] };
  return base.listPieces().map((p) => {
    if (!HOME_INTERIOR_TYPES.includes(p.type)) return p;
    const fp = base.footprint(p.type, p.cell, p.rot);
    if (!fp || fp.cx < inner.x0 || fp.cx > inner.x1 || fp.cy < inner.y0 || fp.cy > inner.y1) return p;
    return { ...p, homeFixture: true, homeInterior: true, homeStand: { ...stand } };
  });
}
function makeRaid(base, house, scene) {
  let steals = 0;
  const raid = createNightRaid({
    THREE, scene,
    getPieces: () => homePiecesForRaid(base, spec),
    footprintOf: (p) => base.footprint(p.type, p.cell, p.rot),
    getObstacles: () => rectsFromColliders(house.getColliders()),
    collideBody: collideAt(() => worldSolidRects(base, house)),
    getSite: () => site,
    getClaimedSiteId: () => spec.siteId,
    isForced: () => true,
    isGateOpen: () => false,
    maxHpOf: (p) => {
      const rec = piecesData.pieces.find((r) => r.type === p.type) || { hp: 100 };
      return tierMaxHp(rec, Number(p.tier) || 1);
    },
    labelOf: (p) => (piecesData.pieces.find((r) => r.type === p.type) || {}).label || p.type,
    applyDamage: (index, amount) => {
      const r = base.applyDamage([{ index, amount }]);
      const a = r && r.ok && r.applied && r.applied[0];
      if (!a) return { ok: false, index, type: null, hp: null, destroyed: false };
      return { ok: true, index: a.index, type: a.type, hp: a.hp, maxHp: a.maxHp,
        destroyed: a.destroyed, amount: a.amount, tier: a.tier };
    },
    steal: () => { steals++; return { res: 'wood', amount: 1 }; },
    onBanner: () => {},
  });
  return { raid, steals: () => steals };
}

const home = await baseWithHome();
const wbIdx = home.base.listPieces().findIndex((p) => p.type === 'workbench');
const fireIdx = home.base.listPieces().findIndex((p) => p.type === 'campfire');
const stashIdx = home.base.listPieces().findIndex((p) => p.type === 'stash');
const up = home.base.upgradePiece(wbIdx, 2);
assert.equal(up.ok, true, 'workbench upgrades to tier 2');
const dmg = home.base.applyDamage([
  { index: wbIdx, amount: 20 },
  { index: stashIdx, amount: 25 },
  { index: fireIdx, amount: 999 },
]);
assert.equal(dmg.ok, true, 'base damage applies');
const wbHit = dmg.applied.find((a) => a.type === 'workbench');
assert.ok(wbHit && wbHit.tier === 2 && wbHit.hp === 130 && wbHit.maxHp === 150, 'tier 2 damage keeps tier max hp');
const fireHit = dmg.applied.find((a) => a.type === 'campfire');
assert.ok(fireHit && fireHit.destroyed && fireHit.hp === 0, 'campfire damage destroys to rubble');
assert.equal(home.base.listPieces()[stashIdx].hp, 55, 'stash damage keeps tier hp');
const cols = home.base.getCollisionRects();
for (const type of ['workbench', 'stash', 'water_collector', 'board_rack']) {
  assert.ok(cols.some((c) => c.type === type && c.solid), type + ' collides while intact');
}
assert.ok(!cols.some((c) => c.type === 'campfire'), 'rubble has no collider');
for (const type of ['campfire', 'bedroll']) {
  assert.ok(!cols.some((c) => c.type === type && c.solid), type + ' base release stays walkthrough');
}
const rubbleMeshes = [];
home.scene.traverse((o) => {
  if (o.isMesh && typeof o.name === 'string' && o.name.startsWith('base-rubble-')) rubbleMeshes.push(o);
});
assert.ok(rubbleMeshes.length > 0, 'destroyed furniture draws a rubble mesh');
const saved = home.base.serialize();
const profile = normalizeProfile({
  version: 2, base: { version: 2, siteId: spec.siteId, pieces: saved.pieces },
}, 1);
assert.equal(profile.base.pieces.length, 6, 'home layout save keeps every piece');
const reload = createBaseSystem({ ...home.opts, scene: new THREE.Scene() });
assert.equal(await reload.ready, true);
assert.equal(reload.load(profile.base).ok, true, 'home layout save loads');
const reloaded = reload.listPieces();
assert.equal(reloaded.find((p) => p.type === 'campfire').hp, 0, 'rubble restores from the save');
assert.equal(reloaded.find((p) => p.type === 'workbench').tier, 2, 'tier restores from the save');
assert.equal(reloaded.find((p) => p.type === 'workbench').hp, 130, 'damaged hp restores from the save');
const reFireIdx = reloaded.findIndex((p) => p.type === 'campfire');
const repFire = reload.repairPiece(reFireIdx);
assert.equal(repFire.ok, true, 'rubble can be repaired');
assert.equal(repFire.hp, 60, 'campfire repair restores full hp');
assert.ok(reload.getCollisionRects().some((c) => c.type === 'campfire'), 'repaired fixture returns');
const reWbIdx = reloaded.findIndex((p) => p.type === 'workbench');
const repWb = reload.repairPiece(reWbIdx);
assert.equal(repWb.ok, true, 'damaged workbench repairs');
assert.equal(repWb.hp, 150, 'repair keeps tier 2 max hp');
assert.equal(repWb.tier, 2, 'repair keeps tier 2');

// ---- 3. Live night raid: open door ransacks fixtures, closed door protects --
const open = await baseWithHome();
open.house.setDoorOpen(true);
const openWbIdx = open.base.listPieces().findIndex((p) => p.type === 'workbench');
assert.equal(open.base.upgradePiece(openWbIdx, 2).ok, true, 'open-door workbench tier 2');
const openRaid = makeRaid(open.base, open.house, new THREE.Scene());
assert.equal(openRaid.raid.start(2, { wave: 1, hitDamage: 30, interval: 0.1 }), true, 'open-door raid starts');
let entered = 0;
for (let i = 0; i < 400; i++) {
  openRaid.raid.update(0.05);
  for (const a of openRaid.raid.listActors()) {
    if (a.x > inner.x0 && a.x < inner.x1 && a.y > inner.y0 && a.y < inner.y1) entered++;
  }
  if (!openRaid.raid.isActive()) break;
}
assert.ok(entered > 0, 'raiders enter through the open front door');
const openPieces = open.base.listPieces();
assert.equal(openPieces[openWbIdx].hp, 0, 'raid damage destroys the workbench');
assert.ok(openPieces[openWbIdx].tier === 2, 'destroyed workbench keeps its tier');
const openReport = openRaid.raid.getReport();
assert.ok(openReport, 'raid report saved');
assert.equal(openReport.reason, 'breach', 'open-door raid breaches');
const wbLine = openReport.damaged.find((d) => d.type === 'workbench');
assert.ok(wbLine && wbLine.tier === 2 && wbLine.destroyed, 'report records tier 2 destroyed furniture');
const stashLine = openReport.damaged.find((d) => d.type === 'stash');
assert.ok(stashLine && stashLine.hp === 50 && !stashLine.destroyed, 'stash takes one raid hit');
assert.ok(openReport.stolen && openReport.stolen.amount === 1 && openRaid.steals() === 1,
  'stash still gets robbed when it survives the hit');
assert.ok(open.base.listPieces().filter((p) => p.type !== 'stash').some((p) => p.hp === 0),
  'interior furniture is destroyed in the raid');
const openRubble = [];
open.scene.traverse((o) => {
  if (o.isMesh && typeof o.name === 'string' && o.name.startsWith('base-rubble-')) openRubble.push(o);
});
assert.ok(openRubble.length > 0, 'raided furniture draws as rubble');
const openCols = open.base.getCollisionRects();
assert.ok(!openCols.some((c) => c.type === 'workbench'), 'destroyed furniture collider is gone');
const repOpenWb = open.base.repairPiece(openWbIdx);
assert.equal(repOpenWb.ok, true, 'raid rubble repairs');
assert.equal(repOpenWb.hp, 150, 'repaired raid furniture returns at tier 2 hp');
assert.ok(open.base.getCollisionRects().some((c) => c.type === 'workbench' && c.solid),
  'repaired furniture collides again');

const closed = await baseWithHome();
closed.house.setDoorOpen(false);
assert.equal(closed.house.isDoorOpen(), false, 'front door closed');
const beforeClosed = closed.base.listPieces().map((p) => p.hp);
const closedRaid = makeRaid(closed.base, closed.house, new THREE.Scene());
assert.equal(closedRaid.raid.start(2, { wave: 1, hitDamage: 30, interval: 0.1 }), true, 'closed-door raid starts');
let clippedInside = 0;
for (let i = 0; i < 300; i++) {
  closedRaid.raid.update(0.05);
  for (const a of closedRaid.raid.listActors()) {
    if (a.x > inner.x0 && a.x < inner.x1 && a.y > inner.y0 && a.y < inner.y1) clippedInside++;
  }
  if (!closedRaid.raid.isActive()) break;
}
assert.equal(clippedInside, 0, 'closed door stops raiders at the aisle');
const afterClosed = closed.base.listPieces().map((p) => p.hp);
assert.deepEqual(afterClosed, beforeClosed, 'closed door keeps the interior fixtures safe');
assert.equal(closedRaid.steals(), 0, 'closed door stops the stash steal');

console.log('PASS home safety: swing/aisle clear, solid fixtures, raid tier damage, rubble, repair, save, closed door');

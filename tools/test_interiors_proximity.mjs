// Headless tests for web/interiors_proximity.js against the real
// data/game/layout_corridor.json with synthetic templates standing in for
// the new prop GLBs. Run: node tools/test_interiors_proximity.mjs
import { readFileSync } from 'node:fs';
import * as THREE from '../web/three.module.js';
import {
  createInteriorsProximity, planInterior, edgeDistanceM,
  localToMap, mapToLocal,
  INTERIOR_KINDS, INTERIOR_PROP_IDS, INTERIOR_PROP_POOLS,
  INTERIOR_MAX_ACTIVE, INTERIOR_MAX_PROPS,
} from '../web/interiors_proximity.js';
import { createGroundAuthority } from '../web/ground_authority.js';

let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

const doc = JSON.parse(readFileSync(new URL('../data/game/layout_corridor.json', import.meta.url), 'utf8'));
const manifest = JSON.parse(readFileSync(new URL('../models/manifest.json', import.meta.url), 'utf8'));
const modeled = new Set(manifest.models.map(m => m.id));

// New assets only: every pool id is a modeled GLB, no ref-only/old ids.
ok(INTERIOR_PROP_IDS.every(id => modeled.has(id)),
  `all interior prop ids modeled in manifest: ${INTERIOR_PROP_IDS.join(', ')}`);
ok(Object.keys(INTERIOR_KINDS).every(id => modeled.has(id)),
  'all enterable building ids modeled');
ok(!('orchard-coop-stand' in INTERIOR_KINDS), 'open orchard stand excluded (no interior)');

// Deterministic plans, inside the room, aisle clear, props separated.
{
  const sample = doc.placements.filter(p => INTERIOR_KINDS[p.modelId]).slice(0, 200);
  let deterministic = true, inside = true, aisle = true, separated = true, pooled = true;
  for (const p of sample) {
    const a = planInterior(p), b = planInterior(p);
    if (JSON.stringify(a) !== JSON.stringify(b)) deterministic = false;
    if (!a || a.props.length < 3 || a.props.length > INTERIOR_MAX_PROPS) inside = false;
    for (const prop of a.props) {
      if (Math.abs(prop.local[0]) > a.room[0] / 2 || Math.abs(prop.local[1]) > a.room[1] / 2) inside = false;
      if (Math.abs(prop.local[0]) < 1.2 && Math.abs(prop.local[1]) > a.room[1] / 2 - 1.6) aisle = false;
      if (!INTERIOR_PROP_POOLS[a.kind].includes(prop.modelId)) pooled = false;
      const [lx, lz] = mapToLocal(p, prop.world[0], prop.world[1]);
      if (Math.hypot(lx - prop.local[0], lz - prop.local[1]) > 1e-9) inside = false;
    }
    for (let i = 0; i < a.props.length; i++) for (let j = i + 1; j < a.props.length; j++) {
      const d = Math.hypot(a.props[i].local[0] - a.props[j].local[0],
        a.props[i].local[1] - a.props[j].local[1]);
      if (d < 1.8 - 1e-9) separated = false;
    }
  }
  ok(deterministic, 'interior plans deterministic per placement id');
  ok(inside, 'props inside room, world/local round-trip exact');
  ok(aisle, 'centre door aisle kept clear');
  ok(separated, 'props separated >= 1.8 m');
  ok(pooled, 'props only from their kind pool');
  const big = planInterior({ id: 'x', modelId: 'apartment-block', zone: 'strip-downtown',
    anchor: [0, 0], yaw: 30, footprint: [34, 68] });
  ok(big.room[0] <= 16 && big.room[1] <= 16, `room capped at 16 m (${big.room})`);
  ok(planInterior({ id: 'y', modelId: 'orchard-coop-stand', anchor: [0, 0], yaw: 0, footprint: [8, 8] }) === null,
    'open stand plan is null');
  const [wx, wy] = localToMap({ anchor: [100, -200], yaw: 90 }, 10, 0);
  ok(Math.abs(wx - 100) < 1e-9 && Math.abs(wy - -190) < 1e-9,
    `localToMap yaw convention (${wx},${wy})`);
}

// Consumer over the real layout, synthetic 1x1x1 prop templates.
function makeTemplate() {
  const root = new THREE.Group();
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ color: 0xcccccc }));
  mesh.position.y = 0.5;
  root.add(mesh);
  return root;
}
const templates = Object.fromEntries(INTERIOR_PROP_IDS.map(id => [id, makeTemplate()]));
const groundAuthority = createGroundAuthority();
groundAuthority.setDem(() => 5);
const scene = new THREE.Scene();
const interiors = createInteriorsProximity({ scene, groundAuthority, data: doc, templates });
const d0 = interiors.debug();
const enterable = doc.placements.filter(p => INTERIOR_KINDS[p.modelId]).length;
ok(d0.interiors === enterable && d0.excludedOpen === doc.placements.length - enterable,
  `interior records ${d0.interiors}/${doc.placements.length} placements, ${d0.excludedOpen} open excluded`);
ok(d0.missingPropModels === 0 && d0.capacity === INTERIOR_MAX_ACTIVE * INTERIOR_MAX_PROPS,
  `capacity is the cap (${d0.capacity}), not the town`);
ok(scene.children.includes(interiors.group), 'group added to scene');
ok(interiors.group.children.every(m => m.count === 0), 'nothing materialised before first update');

// Proximity: far away loads nothing; downtown loads the capped nearest set.
ok(interiors.update(100000, 100000, true) === 0, 'no interiors far from town');
const downtown = doc.placements.find(p => p.zone === 'strip-downtown' && INTERIOR_KINDS[p.modelId]);
const loaded = interiors.update(downtown.anchor[0], downtown.anchor[1], true);
const d1 = interiors.debug();
ok(loaded > 0 && loaded <= INTERIOR_MAX_ACTIVE,
  `downtown loads ${loaded} interiors (cap ${INTERIOR_MAX_ACTIVE})`);
ok(d1.visibleProps > 0 && d1.visibleProps <= INTERIOR_MAX_ACTIVE * INTERIOR_MAX_PROPS,
  `visible props bounded (${d1.visibleProps})`);
ok(interiors.group.children.reduce((n, m) => n + m.count, 0) === d1.visibleProps,
  'instanced counts match visible props');
ok(interiors.activeInteriors().every(plan =>
  edgeDistanceM(plan, downtown.anchor[0], downtown.anchor[1]) <= 60),
  'active interiors within unload radius');
ok(interiors.update(downtown.anchor[0] + 2, downtown.anchor[1] + 2) === loaded,
  'small move does not retoggle');

// Hysteresis: stepping just past load radius keeps the set; far unloads.
{
  const anchor = downtown.anchor;
  const kept = interiors.update(anchor[0] + 52, anchor[1], true);
  ok(kept > 0, `hysteresis keeps interiors at 52 m edge (${kept} active)`);
  ok(interiors.update(anchor[0] + 5000, anchor[1], true) === 0
    && interiors.debug().visibleProps === 0, 'far move unloads everything');
}

// Nearest / inside contract for the doors lane.
{
  interiors.update(downtown.anchor[0], downtown.anchor[1], true);
  const near = interiors.nearest(downtown.anchor[0], downtown.anchor[1], 6);
  ok(near && near.edgeDistanceM === 0 && near.props.length >= 3,
    `nearest interior at its anchor (${near && near.id})`);
  const inside = interiors.interiorAt(downtown.anchor[0], downtown.anchor[1]);
  ok(inside && inside.id === downtown.id, 'interiorAt finds the room at its anchor');
  ok(interiors.interiorAt(100000, 100000) === null, 'interiorAt null far away');
  ok(interiors.nearest(100000, 100000, 6) === null, 'nearest null far away');
  const spots = interiors.searchSpots();
  ok(spots.length === interiors.debug().visibleProps
    && spots.every(s => Number.isFinite(s.x) && Number.isFinite(s.y)),
    `search spots match live props (${spots.length})`);
  const colliders = interiors.activeColliders();
  ok(colliders.length === spots.length && colliders.every(c => c.pts.length === 4),
    'prop colliders exposed as rotated rects');
}

// Ground seating + reseat on authority upgrade.
{
  const mesh = interiors.group.children.find(m => m.count > 0);
  const m = new THREE.Matrix4();
  mesh.getMatrixAt(0, m);
  const pos = new THREE.Vector3().setFromMatrixPosition(m);
  ok(Math.abs(pos.y - 5.04) < 1e-4, `props seated on ground authority +0.04 (y=${pos.y})`);
  groundAuthority.setGrid(() => 9);
  mesh.getMatrixAt(0, m);
  const pos2 = new THREE.Vector3().setFromMatrixPosition(m);
  ok(Math.abs(pos2.y - 9.04) < 1e-4, `reseat follows ground upgrade (y=${pos2.y})`);
}

// activeIds gate: buildings the visual consumer did not spawn get no
// interior (old building stayed, nothing dressed inside it).
{
  const only = new Set([downtown.id]);
  const gated = createInteriorsProximity({
    scene: new THREE.Scene(), groundAuthority, data: doc, templates, activeIds: only,
  });
  ok(gated.debug().interiors === 1 && gated.debug().excludedInactive === enterable - 1,
    'activeIds gate keeps only spawned buildings');
  ok(gated.update(downtown.anchor[0], downtown.anchor[1], true) === 1,
    'gated interior still loads by proximity');
  gated.dispose();
}

// Missing prop GLB: that prop spawns nothing, no old stand-in, no throw.
{
  const partial = { ...templates };
  delete partial['loot-fridge'];
  const missing = createInteriorsProximity({
    scene: new THREE.Scene(), groundAuthority, data: doc, templates: partial,
  });
  ok(missing.debug().missingPropModels === 1, 'missing prop model counted');
  missing.update(downtown.anchor[0], downtown.anchor[1], true);
  const dbg = missing.debug();
  ok(dbg.visibleProps > 0 && missing.searchSpots().every(s => s.modelId !== 'loot-fridge')
    && missing.searchSpots().length === dbg.visibleProps,
    `missing-GLB props skipped, rest live (visible=${dbg.visibleProps} skipped=${dbg.skippedProps})`);
  ok(!missing.group.children.some(m => m.name.startsWith('interior-loot-fridge')),
    'no mesh created for missing prop model');
  missing.dispose();
}

interiors.dispose();
ok(!scene.children.includes(interiors.group), 'dispose removes group');

console.log(fails ? `interiors_proximity FAIL (${fails})` : 'interiors_proximity PASS');
process.exit(fails ? 1 : 0);

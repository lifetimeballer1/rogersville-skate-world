// Weapons / tools in the player's hands: spec dimensions and grips, nights
// 1-10 balance, deterministic loot spots and raider drops, pickup/strip/swap,
// held model (soft-fail stand-in and GLB), melee hit timing with hit stop and
// shake, rifle ammo, and night raid hurt/knockback/slain report.
// Run by tests/test_weapons.py (pytest).
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  WEAPON_DEFS, DEFAULT_ITEM, MAX_STRIP_SLOTS, RAIDER_DROPS, LOOT_ITEM_ORDER,
  HIT_FEEL, hitImpact, moveBodyWithCollision, FIREARM_IDS, FIREARM_MODEL_IDS,
  attachFirearmToHandR, findHandR,
  hollowMaxHp, raiderMaxHp, raiderDropFor, pickLootSpots, createWeaponSystem,
} from '../../web/weapons.js';
import { MODEL_IDS } from '../../web/model_pack.js';
import { createNightRaid } from '../../web/night_raid.js';

// ---- 1. All 12 handheld spec items: dimensions, grips, model ids ----------
const EXPECTED = {
  skateboard: { modelId: 'weapon-skateboard', dims: [0.21, 0.80, 0.12], grip: [0, 0.09, -0.10] },
  crowbar: { modelId: 'weapon-crowbar', dims: [0.10, 0.60, 0.04], grip: [0, 0.03, 0.18] },
  'hammer-claw': { modelId: 'weapon-hammer-claw', dims: [0.15, 0.33, 0.05], grip: [0, 0.025, 0.09] },
  hatchet: { modelId: 'weapon-hatchet', dims: [0.14, 0.45, 0.04], grip: [0, 0.025, 0.02] },
  knife: { modelId: 'weapon-kitchen-knife', dims: [0.045, 0.26, 0.02], grip: [0, 0.012, 0.075] },
  bat: { modelId: 'weapon-bat', dims: [0.07, 0.78, 0.07], grip: [0, 0.033, 0.22] },
  rifle: { modelId: 'gun-rifle', dims: [0.05, 1.05, 0.16], grip: [0, 0, 0] },
  pistol: { modelId: 'gun-pistol', dims: [0.04, 0.22, 0.14], grip: [0, 0, 0] },
  shotgun: { modelId: 'gun-shotgun', dims: [0.06, 0.95, 0.16], grip: [0, 0, 0] },
  wrench: { modelId: 'tool-wrench-adjustable', dims: [0.07, 0.20, 0.02], grip: [0, 0.012, 0.04] },
  flashlight: { modelId: 'tool-flashlight', dims: [0.05, 0.15, 0.05], grip: [0, 0.025, 0.03] },
  'multi-tool': { modelId: 'tool-multi-tool', dims: [0.04, 0.11, 0.024], grip: [0, 0.012, 0.02] },
  'duct-tape': { modelId: 'tool-duct-tape', dims: [0.11, 0.11, 0.055], grip: [0, 0.03, -0.045] },
  rope: { modelId: 'tool-rope-coiled', dims: [0.22, 0.22, 0.07], grip: [0, 0.04, 0] },
};
assert.equal(Object.keys(WEAPON_DEFS).length, 14, '14 handheld items including 3 firearms');
const modelIds = new Set([
  ...Object.values(MODEL_IDS.weapons), ...Object.values(MODEL_IDS.tools),
  ...Object.values(MODEL_IDS.firearms || {}),
]);
for (const [id, want] of Object.entries(EXPECTED)) {
  const def = WEAPON_DEFS[id];
  assert.ok(def, 'def exists: ' + id);
  assert.equal(def.modelId, want.modelId, id + ' model id');
  assert.ok(modelIds.has(def.modelId), id + ' model id is in MODEL_IDS');
  assert.deepEqual(def.dims, want.dims, id + ' spec W x D x H');
  assert.deepEqual(def.size, [want.dims[0], want.dims[2], want.dims[1]], id + ' box size [W,H,D]');
  assert.deepEqual(def.grip, want.grip, id + ' spec grip point');
  assert.ok(def.label && def.short, id + ' strip labels');
  assert.ok(def.damage >= 7, id + ' damage');
  assert.ok(def.range >= 1.5, id + ' range');
  assert.ok(def.arc > 0.2 && def.arc < 1.4, id + ' arc');
  assert.ok(def.knockback > 0, id + ' knockback');
  assert.ok(def.cooldown > def.hitTime && def.hitTime > 0, id + ' hit timing inside cooldown');
  assert.ok(def.swingDur >= def.hitTime, id + ' hit lands during swing');
  assert.ok(def.hitStop > 0 && def.shake > 0, id + ' hit stop and shake');
}
assert.equal(DEFAULT_ITEM, 'skateboard', 'skateboard stays the default');
assert.equal(RAIDER_DROPS.length, 3);
assert.equal(raiderDropFor(0).item, 'bat');
assert.equal(raiderDropFor(1).item, 'flashlight');
assert.equal(raiderDropFor(2).item, 'rifle');
assert.equal(raiderDropFor(2).ammo, 3);
assert.equal(raiderDropFor(3).item, 'bat');
assert.deepEqual([...FIREARM_IDS], ['pistol', 'shotgun', 'rifle']);
assert.deepEqual([...FIREARM_MODEL_IDS], ['gun-pistol', 'gun-shotgun', 'gun-rifle']);
for (const id of FIREARM_IDS) {
  const def = WEAPON_DEFS[id];
  assert.equal(def.kind, 'gun', id + ' is a gun');
  assert.equal(def.lazy, true, id + ' is lazy-loaded');
  assert.equal(def.attach, 'hand.R', id + ' attaches to hand.R');
  assert.ok(def.glb.endsWith(def.modelId + '.glb'), id + ' glb path');
  assert.ok(def.mag >= 5 && def.reloadDur > 0.5, id + ' mag and reload');
  assert.ok(def.shotSfx && def.reloadSfx === 'reload', id + ' foley keys');
}
console.log('PASS weapons defs: 12 spec items with dimensions and grips');

// ---- 1b. Hit weight grows with the damage fraction; wall stops a body ------
const lightImpact = hitImpact(10, 50);
const heavyImpact = hitImpact(34, 50);
assert.ok(lightImpact >= HIT_FEEL.minImpact && heavyImpact <= HIT_FEEL.maxImpact);
assert.ok(lightImpact < heavyImpact, 'heavy hit has more impact than a light hit');
assert.ok(heavyImpact > 1, 'heavy hit is above the baseline response');
const wallBody = { x: 0, y: 0, kvx: 6, kvy: 0 };
const wallAt = 1;
const wallCollide = (x, y, r) => (x > wallAt - r ? [wallAt - r - x, 0, true] : [0, 0, false]);
const wallMove = moveBodyWithCollision(wallBody, 6 * 0.5, 0, 0.45, wallCollide);
assert.equal(wallMove.hit, true, 'wall collision reported');
assert.ok(wallBody.x <= wallAt - 0.45 + 1e-6, 'body stays on the near side of the wall');
assert.ok(wallBody.kvx <= 1e-6, 'velocity into the wall is cancelled');
console.log('PASS hit feel: impact scales with damage and walls stop bodies');

// ---- 2. Balance for nights 1-10 -------------------------------------------
for (let day = 1; day <= 10; day++) {
  const hh = hollowMaxHp(day), rh = raiderMaxHp(day);
  assert.equal(hh, 26 + day * 4, 'Hollow hp night ' + day);
  assert.equal(rh, 45 + day * 5, 'Raider hp night ' + day);
  for (const [id, def] of Object.entries(WEAPON_DEFS)) {
    const hitsH = Math.ceil(hh / def.damage);
    const hitsR = Math.ceil(rh / def.damage);
    const capH = def.tool ? 12 : 10;
    const capR = def.tool ? 15 : 8;
    assert.ok(hitsH >= 1 && hitsH <= capH, id + ' Hollow hits night ' + day + ' = ' + hitsH);
    assert.ok(hitsR >= 1 && hitsR <= capR, id + ' Raider hits night ' + day + ' = ' + hitsR);
  }
  const rifle = WEAPON_DEFS.rifle;
  assert.ok(rifle.ammo >= 3 && rifle.ammo <= 8, 'rifle limited magazine');
  assert.ok(Math.ceil(rh / rifle.damage) <= 2, 'rifle two-shots a raider any night');
  assert.ok(Math.ceil(hh / rifle.damage) <= 2, 'rifle one-or-two-shots a Hollow any night');
}
assert.ok(hollowMaxHp(10) > hollowMaxHp(1), 'Hollow curve climbs');
assert.ok(raiderMaxHp(10) > raiderMaxHp(1), 'Raider curve climbs');
for (const id of ['wrench', 'flashlight', 'multi-tool', 'duct-tape', 'rope']) {
  assert.ok(WEAPON_DEFS[id].damage >= 7 && WEAPON_DEFS[id].damage <= 18, id + ' tool damage 7-18');
}
assert.ok(WEAPON_DEFS.rifle.range >= 30, 'rifle fires at range');
assert.ok(WEAPON_DEFS.rifle.arc < 0.6, 'rifle is a forward cone');
console.log('PASS weapons balance: nights 1-10 curve');

// ---- 3. Loot spots on the route + raider drops ----------------------------
const places = Array.from({ length: 24 }, (_, i) => ({
  id: 'p' + String(i).padStart(2, '0'),
  x: 1500 + i * 30, y: -2420 + (i % 5) * 10, kind: i % 2 ? 'house' : 'store',
}));
places.push({ id: 'roof1', x: 1600, y: -2420, access: 'roof' });
places.push({ id: 'lock1', x: 1610, y: -2420, locked: { keyId: 'k' } });
places.push({ id: 'bad', x: NaN, y: 3 });
const a = pickLootSpots(places, { spawn: { x: 1500, y: -2420 }, count: 6, day: 1 });
const b = pickLootSpots(places, { spawn: { x: 1500, y: -2420 }, count: 6, day: 1 });
assert.deepEqual(a, b, 'loot spots are deterministic');
assert.equal(a.length, 6);
assert.ok(!a.some((s) => s.placeId === 'roof1' || s.placeId === 'lock1'), 'skips roof and locked places');
const seen = new Set();
for (const s of a) {
  assert.ok(LOOT_ITEM_ORDER.includes(s.item), 'loot item from table');
  assert.ok(Number.isFinite(s.x) && Number.isFinite(s.y), 'loot coords finite');
  const key = s.x + ',' + s.y;
  assert.ok(!seen.has(key), 'loot spots unique');
  seen.add(key);
}
const fb = pickLootSpots([], { from: [1500, -2420], to: [2280, -2665], count: 4, day: 2 });
assert.equal(fb.length, 4, 'fallback route line spots');
assert.ok(fb.every((s) => Number.isFinite(s.x) && Number.isFinite(s.y) && LOOT_ITEM_ORDER.includes(s.item)));
console.log('PASS loot spots: deterministic route spots and raider drops');

// ---- 4. Weapon system in a pure THREE scene -------------------------------
const scene = new THREE.Scene();
const player = { x: 0, y: 0, h: Math.PI / 2 }; // facing +X
const rider = new THREE.Group();
const rig = { rider };
const toasts = [], sounds = [], meleeCalls = [], gunCalls = [];
let meleeRes = { hits: 1, kills: 0 };
let gunRes = { hits: 1, kills: 0, hitX: 5, hitY: 0 };
const templates = new Map();
const fakePack = { peek: (id) => templates.get(id) || null };
const sys = createWeaponSystem({
  THREE, scene, modelPack: fakePack, dom: false,
  getPlayer: () => player, getRig: () => rig,
  onToast: (t) => toasts.push(t), onSound: (k) => sounds.push(k),
  hitMelee: (req) => { meleeCalls.push(req); return meleeRes; },
  hitGun: (req) => { gunCalls.push(req); return gunRes; },
});
sys.resetRun();
assert.equal(sys.activeItem(), 'skateboard');
assert.deepEqual(sys.strip(), [{ item: 'skateboard', ammo: 0 }]);
assert.equal(sys.domRoot(), null, 'no DOM in Node');
assert.equal(sys.activeVisualKind(), 'stand-in', 'missing GLB falls soft to stand-in');
assert.ok(rider.children.includes(sys.heldRoot()), 'held pivot attached to rider');
assert.ok(scene.getObjectByName('weapon-pickups'), 'pickup group in scene');

// Pickup by walking within 2 m.
sys.dropAt('crowbar', 5, 0);
assert.equal(sys.pickupCount(), 1);
assert.equal(sys.pickupList()[0].visualKind, 'stand-in');
sys.update(0.05);
assert.equal(sys.pickupCount(), 1, 'far pickup not collected');
player.x = 4.2;
sys.update(0.05);
assert.equal(sys.pickupCount(), 0, 'near pickup collected');
assert.equal(sys.activeItem(), 'crowbar');
assert.deepEqual(sys.strip().map((s) => s.item), ['skateboard', 'crowbar']);
assert.ok(toasts.some((t) => t.includes('Crowbar')), 'pickup toast');

// GLB template present -> clone used, soft-fail kept for the rest.
const tpl = new THREE.Group();
tpl.name = 'WeaponBat_Root';
const mesh = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.07, 0.78), new THREE.MeshBasicMaterial());
let sharedGeoDisposed = 0, sharedMatDisposed = 0;
mesh.geometry.addEventListener('dispose', () => { sharedGeoDisposed++; });
mesh.material.addEventListener('dispose', () => { sharedMatDisposed++; });
tpl.add(mesh);
templates.set('weapon-bat', tpl);
sys.addItem('bat');
assert.equal(sys.activeItem(), 'bat');
assert.equal(sys.activeVisualKind(), 'glb', 'loaded GLB clone used for held bat');
assert.ok(rider.children.includes(sys.heldRoot()), 'held pivot stays attached after swap');
assert.ok(sys.heldRoot().getObjectByName('WeaponBat_Root'), 'GLB root under held pivot');

// Swap / cycle / max 3 slots / swap-out.
assert.equal(sys.select(1), true);
assert.equal(sys.activeItem(), 'crowbar');
assert.equal(sharedGeoDisposed, 0, 'swapping away keeps shared GLB geometry');
assert.equal(sharedMatDisposed, 0, 'swapping away keeps shared GLB material');
assert.equal(sys.cycle(1), true);
assert.equal(sys.activeItem(), 'bat');
sys.addItem('hatchet');
assert.equal(sharedGeoDisposed, 0, 'slot swap keeps shared GLB geometry');
assert.equal(sharedMatDisposed, 0, 'slot swap keeps shared GLB material');
assert.deepEqual(sys.strip().map((s) => s.item), ['skateboard', 'crowbar', 'hatchet']);
assert.equal(MAX_STRIP_SLOTS, 3);
sys.addItem('rope');
assert.equal(sys.strip().length, 3, 'strip capped at 3');
assert.equal(sys.activeItem(), 'rope', 'fourth pickup swaps active slot');

// Melee timing, damage, knockback request, hit stop and shake.
sys.resetRun();
player.x = 4.2; player.y = 0; player.h = Math.PI / 2;
meleeCalls.length = 0; sounds.length = 0;
assert.equal(sys.attack(), true);
assert.equal(sounds[0], 'swing');
sys.update(0.05);
assert.equal(meleeCalls.length, 0, 'no hit before hit time');
sys.update(0.10); // attackT 0.15 >= 0.14
assert.equal(meleeCalls.length, 1, 'hit fires at hit time');
const req = meleeCalls[0];
assert.equal(req.x, 4.2); assert.equal(req.y, 0); assert.equal(req.facing, Math.PI / 2);
assert.equal(req.item, 'skateboard');
assert.equal(req.damage, 22);
assert.equal(req.knockback, 4.2);
assert.ok(req.range >= 2 && req.arc > 0.5);
assert.equal(sys.isHitStopping(), true, 'hit stop on landed melee blow');
assert.ok(sys.trauma() > 0, 'shake trauma on hit');
assert.equal(sys.attack(), false, 'cannot attack during cooldown');
assert.equal(sys.isHitStopping(), true);
sys.update(0.01); // hit stop ticks on real dt; action timers paused
assert.equal(sys.isHitStopping(), true);
for (let i = 0; i < 20; i++) sys.update(0.05);
assert.equal(sys.isHitStopping(), false);
assert.equal(sys.attack(), true);
assert.equal(meleeCalls.length, 1);
sys.update(0.15);
assert.equal(meleeCalls.length, 2);

// Miss: no hit stop, no extra shake.
for (let i = 0; i < 30; i++) sys.update(0.05);
meleeRes = { hits: 0, kills: 0 };
const tr0 = sys.trauma();
assert.equal(sys.attack(), true);
sys.update(0.15);
assert.equal(sys.trauma(), tr0, 'miss adds no shake');
assert.equal(sys.isHitStopping(), false, 'miss gives no hit stop');

// Rifle: limited ammo, fire at range, tracer, empty click.
meleeRes = { hits: 1, kills: 1 };
sys.resetRun();
assert.equal(sys.addItem('rifle').ok, true);
assert.equal(sys.activeItem(), 'rifle');
assert.deepEqual(sys.activeAmmo(), { cur: 6, max: 6 });
for (let i = 0; i < 30; i++) sys.update(0.05);
gunCalls.length = 0; sounds.length = 0;
assert.equal(sys.attack(), true);
assert.equal(sounds[0], 'shot');
assert.deepEqual(sys.activeAmmo(), { cur: 5, max: 6 }, 'shot spends one round');
assert.equal(gunCalls.length, 0);
sys.update(0.03);
assert.equal(gunCalls.length, 1, 'rifle hits at shot timing');
const greq = gunCalls[0];
assert.equal(greq.damage, 55);
assert.ok(greq.range >= 30 && greq.arc > 0 && greq.arc < 0.6);
assert.equal(greq.maxTargets, 1, 'one target per rifle shot');
assert.equal(sys.isHitStopping(), true);
const tracer = scene.getObjectByName('rsw-tracer');
assert.ok(tracer && tracer.visible, 'tracer shown');
assert.ok(scene.getObjectByName('rsw-muzzle-flash').visible, 'muzzle flash shown');
for (let i = 0; i < 10; i++) sys.update(0.05);
assert.equal(tracer.visible, false, 'tracer hidden after shot');

let shots = 0;
for (let i = 0; i < 5; i++) {
  for (let k = 0; k < 30; k++) sys.update(0.05);
  if (sys.attack()) shots++;
  sys.update(0.05);
}
assert.equal(shots, 5, 'remaining five rounds fire');
assert.deepEqual(sys.activeAmmo(), { cur: 0, max: 6 });
for (let k = 0; k < 30; k++) sys.update(0.05);
const soundCount = sounds.length;
assert.equal(sys.attack(), false, 'empty rifle does not fire');
assert.equal(sounds[sounds.length - 1], 'empty');
assert.ok(sounds.length > soundCount - 1);

// Second rifle pickup merges rounds up to the magazine cap.
sys.dropAt('rifle', player.x + 0.5, player.y, { ammo: 3 });
sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 3, max: 6 }, 'rifle pickup adds ammo');
sys.dropAt('rifle', player.x + 0.5, player.y, { ammo: 6 });
sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 6, max: 6 }, 'ammo capped at magazine');

// Reload restores the magazine (R / mobile Reload call weapons.reload()).
assert.equal(sys.reload(), false, 'full rifle does not reload');
assert.equal(sys.attack(), true);
sys.update(0.05);
for (let k = 0; k < 30; k++) sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 5, max: 6 }, 'one round spent before reload');
assert.equal(sys.reload(), true, 'reload starts with a round missing');
assert.equal(sys.reload(), false, 'reload does not restart while active');
for (let k = 0; k < 40; k++) sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 6, max: 6 }, 'reload refills the magazine');

// Empty magazine reloads too.
for (let i = 0; i < 6; i++) {
  for (let k = 0; k < 30; k++) sys.update(0.05);
  assert.equal(sys.attack(), true, 'rifle shot ' + (i + 1));
  sys.update(0.05);
}
for (let k = 0; k < 30; k++) sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 0, max: 6 }, 'rifle emptied');
assert.equal(sys.reload(), true, 'empty rifle reloads');
for (let k = 0; k < 40; k++) sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 6, max: 6 }, 'empty reload refills the magazine');

// Switching weapons during a reload cancels it and leaves the new weapon usable.
assert.equal(sys.attack(), true);
sys.update(0.05);
for (let k = 0; k < 30; k++) sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 5, max: 6 }, 'round spent before reload switch');
assert.equal(sys.reload(), true, 'reload starts before switch');
assert.equal(sys.select(0), true, 'switch to skateboard during reload');
assert.equal(sys.activeItem(), 'skateboard');
for (let k = 0; k < 3; k++) sys.update(0.05);
assert.equal(sys.attack(), true, 'new weapon is not blocked by the cancelled reload');
for (let k = 0; k < 40; k++) sys.update(0.05);
assert.equal(sys.strip().find((s) => s.item === 'rifle').ammo, 5,
  'cancelled reload did not refill the rifle');

// Picking up a new item during a reload cancels it too.
assert.equal(sys.select(1), true, 'back to rifle');
for (let k = 0; k < 10; k++) sys.update(0.05);
assert.deepEqual(sys.activeAmmo(), { cur: 5, max: 6 });
assert.equal(sys.reload(), true, 'reload starts before pickup');
assert.equal(sys.addItem('hatchet').ok, true, 'pickup during reload');
assert.equal(sys.activeItem(), 'hatchet');
for (let k = 0; k < 40; k++) sys.update(0.05);
assert.equal(sys.strip().find((s) => s.item === 'rifle').ammo, 5,
  'pickup-cancelled reload did not refill the rifle');

// Fire-then-switch within hitTime still resolves the shot.
sys.resetRun();
assert.equal(sys.addItem('rifle').ok, true);
for (let k = 0; k < 10; k++) sys.update(0.05);
gunCalls.length = 0;
assert.equal(sys.attack(), true);
assert.deepEqual(sys.activeAmmo(), { cur: 5, max: 6 });
assert.equal(sys.select(0), true, 'switch immediately after firing');
assert.equal(gunCalls.length, 1, 'pending shot resolved before the switch');
assert.equal(gunCalls[0].item, 'rifle');
assert.equal(sys.activeItem(), 'skateboard');
assert.equal(sys.strip().find((s) => s.item === 'rifle').ammo, 5,
  'round spent on the resolved shot');

// Fire-then-pickup within hitTime also resolves the shot.
sys.resetRun();
assert.equal(sys.addItem('rifle').ok, true);
for (let k = 0; k < 10; k++) sys.update(0.05);
gunCalls.length = 0;
assert.equal(sys.attack(), true);
assert.equal(sys.addItem('bat').ok, true, 'pickup immediately after firing');
assert.equal(gunCalls.length, 1, 'pending shot resolved before the pickup swap');
assert.equal(gunCalls[0].item, 'rifle');
assert.equal(sys.activeItem(), 'bat');
assert.equal(sys.strip().find((s) => s.item === 'rifle').ammo, 5,
  'round spent on the resolved shot');

// Full-ammo pickup toast names the item, not always "Rifle".
sys.resetRun();
player.x = 0; player.y = 0;
assert.equal(sys.addItem('pistol').ok, true);
toasts.length = 0;
sys.dropAt('pistol', player.x + 0.5, player.y);
sys.update(0.05);
assert.equal(toasts[toasts.length - 1], 'Pistol ammo full.', 'pistol full-ammo toast');
assert.equal(sys.addItem('shotgun').ok, true);
toasts.length = 0;
sys.dropAt('shotgun', player.x + 0.5, player.y);
sys.update(0.05);
assert.equal(toasts[toasts.length - 1], 'Shotgun ammo full.', 'shotgun full-ammo toast');

// Camera shake after a landed hit.
sys.resetRun();
meleeRes = { hits: 1, kills: 0 };
assert.equal(sys.attack(), true);
sys.update(0.16);
assert.ok(sys.trauma() > 0);
const cam = new THREE.PerspectiveCamera();
cam.position.set(0, 2, 5);
const camX = cam.position.x;
sys.afterCamera(cam, 0.016);
assert.notEqual(cam.position.x, camX, 'trauma moves the camera');

sys.clearRun();
assert.equal(sys.pickupCount(), 0);
assert.equal(sys.activeItem(), 'skateboard');
assert.equal(sys.heldRoot().visible, false, 'held hidden outside play');
console.log('PASS weapon system: pickup, strip, swap, held stand-in/GLB, melee timing, rifle ammo');

// ---- 5. Night raid hurt, knockback, drop and slain report ------------------
const site = {
  id: 'test-lot', centre_m: [8, 8],
  polygon_m: [[0, 0], [16, 0], [16, 16], [0, 16]],
};
const fence = {
  index: 0, type: 'fence', hp: 80, maxHp: 80, tier: 1,
  footprint: { cx: 8, cy: 8, hw: 1, hd: 0.15 },
};
const raidScene = new THREE.Scene();
const drops = [];
const raid = createNightRaid({
  THREE, scene: raidScene,
  getPieces: () => [fence],
  footprintOf: (p) => p.footprint,
  getSite: () => site,
  getClaimedSiteId: () => site.id,
  onBanner: () => {},
  onActorDown: (d) => drops.push(d),
});
assert.equal(raid.start(1, { wave: 1, hitDamage: 1, interval: 2.5 }), true, 'raid starts');
assert.equal(raid.listActors().length, 1);
const actor0 = raid.listActors()[0];
assert.equal(actor0.maxHp, raiderMaxHp(1), 'raider hp from nights curve');
assert.equal(actor0.hp, actor0.maxHp);
const ad = Math.hypot(actor0.x, actor0.y) || 1;
let face = Math.atan2(actor0.x, actor0.y);
const miss = raid.hurtAt({ x: 0, y: 0, facing: face + Math.PI, range: 40, arc: 0.8, damage: 10, knockback: 4, maxTargets: 1 });
assert.equal(miss.hits, 0, 'outside the cone misses');
const hit1 = raid.hurtAt({ x: 0, y: 0, facing: face, range: 40, arc: 0.8, damage: 10, knockback: 4, maxTargets: 1 });
assert.equal(hit1.hits, 1);
assert.equal(hit1.kills, 0);
assert.equal(raid.listActors()[0].hp, actor0.maxHp - 10, 'damage lowers raider hp');
const p0 = raid.listActors()[0];
raid.update(0.05);
const p1 = raid.listActors()[0];
assert.ok(Math.hypot(p1.x - p0.x, p1.y - p0.y) > 0.01, 'knockback moves the raider');
face = Math.atan2(p1.x, p1.y);
const hit2 = raid.hurtAt({ x: 0, y: 0, facing: face, range: 40, arc: 1, damage: 999, knockback: 0, maxTargets: 1 });
assert.equal(hit2.kills, 1, 'lethal hit kills the raider');
assert.equal(raid.isActive(), false, 'raid ends when all raiders are down');
assert.equal(raid.group.children.length, 0, 'downed raider removed from scene');
assert.equal(drops.length, 1, 'raider dropped gear');
assert.equal(drops[0].index, 0);
assert.equal(raiderDropFor(drops[0].index).item, 'bat');
const report = raid.getReport();
assert.ok(report, 'slain report saved');
assert.equal(report.reason, 'slain');
assert.ok(report.lines.some((l) => l.includes('You drove the raiders off.')), 'slain report line');
console.log('PASS night raid hurt: raider hp, knockback, drop, slain report');

// ---- 6. Light vs heavy raider hits and wall collision ----------------------
function freshRaid(extra = {}) {
  const rs = new THREE.Scene();
  return createNightRaid({
    THREE, scene: rs,
    getPieces: () => [fence],
    footprintOf: (p) => p.footprint,
    getSite: () => site,
    getClaimedSiteId: () => site.id,
    onBanner: () => {},
    ...extra,
  });
}
function raidTrial(damage, knockback) {
  const r = freshRaid();
  assert.equal(r.start(1, { wave: 1, hitDamage: 1, interval: 2.5 }), true, 'trial raid starts');
  const a0 = r.listActors()[0];
  const res = r.hurtAt({ x: a0.x - 0.05, y: a0.y, facing: Math.PI / 2,
    range: 1, arc: 1, damage, knockback, maxTargets: 1 });
  assert.equal(res.hits, 1, 'trial hit lands');
  const before = r.listActors()[0];
  r.update(0.05);
  const after = r.listActors()[0];
  r.clear();
  return { res, moved: Math.hypot(after.x - before.x, after.y - before.y) };
}
const raidLight = raidTrial(10, 4);
const raidHeavy = raidTrial(34, 8);
assert.ok(raidLight.res.impact < raidHeavy.res.impact, 'heavy raider hit has more impact');
assert.ok(raidLight.res.knockback < raidHeavy.res.knockback, 'heavy raider push is stronger');
assert.ok(raidHeavy.moved > raidLight.moved * 2, 'heavy raider push moves the body farther');
assert.ok(raidHeavy.moved > 0.3, 'heavy raider push is visible');

let wallX = 0, wallMinY = 0, wallMaxY = 0, wallCalls = 0;
const wallRaid = freshRaid({
  collideBody: (x, y, r) => {
    wallCalls++;
    if (y > wallMinY && y < wallMaxY && x > wallX - r) return [wallX - r - x, 0, true];
    return [0, 0, false];
  },
});
assert.equal(wallRaid.start(1, { wave: 1, hitDamage: 1, interval: 2.5 }), true, 'wall raid starts');
const wallActor = wallRaid.listActors()[0];
wallX = wallActor.x + 0.9;
wallMinY = wallActor.y - 3;
wallMaxY = wallActor.y + 3;
const wallHit = wallRaid.hurtAt({ x: wallActor.x - 0.05, y: wallActor.y, facing: Math.PI / 2,
  range: 1, arc: 1, damage: 10, knockback: 12, maxTargets: 1 });
assert.equal(wallHit.hits, 1, 'wall trial hit lands');
let wallMaxX = wallActor.x;
for (let i = 0; i < 20; i++) {
  wallRaid.update(0.05);
  const tracked = wallRaid.listActors()[0];
  if (tracked && tracked.x > wallMaxX) wallMaxX = tracked.x;
}
const wallAfter = wallRaid.listActors()[0];
assert.ok(wallCalls > 0, 'raider asked the wall collider');
assert.ok(wallMaxX <= wallX - 0.45 + 0.02, 'raider never crossed the wall face');
assert.ok(wallAfter.x <= wallX - 0.45 + 0.02, 'raider stopped on the near side of the wall');
assert.ok(wallAfter.x < wallX, 'raider did not slide through the wall');
wallRaid.clear();
console.log('PASS raid hit weight: light ' + raidLight.res.impact.toFixed(2) + ' / '
  + raidLight.res.knockback.toFixed(2) + ' m/s, heavy ' + raidHeavy.res.impact.toFixed(2)
  + ' / ' + raidHeavy.res.knockback.toFixed(2) + ' m/s, wall stopped at '
  + wallAfter.x.toFixed(2) + ' < ' + wallX.toFixed(2));

// ---- 7. Weapon feedback grows from the returned hit impact ----------------
function weaponFeelTrial(item, impact) {
  const fs = new THREE.Scene();
  const fp = { x: 0, y: 0, h: 0 };
  const s = createWeaponSystem({
    THREE, scene: fs, dom: false,
    getPlayer: () => fp, getRig: () => null,
    onToast: () => {}, onSound: () => {},
    hitMelee: () => ({ hits: 1, kills: 0, impact, knockback: 1 }),
    hitGun: () => ({ hits: 1, kills: 0, impact, knockback: 1 }),
  });
  s.resetRun();
  s.addItem(item);
  s.update(0.2); // addItem starts a 0.12 s swap cooldown
  s.attack();
  s.update(0.25);
  return { hit: s.lastHit(), stopping: s.isHitStopping() };
}
const feelLight = weaponFeelTrial('knife', lightImpact);
const feelHeavy = weaponFeelTrial('bat', heavyImpact);
assert.equal(feelLight.stopping, true, 'light hit freezes the sim');
assert.equal(feelHeavy.stopping, true, 'heavy hit freezes the sim');
assert.ok(feelLight.hit.hitStop < feelHeavy.hit.hitStop, 'heavy hit stops longer');
assert.ok(feelLight.hit.trauma < feelHeavy.hit.trauma, 'heavy hit shakes more');
assert.ok(feelHeavy.hit.hitStop <= HIT_FEEL.maxHitStop, 'hit stop stays short');
assert.ok(feelHeavy.hit.trauma <= HIT_FEEL.maxTraumaAdd, 'one hit shake stays small');
console.log('PASS weapon feel: light ' + (feelLight.hit.hitStop * 1000).toFixed(1) + ' ms / '
  + feelLight.hit.trauma.toFixed(2) + ' trauma, heavy '
  + (feelHeavy.hit.hitStop * 1000).toFixed(1) + ' ms / '
  + feelHeavy.hit.trauma.toFixed(2) + ' trauma');

console.log('PASS weapons test');

// Rogersville: handheld weapons and tools (pickup, strip, held model, combat).
//
// Pure data + scene logic with injected THREE and callbacks. No imports and no
// top-level DOM or THREE access, so Node can import and test it directly.
// Every visual fails soft: when the GLB is not in models/ yet (or is broken),
// a small stand-in mesh sized from the spec is used instead.
//
// Skills used: game-feel (hit stop, trauma shake, swing timing, recoil),
// game-ui-ux (weapon strip, attack button, ammo count), level-design (loot
// spots along the route), performance-optimization (one held mesh at a time,
// no per-frame allocations, DOM updates only on change).

// ------------------------------------------------------------------ data ----

// All 12 handheld spec items (7 weapons + 5 tools) from models/specs/.
// dims = [W, D, H] exactly as each spec's "W × D × H (rest pose)" line
// (length runs along Z, front/nose at -Z); size = [x, y, z] for a box mesh.
// grip = spec grip point (x, y, z) in model space; the held pivot sits there.
export const WEAPON_DEFS = Object.freeze({
  skateboard: Object.freeze({
    id: 'skateboard', modelId: 'weapon-skateboard', label: 'Skateboard', short: 'Board',
    kind: 'melee', dims: [0.21, 0.80, 0.12], size: [0.21, 0.12, 0.80],
    grip: [0, 0.09, -0.10], colors: [0x8a9a84, 0xc05a32],
    damage: 22, range: 2.3, arc: 1.05, knockback: 4.2, maxTargets: 3,
    cooldown: 0.55, swingDur: 0.34, hitTime: 0.14, hitStop: 0.065, shake: 0.36,
    carryTilt: 0.45, hand: [0.30, 1.00, 0.32],
  }),
  crowbar: Object.freeze({
    id: 'crowbar', modelId: 'weapon-crowbar', label: 'Crowbar', short: 'Crowbar',
    kind: 'melee', dims: [0.10, 0.60, 0.04], size: [0.10, 0.04, 0.60],
    grip: [0, 0.03, 0.18], colors: [0x6e3320, 0x56606a],
    damage: 26, range: 2.4, arc: 0.95, knockback: 4.8, maxTargets: 3,
    cooldown: 0.58, swingDur: 0.36, hitTime: 0.16, hitStop: 0.075, shake: 0.4,
    carryTilt: 0.35, hand: [0.30, 1.00, 0.32],
  }),
  'hammer-claw': Object.freeze({
    id: 'hammer-claw', modelId: 'weapon-hammer-claw', label: 'Claw hammer', short: 'Hammer',
    kind: 'melee', dims: [0.15, 0.33, 0.05], size: [0.15, 0.05, 0.33],
    grip: [0, 0.025, 0.09], colors: [0x8b6e4e, 0x56606a],
    damage: 30, range: 2.3, arc: 0.9, knockback: 5.5, maxTargets: 3,
    cooldown: 0.68, swingDur: 0.42, hitTime: 0.20, hitStop: 0.09, shake: 0.46,
    carryTilt: 0.32, hand: [0.30, 1.00, 0.32],
  }),
  hatchet: Object.freeze({
    id: 'hatchet', modelId: 'weapon-hatchet', label: 'Hatchet', short: 'Hatchet',
    kind: 'melee', dims: [0.14, 0.45, 0.04], size: [0.14, 0.04, 0.45],
    grip: [0, 0.025, 0.02], colors: [0xb98854, 0x56606a],
    damage: 36, range: 2.2, arc: 0.9, knockback: 4.6, maxTargets: 3,
    cooldown: 0.70, swingDur: 0.42, hitTime: 0.20, hitStop: 0.09, shake: 0.48,
    carryTilt: 0.30, hand: [0.30, 1.00, 0.32],
  }),
  knife: Object.freeze({
    id: 'knife', modelId: 'weapon-kitchen-knife', label: 'Kitchen knife', short: 'Knife',
    kind: 'melee', dims: [0.045, 0.26, 0.02], size: [0.045, 0.02, 0.26],
    grip: [0, 0.012, 0.075], colors: [0x2e2e2c, 0xb4b2a6],
    damage: 16, range: 2.0, arc: 0.8, knockback: 2.0, maxTargets: 2,
    cooldown: 0.32, swingDur: 0.22, hitTime: 0.08, hitStop: 0.045, shake: 0.22,
    carryTilt: 0.25, hand: [0.30, 1.00, 0.32],
  }),
  bat: Object.freeze({
    id: 'bat', modelId: 'weapon-bat', label: 'Baseball bat', short: 'Bat',
    kind: 'melee', dims: [0.07, 0.78, 0.07], size: [0.07, 0.07, 0.78],
    grip: [0, 0.033, 0.22], colors: [0xb98854, 0x2e2e2c],
    damage: 34, range: 2.6, arc: 1.1, knockback: 6.0, maxTargets: 3,
    cooldown: 0.62, swingDur: 0.38, hitTime: 0.18, hitStop: 0.095, shake: 0.52,
    carryTilt: 0.42, hand: [0.30, 1.00, 0.32],
  }),
  rifle: Object.freeze({
    id: 'rifle', modelId: 'gun-rifle', label: 'Rifle', short: 'Rifle',
    kind: 'gun', dims: [0.05, 1.05, 0.16], size: [0.05, 0.16, 1.05],
    grip: [0, 0, 0], colors: [0x6b4630, 0x3b3f3d],
    glb: 'models/gun-rifle/gun-rifle.glb', lazy: true, attach: 'hand.R',
    damage: 55, range: 32, arc: 0.35, knockback: 3.0, maxTargets: 1,
    cooldown: 0.95, swingDur: 0.30, hitTime: 0.02, hitStop: 0.05, shake: 0.55,
    ammo: 6, mag: 6, pellets: 1, spread: 0.02, reloadDur: 1.85,
    shotSfx: 'shot', reloadSfx: 'reload',
    carryTilt: 0.12, hand: [0.26, 1.04, 0.30],
  }),
  pistol: Object.freeze({
    id: 'pistol', modelId: 'gun-pistol', label: 'Pistol', short: 'Pistol',
    kind: 'gun', dims: [0.04, 0.22, 0.14], size: [0.04, 0.14, 0.22],
    grip: [0, 0, 0], colors: [0x8b5a32, 0x3a4146],
    glb: 'models/gun-pistol/gun-pistol.glb', lazy: true, attach: 'hand.R',
    damage: 32, range: 18, arc: 0.42, knockback: 2.4, maxTargets: 1,
    cooldown: 0.28, swingDur: 0.18, hitTime: 0.02, hitStop: 0.035, shake: 0.32,
    ammo: 8, mag: 8, pellets: 1, spread: 0.04, reloadDur: 1.25,
    shotSfx: 'shot-pistol', reloadSfx: 'reload',
    carryTilt: 0.10, hand: [0.28, 1.02, 0.30],
  }),
  shotgun: Object.freeze({
    id: 'shotgun', modelId: 'gun-shotgun', label: 'Shotgun', short: 'Shotgun',
    kind: 'gun', dims: [0.06, 0.95, 0.16], size: [0.06, 0.16, 0.95],
    grip: [0, 0, 0], colors: [0x8b5a32, 0x3a4146],
    glb: 'models/gun-shotgun/gun-shotgun.glb', lazy: true, attach: 'hand.R',
    damage: 42, range: 14, arc: 0.55, knockback: 5.2, maxTargets: 3,
    cooldown: 0.85, swingDur: 0.28, hitTime: 0.02, hitStop: 0.06, shake: 0.62,
    ammo: 5, mag: 5, pellets: 6, spread: 0.12, reloadDur: 1.55,
    shotSfx: 'shot-shotgun', reloadSfx: 'reload',
    carryTilt: 0.14, hand: [0.26, 1.04, 0.30],
  }),
  wrench: Object.freeze({
    id: 'wrench', modelId: 'tool-wrench-adjustable', label: 'Adjustable wrench', short: 'Wrench',
    kind: 'melee', tool: true, dims: [0.07, 0.20, 0.02], size: [0.07, 0.02, 0.20],
    grip: [0, 0.012, 0.04], colors: [0x8c949c, 0x56606a],
    damage: 14, range: 2.0, arc: 0.85, knockback: 3.0, maxTargets: 2,
    cooldown: 0.52, swingDur: 0.32, hitTime: 0.14, hitStop: 0.05, shake: 0.26,
    carryTilt: 0.28, hand: [0.30, 1.00, 0.32],
  }),
  flashlight: Object.freeze({
    id: 'flashlight', modelId: 'tool-flashlight', label: 'Flashlight', short: 'Light',
    kind: 'melee', tool: true, dims: [0.05, 0.15, 0.05], size: [0.05, 0.05, 0.15],
    grip: [0, 0.025, 0.03], colors: [0x5a5e3c, 0xd6c3a3],
    damage: 10, range: 1.9, arc: 0.8, knockback: 2.0, maxTargets: 2,
    cooldown: 0.45, swingDur: 0.28, hitTime: 0.12, hitStop: 0.04, shake: 0.21,
    carryTilt: 0.2, hand: [0.30, 1.00, 0.32],
  }),
  'multi-tool': Object.freeze({
    id: 'multi-tool', modelId: 'tool-multi-tool', label: 'Multi-tool', short: 'Tool',
    kind: 'melee', tool: true, dims: [0.04, 0.11, 0.024], size: [0.04, 0.024, 0.11],
    grip: [0, 0.012, 0.02], colors: [0x2e2e2c, 0x8c949c],
    damage: 12, range: 1.8, arc: 0.75, knockback: 1.5, maxTargets: 2,
    cooldown: 0.40, swingDur: 0.26, hitTime: 0.10, hitStop: 0.035, shake: 0.19,
    carryTilt: 0.2, hand: [0.30, 1.00, 0.32],
  }),
  'duct-tape': Object.freeze({
    id: 'duct-tape', modelId: 'tool-duct-tape', label: 'Duct tape', short: 'Tape',
    kind: 'melee', tool: true, dims: [0.11, 0.11, 0.055], size: [0.11, 0.055, 0.11],
    grip: [0, 0.03, -0.045], colors: [0x7c8480, 0x3b3f3d],
    damage: 8, range: 1.8, arc: 0.7, knockback: 1.2, maxTargets: 1,
    cooldown: 0.50, swingDur: 0.30, hitTime: 0.12, hitStop: 0.03, shake: 0.16,
    carryTilt: 0.15, hand: [0.30, 1.00, 0.32],
  }),
  rope: Object.freeze({
    id: 'rope', modelId: 'tool-rope-coiled', label: 'Coiled rope', short: 'Rope',
    kind: 'melee', tool: true, dims: [0.22, 0.22, 0.07], size: [0.22, 0.07, 0.22],
    grip: [0, 0.04, 0], colors: [0xb59e78, 0x8b7452],
    damage: 7, range: 1.8, arc: 0.65, knockback: 1.0, maxTargets: 1,
    cooldown: 0.50, swingDur: 0.30, hitTime: 0.12, hitStop: 0.03, shake: 0.16,
    carryTilt: 0.15, hand: [0.30, 1.00, 0.32],
  }),
});

export const DEFAULT_ITEM = 'skateboard';
export const MAX_STRIP_SLOTS = 3;
export const PICKUP_RADIUS_M = 2.0;
export const FIREARM_IDS = Object.freeze(['pistol', 'shotgun', 'rifle']);
export const FIREARM_MODEL_IDS = Object.freeze(['gun-pistol', 'gun-shotgun', 'gun-rifle']);

// Attach a held firearm to the 19-bone hand.R. Grip is already at the GLB
// origin and the barrel points -Z, so the local pose stays identity.
export function attachFirearmToHandR(firearmRoot, handBone) {
  if (!firearmRoot || !handBone || typeof handBone.add !== 'function') return false;
  try {
    if (firearmRoot.parent && firearmRoot.parent !== handBone) {
      firearmRoot.parent.remove(firearmRoot);
    }
    handBone.add(firearmRoot);
    if (firearmRoot.position && typeof firearmRoot.position.set === 'function') {
      firearmRoot.position.set(0, 0, 0);
    }
    if (firearmRoot.rotation && typeof firearmRoot.rotation.set === 'function') {
      firearmRoot.rotation.set(0, 0, 0);
    }
    return true;
  } catch (e) {
    return false;
  }
}

const HAND_R_NAMES = Object.freeze(['hand.R', 'handR', 'Hand.R', 'HandR']);
export function findHandR(rig) {
  if (!rig) return null;
  const roots = [rig.rider, rig.riderClone, rig.lean, rig.root, rig.armature, rig];
  for (const root of roots) {
    if (!root) continue;
    if (HAND_R_NAMES.includes(root.name)) return root;
    if (typeof root.getObjectByName === 'function') {
      for (const name of HAND_R_NAMES) {
        const bone = root.getObjectByName(name);
        if (bone) return bone;
      }
    }
  }
  return null;
}

// Game-feel numbers: a hit is sized by the fraction of the target's HP it takes
// (light tool swipe ~0.8, heavy bat/bullet ~1.1-1.35). F4a retuned only the
// feel numbers for a 390x844 phone: melee hit stop now 30-95 ms (cap 110 ms),
// trauma <= 0.72 added per hit; gun numbers are unchanged. Knockback scales in m/s.
export const HIT_FEEL = Object.freeze({
  minImpact: 0.70,
  maxImpact: 1.35,
  impactBase: 0.70,
  impactScale: 0.60,
  maxHitStop: 0.11,
  maxTraumaAdd: 0.72,
  bodyRadiusM: 0.45,
  bodyStepM: 0.18,
  maxBodySubsteps: 16,
});

export function hitImpact(damage, maxHp) {
  const d = Math.max(0, Number(damage) || 0);
  const hp = Math.max(1, Number(maxHp) || 1);
  const frac = Math.max(0, Math.min(1.5, d / hp));
  return Math.max(HIT_FEEL.minImpact,
    Math.min(HIT_FEEL.maxImpact, HIT_FEEL.impactBase + HIT_FEEL.impactScale * frac));
}

// Move a body in small steps and resolve every step against the game's collider
// callback [dx, dy, hit]. A wall removes only the velocity into the wall, so the
// body can slide along it but never pass through it.
export function moveBodyWithCollision(body, dx, dy, radius, collide) {
  if (!body) return { hit: false, x: 0, y: 0 };
  const mx = Number(dx) || 0, my = Number(dy) || 0;
  const dist = Math.hypot(mx, my);
  if (!(dist > 1e-6)) return { hit: false, x: 0, y: 0 };
  const r = Number.isFinite(Number(radius)) && Number(radius) > 0
    ? Number(radius) : HIT_FEEL.bodyRadiusM;
  const steps = Math.max(1, Math.min(HIT_FEEL.maxBodySubsteps,
    Math.ceil(dist / HIT_FEEL.bodyStepM)));
  let hit = false, pushX = 0, pushY = 0;
  for (let i = 0; i < steps; i++) {
    body.x = (Number(body.x) || 0) + mx / steps;
    body.y = (Number(body.y) || 0) + my / steps;
    if (typeof collide !== 'function') continue;
    let res = null;
    try { res = collide(body.x, body.y, r); } catch (e) { res = null; }
    if (!Array.isArray(res)) continue;
    const px = Number(res[0]) || 0, py = Number(res[1]) || 0;
    if (!res[2] || Math.hypot(px, py) <= 1e-9) continue;
    body.x += px;
    body.y += py;
    pushX += px;
    pushY += py;
    hit = true;
    const nl = Math.hypot(px, py);
    if (nl > 1e-9) {
      const nx = px / nl, ny = py / nl;
      const kvx = Number(body.kvx) || 0, kvy = Number(body.kvy) || 0;
      const vn = kvx * nx + kvy * ny;
      if (vn < 0) {
        body.kvx = kvx - nx * vn;
        body.kvy = kvy - ny * vn;
      }
    }
  }
  return { hit, x: pushX, y: pushY };
}

// Raider drops cycle by actor index: bat, flashlight, rifle (3 rounds).
export const RAIDER_DROPS = Object.freeze([
  Object.freeze({ item: 'bat' }),
  Object.freeze({ item: 'flashlight' }),
  Object.freeze({ item: 'rifle', ammo: 3 }),
]);

export function raiderDropFor(index) {
  const i = Math.abs(Math.round(Number(index) || 0)) % RAIDER_DROPS.length;
  return RAIDER_DROPS[i];
}

// Nights 1-10 enemy health curve. Readable hits-to-kill with the table above:
// bat (34) drops a Hollow in 1 hit early and 2 late; raider 2-3 hits; rifle
// (55) one-shots Hollow through night 7 and two-shots a raider any night.
export function hollowMaxHp(day) {
  const d = Math.min(10, Math.max(1, Math.round(Number(day) || 1)));
  return 26 + d * 4;
}

export function raiderMaxHp(day) {
  const d = Math.min(10, Math.max(1, Math.round(Number(day) || 1)));
  return 45 + d * 5;
}

// Weapons found as loot in buildings along the route (tools + melee first,
// rifle later so the first pickups are readable).
export const LOOT_ITEM_ORDER = Object.freeze([
  'crowbar', 'wrench', 'bat', 'flashlight', 'hammer-claw', 'knife',
  'multi-tool', 'hatchet', 'duct-tape', 'rope', 'pistol', 'shotgun', 'rifle',
]);

function num(v) { const n = Number(v); return Number.isFinite(n) ? n : null; }

// Deterministic loot spots on the route (level-design: loot on the way, not
// hidden). Places come from lootDirector.listPlaces() or loot_places; roofs
// and locked places are skipped so a pickup is always reachable on foot.
// Falls back to a line from `from` to `to` when the planner has no places.
export function pickLootSpots(places, options = {}) {
  const count = Math.max(1, Math.min(12, Math.round(Number(options.count) || 6)));
  const spawn = options.spawn || null;
  const sx = spawn ? num(spawn.x) : null;
  const sy = spawn ? num(spawn.y) : null;
  const day = Math.max(1, Math.round(Number(options.day) || 1));
  const clean = [];
  for (const p of Array.isArray(places) ? places : []) {
    if (!p || typeof p !== 'object') continue;
    const x = num(p.x), y = num(p.y);
    if (x === null || y === null) continue;
    if (p.access === 'roof') continue;
    if (p.locked) continue;
    clean.push({ id: p.id != null ? String(p.id) : '', x, y, kind: p.kind || '' });
  }
  const spots = [];
  const from = Array.isArray(options.from) ? options.from : [sx !== null ? sx : 1500, sy !== null ? sy : -2420];
  const to = Array.isArray(options.to) ? options.to : [2280, -2665];
  const ax = num(from[0]), ay = num(from[1]), bx = num(to[0]), by = num(to[1]);
  const corridor = Number.isFinite(Number(options.corridor)) && Number(options.corridor) > 0
    ? Number(options.corridor) : 240;
  if (clean.length) {
    // Prefer places near the spawn-to-strip route corridor, then spread the
    // picks along the route so weapons show up on the way, not in far corners.
    let pool = clean;
    let dxr = 0, dyr = 0, lenR = 1;
    if (ax !== null && ay !== null && bx !== null && by !== null) {
      dxr = bx - ax; dyr = by - ay;
      lenR = Math.hypot(dxr, dyr) || 1;
      const l2 = dxr * dxr + dyr * dyr || 1;
      const onRoute = clean.filter((p) => {
        const t = Math.max(0, Math.min(1, ((p.x - ax) * dxr + (p.y - ay) * dyr) / l2));
        return Math.hypot(p.x - (ax + dxr * t), p.y - (ay + dyr * t)) <= corridor;
      });
      if (onRoute.length >= Math.min(count, clean.length)) pool = onRoute;
    }
    const anchorX = ax !== null ? ax : (sx !== null ? sx : 0);
    const anchorY = ay !== null ? ay : (sy !== null ? sy : 0);
    const along = (p) => ((p.x - anchorX) * dxr + (p.y - anchorY) * dyr) / lenR;
    pool = pool.slice().sort((a, b) => {
      const ta = along(a), tb = along(b);
      if (ta !== tb) return ta - tb;
      const da = Math.hypot(a.x - anchorX, a.y - anchorY);
      const db = Math.hypot(b.x - anchorX, b.y - anchorY);
      if (da !== db) return da - db;
      return a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
    });
    const n = pool.length;
    const m = Math.min(count, n);
    const used = new Set();
    for (let i = 0; i < m; i++) {
      let idx = Math.floor(((i + 0.5) * n) / m);
      if (idx >= n) idx = n - 1;
      while (used.has(idx) && idx < n - 1) idx++;
      while (used.has(idx) && idx > 0) idx--;
      if (used.has(idx)) continue;
      used.add(idx);
      const p = pool[idx];
      spots.push({
        item: LOOT_ITEM_ORDER[(i + day - 1) % LOOT_ITEM_ORDER.length],
        x: p.x, y: p.y, placeId: p.id,
      });
    }
    if (spots.length) return spots;
  }
  // Fallback route line: spawn/strip endpoints, alternating sides, 8 m off.
  if (ax === null || ay === null || bx === null || by === null) return spots;
  const dx = bx - ax, dy = by - ay;
  const len = Math.hypot(dx, dy) || 1;
  const ux = dx / len, uy = dy / len;
  const n = Math.max(1, count);
  for (let i = 0; i < n; i++) {
    const t = (i + 1) / (n + 1);
    const side = (i % 2 === 0 ? 1 : -1) * 8;
    spots.push({
      item: LOOT_ITEM_ORDER[(i + day - 1) % LOOT_ITEM_ORDER.length],
      x: Number((ax + ux * len * t - uy * side).toFixed(2)),
      y: Number((ay + uy * len * t + ux * side).toFixed(2)),
      placeId: '',
    });
  }
  return spots;
}

// ------------------------------------------------------------ scene system --

export function createWeaponSystem(opts = {}) {
  const THREE = opts.THREE;
  if (!THREE || !opts.scene) throw new Error('createWeaponSystem needs {THREE, scene}');
  const scene = opts.scene;
  const modelPack = opts.modelPack || null;
  const getPlayer = typeof opts.getPlayer === 'function' ? opts.getPlayer : () => null;
  const getRig = typeof opts.getRig === 'function' ? opts.getRig : () => null;
  const isActive = typeof opts.isActive === 'function' ? opts.isActive : () => true;
  const groundAt = (x, y) => {
    try {
      if (typeof opts.groundHeight !== 'function') return 0;
      const z = opts.groundHeight(x, y);
      return Number.isFinite(z) ? z : 0;
    } catch (e) { return 0; }
  };
  const say = (text, secs) => {
    try { if (typeof opts.onToast === 'function') opts.onToast(String(text), secs || 2); } catch (e) {}
  };
  const sfx = (kind) => {
    try { if (typeof opts.onSound === 'function') opts.onSound(kind); } catch (e) {}
  };

  let strip = [{ item: DEFAULT_ITEM, ammo: 0 }];
  let activeIndex = 0;
  let cooldown = 0;
  let attackT = -1;
  let attackHitDone = false;
  let attackItemId = null;
  let attackKind = 'swing';
  let reloadT = 0;
  let hitStopT = 0;
  let trauma = 0;
  let lastHit = null;
  let time = 0;
  let tracerT = 0;
  let flashT = 0;

  const pickups = [];
  const pickupsGroup = new THREE.Group();
  pickupsGroup.name = 'weapon-pickups';
  scene.add(pickupsGroup);

  // Shared pickup markers: one geometry/material pair, never disposed per drop.
  const markerMat = new THREE.MeshBasicMaterial({ color: 0xffcf87, transparent: true, opacity: 0.9 });
  const markerRingGeo = new THREE.TorusGeometry(0.42, 0.035, 6, 18);
  const markerDiamondGeo = new THREE.OctahedronGeometry(0.07, 0);

  let heldRoot = null;
  let heldItem = null;
  let heldVisualKind = null;

  let tracer = null;
  let flash = null;
  // F4a swing arc cue: one short cream arc line in front of the player.
  let swingArc = null;
  let swingArcState = { visible: false, t01: 0, fade: 0 };
  const ARC_POINTS = 12;

  // ---- visuals (soft-fail GLB clone, else spec-sized stand-in) ----
  function templateFor(def) {
    if (!def || !def.modelId || !modelPack || typeof modelPack.peek !== 'function') return null;
    try { return modelPack.peek(def.modelId) || null; } catch (e) { return null; }
  }

  const firearmLoads = new Set();
  function requestFirearmModel(def) {
    if (!def || !def.lazy || !def.modelId || !modelPack) return;
    if (typeof modelPack.peek === 'function') {
      try { if (modelPack.peek(def.modelId)) return; } catch (e) { /* optional */ }
    }
    if (firearmLoads.has(def.modelId)) return;
    firearmLoads.add(def.modelId);
    const load = typeof modelPack.ensure === 'function'
      ? modelPack.ensure([def.modelId])
      : (typeof modelPack.load === 'function' ? modelPack.load(def.modelId) : null);
    if (!load || typeof load.then !== 'function') return;
    load.then(() => {
      firearmLoads.delete(def.modelId);
      if (heldItem === def.id) {
        heldItem = null;
        try { updateHeld(); } catch (e) { /* optional */ }
      }
    }).catch(() => { firearmLoads.delete(def.modelId); });
  }

  function makeStandIn(def) {
    const g = new THREE.Group();
    const [w, h, d] = def.size;
    const primary = new THREE.MeshLambertMaterial({ color: def.colors[0] });
    const accent = new THREE.MeshLambertMaterial({ color: def.colors[1] || def.colors[0] });
    const addBox = (sx, sy, sz, x, y, z, mat) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
      m.position.set(x, y, z);
      m.castShadow = true;
      m.receiveShadow = true;
      g.add(m);
      return m;
    };
    if (def.id === 'duct-tape' || def.id === 'rope') {
      const radius = Math.max(w, d) * 0.45;
      const m = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, h, 10), primary);
      m.position.y = h / 2;
      m.castShadow = true;
      m.receiveShadow = true;
      g.add(m);
      addBox(Math.max(0.02, w * 0.2), Math.max(0.01, h * 0.2), Math.max(0.02, d * 0.9),
        0, h * 0.55, 0, accent);
    } else if (def.kind === 'gun') {
      addBox(Math.max(0.03, w * 0.8), Math.max(0.05, h * 0.5), d * 0.30,
        0, h * 0.42, d * 0.30, primary);
      addBox(Math.max(0.02, w * 0.55), Math.max(0.03, h * 0.22), d * 0.62,
        0, h * 0.5, -d * 0.18, accent);
      addBox(Math.max(0.02, w * 0.5), Math.max(0.02, h * 0.16), d * 0.22,
        0, h * 0.82, 0.02 * d, accent);
    } else {
      const thick = Math.max(0.022, Math.min(w, h) * 0.9);
      const len = Math.max(0.1, d * 0.82);
      addBox(thick, thick, len, 0, h / 2, 0, primary);
      const headLen = Math.max(0.04, Math.min(d * 0.3, 0.14));
      const headW = Math.max(w * 0.75, thick * 1.3);
      const headH = Math.max(h * 0.8, thick * 0.9);
      addBox(headW, headH, headLen, 0, h / 2, -d / 2 + headLen / 2, accent);
    }
    g.name = 'stand-in-' + def.id;
    g.userData.rswStandIn = true;
    return g;
  }

  function disposeVisual(obj) {
    if (!obj) return;
    if (obj.userData && obj.userData.rswSharedModel) return;
    obj.traverse((o) => {
      if (!o || !o.isMesh) return;
      if (o.geometry) { try { o.geometry.dispose(); } catch (e) {} }
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) { if (m && typeof m.dispose === 'function') { try { m.dispose(); } catch (e) {} } }
    });
  }

  function buildItemVisual(def) {
    const tpl = templateFor(def);
    if (tpl) {
      const g = new THREE.Group();
      const inst = tpl.clone ? tpl.clone(true) : tpl;
      inst.traverse((o) => {
        if (o && o.isMesh) { o.castShadow = true; o.receiveShadow = true; }
        if (o && o.userData) o.userData.rswSharedGeometry = true;
      });
      g.add(inst);
      g.name = 'glb-' + def.id;
      g.userData.rswSharedModel = true;
      return { group: g, kind: 'glb' };
    }
    return { group: makeStandIn(def), kind: 'stand-in' };
  }

  function activeDef() {
    const slot = strip[activeIndex];
    return slot ? WEAPON_DEFS[slot.item] || null : null;
  }

  function activeAmmo() {
    const slot = strip[activeIndex];
    const def = activeDef();
    if (!slot || !def || def.kind !== 'gun') return null;
    return {
      cur: Math.max(0, Math.round(Number(slot.ammo) || 0)),
      max: def.ammo,
      reserve: Math.max(0, Math.round(Number(slot.reserve) || 0)),
    };
  }

  // F5: add (or remove with a negative n) reserve rounds for the active gun,
  // or the first gun in the strip when a melee tool is in hand.
  function addReserve(rounds) {
    const n = Math.round(Number(rounds) || 0);
    if (!n) return { ok: false, reason: 'zero', added: 0 };
    let slot = strip[activeIndex];
    if (!slot || (WEAPON_DEFS[slot.item] || {}).kind !== 'gun') {
      slot = strip.find((s) => (WEAPON_DEFS[s.item] || {}).kind === 'gun') || null;
    }
    if (!slot) return { ok: false, reason: 'no-gun', added: 0 };
    const cur = Math.max(0, Math.round(Number(slot.reserve) || 0));
    const next = Math.max(0, cur + n);
    slot.reserve = next;
    markDomDirty();
    return { ok: next !== cur, item: slot.item, added: next - cur, reserve: next };
  }

  function rebuildHeld() {
    if (!heldRoot) return;
    while (heldRoot.children.length) {
      const c = heldRoot.children[heldRoot.children.length - 1];
      heldRoot.remove(c);
      disposeVisual(c);
    }
    const def = activeDef();
    if (!def) { heldItem = null; heldVisualKind = null; return; }
    requestFirearmModel(def);
    const vis = buildItemVisual(def);
    const gripHolder = new THREE.Group();
    const grip = def.grip || [0, 0, 0];
    gripHolder.position.set(-grip[0], -grip[1], -grip[2]);
    gripHolder.add(vis.group);
    heldRoot.add(gripHolder);
    heldItem = def.id;
    heldVisualKind = vis.kind;
  }

  function updateHeld() {
    if (!heldRoot) {
      heldRoot = new THREE.Group();
      heldRoot.name = 'rsw-held-item';
      heldRoot.rotation.order = 'YXZ';
    }
    const rig = getRig();
    const handR = findHandR(rig);
    const rider = rig && (rig.rider || rig.lean || rig.root);
    const attachTo = handR || rider;
    if (attachTo && heldRoot.parent !== attachTo) {
      if (heldRoot.parent) heldRoot.parent.remove(heldRoot);
      attachTo.add(heldRoot);
    }
    const def = activeDef();
    if (!def || !isActive()) {
      heldRoot.visible = false;
      return;
    }
    if (heldItem !== def.id || !heldRoot.children.length) rebuildHeld();
    heldRoot.visible = true;
    const hand = def.hand || [0.30, 1.00, 0.32];
    let px = hand[0], py = hand[1], pz = hand[2];
    let yaw = -Math.PI / 2;
    let tilt = def.carryTilt != null ? def.carryTilt : 0.3;
    let pitch = 0;
    if (attackT >= 0) {
      const dur = Math.max(0.05, def.swingDur || 0.34);
      const p = Math.max(0, Math.min(1, attackT / dur));
      const hitP = Math.max(0.05, Math.min(0.9, (def.hitTime || 0.12) / dur));
      if (attackKind === 'shot') {
        const r = Math.sin(Math.min(1, p * 1.8) * Math.PI * 0.5) * (1 - p * 0.6);
        pitch = -0.12 * r;
        tilt += 0.05 * r;
        py += 0.015 * r;
        pz -= 0.02 * r;
      } else if (p < hitP) {
        const w = p / hitP;
        const s = w * w * (3 - 2 * w);
        yaw += -0.6 * s;
        tilt += -0.2 * s;
        pitch += -0.15 * s;
      } else {
        const w = (p - hitP) / Math.max(0.08, 1 - hitP);
        const s = w * w * (3 - 2 * w);
        yaw += -0.6 + 2.05 * s;
        tilt += -0.2 + 0.25 * s;
        pitch += -0.15 + 0.3 * s;
      }
    }
    if (handR) {
      heldRoot.position.set(0, 0, 0);
      heldRoot.rotation.set(pitch, 0, 0);
    } else {
      heldRoot.position.set(px, py, pz);
      heldRoot.rotation.y = yaw;
      heldRoot.rotation.z = tilt;
      heldRoot.rotation.x = pitch;
    }
  }

  // ---- pickup markers ----
  function makePickup(item, x, y, ammo) {
    const def = WEAPON_DEFS[item];
    if (!def) return null;
    const root = new THREE.Group();
    root.name = 'weapon-pickup-' + item;
    requestFirearmModel(def);
    const vis = buildItemVisual(def);
    vis.group.rotation.y = 0.9;
    root.add(vis.group);
    const ring = new THREE.Mesh(markerRingGeo, markerMat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.03;
    root.add(ring);
    const diamond = new THREE.Mesh(markerDiamondGeo, markerMat);
    diamond.position.y = 0.55;
    diamond.rotation.y = 0.6;
    root.add(diamond);
    const gz = groundAt(x, y);
    root.position.set(x, gz + 0.04, -y);
    pickupsGroup.add(root);
    pickupsGroup.visible = true;
    const p = {
      item, x, y, ammo,
      group: root, diamond, visualKind: vis.kind,
      phase: (pickups.length * 1.37) % (Math.PI * 2),
    };
    pickups.push(p);
    return p;
  }

  function removePickupAt(index) {
    const p = pickups[index];
    if (!p) return;
    pickupsGroup.remove(p.group);
    // Markers are shared; only the item visual is per-pickup.
    for (const child of p.group.children.slice()) {
      if (child === p.diamond) continue;
      if (child.geometry === markerRingGeo) continue;
      p.group.remove(child);
      disposeVisual(child);
    }
    pickups.splice(index, 1);
  }

  function clearPickups() {
    for (let i = pickups.length - 1; i >= 0; i--) removePickupAt(i);
    pickups.length = 0;
  }

  // ---- strip ----
  function markDomDirty() { domDirty = true; }

  function select(index) {
    const i = Math.round(Number(index));
    if (!Number.isFinite(i) || i < 0 || i >= strip.length) return false;
    if (i === activeIndex) return true;
    activeIndex = i;
    attackT = -1;
    attackHitDone = false;
    hitStopT = 0;
    cooldown = Math.max(cooldown, 0.12);
    markDomDirty();
    updateHeld();
    return true;
  }

  function cycle(dir = 1) {
    if (strip.length <= 1) return false;
    const d = (Number(dir) || 1) < 0 ? -1 : 1;
    return select((activeIndex + d + strip.length) % strip.length);
  }

  function addItem(item, o = {}) {
    const def = WEAPON_DEFS[item];
    if (!def) return { ok: false, reason: 'unknown' };
    requestFirearmModel(def);
    const existing = strip.findIndex((s) => s.item === item);
    if (existing >= 0) {
      if (def.kind === 'gun') {
        // F5: ammo pickups go to the reserve; the magazine is not refilled by a pickup.
        const add = Math.max(0, Math.round(Number(o.ammo != null ? o.ammo : def.ammo) || 0));
        const cur = Math.max(0, Math.round(Number(strip[existing].ammo) || 0));
        const res0 = Math.max(0, Math.round(Number(strip[existing].reserve) || 0));
        strip[existing].reserve = res0 + add;
        markDomDirty();
        if (add > 0) say('Picked up rounds: +' + add + ' reserve (' + strip[existing].reserve + ').');
        return { ok: add > 0, slot: existing, merged: true, ammo: cur, reserve: strip[existing].reserve };
      }
      say('Already carrying ' + def.label + '.');
      return { ok: false, reason: 'have', slot: existing };
    }
    const slot = { item, ammo: 0, reserve: 0 };
    if (def.kind === 'gun') {
      const a = o.ammo != null ? Number(o.ammo) : def.ammo;
      slot.ammo = Math.max(0, Math.min(def.ammo, Math.round(Number.isFinite(a) ? a : def.ammo)));
      slot.reserve = Math.max(0, Math.round(Number(o.reserve) || 0));
    }
    let replaced = null;
    if (strip.length < MAX_STRIP_SLOTS) {
      strip.push(slot);
      activeIndex = strip.length - 1;
    } else {
      replaced = strip[activeIndex] ? strip[activeIndex].item : null;
      strip[activeIndex] = slot;
    }
    attackT = -1;
    attackHitDone = false;
    hitStopT = 0;
    cooldown = Math.max(cooldown, 0.12);
    markDomDirty();
    updateHeld();
    say(replaced ? ('Swapped ' + WEAPON_DEFS[replaced].label + ' for ' + def.label + '.')
                 : ('Picked up ' + def.label + (def.kind === 'gun' ? ' (' + slot.ammo + ' rounds)' : '') + '.'));
    return { ok: true, slot: strip.indexOf(slot), replaced };
  }

  function dropAt(item, x, y, o = {}) {
    const def = WEAPON_DEFS[item];
    if (!def) return null;
    const px = num(x), py = num(y);
    if (px === null || py === null) return null;
    let ammo = 0;
    if (def.kind === 'gun') {
      const a = o && o.ammo != null ? Number(o.ammo) : def.ammo;
      ammo = Math.max(0, Math.min(def.ammo, Math.round(Number.isFinite(a) ? a : def.ammo)));
    }
    return makePickup(item, px, py, ammo);
  }

  function spawnLoot(places, o = {}) {
    const spots = pickLootSpots(places, {
      spawn: o.spawn || opts.spawn || null,
      from: o.from, to: o.to,
      count: o.count, day: o.day,
    });
    for (const s of spots) makePickup(s.item, s.x, s.y, 0);
    return spots;
  }

  // ---- combat ----
  function ensureFx() {
    if (tracer) return;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3));
    const mat = new THREE.LineBasicMaterial({ color: 0xffe6a8, transparent: true, opacity: 0.85 });
    tracer = new THREE.Line(geo, mat);
    tracer.name = 'rsw-tracer';
    tracer.frustumCulled = false;
    tracer.visible = false;
    scene.add(tracer);
    const fgeo = new THREE.SphereGeometry(0.09, 6, 4);
    const fmat = new THREE.MeshBasicMaterial({ color: 0xffcf87 });
    flash = new THREE.Mesh(fgeo, fmat);
    flash.name = 'rsw-muzzle-flash';
    flash.visible = false;
    scene.add(flash);
  }

  function ensureArc() {
    if (swingArc) return;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(ARC_POINTS * 3), 3));
    const mat = new THREE.LineBasicMaterial({ color: 0xede3cc, transparent: true, opacity: 0.8 });
    swingArc = new THREE.Line(geo, mat);
    swingArc.name = 'rsw-swing-arc';
    swingArc.frustumCulled = false;
    swingArc.visible = false;
    scene.add(swingArc);
  }

  // Short eased swing arc: progress 0..1 over the hit frame and a short tail.
  function swingArcCue(t, dur, hitTime) {
    const d = Math.max(0.05, Number(dur) || 0.3);
    const h = Math.max(0, Number(hitTime) || 0);
    const tt = Number(t);
    if (!(tt >= 0)) return { visible: false, t01: 0, fade: 0 };
    const end = Math.min(d, h + 0.14);
    if (tt > end) return { visible: false, t01: 1, fade: 0 };
    const t01 = Math.max(0, Math.min(1, tt / d));
    const fade = Math.max(0, 1 - Math.max(0, tt - h) / Math.max(0.04, end - h));
    return { visible: true, t01, fade };
  }

  function updateSwingArc() {
    const def = attackItemId ? WEAPON_DEFS[attackItemId] : null;
    const pl = getPlayer();
    const active = attackT >= 0 && attackKind === 'swing' && def && def.kind !== 'gun';
    const cue = active ? swingArcCue(attackT, def.swingDur, def.hitTime) : { visible: false, t01: 1, fade: 0 };
    swingArcState = cue;
    if (!cue.visible || !pl || !Number.isFinite(Number(pl.x))) {
      if (swingArc && swingArc.visible) swingArc.visible = false;
      return;
    }
    ensureArc();
    const half = Math.max(0.1, Number(def.arc) || 0.9);
    const r = Math.max(0.8, (Number(def.range) || 2.2) * 0.9);
    const yaw = Number(pl.h) || 0;
    const sweep = 1 - Math.pow(1 - Math.max(0, Math.min(1, cue.t01 * 1.6)), 2);
    const gy = groundAt(pl.x, pl.y) + 0.95;
    const pos = swingArc.geometry.attributes.position;
    for (let i = 0; i < ARC_POINTS; i++) {
      const a = yaw + (-half + 2 * half * (i / (ARC_POINTS - 1)) * sweep);
      pos.setXYZ(i, pl.x + Math.sin(a) * r, gy, -(pl.y + Math.cos(a) * r));
    }
    pos.needsUpdate = true;
    swingArc.material.opacity = 0.85 * cue.fade;
    swingArc.visible = true;
  }

  function reload() {
    const def = activeDef();
    const slot = strip[activeIndex];
    if (!def || !slot || def.kind !== 'gun') return false;
    if (reloadT > 0 || attackT >= 0) return false;
    const cur = Math.max(0, Math.round(Number(slot.ammo) || 0));
    const cap = def.mag || def.ammo || 0;
    if (cur >= cap) return false;
    const reserve = Math.max(0, Math.round(Number(slot.reserve) || 0));
    if (reserve <= 0) { sfx('empty'); say('No spare rounds — find or buy more.'); return false; }
    reloadT = Math.max(0.2, Number(def.reloadDur) || 1.2);
    cooldown = Math.max(cooldown, reloadT);
    sfx(def.reloadSfx || 'reload');
    say('Reloading ' + def.label + '.');
    markDomDirty();
    return true;
  }

  function attack() {
    if (cooldown > 0 || attackT >= 0 || reloadT > 0) return false;
    const def = activeDef();
    const slot = strip[activeIndex];
    if (!def || !slot) return false;
    if (def.kind === 'gun') {
      const cur = Math.max(0, Math.round(Number(slot.ammo) || 0));
      if (cur <= 0) {
        sfx('empty');
        say('No ammo — find more.');
        return false;
      }
      slot.ammo = cur - 1;
      attackKind = 'shot';
      sfx(def.shotSfx || 'shot');
    } else {
      attackKind = 'swing';
      sfx('swing');
    }
    attackItemId = def.id;
    attackT = 0;
    attackHitDone = false;
    cooldown = def.cooldown;
    markDomDirty();
    return true;
  }

  function performHit() {
    const def = WEAPON_DEFS[attackItemId] || activeDef();
    if (!def) return;
    const pl = getPlayer() || { x: 0, y: 0, h: 0 };
    const facing = Number.isFinite(Number(pl.h)) ? Number(pl.h) : 0;
    const req = {
      x: Number(pl.x) || 0, y: Number(pl.y) || 0, facing,
      range: def.range, arc: def.arc, damage: def.damage,
      knockback: def.knockback,
      maxTargets: def.maxTargets || (def.kind === 'gun' ? 1 : 3),
      pellets: def.pellets || 1, spread: def.spread || 0,
      item: def.id,
    };
    let res = null;
    try {
      if (def.kind === 'gun') res = typeof opts.hitGun === 'function' ? opts.hitGun(req) : null;
      else res = typeof opts.hitMelee === 'function' ? opts.hitMelee(req) : null;
    } catch (e) { res = null; }
    const hits = res && Number(res.hits) > 0 ? Number(res.hits) : 0;
    const kills = res && Number(res.kills) > 0 ? Number(res.kills) : 0;
    const rawImpact = res && Number.isFinite(Number(res.impact)) ? Number(res.impact) : 1;
    const impact = hits
      ? Math.max(HIT_FEEL.minImpact, Math.min(HIT_FEEL.maxImpact, rawImpact))
      : 0;
    const knockback = hits && res && Number.isFinite(Number(res.knockback))
      ? Math.max(0, Number(res.knockback)) : 0;
    const multi = Math.min(1.18, 1 + Math.max(0, hits - 1) * 0.06);
    let appliedHitStop = 0, appliedTrauma = 0;
    lastHit = { item: def.id, kind: def.kind, hits, kills, impact, knockback,
      hitStop: 0, trauma: 0 };
    if (def.kind === 'gun') {
      ensureFx();
      const fx = Math.sin(facing), fy = Math.cos(facing);
      const endX = res && Number.isFinite(Number(res.hitX)) ? Number(res.hitX) : req.x + fx * def.range;
      const endY = res && Number.isFinite(Number(res.hitY)) ? Number(res.hitY) : req.y + fy * def.range;
      const startY = groundAt(req.x, req.y) + 1.15;
      const endZ = groundAt(endX, endY) + 1.05;
      const pos = tracer.geometry.attributes.position;
      pos.setXYZ(0, req.x + fx * 0.5, startY, -(req.y + fy * 0.5));
      pos.setXYZ(1, endX, endZ, -endY);
      pos.needsUpdate = true;
      tracer.visible = true;
      tracerT = 0.09;
      flash.position.set(req.x + fx * 0.6, startY, -(req.y + fy * 0.6));
      flash.visible = true;
      flashT = 0.06;
      if (typeof opts.onShot === 'function') {
        try { opts.onShot(req.x + fx * 0.6, startY, -(req.y + fy * 0.6), fx, fy); } catch (e) {}
      }
      trauma = Math.min(1, trauma + def.shake * 0.45);
      if (hits) {
        appliedHitStop = Math.min(HIT_FEEL.maxHitStop, def.hitStop * impact);
        hitStopT = Math.max(hitStopT, appliedHitStop);
        appliedTrauma = Math.min(HIT_FEEL.maxTraumaAdd, def.shake * impact * multi);
        trauma = Math.min(1, trauma + appliedTrauma);
        sfx('hit');
      }
      if (kills) sfx('kill');
    } else if (hits) {
      appliedHitStop = Math.min(HIT_FEEL.maxHitStop, def.hitStop * impact * multi);
      hitStopT = Math.max(hitStopT, appliedHitStop);
      appliedTrauma = Math.min(HIT_FEEL.maxTraumaAdd,
        def.shake * impact * multi * (kills ? 1.15 : 1));
      trauma = Math.min(1, trauma + appliedTrauma);
      sfx(def.id === 'crowbar' ? 'crowbar-hit' : (kills ? 'kill' : 'hit'));
    }
    lastHit.hitStop = appliedHitStop;
    lastHit.trauma = appliedTrauma;
    if (hits && typeof opts.onHit === 'function') {
      const hx = res && Number.isFinite(Number(res.hitX)) ? Number(res.hitX) : req.x + Math.sin(facing) * def.range;
      const hyMap = res && Number.isFinite(Number(res.hitY)) ? Number(res.hitY) : req.y + Math.cos(facing) * def.range;
      try { opts.onHit(hx, groundAt(hx, hyMap) + 1.0, -hyMap, hits, kills, impact); } catch (e) {}
    }
  }

  // ---- per-frame update (real dt; hit stop freezes action timers) ----
  function update(dt) {
    const step = Math.max(0, Math.min(0.25, Number(dt) || 0));
    time += step;
    const stopped = hitStopT > 0;
    if (stopped) hitStopT = Math.max(0, hitStopT - step);
    const actionDt = stopped ? 0 : step;
    if (cooldown > 0) cooldown = Math.max(0, cooldown - actionDt);
    if (reloadT > 0) {
      reloadT = Math.max(0, reloadT - actionDt);
      if (reloadT <= 0) {
        const def = activeDef();
        const slot = strip[activeIndex];
        if (def && slot && def.kind === 'gun') {
          const cap = def.mag || def.ammo || 0;
          const reserve = Math.max(0, Math.round(Number(slot.reserve) || 0));
          const cur = Math.max(0, Math.round(Number(slot.ammo) || 0));
          const need = Math.max(0, cap - cur);
          const take = Math.min(need, reserve);
          if (take > 0) {
            slot.ammo = cur + take;
            slot.reserve = reserve - take;
          }
          markDomDirty();
        }
      }
    }
    // Decay effects before new hits land so a large frame never eats a fresh shake/flash.
    if (trauma > 0) trauma = Math.max(0, trauma - step * 2.2);
    if (tracerT > 0) { tracerT = Math.max(0, tracerT - step); if (tracer && tracerT <= 0) tracer.visible = false; }
    if (flashT > 0) { flashT = Math.max(0, flashT - step); if (flash && flashT <= 0) flash.visible = false; }
    if (attackT >= 0) {
      attackT += actionDt;
      const def = WEAPON_DEFS[attackItemId] || activeDef();
      if (def && !attackHitDone && attackT >= def.hitTime) {
        attackHitDone = true;
        performHit();
      }
      if (def && attackT >= def.swingDur) {
        attackT = -1;
        attackHitDone = false;
      }
    }

    // Auto-collect pickups when moving in play.
    const pl = step > 0 ? getPlayer() : null;
    if (pl && Number.isFinite(Number(pl.x)) && Number.isFinite(Number(pl.y))) {
      for (let i = pickups.length - 1; i >= 0; i--) {
        const p = pickups[i];
        const d = Math.hypot(p.x - pl.x, p.y - pl.y);
        if (d <= PICKUP_RADIUS_M) {
          const o = WEAPON_DEFS[p.item] && WEAPON_DEFS[p.item].kind === 'gun' ? { ammo: p.ammo } : undefined;
          removePickupAt(i);
          addItem(p.item, o);
        }
      }
    }
    // Pickup marker bob (no allocations).
    if (step > 0 && pickups.length) {
      for (const p of pickups) {
        if (!p.diamond) continue;
        p.diamond.position.y = 0.55 + Math.sin(time * 3 + p.phase) * 0.04;
        p.diamond.rotation.y += step * 1.6;
      }
    }

    updateSwingArc();
    updateHeld();
    renderDom(false);
  }

  // ---- camera shake (applied after updateCamera; no allocations) ----
  function afterCamera(camera, dt) {
    if (!camera || trauma <= 0) return;
    const amp = trauma * trauma;
    const t = time * 37;
    const ox = Math.sin(t * 1.7) * 0.03 * amp;
    const oy = Math.cos(t * 2.3) * 0.022 * amp;
    camera.position.x += ox;
    camera.position.y += oy;
    camera.rotation.z += Math.sin(t * 1.1) * 0.012 * amp;
  }

  // ---- run lifecycle ----
  function resetRun() {
    clearPickups();
    strip = [{ item: DEFAULT_ITEM, ammo: 0 }];
    activeIndex = 0;
    cooldown = 0;
    attackT = -1;
    attackHitDone = false;
    attackItemId = null;
    reloadT = 0;
    hitStopT = 0;
    trauma = 0;
    lastHit = null;
    if (tracer) tracer.visible = false;
    if (flash) flash.visible = false;
    if (swingArc) swingArc.visible = false;
    swingArcState = { visible: false, t01: 0, fade: 0 };
    tracerT = 0; flashT = 0;
    heldItem = null;
    markDomDirty();
    updateHeld();
    renderDom(true);
  }

  function clearRun() {
    clearPickups();
    strip = [{ item: DEFAULT_ITEM, ammo: 0 }];
    activeIndex = 0;
    cooldown = 0;
    attackT = -1;
    attackHitDone = false;
    hitStopT = 0;
    trauma = 0;
    if (tracer) tracer.visible = false;
    if (swingArc) swingArc.visible = false;
    swingArcState = { visible: false, t01: 0, fade: 0 };
    if (flash) flash.visible = false;
    tracerT = 0; flashT = 0;
    if (heldRoot) heldRoot.visible = false;
    markDomDirty();
    renderDom(true);
  }

  function dispose() {
    clearPickups();
    if (heldRoot) {
      if (heldRoot.parent) heldRoot.parent.remove(heldRoot);
      while (heldRoot.children.length) {
        const c = heldRoot.children[heldRoot.children.length - 1];
        heldRoot.remove(c);
        disposeVisual(c);
      }
      heldRoot = null;
    }
    try { scene.remove(pickupsGroup); } catch (e) {}
    if (tracer) {
      try { scene.remove(tracer); tracer.geometry.dispose(); tracer.material.dispose(); } catch (e) {}
      tracer = null;
    }
    if (flash) {
      try { scene.remove(flash); flash.geometry.dispose(); flash.material.dispose(); } catch (e) {}
      flash = null;
    }
    try { markerRingGeo.dispose(); markerMat.dispose(); markerDiamondGeo.dispose(); } catch (e) {}
    if (domRoot && domRoot.parent) domRoot.parent.removeChild(domRoot);
    domRoot = null;
  }

  // ---- DOM: weapon strip + attack button + ammo count ----
  let domRoot = null, stripEl = null, attackBtn = null, ammoEl = null;
  let domSig = '', domDirty = true, domBound = false;

  function initDom() {
    if (domRoot || typeof document === 'undefined' || opts.dom === false) return;
    try {
      if (!document.getElementById('rsw-weapon-style')) {
        const st = document.createElement('style');
        st.id = 'rsw-weapon-style';
        st.textContent = `
#rsw-weapon-hud { position: fixed; inset: 0; z-index: 7; display: none; pointer-events: none;
  color: #f6f3ec; font-family: -apple-system, system-ui, "Segoe UI", sans-serif;
  text-shadow: 0 1px 3px rgba(0,0,0,.8); -webkit-user-select: none; user-select: none; }
body.survival-mode #rsw-weapon-hud { display: block; }
body:has(.overlay.open) #rsw-weapon-hud, body.photo-mode #rsw-weapon-hud,
body.build-mode #rsw-weapon-hud { display: none !important; }
#rsw-weapon-strip { position: absolute; left: calc(10px + env(safe-area-inset-left, 0px));
  bottom: calc(172px + env(safe-area-inset-bottom, 0px)); display: flex; flex-direction: column; gap: 6px; pointer-events: auto; }
#rsw-weapon-strip .rsw-slot { min-width: 48px; min-height: 48px; padding: 0 8px; border-radius: 12px;
  background: rgba(16,22,24,.72); border: 1px solid rgba(247,241,228,.18); color: #f2e7cf;
  font: 700 11px/1.1 -apple-system, system-ui, sans-serif; pointer-events: auto; touch-action: manipulation;
  box-shadow: 0 4px 12px rgba(0,0,0,.28); }
#rsw-weapon-strip .rsw-slot.on { background: linear-gradient(180deg, #ffd36e, #ffb13b);
  border-color: #ffe19a; color: #241a0c; text-shadow: none; }
#rsw-attack-btn { position: absolute; right: calc(12px + env(safe-area-inset-right, 0px));
  bottom: calc(128px + env(safe-area-inset-bottom, 0px)); width: 64px; height: 64px; border-radius: 32px;
  padding: 0; pointer-events: auto; touch-action: manipulation;
  background: linear-gradient(180deg, #ffd36e, #ffb13b); border: 1px solid #ffe19a; color: #241a0c;
  font: 800 12px/1.1 -apple-system, system-ui, sans-serif; text-shadow: none;
  box-shadow: 0 6px 18px rgba(255,160,40,.24); }
#rsw-attack-btn.on, #rsw-attack-btn:active { transform: scale(.94); filter: brightness(1.06); }
#rsw-ammo { position: absolute; top: -8px; right: -6px; min-width: 26px; height: 26px;
  padding: 0 6px; border-radius: 13px; background: #1a2220; color: #ffe19a;
  border: 1px solid #ffe19a; font: 800 12px/24px -apple-system, system-ui, sans-serif;
  text-align: center; text-shadow: none; }
#rsw-ammo[hidden] { display: none; }
@media (max-width: 520px) {
  #rsw-weapon-strip { bottom: calc(168px + env(safe-area-inset-bottom, 0px)); }
  #rsw-attack-btn { bottom: calc(124px + env(safe-area-inset-bottom, 0px)); width: 60px; height: 60px; }
}
@media (max-height: 520px) {
  #rsw-weapon-strip { bottom: calc(172px + env(safe-area-inset-bottom, 0px)); }
  #rsw-attack-btn { bottom: calc(150px + env(safe-area-inset-bottom, 0px)); width: 56px; height: 56px; }
}`;
        document.head.appendChild(st);
      }
      domRoot = document.createElement('div');
      domRoot.id = 'rsw-weapon-hud';
      stripEl = document.createElement('div');
      stripEl.id = 'rsw-weapon-strip';
      stripEl.setAttribute('role', 'group');
      stripEl.setAttribute('aria-label', 'Weapons');
      attackBtn = document.createElement('button');
      attackBtn.id = 'rsw-attack-btn';
      attackBtn.type = 'button';
      attackBtn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 3c4 1 7 4 8 8l-6 2-4-6z" fill="#9aa3a0" stroke="#2e2419" stroke-width="1.5"/><path d="M12 9L4 20" stroke="#7a4a2b" stroke-width="3" stroke-linecap="round"/></svg>';
      attackBtn.setAttribute('aria-label', 'Attack');
      ammoEl = document.createElement('span');
      ammoEl.id = 'rsw-ammo';
      ammoEl.hidden = true;
      attackBtn.appendChild(ammoEl);
      domRoot.appendChild(stripEl);
      domRoot.appendChild(attackBtn);
      document.body.appendChild(domRoot);
      if (!domBound) {
        domBound = true;
        attackBtn.addEventListener('pointerdown', (ev) => {
          ev.preventDefault();
          attackBtn.classList.add('on');
          attack();
        });
        const off = (ev) => { ev.preventDefault(); attackBtn.classList.remove('on'); };
        attackBtn.addEventListener('pointerup', off);
        attackBtn.addEventListener('pointercancel', off);
        attackBtn.addEventListener('pointerleave', off);
      }
      domSig = '';
      domDirty = true;
    } catch (e) {
      domRoot = null; stripEl = null; attackBtn = null; ammoEl = null;
    }
  }

  function renderDom(force) {
    if (!domRoot) initDom();
    if (!domRoot) return;
    if (!force && !domDirty) return;
    const sig = strip.map((s) => s.item + ':' + (s.ammo || 0)).join('|') + '#' + activeIndex;
    if (!force && sig === domSig) { domDirty = false; return; }
    domSig = sig;
    domDirty = false;
    try {
      while (stripEl.firstChild) stripEl.removeChild(stripEl.firstChild);
      for (let i = 0; i < strip.length; i++) {
        const slot = strip[i];
        const def = WEAPON_DEFS[slot.item];
        if (!def) continue;
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'rsw-slot' + (i === activeIndex ? ' on' : '');
        b.setAttribute('aria-label', def.label + (i === activeIndex ? ' (equipped)' : ''));
        b.setAttribute('aria-pressed', String(i === activeIndex));
        b.textContent = def.short;
        b.addEventListener('click', (ev) => { ev.preventDefault(); select(i); });
        stripEl.appendChild(b);
      }
      const def = activeDef();
      const ammo = activeAmmo();
      if (def && def.kind === 'gun' && ammo) {
        ammoEl.hidden = false;
        ammoEl.textContent = ammo.reserve > 0 ? (ammo.cur + '+' + ammo.reserve) : String(ammo.cur);
        ammoEl.setAttribute('aria-label', ammo.cur + ' of ' + ammo.max + ' rounds');
        attackBtn.setAttribute('aria-label', 'Attack with ' + def.label + ' — ' + ammo.cur + ' of ' + ammo.max + ' rounds');
      } else {
        ammoEl.hidden = true;
        ammoEl.textContent = '';
        attackBtn.setAttribute('aria-label', 'Attack with ' + (def ? def.label : 'weapon'));
      }
    } catch (e) { /* DOM is best-effort */ }
  }

  initDom();

  return {
    group: pickupsGroup,
    resetRun,
    clearRun,
    dispose,
    spawnLoot,
    dropAt,
    update,
    attack,
    reload,
    afterCamera,
    select,
    cycle,
    addItem,
    isHitStopping: () => hitStopT > 0,
    isReloading: () => reloadT > 0,
    trauma: () => trauma,
    lastHit: () => (lastHit ? { ...lastHit } : null),
    swingArc: () => ({ ...swingArcState }),
    swingArcCue,
    activeDef: () => activeDef(),
    activeIndex: () => activeIndex,
    activeItem: () => (strip[activeIndex] ? strip[activeIndex].item : null),
    activeAmmo,
    addReserve,
    activeVisualKind: () => heldVisualKind,
    strip: () => strip.map((s) => ({ ...s })),
    pickupCount: () => pickups.length,
    pickupList: () => pickups.map((p) => ({ item: p.item, x: p.x, y: p.y, ammo: p.ammo, visualKind: p.visualKind })),
    heldRoot: () => heldRoot,
    domRoot: () => domRoot,
  };
}

// Rogersville: small walking night raid (Slice 2).
//
// Pure scene logic with injected callbacks (no DOM, no game state, no base
// internals). A small group spawns near the claimed base at nightfall, walks
// to the weakest intact barrier (wall, gate, closed door or fence), hits it
// for a while, then either breaks in, takes from the stash and leaves, or
// leaves at dawn. No whole-map pathfinding: the spawn ring is 26 m around the
// base centre.
//
// All failures are reported through callbacks; the module never throws into
// the game loop. SIEGE extends the raid with forecast/plan hooks, seeded rng
// jitter when opts.rng is supplied, and the raid:* events from the contract.

import { normalizeReport, raidHitDamage } from './siege.js';
import { raiderMaxHp, hitImpact, moveBodyWithCollision } from './weapons.js';
import { cloneSkinnedScene } from './skinned_clone.js';
import { bindAnimPack, peekAnimPack } from './anim_pack.js';
import { resolveClipName, ONE_SHOT_CLIPS, clipFadeFor } from './anim_manifest.js';
import {
  raiderShouldAggro, RAIDER_TELEGRAPH, RAIDER_CHASE_SPEED, RAIDER_PLAYER_DAMAGE,
} from './combat_feel.js';
import { dayLengthFor, NIGHT_AT } from './day_cycle.js';

export const RAIDER_HIT_DAMAGE = 3;
export const RAIDER_HIT_INTERVAL = 2.5;
export const RAIDER_WALK_SPEED = 3.1;
export const RAIDER_LEAVE_SPEED = 3.4;
export const RAIDER_SPAWN_RADIUS_M = 26;
const BARRIER_TYPES = ['wall', 'gate', 'door', 'fence', 'window', 'barricade'];
const ACTOR_CLEARANCE = 0.45;
const PATH_EPS = 1e-6;
const RAID_WALK_CLIP_SPEED = 1.1; // Walk clip ground speed (m/s)
const RAID_CLIP_FADE = 0.18;

export function raidWaveSize(day) {
  const d = Math.max(2, Math.round(Number(day) || 2));
  if (d <= 2) return 1; // first raid night: one raider
  return Math.min(4, 2 + Math.floor((d - 2) / 3));
}

function siteCentre(site) {
  const poly = (site && site.polygon_m) || [];
  if (!poly.length) return { x: 0, y: 0 };
  let x = 0, y = 0;
  for (const p of poly) { x += p[0]; y += p[1]; }
  return { x: x / poly.length, y: y / poly.length };
}

function boundaryDistance(fp, ux, uy) {
  const tx = Math.abs(ux) > 1e-4 ? fp.hw / Math.abs(ux) : Infinity;
  const ty = Math.abs(uy) > 1e-4 ? fp.hd / Math.abs(uy) : Infinity;
  return Math.min(tx, ty);
}

function standPoint(fp, fromX, fromY) {
  let ux = fromX - fp.cx, uy = fromY - fp.cy;
  const len = Math.hypot(ux, uy);
  if (len < 1e-4) { ux = 1; uy = 0; } else { ux /= len; uy /= len; }
  const d = boundaryDistance(fp, ux, uy) + 0.65;
  return { x: fp.cx + ux * d, y: fp.cy + uy * d };
}

// ---- small local path planner (no whole-map pathfinding) ------------------
function rectFrom(v) {
  if (!v) return null;
  if (Number.isFinite(v.x0) && Number.isFinite(v.x1) && Number.isFinite(v.y0) && Number.isFinite(v.y1)) {
    return { x0: v.x0, x1: v.x1, y0: v.y0, y1: v.y1 };
  }
  if (Number.isFinite(v.cx) && Number.isFinite(v.cy) && Number.isFinite(v.hw) && Number.isFinite(v.hd)) {
    return { x0: v.cx - v.hw, x1: v.cx + v.hw, y0: v.cy - v.hd, y1: v.cy + v.hd };
  }
  if (Number.isFinite(v.cx) && Number.isFinite(v.cy) && Number.isFinite(v.w) && Number.isFinite(v.d)) {
    return { x0: v.cx - v.w / 2, x1: v.cx + v.w / 2, y0: v.cy - v.d / 2, y1: v.cy + v.d / 2 };
  }
  return null;
}

function inflateRect(r, pad) {
  return { x0: r.x0 - pad, x1: r.x1 + pad, y0: r.y0 - pad, y1: r.y1 + pad };
}

function pointInRect(x, y, r) {
  return x > r.x0 + PATH_EPS && x < r.x1 - PATH_EPS
    && y > r.y0 + PATH_EPS && y < r.y1 - PATH_EPS;
}

// Liang-Barsky: does the open segment pass through the open rectangle?
function segmentHitsRect(ax, ay, bx, by, r) {
  const dx = bx - ax, dy = by - ay;
  let t0 = 0, t1 = 1;
  const clip = (p, q) => {
    if (Math.abs(p) < 1e-12) return q > PATH_EPS;
    const t = q / p;
    if (p < 0) { if (t > t1) return false; if (t > t0) t0 = t; }
    else { if (t < t0) return false; if (t < t1) t1 = t; }
    return true;
  };
  if (!clip(-dx, ax - r.x0)) return false;
  if (!clip(dx, r.x1 - ax)) return false;
  if (!clip(-dy, ay - r.y0)) return false;
  if (!clip(dy, r.y1 - ay)) return false;
  return t1 > t0 + PATH_EPS;
}

function planPath(sx, sy, tx, ty, rawObstacles) {
  const obstacles = [];
  for (const raw of rawObstacles || []) {
    const r = rectFrom(raw);
    if (r) obstacles.push(inflateRect(r, ACTOR_CLEARANCE));
  }
  if (!obstacles.length) return [{ x: tx, y: ty }];
  let blocked = false;
  for (const r of obstacles) {
    if (pointInRect(tx, ty, r)) { blocked = true; break; }
    if (segmentHitsRect(sx, sy, tx, ty, r)) { blocked = true; break; }
  }
  if (!blocked) return [{ x: tx, y: ty }];
  // Visibility graph over start, goal and the corners just outside each padded rect.
  const nodes = [{ x: sx, y: sy }, { x: tx, y: ty }];
  for (const r of obstacles) {
    const m = 0.04;
    nodes.push({ x: r.x0 - m, y: r.y0 - m }, { x: r.x1 + m, y: r.y0 - m },
      { x: r.x1 + m, y: r.y1 + m }, { x: r.x0 - m, y: r.y1 + m });
  }
  const clear = (a, b) => {
    for (const r of obstacles) {
      if (pointInRect(b.x, b.y, r)) return false;
      if (segmentHitsRect(a.x, a.y, b.x, b.y, r)) return false;
    }
    return true;
  };
  const n = nodes.length;
  const dist = new Array(n).fill(Infinity);
  const prev = new Array(n).fill(-1);
  const used = new Array(n).fill(false);
  dist[0] = 0;
  for (let iter = 0; iter < n; iter++) {
    let u = -1, best = Infinity;
    for (let i = 0; i < n; i++) if (!used[i] && dist[i] < best) { best = dist[i]; u = i; }
    if (u < 0) break;
    if (u === 1) break;
    used[u] = true;
    for (let v = 0; v < n; v++) {
      if (used[v] || v === u) continue;
      const edge = Math.hypot(nodes[v].x - nodes[u].x, nodes[v].y - nodes[u].y);
      if (dist[u] + edge >= dist[v]) continue;
      if (!clear(nodes[u], nodes[v])) continue;
      dist[v] = dist[u] + edge;
      prev[v] = u;
    }
  }
  if (!Number.isFinite(dist[1])) return null;
  const path = [];
  for (let at = 1; at !== -1 && at !== 0; at = prev[at]) {
    if (at === 1) path.push({ x: tx, y: ty });
    else path.push({ x: nodes[at].x, y: nodes[at].y });
  }
  path.reverse();
  if (!path.length) path.push({ x: tx, y: ty });
  return path;
}

export function createNightRaid(opts = {}) {
  const THREE = opts.THREE;
  if (!THREE || !opts.scene) throw new Error('createNightRaid needs {THREE, scene}');
  const scene = opts.scene;
  const groundAt = (x, y) => {
    try {
      const z = typeof opts.groundHeight === 'function' ? opts.groundHeight(x, y) : 0;
      return Number.isFinite(z) ? z : 0;
    } catch (e) { return 0; }
  };
  const piecesNow = () => {
    try { return opts.getPieces ? (opts.getPieces() || []) : []; } catch (e) { return []; }
  };
  const footprintOf = (p) => {
    try { return opts.footprintOf ? opts.footprintOf(p) : null; } catch (e) { return null; }
  };
  const maxHpOf = (p) => {
    try {
      const v = opts.maxHpOf ? opts.maxHpOf(p) : 100;
      return Number.isFinite(v) && v > 0 ? v : 100;
    } catch (e) { return 100; }
  };
  const labelOf = (p) => (p && (opts.labelOf ? opts.labelOf(p) : p.label || p.type)) || 'piece';
  const extraObstacles = () => {
    try { return opts.getObstacles ? (opts.getObstacles() || []) : []; } catch (e) { return []; }
  };
  const playerNow = () => {
    try { return typeof opts.getPlayer === 'function' ? opts.getPlayer() : null; } catch (e) { return null; }
  };
  const hitPlayer = (payload) => {
    try { if (typeof opts.onPlayerHit === 'function') opts.onPlayerHit(payload); } catch (e) { /* combat HUD is best-effort */ }
  };
  const collideBody = (x, y, r) => {
    if (typeof opts.collideBody !== 'function') return [0, 0, false];
    try {
      const res = opts.collideBody(x, y, r);
      if (Array.isArray(res) && Number.isFinite(Number(res[0]))
        && Number.isFinite(Number(res[1]))) return res;
    } catch (e) { /* collision is best-effort, never a raid crash */ }
    return [0, 0, false];
  };
  const banner = (text, secs) => { try { if (opts.onBanner) opts.onBanner(text, secs); } catch (e) { /* UI best-effort */ } };
  const emit = (type, payload) => { try { if (typeof opts.onEvent === 'function') opts.onEvent(type, payload); } catch (e) { /* HUD best-effort */ } };
  const rng = opts.rng && typeof opts.rng.next === 'function' ? opts.rng : null;
  let currentPlan = opts.plan && typeof opts.plan === 'object' ? { ...opts.plan } : null;
  let currentMode = (opts.plan && opts.plan.kind) || opts.mode || 'raiders';
  let currentInterval = RAIDER_HIT_INTERVAL;
  let attackElapsed = 0;
  let attackWindow = 60;
  let breachEmitted = false;

  const group = new THREE.Group();
  group.name = 'night-raiders';
  scene.add(group);

  let actors = [];
  let active = false;
  let phase = 'idle';
  let startedDay = 1;
  let targetIndex = -1;
  let stashIndex = -1;
  let breached = false;
  let stolen = null;
  let report = null;
  let reportSaved = false;
  let stateTime = 0;
  let raidClock = 0;
  let lastDamageNote = '';
  const damageLog = new Map();

    // ---- optional raider GLB actor, else the simple hooded placeholder -------
  function actorTemplate(index) {
    try {
      const fn = opts.actorModel;
      if (typeof fn === 'function') {
        const tpl = fn(index);
        if (tpl && typeof tpl.clone === 'function') return tpl;
      }
    } catch (e) { /* keep the placeholder */ }
    return null;
  }

  function makeActorMesh(index) {
    const tpl = actorTemplate(index);
    if (tpl) {
      const g = new THREE.Group();
      g.name = 'night-raider-' + index;
      const inst = cloneSkinnedScene(tpl);
      inst.traverse((o) => {
        if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; }
        if (o.userData) o.userData.rswSharedGeometry = true;
      });
      if (typeof opts.enhanceActor === 'function') {
        try { opts.enhanceActor(inst); } catch (e) { /* look polish is optional */ }
      }
      // Raider GLBs face -Z (shared model convention). face() turns +Z
      // forward on the actor group, so wrap the clone like makeHollow does.
      const holder = new THREE.Group();
      holder.rotation.y = Math.PI;
      holder.add(inst);
      g.add(holder);
      const ring = makeTelegraphRing();
      g.add(ring);
      const clips = Array.isArray(tpl.animations) ? tpl.animations : [];
      let mixer = null;
      const actions = {};
      if (clips.length) {
        mixer = new THREE.AnimationMixer(inst);
        for (const clip of clips) {
          if (clip && clip.name) actions[clip.name] = mixer.clipAction(clip);
        }
        const pack = peekAnimPack();
        if (pack && pack.clips) bindAnimPack(mixer, actions, pack.clips);
      }
      const pivot = () => new THREE.Object3D();
      return {
        group: g, legL: pivot(), legR: pivot(), armL: pivot(), armR: pivot(),
        materials: [ring.material], sharedModel: true, mixer, actions, clipRoot: inst,
        telegraphRing: ring,
      };
    }
    const jacketCol = index % 2 ? 0x7a3b2e : 0x6a3546;
    const jacket = new THREE.MeshLambertMaterial({ color: jacketCol });
    const cloth = new THREE.MeshLambertMaterial({ color: 0x2a2522 });
    const skin = new THREE.MeshLambertMaterial({ color: 0x8b6b55 });
    const dark = new THREE.MeshLambertMaterial({ color: 0x171311 });
    const steel = new THREE.MeshLambertMaterial({ color: 0x8d949c });
    const red = new THREE.MeshLambertMaterial({ color: 0xb6402a });
    const box = (mat, sx, sy, sz, x, y, z) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
      m.position.set(x, y, z);
      m.castShadow = true;
      m.receiveShadow = true;
      return m;
    };
    const g = new THREE.Group();
    g.name = 'night-raider-' + index;
    const body = box(jacket, 0.54, 0.68, 0.32, 0, 1.13, 0);
    const strap = box(red, 0.58, 0.09, 0.35, 0, 1.25, 0);
    const head = box(skin, 0.28, 0.28, 0.27, 0, 1.63, 0);
    const hood = box(cloth, 0.36, 0.20, 0.35, 0, 1.79, 0.03);
    const mask = box(dark, 0.30, 0.14, 0.06, 0, 1.63, 0.16);
    const legL = new THREE.Group();
    legL.position.set(-0.15, 0.82, 0);
    legL.add(box(cloth, 0.20, 0.74, 0.22, 0, -0.37, 0));
    legL.add(box(dark, 0.22, 0.14, 0.30, 0, -0.77, 0.05));
    const legR = new THREE.Group();
    legR.position.set(0.15, 0.82, 0);
    legR.add(box(cloth, 0.20, 0.74, 0.22, 0, -0.37, 0));
    legR.add(box(dark, 0.22, 0.14, 0.30, 0, -0.77, 0.05));
    const armL = new THREE.Group();
    armL.position.set(-0.36, 1.42, 0);
    armL.add(box(jacket, 0.17, 0.60, 0.18, 0, -0.28, 0));
    armL.add(box(skin, 0.14, 0.14, 0.14, 0, -0.63, 0));
    const armR = new THREE.Group();
    armR.position.set(0.36, 1.42, 0);
    armR.add(box(jacket, 0.17, 0.60, 0.18, 0, -0.28, 0));
    armR.add(box(skin, 0.14, 0.14, 0.14, 0, -0.63, 0));
    const pipe = box(steel, 0.07, 0.72, 0.07, 0, -0.82, 0.18);
    pipe.rotation.x = 0.45;
    armR.add(pipe);
    const ring = makeTelegraphRing();
    g.add(body, strap, head, hood, mask, legL, legR, armL, armR, ring);
    return { group: g, legL, legR, armL, armR, materials: [jacket, cloth, skin, dark, steel, red, ring.material], telegraphRing: ring };
  }

  function makeTelegraphRing() {
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.52, 0.74, 18),
      new THREE.MeshBasicMaterial({
        color: 0xff6a3a, transparent: true, opacity: 0,
        side: THREE.DoubleSide, depthWrite: false,
      }),
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.04;
    ring.visible = false;
    ring.name = 'raider-telegraph';
    return ring;
  }

  // Clip handoff for GLB actors. Placeholders have no mixer and keep the box
  // bob. Missing clips fail soft to Idle so a partial GLB still stands right.
  function playActorClip(a, name, opts = {}) {
    const resolved = resolveClipName(name, a.actions) || name;
    const next = a.actions && a.actions[resolved];
    if (!next) return name === 'Idle' ? false : playActorClip(a, 'Idle');
    name = resolved;
    if (a.currentAnim === name && !opts.restart) {
      if (opts.timeScale != null) next.setEffectiveTimeScale(opts.timeScale);
      return true;
    }
    const prev = a.currentAnim && a.actions ? a.actions[a.currentAnim] : null;
    const once = ONE_SHOT_CLIPS.has(name) || name === 'Point' || name === 'MeleeSwing' || name === 'MeleeHeavy';
    const fade = clipFadeFor(name) || RAID_CLIP_FADE;
    next.reset();
    next.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
    next.clampWhenFinished = once;
    next.setEffectiveWeight(1);
    next.setEffectiveTimeScale(opts.timeScale != null ? opts.timeScale : 1);
    next.play();
    if (prev && prev !== next) {
      next.fadeIn(fade);
      prev.fadeOut(fade);
    } else if (!a.currentAnim) {
      next.fadeIn(Math.min(fade, 0.12));
    }
    if (once) {
      const clip = next.getClip ? next.getClip() : null;
      a.oneShotT = (clip && clip.duration) || 0.7;
    } else a.oneShotT = 0;
    a.currentAnim = name;
    return true;
  }

  // Idle while standing/waiting; Walk while moving, paced to the actor speed;
  // Point is a one-shot at the barrier and drops back to Idle when it ends.
  function tickActorClip(a, moving, speed, dt) {
    if (!a.mixer) return;
    if (a.pointT > 0) {
      if (a.state !== 'attacking') {
        a.pointT = 0;
      } else {
        a.pointT = Math.max(0, a.pointT - dt);
        if (a.pointT > 0) return;
      }
    }
    if (a.hitReactT > 0) {
      a.hitReactT = Math.max(0, a.hitReactT - dt);
      playActorClip(a, 'HitReact');
      if (a.hitReactT > 0) { a.mixer.update(dt); return; }
    }
    if (a.oneShotT > 0 && (a.currentAnim === 'MeleeSwing' || a.currentAnim === 'MeleeHeavy' || a.currentAnim === 'HitReact')) {
      a.oneShotT = Math.max(0, a.oneShotT - dt);
      if (a.oneShotT > 0) { a.mixer.update(dt); return; }
    }
    if (a.state === 'hunting' || a.state === 'telegraph') {
      if (a.state === 'telegraph') playActorClip(a, 'MeleeHeavy');
      else playActorClip(a, speed > 3.1 ? 'Sprint' : 'Run', { timeScale: Math.max(0.4, speed / 1.6) });
    } else if (moving) {
      playActorClip(a, speed > 2.4 ? 'Run' : 'Walk', { timeScale: Math.max(0.25, speed / RAID_WALK_CLIP_SPEED) });
    } else if (a.state === 'attacking') {
      playActorClip(a, 'MeleeSwing');
    } else if (a.hp > 0 && a.maxHp && a.hp / a.maxHp < 0.28) {
      playActorClip(a, 'SurrenderHandsUp');
    } else {
      playActorClip(a, a.actions && (a.actions.PatrolLookout || a.actions.GuardIdle) ? (a.index % 2 ? 'PatrolLookout' : 'GuardIdle') : 'Idle');
    }
  }

  function disposeActor(a) {
    if (a.mixer) {
      try { a.mixer.stopAllAction(); } catch (e) { /* already stopped */ }
      try { if (a.clipRoot) a.mixer.uncacheRoot(a.clipRoot); } catch (e) { /* bindings gone */ }
      a.mixer = null;
      a.actions = null;
    }
    if (a.clipRoot && typeof opts.disposeActorLook === 'function') {
      try { opts.disposeActorLook(a.clipRoot); } catch (e) { /* look already gone */ }
    }
    a.clipRoot = null;
    a.currentAnim = '';
    try { group.remove(a.group); } catch (e) { /* already removed */ }
    if (a.telegraphRing) {
      try { a.group.remove(a.telegraphRing); } catch (e) { /* already removed */ }
      try { if (a.telegraphRing.geometry) a.telegraphRing.geometry.dispose(); } catch (e) { /* ignore */ }
      a.telegraphRing = null;
    }
    if (!a.sharedModel) {
      a.group.traverse((o) => {
        if (o.isMesh && o.geometry) { try { o.geometry.dispose(); } catch (e) { /* ignore */ } }
      });
    }
    if (Array.isArray(a.materials)) {
      for (const m of a.materials) { try { m.dispose(); } catch (e) { /* ignore */ } }
    }
  }

  function barrierCandidates(pieces) {
    const isOpen = opts.isGateOpen || (() => false);
    return pieces.filter((p) => p && p.hp > 0 && BARRIER_TYPES.includes(p.type)
      && !((p.type === 'door' || p.type === 'gate') && isOpen(p)));
  }

  // Weakest intact barrier: lowest current HP; ties prefer the lower HP
  // fraction, then the nearest to the base centre.
  function pickWeakestBarrier(pieces, cx, cy) {
    const cands = barrierCandidates(pieces);
    // Gate/door/wall first: a low-tier perimeter fence must not become the
    // default breach point while a real entry barrier is still standing.
    const primary = cands.filter((p) => p.type === 'gate' || p.type === 'door' || p.type === 'wall');
    const pool = primary.length ? primary : cands;
    let best = null, bestHp = Infinity, bestFrac = Infinity, bestDist = Infinity;
    for (const p of pool) {
      const frac = p.hp / maxHpOf(p);
      const fp = footprintOf(p);
      const dist = fp ? Math.hypot(fp.cx - cx, fp.cy - cy) : Infinity;
      if (p.hp < bestHp - 1e-6
        || (Math.abs(p.hp - bestHp) <= 1e-6 && frac < bestFrac - 1e-6)
        || (Math.abs(p.hp - bestHp) <= 1e-6 && Math.abs(frac - bestFrac) <= 1e-6 && dist < bestDist)) {
        best = p; bestHp = p.hp; bestFrac = frac; bestDist = dist;
      }
    }
    return best;
  }

  function intactStash(pieces) {
    return pieces.find((p) => p && p.type === 'stash' && p.hp > 0) || null;
  }

  // Standing point for any target. House openings expose an authored approach
  // point outside the front wall (always on the east yard side); base pieces
  // use the side facing the actor. Actors fan sideways so they do not stack.
  function standForPiece(piece, fromX, fromY, index) {
    const side = ((index % 2) ? 1 : -1) * 0.28 * (Math.floor(index / 2) + 1);
    if (piece && piece.approach) {
      const ap = piece.approach;
      const nx = Number.isFinite(Number(ap.nx)) ? Number(ap.nx) : 0;
      const ny = Number.isFinite(Number(ap.ny)) ? Number(ap.ny) : 0;
      return { x: Number(ap.x) + (-ny) * side, y: Number(ap.y) + nx * side };
    }
    const fp = footprintOf(piece);
    if (!fp) return { x: fromX, y: fromY };
    const sp = standPoint(fp, fromX, fromY);
    const dx = sp.x - fp.cx, dy = sp.y - fp.cy;
    const l = Math.hypot(dx, dy) || 1;
    return { x: sp.x + (-dy / l) * side, y: sp.y + (dx / l) * side };
  }

  // Obstacles for one actor's route: static house/yard rects plus closed base
  // barriers other than the piece this actor is attacking. Open gates/doors and
  // rubble never block. House openings are covered by the house body rect.
  function obstaclesFor(targetIdx, pieces) {
    const out = extraObstacles();
    for (const p of pieces) {
      if (!p || p.index === targetIdx) continue;
      if (!BARRIER_TYPES.includes(p.type) || !(p.hp > 0)) continue;
      if (p.houseOpening) continue;
      if ((p.type === 'door' || p.type === 'gate') && opts.isGateOpen && opts.isGateOpen(p)) continue;
      const fp = footprintOf(p);
      if (!fp) continue;
      out.push({ x0: fp.cx - fp.hw, x1: fp.cx + fp.hw, y0: fp.cy - fp.hd, y1: fp.cy + fp.hd });
    }
    return out;
  }

  // If a closed fence/gate ring blocks the primary target, fall back to the
  // nearest reachable closed barrier outside the ring instead of walking through it.
  function findReachableTarget(a, pieces) {
    const cands = barrierCandidates(pieces)
      .map((p) => {
        const fp = footprintOf(p);
        const d = fp ? Math.hypot(fp.cx - a.x, fp.cy - a.y) : Infinity;
        return { p, d };
      })
      .sort((u, v) => u.d - v.d);
    for (const { p } of cands) {
      const stand = standForPiece(p, a.x, a.y, a.index);
      const path = planPath(a.x, a.y, stand.x, stand.y, obstaclesFor(p.index, pieces));
      if (path) return { target: p, stand, path };
    }
    return null;
  }

  function actorStand(a, piece) {
    const sp = standForPiece(piece, a.x, a.y, a.index);
    return { x: sp.x, y: sp.y };
  }

  function face(a, tx, ty, dt, ease) {
    const dx = tx - a.x, dy = ty - a.y;
    if (Math.hypot(dx, dy) < 1e-4) return;
    const want = Math.atan2(dx, -dy);
    if (ease) {
      let delta = want - a.group.rotation.y;
      while (delta > Math.PI) delta -= Math.PI * 2;
      while (delta < -Math.PI) delta += Math.PI * 2;
      const maxStep = 8.2 * Math.max(0, dt || 0);
      a.group.rotation.y += Math.abs(delta) <= maxStep ? delta : Math.sign(delta) * maxStep;
    } else {
      a.group.rotation.y = want;
    }
    // walk bob
    const sp = Math.hypot(a.vx || 0, a.vy || 0);
    if (sp > 0.1) {
      a.walkPhase += dt * 8.5;
      const sw = Math.sin(a.walkPhase) * 0.55;
      a.legL.rotation.x = sw;
      a.legR.rotation.x = -sw;
      a.armL.rotation.x = -sw * 0.6;
      a.armR.rotation.x = sw * 0.6;
      a.zBob = Math.abs(Math.sin(a.walkPhase)) * 0.045;
    } else {
      a.legL.rotation.x *= 0.8;
      a.legR.rotation.x *= 0.8;
      a.zBob = 0;
    }
  }

  function moveToward(a, tx, ty, speed, dt) {
    const dx = tx - a.x, dy = ty - a.y;
    const d = Math.hypot(dx, dy);
    if (d < 1e-4) { a.vx = 0; a.vy = 0; return 0; }
    const step = Math.min(d, speed * dt);
    a.vx = (dx / d) * speed;
    a.vy = (dy / d) * speed;
    moveBodyWithCollision(a, (dx / d) * step, (dy / d) * step, ACTOR_CLEARANCE, collideBody);
    return d - step;
  }

  function syncActorPosition(a, dt) {
    const gz = groundAt(a.x, a.y);
    a.group.position.set(a.x, gz + (a.zBob || 0), -a.y);
    if (a.telegraphRing) {
      const winding = a.state === 'telegraph';
      const hunting = a.state === 'hunting';
      a.telegraphRing.visible = winding || hunting;
      if (a.telegraphRing.material) {
        a.telegraphRing.material.opacity = winding
          ? 0.42 + 0.28 * Math.sin(raidClock * 11)
          : (hunting ? 0.22 : 0);
      }
    }
    if (a.state === 'attacking') {
      a.hitSwing = Math.max(0, (a.hitSwing || 0) - dt);
      const sw = a.hitSwing > 0 ? Math.sin((1 - a.hitSwing / 0.35) * Math.PI) : 0;
      a.armR.rotation.x = -1.35 + sw * 1.9;
      a.armL.rotation.x = 0.25;
      a.legL.rotation.x *= 0.8;
      a.legR.rotation.x *= 0.8;
      a.zBob = 0;
    }
  }

  function recordDamage(hit, p) {
    const idx = hit.index;
    const prev = damageLog.get(idx) || { index: idx, type: hit.type || p.type, label: labelOf(p), amount: 0, tier: p.tier || 1, hp: p.hp, maxHp: maxHpOf(p), destroyed: false };
    prev.amount += Number(hit.amount) || 0;
    prev.hp = Number.isFinite(hit.hp) ? hit.hp : p.hp;
    prev.maxHp = Number.isFinite(hit.maxHp) ? hit.maxHp : maxHpOf(p);
    prev.destroyed = !!hit.destroyed || prev.hp <= 0;
    damageLog.set(idx, prev);
  }

  function setPlan(plan) {
    currentPlan = plan && typeof plan === 'object' ? { ...plan } : null;
    if (currentPlan && typeof currentPlan.kind === 'string' && currentPlan.kind) currentMode = currentPlan.kind;
    return currentPlan ? { ...currentPlan } : null;
  }

  function emitBreached(index, type) {
    if (breachEmitted) return;
    breachEmitted = true;
    const payload = { day: startedDay };
    if (Number.isInteger(index) && index >= 0) payload.index = index;
    if (type) payload.type = type;
    emit('raid:breached', payload);
  }

  function finalizeReport(reason) {
    if (reportSaved && report) return report;
    const damaged = [...damageLog.values()].map((d) => ({ ...d }));
    const lines = [];
    if (damaged.length) {
      for (const d of damaged) {
        const rest = d.destroyed ? ' DESTROYED — now rubble.' : ' (now ' + d.hp + '/' + d.maxHp + ').';
        lines.push('Raiders hit ' + d.label + ' (Tier ' + (d.tier || 1) + ') for ' + d.amount + ' hp.' + rest);
      }
    }
    if (stolen && stolen.amount > 0) lines.push('They broke in and stole ' + stolen.amount + ' ' + stolen.res + ' from your stash.');
    else if (breached) lines.push('They broke in, but your stash had nothing to take.');
    if (reason === 'died') lines.push('You went down before dawn. The raid stopped.');
    else if (reason === 'slain') lines.push('You drove the raiders off.');
    else if (reason === 'held' || reason === 'dawn') lines.push('They left at dawn. You held the base.');
    else if (breached) lines.push('They left after the break-in.');
    else if (!damaged.length) lines.push('Raiders left without breaking in.');
    if (!lines.length) lines.push('Raiders left.');
    report = normalizeReport({
      ok: true,
      reason: reason || 'raid',
      day: startedDay,
      forced: !!(opts.isForced && opts.isForced()),
      damaged,
      stolen: (stolen && stolen.amount > 0) ? { res: stolen.res, amount: stolen.amount, notSaved: !!stolen.notSaved } : null,
      lines: lines.slice(0, 12),
    });
    reportSaved = true;
    try { if (opts.onReport) opts.onReport(report); } catch (e) { /* save is best-effort */ }
    emit('raid:end', { day: startedDay, reason: report.reason, report: { ...report } });
    emit('raid:report', { report: { ...report } });
    return report;
  }

  function giveUp() {
    if (!active) return;
    if (!reportSaved) finalizeReport('held');
    for (const a of actors) {
      if (a.state !== 'leaving') beginLeaving(a);
    }
    phase = 'leaving';
    banner('Raiders gave up and are leaving.', 3.5);
  }

  function breachOrLeave() {
    breached = true;
    emitBreached(targetIndex, undefined);
    const pieces = piecesNow();
    const stash = intactStash(pieces);
    if (stash) {
      stashIndex = stash.index;
      phase = 'toStash';
      for (const a of actors) {
        a.state = 'toStash';
        const sp = actorStand(a, stash);
        a.standX = sp.x; a.standY = sp.y;
        a.path = null; a.pathIdx = 0;
      }
      banner('Raiders broke in — they are going for your stash!', 4);
      lastDamageNote = 'broken-in';
    } else {
      phase = 'leaving';
      for (const a of actors) beginLeaving(a);
      banner('Raiders broke in — no stash to take. They leave.', 4);
      finalizeReport('breach');
    }
  }

  function onBarrierDestroyed(piece, hit) {
    if (breached) return;
    breached = true;
    if (hit && hit.amount > 0) recordDamage(hit, piece);
    emitBreached(piece && piece.index, piece && piece.type);
    banner('Raiders broke the ' + labelOf(piece) + '! It is rubble now.', 4.5);
    breachOrLeave();
  }

  function hitBarrier(a, piece) {
    if (!piece || piece.hp <= 0) return;
    if (typeof opts.applyDamage !== 'function') return;
    let hit = null;
    try { hit = opts.applyDamage(piece.index, a.damage); } catch (e) { hit = null; }
    if (!hit || !hit.ok) {
      if (!lastDamageNote) {
        lastDamageNote = 'damage-failed';
        banner('Damage not saved — raiders could not hurt the ' + labelOf(piece) + '.', 3.5);
      }
      return;
    }
    emit('raid:hit', {
      day: startedDay,
      index: piece.index,
      type: hit.type || piece.type,
      amount: Number.isFinite(Number(hit.amount)) ? Number(hit.amount) : a.damage,
      hp: hit.hp,
      maxHp: Number.isFinite(Number(hit.maxHp)) ? Number(hit.maxHp) : maxHpOf(piece),
      destroyed: !!hit.destroyed,
    });
    if (hit.destroyed) {
      onBarrierDestroyed(piece, hit);
    } else {
      recordDamage(hit, piece);
    }
  }

  function beginLeaving(a) {
    a.state = 'leaving';
    a.leaveT = 0;
    const site = opts.getSite ? opts.getSite() : null;
    const c = siteCentre(site);
    let ux = a.x - c.x, uy = a.y - c.y;
    const l = Math.hypot(ux, uy);
    if (l < 1) {
      const ang = (a.leaveAngle != null ? a.leaveAngle : (a.index * 1.9 + 0.7));
      ux = Math.sin(ang); uy = Math.cos(ang);
    } else { ux /= l; uy /= l; }
    a.leaveX = c.x + ux * (RAIDER_SPAWN_RADIUS_M + 12);
    a.leaveY = c.y + uy * (RAIDER_SPAWN_RADIUS_M + 12);
  }

  function stealNow(a) {
    let res = null;
    try { res = opts.steal ? opts.steal() : null; } catch (e) { res = null; }
    stolen = res && typeof res === 'object' ? res : { res: null, amount: 0 };
    emit('raid:stolen', { day: startedDay, res: stolen.res || null, amount: Number(stolen.amount) || 0 });
    if (stolen.amount > 0) {
      banner('Raiders stole ' + stolen.amount + ' ' + stolen.res + ' from your stash! They leave.', 5);
    } else {
      banner('Raiders found your stash empty. They leave.', 4);
    }
    phase = 'leaving';
    for (const other of actors) beginLeaving(other);
    finalizeReport('breach');
  }

  function start(day, plan) {
    if (active) return false;
    let claimed = null;
    try { claimed = opts.getClaimedSiteId ? opts.getClaimedSiteId() : null; } catch (e) { claimed = null; }
    const site = opts.getSite ? opts.getSite() : null;
    if (!site || (!claimed && !(opts.isForced && opts.isForced()))) return false;
    startedDay = Math.max(1, Math.round(Number(day) || 1));
    const activePlan = plan !== undefined ? setPlan(plan) : (currentPlan ? { ...currentPlan } : null);
    const count = activePlan && Number.isFinite(Number(activePlan.wave))
      ? Math.max(1, Math.min(8, Math.round(Number(activePlan.wave))))
      : raidWaveSize(startedDay);
    currentMode = (activePlan && typeof activePlan.kind === 'string' && activePlan.kind)
      ? activePlan.kind : (opts.mode || 'raiders');
    currentInterval = activePlan && Number.isFinite(Number(activePlan.interval)) && Number(activePlan.interval) > 0
      ? Number(activePlan.interval) : RAIDER_HIT_INTERVAL;
    // Night length has grown (156-168 s) while the 2.5 s hit cadence did not:
    // cap the attack window to ~60-90 s of one-raider hits, shared across the
    // wave, so a kept-up gate/door holds. Night 10 keeps its finale pressure.
    const nightSeconds = Math.max(1, dayLengthFor(startedDay) * (1 - NIGHT_AT));
    const baseWindow = Math.max(60, Math.min(90, nightSeconds * 0.45));
    attackWindow = startedDay >= 10 ? 60 : baseWindow / Math.max(1, count);
    attackElapsed = 0;
    const c = siteCentre(site);
    actors = [];
    damageLog.clear();
    stolen = null;
    report = null;
    reportSaved = false;
    breached = false;
    stashIndex = -1;
    targetIndex = -1;
    lastDamageNote = '';
    stateTime = 0;
    raidClock = 0;
    breachEmitted = false;
    const pieces = piecesNow();
    const target = pickWeakestBarrier(pieces, c.x, c.y);
    targetIndex = target ? target.index : -1;
    const damage = activePlan && Number.isFinite(Number(activePlan.hitDamage))
      ? Math.max(1, Math.round(Number(activePlan.hitDamage))) : raidHitDamage(startedDay);
    const actorHp = raiderMaxHp(startedDay);
    for (let i = 0; i < count; i++) {
      let jitterAng = 0, jitterRad = 0;
      if (rng) { jitterAng = (rng.next() - 0.5) * 0.16; jitterRad = (rng.next() - 0.5) * 1.2; }
      const ang = (i / count) * Math.PI * 2 + ((startedDay % 5) * 0.43) + 0.35 + jitterAng;
      const sx = c.x + Math.sin(ang) * (RAIDER_SPAWN_RADIUS_M + jitterRad);
      const sy = c.y + Math.cos(ang) * (RAIDER_SPAWN_RADIUS_M + jitterRad);
      const mesh = makeActorMesh(i);
      group.add(mesh.group);
      const a = {
        index: i, x: sx, y: sy, spawnX: sx, spawnY: sy, spawnAngle: ang,
                group: mesh.group, legL: mesh.legL, legR: mesh.legR, armL: mesh.armL, armR: mesh.armR,
        materials: mesh.materials, sharedModel: !!mesh.sharedModel,
        mixer: mesh.mixer || null, actions: mesh.actions || null, clipRoot: mesh.clipRoot || null,
        telegraphRing: mesh.telegraphRing || null,
        currentAnim: '', pointT: 0, state: 'walking', hitCd: 0.25 + i * 0.33, hitSwing: 0,
        huntT: 0, telegraphT: 0, hitReactT: 0, oneShotT: 0,
        walkPhase: i * 1.7, zBob: 0, vx: 0, vy: 0, damage, targetIndex: target ? target.index : -1,
        standX: sx, standY: sy, leaveT: 0, leaveAngle: ang,
        hp: actorHp, maxHp: actorHp, kvx: 0, kvy: 0, slowT: 0, slowMult: 1,
        path: null, pathIdx: 0,
      };
      if (target) {
        let chosen = target;
        const stand = standForPiece(target, sx, sy, i);
        let path = planPath(sx, sy, stand.x, stand.y, obstaclesFor(target.index, pieces));
        if (!path) {
          const alt = findReachableTarget(a, pieces);
          if (alt) {
            chosen = alt.target;
            a.targetIndex = chosen.index;
            a.standX = alt.stand.x;
            a.standY = alt.stand.y;
            a.path = alt.path;
            a.pathIdx = 0;
          } else {
            a.standX = stand.x;
            a.standY = stand.y;
            a.path = [{ x: stand.x, y: stand.y }];
            a.pathIdx = 0;
          }
        } else {
          a.standX = stand.x;
          a.standY = stand.y;
          a.path = path;
          a.pathIdx = 0;
        }
      }
      syncActorPosition(a, 0);
      face(a, c.x, c.y, 0);
      if (a.mixer) playActorClip(a, 'Idle');
      actors.push(a);
    }
    // If every actor fell back to a blocking fence/gate, make the HUD target
    // point at a real barrier they are hitting instead of the unreachable one.
    if (target && actors.length && !actors.some((a) => a.targetIndex === target.index)) {
      const firstReal = actors.find((a) => a.targetIndex >= 0);
      if (firstReal) targetIndex = firstReal.targetIndex;
    }
    active = true;
    phase = target ? 'walking' : (intactStash(pieces) ? 'toStash' : 'idle');
    if (phase === 'toStash') {
      breached = true;
      emitBreached();
      const stash = intactStash(pieces);
      stashIndex = stash ? stash.index : -1;
      for (const a of actors) {
        a.state = 'toStash';
        a.path = null; a.pathIdx = 0;
        if (stash) {
          const sp = actorStand(a, stash);
          a.standX = sp.x; a.standY = sp.y;
        }
      }
      banner('Raiders are here — your base has no barriers. They walk in.', 4);
    } else if (phase === 'idle') {
      for (const a of actors) {
        a.state = 'idle';
        a.standX = c.x + Math.sin(a.spawnAngle + 1.2) * 2.2;
        a.standY = c.y + Math.cos(a.spawnAngle + 1.2) * 2.2;
      }
      banner('Raiders are prowling your empty base.', 3.5);
    } else {
      banner('Night raid — ' + count + ' raiders are coming for your base!', 4);
    }
    emit('raid:start', {
      day: startedDay,
      wave: count,
      kind: currentMode,
      ...(targetIndex >= 0 ? { targetIndex } : {}),
    });
    return true;
  }

  // Player melee/gun hits against live raiders. req = {x, y, facing, range,
  // arc, damage, knockback, maxTargets}. Returns {hits, kills, hitX, hitY,
  // impact, knockback} with the strongest impact and actual push applied.
  function hurtAt(req = {}) {
    const range = Math.max(0.1, Number(req.range) || 2.2);
    const arc = Number.isFinite(Number(req.arc)) ? Math.max(0, Number(req.arc)) : 1;
    const damage = Math.max(1, Math.round(Number(req.damage) || 1));
    const knock = Math.max(0, Number(req.knockback) || 0);
    const maxTargets = Math.max(1, Math.min(8, Math.round(Number(req.maxTargets) || 1)));
    const px = Number(req.x) || 0, py = Number(req.y) || 0;
    const facing = Number(req.facing) || 0;
    const fx = Math.sin(facing), fy = Math.cos(facing);
    const cosArc = Math.cos(arc);
    const cands = [];
    for (const a of actors) {
      if (!a) continue;
      const dx = a.x - px, dy = a.y - py;
      const d = Math.hypot(dx, dy);
      if (d > range) continue;
      if (d > 1e-4) {
        const dot = (dx * fx + dy * fy) / d;
        if (dot < cosArc) continue;
      }
      cands.push({ a, dx, dy, d });
    }
    cands.sort((u, v) => u.d - v.d);
    const picked = cands.slice(0, maxTargets);
    let hits = 0, kills = 0, hitX = null, hitY = null;
    let strongest = 0, knockMax = 0;
    for (const c of picked) {
      const a = c.a;
      if (actors.indexOf(a) < 0) continue;
      const impact = hitImpact(damage, a.maxHp);
      if (impact > strongest) strongest = impact;
      a.hp = Math.max(0, (Number(a.hp) || 0) - damage);
      hits++;
      if (hitX === null) { hitX = a.x; hitY = a.y; }
      emit('raid:down', { day: startedDay, index: a.index, hp: a.hp, killed: a.hp <= 0 });
      if (a.hp <= 0) {
        kills++;
        const at = actors.indexOf(a);
        if (at >= 0) actors.splice(at, 1);
        disposeActor(a);
        try { if (typeof opts.onActorDown === 'function') opts.onActorDown({ index: a.index, x: a.x, y: a.y }); } catch (e) { /* drop best-effort */ }
      } else {
        const l = c.d > 1e-4 ? c.d : 1;
        const ux = c.d > 1e-4 ? c.dx / l : fx;
        const uy = c.d > 1e-4 ? c.dy / l : fy;
        const push = knock * impact;
        if (push > knockMax) knockMax = push;
        a.kvx = (a.kvx || 0) + ux * push;
        a.kvy = (a.kvy || 0) + uy * push;
        a.path = null;
        a.pathIdx = 0;
        if (a.state === 'attacking') a.state = 'walking';
        a.hitSwing = 0;
        a.pointT = 0;
        a.hitReactT = 0.38;
        playActorClip(a, 'HitReact', { restart: true });
      }
    }
    if (hits && !actors.length && active) {
      active = false;
      phase = 'done';
      finalizeReport('slain');
    }
    return { hits, kills, hitX, hitY, impact: strongest, knockback: knockMax };
  }

  function actorClipTime(a) {
    const act = a.currentAnim && a.actions ? a.actions[a.currentAnim] : null;
    return act ? +act.time.toFixed(3) : null;
  }

  function listActors() {
    return actors.map((a) => ({
      index: a.index, x: a.x, y: a.y, hp: a.hp, maxHp: a.maxHp, state: a.state,
      anim: a.currentAnim || '', animTime: actorClipTime(a),
    }));
  }

  function speedFor(a, base) {
    return base * (a && a.slowT > 0 ? Math.max(0.1, Number(a.slowMult) || 0.5) : 1);
  }

  // Trap effects from siege.js: damage hurts raiders at the trapped barrier,
  // slow halves their speed for a few seconds, alarm interrupts their swings.
  function applyTrapEffect(effect, x, y, opts = {}) {
    if (!active || !actors.length) return { hits: 0, kills: 0, slowed: 0, alarmed: 0 };
    const px = Number(x) || 0, py = Number(y) || 0;
    const radius = Math.max(0.5, Number(opts.radius) || 4.5);
    if (effect === 'damage') {
      const res = hurtAt({
        x: px, y: py, facing: 0, range: radius, arc: Math.PI,
        damage: Math.max(1, Math.round(Number(opts.amount) || 15)),
        knockback: 0.6, maxTargets: 4,
      });
      return { hits: res.hits, kills: res.kills, slowed: 0, alarmed: 0 };
    }
    let slowed = 0, alarmed = 0;
    const alarmRadius = effect === 'alarm' ? Math.max(radius, Number(opts.alertRadius) || 18) : radius;
    for (const a of actors) {
      if (!a) continue;
      const d = Math.hypot(a.x - px, a.y - py);
      if (d > alarmRadius) continue;
      if (effect === 'slow') {
        a.slowT = Math.max(a.slowT || 0, Math.max(0.5, Number(opts.seconds) || 3));
        a.slowMult = Math.min(a.slowMult || 1, Math.max(0.1, Math.min(1, Number(opts.speedMult) || 0.5)));
        slowed++;
      } else if (effect === 'alarm') {
        a.hitCd = Math.max(a.hitCd || 0, 1.2);
        a.hitReactT = Math.max(a.hitReactT || 0, 0.4);
        if (a.state === 'attacking') { a.state = 'walking'; a.path = null; a.pathIdx = 0; }
        alarmed++;
      }
    }
    return { hits: 0, kills: 0, slowed, alarmed };
  }

  function update(dt) {
    if (!active) return;
    const step = Math.max(0, Math.min(0.5, Number(dt) || 0));
    if (step <= 0) return;
    stateTime += step;
    raidClock += step;
    let pieces = piecesNow();
    const site = opts.getSite ? opts.getSite() : null;
    const c = siteCentre(site);
    const byIndex = new Map(pieces.map((p) => [p.index, p]));
    const anyAttacking = actors.some((a) => a && a.state === 'attacking');

    if (phase === 'walking' || phase === 'attacking') {
      let target = targetIndex >= 0 ? byIndex.get(targetIndex) : null;
      if (target && target.hp <= 0) {
        onBarrierDestroyed(target, { index: target.index, type: target.type, amount: 0, hp: 0, maxHp: maxHpOf(target), destroyed: true });
      } else if (!target) {
        if (!breached) breachOrLeave();
      }
    }

    const roster = actors.slice();
    for (const a of roster) {
      if (!a || actors.indexOf(a) < 0) continue;
      if (a.slowT > 0) a.slowT = Math.max(0, a.slowT - step);
      if (a.kvx || a.kvy) {
        moveBodyWithCollision(a, a.kvx * step, a.kvy * step, ACTOR_CLEARANCE, collideBody);
        const damp = Math.exp(-6 * step);
        a.kvx *= damp; a.kvy *= damp;
        if (Math.abs(a.kvx) + Math.abs(a.kvy) < 0.05) { a.kvx = 0; a.kvy = 0; }
      }
      const staggered = !!(a.kvx || a.kvy)
        && Math.hypot(a.kvx || 0, a.kvy || 0) > 0.05;
      const pl = playerNow();
      if (!staggered && pl && Number.isFinite(pl.x) && a.state !== 'leaving' && a.state !== 'toStash') {
        const dist = Math.hypot(pl.x - a.x, pl.y - a.y);
        const hunting = a.state === 'hunting' || a.state === 'telegraph';
        if (raiderShouldAggro(dist, !!pl.crouch, hunting)) {
          if (!hunting) {
            a.state = dist < 1.85 ? 'telegraph' : 'hunting';
            a.telegraphT = RAIDER_TELEGRAPH;
            a.path = null;
            banner('Raider spotted you — dodge or swing', 2.2);
          }
        } else if (hunting) {
          a.state = 'walking';
          a.path = null;
        }
      }
      if (staggered) {
        const focus = (a.state === 'toStash' && stashIndex >= 0)
          ? byIndex.get(stashIndex)
          : byIndex.get(a.targetIndex != null ? a.targetIndex : targetIndex);
        const fp = focus ? footprintOf(focus) : null;
        if (fp) face(a, fp.cx, fp.cy, step);
        else if (a.state === 'leaving') face(a, a.leaveX, a.leaveY, step);
        syncActorPosition(a, step);
      } else if (a.state === 'hunting' || a.state === 'telegraph') {
        const prey = playerNow();
        if (!prey) { a.state = 'walking'; }
        else {
          const dx = prey.x - a.x, dy = prey.y - a.y;
          const dist = Math.hypot(dx, dy) || 1;
          face(a, prey.x, prey.y, step, true);
          if (a.state === 'telegraph' || dist < 1.85) {
            a.state = 'telegraph';
            a.telegraphT = Math.max(0, (a.telegraphT || RAIDER_TELEGRAPH) - step);
            a.vx = 0; a.vy = 0;
            syncActorPosition(a, step);
            if (a.telegraphT <= 0 && dist < 2.05) {
              hitPlayer({ damage: RAIDER_PLAYER_DAMAGE, x: a.x, y: a.y, index: a.index });
              a.telegraphT = RAIDER_TELEGRAPH + 0.55;
              a.hitSwing = 0.35;
            } else if (dist >= 2.05) {
              a.state = 'hunting';
            }
          } else {
            moveToward(a, prey.x, prey.y, speedFor(a, RAIDER_CHASE_SPEED), step);
            syncActorPosition(a, step);
          }
        }
      } else if (a.state === 'walking') {
        const target = byIndex.get(a.targetIndex != null ? a.targetIndex : targetIndex);
        if (!target || target.hp <= 0) { a.state = phase === 'toStash' ? 'toStash' : 'leaving'; if (a.state === 'leaving') beginLeaving(a); }
        else {
          if (a.standX == null) {
            const sp = standForPiece(target, a.x, a.y, a.index);
            a.standX = sp.x; a.standY = sp.y; a.path = null;
          }
          if (!Array.isArray(a.path) || !a.path.length) {
            const tidx = a.targetIndex != null ? a.targetIndex : targetIndex;
            a.path = planPath(a.x, a.y, a.standX, a.standY, obstaclesFor(tidx, pieces)) || [{ x: a.standX, y: a.standY }];
            a.pathIdx = 0;
          }
          if (a.pathIdx == null) a.pathIdx = 0;
          if (a.pathIdx >= a.path.length) a.pathIdx = a.path.length - 1;
          const wp = a.path[a.pathIdx];
          const remain = moveToward(a, wp.x, wp.y, speedFor(a, RAIDER_WALK_SPEED), step);
          face(a, wp.x, wp.y, step);
          syncActorPosition(a, step);
          if (remain <= 0.12) {
            if (a.pathIdx < a.path.length - 1) a.pathIdx += 1;
            else if (Math.hypot(a.x - a.standX, a.y - a.standY) <= 0.25) {
              a.state = 'attacking';
              a.hitCd = Math.min(a.hitCd, 0.25);
              if (phase === 'walking') phase = 'attacking';
            }
          }
        }
      } else if (a.state === 'attacking') {
        const target = byIndex.get(a.targetIndex != null ? a.targetIndex : targetIndex);
        if (!target || target.hp <= 0) {
          if (!breached) onBarrierDestroyed(target || {}, { index: target ? target.index : -1, type: target ? target.type : '', amount: 0, hp: 0, maxHp: target ? maxHpOf(target) : 1, destroyed: true });
          a.state = phase === 'toStash' ? 'toStash' : 'leaving';
          if (a.state === 'leaving') beginLeaving(a);
        } else {
          const fp = footprintOf(target);
          if (fp) face(a, fp.cx, fp.cy, step);
          a.hitCd -= step;
          if (a.hitCd <= 0) {
            a.hitCd = currentInterval;
            a.hitSwing = 0.35;
            if (a.actions && (a.actions.MeleeSwing || a.actions.Point)) {
              const swing = a.actions.MeleeSwing ? 'MeleeSwing' : 'Point';
              const clip = a.actions[swing].getClip ? a.actions[swing].getClip() : null;
              playActorClip(a, swing, { restart: true });
              a.pointT = (clip && clip.duration) || 1.2;
            }
            hitBarrier(a, target);
            if (actors.indexOf(a) < 0) continue;
          }
          syncActorPosition(a, step);
        }
      } else if (a.state === 'toStash') {
        const stash = stashIndex >= 0 ? byIndex.get(stashIndex) : intactStash(pieces);
        if (!stash || stash.hp <= 0) {
          phase = 'leaving';
          for (const o of actors) if (o.state !== 'leaving') beginLeaving(o);
          finalizeReport('breach');
        } else {
          const fp = footprintOf(stash);
          if (fp) face(a, fp.cx, fp.cy, step);
          const remain = moveToward(a, a.standX, a.standY, speedFor(a, RAIDER_WALK_SPEED), step);
          syncActorPosition(a, step);
          if (remain <= 0.4) {
            stealNow(a);
            break;
          }
        }
      } else if (a.state === 'idle') {
        const remain = moveToward(a, a.standX, a.standY, speedFor(a, RAIDER_WALK_SPEED * 0.7), step);
        face(a, a.standX, a.standY, step);
        syncActorPosition(a, step);
        if (remain <= 0.2) a.state = 'waiting';
      } else if (a.state === 'waiting') {
        a.vx = 0; a.vy = 0;
        a.legL.rotation.x *= 0.8; a.legR.rotation.x *= 0.8;
        a.group.rotation.y += step * 0.4;
        syncActorPosition(a, step);
      } else if (a.state === 'leaving') {
        a.leaveT += step;
        const remain = moveToward(a, a.leaveX, a.leaveY, speedFor(a, RAIDER_LEAVE_SPEED), step);
        face(a, a.leaveX, a.leaveY, step);
        syncActorPosition(a, step);
        if (remain <= 0.4 || a.leaveT > 22) {
          const at = actors.indexOf(a);
          if (at >= 0) actors.splice(at, 1);
          disposeActor(a);
        }
      }
    }

    for (const a of actors) {
      const moving = a.state === 'walking' || a.state === 'toStash'
        || a.state === 'leaving' || a.state === 'idle' || a.state === 'hunting';
      const speed = speedFor(a, a.state === 'leaving' ? RAIDER_LEAVE_SPEED
        : a.state === 'hunting' ? RAIDER_CHASE_SPEED
        : (a.state === 'idle' ? RAIDER_WALK_SPEED * 0.7 : RAIDER_WALK_SPEED));
      tickActorClip(a, moving, speed, step);
      if (a.mixer) a.mixer.update(step);
    }

    if (active && anyAttacking) {
      attackElapsed += step;
      if (attackElapsed >= attackWindow) giveUp();
    }

    if (!actors.length) {
      active = false;
      phase = 'done';
    }
  }

  function atDawn() {
    if (!active) return null;
    if (!reportSaved) finalizeReport('held');
    for (const a of actors) {
      if (a.state !== 'leaving') beginLeaving(a);
    }
    phase = 'leaving';
    return report;
  }

  function atDeath() {
    if (reportSaved && report) return report;
    if (!active) return null;
    finalizeReport(breached ? 'breach' : 'died');
    return report;
  }

  function clear() {
    for (const a of actors) disposeActor(a);
    actors = [];
    active = false;
    phase = 'idle';
    targetIndex = -1;
    stashIndex = -1;
    breached = false;
    stolen = null;
    report = null;
    reportSaved = false;
    breachEmitted = false;
    currentPlan = null;
    currentMode = opts.mode || 'raiders';
    currentInterval = RAIDER_HIT_INTERVAL;
    attackElapsed = 0;
    damageLog.clear();
    lastDamageNote = '';
  }

  function hudLine() {
    if (!active) return '';
    const pieces = piecesNow();
    const target = targetIndex >= 0 ? pieces.find((p) => p.index === targetIndex) : null;
    if (actors.some((a) => a.state === 'telegraph')) return 'Raider winding up — dodge or swing!';
    if (actors.some((a) => a.state === 'hunting')) return 'Raider spotted you — dodge, swing, or skate clear';
    if (phase === 'walking') return 'Night raid — ' + actors.length + ' raiders heading for your base!';
    if (phase === 'attacking' && target) return 'Night raid — raiders hitting ' + labelOf(target) + ' (' + Math.round(target.hp) + '/' + maxHpOf(target) + ')';
    if (phase === 'toStash') return 'Raiders broke in — protect your stash!';
    if (phase === 'idle' || phase === 'waiting') return 'Night raid — raiders are at your base!';
    if (phase === 'leaving') {
      if (stolen && stolen.amount > 0) return 'Raiders stole ' + stolen.amount + ' ' + stolen.res + ' and are leaving!';
      if (breached) return 'Raiders are leaving after breaking in.';
      return 'Raiders are leaving.';
    }
    return '';
  }

  function state() {
    const pieces = piecesNow();
    const target = targetIndex >= 0 ? pieces.find((p) => p.index === targetIndex) : null;
    const c = siteCentre(opts.getSite ? opts.getSite() : null);
    return {
      active, phase, day: startedDay, wave: actors.length,
      mode: currentMode, kind: currentMode, interval: currentInterval,
      plan: currentPlan ? { ...currentPlan } : null,
      targetIndex, targetType: target ? target.type : null,
      targetHp: target ? target.hp : null, targetMaxHp: target ? maxHpOf(target) : null,
      breached, stolen: stolen ? { ...stolen } : null,
      reportSaved, report: report ? { ...report } : null,
      actors: actors.map((a) => ({
        index: a.index, state: a.state,
        x: +a.x.toFixed(2), y: +a.y.toFixed(2),
        hp: a.hp, maxHp: a.maxHp,
        dist: +Math.hypot(a.x - c.x, a.y - c.y).toFixed(2),
        anim: a.currentAnim || '', animTime: actorClipTime(a),
      })),
    };
  }

  return {
    group,
    setPlan,
    start,
    update,
    hurtAt,
    applyTrapEffect,
    listActors,
    atDawn,
    atDeath,
    clear,
    hudLine,
    state,
    isActive: () => active,
    getReport: () => (report ? { ...report } : null),
  };
}

// F4a combat feel, enemy kinds, soft aim lock and hit-direction helpers.
// Pure logic: no DOM, no three.js. game.js renders the drill units and wires
// the phone controls; tests drive this module directly.
//
// Skills used: game-feel (wind-up hold, hit-stop floor at phone scale,
// knockback/stagger/down weight, squash on the tell), game-ui-ux (25 degree
// soft aim lock, reticle state, reload reachable on touch, readable health and
// down countdown), pstack-agent-direction (small verified slices).

export const PHONE_FEEL = Object.freeze({
  windupSec: 0.45,        // enemy hold with a colour/pose tell before any hit lands
  downSec: 2.0,           // player down state before the death card
  staggerSec: 0.65,       // heavy hit: target stops acting and slides
  fallSec: 0.25,          // downed enemy falls over
  downStaySec: 0.9,       // fallen enemy stays on the ground before it is removed
  knockbackScale: 1.2,    // m/s added per unit of weapon knockback
  heavyKnockback: 4.5,    // weapon knockback at or above this = heavy hit
  heavyImpact: 1.05,      // or impact at or above this
  edgeFlashMs: 420,
  aimLockConeDeg: 25,     // full cone width; half-angle 12.5 degrees
  aimLockRangeM: 14,
  aimTurnRate: 2.6,       // rad/s soft turn onto a locked target
  arrowHitPercent: 40,
});

// Three enemy kinds. Each one has its own silhouette, model and sound. All
// models already exist in the repo (models/hollow-swarm, models/raider-night,
// models/npc-shepherd); the box figure is the fallback when a GLB is missing.
export const ENEMY_KINDS = Object.freeze({
  hallow: Object.freeze({
    id: 'hallow', label: 'Hallow', hp: 3, speed: 1.55, radius: 0.45,
    windupSec: PHONE_FEEL.windupSec, hitDamage: 8, reach: 1.9, hitRange: 2.15,
    cooldown: 1.1, stopsAtNoise: true, noiseSec: 1.2, grabs: true,
    cue: 'hollow-aggro', shotCue: null, modelId: 'hollow-swarm',
    fallbackModel: 'box Hollow (hunched, long arms, pale head, red eyes)',
    fallbackColor: 0x3d4a3a, fallbackEye: 0xb35c3e,
    pose: 'arms up', silhouette: 'tall hunched body, long arms, pale head, low red eyes',
  }),
  raider: Object.freeze({
    id: 'raider', label: 'Raider', hp: 2, speed: 2.4, radius: 0.45,
    windupSec: PHONE_FEEL.windupSec, hitDamage: 9, keepMin: 6, keepMax: 11,
    shotRange: 13, cooldown: 1.6, gun: 'pistol',
    cue: null, shotCue: 'shot-pistol', modelId: 'raider-night',
    fallbackModel: 'box raider (hooded, short jacket, red strap, long pipe arm)',
    fallbackColor: 0x6a3546, fallbackEye: 0xede3cc,
    pose: 'pistol raised', silhouette: 'hooded, short jacket, red chest strap, one long pipe arm',
  }),
  shepherd: Object.freeze({
    id: 'shepherd', label: 'Shepherd', hp: 3, speed: 2.0, radius: 0.48,
    windupSec: PHONE_FEEL.windupSec, hitDamage: 11, holdMin: 4, holdMax: 10,
    shotRange: 12, cooldown: 1.9, gun: 'rifle', patrolRadius: 2.2,
    cue: null, shotCue: 'shot-rifle', modelId: 'npc-shepherd',
    fallbackModel: 'box Shepherd (broad coat, pale face)',
    fallbackColor: 0x4a4034, fallbackEye: 0xede3cc,
    pose: 'rifle levelled', silhouette: 'broad dark coat, pale face, long rifle held across the body',
  }),
});

export const ENEMY_KIND_IDS = Object.freeze(Object.keys(ENEMY_KINDS));

export function enemyKind(id) {
  return ENEMY_KINDS[id] || null;
}

// One recorded sound per kind: Hallow growls on its wind-up, the Raider's
// pistol cracks on release, the Shepherd's rifle cracks on release.
export function kindCue(kindId, phase) {
  const k = ENEMY_KINDS[kindId];
  if (!k) return null;
  if (phase === 'windup') return k.cue || null;
  if (phase === 'act') return k.shotCue || k.cue || null;
  return null;
}

// Colour and pose tell during the wind-up hold. The tell is a muted rust ring
// that fills with the hold, plus a body lean. No saturated colour.
export function windupTell(kindId, windupT, holdSec) {
  const k = ENEMY_KINDS[kindId] || ENEMY_KINDS.hallow;
  const hold = Math.max(0.05, Number(holdSec) || k.windupSec);
  const t = Math.max(0, Math.min(1, 1 - (Number(windupT) || 0) / hold));
  return {
    holding: (Number(windupT) || 0) > 0,
    progress: t,
    color: '#B35C3E',
    ringScale: 0.8 + 0.5 * t,
    ringOpacity: 0.2 + 0.65 * t,
    lean: 0.12 + 0.26 * t,
    pose: k.pose,
  };
}

// Hit weight: a landed hit always pushes the target back; a heavy hit also
// staggers; hp 0 downs the target (it falls and is removed after the stay).
export function hitWeight(req = {}) {
  const impact = Math.max(0, Number(req.impact) || 0);
  const knockback = Math.max(0, Number(req.knockback) || 0);
  const hpAfter = Number(req.hpAfter);
  const heavy = knockback >= PHONE_FEEL.heavyKnockback || impact >= PHONE_FEEL.heavyImpact;
  const push = knockback > 0 ? knockback * PHONE_FEEL.knockbackScale : (heavy ? 4.2 : 2.2);
  return {
    heavy,
    push,
    stagger: heavy,
    down: Number.isFinite(hpAfter) && hpAfter <= 0,
  };
}

// One short swing arc cue: shown from the start of the swing for a short beat
// after the hit frame so a phone player sees where the swing went.
export function swingArcCue(attackT, swingDur, hitTime) {
  const dur = Math.max(0.05, Number(swingDur) || 0.3);
  const hit = Math.max(0, Number(hitTime) || 0);
  const t = Number(attackT);
  if (!(t >= 0)) return { visible: false, t01: 0, fade: 0 };
  const end = Math.min(dur, hit + 0.14);
  if (t > end) return { visible: false, t01: 1, fade: 0 };
  const t01 = Math.max(0, Math.min(1, t / dur));
  const fade = Math.max(0, 1 - Math.max(0, t - hit) / Math.max(0.04, end - hit));
  return { visible: true, t01, fade };
}

// Soft aim lock: the nearest living target inside a 25 degree cone (full
// width, 12.5 degrees each side) within 14 m of the aim direction.
export function aimLock(facing, px, py, targets, opts = {}) {
  const coneDeg = Number.isFinite(Number(opts.coneDeg)) ? Number(opts.coneDeg) : PHONE_FEEL.aimLockConeDeg;
  const rangeM = Number.isFinite(Number(opts.rangeM)) ? Number(opts.rangeM) : PHONE_FEEL.aimLockRangeM;
  const half = (coneDeg * Math.PI / 180) / 2;
  const yaw = Number(facing) || 0;
  const fx = Math.sin(yaw), fy = Math.cos(yaw);
  const x0 = Number(px) || 0, y0 = Number(py) || 0;
  let best = null;
  if (!Array.isArray(targets)) return null;
  for (let i = 0; i < targets.length; i++) {
    const t = targets[i];
    if (!t || !Number.isFinite(Number(t.x)) || !Number.isFinite(Number(t.y))) continue;
    if (Number.isFinite(Number(t.hp)) && Number(t.hp) <= 0) continue;
    if (t.down || t.dead) continue;
    const dx = Number(t.x) - x0, dy = Number(t.y) - y0;
    const d = Math.hypot(dx, dy);
    if (d > rangeM) continue;
    if (d > 0.05) {
      const cosA = Math.max(-1, Math.min(1, (dx * fx + dy * fy) / d));
      const angle = Math.acos(cosA);
      if (angle > half) continue;
      const cand = { index: Number.isFinite(Number(t.index)) ? Number(t.index) : i,
        x: Number(t.x), y: Number(t.y), dist: d, angleDeg: angle * 180 / Math.PI,
        bearing: Math.atan2(dx, dy), kind: t.kind || null };
      if (!best || d < best.dist) best = cand;
    } else {
      const cand = { index: Number.isFinite(Number(t.index)) ? Number(t.index) : i,
        x: Number(t.x), y: Number(t.y), dist: 0, angleDeg: 0,
        bearing: Math.atan2(dx, dy), kind: t.kind || null };
      if (!best || d < best.dist) best = cand;
    }
  }
  return best;
}

// Bearing (radians, 0 = straight ahead, + right) from the player to a hit
// source, wrapped to (-PI, PI].
export function hitBearing(sx, sy, px, py, facing) {
  let b = Math.atan2((Number(sx) || 0) - (Number(px) || 0), (Number(sy) || 0) - (Number(py) || 0))
    - (Number(facing) || 0);
  while (b > Math.PI) b -= Math.PI * 2;
  while (b <= -Math.PI) b += Math.PI * 2;
  return b;
}

// Red edge flash from the hit direction. `deg` is the CSS linear-gradient
// angle: the red starts on the edge the hit came from (front = top of screen).
export function edgeFlash(sx, sy, px, py, facing) {
  const b = hitBearing(sx, sy, px, py, facing);
  const bearingDeg = b * 180 / Math.PI;
  const deg = (180 + bearingDeg + 360) % 360;
  const abs = Math.abs(bearingDeg);
  const side = abs <= 45 ? 'front' : abs >= 135 ? 'back' : (bearingDeg > 0 ? 'right' : 'left');
  return { deg: Math.round(deg), side, bearingDeg: Math.round(bearingDeg), ms: PHONE_FEEL.edgeFlashMs };
}

// Player down countdown text. Two seconds, one decimal, readable at arm's length.
export function downState(remaining) {
  const t = Math.max(0, Number(remaining) || 0);
  return { text: 'DOWN ' + t.toFixed(1), remaining: t, frac: Math.max(0, Math.min(1, t / PHONE_FEEL.downSec)) };
}

// Reload button state on touch: shown only while a gun is held; label says
// what the tap does.
export function reloadButton(info = {}) {
  const gunOut = !!info.gunOut;
  const cap = Math.max(0, Math.round(Number(info.cap) || 0));
  const ammo = Math.max(0, Math.round(Number(info.ammo) || 0));
  const reloadT = Math.max(0, Number(info.reloadT) || 0);
  const reloadDur = Math.max(0.01, Number(info.reloadDur) || 1);
  const reloading = reloadT > 0;
  const visible = gunOut;
  let label = 'Reload';
  if (reloading) label = '…';
  else if (ammo <= 0) label = 'Reload';
  else if (ammo < cap) label = 'Reload';
  return {
    visible,
    label,
    reloading,
    progress: reloading ? Math.max(0, Math.min(1, 1 - reloadT / reloadDur)) : 0,
    ready: gunOut && !reloading && ammo < cap,
    empty: ammo <= 0,
  };
}

// Soft turn step toward a locked target (radians/frame at dt seconds).
export function aimTurn(facing, targetBearing, dt) {
  const rate = PHONE_FEEL.aimTurnRate * Math.max(0, Number(dt) || 0);
  let d = Number(targetBearing) - (Number(facing) || 0);
  while (d > Math.PI) d -= Math.PI * 2;
  while (d <= -Math.PI) d += Math.PI * 2;
  if (Math.abs(d) <= rate) return Number(targetBearing);
  return (Number(facing) || 0) + Math.sign(d) * rate;
}

// ---- drill fight: one small enemy group that can be staged and fought ----
// Pure state machine. game.js draws the figures and applies player damage;
// the drill never touches the mission, reward or journal paths.
export function createDrillFight(opts = {}) {
  const collide = typeof opts.collide === 'function' ? opts.collide : null;
  const units = [];
  let nextId = 1;

  function spawn(kindId, x, y, o = {}) {
    const k = ENEMY_KINDS[kindId];
    if (!k) return null;
    if (collide) {
      const push = collide(x, y, k.radius);
      if (Array.isArray(push) && push[2]) { x += push[0]; y += push[1]; }
    }
    const u = {
      id: nextId++, kind: k.id, x: Number(x) || 0, y: Number(y) || 0,
      homeX: Number(x) || 0, homeY: Number(y) || 0,
      hp: k.hp, maxHp: k.hp, radius: k.radius,
      facing: Number(o.facing) || 0, targetFacing: Number(o.facing) || 0,
      kvx: 0, kvy: 0, windupT: 0, windup: false, cooldown: 0,
      staggerT: 0, hitT: 0, downT: 0, down: false, fall: 0,
      patrolAngle: Number(o.patrolAngle) || 0, moving: false, idleT: 0, alive: true,
    };
    units.push(u);
    return u;
  }

  function liveUnits() {
    return units.filter((u) => u.alive);
  }

  function listActors() {
    return units.map((u, i) => ({ index: i, id: u.id, kind: u.kind, x: u.x, y: u.y,
      hp: u.hp, maxHp: u.maxHp, down: u.down, windup: u.windup, windupT: u.windupT,
      hitting: u.hitT > 0, staggerT: u.staggerT, alive: u.alive }));
  }

  function startWindup(u, ctx) {
    const k = ENEMY_KINDS[u.kind];
    u.windup = true;
    u.windupT = k.windupSec;
    if (typeof opts.onCue === 'function') opts.onCue(u.kind, 'windup', u);
    void ctx;
  }

  function release(u, ctx) {
    const k = ENEMY_KINDS[u.kind];
    u.windup = false;
    u.windupT = 0;
    u.cooldown = k.cooldown;
    if (k.grabs) {
      const d = Math.hypot(ctx.px - u.x, ctx.py - u.y);
      if (d <= k.hitRange && typeof opts.onPlayerHit === 'function') {
        opts.onPlayerHit(u.kind, k.hitDamage, u.x, u.y, 'grab');
      }
      return;
    }
    if (typeof opts.onCue === 'function') opts.onCue(u.kind, 'act', u);
    if (typeof opts.onPlayerHit === 'function') opts.onPlayerHit(u.kind, k.hitDamage, u.x, u.y, 'shot');
  }

  function moveBody(u, dx, dy) {
    if (collide) {
      u.x += dx; u.y += dy;
      const push = collide(u.x, u.y, u.radius);
      if (Array.isArray(push) && push[2]) { u.x += push[0]; u.y += push[1]; }
    } else {
      u.x += dx; u.y += dy;
    }
  }

  // ctx = { px, py, noiseAge, dt }  (noiseAge: seconds since the last loud
  // noise such as a swing or a shot).
  function tick(dt, ctx = {}) {
    const step = Math.max(0, Math.min(0.1, Number(dt) || 0));
    if (!(step > 0)) return;
    const px = Number(ctx.px) || 0, py = Number(ctx.py) || 0;
    const noiseAge = Number.isFinite(Number(ctx.noiseAge)) ? Number(ctx.noiseAge) : 99;
    const c = { px, py, dt: step };
    for (const u of units) {
      if (!u.alive) continue;
      const k = ENEMY_KINDS[u.kind];
      u.hitT = Math.max(0, u.hitT - step);
      // Knockback slide always runs: a hit pushes the target back.
      if (Math.abs(u.kvx) + Math.abs(u.kvy) > 0.02) {
        moveBody(u, u.kvx * step, u.kvy * step);
        const damp = Math.exp(-7 * step);
        u.kvx *= damp; u.kvy *= damp;
      } else { u.kvx = 0; u.kvy = 0; }
      if (u.down) {
        u.downT = Math.max(0, u.downT - step);
        u.fall = Math.min(1, u.fall + step / PHONE_FEEL.fallSec);
        if (u.downT <= 0) u.alive = false;
        continue;
      }
      u.staggerT = Math.max(0, u.staggerT - step);
      u.cooldown = Math.max(0, u.cooldown - step);
      const dx = px - u.x, dy = py - u.y;
      const d = Math.hypot(dx, dy) || 1e-6;
      const ux = dx / d, uy = dy / d;
      u.targetFacing = Math.atan2(dx, dy);
      u.moving = false;
      if (u.staggerT > 0) continue; // heavy hit: no action, slides with the knockback
      if (u.windup) {
        u.windupT = Math.max(0, u.windupT - step);
        if (u.windupT <= 0) release(u, c);
        continue;
      }
      if (u.kind === 'hallow') {
        if (d <= k.reach && u.cooldown <= 0) { startWindup(u, c); continue; }
        if (k.stopsAtNoise && noiseAge < k.noiseSec) continue; // stops at noise
        if (d > k.reach * 0.8) { moveBody(u, ux * k.speed * step, uy * k.speed * step); u.moving = true; }
        continue;
      }
      if (u.kind === 'raider') {
        // Keeps distance: backs off first, then shoots.
        if (d < k.keepMin) { moveBody(u, -ux * k.speed * step, -uy * k.speed * step); u.moving = true; continue; }
        if (d > k.keepMax) { moveBody(u, ux * k.speed * step, uy * k.speed * step); u.moving = true; }
        if (d <= k.shotRange && u.cooldown <= 0) startWindup(u, c);
        continue;
      }
      if (u.kind === 'shepherd') {
        if (d <= k.shotRange) {
          if (d > k.holdMax) { moveBody(u, ux * k.speed * step, uy * k.speed * step); u.moving = true; }
          if (u.cooldown <= 0) startWindup(u, c);
        } else {
          // Armed patrol: walk a small loop around the post until the player is in range.
          u.patrolAngle += step * 0.45;
          const tx = u.homeX + Math.cos(u.patrolAngle) * k.patrolRadius;
          const ty = u.homeY + Math.sin(u.patrolAngle) * k.patrolRadius;
          const pdx = tx - u.x, pdy = ty - u.y;
          const pd = Math.hypot(pdx, pdy) || 1e-6;
          if (pd > 0.15) {
            moveBody(u, (pdx / pd) * k.speed * 0.6 * step, (pdy / pd) * k.speed * 0.6 * step);
            u.moving = true;
            u.targetFacing = Math.atan2(pdx, pdy);
          }
        }
        continue;
      }
    }
  }

  // Apply a landed hit from the player's weapon. req = { x, y, facing, range,
  // arc, damage, knockback, maxTargets }. Returns the weapon-system shape.
  function hurtAt(req = {}) {
    const range = Math.max(0.1, Number(req.range) || 2.2);
    const arc = Number.isFinite(Number(req.arc)) ? Math.max(0, Number(req.arc)) : 1;
    const knock = Math.max(0, Number(req.knockback) || 0);
    const maxTargets = Math.max(1, Math.round(Number(req.maxTargets) || 3));
    const yaw = Number(req.facing) || 0;
    const fx = Math.sin(yaw), fy = Math.cos(yaw);
    const cosArc = Math.cos(arc);
    const rx = Number(req.x) || 0, ry = Number(req.y) || 0;
    const cands = [];
    for (const u of units) {
      if (!u.alive || u.down) continue;
      const dx = u.x - rx, dy = u.y - ry;
      const d = Math.hypot(dx, dy);
      if (d > range) continue;
      if (d > 1e-4 && (dx * fx + dy * fy) / d < cosArc) continue;
      cands.push({ u, d, ux: d > 1e-4 ? dx / d : fx, uy: d > 1e-4 ? dy / d : fy });
    }
    cands.sort((a, b) => a.d - b.d);
    let hits = 0, kills = 0, hitX = 0, hitY = 0, impact = 0, knockback = 0;
    for (const c of cands) {
      if (hits >= maxTargets) break;
      const u = c.u;
      u.hp = Math.max(0, u.hp - 1);
      u.hitT = 0.22;
      const frac = u.maxHp > 0 ? 1 / u.maxHp : 1;
      const rawImpact = Math.max(0.7, Math.min(1.35, 0.7 + 0.6 * frac));
      const w = hitWeight({ impact: rawImpact, knockback: knock, hpAfter: u.hp });
      const thisImpact = Math.max(0.7, Math.min(1.35, rawImpact + (w.heavy ? 0.12 : 0)));
      const push = w.push;
      u.kvx += c.ux * push;
      u.kvy += c.uy * push;
      u.windup = false; u.windupT = 0; // a landed hit stops the wind-up
      if (w.stagger && u.hp > 0) u.staggerT = Math.max(u.staggerT, PHONE_FEEL.staggerSec);
      if (w.down) {
        u.down = true;
        u.downT = PHONE_FEEL.fallSec + PHONE_FEEL.downStaySec;
        u.fall = 0;
        u.windup = false;
        kills++;
        if (typeof opts.onDown === 'function') opts.onDown(u);
      }
      hits++;
      if (thisImpact > impact) { impact = thisImpact; hitX = u.x; hitY = u.y; }
      if (push > knockback) knockback = push;
    }
    return { hits, kills, hitX, hitY, impact, knockback };
  }

  function clear() {
    units.length = 0;
  }

  return { spawn, tick, hurtAt, listActors, liveUnits, clear, units, get count() { return units.length; } };
}

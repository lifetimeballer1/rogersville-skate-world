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

export const RAIDER_HIT_DAMAGE = 3;
export const RAIDER_HIT_INTERVAL = 2.5;
export const RAIDER_WALK_SPEED = 3.1;
export const RAIDER_LEAVE_SPEED = 3.4;
export const RAIDER_SPAWN_RADIUS_M = 26;
const BARRIER_TYPES = ['wall', 'gate', 'door', 'fence'];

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
  const banner = (text, secs) => { try { if (opts.onBanner) opts.onBanner(text, secs); } catch (e) { /* UI best-effort */ } };
  const emit = (type, payload) => { try { if (typeof opts.onEvent === 'function') opts.onEvent(type, payload); } catch (e) { /* HUD best-effort */ } };
  const rng = opts.rng && typeof opts.rng.next === 'function' ? opts.rng : null;
  let currentPlan = opts.plan && typeof opts.plan === 'object' ? { ...opts.plan } : null;
  let currentMode = (opts.plan && opts.plan.kind) || opts.mode || 'raiders';
  let currentInterval = RAIDER_HIT_INTERVAL;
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

  // ---- simple hooded raider placeholder figures ---------------------------
  function makeActorMesh(index) {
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
    g.add(body, strap, head, hood, mask, legL, legR, armL, armR);
    return { group: g, legL, legR, armL, armR, materials: [jacket, cloth, skin, dark, steel, red] };
  }

  function disposeActor(a) {
    try { group.remove(a.group); } catch (e) { /* already removed */ }
    a.group.traverse((o) => {
      if (o.isMesh && o.geometry) { try { o.geometry.dispose(); } catch (e) { /* ignore */ } }
    });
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
    let best = null, bestHp = Infinity, bestFrac = Infinity, bestDist = Infinity;
    for (const p of cands) {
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

  function actorStand(a, piece) {
    const fp = footprintOf(piece);
    if (!fp) return { x: a.x, y: a.y };
    const sp = standPoint(fp, a.x, a.y);
    // Fan actors a little around the barrier so they do not stack.
    const dx = sp.x - fp.cx, dy = sp.y - fp.cy;
    const l = Math.hypot(dx, dy) || 1;
    const side = ((a.index % 2) ? 1 : -1) * 0.28 * (Math.floor(a.index / 2) + 1);
    return { x: sp.x + (-dy / l) * side, y: sp.y + (dx / l) * side };
  }

  function face(a, tx, ty, dt) {
    const dx = tx - a.x, dy = ty - a.y;
    if (Math.hypot(dx, dy) < 1e-4) return;
    a.group.rotation.y = Math.atan2(dx, -dy);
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
    a.x += (dx / d) * step;
    a.y += (dy / d) * step;
    return d - step;
  }

  function syncActorPosition(a, dt) {
    const gz = groundAt(a.x, a.y);
    a.group.position.set(a.x, gz + (a.zBob || 0), -a.y);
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
        materials: mesh.materials, state: 'walking', hitCd: 0.25 + i * 0.33, hitSwing: 0,
        walkPhase: i * 1.7, zBob: 0, vx: 0, vy: 0, damage, targetIndex,
        standX: sx, standY: sy, leaveT: 0, leaveAngle: ang,
      };
      if (target) {
        const tp = footprintOf(target);
        if (tp) {
          const sp = standPoint(tp, sx, sy);
          const dx = sp.x - tp.cx, dy = sp.y - tp.cy;
          const len = Math.hypot(dx, dy) || 1;
          const side = ((i % 2) ? 1 : -1) * 0.28 * (Math.floor(i / 2) + 1);
          a.standX = sp.x + (-dy / len) * side;
          a.standY = sp.y + (dx / len) * side;
        }
      }
      syncActorPosition(a, 0);
      face(a, c.x, c.y, 0);
      actors.push(a);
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

    if (phase === 'walking' || phase === 'attacking') {
      let target = targetIndex >= 0 ? byIndex.get(targetIndex) : null;
      if (target && target.hp <= 0) {
        onBarrierDestroyed(target, { index: target.index, type: target.type, amount: 0, hp: 0, maxHp: maxHpOf(target), destroyed: true });
      } else if (!target) {
        if (!breached) breachOrLeave();
      }
    }

    for (let ai = actors.length - 1; ai >= 0; ai--) {
      const a = actors[ai];
      if (a.state === 'walking') {
        const target = byIndex.get(a.targetIndex != null ? a.targetIndex : targetIndex);
        if (!target || target.hp <= 0) { a.state = phase === 'toStash' ? 'toStash' : 'leaving'; if (a.state === 'leaving') beginLeaving(a); }
        else {
          if (a.standX == null) {
            const tp = footprintOf(target);
            if (tp) { const sp = standPoint(tp, a.x, a.y); a.standX = sp.x; a.standY = sp.y; }
          }
          const remain = moveToward(a, a.standX, a.standY, RAIDER_WALK_SPEED, step);
          face(a, a.standX, a.standY, step);
          syncActorPosition(a, step);
          if (remain <= 0.12) {
            a.state = 'attacking';
            a.hitCd = Math.min(a.hitCd, 0.25);
            if (phase === 'walking') phase = 'attacking';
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
            hitBarrier(a, target);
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
          const remain = moveToward(a, a.standX, a.standY, RAIDER_WALK_SPEED, step);
          syncActorPosition(a, step);
          if (remain <= 0.4) {
            stealNow(a);
            break;
          }
        }
      } else if (a.state === 'idle') {
        const remain = moveToward(a, a.standX, a.standY, RAIDER_WALK_SPEED * 0.7, step);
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
        const remain = moveToward(a, a.leaveX, a.leaveY, RAIDER_LEAVE_SPEED, step);
        face(a, a.leaveX, a.leaveY, step);
        syncActorPosition(a, step);
        if (remain <= 0.4 || a.leaveT > 22) {
          disposeActor(a);
          actors.splice(ai, 1);
        }
      }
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
    damageLog.clear();
    lastDamageNote = '';
  }

  function hudLine() {
    if (!active) return '';
    const pieces = piecesNow();
    const target = targetIndex >= 0 ? pieces.find((p) => p.index === targetIndex) : null;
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
        dist: +Math.hypot(a.x - c.x, a.y - c.y).toFixed(2),
      })),
    };
  }

  return {
    group,
    setPlan,
    start,
    update,
    atDawn,
    atDeath,
    clear,
    hudLine,
    state,
    isActive: () => active,
    getReport: () => (report ? { ...report } : null),
  };
}

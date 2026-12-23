// F15 — scripted day-step difficulty sim: pure rules driver, no DOM.
//
// Drives the REAL night raid (web/night_raid.js) with the REAL night plan
// (nightSpawnPlan + nightRamp, same merge as game.js) and REAL piece HP
// (base pieces × tier multiplier), and a scripted player who stands at the
// yard centre with one blade and swings at the nearest attacker.
//
// What it measures per night: HP lost, ammo spent (always 0 — no gun in the
// sim), kills, whether the barricade/fence line held, and whether the player
// survived. The roaming Hollow swarm (siege.js) is not part of this sim: the
// numbers below are the night raid the base has to hold.
//
// Yard presets (the sim's three tiers):
//   fresh    — barricade T1 + lit campfire + stash (the day-1 yard)
//   fence    — barricade T1 + 4-fence ring T1 + lit campfire + stash
//   prepared — barricade T3 + 4-fence ring T2 + lit campfire + stash
//
// Skills used: level-design (yard tiers, ring layout, guard line),
// game-feel (swing cadence), performance-optimization (fixed 0.1 s stepping).

import * as THREE from './three.module.js';
import { createNightRaid } from './night_raid.js';
import { nightSpawnPlan, nightKindFor, WAKE_WINDOW_S } from './f7_nights.js';
export { WAKE_WINDOW_S };
import { nightProfile } from './night_ramp.js';
import { raidHitDamage } from './siege.js';
import { WEAPON_DEFS } from './weapons.js';
import { tierMaxHp } from './base_tiers.js';

// Real day-1 piece HP (data/game/base_pieces.json).
export const PIECE_BASE_HP = Object.freeze({ barricade: 45, fence: 80, gate: 120, campfire: 60, stash: 80 });

export const YARD_PRESETS = Object.freeze({
  fresh: Object.freeze({ label: 'barricade T1 + campfire', barricadeTier: 1, fences: 0, fenceTier: 1, campfire: true, stash: true }),
  fence: Object.freeze({ label: 'barricade T1 + 4-fence ring T1 + campfire', barricadeTier: 1, fences: 4, fenceTier: 1, campfire: true, stash: true }),
  prepared: Object.freeze({ label: 'barricade T3 + 4-fence ring T2 + campfire', barricadeTier: 3, fences: 4, fenceTier: 2, campfire: true, stash: true }),
});

// A 5.8 m square fence ring around the yard centre (0,0); the barricade sits
// at the centre and the campfire/stash inside.
function buildYard(preset) {
  const p = YARD_PRESETS[preset] || YARD_PRESETS.fresh;
  const pieces = [];
  let index = 0;
  const add = (type, x, y, hw, hd, tier, baseHp) => {
    const maxHp = tierMaxHp(baseHp, tier);
    pieces.push({ index: index++, type, x, y, cx: x, cy: y, hw, hd, tier, hp: maxHp, maxHp, label: type });
  };
  add('barricade', 0, 0, 1.2, 0.3, p.barricadeTier, PIECE_BASE_HP.barricade);
  if (p.fences >= 4) {
    add('fence', 0, 3, 3.05, 0.2, p.fenceTier, PIECE_BASE_HP.fence);
    add('fence', 0, -3, 3.05, 0.2, p.fenceTier, PIECE_BASE_HP.fence);
    add('fence', -3, 0, 0.2, 3.05, p.fenceTier, PIECE_BASE_HP.fence);
    add('fence', 3, 0, 0.2, 3.05, p.fenceTier, PIECE_BASE_HP.fence);
  }
  if (p.campfire) add('campfire', 0.9, 0.9, 0.5, 0.5, 1, PIECE_BASE_HP.campfire);
  if (p.stash) add('stash', -1.0, -1.0, 0.6, 0.5, 1, PIECE_BASE_HP.stash);
  return pieces;
}

// The raid plan the game hands nightRaid.start: siege forecast (wave, hit
// damage, interval) merged with the F7 spawn plan (kind, wave, ramp values).
export function planForNight(day, { deadlineNight = 0 } = {}) {
  const ramp = nightProfile(day);
  const base = { wave: ramp.raidCount, hitDamage: raidHitDamage(day), interval: 2.5 };
  return { ...base, ...nightSpawnPlan(day, { deadlineNight, ramp }) };
}

// One night. opts: { yard: 'fresh'|'fence'|'prepared'|'barricade', blade: weapon id or null,
//   defend: true, deadlineNight, maxSeconds }
export function simulateNight(day, opts = {}) {
  const d = Math.max(1, Math.round(Number(day)) || 1);
  const yard = opts.yard && YARD_PRESETS[opts.yard] ? opts.yard : 'fresh';
  const defend = opts.defend !== false;
  const bladeId = opts.blade === null ? null : (opts.blade || 'crowbar');
  const blade = bladeId ? (WEAPON_DEFS[bladeId] || null) : null;
  const plan = planForNight(d, { deadlineNight: opts.deadlineNight || 0 });
  const maxSeconds = Math.max(10, Number(opts.maxSeconds) || 150);

  const pieces = buildYard(yard);
  const preset = YARD_PRESETS[yard];
  const startPieces = pieces.map((p) => ({ index: p.index, type: p.type, tier: p.tier, hp: p.hp, maxHp: p.maxHp }));
  let playerHp = 100;
  let playerDown = false;
  let curPX = 0, curPY = 14, curCrouch = true;
  const hitLog = [];
  let clock = 0;

  const raid = createNightRaid({
    THREE,
    scene: new THREE.Scene(),
    getPieces: () => pieces,
    footprintOf: (p) => ({ cx: p.cx, cy: p.cy, hw: p.hw, hd: p.hd }),
    maxHpOf: (p) => p.maxHp || 100,
    getSite: () => ({ id: 'site', centre_m: [0, 0], polygon_m: [[-10, -10], [10, -10], [10, 10], [-10, 10]] }),
    getClaimedSiteId: () => 'site',
    getPlayer: () => ({ x: curPX, y: curPY, crouch: curCrouch }),
    isYardLit: () => !!preset.campfire,
    steal: () => ({ res: 'wood', amount: 2 }),
    onPlayerHit: (hit) => {
      const dmg = Math.max(0, Number(hit && hit.damage) || 0);
      playerHp = Math.max(0, playerHp - dmg);
      hitLog.push({ t: Math.round(clock * 10) / 10, index: hit && hit.index, dmg, hp: playerHp });
      if (playerHp <= 0) playerDown = true;
    },
    applyDamage: (index, amount) => {
      const p = pieces.find((x) => x.index === index);
      if (!p) return { ok: false };
      const applied = Math.min(p.hp, amount);
      p.hp -= applied;
      if (applied > 0) noteFirstHit();
      return { ok: true, index, type: p.type, hp: p.hp, maxHp: p.maxHp, amount: applied, destroyed: p.hp <= 0 };
    },
    onBanner: () => {},
  });

  const started = raid.start(d, plan);
  const inside = { x: 60, y: 60 }; // inside the house, asleep and out of sight
  const hasPlan = !!defend && !!blade; // the plan: wake up, step out, fight
  let out = false; // no plan (or no blade): the player stays hidden inside
  const holdSeconds = Number.isFinite(Number(opts.holdSeconds)) ? Math.max(0, Number(opts.holdSeconds)) : WAKE_WINDOW_S;
  let firstHitT = -1;
  let swingCd = 0;
  let kills = 0;
  let t = 0;
  const step = 0.1;
  let guardX = 0, guardY = 0, guardSet = false;
  for (; started && t < maxSeconds && raid.isActive() && !playerDown; t += step) {
    if (hasPlan && !out && firstHitT >= 0 && t - firstHitT >= holdSeconds) out = true;
    let px = inside.x, py = inside.y, crouch = !out;
    if (out) {
      if (!guardSet) {
        const att = raid.listActors().filter((a) => a && a.state === 'attacking' && a.hp > 0)
          .sort((u, v) => Math.hypot(u.x, u.y) - Math.hypot(v.x, v.y));
        if (att.length) {
          const a = att[0];
          const dx = -a.x, dy = -a.y, l = Math.hypot(dx, dy) || 1;
          guardX = a.x + (dx / l) * 1.9; guardY = a.y + (dy / l) * 1.9;
        } else { guardX = 0; guardY = 0; }
        guardSet = true;
      }
      px = guardX; py = guardY;
      crouch = false;
    }
    curPX = px; curPY = py; curCrouch = crouch; clock = t;
    swingCd -= step;
    if (out && blade && swingCd <= 0) {
      const actors = raid.listActors().filter((a) => a && a.state !== 'leaving' && a.state !== 'toStash' && a.hp > 0);
      let pick = null, best = Infinity;
      for (const a of actors) {
        const dist = Math.hypot(a.x - curPX, a.y - curPY);
        if (dist <= (Number(blade.range) || 2.2) + 0.15 && dist < best) { best = dist; pick = a; }
      }
      if (pick) {
        const facing = Math.atan2(pick.x - curPX, pick.y - curPY);
        const res = raid.hurtAt({
          x: curPX, y: curPY, facing, arc: Number(blade.arc) || 0.9,
          range: (Number(blade.range) || 2.2) + 0.15, damage: blade.damage,
          knockback: blade.knockback, maxTargets: 1,
        });
        if (res && res.hits) { swingCd = 0.6; kills += Number(res.kills) || 0; }
      }
    }
    raid.update(step);
  }
  function noteFirstHit() { if (firstHitT < 0) firstHitT = t; }

  let report = null;
  if (playerDown) { try { report = raid.atDeath(); } catch (e) { report = null; } }
  else if (raid.isActive()) { try { report = raid.atDawn(); } catch (e) { report = null; } }
  else { try { report = raid.getReport(); } catch (e) { report = null; } }
  try { raid.clear(); } catch (e) { /* optional */ }

  const piecesAfter = pieces.map((p) => ({ index: p.index, type: p.type, tier: p.tier, hp: Math.max(0, Math.round(p.hp)), maxHp: p.maxHp, destroyed: p.hp <= 0 }));
  const pieceLoss = piecesAfter.reduce((s, p) => s + Math.max(0, p.maxHp - p.hp), 0);
  const broken = piecesAfter.filter((p) => p.type !== 'campfire' && p.type !== 'stash' && p.destroyed).map((p) => p.type);
  const reason = (report && report.reason) || (playerDown ? 'died' : (raid.isActive() ? 'held' : 'held'));
  const survived = !playerDown;
  const held = survived && reason !== 'breach' && !(report && report.stolen && Number(report.stolen.amount) > 0 && reason !== 'slain');
  return {
    day: d, night: d, kind: nightKindFor(d, { deadlineNight: opts.deadlineNight || 0 }),
    wave: plan.wave, hitDamage: plan.hitDamage, yard, yardLabel: preset.label,
    blade: bladeId, defend: defend && !!blade,
    hpLost: Math.max(0, 100 - playerHp), hpLeft: playerHp, survived, held,
    reason, kills: Number((report && report.kills) || kills || 0), ammoSpent: 0,
    pieceLoss, broken, stolen: (report && report.stolen) || null,
    seconds: Math.round(t * 10) / 10, piecesAfter, startPieces, hits: hitLog,
  };
}

// The measured ten-day curve: fresh yard + one blade on nights 1-3, a fence
// ring + a plan (wake, step out, fight) on nights 4-7, a prepared yard on
// nights 8-10. The blade is the best melee unlocked by that day in the F15
// unlock table (skateboard 22 -> crowbar 26 -> hatchet 36).
export const FRESH_CURVE = Object.freeze({
  1: { yard: 'fresh', blade: 'skateboard' },
  2: { yard: 'fresh', blade: 'crowbar' },
  3: { yard: 'fresh', blade: 'crowbar' },
  4: { yard: 'fence', blade: 'crowbar' },
  5: { yard: 'fence', blade: 'hatchet' },
  6: { yard: 'fence', blade: 'hatchet' },
  7: { yard: 'fence', blade: 'hatchet' },
  8: { yard: 'prepared', blade: 'hatchet' },
  9: { yard: 'prepared', blade: 'hatchet' },
  10: { yard: 'prepared', blade: 'hatchet' },
});

export function simulateTenDays(curve = FRESH_CURVE) {
  const out = [];
  for (let d = 1; d <= 10; d++) {
    const c = curve[d] || curve[String(d)] || FRESH_CURVE[d];
    out.push(simulateNight(d, { ...c, defend: true }));
  }
  return out;
}

// Baselines that prove the tier claims (same blade the fresh curve has that day):
//   freshOutnights: nights 4-10 with only the day-1 yard (barricade + blade)
//   fenceNoPlan:    nights 4-7 with a fence ring but the player never steps out
//   noFence:        nights 4-7 with a blade and a plan but only the barricade
//   fenceT1Hard:    nights 8-10 with a T1 fence ring (no prepared yard)
export function baselines() {
  const freshOut = [];
  for (let d = 4; d <= 10; d++) freshOut.push(simulateNight(d, { yard: 'fresh', blade: d >= 5 ? 'hatchet' : 'crowbar', defend: true }));
  const noPlan = [];
  for (let d = 4; d <= 7; d++) noPlan.push(simulateNight(d, { yard: 'fence', blade: null, defend: false }));
  const noFence = [];
  for (let d = 4; d <= 7; d++) noFence.push(simulateNight(d, { yard: 'fresh', blade: d >= 5 ? 'hatchet' : 'crowbar', defend: true }));
  const fenceT1Hard = [];
  for (let d = 8; d <= 10; d++) fenceT1Hard.push(simulateNight(d, { yard: 'fence', blade: 'hatchet', defend: true }));
  return { freshOut, noPlan, noFence, fenceT1Hard };
}

// Tier verdicts used by the docs and the tests.
export function tierVerdicts() {
  const curve = simulateTenDays();
  const b = baselines();
  return {
    fresh1to3: curve.slice(0, 3).every((r) => r.held && r.survived),
    fence4to7: curve.slice(3, 7).every((r) => r.held && r.survived),
    prepared8to10: curve.slice(7, 10).every((r) => r.held && r.survived),
    freshFails4to7: b.noFence.every((r) => !r.held),
    fenceAloneFails4to7: b.noPlan.every((r) => !r.held),
    fenceT1FailsFinale: !b.fenceT1Hard.find((r) => r.day === 10).held,
    freshFails8to10: b.freshOut.filter((r) => r.day >= 8).every((r) => !r.held),
  };
}

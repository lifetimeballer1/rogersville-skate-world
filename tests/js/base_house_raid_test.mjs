// Lee Street house night raids: four-side reach, fence/gate behaviour and
// the night 1 / 3 / 10 balance curve. Run by pytest with a scenario name.
import assert from 'node:assert/strict';
import * as THREE from '../../web/three.module.js';
import {
  createBaseHouseSite, houseRaidPieces, housePathObstacles,
  HOUSE_RAID_INDEX_BASE, OPENING_IDS, HOUSE_SPEC,
} from '../../web/base_house_site.js';
import { createNightRaid, raidWaveSize } from '../../web/night_raid.js';
import { raidHitDamage, FINALE_RAID_DAY, FINALE_HIT_DAMAGE } from '../../web/siege.js';

const SCENARIO = process.argv[2] || 'reach';
const SITE = {
  id: 'lee-st-house', name: 'Lee Street base house',
  centre_m: [2196, -2446],
  polygon_m: [[2188, -2454], [2204, -2454], [2204, -2438], [2188, -2438]],
};
// Scene outer wall rect of the house body (x 2188.9..2195.1, y -2450.1..-2441.9).
const HOUSE_BODY = { x0: 2188.9, x1: 2195.1, y0: -2450.1, y1: -2441.9 };

function makeState(tiers) {
  const openings = {};
  for (const id of OPENING_IDS) {
    const t = tiers[id] ?? (tiers.all ?? 0);
    openings[id] = { tier: t, hp: HOUSE_SPEC.openings[id].hp[t] || 0 };
  }
  return { openings };
}

function runHouseRaid(day, tiers, opts = {}) {
  const house = createBaseHouseSite({ THREE, scene: new THREE.Scene(), state: makeState(tiers) });
  const basePieces = opts.basePieces || [];
  const openGate = !!opts.openGate;
  let baseDamage = 0;
  let houseDamage = 0;
  let destroyedOpenings = 0;
  function applyRaidDamage(index, amount) {
    if (Number(index) >= HOUSE_RAID_INDEX_BASE) {
      const id = OPENING_IDS[Number(index) - HOUSE_RAID_INDEX_BASE];
      const spec = id ? HOUSE_SPEC.openings[id] : null;
      if (!id || !spec) return { ok: false, index, type: null, hp: null, destroyed: false };
      const r = house.damage(id, amount);
      if (!r || !r.ok) return { ok: false, index, type: spec.kind, hp: null, destroyed: false };
      houseDamage += r.applied;
      if (r.destroyed) destroyedOpenings++;
      return {
        ok: true, index: Number(index), type: spec.kind, hp: r.hp, maxHp: r.maxHp,
        destroyed: !!r.destroyed, amount: r.applied, tier: r.tier,
      };
    }
    const p = basePieces.find((q) => q.index === Number(index));
    if (!p || p.hp <= 0) return { ok: false, index, type: null, hp: null, destroyed: false };
    const amt = Math.round(amount);
    const before = p.hp;
    p.hp = Math.max(0, p.hp - amt);
    baseDamage += before - p.hp;
    return {
      ok: true, index: p.index, type: p.type, hp: p.hp, maxHp: p.maxHp,
      destroyed: p.hp <= 0, amount: before - p.hp, tier: p.tier,
    };
  }
  const raid = createNightRaid({
    THREE, scene: house.root.parent,
    getPieces: () => [...basePieces, ...houseRaidPieces(house)],
    footprintOf: (p) => (p && p.houseOpening ? p.footprint : (p && p.fp) || null),
    getObstacles: () => housePathObstacles(),
    getSite: () => SITE,
    getClaimedSiteId: () => SITE.id,
    isGateOpen: (p) => !!(openGate && p && !p.houseOpening && p.type === 'gate'),
    maxHpOf: (p) => (p && Number(p.maxHp) > 0 ? Number(p.maxHp) : 100),
    labelOf: (p) => (p && p.label) || (p && p.type) || 'piece',
    applyDamage: applyRaidDamage,
    steal: () => ({ res: 'wood', amount: 0 }),
    onBanner: () => {},
  });
  const started = raid.start(day, opts.plan);
  return { house, raid, basePieces, started, get houseDamage() { return houseDamage; }, get baseDamage() { return baseDamage; }, get destroyedOpenings() { return destroyedOpenings; } };
}

// Game day length -> night window from 0.8 to 1.0 (same constants as game.js).
function nightSeconds(day) {
  const len = day <= 1 ? 240 : day <= 4 ? 210 : 120;
  return len * 0.2;
}

function simulateNight(day, tiers, opts = {}) {
  const sim = runHouseRaid(day, tiers, opts);
  assert.equal(sim.started, true, 'raid starts on day ' + day);
  const T = nightSeconds(day);
  const dt = 0.05;
  let t = 0;
  while (t < T) { sim.raid.update(dt); t += dt; }
  const report = sim.raid.atDawn() || sim.raid.getReport();
  return {
    house: sim.house.getState(),
    report,
    houseDamage: sim.houseDamage,
    destroyedOpenings: sim.destroyedOpenings,
    T,
  };
}

function insideBody(a) {
  return a.x > HOUSE_BODY.x0 + 0.05 && a.x < HOUSE_BODY.x1 - 0.05
    && a.y > HOUSE_BODY.y0 + 0.05 && a.y < HOUSE_BODY.y1 - 0.05;
}

function scenarioReach() {
  // Day 10 wave 4 spawns one raider in each quadrant of the 26 m ring.
  for (const id of OPENING_IDS) {
    const spec = HOUSE_SPEC.openings[id];
    const sim = runHouseRaid(10, { [id]: 1 }, { plan: { wave: 4, hitDamage: 1, interval: 2.5 } });
    assert.equal(sim.started, true);
    const initialHp = spec.hp[1];
    const spawns = sim.raid.state().actors;
    assert.equal(spawns.length, 4);
    const quadrants = new Set(spawns.map((a) => (a.x >= 2196 ? 'E' : 'W') + (a.y >= -2446 ? 'N' : 'S')));
    assert.equal(quadrants.size, 4, id + ': raiders spawn from all four sides ' + [...quadrants].join(','));
    assert.equal(sim.raid.state().targetType, spec.kind, id + ': house opening is the raid target');
    let enteredHouse = 0;
    const dt = 0.05;
    for (let t = 0; t < 32; t += dt) {
      sim.raid.update(dt);
      for (const a of sim.raid.state().actors) if (insideBody(a)) enteredHouse++;
    }
    const st = sim.raid.state();
    assert.equal(enteredHouse, 0, id + ': no raider walks through the house body from a non-street side');
    assert.equal(st.actors.length, 4);
    for (const a of st.actors) {
      assert.equal(a.state, 'attacking', id + ': raider ' + a.index + ' reached and attacks from its side');
      assert.ok(a.x > HOUSE_BODY.x1 + 0.5, id + ': attack stand is outside the east front wall');
      assert.ok(Math.abs(a.y - spec.scene[1]) <= 0.8, id + ': attack stand lines up with the opening');
    }
    assert.ok(st.actors.every((a) => a.x > HOUSE_BODY.x1 + 0.5 && a.x < 2196.3), id + ': attack stands in front of wall');
    assert.ok(sim.houseDamage >= 4, id + ': raiders from every side land hits');
    const after = sim.house.getState().openings[id];
    assert.equal(after.tier, 1, id + ': test opening stays intact with low test damage');
    assert.ok(after.hp <= initialHp - 4, id + ': opening HP dropped');
    console.log('PASS four-side reach ' + id + ': 4 quadrants, 0 body clips, hp ' + initialHp + ' -> ' + after.hp);
  }
  // All three openings barricaded: target one of the front openings, still no body clip.
  const all = runHouseRaid(10, { all: 1 }, { plan: { wave: 4, hitDamage: 1, interval: 2.5 } });
  for (let t = 0; t < 25; t += 0.05) all.raid.update(0.05);
  assert.ok(['door', 'window'].includes(all.raid.state().targetType));
  assert.ok(all.houseDamage > 0);
  console.log('PASS four-side reach: all openings barricaded, house takes damage');
}

function ringPieces(hpBase) {
  const out = [];
  let idx = 0;
  const xs = [2188, 2190, 2192, 2194, 2196, 2198, 2200, 2202];
  const ys = [-2452, -2450, -2448, -2446, -2444, -2442];
  const add = (cx, cy, w, d, type) => {
    out.push({
      index: idx++, type, label: type === 'gate' ? 'Gate' : 'Fence',
      hp: hpBase, maxHp: hpBase, tier: 3, cx, cy, w, d,
      fp: { cx, cy, w, d, hw: w / 2, hd: d / 2 },
    });
  };
  for (const x of xs) { add(x, -2452, 2, 0.3, 'fence'); add(x, -2442, 2, 0.3, 'fence'); }
  for (const y of ys) {
    add(2188, y, 0.3, 2, 'fence');
    add(2202, y, 0.3, 2, y === -2446 ? 'gate' : 'fence');
  }
  return out;
}

function runRing(openGate) {
  const pieces = ringPieces(200);
  const sim = runHouseRaid(10, { front_door: 1 }, {
    basePieces: pieces, openGate, plan: { wave: 4, hitDamage: openGate ? 1 : 50, interval: 2.5 },
  });
  assert.equal(sim.started, true);
  const fences = pieces.map((p) => ({
    x0: p.cx - p.w / 2, x1: p.cx + p.w / 2, y0: p.cy - p.h / 2, y1: p.cy + p.h / 2,
    type: p.type,
  }));
  let enteredHouse = 0;
  let enteredFence = 0;
  for (let t = 0; t < 34; t += 0.05) {
    sim.raid.update(0.05);
    for (const a of sim.raid.state().actors) {
      if (insideBody(a)) enteredHouse++;
      for (const r of fences) {
        if (openGate && r.type === 'gate') continue;
        if (a.x > r.x0 + 0.02 && a.x < r.x1 - 0.02 && a.y > r.y0 + 0.02 && a.y < r.y1 - 0.02) enteredFence++;
      }
    }
  }
  return { sim, enteredHouse, enteredFence, pieces };
}

function scenarioFenceGate() {
  // Closed ring: house door is the weaker target, but the ring blocks every
  // side, so raiders fall back to the fence/gate in front of them.
  const closed = runRing(false);
  assert.equal(closed.enteredHouse, 0, 'closed ring: no raider enters the house');
  assert.equal(closed.enteredFence, 0, 'closed ring: no raider walks through a closed fence/gate');
  assert.equal(closed.sim.house.getState().openings.front_door.hp, 100, 'closed ring: house untouched');
  assert.ok(closed.pieces.some((p) => p.hp <= 0), 'closed ring: a fence/gate is broken first');
  assert.equal(closed.sim.raid.getReport()?.reason, 'breach');
  assert.ok(['fence', 'gate'].includes(closed.sim.raid.state().targetType), 'closed ring: HUD target points at real barrier');

  // Open gate: the same ring has a 2 m passable slot; raiders route through it
  // to the front door and never touch the fences.
  const open = runRing(true);
  assert.equal(open.enteredHouse, 0, 'open gate: no raider enters the house body');
  assert.equal(open.enteredFence, 0, 'open gate: no raider clips through a closed fence');
  assert.ok(open.sim.house.getState().openings.front_door.hp < 100, 'open gate: raiders reach and hit the house door');
  assert.ok(open.pieces.filter((p) => p.type === 'fence').every((p) => p.hp === 200), 'open gate: closed fences stay untouched');
  assert.equal(open.pieces.find((p) => p.type === 'gate').hp, 200, 'open gate: open gate is not attacked');
  assert.equal(open.sim.raid.state().targetType, 'door');

  // Gate alone: closed is a valid target; open is passable and ignored.
  const gatePiece = () => [{
    index: 0, type: 'gate', label: 'Gate', hp: 120, maxHp: 120, tier: 1,
    cx: 2202, cy: -2446, w: 0.3, d: 2,
    fp: { cx: 2202, cy: -2446, w: 0.3, d: 2, hw: 0.15, hd: 1 },
  }];
  const gateClosed = runHouseRaid(10, {}, {
    basePieces: gatePiece(), plan: { wave: 2, hitDamage: 40, interval: 2.5 },
  });
  assert.equal(gateClosed.raid.state().targetType, 'gate');
  for (let t = 0; t < 25; t += 0.05) gateClosed.raid.update(0.05);
  assert.ok(gateClosed.basePieces[0].hp < 120, 'closed gate takes hits');
  const gateOpen = runHouseRaid(10, {}, {
    basePieces: gatePiece(), openGate: true, plan: { wave: 2, hitDamage: 40, interval: 2.5 },
  });
  assert.equal(gateOpen.raid.state().targetType, null, 'open gate is not a target');
  for (let t = 0; t < 15; t += 0.05) gateOpen.raid.update(0.05);
  assert.equal(gateOpen.basePieces[0].hp, 120, 'open gate is not attacked');
  console.log('PASS fence/gate: closed ring holds and breaks a barrier; open gate is passable; gate open/closed states correct');
}

function scenarioBalance() {
  // Contract helpers stay in sync; night 10 finale is intentional.
  assert.equal(raidWaveSize(2), 1);
  assert.equal(raidWaveSize(3), 2);
  assert.equal(raidWaveSize(10), 4);
  assert.equal(FINALE_RAID_DAY, 10);
  assert.equal(raidHitDamage(10), FINALE_HIT_DAMAGE);
  assert.ok(raidHitDamage(9) < raidHitDamage(10) * 0.5);

  // Night 1 (forced day 1) and the first normal raid (day 2): Makeshift door holds.
  for (const day of [1, 2]) {
    const r = simulateNight(day, { front_door: 1 });
    const door = r.house.openings.front_door;
    assert.equal(door.tier, 1, 'day ' + day + ': Makeshift door survives');
    assert.ok(door.hp > 0 && door.hp / door.maxHp >= 0.25 && door.hp / door.maxHp <= 0.75,
      'day ' + day + ': door survives with a winnable repair bill (' + door.hp + '/' + door.maxHp + ')');
    assert.equal(r.report?.reason, 'held');
    const fresh = createBaseHouseSite({ THREE, scene: new THREE.Scene(), state: r.house });
    const rcost = fresh.repairCost('front_door');
    assert.ok(rcost.wood > 0 && rcost.wood <= 2, 'day ' + day + ': cheap wood repair');
    assert.equal(fresh.repair('front_door').ok, true);
    assert.equal(fresh.getState().openings.front_door.hp, 100);
    console.log('PASS night ' + day + ' winnable: Makeshift door ' + door.hp + '/' + door.maxHp + ', repair ' + JSON.stringify(rcost));
  }

  // Night 3: Makeshift is nearly broken; Mended takes heavy damage and holds.
  const n3a = simulateNight(3, { front_door: 1 });
  const d3a = n3a.house.openings.front_door;
  assert.equal(d3a.tier, 1, 'night 3 Makeshift holds to dawn');
  assert.ok(d3a.hp > 0 && d3a.hp / d3a.maxHp <= 0.25, 'night 3 Makeshift is tense (' + d3a.hp + '/' + d3a.maxHp + ')');
  assert.equal(n3a.report?.reason, 'held');
  const n3b = simulateNight(3, { front_door: 2 });
  const d3b = n3b.house.openings.front_door;
  assert.equal(d3b.tier, 2, 'night 3 Mended holds');
  assert.ok(d3b.hp > 0 && (d3b.maxHp - d3b.hp) / d3b.maxHp >= 0.4, 'night 3 Mended loses 40%+ (' + d3b.hp + '/' + d3b.maxHp + ')');
  console.log('PASS night 3 tense: Makeshift ' + d3a.hp + '/' + d3a.maxHp + ', Mended ' + d3b.hp + '/' + d3b.maxHp);

  // Night 10: deadly even for Proper barricades.
  const n10door = simulateNight(10, { front_door: 3 });
  const dd = n10door.house.openings.front_door;
  assert.equal(dd.tier, 0, 'night 10 breaks a Proper door');
  assert.equal(dd.hp, 0);
  assert.equal(n10door.report?.reason, 'breach');
  const n10all = simulateNight(10, { all: 3 });
  const broken = Object.values(n10all.house.openings).filter((o) => o.tier === 0 || o.hp <= 0);
  assert.ok(broken.length >= 1, 'night 10 breaches at least one Proper opening');
  assert.equal(n10all.report?.reason, 'breach');
  console.log('PASS night 10 deadly: Proper door breached; all-Proper breaches ' + broken.length + ' opening(s)');

  // No total wipe before night 10: a fully Proper house holds every night 2-9,
  // and no single pre-night-10 raid destroys all three openings at any tier.
  for (const tiers of [{ all: 1 }, { all: 2 }, { all: 3 }]) {
    for (let day = 1; day <= 9; day++) {
      const r = simulateNight(day, tiers);
      const destroyed = Object.values(r.house.openings).filter((o) => o.tier === 0 || o.hp <= 0).length;
      assert.ok(destroyed <= 1, 'tier ' + tiers.all + ' day ' + day + ': at most one opening falls (not a total wipe)');
      if (tiers.all === 3) {
        for (const [id, o] of Object.entries(r.house.openings)) {
          assert.equal(o.tier, 3, 'Proper ' + id + ' holds on night ' + day);
          assert.ok(o.hp > 0, 'Proper ' + id + ' has hp after night ' + day);
        }
      }
    }
  }
  console.log('PASS no total wipe before night 10: Proper house intact nights 1-9; at most one opening per raid');
}

if (SCENARIO === 'reach') scenarioReach();
else if (SCENARIO === 'fence') scenarioFenceGate();
else if (SCENARIO === 'balance') scenarioBalance();
else { console.error('unknown scenario ' + SCENARIO); process.exit(2); }

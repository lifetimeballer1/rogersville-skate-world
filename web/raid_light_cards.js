// Atmosphere S7: night raid light card planner (pure data, no THREE import).
//
// The visual result is drawn by visual_lighting.js in ONE instanced mesh
// (rsw_raid_cards): no real lights added, no reflection pass. This module
// only turns game state (gate piece, fence posts, raid actor list, house
// openings, night factor) into flat card descriptors. night_raid.js stays
// pure logic and is only read through listActors().
//
// Card alpha is capped at 0.45 everywhere. Flicker is 1.3 Hz and at most 4%.
//
// Card kinds (THREE world space, y up, z = -map y):
//   pool  horizontal warm ground pool under the gate floodlight
//   cone  warm cone card from the lamp head down to the pool
//   wedge hard dark shadow wedge card under the fence posts
//   beam  cool flashlight beam card from a raider head toward the gate
//   gap   warm slat gap card behind a boarded base-house window

export const RAID_ALPHA_CAP = 0.45;
export const RAID_FLICKER_HZ = 1.3;
export const RAID_FLICKER_MAX = 0.04;
export const RAID_MAX_BEAMS = 4;
export const RAID_MAX_GAPS = 4;
export const RAID_Q0_CAP = 8; // flood/lamp/cone cards at Q0 (3 gate + 4 beams + 1 spare)
export const RAID_CARD_CAP = 16; // pool + cone + wedge + 4 beams + 4 gaps + spare
export const RAID_COLOURS = Object.freeze({
  floodWarm: 0xF5D9A0, // 3000 K look
  flashCool: 0xDCE6F2,
  gapWarm: 0xF0C98C,
  wedgeDark: 0x04060A,
});
export const RAID_GATE_SIZE = Object.freeze({
  poolW: 8.2, poolD: 6.4, poolLift: 0.14,
  headH: 4.3, coneW: 3.0, coneAlpha: 0.30,
  poolAlpha: 0.42, wedgeW: 5.6, wedgeD: 2.6, wedgeAlpha: 0.38, wedgeLift: 0.10,
  beamAlpha: 0.42, beamW: 3.6, beamMaxLen: 14, beamMinLen: 1.5, beamMaxDist: 48,
  gapAlphaTop: 0.42, gapAlphaBottom: 0.36, gapW: 0.95, gapH: 0.24, gapSlat: 0.30,
});

// Deterministic flicker, 1.3 Hz, peak 4% of the card alpha.
export function raidFlicker(t) {
  if (!Number.isFinite(t)) return 1;
  const s = t;
  const w = s * Math.PI * 2 * RAID_FLICKER_HZ;
  const v = 1 + 0.032 * Math.sin(w) + 0.008 * Math.sin(2 * w + 0.9);
  return Math.min(1 + RAID_FLICKER_MAX, Math.max(1 - RAID_FLICKER_MAX, v));
}

const groundOf = (groundAt, x, y) => {
  const g = typeof groundAt === 'function' ? Number(groundAt(x, y)) : 0;
  return Number.isFinite(g) ? g : 0;
};

// Gate floodlight: 3 cards. `gate` is { x, y } in map coords. `posts` is the
// list of fence post anchors { x, y } near the gate (may be empty).
export function planGate({ gate, posts = [], groundAt, flicker = 1 } = {}) {
  if (!gate || !Number.isFinite(gate.x) || !Number.isFinite(gate.y)) return [];
  const S = RAID_GATE_SIZE;
  const g0 = groundOf(groundAt, gate.x, gate.y);
  const fx = Math.min(1.04, Math.max(0.96, Number(flicker) || 1));
  const poolAlpha = Math.min(RAID_ALPHA_CAP - 0.02, S.poolAlpha * fx);
  const coneAlpha = Math.min(RAID_ALPHA_CAP - 0.02, S.coneAlpha * fx);
  // Fence wedge sits on the fence line, slightly toward the road (east).
  let px = gate.x, py = gate.y;
  if (posts.length) {
    let sx = 0, sy = 0;
    for (const p of posts) { sx += p.x; sy += p.y; }
    px = sx / posts.length; py = sy / posts.length;
  }
  return [
    { kind: 'pool', cell: 0, x: gate.x, y: g0 + S.poolLift, z: -gate.y, w: S.poolW, d: S.poolD, yaw: 0, alpha: poolAlpha, color: RAID_COLOURS.floodWarm },
    { kind: 'cone', cell: 1, x: gate.x, y: g0, z: -gate.y, h: S.headH, w: S.coneW, alpha: coneAlpha, color: RAID_COLOURS.floodWarm },
    { kind: 'wedge', cell: 2, x: px, y: g0 + S.wedgeLift, z: -py, w: S.wedgeW, d: S.wedgeD, yaw: 0, alpha: S.wedgeAlpha, color: RAID_COLOURS.wedgeDark },
  ];
}

// Up to 4 cool flashlight beams from living raiders toward the gate.
export function planFlashlights({ actors = [], gate, groundAt, max = RAID_MAX_BEAMS } = {}) {
  if (!gate || !Number.isFinite(gate.x) || !Number.isFinite(gate.y)) return [];
  const S = RAID_GATE_SIZE;
  const live = [];
  for (const a of actors) {
    if (!a) continue;
    if (a.hp !== undefined && !(a.hp > 0)) continue;
    if (a.state === 'dead' || a.state === 'dying' || a.state === 'leaving' || a.state === 'toStash') continue;
    const dx = a.x - gate.x, dy = a.y - gate.y;
    const d = Math.hypot(dx, dy);
    if (!Number.isFinite(d) || d > S.beamMaxDist) continue;
    live.push({ a, d });
  }
  live.sort((p, q) => p.d - q.d || (p.a.index || 0) - (q.a.index || 0));
  const cards = [];
  for (const item of live) {
    if (cards.length >= Math.min(RAID_MAX_BEAMS, max)) break;
    const a = item.a;
    const hx = a.x, hz = -a.y;
    const gx = gate.x, gz = -gate.y;
    let dx = gx - hx, dz = gz - hz;
    const len = Math.hypot(dx, dz);
    if (len < S.beamMinLen) continue;
    dx /= len; dz /= len;
    const hy = groundOf(groundAt, a.x, a.y) + 1.65;
    cards.push({
      kind: 'beam', cell: 1, x: hx, y: hy, z: hz,
      dx, dz, len: Math.min(len, S.beamMaxLen), w: S.beamW,
      alpha: S.beamAlpha, color: RAID_COLOURS.flashCool,
    });
  }
  return cards;
}

const WINDOW_IDS = ['front_window_1', 'front_window_2'];

// Warm slat gaps behind boarded front windows. Hidden in day (night <= 0.05).
// `openings` is the getOpenings() list (or a map id -> { tier }); `spec` is
// HOUSE_SPEC.openings with scene [x, y], width and height.
export function planWindowGaps({ openings, spec, night = 1 } = {}) {
  if (!(night > 0.05) || !spec) return [];
  const S = RAID_GATE_SIZE;
  const tierOf = (id) => {
    if (Array.isArray(openings)) {
      const o = openings.find((x) => x && x.id === id);
      return o ? Number(o.tier) || 0 : 0;
    }
    if (openings && typeof openings === 'object') return Number((openings[id] || {}).tier) || 0;
    return 0;
  };
  const cards = [];
  for (const id of WINDOW_IDS) {
    if (cards.length >= RAID_MAX_GAPS - 1) break;
    if (tierOf(id) <= 0) continue;
    const o = spec[id];
    if (!o || !Array.isArray(o.scene)) continue;
    const wallX = Number(o.scene[0]);
    const z = -Number(o.scene[1]);
    const cy = 0.08 + Number(o.height) * 0.5 + 0.72; // slat height on the wall
    const w = Math.min(S.gapW, Math.max(0.5, Number(o.width) * 0.78));
    const x = wallX + 0.42; // struck in front of the board faces so the glow shows between the slats
    cards.push(
      { kind: 'gap', cell: 3, x, y: cy + S.gapSlat, z, w, h: S.gapH, yaw: Math.PI / 2, alpha: S.gapAlphaTop, color: RAID_COLOURS.gapWarm },
      { kind: 'gap', cell: 3, x, y: cy - S.gapSlat, z, w, h: S.gapH, yaw: Math.PI / 2, alpha: S.gapAlphaBottom, color: RAID_COLOURS.gapWarm },
    );
  }
  return cards.slice(0, RAID_MAX_GAPS);
}

// Full raid card set for one frame. Reuses `out` when given.
export function composeRaidCards({ now = 0, gate, posts = [], actors = [], openings = [], spec, groundAt, night = 0, maxBeams = RAID_MAX_BEAMS } = {}, out = { cards: [], counts: {} }) {
  const cards = out.cards;
  cards.length = 0;
  const counts = out.counts;
  counts.flood = 0; counts.beams = 0; counts.gaps = 0; counts.total = 0; counts.maxAlpha = 0;
  const flicker = raidFlicker(now);
  out.flicker = +flicker.toFixed(4);
  out.night = +Math.max(0, Math.min(1, Number(night) || 0)).toFixed(3);
  if (!(night > 0.05) || !gate) return out;
  const gateCards = planGate({ gate, posts, groundAt, flicker });
  const beams = planFlashlights({ actors, gate, groundAt, max: maxBeams });
  const gaps = planWindowGaps({ openings, spec, night });
  let maxAlpha = 0;
  for (const c of gateCards) cards.push(c);
  counts.flood = gateCards.length;
  for (const c of beams) cards.push(c);
  counts.beams = beams.length;
  for (const c of gaps) cards.push(c);
  counts.gaps = gaps.length;
  counts.total = cards.length;
  for (const c of cards) if (c.alpha > maxAlpha) maxAlpha = c.alpha;
  counts.maxAlpha = +maxAlpha.toFixed(3);
  return out;
}

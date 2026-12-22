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
//   pool   warm ground pool inside the gate where the player walks
//   cone   warm cone card from the lamp head down to that pool
//   wedge  hard dark shadow band under the fence posts
//   beam   cool flashlight beam card from a raider head toward the gate
//   gap    warm slat gap card behind the boards of a boarded front window
//   smear  soft road smear (warm near the gate, cool under the moon)
//   moon   crescent moon card (Q0 only; same batch, cell 5, no extra draw)
//
// Ground cards (pool, wedge, smear) carry `sx` / `sy`: the local ground
// slope (dy/dx and dy/dy) so the renderer lays the card on the terrain plane
// instead of sinking half of it into the slope.

export const RAID_ALPHA_CAP = 0.45;
export const RAID_FLICKER_HZ = 1.3;
export const RAID_FLICKER_MAX = 0.04;
export const RAID_MAX_BEAMS = 4;
export const RAID_MAX_GAPS = 4;
export const RAID_Q0_CAP = 8; // flood/lamp/cone cards at Q0 (3 gate + 4 beams + 1 spare)
export const RAID_CARD_CAP = 16; // pool + cone + wedge + 4 beams + 4 gaps + 2 road smears
export const RAID_CELL = Object.freeze({ pool: 0, beam: 1, wedge: 2, gap: 3, smear: 4, moon: 5 });
export const RAID_COLOURS = Object.freeze({
  floodWarm: 0xF5D9A0, // 3000 K look
  flashCool: 0xDCE6F2,
  gapWarm: 0xF0C98C,
  wedgeDark: 0x04060A,
  roadWarm: 0xF5D9A0,
  roadCool: 0xDCE6F2,
  moon: 0xFFF6E6,
});
// Base-house front window glass rows (world y): glass spans 1.71..2.81 m.
export const RAID_GLASS_MID_Y = 2.26;
export const RAID_GATE_SIZE = Object.freeze({
  // Pool sits inside the gate (toward the house door), not centred on the
  // gate line, and conforms to the ground slope.
  poolW: 7.0, poolD: 5.8, poolLift: 0.06, poolInset: 1.0, poolAlpha: 0.45,
  headH: 4.4, coneW: 3.6, coneAlpha: 0.38, coneInset: 0.6,
  wedgeW: 2.0, wedgeD: 8.6, wedgeAlpha: 0.42, wedgeLift: 0.05, wedgeInset: 0.3,
  beamAlpha: 0.45, beamW: 3.6, beamMaxLen: 14, beamMinLen: 1.5, beamMaxDist: 48,
  // Gaps sit in the window glass rows, just proud of the board faces (the
  // barricade planks are solid, so a card behind them is never seen; +0.40 m
  // clears the GLB barricade at wall + 0.35 m).
  gapAlphaTop: 0.45, gapAlphaBottom: 0.40, gapW: 1.05, gapH: 0.28, gapRow: 0.30, gapX: 0.40,
  smearAlphaWarm: 0.26, smearAlphaCool: 0.16, smearWarmW: 6.0, smearWarmD: 10.0, smearWarmShift: 6.0,
  smearCoolW: 7.0, smearCoolD: 11.0, smearCoolAhead: 8.5, smearLift: 0.16,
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

// Local ground slope of a w x d footprint centred on (x, y), in map space.
function groundSlope(groundAt, x, y, w, d) {
  const hw = w * 0.5, hd = d * 0.5;
  const sx = (groundOf(groundAt, x + hw, y) - groundOf(groundAt, x - hw, y)) / Math.max(0.1, w);
  const sy = (groundOf(groundAt, x, y + hd) - groundOf(groundAt, x, y - hd)) / Math.max(0.1, d);
  return { sx: Number.isFinite(sx) ? sx : 0, sy: Number.isFinite(sy) ? sy : 0 };
}

// Gate floodlight: 3 cards. `gate` is { x, y } in map coords. `posts` is the
// list of fence post anchors { x, y } near the gate (may be empty).
export function planGate({ gate, posts = [], groundAt, flicker = 1 } = {}) {
  if (!gate || !Number.isFinite(gate.x) || !Number.isFinite(gate.y)) return [];
  const S = RAID_GATE_SIZE;
  const fx = Math.min(1.04, Math.max(0.96, Number(flicker) || 1));
  const poolAlpha = Math.min(RAID_ALPHA_CAP, S.poolAlpha * fx);
  const coneAlpha = Math.min(RAID_ALPHA_CAP, S.coneAlpha * fx);
  // Pool: inside the gate, toward the base house (the gate faces the road,
  // the house door is west of it), laid on the ground plane.
  const cx = gate.x - S.poolInset, cy = gate.y;
  const g0 = groundOf(groundAt, cx, cy);
  const ps = groundSlope(groundAt, cx, cy, S.poolW, S.poolD);
  // Wedge: hard shadow band on the fence line, just inside the gate.
  let px = gate.x, py = gate.y;
  if (posts.length) {
    let sx = 0, sy = 0;
    for (const p of posts) { sx += p.x; sy += p.y; }
    px = sx / posts.length; py = sy / posts.length;
  }
  const wx = px - S.wedgeInset, wy = py;
  const wg = groundOf(groundAt, wx, wy);
  const ws = groundSlope(groundAt, wx, wy, S.wedgeW, S.wedgeD);
  // Cone: from the lamp head above the gate down to the pool centre.
  const kx = gate.x - S.coneInset, ky = gate.y;
  const kg = groundOf(groundAt, kx, ky);
  return [
    { kind: 'pool', cell: RAID_CELL.pool, x: cx, y: g0 + S.poolLift, z: -cy, w: S.poolW, d: S.poolD, sx: ps.sx, sy: ps.sy, yaw: 0, alpha: poolAlpha, color: RAID_COLOURS.floodWarm },
    { kind: 'cone', cell: RAID_CELL.beam, x: kx, y: kg, z: -ky, h: S.headH, w: S.coneW, alpha: coneAlpha, color: RAID_COLOURS.floodWarm },
    { kind: 'wedge', cell: RAID_CELL.wedge, x: wx, y: wg + S.wedgeLift, z: -wy, w: S.wedgeW, d: S.wedgeD, sx: ws.sx, sy: ws.sy, yaw: 0, alpha: S.wedgeAlpha, color: RAID_COLOURS.wedgeDark },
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
      kind: 'beam', cell: RAID_CELL.beam, x: hx, y: hy, z: hz,
      dx, dz, len: Math.min(len, S.beamMaxLen), w: S.beamW,
      alpha: S.beamAlpha, color: RAID_COLOURS.flashCool,
    });
  }
  return cards;
}

const WINDOW_IDS = ['front_window_1', 'front_window_2'];

// Warm slat gaps behind the boards of the boarded front windows. Hidden in
// day (night <= 0.05). `openings` is the getOpenings() list (or a map
// id -> { tier }); `spec` is HOUSE_SPEC.openings with scene [x, y] and width.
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
    const w = Math.min(S.gapW, Math.max(0.5, Number(o.width) * 0.86));
    const x = wallX + S.gapX; // just proud of the board faces (board bolts reach wall + 0.27, GLB barricade wall + 0.35)
    cards.push(
      { kind: 'gap', cell: RAID_CELL.gap, x, y: RAID_GLASS_MID_Y + S.gapRow, z, w, h: S.gapH, yaw: Math.PI / 2, alpha: S.gapAlphaTop, color: RAID_COLOURS.gapWarm },
      { kind: 'gap', cell: RAID_CELL.gap, x, y: RAID_GLASS_MID_Y - S.gapRow, z, w, h: S.gapH, yaw: Math.PI / 2, alpha: S.gapAlphaBottom, color: RAID_COLOURS.gapWarm },
    );
  }
  return cards.slice(0, RAID_MAX_GAPS);
}

// Road night smears: one soft warm smear on the road just outside the gate
// and one soft cool smear on the road under the moon (ahead of the player).
// Both are soft ellipses (cell smear) laid on the ground plane: no hard
// edges, no lines across the lane, low strength.
export function planRoadSmears({ gate, groundAt, cool = null } = {}) {
  const S = RAID_GATE_SIZE;
  const cards = [];
  if (gate && Number.isFinite(gate.x) && Number.isFinite(gate.y)) {
    const x = gate.x + S.smearWarmShift, y = gate.y;
    const g = groundOf(groundAt, x, y);
    const s = groundSlope(groundAt, x, y, S.smearWarmW, S.smearWarmD);
    cards.push({ kind: 'smear', cell: RAID_CELL.smear, x, y: g + S.smearLift, z: -y, w: S.smearWarmW, d: S.smearWarmD, sx: s.sx, sy: s.sy, alpha: S.smearAlphaWarm, color: RAID_COLOURS.roadWarm });
  }
  if (cool && Number.isFinite(cool.x) && Number.isFinite(cool.y)) {
    const x = cool.x, y = cool.y;
    const g = groundOf(groundAt, x, y);
    const s = groundSlope(groundAt, x, y, S.smearCoolW, S.smearCoolD);
    cards.push({ kind: 'smear', cell: RAID_CELL.smear, x, y: g + S.smearLift, z: -y, w: S.smearCoolW, d: S.smearCoolD, sx: s.sx, sy: s.sy, alpha: S.smearAlphaCool, color: RAID_COLOURS.roadCool });
  }
  return cards;
}

// Q0 crescent moon card: the moon quad folded into the raid card batch so the
// phone pays no separate moon draw. `moon` = { x, y, z, size, opacity } in
// world space from visual_atmosphere.debug(). The crescent sillhouette is
// atlas cell 5. Brightness is carried by the colour (opacity / alpha cap), so
// the alpha stays <= 0.45 and the crescent keeps its full brightness.
export function planMoonCard({ moon } = {}) {
  if (!moon || !(Number(moon.opacity) > 0.01)) return null;
  const x = Number(moon.x), y = Number(moon.y), z = Number(moon.z);
  if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) return null;
  const size = Number.isFinite(Number(moon.size)) ? Number(moon.size) : 18;
  const alpha = RAID_ALPHA_CAP;
  return {
    kind: 'moon', cell: RAID_CELL.moon, x, y, z, size, alpha,
    bright: Math.min(2.06, Math.max(0.2, Number(moon.opacity) / alpha)),
    color: RAID_COLOURS.moon,
  };
}

// Full raid card set for one frame. Reuses `out` when given.
export function composeRaidCards({ now = 0, gate, posts = [], actors = [], openings = [], spec, groundAt, night = 0, cool = null, moon = null, maxBeams = RAID_MAX_BEAMS } = {}, out = { cards: [], counts: {} }) {
  const cards = out.cards;
  cards.length = 0;
  const counts = out.counts;
  counts.flood = 0; counts.beams = 0; counts.gaps = 0; counts.road = 0; counts.sky = 0; counts.total = 0; counts.maxAlpha = 0;
  const flicker = raidFlicker(now);
  out.flicker = +flicker.toFixed(4);
  out.night = +Math.max(0, Math.min(1, Number(night) || 0)).toFixed(3);
  if (!(night > 0.05)) return out;
  const gateCards = gate ? planGate({ gate, posts, groundAt, flicker }) : [];
  const beams = gate ? planFlashlights({ actors, gate, groundAt, max: maxBeams }) : [];
  const gaps = gate ? planWindowGaps({ openings, spec, night }) : [];
  const smears = gate ? planRoadSmears({ gate, groundAt, cool }) : [];
  const sky = planMoonCard({ moon });
  let maxAlpha = 0;
  for (const c of gateCards) cards.push(c);
  counts.flood = gateCards.length;
  for (const c of beams) cards.push(c);
  counts.beams = beams.length;
  for (const c of gaps) cards.push(c);
  counts.gaps = gaps.length;
  for (const c of smears) cards.push(c);
  counts.road = smears.length;
  if (sky) cards.push(sky);
  counts.sky = sky ? 1 : 0;
  counts.total = cards.length;
  for (const c of cards) if (c.alpha > maxAlpha) maxAlpha = c.alpha;
  counts.maxAlpha = +maxAlpha.toFixed(3);
  return out;
}

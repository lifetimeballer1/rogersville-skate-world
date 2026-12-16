// Rogersville: "Mend, don't build" base logic.
//
// Pure JS (no THREE, no DOM, no storage), in the same style as base_tiers.js
// and siege.js: the caller (game.js, later) owns rendering, input, inventory
// persistence and applying results. Nothing here is wired into the game yet.
//
// This is a separate rule set from the live base.js / base_tiers.js pieces
// (Lash -> Timber -> Block -> Sheet -> Plate). Mend tiers are the three
// survival-arc tiers from the base-building research: Makeshift -> Mended ->
// Proper, on one fixed 8x8 plot of 2 m tiles anchored to an existing place.
//
// Core promises encoded here:
//   - 2 m grid, 8x8 tiles, 90-degree edge rotation, paint-a-run placement.
//   - 64-piece cap, split visibly: Structure <= 40, Facilities <= 12,
//     Comfort <= 12.
//   - Base phase is forgiving: undo, and removal refunds 100% of everything
//     invested (build + upgrades), whatever the piece's current HP.
//   - No structural-collapse simulation. One support rule, checked before a
//     piece lands: a raised piece (platform/roof) needs support at >= 2
//     corners. Illegal = refused with a reason, never a later collapse.
//   - Comfort counts once per category (sleep/warmth/food/light/board/
//     memory), so duplicates never stack.
//   - "Interest" is an honest, shown-at-dusk score: stored goods and light
//     and smoke draw the night in; noise lines push it back.
//   - Raid failure is soft: a capped share of stored food/fuel is stolen,
//     pieces are damaged but mendable, facilities are never destroyed,
//     parts are never taken, and one night never ends the run.
//
// Resource keys are the canonical ids from ids.js (metal = scrap,
// cloth = meds/cloth). Costs are the research table's tuning proposal and
// still need calibration against real run yields.

export const MEND_GRID_M = 2.0;
export const MEND_GRID_W = 8;
export const MEND_GRID_H = 8;
export const MEND_MAX_PIECES = 64;
export const MEND_CAPS = Object.freeze({ structure: 40, facility: 12, comfort: 12 });
export const MEND_CATEGORIES = Object.freeze(['structure', 'facility', 'comfort']);

export const MEND_TIER_MIN = 1;
export const MEND_TIER_MAX = 3;
export const MEND_TIER_NAMES = Object.freeze({ 1: 'Makeshift', 2: 'Mended', 3: 'Proper' });

export const COMFORT_CATEGORIES = Object.freeze(
  ['sleep', 'warmth', 'food', 'light', 'board', 'memory'],
);
export const COMFORT_MAX = 10;

// Stable refusal reasons, mirroring base.js BASE_REASONS style.
export const MEND_REASONS = Object.freeze({
  OK: 'ok',
  UNKNOWN_TYPE: 'unknown-type',
  OUTSIDE_PLOT: 'outside-plot',
  OCCUPIED: 'occupied',
  CAP: 'cap',
  CATEGORY_CAP: 'category-cap',
  TYPE_LIMIT: 'type-limit',
  SUPPORT: 'support',
  TIER_MAX: 'tier-max',
  NOT_AFFORDABLE: 'not-affordable',
  NOT_BASE_PHASE: 'not-base-phase',
  NO_PIECE: 'no-piece',
  NOTHING_TO_UNDO: 'nothing-to-undo',
  BAD_RUN: 'bad-run',
});

const REASON_TEXT = {
  ok: 'OK',
  'unknown-type': 'Unknown piece type',
  'outside-plot': "That's the neighbour's hedge. It has seen things.",
  occupied: 'Something is already mended there',
  cap: "Pieces 64/64 — the yard can only hold so much optimism.",
  'category-cap': 'That corner of the yard is full',
  'type-limit': 'One of those is plenty',
  support: 'A roof needs something under at least two corners',
  'tier-max': 'Already as proper as it gets',
  'not-affordable': 'Not enough in the stash for that',
  'not-base-phase': 'Mending waits for the base phase',
  'no-piece': 'Nothing there to mend',
  'nothing-to-undo': 'Nothing to undo',
  'bad-run': 'Paint runs go in a straight line',
};

// Piece table. `place`: 'edge' (one 2 m tile edge, rotated by side) or
// 'tile' (one 2 m tile; `layer` separates ground pieces from raised ones so
// a roof can sit over a cot). `costs` is [build, upgrade to 2, upgrade to 3]
// with null past the piece's max tier. `hp` is max HP per tier.
export const MEND_PIECES = Object.freeze({
  fence:      { label: 'Fence',        category: 'structure', place: 'edge', hp: [35, 80, 170],   costs: [{ wood: 3 }, { metal: 2 }, { metal: 2, parts: 1 }] },
  wall:       { label: 'Wall',         category: 'structure', place: 'edge', hp: [60, 140, 320],  costs: [{ wood: 4 }, { metal: 3 }, { metal: 3, parts: 1 }] },
  barricade:  { label: 'Barricade',    category: 'structure', place: 'edge', hp: [45, 105, 240],  costs: [{ wood: 2 }, { metal: 2 }, { metal: 2, parts: 1 }] },
  gate:       { label: 'Board gate',   category: 'structure', place: 'edge', hp: [55, 130, 300],  costs: [{ wood: 4, metal: 1 }, { metal: 2 }, { parts: 1 }] },
  door:       { label: 'Door',         category: 'structure', place: 'edge', hp: [50, 120, 280],  costs: [{ wood: 3 }, { metal: 2 }, { parts: 1 }] },
  post:       { label: 'Post',         category: 'structure', place: 'tile', layer: 'ground', hp: [40, 95, null], costs: [{ wood: 2 }, { metal: 1 }, null] },
  platform:   { label: 'Platform',     category: 'structure', place: 'tile', layer: 'raised', hp: [50, 120, null], costs: [{ wood: 4 }, { metal: 2 }, null] },
  roof:       { label: 'Roof',         category: 'structure', place: 'tile', layer: 'raised', hp: [45, 110, null], costs: [{ wood: 4 }, { metal: 2 }, null] },
  spike:      { label: 'Spike strip',  category: 'structure', place: 'tile', layer: 'ground', hp: [25, 60, null], costs: [{ metal: 2 }, { parts: 1 }, null] },
  noise_line: { label: 'Noise line',   category: 'structure', place: 'edge', hp: [10, null, null], costs: [{ metal: 1 }, null, null] },

  workbench:  { label: 'Workbench',    category: 'facility', place: 'tile', layer: 'ground', limit: 1, hp: [80, 180, null], costs: [{ wood: 6, metal: 2 }, { metal: 3, parts: 2 }, null] },
  storage:    { label: 'Storage crate', category: 'facility', place: 'tile', layer: 'ground', limit: 3, hp: [60, 140, null], costs: [{ wood: 4 }, { metal: 2 }, null] },
  rain_barrel: { label: 'Rain barrel', category: 'facility', place: 'tile', layer: 'ground', limit: 3, hp: [50, 120, null], costs: [{ metal: 3 }, { parts: 1 }, null] },
  garden:     { label: 'Garden box',   category: 'facility', place: 'tile', layer: 'ground', limit: 3, hp: [40, 95, null], costs: [{ wood: 3, water: 1 }, { metal: 2 }, null], comfort: { food: 1 } },
  first_aid:  { label: 'First-aid shelf', category: 'facility', place: 'tile', layer: 'ground', limit: 1, hp: [50, 120, null], costs: [{ wood: 3, cloth: 2 }, { cloth: 2, parts: 1 }, null] },
  lantern:    { label: 'Lantern',      category: 'facility', place: 'tile', layer: 'ground', hp: [25, 60, null], costs: [{ metal: 1 }, { parts: 1 }, null], comfort: { light: 1 } },

  cot:        { label: 'Cot',          category: 'comfort', place: 'tile', layer: 'ground', hp: [40, 95, null], costs: [{ wood: 4, metal: 1 }, { metal: 2 }, null], comfort: { sleep: 2 } },
  stove:      { label: 'Stove',        category: 'comfort', place: 'tile', layer: 'ground', limit: 1, hp: [70, 160, null], costs: [{ metal: 4 }, { parts: 2 }, null], comfort: { warmth: 2, food: 1 } },
  radio:      { label: 'Radio',        category: 'comfort', place: 'tile', layer: 'ground', limit: 1, hp: [35, 85, null], costs: [{ metal: 2, parts: 1 }, { parts: 2 }, null], comfort: { memory: 1 } },
  board_rack: { label: 'Board rack',   category: 'comfort', place: 'tile', layer: 'ground', limit: 1, hp: [40, 95, null], costs: [{ wood: 3 }, { metal: 2 }, null], comfort: { board: 2 } },
  rug:        { label: 'Rug',          category: 'comfort', place: 'tile', layer: 'ground', hp: [15, null, null], costs: [{ cloth: 2 }, null, null], comfort: { memory: 1 } },
  chair:      { label: 'Chair',        category: 'comfort', place: 'tile', layer: 'ground', hp: [25, null, null], costs: [{ wood: 2 }, null, null], comfort: { sleep: 1 } },
  sign:       { label: 'Painted sign', category: 'comfort', place: 'tile', layer: 'ground', hp: [20, null, null], costs: [{ wood: 1, metal: 1 }, null, null], comfort: { memory: 1 } },
  plant:      { label: 'Plant',        category: 'comfort', place: 'tile', layer: 'ground', hp: [15, null, null], costs: [{ wood: 1, water: 1 }, null, null], comfort: { memory: 1 } },
});

const SIDES = ['n', 'e', 's', 'w'];
const SIDE_DELTA = { n: [0, 1], e: [1, 0], s: [0, -1], w: [-1, 0] };
// Corners an edge touches, as [dx, dy] from the tile's min corner.
const SIDE_CORNERS = {
  n: [[0, 1], [1, 1]],
  s: [[0, 0], [1, 0]],
  e: [[1, 0], [1, 1]],
  w: [[0, 0], [0, 1]],
};
// Edge pieces that can hold a roof up. A noise line holds up nothing but
// its own opinion.
const SUPPORT_EDGE_TYPES = new Set(['fence', 'wall', 'barricade', 'gate', 'door']);

function clampInt(v, lo, hi, fallback) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(lo, Math.min(hi, n)) : fallback;
}

function cleanCost(cost) {
  const out = {};
  for (const [k, v] of Object.entries(cost || {})) {
    const n = Math.round(Number(v) || 0);
    if (n > 0) out[k] = n;
  }
  return out;
}

function addCosts(a, b) {
  const out = cleanCost(a);
  for (const [k, v] of Object.entries(cleanCost(b))) out[k] = (out[k] || 0) + v;
  return out;
}

function scaleCost(cost, n) {
  const out = {};
  for (const [k, v] of Object.entries(cleanCost(cost))) out[k] = v * n;
  return out;
}

export function mendPieceDef(type) {
  return MEND_PIECES[type] || null;
}

export function mendTierOf(piece) {
  const t = piece && typeof piece === 'object' ? piece.tier : piece;
  return clampInt(t, MEND_TIER_MIN, MEND_TIER_MAX, 1);
}

export function mendTierLabel(tier) {
  return MEND_TIER_NAMES[mendTierOf(tier)];
}

export function mendMaxTier(type) {
  const def = mendPieceDef(type);
  if (!def) return 0;
  let max = 1;
  for (let t = 2; t <= MEND_TIER_MAX; t++) if (def.costs[t - 1]) max = t;
  return max;
}

export function mendMaxHp(type, tier) {
  const def = mendPieceDef(type);
  if (!def) return 0;
  const t = Math.min(mendTierOf(tier), mendMaxTier(type));
  return def.hp[t - 1] || def.hp[0];
}

// Cost to build (tier 1) or to upgrade INTO `toTier`. Null past max tier.
export function mendCostFor(type, toTier) {
  const def = mendPieceDef(type);
  if (!def) return null;
  const t = clampInt(toTier, 1, MEND_TIER_MAX, 1);
  const cost = def.costs[t - 1];
  return cost ? cleanCost(cost) : null;
}

// Everything ever paid for a piece at this tier (build + each upgrade).
export function mendInvested(type, tier) {
  let total = {};
  const t = Math.min(mendTierOf(tier), mendMaxTier(type) || 1);
  for (let k = 1; k <= t; k++) total = addCosts(total, mendCostFor(type, k));
  return total;
}

// Base-phase removal refund: 100% of invested, regardless of HP. Outside
// the base phase there is no refund (removal itself is refused there too).
export function mendRefundFor(piece, phase) {
  if (!piece || phase !== 'base') return {};
  return mendInvested(piece.type, piece.tier);
}

// ------------------------------------------------------------------ grid ----

export function mendCellInPlot(cell) {
  return Array.isArray(cell)
    && Number.isInteger(cell[0]) && Number.isInteger(cell[1])
    && cell[0] >= 0 && cell[0] < MEND_GRID_W
    && cell[1] >= 0 && cell[1] < MEND_GRID_H;
}

// Tile centre in metres from the plot's min corner.
export function mendCellCenterM(cell) {
  return [(cell[0] + 0.5) * MEND_GRID_M, (cell[1] + 0.5) * MEND_GRID_M];
}

export function mendRotateSide(side, turns) {
  const i = SIDES.indexOf(side);
  if (i < 0) return 'n';
  const t = clampInt(turns, -8, 8, 1);
  return SIDES[((i + t) % 4 + 4) % 4];
}

// One canonical key per physical edge, whichever neighbouring tile names it.
// Vertical edges: `v:x:y` for the edge west of tile (x, y), x in 0..8.
// Horizontal edges: `h:x:y` for the edge south of tile (x, y), y in 0..8.
export function mendEdgeKey(cell, side) {
  const [x, y] = cell;
  if (side === 'w') return 'v:' + x + ':' + y;
  if (side === 'e') return 'v:' + (x + 1) + ':' + y;
  if (side === 's') return 'h:' + x + ':' + y;
  return 'h:' + x + ':' + (y + 1); // 'n'
}

function pieceKey(piece) {
  const def = mendPieceDef(piece.type);
  if (!def) return '?:' + piece.type;
  if (def.place === 'edge') return 'edge:' + mendEdgeKey(piece.cell, piece.side || 'n');
  return 'tile:' + (def.layer || 'ground') + ':' + piece.cell[0] + ':' + piece.cell[1];
}

export function mendCounts(pieces) {
  const counts = { total: 0, structure: 0, facility: 0, comfort: 0, byType: {} };
  for (const p of pieces || []) {
    const def = mendPieceDef(p.type);
    if (!def) continue;
    counts.total += 1;
    counts[def.category] += 1;
    counts.byType[p.type] = (counts.byType[p.type] || 0) + 1;
  }
  return counts;
}

// --------------------------------------------------------------- support ----

// Distinct corners of `cell` held up by edge pieces on its boundary, plus
// 2 if a post stands under the tile itself. Returns a count 0..4 (+post).
export function mendSupportCorners(pieces, cell) {
  const corners = new Set();
  let postUnder = false;
  for (const p of pieces || []) {
    if (p.type === 'post' && p.cell[0] === cell[0] && p.cell[1] === cell[1]) {
      postUnder = true;
      continue;
    }
    if (!SUPPORT_EDGE_TYPES.has(p.type)) continue;
    // Which side of `cell` is this edge on, if any?
    for (const side of SIDES) {
      if (mendEdgeKey(cell, side) === mendEdgeKey(p.cell, p.side || 'n')) {
        for (const [dx, dy] of SIDE_CORNERS[side]) corners.add(dx + ',' + dy);
      }
    }
  }
  return corners.size + (postUnder ? 2 : 0);
}

export function mendIsSupported(pieces, cell) {
  return mendSupportCorners(pieces, cell) >= 2;
}

// Raised pieces that would be left unsupported by a piece list. Placement
// and removal both refuse to create these; this is the audit helper.
export function mendUnsupported(pieces) {
  return (pieces || []).filter((p) => {
    const def = mendPieceDef(p.type);
    return def && def.layer === 'raised' && !mendIsSupported(pieces, p.cell);
  });
}

// ----------------------------------------------------------------- state ----

// State is a plain serialisable object. Every mutator below returns a new
// state and never mutates its input, so undo is just keeping snapshots.
// `phase`: 'base' (untimed mending) or anything else ('run'/'night'), where
// placement/removal/upgrade are refused. `inventory` is the stash the costs
// are paid from / refunded to; `stored` is goods sitting in the base that
// Interest and raids care about (kept separate so carrying food home is a
// choice, not an accident).
export function createMendState(opts) {
  const o = opts || {};
  return {
    version: 1,
    phase: o.phase || 'base',
    pieces: (o.pieces || []).map(normalizePiece).filter(Boolean),
    inventory: cleanCost(o.inventory),
    stored: cleanCost(o.stored),
    history: [],
    nextId: clampInt(o.nextId, 1, 1e9, 1),
  };
}

function normalizePiece(p) {
  if (!p || !mendPieceDef(p.type) || !mendCellInPlot(p.cell)) return null;
  const def = mendPieceDef(p.type);
  const tier = Math.min(mendTierOf(p.tier), mendMaxTier(p.type));
  const maxHp = mendMaxHp(p.type, tier);
  const out = {
    id: p.id != null ? String(p.id) : null,
    type: p.type,
    cell: [p.cell[0], p.cell[1]],
    tier,
    hp: clampInt(p.hp, 0, maxHp, maxHp),
  };
  if (def.place === 'edge') out.side = SIDES.includes(p.side) ? p.side : 'n';
  return out;
}

function cloneState(state) {
  return {
    version: 1,
    phase: state.phase,
    pieces: state.pieces.map((p) => ({ ...p, cell: [p.cell[0], p.cell[1]] })),
    inventory: { ...state.inventory },
    stored: { ...state.stored },
    history: state.history.slice(),
    nextId: state.nextId,
  };
}

function snapshot(state) {
  return {
    pieces: state.pieces.map((p) => ({ ...p, cell: [p.cell[0], p.cell[1]] })),
    inventory: { ...state.inventory },
    stored: { ...state.stored },
    nextId: state.nextId,
  };
}

function fail(state, reason) {
  return { ok: false, reason, message: REASON_TEXT[reason] || reason, state };
}

function canAfford(inventory, cost) {
  return Object.entries(cost).every(([k, v]) => (inventory[k] || 0) >= v);
}

function pay(inventory, cost, sign) {
  const out = { ...inventory };
  for (const [k, v] of Object.entries(cost)) {
    out[k] = Math.max(0, (out[k] || 0) + sign * v);
    if (out[k] === 0) delete out[k];
  }
  return out;
}

// Validate one placement against a piece list (no inventory check).
// Returns { ok, reason, message } — the ghost-preview query.
export function mendCanPlace(pieces, type, cell, side) {
  const def = mendPieceDef(type);
  if (!def) return { ok: false, reason: MEND_REASONS.UNKNOWN_TYPE, message: REASON_TEXT['unknown-type'] };
  if (!mendCellInPlot(cell)) return { ok: false, reason: MEND_REASONS.OUTSIDE_PLOT, message: REASON_TEXT['outside-plot'] };
  const candidate = { type, cell, side: def.place === 'edge' ? (SIDES.includes(side) ? side : 'n') : undefined };
  const key = pieceKey(candidate);
  if ((pieces || []).some((p) => pieceKey(p) === key)) {
    return { ok: false, reason: MEND_REASONS.OCCUPIED, message: REASON_TEXT.occupied };
  }
  const counts = mendCounts(pieces);
  if (counts.total >= MEND_MAX_PIECES) return { ok: false, reason: MEND_REASONS.CAP, message: REASON_TEXT.cap };
  if (counts[def.category] >= MEND_CAPS[def.category]) {
    return { ok: false, reason: MEND_REASONS.CATEGORY_CAP, message: REASON_TEXT['category-cap'] };
  }
  if (def.limit && (counts.byType[type] || 0) >= def.limit) {
    return { ok: false, reason: MEND_REASONS.TYPE_LIMIT, message: REASON_TEXT['type-limit'] };
  }
  if (def.layer === 'raised' && !mendIsSupported(pieces, cell)) {
    return { ok: false, reason: MEND_REASONS.SUPPORT, message: REASON_TEXT.support };
  }
  return { ok: true, reason: MEND_REASONS.OK, message: REASON_TEXT.ok };
}

export function mendPlace(state, type, cell, side) {
  if (state.phase !== 'base') return fail(state, MEND_REASONS.NOT_BASE_PHASE);
  const check = mendCanPlace(state.pieces, type, cell, side);
  if (!check.ok) return fail(state, check.reason);
  const cost = mendCostFor(type, 1);
  if (!canAfford(state.inventory, cost)) return fail(state, MEND_REASONS.NOT_AFFORDABLE);
  const next = cloneState(state);
  next.history.push(snapshot(state));
  const def = mendPieceDef(type);
  const piece = {
    id: 'm' + next.nextId,
    type,
    cell: [cell[0], cell[1]],
    tier: 1,
    hp: mendMaxHp(type, 1),
  };
  next.nextId += 1;
  if (def.place === 'edge') piece.side = SIDES.includes(side) ? side : 'n';
  next.pieces.push(piece);
  next.inventory = pay(next.inventory, cost, -1);
  return { ok: true, reason: 'ok', message: REASON_TEXT.ok, state: next, piece, cost };
}

// Paint a straight run: for edge pieces, drag along one row/column of tiles
// keeping the same side (a fence line); for tile pieces, a row/column of
// tiles. Atomic: the whole run lands (one undo step, one total cost) or
// nothing does, with the first refusal reason reported.
export function mendPaintRun(state, type, fromCell, toCell, side) {
  if (state.phase !== 'base') return fail(state, MEND_REASONS.NOT_BASE_PHASE);
  const def = mendPieceDef(type);
  if (!def) return fail(state, MEND_REASONS.UNKNOWN_TYPE);
  if (!mendCellInPlot(fromCell) || !mendCellInPlot(toCell)) return fail(state, MEND_REASONS.OUTSIDE_PLOT);
  const dx = Math.sign(toCell[0] - fromCell[0]);
  const dy = Math.sign(toCell[1] - fromCell[1]);
  if (dx !== 0 && dy !== 0) return fail(state, MEND_REASONS.BAD_RUN);
  const length = Math.max(Math.abs(toCell[0] - fromCell[0]), Math.abs(toCell[1] - fromCell[1])) + 1;
  const cells = [];
  for (let i = 0; i < length; i++) cells.push([fromCell[0] + dx * i, fromCell[1] + dy * i]);

  const trial = state.pieces.slice();
  for (const cell of cells) {
    const check = mendCanPlace(trial, type, cell, side);
    if (!check.ok) return fail(state, check.reason);
    const ghost = { type, cell, side: def.place === 'edge' ? (SIDES.includes(side) ? side : 'n') : undefined, tier: 1, hp: mendMaxHp(type, 1) };
    trial.push(ghost);
  }
  const cost = scaleCost(mendCostFor(type, 1), length);
  if (!canAfford(state.inventory, cost)) return fail(state, MEND_REASONS.NOT_AFFORDABLE);

  const next = cloneState(state);
  next.history.push(snapshot(state));
  const placed = [];
  for (const cell of cells) {
    const piece = { id: 'm' + next.nextId, type, cell: [cell[0], cell[1]], tier: 1, hp: mendMaxHp(type, 1) };
    next.nextId += 1;
    if (def.place === 'edge') piece.side = SIDES.includes(side) ? side : 'n';
    next.pieces.push(piece);
    placed.push(piece);
  }
  next.inventory = pay(next.inventory, cost, -1);
  return { ok: true, reason: 'ok', message: REASON_TEXT.ok, state: next, pieces: placed, cost };
}

function findPieceIndex(state, idOrPiece) {
  const id = idOrPiece && typeof idOrPiece === 'object' ? idOrPiece.id : idOrPiece;
  return state.pieces.findIndex((p) => p.id === String(id));
}

// Remove with a full base-phase refund. Refused if it would leave a raised
// piece unsupported — take the roof down first, nothing collapses.
export function mendRemove(state, idOrPiece) {
  if (state.phase !== 'base') return fail(state, MEND_REASONS.NOT_BASE_PHASE);
  const idx = findPieceIndex(state, idOrPiece);
  if (idx < 0) return fail(state, MEND_REASONS.NO_PIECE);
  const piece = state.pieces[idx];
  const rest = state.pieces.filter((_, i) => i !== idx);
  if (mendUnsupported(rest).length > 0) return fail(state, MEND_REASONS.SUPPORT);
  const refund = mendRefundFor(piece, state.phase);
  const next = cloneState(state);
  next.history.push(snapshot(state));
  next.pieces = rest.map((p) => ({ ...p, cell: [p.cell[0], p.cell[1]] }));
  next.inventory = pay(next.inventory, refund, +1);
  return { ok: true, reason: 'ok', message: REASON_TEXT.ok, state: next, piece, refund };
}

export function mendUpgrade(state, idOrPiece) {
  if (state.phase !== 'base') return fail(state, MEND_REASONS.NOT_BASE_PHASE);
  const idx = findPieceIndex(state, idOrPiece);
  if (idx < 0) return fail(state, MEND_REASONS.NO_PIECE);
  const piece = state.pieces[idx];
  if (piece.tier >= mendMaxTier(piece.type)) return fail(state, MEND_REASONS.TIER_MAX);
  const cost = mendCostFor(piece.type, piece.tier + 1);
  if (!canAfford(state.inventory, cost)) return fail(state, MEND_REASONS.NOT_AFFORDABLE);
  const next = cloneState(state);
  next.history.push(snapshot(state));
  const upgraded = next.pieces[idx];
  const oldMax = mendMaxHp(upgraded.type, upgraded.tier);
  upgraded.tier += 1;
  const newMax = mendMaxHp(upgraded.type, upgraded.tier);
  // Keep the damage fraction: upgrading a half-broken wall mends it
  // proportionally, it does not secretly repair it for free.
  upgraded.hp = Math.max(1, Math.round(newMax * (oldMax > 0 ? upgraded.hp / oldMax : 1)));
  next.inventory = pay(next.inventory, cost, -1);
  return { ok: true, reason: 'ok', message: REASON_TEXT.ok, state: next, piece: upgraded, cost };
}

export function mendUndo(state) {
  if (state.phase !== 'base') return fail(state, MEND_REASONS.NOT_BASE_PHASE);
  if (!state.history.length) return fail(state, MEND_REASONS.NOTHING_TO_UNDO);
  const next = cloneState(state);
  const prev = next.history.pop();
  next.pieces = prev.pieces;
  next.inventory = prev.inventory;
  next.stored = prev.stored;
  next.nextId = prev.nextId;
  return { ok: true, reason: 'ok', message: REASON_TEXT.ok, state: next };
}

export function mendSetPhase(state, phase) {
  const next = cloneState(state);
  next.phase = phase || 'base';
  if (next.phase !== 'base') next.history = []; // undo is a base-phase promise
  return next;
}

// ---------------------------------------------------------------- comfort ----

// One item per category counts (the best in that category); duplicates add
// nothing. Total is capped at COMFORT_MAX. Returns the per-category winners
// so the HUD can say *why* the score is what it is.
export function mendComfort(pieces) {
  const byCategory = {};
  for (const cat of COMFORT_CATEGORIES) byCategory[cat] = 0;
  for (const p of pieces || []) {
    const def = mendPieceDef(p.type);
    if (!def || !def.comfort) continue;
    // A higher tier is a better version of the same comfort, not a second one.
    const tierBonus = p.tier >= 2 ? 1 : 0;
    for (const [cat, points] of Object.entries(def.comfort)) {
      byCategory[cat] = Math.max(byCategory[cat] || 0, points + tierBonus);
    }
  }
  const raw = Object.values(byCategory).reduce((a, b) => a + b, 0);
  return { total: Math.min(COMFORT_MAX, raw), byCategory };
}

// --------------------------------------------------------------- interest ----

export const INTEREST_BANDS = Object.freeze([
  { max: 9, label: 'Quiet', line: 'Interest: Quiet. The town is minding its business.' },
  { max: 24, label: 'Noticed', line: 'Interest: Noticed. Something out there knows the porch light.' },
  { max: 44, label: 'Moderate', line: 'Interest: Moderate. The town has noticed your soup.' },
  { max: 69, label: 'Loud', line: 'Interest: Loud. That is a lot of stored supper.' },
  { max: Infinity, label: 'Beacon', line: 'Interest: Beacon. You are basically ringing a dinner bell.' },
]);

// Bridge to the live game: game.js duskInterest() scores 0..11 (neutral 4),
// not mendInterest's 0..100. Same labels/lines, thresholds on the live scale,
// so the band shown at dusk is the band the raid scale actually used.
export const LIVE_INTEREST_BANDS = Object.freeze([
  { max: 2, label: 'Quiet', line: 'Interest: Quiet. The town is minding its business.' },
  { max: 4, label: 'Noticed', line: 'Interest: Noticed. Something out there knows the porch light.' },
  { max: 6, label: 'Moderate', line: 'Interest: Moderate. The town has noticed your soup.' },
  { max: 8, label: 'Loud', line: 'Interest: Loud. That is a lot of stored supper.' },
  { max: Infinity, label: 'Beacon', line: 'Interest: Beacon. You are basically ringing a dinner bell.' },
]);

export function interestBandForScore(score) {
  const n = Number.isFinite(Number(score)) ? Number(score) : 0;
  const band = LIVE_INTEREST_BANDS.find((b) => n <= b.max) || LIVE_INTEREST_BANDS[LIVE_INTEREST_BANDS.length - 1];
  return { label: band.label, line: band.line };
}

// Honest dusk score. `input` is a mend state or { pieces, stored }.
// opts: { lanternsLit, stoveLit } — defaults count placed lanterns/stove as
// lit, so dousing them for a quiet night is an explicit caller choice.
// Noise lines subtract: early warning makes the place less worth visiting.
export function mendInterest(input, opts) {
  const o = opts || {};
  const pieces = (input && input.pieces) || [];
  const stored = cleanCost((input && input.stored) || {});
  const counts = mendCounts(pieces);
  const lanternsLit = o.lanternsLit != null
    ? clampInt(o.lanternsLit, 0, 99, 0)
    : (counts.byType.lantern || 0);
  const stoveLit = o.stoveLit != null ? !!o.stoveLit : (counts.byType.stove || 0) > 0;
  const noiseLines = counts.byType.noise_line || 0;

  const breakdown = {
    food: (stored.food || 0) * 1,
    fuel: (stored.fuel || 0) * 2,
    meds: (stored.cloth || 0) * 1.5,
    water: (stored.water || 0) * 0.5,
    lanterns: lanternsLit * 3,
    stoveSmoke: stoveLit ? 4 : 0,
    noiseLines: -noiseLines * 2,
  };
  const raw = Object.values(breakdown).reduce((a, b) => a + b, 0);
  const score = Math.max(0, Math.min(100, Math.round(raw)));
  const band = INTEREST_BANDS.find((b) => score <= b.max) || INTEREST_BANDS[INTEREST_BANDS.length - 1];
  return { score, label: band.label, line: band.line, breakdown, lanternsLit, stoveLit, noiseLines };
}

// ------------------------------------------------------------------- raid ----

export const RAID_STEAL_FRACTION = 0.25; // of stored food/fuel, capped
export const RAID_STEAL_CAP = 6;         // per resource, per night

// Soft-failure raid outcome. Pure and deterministic: the caller decides
// whether the night breached (pathing/combat live elsewhere) and how many
// came; this decides what it costs, and the answer is never "the run".
//   - Steals at most RAID_STEAL_FRACTION (capped) of stored food and fuel.
//     Parts, cloth/meds, wood, metal and water are never taken.
//   - Damage lands on barriers first, then anything; every piece keeps at
//     least 1 HP, so the morning is a mend list, not a rebuild.
//   - Facilities/comfort are never destroyed; no game over, ever.
// Returns new pieces/stored plus a morning report; input is not mutated.
export function mendRaidOutcome(input, opts) {
  const o = opts || {};
  const piecesIn = ((input && input.pieces) || []).map(normalizePiece).filter(Boolean);
  const storedIn = cleanCost((input && input.stored) || {});
  const breached = !!o.breached;
  const raiders = clampInt(o.raiders, 0, 99, breached ? 2 : 1);
  const day = clampInt(o.day, 1, 99, 1);

  const stolen = {};
  const stored = { ...storedIn };
  if (breached && raiders > 0) {
    for (const res of ['food', 'fuel']) {
      const have = stored[res] || 0;
      const take = Math.min(have, RAID_STEAL_CAP, Math.ceil(have * RAID_STEAL_FRACTION));
      if (take > 0) {
        stolen[res] = take;
        stored[res] = have - take;
        if (stored[res] === 0) delete stored[res];
      }
    }
  }

  // Damage budget: a held night still costs the fence some dignity.
  let budget = raiders * (breached ? 22 : 10) + Math.max(0, day - 2) * 2;
  const barrierFirst = piecesIn.slice().sort((a, b) => {
    const rank = (p) => (SUPPORT_EDGE_TYPES.has(p.type) ? 0 : mendPieceDef(p.type).category === 'structure' ? 1 : 2);
    return rank(a) - rank(b);
  });
  const damaged = [];
  const byId = new Map(piecesIn.map((p) => [p.id, { ...p, cell: [p.cell[0], p.cell[1]] }]));
  for (const p of barrierFirst) {
    if (budget <= 0) break;
    const target = byId.get(p.id);
    const canTake = Math.max(0, target.hp - 1); // soft floor: mendable, not gone
    const hit = Math.min(budget, canTake, 45);
    if (hit > 0) {
      target.hp -= hit;
      budget -= hit;
      damaged.push({ id: target.id, type: target.type, damage: hit, hp: target.hp, maxHp: mendMaxHp(target.type, target.tier) });
    }
  }
  const pieces = piecesIn.map((p) => byId.get(p.id));

  const report = [];
  if (!breached) report.push('They tested the fence, thought better of it, and left.');
  else if (Object.keys(stolen).length) {
    const bits = Object.entries(stolen).map(([k, v]) => v + ' ' + k).join(', ');
    report.push('They got in and helped themselves: ' + bits + '. The rest is still yours.');
  } else {
    report.push('They got in, found nothing worth carrying, and left annoyed.');
  }
  if (damaged.length) report.push(damaged.length + ' piece(s) to mend this morning. Nothing is beyond mending.');
  else report.push('Nothing needs mending. Suspiciously peaceful.');

  return {
    breached,
    raiders,
    day,
    stolen,
    stored,
    pieces,
    damaged,
    facilitiesDestroyed: 0,
    partsStolen: 0,
    gameOver: false,
    report,
  };
}

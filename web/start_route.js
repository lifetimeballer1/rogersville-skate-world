// Day-1 start route: wake at 1295 Turner Lindsey, ride ~140 m to the white
// house at 1205 and claim it. Pure data + blueprint rules, Node-testable.
// Coordinates are scene metres from web/photo_spots.js (1295: 26,-630;
// 1205 lot centre: 154,-683 (shifted east/north so the lot clears the neighbouring barn)). New assets only: every visual named here is a
// models/<id> pack id; ref-only sheets are listed in docs/NEW_ASSETS.md.
export const START_1295 = Object.freeze({ x: 26, y: -630, h: Math.atan2(163 - 26, -671 + 630) });
export const HOME_1205_SITE_ID = 'turner-1205-white-house';
export const HOME_1205 = Object.freeze({ x: 154, y: -683 });
export const FIRST_CACHE = Object.freeze({ x: 38, y: -642, withinM: 30 });
// Fence blueprint toolbox: beside Turner Lindsey on the 1295 house-side
// shoulder, ~9 m ahead-right of spawn and clear of the asphalt. It used
// to sit exactly on START_1295, so the player spawned standing on it
// with its prompt already up.
export const FENCE_BLUEPRINT_AT = Object.freeze({ x: 32.3, y: -636.7 });
export const ROUTE_1295_TO_1205_M = Math.round(Math.hypot(HOME_1205.x - START_1295.x, HOME_1205.y - START_1295.y));

// Basics known from the start; everything else is learned by finding its
// blueprint in a thematic place. Duplicates convert to chit, never dead loot.
export const KNOWN_FROM_START = Object.freeze(['campfire', 'bedroll', 'stash', 'bandage', 'board_repair']);
export const BLUEPRINTS = Object.freeze([
  { id: 'workbench', name: 'Workbench', tier: 1, foundAt: '1205 barn/garage', at: HOME_1205 },
  { id: 'fence_gate', name: 'Fence + gate', tier: 1, foundAt: '1295 grey house', at: FENCE_BLUEPRINT_AT },
  { id: 'garden_plot', name: 'Garden plot', tier: 1, foundAt: 'S1 west yard shed', at: { x: 121, y: -658 } },
  { id: 'water_collector', name: 'Water collector', tier: 1, foundAt: 'S1 west yard', at: { x: 121, y: -658 } },
  { id: 'board_rack', name: 'Board rack', tier: 1, foundAt: '1205 carport', at: HOME_1205 },
  // Tier 2+ spawns are town/strip POIs (later than the car-parts hunt):
  // scene coords from data/world/businesses.json lat/lon via the photo-spot
  // frame, except generator/beacon which use the layout_corridor landmark
  // anchors that already name those blueprints.
  { id: 'brace_repair', name: 'Brace repair', tier: 2, foundAt: 'Pinewood Outlet on the US-72 strip', at: { x: 2117, y: -2679 } },
  { id: 'temper_barrier', name: 'Temper barrier', tier: 2, foundAt: 'Cypress Auto Supply on the US-72 strip', at: { x: 2071, y: -2643 } },
  { id: 'road_wheels', name: 'Road wheels', tier: 2, foundAt: 'Ridgeline Auto Parts on the US-72 strip', at: { x: 2059, y: -2643 } },
  { id: 'medkit', name: 'Medkit', tier: 2, foundAt: 'Shoals Family Dental clinic on the US-72 strip', at: { x: 2099, y: -2666 } },
  { id: 'generator', name: 'Generator', tier: 3, foundAt: 'Redrock Fuel', at: { x: 2477, y: -2668 } },
  { id: 'beacon', name: 'Beacon', tier: 4, foundAt: 'the high-school gym', at: { x: 2783, y: -2122 } },
]);
export const DUPLICATE_BLUEPRINT_CHIT = 5;

export function learnBlueprint(learned, id) {
  const list = Array.isArray(learned) ? [...learned] : [];
  if (!BLUEPRINTS.some((b) => b.id === id)) return { learned: list, learnedNow: false, chit: 0, reason: 'unknown-blueprint' };
  if (list.includes(id)) return { learned: list, learnedNow: false, chit: DUPLICATE_BLUEPRINT_CHIT, reason: 'duplicate' };
  list.push(id);
  return { learned: list, learnedNow: true, chit: 0, reason: 'learned' };
}
export function canCraft(id, learned) {
  return KNOWN_FROM_START.includes(id) || (Array.isArray(learned) && learned.includes(id));
}
export function blueprintHint(id) {
  const b = BLUEPRINTS.find((x) => x.id === id);
  return b ? 'Find the blueprint: ' + b.foundAt : null;
}

// Piece type -> blueprint that unlocks it. Anything absent is a basic known
// from the start (floor/wall/door/roof/barricade + campfire/bedroll/stash),
// so Day 1 can never soft-lock: barricade the house, sleep, cook, stash
// before any blueprint is found. Bench/bed place freely inside; fence,
// garden and water are the outside builds their blueprints unlock.
export const PIECE_BLUEPRINT = Object.freeze({
  fence: 'fence_gate', gate: 'fence_gate', workbench: 'workbench',
  board_rack: 'board_rack', garden_plot: 'garden_plot',
  water_collector: 'water_collector', beacon: 'beacon',
});
export function blueprintForPiece(type) { return PIECE_BLUEPRINT[type] || null; }
// Gate check shared by build tiles, placement and workbench recipes.
// learned = union of pickup-learned and salvage-learned ids (game.js merges
// the two stores). Returns a clear locked cue naming blueprint + hint.
export function blueprintGate(id, learned) {
  const bpId = PIECE_BLUEPRINT[id] || id;
  if (KNOWN_FROM_START.includes(id) || !BLUEPRINTS.some((b) => b.id === bpId)
      || (Array.isArray(learned) && learned.includes(bpId))) {
    return { ok: true, blueprintId: BLUEPRINTS.some((b) => b.id === bpId) ? bpId : null, message: '' };
  }
  const bp = BLUEPRINTS.find((b) => b.id === bpId);
  return { ok: false, blueprintId: bpId,
    message: 'Locked — find the ' + bp.name + ' blueprint (' + bp.foundAt + ')' };
}

// Dawn yields: outside builds pay off modestly. Each intact garden plot
// gives 2 food and each intact water collector 2 water per dawn, each
// capped at +6/day so stacking plots cannot replace looting.
export const DAWN_YIELD_PER_PIECE = 2;
export const DAWN_YIELD_CAP = 6;
export function dawnYield(pieces) {
  let gardens = 0, collectors = 0;
  for (const p of Array.isArray(pieces) ? pieces : []) {
    if (!p || !(p.hp > 0)) continue;
    if (p.type === 'garden_plot') gardens++;
    else if (p.type === 'water_collector') collectors++;
  }
  const food = Math.min(DAWN_YIELD_CAP, gardens * DAWN_YIELD_PER_PIECE);
  const water = Math.min(DAWN_YIELD_CAP, collectors * DAWN_YIELD_PER_PIECE);
  const bits = [];
  if (food) bits.push('+' + food + ' food (garden)');
  if (water) bits.push('+' + water + ' water (collector)');
  return { food, water, gardens, collectors,
    line: bits.length ? 'Dawn yield: ' + bits.join(' · ') : '' };
}

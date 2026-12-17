// Day-1 start route: wake at 1295 Turner Lindsey, ride ~140 m to the white
// house at 1205 and claim it. Pure data + blueprint rules, Node-testable.
// Coordinates are scene metres from web/photo_spots.js (1295: 26,-630;
// 1205 lot centre: 154,-683 (shifted east/north so the lot clears the neighbouring barn)). New assets only: every visual named here is a
// models/<id> pack id; ref-only sheets are listed in docs/NEW_ASSETS.md.
export const START_1295 = Object.freeze({ x: 26, y: -630, h: Math.atan2(163 - 26, -671 + 630) });
export const HOME_1205_SITE_ID = 'turner-1205-white-house';
export const HOME_1205 = Object.freeze({ x: 154, y: -683 });
export const FIRST_CACHE = Object.freeze({ x: 38, y: -642, withinM: 30 });
export const ROUTE_1295_TO_1205_M = Math.round(Math.hypot(HOME_1205.x - START_1295.x, HOME_1205.y - START_1295.y));

// Basics known from the start; everything else is learned by finding its
// blueprint in a thematic place. Duplicates convert to chit, never dead loot.
export const KNOWN_FROM_START = Object.freeze(['campfire', 'bedroll', 'stash', 'bandage', 'board_repair']);
export const BLUEPRINTS = Object.freeze([
  { id: 'workbench', name: 'Workbench', tier: 1, foundAt: '1205 barn/garage', at: HOME_1205 },
  { id: 'fence_gate', name: 'Fence + gate', tier: 1, foundAt: '1295 grey house', at: START_1295 },
  { id: 'garden_plot', name: 'Garden plot', tier: 1, foundAt: 'S1 west yard shed', at: { x: 121, y: -658 } },
  { id: 'water_collector', name: 'Water collector', tier: 1, foundAt: 'S1 west yard', at: { x: 121, y: -658 } },
  { id: 'board_rack', name: 'Board rack', tier: 1, foundAt: '1205 carport', at: HOME_1205 },
  { id: 'brace_repair', name: 'Brace repair', tier: 2, foundAt: 'hardware store', at: null },
  { id: 'temper_barrier', name: 'Temper barrier', tier: 2, foundAt: 'hardware store', at: null },
  { id: 'road_wheels', name: 'Road wheels', tier: 2, foundAt: 'auto shop', at: null },
  { id: 'medkit', name: 'Medkit', tier: 2, foundAt: 'pharmacy / clinic', at: null },
  { id: 'generator', name: 'Generator', tier: 3, foundAt: 'power substation', at: null },
  { id: 'beacon', name: 'Beacon', tier: 4, foundAt: 'school gym mast', at: null },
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

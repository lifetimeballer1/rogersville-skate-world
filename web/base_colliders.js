// Rogersville skate world — shell-side base colliders.
//
// The base module (web/base.js) is scene-only and never registers collision.
// This module appends one collision polygon per solid base piece to the tail
// of the game's town.buildings / town.buildingBB arrays. pushOut() reads those
// arrays, so a fence or a closed gate blocks the player exactly like a
// building. Built-in entries are never changed: rebuild() truncates only the
// tail it owns and appends fresh polygons.
//
// Frames: scene metres, x east, y north — the same frame as base.footprint()
// and town.buildings. BB shape is [minx, maxx, miny, maxy], matching
// web/game.js pushOut().
//
// Call order for the shell:
//   const colliders = createBaseColliders({ town, base });
//   colliders.rebuild();                 // after base.ready + base.load()
//   colliders.rebuild();                 // after every place/remove/rotate/reset
//   base.toggleGate(index);              // gate control owns/persists state
//   colliders.rebuild();                 // after the gate changes
//   colliders.clear();                   // on site switch / full reset
//
// Create this after mergeBlenderCollision() has replaced town.buildings: the
// built-in count is captured at construction, and replacing the arrays later
// would invalidate that count. If the arrays are replaced, create a new
// collider instance.

export const DEFAULT_WALKTHROUGH_TYPES = Object.freeze(['campfire', 'bedroll', 'garden_plot']);

function bbOf(corners) {
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (const c of corners) {
    if (!Array.isArray(c) || !Number.isFinite(c[0]) || !Number.isFinite(c[1])) return null;
    if (c[0] < minx) minx = c[0];
    if (c[0] > maxx) maxx = c[0];
    if (c[1] < miny) miny = c[1];
    if (c[1] > maxy) maxy = c[1];
  }
  return [minx, maxx, miny, maxy];
}

/**
 * Create a collider tail for the base system.
 *
 * opts: {
 *   town: { buildings: [[x,y],...][], buildingBB: [minx,maxx,miny,maxy][] },
 *   base: { listPieces(): {type,cell,rot,...}[], footprint(type,cell,rot): {corners} },
 *   walkthroughTypes?: string[] | Set<string>
 * }
 *
 * Returns:
 *   rebuild()          -> number of base colliders added
 *   toggleGate(index)  -> true (open), false (closed), or null (not a gate)
 *   isGateOpen(index)  -> boolean (closed by default)
 *   clear()            -> number of built-in colliders left
 *   getBuiltInCount()  -> built-in count captured at construction
 *   getBaseColliderCount() -> base colliders added by the last rebuild()
 */
export function createBaseColliders({ town, base, walkthroughTypes } = {}) {
  if (!town || !Array.isArray(town.buildings) || !Array.isArray(town.buildingBB)) {
    throw new Error('createBaseColliders: town.buildings and town.buildingBB arrays are required');
  }
  if (!base || typeof base.listPieces !== 'function' || typeof base.footprint !== 'function') {
    throw new Error('createBaseColliders: base.listPieces() and base.footprint() are required');
  }
  const builtInCount = town.buildings.length;
  if (town.buildingBB.length !== builtInCount) {
    throw new Error('createBaseColliders: town.buildings and town.buildingBB lengths differ');
  }

  const walk = new Set(
    Array.isArray(walkthroughTypes) ? walkthroughTypes
      : walkthroughTypes instanceof Set ? [...walkthroughTypes]
        : DEFAULT_WALKTHROUGH_TYPES,
  );
  // Gate state lives on the base piece (`open`), so it survives reloads and
  // this module keeps no separate map that can drift from the saved layout.
  let lastAdded = 0;

  function rebuild() {
    // Keep every built-in entry at its original index; replace only our tail.
    town.buildings.length = builtInCount;
    town.buildingBB.length = builtInCount;

    let pieces = [];
    try { pieces = base.listPieces() || []; } catch (e) { pieces = []; }

    let added = 0;
    for (let i = 0; i < pieces.length; i++) {
      const p = pieces[i];
      if (!p || walk.has(p.type)) continue;
      if (p.type === 'gate' && p.open === true) continue;
      let fp = null;
      try { fp = base.footprint(p.type, p.cell, p.rot); } catch (e) { fp = null; }
      if (!fp || !Array.isArray(fp.corners) || fp.corners.length < 3) continue;
      const corners = fp.corners.map((c) => [c[0], c[1]]);
      const bb = bbOf(corners);
      if (!bb) continue;
      town.buildings.push(corners);
      town.buildingBB.push(bb);
      added++;
    }
    lastAdded = added;
    return added;
  }

  // Compatibility helper: the base owns the state and saves it. The shell
  // normally calls base.toggleGate() and then rebuild(), but this wrapper
  // keeps older callers working and reports the new state.
  function toggleGate(index) {
    const i = Number(index);
    if (!Number.isInteger(i) || i < 0) return null;
    if (!base || typeof base.toggleGate !== 'function') return null;
    const r = base.toggleGate(i);
    if (!r || !r.ok) return null;
    rebuild();
    return r.open === true;
  }

  function isGateOpen(index) {
    const i = Number(index);
    if (!Number.isInteger(i) || i < 0) return false;
    let pieces = [];
    try { pieces = base.listPieces() || []; } catch (e) { return false; }
    const p = pieces[i];
    return !!(p && p.type === 'gate' && p.open === true);
  }

  function clear() {
    // Removes only the collider tail. The base owns gate open/closed state;
    // base.reset() or selectSite() clears pieces separately.
    town.buildings.length = builtInCount;
    town.buildingBB.length = builtInCount;
    lastAdded = 0;
    return builtInCount;
  }

  return {
    rebuild,
    toggleGate,
    isGateOpen,
    clear,
    getBuiltInCount: () => builtInCount,
    getBaseColliderCount: () => lastAdded,
  };
}

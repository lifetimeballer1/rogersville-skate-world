// One ground-height authority for the whole game (town layout slice 1).
//
// Three height sources arrive at different times: the DEM in town.json, the
// baked grid (web/ground.bin), then the exact visible-terrain mesh sampler.
// Before this module each arrival silently swapped the height function, so
// anything seated once (parked cars, signs, base pieces, props) kept the
// stale height it was placed with — floating or sunk by over a metre at
// spawn. Now arrivals only ever UPGRADE the authority, and every upgrade
// reseats every registered dependent against the new height.
//
// Cascade: mesh sampler (exact visible surface) > baked grid > DEM > 0.
// A sampler returning NaN at a point falls through to the next source, so
// bridges/edges never produce NaN heights.

export const GROUND_LEVELS = ['dem', 'grid', 'mesh'];

export function createGroundAuthority({ dem = null } = {}) {
  let demFn = typeof dem === 'function' ? dem : null;
  let gridFn = null;
  let meshFn = null;
  let level = 0; // index into GROUND_LEVELS: best source installed so far
  const dependents = new Set();
  const history = [];

  function height(x, y) {
    if (meshFn) {
      const z = meshFn(x, y);
      if (Number.isFinite(z)) return z;
    }
    if (gridFn) {
      const z = gridFn(x, y);
      if (Number.isFinite(z)) return z;
    }
    if (demFn) {
      const z = demFn(x, y);
      if (Number.isFinite(z)) return z;
    }
    return 0;
  }

  // Register a reseat callback: fn(height, reason). Called on every
  // authority upgrade. Returns an unregister function.
  function register(fn) {
    if (typeof fn !== 'function') return () => {};
    dependents.add(fn);
    return () => dependents.delete(fn);
  }

  function reseat(reason) {
    let ok = 0, failed = 0;
    for (const fn of [...dependents]) {
      try { fn(height, reason); ok++; } catch (e) { failed++; }
    }
    const rec = { reason, level: GROUND_LEVELS[level], reseated: ok, failed };
    history.push(rec);
    return rec;
  }

  function upgrade(nextLevel, reason) {
    if (nextLevel <= level) return null; // never downgrade, never reseat twice
    level = nextLevel;
    return reseat(reason);
  }

  return {
    height,
    register,
    reseat,
    get level() { return GROUND_LEVELS[level]; },
    get levelIndex() { return level; },
    get dependentCount() { return dependents.size; },
    history,
    setDem(fn) {
      if (typeof fn !== 'function' || fn === demFn) return null;
      demFn = fn;
      return reseat('dem-changed');
    },
    // Grid arrival: upgrade + reseat everything seated on DEM heights.
    setGrid(fn) {
      if (typeof fn !== 'function' || gridFn) return null;
      gridFn = fn;
      return upgrade(1, 'grid-arrived');
    },
    // Mesh sampler arrival: final authority, reseat again.
    setMesh(fn) {
      if (typeof fn !== 'function' || meshFn) return null;
      meshFn = fn;
      return upgrade(2, 'mesh-arrived');
    },
  };
}

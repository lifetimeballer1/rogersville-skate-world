// Spatial chunk streaming, frustum/view culling, and LOD for the web town.
//
// The shipped map is kilometres across. Loading and submitting every
// building, tree, car and prop at full detail is what blows phone memory
// and draw calls. This module is the shared policy:
//
//   - partition the world into square cells around the player
//   - ACTIVATE cells inside the load radius, RELEASE them only outside a
//     larger unload radius (hysteresis: walking a cell edge does not thrash)
//   - CULL cells outside the camera frustum, except a small keep-near ring
//     so a quick look-around never pops a hole at the player's feet
//   - LOD: high near the camera, mid in the near/mid band, low shells
//     farther out, culled behind the fog
//   - spread activate/release work across frames so a chunk boundary
//     crossing does not hitch
//
// Gameplay colliders, doors, loot and spawn stay on the town data, not on
// these visual chunks. Visuals can stream; the walkable world does not.
//
// API:
//   chunkCoord(x, y, size) -> { i, j }
//   chunkKey(i, j) -> "i,j"
//   chunkCentre(i, j, size) -> [x, y]
//   chunksInRadius(x, y, radius, size) -> [{ i, j, key, dist }]
//   lodForDistance(dist, bands) -> 'high' | 'mid' | 'low' | 'culled'
//   sphereInFrustum(planes, cx, cy, cz, radius) -> boolean
//   createChunkStreamer(opts) -> streamer

export const CHUNK_SIZE_M = 80;
export const PHONE_LOAD_RADIUS_M = 240;
export const PHONE_UNLOAD_RADIUS_M = 310;
export const DESKTOP_LOAD_RADIUS_M = 480;
export const DESKTOP_UNLOAD_RADIUS_M = 580;
export const LOD_HIGH_M = 90;
export const LOD_MID_M = 180;
export const LOD_LOW_M = 320;
export const KEEP_NEAR_M = 48;
export const FRAME_BUDGET = 4;
export const TIME_BUDGET_MS = 8;
export const HYSTERESIS_M = 70;

const finite = v => typeof v === 'number' && Number.isFinite(v);

export function chunkCoord(x, y, size = CHUNK_SIZE_M) {
  const s = size > 0 ? size : CHUNK_SIZE_M;
  return { i: Math.floor(x / s), j: Math.floor(y / s) };
}

export function chunkKey(i, j) {
  return i + ',' + j;
}

export function chunkCentre(i, j, size = CHUNK_SIZE_M) {
  const s = size > 0 ? size : CHUNK_SIZE_M;
  return [(i + 0.5) * s, (j + 0.5) * s];
}

export function chunksInRadius(x, y, radius, size = CHUNK_SIZE_M) {
  const s = size > 0 ? size : CHUNK_SIZE_M;
  const r = Math.max(0, radius);
  const i0 = Math.floor((x - r) / s), i1 = Math.floor((x + r) / s);
  const j0 = Math.floor((y - r) / s), j1 = Math.floor((y + r) / s);
  const out = [];
  for (let i = i0; i <= i1; i++) {
    for (let j = j0; j <= j1; j++) {
      const [cx, cy] = chunkCentre(i, j, s);
      const dist = Math.hypot(cx - x, cy - y);
      if (dist <= r + s * Math.SQRT1_2) {
        out.push({ i, j, key: chunkKey(i, j), dist, centre: [cx, cy] });
      }
    }
  }
  out.sort((a, b) => a.dist - b.dist);
  return out;
}

export function lodForDistance(dist, bands = {}) {
  const high = finite(bands.high) ? bands.high : LOD_HIGH_M;
  const mid = finite(bands.mid) ? bands.mid : LOD_MID_M;
  const low = finite(bands.low) ? bands.low : LOD_LOW_M;
  if (!finite(dist) || dist < 0) return 'high';
  if (dist <= high) return 'high';
  if (dist <= mid) return 'mid';
  if (dist <= low) return 'low';
  return 'culled';
}

// planes: array of 6 { nx, ny, nz, d } with nx*x+ny*y+nz*z + d >= 0 inside.
export function sphereInFrustum(planes, cx, cy, cz, radius) {
  if (!planes || planes.length < 6) return true;
  const r = Math.max(0, radius || 0);
  for (let i = 0; i < 6; i++) {
    const p = planes[i];
    if (!p) continue;
    const dist = p.nx * cx + p.ny * cy + p.nz * cz + p.d;
    if (dist < -r) return false;
  }
  return true;
}

const _clip = new Float64Array(16);
const _planes = [
  { nx: 0, ny: 0, nz: 0, d: 0 }, { nx: 0, ny: 0, nz: 0, d: 0 },
  { nx: 0, ny: 0, nz: 0, d: 0 }, { nx: 0, ny: 0, nz: 0, d: 0 },
  { nx: 0, ny: 0, nz: 0, d: 0 }, { nx: 0, ny: 0, nz: 0, d: 0 },
];

export function frustumPlanesFromCamera(camera) {
  if (!camera || !camera.projectionMatrix || !camera.matrixWorldInverse) return null;
  const e = camera.projectionMatrix.elements;
  const v = camera.matrixWorldInverse.elements;
  // clip = P * V. Extract planes from the combined matrix.
  const m = _clip;
  for (let c = 0; c < 4; c++) {
    for (let r = 0; r < 4; r++) {
      m[c * 4 + r] =
        e[r] * v[c * 4] + e[4 + r] * v[c * 4 + 1]
        + e[8 + r] * v[c * 4 + 2] + e[12 + r] * v[c * 4 + 3];
    }
  }
  const raw = [
    [m[3] + m[0], m[7] + m[4], m[11] + m[8], m[15] + m[12]], // left
    [m[3] - m[0], m[7] - m[4], m[11] - m[8], m[15] - m[12]], // right
    [m[3] + m[1], m[7] + m[5], m[11] + m[9], m[15] + m[13]], // bottom
    [m[3] - m[1], m[7] - m[5], m[11] - m[9], m[15] - m[13]], // top
    [m[3] + m[2], m[7] + m[6], m[11] + m[10], m[15] + m[14]], // near
    [m[3] - m[2], m[7] - m[6], m[11] - m[10], m[15] - m[14]], // far
  ];
  for (let i = 0; i < 6; i++) {
    const nx = raw[i][0], ny = raw[i][1], nz = raw[i][2], d = raw[i][3];
    const len = Math.hypot(nx, ny, nz) || 1;
    const p = _planes[i];
    p.nx = nx / len; p.ny = ny / len; p.nz = nz / len; p.d = d / len;
  }
  return _planes;
}

export function radiiForDevice(coarse) {
  return coarse
    ? { load: PHONE_LOAD_RADIUS_M, unload: PHONE_UNLOAD_RADIUS_M,
        high: LOD_HIGH_M, mid: 150, low: PHONE_LOAD_RADIUS_M }
    : { load: DESKTOP_LOAD_RADIUS_M, unload: DESKTOP_UNLOAD_RADIUS_M,
        high: LOD_HIGH_M, mid: LOD_MID_M, low: DESKTOP_LOAD_RADIUS_M };
}

export function createChunkStreamer({
  cellSize = CHUNK_SIZE_M,
  loadRadiusM = DESKTOP_LOAD_RADIUS_M,
  unloadRadiusM = DESKTOP_UNLOAD_RADIUS_M,
  lodHighM = LOD_HIGH_M,
  lodMidM = LOD_MID_M,
  lodLowM = LOD_LOW_M,
  keepNearM = KEEP_NEAR_M,
  frameBudget = FRAME_BUDGET,
  timeBudgetMs = TIME_BUDGET_MS,
} = {}) {
  const size = cellSize > 0 ? cellSize : CHUNK_SIZE_M;
  let loadR = loadRadiusM;
  let unloadR = Math.max(unloadRadiusM, loadR + 20);
  const chunks = new Map(); // key -> record
  const active = new Set();
  let focus = null;
  let lastStats = emptyStats();
  const nowMs = () => (typeof performance !== 'undefined' && performance.now)
    ? performance.now() : Date.now();

  function emptyStats() {
    return {
      registered: 0, loaded: 0, active: 0, visible: 0,
      high: 0, mid: 0, low: 0, culled: 0, frustumCulled: 0,
      pending: 0, released: 0, activated: 0,
      loadRadiusM: loadR, unloadRadiusM: unloadR, cellSizeM: size,
    };
  }

  function unregister(key) {
    const chunk = chunks.get(key);
    if (!chunk) return false;
    if (chunk.loaded) releaseChunk(chunk);
    chunks.delete(key);
    return true;
  }

  function unregisterPrefix(prefix) {
    if (!prefix) return 0;
    let n = 0;
    for (const key of [...chunks.keys()]) {
      if (String(key).startsWith(prefix) && unregister(key)) n++;
    }
    return n;
  }

  function register(key, rec = {}) {
    if (!key) return null;
    const existing = chunks.get(key);
    if (existing) {
      Object.assign(existing, rec);
      return existing;
    }
    const [i, j] = String(key).split(',').map(Number);
    const centre = rec.centre || chunkCentre(i, j, size);
    const chunk = {
      key, i, j, centre,
      radius: finite(rec.radius) ? rec.radius : size * Math.SQRT1_2,
      height: finite(rec.height) ? rec.height : 8,
      loaded: false, visible: false, lod: 'culled',
      activate: typeof rec.activate === 'function' ? rec.activate : null,
      deactivate: typeof rec.deactivate === 'function' ? rec.deactivate : null,
      disposeChunk: typeof rec.dispose === 'function' ? rec.dispose : null,
      setLod: typeof rec.setLod === 'function' ? rec.setLod : null,
      setVisible: typeof rec.setVisible === 'function' ? rec.setVisible : null,
    };
    chunks.set(key, chunk);
    return chunk;
  }

  function registerGrid(keys, factory) {
    for (const key of keys) {
      const rec = typeof factory === 'function' ? factory(key) : {};
      register(key, rec);
    }
  }

  function wantActive(chunk, x, y) {
    const dist = Math.hypot(chunk.centre[0] - x, chunk.centre[1] - y);
    if (active.has(chunk.key)) return dist <= unloadR + chunk.radius;
    return dist <= loadR + chunk.radius;
  }

  function applyChunk(chunk, x, y, planes) {
    const dist = Math.hypot(chunk.centre[0] - x, chunk.centre[1] - y);
    // LOD uses distance to the chunk surface so a wide road ribbon whose
    // centre sits far away still stays high-detail under the player.
    const surfaceDist = Math.max(0, dist - Math.max(0, chunk.radius - size * 0.5));
    const near = dist <= keepNearM + chunk.radius;
    const inFrustum = near || sphereInFrustum(
      planes, chunk.centre[0], chunk.height, -chunk.centre[1], chunk.radius);
    let lod = lodForDistance(surfaceDist, { high: lodHighM, mid: lodMidM, low: lodLowM });
    if (!inFrustum && !near) lod = 'culled';
    if (dist > loadR + chunk.radius && !active.has(chunk.key)) lod = 'culled';
    const vis = chunk.loaded && lod !== 'culled' && inFrustum;
    if (chunk.setLod && chunk.lod !== lod) chunk.setLod(lod, dist);
    if (chunk.setVisible && chunk.visible !== vis) chunk.setVisible(vis, lod);
    chunk.lod = lod;
    chunk.visible = vis;
    chunk.dist = dist;
    chunk.inFrustum = inFrustum;
    return { lod, vis, inFrustum, dist };
  }

  function activateChunk(chunk) {
    if (chunk.loaded) return false;
    if (chunk.activate) chunk.activate(chunk);
    chunk.loaded = true;
    active.add(chunk.key);
    return true;
  }

  function releaseChunk(chunk) {
    if (!chunk.loaded) return false;
    if (chunk.deactivate) chunk.deactivate(chunk);
    if (chunk.disposeChunk) chunk.disposeChunk(chunk);
    chunk.loaded = false;
    chunk.visible = false;
    chunk.lod = 'culled';
    active.delete(chunk.key);
    return true;
  }

  function update({ x, y, camera = null, planes = null, budget = frameBudget, timeBudget = timeBudgetMs } = {}) {
    if (!finite(x) || !finite(y)) return lastStats;
    focus = [x, y];
    const frPlanes = planes || (camera ? frustumPlanesFromCamera(camera) : null);
    const toActivate = [];
    const toRelease = [];
    for (const chunk of chunks.values()) {
      const want = wantActive(chunk, x, y);
      if (want && !chunk.loaded) toActivate.push(chunk);
      else if (!want && chunk.loaded) toRelease.push(chunk);
    }
    if (toActivate.length > 1) {
      toActivate.sort((a, b) =>
        Math.hypot(a.centre[0] - x, a.centre[1] - y)
        - Math.hypot(b.centre[0] - x, b.centre[1] - y));
    }
    if (toRelease.length > 1) {
      toRelease.sort((a, b) =>
        Math.hypot(b.centre[0] - x, b.centre[1] - y)
        - Math.hypot(a.centre[0] - x, a.centre[1] - y));
    }

    const cap = Math.max(1, budget | 0);
    const timeCap = finite(timeBudget) ? timeBudget : timeBudgetMs;
    const t0 = nowMs();
    const overTime = () => timeCap > 0 && (nowMs() - t0) >= timeCap;
    let activated = 0, released = 0;
    // Always finish at least the nearest missing chunk so the player never
    // stands in a hole; leftover work waits for later frames. A millisecond
    // cap stops a slow hydrate from stretching the rest of the frame.
    const actN = Math.min(toActivate.length, Math.max(cap, toActivate.length && 1));
    for (let i = 0; i < actN; i++) {
      if (activated >= 1 && overTime()) break;
      if (activateChunk(toActivate[i])) activated++;
    }
    // Releases are cheaper than builds and must keep up when the player
    // jumps from spawn to downtown, otherwise far chunks stay resident.
    const relN = Math.min(toRelease.length, Math.max(cap * 4, 16));
    for (let i = 0; i < relN; i++) {
      if (released >= 1 && overTime()) break;
      if (releaseChunk(toRelease[i])) released++;
    }

    const stats = emptyStats();
    stats.registered = chunks.size;
    stats.activated = activated;
    stats.released = released;
    stats.pending = Math.max(0, toActivate.length - activated) + Math.max(0, toRelease.length - released);
    for (const chunk of chunks.values()) {
      if (!chunk.loaded) continue;
      stats.loaded++;
      const r = applyChunk(chunk, x, y, frPlanes);
      if (r.vis) stats.visible++;
      if (r.lod === 'high') stats.high++;
      else if (r.lod === 'mid') stats.mid++;
      else if (r.lod === 'low') stats.low++;
      else stats.culled++;
      if (!r.inFrustum) stats.frustumCulled++;
    }
    stats.active = active.size;
    lastStats = stats;
    return stats;
  }

  function setRadii(loadM, unloadM) {
    if (finite(loadM) && loadM > 0) loadR = loadM;
    if (finite(unloadM) && unloadM > 0) unloadR = Math.max(unloadM, loadR + 20);
    lastStats.loadRadiusM = loadR;
    lastStats.unloadRadiusM = unloadR;
  }

  function debug() {
    return {
      ...lastStats,
      focus,
      keys: [...active],
    };
  }

  function dispose() {
    for (const chunk of chunks.values()) {
      if (chunk.loaded) releaseChunk(chunk);
    }
    chunks.clear();
    active.clear();
  }

  return {
    register, registerGrid, unregister, unregisterPrefix, update, setRadii, debug, dispose,
    get size() { return chunks.size; },
    get activeCount() { return active.size; },
    chunk(key) { return chunks.get(key) || null; },
  };
}

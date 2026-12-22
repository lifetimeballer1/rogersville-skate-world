// Stream the Blender map by spatial cell after it loads.
//
// Terrain, water and the painted ground stay resident: they are the
// walkable surface and the height sampler. Buildings, trees, props and
// leftover dressing hide outside the unload radius and drop to invisible
// when their cell is behind the camera. Instanced-cell groups from
// instancing.js already carry their own bounding spheres, so three.js
// still frustum-culls whatever remains visible.

import { chunkCoord, chunkKey, chunkCentre } from './chunk_stream.js';

const KEEP = /Terrain|Water|Roads?_|Sidewalk|Curb|Bridge/i;
const INSTANCED_CELL = /^instanced-cell-/;

function materialName(mesh) {
  const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
  return mats.map(m => (m && m.name) || '').join(' ');
}

function keepResident(obj) {
  if (!obj) return false;
  if (KEEP.test(obj.name || '')) return true;
  if (obj.isMesh && KEEP.test(materialName(obj))) return true;
  return false;
}

function worldXZ(obj) {
  if (typeof obj.updateWorldMatrix === 'function') obj.updateWorldMatrix(true, false);
  const e = obj.matrixWorld.elements;
  return [e[12], -e[14]];
}

function hiddenByAncestor(obj, root) {
  for (let n = obj.parent; n && n !== root; n = n.parent) {
    if (n.visible === false) return true;
  }
  return false;
}

// InstancedMesh.boundingSphere is in the mesh's local space (the mesh
// itself sits at the map origin with an identity transform), so transform
// its centre to map coords before picking a cell. Using the object origin
// would shove every instanced cell into the single cell at (0, 0).
function instancedCentre(mesh) {
  if (!mesh || !mesh.isInstancedMesh) return null;
  let bs = mesh.boundingSphere;
  if (!bs && typeof mesh.computeBoundingSphere === 'function') {
    try { mesh.computeBoundingSphere(); bs = mesh.boundingSphere; } catch (e) { bs = null; }
  }
  if (!bs || !bs.center) return null;
  if (typeof mesh.updateWorldMatrix === 'function') mesh.updateWorldMatrix(true, false);
  const e = mesh.matrixWorld && mesh.matrixWorld.elements;
  if (!e) return null;
  const cx = Number(bs.center.x) || 0;
  const cy = Number(bs.center.y) || 0;
  const cz = Number(bs.center.z) || 0;
  const wx = e[0] * cx + e[4] * cy + e[8] * cz + e[12];
  const wz = e[2] * cx + e[6] * cy + e[10] * cz + e[14];
  const scale = Math.max(
    Math.hypot(e[0], e[1], e[2]),
    Math.hypot(e[4], e[5], e[6]),
    Math.hypot(e[8], e[9], e[10]),
  ) || 1;
  return { x: wx, y: -wz, r: Math.max(0, Number(bs.radius) || 0) * scale };
}

function groupCentre(group) {
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  let found = false;
  group.traverse(child => {
    if (!child || child === group || child.visible !== true) return;
    if (child.isInstancedMesh) {
      const c = instancedCentre(child);
      if (!c) return;
      minX = Math.min(minX, c.x - c.r); maxX = Math.max(maxX, c.x + c.r);
      minY = Math.min(minY, c.y - c.r); maxY = Math.max(maxY, c.y + c.r);
      found = true;
    } else if (child.isMesh) {
      const [x, y] = worldXZ(child);
      if (!Number.isFinite(x) || !Number.isFinite(y)) return;
      minX = Math.min(minX, x); maxX = Math.max(maxX, x);
      minY = Math.min(minY, y); maxY = Math.max(maxY, y);
      found = true;
    }
  });
  return found ? [(minX + maxX) / 2, (minY + maxY) / 2] : null;
}

function groupHasResident(group) {
  let hit = false;
  group.traverse(child => {
    if (hit || !child || child === group) return;
    if (keepResident(child)) hit = true;
  });
  return hit;
}

export function createMapChunkLayer(map, {
  cellSize = 80,
} = {}) {
  const cells = new Map(); // key -> { objects: [], centre }
  if (!map || typeof map.traverse !== 'function') {
    return {
      registerWith() {},
      debug() { return { cells: 0, objects: 0, resident: 0 }; },
      dispose() {},
    };
  }

  let resident = 0, streamed = 0;
  map.updateMatrixWorld(true);
  function addToCell(obj, x, y) {
    if (!Number.isFinite(x) || !Number.isFinite(y)) return;
    const { i, j } = chunkCoord(x, y, cellSize);
    const key = chunkKey(i, j);
    let cell = cells.get(key);
    if (!cell) {
      cell = { key, i, j, centre: chunkCentre(i, j, cellSize), objects: [] };
      cells.set(key, cell);
    }
    cell.objects.push(obj);
    streamed++;
  }
  map.traverse(obj => {
    if (!obj || obj === map) return;
    const isCellGroup = obj.isGroup && INSTANCED_CELL.test(obj.name || '');
    if (!(obj.isMesh || isCellGroup)) return;
    // Pruned old layers stay hidden: never collect or resurrect invisible nodes.
    if (obj.visible !== true) return;
    if (hiddenByAncestor(obj, map)) return;
    // Children of an instanced-cell group ride with the group.
    if (obj.parent && INSTANCED_CELL.test(obj.parent.name || '')) return;
    if (isCellGroup) {
      if (groupHasResident(obj)) { resident++; return; }
      const centre = groupCentre(obj);
      if (!centre) return;
      addToCell(obj, centre[0], centre[1]);
      return;
    }
    // A whole-map InstancedMesh (legacy global instancing) has no single
    // cell; leave it visible for three.js frustum culling.
    if (obj.isInstancedMesh) { resident++; return; }
    if (keepResident(obj)) { resident++; return; }
    const [x, y] = worldXZ(obj);
    addToCell(obj, x, y);
  });

  function setCellVisible(cell, vis) {
    for (const obj of cell.objects) obj.visible = vis;
  }

  function registerWith(streamer) {
    if (!streamer) return;
    for (const cell of cells.values()) {
      streamer.register('map-' + cell.key, {
        centre: cell.centre,
        radius: cellSize * Math.SQRT1_2,
        activate() { setCellVisible(cell, true); },
        deactivate() { setCellVisible(cell, false); },
        setVisible(vis) { setCellVisible(cell, vis); },
        setLod(lod) {
          // Far cells keep their meshes but skip shadow casting.
          const cast = lod === 'high' || lod === 'mid';
          for (const obj of cell.objects) {
            if (obj.isMesh) obj.castShadow = cast;
            if (obj.traverse) {
              obj.traverse(c => { if (c.isMesh) c.castShadow = cast; });
            }
          }
        },
      });
      // Start hidden; the streamer activates the near ring on first update.
      setCellVisible(cell, false);
    }
  }

  return {
    registerWith,
    debug() {
      let visible = 0;
      for (const cell of cells.values()) {
        if (cell.objects.some(o => o.visible)) visible++;
      }
      return { cells: cells.size, objects: streamed, resident, visible };
    },
    dispose() { cells.clear(); },
  };
}

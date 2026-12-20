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
  obj.updateWorldMatrix(true, false);
  const e = obj.matrixWorld.elements;
  return [e[12], -e[14]];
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
  map.traverse(obj => {
    if (!obj || obj === map) return;
    if (!(obj.isMesh || (obj.isGroup && /^instanced-cell-/.test(obj.name || '')))) return;
    if (keepResident(obj)) { resident++; return; }
    // Children of an instanced-cell group ride with the group.
    if (obj.parent && /^instanced-cell-/.test(obj.parent.name || '')) return;
    const [x, y] = worldXZ(obj);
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
            if (obj.isMesh) obj.castShadow = false;
            if (obj.traverse) {
              obj.traverse(c => { if (c.isMesh) c.castShadow = cast && false; });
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

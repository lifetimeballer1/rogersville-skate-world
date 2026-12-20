// Building model overrides.
//
// data/game/building_overrides.json holds one placement per building ID:
//   anchor [x, y] (town.json scene metres), yaw (degrees), footprint [w, d] (metres)
// and optional clear / pad / old / collide / yOffset tuning fields.
//
// When models/<id>/<id>.glb is loaded by modelPack, the old building is removed:
//   - procedural fallback: buildWorld() skips the matching town record
//   - merged Blender map: unique building-layer triangles inside "clear" are cut,
//     shared-geometry instances (archetype houses, steeples) are hidden
//   - old collision stays; a footprint collider is added only when none exists
// When the new file is missing or invalid, nothing is removed and the old building stays.

import * as THREE from 'three';
import { buildingGroundingFromRect } from './terrain_grounding.js';
import { collapseStaticClone } from './static_batch.js';

export const BUILDING_PLACEMENT_URL = 'data/game/building_overrides.json';

const SAFE_ID = /^[a-z0-9][a-z0-9-]*$/;

// Merged-map layers that hold old building geometry. Roads, terrain, water and
// vegetation are never cut.
const CUTTABLE = /^(?:Tier1_Rogersville_Buildings|Tier1_Steeple|Tier2_|Downtown_(?!Tree|BC_|CV_Crepe|CV_Flower)|Lot\w+_Details|Dressing_Details|US72TailsProps_Details|AF001_|Arch_)/;
const PROTECTED = /Terrain|Roads?_|Sidewalk|Curb|Bridge|Water|Tree|Bush|Shrub|Flower|Crepe|Myrtle|Grass|Leaf|Trunk|Canopy|Snag/i;

function warnTo(modelPack, id, text) {
  if (modelPack && typeof modelPack.warn === 'function') modelPack.warn(id, text);
}

function num(v) {
  return typeof v === 'number' && Number.isFinite(v);
}

function numPair(v) {
  return Array.isArray(v) && v.length >= 2 && num(v[0]) && num(v[1]);
}

export async function loadBuildingPlacements(fetchFn, url = BUILDING_PLACEMENT_URL) {
  const f = typeof fetchFn === 'function' ? fetchFn : (...args) => fetch(...args);
  try {
    const res = await f(url, { cache: 'no-store' });
    if (!res || !res.ok) return { placements: [], error: `HTTP ${res ? res.status : '?'}` };
    const data = await res.json();
    const placements = Array.isArray(data) ? data : (data && Array.isArray(data.buildings) ? data.buildings : []);
    return { placements, error: null };
  } catch (err) {
    return { placements: [], error: String((err && err.message) || err) };
  }
}

export function createBuildingOverrides({ modelPack, scene, groundHeight } = {}) {
  const gh = typeof groundHeight === 'function' ? groundHeight : () => 0;
  const all = [];          // every valid placement entry (active or not)
  const active = [];       // entries whose new model loaded and passed the base checks
  const warnings = [];
  const removedBy = {};
  let group = null;
  let mapStats = null;
  let colliderStats = null;
  const colliderAdded = new Set();

  function warn(id, text) {
    const msg = `${id}: ${text}`;
    warnings.push(msg);
    warnTo(modelPack, id, text);
  }

  function setPlacements(rawList) {
    all.length = 0;
    active.length = 0;
    warnings.length = 0;
    for (const id of Object.keys(removedBy)) delete removedBy[id];
    const list = Array.isArray(rawList) ? rawList : [];
    const seen = new Set();
    for (const raw of list) {
      if (!raw || typeof raw !== 'object') continue;
      const id = String(raw.id || '');
      if (!SAFE_ID.test(id)) { warn(id || '?', 'invalid placement id'); continue; }
      if (seen.has(id)) { warn(id, 'duplicate placement ignored'); continue; }
      seen.add(id);
      if (!numPair(raw.anchor) || !num(raw.yaw) || !numPair(raw.footprint) || raw.footprint[0] <= 0 || raw.footprint[1] <= 0) {
        warn(id, 'placement needs anchor [x,y], yaw and footprint [w,d]');
        continue;
      }
      const clear = numPair(raw.clear) ? raw.clear : [0, 0];
      const pad = num(raw.pad) ? Math.max(0, raw.pad) : 0;
      const entry = {
        id,
        name: String(raw.name || id),
        ax: raw.anchor[0],
        ay: raw.anchor[1],
        yaw: raw.yaw,
        yawRad: raw.yaw * Math.PI / 180,
        footprint: [raw.footprint[0], raw.footprint[1]],
        clear: [Math.max(0, clear[0]), Math.max(0, clear[1])],
        pad,
        old: raw.old ? String(raw.old) : null,
        collide: raw.collide !== false,
        yOffset: num(raw.yOffset) ? raw.yOffset : 0,
        active: false,
        reason: null,
        template: null,
        modelSize: null,
      };
      entry.cos = Math.cos(entry.yawRad);
      entry.sin = Math.sin(entry.yawRad);
      if (entry.clear[0] > 0 && entry.clear[1] > 0) {
        entry.cutHalfW = entry.clear[0] / 2 + pad;
        entry.cutHalfD = entry.clear[1] / 2 + pad;
        entry.radius2 = entry.cutHalfW * entry.cutHalfW + entry.cutHalfD * entry.cutHalfD;
      } else {
        entry.cutHalfW = 0;
        entry.cutHalfD = 0;
        entry.radius2 = 0;
      }
      all.push(entry);
      removedBy[id] = { triangles: 0, hidden: 0 };
      const template = modelPack && typeof modelPack.peek === 'function' ? modelPack.peek(id) : null;
      if (!template) {
        entry.reason = 'new model not loaded; old building kept';
        continue;
      }
      try {
        template.updateMatrixWorld(true);
        const box = new THREE.Box3().setFromObject(template);
        if (box.isEmpty()) {
          entry.reason = 'new model has no mesh; old building kept';
          warn(id, entry.reason);
          continue;
        }
        const size = box.getSize(new THREE.Vector3());
        entry.modelSize = [size.x, size.y, size.z];
        const wRatio = size.x / entry.footprint[0];
        const dRatio = size.z / entry.footprint[1];
        if (wRatio < 0.5 || wRatio > 2 || dRatio < 0.5 || dRatio > 2) {
          warn(id, `model size ${size.x.toFixed(1)} x ${size.z.toFixed(1)} m differs from footprint ${entry.footprint[0]} x ${entry.footprint[1]} m; check scale`);
        }
        if (Math.abs(box.min.y) > 0.75) {
          warn(id, `model base is at y=${box.min.y.toFixed(2)} m; origin should be at base centre`);
        }
        entry.template = template;
        entry.active = true;
        active.push(entry);
      } catch (err) {
        entry.reason = 'new model could not be read; old building kept';
        warn(id, String((err && err.message) || err));
      }
    }
    return { active: active.map(e => e.id), inactive: all.filter(e => !e.active).map(e => ({ id: e.id, reason: e.reason })) };
  }

  function localPoint(entry, mapX, mapY) {
    const dx = mapX - entry.ax;
    const dy = mapY - entry.ay;
    return { lx: dx * entry.cos + dy * entry.sin, lz: dx * entry.sin - dy * entry.cos };
  }

  function insideClear(entry, mapX, mapY, extraPad = 0) {
    if (!(entry.clear[0] > 0 && entry.clear[1] > 0)) return false;
    const { lx, lz } = localPoint(entry, mapX, mapY);
    return Math.abs(lx) <= entry.clear[0] / 2 + entry.pad + extraPad &&
           Math.abs(lz) <= entry.clear[1] / 2 + entry.pad + extraPad;
  }

  function boxAtWorld(worldX, worldZ, boxes) {
    const mapX = worldX;
    const mapY = -worldZ;
    for (let i = 0; i < boxes.length; i++) {
      const b = boxes[i];
      const dx = mapX - b.ax;
      const dy = mapY - b.ay;
      if (dx * dx + dy * dy > b.radius2) continue;
      const lx = dx * b.cos + dy * b.sin;
      const lz = dx * b.sin - dy * b.cos;
      if (Math.abs(lx) <= b.cutHalfW && Math.abs(lz) <= b.cutHalfD) return b;
    }
    return null;
  }

  // Procedural town builder asks this before drawing an OSM building.
  function blocksRecord(recordId, mapX, mapY) {
    if (!active.length) return false;
    for (const b of active) {
      if (b.old && recordId && b.old === recordId) return true;
      if (insideClear(b, mapX, mapY, 0.5)) return true;
    }
    return false;
  }

  const placedIds = new Set();
  function placeModels() {
    // Idempotent and late-arrival friendly: phone boot places only the
    // near-spawn overrides, then re-calls this after the far models
    // trickle in (setPlacements re-run) to add just the new ones.
    if (!group) {
      group = new THREE.Group();
      group.name = 'building-overrides';
      if (scene) scene.add(group);
    }
    for (const b of active) {
      if (placedIds.has(b.id)) continue;
      placedIds.add(b.id);
      try {
        const model = collapseStaticClone(b.template.clone(true));
        model.name = `building-model-${b.id}`;
        model.userData.rswBuildingOverride = b.id;
        const seat = buildingGroundingFromRect(
          b.ax, b.ay, b.footprint[0] / 2, b.footprint[1] / 2, b.yawRad, gh,
        );
        model.position.set(b.ax, seat.seatY + b.yOffset, -b.ay);
        model.userData.rswSeatY = seat.seatY;
        model.userData.rswSkirtDepth = seat.skirtDepth;
        model.rotation.set(0, b.yawRad, 0);
        model.updateMatrixWorld(true);
        model.traverse(o => {
          if (o.isMesh) {
            o.castShadow = true;
            o.receiveShadow = true;
          }
        });
        group.add(model);
        const depth = Math.max(0.18, seat.skirtDepth);
        const skirt = new THREE.Mesh(
          new THREE.BoxGeometry(b.footprint[0] * 0.98, depth, b.footprint[1] * 0.98),
          new THREE.MeshStandardMaterial({ color: 0x6d675c, roughness: 1, metalness: 0 }),
        );
        skirt.name = `building-skirt-${b.id}`;
        skirt.position.set(b.ax, seat.seatY - depth / 2 + 0.02, -b.ay);
        skirt.rotation.set(0, b.yawRad, 0);
        skirt.castShadow = false;
        skirt.receiveShadow = true;
        group.add(skirt);
      } catch (err) {
        warn(b.id, `could not place model: ${String((err && err.message) || err)}`);
      }
    }
    return group;
  }

  function namePath(obj, root) {
    const names = [];
    let o = obj;
    while (o && o !== root.parent) {
      if (o.name) names.push(o.name);
      o = o.parent;
    }
    return names;
  }

  function cutIndexedGeometry(geometry, matrixWorld, boxes, stats) {
    const index = geometry.index;
    const pos = geometry.getAttribute('position');
    if (!index || !pos) return null;
    const idx = index.array;
    const p = pos.array;
    const e = matrixWorld.elements;
    const stride = pos.itemSize;
    const keep = [];
    let removed = 0;
    for (let t = 0; t < idx.length; t += 3) {
      const a = idx[t], b = idx[t + 1], c = idx[t + 2];
      const ax = p[a * stride], ay = p[a * stride + 1], az = p[a * stride + 2];
      const bx = p[b * stride], by = p[b * stride + 1], bz = p[b * stride + 2];
      const cx = p[c * stride], cy = p[c * stride + 1], cz = p[c * stride + 2];
      const mx = (ax + bx + cx) / 3, my = (ay + by + cy) / 3, mz = (az + bz + cz) / 3;
      const wx = e[0] * mx + e[4] * my + e[8] * mz + e[12];
      const wz = e[2] * mx + e[6] * my + e[10] * mz + e[14];
      const hit = boxAtWorld(wx, wz, boxes);
      if (hit) {
        removed++;
        stats.removedTriangles++;
        stats.removedBy[hit.id].triangles++;
      } else {
        keep.push(a, b, c);
      }
    }
    if (!removed) return { before: idx.length / 3, after: idx.length / 3, removed: 0 };
    const IndexCtor = idx.constructor || Uint32Array;
    if (keep.length === 0) {
      geometry.setIndex(new THREE.BufferAttribute(new IndexCtor(0), 1));
    } else {
      geometry.setIndex(new THREE.BufferAttribute(new IndexCtor(keep), 1));
    }
    geometry.computeBoundingBox();
    geometry.computeBoundingSphere();
    return { before: idx.length / 3, after: keep.length / 3, removed };
  }

  function applyToMap(map) {
    const boxes = active.filter(b => b.clear[0] > 0 && b.clear[1] > 0);
    const stats = {
      active: active.map(b => b.id),
      boxes: boxes.map(b => ({ id: b.id, clear: b.clear, anchor: [b.ax, b.ay], yaw: b.yaw })),
      meshes: 0,
      sharedMeshes: 0,
      cutMeshes: 0,
      hiddenMeshes: 0,
      trianglesBefore: 0,
      trianglesAfter: 0,
      removedTriangles: 0,
      removedBy: {},
      warnings: [],
    };
    for (const b of active) stats.removedBy[b.id] = { triangles: 0, hidden: 0 };
    mapStats = stats;
    if (!map) return stats;
    if (!boxes.length) return stats;
    try {
      map.updateMatrixWorld(true);
      const meshes = [];
      const refs = new Map();
      map.traverse(o => {
        if (!o.isMesh) return;
        if (o.isInstancedMesh) return;
        meshes.push(o);
        const g = o.geometry;
        if (g) refs.set(g, (refs.get(g) || 0) + 1);
      });
      stats.meshes = meshes.length;
      for (const mesh of meshes) {
        const geo = mesh.geometry;
        if (!geo) continue;
        const names = namePath(mesh, map);
        if (names.some(n => PROTECTED.test(n))) continue;
        const shared = (refs.get(geo) || 1) > 1;
        if (shared) {
          stats.sharedMeshes++;
          if (!geo.boundingBox) geo.computeBoundingBox();
          if (!geo.boundingBox) continue;
          const center = geo.boundingBox.getCenter(new THREE.Vector3()).applyMatrix4(mesh.matrixWorld);
          const hit = boxAtWorld(center.x, center.z, boxes);
          if (hit) {
            mesh.visible = false;
            stats.hiddenMeshes++;
            stats.removedBy[hit.id].hidden++;
          }
          continue;
        }
        if (!names.some(n => CUTTABLE.test(n))) continue;
        if (!geo.index) {
          stats.warnings.push(`skipped non-indexed mesh ${names.join('/')}`);
          continue;
        }
        const beforeCount = geo.index.count / 3;
        const result = cutIndexedGeometry(geo, mesh.matrixWorld, boxes, stats);
        if (!result) continue;
        stats.trianglesBefore += result.before;
        stats.trianglesAfter += result.after;
        if (result.removed > 0) {
          stats.cutMeshes++;
          if (result.after === 0) mesh.visible = false;
        }
      }
    } catch (err) {
      stats.warnings.push(`map removal failed: ${String((err && err.message) || err)}`);
    }
    return stats;
  }

  function polygonCentroid(pts) {
    let x = 0, y = 0;
    const n = pts.length;
    if (!n) return [0, 0];
    if (Array.isArray(pts[0])) {
      for (const p of pts) { x += p[0]; y += p[1]; }
    } else {
      for (let i = 0; i + 1 < pts.length; i += 2) { x += pts[i]; y += pts[i + 1]; }
    }
    return [x / n, y / n];
  }

  function footprintPolygon(entry) {
    const hw = entry.footprint[0] / 2;
    const hd = entry.footprint[1] / 2;
    const corners = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]];
    const pts = [];
    for (const [lx, lz] of corners) {
      pts.push([entry.ax + lx * entry.cos + lz * entry.sin,
                entry.ay + lx * entry.sin - lz * entry.cos]);
    }
    return pts;
  }

  // Called after mergeBlenderCollision so kept old OSM/rect colliders are present.
  // Safe to call again when a proximity-loaded model becomes active: each id
  // adds its footprint collider at most once.
  function applyColliders(town) {
    const stats = { added: [], skipped: [] };
    colliderStats = stats;
    if (!town || !Array.isArray(town.buildings) || !Array.isArray(town.buildingBB)) return stats;
    for (const b of active) {
      if (!b.collide) { stats.skipped.push({ id: b.id, reason: 'collide false' }); continue; }
      if (colliderAdded.has(b.id)) { stats.skipped.push({ id: b.id, reason: 'collider already added' }); continue; }
      let hasOld = false;
      if (b.clear[0] > 0 && b.clear[1] > 0) {
        for (const pts of town.buildings) {
          if (!pts || pts.length < 3) continue;
          const c = polygonCentroid(pts);
          if (insideClear(b, c[0], c[1], 0.75)) { hasOld = true; break; }
        }
      }
      if (hasOld) { stats.skipped.push({ id: b.id, reason: 'old collider kept' }); continue; }
      const poly = footprintPolygon(b);
      let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
      for (const [x, y] of poly) {
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
      town.buildings.push(poly);
      town.buildingBB.push([minX, maxX, minY, maxY]);
      colliderAdded.add(b.id);
      stats.added.push(b.id);
    }
    stats.added = [...colliderAdded];
    return stats;
  }

  function report() {
    return {
      active: active.map(b => ({
        id: b.id,
        name: b.name,
        anchor: [b.ax, b.ay],
        yaw: b.yaw,
        footprint: b.footprint,
        clear: b.clear,
        pad: b.pad,
        old: b.old,
        collide: b.collide,
        modelSize: b.modelSize,
      })),
      inactive: all.filter(b => !b.active).map(b => ({ id: b.id, reason: b.reason })),
      warnings: warnings.slice(),
      removedBy,
      map: mapStats,
      colliders: colliderStats,
      modelsInScene: group ? group.children.length : 0,
    };
  }

  return {
    setPlacements,
    blocksRecord,
    placeModels,
    applyToMap,
    applyColliders,
    report,
    isActive: (id) => active.some(b => b.id === id),
    activeIds: () => active.map(b => b.id),
    allIds: () => all.map(b => b.id),
    get placements() { return all; },
    get group() { return group; },
  };
}

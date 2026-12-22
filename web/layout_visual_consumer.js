// Layout A visual consumer: spawns the PR #152 corridor placements as the
// new modeled buildings, close to the real Rogersville footprints, facing
// the actual roads (town.json roads are never edited; placement yaw comes
// from the layout data, same rotation convention as building_overrides.js:
// rotation.y = yawRad).
//
// Editable-fit contract (docs/LAYOUT_A_CORRIDOR.md): each template GLB is
// measured at load — bbox centre x/z and base y become the ground-centre
// pivot, nominal footprint is the bbox x/z size, and the uniform scale is
// fitScale() clamped to [0.7, 1.4] against the placement's 2 m-snapped
// footprint. Editing a model inside that contract needs no placement or
// code changes; the consumer re-measures on every boot.
//
// No duplicates: a placement is active only when its new model loaded.
// Active placements suppress the old building with the same town record id
// in the procedural town (blocksRecord) and cut/hide old building geometry
// in the merged Blender map (applyToMap, same cuttable/protected layer
// rules as building_overrides.js — keep the regexes in sync). A missing or
// ref-only model spawns nothing and the old building stays. Landmarks are
// not spawned here: base-1205, church, Redrock, Vault, Archive and Gym are
// already owned by the base-house / building-override systems. Old town
// colliders stay (placements sit on the real footprint centroid).
//
// Performance (downtown culling lane): template meshes are merged per
// material (ranch-house ships 151 meshes, orchard-coop-stand 253; the
// rest ship paint+ink), then baked per 80 m chunk into one BufferGeometry
// per shared material. Downtown mixes storefronts, sheds and apartments,
// so merging by material cuts phone draw calls harder than instancing
// one mesh per model part. Cells carry a real bounding sphere and
// frustumCulled=true, so three culls each cell against the camera
// frustum and the shadow camera alike; update(focus) only toggles cell
// visibility by distance (700 m view radius, fog is ~760 m) and drops
// the ink outline part beyond 260 m, where the ~30 mm shell is
// sub-pixel in fog. Nearby chunks bake lazily; far chunks release their
// merged geometry. Ground seating goes through the shared ground
// authority and reseats on every upgrade.
//
// API:
//   createLayoutVisualConsumer({ scene, groundAuthority, groundHeight,
//     data, modelPack | templates, viewRadiusM })
//     -> { group, activeIds, blocksRecord(id), clearBoxes(), counts,
//          rejected, skipped, update(x, y), reseat(), setVisible(v),
//          applyToMap(map), debug(), dispose() }

import * as THREE from './three.module.js';
import { sanitizeCorridor, fitScale, CLEARANCE_M, SCALE_MIN, SCALE_MAX } from './layout_corridor.js';
import { buildingGroundingFromRect } from './terrain_grounding.js';
import { frustumPlanesFromCamera, sphereInFrustum, HYSTERESIS_M, KEEP_NEAR_M } from './chunk_stream.js';
import { applySurface } from './surface_textures.js';

export const LAYOUT_VIEW_RADIUS_M = 700;
export const LAYOUT_CELL_M = 80;
export const LAYOUT_INK_RADIUS_M = 260;
// Mobile crash budget (2026-12-17 census): at the 700 m desktop radius
// downtown/strip submit 3.5-4.1M building triangles before frustum
// culling (348-391 buildings x ~10k tris), on top of the Blender map.
// Phones got a 300 m radius in PR #191 and held; after the VFX/lighting
// and new-model merges Tension reported crashing again (2026-12-18), so
// rung 2 starts phones at 240 m (strip/downtown building tris drop
// ~26-30% vs 300 m in the census) with ink to 140 m. Fog hides the rest;
// the governor can shrink further to 200 m at runtime.
export const LAYOUT_MOBILE_VIEW_RADIUS_M = 240;
export const LAYOUT_MOBILE_INK_RADIUS_M = 140;
export const LAYOUT_MOBILE_GOVERNOR_RADIUS_M = 200;
export const LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M = 110;
export const LAYOUT_SHADOW_RADIUS_M = 130;

// Same layer rules as web/building_overrides.js: only old building geometry
// is cut; roads, terrain, water and vegetation are never touched.
const CUTTABLE = /^(?:Tier1_Rogersville_Buildings|Tier1_Steeple|Tier2_|Downtown_(?!Tree|BC_|CV_Crepe|CV_Flower)|Lot\w+_Details|Dressing_Details|US72TailsProps_Details|AF001_|Arch_)/;
const PROTECTED = /Terrain|Roads?_|Sidewalk|Curb|Bridge|Water|Tree|Bush|Shrub|Flower|Crepe|Myrtle|Grass|Leaf|Trunk|Canopy|Snag/i;

const finite = v => typeof v === 'number' && Number.isFinite(v);

function triangleCount(geometry) {
  if (!geometry) return 0;
  if (geometry.index) return Math.floor(geometry.index.count / 3);
  const pos = geometry.getAttribute && geometry.getAttribute('position');
  return pos ? Math.floor(pos.count / 3) : 0;
}

// Merge a template's static meshes per material, baking each mesh's local
// transform into cloned geometry. Returns null when the template has no
// usable mesh. Attribute sets must match within a material group, else
// those meshes stay as separate parts (still instanced, just more draws).
export function mergeTemplateMeshes(template) {
  if (!template || typeof template.traverse !== 'function') return null;
  template.updateMatrixWorld(true);
  const rootInv = new THREE.Matrix4().copy(template.matrixWorld).invert();
  const meshes = [];
  template.traverse(o => {
    if (o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && o.geometry
        && o.geometry.getAttribute('position') && !Array.isArray(o.material)) {
      meshes.push(o);
    }
  });
  if (!meshes.length) return null;
  const bbox = new THREE.Box3();
  const groups = new Map(); // material uuid -> { material, geos: [] }
  const singles = [];
  const local = new THREE.Matrix4();
  for (const mesh of meshes) {
    local.multiplyMatrices(rootInv, mesh.matrixWorld);
    const geo = mesh.geometry.clone().applyMatrix4(local);
    geo.computeBoundingBox();
    if (geo.boundingBox) bbox.union(geo.boundingBox);
    const key = mesh.material ? mesh.material.uuid : 'none';
    if (!groups.has(key)) groups.set(key, { material: mesh.material, geos: [] });
    groups.get(key).geos.push(geo);
  }
  if (bbox.isEmpty()) return null;
  const parts = [];
  // Flat-colour material groups (ranch-house / orchard-coop-stand ship
  // 11 untextured materials each) merge into ONE vertex-coloured part:
  // colours are exact, only per-material roughness/metallic variation
  // is lost (largest group's values win). Without this, cell bucketing
  // multiplies those models into 11 draws per cell. Textured paint and
  // the ink outline always stay their own parts (ink must stay
  // droppable by the distance LOD).
  const flatGroups = [...groups.values()].filter(({ material }) =>
    material && material.name !== 'ink' && !material.map && !material.transparent
    && material.color && typeof material.clone === 'function');
  const flatMerged = flatGroups.length > 1 ? mergeFlatColourGroups(flatGroups) : null;
  for (const { material, geos } of groups.values()) {
    if (flatMerged && flatGroups.some(g => g.material === material)) {
      for (const g of geos) g.dispose();
      continue;
    }
    const isInk = !!(material && material.name === 'ink');
    const merged = geos.length > 1 ? mergeGeometries(geos) : null;
    if (merged) {
      parts.push({ geometry: merged, material, owned: true, isInk });
      for (const g of geos) g.dispose();
    } else {
      for (const g of geos) parts.push({ geometry: g, material, owned: true, isInk });
    }
  }
  if (flatMerged) parts.push(flatMerged);
  const size = bbox.getSize(new THREE.Vector3());
  const centre = bbox.getCenter(new THREE.Vector3());
  return {
    parts,
    meshCount: meshes.length,
    triangles: parts.reduce((n, p) => n + triangleCount(p.geometry), 0),
    nominal: [size.x, size.z],
    pivot: [centre.x, bbox.min.y, centre.z],
  };
}

function mergeFlatColourGroups(flatGroups) {
  const geos = [];
  let biggest = null, biggestTris = -1;
  for (const { material, geos: groupGeos } of flatGroups) {
    let tris = 0;
    for (const geo of groupGeos) {
      const n = geo.getAttribute('position').count;
      const color = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        color[i * 3] = material.color.r;
        color[i * 3 + 1] = material.color.g;
        color[i * 3 + 2] = material.color.b;
      }
      geo.setAttribute('color', new THREE.BufferAttribute(color, 3));
      geos.push(geo);
      tris += triangleCount(geo);
    }
    if (tris > biggestTris) { biggestTris = tris; biggest = material; }
  }
  const merged = mergeGeometries(geos);
  if (!merged) {
    for (const geo of geos) geo.deleteAttribute('color');
    return null;
  }
  const material = biggest.clone();
  material.vertexColors = true;
  if (material.color) material.color.setRGB(1, 1, 1);
  return { geometry: merged, material, owned: true, ownedMaterial: true, isInk: false };
}

function mergeGeometries(geos) {
  const attrs = ['position', 'normal', 'uv', 'color'];
  const present = attrs.filter(name => geos[0].getAttribute(name));
  if (!present.includes('position')) return null;
  for (const geo of geos) {
    for (const name of attrs) {
      const a = geo.getAttribute(name);
      if (!!a !== present.includes(name)) return null;
      if (a && a.itemSize !== geos[0].getAttribute(name).itemSize) return null;
    }
  }
  let vertTotal = 0, indexTotal = 0;
  for (const geo of geos) {
    const n = geo.getAttribute('position').count;
    vertTotal += n;
    indexTotal += geo.index ? geo.index.count : n;
  }
  const out = new THREE.BufferGeometry();
  for (const name of present) {
    const itemSize = geos[0].getAttribute(name).itemSize;
    const array = new Float32Array(vertTotal * itemSize);
    let offset = 0;
    for (const geo of geos) {
      const attr = geo.getAttribute(name);
      // Denormalize on copy: GLB COLOR_0 arrives as normalized Uint16 (65535 = 1.0),
      // which must become 1.0 in the Float32 merge buffer, not 65535.
      if (attr.normalized) {
        for (let i = 0; i < attr.count; i++) {
          for (let k = 0; k < itemSize; k++) array[offset++] = attr.getComponent(i, k);
        }
      } else {
        array.set(attr.array, offset);
        offset += attr.count * itemSize;
      }
    }
    out.setAttribute(name, new THREE.BufferAttribute(array, itemSize));
  }
  const IndexCtor = vertTotal > 65535 ? Uint32Array : Uint16Array;
  const index = new IndexCtor(indexTotal);
  let iOff = 0, vOff = 0;
  for (const geo of geos) {
    const n = geo.getAttribute('position').count;
    if (geo.index) {
      for (let i = 0; i < geo.index.count; i++) index[iOff + i] = geo.index.array[i] + vOff;
      iOff += geo.index.count;
    } else {
      for (let i = 0; i < n; i++) index[iOff + i] = i + vOff;
      iOff += n;
    }
    vOff += n;
  }
  out.setIndex(new THREE.BufferAttribute(index, 1));
  out.computeBoundingBox();
  out.computeBoundingSphere();
  return out;
}

function mapImageSize(map) {
  const img = map && map.image;
  if (!img) return null;
  const w = img.width || img.videoWidth || 0;
  const h = img.height || img.videoHeight || 0;
  return w > 0 && h > 0 ? { w, h, img } : null;
}

function remapPartUv(geo, slot, cols, rows, pad) {
  const n = geo.getAttribute('position').count;
  let uv = geo.getAttribute('uv');
  const out = new Float32Array(n * 2);
  const col = slot % cols;
  const row = Math.floor(slot / cols);
  const inner = 1 - pad * 2;
  for (let i = 0; i < n; i++) {
    const u = uv ? Math.min(1, Math.max(0, uv.getX(i))) : 0.5;
    const v = uv ? Math.min(1, Math.max(0, uv.getY(i))) : 0.5;
    out[i * 2] = (col + pad + u * inner) / cols;
    out[i * 2 + 1] = (row + pad + v * inner) / rows;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(out, 2));
}

// Pack unique opaque paint maps into one atlas and rewrite each part's
// UVs into its slot. Returns null when canvas/images are unavailable
// (node tests) or when there is nothing useful to pack.
function packPaintAtlas(models) {
  if (typeof document === 'undefined' || typeof document.createElement !== 'function') return null;
  const maps = [];
  const slotOf = new Map();
  let sampleMat = null;
  for (const model of models.values()) {
    if (!model) continue;
    for (const part of model.parts) {
      if (!part || part.isInk || !part.material || part.material.transparent) continue;
      if (!sampleMat) sampleMat = part.material;
      const map = part.material.map;
      if (!map || slotOf.has(map.uuid)) continue;
      const size = mapImageSize(map);
      if (!size) return null;
      slotOf.set(map.uuid, maps.length);
      maps.push({ map, size });
    }
  }
  if (!sampleMat || maps.length < 2) return null;
  const tile = Math.max(...maps.map(m => Math.max(m.size.w, m.size.h)));
  if (!(tile > 0) || tile > 2048) return null;
  const slots = maps.length + 1; // last slot is flat white for untextured paint
  const cols = Math.ceil(Math.sqrt(slots));
  const rows = Math.ceil(slots / cols);
  const canvas = document.createElement('canvas');
  canvas.width = cols * tile;
  canvas.height = rows * tile;
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  for (let i = 0; i < maps.length; i++) {
    const col = i % cols, row = Math.floor(i / cols);
    try {
      ctx.drawImage(maps[i].size.img, col * tile, row * tile, tile, tile);
    } catch (e) {
      return null;
    }
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.flipY = maps[0].map.flipY;
  texture.wrapS = maps[0].map.wrapS;
  texture.wrapT = maps[0].map.wrapT;
  texture.needsUpdate = true;
  const material = sampleMat.clone();
  material.map = texture;
  material.vertexColors = true;
  if (material.color) material.color.setRGB(1, 1, 1);
  const pad = 0.5 / tile;
  const whiteSlot = maps.length;
  for (const model of models.values()) {
    if (!model) continue;
    for (const part of model.parts) {
      if (!part || part.isInk || !part.material || part.material.transparent || !part.geometry) continue;
      const map = part.material.map;
      const slot = map && slotOf.has(map.uuid) ? slotOf.get(map.uuid) : whiteSlot;
      remapPartUv(part.geometry, slot, cols, rows, pad);
    }
  }
  return { material, texture };
}

export function createLayoutVisualConsumer({
  scene = null, groundAuthority = null, groundHeight = null, data,
  modelPack = null, templates = null,
  viewRadiusM: viewRadiusInit = LAYOUT_VIEW_RADIUS_M,
  cellSizeM = LAYOUT_CELL_M, inkRadiusM: inkRadiusInit = LAYOUT_INK_RADIUS_M,
  lodRadiusM: lodRadiusInit = 0,
  shadowRadiusM: shadowRadiusInit = LAYOUT_SHADOW_RADIUS_M,
} = {}) {
  let viewRadiusM = viewRadiusInit, inkRadiusM = inkRadiusInit;
  const lodRadiusM = finite(lodRadiusInit) && lodRadiusInit > 0 ? lodRadiusInit : 0;
  const shadowRadiusM = finite(shadowRadiusInit) && shadowRadiusInit > 0
    ? shadowRadiusInit : LAYOUT_SHADOW_RADIUS_M;
  const height = typeof groundHeight === 'function'
    ? groundHeight
    : groundAuthority && typeof groundAuthority.height === 'function'
      ? (x, y) => groundAuthority.height(x, y)
      : () => 0;
  const templateFor = id => {
    if (templates) return templates instanceof Map ? templates.get(id) : templates[id];
    return modelPack && typeof modelPack.peek === 'function' ? modelPack.peek(id) : null;
  };

  // Raw doc or an already-sanitized corridor both work. With templates
  // known up front, sanitize against them so ref-only/unmodeled ids are
  // rejected before any spawn decision.
  const raw = data && Array.isArray(data.placements) && data.zones && !data.frame
    ? data : null;
  const knownIds = templates
    ? (templates instanceof Map ? [...templates.keys()] : Object.keys(templates))
    : null;
  const corridor = raw || sanitizeCorridor(data, knownIds);
  const rejected = [...(corridor.rejected || [])];
  const skipped = [];

  const models = new Map(); // modelId -> merged template info | null
  const active = [];        // { placement, scale, model }
  const activeIds = new Set();
  const byModel = {}, byZone = {};
  let scaleClamped = 0;
  for (const p of corridor.placements || []) {
    if (!finite(p.yaw)) { rejected.push({ id: p.id || null, reason: 'bad-yaw' }); continue; }
    if (activeIds.has(p.id)) { rejected.push({ id: p.id, reason: 'duplicate' }); continue; }
    if (!models.has(p.modelId)) {
      const template = templateFor(p.modelId);
      models.set(p.modelId, template ? mergeTemplateMeshes(template) : null);
    }
    const model = models.get(p.modelId);
    if (!model) { skipped.push({ id: p.id, modelId: p.modelId, reason: 'model-not-loaded' }); continue; }
    const scale = fitScale(p.footprint, model.nominal);
    if (!scale) { skipped.push({ id: p.id, modelId: p.modelId, reason: 'bad-footprint' }); continue; }
    if (scale <= SCALE_MIN + 1e-9 || scale >= SCALE_MAX - 1e-9) scaleClamped++;
    active.push({ placement: p, scale, model });
    activeIds.add(p.id);
    byModel[p.modelId] = (byModel[p.modelId] || 0) + 1;
    byZone[p.zone] = (byZone[p.zone] || 0) + 1;
  }
  const landmarksSkipped = ((data && data.landmarks) || corridor.landmarks || []).length;

  // Share materials that look the same so a chunk can merge every
  // building that uses them into one draw. Colour is omitted: opaque
  // parts bake albedo into a vertex colour attribute at cell-build time.
  const sharedMats = new Map();
  const vertexMats = new Map();
  let atlasPaintMat = null;
  let atlasTexture = null;
  function shadingKey(mat, isInk) {
    if (!mat) return 'none';
    if (isInk) return 'ink';
    if (atlasPaintMat && !mat.transparent) return 'atlas-paint';
    return [
      mat.type,
      mat.map && mat.map.uuid,
      mat.normalMap && mat.normalMap.uuid,
      mat.roughness, mat.metalness,
      mat.transparent ? 1 : 0, mat.opacity, mat.side,
      mat.emissive && mat.emissive.getHex(),
    ].join('|');
  }
  function materialShareKey(mat, isInk) {
    if (!mat) return 'none';
    if (isInk) return 'ink';
    if (mat.transparent) {
      return shadingKey(mat, false) + '|' + (mat.color && mat.color.getHex());
    }
    return shadingKey(mat, false);
  }
  function vertexMaterialFor(mat) {
    if (atlasPaintMat) return atlasPaintMat;
    const key = shadingKey(mat, false);
    const hit = vertexMats.get(key);
    if (hit) return hit;
    const cloned = mat.clone();
    cloned.vertexColors = true;
    if (cloned.color) cloned.color.setRGB(1, 1, 1);
    vertexMats.set(key, cloned);
    return cloned;
  }
  function bakeVertexAlbedo(geo, mat) {
    const n = geo.getAttribute('position').count;
    const src = geo.getAttribute('color');
    const out = new Float32Array(n * 3);
    const mr = mat && mat.color ? mat.color.r : 1;
    const mg = mat && mat.color ? mat.color.g : 1;
    const mb = mat && mat.color ? mat.color.b : 1;
    for (let i = 0; i < n; i++) {
      if (src) {
        out[i * 3] = src.getX(i) * mr;
        out[i * 3 + 1] = src.getY(i) * mg;
        out[i * 3 + 2] = src.getZ(i) * mb;
      } else {
        out[i * 3] = mr;
        out[i * 3 + 1] = mg;
        out[i * 3 + 2] = mb;
      }
    }
    geo.setAttribute('color', new THREE.BufferAttribute(out, 3));
  }
  for (const model of models.values()) {
    if (!model) continue;
    for (const part of model.parts) {
      if (!part.material) continue;
      const key = materialShareKey(part.material, part.isInk);
      const hit = sharedMats.get(key);
      if (!hit) sharedMats.set(key, part.material);
      else if (hit !== part.material) {
        if (part.ownedMaterial) part.material.dispose();
        part.material = hit;
        part.ownedMaterial = false;
      }
    }
  }

  // Downtown buildings ship one 1024 paint atlas per model. Packing those
  // maps into one texture lets a cell merge every opaque building into a
  // single vertex-coloured draw without changing albedo.
  const packed = packPaintAtlas(models);
  if (packed) {
    atlasPaintMat = packed.material;
    atlasTexture = packed.texture;
  }

  const group = new THREE.Group();
  group.name = 'layout-visual-consumer';

  const m4 = new THREE.Matrix4(), rot = new THREE.Matrix4(),
    scl = new THREE.Matrix4(), piv = new THREE.Matrix4(), pos = new THREE.Matrix4();
  function entryGround(entry) {
    const p = entry.placement;
    const [x, y] = p.anchor;
    const hw = (p.footprint && p.footprint[0] ? p.footprint[0] : 8) / 2;
    const hd = (p.footprint && p.footprint[1] ? p.footprint[1] : 8) / 2;
    return buildingGroundingFromRect(x, y, hw, hd, p.yaw * Math.PI / 180, height);
  }
  function entryMatrix(entry, out) {
    const p = entry.placement;
    const [x, y] = p.anchor;
    const g = entryGround(entry);
    entry.seatY = g.seatY;
    entry.skirtDepth = g.skirtDepth;
    pos.makeTranslation(x, g.seatY, -y);
    rot.makeRotationY(p.yaw * Math.PI / 180);
    scl.makeScale(entry.scale, entry.scale, entry.scale);
    piv.makeTranslation(-entry.model.pivot[0], -entry.model.pivot[1], -entry.model.pivot[2]);
    out.multiplyMatrices(pos, rot).multiply(scl).multiply(piv);
    return out;
  }

  // Per 80 m chunk, bake every building that shares a material into one
  // BufferGeometry. Instancing still wins when many copies of one model
  // share a cell, but downtown mixes storefronts, sheds and apartments;
  // merging by material is what actually cuts phone draw calls.
  const cellHalfDiag = cellSizeM * Math.SQRT1_2;
  const cells = new Map(); // i,j -> cell
  for (const entry of active) {
    const [ax, ay] = entry.placement.anchor;
    const i = Math.floor(ax / cellSizeM), j = Math.floor(ay / cellSizeM);
    const key = i + ',' + j;
    if (!cells.has(key)) {
      cells.set(key, {
        key, entries: [], meshes: [], built: false,
        centre: [(i + 0.5) * cellSizeM, (j + 0.5) * cellSizeM],
      });
    }
    cells.get(key).entries.push(entry);
  }
  let instancedMeshes = 0, instanceTriangles = 0;
  for (const entry of active) {
    instanceTriangles += entry.model.triangles || 0;
  }

  function prepareBakeGeo(geo, matrix) {
    const src = geo.index ? geo.toNonIndexed() : geo.clone();
    src.applyMatrix4(matrix);
    for (const name of Object.keys(src.attributes)) {
      const attr = src.getAttribute(name);
      if (!attr) continue;
      if (attr.array instanceof Float32Array && !attr.normalized) continue;
      const itemSize = attr.itemSize;
      const out = new Float32Array(attr.count * itemSize);
      for (let i = 0; i < attr.count; i++) {
        for (let k = 0; k < itemSize; k++) out[i * itemSize + k] = attr.getComponent(i, k);
      }
      src.setAttribute(name, new THREE.BufferAttribute(out, itemSize));
    }
    return src;
  }

  function mergeBaked(geos) {
    if (!geos.length) return null;
    if (geos.length === 1) return geos[0];
    const merged = mergeGeometries(geos);
    if (merged) return merged;
    // Attribute mismatch: concatenate non-indexed position/normal/uv/color.
    const names = ['position', 'normal', 'uv', 'color'].filter(n => geos[0].getAttribute(n));
    let vertTotal = 0;
    for (const geo of geos) vertTotal += geo.getAttribute('position').count;
    const out = new THREE.BufferGeometry();
    for (const name of names) {
      const itemSize = geos[0].getAttribute(name).itemSize;
      const array = new Float32Array(vertTotal * itemSize);
      let offset = 0;
      for (const geo of geos) {
        const attr = geo.getAttribute(name);
        if (!attr) return null;
        for (let i = 0; i < attr.count; i++) {
          for (let k = 0; k < itemSize; k++) array[offset++] = attr.getComponent(i, k);
        }
      }
      out.setAttribute(name, new THREE.BufferAttribute(array, itemSize));
    }
    out.computeBoundingBox();
    out.computeBoundingSphere();
    return out;
  }

  function releaseCellMeshes(cell) {
    for (const part of cell.meshes) {
      if (part.mesh.parent) part.mesh.parent.remove(part.mesh);
      if (part.mesh.geometry) part.mesh.geometry.dispose();
    }
    cell.meshes = [];
    cell.built = false;
  }

  function ensureCellMeshes(cell) {
    if (cell.built) return;
    const buckets = new Map();
    for (const entry of cell.entries) {
      const matrix = entryMatrix(entry, m4);
      for (const part of entry.model.parts) {
        const mat = part.material;
        const ink = !!part.isInk;
        const transparent = !!(mat && mat.transparent);
        const key = ink ? 'ink'
          : (transparent ? ('t|' + ((mat && mat.uuid) || 'none')) : shadingKey(mat, false));
        let bucket = buckets.get(key);
        if (!bucket) {
          bucket = {
            material: ink || transparent ? mat : vertexMaterialFor(mat),
            isInk: ink,
            bakeColor: !ink && !transparent,
            geos: [],
          };
          buckets.set(key, bucket);
        }
        const baked = prepareBakeGeo(part.geometry, matrix);
        if (bucket.bakeColor) bakeVertexAlbedo(baked, mat);
        bucket.geos.push(baked);
      }
    }
    for (const bucket of buckets.values()) {
      const bySig = new Map();
      for (const geo of bucket.geos) {
        const sig = Object.keys(geo.attributes).sort().map(n =>
          n + ':' + geo.getAttribute(n).itemSize).join(',');
        if (!bySig.has(sig)) bySig.set(sig, []);
        bySig.get(sig).push(geo);
      }
      for (const geos of bySig.values()) {
        const geometry = mergeBaked(geos);
        for (const geo of geos) {
          if (geo !== geometry) geo.dispose();
        }
        if (!geometry) continue;
        if (!geometry.boundingSphere) geometry.computeBoundingSphere();
        const mesh = new THREE.Mesh(geometry, bucket.material);
        mesh.name = bucket.isInk ? 'layout-chunk-ink' : 'layout-chunk-paint';
        // Ink shells are inverted hulls: they must not enter the shadow map.
        mesh.castShadow = !bucket.isInk;
        mesh.receiveShadow = !bucket.isInk;
        mesh.frustumCulled = true;
        mesh.matrixAutoUpdate = false;
        mesh.matrixWorldAutoUpdate = false;
        mesh.updateMatrix();
        group.add(mesh);
        cell.meshes.push({ mesh, isInk: bucket.isInk, tris: triangleCount(geometry) });
        instancedMeshes++;
      }
    }
    cell.built = true;
  }

  const skirtGeo = new THREE.BoxGeometry(1, 1, 1);
  const skirtMat = new THREE.MeshStandardMaterial({ color: 0x6d675c, roughness: 1, metalness: 0 });
  try { applySurface(skirtMat, 'concrete', { repeat: 2, bumpScale: 0.03 }); } catch (e) { /* node tests have no canvas */ }
  // Far-range shells: one box per building, shown when the cell drops to
  // low LOD so the skyline stays solid without submitting the full GLB.
  // Wave E: warm paper-grey shells at each model's real height so the
  // distant storefronts, apartment blocks and church steeple read through
  // the fog instead of dark 4.2 m boxes.
  const SHELL_HEIGHT_M = Object.freeze({
    'apartment-block': 7.9, 'commercial-storefront': 6.0, 'deli-mile': 5.1,
    'self-storage': 3.7, 'country-church': 17.3, 'metal-barn': 7.0,
    'garage-shed': 4.0, 'lakeside-cabin': 4.9, 'ranch-house': 4.6,
    'orchard-coop-stand': 4.1, 'mobile-home': 3.8,
  });
  const shellGeo = new THREE.BoxGeometry(1, 1, 1);
  const shellMat = new THREE.MeshStandardMaterial({
    color: 0xa89b86, roughness: 0.95, metalness: 0, fog: true,
  });
  const shellMesh = active.length
    ? new THREE.InstancedMesh(shellGeo, shellMat, active.length)
    : null;
  if (shellMesh) {
    shellMesh.name = 'layout-lod-shells';
    shellMesh.castShadow = false;
    shellMesh.receiveShadow = true;
    shellMesh.frustumCulled = true;
    shellMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    shellMesh.count = 0;
    // Kept off the cell-mesh group so downtown frustum tests still see
    // one InstancedMesh per model part per cell.
    if (scene) scene.add(shellMesh);
  }
  const skirtMesh = active.length
    ? new THREE.InstancedMesh(skirtGeo, skirtMat, active.length)
    : null;
  if (skirtMesh) {
    skirtMesh.name = 'layout-foundation-skirts';
    skirtMesh.castShadow = false;
    skirtMesh.receiveShadow = true;
    skirtMesh.frustumCulled = true;
    skirtMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    // Kept off the cell-mesh group so downtown frustum tests still see
    // one InstancedMesh per model part per cell.
    if (scene) scene.add(skirtMesh);
  }
  const skirtIndex = new Map();
  active.forEach((entry, i) => skirtIndex.set(entry, i));

  function writeSkirts() {
    if (!skirtMesh) return;
    const r = viewRadiusM + HYSTERESIS_M + cellHalfDiag;
    let n = 0;
    for (const entry of active) {
      const p = entry.placement;
      if (focus && Math.hypot(p.anchor[0] - focus[0], p.anchor[1] - focus[1]) > r) continue;
      const g = entryGround(entry);
      const hw = (p.footprint && p.footprint[0] ? p.footprint[0] : 8) / 2;
      const hd = (p.footprint && p.footprint[1] ? p.footprint[1] : 8) / 2;
      const depth = Math.max(0.18, g.skirtDepth);
      pos.makeTranslation(p.anchor[0], g.seatY - depth / 2 + 0.02, -p.anchor[1]);
      rot.makeRotationY(p.yaw * Math.PI / 180);
      scl.makeScale(hw * 2 * 0.98, depth, hd * 2 * 0.98);
      m4.multiplyMatrices(pos, rot).multiply(scl);
      skirtMesh.setMatrixAt(n++, m4);
    }
    skirtMesh.count = n;
    skirtMesh.visible = n > 0;
    skirtMesh.instanceMatrix.needsUpdate = true;
    if (typeof skirtMesh.computeBoundingSphere === 'function') skirtMesh.computeBoundingSphere();
  }

  function writeMatrices() {
    instancedMeshes = 0;
    for (const cell of cells.values()) {
      if (!cell.built) continue;
      releaseCellMeshes(cell);
      ensureCellMeshes(cell);
    }
    writeSkirts();
  }

  let focus = null, skirtFocus = null, visibleInstances = 0, visibleCells = 0;
  let distanceVisibleTriangles = 0, inkHiddenCells = 0;
  let frustumCulledCells = 0, lodLowCells = 0, cameraRef = null;
  const unloadRadiusM = () => viewRadiusM + HYSTERESIS_M;
  const cellWasVisible = new Map();
  function applyFocus() {
    visibleInstances = 0; visibleCells = 0;
    distanceVisibleTriangles = 0; inkHiddenCells = 0;
    frustumCulledCells = 0; lodLowCells = 0;
    const planes = cameraRef ? frustumPlanesFromCamera(cameraRef) : null;
    let shellCount = 0;
    const shellM = m4;
    for (const cell of cells.values()) {
      const dist = focus
        ? Math.hypot(cell.centre[0] - focus[0], cell.centre[1] - focus[1]) : 0;
      const was = cellWasVisible.get(cell) === true;
      const limit = was ? unloadRadiusM() + cellHalfDiag : viewRadiusM + cellHalfDiag;
      const inRange = !!focus && dist <= limit;
      const near = !!focus && dist <= KEEP_NEAR_M + cellHalfDiag;
      const inFrustum = near || !planes || sphereInFrustum(
        planes, cell.centre[0], 6, -cell.centre[1], cellHalfDiag + 12);
      if (!inFrustum && inRange) frustumCulledCells++;
      // Keep distance-visible cells flagged visible so three.js can still
      // frustum-cull them; hiding them here would fight the renderer and
      // the downtown frustum test.
      const inView = inRange;
      const inkInView = inView && (!focus || dist <= inkRadiusM + cellHalfDiag);
      const lodCut = lodRadiusM > 0 ? lodRadiusM : (inkRadiusM + cellHalfDiag + 40);
      const lowLod = inView && focus && dist > lodCut;
      cellWasVisible.set(cell, inRange);
      if (inView) {
        visibleCells++;
        visibleInstances += cell.entries.length;
        if (!inkInView) inkHiddenCells++;
        if (lowLod) lodLowCells++;
      }
      if (inView && !lowLod) ensureCellMeshes(cell);
      else if (!inRange && cell.built) releaseCellMeshes(cell);
      for (const part of cell.meshes) {
        part.mesh.visible = inView && !lowLod && (!part.isInk || inkInView);
        // Shadow camera spans +-48 m; cells beyond 130 m can never cast
        // into it, so keep them out of the shadow pass entirely.
        part.mesh.castShadow = !part.isInk && (!focus || dist <= shadowRadiusM);
        if (part.mesh.visible) {
          distanceVisibleTriangles += part.tris;
        }
      }
      if (lowLod && shellMesh) {
        for (const entry of cell.entries) {
          const p = entry.placement;
          const fw = (p.footprint && p.footprint[0]) || 10;
          const fd = (p.footprint && p.footprint[1]) || 8;
          const g = entryGround(entry);
          const sh = (SHELL_HEIGHT_M[p.modelId] || 4.2) * entry.scale;
          pos.makeTranslation(p.anchor[0], g.seatY + sh * 0.5, -p.anchor[1]);
          rot.makeRotationY(p.yaw * Math.PI / 180);
          scl.makeScale(fw * entry.scale, sh, fd * entry.scale);
          shellM.multiplyMatrices(pos, rot).multiply(scl);
          shellMesh.setMatrixAt(shellCount++, shellM);
        }
      }
    }
    if (shellMesh) {
      shellMesh.count = shellCount;
      shellMesh.instanceMatrix.needsUpdate = true;
      shellMesh.visible = shellCount > 0;
      if (typeof shellMesh.computeBoundingSphere === 'function') shellMesh.computeBoundingSphere();
    }
    return visibleInstances;
  }
  function reseat() { writeMatrices(); return applyFocus(); }
  writeMatrices();
  applyFocus();
  const unregister = groundAuthority && typeof groundAuthority.register === 'function'
    ? groundAuthority.register(() => reseat()) : null;
  if (scene) scene.add(group);

  let visible = true, disposed = false;
  function setCamera(camera) {
    cameraRef = camera || null;
  }
  function update(x, y) {
    const camera = cameraRef;
    if (!finite(x) || !finite(y)) return visibleInstances;
    // Camera turns still need a frustum refresh even when the player
    // has not walked 50 m; position-only skips stay cheap.
    if (!camera && focus && Math.hypot(x - focus[0], y - focus[1]) < 50) return visibleInstances;
    if (camera && focus && Math.hypot(x - focus[0], y - focus[1]) < 8
        && camera.userData && camera.userData._rswLayoutYaw === camera.rotation.y) {
      return visibleInstances;
    }
    if (camera) {
      camera.userData = camera.userData || {};
      camera.userData._rswLayoutYaw = camera.rotation.y;
    }
    focus = [x, y];
    if (!skirtFocus || Math.hypot(x - skirtFocus[0], y - skirtFocus[1]) > 24) {
      writeSkirts();
      skirtFocus = [x, y];
    }
    return applyFocus();
  }

  // Old-building suppression, procedural town: exact town record id match
  // (layout placements carry the town.json building id; authored overrides
  // were already excluded by the generator, so no double replacement).
  function blocksRecord(recordId) {
    return !!recordId && activeIds.has(recordId);
  }

  function colliderEntries() {
    return active.map(({ placement: p, scale, model }) => {
      const n = model && Array.isArray(model.nominal) ? model.nominal : null;
      const fw = n ? n[0] * scale : p.footprint[0];
      const fd = n ? n[1] * scale : p.footprint[1];
      return {
        id: p.id, anchor: [p.anchor[0], p.anchor[1]], yaw: p.yaw,
        footprint: [Math.max(0.5, fw), Math.max(0.5, fd)],
      };
    });
  }

  function clearBoxes() {
    const boxes = active.map(({ placement: p }) => ({
      id: p.id, ax: p.anchor[0], ay: p.anchor[1], yaw: p.yaw,
      halfW: p.footprint[0] / 2 + CLEARANCE_M,
      halfD: p.footprint[1] / 2 + CLEARANCE_M,
    }));
    // Clear-only boxes (data mapClearBoxes): old map mass left behind by a
    // relocated placement. Cut regardless of layer name (protected layers
    // still exempt) because the mass may sit in a non-cuttable layer.
    for (const b of corridor.mapClearBoxes || []) {
      boxes.push({ id: b.id, ax: b.anchor[0], ay: b.anchor[1], yaw: b.yaw,
        halfW: b.footprint[0] / 2 + CLEARANCE_M,
        halfD: b.footprint[1] / 2 + CLEARANCE_M, clearOnly: true });
    }
    return boxes;
  }

  // Old-building suppression, merged Blender map: cut building-layer
  // triangles whose centroid falls in an active placement's clear box,
  // hide shared-geometry instances centred in one. Spatial hash keeps
  // 2.5k boxes cheap against the whole map.
  function applyToMap(map) {
    const stats = {
      active: active.length, meshes: 0, cutMeshes: 0, hiddenMeshes: 0,
      trianglesBefore: 0, trianglesAfter: 0, removedTriangles: 0, warnings: [],
    };
    if (!map || !active.length) return stats;
    const boxes = clearBoxes().map(b => {
      const rad = b.yaw * Math.PI / 180;
      return { ...b, cos: Math.cos(rad), sin: Math.sin(rad),
        r2: b.halfW * b.halfW + b.halfD * b.halfD };
    });
    const HASH_M = 32;
    const hash = new Map();
    for (const b of boxes) {
      const r = Math.sqrt(b.r2);
      const i0 = Math.floor((b.ax - r) / HASH_M), i1 = Math.floor((b.ax + r) / HASH_M);
      const j0 = Math.floor((b.ay - r) / HASH_M), j1 = Math.floor((b.ay + r) / HASH_M);
      for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
        const key = i + ',' + j;
        if (!hash.has(key)) hash.set(key, []);
        hash.get(key).push(b);
      }
    }
    const hitAt = (mapX, mapY) => {
      const bucket = hash.get(Math.floor(mapX / HASH_M) + ',' + Math.floor(mapY / HASH_M));
      if (!bucket) return null;
      for (const b of bucket) {
        const dx = mapX - b.ax, dy = mapY - b.ay;
        if (dx * dx + dy * dy > b.r2) continue;
        const lx = dx * b.cos + dy * b.sin;
        const lz = dx * b.sin - dy * b.cos;
        if (Math.abs(lx) <= b.halfW && Math.abs(lz) <= b.halfD) return b;
      }
      return null;
    };
    try {
      map.updateMatrixWorld(true);
      const meshes = [], refs = new Map();
      map.traverse(o => {
        if (!o.isMesh || o.isInstancedMesh) return;
        meshes.push(o);
        if (o.geometry) refs.set(o.geometry, (refs.get(o.geometry) || 0) + 1);
      });
      stats.meshes = meshes.length;
      const namePath = obj => {
        const names = [];
        let o = obj;
        while (o && o !== map.parent) { if (o.name) names.push(o.name); o = o.parent; }
        return names;
      };
      for (const mesh of meshes) {
        const geo = mesh.geometry;
        if (!geo) continue;
        const names = namePath(mesh);
        if (names.some(n => PROTECTED.test(n))) continue;
        const shared = (refs.get(geo) || 1) > 1;
        if (shared) {
          if (!geo.boundingBox) geo.computeBoundingBox();
          if (!geo.boundingBox) continue;
          const centre = geo.boundingBox.getCenter(new THREE.Vector3())
            .applyMatrix4(mesh.matrixWorld);
          if (hitAt(centre.x, -centre.z)) { mesh.visible = false; stats.hiddenMeshes++; }
          continue;
        }
        const cuttable = names.some(n => CUTTABLE.test(n));
        if (!cuttable && !(corridor.mapClearBoxes || []).length) continue;
        if (!geo.index) { stats.warnings.push(`skipped non-indexed mesh ${names.join('/')}`); continue; }
        const idx = geo.index.array;
        const posAttr = geo.getAttribute('position');
        if (!posAttr) continue;
        const p = posAttr.array, stride = posAttr.itemSize;
        const e = mesh.matrixWorld.elements;
        const keep = [];
        let removed = 0;
        for (let t = 0; t < idx.length; t += 3) {
          let mx = 0, mz = 0;
          for (let k = 0; k < 3; k++) {
            const a = idx[t + k] * stride;
            mx += e[0] * p[a] + e[4] * p[a + 1] + e[8] * p[a + 2] + e[12];
            mz += e[2] * p[a] + e[6] * p[a + 1] + e[10] * p[a + 2] + e[14];
          }
          const hit = hitAt(mx / 3, -mz / 3);
          if (hit && (cuttable || hit.clearOnly)) removed++;
          else keep.push(idx[t], idx[t + 1], idx[t + 2]);
        }
        stats.trianglesBefore += idx.length / 3;
        stats.trianglesAfter += keep.length / 3;
        if (removed) {
          stats.removedTriangles += removed;
          stats.cutMeshes++;
          const IndexCtor = idx.constructor || Uint32Array;
          geo.setIndex(new THREE.BufferAttribute(new IndexCtor(keep), 1));
          geo.computeBoundingBox();
          geo.computeBoundingSphere();
          if (!keep.length) mesh.visible = false;
        }
      }
    } catch (err) {
      stats.warnings.push(`map removal failed: ${String((err && err.message) || err)}`);
    }
    return stats;
  }

  const counts = {
    placements: (corridor.placements || []).length,
    active: active.length,
    rejected: rejected.length,
    skipped: skipped.length,
    landmarksSkipped,
    scaleClamped,
    byModel, byZone,
    instancedMeshes,
    instanceTriangles,
    cells: cells.size, cellSizeM,
  };

  return {
    group, activeIds, counts, rejected, skipped,
    blocksRecord, clearBoxes, colliderEntries, update, setCamera, reseat, applyToMap,
    setViewRadius(viewM, inkM) {
      if (finite(viewM) && viewM > 0) viewRadiusM = viewM;
      if (finite(inkM) && inkM > 0) inkRadiusM = inkM;
      return applyFocus();
    },
    get visible() { return visible; },
    setVisible(v) { visible = !!v; group.visible = visible; if (skirtMesh) skirtMesh.visible = visible; if (shellMesh) shellMesh.visible = visible && shellMesh.count > 0; },
    debug() {
      let liveMeshes = 0;
      for (const cell of cells.values()) liveMeshes += cell.meshes.length;
      return {
        ...counts, instancedMeshes: liveMeshes, visibleInstances, visibleCells, inkHiddenCells,
        distanceVisibleTriangles, visible, focus, viewRadiusM, inkRadiusM,
        frustumCulledCells, lodLowCells, unloadRadiusM: unloadRadiusM(),
      };
    },
    seatAudit(limit = 40) {
      const out = [];
      for (const entry of active) {
        if (out.length >= limit) break;
        const p = entry.placement;
        if (!p || !Array.isArray(p.anchor)) continue;
        const g = entryGround(entry);
        out.push({
          id: p.id, kind: 'building', x: p.anchor[0], y: p.anchor[1],
          baseY: g.seatY,
          terrainY: g.minY, skirtDepth: g.skirtDepth,
        });
      }
      return out;
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      if (unregister) unregister();
      if (scene) scene.remove(group);
      if (scene && skirtMesh) scene.remove(skirtMesh);
      skirtGeo.dispose();
      skirtMat.dispose();
      if (scene && shellMesh) scene.remove(shellMesh);
      shellGeo.dispose();
      shellMat.dispose();
      for (const cell of cells.values()) releaseCellMeshes(cell);
      for (const model of models.values()) {
        if (!model) continue;
        for (const part of model.parts) {
          if (part.owned) part.geometry.dispose();
          if (part.ownedMaterial && part.material) part.material.dispose();
        }
      }
      for (const mat of vertexMats.values()) {
        try { mat.dispose(); } catch (e) { /* already gone */ }
      }
      vertexMats.clear();
      if (atlasPaintMat) {
        try { atlasPaintMat.dispose(); } catch (e) { /* already gone */ }
        atlasPaintMat = null;
      }
      if (atlasTexture) {
        try { atlasTexture.dispose(); } catch (e) { /* already gone */ }
        atlasTexture = null;
      }
    },
  };
}

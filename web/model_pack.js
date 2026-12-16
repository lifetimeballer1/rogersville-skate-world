// New-model pack loader for Rogersville Skate World.
//
// One new model lives at:
//   models/<id>/<id>.glb
// where <id> is the canonical concept-art id (see concept_art/models.json and
// models/README.md), for example models/rider-a-slate/rider-a-slate.glb.
//
// models/manifest.json lists the ids that are present. The build/deploy step
// regenerates it from the folders (scripts/update_models_manifest.py). If the
// manifest is missing, the pack falls back to trying the known URLs directly.
//
// Every lookup fails soft: a missing, unlisted or broken new model returns null
// and the caller keeps its old asset. Nothing here throws into the game loop.

import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// Canonical ids (same spelling as concept_art/models.json). Internal game
// names stay on the left; the new model folder/file name is on the right.
export const MODEL_IDS = Object.freeze({
  riders: {
    A: 'rider-a-slate',
    B: 'rider-b-flannel',
    C: 'rider-c-hoodie',
    D: 'rider-d-workwear',
    E: 'rider-e-summer',
  },
  // Player rides, keyed by the game's vehicle type (PLAYER_VEH_FILES).
  playerVehicles: {
    skate: 'skateboard',
    bike: 'bicycle',
    car: 'sedan',
    pickup: 'pickup',
    suv: 'suv',
    police: 'police-cruiser',
    taxi: 'taxi',
    farm: 'farm-pickup',
    trail: 'trail-suv',
    longboard: 'longboard',
    ebike: 'ebike',
    atv: 'atv',
  },
  // Parked / traffic cars, keyed by the old Kenney template name.
  parkedCars: {
    sedan: 'sedan',
    truck: 'pickup',
    suv: 'suv',
    luxury: 'suv',
  },
  hollow: 'hollow-swarm',
  baseHouse: 'base-house',
  loot: {
    crate: 'loot-crate',
    fridge: 'loot-fridge',
    toolbox: 'loot-toolbox',
    duffel: 'loot-duffel',
    fuelcan: 'loot-fuelcan',
  },
  base: {
    campfire: 'base-campfire',
    bedroll: 'base-bedroll',
    stash: 'base-stash',
    fence: 'base-fence',
    gate: 'base-gate',
    workbench: 'base-workbench',
    water_collector: 'base-water-collector',
    garden_plot: 'base-garden-plot',
  },
  // Entrance pieces, keyed by the id passed to createEntrance({ models }).
  entrance: {
    sign: 'prop-town-sign',
    barricade: 'prop-quarantine-barricade',
    burnedCar: 'prop-burned-car',
    bridge: 'prop-bridge-out-board',
  },
  // The six rider clips every new rider GLB should carry.
  riderClips: [
    'Bail', 'BikePedal', 'CarDrive', 'EmoteWave', 'Idle', 'IdleLook',
    'Point', 'SkateGlide', 'SkateOllie', 'SkatePush', 'Victory', 'Walk',
  ],
});

const SAFE_ID = /^[a-z0-9][a-z0-9-]*$/;

export function modelPath(id, baseUrl = 'models/') {
  const base = baseUrl.endsWith('/') ? baseUrl : baseUrl + '/';
  return base + encodeURIComponent(id) + '/' + encodeURIComponent(id) + '.glb';
}

function manifestPath(baseUrl) {
  return (baseUrl.endsWith('/') ? baseUrl : baseUrl + '/') + 'manifest.json';
}

function cleanIds(list) {
  const out = [];
  for (const entry of Array.isArray(list) ? list : []) {
    const id = typeof entry === 'string' ? entry : (entry && entry.id);
    if (typeof id === 'string' && SAFE_ID.test(id)) out.push(id);
  }
  return out;
}

/**
 * Create one pack. The default loader is a plain GLTFLoader (plain GLB only:
 * Draco and meshopt-compressed models are not supported for new assets).
 */
export function createModelPack(options = {}) {
  const baseUrl = options.baseUrl || 'models/';
  const loader = options.loader || new GLTFLoader();
  const fetchFn = options.fetch || (typeof fetch === 'function' ? fetch.bind(globalThis) : null);

  const loaded = new Map();       // id -> { gltf, scene }
  const failed = new Map();       // id -> error message
  const absent = new Set();       // id -> not in manifest
  const pending = new Map();      // id -> Promise
  const warnings = new Map();     // id -> [text]
  let manifestPromise = null;
  let manifestSet = null;         // Set when a manifest was read; null = probe
  let manifestState = 'pending';  // pending | loaded | missing | unavailable

  function readManifest() {
    if (manifestPromise) return manifestPromise;
    manifestPromise = (async () => {
      if (!fetchFn) { manifestState = 'unavailable'; return null; }
      try {
        const res = await fetchFn(manifestPath(baseUrl), { cache: 'no-store' });
        if (!res || !res.ok) { manifestState = 'missing'; return null; }
        const data = await res.json();
        const list = Array.isArray(data) ? data : (data && data.models);
        manifestSet = new Set(cleanIds(list));
        manifestState = 'loaded';
        return manifestSet;
      } catch (err) {
        manifestState = 'unavailable';
        return null;
      }
    })();
    return manifestPromise;
  }

  async function isListed(id) {
    const set = await readManifest();
    if (set) return set.has(id);
    // No manifest: try the direct path, so a dropped-in folder still works.
    return SAFE_ID.test(id);
  }

  function load(id) {
    id = String(id || '');
    if (loaded.has(id)) return Promise.resolve(loaded.get(id).gltf);
    if (failed.has(id) || absent.has(id) || !SAFE_ID.test(id)) return Promise.resolve(null);
    if (pending.has(id)) return pending.get(id);
    const job = (async () => {
      try {
        if (!(await isListed(id))) { absent.add(id); return null; }
        const gltf = await loader.loadAsync(modelPath(id, baseUrl));
        if (!gltf || !gltf.scene) throw new Error('GLB has no scene');
        gltf.scene.userData.rswModelId = id;
        gltf.scene.userData.rswNewModel = true;
        loaded.set(id, { gltf, scene: gltf.scene });
        return gltf;
      } catch (err) {
        failed.set(id, (err && err.message) ? String(err.message) : 'load failed');
        return null;
      } finally {
        pending.delete(id);
      }
    })();
    pending.set(id, job);
    return job;
  }

  // Load a list in parallel and wait for all of them. Never rejects.
  async function ensure(ids) {
    const unique = [...new Set((Array.isArray(ids) ? ids : []).filter(id => SAFE_ID.test(id)))];
    await readManifest();
    await Promise.all(unique.map(id => load(id)));
    return unique.filter(id => loaded.has(id));
  }

  // Already-loaded template scene (shared; clone it before changing it).
  function peek(id) {
    const hit = loaded.get(id);
    return hit ? hit.scene : null;
  }

  function has(id) { return loaded.has(id); }

  function warn(id, text) {
    if (!id || !text) return;
    if (!warnings.has(id)) warnings.set(id, []);
    const list = warnings.get(id);
    if (!list.includes(text)) list.push(text);
  }

  function report() {
    return {
      manifest: manifestState,
      listed: manifestSet ? [...manifestSet] : null,
      loaded: [...loaded.keys()],
      absent: [...absent],
      failed: [...failed.entries()].map(([id, error]) => ({ id, error })),
      warnings: [...warnings.entries()].map(([id, list]) => ({ id, warnings: list })),
    };
  }

  return { baseUrl, load, ensure, peek, has, warn, report, readManifest };
}

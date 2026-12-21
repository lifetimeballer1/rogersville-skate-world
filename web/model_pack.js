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

// The caller passes the GLTFLoader class (web/game.js imports it from the
// three addons). Keeping it out of this file lets the pure id/slot table and
// soft-fail loader run under plain Node tests without a browser import map.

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
    van: 'suv',
    hatch: 'sedan',
  },
  hollow: 'hollow-swarm',
  baseHouse: 'base-house',
  // Ride item models (distinct from the weapon-skateboard pickup).
  items: {
    skateboard: 'skateboard',
  },
  // Night raid raiders: A (bat / mask), B (flashlight / pack), C (rifle).
  raiderNight: 'raider-night',
  raiders: {
    night: 'raider-night',
    nightB: 'raider-night-b',
    nightC: 'raider-night-c',
  },
  // Game Bible story cast. Never part of the phone boot gate; loaded lazily.
  storyNpcs: {
    nathan: 'npc-nathan',
    della: 'npc-della',
    mayDoss: 'npc-may-doss',
    curtisHale: 'npc-curtis-hale',
    leonWard: 'npc-leon-ward',
    hunter: 'npc-hunter',
    sam: 'npc-sam',
    redHollis: 'npc-red-hollis',
    shepherd: 'npc-shepherd',
    tollman: 'npc-tollman',
    vernonPike: 'npc-vernon-pike',
  },
  // Wave 5 v2 Ink-and-Watercolor nature set (lazy post-boot instanced swap).
  nature: {
    oak: 'nature-oak-tree',
    gnarlOak: 'nature-gnarl-oak',
    pine: 'nature-pine-tree',
    clusterPine: 'nature-cluster-pine',
    bush: 'nature-bush-cluster',
    rock: 'nature-rock-boulder',
    stumpLog: 'nature-stump-log',
  },
  earlyStoryNpcs: [
    'npc-nathan', 'npc-della', 'npc-may-doss', 'npc-curtis-hale',
    'npc-leon-ward', 'npc-hunter',
  ],
  lateStoryNpcs: [
    'npc-sam', 'npc-red-hollis', 'npc-shepherd', 'npc-tollman', 'npc-vernon-pike',
  ],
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
    door: 'base-door',
    workbench: 'base-workbench',
    water_collector: 'base-water-collector',
    garden_plot: 'base-garden-plot',
    beacon: 'base-beacon',
    board_rack: 'base-board-rack',
    barricade: 'base-barricade',
  },
  // Street infrastructure (Wave 6, v2 Bob + Blender Ink-and-Watercolor).
  // Lazy-loaded after boot; never added to the phone boot gate.
  road: {
    utilityPole: 'road-utility-pole',
    streetlight: 'road-streetlight',
    guardrail: 'road-guardrail',
    stopSign: 'road-stop-sign',
    speedSign: 'road-speed-sign',
    fireHydrant: 'road-fire-hydrant',
    mailbox: 'road-mailbox',
    skateLedge: 'road-skate-ledge',
  },
  // Handheld melee weapons and tools (pickup / held models).
  weapons: {
    skateboard: 'weapon-skateboard',
    crowbar: 'weapon-crowbar',
    hammer_claw: 'weapon-hammer-claw',
    hatchet: 'weapon-hatchet',
    kitchen_knife: 'weapon-kitchen-knife',
    bat: 'weapon-bat',
    rifle: 'weapon-rifle',
  },
  // Ink-and-watercolor firearms. Lazy-loaded on demand; never in the phone boot gate.
  firearms: {
    pistol: 'gun-pistol',
    shotgun: 'gun-shotgun',
    rifle: 'gun-rifle',
  },
  tools: {
    wrench_adjustable: 'tool-wrench-adjustable',
    flashlight: 'tool-flashlight',
    multi_tool: 'tool-multi-tool',
    duct_tape: 'tool-duct-tape',
    rope_coiled: 'tool-rope-coiled',
  },
  // Night raid / yard scene props.
  nightProps: {
    floodlight: 'prop-floodlight',
    sandbag_stack: 'prop-sandbag-stack',
    wood_crate: 'prop-wood-crate',
    steel_drum: 'prop-steel-drum',
    tarped_crate: 'prop-tarped-crate',
    board_stack: 'prop-board-stack',
    planter_box: 'prop-planter-box',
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

// Material-only tier variant: models/<id>/<id>-t<N>.glb (tier 2+).
export function modelVariantPath(id, tier, baseUrl = 'models/') {
  const base = baseUrl.endsWith('/') ? baseUrl : baseUrl + '/';
  const t = Math.max(2, Math.round(Number(tier) || 2));
  return base + encodeURIComponent(id) + '/' + encodeURIComponent(id) + '-t' + t + '.glb';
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

function cleanVariants(list) {
  const map = new Map();
  for (const entry of Array.isArray(list) ? list : []) {
    if (!entry || typeof entry !== 'object') continue;
    const id = entry.id;
    if (typeof id !== 'string' || !SAFE_ID.test(id)) continue;
    const tiers = new Map();
    for (const v of Array.isArray(entry.variants) ? entry.variants : []) {
      const tier = Math.round(Number(v && v.tier));
      const file = v && typeof v.file === 'string' ? v.file : '';
      if (Number.isFinite(tier) && tier >= 2 && file === `${id}/${id}-t${tier}.glb`) {
        tiers.set(tier, file);
      }
    }
    if (tiers.size) map.set(id, tiers);
  }
  return map;
}

// peek() hands out the template scene, so keep the GLB clips reachable from it
// (three's ObjectLoader does the same) for callers that clone a peeked scene.
function attachClips(gltf) {
  if (gltf && gltf.scene && Array.isArray(gltf.animations) && gltf.animations.length
      && !(gltf.scene.animations && gltf.scene.animations.length)) {
    gltf.scene.animations = gltf.animations;
  }
  return gltf;
}

/**
 * Create one pack. Pass `loader` (an object with loadAsync) or `GLTFLoader`
 * (the class; game.js does this). Plain GLB only: Draco and meshopt are not
 * supported for new assets.
 */
export function createModelPack(options = {}) {
  const baseUrl = options.baseUrl || 'models/';
  const LoaderClass = options.GLTFLoader || null;
  const loader = options.loader || (LoaderClass ? new LoaderClass() : null);
  // Boot-crash guard: cap concurrent GLB fetch+parse jobs. ensure() used to
  // Promise.all every id, so ~60 GLBs parsed at once on phones and the peak
  // heap (raw buffers + decoded textures + geometry, all retained as
  // templates) jetsammed the tab while loading in. Desktop passes no cap.
  const maxConcurrent = Math.max(1, Math.floor(options.maxConcurrent) || Infinity);
  let inFlight = 0, peakInFlight = 0;
  const waiters = [];
  function loadAsyncCapped(url) {
    return new Promise((resolve, reject) => {
      const run = () => {
        inFlight++;
        peakInFlight = Math.max(peakInFlight, inFlight);
        Promise.resolve()
          .then(() => loader.loadAsync(url))
          .then(resolve, reject)
          .finally(() => {
            inFlight--;
            const next = waiters.shift();
            if (next) next();
          });
      };
      if (inFlight < maxConcurrent) run(); else waiters.push(run);
    });
  }
  const fetchFn = options.fetch || (typeof fetch === 'function' ? fetch.bind(globalThis) : null);

  const loaded = new Map();       // id -> { gltf, scene }
  const failed = new Map();       // id -> error message
  const absent = new Set();       // id -> not in manifest
  const pending = new Map();      // id -> Promise
  const directMissed = new Set(); // id -> quiet direct probe miss
  const directPending = new Map(); // id -> Promise (direct probe)
  const warnings = new Map();     // id -> [text]
  let manifestPromise = null;
  let manifestSet = null;         // Set when a manifest was read; null = probe
  let manifestVariants = new Map(); // id -> Map(tier -> file)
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
        manifestVariants = cleanVariants(list);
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

  async function variantListed(id, tier) {
    const set = await readManifest();
    if (set) {
      const tiers = manifestVariants.get(id);
      return !!(tiers && tiers.has(tier));
    }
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
        const gltf = await loadAsyncCapped(modelPath(id, baseUrl));
        if (!gltf || !gltf.scene) throw new Error('GLB has no scene');
        gltf.scene.userData.rswModelId = id;
        gltf.scene.userData.rswNewModel = true;
        attachClips(gltf);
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

  // Load one material-only tier variant (tier 2+). Missing, unlisted or broken
  // variants fail soft: return null and the caller keeps tier 1 or the old asset.
  function loadTier(id, tier) {
    id = String(id || '');
    const t = Math.round(Number(tier) || 1);
    if (!Number.isFinite(t) || t < 1) return Promise.resolve(null);
    if (t === 1) return load(id);
    if (!SAFE_ID.test(id)) return Promise.resolve(null);
    const key = `${id}:t${t}`;
    if (loaded.has(key)) return Promise.resolve(loaded.get(key).gltf);
    if (failed.has(key) || absent.has(key)) return Promise.resolve(null);
    if (pending.has(key)) return pending.get(key);
    const job = (async () => {
      try {
        if (!(await variantListed(id, t))) { absent.add(key); return null; }
        const gltf = await loadAsyncCapped(modelVariantPath(id, t, baseUrl));
        if (!gltf || !gltf.scene) throw new Error('GLB has no scene');
        gltf.scene.userData.rswModelId = `${id}-t${t}`;
        gltf.scene.userData.rswNewModel = true;
        gltf.scene.userData.rswModelTier = t;
        attachClips(gltf);
        loaded.set(key, { gltf, scene: gltf.scene });
        return gltf;
      } catch (err) {
        failed.set(key, (err && err.message) ? String(err.message) : 'load failed');
        return null;
      } finally {
        pending.delete(key);
      }
    })();
    pending.set(key, job);
    return job;
  }

  function peekTier(id, tier) {
    id = String(id || '');
    const t = Math.round(Number(tier) || 1);
    if (t <= 1) return peek(id);
    const hit = loaded.get(`${id}:t${t}`);
    return hit ? hit.scene : null;
  }

  function hasTier(id, tier) {
    id = String(id || '');
    const t = Math.round(Number(tier) || 1);
    if (t <= 1) return has(id);
    return loaded.has(`${id}:t${t}`);
  }

  // Direct drop-in load: try models/<id>/<id>.glb even when the manifest does
  // not list the id yet (a model folder can land before the manifest is
  // regenerated). Misses stay quiet: no failed entry, cached once so the file
  // is requested at most once per boot. A listed-but-broken file keeps its
  // normal failed entry and is not retried here.
  function loadDirect(id) {
    id = String(id || '');
    if (!SAFE_ID.test(id) || !loader) return Promise.resolve(null);
    if (loaded.has(id)) return Promise.resolve(loaded.get(id).gltf);
    if (failed.has(id) || directMissed.has(id)) return Promise.resolve(null);
    if (directPending.has(id)) return directPending.get(id);
    if (pending.has(id)) return pending.get(id);
    const job = (async () => {
      try {
        const gltf = await loadAsyncCapped(modelPath(id, baseUrl));
        if (!gltf || !gltf.scene) throw new Error('GLB has no scene');
        gltf.scene.userData.rswModelId = id;
        gltf.scene.userData.rswNewModel = true;
        attachClips(gltf);
        loaded.set(id, { gltf, scene: gltf.scene });
        absent.delete(id);
        directMissed.delete(id);
        return gltf;
      } catch (err) {
        directMissed.add(id);
        absent.add(id);
        return null;
      } finally {
        directPending.delete(id);
      }
    })();
    directPending.set(id, job);
    return job;
  }

  // Direct drop-in load for a material-only tier variant (<id>-t<N>.glb).
  function loadTierDirect(id, tier) {
    id = String(id || '');
    const t = Math.round(Number(tier) || 1);
    if (!Number.isFinite(t) || t < 1) return Promise.resolve(null);
    if (t === 1) return loadDirect(id);
    if (!SAFE_ID.test(id) || !loader) return Promise.resolve(null);
    const key = `${id}:t${t}`;
    if (loaded.has(key)) return Promise.resolve(loaded.get(key).gltf);
    if (failed.has(key) || directMissed.has(key)) return Promise.resolve(null);
    if (directPending.has(key)) return directPending.get(key);
    if (pending.has(key)) return pending.get(key);
    const job = (async () => {
      try {
        const gltf = await loadAsyncCapped(modelVariantPath(id, t, baseUrl));
        if (!gltf || !gltf.scene) throw new Error('GLB has no scene');
        gltf.scene.userData.rswModelId = `${id}-t${t}`;
        gltf.scene.userData.rswNewModel = true;
        gltf.scene.userData.rswModelTier = t;
        attachClips(gltf);
        loaded.set(key, { gltf, scene: gltf.scene });
        absent.delete(key);
        directMissed.delete(key);
        return gltf;
      } catch (err) {
        directMissed.add(key);
        absent.add(key);
        return null;
      } finally {
        directPending.delete(key);
      }
    })();
    directPending.set(key, job);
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
  // Clips, when the GLB has any, are attached as scene.animations.
  function peek(id) {
    const hit = loaded.get(id);
    return hit ? hit.scene : null;
  }

  // Already-loaded GLTF (scene + animations). Nature/road swap code reads
  // pack.get(id).scene; peek() stays the scene-only accessor used elsewhere.
  function get(id) {
    const hit = loaded.get(id);
    return hit ? hit.gltf : null;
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
      directMissed: [...directMissed],
      warnings: [...warnings.entries()].map(([id, list]) => ({ id, warnings: list })),
      maxConcurrent, peakInFlight, queued: waiters.length,
    };
  }

  return {
    baseUrl, load, loadTier, loadDirect, loadTierDirect, ensure,
    peek, peekTier, get, has, hasTier, warn, report, readManifest,
  };
}

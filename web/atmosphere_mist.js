// Atmosphere S3: fog layers L1-L4 and valley / ground mist.
//
// L1 (valley haze) is the sky dome's horizon band widening with fogAmount
// (visual_atmosphere.js, no new mesh). This module owns L2 (ground fog),
// L3 (town mist band) and L4 (dense storm fog):
//
//   * ONE THREE.InstancedMesh of soft mist cards, ONE ShaderMaterial, ONE
//     draw call. The texture is a procedural 128x64 vertical-gradient mist
//     (white, soft alpha: zero at the top, bottom and both sides, so a card
//     never shows a rectangle edge).
//   * Cards are yaw-only billboards (they turn around the vertical axis to
//     face the camera, never pitch), so a rider never sees one edge-on.
//   * Alpha caps: L2/L3 <= 0.22, L4 <= 0.34. Quality caps: Q0 6, Q1 12,
//     Q2 24 cards.
//   * Placement (deterministic PRNG): low over fields and the road ahead,
//     seated on the game ground sampler. Never closer than 8 m to the player,
//     never on the road lane within 8 m ahead (the 6 m rule plus 2 m margin),
//     never inside a building footprint (game callback). The set of spots
//     wakes around the player every 25 m, never per frame.
//   * No card draws inside 3 m of the camera: alpha is 0 there and ramps to
//     full over 3..8 m, then fades out at the layer's far edge, so a ride
//     never flashes grey.
//
// Per variant (layers come from atmosphere_variants.js `layers`, L1 is dome):
//   clearDawn, goldenDusk  L1 only            -> no cards
//   mistyMorning           L2 + L3, 6/12/24   -> low sheet near + mid band
//   gathering              L2, light 2/4/6
//   storm                  L2 + L4, 6/12/24   -> denser cards, alpha <= 0.34
//   moonlitNight           L2 patches 3/4/5   -> small low patches
//
// The existing water mist in ambient_air.js is kept and not duplicated: those
// cards hug real creek/river/pond records; these cards sit on fields and road.
//
// THREE is injected (same pattern as ambient_air.js) so the pool runs under
// node tests. No allocation in update(): fixed typed arrays and reused objects.

import { VARIANTS } from './atmosphere_variants.js';

export const MIST_TEX_W = 128;
export const MIST_TEX_H = 64;
export const MIST_MAX = 24;
export const MIST_CAPS = Object.freeze([6, 12, 24]);
export const MIST_ALPHA_CAP = Object.freeze({ L2: 0.22, L3: 0.22, L4: 0.34 });
export const MIST_FADE_NEAR_M = 3.0;    // no card draws inside 3 m of the camera
export const MIST_FADE_FULL_M = 8.0;    // alpha ramps 0 at 3 m -> full at 8 m
export const MIST_MIN_DIST_M = 8.0;     // no card closer than this to the player
export const MIST_ROAD_LANE_M = 4.0;    // within this of the centreline = on the lane
export const MIST_ROAD_AHEAD_M = 8.0;   // lane cards ahead closer than this are rejected (6 m rule + 2 m)
export const MIST_WAKE_M = 25.0;        // rebuild spots after the player moves this far
export const MIST_FOG_FAR_CAP = Object.freeze({ mistyMorning: 220, storm: 250 });

// Per-variant card recipe. `mix` splits the card count over the layers in
// VARIANTS[id].layers (only L2/L3/L4 can carry cards). `far` is the layer's
// fade-out radius; `size` is [wMin, wMax, hMin, hMax] in metres.
const RECIPE = Object.freeze({
  clearDawn: null,
  goldenDusk: null,
  mistyMorning: Object.freeze({
    layers: Object.freeze(['L2', 'L3']),
    mix: Object.freeze([['L2', 0.40], ['L3', 0.60]]),
    near: 8, far: 140, counts: null, tint: Object.freeze([0xf2ead8, 0.62]),
    size: Object.freeze({ L2: [12, 22, 2.2, 3.6], L3: [18, 34, 3.0, 6.0] }),
    alpha: Object.freeze({ L2: [0.16, 0.22], L3: [0.12, 0.22] }),
    // S3 fix: a near band across the full road width at 8-20 m, low and wide,
    // at the alpha cap, so the lane and centre line fade into the mist.
    lane: Object.freeze({
      L2: Object.freeze({ n: 4, aheadMin: 8.6, aheadMax: 20.4, lat: 2.6, wMin: 24, wMax: 31, hMin: 1.9, hMax: 2.9, aMin: 0.19, aMax: 0.22 }),
      L3: Object.freeze({ share: 0.6, aheadMin: 40, aheadMax: 140, lat: 24, wMin: 20, wMax: 34, hMin: 2.6, hMax: 5.0, aMin: 0.12, aMax: 0.22 }),
    }),
  }),
  gathering: Object.freeze({
    layers: Object.freeze(['L2']),
    mix: Object.freeze([['L2', 1]]),
    near: 10, far: 45, counts: Object.freeze([2, 4, 6]), tint: Object.freeze([0xe8dcc4, 0.35]),
    size: Object.freeze({ L2: [9, 16, 1.6, 2.8] }),
    alpha: Object.freeze({ L2: [0.08, 0.16] }),
  }),
  storm: Object.freeze({
    layers: Object.freeze(['L2', 'L4']),
    mix: Object.freeze([['L2', 0.35], ['L4', 0.65]]),
    near: 10, far: 90, counts: null, tint: Object.freeze([0xc2cace, 0.50]),
    size: Object.freeze({ L2: [10, 20, 2.0, 3.6], L4: [14, 28, 2.8, 5.0] }),
    alpha: Object.freeze({ L2: [0.16, 0.22], L4: [0.22, 0.34] }),
    // S3 fix: storm cards spread across the lane and the low ground, not only
    // the right verge: L2 covers the lane ahead, 70 % of L4 follows the road.
    lane: Object.freeze({
      L2: Object.freeze({ n: 99, aheadMin: 9, aheadMax: 30, lat: 2.8, wMin: 22, wMax: 32, hMin: 2.0, hMax: 3.0, aMin: 0.18, aMax: 0.22 }),
      L4: Object.freeze({ share: 0.7, aheadMin: 10, aheadMax: 60, lat: 6, wMin: 20, wMax: 34, hMin: 2.4, hMax: 4.4, aMin: 0.24, aMax: 0.34 }),
    }),
  }),
  moonlitNight: Object.freeze({
    layers: Object.freeze(['L2']),
    mix: Object.freeze([['L2', 1]]),
    // S7 P1: sage lifted to a pale night sage and mixed 86% so the low
    // patches read as a pale sheet against the dark road at alpha <= 0.22.
    near: 10, far: 55, counts: Object.freeze([3, 4, 5]), tint: Object.freeze([0xa9b8a6, 0.86]),
    size: Object.freeze({ L2: [8, 14, 1.6, 2.2] }),
    alpha: Object.freeze({ L2: [0.18, 0.22] }),
    // S7: two of the low patches sit on the road approach lane as one low
    // sheet (same pool, same count 3/4/5, alpha stays inside the L2 cap 0.22).
    lane: Object.freeze({
      // S7 P1: lane sheet pulled nearer the camera (11-20 m) and fed the top
      // of the L2 alpha range so it lands in frame on the road approach.
      L2: Object.freeze({ n: 2, aheadMin: 11, aheadMax: 20, lat: 1.8, wMin: 10, wMax: 13.5, hMin: 1.8, hMax: 2.2, aMin: 0.20, aMax: 0.22 }),
    }),
  }),
});

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, Number.isFinite(v) ? v : lo));
const clamp01 = (v) => clamp(v, 0, 1);
const smooth = (a, b, v) => { const t = clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); };

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// The fog-far cap the mist layers ask for (Misty Morning ~200 m far town,
// Storm ~250 m): only ever lowers scene.fog.far, never raises it.
export function mistFogFarCap(variantId) {
  return MIST_FOG_FAR_CAP[variantId] || null;
}

// Which layers this variant carries as cards (L1 lives in the dome).
export function mistVariantLayers(variantId) {
  const v = VARIANTS[variantId];
  if (!v || !v.layers) return [];
  return v.layers.filter((l) => l === 'L2' || l === 'L3' || l === 'L4');
}

// Plan for one variant at one quality tier. Writes into `out` (no allocation
// in the frame loop). Returns:
//   { id, quality, cap, layers[], count, alphaMax, far, fogFarCap, gain }
export function mistPlan(variantId, quality, out = {}) {
  const id = RECIPE[variantId] ? variantId : null;
  const q = Math.max(0, Math.min(2, Math.round(Number(quality) || 0)));
  const cap = MIST_CAPS[q];
  const r = id ? RECIPE[id] : null;
  out.id = id || 'none';
  out.quality = q;
  out.cap = cap;
  out.layers = r ? r.layers.slice() : [];
  out.fogFarCap = mistFogFarCap(out.id);
  out.count = 0;
  out.alphaMax = 0;
  out.far = r ? r.far : 0;
  out.near = r ? r.near : 0;
  out.gain = 0;
  if (!r) return out;
  // Layers the variant table declares (L1 is not a card layer).
  const declared = mistVariantLayers(out.id);
  out.layers = out.layers.filter((l) => declared.includes(l));
  const base = r.counts ? r.counts[q] : cap;
  out.count = Math.max(0, Math.min(cap, MIST_MAX, base));
  if (out.count === 0 || out.layers.length === 0) { out.count = 0; return out; }
  let aMax = 0;
  for (const l of out.layers) aMax = Math.max(aMax, Math.min(MIST_ALPHA_CAP[l], r.alpha[l][1]));
  out.alphaMax = aMax;
  return out;
}

// Procedural 128x64 mist card: white, alpha is a soft vertical gradient
// (zero at the top and bottom edges) times a soft horizontal falloff (zero at
// both side edges). Returns RGBA bytes; the pool wraps it in a canvas texture
// (or a DataTexture where there is no DOM).
export function mistTextureData(w = MIST_TEX_W, h = MIST_TEX_H) {
  const data = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++) {
    const t = y / (h - 1);
    // denser in the lower-middle, thin at the top and gone at the very bottom
    const vy = smooth(0.0, 0.60, t) * (1 - smooth(0.68, 1.0, t));
    for (let x = 0; x < w; x++) {
      const u = x / (w - 1);
      const hx = smooth(0.0, 0.24, u) * (1 - smooth(0.76, 1.0, u));
      const a = clamp01(vy * hx);
      const i = (y * w + x) * 4;
      data[i] = 255; data[i + 1] = 255; data[i + 2] = 255;
      data[i + 3] = Math.round(a * 255);
    }
  }
  return data;
}

// Deterministic spot builder. `ctx`:
//   { seed, wake, cx, cz, fwdX, fwdZ, ground(x, mapY), roadDist(x, mapY, maxR),
//     blocked(x, mapY) }
// Writes up to plan.count cards into out.cards (plain objects, reused).
export function mistSpots(plan, ctx, out = []) {
  const r = plan && RECIPE[plan.id];
  out.length = 0;
  if (!r || plan.count <= 0) return out;
  const ground = typeof ctx.ground === 'function' ? ctx.ground : () => 0;
  const roadDist = typeof ctx.roadDist === 'function' ? ctx.roadDist : () => Infinity;
  const blocked = typeof ctx.blocked === 'function' ? ctx.blocked : () => false;
  const rng = mulberry32((ctx.seed | 0) * 7919 + (ctx.wake | 0) * 104729 + 17);
  // Layer assignment in a fixed shuffled order so both layers get cards.
  const layerOf = [];
  for (const [l, share] of r.mix) {
    const n = Math.round(plan.count * share);
    for (let k = 0; k < n; k++) layerOf.push(l);
  }
  while (layerOf.length < plan.count) layerOf.push(r.mix[0][0]);
  layerOf.length = plan.count;
  const fwdLen = Math.hypot(ctx.fwdX || 0, ctx.fwdZ || 0) || 1;
  const fx = (ctx.fwdX || 0) / fwdLen, fz = (ctx.fwdZ || 0) / fwdLen;
  const px = -fz, pz = fx; // left of the camera forward
  // how many cards of each layer follow the road lane ahead
  const laneSpec = r.lane || {};
  const totals = {};
  for (const l of layerOf) totals[l] = (totals[l] || 0) + 1;
  const laneTotal = {};
  for (const l of Object.keys(totals)) {
    const sp = laneSpec[l];
    laneTotal[l] = sp ? (sp.n !== undefined ? Math.min(totals[l], sp.n) : Math.round(totals[l] * (sp.share || 0))) : 0;
  }
  const seen = {};
  for (let i = 0; i < plan.count; i++) {
    const layer = layerOf[i];
    const sp = laneSpec[layer];
    const laneCard = !!sp && (seen[layer] || 0) < laneTotal[layer];
    seen[layer] = (seen[layer] || 0) + 1;
    const [wMin, wMax, hMin, hMax] = laneCard ? [sp.wMin, sp.wMax, sp.hMin, sp.hMax] : r.size[layer];
    const [aMin, aMax] = laneCard ? [sp.aMin, sp.aMax] : r.alpha[layer];
    let spot = null;
    for (let attempt = 0; attempt < 140 && !spot; attempt++) {
      let x, z, dist, ahead;
      if (laneCard) {
        // along the road ahead of the camera: a band across the lane (small
        // lateral offset) or a low sheet following the road into the fields
        ahead = sp.aheadMin + rng() * (sp.aheadMax - sp.aheadMin);
        const lat = (rng() * 2 - 1) * sp.lat;
        x = ctx.cx + fx * ahead + px * lat;
        z = ctx.cz + fz * ahead + pz * lat;
        dist = Math.hypot(x - ctx.cx, z - ctx.cz);
      } else {
        // distance ring: L2 near 8..30 m, L3 40..140 m, L4 10..90 m
        let az;
        if (layer === 'L3') dist = 40 + rng() * 100;
        else if (layer === 'L4') dist = 10 + rng() * 78;
        else dist = r.near + rng() * 22;
        az = rng() * Math.PI * 2;
        x = ctx.cx + Math.cos(az) * dist;
        z = ctx.cz + Math.sin(az) * dist;
      }
      const mapY = -z;
      ahead = (x - ctx.cx) * fx + (z - ctx.cz) * fz;
      if (dist < MIST_MIN_DIST_M) continue;
      const rd = roadDist(x, mapY, 140);
      // never on the driving line closer than 6 m ahead (8 m with margin)
      if (rd < MIST_ROAD_LANE_M && ahead > 0 && ahead < MIST_ROAD_AHEAD_M) continue;
      // low over fields (beyond the lane) or over the road ahead; no roofs:
      if (rd > 140) continue; // only near the road corridor / fields beside it
      if (blocked(x, mapY)) continue; // no card inside a building footprint
      const gy = ground(x, mapY);
      const w = wMin + rng() * (wMax - wMin);
      const h = hMin + rng() * (hMax - hMin);
      spot = {
        layer, x, z, y: gy + h * 0.5 - 0.25,
        w, h, alpha: aMin + rng() * (aMax - aMin),
        phase: rng() * Math.PI * 2, sway: 0.5 + rng() * 1.1, speed: 0.12 + rng() * 0.2,
        dist,
      };
    }
    if (spot) out.push(spot);
  }
  return out;
}

// ---------------------------------------------------------------- pool ----
export function createAtmosphereMist({ THREE, scene, ground, roadDist, blocked, seed = 1, texture = null } = {}) {
  if (!THREE) throw new Error('createAtmosphereMist needs THREE');
  if (!scene) throw new Error('createAtmosphereMist needs a scene');

  const w = MIST_TEX_W, h = MIST_TEX_H;
  const pixels = mistTextureData(w, h);
  let map = texture;
  if (!map) {
    if (typeof document !== 'undefined' && document.createElement) {
      const cv = document.createElement('canvas');
      cv.width = w; cv.height = h;
      const g = cv.getContext('2d');
      const img = g.createImageData(w, h);
      img.data.set(pixels);
      g.putImageData(img, 0, 0);
      map = new THREE.CanvasTexture(cv);
    } else {
      map = new THREE.DataTexture(pixels, w, h, THREE.RGBAFormat);
      map.needsUpdate = true;
    }
    map.minFilter = THREE.LinearFilter;
    map.magFilter = THREE.LinearFilter;
    map.generateMipmaps = false;
    map.colorSpace = THREE.SRGBColorSpace;
  }

  const geo = new THREE.PlaneGeometry(1, 1);
  const iAlpha = new THREE.InstancedBufferAttribute(new Float32Array(MIST_MAX), 1);
  iAlpha.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('iAlpha', iAlpha);
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uMap: { value: map },
      uColor: { value: new THREE.Color(0xc9ccc4) },
    },
    transparent: true,
    depthWrite: false,
    depthTest: true,
    fog: false,
    side: THREE.DoubleSide,
    toneMapped: true,
    vertexShader: `
      attribute float iAlpha;
      varying vec2 vUv;
      varying float vAlpha;
      void main() {
        vUv = uv;
        vAlpha = iAlpha;
        vec4 mv = modelViewMatrix * instanceMatrix * vec4(position, 1.0);
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: `
      uniform sampler2D uMap;
      uniform vec3 uColor;
      varying vec2 vUv;
      varying float vAlpha;
      void main() {
        float a = texture2D(uMap, vUv).a * vAlpha;
        if (a < 0.004) discard;
        gl_FragColor = vec4(uColor, a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });
  const mesh = new THREE.InstancedMesh(geo, mat, MIST_MAX);
  mesh.name = 'atmosphere-mist-pool';
  mesh.frustumCulled = false;
  mesh.renderOrder = -15;
  mesh.count = 0;
  mesh.visible = false;
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  scene.add(mesh);

  const _m = new THREE.Matrix4();
  const _p = new THREE.Vector3();
  const _q = new THREE.Quaternion();
  const _s = new THREE.Vector3();
  const _yAxis = new THREE.Vector3(0, 1, 0);
  const _tint = new THREE.Color(0xf2ead8);
  const _mix = new THREE.Color(0xc9ccc4);
  const plan = {};
  const cards = [];
  const wakePos = { x: NaN, z: NaN };
  let wakeIndex = 0;
  let quality = 2;
  let variantNow = 'none';
  let planKey = '';
  let time = 0;
  let camX = 0, camZ = 0, fwdX = 0, fwdZ = -1;
  let fogColorHash = '';
  let activeLayers = [];
  let drawn = 0;
  let countTarget = 0;

  function rebuild() {
    mistSpots(plan, {
      seed, wake: wakeIndex, cx: camX, cz: camZ, fwdX, fwdZ,
      ground: (x, mapY) => (typeof ground === 'function' ? ground(x, mapY) : 0),
      roadDist: (x, mapY, r) => (typeof roadDist === 'function' ? roadDist(x, mapY, r) : Infinity),
      blocked: (x, mapY) => (typeof blocked === 'function' ? blocked(x, mapY) : false),
    }, cards);
    wakePos.x = camX; wakePos.z = camZ;
    const set = {};
    for (const c of cards) set[c.layer] = true;
    activeLayers = plan.layers.filter((l) => set[l]);
  }

  // env: { camera (THREE camera), variant, quality, fogColor (THREE.Color), time }
  function update(dt, env = {}) {
    const cam = env.camera;
    if (cam && cam.position) { camX = cam.position.x; camZ = cam.position.z; }
    // forward (x,z) in three frame: the camera look direction, flattened
    if (cam && typeof cam.getWorldDirection === 'function') {
      const d = cam.getWorldDirection(_p);
      const len = Math.hypot(d.x, d.z);
      fwdX = len > 1e-4 ? d.x / len : 0;
      fwdZ = len > 1e-4 ? d.z / len : -1;
    }
    if (Number.isFinite(env.time)) time = env.time; else time += dt || 0;
    const q = Math.max(0, Math.min(2, Math.round(Number(env.quality)) || 0));
    const v = RECIPE[env.variant] ? env.variant : 'none';
    const key = v + '|' + q;
    if (key !== planKey) {
      planKey = key;
      variantNow = v;
      quality = q;
      mistPlan(v, q, plan);
      countTarget = plan.count;
      wakePos.x = NaN; // force a rebuild on the next line
    }
    if (env.fogColor && env.fogColor.isColor) {
      // cards take the live fog colour, lifted toward the recipe's mist tint
      // (pale cream for ground fog, lighter grey for storm, sage for night) so
      // a sheet reads against the fogged ground behind it.
      const r0 = RECIPE[v];
      _mix.copy(env.fogColor);
      if (r0 && r0.tint) _mix.lerp(_tint.setHex(r0.tint[0]), r0.tint[1]);
      const u = mat.uniforms.uColor.value;
      if (u.r !== _mix.r || u.g !== _mix.g || u.b !== _mix.b) u.copy(_mix);
      fogColorHash = '#' + u.getHexString();
    }
    if (plan.count > 0) {
      const moved = Math.hypot(camX - wakePos.x, camZ - wakePos.z);
      if (!(moved <= MIST_WAKE_M)) { wakeIndex += 1; rebuild(); }
    } else if (cards.length) {
      cards.length = 0; activeLayers = [];
    }
    let n = 0;
    const far = plan.far || 0;
    const r = RECIPE[plan.id];
    for (let i = 0; i < cards.length && n < MIST_MAX; i++) {
      const c = cards[i];
      const sx = Math.sin(time * c.speed + c.phase) * c.sway;
      const x = c.x + sx, z = c.z + Math.cos(time * c.speed * 0.7 + c.phase) * c.sway * 0.4;
      const dx = x - camX, dz = z - camZ;
      const d = Math.hypot(dx, dz);
      const near = d <= MIST_FADE_NEAR_M ? 0 : smooth(MIST_FADE_NEAR_M, MIST_FADE_FULL_M, d); // 0 inside 3 m, full at 8 m
      const f = far > 0 ? 1 - smooth(far * 0.78, far, d) : 1;
      const a = c.alpha * near * f;
      if (a < 0.008) continue;
      _p.set(x, c.y, z);
      _q.setFromAxisAngle(_yAxis, Math.atan2(camX - x, camZ - z)); // yaw only
      _s.set(c.w, c.h, 1);
      _m.compose(_p, _q, _s);
      mesh.setMatrixAt(n, _m);
      iAlpha.setX(n, a);
      n += 1;
    }
    // no extra cards left over from a previous (larger) plan
    drawn = n;
    mesh.count = n;
    mesh.visible = n > 0;
    if (n > 0) {
      mesh.instanceMatrix.needsUpdate = true;
      iAlpha.needsUpdate = true;
    }
    if (!r) activeLayers = [];
  }

  function setQuality(q) {
    const nq = Math.max(0, Math.min(2, Math.round(Number(q)) || 0));
    if (nq !== quality) { quality = nq; planKey = ''; } // replan on the next update
  }

  function debug() {
    return {
      variant: variantNow,
      quality,
      layers: plan.layers ? plan.layers.slice() : [],
      activeLayers: activeLayers.slice(),
      count: drawn,
      target: countTarget,
      cap: MIST_CAPS[quality],
      max: MIST_MAX,
      alphaMax: plan.alphaMax || 0,
      far: plan.far || 0,
      fogFarCap: plan.fogFarCap || null,
      quads: drawn,
      cards: cards.length,
      wake: wakeIndex,
      color: fogColorHash,
      texture: [MIST_TEX_W, MIST_TEX_H],
    };
  }

  function dispose() {
    scene.remove(mesh);
    geo.dispose();
    mat.dispose();
    if (map && map.dispose) map.dispose();
  }

  return { mesh, update, setQuality, debug, dispose };
}

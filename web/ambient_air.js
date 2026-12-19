// Ambient air for Rogersville: After the Quiet — slice 3 of the VFX plan.
//
// One instanced billboard pool, one draw call, hard cap 250 live cards.
// The air is never still and never full: exactly one layer reads at a time
// by phase and weather —
//   day    light ash + dust motes (Tension, 2026-12-17: ash stays LIGHT,
//          visibility very good — sparse, small, low alpha, never a storm)
//   wind   drifting leaves/paper, count from weather windBoost
//   night  moths around lit lamps only, fireflies, a trace of ash
//   water  ground-mist cards hugging REAL creek/river/pond geometry only,
//          anchored on the mapped centrelines/shorelines in town.json
//          water records (same rule as water placement: no decorative
//          mist ponds — no water records, no mist, ever)
//
// Phone budget: quality caps 60 / 150 / 250 for Q0/Q1/Q2. Phones start at
// Q0 in game.js, so Q0 keeps the light ash and a few mist cards and sheds
// fireflies/moths/leaves first; the governor calls setQuality() on this
// module before anything else (ambient air is first to shed, by design).
// No allocation in update(): fixed typed-array pool, reused budget/env
// scalars, attribute buffers written in place. Mist anchors refresh only
// when the player has moved >25 m since the last refresh, never per frame.
//
// THREE is injected (same pattern as base_house_site.js) so the pure math
// and the pool run under node tests without an import map.
//
// Coordinator wiring (game.js, not this slice):
//   import { createAmbientAir } from './ambient_air.js';
//   const air = createAmbientAir({ THREE, scene,
//     ground: (x, mapY) => groundHeight(x, mapY),   // game sampler
//     waterRecords: town.water,                      // real records
//     quality: visualQualityLevel() });
//   air.setLamps(litLampPositions); // [{x,y,z,lit}] world, mostly dead
//   // per frame, env object reused by the caller:
//   air.update(dt, { player: riderWorldPos,        // {x,y,z} three frame
//     progress: dayProgress,                       // 0 dawn .. 1 night
//     weather: weatherState,                       // weather_systems state
//     dread, windAngle, shelter });                // shelter 0..1 indoors
//   // governor, FIRST rung: air.setQuality(q)

import { normalizeWaterRecords, resolveWaterStyle } from './water_geometry.js';

export const AMBIENT_AIR_MAX = 250;
export const AMBIENT_QUALITY_CAPS = [60, 150, 250];
export const AMBIENT_KINDS = ['ash', 'dust', 'leaf', 'moth', 'firefly', 'mist'];

const KIND_ID = { ash: 0, dust: 1, leaf: 2, moth: 3, firefly: 4, mist: 5 };
const MAX_ANCHORS = 64;
const MAX_LAMPS = 32;
const BOX = 46;          // ash/dust/leaf wrap box around the player, metres
const MIST_RANGE = 170;  // mist anchors considered within this of player

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, Number.isFinite(v) ? v : lo));
const clamp01 = v => clamp(v, 0, 1);
const smooth = (a, b, v) => { const t = clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); };

function mulberry32(seed) {
  let a = seed >>> 0;
  return function random() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Phase weights from day progress (0 dawn, .25 noon, .5 golden, .75 dusk,
// 1 night — daynight.js) or a preset/phase name. Writes into `out`.
export function phaseWeights(progressOrName, out = {}) {
  let p;
  if (typeof progressOrName === 'string') {
    const n = progressOrName.toLowerCase();
    p = n === 'dawn' ? 0 : n === 'noon' || n === 'morning' ? 0.25
      : n === 'golden' ? 0.5 : n === 'dusk' ? 0.75 : n === 'night' ? 1 : 0.25;
  } else {
    p = clamp01(progressOrName === undefined ? 0.25 : progressOrName);
  }
  out.progress = p;
  out.night = smooth(0.68, 0.92, p);
  out.dusk = Math.max(0, 1 - Math.abs(p - 0.75) / 0.17) * (1 - out.night);
  out.dawn = Math.max(0, 1 - p / 0.16);
  out.day = clamp01(1 - out.night - out.dusk * 0.7);
  return out;
}

// Pure count budget. env: { quality, progress|phase, windBoost, rainRate,
// weatherKind, dread, mistAvailability (0..1, from real water proximity),
// litLamps (count near player), fireflyHabitat (0..1), shelter (0..1) }.
// Guarantees: integers, sum <= AMBIENT_QUALITY_CAPS[quality] <= 250,
// moths only with lit lamps, mist only with sourced-water availability.
export function ambientBudget(env = {}, out = {}) {
  const quality = Math.round(clamp(env.quality === undefined ? 1 : env.quality, 0, 2));
  const cap = AMBIENT_QUALITY_CAPS[quality];
  const w = phaseWeights(env.progress !== undefined ? env.progress : env.phase, _pw);
  const wind = clamp01(env.windBoost);
  const rain = clamp01(env.rainRate);
  const dread = clamp01(env.dread);
  const shelter = clamp01(env.shelter);
  const mistAvail = clamp01(env.mistAvailability);
  const litLamps = Math.max(0, Math.round(env.litLamps || 0));
  const habitat = env.fireflyHabitat === undefined ? 0.55 : clamp01(env.fireflyHabitat);
  const mistWeather = env.weatherKind === 'mist' ? 1 : 0;

  const open = 1 - shelter;
  // Light ash by day: present and readable near the camera, gone in rain
  // (washed out), a trace at night. Dread thickens it only slightly —
  // visibility stays very good at every setting (owner decision).
  let ash = (92 * w.day + 36 * w.dusk + 14 * w.dawn + 7 * w.night)
    * (1 - 0.85 * rain) * (0.8 + 0.35 * dread);
  let dust = (38 * w.day + 18 * w.dusk + 4 * w.night) * (1 - 0.7 * rain);
  let leaf = (5 + 68 * Math.pow(wind, 1.3))
    * (0.3 + 0.7 * w.day + 0.35 * w.dusk) * (1 - 0.3 * rain);
  let moth = litLamps > 0
    ? Math.min(40, 9 + 8 * litLamps) * (0.3 * w.dusk + w.night) * (1 - rain)
    : 0;
  let firefly = 54 * w.night * habitat * (1 - rain) * (0.7 + 0.5 * dread);
  // Century slice 4: creek/river fog hugs real water harder at dawn,
  // dusk and night (still sourced-water only, still inside the cap).
  const mistStrength = clamp01(0.38 + 0.62 * Math.max(w.night, w.dawn, w.dusk * 0.85)
    + 0.55 * mistWeather + 0.4 * rain);
  let mist = 38 * mistAvail * mistStrength * (0.75 + 0.4 * dread);

  // Governor shed order inside the module: Q0 drops the night/wind garnish
  // first and keeps light ash + creek mist (the two owner decisions).
  if (quality === 0) { firefly *= 0.3; moth *= 0.35; leaf *= 0.55; dust *= 0.6; }
  if (quality === 1) { firefly *= 0.75; moth *= 0.85; }

  ash *= open; dust *= open; leaf *= open; moth *= open; firefly *= open;
  mist *= open;

  out.ash = Math.round(ash); out.dust = Math.round(dust);
  out.leaf = Math.round(leaf); out.moth = Math.round(moth);
  out.firefly = Math.round(firefly); out.mist = Math.round(mist);

  let total = out.ash + out.dust + out.leaf + out.moth + out.firefly + out.mist;
  if (total > cap) {
    const scale = cap / total;
    for (const k of AMBIENT_KINDS) out[k] = Math.floor(out[k] * scale);
    total = out.ash + out.dust + out.leaf + out.moth + out.firefly + out.mist;
    // Trim any rounding remainder in shed order, ash last.
    for (const k of ['firefly', 'moth', 'leaf', 'dust', 'mist', 'ash']) {
      while (total > cap && out[k] > 0) { out[k]--; total--; }
    }
  }
  out.total = total;
  out.cap = cap;
  out.quality = quality;
  return out;
}
const _pw = {};

// Mist anchors ON real water geometry. Lines: points resampled along the
// mapped centreline (exactly on a segment). Areas: shoreline ring points
// pulled toward the centroid, so cards sit over the mapped pond/lake.
// Every anchor carries its source record id/name/class — a mist card with
// no source cannot exist. No records in, no anchors out.
// opts: { center: {x, y} map frame, radius, spacing, max, config }
export function mistAnchorsFromWater(records, opts = {}) {
  const spacing = Math.max(6, opts.spacing || 15);
  const max = Math.max(0, Math.min(MAX_ANCHORS, opts.max || MAX_ANCHORS));
  const radius = opts.radius || 260;
  const center = opts.center || null;
  const out = [];
  for (const record of normalizeWaterRecords(records)) {
    const style = resolveWaterStyle(record, opts.config || null);
    if (style.enabled === false) continue;
    const pts = record.pts;
    const push = (x, y, tx, ty, width) => {
      if (center && Math.hypot(x - center.x, y - center.y) > radius) return;
      out.push({
        x, y, z: -y, tx, ty, width,
        sourceId: record.id, sourceName: record.name,
        water: record.water, kind: record.kind,
      });
    };
    if (record.kind === 'water_area') {
      let ring = pts;
      if (ring.length > 2
          && Math.hypot(ring[0][0] - ring[ring.length - 1][0],
                        ring[0][1] - ring[ring.length - 1][1]) < 2) {
        ring = ring.slice(0, -1);
      }
      if (ring.length < 3) continue;
      let mx = 0, my = 0, area2 = 0;
      for (let i = 0; i < ring.length; i++) {
        const a = ring[i], b = ring[(i + 1) % ring.length];
        mx += a[0]; my += a[1];
        area2 += a[0] * b[1] - b[0] * a[1];
      }
      mx /= ring.length; my /= ring.length;
      const width = clamp(2 * Math.sqrt(Math.abs(area2) / 2 / Math.PI), 4, 60);
      let lastX = Infinity, lastY = Infinity;
      for (let i = 0; i < ring.length; i++) {
        const a = ring[i];
        // Over the water, hugging the mapped shoreline: 45% in from ring.
        const x = a[0] + (mx - a[0]) * 0.45;
        const y = a[1] + (my - a[1]) * 0.45;
        if (Math.hypot(x - lastX, y - lastY) < spacing * 0.8) continue;
        const b = ring[(i + 1) % ring.length];
        const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
        push(x, y, (b[0] - a[0]) / l, (b[1] - a[1]) / l, width);
        lastX = x; lastY = y;
      }
    } else {
      const width = Math.max(0.6, style.width || 5);
      let carry = spacing * 0.5; // first card a little in from the head
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i];
        const seg = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (seg < 1e-6) continue;
        const tx = (b[0] - a[0]) / seg, ty = (b[1] - a[1]) / seg;
        let d = carry;
        while (d < seg) {
          push(a[0] + tx * d, a[1] + ty * d, tx, ty, width);
          d += spacing;
        }
        carry = d - seg;
      }
    }
  }
  if (center) {
    out.sort((a, b) => (Math.hypot(a.x - center.x, a.y - center.y)
      - Math.hypot(b.x - center.x, b.y - center.y)));
  }
  return out.slice(0, max);
}

const VERT = /* glsl */`
attribute vec3 aCenter;
attribute vec3 aColor;
attribute float aAlpha;
attribute float aSize;
attribute float aStretch;
attribute float aRotation;
attribute float aKind;
attribute float aPhase;
varying vec2 vUv;
varying vec3 vColor;
varying float vAlpha;
varying float vKind;
varying float vPhase;
varying float vDepth;
void main() {
  vUv = uv;
  vColor = aColor;
  vAlpha = aAlpha;
  vKind = aKind;
  vPhase = aPhase;
  vec4 center = viewMatrix * vec4(aCenter, 1.0);
  vDepth = -center.z;
  float c = cos(aRotation);
  float s = sin(aRotation);
  vec2 corner = vec2(position.x * aSize * aStretch, position.y * aSize);
  corner = vec2(corner.x * c - corner.y * s, corner.x * s + corner.y * c);
  center.xy += corner;
  gl_Position = projectionMatrix * center;
}
`;

const FRAG = /* glsl */`
uniform float uTime;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec2 vUv;
varying vec3 vColor;
varying float vAlpha;
varying float vKind;
varying float vPhase;
varying float vDepth;
void main() {
  vec2 p = vUv - 0.5;
  float a = 0.0;
  if (vKind < 1.5) {
    // ash / dust: one soft grain, firm enough to read, never a blob
    a = smoothstep(0.5, 0.08, length(p));
  } else if (vKind < 2.5) {
    // leaf/paper: pointed ellipse, narrow at both ends
    float taper = 0.30 - 0.42 * abs(p.x);
    a = smoothstep(0.5, 0.42, abs(p.x)) * smoothstep(taper, taper * 0.35, abs(p.y));
  } else if (vKind < 3.5) {
    // moth: two wings folding at flutter rate around a dark body
    float fold = 0.55 + 0.45 * sin(uTime * 26.0 + vPhase * 39.0);
    vec2 q = vec2(abs(p.x) * fold, p.y);
    float wing = smoothstep(0.30, 0.05, length((q - vec2(0.20, 0.02)) * vec2(1.0, 1.7)));
    float body = smoothstep(0.07, 0.02, length(p * vec2(2.6, 1.0)));
    a = max(wing * 0.85, body);
  } else if (vKind < 4.5) {
    // firefly: bright core in a small halo, slow pulse, dark between
    float pulse = pow(0.5 + 0.5 * sin(uTime * 1.6 + vPhase * 6.2831), 3.0);
    a = (smoothstep(0.16, 0.0, length(p)) + 0.35 * smoothstep(0.5, 0.0, length(p)))
      * (0.08 + 0.92 * pulse);
  } else {
    // mist: wide, very soft bank with slow internal drift bands
    float bank = smoothstep(0.5, 0.0, length(vec2(p.x, p.y * 2.6)));
    float bands = 0.75 + 0.25 * sin(vUv.x * 9.0 + vPhase * 20.0 - uTime * 0.14);
    a = bank * bank * bands;
  }
  float alpha = a * vAlpha;
  if (alpha < 0.004) discard;
  vec3 col = vColor;
  float fogF = clamp((vDepth - uFogNear) / max(1.0, uFogFar - uFogNear), 0.0, 1.0);
  col = mix(col, uFogColor, fogF * 0.85);
  gl_FragColor = vec4(col, alpha);
}
`;

export function createAmbientAir(opts = {}) {
  const THREE = opts.THREE;
  if (!THREE) throw new Error('createAmbientAir needs THREE (injected, see header)');
  if (!opts.scene) throw new Error('createAmbientAir needs a scene');
  const scene = opts.scene;
  const ground = typeof opts.ground === 'function' ? opts.ground : () => 0;
  const rng = mulberry32(opts.seed || 0xa17a17);
  let quality = Math.round(clamp(opts.quality === undefined ? 1 : opts.quality, 0, 2));
  let enabled = true;
  let disposed = false;
  let time = 0;

  const group = new THREE.Group();
  group.name = 'rsw-ambient-air';
  scene.add(group);

  // ---- fixed pool: state + instanced attributes, allocated once ----
  const N = AMBIENT_AIR_MAX;
  const px = new Float32Array(N), py = new Float32Array(N), pz = new Float32Array(N);
  const vx = new Float32Array(N), vy = new Float32Array(N), vz = new Float32Array(N);
  const pKind = new Uint8Array(N).fill(255);
  const pPhase = new Float32Array(N), pSize = new Float32Array(N);
  const pAlpha = new Float32Array(N), pRot = new Float32Array(N);
  const pRotVel = new Float32Array(N), pAnchor = new Int16Array(N).fill(-1);
  const pLamp = new Int16Array(N).fill(-1);

  const geometry = new THREE.InstancedBufferGeometry();
  const base = new THREE.PlaneGeometry(1, 1);
  geometry.index = base.index;
  geometry.setAttribute('position', base.attributes.position);
  geometry.setAttribute('uv', base.attributes.uv);
  base.index = null; base.attributes = {};
  const aCenter = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
  const aColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
  const aAlpha = new THREE.InstancedBufferAttribute(new Float32Array(N), 1);
  const aSize = new THREE.InstancedBufferAttribute(new Float32Array(N), 1);
  const aStretch = new THREE.InstancedBufferAttribute(new Float32Array(N).fill(1), 1);
  const aRotation = new THREE.InstancedBufferAttribute(new Float32Array(N), 1);
  const aKind = new THREE.InstancedBufferAttribute(new Float32Array(N), 1);
  const aPhase = new THREE.InstancedBufferAttribute(new Float32Array(N), 1);
  for (const attr of [aCenter, aColor, aAlpha, aSize, aStretch, aRotation, aKind, aPhase]) {
    attr.setUsage(THREE.DynamicDrawUsage);
  }
  geometry.setAttribute('aCenter', aCenter);
  geometry.setAttribute('aColor', aColor);
  geometry.setAttribute('aAlpha', aAlpha);
  geometry.setAttribute('aSize', aSize);
  geometry.setAttribute('aStretch', aStretch);
  geometry.setAttribute('aRotation', aRotation);
  geometry.setAttribute('aKind', aKind);
  geometry.setAttribute('aPhase', aPhase);
  geometry.instanceCount = 0;

  const material = new THREE.ShaderMaterial({
    vertexShader: VERT,
    fragmentShader: FRAG,
    uniforms: {
      uTime: { value: 0 },
      uFogColor: { value: new THREE.Color(0x9aa4a8) },
      uFogNear: { value: 90 },
      uFogFar: { value: 620 },
    },
    transparent: true,
    depthWrite: false,
    depthTest: true,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'ambient-air-pool';
  mesh.frustumCulled = false;
  mesh.renderOrder = 6;
  group.add(mesh);

  // ---- mist anchors + lamps: preallocated, refilled in place ----
  const anchorX = new Float32Array(MAX_ANCHORS), anchorZ = new Float32Array(MAX_ANCHORS);
  const anchorY = new Float32Array(MAX_ANCHORS), anchorW = new Float32Array(MAX_ANCHORS);
  const anchorTX = new Float32Array(MAX_ANCHORS), anchorTZ = new Float32Array(MAX_ANCHORS);
  const anchorSource = new Array(MAX_ANCHORS).fill('');
  let anchorCount = 0;
  let waterRecords = opts.waterRecords || null;
  let anchorCenterX = Infinity, anchorCenterY = Infinity;

  const lampX = new Float32Array(MAX_LAMPS), lampY = new Float32Array(MAX_LAMPS);
  const lampZ = new Float32Array(MAX_LAMPS);
  const lampLit = new Uint8Array(MAX_LAMPS);
  let lampCount = 0;
  let litLampsNear = 0;

  const budget = { ash: 0, dust: 0, leaf: 0, moth: 0, firefly: 0, mist: 0, total: 0, cap: 0, quality };
  const budgetEnv = {};
  let total = 0;
  // Last player position (world), so setWaterRecords/setLamps before the
  // first update still anchor sensibly.
  let playerX = 0, playerY = 0, playerZ = 0, havePlayer = false;

  function refreshAnchors(mapX, mapY) {
    anchorCenterX = mapX; anchorCenterY = mapY;
    anchorCount = 0;
    if (!waterRecords) return;
    const anchors = mistAnchorsFromWater(waterRecords, {
      center: { x: mapX, y: mapY }, radius: MIST_RANGE + 60, max: MAX_ANCHORS,
    });
    for (const a of anchors) {
      const i = anchorCount++;
      anchorX[i] = a.x; anchorZ[i] = a.z;
      anchorY[i] = ground(a.x, a.y);
      anchorW[i] = a.width;
      anchorTX[i] = a.tx; anchorTZ[i] = -a.ty; // map tangent -> world XZ
      anchorSource[i] = a.sourceId || a.sourceName || a.water;
    }
    // Mist slots must re-anchor onto the fresh set.
    for (let i = 0; i < N; i++) if (pKind[i] === KIND_ID.mist) pAnchor[i] = -1;
  }

  function setWaterRecords(records) {
    waterRecords = records || null;
    anchorCenterX = Infinity; // force refresh on next update
    if (havePlayer) refreshAnchors(playerX, -playerZ);
    return anchorCount;
  }

  // lamps: [{x,y,z,lit}] world frame, or {mapX,mapY,height,lit}.
  function setLamps(lamps) {
    lampCount = 0;
    if (!Array.isArray(lamps)) return 0;
    for (const l of lamps) {
      if (lampCount >= MAX_LAMPS || !l) continue;
      const i = lampCount++;
      if (Number.isFinite(l.mapX)) {
        lampX[i] = l.mapX; lampZ[i] = -l.mapY;
        lampY[i] = Number.isFinite(l.height) ? l.height : ground(l.mapX, l.mapY) + 4.5;
      } else {
        lampX[i] = l.x || 0; lampY[i] = l.y || 0; lampZ[i] = l.z || 0;
      }
      lampLit[i] = l.lit === false ? 0 : 1;
    }
    for (let i = 0; i < N; i++) if (pKind[i] === KIND_ID.moth) pLamp[i] = -1;
    return lampCount;
  }
  if (opts.lamps) setLamps(opts.lamps);
  if (waterRecords) refreshAnchors(0, 0);

  function groundAtWorld(x, z) {
    const h = ground(x, -z);
    return Number.isFinite(h) ? h : 0;
  }

  function spawn(i, kind) {
    pKind[i] = kind;
    pPhase[i] = rng();
    pRot[i] = rng() * Math.PI * 2;
    pAnchor[i] = -1; pLamp[i] = -1;
    const c = aColor.array, o = i * 3;
    if (kind === KIND_ID.ash) {
      px[i] = playerX + (rng() - 0.5) * BOX;
      pz[i] = playerZ + (rng() - 0.5) * BOX;
      py[i] = groundAtWorld(px[i], pz[i]) + 0.3 + rng() * 5.5;
      vx[i] = vy[i] = vz[i] = 0;
      pSize[i] = 0.05 + rng() * 0.09;
      pAlpha[i] = 0.16 + rng() * 0.16; // light: readable, never thick
      pRotVel[i] = (rng() - 0.5) * 0.6;
      const g = 0.78 + rng() * 0.18;
      c[o] = g; c[o + 1] = g * 0.99; c[o + 2] = g * 0.96;
      aStretch.array[i] = 1;
    } else if (kind === KIND_ID.dust) {
      px[i] = playerX + (rng() - 0.5) * BOX * 0.8;
      pz[i] = playerZ + (rng() - 0.5) * BOX * 0.8;
      py[i] = groundAtWorld(px[i], pz[i]) + 0.2 + rng() * 2.6;
      vx[i] = vy[i] = vz[i] = 0;
      pSize[i] = 0.04 + rng() * 0.07;
      pAlpha[i] = 0.12 + rng() * 0.14;
      pRotVel[i] = (rng() - 0.5) * 0.8;
      c[o] = 0.85; c[o + 1] = 0.78; c[o + 2] = 0.64;
      aStretch.array[i] = 1;
    } else if (kind === KIND_ID.leaf) {
      px[i] = playerX + (rng() - 0.5) * BOX;
      pz[i] = playerZ + (rng() - 0.5) * BOX;
      py[i] = groundAtWorld(px[i], pz[i]) + 0.25 + rng() * 3.2;
      vx[i] = vy[i] = vz[i] = 0;
      pSize[i] = 0.13 + rng() * 0.11;
      pAlpha[i] = 0.8 + rng() * 0.2;
      pRotVel[i] = (rng() - 0.5) * 7;
      // Sage / rust / dry paper — the town palette, no confetti colours.
      const pick = rng();
      if (pick < 0.45) { c[o] = 0.42; c[o + 1] = 0.48; c[o + 2] = 0.30; }
      else if (pick < 0.8) { c[o] = 0.62; c[o + 1] = 0.38; c[o + 2] = 0.24; }
      else { c[o] = 0.82; c[o + 1] = 0.78; c[o + 2] = 0.68; }
      aStretch.array[i] = 1.9;
    } else if (kind === KIND_ID.moth) {
      pLamp[i] = pickLamp(i);
      const li = pLamp[i];
      px[i] = (li >= 0 ? lampX[li] : playerX) + (rng() - 0.5) * 1.6;
      py[i] = (li >= 0 ? lampY[li] : playerY + 2) + (rng() - 0.5) * 1.2;
      pz[i] = (li >= 0 ? lampZ[li] : playerZ) + (rng() - 0.5) * 1.6;
      vx[i] = vy[i] = vz[i] = 0;
      pSize[i] = 0.09 + rng() * 0.06;
      pAlpha[i] = 0.75 + rng() * 0.25;
      pRotVel[i] = 0;
      c[o] = 0.92; c[o + 1] = 0.86; c[o + 2] = 0.72;
      aStretch.array[i] = 1.5;
    } else if (kind === KIND_ID.firefly) {
      px[i] = playerX + (rng() - 0.5) * 52;
      pz[i] = playerZ + (rng() - 0.5) * 52;
      py[i] = groundAtWorld(px[i], pz[i]) + 0.4 + rng() * 1.9;
      vx[i] = vy[i] = vz[i] = 0;
      pSize[i] = 0.10 + rng() * 0.08;
      pAlpha[i] = 0.85;
      pRotVel[i] = 0;
      c[o] = 1.35; c[o + 1] = 1.45; c[o + 2] = 0.62; // >1: bloom catches it
      aStretch.array[i] = 1;
    } else { // mist, anchored on sourced water or not at all
      pAnchor[i] = anchorCount > 0 ? (i * 7 + Math.floor(rng() * anchorCount)) % anchorCount : -1;
      const ai = pAnchor[i];
      if (ai >= 0) {
        px[i] = anchorX[ai]; pz[i] = anchorZ[ai];
        py[i] = anchorY[ai] + 0.55 + rng() * 0.8;
        pSize[i] = clamp(anchorW[ai] * 0.22, 1.1, 3.4); // bank height
        aStretch.array[i] = clamp(anchorW[ai] * 1.6 / pSize[i], 3, 9);
      } else {
        px[i] = playerX; py[i] = -100; pz[i] = playerZ;
        pSize[i] = 1; aStretch.array[i] = 4;
      }
      vx[i] = vy[i] = vz[i] = 0;
      pAlpha[i] = 0.10 + rng() * 0.07; // hug, never a wall
      pRot[i] = 0; pRotVel[i] = 0;
      c[o] = 0.72; c[o + 1] = 0.78; c[o + 2] = 0.84;
    }
    aKind.array[i] = kind;
    aPhase.array[i] = pPhase[i];
    aSize.array[i] = pSize[i];
  }

  function pickLamp(i) {
    // Nearest lit lamp within 70 m, staggered by slot so moths spread
    // across lamps instead of stacking on one. No allocation.
    let best = -1, bestD = 70 * 70, seen = 0;
    const want = i % 3;
    for (let l = 0; l < lampCount; l++) {
      if (!lampLit[l]) continue;
      const dx = lampX[l] - playerX, dz = lampZ[l] - playerZ;
      const d = dx * dx + dz * dz;
      if (d > 70 * 70) continue;
      if (seen++ % 3 === want && d < bestD) { best = l; bestD = d; }
    }
    if (best < 0) {
      for (let l = 0; l < lampCount; l++) {
        if (!lampLit[l]) continue;
        const dx = lampX[l] - playerX, dz = lampZ[l] - playerZ;
        const d = dx * dx + dz * dz;
        if (d < bestD) { best = l; bestD = d; }
      }
    }
    return best;
  }

  function wrapBox(i, half) {
    let dx = px[i] - playerX, dz = pz[i] - playerZ;
    if (dx > half) px[i] -= half * 2; else if (dx < -half) px[i] += half * 2;
    if (dz > half) pz[i] -= half * 2; else if (dz < -half) pz[i] += half * 2;
    dx = px[i] - playerX; dz = pz[i] - playerZ;
    return dx * dx + dz * dz;
  }

  function update(dt, env = {}) {
    if (disposed) return total;
    const step = clamp(dt, 0, 0.1);
    time += step;
    material.uniforms.uTime.value = time;

    const pl = env.player || env;
    if (Number.isFinite(pl.x)) playerX = pl.x;
    if (Number.isFinite(pl.z)) playerZ = pl.z;
    else if (Number.isFinite(pl.mapY)) playerZ = -pl.mapY;
    if (Number.isFinite(pl.y)) playerY = pl.y;
    havePlayer = true;

    const weather = env.weather || env;
    const windBoost = clamp01(weather.windBoost);
    const rainRate = clamp01(weather.rainRate);
    // Wind: coordinator may steer it; default veers slowly, seeded by time
    // only, so every device agrees without a network.
    let windX, windZ;
    if (env.windDir && Number.isFinite(env.windDir.x)) {
      const l = Math.hypot(env.windDir.x, env.windDir.z) || 1;
      windX = env.windDir.x / l; windZ = env.windDir.z / l;
    } else {
      const ang = Number.isFinite(env.windAngle)
        ? env.windAngle : 0.7 + Math.sin(time * 0.011) * 0.55;
      windX = Math.cos(ang); windZ = Math.sin(ang);
    }
    const windSpeed = 0.55 + windBoost * 4.6; // soft breeze .. storm push

    // Mist availability from real anchors near the player (refresh only
    // after real travel, not per frame).
    if (waterRecords
        && Math.hypot(playerX - anchorCenterX, -playerZ - anchorCenterY) > 25) {
      refreshAnchors(playerX, -playerZ);
    }
    let nearestAnchor = Infinity;
    for (let a = 0; a < anchorCount; a++) {
      const dx = anchorX[a] - playerX, dz = anchorZ[a] - playerZ;
      const d = dx * dx + dz * dz;
      if (d < nearestAnchor) nearestAnchor = d;
    }
    nearestAnchor = Math.sqrt(nearestAnchor);
    const mistAvailability = anchorCount > 0 && nearestAnchor < MIST_RANGE
      ? clamp01(1.15 - nearestAnchor / MIST_RANGE) : 0;

    litLampsNear = 0;
    for (let l = 0; l < lampCount; l++) {
      if (!lampLit[l]) continue;
      const dx = lampX[l] - playerX, dz = lampZ[l] - playerZ;
      if (dx * dx + dz * dz < 70 * 70) litLampsNear++;
    }

    budgetEnv.quality = quality;
    budgetEnv.progress = env.progress;
    budgetEnv.phase = env.phase;
    budgetEnv.windBoost = windBoost;
    budgetEnv.rainRate = rainRate;
    budgetEnv.weatherKind = weather.kind;
    budgetEnv.dread = env.dread;
    budgetEnv.shelter = env.shelter;
    budgetEnv.fireflyHabitat = env.fireflyHabitat;
    budgetEnv.mistAvailability = mistAvailability;
    budgetEnv.litLamps = litLampsNear;
    ambientBudget(budgetEnv, budget);
    total = enabled ? budget.total : 0;

    // Slot ranges by kind; a slot whose kind changed respawns in place.
    let slot = 0;
    for (const name of AMBIENT_KINDS) {
      const kind = KIND_ID[name];
      const count = enabled ? budget[name] : 0;
      for (let n = 0; n < count; n++, slot++) {
        if (pKind[slot] !== kind) spawn(slot, kind);
      }
    }
    geometry.instanceCount = total;

    const center = aCenter.array;
    for (let i = 0; i < total; i++) {
      const kind = pKind[i];
      const ph = pPhase[i] * 6.2831;
      if (kind === KIND_ID.ash) {
        // Slow fall, breeze drift, lazy swirl. Light ash never hurries.
        px[i] += (windX * windSpeed * 0.32 + Math.sin(time * 0.7 + ph) * 0.14) * step;
        pz[i] += (windZ * windSpeed * 0.32 + Math.cos(time * 0.6 + ph) * 0.14) * step;
        py[i] -= (0.16 + pPhase[i] * 0.22) * step;
        wrapBox(i, BOX / 2);
        const g = groundAtWorld(px[i], pz[i]);
        if (py[i] < g + 0.15) py[i] = g + 3.5 + pPhase[i] * 3;
        pRot[i] += pRotVel[i] * step;
      } else if (kind === KIND_ID.dust) {
        px[i] += (windX * windSpeed * 0.45 + Math.sin(time * 1.1 + ph) * 0.2) * step;
        pz[i] += (windZ * windSpeed * 0.45 + Math.cos(time * 0.9 + ph) * 0.2) * step;
        py[i] += Math.sin(time * 0.8 + ph * 2) * 0.12 * step;
        wrapBox(i, BOX * 0.4);
        const g = groundAtWorld(px[i], pz[i]);
        if (py[i] < g + 0.1) py[i] = g + 0.4 + pPhase[i] * 2;
        if (py[i] > g + 3.4) py[i] = g + 0.5;
        pRot[i] += pRotVel[i] * step;
      } else if (kind === KIND_ID.leaf) {
        // Wind-carried tumble: gusts lift, lulls drop, always fluttering.
        const gust = 0.65 + 0.35 * Math.sin(time * 0.9 + ph * 3);
        px[i] += (windX * windSpeed * gust + Math.sin(time * 2.6 + ph) * 0.7) * step;
        pz[i] += (windZ * windSpeed * gust + Math.cos(time * 2.2 + ph) * 0.7) * step;
        py[i] += (Math.sin(time * 3.1 + ph * 2) * 0.85
          + windBoost * 0.5 - 0.34) * step;
        wrapBox(i, BOX / 2);
        const g = groundAtWorld(px[i], pz[i]);
        if (py[i] < g + 0.12) py[i] = g + 0.3 + pPhase[i] * 2.6;
        if (py[i] > g + 5) py[i] = g + 4.2;
        pRot[i] += pRotVel[i] * step;
      } else if (kind === KIND_ID.moth) {
        if (pLamp[i] < 0 || !lampLit[pLamp[i]]) pLamp[i] = pickLamp(i);
        const li = pLamp[i];
        if (li >= 0) {
          // Erratic orbit of the lamp head: two incommensurate sines.
          const r = 0.45 + 0.4 * Math.sin(time * 1.7 + ph * 2);
          const a = time * (2.1 + pPhase[i] * 1.6) + ph;
          px[i] = lampX[li] + Math.cos(a) * r;
          pz[i] = lampZ[li] + Math.sin(a * 1.31) * r;
          py[i] = lampY[li] + Math.sin(time * 3.3 + ph * 3) * 0.42;
        }
        pRot[i] = Math.sin(time * 6 + ph) * 0.5;
      } else if (kind === KIND_ID.firefly) {
        px[i] += Math.sin(time * 0.53 + ph * 2) * 0.55 * step;
        pz[i] += Math.cos(time * 0.47 + ph * 3) * 0.55 * step;
        py[i] += Math.sin(time * 0.9 + ph) * 0.3 * step;
        if (wrapBox(i, 27) > 27 * 27) { /* wrapped into range */ }
        const g = groundAtWorld(px[i], pz[i]);
        if (py[i] < g + 0.3) py[i] = g + 0.5 + pPhase[i];
        if (py[i] > g + 2.8) py[i] = g + 2.2;
      } else { // mist: breathe along its own creek, never leave the water
        const ai = pAnchor[i];
        if (ai < 0 || ai >= anchorCount) {
          if (anchorCount > 0) spawn(i, KIND_ID.mist);
        } else {
          const drift = Math.sin(time * 0.05 + ph) * Math.min(4, anchorW[ai]);
          px[i] = anchorX[ai] + anchorTX[ai] * drift
            + windX * Math.sin(time * 0.07 + ph * 2) * 0.6;
          pz[i] = anchorZ[ai] + anchorTZ[ai] * drift
            + windZ * Math.sin(time * 0.07 + ph * 2) * 0.6;
          py[i] = anchorY[ai] + 0.7 + Math.sin(time * 0.11 + ph) * 0.22;
        }
      }
      const o = i * 3;
      center[o] = px[i]; center[o + 1] = py[i]; center[o + 2] = pz[i];
      aAlpha.array[i] = pAlpha[i];
      aRotation.array[i] = pRot[i];
    }
    aCenter.needsUpdate = true;
    aAlpha.needsUpdate = true;
    aRotation.needsUpdate = true;
    aColor.needsUpdate = true;
    aSize.needsUpdate = true;
    aStretch.needsUpdate = true;
    aKind.needsUpdate = true;
    aPhase.needsUpdate = true;

    // Follow scene fog so air cards sit in the same haze as the town.
    const fog = scene.fog;
    if (fog && fog.color) {
      material.uniforms.uFogColor.value.copy(fog.color);
      material.uniforms.uFogNear.value = fog.near || 90;
      material.uniforms.uFogFar.value = fog.far || 620;
    }
    return total;
  }

  // Governor hook, first rung: shed immediately, rebudget next update.
  function setQuality(q) {
    quality = Math.round(clamp(q, 0, 2));
    const cap = AMBIENT_QUALITY_CAPS[quality];
    if (total > cap) { total = cap; geometry.instanceCount = cap; }
    return cap;
  }

  function setEnabled(on) {
    enabled = !!on;
    group.visible = enabled;
    if (!enabled) { total = 0; geometry.instanceCount = 0; }
    return enabled;
  }

  function debug() {
    const sources = [];
    for (let a = 0; a < anchorCount; a++) {
      if (!sources.includes(anchorSource[a])) sources.push(anchorSource[a]);
    }
    return {
      quality, cap: AMBIENT_QUALITY_CAPS[quality], total,
      counts: {
        ash: budget.ash, dust: budget.dust, leaf: budget.leaf,
        moth: budget.moth, firefly: budget.firefly, mist: budget.mist,
      },
      poolMax: AMBIENT_AIR_MAX, drawCalls: 1,
      anchors: anchorCount, anchorSources: sources,
      litLampsNear, enabled,
    };
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    scene.remove(group);
    geometry.dispose();
    material.dispose();
  }

  return {
    group, update, setQuality, setEnabled, setWaterRecords, setLamps,
    debug, dispose,
    get quality() { return quality; },
    get total() { return total; },
  };
}

// Physics-driven stylized VFX for Rogersville Skate World.
//
// Hand-authored, GPU-instanced particles with real motion: gravity, drag,
// bounce, wind and a cheap swirl field, plus hard-edged comic impact rings.
// The look leans on the same painted-daub, drawn-by-script language the rest
// of the game's art uses, so it sits inside the comic pass rather than on top
// of it: firm-edged cards, no airbrushed blobs, and rings that read as ink.
//
// Everything is procedural — no image files, no addons. One draw call per
// blend pool (additive cards, alpha cards, additive streaks), one per ring.
// No allocation in the frame loop: particles are fixed-size pool records that
// are spawned into and overwritten, never created.
//
// API:
//   const vfx = createEffects({ scene, camera, ground?: (x, y) => y });
//   vfx.group                                  // add nothing: it is in scene
//   vfx.update(dt, t)                          // once per frame, before render
//   vfx.dust(point, { count, radius, color })  // landing puff, kick-up
//   vfx.sparks(point, normal, { count })       // grind / metal strike
//   vfx.splash(point, { count })               // water
//   vfx.gravel(point, { count })               // chip spray on a hard bail
//   vfx.smoke(point, { rate, life })           // returns an emitter handle
//   vfx.ring(point, { radius, normal })        // comic impact ring
//   vfx.setQuality(0 | 1 | 2)                  // steps with the governor
//   vfx.setPreset('Dawn' | 'Noon' | ... )      // tints per time of day
//   vfx.cameraWall(camera)                     // wall scrape while riding
//   vfx.wallSparks(point)                      // used by cameraWall
//   vfx.dispose()
//   vfxCapsForQuality(q) / selectNearestFires(fires, x, y)  // pure, tested
//
// Phone budget (slice 2): quality 1 (phone tier) caps live particles at
// 900 total across all pools; quality 0 (governor floor / coarse start)
// caps at 360 and still shows every effect kind, just sparser — rings and
// grind streaks are NOT switched off at quality 0. Desktop quality 2 keeps
// the full pools. `ground(x, z)` is called with THREE-frame x/z, so the
// game passes (x, z) => groundHeight(x, -z) for its map-frame sampler.
//
// Points are world-space THREE.Vector3 in the game's Y-up frame, and `ground`
// returns the world Y of the terrain at a point, the same sampler the game
// uses (game.js groundHeight).

import * as THREE from 'three';
import { juiceBurstRecipe } from './game_juice.js';

const MAX_GLOW = 1600;
const MAX_SOLID = 1200;
const MAX_STREAK = 600;
const MAX_RINGS = 10;

const QUALITY_FACTOR = [0.3, 0.55, 1];

// Hard live-particle caps per quality, summed across pools. Quality 1 is
// the phone budget: 300 glow + 420 solid + 180 streak = 900, never more,
// however many emitters fire at once (spawn drops the newest when full).
export const VFX_PHONE_PARTICLE_BUDGET = 900;
const QUALITY_CAPS = [
  { glow: 120, solid: 180, streak: 60 },    // 360 total
  { glow: 300, solid: 420, streak: 180 },   // 900 total (phone)
  { glow: MAX_GLOW, solid: MAX_SOLID, streak: MAX_STREAK },
];
export function vfxCapsForQuality(level) {
  const q = Math.min(2, Math.max(0, Math.round(Number(level) || 0)));
  const c = QUALITY_CAPS[q];
  return { ...c, total: c.glow + c.solid + c.streak };
}

// Campfire smoke/embers run on the nearest fires only (default 2 within
// 60 m), so a base full of fires cannot blow the particle budget. Pure:
// fires are {x, y} in map frame, returns the chosen subset nearest-first.
export function selectNearestFires(fires, px, py, max = 2, maxDist = 60) {
  if (!Array.isArray(fires)) return [];
  return fires
    .map(f => ({ f, d2: (f.x - px) * (f.x - px) + (f.y - py) * (f.y - py) }))
    .filter(e => e.d2 <= maxDist * maxDist)
    .sort((a, b) => a.d2 - b.d2)
    .slice(0, Math.max(0, max))
    .map(e => e.f);
}

// Per-preset particle tint and glow. The game already art-directs shot
// exposure per time of day; this keeps the effects the right temperature.
const PRESETS = {
  Dawn:   { tint: 0xffe4c4, dust: 0xd8cdb8, smoke: 0xa9a49a, glow: 1.05, wet: 0xcfe2ea },
  Noon:   { tint: 0xfff4e0, dust: 0xd9cfba, smoke: 0xb2aca2, glow: 1.00, wet: 0xc2dcea },
  Golden: { tint: 0xffd9a0, dust: 0xe0c79c, smoke: 0xb7a998, glow: 1.20, wet: 0xd8dcc8 },
  Dusk:   { tint: 0xf3c8a8, dust: 0xcbb9a8, smoke: 0x9b938c, glow: 1.30, wet: 0xaec2cf },
  Night:  { tint: 0xa9c2e6, dust: 0xa9b2bd, smoke: 0x7d848c, glow: 1.55, wet: 0x9fbacb },
};

// Particle curves: how a particle's alpha reads across its life.
const CURVE_FADE = 0;   // pop in, fade out
const CURVE_POP = 1;    // instant, hold, quick fade (sparks)

const _v = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _up = new THREE.Vector3(0, 1, 0);
const _fwd = new THREE.Vector3(0, 0, 1);
const _c = new THREE.Color();

function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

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

// A painted dust card: a firm-edged daub with a couple of overlapping lobes,
// matching the engine's cloud daubs rather than a soft radial blob.
function cardTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 128, 128);
  const lobes = [[64, 66, 46], [46, 58, 33], [84, 60, 30], [62, 84, 28]];
  for (const [x, y, r] of lobes) {
    const grad = g.createRadialGradient(x, y, r * 0.10, x, y, r);
    grad.addColorStop(0.00, 'rgba(255,255,255,1)');
    grad.addColorStop(0.58, 'rgba(255,255,255,0.94)');
    grad.addColorStop(0.84, 'rgba(255,255,255,0.42)');
    grad.addColorStop(1.00, 'rgba(255,255,255,0)');
    g.fillStyle = grad;
    g.beginPath();
    g.ellipse(x, y, r, r * 0.92, 0, 0, Math.PI * 2);
    g.fill();
  }
  // A harder rim so the sprite keeps a drawn edge instead of a halo.
  g.globalCompositeOperation = 'destination-in';
  const mask = g.createRadialGradient(64, 64, 30, 64, 64, 62);
  mask.addColorStop(0.0, 'rgba(255,255,255,1)');
  mask.addColorStop(0.80, 'rgba(255,255,255,0.92)');
  mask.addColorStop(1.0, 'rgba(255,255,255,0)');
  g.fillStyle = mask;
  g.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps = false;
  tex.minFilter = THREE.LinearFilter;
  return tex;
}

// A struck-metal streak: bright core, tapered ends, one flat axis.
function streakTexture() {
  const c = document.createElement('canvas');
  c.width = 128; c.height = 32;
  const g = c.getContext('2d');
  const grad = g.createLinearGradient(0, 0, 128, 0);
  grad.addColorStop(0.00, 'rgba(255,255,255,0)');
  grad.addColorStop(0.22, 'rgba(255,255,255,0.55)');
  grad.addColorStop(0.50, 'rgba(255,255,255,1)');
  grad.addColorStop(0.78, 'rgba(255,255,255,0.55)');
  grad.addColorStop(1.00, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 4, 128, 24);
  // Soften the ends vertically too, so it fades to a point.
  g.globalCompositeOperation = 'destination-in';
  const mask = g.createLinearGradient(0, 0, 0, 32);
  mask.addColorStop(0.0, 'rgba(255,255,255,0)');
  mask.addColorStop(0.5, 'rgba(255,255,255,1)');
  mask.addColorStop(1.0, 'rgba(255,255,255,0)');
  g.fillStyle = mask;
  g.fillRect(0, 0, 128, 32);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps = false;
  tex.minFilter = THREE.LinearFilter;
  return tex;
}

const PARTICLE_VERT = /* glsl */`
attribute vec3 aCenter;
attribute vec3 aColor;
attribute float aAlpha;
attribute float aSize;
attribute float aStretch;
attribute float aRotation;
varying vec2 vUv;
varying vec3 vColor;
varying float vAlpha;

void main() {
  vUv = uv;
  vColor = aColor;
  vAlpha = aAlpha;

  // Billboard in view space, rotated on screen. A streak is the same quad
  // stretched along its own axis, which is why the x scale carries aStretch.
  vec4 center = viewMatrix * vec4(aCenter, 1.0);
  float c = cos(aRotation);
  float s = sin(aRotation);
  vec2 corner = vec2(position.x * aSize * aStretch, position.y * aSize);
  corner = vec2(corner.x * c - corner.y * s, corner.x * s + corner.y * c);
  center.xy += corner;
  gl_Position = projectionMatrix * center;
}
`;

const PARTICLE_FRAG = /* glsl */`
uniform sampler2D tCard;
varying vec2 vUv;
varying vec3 vColor;
varying float vAlpha;

void main() {
  vec4 tex = texture2D(tCard, vUv);
  float a = tex.a * vAlpha;
  if (a < 0.004) discard;
  gl_FragColor = vec4(vColor * tex.rgb, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

const RING_VERT = /* glsl */`
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

// A drawn ring: hard outer and inner edges, a hatch band between them, and a
// little unevenness so it reads as ink on paper rather than a maths preset.
const RING_FRAG = /* glsl */`
uniform vec3 uColor;
uniform float uOpacity;
uniform float uAge;
uniform float uHatch;
varying vec2 vUv;

float hash12(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

void main() {
  vec2 p = vUv - 0.5;
  float r = length(p) * 2.0;
  float ang = atan(p.y, p.x);

  // 1.0 on the ring band, 0 outside, with a wobbling radius.
  float wob = (hash12(vec2(floor(ang * 14.0), 3.0)) - 0.5) * 0.055
            + (hash12(vec2(floor(ang * 30.0), 7.0)) - 0.5) * 0.03;
  float outer = 0.98 + wob * (0.5 + uAge);
  float inner = 0.80 + wob;
  float band = smoothstep(outer, outer - 0.035, r) * smoothstep(inner, inner + 0.035, r);

  // Hatching inside the band, thickening as the ring ages.
  float hatchAxis = step(0.5, fract((p.x + p.y) * 26.0));
  float hatch = mix(1.0, 0.55, hatchAxis * uHatch);

  float a = band * uOpacity * hatch;
  if (a < 0.004) discard;
  gl_FragColor = vec4(uColor, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

export function createEffects({ scene, camera, ground } = {}) {
  if (!scene) throw new Error('createEffects needs a scene');

  const rng = mulberry32(0x5eed1e);
  const group = new THREE.Group();
  group.name = 'rsw-effects';
  group.userData.rswEffects = true;
  scene.add(group);

  const groundAt = typeof ground === 'function' ? ground : () => 0;

  let quality = 2;
  let enabled = true;
  let disposed = false;
  let preset = 'Golden';
  let caps = { glow: MAX_GLOW, solid: MAX_SOLID, streak: MAX_STREAK };

  // ---------------------------------------------------------------- pools --
  // A pool is a fixed set of parallel typed arrays plus an instance mesh.
  // `alive` counts contiguous live records; dead records are swapped to the
  // tail so every update loop is a straight run of live particles.

  function makePool(name, cap, blend, texture, isStreak) {
    const geometry = new THREE.InstancedBufferGeometry();
    const base = new THREE.PlaneGeometry(1, 1);
    geometry.index = base.index;
    geometry.attributes.position = base.attributes.position;
    geometry.attributes.uv = base.attributes.uv;
    // The instanced geometry owns the quad now. Disposing the source plane
    // would free the very buffers it shares, so only drop the wrapper. The
    // geometry itself is disposed in dispose().
    base.index = null;
    base.attributes = {};

    const aCenter = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3);
    const aColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3);
    const aAlpha = new THREE.InstancedBufferAttribute(new Float32Array(cap), 1);
    const aSize = new THREE.InstancedBufferAttribute(new Float32Array(cap), 1);
    const aStretch = new THREE.InstancedBufferAttribute(new Float32Array(cap), 1);
    const aRotation = new THREE.InstancedBufferAttribute(new Float32Array(cap), 1);
    for (const attr of [aCenter, aColor, aAlpha, aSize, aStretch, aRotation]) {
      attr.setUsage(THREE.DynamicDrawUsage);
    }
    geometry.setAttribute('aCenter', aCenter);
    geometry.setAttribute('aColor', aColor);
    geometry.setAttribute('aAlpha', aAlpha);
    geometry.setAttribute('aSize', aSize);
    geometry.setAttribute('aStretch', aStretch);
    geometry.setAttribute('aRotation', aRotation);
    geometry.instanceCount = 0;

    const material = new THREE.ShaderMaterial({
      uniforms: { tCard: { value: texture } },
      vertexShader: PARTICLE_VERT,
      fragmentShader: PARTICLE_FRAG,
      transparent: true,
      depthWrite: false,
      depthTest: true,
      blending: blend,
    });

    const mesh = new THREE.Mesh(geometry, material);
    mesh.frustumCulled = false;
    mesh.renderOrder = blend === THREE.AdditiveBlending ? 6 : 5;
    mesh.name = name;
    group.add(mesh);

    const pool = {
      cap,
      geometry,
      mesh,
      streak: !!isStreak,
      count: 0,
      // Particle state, parallel arrays. One object per slot would allocate.
      px: new Float32Array(cap), py: new Float32Array(cap), pz: new Float32Array(cap),
      vx: new Float32Array(cap), vy: new Float32Array(cap), vz: new Float32Array(cap),
      cr: new Float32Array(cap), cg: new Float32Array(cap), cb: new Float32Array(cap),
      size0: new Float32Array(cap), size1: new Float32Array(cap),
      rot: new Float32Array(cap), rotV: new Float32Array(cap),
      life: new Float32Array(cap), age: new Float32Array(cap),
      alpha0: new Float32Array(cap), alpha1: new Float32Array(cap),
      drag: new Float32Array(cap), gravity: new Float32Array(cap),
      bounce: new Float32Array(cap), floorY: new Float32Array(cap),
      swirl: new Float32Array(cap), curve: new Uint8Array(cap),
    };
    return pool;
  }

  const cardTex = cardTexture();
  const streakTex = streakTexture();

  let glowPool = makePool('fx-glow', MAX_GLOW, THREE.AdditiveBlending, cardTex, false);
  let solidPool = makePool('fx-alpha', MAX_SOLID, THREE.NormalBlending, cardTex, false);
  let streakPool = makePool('fx-streak', MAX_STREAK, THREE.AdditiveBlending, streakTex, true);

  // ---------------------------------------------------------------- rings --
  const ringGeometry = new THREE.RingGeometry(0.5, 1.0, 44, 1);
  const rings = [];
  for (let i = 0; i < MAX_RINGS; i++) {
    const material = new THREE.ShaderMaterial({
      uniforms: {
        uColor: { value: new THREE.Color(0xfff0d8) },
        uOpacity: { value: 0 },
        uAge: { value: 0 },
        uHatch: { value: 0.7 },
      },
      vertexShader: RING_VERT,
      fragmentShader: RING_FRAG,
      transparent: true,
      depthWrite: false,
      depthTest: true,
      side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(ringGeometry, material);
    mesh.visible = false;
    mesh.frustumCulled = false;
    mesh.renderOrder = 4;
    group.add(mesh);
    rings.push({ mesh, material, active: false, age: 0, life: 0.34, radius: 1, rise: 0 });
  }

  // ---------------------------------------------------------------- spawn --
  function presetNow() { return PRESETS[preset] || PRESETS.Noon; }

  function spawn(pool, opts) {
    if (!enabled || disposed) return null;
    const cap = Math.min(pool.cap, caps[pool.streak ? 'streak' : (pool === glowPool ? 'glow' : 'solid')]);
    const i = pool.count;
    if (i >= cap) return null; // full: drop the newest, never steal a live one

    pool.px[i] = opts.x; pool.py[i] = opts.y; pool.pz[i] = opts.z;
    pool.vx[i] = opts.vx || 0; pool.vy[i] = opts.vy || 0; pool.vz[i] = opts.vz || 0;
    pool.cr[i] = opts.r; pool.cg[i] = opts.g; pool.cb[i] = opts.b;
    pool.size0[i] = opts.size0;
    pool.size1[i] = opts.size1 !== undefined ? opts.size1 : opts.size0;
    pool.rot[i] = opts.rot || 0;
    pool.rotV[i] = opts.rotV || 0;
    pool.life[i] = opts.life;
    pool.age[i] = 0;
    pool.alpha0[i] = opts.alpha0 !== undefined ? opts.alpha0 : 1;
    pool.alpha1[i] = opts.alpha1 !== undefined ? opts.alpha1 : 0;
    pool.drag[i] = opts.drag !== undefined ? opts.drag : 1.4;
    pool.gravity[i] = opts.gravity !== undefined ? opts.gravity : 1;
    pool.bounce[i] = opts.bounce || 0;
    pool.floorY[i] = opts.floorY !== undefined ? opts.floorY : -1e9;
    pool.swirl[i] = opts.swirl || 0;
    pool.curve[i] = opts.curve || CURVE_FADE;
    pool.count++;
    return i;
  }

  function kill(pool, i) {
    if (pool.count <= 0 || i < 0 || i >= pool.count) return;
    const last = pool.count - 1;
    if (i !== last) {
      pool.px[i] = pool.px[last]; pool.py[i] = pool.py[last]; pool.pz[i] = pool.pz[last];
      pool.vx[i] = pool.vx[last]; pool.vy[i] = pool.vy[last]; pool.vz[i] = pool.vz[last];
      pool.cr[i] = pool.cr[last]; pool.cg[i] = pool.cg[last]; pool.cb[i] = pool.cb[last];
      pool.size0[i] = pool.size0[last]; pool.size1[i] = pool.size1[last];
      pool.rot[i] = pool.rot[last]; pool.rotV[i] = pool.rotV[last];
      pool.life[i] = pool.life[last]; pool.age[i] = pool.age[last];
      pool.alpha0[i] = pool.alpha0[last]; pool.alpha1[i] = pool.alpha1[last];
      pool.drag[i] = pool.drag[last]; pool.gravity[i] = pool.gravity[last];
      pool.bounce[i] = pool.bounce[last]; pool.floorY[i] = pool.floorY[last];
      pool.swirl[i] = pool.swirl[last]; pool.curve[i] = pool.curve[last];
    }
    pool.count--;
  }

  // ----------------------------------------------------------------- step --
  // A rough swirl field. Three sines beat a noise texture here: no fetch, no
  // allocation, and the motion reads as drifting air rather than turbulence.
  function stepPool(pool, dt, time, gravity) {
    if (pool.count <= 0) return;
    const {
      px, py, pz, vx, vy, vz, size0, size1, rot, rotV, life, age,
      alpha0, alpha1, drag, gravity: gmul, bounce, floorY, swirl, curve,
    } = pool;

    // Read the live count every step: kill() shrinks the pool and moves the
    // last live slot into the gap, so a cached length would step past the end
    // and drive pool.count negative.
    for (let i = 0; i < pool.count; i++) {
      age[i] += dt;
      if (age[i] >= life[i]) { kill(pool, i); i--; continue; }

      // Pause the world: dt is already clamped by the caller.
      if (swirl[i] !== 0) {
        const s = swirl[i];
        vx[i] += Math.sin(py[i] * 2.3 + time * 1.1 + pz[i]) * s * dt;
        vz[i] += Math.sin(px[i] * 1.9 - time * 0.9 + py[i]) * s * dt;
        vy[i] += Math.sin(px[i] * 1.3 + pz[i] * 1.7 + time * 0.7) * s * 0.4 * dt;
      }

      vy[i] -= gravity * gmul[i] * dt;

      // Exponential drag, frame-rate independent.
      const d = Math.exp(-drag[i] * dt);
      vx[i] *= d; vy[i] *= d; vz[i] *= d;

      px[i] += vx[i] * dt;
      py[i] += vy[i] * dt;
      pz[i] += vz[i] * dt;

      // Ground contact, on the spot's plane, not a per-particle terrain query.
      if (bounce[i] > 0 && py[i] < floorY[i]) {
        py[i] = floorY[i];
        if (vy[i] < 0) vy[i] = -vy[i] * bounce[i];
        vx[i] *= 0.72; vz[i] *= 0.72;
        if (Math.abs(vy[i]) < 0.25) vy[i] = 0;
      }

      rot[i] += rotV[i] * dt;
    }
  }

  function writePool(pool) {
    const { geometry } = pool;
    const count = Math.max(0, Math.min(pool.cap, Math.floor(Number(pool.count) || 0)));
    if (count !== pool.count) pool.count = count;
    if (count === 0) {
      geometry.instanceCount = 0;
      return;
    }
    const aCenter = geometry.attributes.aCenter;
    const aColor = geometry.attributes.aColor;
    const aAlpha = geometry.attributes.aAlpha;
    const aSize = geometry.attributes.aSize;
    const aStretch = geometry.attributes.aStretch;
    const aRotation = geometry.attributes.aRotation;
    const cArr = aCenter.array, colArr = aColor.array;
    const sArr = aSize.array, rArr = aRotation.array, alArr = aAlpha.array;
    const stArr = aStretch.array;

    for (let i = 0; i < count; i++) {
      const t = pool.age[i] / pool.life[i];
      // Alpha curves.
      let a;
      if (pool.curve[i] === CURVE_POP) {
        a = t < 0.35 ? 1 : 1 - (t - 0.35) / 0.65;
      } else {
        a = Math.min(1, t * 7) * (1 - t * t);
      }
      const alpha = pool.alpha0[i] + (pool.alpha1[i] - pool.alpha0[i]) * t;
      const size = pool.size0[i] + (pool.size1[i] - pool.size0[i]) * t;
      const s3 = i * 3;
      cArr[s3] = pool.px[i]; cArr[s3 + 1] = pool.py[i]; cArr[s3 + 2] = pool.pz[i];
      colArr[s3] = pool.cr[i]; colArr[s3 + 1] = pool.cg[i]; colArr[s3 + 2] = pool.cb[i];
      alArr[i] = Math.max(0, alpha * a);
      sArr[i] = size;
      // A streak stretches along its own velocity, so it reads as a thrown
      // spark rather than a dot. Cards stay square.
      stArr[i] = pool.streak ? Math.min(4.5, 1 + Math.hypot(pool.vx[i], pool.vy[i], pool.vz[i]) * 0.7) : 1;
      rArr[i] = pool.rot[i];
    }
    aCenter.needsUpdate = true;
    aColor.needsUpdate = true;
    aAlpha.needsUpdate = true;
    aSize.needsUpdate = true;
    aStretch.needsUpdate = true;
    aRotation.needsUpdate = true;
    geometry.instanceCount = count;
  }

  // ------------------------------------------------------------- emitters --

  function tinted(hex, amount) {
    _c.set(hex === undefined ? 0xffffff : hex);
    if (amount !== undefined && amount !== 1) _c.multiplyScalar(amount);
    return _c;
  }

  /**
   * Dust: kicked-up ground. Rises, drifts, slows and fades.
   */
  function dust(point, opts = {}) {
    if (!enabled || !point) return;
    const p = presetNow();
    const count = Math.round((opts.count || 16) * QUALITY_FACTOR[quality]);
    const radius = opts.radius !== undefined ? opts.radius : 0.35;
    const power = opts.power !== undefined ? opts.power : 1.1;
    const life = opts.life || 1.15;
    const col = tinted(opts.color !== undefined ? opts.color : p.dust);
    const r = col.r, g = col.g, b = col.b;
    const floor = opts.floorY !== undefined ? opts.floorY : groundAt(point.x, point.z);

    for (let i = 0; i < count; i++) {
      const ang = rng() * Math.PI * 2;
      const rad = rng() * radius;
      const speed = (0.35 + rng() * 0.85) * power;
      spawn(solidPool, {
        x: point.x + Math.cos(ang) * rad,
        y: point.y + 0.04 + rng() * 0.10,
        z: point.z + Math.sin(ang) * rad,
        vx: Math.cos(ang) * speed,
        vy: 0.28 + rng() * 0.55 * power,
        vz: Math.sin(ang) * speed,
        r, g, b,
        size0: 0.10 + rng() * 0.10,
        size1: 0.34 + rng() * 0.34,
        rot: rng() * Math.PI * 2,
        rotV: (rng() - 0.5) * 1.6,
        life: life * (0.7 + rng() * 0.6),
        alpha0: 0.30 + rng() * 0.16,
        alpha1: 0,
        drag: 2.2,
        gravity: 0.16,
        swirl: 0.5,
        floorY: floor,
        bounce: 0,
      });
    }
  }

  /**
   * Sparks: a metal strike. Fast, ballistic, bright, bouncing off the ground.
   */
  function sparks(point, normal, opts = {}) {
    if (!enabled || !point) return;
    const p = presetNow();
    const count = Math.round((opts.count || 18) * QUALITY_FACTOR[quality]);
    const n = normal || _up;
    const power = opts.power !== undefined ? opts.power : 3.4;
    const floor = opts.floorY !== undefined ? opts.floorY : groundAt(point.x, point.z);
    const warm = opts.cool ? [0.55, 0.80, 1.0] : [1.0, 0.78, 0.36];
    const glowAmt = p.glow;

    for (let i = 0; i < count; i++) {
      // A cone around the surface normal.
      const spread = 0.55;
      const vx = n.x * power + (rng() - 0.5) * power * spread;
      const vy = n.y * power + (rng() - 0.5) * power * spread + 1.2;
      const vz = n.z * power + (rng() - 0.5) * power * spread;
      spawn(streakPool, {
        x: point.x, y: point.y, z: point.z,
        vx, vy, vz,
        r: warm[0] * glowAmt, g: warm[1] * glowAmt, b: warm[2] * glowAmt,
        size0: 0.16 + rng() * 0.14,
        size1: 0.07 + rng() * 0.06,
        // The streak points along its own velocity, projected on screen.
        rot: Math.atan2(vx, vy),
        rotV: (rng() - 0.5) * 2.0,
        life: 0.35 + rng() * 0.40,
        alpha0: 1,
        alpha1: 0.15,
        drag: 1.10,
        gravity: 1.0,
        bounce: 0.34,
        floorY: floor,
        curve: CURVE_POP,
      });
    }
  }

  /**
   * Gravel chips: small dark cards thrown off a wheel or a bail.
   */
  function gravel(point, opts = {}) {
    if (!enabled || !point) return;
    const count = Math.round((opts.count || 14) * QUALITY_FACTOR[quality]);
    const power = opts.power !== undefined ? opts.power : 2.6;
    const life = opts.life || 0.9;
    const floor = opts.floorY !== undefined ? opts.floorY : groundAt(point.x, point.z);
    const col = tinted(opts.color !== undefined ? opts.color : 0x9a9186);
    const r = col.r, g = col.g, b = col.b;

    for (let i = 0; i < count; i++) {
      const ang = rng() * Math.PI * 2;
      const sp = (0.6 + rng()) * power;
      const i0 = spawn(solidPool, {
        x: point.x, y: point.y + 0.05, z: point.z,
        vx: Math.cos(ang) * sp, vy: 1.0 + rng() * power, vz: Math.sin(ang) * sp,
        r, g, b,
        size0: 0.035 + rng() * 0.035,
        size1: 0.030 + rng() * 0.030,
        rot: rng() * Math.PI * 2,
        rotV: (rng() - 0.5) * 12,
        life: life * (0.75 + rng() * 0.5),
        alpha0: 0.9, alpha1: 0.25,
        drag: 0.35,
        gravity: 1.0,
        bounce: 0.28,
        floorY: floor,
        curve: CURVE_POP,
      });
      if (i0 === null) return;
    }
  }

  /**
   * Water: a splash crown that falls back under gravity.
   */
  function splash(point, opts = {}) {
    if (!enabled || !point) return;
    const p = presetNow();
    const count = Math.round((opts.count || 22) * QUALITY_FACTOR[quality]);
    const power = opts.power !== undefined ? opts.power : 2.1;
    const col = tinted(opts.color !== undefined ? opts.color : p.wet);
    const r = col.r, g = col.g, b = col.b;

    for (let i = 0; i < count; i++) {
      const ang = rng() * Math.PI * 2;
      const sp = (0.5 + rng() * 0.9) * power;
      spawn(solidPool, {
        x: point.x, y: point.y + 0.06, z: point.z,
        vx: Math.cos(ang) * sp, vy: 1.4 + rng() * 2.0, vz: Math.sin(ang) * sp,
        r, g, b,
        size0: 0.07 + rng() * 0.06,
        size1: 0.05 + rng() * 0.05,
        rot: rng() * Math.PI * 2,
        rotV: (rng() - 0.5) * 5,
        life: 0.55 + rng() * 0.45,
        alpha0: 0.75, alpha1: 0.15,
        drag: 0.8,
        gravity: 1.0,
        floorY: point.y - 0.4, // sits in the surface, not on it
        curve: CURVE_POP,
      });
    }
  }

  /**
   * Embers: a rising, swirling loop for a campfire or a burning crate.
   * Returns a handle with stop(); call update() yourself each frame.
   */
  function embers(point, opts = {}) {
    const scale = opts.scale !== undefined ? opts.scale : 1;
    const baseRate = opts.rate !== undefined ? opts.rate : 14;
    const life = opts.life || 1.4;
    const origin = { x: point.x, y: point.y, z: point.z };
    let acc = 0;
    let live = true;
    return {
      update(dt) {
        if (!live || !enabled) return;
        // Rate and tint read live, so governor steps and preset changes
        // reach emitters that were created earlier (campfires).
        acc += baseRate * QUALITY_FACTOR[quality] * dt;
        const glow = presetNow().glow;
        while (acc >= 1) {
          acc -= 1;
          const ang = rng() * Math.PI * 2;
          spawn(glowPool, {
            x: origin.x + Math.cos(ang) * 0.14 * scale,
            y: origin.y + 0.05,
            z: origin.z + Math.sin(ang) * 0.14 * scale,
            vx: Math.cos(ang) * 0.16, vy: 0.55 + rng() * 0.5, vz: Math.sin(ang) * 0.16,
            r: 1.0 * glow, g: 0.62 * glow, b: 0.24 * glow,
            size0: 0.055 * scale, size1: 0.012 * scale,
            life: life * (0.6 + rng() * 0.7),
            alpha0: 1, alpha1: 0.4,
            drag: 0.55,
            gravity: -0.22,
            swirl: 1.6,
            curve: CURVE_POP,
          });
        }
      },
      stop() { live = false; },
    };
  }

  /**
   * Smoke: a slow, buoyant plume. Returns the same handle shape as embers().
   */
  function smoke(point, opts = {}) {
    const scale = opts.scale !== undefined ? opts.scale : 1;
    const baseRate = opts.rate !== undefined ? opts.rate : 7;
    const life = opts.life || 3.0;
    const origin = { x: point.x, y: point.y, z: point.z };
    let acc = 0;
    let live = true;
    return {
      update(dt) {
        if (!live || !enabled) return;
        acc += baseRate * QUALITY_FACTOR[quality] * dt;
        const col = tinted(opts.color !== undefined ? opts.color : presetNow().smoke);
        const r = col.r, g = col.g, b = col.b;
        while (acc >= 1) {
          acc -= 1;
          spawn(solidPool, {
            x: origin.x + (rng() - 0.5) * 0.3 * scale,
            y: origin.y,
            z: origin.z + (rng() - 0.5) * 0.3 * scale,
            vx: (rng() - 0.5) * 0.2, vy: 0.42 + rng() * 0.25, vz: (rng() - 0.5) * 0.2,
            r, g, b,
            size0: 0.28 * scale, size1: 1.25 * scale,
            rot: rng() * Math.PI * 2,
            rotV: (rng() - 0.5) * 0.5,
            life: life * (0.75 + rng() * 0.5),
            alpha0: 0.26, alpha1: 0,
            drag: 0.55,
            gravity: -0.10,
            swirl: 0.9,
          });
        }
      },
      stop() { live = false; },
    };
  }

  /**
   * A comic impact ring, flat on a surface. Scales out fast and fades on a
   * hard ease, so it reads as one drawn beat rather than a soft shockwave.
   */
  function ring(point, opts = {}) {
    if (!enabled || !point) return;
    let slot = null;
    for (const r of rings) { if (!r.active) { slot = r; break; } }
    if (!slot) return;

    const normal = opts.normal || _up;
    slot.active = true;
    slot.age = 0;
    slot.life = opts.life || 0.34;
    slot.radius = opts.radius !== undefined ? opts.radius : 1.1;
    slot.rise = opts.rise !== undefined ? opts.rise : 0;

    slot.mesh.visible = true;
    slot.mesh.position.copy(point);
    slot.mesh.position.y += 0.035;
    // Lie the ring's +Z along the surface normal.
    _q.setFromUnitVectors(_fwd, _v.copy(normal).normalize());
    slot.mesh.quaternion.copy(_q);
    slot.mesh.scale.setScalar(0.35);

    _c.set(opts.color !== undefined ? opts.color : 0xfff2d8);
    slot.material.uniforms.uColor.value.copy(_c);
    slot.material.uniforms.uOpacity.value = opts.opacity !== undefined ? opts.opacity : 0.9;
    slot.material.uniforms.uAge.value = 0;
    slot.material.uniforms.uHatch.value = opts.hatch !== undefined ? opts.hatch : 0.75;
  }

  /**
   * A one-call impact: ring, dust, and gravel or sparks, picked by surface.
   * This is the function a game hook calls, not the individual emitters.
   */
  function impact(point, opts = {}) {
    if (!enabled || !point) return;
    const kind = opts.kind || 'ground';
    const power = opts.power !== undefined ? opts.power : 1;
    const normal = opts.normal || _up;
    const strength = clamp(power / 3, 0.25, 1.4);

    ring(point, {
      radius: (kind === 'metal' ? 0.65 : 1.0) * power,
      normal,
      color: kind === 'water' ? 0xd7e8f0 : (kind === 'metal' ? 0xffe6b0 : 0xfff2d8),
    });
    if (kind === 'water') {
      splash(point, { count: 26, power: 1.4 + power * 0.7 });
      dust(point, { count: 8, power: 0.6, color: 0xdfeef5, life: 0.8 });
    } else if (kind === 'metal') {
      sparks(point, normal, { count: 22 * strength, power: 2.6 + power });
      dust(point, { count: 5, power: 0.5, life: 0.6 });
    } else {
      dust(point, { count: 10 + 14 * strength, power: 0.7 + power * 0.5 });
      if (power > 1.5) gravel(point, { count: 8 + power * 3, power: 1.6 + power * 0.5 });
    }
  }

  // ----------------------------------------------------------- juice hooks --
  // Ink-and-watercolor bursts for skate/combat feel. Counts come from
  // juiceBurstRecipe so phone quality stays inside the existing pool caps.
  // Scratch records are reused: the hot path never allocates a spawn object.
  const _juiceSpawn = {
    x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0,
    r: 1, g: 1, b: 1, size0: 0.1, size1: 0.2,
    rot: 0, rotV: 0, life: 0.4, alpha0: 0.6, alpha1: 0,
    drag: 1.6, gravity: 0.2, bounce: 0, floorY: -1e9, swirl: 0.3, curve: 0,
  };
  const _juiceDir = { x: 0, y: 1, z: 0 };

  function juiceSpawn(pool, x, y, z, vx, vy, vz, r, g, b, size0, size1, life, alpha0, curve, streak, floorY) {
    _juiceSpawn.x = x; _juiceSpawn.y = y; _juiceSpawn.z = z;
    _juiceSpawn.vx = vx; _juiceSpawn.vy = vy; _juiceSpawn.vz = vz;
    _juiceSpawn.r = r; _juiceSpawn.g = g; _juiceSpawn.b = b;
    _juiceSpawn.size0 = size0; _juiceSpawn.size1 = size1;
    _juiceSpawn.rot = rng() * Math.PI * 2;
    _juiceSpawn.rotV = (rng() - 0.5) * (streak ? 2.2 : 1.4);
    _juiceSpawn.life = life;
    _juiceSpawn.alpha0 = alpha0;
    _juiceSpawn.alpha1 = 0;
    _juiceSpawn.drag = streak ? 0.55 : 2.0;
    _juiceSpawn.gravity = streak ? 0.15 : 0.18;
    _juiceSpawn.bounce = 0;
    _juiceSpawn.floorY = floorY !== undefined ? floorY : groundAt(x, z);
    _juiceSpawn.swirl = streak ? 0 : 0.35;
    _juiceSpawn.curve = curve;
    return spawn(pool, _juiceSpawn);
  }

  function asphaltDust(point, opts = {}, kindHint) {
    if (!enabled || !point) return;
    const rec = juiceBurstRecipe((kindHint || opts.kind) === 'push' ? 'push' : 'land', quality);
    const count = opts.count !== undefined ? Math.round(opts.count * QUALITY_FACTOR[quality]) : rec.count;
    const floor = opts.floorY !== undefined ? opts.floorY : groundAt(point.x, point.z);
    for (let i = 0; i < count; i++) {
      const ang = rng() * Math.PI * 2;
      const rad = rng() * (opts.radius !== undefined ? opts.radius : 0.32);
      const speed = (0.28 + rng() * 0.7) * rec.power;
      juiceSpawn(
        solidPool,
        point.x + Math.cos(ang) * rad,
        point.y + 0.04 + rng() * 0.08,
        point.z + Math.sin(ang) * rad,
        Math.cos(ang) * speed,
        0.22 + rng() * 0.4 * rec.power,
        Math.sin(ang) * speed,
        rec.r, rec.g, rec.b,
        0.09 + rng() * 0.08,
        0.28 + rng() * 0.26,
        rec.life * (0.7 + rng() * 0.5),
        0.28 + rng() * 0.14,
        CURVE_FADE,
        false,
        floor,
      );
    }
  }

  function grindSparks(point, normal, opts = {}) {
    if (!enabled || !point) return;
    const rec = juiceBurstRecipe('grind', quality);
    const n = normal || _up;
    sparks(point, n, {
      count: opts.count !== undefined ? opts.count : rec.sparks,
      power: opts.power !== undefined ? opts.power : rec.power,
      floorY: opts.floorY,
    });
    const streaks = rec.streaks;
    for (let i = 0; i < streaks; i++) {
      const ang = rng() * Math.PI * 2;
      juiceSpawn(
        streakPool,
        point.x, point.y + 0.04, point.z,
        Math.cos(ang) * rec.power * 0.7,
        0.6 + rng() * 1.4,
        Math.sin(ang) * rec.power * 0.7,
        rec.r, rec.g, rec.b,
        0.035, 0.02,
        rec.life * (0.7 + rng() * 0.5),
        0.95,
        CURVE_POP,
        true,
      );
    }
  }

  function inkSplash(point, opts = {}, hallowHint) {
    if (!enabled || !point) return;
    const hallow = hallowHint || !!opts.hallow;
    const rec = juiceBurstRecipe(hallow ? 'hallow' : 'ink', quality);
    const dx = opts.dirX !== undefined ? opts.dirX : 0;
    const dz = opts.dirZ !== undefined ? opts.dirZ : 1;
    const len = Math.hypot(dx, dz) || 1;
    _juiceDir.x = dx / len;
    _juiceDir.z = dz / len;
    ring(point, {
      radius: opts.radius !== undefined ? opts.radius : 0.72,
      color: hallow ? 0x8a70c4 : 0xc45a4a,
      life: 0.28,
      hatch: 0.85,
    });
    for (let i = 0; i < rec.count; i++) {
      const spread = (rng() - 0.5) * 1.1;
      const cs = Math.cos(spread), sn = Math.sin(spread);
      const fx = _juiceDir.x * cs - _juiceDir.z * sn;
      const fz = _juiceDir.x * sn + _juiceDir.z * cs;
      const speed = (0.8 + rng() * 1.4) * rec.power;
      const wash = i % 3 === 0;
      juiceSpawn(
        solidPool,
        point.x, point.y + 0.08, point.z,
        fx * speed, 0.35 + rng() * 0.7, fz * speed,
        wash ? rec.r2 : rec.r, wash ? rec.g2 : rec.g, wash ? rec.b2 : rec.b,
        0.07 + rng() * 0.06,
        0.16 + rng() * 0.12,
        rec.life * (0.65 + rng() * 0.5),
        wash ? 0.42 : 0.78,
        CURVE_FADE,
        false,
      );
    }
    for (let i = 0; i < rec.streaks; i++) {
      juiceSpawn(
        streakPool,
        point.x, point.y + 0.1, point.z,
        _juiceDir.x * rec.power * (1.1 + rng()),
        0.2 + rng() * 0.5,
        _juiceDir.z * rec.power * (1.1 + rng()),
        rec.r2, rec.g2, rec.b2,
        0.04, 0.018,
        0.18 + rng() * 0.1,
        0.8,
        CURVE_POP,
        true,
      );
    }
  }

  function speedLines(point, dir, opts = {}) {
    if (!enabled || !point) return;
    const intensity = clamp(opts.intensity !== undefined ? opts.intensity : 1, 0, 1);
    if (intensity <= 0.02) return;
    const rec = juiceBurstRecipe('speed', quality);
    const dx = dir && Number.isFinite(dir.x) ? dir.x : 0;
    const dz = dir && Number.isFinite(dir.z) ? dir.z : 1;
    const len = Math.hypot(dx, dz) || 1;
    const fx = dx / len, fz = dz / len;
    const count = Math.max(1, Math.round(rec.streaks * intensity));
    for (let i = 0; i < count; i++) {
      const side = (rng() - 0.5) * 1.4;
      juiceSpawn(
        streakPool,
        point.x - fx * (0.4 + rng() * 0.8) + (-fz) * side,
        point.y + 0.4 + rng() * 0.9,
        point.z - fz * (0.4 + rng() * 0.8) + fx * side,
        -fx * (4.5 + intensity * 3),
        (rng() - 0.5) * 0.2,
        -fz * (4.5 + intensity * 3),
        rec.r, rec.g, rec.b,
        0.03, 0.012,
        rec.life * (0.7 + rng() * 0.5),
        0.22 + intensity * 0.28,
        CURVE_POP,
        true,
      );
    }
  }

  function juiceBurst(kind, point, opts = {}) {
    if (!enabled || !point) return;
    const k = String(kind || 'land');
    if (k === 'grind') grindSparks(point, opts.normal, opts);
    else if (k === 'ink' || k === 'melee' || k === 'hallow') {
      inkSplash(point, opts, k === 'hallow');
    } else if (k === 'speed') speedLines(point, opts.dir, opts);
    else asphaltDust(point, opts, k === 'push' ? 'push' : 'land');
  }

  // ------------------------------------------------------- camera scraping --
  const scrape = { active: false, cool: 0 };

  /**
   * Wall scrape while riding: when the camera drops into the ground it is
   * jammed against geometry, and a small spark/dust burst says so instead of
   * the view just popping. Returns true while scraping. Call it once per frame
   * with that frame's dt.
   */
  function cameraWall(cam, dt = 0.016) {
    if (!enabled || !cam) return false;
    scrape.cool -= dt;
    const back = cam.getWorldDirection(_v);
    const px = cam.position.x - back.x * 0.9;
    const py = cam.position.y - back.y * 0.9;
    const pz = cam.position.z - back.z * 0.9;
    const dy = groundAt(px, pz);
    const below = py - dy;
    if (below > 0.05 || scrape.cool > 0) { scrape.active = false; return false; }
    scrape.active = true;
    if (scrape.cool < -0.02) {
      scrape.cool = 0.10;
      sparks({ x: px, y: dy + 0.25, z: pz }, _up, { count: 5, power: 1.6, floorY: dy });
      dust({ x: px, y: dy, z: pz }, { count: 4, power: 0.6, floorY: dy, life: 0.7 });
    }
    return true;
  }

  // ----------------------------------------------------------------- tick --
  let clock = 0;

  function update(dt, t) {
    if (disposed) return;
    const step = clamp(dt || 0, 0, 0.05);
    clock += step;

    for (const r of rings) {
      if (!r.active) continue;
      r.age += step;
      const k = r.age / r.life;
      if (k >= 1) {
        r.active = false;
        r.mesh.visible = false;
        continue;
      }
      const ease = 1 - Math.pow(1 - k, 2.2);
      r.mesh.scale.setScalar(0.35 + ease * r.radius);
      r.mesh.position.y += r.rise * step;
      r.material.uniforms.uAge.value = k;
      r.material.uniforms.uOpacity.value = (1 - k) * (1 - k) * 0.9;
    }

    const gravity = preset === 'Night' ? 9.0 : 9.4;
    stepPool(glowPool, step, clock, gravity);
    stepPool(solidPool, step, clock, gravity);
    stepPool(streakPool, step, clock, gravity);

    writePool(glowPool);
    writePool(solidPool);
    writePool(streakPool);
  }

  // -------------------------------------------------------------- quality --
  function setQuality(level) {
    if (disposed) return;
    quality = clamp(Math.round(Number(level) || 0), 0, 2);
    const c = QUALITY_CAPS[quality];
    caps = { glow: c.glow, solid: c.solid, streak: c.streak };
    // Drop anything over the new cap, oldest slots at the tail.
    for (const pool of [glowPool, solidPool, streakPool]) {
      const cap = caps[pool.streak ? 'streak' : (pool === glowPool ? 'glow' : 'solid')];
      while (pool.count > cap) pool.count--;
    }
  }

  function setPreset(name) {
    if (PRESETS[name]) preset = name;
  }

  function setEnabled(on) {
    enabled = !!on;
    group.visible = enabled;
  }

  function clear() {
    glowPool.count = 0;
    solidPool.count = 0;
    streakPool.count = 0;
    for (const r of rings) { r.active = false; r.mesh.visible = false; }
    writePool(glowPool);
    writePool(solidPool);
    writePool(streakPool);
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    scene.remove(group);
    ringGeometry.dispose();
    for (const r of rings) r.material.dispose();
    for (const pool of [glowPool, solidPool, streakPool]) {
      pool.mesh.geometry.dispose();
      pool.mesh.material.dispose();
    }
    cardTex.dispose();
    streakTex.dispose();
    glowPool = solidPool = streakPool = null;
  }

  function debug() {
    return {
      enabled,
      quality,
      preset,
      glow: glowPool ? glowPool.count : 0,
      solid: solidPool ? solidPool.count : 0,
      streak: streakPool ? streakPool.count : 0,
      ringCap: MAX_RINGS,
      caps: { ...caps, total: caps.glow + caps.solid + caps.streak },
      live: (glowPool ? glowPool.count : 0) + (solidPool ? solidPool.count : 0)
        + (streakPool ? streakPool.count : 0),
      scraping: scrape.active,
    };
  }

  return {
    group,
    update,
    dust,
    sparks,
    gravel,
    splash,
    embers,
    smoke,
    ring,
    impact,
    asphaltDust,
    grindSparks,
    inkSplash,
    speedLines,
    juiceBurst,
    cameraWall,
    clear,
    setQuality,
    setPreset,
    setEnabled,
    dispose,
    debug,
  };
}

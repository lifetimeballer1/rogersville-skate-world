// VFX slice 5: comic sprite VFX from one small sprite sheet.
//
// One 256x256 canvas sheet (4x4 cells of 64 px) holds every shape: gradient
// puffs, ink outlines, star bursts, impact rings, muzzle flash, sparks, smoke
// and rain rings. One pooled instanced billboard mesh draws all of them in a
// single draw call and one texture tap. No image files, no addons, no
// per-hit allocations: every sprite record lives in fixed typed arrays, and a
// full pool drops the newest spawn instead of growing.
//
// Phone budget: quality 1 caps live sprites at 420 total (quality 0 at 180);
// quality 2 keeps 900. Every effect kind still shows at quality 0, sparser.
// Spawns are colour-tinted per time of day, like vfx.js.
//
// API (world is THREE Y-up: x, y up, z = -mapY, same as vfx.js):
//   const sprites = createComicSprites({ scene, camera, ground? });
//   sprites.footstep(x, y, z, strength)        // footstep dust puff
//   sprites.landingDust(x, y, z, power)        // landing dust ring
//   sprites.impactStar(x, y, z, size)          // star burst + impact ring
//   sprites.muzzleFlash(x, y, z, dirX, dirZ)   // muzzle flash + sparks
//   sprites.hitSparks(x, y, z, count, power)   // hit sparks
//   sprites.raidDust(x, y, z, power)           // raid dust puff burst
//   sprites.fireSmoke(x, y, z, scale)          // handle: { update(dt), stop() }
//   sprites.fireEmbers(x, y, z, scale)         // handle: { update(dt), stop() }
//   sprites.rainSplashes(sp, groundMapAt)      // weather_teeth splash pool
//   sprites.rainSplash(x, y, z, radius)        // one splash ring sprite
//   sprites.update(dt)                         // once per frame
//   sprites.setQuality(0 | 1 | 2)
//   sprites.setPreset('Dawn' | 'Noon' | ...)
//   sprites.clear() / dispose() / debug()

import * as THREE from 'three';

export const COMIC_SHEET = Object.freeze({
  size: 256, cols: 4, rows: 4, cell: 64, count: 16,
});

// Stable cell order in the sheet (left to right, top to bottom).
export const COMIC_SPRITES = Object.freeze({
  dust: 0, dustB: 1, star: 2, ring: 3,
  muzzle: 4, spark: 5, smoke: 6, ember: 7,
  rainRing: 8, drop: 9, puff: 10, burst: 11,
  dot: 12, emberB: 13, wisp: 14, smokeB: 15,
});

export const COMIC_KINDS = Object.freeze([
  'footstep', 'landing', 'impactStar', 'muzzle', 'hitSparks',
  'fireSmoke', 'fireEmbers', 'raidDust', 'rainSplash', 'bloodSplatter',
]);

export const COMIC_PHONE_SPRITE_BUDGET = 420;
const QUALITY_CAPS = [180, COMIC_PHONE_SPRITE_BUDGET, 900];
const MAX_SPRITES = 900;
const QUALITY_FACTOR = [0.35, 0.6, 1];

// S6: comic VFX sizes in world metres (read at 390 px phone framing).
export const COMIC_SIZES = Object.freeze({
  impactStar: Object.freeze([0.9, 1.3]),      // star burst quad at full size
  landingDustRing: Object.freeze([0.7, 1.1]), // overall landing dust ring diameter
  muzzleFlash: 0.45,                          // muzzle flash quad at full size
  muzzleSparks: 5,                            // spark sprites per shot
  fireSmokePuff: Object.freeze([1.2, 1.8]),   // smoke puff quad at full size
  fireSmokeRateMax: 6,                        // smoke puffs per second, hard cap
  rainSplash: Object.freeze([0.12, 0.22]),    // rain ring quad at full size
});

export function comicCapsForQuality(level) {
  const q = Math.min(2, Math.max(0, Math.round(Number(level) || 0)));
  return { quality: q, cap: QUALITY_CAPS[q], drawCalls: 1, sheetTaps: 1 };
}

// Pure size mappers (S6), exported so headless tests can check the ranges.
export function comicImpactStarSize(size) {
  const s = clamp(Number(size) || 1, 0.4, 2.4);
  // Floor at 0.95 so the visible peak stays inside the 0.9-1.3 m window.
  return clamp(0.95 * s, 0.95, COMIC_SIZES.impactStar[1]);
}
export function comicLandingRingSize(power) {
  const p = clamp(Number(power) || 1, 0.3, 2.2);
  return clamp(0.62 + 0.34 * p, COMIC_SIZES.landingDustRing[0], COMIC_SIZES.landingDustRing[1]);
}
export function comicRainSplashSize(radius) {
  const r = clamp(Number(radius) || 0.16, 0.04, 0.6);
  const t = clamp((r - 0.08) / 0.28, 0, 1);
  return COMIC_SIZES.rainSplash[0]
    + (COMIC_SIZES.rainSplash[1] - COMIC_SIZES.rainSplash[0]) * t;
}

// S6 tints. Day puffs warm sand #E8D9C3, night smoke slate #5B6566 with
// warm #F5D9A0 embers, storm dust dark #3D403C. Rain rings take the S5
// variant rain colour (setRainLook), with a desaturated fallback.
const TINT_SAND = [232 / 255, 217 / 255, 195 / 255];       // #E8D9C3
const TINT_SLATE = [91 / 255, 101 / 255, 102 / 255];       // #5B6566
const TINT_EMBER = [245 / 255, 217 / 255, 160 / 255];      // #F5D9A0
const TINT_STORM_DUST = [61 / 255, 64 / 255, 60 / 255];    // #3D403C
const TINT_RAIN_FALLBACK = [199 / 255, 211 / 255, 216 / 255]; // #C7D3D8
const TINT_NIGHT_RAIN = [126 / 255, 143 / 255, 160 / 255]; // #7E8FA0
const PRESETS = {
  Dawn:   { dust: TINT_SAND, smoke: [0.64, 0.63, 0.60], ember: [1.00, 0.70, 0.36], spark: [1.00, 0.86, 0.55], wet: TINT_RAIN_FALLBACK },
  Noon:   { dust: TINT_SAND, smoke: [0.68, 0.67, 0.64], ember: [1.00, 0.62, 0.25], spark: [1.00, 0.84, 0.50], wet: TINT_RAIN_FALLBACK },
  Golden: { dust: TINT_SAND, smoke: [0.70, 0.65, 0.59], ember: [1.00, 0.60, 0.22], spark: [1.00, 0.82, 0.48], wet: TINT_RAIN_FALLBACK },
  Dusk:   { dust: [0.80, 0.73, 0.68], smoke: [0.57, 0.55, 0.53], ember: [1.00, 0.58, 0.24], spark: [1.00, 0.78, 0.46], wet: TINT_RAIN_FALLBACK },
  Night:  { dust: [0.66, 0.70, 0.76], smoke: TINT_SLATE, ember: TINT_EMBER, spark: [1.00, 0.78, 0.44], wet: TINT_NIGHT_RAIN },
};
// Per-variant overrides on top of the time-of-day preset (S6).
const VARIANT_TINTS = {
  storm: { dust: TINT_STORM_DUST },
  moonlitNight: { smoke: TINT_SLATE, ember: TINT_EMBER },
};

function rgbHex(c) {
  const b = (v) => Math.round(clamp(v, 0, 1) * 255).toString(16).padStart(2, '0');
  return '#' + b(c[0]) + b(c[1]) + b(c[2]);
}
// Keep rain rings desaturated: pull any colour with saturation above 0.28
// toward its own luminance, so a ring can never read as saturated cyan.
function calmRainColor(r, g, b) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
  const c = mx - mn;
  const sat = mx > 0 ? c / mx : 0;
  if (sat <= 0.28) return [r, g, b];
  const lum = 0.2126 * r + 0.7152 * g + 0.0722 * b;
  const target = 0.25;
  // Scale chroma so (max - min) / max lands on the target after the move.
  const denom = c - target * (mx - lum);
  const k = denom > 1e-6 ? clamp((target * lum) / denom, 0, 1) : 0;
  return [
    clamp(lum + (r - lum) * k, 0, 1),
    clamp(lum + (g - lum) * k, 0, 1),
    clamp(lum + (b - lum) * k, 0, 1),
  ];
}

const INK = 'rgba(26,21,17,0.96)';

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

// ------------------------------------------------------------- sprite sheet --
// Every cell is drawn in grayscale with a dark ink outline. The instance colour
// tints it, so one sheet serves dust, fire, sparks, smoke and water.
function drawSheetCanvas() {
  const c = document.createElement('canvas');
  c.width = c.height = COMIC_SHEET.size;
  const g = c.getContext('2d');
  g.clearRect(0, 0, c.width, c.height);
  const S = COMIC_SHEET.cell;

  function grad(r0, r1, stops) {
    const gr = g.createRadialGradient(0, 0, r0, 0, 0, r1);
    for (const [at, col] of stops) gr.addColorStop(at, col);
    return gr;
  }
  function inCell(idx, fn) {
    const col = idx % COMIC_SHEET.cols;
    const row = Math.floor(idx / COMIC_SHEET.cols);
    g.save();
    g.translate(col * S + S / 2, row * S + S / 2);
    fn();
    g.restore();
  }
  function poly(pts, fill, lw = 3.2) {
    g.beginPath();
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      if (i === 0) g.moveTo(p[0], p[1]); else g.lineTo(p[0], p[1]);
    }
    g.closePath();
    g.fillStyle = fill;
    g.fill();
    if (lw > 0) {
      g.lineWidth = lw;
      g.strokeStyle = INK;
      g.stroke();
    }
  }
  function blobPath(radius, lobes, phase, squash = 1) {
    const pts = [];
    const n = 30;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const wob = 1 + 0.10 * Math.sin(a * lobes + phase) + 0.05 * Math.sin(a * (lobes + 3) + phase * 2);
      pts.push([Math.cos(a) * radius * wob, Math.sin(a) * radius * wob * squash]);
    }
    return pts;
  }
  function puff(cellIdx, radius, lobes, phase, dark = 0.66) {
    inCell(cellIdx, () => {
      poly(blobPath(radius, lobes, phase),
        grad(radius * 0.05, radius * 1.08, [
          [0.0, 'rgba(255,255,255,1)'],
          [0.52, `rgba(${Math.round(228 - dark * 40)},${Math.round(224 - dark * 40)},${Math.round(216 - dark * 40)},1)`],
          [0.86, `rgba(${Math.round(176 - dark * 50)},${Math.round(172 - dark * 50)},${Math.round(164 - dark * 50)},1)`],
          [1.0, 'rgba(112,108,100,1)'],
        ]), 3.4);
    });
  }
  function star(cellIdx, points, outer, inner, stretchX = 1, stretchY = 1, phase = 0, lw = 3.0) {
    inCell(cellIdx, () => {
      const pts = [];
      const n = points * 2;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2 + phase;
        const r = i % 2 === 0 ? outer : inner;
        pts.push([Math.cos(a) * r * stretchX, Math.sin(a) * r * stretchY]);
      }
      poly(pts, grad(0, outer, [
        [0.0, 'rgba(255,255,255,1)'],
        [0.50, 'rgba(248,246,238,1)'],
        [1.0, 'rgba(206,202,192,1)'],
      ]), lw);
    });
  }

  // 0, 1: comic dust puffs (gradient fill + ink outline).
  puff(COMIC_SPRITES.dust, 25, 7, 0.4, 0.62);
  puff(COMIC_SPRITES.dustB, 22, 6, 1.7, 0.72);
  // 2: star burst.
  star(COMIC_SPRITES.star, 8, 28, 11, 1, 1, 0.18, 3.4);
  // 3: impact ring (white band between two ink edges + hatch ticks).
  inCell(COMIC_SPRITES.ring, () => {
    g.beginPath(); g.arc(0, 0, 20, 0, Math.PI * 2);
    g.lineWidth = 9; g.strokeStyle = 'rgba(255,253,246,1)'; g.stroke();
    g.beginPath(); g.arc(0, 0, 24.5, 0, Math.PI * 2);
    g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.arc(0, 0, 15.5, 0, Math.PI * 2);
    g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.lineWidth = 1.6; g.strokeStyle = INK;
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2 + 0.12;
      g.beginPath();
      g.moveTo(Math.cos(a) * 17, Math.sin(a) * 17);
      g.lineTo(Math.cos(a + 0.10) * 22, Math.sin(a + 0.10) * 22);
      g.stroke();
    }
  });
  // 4: muzzle flash (jagged cone star pointing +X).
  inCell(COMIC_SPRITES.muzzle, () => {
    const pts = [];
    const n = 14;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const r = i % 2 === 0 ? (i === 0 ? 33 : 19 + (i % 3) * 4) : 8.5;
      pts.push([Math.cos(a) * r * 1.12, Math.sin(a) * r * 0.74]);
    }
    poly(pts, grad(0, 34, [
      [0.0, 'rgba(255,255,255,1)'],
      [0.46, 'rgba(246,244,236,1)'],
      [1.0, 'rgba(196,190,176,1)'],
    ]), 2.8);
  });
  // 5: hit spark (four-point flash).
  star(COMIC_SPRITES.spark, 4, 30, 6.5, 1, 1, 0.0, 2.6);
  // 6: campfire smoke puff.
  puff(COMIC_SPRITES.smoke, 24, 5, 1.1, 0.95);
  inCell(COMIC_SPRITES.smoke, () => {
    g.beginPath(); g.arc(1, 1, 12, 0.4, Math.PI * 1.7);
    g.lineWidth = 2; g.strokeStyle = 'rgba(80,78,74,0.75)'; g.stroke();
  });
  // 7: ember flame shape.
  inCell(COMIC_SPRITES.ember, () => {
    const pts = [[0, -21], [8, -8], [11, 4], [6, 15], [0, 19], [-6, 15], [-11, 4], [-8, -8]];
    poly(pts, grad(0, 22, [
      [0.0, 'rgba(255,255,255,1)'],
      [0.55, 'rgba(242,236,224,1)'],
      [1.0, 'rgba(196,184,164,0.92)'],
    ]), 2.6);
  });
  // 8: rain splash ring (flat ripple ring with drop ticks).
  inCell(COMIC_SPRITES.rainRing, () => {
    g.beginPath();
    for (let i = 0; i < 26; i++) {
      const a = (i / 26) * Math.PI * 2;
      const x = Math.cos(a) * 23, y = Math.sin(a) * 11;
      if (i === 0) g.moveTo(x, y); else g.lineTo(x, y);
    }
    g.closePath();
    g.lineWidth = 5; g.strokeStyle = 'rgba(250,252,255,1)'; g.stroke();
    g.lineWidth = 1.8; g.strokeStyle = INK;
    g.beginPath();
    for (let i = 0; i < 26; i++) {
      const a = (i / 26) * Math.PI * 2;
      const x = Math.cos(a) * 25.5, y = Math.sin(a) * 13;
      if (i === 0) g.moveTo(x, y); else g.lineTo(x, y);
    }
    g.closePath(); g.stroke();
    for (const [tx, ty] of [[-16, -14], [15, -15], [0, -18]]) {
      g.beginPath(); g.moveTo(tx, ty); g.lineTo(tx, ty - 6); g.lineWidth = 2.4; g.stroke();
    }
  });
  // 9: water drop.
  inCell(COMIC_SPRITES.drop, () => {
    const pts = [[0, -20], [7, -5], [10, 5], [6, 15], [0, 18], [-6, 15], [-10, 5], [-7, -5]];
    poly(pts, grad(0, 22, [
      [0.0, 'rgba(255,255,255,1)'],
      [0.6, 'rgba(236,244,250,1)'],
      [1.0, 'rgba(190,204,214,1)'],
    ]), 2.4);
  });
  // 10: small footstep puff.
  puff(COMIC_SPRITES.puff, 21, 6, 0.7, 0.55);
  // 11: small burst.
  star(COMIC_SPRITES.burst, 6, 22, 8, 1, 1, 0.35, 2.6);
  // 12: solid dot.
  inCell(COMIC_SPRITES.dot, () => {
    poly(blobPath(10, 2, 0.2), grad(0, 11, [[0, 'rgba(255,255,255,1)'], [1, 'rgba(214,210,202,1)']]), 2.4);
  });
  // 13: small ember burst.
  star(COMIC_SPRITES.emberB, 5, 17, 6, 1, 1, 0.2, 2.2);
  // 14: dust wisp.
  inCell(COMIC_SPRITES.wisp, () => {
    poly(blobPath(16, 5, 0.9, 0.62), grad(0, 18, [
      [0, 'rgba(255,255,255,1)'], [0.7, 'rgba(230,226,218,1)'], [1, 'rgba(176,172,164,1)'],
    ]), 2.6);
  });
  // 15: smoke side puff.
  puff(COMIC_SPRITES.smokeB, 23, 4, 2.3, 0.88);

  return c;
}

// --------------------------------------------------------------- shaders ----
const SPRITE_VERT = /* glsl */`
attribute vec3 aCenter;
attribute vec3 aColor;
attribute float aAlpha;
attribute float aSize;
attribute float aRot;
attribute float aCell;
varying vec2 vUv;
varying vec3 vColor;
varying float vAlpha;
varying float vCell;

void main() {
  vUv = uv;
  vColor = aColor;
  vAlpha = aAlpha;
  vCell = aCell;
  vec4 center = viewMatrix * vec4(aCenter, 1.0);
  float c = cos(aRot);
  float s = sin(aRot);
  vec2 corner = position.xy * aSize;
  corner = vec2(corner.x * c - corner.y * s, corner.x * s + corner.y * c);
  center.xy += corner;
  gl_Position = projectionMatrix * center;
}
`;

const SPRITE_FRAG = /* glsl */`
uniform sampler2D tAtlas;
uniform vec2 uSheet;
varying vec2 vUv;
varying vec3 vColor;
varying float vAlpha;
varying float vCell;

void main() {
  float col = mod(vCell, uSheet.x);
  float row = floor(vCell / uSheet.x);
  vec2 uv = (vec2(col, uSheet.y - 1.0 - row) + vUv) / uSheet;
  vec4 tex = texture2D(tAtlas, uv);
  float a = tex.a * vAlpha;
  if (a < 0.004) discard;
  gl_FragColor = vec4(vColor * tex.rgb, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

// --------------------------------------------------------------- factory ----

export function createComicSprites({ scene, camera, ground } = {}) {
  if (!scene) throw new Error('createComicSprites needs a scene');

  const rng = mulberry32(0xc0ffee);
  const groundAt = typeof ground === 'function' ? ground : () => 0;

  const group = new THREE.Group();
  group.name = 'rsw-comic-sprites';
  group.userData.rswComicSprites = true;
  scene.add(group);

  let quality = 2;
  let enabled = true;
  let disposed = false;
  let preset = 'Noon';
  let variant = null;
  let rainColor = null;
  let caps = comicCapsForQuality(2);
  const stats = { spawned: 0, dropped: 0 };

  // One canvas sheet, one texture, one instanced geometry, one material.
  const sheetCanvas = drawSheetCanvas();
  const atlasTex = new THREE.CanvasTexture(sheetCanvas);
  atlasTex.colorSpace = THREE.SRGBColorSpace;
  atlasTex.generateMipmaps = false;
  atlasTex.minFilter = THREE.LinearFilter;
  atlasTex.magFilter = THREE.LinearFilter;

  const geometry = new THREE.InstancedBufferGeometry();
  const base = new THREE.PlaneGeometry(1, 1);
  geometry.index = base.index;
  geometry.attributes.position = base.attributes.position;
  geometry.attributes.uv = base.attributes.uv;
  base.index = null;
  base.attributes = {};

  function attr(cap, size) {
    const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * size), size);
    a.setUsage(THREE.DynamicDrawUsage);
    return a;
  }
  const aCenter = attr(MAX_SPRITES, 3);
  const aColor = attr(MAX_SPRITES, 3);
  const aAlpha = attr(MAX_SPRITES, 1);
  const aSize = attr(MAX_SPRITES, 1);
  const aRot = attr(MAX_SPRITES, 1);
  const aCell = attr(MAX_SPRITES, 1);
  geometry.setAttribute('aCenter', aCenter);
  geometry.setAttribute('aColor', aColor);
  geometry.setAttribute('aAlpha', aAlpha);
  geometry.setAttribute('aSize', aSize);
  geometry.setAttribute('aRot', aRot);
  geometry.setAttribute('aCell', aCell);
  geometry.instanceCount = 0;

  const material = new THREE.ShaderMaterial({
    uniforms: {
      tAtlas: { value: atlasTex },
      uSheet: { value: new THREE.Vector2(COMIC_SHEET.cols, COMIC_SHEET.rows) },
    },
    vertexShader: SPRITE_VERT,
    fragmentShader: SPRITE_FRAG,
    transparent: true,
    depthWrite: false,
    depthTest: true,
    blending: THREE.NormalBlending,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'comic-sprite-pool';
  mesh.frustumCulled = false;
  mesh.renderOrder = 7;
  group.add(mesh);

  // Fixed pool records, parallel typed arrays. Spawn overwrites a slot; hit
  // effects never allocate.
  const px = new Float32Array(MAX_SPRITES), py = new Float32Array(MAX_SPRITES), pz = new Float32Array(MAX_SPRITES);
  const vx = new Float32Array(MAX_SPRITES), vy = new Float32Array(MAX_SPRITES), vz = new Float32Array(MAX_SPRITES);
  const cr = new Float32Array(MAX_SPRITES), cg = new Float32Array(MAX_SPRITES), cb = new Float32Array(MAX_SPRITES);
  const cellA = new Float32Array(MAX_SPRITES);
  const size0 = new Float32Array(MAX_SPRITES), size1 = new Float32Array(MAX_SPRITES);
  const rotA = new Float32Array(MAX_SPRITES), rotV = new Float32Array(MAX_SPRITES);
  const lifeA = new Float32Array(MAX_SPRITES), ageA = new Float32Array(MAX_SPRITES);
  const alpha0 = new Float32Array(MAX_SPRITES), alpha1 = new Float32Array(MAX_SPRITES);
  const dragA = new Float32Array(MAX_SPRITES), gravA = new Float32Array(MAX_SPRITES);
  let count = 0;

  function capNow() { return caps.cap; }
  function qf() { return QUALITY_FACTOR[quality]; }
  function colors(kind) {
    if (kind === 'wet' && rainColor) return rainColor;
    const vt = variant && VARIANT_TINTS[variant];
    if (vt && vt[kind]) return vt[kind];
    return (PRESETS[preset] || PRESETS.Noon)[kind];
  }
  function setVariant(id) {
    variant = id && VARIANT_TINTS[id] ? id : null;
  }
  function setRainLook(hex) {
    if (typeof hex !== 'number' || !Number.isFinite(hex)) { rainColor = null; return; }
    const n = Math.max(0, Math.min(0xffffff, Math.round(hex)));
    rainColor = calmRainColor(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
  }

  function spawn(x, y, z, sx, sy, sz, r, g, b, cell, s0, s1, rot, rv, life, a0, a1, drag, grav) {
    if (!enabled || disposed) return -1;
    if (count >= capNow()) { stats.dropped++; return -1; }
    const i = count++;
    px[i] = x; py[i] = y; pz[i] = z;
    vx[i] = sx; vy[i] = sy; vz[i] = sz;
    cr[i] = r; cg[i] = g; cb[i] = b;
    cellA[i] = cell;
    size0[i] = s0; size1[i] = s1;
    rotA[i] = rot; rotV[i] = rv;
    lifeA[i] = life; ageA[i] = 0;
    alpha0[i] = a0; alpha1[i] = a1;
    dragA[i] = drag; gravA[i] = grav;
    stats.spawned++;
    return i;
  }

  function kill(i) {
    const last = --count;
    if (i === last) return;
    px[i] = px[last]; py[i] = py[last]; pz[i] = pz[last];
    vx[i] = vx[last]; vy[i] = vy[last]; vz[i] = vz[last];
    cr[i] = cr[last]; cg[i] = cg[last]; cb[i] = cb[last];
    cellA[i] = cellA[last];
    size0[i] = size0[last]; size1[i] = size1[last];
    rotA[i] = rotA[last]; rotV[i] = rotV[last];
    lifeA[i] = lifeA[last]; ageA[i] = ageA[last];
    alpha0[i] = alpha0[last]; alpha1[i] = alpha1[last];
    dragA[i] = dragA[last]; gravA[i] = gravA[last];
  }

  // ------------------------------------------------------------ effect kinds --

  // Footstep dust: two or three tiny puffs that kick up and fade.
  function footstep(x, y, z, strength = 1) {
    if (!enabled || disposed) return;
    const col = colors('dust');
    const s = clamp(strength, 0.3, 1.8);
    const n = Math.max(1, Math.round(3 * qf()));
    for (let i = 0; i < n; i++) {
      const a = rng() * Math.PI * 2;
      const cell = i % 2 ? COMIC_SPRITES.dustB : COMIC_SPRITES.puff;
      spawn(x + Math.cos(a) * 0.08, y + 0.03, z + Math.sin(a) * 0.08,
        Math.cos(a) * 0.25 * s, 0.22 + rng() * 0.22, Math.sin(a) * 0.25 * s,
        col[0], col[1], col[2], cell,
        0.10 * s, 0.30 * s, rng() * Math.PI * 2, (rng() - 0.5) * 1.2,
        0.36 + rng() * 0.22, 0.55, 0, 2.2, 0.06);
    }
  }

  // Landing dust: a ring of puffs around the feet, stronger on hard falls.
  // S6: overall ring diameter 0.7-1.1 m, puffs sized from that diameter.
  function landingDust(x, y, z, power = 1) {
    if (!enabled || disposed) return;
    const col = colors('dust');
    const p = clamp(power, 0.3, 2.2);
    const ring = comicLandingRingSize(p);
    const n = Math.max(2, Math.round(9 * qf()));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rng() * 0.5;
      const rad = ring * (0.12 + rng() * 0.20);
      const sp = (0.45 + rng() * 0.8) * p * (ring / 1.0);
      const cell = i % 3 === 0 ? COMIC_SPRITES.dustB : COMIC_SPRITES.dust;
      spawn(x + Math.cos(a) * rad, y + 0.04 + rng() * 0.08, z + Math.sin(a) * rad,
        Math.cos(a) * sp, 0.18 + rng() * 0.34 * p, Math.sin(a) * sp,
        col[0], col[1], col[2], cell,
        ring * 0.20, ring * (0.36 + rng() * 0.12), rng() * Math.PI * 2, (rng() - 0.5) * 1.6,
        0.48 + rng() * 0.26, 0.62, 0, 2.0, 0.08);
    }
  }

  // Impact star: a drawn star burst plus an expanding ink ring.
  // S6: the star quad grows to 0.9-1.3 m at full size.
  function impactStar(x, y, z, size = 1) {
    if (!enabled || disposed) return;
    const s = clamp(size, 0.4, 2.4);
    const sp = colors('spark');
    const starEnd = comicImpactStarSize(s);
    spawn(x, y + 0.05, z, 0, 0.10, 0,
      sp[0], sp[1], sp[2], COMIC_SPRITES.star,
      starEnd * 0.72, starEnd, rng() * Math.PI * 2, 0,
      0.17, 1, 0, 0, 0);
    spawn(x, y + 0.02, z, 0, 0.02, 0,
      0.98, 0.95, 0.86, COMIC_SPRITES.ring,
      0.35 * s, 1.55 * s, rng() * Math.PI * 2, 0,
      0.30, 0.85, 0, 0, 0);
    const n = quality >= 1 ? 4 : 2;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rng() * 0.6;
      const v = 1.2 + rng() * 1.2;
      spawn(x, y + 0.06, z,
        Math.cos(a) * v, 0.5 + rng() * 0.9, Math.sin(a) * v,
        sp[0], sp[1], sp[2], i % 2 ? COMIC_SPRITES.burst : COMIC_SPRITES.spark,
        0.13 * s, 0.05 * s, a, 0,
        0.22 + rng() * 0.10, 0.95, 0, 0.4, 1.6);
    }
  }

  // Muzzle flash: bright jagged flash at the barrel (0.45 m) plus 5 sparks.
  // S6: the 5 sparks show at every quality, including the Q0 floor.
  function muzzleFlash(x, y, z, dirX = 0, dirZ = -1) {
    if (!enabled || disposed) return;
    let dx = Number(dirX) || 0, dz = Number(dirZ) || 0;
    const dl = Math.hypot(dx, dz) || 1;
    dx /= dl; dz /= dl;
    const sp = colors('spark');
    const flash = COMIC_SIZES.muzzleFlash;
    spawn(x + dx * 0.20, y + 0.02, z + dz * 0.20, dx * 0.6, 0.15, dz * 0.6,
      1.0, 0.88, 0.60, COMIC_SPRITES.muzzle,
      flash * 0.67, flash, Math.atan2(dx, dz), 0,
      0.075, 1, 0.2, 0, 0);
    spawn(x + dx * 0.12, y, z + dz * 0.12, 0, 0.05, 0,
      0.94, 0.92, 0.84, COMIC_SPRITES.ring,
      0.14, 0.32, 0, 0,
      0.10, 0.7, 0, 0, 0);
    for (let i = 0; i < COMIC_SIZES.muzzleSparks; i++) {
      const side = (i % 2 ? 1 : -1) * (0.25 + rng() * 0.55);
      const spread = 0.8 + rng() * 0.9;
      spawn(x + dx * 0.16, y, z + dz * 0.16,
        dx * (2.2 + rng() * 1.2) - dz * side * spread, 0.4 + rng() * 0.8, dz * (2.2 + rng() * 1.2) + dx * side * spread,
        sp[0], sp[1], sp[2], i % 3 === 0 ? COMIC_SPRITES.dot : COMIC_SPRITES.spark,
        0.12, 0.04, rng() * Math.PI * 2, 0,
        0.12 + rng() * 0.10, 1, 0.2, 0.8, 1.0);
    }
  }

  // Hit sparks: a small star pop plus thrown spark stars.
  function hitSparks(x, y, z, count = 6, power = 1) {
    if (!enabled || disposed) return;
    const sp = colors('spark', 'spark');
    const n = Math.max(1, Math.round(clamp(count, 1, 12) * Math.max(0.5, qf())));
    const p = clamp(power, 0.4, 1.8);
    spawn(x, y, z, 0, 0.10, 0,
      sp[0], sp[1], sp[2], COMIC_SPRITES.star,
      0.24 * p, 0.46 * p, rng() * Math.PI * 2, 0,
      0.14, 0.95, 0, 0, 0);
    for (let i = 0; i < n; i++) {
      const a = rng() * Math.PI * 2;
      const el = 0.15 + rng() * 0.8;
      const v = (1.8 + rng() * 2.0) * p;
      const cell = i % 3 === 0 ? COMIC_SPRITES.dot : (i % 3 === 1 ? COMIC_SPRITES.burst : COMIC_SPRITES.spark);
      spawn(x, y, z,
        Math.cos(a) * v, el * v, Math.sin(a) * v,
        sp[0], sp[1], sp[2], cell,
        0.14 * p, 0.04 * p, a, (rng() - 0.5) * 6,
        0.20 + rng() * 0.16, 0.95, 0.1, 1.0, 1.8);
    }
  }

  // Comic-ink blood/damage burst: dark red daubs + a short ink ring.
  // Reuses the existing sheet cells (no extra texture or draw call).
  function bloodSplatter(x, y, z, power = 1) {
    if (!enabled || disposed) return;
    const p = clamp(power, 0.35, 2.0);
    const n = Math.max(2, Math.round(7 * qf()));
    spawn(x, y + 0.04, z, 0, 0.04, 0,
      0.42, 0.06, 0.05, COMIC_SPRITES.ring,
      0.22 * p, 0.78 * p, rng() * Math.PI * 2, 0,
      0.22, 0.80, 0, 0, 0);
    for (let i = 0; i < n; i++) {
      const a = rng() * Math.PI * 2;
      const v = (0.7 + rng() * 1.4) * p;
      const cell = i % 3 === 0 ? COMIC_SPRITES.burst : (i % 2 ? COMIC_SPRITES.puff : COMIC_SPRITES.drop);
      spawn(x, y + 0.08, z,
        Math.cos(a) * v, 0.35 + rng() * 0.9 * p, Math.sin(a) * v,
        0.48 + rng() * 0.10, 0.05, 0.04, cell,
        0.10 * p, 0.22 * p, a, (rng() - 0.5) * 4,
        0.28 + rng() * 0.18, 0.88, 0, 1.1, 1.6);
    }
  }

  // Raid dust: wide dark puffs for raiders arriving or stomping about.
  function raidDust(x, y, z, power = 1) {
    if (!enabled || disposed) return;
    const col = colors('dust');
    const sm = colors('smoke');
    const p = clamp(power, 0.3, 2.4);
    const n = Math.max(3, Math.round(9 * qf()));
    for (let i = 0; i < n; i++) {
      const a = rng() * Math.PI * 2;
      const rad = rng() * 0.9 * p;
      const v = (0.35 + rng() * 0.75) * p;
      const mixSmoke = i % 3 === 0 ? 1 : 0;
      const r = mixSmoke ? sm[0] * 0.82 : col[0] * 0.86;
      const g = mixSmoke ? sm[1] * 0.82 : col[1] * 0.84;
      const b = mixSmoke ? sm[2] * 0.82 : col[2] * 0.82;
      spawn(x + Math.cos(a) * rad, y + 0.04 + rng() * 0.12, z + Math.sin(a) * rad,
        Math.cos(a) * v, 0.18 + rng() * 0.32 * p, Math.sin(a) * v,
        r, g, b, mixSmoke ? COMIC_SPRITES.smokeB : (i % 2 ? COMIC_SPRITES.dust : COMIC_SPRITES.wisp),
        0.22 * p, (0.62 + rng() * 0.22) * Math.min(1.5, p), rng() * Math.PI * 2, (rng() - 0.5) * 1.2,
        0.55 + rng() * 0.30, 0.55, 0, 1.8, 0.05);
    }
  }

  // Campfire smoke: a slow comic puff plume (returns an emitter handle).
  function fireSmoke(x, y, z, scale = 1) {
    const sc = clamp(scale, 0.4, 2.5);
    let acc = 0, live = true;
    return {
      update(dt) {
        if (!live || !enabled || disposed) return;
        // S6: puff rate stays at or under 6 per second (4/s at quality 2).
        const rate = Math.min(COMIC_SIZES.fireSmokeRateMax, 4.0 * qf());
        acc += rate * clamp(Number(dt) || 0, 0, 0.05);
        const col = colors('smoke');
        while (acc >= 1) {
          acc -= 1;
          const cell = rng() < 0.5 ? COMIC_SPRITES.smoke : (rng() < 0.5 ? COMIC_SPRITES.smokeB : COMIC_SPRITES.puff);
          // S6: each puff grows to 1.2-1.8 m (times the emitter scale).
          const puff = (COMIC_SIZES.fireSmokePuff[0]
            + rng() * (COMIC_SIZES.fireSmokePuff[1] - COMIC_SIZES.fireSmokePuff[0])) * sc;
          spawn(x + (rng() - 0.5) * 0.36 * sc, y + rng() * 0.1, z + (rng() - 0.5) * 0.36 * sc,
            (rng() - 0.5) * 0.20, 0.42 + rng() * 0.28, (rng() - 0.5) * 0.20,
            col[0], col[1], col[2], cell,
            puff * 0.35, puff, rng() * Math.PI * 2, (rng() - 0.5) * 0.45,
            1.25 + rng() * 0.75, 0.46, 0, 0.45, -0.10);
        }
      },
      stop() { live = false; },
    };
  }

  // Campfire embers: small warm flame/star sprites rising (emitter handle).
  function fireEmbers(x, y, z, scale = 1) {
    const sc = clamp(scale, 0.4, 2.5);
    let acc = 0, live = true;
    return {
      update(dt) {
        if (!live || !enabled || disposed) return;
        acc += 9.5 * qf() * clamp(Number(dt) || 0, 0, 0.05);
        const col = colors('ember');
        while (acc >= 1) {
          acc -= 1;
          const a = rng() * Math.PI * 2;
          const cell = rng() < 0.45 ? COMIC_SPRITES.emberB : (rng() < 0.8 ? COMIC_SPRITES.ember : COMIC_SPRITES.burst);
          // S6: use the preset/variant ember tint as-is so night embers
          // read the warm #F5D9A0 daub, not a boosted white-yellow.
          spawn(x + Math.cos(a) * 0.14 * sc, y + 0.02, z + Math.sin(a) * 0.14 * sc,
            Math.cos(a) * 0.22, 0.70 + rng() * 0.55, Math.sin(a) * 0.22,
            col[0], col[1], col[2], cell,
            0.13 * sc, 0.035 * sc, a, (rng() - 0.5) * 3,
            0.55 + rng() * 0.55, 0.95, 0.25, 0.55, -0.25);
        }
      },
      stop() { live = false; },
    };
  }

  // One rain splash ring at a map-frame point (world x, y, z).
  // S6: ring quad expands to 0.12-0.22 m and follows the variant rain
  // colour set through setRainLook (S5 rain data), never saturated cyan.
  function rainSplash(x, y, z, radius = 0.16) {
    if (!enabled || disposed) return;
    const col = colors('wet');
    const sz = comicRainSplashSize(radius);
    spawn(x, y + 0.04, z, 0, 0.04, 0,
      col[0], col[1], col[2], COMIC_SPRITES.rainRing,
      sz * 0.65, sz, rng() * Math.PI * 2, 0,
      0.26 + rng() * 0.10, 0.78, 0, 0, 0.02);
  }

  // Drive rain splash sprites from the weather_teeth splash pool. Splash
  // records are map-frame (sp.x, sp.y); groundMapAt(x, y) gives the world Y.
  // sp.dt (from weather_teeth) or frameDt: at low frame rates a splash can be a frame
  // old before it is drawn; widen the "fresh" window by the frame step so a
  // splash still spawns its ring on the first rendered frame.
  function rainSplashes(sp, groundMapAt, frameDt) {
    if (!enabled || disposed || !sp || !sp.activeCount) return;
    const cap = capNow();
    const limit = Math.min(sp.activeCount, 70);
    const rainCap = Math.floor(cap * 0.6);
    const dtS = Number(frameDt) > 0 ? Number(frameDt) : Number(sp.dt) || 0;
    const fresh = 0.05 + (dtS > 0 ? Math.min(0.12, dtS) * 1.05 : 0);
    for (let i = 0; i < limit; i++) {
      if (count >= rainCap) break;
      const age = Number(sp.age[i]) || 0;
      if (age > fresh) continue;
      const x = Number(sp.x[i]) || 0;
      const yMap = Number(sp.y[i]) || 0;
      const gy = typeof groundMapAt === 'function' ? groundMapAt(x, yMap) : 0;
      const r = Math.max(0.08, Number(sp.maxRadius && sp.maxRadius[i]) || 0.16);
      rainSplash(x, Number.isFinite(gy) ? gy : 0, -yMap, r);
      // A single drop tick joins some splashes.
      if (rng() < 0.35 && count < rainCap) {
        const col = colors('wet');
        spawn(x + (rng() - 0.5) * 0.1, (Number.isFinite(gy) ? gy : 0) + 0.05, -yMap + (rng() - 0.5) * 0.1,
          0, 0.55 + rng() * 0.3, 0,
          col[0], col[1], col[2], COMIC_SPRITES.drop,
          0.09, 0.06, rng() * 0.6 - 0.3, 0,
          0.20 + rng() * 0.08, 0.85, 0, 0.4, 1.6);
      }
    }
  }

  // ------------------------------------------------------------------ tick ----
  function write() {
    if (count === 0) { geometry.instanceCount = 0; return; }
    const cArr = aCenter.array, colArr = aColor.array, alArr = aAlpha.array;
    const sArr = aSize.array, rArr = aRot.array, cellArr = aCell.array;
    for (let i = 0; i < count; i++) {
      const t = clamp(ageA[i] / lifeA[i], 0, 1);
      const a = Math.min(1, t * 8) * (1 - t * t);
      const alpha = (alpha0[i] + (alpha1[i] - alpha0[i]) * t) * a;
      const size = size0[i] + (size1[i] - size0[i]) * t;
      const k = i * 3;
      cArr[k] = px[i]; cArr[k + 1] = py[i]; cArr[k + 2] = pz[i];
      colArr[k] = cr[i]; colArr[k + 1] = cg[i]; colArr[k + 2] = cb[i];
      alArr[i] = Math.max(0, alpha);
      sArr[i] = size;
      rArr[i] = rotA[i];
      cellArr[i] = cellA[i];
    }
    aCenter.needsUpdate = true;
    aColor.needsUpdate = true;
    aAlpha.needsUpdate = true;
    aSize.needsUpdate = true;
    aRot.needsUpdate = true;
    aCell.needsUpdate = true;
    geometry.instanceCount = count;
  }

  function update(dt) {
    if (disposed) return;
    const step = clamp(Number(dt) || 0, 0, 0.05);
    for (let i = 0; i < count; i++) {
      ageA[i] += step;
      if (ageA[i] >= lifeA[i]) { kill(i); i--; continue; }
      vy[i] -= gravA[i] * step;
      const d = Math.exp(-dragA[i] * step);
      vx[i] *= d; vy[i] *= d; vz[i] *= d;
      px[i] += vx[i] * step;
      py[i] += vy[i] * step;
      pz[i] += vz[i] * step;
      rotA[i] += rotV[i] * step;
    }
    write();
  }

  function setQuality(level) {
    if (disposed) return;
    quality = clamp(Math.round(Number(level) || 0), 0, 2);
    caps = comicCapsForQuality(quality);
    while (count > caps.cap) count--;
    write();
  }

  function setPreset(name) {
    if (PRESETS[name]) preset = name;
  }

  function setEnabled(on) {
    enabled = !!on;
    group.visible = enabled;
  }

  function clear() {
    count = 0;
    stats.spawned = 0;
    stats.dropped = 0;
    write();
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    count = 0;
    scene.remove(group);
    geometry.dispose();
    material.dispose();
    atlasTex.dispose();
  }

  function debug() {
    return {
      enabled,
      quality,
      preset,
      variant,
      rainColor: rainColor ? rgbHex(rainColor) : null,
      tints: {
        dust: rgbHex(colors('dust')),
        smoke: rgbHex(colors('smoke')),
        ember: rgbHex(colors('ember')),
        wet: rgbHex(colors('wet')),
      },
      sizes: COMIC_SIZES,
      live: count,
      cap: capNow(),
      caps: { ...caps },
      sheet: { size: COMIC_SHEET.size, cols: COMIC_SHEET.cols, rows: COMIC_SHEET.rows, cell: COMIC_SHEET.cell, cells: COMIC_SHEET.count },
      drawCalls: 1,
      sheetTaps: 1,
      spawned: stats.spawned,
      dropped: stats.dropped,
      kinds: COMIC_KINDS.length,
    };
  }

  write();

  return {
    group,
    footstep,
    landingDust,
    impactStar,
    muzzleFlash,
    hitSparks,
    bloodSplatter,
    raidDust,
    fireSmoke,
    fireEmbers,
    rainSplashes,
    rainSplash,
    update,
    setQuality,
    setPreset,
    setVariant,
    setRainLook,
    setEnabled,
    clear,
    dispose,
    debug,
  };
}

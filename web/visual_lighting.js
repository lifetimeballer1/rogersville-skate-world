// Visual lighting upgrade for Rogersville Skate World.
//
// This module augments the existing sun and hemisphere light. It does not
// replace them. It adds:
//   - a cool sky fill from the side opposite the sun,
//   - a warm ground-bounce hemisphere light,
//   - tighter, higher-quality sun shadow settings,
//   - a procedural PMREM environment map for PBR reflections and ambient light.
//
// The environment map is regenerated only when setPreset() receives a new
// preset. update() is allocation-free and only moves the fill light with the
// player. Quality 0 disables the extra lights and uses the cheapest shadow
// settings; quality 2 uses the best settings.
//
// No external assets. No ray tracing. This is an approximation of bounced
// light and image-based lighting, not a GI solver.

import * as THREE from './three.module.js';
import { lampStateFor, lampLevel } from './dread.js';

const QUALITY = {
  0: {
    shadowSize: 512,
    shadowExtent: 30,
    shadowFar: 150,
    bias: -0.0008,
    normalBias: 0.05,
    radius: 1,
    envIntensity: 0,
    fillScale: 0,
    bounceScale: 0,
  },
  1: {
    shadowSize: 1024,
    shadowExtent: 38,
    shadowFar: 220,
    bias: -0.0005,
    normalBias: 0.035,
    radius: 2,
    envIntensity: 0.24,
    fillScale: 0.62,
    bounceScale: 0.75,
  },
  2: {
    shadowSize: 2048,
    shadowExtent: 40,
    shadowFar: 260,
    bias: -0.00035,
    normalBias: 0.025,
    radius: 3,
    envIntensity: 0.36,
    fillScale: 0.8,
    bounceScale: 0.92,
  },
};

// Noon is the shipped default. The game passes its own preset object, so this
// is only a safe fallback for a test page or a missing preset.
const DEFAULT_PRESET = {
  sun: 0xffd2a0,
  sunI: 3.6,
  sunPos: [-105, 82, 44],
  hemiSky: 0xaeb8b8,
  hemiGround: 0x8b7a62,
  hemiI: 0.55,
  fog: 0xd7c4a5,
  sky: 0xe9d8ba,
  exposure: 0.97,
};

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function colorFrom(value, fallback) {
  if (value && value.isColor) return value;
  if (typeof value === 'number') return new THREE.Color(value);
  return new THREE.Color(fallback);
}

// Night light cards: lamp pools, painted cones, lamp-head halos and the
// campfire flame halo. One instanced mesh draws every street lamp and one
// textured quad draws the active campfire halo: at most two draw calls, no
// real lights added, one small procedural atlas (384x128, no external art).
const NIGHT_PRESETS = { Dawn: 0.18, Noon: 0, Golden: 0.22, Dusk: 0.68, Night: 1 };
const LAMP_CARD_CAP = 64;
const Q0_LAMP_CARD_CAP = 16;
const LAMP_ATLAS_W = 384;
const LAMP_ATLAS_H = 128;
const LAMP_POOL_RADIUS = 4.8;
const LAMP_POOL_LIFT = 0.985;
const LAMP_CONE_BOTTOM = 0.96;
const LAMP_CONE_RADIUS = 0.44;
const LAMP_HALO_SIZE = 0.13;
const FLAME_HALO_SIZE = 1.35;

function cardNoise(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y);
  const fx = x - ix, fy = y - iy;
  const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  const h = (a, b) => {
    const n = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
    return n - Math.floor(n);
  };
  const a = h(ix, iy), b = h(ix + 1, iy), c = h(ix, iy + 1), d = h(ix + 1, iy + 1);
  return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy;
}

function makeLightAtlas() {
  const S = LAMP_ATLAS_H;
  const canvas = document.createElement('canvas');
  canvas.width = LAMP_ATLAS_W;
  canvas.height = LAMP_ATLAS_H;
  const ctx = canvas.getContext('2d');
  const img = ctx.createImageData(LAMP_ATLAS_W, LAMP_ATLAS_H);
  const data = img.data;
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < LAMP_ATLAS_W; x++) {
      const cell = Math.floor(x / S);
      const cx = (x % S + 0.5) / S;
      const cy = (y + 0.5) / S;
      const o = (y * LAMP_ATLAS_W + x) * 4;
      let r = 255, g = 210, b = 150, a = 0;
      if (cell === 0) {
        // Ground pool: warm oval with dry-brush dapple and a soft edge.
        const u = cx * 2 - 1, v = cy * 2 - 1;
        const edge = 1 + 0.10 * (cardNoise(u * 2.1 + 3.4, v * 2.1 + 8.2) - 0.5);
        const rad = Math.hypot(u, v) / Math.max(0.55, edge);
        const fall = Math.pow(Math.max(0, 1 - rad), 1.75);
        const dapple = 0.72 + 0.36 * cardNoise(u * 3.4 + 4.2, v * 3.4 + 9.7) + 0.14 * cardNoise(u * 7.8 + 1.1, v * 7.8 + 3.3);
        a = clamp(fall * dapple * 0.90, 0, 1);
        g = 199; b = 125;
      } else if (cell === 1) {
        // Light cone: bright at the lamp head, dry-brush streaks, fades down.
        const fall = Math.pow(Math.max(0, 1 - cy), 1.45);
        const ang = cx * Math.PI * 2;
        const n1 = cardNoise(Math.cos(ang) * 1.7 + 2.5 + cy * 0.45, Math.sin(ang) * 1.7 + 5.7 - cy * 0.3);
        const n2 = cardNoise(Math.cos(ang) * 4.3 + 8.1, Math.sin(ang) * 4.3 + 1.6 + cy * 1.3);
        const streak = 0.42 + 0.58 * n1;
        const grit = 0.86 + 0.14 * n2;
        a = clamp((0.035 + 0.965 * fall) * streak * grit * 0.66, 0, 1);
        r = 255; g = 217; b = 158;
      } else {
        // Lamp-head / flame halo: small warm core with a painted falloff.
        const u = cx * 2 - 1, v = cy * 2 - 1;
        const edge = 1 + 0.12 * (cardNoise(u * 2.6 + 6.1, v * 2.6 + 2.4) - 0.5);
        const rad = Math.hypot(u, v) / Math.max(0.5, edge);
        const fall = Math.pow(Math.max(0, 1 - rad), 2.15);
        const brush = 0.78 + 0.32 * cardNoise(u * 4.8 + 2.2, v * 4.8 + 7.4);
        a = clamp(fall * brush, 0, 1);
        r = 255; g = 231; b = 188;
      }
      data[o] = r; data[o + 1] = g; data[o + 2] = b; data[o + 3] = Math.round(a * 255);
    }
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.name = 'rsw_visual_light_atlas';
  tex.flipY = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = true;
  tex.needsUpdate = true;
  return tex;
}

function makeLampCardGeometry() {
  const pos = [];
  const uv = [];
  const tri = (a, b, c, ua, ub, uc) => {
    pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    uv.push(ua[0], ua[1], ub[0], ub[1], uc[0], uc[1]);
  };
  const quad = (p0, p1, p2, p3, u0, v0, u1, v1) => {
    tri(p0, p1, p2, [u0, v0], [u1, v0], [u1, v1]);
    tri(p0, p2, p3, [u0, v0], [u1, v1], [u0, v1]);
  };
  const pad = 0.0012;
  // Pool card (cell 0): unit quad at ground level, y = -poolLift.
  const py = -LAMP_POOL_LIFT;
  quad([-1, py, -1], [1, py, -1], [1, py, 1], [-1, py, 1], pad, pad, 1 / 3 - pad, 1 - pad);
  // Two crossed halo cards at the lamp head (cell 2).
  const h = LAMP_HALO_SIZE;
  const u2 = 2 / 3 + pad, u3 = 1 - pad;
  quad([-h, -h, 0], [h, -h, 0], [h, h, 0], [-h, h, 0], u2, pad, u3, 1 - pad);
  quad([0, -h, -h], [0, -h, h], [0, h, h], [0, h, -h], u2, pad, u3, 1 - pad);
  // Open cone (cell 1): narrow at the lamp head, widening to the pool.
  const seg = 12;
  const yTop = -0.02, yBot = -LAMP_CONE_BOTTOM;
  const rTop = 0.034, rBot = LAMP_CONE_RADIUS;
  const uA = 1 / 3 + pad, uB = 2 / 3 - pad;
  for (let i = 0; i < seg; i++) {
    const a0 = (i / seg) * Math.PI * 2, a1 = ((i + 1) / seg) * Math.PI * 2;
    const c0 = Math.cos(a0), s0 = Math.sin(a0), c1 = Math.cos(a1), s1 = Math.sin(a1);
    const t0 = [c0 * rTop, yTop, s0 * rTop];
    const t1 = [c1 * rTop, yTop, s1 * rTop];
    const b0 = [c0 * rBot, yBot, s0 * rBot];
    const b1 = [c1 * rBot, yBot, s1 * rBot];
    const u0 = uA + (i / seg) * (uB - uA);
    const u1 = uA + ((i + 1) / seg) * (uB - uA);
    tri(t0, t1, b1, [u0, pad], [u1, pad], [u1, 1 - pad]);
    tri(t0, b1, b0, [u0, pad], [u1, 1 - pad], [u0, 1 - pad]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeBoundingSphere();
  return g;
}

function makeFlameHaloGeometry() {
  const pad = 0.0012;
  const u0 = 2 / 3 + pad, u1 = 1 - pad, v0 = pad, v1 = 1 - pad;
  const pos = [-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0];
  const uv = [u0, v0, u1, v0, u1, v1, u0, v1];
  const idx = [0, 1, 2, 0, 2, 3];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeBoundingSphere();
  return g;
}

function makeCardMaterial(map, tint, gain) {
  return new THREE.ShaderMaterial({
    name: 'rsw_visual_light_card',
    transparent: true,
    depthWrite: false,
    depthTest: true,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uMap: { value: map },
      uTint: { value: new THREE.Color(tint) },
      uGain: { value: gain },
      uOpacity: { value: 0 },
    },
    vertexShader: [
      'varying vec2 vUv;',
      'void main() {',
      '  vUv = uv;',
      '#ifdef USE_INSTANCING',
      '  vec4 mv = modelViewMatrix * instanceMatrix * vec4(position, 1.0);',
      '#else',
      '  vec4 mv = modelViewMatrix * vec4(position, 1.0);',
      '#endif',
      '  gl_Position = projectionMatrix * mv;',
      '}',
    ].join('\n'),
    fragmentShader: [
      'uniform sampler2D uMap;',
      'uniform vec3 uTint;',
      'uniform float uGain;',
      'uniform float uOpacity;',
      'varying vec2 vUv;',
      'void main() {',
      '  vec4 t = texture2D(uMap, vUv);',
      '  float a = t.a * uOpacity;',
      '  if (a < 0.003) discard;',
      '  gl_FragColor = vec4(t.rgb * uTint * uGain, a);',
      '  #include <tonemapping_fragment>',
      '  #include <colorspace_fragment>',
      '}',
    ].join('\n'),
  });
}

// ---- S7 raid cards: one instanced mesh, one 5-cell atlas, one material ----
// Cells: 0 ground pool, 1 beam/cone (bright at v=1, fades along v), 2 hard
// shadow band (dark, premultiplied cut), 3 boarded-window slat gap,
// 4 soft road smear (ellipse fading to zero at every edge), 5 crescent moon
// (Q0 moon card, same crescent alpha cut as the moon canvas).
const RAID_CELLS = 6;
const RAID_CELL_PX = 128;
const RAID_ATLAS_W = RAID_CELLS * RAID_CELL_PX;
const RAID_CARD_CAP = 16;
const RAID_ATLAS = Object.freeze({ W: RAID_ATLAS_W, H: RAID_CELL_PX });
export const RAID_CARD_LIMITS = Object.freeze({ cells: RAID_CELLS, atlas: [RAID_ATLAS_W, RAID_CELL_PX], cap: RAID_CARD_CAP });

function makeRaidAtlas() {
  const S = RAID_CELL_PX;
  const canvas = document.createElement('canvas');
  canvas.width = RAID_ATLAS_W;
  canvas.height = S;
  const ctx = canvas.getContext('2d');
  const img = ctx.createImageData(RAID_ATLAS_W, S);
  const data = img.data;
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < RAID_ATLAS_W; x++) {
      const cell = Math.floor(x / S);
      const cx = (x % S + 0.5) / S;
      const cy = (y + 0.5) / S; // canvas 0 = top = uv v 1
      const v = 1 - cy;
      const o = (y * RAID_ATLAS_W + x) * 4;
      let a = 0;
      if (cell === 0) {
        // Warm ground pool: soft oval with dry-brush dapple.
        const u = cx * 2 - 1, w = cy * 2 - 1;
        const edge = 1 + 0.10 * (cardNoise(u * 2.2 + 1.7, w * 2.2 + 6.4) - 0.5);
        const rad = Math.hypot(u, w) / Math.max(0.55, edge);
        const fall = Math.pow(Math.max(0, 1 - rad), 1.6);
        const dapple = 0.74 + 0.30 * cardNoise(u * 3.6 + 2.2, w * 3.6 + 7.7) + 0.12 * cardNoise(u * 8.1 + 0.6, w * 8.1 + 4.1);
        a = clamp(fall * dapple * 0.95, 0, 1);
      } else if (cell === 1) {
        // Cone / beam: bright at the head (v=1), soft sides, streaks, fades
        // along the beam.
        const fall = 0.26 + 0.74 * Math.pow(Math.max(0, v), 1.15);
        // Cone shape: narrow at the head (v=1), widening toward the far end.
        const half = 0.10 + 0.42 * (1 - v);
        const edge = Math.min(1, Math.min(cx, 1 - cx) / Math.max(0.02, half));
        const side = edge * edge * (3 - 2 * edge);
        const streak = 0.62 + 0.38 * cardNoise(cx * 5.2 + v * 1.7 + 3.1, v * 2.4 + 1.9);
        const grit = 0.88 + 0.12 * cardNoise(cx * 11.3 + 4.4, v * 9.1 + 2.7);
        // Soft top edge: the lamp head fades in over the top 7% of the card.
        const top = Math.min(1, Math.max(0, (1 - v) / 0.07));
        a = clamp(fall * side * streak * grit * top, 0, 1);
      } else if (cell === 2) {
        // Hard shadow wedge: narrow at the fence line, wide at the road,
        // hard edge (smoothstep 0.03) so it reads as a cut shadow.
        const half = 0.10 + 0.40 * v;
        const d = Math.abs(cx - 0.5);
        a = 1 - Math.min(1, Math.max(0, (d - half) / 0.03 + 0.5));
        a = clamp(a, 0, 1) * clamp(v * 24, 0, 1) * clamp((1 - v) * 24, 0, 1);
      } else if (cell === 4) {
        // Soft road smear: long ellipse that reaches zero alpha at the quad
        // edge on every side, so there is never a hard line on the road.
        // P1: wider falloff (pow 2.8) so the edge melts into the asphalt.
        const u = cx * 2 - 1, w = cy * 2 - 1;
        const rad = Math.hypot(u, w);
        const fall = Math.pow(Math.max(0, 1 - rad), 2.8);
        const dapple = 0.86 + 0.14 * cardNoise(u * 3.1 + 5.2, w * 2.7 + 1.3);
        a = clamp(fall * dapple, 0, 1);
      } else if (cell === 5) {
        // Crescent moon: pale disc with an offset disc cut out (the same
        // silhouette as moonTexture(), anti-aliased). Colour comes per card.
        const px = cx * S, py = cy * S;
        const d1 = Math.hypot(px - 64, py - 64), d2 = Math.hypot(px - 82, py - 50);
        a = clamp((56 - d1) / 1.6, 0, 1) * clamp((d2 - 52) / 1.6, 0, 1);
      } else {
        // Window gap slat: soft rectangle with a painted slat break.
        const eu = Math.min(1, Math.min(cx, 1 - cx) / 0.14);
        const ev = Math.min(1, Math.min(cy, 1 - cy) / 0.28);
        const soft = (eu * eu * (3 - 2 * eu)) * (ev * ev * (3 - 2 * ev));
        const slat = 0.72 + 0.28 * cardNoise(cx * 6.5 + 2.3, 0.7);
        a = clamp(soft * slat, 0, 1);
      }
      data[o] = 255; data[o + 1] = 255; data[o + 2] = 255;
      data[o + 3] = Math.round(clamp(a, 0, 1) * 255);
    }
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.name = 'rsw_raid_card_atlas';
  tex.flipY = true;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = true;
  tex.needsUpdate = true;
  return tex;
}

function makeRaidCardGeometry() {
  // Unit quad centred at origin: one geometry for every card kind; the
  // instance matrix places and orients it, aCell picks the atlas cell.
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([
    -0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0,
  ], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
}

function makeRaidCardMaterial(map) {
  return new THREE.ShaderMaterial({
    name: 'rsw_raid_light_card',
    transparent: true,
    depthWrite: false,
    depthTest: true,
    // Premultiplied: glow adds and cuts a little, the dark wedge only cuts.
    blending: THREE.CustomBlending,
    blendEquation: THREE.AddEquation,
    blendSrc: THREE.OneFactor,
    blendDst: THREE.OneMinusSrcAlphaFactor,
    blendEquationAlpha: THREE.AddEquation,
    blendSrcAlpha: THREE.OneFactor,
    blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    side: THREE.DoubleSide,
    uniforms: {
      uMap: { value: map },
      uCells: { value: RAID_CELLS },
    },
    vertexShader: [
      'attribute float aCell;',
      'attribute vec3 aColor;',
      'attribute float aAlpha;',
      'uniform float uCells;',
      'varying vec2 vUv;',
      'varying vec3 vColor;',
      'varying float vAlpha;',
      'void main() {',
      '  vUv = vec2((aCell + uv.x) / uCells, uv.y);',
      '  vColor = aColor;',
      '  vAlpha = aAlpha;',
      '  vec4 mv = modelViewMatrix * instanceMatrix * vec4(position, 1.0);',
      '  gl_Position = projectionMatrix * mv;',
      '}',
    ].join('\n'),
    fragmentShader: [
      'uniform sampler2D uMap;',
      'varying vec2 vUv;',
      'varying vec3 vColor;',
      'varying float vAlpha;',
      'void main() {',
      '  vec4 t = texture2D(uMap, vUv);',
      '  float a = t.a * vAlpha;',
      '  if (a < 0.003) discard;',
      '  gl_FragColor = vec4(t.rgb * vColor, a);',
      '  #include <tonemapping_fragment>',
      '  #include <colorspace_fragment>',
      '  gl_FragColor.rgb *= a;',
      '}',
    ].join('\n'),
  });
}

function makeEnvironmentScene() {
  const envScene = new THREE.Scene();
  const uniforms = {
    uSkyTop: { value: new THREE.Color(0xaeb8b8) },
    uSkyHorizon: { value: new THREE.Color(0xd7c4a5) },
    uGround: { value: new THREE.Color(0x8b7a62) },
    uSunColor: { value: new THREE.Color(0xffd6a4) },
    uSunDir: { value: new THREE.Vector3(0, 1, 0) },
    uSunIntensity: { value: 1 },
    uNight: { value: 0 },
  };
  const material = new THREE.ShaderMaterial({
    name: 'rsw_visual_lighting_env',
    side: THREE.BackSide,
    depthWrite: false,
    depthTest: false,
    uniforms,
    vertexShader: [
      'varying vec3 vWorldDir;',
      'void main() {',
      '  vec4 world = modelMatrix * vec4(position, 1.0);',
      '  vWorldDir = normalize(world.xyz);',
      '  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);',
      '}',
    ].join('\n'),
    fragmentShader: [
      'uniform vec3 uSkyTop;',
      'uniform vec3 uSkyHorizon;',
      'uniform vec3 uGround;',
      'uniform vec3 uSunColor;',
      'uniform vec3 uSunDir;',
      'uniform float uSunIntensity;',
      'uniform float uNight;',
      'varying vec3 vWorldDir;',
      'void main() {',
      '  vec3 dir = normalize(vWorldDir);',
      '  float up = smoothstep(-0.02, 0.72, dir.y);',
      '  vec3 col = mix(uSkyHorizon, uSkyTop, up);',
      '  float below = smoothstep(0.0, -0.28, dir.y);',
      '  col = mix(col, uGround, below);',
      // A warm horizon band. It reads as haze, not as a second sun.
      '  float horizon = pow(1.0 - abs(dir.y), 6.0);',
      '  col += uSunColor * horizon * 0.055 * uSunIntensity;',
      // Sun/moon disk and a soft glow. The disk is small so PMREM does not
      // smear a huge white blob across every reflection.
      '  float d = max(dot(dir, normalize(uSunDir)), 0.0);',
      '  float disk = smoothstep(0.99955, 0.99992, d);',
      '  float glow = pow(d, 48.0) * 0.18 + pow(d, 10.0) * 0.05;',
      '  col += uSunColor * (disk * 4.5 + glow) * uSunIntensity;',
      // Night keeps only a trace of ambient so black materials do not go pure
      // black. Fires and lamps supply the warm contrast.
      '  col += vec3(0.004, 0.006, 0.011) * uNight;',
      '  gl_FragColor = vec4(col, 1.0);',
      '}',
    ].join('\n'),
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), material);
  mesh.name = 'rsw_visual_lighting_env_sphere';
  mesh.frustumCulled = false;
  envScene.add(mesh);
  return { envScene, mesh, material, uniforms };
}

export function createVisualLighting({ scene, renderer, sun, hemi, camera, groundHeight, seed = 0x5eed1234 } = {}) {
  if (!scene || !renderer || !sun) {
    throw new Error('createVisualLighting needs scene, renderer and sun');
  }

  const hemiRef = hemi || null;
  const cameraRef = camera || null;
  const canvas = renderer.domElement || null;

  // Save what we change so dispose() can put the scene back.
  const original = {
    environment: scene.environment || null,
    environmentIntensity: scene.environmentIntensity,
    shadow: {
      mapSize: sun.shadow.mapSize.clone(),
      left: sun.shadow.camera.left,
      right: sun.shadow.camera.right,
      top: sun.shadow.camera.top,
      bottom: sun.shadow.camera.bottom,
      near: sun.shadow.camera.near,
      far: sun.shadow.camera.far,
      bias: sun.shadow.bias,
      normalBias: sun.shadow.normalBias,
      radius: sun.shadow.radius,
    },
  };

  // Default to the medium path. The game can raise this to 2 on desktop or
  // lower it to 0 on a weak phone. This keeps the module safe if the caller
  // forgets to set quality.
  let quality = 1;
  let presetName = '';
  let presetKey = '';
  let disposed = false;
  let contextLost = false;
  let envRT = null;
  let pmrem = null;
  let env = null;
  let baseFill = 0.3;
  let baseBounce = 0.16;
  let sunIntensity = 1;
  let envBuilds = 0;
  let lastShadowQuality = -1;
  let nightAmount = 0;
  let dreadLevel = 0;
  let wetAmount = 0;
  let wetOverride = null;
  let elapsed = 0;
  let scanTries = 0;
  let scanCooldown = 0;
  let campFindCooldown = 0;
  let campLightRef = null;
  const groundAt = typeof groundHeight === 'function' ? groundHeight : null;

  // Cool fill from the side opposite the sun. No shadow: it is a fill.
  const fill = new THREE.DirectionalLight(0xbfd8ff, baseFill);
  fill.name = 'rsw_visual_sky_fill';
  fill.castShadow = false;
  fill.target = new THREE.Object3D();
  fill.target.name = 'rsw_visual_sky_fill_target';
  scene.add(fill);
  scene.add(fill.target);

  // Warm bounce from below. A hemisphere light with a black sky color only
  // adds light to downward-facing surfaces, which is what a ground bounce does.
  const bounce = new THREE.HemisphereLight(0x000000, 0xffc98a, baseBounce);
  bounce.name = 'rsw_visual_ground_bounce';
  scene.add(bounce);

  // Night light cards: pools + cones + lamp halos in one instanced mesh, and
  // one additive quad for the active campfire halo. No real lights added.
  const lightGroup = new THREE.Group();
  lightGroup.name = 'rsw_light_cards';
  const lightAtlas = makeLightAtlas();
  const lampGeo = makeLampCardGeometry();
  const flameGeo = makeFlameHaloGeometry();
  const lampMat = makeCardMaterial(lightAtlas, 0xffc986, 1.25);
  const flameMat = makeCardMaterial(lightAtlas, 0xffb267, 1.05);
  const lampCards = new THREE.InstancedMesh(lampGeo, lampMat, LAMP_CARD_CAP);
  lampCards.name = 'rsw_visual_lamp_cards';
  lampCards.count = 0;
  lampCards.visible = false;
  lampCards.castShadow = false;
  lampCards.receiveShadow = false;
  lampCards.renderOrder = 6;
  lampCards.frustumCulled = true;
  const flameHalo = new THREE.Mesh(flameGeo, flameMat);
  flameHalo.name = 'rsw_visual_flame_halo';
  flameHalo.visible = false;
  flameHalo.frustumCulled = false;
  flameHalo.renderOrder = 7;
  lightGroup.add(lampCards, flameHalo);
  scene.add(lightGroup);

  // S7 raid cards (gate pool/cone/wedge, raider flashlights, window gaps):
  // one more instanced draw, one atlas, one material, no real lights. Visible
  // at Q0 too (phone): max 8 flood/beam cards + 4 gaps.
  const raidGroup = new THREE.Group();
  raidGroup.name = 'rsw_raid_light_cards';
  const raidAtlas = makeRaidAtlas();
  const raidGeo = makeRaidCardGeometry();
  const raidMat = makeRaidCardMaterial(raidAtlas);
  const raidCellAttr = new THREE.InstancedBufferAttribute(new Float32Array(RAID_CARD_CAP), 1);
  const raidColorAttr = new THREE.InstancedBufferAttribute(new Float32Array(RAID_CARD_CAP * 3), 3);
  const raidAlphaAttr = new THREE.InstancedBufferAttribute(new Float32Array(RAID_CARD_CAP), 1);
  raidGeo.setAttribute('aCell', raidCellAttr);
  raidGeo.setAttribute('aColor', raidColorAttr);
  raidGeo.setAttribute('aAlpha', raidAlphaAttr);
  const raidCards = new THREE.InstancedMesh(raidGeo, raidMat, RAID_CARD_CAP);
  raidCards.name = 'rsw_raid_cards';
  raidCards.count = 0;
  raidCards.visible = false;
  raidCards.castShadow = false;
  raidCards.receiveShadow = false;
  raidCards.renderOrder = 8;
  raidCards.frustumCulled = false;
  raidGroup.add(raidCards);
  scene.add(raidGroup);
  const raidStats = { total: 0, flood: 0, beams: 0, gaps: 0, road: 0, sky: 0, maxAlpha: 0, night: 0 };
  let raidFresh = false;
  const _rcR = new THREE.Matrix4();
  const _rcB = new THREE.Matrix4();
  const _rcAxisX = new THREE.Vector3();
  const _rcAxisY = new THREE.Vector3();
  const _rcAxisZ = new THREE.Vector3();
  const _rcCol = new THREE.Color();
  const _rcYaw = new THREE.Quaternion();
  const _rcTilt = new THREE.Quaternion();
  const _rcUp = new THREE.Vector3(0, 1, 0);
  const _rcTiltX = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);
  const originalCastShadow = sun.castShadow !== false;

  // Reused objects: update() must not allocate.
  const lampAnchors = [];
  const _cardM = new THREE.Matrix4();
  const _cardP = new THREE.Vector3();
  const _cardQ = new THREE.Quaternion();
  const _cardS = new THREE.Vector3();
  const _cardHead = new THREE.Vector3();
  const _cardIdentity = new THREE.Quaternion();
  const _sunDir = new THREE.Vector3(0, 1, 0);
  const _fillPos = new THREE.Vector3();
  const _target = new THREE.Vector3();
  const _sunColor = new THREE.Color(0xffd2a0);
  const _skyColor = new THREE.Color(0xaeb8b8);
  const _groundColor = new THREE.Color(0x8b7a62);
  const _horizonColor = new THREE.Color(0xd7c4a5);
  const _coolColor = new THREE.Color(0x8f9aa0);
  const _warmColor = new THREE.Color(0xd9a05a);
  const _wetFill = new THREE.Color(0x8a9694);
  const _dryFill = new THREE.Color(0xbfd8ff);

  // Mostly-dead rule (slice 5): a lamp card exists only if dread.js says
  // that lamp still burns. Same seed/key as visual_dressing heads, so the
  // pool/cone/halo always matches the head emissive. Emissive/cards only.
  function addLampAnchor(headX, headY, headZ, height, radius, key) {
    if (lampAnchors.length >= LAMP_CARD_CAP) return;
    if (!Number.isFinite(headX) || !Number.isFinite(headY) || !Number.isFinite(headZ)) return;
    const lamp = lampStateFor(seed, key || (Math.round(headX) + ',' + Math.round(-headZ)));
    if (lamp.state === 'dead') return;
    const h = clamp(Number.isFinite(height) ? height : 4, 2.2, 12);
    const r = clamp(Number.isFinite(radius) ? radius : LAMP_POOL_RADIUS, 2.6, 7.5);
    lampAnchors.push({ x: headX, y: headY, z: headZ, h, r, lamp });
  }
  function writeLampCards() {
    let order = null;
    if (quality === 0) {
      const focus = cameraRef && cameraRef.position ? cameraRef.position : null;
      order = lampAnchors.map((_, i) => i);
      if (focus) {
        order.sort((i, j) => {
          const ai = lampAnchors[i], aj = lampAnchors[j];
          return Math.hypot(ai.x - focus.x, ai.z - focus.z)
            - Math.hypot(aj.x - focus.x, aj.z - focus.z);
        });
      }
      order = order.slice(0, Q0_LAMP_CARD_CAP);
    }
    const count = order ? order.length : lampAnchors.length;
    for (let slot = 0; slot < count; slot++) {
      const a = lampAnchors[order ? order[slot] : slot];
      const level = clamp(lampLevel(a.lamp, elapsed, { dread: dreadLevel }), 0, 1.25);
      const k = level < 0.03 ? 0.001 : 0.30 + 0.70 * Math.min(1, level);
      _cardP.set(a.x, a.y, a.z);
      _cardS.set(a.r * k, a.h * (0.45 + 0.55 * k), a.r * k);
      _cardM.compose(_cardP, _cardIdentity, _cardS);
      lampCards.setMatrixAt(slot, _cardM);
    }
    lampCards.count = count;
    lampCards.instanceMatrix.needsUpdate = true;
  }

  function scanLampAnchors() {
    lampAnchors.length = 0;
    // 1) Dressing lamp bodies: instanced posts with the arm toward the road.
    // Legacy maps used one Dressing_lampBodies mesh; world_dressing.js now
    // instances one world-dressing-lamp-body mesh per 80 m cell.
    const lampBodies = [];
    const legacy = scene.getObjectByName('Dressing_lampBodies');
    if (legacy && legacy.isInstancedMesh) lampBodies.push(legacy);
    scene.traverse(o => {
      if (o && o.isInstancedMesh && o.name === 'world-dressing-lamp-body') lampBodies.push(o);
    });
    for (const bodies of lampBodies) {
      const cap = bodies.userData.rswDressingMax || bodies.count || 0;
      const n = Math.min(bodies.count || cap, cap);
      for (let i = 0; i < n; i++) {
        bodies.getMatrixAt(i, _cardM);
        _cardM.decompose(_cardP, _cardQ, _cardS);
        _cardHead.set(0.9, 4.02, 0).applyQuaternion(_cardQ).multiply(_cardS).add(_cardP);
        addLampAnchor(_cardHead.x, _cardHead.y, _cardHead.z, _cardHead.y - _cardP.y, LAMP_POOL_RADIUS, Math.round(_cardP.x) + ',' + Math.round(-_cardP.z));
      }
    }
    // 2) Blender Wheeler St lamp glass (two vintage heads share one material).
    scene.traverse(o => {
      if (!o.isMesh || !o.geometry) return;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      if (!mats.some(m => m && m.name === 'Mat_Wheeler_LampGlass')) return;
      const pos = o.geometry.getAttribute('position');
      if (!pos) return;
      o.updateWorldMatrix(true, false);
      const pts = [];
      for (let i = 0; i < pos.count; i++) {
        _cardP.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
        pts.push(_cardP.clone());
      }
      const used = new Array(pts.length).fill(false);
      for (let i = 0; i < pts.length; i++) {
        if (used[i]) continue;
        const group = [pts[i]];
        used[i] = true;
        for (let j = i + 1; j < pts.length; j++) {
          if (!used[j] && pts[j].distanceTo(pts[i]) < 1.6) { group.push(pts[j]); used[j] = true; }
        }
        if (group.length < 4) continue;
        let sx = 0, sy = 0, sz = 0;
        for (const p of group) { sx += p.x; sy += p.y; sz += p.z; }
        const hx = sx / group.length, hy = sy / group.length, hz = sz / group.length;
        let gz = NaN;
        if (groundAt) { try { gz = groundAt(hx, -hz); } catch (e) { gz = NaN; } }
        if (!Number.isFinite(gz)) gz = hy - 3.55;
        addLampAnchor(hx, hy, hz, hy - gz, 5.0);
      }
    });
    // 3) Skate-plaza light poles (school lot pair).
    const box = new THREE.Box3();
    scene.traverse(o => {
      if (!o || typeof o.name !== 'string' || !/^Prop_LightPole_\d+$/.test(o.name)) return;
      box.setFromObject(o);
      if (box.isEmpty()) return;
      const hx = (box.min.x + box.max.x) / 2;
      const hz = (box.min.z + box.max.z) / 2;
      const hy = box.max.y - 0.25;
      let gz = NaN;
      if (groundAt) { try { gz = groundAt(hx, -hz); } catch (e) { gz = NaN; } }
      if (!Number.isFinite(gz)) gz = box.min.y;
      addLampAnchor(hx, hy, hz, hy - gz, 5.6);
    });
    writeLampCards();
    if (lampAnchors.length) lampCards.computeBoundingSphere();
    applyNight();
    return lampAnchors.length;
  }

  function readRainRate() {
    if (wetOverride !== null) return wetOverride;
    try {
      const root = typeof window !== 'undefined' ? window.__rsw : null;
      if (root && typeof root.rain === 'function') {
        const summary = root.rain();
        if (summary && Number.isFinite(Number(summary.rate))) return clamp(Number(summary.rate), 0, 1);
      }
      if (root && typeof root.weather === 'function') {
        const weather = root.weather();
        if (weather && Number.isFinite(Number(weather.rainRate))) {
          return clamp(Number(weather.rainRate), 0, 1);
        }
      }
    } catch (e) { /* rain is optional */ }
    return 0;
  }

  function applyWetLights() {
    const q = QUALITY[quality];
    fill.intensity = baseFill * q.fillScale * (1 - 0.16 * wetAmount);
    bounce.intensity = baseBounce * q.bounceScale * (1 - 0.10 * wetAmount);
    _dryFill.copy(_skyColor).lerp(_coolColor, 0.26);
    fill.color.copy(_dryFill).lerp(_wetFill, wetAmount * 0.55);
    if (quality > 0 && envRT) {
      scene.environmentIntensity = q.envIntensity * (1 - 0.12 * wetAmount);
    }
    lampMat.uniforms.uGain.value = 1.25 * (1 - 0.08 * wetAmount);
  }

  function setWet(amount) {
    if (disposed) return wetAmount;
    if (amount === null || amount === undefined || amount === '') {
      wetOverride = null;
    } else {
      const n = Number(amount);
      wetOverride = Number.isFinite(n) ? clamp(n, 0, 1) : null;
    }
    wetAmount = readRainRate();
    applyWetLights();
    return wetAmount;
  }

  function applyNight() {
    const on = nightAmount > 0.02;
    if (lampCards) lampCards.visible = !!(on && lampCards.count > 0);
    lampMat.uniforms.uOpacity.value = on
      ? clamp(nightAmount, 0, 1) * (quality === 0 ? 0.82 : 0.98) : 0;
    if (flameHalo && !on) flameHalo.visible = false;
    syncPhoneShadow();
  }

  // S7 phone budget: at Q0 the night path drops the sun shadow pass (the
  // moon is low and weak, painted cards carry the night) so the one extra
  // raid card draw stays under today's Q0 call count.
  function syncPhoneShadow() {
    const drop = quality === 0 && (nightAmount > 0.02 || raidStats.total > 0);
    const want = drop ? false : originalCastShadow;
    if (sun.castShadow !== want) { sun.castShadow = want; sun.shadow.needsUpdate = true; }
  }

  // S7: write the planned raid cards into the one instanced mesh. `cards` are
  // pure descriptors from raid_light_cards.js; nothing allocates here.
  function setRaidCards(cards) {
    if (disposed) return raidStats;
    const list = Array.isArray(cards) ? cards : [];
    const cams = cameraRef && cameraRef.position ? cameraRef.position : null;
    let n = 0, flood = 0, beams = 0, gaps = 0, road = 0, sky = 0, maxAlpha = 0;
    for (let i = 0; i < list.length && n < RAID_CARD_CAP; i++) {
      const c = list[i];
      if (!c || !Number.isFinite(c.x) || !Number.isFinite(c.y) || !Number.isFinite(c.z)) continue;
      const alpha = clamp(Number(c.alpha) || 0, 0, 0.45);
      if (alpha <= 0.001) continue;
      const kind = c.kind || 'pool';
      if (kind === 'beam') {
        // Local +y runs along the beam from the raider head toward the gate.
        _rcAxisY.set(c.dx, 0, c.dz).normalize();
        _rcAxisX.set(-_rcAxisY.z, 0, _rcAxisY.x);
        _rcAxisZ.set(0, 1, 0);
        _rcB.makeBasis(_rcAxisX, _rcAxisY, _rcAxisZ);
        const half = (c.len || 6) * 0.5;
        _rcR.makeTranslation(c.x + _rcAxisY.x * half, c.y, c.z + _rcAxisY.z * half);
        _rcR.multiply(_rcB);
        _rcR.scale(_cardS.set(c.w || 2.4, c.len || 6, 1));
        beams += 1;
        flood += 1; // beams count in the Q0 flood/lamp/cone budget
      } else if (kind === 'gap') {
        _rcYaw.setFromAxisAngle(_rcUp, Number.isFinite(c.yaw) ? c.yaw : Math.PI / 2);
        _rcR.compose(_cardP.set(c.x, c.y, c.z), _rcYaw, _cardS.set(c.w || 0.9, c.h || 0.15, 1));
        gaps += 1;
      } else if (kind === 'pool' || kind === 'wedge' || kind === 'smear') {
        // Ground card laid on the local ground plane: local x -> world x,
        // local y -> world -z, raised/lowered by the card's ground slope
        // (sx = dy/dx, sy = dy/dy in map space) so it never sinks into a slope.
        const w = c.w || 4, d = c.d || 4, sx = Number(c.sx) || 0, sy = Number(c.sy) || 0;
        _rcAxisX.set(w, w * sx, 0);
        _rcAxisY.set(0, d * sy, -d);
        _rcAxisZ.set(0, 1, 0);
        _rcB.makeBasis(_rcAxisX, _rcAxisY, _rcAxisZ);
        _rcR.copy(_rcB);
        _rcR.setPosition(c.x, c.y, c.z);
        if (kind === 'smear') road += 1; else flood += 1;
      } else if (kind === 'moon') {
        // Crescent moon card: camera-yaw billboard, no fog, brightness in the colour.
        const size = c.size || 18;
        const yaw = cams ? Math.atan2(cams.x - c.x, cams.z - c.z) : 0;
        _rcYaw.setFromAxisAngle(_rcUp, yaw);
        _rcR.compose(_cardP.set(c.x, c.y, c.z), _rcYaw, _cardS.set(size, size, 1));
        sky += 1;
      } else {
        // cone: upright billboard card from the lamp head down to the pool.
        const h = c.h || 4;
        const yaw = cams ? Math.atan2(cams.x - c.x, cams.z - c.z) : 0;
        _rcYaw.setFromAxisAngle(_rcUp, yaw);
        _rcR.compose(_cardP.set(c.x, c.y + h * 0.5, c.z), _rcYaw, _cardS.set(c.w || 2.4, h, 1));
        flood += 1;
      }
      raidCards.setMatrixAt(n, _rcR);
      raidCellAttr.array[n] = Number.isFinite(c.cell) ? Math.min(RAID_CELLS - 1, Math.max(0, Math.round(c.cell))) : 0;
      _rcCol.setHex(Number.isFinite(c.color) ? c.color : 0xffffff);
      if (kind === 'moon') _rcCol.multiplyScalar(Number.isFinite(c.bright) ? c.bright : 2);
      raidColorAttr.array[n * 3] = _rcCol.r;
      raidColorAttr.array[n * 3 + 1] = _rcCol.g;
      raidColorAttr.array[n * 3 + 2] = _rcCol.b;
      raidAlphaAttr.array[n] = alpha;
      if (alpha > maxAlpha) maxAlpha = alpha;
      n += 1;
    }
    raidCards.count = n;
    // Visibility follows the planner's night factor (tickRaidLights passes it):
    // the list is empty in day, so every card is hidden in daylight.
    raidCards.visible = n > 0;
    raidStats.total = n; raidStats.flood = flood; raidStats.beams = beams; raidStats.gaps = gaps; raidStats.road = road; raidStats.sky = sky;
    raidStats.maxAlpha = +maxAlpha.toFixed(3); raidStats.night = +nightAmount.toFixed(3);
    if (n > 0) {
      raidCards.instanceMatrix.needsUpdate = true;
      raidCellAttr.needsUpdate = true;
      raidColorAttr.needsUpdate = true;
      raidAlphaAttr.needsUpdate = true;
      if (!raidFresh) { raidCards.computeBoundingSphere(); raidFresh = true; }
    }
    syncPhoneShadow();
    return raidStats;
  }

  // Day progress (0..1: dawn, noon, golden, dusk, night) to light amount.
  // Street lights are off through noon and come up from golden hour to full
  // night, so noon never pays for the cards and dusk gets a warm head start.
  function nightFactorForProgress(progress) {
    return clamp((progress - 0.50) / (0.875 - 0.50), 0, 1);
  }

  function setNight(progress) {
    if (disposed) return nightAmount;
    const p = Number(progress);
    nightAmount = Number.isFinite(p) ? nightFactorForProgress(clamp(p, 0, 1)) : 0;
    applyNight();
    return nightAmount;
  }

  function refreshLamps() {
    if (disposed) return 0;
    return scanLampAnchors();
  }

  function applyShadowSettings() {
    const q = QUALITY[quality];
    const maxSize = (renderer.capabilities && renderer.capabilities.maxTextureSize) || 2048;
    const size = Math.min(q.shadowSize, maxSize);
    sun.shadow.mapSize.set(size, size);
    // A size change needs a fresh shadow map. Dispose the old one so the
    // renderer allocates the new size on the next shadow pass.
    if (sun.shadow.map) {
      sun.shadow.map.dispose();
      sun.shadow.map = null;
    }
    sun.shadow.camera.left = -q.shadowExtent;
    sun.shadow.camera.right = q.shadowExtent;
    sun.shadow.camera.top = q.shadowExtent;
    sun.shadow.camera.bottom = -q.shadowExtent;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = q.shadowFar;
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.bias = q.bias;
    sun.shadow.normalBias = q.normalBias;
    sun.shadow.radius = q.radius;
    sun.shadow.needsUpdate = true;
  }

  function applyQuality() {
    const q = QUALITY[quality];
    fill.visible = quality > 0;
    bounce.visible = quality > 0;
    fill.intensity = baseFill * q.fillScale * (1 - 0.16 * wetAmount);
    bounce.intensity = baseBounce * q.bounceScale * (1 - 0.10 * wetAmount);
    if (quality > 0 && envRT) {
      scene.environment = envRT.texture;
      scene.environmentIntensity = q.envIntensity * (1 - 0.12 * wetAmount);
    } else {
      // Quality 0 turns off our probe. If the scene already had an
      // environment before this module, keep it instead of clobbering it.
      scene.environment = original.environment;
      scene.environmentIntensity = original.environment ? original.environmentIntensity : 0;
    }
    // setPreset() calls applyQuality() too; only reallocate the shadow map
    // when the quality tier actually changes. Rebuilding it on every time of
    // day would re-create a 1024/2048 shadow map needlessly.
    if (lastShadowQuality !== quality) {
      lastShadowQuality = quality;
      applyShadowSettings();
    }
    applyNight();
  }

  function buildEnvironment() {
    // A lost context cannot render a PMREM probe. The restore handler clears
    // the old targets and calls this again with the latest preset colors.
    if (contextLost) return false;
    // Quality 0 samples no environment. Do not allocate a PMREM target that
    // nothing will use; setQuality() builds it lazily if the tier goes up.
    if (quality <= 0) {
      if (envRT) {
        envRT.dispose();
        envRT = null;
      }
      return false;
    }
    if (!env) env = makeEnvironmentScene();
    if (!pmrem) {
      pmrem = new THREE.PMREMGenerator(renderer);
      pmrem.compileCubemapShader();
    }
    const u = env.uniforms;
    u.uSkyTop.value.copy(_skyColor);
    u.uSkyHorizon.value.copy(_horizonColor);
    u.uGround.value.copy(_groundColor);
    u.uSunColor.value.copy(_sunColor);
    u.uSunDir.value.copy(_sunDir);
    u.uSunIntensity.value = sunIntensity;
    u.uNight.value = presetName === 'Night' ? 1 : 0;

    if (envRT) {
      envRT.dispose();
      envRT = null;
    }
    // sigma 0.04 softens the sun disk a little. near/far cover the 50 m sphere.
    envRT = pmrem.fromScene(env.envScene, 0.04, 0.1, 100);
    envBuilds += 1;
    scene.environment = envRT.texture;
    scene.environmentIntensity = QUALITY[quality].envIntensity;
    return true;
  }

  function setPreset(name, preset) {
    if (disposed) return false;
    const p = preset || DEFAULT_PRESET;
    const label = name || 'Custom';
    const key = [
      label,
      p.sun, p.sunI, p.hemiSky, p.hemiGround, p.hemiI, p.fog, p.sky,
      Array.isArray(p.sunPos) ? p.sunPos.join(',') : '',
    ].join('|');
    if (key === presetKey && envRT) return false;
    presetName = label;
    presetKey = key;

    _sunColor.copy(colorFrom(p.sun, sun.color));
    _skyColor.copy(colorFrom(p.hemiSky, hemiRef ? hemiRef.color : 0xaeb8b8));
    _groundColor.copy(colorFrom(p.hemiGround, hemiRef ? hemiRef.groundColor : 0x8b7a62));
    _horizonColor.copy(colorFrom(p.fog, p.sky !== undefined ? p.sky : 0xd7c4a5));

    if (Array.isArray(p.sunPos) && p.sunPos.length >= 3) {
      _sunDir.set(+p.sunPos[0] || 0, +p.sunPos[1] || 0, +p.sunPos[2] || 0);
    } else {
      _sunDir.copy(sun.position).sub(sun.target ? sun.target.position : _target);
    }
    if (_sunDir.lengthSq() < 1e-8) _sunDir.set(0, 1, 0);
    _sunDir.normalize();

    const sunI = Number.isFinite(+p.sunI) ? +p.sunI : (sun.intensity || 3.1);
    const hemiI = Number.isFinite(+p.hemiI) ? +p.hemiI : (hemiRef ? hemiRef.intensity : 0.5);
    const day = clamp(sunI / 3.6, 0.2, 1.4);
    const night = label === 'Night' || sunI < 1.0;
    sunIntensity = clamp(sunI / 3.6, 0.2, 1.4);
    baseFill = (0.15 + 0.10 * clamp(hemiI / 0.5, 0, 1.5)) * (night ? 0.45 : 1);
    baseBounce = (0.12 + 0.07 * day) * (night ? 0.6 : 1);

    fill.color.copy(_skyColor).lerp(_coolColor, 0.26);
    bounce.color.set(0x000000);
    bounce.groundColor.copy(_groundColor).lerp(_warmColor, 0.40);
    applyWetLights();

    nightAmount = clamp(
      Object.prototype.hasOwnProperty.call(NIGHT_PRESETS, label)
        ? NIGHT_PRESETS[label]
        : (night ? 1 : 0),
      0, 1,
    );
    if (lampAnchors.length === 0) scanLampAnchors();
    if (quality > 0 && !contextLost) buildEnvironment();
    else if (quality <= 0 && envRT) {
      // Release the probe while the off tier is active. scene.environment is
      // restored to the caller's original value by applyQuality().
      envRT.dispose();
      envRT = null;
    }
    applyQuality();
    applyNight();
    return true;
  }

  function setQuality(level) {
    if (disposed) return quality;
    const next = clamp(Math.round(Number(level) || 0), 0, 2);
    if (next === quality) return quality;
    quality = next;
    if (quality > 0 && !envRT && !contextLost) buildEnvironment();
    else if (quality <= 0 && envRT) {
      envRT.dispose();
      envRT = null;
    }
    applyQuality();
    applyNight();
    if (nightAmount > 0.02 && lampAnchors.length) writeLampCards();
    return quality;
  }

  function update(dt, player) {
    if (disposed) return;
    const d = Number.isFinite(dt) && dt > 0 ? Math.min(dt, 0.25) : 0;
    elapsed += d;
    const nextWet = readRainRate();
    if (Math.abs(nextWet - wetAmount) > 0.01) {
      wetAmount = nextWet;
      applyWetLights();
    }
    // If the map/dressing was not ready at creation, retry a few times; the
    // game also calls refreshLamps() right after each layer lands.
    if (lampAnchors.length === 0 && scanTries < 6) {
      scanCooldown -= d;
      if (scanCooldown <= 0) {
        scanCooldown = 1.0;
        scanTries += 1;
        scanLampAnchors();
      }
    }
    if (!campLightRef) {
      campFindCooldown -= d;
      if (campFindCooldown <= 0) {
        campFindCooldown = 1.0;
        campLightRef = scene.getObjectByName('camp-light');
      }
    }
    if (flameHalo) {
      const cl = campLightRef;
      const ci = cl ? Number(cl.intensity) || 0 : 0;
      const on = nightAmount > 0.02 && ci > 0.05;
      flameHalo.visible = on;
      if (on) {
        const flick = 0.93 + 0.055 * Math.sin(elapsed * 11.3) + 0.025 * Math.sin(elapsed * 23.7 + 1.3);
        const k = clamp(ci / 12, 0, 1.2) * clamp(nightAmount, 0, 1);
        const size = FLAME_HALO_SIZE * (0.9 + 0.16 * k);
        flameHalo.position.set(cl.position.x, cl.position.y - 0.42, cl.position.z);
        if (cameraRef) flameHalo.quaternion.copy(cameraRef.quaternion);
        flameHalo.scale.set(size, size, 1);
        flameMat.uniforms.uOpacity.value = clamp((0.18 + 0.72 * k) * flick * 0.62, 0, 1.05);
      } else {
        flameMat.uniforms.uOpacity.value = 0;
      }
    }
    if (nightAmount > 0.02 && lampAnchors.length) writeLampCards();
    const px = player && Number.isFinite(player.x) ? player.x : 0;
    const py = player && Number.isFinite(player.y) ? player.y : 0;
    // Map Y is three's -Z, the same convention as the game.
    _target.set(px, 0, -py);
    fill.target.position.copy(_target);
    fill.target.updateMatrixWorld();
    // Opposite side of the sun, lifted so it reads as sky fill, not a rim.
    // Use the sun's horizontal direction only: subtracting the full vector
    // would put the fill below ground when the sun is high.
    _fillPos.set(
      _target.x - _sunDir.x * 80,
      _target.y + 40,
      _target.z - _sunDir.z * 80
    );
    fill.position.copy(_fillPos);
    // The hemisphere bounce is global; its position stays at the default up.
    // camera is accepted for API symmetry and future screen-space work.
    void dt;
    void cameraRef;
  }

  function onContextLost() {
    contextLost = true;
  }

  function onContextRestored() {
    if (disposed) return;
    contextLost = false;
    // PMREM's internal render targets do not survive a context loss.
    if (pmrem) {
      pmrem.dispose();
      pmrem = null;
    }
    if (envRT) {
      envRT.dispose();
      envRT = null;
    }
    if (quality > 0 && presetKey) buildEnvironment();
    // Force the shadow settings to be re-applied: the old shadow target's GPU
    // storage did not survive the context loss.
    lastShadowQuality = -1;
    applyQuality();
  }

  if (canvas && canvas.addEventListener) {
    canvas.addEventListener('webglcontextlost', onContextLost, false);
    canvas.addEventListener('webglcontextrestored', onContextRestored, false);
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (canvas && canvas.removeEventListener) {
      canvas.removeEventListener('webglcontextlost', onContextLost, false);
      canvas.removeEventListener('webglcontextrestored', onContextRestored, false);
    }
    fill.visible = false;
    bounce.visible = false;
    scene.remove(fill);
    scene.remove(fill.target);
    scene.remove(bounce);
    if (fill.dispose) fill.dispose();
    if (bounce.dispose) bounce.dispose();
    if (lightGroup.parent) scene.remove(lightGroup);
    lightGroup.clear();
    if (raidGroup.parent) scene.remove(raidGroup);
    raidGroup.clear();
    raidGeo.dispose();
    raidMat.dispose();
    raidAtlas.dispose();
    if (sun.castShadow !== originalCastShadow) { sun.castShadow = originalCastShadow; sun.shadow.needsUpdate = true; }
    lampGeo.dispose();
    flameGeo.dispose();
    lampMat.dispose();
    flameMat.dispose();
    lightAtlas.dispose();
    if (envRT) {
      if (scene.environment === envRT.texture || scene.environment === null) {
        scene.environment = original.environment;
      }
      envRT.dispose();
      envRT = null;
    } else {
      scene.environment = original.environment;
    }
    scene.environmentIntensity = original.environmentIntensity;
    if (env) {
      env.envScene.remove(env.mesh);
      env.mesh.geometry.dispose();
      env.material.dispose();
      env = null;
    }
    if (pmrem) {
      pmrem.dispose();
      pmrem = null;
    }
    // Restore the sun shadow settings we changed.
    const s = original.shadow;
    sun.shadow.mapSize.copy(s.mapSize);
    if (sun.shadow.map) {
      sun.shadow.map.dispose();
      sun.shadow.map = null;
    }
    sun.shadow.camera.left = s.left;
    sun.shadow.camera.right = s.right;
    sun.shadow.camera.top = s.top;
    sun.shadow.camera.bottom = s.bottom;
    sun.shadow.camera.near = s.near;
    sun.shadow.camera.far = s.far;
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.bias = s.bias;
    sun.shadow.normalBias = s.normalBias;
    sun.shadow.radius = s.radius;
    sun.shadow.needsUpdate = true;
  }

  function debug() {
    return {
      disposed,
      quality,
      preset: presetName,
      envReady: !!envRT,
      envBuilds,
      contextLost,
      envIntensity: scene.environmentIntensity,
      fill: {
        visible: fill.visible,
        intensity: +fill.intensity.toFixed(3),
        color: '#' + fill.color.getHexString(),
      },
      bounce: {
        visible: bounce.visible,
        intensity: +bounce.intensity.toFixed(3),
        groundColor: '#' + bounce.groundColor.getHexString(),
      },
      shadow: {
        mapSize: sun.shadow.mapSize.x,
        extent: sun.shadow.camera.right,
        far: sun.shadow.camera.far,
        bias: sun.shadow.bias,
        normalBias: sun.shadow.normalBias,
        radius: sun.shadow.radius,
      },
      sunDir: { x: +_sunDir.x.toFixed(3), y: +_sunDir.y.toFixed(3), z: +_sunDir.z.toFixed(3) },
      night: +nightAmount.toFixed(3),
      wet: +wetAmount.toFixed(3),
      lightCards: {
        lamps: lampAnchors.length,
        lampVisible: !!(lampCards && lampCards.visible),
        lampOpacity: +lampMat.uniforms.uOpacity.value.toFixed(3),
        flameVisible: !!(flameHalo && flameHalo.visible),
        flameOpacity: +flameMat.uniforms.uOpacity.value.toFixed(3),
        drawCalls: (lampCards && lampCards.visible && lampCards.count > 0 ? 1 : 0) + (flameHalo && flameHalo.visible ? 1 : 0),
        atlas: LAMP_ATLAS_W + 'x' + LAMP_ATLAS_H,
      },
      raidCards: {
        total: raidStats.total,
        flood: raidStats.flood,
        beams: raidStats.beams,
        gaps: raidStats.gaps,
        maxAlpha: raidStats.maxAlpha,
        night: raidStats.night,
        visible: !!(raidCards && raidCards.visible && raidCards.count > 0),
        drawCalls: (raidCards && raidCards.visible && raidCards.count > 0 ? 1 : 0),
        atlas: RAID_ATLAS_W + 'x' + RAID_CELL_PX,
        cells: RAID_CELLS,
      },
      phoneShadowOff: quality === 0 && (nightAmount > 0.02 || raidStats.total > 0),
    };
  }

  // Start on the painted Noon look. The game will call setPreset() again with
  // its own preset, which is cheap because the key is unchanged.
  setPreset('Noon', DEFAULT_PRESET);

  function setDread(t) { dreadLevel = clamp(Number(t) || 0, 0, 1); return dreadLevel; }
  return { update, setPreset, setQuality, setNight, setWet, setDread, refreshLamps, setRaidCards, dispose, debug };
}

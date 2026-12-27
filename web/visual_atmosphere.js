// Procedural sky and atmosphere for Rogersville Skate World.
//
// The shipped game used a 4x256 canvas gradient on a sphere. This module keeps
// that sphere object untouched (game.js still writes sky.material.color) but
// hides it and draws a small shader dome instead. The dome gives a real
// vertical gradient, a soft sun disk, horizon haze and a cheap night sky.
//
// Everything is procedural: no image files, no addons, no per-frame allocation.
// The module is deliberately conservative: one opaque dome, one points cloud
// (stars), one instanced cloud pool (S2: 1024x1024 watercolor canvas atlas, one
// material, one draw call), one birds Points draw (S2, Q1/Q2), one moon sphere
// and two glow sprites.
//
// Atmosphere S2: clouds are the watercolor library from cloud_sky.js. One
// 4x2 atlas, one instanced quad pool (14 Q2 / 8 Q1 / 3 Q0 phone), per-variant
// layouts, cloudCover-driven smooth fade, virga card under gathering, 5 bird
// flecks on a slow circle for clearDawn + goldenDusk (Q1/Q2 only).

import * as THREE from 'three';
import {
  paintCloudAtlas, cloudPlan, cellByName, ATLAS_SIZE, VARIANT_COVER, CLOUD_TIER_CAP,
  BIRDS as BIRD_SPEC,
} from './cloud_sky.js';

const PRESET_ORDER = ['Dawn', 'Noon', 'Golden', 'Dusk', 'Night'];
// Art-directed sky palettes. The game presets own the sun, exposure and fog;
// these values keep the sky itself from washing out under ACES tone mapping.
const SKY_LOOKS = {
  // Walking Dead color script: dusty southern daylight, amber dusk, cold
  // blue-black night. Fog still owns the eye-level horizon band.
  Dawn:   { top: 0x3a4450, mid: 0x8a8478, horizon: 0xe0b888, ground: 0x6d6152, haze: 0.90, cloud: 0xe0c8a4, cloudOpacity: 0.38, sunGlow: 0.28 },
  Noon:   { top: 0x4a5c64, mid: 0x8f8c80, horizon: 0xdcc8a4, ground: 0x776c5a, haze: 0.82, cloud: 0xe6d6b8, cloudOpacity: 0.38, sunGlow: 0.22 },
  Golden: { top: 0x3d4a58, mid: 0x9a8468, horizon: 0xe0a060, ground: 0x7a654c, haze: 0.94, cloud: 0xe4b888, cloudOpacity: 0.44, sunGlow: 0.40 },
  Dusk:   { top: 0x2a3040, mid: 0x6a584c, horizon: 0xc47848, ground: 0x4a4d45, haze: 0.86, cloud: 0x8a6a58, cloudOpacity: 0.26, sunGlow: 0.24, moon: [0.35, 0.10, -0.93] },
  Night:  { top: 0x060e1a, mid: 0x0e1a2c, horizon: 0x162438, ground: 0x0c141c, haze: 0.32, cloud: 0x1a2838, cloudOpacity: 0.10, sunGlow: 0.0, moon: [0.18, 0.14, -0.97] },
};
const STAR_MAX = 700;
const DOME_RADIUS = 830; // inside CAMERA_FAR 950 (game.js)
const STAR_RADIUS = 770;
const MOON_RADIUS = 740;
const SUN_GLOW_RADIUS = 770;

const _v = new THREE.Vector3();

function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

// Deterministic PRNG so the cloud and star layout is stable between reloads.
function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function birdTexture() {
  // One small dark watercolor fleck (a bird at distance is a 3-4 px dash).
  const c = document.createElement('canvas');
  c.width = 32; c.height = 16;
  const g = c.getContext('2d');
  g.strokeStyle = 'rgba(28,26,24,0.95)';
  g.lineWidth = 2.2;
  g.lineCap = 'round';
  g.beginPath();
  g.moveTo(4, 9); g.quadraticCurveTo(10, 4, 16, 9); g.quadraticCurveTo(22, 4, 28, 9);
  g.stroke();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function starTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 32;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(16, 16, 0, 16, 16, 16);
  grad.addColorStop(0.00, 'rgba(255,255,255,1)');
  grad.addColorStop(0.35, 'rgba(255,255,255,0.9)');
  grad.addColorStop(1.00, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 32, 32);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function glowTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0.00, 'rgba(255,255,255,1)');
  grad.addColorStop(0.18, 'rgba(255,255,255,0.72)');
  grad.addColorStop(0.48, 'rgba(255,255,255,0.18)');
  grad.addColorStop(1.00, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// S7: moon canvas, 128x128. The crescent is an alpha cut in this one
// texture: a pale disc with an offset disc erased (destination-out).
function moonTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 128, 128);
  const grad = g.createRadialGradient(52, 62, 8, 64, 64, 58);
  grad.addColorStop(0, 'rgba(244,239,224,1)');
  grad.addColorStop(0.75, 'rgba(226,219,201,1)');
  grad.addColorStop(1, 'rgba(206,198,180,0.92)');
  g.fillStyle = grad;
  g.beginPath();
  g.arc(64, 64, 56, 0, Math.PI * 2);
  g.fill();
  // Alpha cut: erase an offset disc so only the lower-left crescent stays.
  g.globalCompositeOperation = 'destination-out';
  g.beginPath();
  g.arc(82, 50, 52, 0, Math.PI * 2);
  g.fill();
  g.globalCompositeOperation = 'source-over';
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.name = 'rsw_moon_crescent';
  return tex;
}

// A single channel of tileable pigment, baked once. The long axis
// follows longitude so the low stratus stays level through a full turn.
function skyWashTexture() {
  const width = 256, height = 128;
  const field = new Float32Array(width * height);
  let seed = 72;
  for (let cell = 32; cell >= 1; cell >>= 1) {
    const w = width / cell, h = height / cell;
    const grid = new Float32Array(w * h);
    for (let i = 0; i < grid.length; i++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      grid[i] = seed / 4294967296 - 0.5;
    }
    for (let y = 0; y < height; y++) {
      const row = Math.floor(y / cell), b = ((row + 1) % h) * w;
      const dy = (y % cell) / cell;
      for (let x = 0; x < width; x++) {
        const col = Math.floor(x / cell), next = (col + 1) % w, dx = (x % cell) / cell;
        const top = grid[row * w + col] * (1 - dx) + grid[row * w + next] * dx;
        const bot = grid[b + col] * (1 - dx) + grid[b + next] * dx;
        field[y * width + x] += ((1 - dy) * top + dy * bot) * Math.sqrt(cell / 32);
      }
    }
  }
  const bytes = Uint8Array.from(field, v => Math.max(0, Math.min(255, 128 + v * 157)));
  const tex = new THREE.DataTexture(bytes, width, height, THREE.RedFormat);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.generateMipmaps = true;
  tex.needsUpdate = true;
  return tex;
}

export function createAtmosphere({ scene, renderer, sun, sky, camera } = {}) {
  if (!scene) throw new Error('createAtmosphere needs a scene');

  const group = new THREE.Group();
  group.name = 'visual-atmosphere';
  group.userData.rswAtmosphere = true;
  scene.add(group);

  const oldSkyVisible = sky ? sky.visible : null;
  if (sky) sky.visible = false;

  // ---------------------------------------------------------------- dome ----
  const uniforms = {
    uWash: { value: skyWashTexture() },
    uTopColor: { value: new THREE.Color(0x123f6a) },
    uMidColor: { value: new THREE.Color(0x6f9bc0) },
    uHorizonColor: { value: new THREE.Color(0xdde5e3) },
    uGroundColor: { value: new THREE.Color(0x6b7050) },
    uSunColor: { value: new THREE.Color(0xfff2dc) },
    uSunDir: { value: new THREE.Vector3(-0.45, 0.78, 0.35).normalize() },
    uSunIntensity: { value: 1.0 },
    uHaze: { value: 0.55 },
    uFarHaze: { value: 0.30 },
    uFogAmount: { value: 0.1 },
    uFogColor: { value: new THREE.Color(0xcfd6d2) },
  };

  const domeGeo = new THREE.SphereGeometry(1, 32, 20);
  const domeMat = new THREE.ShaderMaterial({
    uniforms,
    side: THREE.BackSide,
    depthWrite: false,
    depthTest: true,
    fog: false,
    toneMapped: true,
    vertexShader: `
      varying vec3 vDir;
      varying vec2 vSkyUv;
      void main() {
        vDir = normalize(position);
        vSkyUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform sampler2D uWash;
      uniform vec3 uTopColor;
      uniform vec3 uMidColor;
      uniform vec3 uHorizonColor;
      uniform vec3 uGroundColor;
      uniform vec3 uSunColor;
      uniform vec3 uSunDir;
      uniform float uSunIntensity;
      uniform float uHaze;
      uniform float uFarHaze;
      uniform float uFogAmount;
      uniform vec3 uFogColor;
      varying vec3 vDir;
      varying vec2 vSkyUv;

      void main() {
        vec3 dir = normalize(vDir);
        float h = clamp(dir.y, -1.0, 1.0);

        // Three-stop vertical gradient: warm haze at the horizon, a soft
        // mid-sky band, then the deeper upper sky. The wide transition avoids
        // a hard band across the screen.
        float low = smoothstep(0.0, 0.22, h);
        float high = smoothstep(0.10, 0.65, h);
        vec3 col = mix(uHorizonColor, uMidColor, low);
        col = mix(col, uTopColor, high);

        // Below the horizon, fade into the ground bounce color. The world
        // usually covers this, but it keeps the dome safe on open views.
        float below = smoothstep(0.0, -0.35, h);
        col = mix(col, uGroundColor, below * 0.55);

        // Thin horizon haze band.
        float haze = exp(-abs(h) * 9.0) * uHaze;
        col = mix(col, uHorizonColor, haze * 0.42);

        // Streaks of pale paper and cool cloud shadow from the same wash.
        // An integer repeat closes the seam. Keep open air at the poles.
        float pigment = texture2D(uWash, vSkyUv * vec2(4.0, 8.0)).r;
        float band = smoothstep(0.014, 0.12, h) * (1.0 - smoothstep(0.56, 0.92, h));
        float scud = smoothstep(0.42, 0.68, pigment);
        vec3 surface = mix(vec3(1.19, 1.16, 1.06), vec3(0.70, 0.79, 0.86), scud);
        col *= mix(vec3(1.0), surface + (0.5 - pigment) * 0.22, band);

        // Sun disk and two-scale glow. The disk is about 0.5 degrees wide.
        float sd = max(dot(dir, uSunDir), 0.0);
        float disk = smoothstep(0.99995, 0.99999, sd);
        float glow = pow(sd, 400.0) * 0.55 + pow(sd, 12.0) * 0.10;
        col += uSunColor * (disk * 2.0 + glow) * uSunIntensity;

        // Warm haze on the sun side of the horizon.
        vec3 sunFlat = vec3(uSunDir.x, 0.0, uSunDir.z);
        vec3 dirFlat = vec3(dir.x, 0.0, dir.z);
        float sunHaze = 0.0;
        if (length(sunFlat) > 0.001 && length(dirFlat) > 0.001) {
          sunHaze = pow(max(dot(normalize(dirFlat), normalize(sunFlat)), 0.0), 4.0)
                  * exp(-abs(h) * 5.0);
        }
        col += uSunColor * sunHaze * 0.08 * uSunIntensity;
        // Low sun through a cream-coloured break above the tree line.
        float light = smoothstep(0.2, 0.65, uHorizonColor.r) * uSunIntensity;
        col += vec3(1.0, 0.80, 0.52) * light * pow(sd, 22.0) * (0.6 - 0.38 * scud);

        // Fog and sky share one colour: the eye-level horizon band is the live
        // scene fog colour, so far terrain fogged to that colour melts into
        // the dome. Higher sky keeps the painted palette.
        // Atmosphere S3 L1 (valley haze): the eye-level fog band and the far
        // ridge wash both widen with the variant's fogAmount (0 dry..1 solid),
        // so Clear Dawn keeps a thin horizon strip and Misty Morning gets a
        // tall soft wash swallowing the far hills. No extra mesh.
        float fogAmt = clamp(uFogAmount, 0.0, 1.0);
        float rswFogBand = 1.0 - smoothstep(0.0, 0.16, abs(h));
        float rswFogBandWide = (1.0 - smoothstep(0.0, 0.16 + 0.20 * fogAmt, abs(h))) * (0.55 + 0.45 * fogAmt);
        rswFogBand = max(rswFogBand, rswFogBandWide);
        // Far haze (atmosphere S1/S3): lifts the fog wash into the low sky with
        // the variant's farHaze, so a 3 km fog far still melts the far ridge.
        float rswFarHaze = (1.0 - smoothstep(0.0, 0.34 + 0.46 * fogAmt, abs(h))) * clamp(uFarHaze, 0.0, 1.0);
        rswFogBand = max(rswFogBand, rswFarHaze * (0.62 + 0.22 * fogAmt));
        col = mix(col, uFogColor, rswFogBand);

        // A tiny dither hides 8-bit banding in the long gradient.
        float dither = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
        col += dither / 255.0;

        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });

  const dome = new THREE.Mesh(domeGeo, domeMat);
  dome.name = 'visual-atmosphere-dome';
  dome.scale.setScalar(DOME_RADIUS);
  dome.frustumCulled = false;
  dome.renderOrder = -20;
  group.add(dome);

  // --------------------------------------------------------------- stars ----
  const rng = mulberry32(0x5EEDBEEF);
  const starPos = new Float32Array(STAR_MAX * 3);
  const starCol = new Float32Array(STAR_MAX * 3);
  const starColor = new THREE.Color();
  for (let i = 0; i < STAR_MAX; i++) {
    const az = rng() * Math.PI * 2;
    const el = 0.06 + rng() * 1.42; // above the horizon
    const ce = Math.cos(el);
    starPos[i * 3] = Math.cos(az) * ce * STAR_RADIUS;
    starPos[i * 3 + 1] = Math.sin(el) * STAR_RADIUS;
    starPos[i * 3 + 2] = Math.sin(az) * ce * STAR_RADIUS;
    const warm = rng() < 0.18;
    starColor.setHSL(warm ? 0.09 : 0.56, warm ? 0.35 : 0.18, 0.78 + rng() * 0.2);
    starCol[i * 3] = starColor.r;
    starCol[i * 3 + 1] = starColor.g;
    starCol[i * 3 + 2] = starColor.b;
  }
  const starGeo = new THREE.BufferGeometry();
  starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
  starGeo.setAttribute('color', new THREE.BufferAttribute(starCol, 3));
  starGeo.setDrawRange(0, STAR_MAX);
  const starTex = starTexture();
  const starMat = new THREE.PointsMaterial({
    map: starTex,
    size: 3.0,
    sizeAttenuation: false,
    vertexColors: true,
    transparent: true,
    opacity: 0,
    alphaTest: 0.02,
    depthWrite: false,
    depthTest: true,
    fog: false,
    blending: THREE.AdditiveBlending,
  });
  const stars = new THREE.Points(starGeo, starMat);
  stars.name = 'visual-atmosphere-stars';
  stars.frustumCulled = false;
  stars.renderOrder = -19;
  group.add(stars);

  // --------------------------------------------------------------- clouds ---
  // Atmosphere S2: one 1024x1024 canvas atlas (4x2 cells of 256x512) painted in code, one
  // instanced billboard quad pool and one ShaderMaterial = one draw call. Per
  // quad: atlas cell (iUv), size (iSize), sky offset (iPos) and tint+opacity
  // (iColor). Count and opacity come from cloudPlan(variant, cloudCover, tier).
  const atlasCanvas = document.createElement('canvas');
  atlasCanvas.width = ATLAS_SIZE;
  atlasCanvas.height = ATLAS_SIZE;
  const atlasCtx = atlasCanvas.getContext('2d');
  paintCloudAtlas(atlasCtx);
  const cloudTex = new THREE.CanvasTexture(atlasCanvas);
  cloudTex.colorSpace = THREE.SRGBColorSpace;
  cloudTex.minFilter = THREE.LinearFilter;
  cloudTex.magFilter = THREE.LinearFilter;
  cloudTex.generateMipmaps = false;

  const CLOUD_QUADS = 1 + CLOUD_TIER_CAP[2]; // 14 clouds + 1 virga card
  const cloudGeo = new THREE.InstancedBufferGeometry();
  cloudGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
    -0.5, -0.5, 0, 0.5, -0.5, 0, -0.5, 0.5, 0, 0.5, 0.5, 0,
  ]), 3));
  cloudGeo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([
    0, 0, 1, 0, 0, 1, 1, 1,
  ]), 2));
  cloudGeo.setIndex([0, 1, 2, 2, 1, 3]);
  cloudGeo.setAttribute('iPos', new THREE.InstancedBufferAttribute(new Float32Array(CLOUD_QUADS * 3), 3));
  cloudGeo.setAttribute('iSize', new THREE.InstancedBufferAttribute(new Float32Array(CLOUD_QUADS * 2), 2));
  cloudGeo.setAttribute('iUv', new THREE.InstancedBufferAttribute(new Float32Array(CLOUD_QUADS * 4), 4));
  cloudGeo.setAttribute('iColor', new THREE.InstancedBufferAttribute(new Float32Array(CLOUD_QUADS * 4), 4));
  cloudGeo.instanceCount = 0;
  const cloudMat = new THREE.ShaderMaterial({
    uniforms: { uAtlas: { value: cloudTex } },
    transparent: true,
    depthWrite: false,
    depthTest: true,
    fog: false,
    side: THREE.DoubleSide,
    toneMapped: true,
    vertexShader: `
      attribute vec3 iPos;
      attribute vec2 iSize;
      attribute vec4 iUv;
      attribute vec4 iColor;
      varying vec2 vUv;
      varying vec4 vColor;
      void main() {
        // iUv = (u0, v0, u1, v1) in atlas UV space; quad uv.y is 0 at bottom.
        vUv = vec2(mix(iUv.x, iUv.z, uv.x), mix(iUv.y, iUv.w, uv.y));
        vColor = iColor;
        // Camera-facing billboard in view space; iPos is camera-relative
        // because the group follows the camera every frame.
        vec4 mv = modelViewMatrix * vec4(iPos, 1.0);
        mv.xy += position.xy * iSize;
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: `
      uniform sampler2D uAtlas;
      varying vec2 vUv;
      varying vec4 vColor;
      void main() {
        vec4 t = texture2D(uAtlas, vUv);
        float a = t.a * vColor.a;
        if (a < 0.004) discard;
        gl_FragColor = vec4(t.rgb * vColor.rgb, a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });
  const cloudPool = new THREE.Mesh(cloudGeo, cloudMat);
  cloudPool.name = 'visual-atmosphere-cloud-pool';
  cloudPool.frustumCulled = false;
  cloudPool.renderOrder = -17;
  cloudPool.visible = false;
  group.add(cloudPool);

  // ---------------------------------------------------------------- birds ---
  // S2: 5 flecks on a slow circle, one Points draw, clearDawn + goldenDusk
  // only, Q1/Q2 only (off on Q0).
  const birdTex = birdTexture();
  const birdPos = new Float32Array(BIRD_SPEC.count * 3);
  const birdGeo = new THREE.BufferGeometry();
  birdGeo.setAttribute('position', new THREE.BufferAttribute(birdPos, 3));
  const birdMat = new THREE.PointsMaterial({
    map: birdTex, size: 7.5, sizeAttenuation: true, transparent: true,
    opacity: 0, depthWrite: false, depthTest: true, fog: false, color: 0x1c1a18,
  });
  const birds = new THREE.Points(birdGeo, birdMat);
  birds.name = 'visual-atmosphere-birds';
  birds.frustumCulled = false;
  birds.renderOrder = -16;
  birds.visible = false;
  group.add(birds);
  let birdAngle = 0.7;

  // ---------------------------------------------------------------- moon ----
  const moonGeo = new THREE.PlaneGeometry(1, 1);
  const moonTex = moonTexture();
  const moonMat = new THREE.MeshBasicMaterial({
    color: 0xffffff,
    map: moonTex,
    transparent: true,
    opacity: 0,
    depthWrite: false,
    depthTest: true,
    fog: false,
    side: THREE.DoubleSide,
    // One transparent pass: a double-sided transparent material is otherwise
    // drawn twice (back faces, then front faces), costing one extra call.
    forceSinglePass: true,
  });
  const moon = new THREE.Mesh(moonGeo, moonMat);
  moon.name = 'visual-atmosphere-moon';
  moon.scale.setScalar(18);
  moon.frustumCulled = false;
  moon.renderOrder = -18;
  group.add(moon);

  const glowTex = glowTexture();
  const moonGlowMat = new THREE.SpriteMaterial({
    map: glowTex,
    color: 0xcbb89a,
    transparent: true,
    opacity: 0,
    depthWrite: false,
    depthTest: true,
    blending: THREE.AdditiveBlending,
    fog: false,
  });
  const moonGlow = new THREE.Sprite(moonGlowMat);
  moonGlow.name = 'visual-atmosphere-moon-glow';
  moonGlow.scale.set(62, 62, 1);
  moonGlow.frustumCulled = false;
  moonGlow.renderOrder = -18;
  group.add(moonGlow);

  // ----------------------------------------------------------- sun glow -----
  const sunGlowMat = new THREE.SpriteMaterial({
    map: glowTex,
    color: 0xfff2dc,
    transparent: true,
    opacity: 0.18,
    depthWrite: false,
    depthTest: true,
    blending: THREE.AdditiveBlending,
    fog: false,
  });
  const sunGlow = new THREE.Sprite(sunGlowMat);
  sunGlow.name = 'visual-atmosphere-sun-glow';
  sunGlow.scale.set(90, 90, 1);
  sunGlow.frustumCulled = false;
  sunGlow.renderOrder = -18;
  group.add(sunGlow);

  // The post depth prepass at quality 2 swaps in a MeshDepthMaterial, which
  // draws every sprite as its full quad: the cloud texture is alpha-cut inside
  // the quad, but the depth pass ignores alpha. The ink depth-edge pass then
  // sees a step between the quad (460-650 m) and the dome (830 m) and outlines
  // the whole sprite as a rectangle. Keep alpha billboards out of that pass.
  const skySprites = [cloudPool, birds, moonGlow, sunGlow];
  let rswAtmoRenderBase = null, rswAtmoRenderHook = null;
  if (renderer && typeof renderer.render === 'function') {
    rswAtmoRenderBase = renderer.render.bind(renderer);
    rswAtmoRenderHook = function (rswScene, rswCam) {
      const depthPass = rswScene === scene && rswScene.overrideMaterial &&
        rswScene.overrideMaterial.isMeshDepthMaterial === true;
      if (!depthPass) return rswAtmoRenderBase(rswScene, rswCam);
      const prevVisible = skySprites.map((o) => o.visible);
      for (const o of skySprites) o.visible = false;
      try { return rswAtmoRenderBase(rswScene, rswCam); }
      finally { skySprites.forEach((o, i) => { o.visible = prevVisible[i]; }); }
    };
    renderer.render = rswAtmoRenderHook;
  }

  // --------------------------------------------------------------- state ----
  const moonDir = new THREE.Vector3(0.18, 0.14, -0.97).normalize();
  let quality = 2;
  let currentPreset = 'Noon';
  let currentVariant = 'noon';
  let updated = false;
  let disposed = false;
  let visibleClouds = 0;
  let cloudCoverNow = 0;
  let cloudNimbusNow = 0;
  let cloudVirgaOn = false;
  let cloudBirdsOn = false;
  let cloudVariantNow = 'clearDawn';
  let phoneCloudDrop = false; // S7 Q0 budget: cloud band hidden while the raid card batch draws the moon
  const cloudTint = new THREE.Color(0xe9d4be);
  const virgaTint = new THREE.Color(0x9aa8ae);
  const _nightLift = new THREE.Color(0xc6d4e0);
  const _virgaLift = new THREE.Color(0x8fa0a8);
  const _presetTint = new THREE.Color();
  const _cloudPlan = {};
  const PRESET_VARIANT = { Dawn: 'clearDawn', Noon: 'clearDawn', Golden: 'goldenDusk', Dusk: 'goldenDusk', Night: 'moonlitNight' };

  function applyVisibility() {
    const starCount = quality >= 2 ? STAR_MAX : quality === 1 ? Math.floor(STAR_MAX * 0.55) : 0;
    starGeo.setDrawRange(0, starCount);
    stars.visible = quality >= 1 && starMat.opacity > 0.01 && starCount > 0;

    // Night/moon visibility follows the opacity the variant look wrote, so a
    // forced Moonlit Night shows the moon even when the clock preset is Noon.
    // S7: at Q0 the crescent is drawn as a card inside the raid card batch
    // (rsw_raid_cards, cell 5), so the separate moon quad is Q1+ only and the
    // additive halo sprite stays Q1+ too. Q0 pays no extra moon draw.
    moon.visible = moonMat.opacity > 0.01 && quality >= 1;
    moonGlow.visible = quality >= 1 && moon.visible && moonGlowMat.opacity > 0.01;
    sunGlow.visible = quality >= 1
      && uniforms.uSunDir.value.y > -0.05 && sunGlowMat.opacity > 0.01;
    dome.visible = true;
  }

  // S2: fill the one instanced cloud pool from cloudPlan(). No allocation,
  // one draw call: up to 14 cloud quads (3 on Q0) plus the virga card when
  // gathering is active. Each quad samples its atlas cell with the 8 px bleed
  // rect, tinted per variant, opacity = slot alpha x smooth cloudCover fade.
  function applyClouds(variantId, cover, tint) {
    const id = VARIANT_COVER[variantId] ? variantId : 'clearDawn';
    cloudVariantNow = id;
    cloudCoverNow = clamp(Number.isFinite(cover) ? cover : 0, 0, 1);
    const plan = cloudPlan(id, cloudCoverNow, quality, _cloudPlan);
    const pos = cloudGeo.getAttribute('iPos');
    const siz = cloudGeo.getAttribute('iSize');
    const uvs = cloudGeo.getAttribute('iUv');
    const col = cloudGeo.getAttribute('iColor');
    let q = 0;
    for (let i = 0; i < plan.slots.length; i++) {
      const s = plan.slots[i];
      if (!s.visible) continue;
      const cell = cellByName(s.cell);
      if (!cell) continue;
      const az = s.az * Math.PI / 180;
      const buv = cell.quadUv;
      pos.setXYZ(q, Math.cos(az) * s.dist, s.y, Math.sin(az) * s.dist);
      siz.setXY(q, s.w, s.h);
      uvs.setXYZW(q, buv.u0, buv.v0, buv.u1, buv.v1);
      col.setXYZW(q, tint.r, tint.g, tint.b, s.opacity);
      q += 1;
    }
    cloudVirgaOn = !!plan.virga.visible;
    if (cloudVirgaOn) {
      const cell = cellByName(plan.virga.cell);
      if (cell) {
        const az = plan.virga.az * Math.PI / 180;
        const buv = cell.quadUv;
        pos.setXYZ(q, Math.cos(az) * plan.virga.dist, plan.virga.y, Math.sin(az) * plan.virga.dist);
        siz.setXY(q, plan.virga.w, plan.virga.h);
        uvs.setXYZW(q, buv.u0, buv.v0, buv.u1, buv.v1);
        col.setXYZW(q, virgaTint.r, virgaTint.g, virgaTint.b, plan.virga.opacity);
        q += 1;
      } else {
        cloudVirgaOn = false;
      }
    }
    cloudGeo.instanceCount = q;
    cloudPool.visible = q > 0 && !(phoneCloudDrop && quality === 0);
    pos.needsUpdate = true; siz.needsUpdate = true; uvs.needsUpdate = true; col.needsUpdate = true;
    visibleClouds = plan.count;
    cloudNimbusNow = plan.nimbus;
    cloudBirdsOn = !!plan.birds.visible;
    birdMat.opacity = plan.birds.opacity;
    birds.visible = cloudBirdsOn;
    if (cloudBirdsOn) {
      const n = BIRD_SPEC.count;
      for (let i = 0; i < n; i++) {
        const a = birdAngle + (i / n) * Math.PI * 2;
        const r = BIRD_SPEC.radius + (i % 2 ? 9 : -7);
        birdPos[i * 3] = Math.cos(a) * r;
        birdPos[i * 3 + 1] = BIRD_SPEC.height + Math.sin(a * 3 + i) * 5;
        birdPos[i * 3 + 2] = Math.sin(a) * r * 0.82;
      }
      birdGeo.getAttribute('position').needsUpdate = true;
    }
    return plan;
  }

  // Cloud tint per look: the variant's cloud colour, lifted toward pale slate
  // at night so the moonlit patches read against the navy sky; virga is a
  // touch cooler than the cloud mass.
  function setCloudTint(hex, night) {
    cloudTint.set(hex);
    if (night) cloudTint.lerp(_nightLift, 0.62);
    virgaTint.copy(cloudTint).lerp(_virgaLift, 0.35);
  }

  // Fog colour sync: one Color copy per frame when fog changes, no draw cost.
  // scene.fog.color is the single writer (grade + zone + weather + dread).
  function setFogColor(c) {
    if (disposed || !c) return null;
    const u = uniforms.uFogColor.value;
    if (c.isColor) {
      if (u.r !== c.r || u.g !== c.g || u.b !== c.b) u.copy(c);
    } else {
      u.set(c);
    }
    return u;
  }

  function setPreset(name, preset) {
    if (disposed) return;
    const p = preset || {};
    const n = PRESET_ORDER.includes(name) ? name : (p.name || 'Noon');
    currentPreset = n;

    const look = SKY_LOOKS[n];
    const top = uniforms.uTopColor.value.set(look ? look.top : (p.hemiSky ?? 0x123f6a));
    uniforms.uMidColor.value.set(look ? look.mid : (p.hemiSky ?? 0x6f9bc0));
    const horizon = uniforms.uHorizonColor.value.set(look ? look.horizon : (p.fog ?? 0xdde5e3));
    const ground = uniforms.uGroundColor.value.set(look ? look.ground : (p.hemiGround ?? 0x8a8a6a));
    if (!look) ground.lerp(horizon, 0.55);

    uniforms.uSunColor.value.set(p.sun ?? 0xfff2dc);
    const sp = p.sunPos;
    if (Array.isArray(sp)) _v.set(sp[0], sp[1], sp[2]);
    else if (sp && sp.isVector3) _v.copy(sp);
    else _v.set(-70, 118, 55);
    if (_v.lengthSq() < 1e-8) _v.set(-70, 118, 55);
    _v.normalize();
    uniforms.uSunDir.value.copy(_v);

    uniforms.uSunIntensity.value = n === 'Night' ? 0.0
      : clamp((p.sunI ?? 3.1) / 3.1, 0.25, 1.25);
    uniforms.uHaze.value = look ? look.haze
      : n === 'Golden' ? 0.85
      : n === 'Dawn' ? 0.70
      : n === 'Dusk' ? 0.65
      : n === 'Night' ? 0.35 : 0.55;

    starMat.opacity = n === 'Night' ? 0.78 : n === 'Dusk' ? 0.08 : 0;
    moonMat.opacity = n === 'Night' ? 0.92 : n === 'Dusk' ? 0.14 : 0;
    moonGlowMat.opacity = n === 'Night' ? 0.30 : n === 'Dusk' ? 0.06 : 0;

    const pVariant = PRESET_VARIANT[n] || 'clearDawn';
    _presetTint.set(look ? look.cloud
      : n === 'Night' ? 0x33445e
      : n === 'Dusk' ? 0x9aa8c4
      : n === 'Golden' ? 0xffd2a8
      : n === 'Dawn' ? 0xffdcc4 : 0xffffff);
    setCloudTint(_presetTint.getHex(), n === 'Night');
    applyClouds(pVariant, VARIANT_COVER[pVariant], cloudTint);

    sunGlowMat.color.copy(uniforms.uSunColor.value);
    sunGlowMat.opacity = look ? look.sunGlow
      : n === 'Golden' ? 0.30
      : n === 'Dawn' ? 0.24
      : n === 'Dusk' ? 0.20
      : n === 'Night' ? 0.0 : 0.16;

    // The moon is a visual direction, not the light direction. At night the
    // light comes from the moon, but the visible moon sits in the default view.
    if (look && look.moon) moonDir.set(look.moon[0], look.moon[1], look.moon[2]).normalize();
    else moonDir.copy(uniforms.uSunDir.value);
    moon.position.copy(moonDir).multiplyScalar(MOON_RADIUS);
    moonGlow.position.copy(moon.position);
    sunGlow.position.copy(uniforms.uSunDir.value).multiplyScalar(SUN_GLOW_RADIUS);

    applyVisibility();
  }

  // Variant-driven sky (atmosphere S1): one call writes sky, sun/moon and
  // cloud tint from the flat look game.js got from variantLook(). No new
  // mesh, no new pass, no new texture. `look` = the composeGrade output:
  // { sun, sunI, sunPos, skyLook: { top, mid, horizon, ground, haze, farHaze,
  //   cloud, cloudOpacity, sunGlow, star, moon, moonDir } }.
  function setVariant(id, look) {
    if (disposed || !look) return;
    currentVariant = id || currentVariant;
    const sk = look.skyLook || null;
    const u = uniforms;
    const sp = look.sunPos;
    if (Array.isArray(sp)) _v.set(sp[0], sp[1], sp[2]);
    else if (sp && sp.isVector3) _v.copy(sp);
    else _v.set(-70, 118, 55);
    if (_v.lengthSq() < 1e-8) _v.set(-70, 118, 55);
    _v.normalize();
    u.uSunDir.value.copy(_v);
    if (look.sun != null) u.uSunColor.value.set(look.sun);
    const sunI = Number.isFinite(look.sunI) ? look.sunI : 3.1;
    const nightSky = !!(sk && sk.moon > 0.4);
    u.uSunIntensity.value = clamp((sunI - 1.0) / 2.1, 0.0, 1.25) * (nightSky ? 0.35 : 1);
    if (sk) {
      u.uTopColor.value.set(sk.top);
      u.uMidColor.value.set(sk.mid);
      u.uHorizonColor.value.set(sk.horizon);
      u.uGroundColor.value.set(sk.ground);
      u.uHaze.value = sk.haze;
      u.uFarHaze.value = sk.farHaze;
      u.uFogAmount.value = Number.isFinite(look.fogAmount) ? clamp(look.fogAmount, 0, 1) : 0.1;
      starMat.opacity = sk.star;
      moonMat.opacity = sk.moon;
      moonGlowMat.opacity = sk.moon * 0.32;
      setCloudTint(sk.cloud, nightSky);
      sunGlowMat.opacity = sk.sunGlow;
      if (sk.moonDir) moonDir.set(sk.moonDir[0], sk.moonDir[1], sk.moonDir[2]).normalize();
      else moonDir.copy(_v);
      moon.position.copy(moonDir).multiplyScalar(MOON_RADIUS);
      moonGlow.position.copy(moon.position);
    }
    sunGlowMat.color.copy(u.uSunColor.value);
    sunGlow.position.copy(_v).multiplyScalar(SUN_GLOW_RADIUS);
    // S2 clouds: cloudCover comes from the variant look (clock row blended
    // with the weather state's cloudCover by variantLook).
    const cover = Number.isFinite(look.cloudCover) ? look.cloudCover : (VARIANT_COVER[currentVariant] ?? 0.25);
    applyClouds(currentVariant, cover, cloudTint);
    applyVisibility();
  }

  // S7 Q0 phone budget: the faint cloud band (1 draw at Q0 night) is hidden
  // while the raid card batch is on screen, paying for that batch so the Q0
  // draw-call total does not rise.
  function setPhoneCloudBudget(drop) {
    phoneCloudDrop = !!drop;
    cloudPool.visible = cloudGeo.instanceCount > 0 && !(phoneCloudDrop && quality === 0);
    return phoneCloudDrop;
  }

  function setQuality(level) {
    if (disposed) return quality;
    const n = Math.round(Number(level));
    quality = clamp(Number.isFinite(n) ? n : 2, 0, 2);
    applyClouds(cloudVariantNow, cloudCoverNow, cloudTint);
    applyVisibility();
    return quality;
  }

  function update(dt, cam) {
    if (disposed) return;
    const c = cam || camera;
    if (c && c.position) group.position.copy(c.position);
    // S7: the crescent quad faces the camera (group is camera-centred).
    if (c && c.quaternion && moon.visible) moon.quaternion.copy(c.quaternion);
    if (scene.fog && scene.fog.color) setFogColor(scene.fog.color);
    if (sun && sun.position) {
      if (sun.target && sun.target.position) _v.copy(sun.position).sub(sun.target.position);
      else _v.copy(sun.position);
      if (_v.lengthSq() > 1e-8) {
        _v.normalize();
        if (_v.distanceToSquared(uniforms.uSunDir.value) > 1e-8) {
          uniforms.uSunDir.value.copy(_v);
          sunGlow.position.copy(_v).multiplyScalar(SUN_GLOW_RADIUS);
          applyVisibility();
        }
      }
    }
    if (dt > 0) birdAngle += dt * BIRD_SPEC.speed;
    if (cloudBirdsOn) {
      // 5 flecks on a slow circle round the camera (group-local = camera-relative).
      const n = BIRD_SPEC.count;
      for (let i = 0; i < n; i++) {
        const a = birdAngle + (i / n) * Math.PI * 2;
        const r = BIRD_SPEC.radius + (i % 2 ? 9 : -7);
        birdPos[i * 3] = Math.cos(a) * r;
        birdPos[i * 3 + 1] = BIRD_SPEC.height + Math.sin(a * 3 + i) * 5;
        birdPos[i * 3 + 2] = Math.sin(a) * r * 0.82;
      }
      birdGeo.getAttribute('position').needsUpdate = true;
    }
    updated = true;
  }

  function debug() {
    return {
      preset: currentPreset,
      variant: currentVariant,
      farHaze: +uniforms.uFarHaze.value.toFixed(3),
      fogAmount: +uniforms.uFogAmount.value.toFixed(2),
      quality,
      clouds: visibleClouds,
      cloudCover: +cloudCoverNow.toFixed(3),
      cloudNimbus: cloudNimbusNow,
      cloudCap: CLOUD_TIER_CAP[quality],
      cloudQuads: cloudGeo.instanceCount,
      cloudVirga: cloudVirgaOn,
      cloudBirds: cloudBirdsOn ? BIRD_SPEC.count : 0,
      cloudAtlas: ATLAS_SIZE,
      stars: stars.visible ? starGeo.drawRange.count : 0,
      moon: moonMat.opacity > 0.01,
      moonCrescent: true,
      moonMesh: moon.visible,
      moonOpacity: +moonMat.opacity.toFixed(3),
      moonWorld: [moon.position.x + group.position.x, moon.position.y + group.position.y, moon.position.z + group.position.z],
      moonSize: 18,
      cloudBudgetDrop: phoneCloudDrop,
      sunGlow: sunGlow.visible,
      dome: dome.visible,
      skyHidden: sky ? !sky.visible : false,
      renderCheck: updated,
      drawCalls: renderer ? renderer.info.render.calls : 0,
      triangles: renderer ? renderer.info.render.triangles : 0,
      sunDir: [uniforms.uSunDir.value.x, uniforms.uSunDir.value.y, uniforms.uSunDir.value.z],
      fogColor: '#' + uniforms.uFogColor.value.getHexString(),
      fogMatch: scene.fog && scene.fog.color
        ? uniforms.uFogColor.value.equals(scene.fog.color) : null,
      fogBand: 0.16,
      groupChildren: group.children.length,
    };
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (renderer && renderer.render === rswAtmoRenderHook) renderer.render = rswAtmoRenderBase;
    scene.remove(group);
    if (sky) sky.visible = oldSkyVisible !== null ? oldSkyVisible : true;
    uniforms.uWash.value.dispose();
    domeGeo.dispose();
    domeMat.dispose();
    starGeo.dispose();
    starMat.dispose();
    starTex.dispose();
    cloudTex.dispose();
    cloudMat.dispose();
    cloudGeo.dispose();
    birdGeo.dispose();
    birdMat.dispose();
    birdTex.dispose();
    moonGeo.dispose();
    moonMat.dispose();
    moonTex.dispose();
    moonGlowMat.dispose();
    sunGlowMat.dispose();
    glowTex.dispose();
  }

  // Start at the painted Noon look. The caller can immediately override it.
  setPreset('Noon', {
    sun: 0xffd8ab, sunI: 3.6, sunPos: [-105, 82, 44],
    hemiSky: 0xbcc4c1, hemiGround: 0x8b7a62, fog: 0xd7c4a5,
  });
  if (camera && camera.position) group.position.copy(camera.position);
  if (scene.fog && scene.fog.color) setFogColor(scene.fog.color);

  // QA readback: the painted atlas as a PNG data URL (used once per evidence run).
  const cloudAtlasPNG = () => atlasCanvas.toDataURL('image/png');
  return { group, update, setPreset, setVariant, setFogColor, setQuality, setPhoneCloudBudget, dispose, debug, cloudAtlasPNG };
}

// Procedural sky and atmosphere for Rogersville Skate World.
//
// The shipped game used a 4x256 canvas gradient on a sphere. This module keeps
// that sphere object untouched (game.js still writes sky.material.color) but
// hides it and draws a small shader dome instead. The dome gives a real
// vertical gradient, a soft sun disk, horizon haze and a cheap night sky.
//
// Everything is procedural: no image files, no addons, no per-frame allocation.
// The module is deliberately conservative: one opaque dome, one instanced cloud
// mesh, one points cloud, one moon sphere and two sprites. Quality 0 keeps only
// the gradient and sun disk.

import * as THREE from 'three';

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

function cloudTexture() {
  // Painted cloud daubs: a dusty underside wash and flatter warm-white tops
  // with a firm edge, not an airbrushed radial blob. Same 256x128 canvas.
  const c = document.createElement('canvas');
  c.width = 256; c.height = 128;
  const g = c.getContext('2d');
  const puffs = [
    [58, 74, 42], [102, 56, 48], [148, 62, 50],
    [188, 74, 40], [124, 82, 36], [80, 84, 34],
  ];
  g.fillStyle = 'rgba(120,104,88,0.62)';
  for (const [x, y, r] of puffs) {
    g.beginPath();
    g.ellipse(x + 4, y + 8, r * 1.04, r * 0.58, 0, 0, Math.PI * 2);
    g.fill();
  }
  for (const [x, y, r] of puffs) {
    const grad = g.createRadialGradient(x, y - r * 0.12, 0, x, y, r);
    grad.addColorStop(0.00, 'rgba(255,250,238,0.98)');
    grad.addColorStop(0.70, 'rgba(255,245,228,0.94)');
    grad.addColorStop(0.86, 'rgba(246,232,212,0.66)');
    grad.addColorStop(1.00, 'rgba(240,224,202,0)');
    g.fillStyle = grad;
    g.beginPath();
    g.ellipse(x, y, r * 1.10, r * 0.68, 0, 0, Math.PI * 2);
    g.fill();
  }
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
    uTopColor: { value: new THREE.Color(0x123f6a) },
    uMidColor: { value: new THREE.Color(0x6f9bc0) },
    uHorizonColor: { value: new THREE.Color(0xdde5e3) },
    uGroundColor: { value: new THREE.Color(0x6b7050) },
    uSunColor: { value: new THREE.Color(0xfff2dc) },
    uSunDir: { value: new THREE.Vector3(-0.45, 0.78, 0.35).normalize() },
    uSunIntensity: { value: 1.0 },
    uHaze: { value: 0.55 },
    uFarHaze: { value: 0.30 },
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
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 uTopColor;
      uniform vec3 uMidColor;
      uniform vec3 uHorizonColor;
      uniform vec3 uGroundColor;
      uniform vec3 uSunColor;
      uniform vec3 uSunDir;
      uniform float uSunIntensity;
      uniform float uHaze;
      uniform float uFarHaze;
      uniform vec3 uFogColor;
      varying vec3 vDir;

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

        // Broad hand-painted wash bands across the dome: two cheap sine
        // streaks flatten the gradient into a comic-panel sky without a
        // texture sample. World-stable because the dome follows the camera.
        float wash = sin(h * 34.0 + dir.x * 3.0) * 0.5 + 0.5;
        wash = mix(wash, sin(h * 11.0 - dir.z * 2.2 + 1.7) * 0.5 + 0.5, 0.5);
        col *= 0.945 + wash * 0.075;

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

        // Fog and sky share one colour: the eye-level horizon band is the live
        // scene fog colour, so far terrain fogged to that colour melts into
        // the dome. Higher sky keeps the painted palette.
        float rswFogBand = 1.0 - smoothstep(0.0, 0.16, abs(h));
        // Far haze (atmosphere S1): lifts the fog wash into the low sky with
        // the variant's farHaze, so a 3 km fog far still melts the far ridge.
        float rswFarHaze = (1.0 - smoothstep(0.0, 0.34, abs(h))) * clamp(uFarHaze, 0.0, 1.0);
        rswFogBand = max(rswFogBand, rswFarHaze * 0.62);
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
  // Soft billboard clouds: one procedural canvas texture, eight sprites. This
  // is cheaper and softer than low-poly spheres, and it always faces the camera.
  const cloudTex = cloudTexture();
  const cloudMat = new THREE.SpriteMaterial({
    map: cloudTex,
    color: 0xffffff,
    transparent: true,
    opacity: 0.50,
    depthWrite: false,
    depthTest: true,
    fog: false,
  });
  const clouds = new THREE.Group();
  clouds.name = 'visual-atmosphere-clouds';
  clouds.renderOrder = -17;
  const cloudSprites = [];
  for (let i = 0; i < 8; i++) {
    // Even coverage around the horizon, with a little jitter so it does not
    // look like a ring. One sprite always sits near the default view (-Z).
    const az = (i / 8) * Math.PI * 2 - Math.PI / 2 + (rng() - 0.5) * 0.35;
    const radius = 460 + rng() * 190;
    const y = 70 + rng() * 105;
    const sprite = new THREE.Sprite(cloudMat);
    sprite.position.set(Math.cos(az) * radius, y, Math.sin(az) * radius);
    const w = 150 + rng() * 85;
    sprite.scale.set(w, w * (0.32 + rng() * 0.12), 1);
    sprite.renderOrder = -17;
    sprite.frustumCulled = false;
    clouds.add(sprite);
    cloudSprites.push(sprite);
  }
  group.add(clouds);

  // ---------------------------------------------------------------- moon ----
  const moonGeo = new THREE.SphereGeometry(1, 16, 12);
  const moonMat = new THREE.MeshBasicMaterial({
    color: 0xd9cfbc,
    transparent: true,
    opacity: 0,
    depthWrite: false,
    depthTest: true,
    fog: false,
  });
  const moon = new THREE.Mesh(moonGeo, moonMat);
  moon.name = 'visual-atmosphere-moon';
  moon.scale.setScalar(8.5);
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
  const skySprites = [clouds, moonGlow, sunGlow];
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
  let visibleClouds = cloudSprites.length;

  function applyVisibility() {
    const cloudCount = quality >= 2 ? cloudSprites.length
      : quality === 1 ? Math.floor(cloudSprites.length * 0.55) : 0;
    for (let i = 0; i < cloudSprites.length; i++) cloudSprites[i].visible = i < cloudCount;
    clouds.visible = cloudCount > 0;
    visibleClouds = cloudCount;

    const starCount = quality >= 2 ? STAR_MAX : quality === 1 ? Math.floor(STAR_MAX * 0.55) : 0;
    starGeo.setDrawRange(0, starCount);
    stars.visible = quality >= 1 && starMat.opacity > 0.01 && starCount > 0;

    // Night/moon visibility follows the opacity the variant look wrote, so a
    // forced Moonlit Night shows the moon even when the clock preset is Noon.
    moon.visible = quality >= 1 && moonMat.opacity > 0.01;
    moonGlow.visible = moon.visible && moonGlowMat.opacity > 0.01;
    sunGlow.visible = quality >= 1
      && uniforms.uSunDir.value.y > -0.05 && sunGlowMat.opacity > 0.01;
    dome.visible = true;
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

    cloudMat.color.set(look ? look.cloud
      : n === 'Night' ? 0x33445e
      : n === 'Dusk' ? 0x9aa8c4
      : n === 'Golden' ? 0xffd2a8
      : n === 'Dawn' ? 0xffdcc4 : 0xffffff);
    cloudMat.opacity = look ? look.cloudOpacity
      : n === 'Night' ? 0.14
      : n === 'Dusk' ? 0.28
      : n === 'Golden' ? 0.48 : 0.50;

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
      starMat.opacity = sk.star;
      moonMat.opacity = sk.moon;
      moonGlowMat.opacity = sk.moon * 0.32;
      cloudMat.color.set(sk.cloud);
      cloudMat.opacity = sk.cloudOpacity;
      sunGlowMat.opacity = sk.sunGlow;
      if (sk.moonDir) moonDir.set(sk.moonDir[0], sk.moonDir[1], sk.moonDir[2]).normalize();
      else moonDir.copy(_v);
      moon.position.copy(moonDir).multiplyScalar(MOON_RADIUS);
      moonGlow.position.copy(moon.position);
    }
    sunGlowMat.color.copy(u.uSunColor.value);
    sunGlow.position.copy(_v).multiplyScalar(SUN_GLOW_RADIUS);
    applyVisibility();
  }

  function setQuality(level) {
    if (disposed) return quality;
    const n = Math.round(Number(level));
    quality = clamp(Number.isFinite(n) ? n : 2, 0, 2);
    applyVisibility();
    return quality;
  }

  function update(dt, cam) {
    if (disposed) return;
    const c = cam || camera;
    if (c && c.position) group.position.copy(c.position);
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
    if (dt > 0) clouds.rotation.y += dt * 0.0012;
    updated = true;
  }

  function debug() {
    return {
      preset: currentPreset,
      variant: currentVariant,
      farHaze: +uniforms.uFarHaze.value.toFixed(3),
      quality,
      clouds: visibleClouds,
      stars: stars.visible ? starGeo.drawRange.count : 0,
      moon: moon.visible,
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
    domeGeo.dispose();
    domeMat.dispose();
    starGeo.dispose();
    starMat.dispose();
    starTex.dispose();
    cloudTex.dispose();
    cloudMat.dispose();
    moonGeo.dispose();
    moonMat.dispose();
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

  return { group, update, setPreset, setVariant, setFogColor, setQuality, dispose, debug };
}

// Day/night cycle for Rogersville: one progress value drives the sky.
//
// Progress 0 = dawn, 0.25 = noon, 0.5 = golden, 0.75 = dusk, 1 = night.
// The four daylight keys copy the shipped TOD_PRESETS values from game.js, so
// the town looks unchanged at those points. Night is a fifth, readable key:
// a deep blue-grey sky and a low cool sun, not black.
//
// The module does not read input or the clock. The caller owns the run timer and
// calls setProgress(t01). update(dt, playerX, playerY) only keeps the sun near
// the player, the same way game.js does: sun.position = player + preset offset,
// with the map Y axis mapped to three's -Z.

import * as THREE from 'three';

const PRESETS = [
  {
    name: 'Dawn', icon: '\u{1F305}', p: 0,
    sun: 0xffc387, sunI: 2.2, sunPos: [110, 38, 40],
    hemiSky: 0xbccfe8, hemiGround: 0x70705a, hemiI: 0.45,
    fog: 0xd9d2c2, fogNear: 180, fogFar: 1100, sky: 0xffd9b0, exposure: 0.92,
  },
  {
    name: 'Noon', icon: '\u2600\uFE0F', p: 0.25,
    sun: 0xfff2dc, sunI: 3.1, sunPos: [-70, 118, 55],
    hemiSky: 0xd6e6f4, hemiGround: 0x6b7050, hemiI: 0.5,
    fog: 0xcfd6d2, fogNear: 260, fogFar: 1500, sky: 0xffffff, exposure: 0.95,
  },
  {
    name: 'Golden', icon: '\u{1F307}', p: 0.5,
    sun: 0xffb36b, sunI: 2.85, sunPos: [-120, 42, 60],
    hemiSky: 0xe8d9b8, hemiGround: 0x77684a, hemiI: 0.42,
    fog: 0xe3cdaa, fogNear: 200, fogFar: 1200, sky: 0xffc98a, exposure: 1.12,
  },
  {
    name: 'Dusk', icon: '\u{1F306}', p: 0.75,
    sun: 0xff8a5c, sunI: 1.3, sunPos: [130, 18, 30],
    hemiSky: 0x5f7596, hemiGround: 0x3d4450, hemiI: 0.38,
    fog: 0x7d8aa0, fogNear: 140, fogFar: 900, sky: 0x8fa3cc, exposure: 0.88,
  },
  {
    // Night is a gameplay addition, not a shipped look. It stays readable:
    // a cool moon, enough hemisphere light to see the road, fog closing in.
    name: 'Night', icon: '\u{1F319}', p: 1,
    sun: 0xb3c8e6, sunI: 0.7, sunPos: [80, 62, -40],
    hemiSky: 0x3d5578, hemiGround: 0x20262f, hemiI: 0.9,
    fog: 0x1b2838, fogNear: 110, fogFar: 750, sky: 0x17263a, exposure: 0.84,
  },
];

const ORDER = PRESETS.map(k => k.name);

// Pre-build every key once: colors, vectors and the sun offset.
const KEYS = PRESETS.map(k => ({
  ...k,
  sunColor: new THREE.Color(k.sun),
  hemiSkyColor: new THREE.Color(k.hemiSky),
  hemiGroundColor: new THREE.Color(k.hemiGround),
  fogColor: new THREE.Color(k.fog),
  skyColor: new THREE.Color(k.sky),
  offset: new THREE.Vector3(k.sunPos[0], k.sunPos[1], k.sunPos[2]),
}));

const clamp01 = v => Math.min(1, Math.max(0, v));
const lerp = (a, b, t) => a + (b - a) * t;

export function createDayNight({ scene, sun, hemi, sky, fog, renderer } = {}) {
  const fogRef = fog || (scene && scene.fog) || null;
  const skyMat = sky && sky.material ? sky.material : null;
  const sceneRef = scene || null;

  let progress = 0.25; // match the shipped Noon default
  let lastWritten = NaN;
  // One reusable set, so a frame writes no new objects.
  const offset = new THREE.Vector3();
  const sunTarget = sun && sun.target ? sun.target : null;

  function keyFor(t) {
    let i = 0;
    while (i < KEYS.length - 2 && t > KEYS[i + 1].p) i += 1;
    return i;
  }

  function phaseName(t) {
    let best = KEYS[0];
    let bestD = Infinity;
    for (const k of KEYS) {
      const d = Math.abs(k.p - t);
      if (d < bestD) { bestD = d; best = k; }
    }
    return best.name;
  }

  function write(t) {
    if (!Number.isFinite(t)) return;
    const i = keyFor(t);
    const a = KEYS[i];
    const b = KEYS[i + 1];
    const span = b.p - a.p || 1;
    const f = clamp01((t - a.p) / span);

    if (sun) {
      if (sun.color && sun.color.isColor) sun.color.copy(a.sunColor).lerp(b.sunColor, f);
      sun.intensity = lerp(a.sunI, b.sunI, f);
      offset.lerpVectors(a.offset, b.offset, f);
    }
    if (hemi) {
      if (hemi.color && hemi.color.isColor) hemi.color.copy(a.hemiSkyColor).lerp(b.hemiSkyColor, f);
      if (hemi.groundColor && hemi.groundColor.isColor) {
        hemi.groundColor.copy(a.hemiGroundColor).lerp(b.hemiGroundColor, f);
      }
      hemi.intensity = lerp(a.hemiI, b.hemiI, f);
    }
    if (fogRef) {
      if (fogRef.color && fogRef.color.isColor) fogRef.color.copy(a.fogColor).lerp(b.fogColor, f);
      fogRef.near = lerp(a.fogNear, b.fogNear, f);
      fogRef.far = lerp(a.fogFar, b.fogFar, f);
    }
    if (skyMat) {
      if (skyMat.color && skyMat.color.isColor) skyMat.color.copy(a.skyColor).lerp(b.skyColor, f);
      // A tinted sky material stays opaque and unlit. Do not touch its map.
    }
    if (renderer) renderer.toneMappingExposure = lerp(a.exposure, b.exposure, f);

    lastWritten = t;
  }

  function setProgress(t) {
    const n = Number(t);
    // Ignore NaN/undefined: keep the last valid lighting rather than writing
    // NaN into colors or leaving progress stuck at a non-finite value.
    if (!Number.isFinite(n)) return progress;
    const v = clamp01(n);
    // Same frame or a repeated call: do nothing. Colours are expensive writes.
    if (Math.abs(v - lastWritten) < 1e-6) { progress = v; return progress; }
    progress = v;
    write(v);
    return progress;
  }

  // Keep the sun around the player, as game.js does. Call it every frame with
  // the player position; without the numbers it leaves the sun where it is.
  function update(dt, playerX, playerY) {
    if (sun && Number.isFinite(playerX) && Number.isFinite(playerY)) {
      sun.position.set(playerX + offset.x, offset.y, -playerY + offset.z);
      if (sunTarget) {
        sunTarget.position.set(playerX, 0, -playerY);
        if (sunTarget.updateMatrixWorld) sunTarget.updateMatrixWorld();
      }
    }
    // dt is accepted for symmetry with other systems; the clock is external.
    return dt;
  }

  function apply(name) {
    const i = ORDER.indexOf(name);
    if (i < 0) return false;
    setProgress(KEYS[i].p);
    return true;
  }

  // Start at the shipped default.
  write(progress);

  return {
    setProgress,
    getProgress: () => progress,
    getPhase: () => phaseName(progress),
    getIcon: () => (KEYS.find(k => k.name === phaseName(progress)) || KEYS[1]).icon,
    update,
    apply,
    list: () => ORDER.slice(),
    // Read-only debug hook for the test page; never mutated by the caller.
    _keys: KEYS,
  };
}

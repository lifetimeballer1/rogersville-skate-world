// Day/night cycle for Rogersville: one progress value drives the sky.
//
// Progress 0 = dawn, 0.25 = noon, 0.5 = golden, 0.75 = dusk, 1 = night.
// The four daylight keys mirror the shipped TOD_PRESETS values from game.js.
// All keys use the warm, dusty, sun-bleached palette of the painted look:
// lower and warmer sun, stronger distance haze, muted sky, and a darker night
// so lamps and campfires read warm by contrast.
//
// The module does not read input or the clock. The caller owns the run timer and
// calls setProgress(t01). update(dt, playerX, playerY) only keeps the sun near
// the player, the same way game.js does: sun.position = player + preset offset,
// with the map Y axis mapped to three's -Z.

import * as THREE from 'three';

const PRESETS = [
  {
    name: 'Dawn', icon: '\u{1F305}', p: 0,
    sun: 0xffb878, sunI: 2.9, sunPos: [125, 36, 48],
    hemiSky: 0xaeb9bf, hemiGround: 0x7a6b57, hemiI: 0.50,
    fog: 0xd8c3a3, fogNear: 95, fogFar: 680, sky: 0xe8c59b, exposure: 0.94,
  },
  {
    name: 'Noon', icon: '\u2600\uFE0F', p: 0.25,
    sun: 0xffd8ab, sunI: 3.6, sunPos: [-105, 82, 44],
    hemiSky: 0xbcc4c1, hemiGround: 0x8b7a62, hemiI: 0.55,
    fog: 0xd7c4a5, fogNear: 115, fogFar: 760, sky: 0xe9d8ba, exposure: 0.97,
  },
  {
    name: 'Golden', icon: '\u{1F307}', p: 0.5,
    sun: 0xffac60, sunI: 3.5, sunPos: [-135, 42, 58],
    hemiSky: 0xd2bda0, hemiGround: 0x8c7250, hemiI: 0.52,
    fog: 0xdcb88a, fogNear: 95, fogFar: 620, sky: 0xe9b981, exposure: 1.04,
  },
  {
    name: 'Dusk', icon: '\u{1F306}', p: 0.75,
    sun: 0xee8552, sunI: 2.0, sunPos: [135, 20, 34],
    hemiSky: 0x6f7078, hemiGround: 0x4e463d, hemiI: 0.46,
    fog: 0x8d8178, fogNear: 75, fogFar: 500, sky: 0x9e8c80, exposure: 0.86,
  },
  {
    // Night is a gameplay addition: a cool moon and a deep warm-neutral
    // blue-grey haze with low ambient. Fires and lamps stay warm by contrast.
    name: 'Night', icon: '\u{1F319}', p: 1,
    sun: 0xa7b4c8, sunI: 0.86, sunPos: [78, 60, -42],
    hemiSky: 0x2c3745, hemiGround: 0x181a1f, hemiI: 0.72,
    fog: 0x101822, fogNear: 70, fogFar: 470, sky: 0x0c1420, exposure: 0.86,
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

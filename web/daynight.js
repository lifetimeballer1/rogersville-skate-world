// Day/night cycle for Rogersville: one progress value drives the sky.
//
// Progress 0 = dawn, 0.25 = noon, 0.5 = golden, 0.75 = dusk, 1 = night.
// Keys come from visual_grade.js (slice 1): desaturated, cooler shadows,
// darker dusk/night, blue-grey fog; warmth is reserved for fire/lamps/base
// so safety literally glows. game.js TOD presets read the same table.
//
// The module does not read input or the clock. The caller owns the run timer and
// calls setProgress(t01). update(dt, playerX, playerY) only keeps the sun near
// the player, the same way game.js does: sun.position = player + preset offset,
// with the map Y axis mapped to three's -Z.

import * as THREE from 'three';
import { GRADE_PRESETS } from './visual_grade.js';

const PRESETS = GRADE_PRESETS;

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

  // offsetOnly: keep the sun offset in step with the clock but leave every
  // visual (fog, sun colour/intensity, hemi, sky, exposure) to the single
  // grade writer in game.js (S1: composeGrade + variant look).
  function write(t, offsetOnly) {
    if (!Number.isFinite(t)) return;
    const i = keyFor(t);
    const a = KEYS[i];
    const b = KEYS[i + 1];
    const span = b.p - a.p || 1;
    const f = clamp01((t - a.p) / span);
    if (offsetOnly) {
      if (sun) offset.lerpVectors(a.offset, b.offset, f);
      return;
    }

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

  function setProgress(t, opts) {
    const n = Number(t);
    // Ignore NaN/undefined: keep the last valid lighting rather than writing
    // NaN into colors or leaving progress stuck at a non-finite value.
    if (!Number.isFinite(n)) return progress;
    const v = clamp01(n);
    if (opts && opts.offsetOnly) {
      progress = v;
      write(v, true);
      return progress;
    }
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

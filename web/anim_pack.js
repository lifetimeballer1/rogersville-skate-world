// Shared 19-bone animation pack loader.
//
// One animation-only GLB (models/anim-pack-19/anim-pack-19.glb) is fetched
// once, cached, and bound onto any character mixer whose bones use the
// shared 19 names. Character GLBs keep their original clips as a fallback
// until the pack lands, so boot never waits on the extra file.

import {
  ANIM_PACK_ID, ANIM_PACK_PATH, BONE_NAMES_19, CLIP_ALIAS,
  PACK_CLIPS, resolveClipName,
} from './anim_manifest.js';

export {
  ANIM_PACK_ID, ANIM_PACK_PATH, BONE_NAMES_19, PACK_CLIPS,
};

let cached = null; // { clips, byName, bytes }
let pending = null;

export function peekAnimPack() {
  return cached;
}

export function animPackReport() {
  if (!cached) return { loaded: false, clips: [], bytes: 0 };
  return {
    loaded: true,
    clips: cached.clips.map((c) => c.name),
    bytes: cached.bytes || 0,
  };
}

function indexClips(clips) {
  const byName = {};
  for (const clip of clips || []) {
    if (clip && clip.name) byName[clip.name] = clip;
  }
  return byName;
}

export function validateClipTracks(clip, boneNames = BONE_NAMES_19) {
  const names = new Set(boneNames);
  const missing = [];
  const bad = [];
  if (!clip || !Array.isArray(clip.tracks)) {
    return { ok: false, missing: [...names], bad: ['no tracks'] };
  }
  const seen = new Set();
  for (const track of clip.tracks) {
    const raw = String(track.name || '');
    const node = raw.replace(/\.(quaternion|rotation|position|translation|scale)$/i, '');
    if (!names.has(node)) {
      bad.push(track.name);
      continue;
    }
    seen.add(node);
    if (track.values) {
      for (let i = 0; i < track.values.length; i++) {
        if (!Number.isFinite(track.values[i])) {
          bad.push(track.name + ' non-finite');
          break;
        }
      }
    }
  }
  for (const bone of names) {
    if (!seen.has(bone)) missing.push(bone);
  }
  return { ok: missing.length === 0 && bad.length === 0, missing, bad };
}

// The pack is authored for hips at this height. Shorter or taller characters
// need the hips translation scaled, or they float above (or sink into) the road.
const PACK_HIPS_Y = 0.92;
const fitted = new WeakMap(); // pack clip -> Map(scale -> refitted clone)

function hipsScale(mixer) {
  if (typeof mixer.getRoot !== 'function') return 1;
  const root = mixer.getRoot();
  const hips = root && root.getObjectByName && root.getObjectByName('hips');
  if (!hips) return 1;
  if (hips.userData.restY === undefined) hips.userData.restY = hips.position.y;
  const k = hips.userData.restY / PACK_HIPS_Y;
  return k > 0 && Math.abs(k - 1) > 0.01 ? Math.round(k * 1000) / 1000 : 1;
}

function fitClip(clip, k) {
  if (k === 1 || typeof clip.clone !== 'function') return clip;
  let byScale = fitted.get(clip);
  if (!byScale) fitted.set(clip, byScale = new Map());
  let out = byScale.get(k);
  if (!out) {
    out = clip.clone();
    for (const track of out.tracks) {
      if (track.name !== 'hips.position') continue;
      for (let i = 0; i < track.values.length; i++) track.values[i] *= k;
    }
    byScale.set(k, out);
  }
  return out;
}

// Bind pack clips onto a mixer. Pack clips override same-named character
// clips so polished locomotion wins; missing pack clips leave the GLB clip.
export function bindAnimPack(mixer, actions, clips, opts = {}) {
  if (!mixer || !actions) return { bound: 0, skipped: 0 };
  const override = opts.override !== false;
  const list = Array.isArray(clips) ? clips : (cached && cached.clips) || [];
  let bound = 0, skipped = 0;
  const k = hipsScale(mixer);
  for (const clip of list) {
    if (!clip || !clip.name) { skipped++; continue; }
    if (!override && actions[clip.name]) { skipped++; continue; }
    try {
      const action = mixer.clipAction(fitClip(clip, k));
      actions[clip.name] = action;
      const alias = CLIP_ALIAS[clip.name];
      if (alias) actions[alias] = action;
      bound++;
    } catch (err) {
      skipped++;
    }
  }
  // Reverse aliases so SkateGlide also answers to SkateCruise, etc.
  for (const [from, to] of Object.entries(CLIP_ALIAS)) {
    if (actions[from] && !actions[to]) actions[to] = actions[from];
    if (actions[to] && !actions[from]) actions[from] = actions[to];
  }
  return { bound, skipped };
}

export function playResolvedClip(playFn, actions, name, opts) {
  const resolved = resolveClipName(name, actions);
  if (!resolved || typeof playFn !== 'function') return false;
  return !!playFn(resolved, opts);
}

export async function loadAnimPack(loader, opts = {}) {
  if (cached) return cached;
  if (pending) return pending;
  const url = opts.url || ANIM_PACK_PATH;
  pending = (async () => {
    try {
      if (!loader || typeof loader.loadAsync !== 'function') return null;
      const gltf = await loader.loadAsync(url);
      const clips = (gltf && gltf.animations) || [];
      if (!clips.length) return null;
      cached = {
        clips,
        byName: indexClips(clips),
        bytes: 0,
        scene: gltf.scene || null,
      };
      return cached;
    } catch (err) {
      return null;
    } finally {
      pending = null;
    }
  })();
  return pending;
}

export function resetAnimPackCache() {
  cached = null;
  pending = null;
}

// Story-cast animation helpers for the 19-bone Game Bible figures.
// Pure clip selection plus a small mixer binder. No DOM.

import {
  resolveClipName, clipFadeFor, ONE_SHOT_CLIPS, LOOP_CLIPS,
} from './anim_manifest.js';
import { bindAnimPack, peekAnimPack } from './anim_pack.js';
import { cloneSkinnedScene } from './skinned_clone.js';

export function storyClipFor(role, ctx = {}) {
  const moving = !!ctx.moving;
  const talking = !!ctx.talking;
  const stage = ctx.stage || '';
  const hit = !!ctx.hit;
  const dist = Number(ctx.dist);
  if (hit) return role === 'hallow' ? 'HitReact' : 'HitReact';
  if (role === 'nathan') {
    if (talking) return 'TalkGesture';
    if (ctx.radio) return 'UseRadio';
    return moving ? 'Walk' : 'RepairTech';
  }
  if (role === 'della') {
    if (talking) return 'TalkGesture';
    return moving ? 'Walk' : 'BartendWipe';
  }
  if (role === 'council') {
    if (talking) return 'ListenNod';
    if (ctx.index === 1) return moving ? 'Walk' : 'GuardIdle';
    if (ctx.index === 2) return moving ? 'Walk' : 'IdleLook';
    return moving ? 'Walk' : 'CheckLedger';
  }
  if (role === 'hunter') {
    if (stage === 'caught' || stage === 'town' || stage === 'silent') {
      return moving ? 'Walk' : 'TiedCapturedIdle';
    }
    if (stage === 'hunter-coming') return moving ? 'Walk' : 'PatrolLookout';
    if (talking) return 'ListenNod';
    return moving ? 'Walk' : 'GuardIdle';
  }
  if (role === 'hallow') {
    if (ctx.lunge) return 'HallowLunge';
    if (moving || (Number.isFinite(dist) && dist > 1.4)) return 'HallowStalk';
    return 'HallowStalk';
  }
  if (role === 'shepherd') {
    if (talking) return 'ListenNod';
    if (moving) return 'Walk';
    return ctx.lookout === false ? 'GuardIdle' : 'PatrolLookout';
  }
  // F9: Sam's posture and clip follow the beat. Ridge = on the move; hiding
  // at the search = crouched in the barn; fence line = working; kinship =
  // standing his own ground. He never mirrors the player's moves.
  if (role === 'sam') {
    if (talking) return 'TalkGesture';
    if (stage === 'glimpse' || stage === 'sneak') return 'Walk';
    if (stage === 'search' || stage === 'hide') return 'ListenNod';
    if (stage === 'defend' || stage === 'brothers') return moving ? 'Walk' : 'RepairTech';
    if (stage === 'secret' || stage === 'kinship' || stage === 'mid-done') return 'Idle';
    return moving ? 'Walk' : 'Idle';
  }
  if (role === 'raider') {
    if (ctx.surrender) return 'SurrenderHandsUp';
    if (ctx.swing) return ctx.heavy ? 'MeleeHeavy' : 'MeleeSwing';
    if (ctx.chase) return ctx.sprint ? 'Sprint' : 'Run';
    if (moving) return 'Walk';
    return ctx.patrol ? 'PatrolLookout' : 'GuardIdle';
  }
  return moving ? 'Walk' : 'Idle';
}

export function attachStoryRig(fig, tpl, THREE, opts = {}) {
  if (!fig || !tpl || !tpl.scene || !THREE) return false;
  const keep = fig.children.filter((c) => c.userData && c.userData.keepStoryProp);
  while (fig.children.length) fig.remove(fig.children[0]);
  const holder = new THREE.Group();
  // Shared GLBs face -Z. placeEarly yaw 0 faces +Z (south); PI turns the
  // clone so story figures look along the figure heading.
  holder.rotation.y = Math.PI;
  const clone = cloneSkinnedScene(tpl.scene);
  if (typeof opts.enhance === 'function') {
    try { opts.enhance(clone); } catch (e) { /* look polish is optional */ }
  }
  holder.add(clone);
  fig.add(holder);
  for (const k of keep) fig.add(k);
  const mixer = new THREE.AnimationMixer(clone);
  const actions = {};
  const clips = tpl.animations || (tpl.scene && tpl.scene.animations) || [];
  for (const clip of clips) {
    if (!clip || !clip.name) continue;
    actions[clip.name] = mixer.clipAction(clip);
  }
  const pack = opts.pack || peekAnimPack();
  if (pack && pack.clips) bindAnimPack(mixer, actions, pack.clips);
  fig.userData.mixer = mixer;
  fig.userData.actions = actions;
  fig.userData.storyTpl = tpl;
  fig.userData.storyUpgraded = true;
  fig.userData.storyFallback = false;
  fig.userData.limbs = null;
  fig.userData.skinned = true;
  fig.userData.currentAnim = '';
  fig.userData.clipRoot = clone;
  const start = resolveClipName(opts.idleClip || 'Idle', actions);
  if (start && actions[start]) {
    actions[start].reset().play();
    fig.userData.currentAnim = start;
    fig.userData.storyAction = actions[start];
  }
  return true;
}

export function playBoundClip(fig, name, dt, THREE, opts = {}) {
  if (!fig || !fig.userData || !fig.userData.mixer) return false;
  const actions = fig.userData.actions || {};
  const resolved = resolveClipName(name, actions);
  if (resolved && actions[resolved] && fig.userData.currentAnim !== resolved) {
    const next = actions[resolved];
    const prevName = fig.userData.currentAnim;
    const prev = prevName && actions[prevName];
    const once = opts.once !== undefined ? !!opts.once : ONE_SHOT_CLIPS.has(resolved);
    const fade = opts.fade !== undefined ? opts.fade : clipFadeFor(resolved);
    next.reset();
    if (THREE) {
      next.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
    }
    next.clampWhenFinished = once;
    next.setEffectiveWeight(1);
    next.setEffectiveTimeScale(opts.timeScale != null ? opts.timeScale : 1);
    next.play();
    if (prev && prev !== next) {
      if (fade > 0) { next.fadeIn(fade); prev.fadeOut(fade); }
      else prev.stop();
    } else if (fade > 0) {
      next.fadeIn(Math.min(fade, 0.12));
    }
    fig.userData.currentAnim = resolved;
    fig.userData.storyAction = next;
    if (once) {
      const clip = next.getClip ? next.getClip() : null;
      fig.userData.oneShotT = (clip && clip.duration) || 0.8;
      fig.userData.oneShotReturn = opts.returnClip || null;
    } else {
      fig.userData.oneShotT = 0;
    }
  } else if (fig.userData.oneShotT > 0) {
    fig.userData.oneShotT = Math.max(0, fig.userData.oneShotT - (dt || 0));
    if (fig.userData.oneShotT <= 0 && fig.userData.oneShotReturn) {
      const back = fig.userData.oneShotReturn;
      fig.userData.oneShotReturn = null;
      return playBoundClip(fig, back, dt, THREE, { once: false });
    }
  }
  fig.userData.mixer.update(dt || 0.016);
  return !!resolved;
}

export function rebindStoryPack(fig) {
  if (!fig || !fig.userData || !fig.userData.mixer || !fig.userData.actions) return 0;
  const pack = peekAnimPack();
  if (!pack || !pack.clips) return 0;
  return bindAnimPack(fig.userData.mixer, fig.userData.actions, pack.clips).bound;
}

export function clipIsLoop(name) {
  return LOOP_CLIPS.has(name);
}

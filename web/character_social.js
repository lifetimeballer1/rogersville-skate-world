// Rogersville Skate World — social life between the player and walkers.
//
// Self-contained module for web/game.js. The game owns pedestrian paths,
// mixers and clip crossfades; this module decides when walkers pause, turn,
// wave and speak, and draws lightweight billboard speech bubbles.
//
// Caller contract:
//   const social = createCharacterSocial({
//     scene, camera,                                  // accepted; sprites billboard themselves
//     getPeds: () => pedestrians,
//     getPlayer: () => ({ x, y, h, v, onFoot, type }),
//     getActive: () => state.mode === 'play',
//     playPedClip: (ped, name, opts) => true,         // crossfade mixer to clip
//   });
//   social.update(dt);          // every frame; safe to call in any mode
//   social.playerWave();        // startEmote('EmoteWave') calls this
//   social.nearestTarget(7);    // -> { ped, name, distance } | null for prompts
//   social.clear();             // startRun / quit / new run
//   social.dispose();           // optional teardown (also clears cached textures)
//
// `playPedClip` options are advisory: { hold, fade, timeScale }. The callback
// should crossfade that ped's mixer to clip `name` (looping) and return true.
// The module calls it again with 'Walk' (or 'Idle') when a hold starts or ends.
//
// Ped fields read/written by this module (game.js reads them, does not write):
//   ped.name          optional display name (module assigns a name when absent)
//   ped.socialHoldT   seconds left to pause path movement
//   ped.faceX/Y       map point to turn toward while social (null = none)
//   ped.socialCooldown seconds until this ped will greet again
// Game frame matches game.js: world (x, up, -y), yaw = PI/2 - h.

import * as THREE from 'three';

const NAMES = [
  'Nell', 'Cole', 'Maya', 'Hank', 'Rosa', 'Beau', 'Ada', 'Willa',
  'Wade', 'Nettie', 'Tessa', 'Otis', 'Clara', 'Hugh', 'Lena', 'Mack',
  'Ivy', 'Dell', 'Faye', 'Gus', 'Opal', 'Reid', 'Nora', 'Tate',
];

const GREET_FOOT = [
  'Hey there!', 'Nice day for a walk.', 'Good to see a friendly face.',
  'Howdy, neighbor.', 'Perfect weather for it.', 'Take it slow out there.',
  'Hey! Out for a stroll?', 'Well, hello!',
];
const GREET_RIDE = [
  'Hey there!', 'Nice ride!', 'Howdy!', "Lookin' sharp!",
  'Good to see you.', 'Keep it rolling!', 'Hey! Nice wheels.',
];
const SOFT_LINES = [
  'Hey there.', 'Hi, neighbor.', 'Nice day.', 'Good to see you.',
  'Out for a stroll?', 'Take care.',
];

const PLAYER_WAVE_RANGE = 7.5;
const PROMPT_RANGE = 7;
const PROX_ENTER_M = 3.0;
const PROX_RELEASE_M = 3.4;
const PROX_FORGET_M = 4.2;
const PROX_HOLD_CAP = 2.2;     // after this many seconds, a camped player no longer freezes a walker
const PROX_SLOW_V = 2.2;       // m/s: player is "moving slowly" below this
const PAIR_DIST_M = 2.75;
const MAX_BUBBLES = 4;
const BUBBLE_W = 1.9;
const BUBBLE_H = 0.56;
const BUBBLE_Y = 2.08;
const WAVE_GLOBAL_CD = 0.65;
const FADE_OUT = 0.28;

function makeFont(size) {
  return '700 ' + size + 'px -apple-system, "Segoe UI", Roboto, system-ui, sans-serif';
}

function wrapWords(ctx, text, maxW) {
  const words = String(text).split(/\s+/).filter(Boolean);
  const lines = [];
  let cur = '';
  for (const word of words) {
    const test = cur ? cur + ' ' + word : word;
    if (!cur || ctx.measureText(test).width <= maxW) cur = test;
    else { lines.push(cur); cur = word; }
  }
  if (cur) lines.push(cur);
  return lines.length ? lines : [''];
}

function fitBubbleText(ctx, text, maxW, maxLines) {
  for (let size = 52; size >= 26; size -= 2) {
    ctx.font = makeFont(size);
    const lines = wrapWords(ctx, text, maxW);
    let widest = 0;
    for (const line of lines) widest = Math.max(widest, ctx.measureText(line).width);
    if (lines.length <= maxLines && widest <= maxW) return { size, lines };
  }
  ctx.font = makeFont(26);
  const lines = wrapWords(ctx, text + '...', maxW).slice(0, maxLines);
  return { size: 26, lines };
}

function roundRectPath(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.lineTo(x + w - rr, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
  ctx.lineTo(x + w, y + h - rr);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
  ctx.lineTo(x + rr, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
  ctx.lineTo(x, y + rr);
  ctx.quadraticCurveTo(x, y, x + rr, y);
  ctx.closePath();
}

export function createCharacterSocial(options = {}) {
  const getPeds = typeof options.getPeds === 'function' ? options.getPeds : () => [];
  const getPlayer = typeof options.getPlayer === 'function' ? options.getPlayer : () => null;
  const getActive = typeof options.getActive === 'function' ? options.getActive : () => true;
  const playPedClipFn = typeof options.playPedClip === 'function' ? options.playPedClip : null;
  const rng = typeof options.random === 'function' ? options.random : Math.random;

  const texCache = new Map();       // text -> THREE.CanvasTexture
  const pedIds = new WeakMap();     // ped -> stable numeric id
  const pedNames = new WeakMap();   // ped -> assigned display name
  const usedNames = new Set();
  let lastLine = new WeakMap();     // ped -> last spoken line (avoid immediate repeats)
  let nextPedId = 1;
  let nameCursor = 0;

  let prox = new WeakMap();         // ped -> { t, ignored, rolled, holding }
  let activeBubbles = [];           // { ped, sprite, material, t, dur, phase, baseW, baseH, baseY }
  let interactions = [];            // { kind: 'wave'|'pair', peds, t, hold }
  let scheduled = [];               // { t, ped, text, dur }
  let pairCooldowns = new Map();    // 'idA:idB' -> seconds
  let globalWaveCooldown = 0;
  let lastPairVariant = -1;
  let lastError = null;
  let disposed = false;

  // ------------------------------------------------------------ helpers ----

  function safePeds() {
    try {
      const list = getPeds();
      return Array.isArray(list) ? list.filter(Boolean) : [];
    } catch (err) {
      lastError = err;
      return [];
    }
  }

  function safePlayer() {
    try {
      const p = getPlayer();
      return p && Number.isFinite(p.x) && Number.isFinite(p.y) ? p : null;
    } catch (err) {
      lastError = err;
      return null;
    }
  }

  function isActive() {
    try { return !!getActive(); } catch (err) { lastError = err; return false; }
  }

  function callClip(ped, name, opts) {
    if (!playPedClipFn) return false;
    try {
      return playPedClipFn(ped, name, opts || {}) !== false;
    } catch (err) {
      lastError = err;
      return false;
    }
  }

  function idOf(ped) {
    let id = pedIds.get(ped);
    if (!id) { id = nextPedId++; pedIds.set(ped, id); }
    return id;
  }

  function pairKey(a, b) {
    const ia = idOf(a), ib = idOf(b);
    return ia < ib ? ia + ':' + ib : ib + ':' + ia;
  }

  function nameOf(ped) {
    if (ped && typeof ped.name === 'string' && ped.name.trim()) {
      const explicit = ped.name.trim();
      usedNames.add(explicit);
      return explicit;
    }
    let found = pedNames.get(ped);
    if (found) return found;
    for (let tries = 0; tries < NAMES.length; tries++) {
      const candidate = NAMES[nameCursor++ % NAMES.length];
      if (!usedNames.has(candidate)) { found = candidate; break; }
    }
    if (!found) found = NAMES[(idOf(ped) - 1) % NAMES.length];
    pedNames.set(ped, found);
    usedNames.add(found);
    return found;
  }

  function getProx(ped) {
    let px = prox.get(ped);
    if (!px) {
      px = { t: 0, ignored: false, rolled: false, holding: false };
      prox.set(ped, px);
    }
    return px;
  }

  function isBusy(ped) {
    for (const it of interactions) {
      if (it.peds.indexOf(ped) !== -1) return true;
    }
    return false;
  }

  function holdPed(ped, sec) {
    if (!(sec > 0)) return;
    const cur = Number(ped.socialHoldT) || 0;
    if (sec > cur) ped.socialHoldT = sec;
  }

  function face(ped, x, y) {
    if (Number.isFinite(x) && Number.isFinite(y)) {
      ped.faceX = x;
      ped.faceY = y;
    }
  }

  function clearFace(ped) {
    ped.faceX = null;
    ped.faceY = null;
  }

  function pickLine(lines, ped) {
    if (!lines.length) return '';
    let idx = Math.min(lines.length - 1, Math.floor(rng() * lines.length));
    let line = lines[idx];
    if (lines.length > 1 && line === lastLine.get(ped)) {
      idx = (idx + 1 + Math.floor(rng() * (lines.length - 1))) % lines.length;
      line = lines[idx];
    }
    lastLine.set(ped, line);
    return line;
  }

  // ------------------------------------------------------------ bubbles ----

  function bubbleTexture(text) {
    if (typeof document === 'undefined' || !document.createElement) return null;
    const cached = texCache.get(text);
    if (cached) return cached;
    let canvas, ctx;
    try {
      canvas = document.createElement('canvas');
      canvas.width = 512;
      canvas.height = 160;
      ctx = canvas.getContext && canvas.getContext('2d');
    } catch (err) { lastError = err; return null; }
    if (!ctx) return null;

    try {
      ctx.clearRect(0, 0, 512, 160);
      const ink = '#3b3025';
      const paper = '#fff7e6';

      // Tail first; the body is drawn over its top so it reads as one bubble.
      ctx.beginPath();
      ctx.moveTo(232, 122);
      ctx.lineTo(276, 122);
      ctx.lineTo(244, 154);
      ctx.closePath();
      ctx.fillStyle = paper;
      ctx.fill();
      ctx.lineWidth = 6;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.strokeStyle = ink;
      ctx.stroke();

      roundRectPath(ctx, 12, 10, 488, 114, 30);
      ctx.fillStyle = paper;
      ctx.fill();
      ctx.lineWidth = 6;
      ctx.strokeStyle = ink;
      ctx.stroke();

      const fitted = fitBubbleText(ctx, text, 428, 2);
      ctx.font = makeFont(fitted.size);
      ctx.fillStyle = '#261f18';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const lh = fitted.size * 1.1;
      const cy = 10 + 114 / 2;
      const y0 = cy - ((fitted.lines.length - 1) * lh) / 2;
      for (let i = 0; i < fitted.lines.length; i++) {
        ctx.fillText(fitted.lines[i], 256, y0 + i * lh);
      }

      const tex = new THREE.CanvasTexture(canvas);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.minFilter = THREE.LinearFilter;
      tex.magFilter = THREE.LinearFilter;
      tex.generateMipmaps = false;
      tex.needsUpdate = true;
      texCache.set(text, tex);
      return tex;
    } catch (err) {
      lastError = err;
      return null;
    }
  }

  function removeBubble(bubble) {
    const idx = activeBubbles.indexOf(bubble);
    if (idx !== -1) activeBubbles.splice(idx, 1);
    try {
      if (bubble.sprite.parent) bubble.sprite.parent.remove(bubble.sprite);
      if (bubble.material) bubble.material.dispose();
    } catch (err) { lastError = err; }
  }

  function removeBubblesFor(ped) {
    for (let i = activeBubbles.length - 1; i >= 0; i--) {
      if (activeBubbles[i].ped === ped) removeBubble(activeBubbles[i]);
    }
  }

  function showBubble(ped, text, seconds) {
    if (disposed || !ped || !ped.obj || typeof document === 'undefined') return null;
    const tex = bubbleTexture(text);
    if (!tex) return null;
    removeBubblesFor(ped);
    while (activeBubbles.length >= MAX_BUBBLES) removeBubble(activeBubbles[0]);
    let sprite, material;
    try {
      material = new THREE.SpriteMaterial({
        map: tex, transparent: true, opacity: 0, depthWrite: false,
        depthTest: true, fog: false, toneMapped: false,
      });
      sprite = new THREE.Sprite(material);
      sprite.center.set(0.5, 0); // grow up from just above the head
      sprite.position.set(0, BUBBLE_Y, 0);
      sprite.scale.set(BUBBLE_W * 0.82, BUBBLE_H * 0.82, 1);
      sprite.renderOrder = 6;
      sprite.frustumCulled = false;
      ped.obj.add(sprite);
    } catch (err) {
      lastError = err;
      if (material) { try { material.dispose(); } catch (e) { /* ignore */ } }
      return null;
    }
    const bubble = {
      ped, sprite, material, t: 0, dur: Math.max(0.6, Number(seconds) || 1.9),
      phase: rng() * Math.PI * 2, baseW: BUBBLE_W, baseH: BUBBLE_H, baseY: BUBBLE_Y,
    };
    activeBubbles.push(bubble);
    return bubble;
  }

  function updateBubbles(dt) {
    for (let i = activeBubbles.length - 1; i >= 0; i--) {
      const b = activeBubbles[i];
      b.t += dt;
      if (b.t >= b.dur || !b.sprite.parent) { removeBubble(b); continue; }
      const inT = Math.min(1, b.t / 0.16);
      const left = b.dur - b.t;
      const outT = Math.min(1, left / 0.28);
      const fade = Math.min(inT, outT);
      // Pop in, settle, then shrink away with the fade.
      let s = 0.82 + 0.20 * (1 - Math.pow(1 - inT, 3));
      if (inT >= 1) s -= 0.02 * Math.min(1, (b.t - 0.16) / 0.12);
      s *= 0.94 + 0.06 * fade;
      b.sprite.scale.set(b.baseW * s, b.baseH * s, 1);
      b.material.opacity = Math.max(0, Math.min(1, fade));
      b.sprite.position.y = b.baseY + 0.025 * Math.sin(b.t * 3.0 + b.phase);
    }
  }

  // -------------------------------------------------------- interactions ----

  function speak(ped, text, seconds) {
    return showBubble(ped, text, seconds);
  }

  function later(delay, ped, text, dur) {
    if (disposed) return;
    scheduled.push({ t: Math.max(0, delay), ped, text, dur: dur || 1.8 });
  }

  function finishInteractionPeds(it) {
    for (const ped of it.peds) {
      if (!ped || isBusy(ped)) continue;
      ped.socialHoldT = 0;
      clearFace(ped);
      callClip(ped, 'Walk', { fade: FADE_OUT });
    }
  }

  function beginWave(ped, player) {
    const px = getProx(ped);
    px.holding = false;
    px.t = 0;
    px.rolled = true;
    px.ignored = true; // once the wave ends, let them walk on unless the player leaves
    const hold = 1.75 + rng() * 0.2;
    interactions.push({ kind: 'wave', peds: [ped], t: 0, hold });
    ped.socialCooldown = 4.8 + rng() * 1.6;
    holdPed(ped, hold);
    face(ped, player.x, player.y);
    callClip(ped, 'EmoteWave', { hold, fade: 0.2, timeScale: 1.0 });
    const lines = player.onFoot ? GREET_FOOT : GREET_RIDE;
    speak(ped, pickLine(lines, ped), Math.min(2.1, hold + 0.2));
  }

  function beginPairGreet(a, b) {
    const aName = nameOf(a), bName = nameOf(b);
    const hold = 1.55 + rng() * 0.25;
    const variant = (() => {
      let v = Math.floor(rng() * 4) % 4;
      if (v === lastPairVariant) v = (v + 1) % 4;
      lastPairVariant = v;
      return v;
    })();
    for (const [p, other] of [[a, b], [b, a]]) {
      const px = getProx(p);
      px.holding = false;
      px.t = 0;
      px.rolled = true;
      px.ignored = true;
      face(p, other.x, other.y);
      holdPed(p, hold);
      p.socialCooldown = 11 + rng() * 4;
    }
    pairCooldowns.set(pairKey(a, b), 24 + rng() * 8);
    interactions.push({ kind: 'pair', peds: [a, b], t: 0, hold });
    const clip = { hold, fade: 0.2, timeScale: 1.0 };
    if (variant === 0) {
      callClip(a, 'EmoteWave', clip);
      callClip(b, 'EmoteWave', clip);
      later(0.06, a, 'Hey, ' + bName + '!', 1.7);
      later(0.5, b, 'Hey, ' + aName + '!', 1.7);
    } else if (variant === 1) {
      callClip(a, 'EmoteWave', clip);
      callClip(b, 'EmoteWave', clip);
      later(0.06, a, 'Good seeing you, ' + bName + '.', 1.7);
      later(0.55, b, 'You too, ' + aName + '!', 1.7);
    } else if (variant === 2) {
      callClip(a, 'Point', clip);
      callClip(b, 'EmoteWave', clip);
      later(0.06, a, 'Well, look who it is.', 1.7);
      later(0.5, b, 'Hey, ' + aName + '!', 1.7);
    } else {
      callClip(a, 'EmoteWave', clip);
      callClip(b, 'Point', clip);
      later(0.06, a, 'Howdy, ' + bName + '!', 1.7);
      later(0.5, b, 'Always good to see you.', 1.7);
    }
  }

  function stepScheduled(dt, peds) {
    for (let i = scheduled.length - 1; i >= 0; i--) {
      const s = scheduled[i];
      s.t -= dt;
      if (s.t > 0) continue;
      scheduled.splice(i, 1);
      if (s.ped && s.ped.obj && peds.indexOf(s.ped) !== -1) speak(s.ped, s.text, s.dur);
    }
  }

  function stepInteractions(dt, peds, player) {
    for (let i = interactions.length - 1; i >= 0; i--) {
      const it = interactions[i];
      it.t += dt;
      let alive = true;
      for (const p of it.peds) {
        if (!p || !p.obj || peds.indexOf(p) === -1) { alive = false; break; }
      }
      if (!alive) {
        interactions.splice(i, 1);
        for (const p of it.peds) {
          if (p && !isBusy(p)) { p.socialHoldT = 0; clearFace(p); }
        }
        continue;
      }
      const rem = Math.max(0, it.hold - it.t);
      if (it.kind === 'wave') {
        const ped = it.peds[0];
        if (player) face(ped, player.x, player.y);
        holdPed(ped, rem);
        if (it.t >= it.hold) {
          interactions.splice(i, 1);
          finishInteractionPeds(it);
        }
      } else {
        const a = it.peds[0], b = it.peds[1];
        face(a, b.x, b.y);
        face(b, a.x, a.y);
        holdPed(a, rem);
        holdPed(b, rem);
        if (it.t >= it.hold) {
          interactions.splice(i, 1);
          finishInteractionPeds(it);
        }
      }
    }
  }

  function stepProximity(dt, peds, player) {
    const slow = Math.abs(Number(player.v) || 0) < PROX_SLOW_V;
    for (const ped of peds) {
      if (!ped || !ped.obj) continue;
      if (isBusy(ped)) continue;
      const px = getProx(ped);
      const dx = player.x - ped.x, dy = player.y - ped.y;
      const d = Math.hypot(dx, dy);
      if (!Number.isFinite(d)) continue;

      if (!slow || d > PROX_FORGET_M) {
        if (px.holding) {
          px.holding = false;
          ped.socialHoldT = 0;
          clearFace(ped);
          callClip(ped, 'Walk', { fade: FADE_OUT });
        }
        px.t = 0;
        px.ignored = false;
        px.rolled = false;
        continue;
      }
      if (px.ignored) continue;
      if (!px.holding) {
        if (d >= PROX_ENTER_M) continue;
        px.holding = true;
        px.t = 0;
        callClip(ped, 'Idle', { fade: 0.25 });
      }
      if (d > PROX_RELEASE_M) {
        px.holding = false;
        px.t = 0;
        px.rolled = false;
        ped.socialHoldT = 0;
        clearFace(ped);
        callClip(ped, 'Walk', { fade: FADE_OUT });
        continue;
      }

      px.t += dt;
      if (px.t <= PROX_HOLD_CAP) {
        face(ped, player.x, player.y);
        holdPed(ped, 0.22);
        if (!px.rolled) {
          px.rolled = true;
          const cd = Number(ped.socialCooldown) || 0;
          if (cd <= 0.05 && rng() < 0.72) {
            speak(ped, pickLine(SOFT_LINES, ped), 1.75);
            holdPed(ped, 1.5);
            // Do not touch socialCooldown here: a soft hello must never block
            // the player's wave. px.rolled / px.ignored already stop repeats
            // until the player leaves, so the greeting cannot spam.
          }
        }
      } else {
        // Player camped in their path: stop holding so walkers never freeze forever.
        px.holding = false;
        px.t = 0;
        px.rolled = false;
        px.ignored = true;
        ped.socialHoldT = 0;
        clearFace(ped);
        callClip(ped, 'Walk', { fade: FADE_OUT });
      }
    }
  }

  function pairReady(ped) {
    if (!ped || !ped.obj) return false;
    if (!Number.isFinite(ped.x) || !Number.isFinite(ped.y)) return false;
    if (isBusy(ped)) return false;
    if ((Number(ped.socialHoldT) || 0) > 0.05) return false;
    if ((Number(ped.socialCooldown) || 0) > 0.05) return false;
    const px = prox.get(ped);
    return !(px && px.holding);
  }

  function stepPairs(peds) {
    const d2 = PAIR_DIST_M * PAIR_DIST_M;
    for (let i = 0; i < peds.length; i++) {
      const a = peds[i];
      if (!pairReady(a)) continue;
      for (let j = i + 1; j < peds.length; j++) {
        const b = peds[j];
        if (!pairReady(b)) continue;
        const dx = b.x - a.x, dy = b.y - a.y;
        if (dx * dx + dy * dy > d2) continue;
        if ((pairCooldowns.get(pairKey(a, b)) || 0) > 0) continue;
        beginPairGreet(a, b);
        break; // a is busy now
      }
    }
  }

  function pickTarget(player, range) {
    const peds = safePeds();
    const fx = Math.sin(Number(player.h) || 0);
    const fy = Math.cos(Number(player.h) || 0);
    let best = null, bestScore = Infinity;
    for (const ped of peds) {
      if (!ped || !ped.obj) continue;
      if (isBusy(ped)) continue;
      if ((Number(ped.socialCooldown) || 0) > 0.05) continue;
      if (!Number.isFinite(ped.x) || !Number.isFinite(ped.y)) continue;
      const dx = ped.x - player.x, dy = ped.y - player.y;
      const d = Math.hypot(dx, dy);
      if (!(d <= range)) continue;
      const facing = d > 0.01 ? (dx * fx + dy * fy) / d : 1;
      const score = d - (facing > 0 ? 1.5 * facing : 0);
      if (score < bestScore) {
        bestScore = score;
        best = { ped, name: nameOf(ped), distance: d };
      }
    }
    return best;
  }

  // ------------------------------------------------------------- public ----

  function update(dt) {
    try {
      if (disposed || !isActive()) return;
      let step = Number(dt);
      if (!Number.isFinite(step) || step <= 0) return;
      step = Math.min(step, 0.1); // never let a tab-switch spike flush all timers at once

      const peds = safePeds();
      const player = safePlayer();
      globalWaveCooldown = Math.max(0, globalWaveCooldown - step);
      for (const [key, left] of pairCooldowns) {
        const next = left - step;
        if (next <= 0) pairCooldowns.delete(key);
        else pairCooldowns.set(key, next);
      }
      for (const ped of peds) {
        if (!ped) continue;
        ped.socialHoldT = Math.max(0, (Number(ped.socialHoldT) || 0) - step);
        ped.socialCooldown = Math.max(0, (Number(ped.socialCooldown) || 0) - step);
        nameOf(ped); // assign stable display names up front for prompts
      }

      stepScheduled(step, peds);
      stepInteractions(step, peds, player);
      if (player) {
        stepProximity(step, peds, player);
        stepPairs(peds);
      }
      updateBubbles(step);
    } catch (err) {
      lastError = err;
    }
  }

  function playerWave() {
    try {
      if (disposed || !isActive() || globalWaveCooldown > 0) return null;
      const player = safePlayer();
      if (!player) return null;
      const target = pickTarget(player, PLAYER_WAVE_RANGE);
      if (!target) return null;
      globalWaveCooldown = WAVE_GLOBAL_CD;
      beginWave(target.ped, player);
      return { ped: target.ped, name: target.name };
    } catch (err) {
      lastError = err;
      return null;
    }
  }

  function nearestTarget(maxDist) {
    try {
      if (disposed || !isActive()) return null;
      const player = safePlayer();
      if (!player) return null;
      const range = Number.isFinite(Number(maxDist)) ? Math.max(0, Number(maxDist)) : PROMPT_RANGE;
      const hit = pickTarget(player, range);
      return hit ? { ped: hit.ped, name: hit.name, distance: hit.distance } : null;
    } catch (err) {
      lastError = err;
      return null;
    }
  }

  function clear() {
    if (disposed) return;
    try {
      for (const b of activeBubbles.slice()) removeBubble(b);
      activeBubbles = [];
      interactions = [];
      scheduled = [];
      pairCooldowns.clear();
      prox = new WeakMap();
      lastLine = new WeakMap();
      globalWaveCooldown = 0;
      lastPairVariant = -1;
      for (const ped of safePeds()) {
        if (!ped) continue;
        ped.socialHoldT = 0;
        ped.faceX = null;
        ped.faceY = null;
        ped.socialCooldown = 0;
        // Hand wave/point/idle holds back to Walk. playPedClip is a no-op for
        // a walker already on Walk, and callClip is safe when the callback is
        // absent. Do this after clearing holds so a clear() in any mode leaves
        // no walker frozen in a social pose.
        callClip(ped, 'Walk', { fade: 0.2 });
      }
    } catch (err) { lastError = err; }
  }

  function dispose() {
    if (disposed) return;
    clear();
    disposed = true;
    for (const tex of texCache.values()) {
      try { tex.dispose(); } catch (err) { lastError = err; }
    }
    texCache.clear();
    // Drop references so a disposed instance cannot keep a ped list alive.
    prox = new WeakMap();
    lastLine = new WeakMap();
    usedNames.clear();
    pairCooldowns.clear();
  }

  function debug() {
    return {
      holdCount: interactions.length,
      scheduledCount: scheduled.length,
      bubbleCount: activeBubbles.length,
      pairCooldowns: pairCooldowns.size,
      globalWaveCooldown,
      disposed,
      lastError,
    };
  }

  return { update, playerWave, nearestTarget, clear, dispose, debug };
}

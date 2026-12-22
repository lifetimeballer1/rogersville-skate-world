// Noir toggle for Rogersville: After the Quiet (VFX slice 7).
//
// Tension's call (2026-12-17): the comic-ink `noir` look is a player toggle,
// not the default grade. This module owns that toggle and nothing else. It
// sits in front of the two post chains and guarantees the one rule the phone
// budget depends on:
//
//   REPLACE, NEVER STACK. Exactly one chain renders each frame, and the
//   inactive chain is parked at quality 0, which frees its HDR/MSAA render
//   targets in both visual_post.js and comic_look.js. Noir on therefore
//   costs no more framebuffer memory than filmic on, and noir off costs
//   nothing at all: the comic chain is created lazily on first enable.
//
// Noir is capped at quality 1 on every device. Q1 is comic_look's luma-ink
// path (scene target + one composite; no normal/depth prepass, no bloom
// targets, no grain/wobble/paper), so the look the player signs off on a
// phone is the look they get on desktop, and the governor can only ever
// step noir down (1 -> 0 = direct render), never up into the prepass.
//
// This file deliberately imports nothing. The caller injects the chains, so
// game.js wiring is a later one-file change and this module unit-tests in
// plain node with mock chains (tests/js/noir_toggle_test.mjs).
//
// Integration (game.js, when that lane is free):
//   import { createComicLook } from './comic_look.js';
//   import { createNoirToggle } from './noir_toggle.js';
//   const post = createNoirToggle({
//     filmic: createVisualPost({ renderer, scene, camera }),
//     createNoir: () => createComicLook({ renderer, scene, camera }),
//     storage: window.localStorage,          // may throw; handled inside
//     quality: visualQualityLevel(),          // governor tier at boot
//     // Phones boot at governor Q0 (post targets freed, Safari memory), so
//     // without a floor the toggle would visibly do nothing there. Floor 1
//     // spends the Q1 target only when the player opts into noir; the
//     // governor's last rung must call post.shedNoir() to take it back,
//     // and resetGovernor() calls post.resetShed().
//     noirFloor: COARSE_POINTER ? 1 : 0,
//     onChange: (noir) => refreshSettingsRow(noir),
//   });
//   // then use `post` exactly where the filmic post was used:
//   post.setSize(w, h); post.setQuality(q); post.setExposure(null);
//   post.render();
//   // settings row: post.toggle() / post.setNoir(on) / post.isNoir()
//
// Ownership: a chain passed in as `filmic` stays the caller's; dispose()
// only parks it at quality 0. Chains built by the factories are owned here
// and disposed here.

export const NOIR_SETTING_KEY = 'rsw.noir.v1';
export const NOIR_MAX_QUALITY = 1;

// Settings-UI descriptor, so the row can be built without hard-coding copy
// in two places. `value` is filled in by toggle.getSetting().
export const NOIR_SETTING = Object.freeze({
  key: NOIR_SETTING_KEY,
  label: 'Noir ink',
  hint: 'Black-and-white ink look. Replaces the filmic grade; same phone budget.',
  type: 'toggle',
  defaultValue: false,
});

function clampQuality(v) {
  const n = Math.round(Number(v));
  if (!Number.isFinite(n)) return 1;
  return Math.max(0, Math.min(2, n));
}

// The governor tier noir actually runs at. Q0 stays Q0 (direct render, no
// targets); Q1 and Q2 both run the Q1 luma-ink path.
export function noirQualityFor(governorQuality) {
  return Math.min(clampQuality(governorQuality), NOIR_MAX_QUALITY);
}

// What a noir frame costs, for budget tests and the debug probe. Filmic Q1
// is 4 passes (scene, bright, blur H, blur V, composite is 5 draws); noir
// Q1 is 2. The composite shader itself is heavier (4 luma taps + hatch),
// which is why this is a cap, not a promise of free.
export function noirPassPlan(governorQuality) {
  const q = noirQualityFor(governorQuality);
  if (q === 0) {
    return { quality: 0, inkFrom: 'off', passes: ['scene-direct'], bloom: false, prepass: false, grain: false };
  }
  return {
    quality: 1,
    inkFrom: 'luma',
    passes: ['scene-hdr', 'composite-luma-ink'],
    bloom: false,
    prepass: false,
    grain: false,
  };
}

// Stored values are '1' / '0'. Anything else (older build, hand-edited,
// private-mode garbage) reads as the default: off.
export function parseNoirSetting(raw) {
  return raw === '1' || raw === 1 || raw === true;
}

export function readNoirSetting(storage, key = NOIR_SETTING_KEY) {
  if (!storage) return false;
  try {
    return parseNoirSetting(storage.getItem(key));
  } catch (err) {
    return false; // private mode / quota: preference just does not persist
  }
}

export function writeNoirSetting(storage, on, key = NOIR_SETTING_KEY) {
  if (!storage) return false;
  try {
    storage.setItem(key, on ? '1' : '0');
    return true;
  } catch (err) {
    return false;
  }
}

export function createNoirToggle(options = {}) {
  const {
    filmic: passedFilmic = null,
    createFilmic = null,
    createNoir = null,
    storage = null,
    storageKey = NOIR_SETTING_KEY,
    initialNoir = undefined,
    quality = 1,
    noirFloor = 0,
    onChange = null,
    onError = null,
  } = options;

  if (!passedFilmic && !createFilmic && !createNoir) {
    throw new Error('createNoirToggle needs a filmic chain, createFilmic, or createNoir');
  }

  let noirWanted = initialNoir !== undefined
    ? !!initialNoir
    : readNoirSetting(storage, storageKey);
  let governorQuality = clampQuality(quality);
  const floor = Math.max(0, Math.min(NOIR_MAX_QUALITY, Math.round(Number(noirFloor)) || 0));
  let shed = false; // governor took the floor back under fps pressure
  let size = null; // [w, h] CSS pixels, replayed onto a chain when it wakes
  let exposure = null; // null = follow renderer exposure, as both chains do
  let exposureSet = false;
  const grades = { filmic: null, noir: null };
  let disposed = false;
  let degraded = false; // noir wanted but its chain failed to build
  let lastError = null;
  let persisted = readNoirSetting(storage, storageKey) === noirWanted && !!storage;

  let filmic = passedFilmic;
  let filmicOwned = false;
  let noirChain = null;
  // A failed factory must not retry every frame (render() asks which chain
  // is active). Failures latch; only an explicit setNoir(true) retries noir.
  let filmicBuildFailed = false;
  let noirBuildFailed = false;

  function reportError(err) {
    lastError = err && err.message ? err.message : String(err);
    if (onError) {
      try { onError(err); } catch (e) { /* a broken hook must not break render */ }
    }
  }

  function ensureFilmic() {
    if (filmic || !createFilmic || filmicBuildFailed) return filmic;
    try {
      filmic = createFilmic();
      filmicOwned = true;
    } catch (err) {
      reportError(err);
      filmic = null;
      filmicBuildFailed = true;
    }
    return filmic;
  }

  function ensureNoir(forceRetry = false) {
    if (noirChain || !createNoir) return noirChain;
    if (noirBuildFailed && !forceRetry) return null;
    try {
      noirChain = createNoir();
      if (noirChain && noirChain.setStyle) noirChain.setStyle('noir');
      degraded = false;
      noirBuildFailed = false;
    } catch (err) {
      reportError(err);
      noirChain = null;
      degraded = true;
      noirBuildFailed = true;
    }
    return noirChain;
  }

  // Which chain renders. Noir only wins if it actually built; otherwise the
  // filmic chain carries the frame and the preference is kept for a retry.
  function activeKind() {
    if (noirWanted && ensureNoir()) return 'noir';
    if (ensureFilmic()) return 'filmic';
    if (ensureNoir()) return 'noir';
    return null;
  }

  function effectiveNoirQuality() {
    const gov = noirQualityFor(governorQuality);
    return shed ? gov : Math.max(gov, floor);
  }

  function wake(chain, kind) {
    if (!chain) return;
    if (size && chain.setSize) chain.setSize(size[0], size[1]);
    if (exposureSet && chain.setExposure) chain.setExposure(exposure);
    if (grades[kind] && chain.setGrade) chain.setGrade(grades[kind]);
    if (chain.setQuality) {
      chain.setQuality(kind === 'noir' ? effectiveNoirQuality() : governorQuality);
    }
  }

  function park(chain) {
    // Quality 0 frees the chain's render targets in both post modules.
    // This is the replace-not-stack guarantee, not just a render skip.
    if (chain && chain.setQuality) chain.setQuality(0);
  }

  function apply() {
    if (disposed) return null;
    const kind = activeKind();
    if (kind === 'noir') {
      park(filmic);
      wake(noirChain, 'noir');
    } else if (kind === 'filmic') {
      park(noirChain);
      wake(filmic, 'filmic');
    }
    return kind;
  }

  function setNoir(on, opts = {}) {
    if (disposed) return noirWanted;
    const next = !!on;
    const changed = next !== noirWanted;
    noirWanted = next;
    if (opts.persist !== false) {
      persisted = writeNoirSetting(storage, next, storageKey);
    }
    // Re-apply even when unchanged: setNoir(true) after a degraded build is
    // the retry path, and apply() is idempotent for the chains.
    if (next) { ensureNoir(true); shed = false; }
    apply();
    if (changed && onChange) {
      try { onChange(noirWanted, debug()); } catch (e) { /* settings hook only */ }
    }
    return noirWanted;
  }

  // The chain that actually carries the frame right now. Distinct from
  // isNoir(), which is the saved preference: a failed noir build keeps the
  // preference for retry while filmic stays the active path.
  function currentPath() {
    if (noirWanted && noirChain) return 'noir';
    if (filmic) return 'filmic';
    if (noirChain) return 'noir';
    return null;
  }

  function debug() {
    const kind = currentPath();
    const effective = kind === 'noir'
      ? effectiveNoirQuality()
      : (kind === 'filmic' ? governorQuality : 0);
    return {
      noir: noirWanted,
      activePath: kind,
      stacked: false,
      governorQuality,
      effectiveQuality: effective,
      inkFrom: kind === 'noir' ? (effective > 0 ? 'luma' : 'off') : null,
      passes: kind === 'noir' ? noirPassPlan(effective).passes : null,
      noirFloor: floor,
      shed,
      // False means the preference is on but no ink is on screen (governor
      // Q0 with no floor, or shed). Settings UI can say so instead of lying.
      noirVisible: kind === 'noir' && effective > 0,
      filmicCreated: !!filmic,
      noirCreated: !!noirChain,
      degraded,
      lastError,
      persisted,
      storageKey,
      size: size ? [size[0], size[1]] : null,
    };
  }

  // Boot: apply once so a persisted noir preference is live on frame one and
  // the filmic chain starts parked (targets freed) instead of stacked.
  apply();

  return {
    // --- post-chain contract (drop-in for visual_post in game.js) ---
    render() {
      if (disposed) return;
      const kind = activeKind();
      const chain = kind === 'noir' ? noirChain : filmic;
      if (chain && chain.render) chain.render();
    },
    setSize(w, h) {
      if (disposed) return;
      size = [w, h];
      const kind = noirWanted && noirChain ? 'noir' : 'filmic';
      const chain = kind === 'noir' ? noirChain : filmic;
      if (chain && chain.setSize) chain.setSize(w, h);
    },
    // Governor hook: game.js applyVisualQuality() calls this with 0|1|2.
    setQuality(level) {
      if (disposed) return;
      governorQuality = clampQuality(level);
      apply();
    },
    setExposure(v) {
      if (disposed) return;
      exposure = v;
      exposureSet = true;
      if (filmic && filmic.setExposure) filmic.setExposure(v);
      if (noirChain && noirChain.setExposure) noirChain.setExposure(v);
    },
    setGrade(opts) {
      if (disposed || !opts) return;
      const kind = noirWanted && noirChain ? 'noir' : 'filmic';
      grades[kind] = { ...(grades[kind] || {}), ...opts };
      const chain = kind === 'noir' ? noirChain : filmic;
      if (chain && chain.setGrade) chain.setGrade(opts);
    },

    // Governor last-rung hook: fps pressure takes the noir floor back.
    // The preference stays on; ink returns on resetShed() (vehicle change /
    // governor reset) or when the player re-toggles.
    shedNoir() {
      if (disposed || shed) return;
      shed = true;
      apply();
    },
    resetShed() {
      if (disposed || !shed) return;
      shed = false;
      apply();
    },

    // --- toggle / settings contract ---
    setNoir,
    toggle() { return setNoir(!noirWanted); },
    isNoir() { return noirWanted; },
    activePath() { return disposed ? null : currentPath(); },
    getSetting() {
      return { ...NOIR_SETTING, key: storageKey, value: noirWanted };
    },
    applySetting(value) { return setNoir(parseNoirSetting(value) || value === true); },

    debug,
    dispose() {
      if (disposed) return;
      disposed = true;
      if (noirChain && noirChain.dispose) noirChain.dispose();
      noirChain = null;
      if (filmicOwned && filmic && filmic.dispose) filmic.dispose();
      else park(filmic); // caller's chain: free targets, do not destroy it
      filmic = null;
    },
  };
}

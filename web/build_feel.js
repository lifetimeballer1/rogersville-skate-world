// BUILD-FEEL helpers: passive goal strip, short onboarding hints and capped
// feedback. Pure/plain DOM, no THREE, no game state, no storage writes.
//
// The guided first-ten-minutes flow (web/guided_start.js) owns the objective
// chain and its HUD. This module only adds an optional short goal line and
// hint text; it never edits, replaces or reorders guided_start or objectives.

import { CUE_NAMES } from './build_sfx.js';

const MAX_GOAL_CHARS = 70;
const DEFAULT_GOAL_MS = 3000;
const MAX_TILT_PX = 3;

export const ONBOARDING_HINTS = Object.freeze([
  { id: 'build-first', text: 'Tap Build base, then place a floor, wall and door.' },
  { id: 'build-piece', text: 'Tap a placed piece to repair or upgrade it.' },
  { id: 'workbench', text: 'Place a workbench to craft bandages and repairs.', when: 'workbench' },
  { id: 'loot-spots', text: 'Search loot spots for wood, metal and cloth.', when: 'loot' },
  { id: 'raid-prep', text: 'Raid tonight: repair walls and close gates before dark.', when: 'raid' },
  { id: 'stash', text: 'A stash keeps your haul safe at home.', when: 'stash' },
]);

function clamp(v, min, max) {
  const n = Number(v);
  if (!Number.isFinite(n)) return min;
  return Math.max(min, Math.min(max, n));
}

function cleanLine(text, max = MAX_GOAL_CHARS) {
  const s = String(text === undefined || text === null ? '' : text).replace(/\s+/g, ' ').trim();
  return s.length > max ? s.slice(0, max) : s;
}

// ------------------------------------------------------------- goal strip --

const GOAL_STYLE = `
#bf-goal-strip{position:fixed;left:50%;top:calc(148px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:9;width:min(90vw,360px);box-sizing:border-box;padding:5px 11px;border-radius:10px;background:rgba(12,16,20,.82);border:1px solid rgba(255,190,70,.55);box-shadow:0 3px 12px rgba(0,0,0,.28);color:#fff4dc;font:700 12.5px/1.3 system-ui,-apple-system,"Segoe UI",sans-serif;text-align:center;pointer-events:none;opacity:0;visibility:hidden;transition:opacity .25s ease;text-shadow:0 1px 2px rgba(0,0,0,.7);}
#bf-goal-strip.bf-on{opacity:1;visibility:visible;}
body.guide-active #bf-goal-strip{top:calc(152px + env(safe-area-inset-top,0px));}
body:has(.overlay.open) #bf-goal-strip,body.photo-mode #bf-goal-strip{display:none !important;}
@media (max-height:520px){#bf-goal-strip{top:calc(146px + env(safe-area-inset-top,0px));font-size:11.5px;width:min(86vw,320px);}}
@media (prefers-reduced-motion:reduce){#bf-goal-strip{transition:none;}}
`;

export function createGoalStrip(opts = {}) {
  const doc = opts.document || (typeof document !== 'undefined' ? document : null);
  const maxChars = Math.max(20, Math.min(MAX_GOAL_CHARS, Math.round(Number(opts.maxChars) || MAX_GOAL_CHARS)));
  const defaultMs = Math.max(600, Math.min(10000, Math.round(Number(opts.ms) || DEFAULT_GOAL_MS)));
  const state = { visible: false, text: '', id: null, seconds: defaultMs / 1000, expiresAt: 0 };
  let el = null;
  let showTimer = null;
  let hideTimer = null;

  const now = () => (typeof performance !== 'undefined' && performance.now ? performance.now() : Date.now());
  const clearTimers = () => {
    if (showTimer) { clearTimeout(showTimer); showTimer = null; }
    if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
  };
  const allowed = () => {
    try { return typeof opts.isActive === 'function' ? !!opts.isActive() : true; }
    catch (e) { return true; }
  };

  if (doc) {
    try {
      if (doc.getElementById && !doc.getElementById('bf-goal-style') && doc.head) {
        const style = doc.createElement('style');
        style.id = 'bf-goal-style';
        style.textContent = GOAL_STYLE;
        doc.head.appendChild(style);
      }
      el = doc.createElement('div');
      el.id = 'bf-goal-strip';
      el.className = 'bf-goal-strip';
      el.setAttribute('role', 'status');
      el.setAttribute('aria-live', 'polite');
      const mount = opts.mount || doc.body;
      if (mount && mount.appendChild) mount.appendChild(el);
    } catch (e) { el = null; }
  }

  function hide() {
    clearTimers();
    if (el && el.classList) el.classList.remove('bf-on');
    state.visible = false;
    state.text = '';
    state.id = null;
    state.expiresAt = 0;
  }

  function show(text, ms = defaultMs) {
    const line = cleanLine(text, maxChars);
    if (!line || !allowed()) { hide(); return false; }
    const duration = Math.max(400, Math.min(10000, Math.round(Number(ms) || defaultMs)));
    clearTimers();
    state.visible = true;
    state.text = line;
    state.id = null;
    state.seconds = duration / 1000;
    state.expiresAt = now() + duration;
    if (el) {
      el.textContent = line;
      if (el.classList) el.classList.add('bf-on');
    }
    if (el) {
      showTimer = setTimeout(() => {
        showTimer = null;
        if (el && el.classList) el.classList.remove('bf-on');
      }, Math.max(100, duration - 250));
      hideTimer = setTimeout(() => {
        hideTimer = null;
        if (el && el.classList) el.classList.remove('bf-on');
        state.visible = false;
        state.text = '';
        state.id = null;
        state.expiresAt = 0;
      }, duration);
    }
    return true;
  }

  function set(goal) {
    if (goal === null || goal === undefined || goal === '') { hide(); return false; }
    if (typeof goal === 'string') return show(goal, defaultMs);
    if (typeof goal === 'object') {
      const ms = Number(goal.seconds) > 0 ? Number(goal.seconds) * 1000 : (Number(goal.ms) > 0 ? Number(goal.ms) : defaultMs);
      const id = typeof goal.id === 'string' ? goal.id : null;
      const ok = show(goal.text || goal.label || '', ms);
      state.id = ok ? id : null;
      return ok;
    }
    return false;
  }

  function update(ctx) {
    if (!ctx || typeof ctx !== 'object') return getState();
    const outside = ctx.survival === false || ctx.timed === true || ctx.photo === true
      || ctx.mode === 'title' || ctx.mode === 'loading' || ctx.hidden === true;
    if (outside) { if (state.visible) hide(); return getState(); }
    if (Object.prototype.hasOwnProperty.call(ctx, 'goal')) set(ctx.goal);
    else if (ctx.goalText) show(ctx.goalText);
    return getState();
  }

  function onEvent(type, payload) {
    if (type === 'goal:changed') { set(payload || {}); return true; }
    return false;
  }

  function getState() {
    return { visible: state.visible, text: state.text, id: state.id, seconds: state.seconds, expiresAt: state.expiresAt };
  }

  return { el, show, set, update, hide, getState, onEvent, destroy: hide };
}

// -------------------------------------------------------------- onboarding --

export function createOnboarding(opts = {}) {
  const rawHints = Array.isArray(opts.hints) && opts.hints.length ? opts.hints : ONBOARDING_HINTS;
  const hints = [];
  for (const h of rawHints) {
    if (!h || typeof h !== 'object') continue;
    const id = typeof h.id === 'string' ? h.id.trim() : '';
    const text = cleanLine(h.text, MAX_GOAL_CHARS);
    if (!id || !text) continue;
    if (hints.some((x) => x.id === id)) continue;
    hints.push({ id, text, when: typeof h.when === 'string' ? h.when : '' });
  }
  const seen = new Set();

  function markSeen(id) {
    const key = typeof id === 'string' ? id.trim() : '';
    if (!key) return false;
    const before = seen.size;
    seen.add(key);
    return seen.size !== before;
  }

  function isSeen(id) {
    return seen.has(String(id || '').trim());
  }

  function next(ctx) {
    const list = Array.isArray(ctx && ctx.hints) ? ctx.hints : hints;
    let pool = list.filter((h) => h && h.id && !seen.has(h.id));
    if (ctx && typeof ctx.when === 'string' && ctx.when) {
      const matching = pool.filter((h) => !h.when || h.when === ctx.when);
      if (matching.length) pool = matching;
    }
    if (ctx && typeof ctx.id === 'string') {
      const exact = pool.find((h) => h.id === ctx.id);
      return exact ? { id: exact.id, text: exact.text, when: exact.when || '' } : null;
    }
    const h = pool[0];
    return h ? { id: h.id, text: h.text, when: h.when || '' } : null;
  }

  function serialize() {
    return { version: 1, seen: [...seen] };
  }

  function load(data) {
    let src = data;
    if (src && typeof src === 'object' && src.flags && typeof src.flags === 'object') src = src.flags.buildFeel;
    if (src && typeof src === 'object' && !Array.isArray(src) && src.seen !== undefined) src = src.seen;
    if (!Array.isArray(src)) { seen.clear(); return { ok: true, loaded: 0 }; }
    seen.clear();
    for (const id of src) {
      if (typeof id === 'string' && id.trim() && id.length <= 80) seen.add(id.trim());
    }
    return { ok: true, loaded: seen.size };
  }

  function reset() {
    seen.clear();
  }

  function list() {
    return hints.map((h) => ({ ...h }));
  }

  // flags.buildFeel payload for the Lead's save profile. No storage writes.
  function flagsState() {
    return serialize();
  }

  return {
    next,
    markSeen,
    isSeen,
    serialize,
    load,
    reset,
    list,
    flagsState,
    hints: list,
  };
}

// --------------------------------------------------------------- feedback --

function cueResult(cue, shake, flash, toast) {
  return {
    cue: CUE_NAMES.includes(cue) ? cue : null,
    shake: Math.max(0, Math.min(MAX_TILT_PX, Number(shake) || 0)),
    flash: !!flash,
    toast: toast ? cleanLine(toast, 80) : null,
  };
}

export function feedbackFor(event) {
  const type = typeof event === 'string' ? event : (event && typeof event === 'object' ? String(event.type || '') : '');
  const message = event && typeof event === 'object' && typeof event.message === 'string' ? event.message : '';
  switch (type) {
    case 'piece:placed':
      return cueResult('build-place', 1, true, '');
    case 'piece:removed':
      return cueResult('build-remove', 2, true, '');
    case 'piece:upgraded':
      return cueResult('build-upgrade', 1.5, true, '');
    case 'piece:repaired':
    case 'build:repair-all':
      return cueResult('build-repair', 1.5, true, '');
    case 'piece:selected':
      return cueResult('build-select', 0, false, '');
    case 'build:enter':
      return cueResult('build-select', 0, false, '');
    case 'build:exit':
      return cueResult('build-gate', 0, false, '');
    case 'build:invalid':
    case 'build:error':
    case 'error:hud':
      return cueResult('build-error', 2, true, message || 'Cannot do that here');
    case 'build:gate':
      return cueResult('build-gate', 0.8, true, '');
    case 'goal:changed':
      return cueResult('goal-pop', 0, false, '');
    case 'raid:warn':
    case 'raid:start':
      return cueResult('raid-warn', 1, true, message || '');
    case 'feedback:cue': {
      const cue = event && typeof event.cue === 'string' ? event.cue : '';
      if (!CUE_NAMES.includes(cue)) return cueResult('', 0, false, '');
      const shake = cue === 'build-error' ? 2 : cue === 'build-remove' ? 2 : cue === 'raid-warn' ? 1 : 1;
      return cueResult(cue, shake, cue !== 'build-select', message || '');
    }
    default:
      return cueResult('', 0, false, message || '');
  }
}

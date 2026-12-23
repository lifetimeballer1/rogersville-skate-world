// F12: one tutorial, one voice.
// Pure helpers plus small DOM controllers:
//   - teach: one real on-screen button gets a 1.5 s highlight, once per control
//   - help: "What am I meant to do?" answers with the current ask, one line
//   - options: left-handed, stick size, haptics, reduced motion, text size
// No DOM is touched at import time.

export const TEACH_MS = 1500;
export const TEACH_IDS = Object.freeze(['stick', 'go', 'use', 'sneak', 'dodge', 'build']);

// Each control points at the real on-screen element(s). The highlight is a CSS
// class on those elements, so the player is taught by the button they will tap.
export const TEACH_CONTROLS = Object.freeze({
  stick: Object.freeze({ id: 'stick', label: 'Stick', sels: Object.freeze(['#rsw-stick']), tip: 'Drag the stick to steer. Push up to ride.' }),
  go: Object.freeze({ id: 'go', label: 'Go', sels: Object.freeze(['#rsw-go']), tip: 'Hold Go to push off.' }),
  use: Object.freeze({ id: 'use', label: 'Use / Swing', sels: Object.freeze(['#rsw-use', '#rsw-swing']), tip: 'Tap Use at a loot spot or a door. Tap Swing when a raider is close.' }),
  sneak: Object.freeze({ id: 'sneak', label: 'Sneak', sels: Object.freeze(['#rsw-crouch']), tip: 'Tap Sneak to move quiet.' }),
  dodge: Object.freeze({ id: 'dodge', label: 'Dodge', sels: Object.freeze(['#rsw-dodge']), tip: 'Tap Dodge to get out of the way.' }),
  build: Object.freeze({ id: 'build', label: 'Build', sels: Object.freeze(['#build-btn']), tip: 'Tap Build to place walls, a door and a fire.' }),
});

export function emptyTaught() {
  const out = {};
  for (const id of TEACH_IDS) out[id] = false;
  return out;
}

export function allTaught() {
  const out = {};
  for (const id of TEACH_IDS) out[id] = true;
  return out;
}

export function sanitizeTaught(raw, legacy = false) {
  const out = emptyTaught();
  if (raw && typeof raw === 'object') {
    for (const id of TEACH_IDS) if (raw[id] === true) out[id] = true;
    return out;
  }
  if (legacy) return allTaught();
  return out;
}

// Pure: which control should be taught next, or null. Only one at a time; the
// ordering means a control is never re-taught once its flag is set.
export function pickTeach(ctx = {}) {
  const taught = ctx.taught || {};
  const t = Number(ctx.elapsed) || 0;
  const night = !!ctx.night;
  const claimed = !!ctx.claimed;
  const buildMode = !!ctx.buildMode;
  const hasPrompt = !!ctx.hasPrompt;
  if (!taught.stick && t >= 0.8) return 'stick';
  if (taught.stick && !taught.go && t >= 2.4) return 'go';
  if (taught.go && !taught.use && (hasPrompt || t >= 6)) return 'use';
  if (taught.use && !taught.sneak && (night || t >= 12)) return 'sneak';
  if (taught.sneak && !taught.dodge && (night || t >= 16)) return 'dodge';
  if (taught.dodge && !taught.build && (claimed || buildMode || t >= 20)) return 'build';
  return null;
}

// Controller: paints the highlight on the real element and removes it after
// 1.5 s (dt driven so a slow frame cannot leave it stuck).
export function createTeach({ doc, getTaught, markTaught, ms = TEACH_MS } = {}) {
  let activeId = null;
  let remaining = 0;
  let els = [];
  const clear = () => {
    for (const el of els) { try { el.classList.remove('sh-teach'); } catch (e) { /* detached */ } }
    els = [];
    if (activeId) { try { doc.body.removeAttribute('data-f12-teach'); } catch (e) { /* no body */ } }
    activeId = null;
    remaining = 0;
  };
  const paint = (id) => {
    clear();
    const c = TEACH_CONTROLS[id];
    if (!c || !doc || !doc.querySelector) return false;
    for (const sel of c.sels) {
      let el = null;
      try { el = doc.querySelector(sel); } catch (e) { el = null; }
      if (el) { el.classList.add('sh-teach'); els.push(el); }
    }
    if (!els.length) return false;
    activeId = id;
    remaining = Math.max(0.1, Number(ms) / 1000);
    try { doc.body.setAttribute('data-f12-teach', id); } catch (e) { /* no body */ }
    return true;
  };
  return {
    show(id, opts = {}) {
      if (!TEACH_CONTROLS[id]) return false;
      if (activeId) return false; // never stack: one highlight at a time
      if (!opts.force) {
        let taught = {};
        try { taught = (getTaught && getTaught()) || {}; } catch (e) { taught = {}; }
        if (taught[id]) return false; // already taught once
      }
      if (!paint(id)) return false;
      if (!opts.force && markTaught) { try { markTaught(id); } catch (e) { /* optional */ } }
      return true;
    },
    force(id) { return paint(id); },
    update(dt) {
      if (!activeId) return;
      remaining -= Math.max(0, Number(dt) || 0);
      if (remaining <= 0) clear();
    },
    active: () => activeId,
    busy: () => !!activeId,
    clear,
    ms,
  };
}

export function teachCss() {
  return `
.sh-teach{outline:3px solid #ffe19a !important;outline-offset:3px !important;box-shadow:0 0 0 4px rgba(255,190,70,.45),0 0 22px 5px rgba(255,190,70,.85) !important;animation:f12TeachPulse .5s ease-in-out infinite !important;}
@keyframes f12TeachPulse{0%,100%{box-shadow:0 0 0 4px rgba(255,190,70,.45),0 0 18px 4px rgba(255,190,70,.7) !important;}50%{box-shadow:0 0 0 6px rgba(255,225,154,.8),0 0 32px 10px rgba(255,190,70,.95) !important;}}
body:has(#rsw-survival-hud.sh-card-on) .sh-teach,body:has(#rsw-survival-hud.sh-radio-on) .sh-teach,body:has(#rsw-survival-hud.sh-intro-on) .sh-teach,body:has(#npc-dialogue.open) .sh-teach,body.npc-talking .sh-teach,body.ending-open .sh-teach,body:has(.overlay.open) .sh-teach{outline:none !important;box-shadow:none !important;animation:none !important;}
body.opt-reduce-motion .sh-teach{animation:none !important;}
`;
}

// ---------------------------------------------------------------- help -----
export const HELP_TITLE = 'WHAT AM I MEANT TO DO?';
const NO_GOAL_RE = /no goal|nothing to do|no objective|nowhere to go/i;

function cleanLine(v) {
  return String(v == null ? '' : v).replace(/\s+/g, ' ').trim();
}

// Pure: one line answer for the help card, in the player's words. Never says
// "no goal" while anything is open.
export function helpAnswer(model = {}) {
  const pick = (v) => { const s = cleanLine(v); return s && !NO_GOAL_RE.test(s) ? s : ''; };
  const m = model.mission || null;
  const missionLine = m ? (pick(m.step) || pick(m.ask) || pick(m.line)) : '';
  const side = model.side ? (pick(model.side.step) || pick(model.side.ask)) : '';
  const line = pick(model.night)
    || missionLine
    || pick(model.plate)
    || pick(model.guide)
    || side
    || 'Free roam. Scavenge, build, and be home at 1205 before dark.';
  return { title: HELP_TITLE, line };
}

// ------------------------------------------------------------- options -----
export const OPTIONS_KEY = 'rsw.options.v1';
export const OPTION_DEFAULTS = Object.freeze({
  v: 1, leftHanded: false, stickSize: 'normal', haptics: true, reducedMotion: false, textSize: 'normal',
});
export const OPTION_CLASSES = Object.freeze(['opt-left', 'opt-stick-large', 'opt-haptics-off', 'opt-reduce-motion', 'opt-text-large']);
export const OPTION_ROWS = Object.freeze([
  Object.freeze({ id: 'leftHanded', label: 'Left-handed controls', on: 'On', off: 'Off' }),
  Object.freeze({ id: 'stickSize', label: 'Stick size', on: 'Large', off: 'Normal' }),
  Object.freeze({ id: 'haptics', label: 'Haptics', on: 'On', off: 'Off' }),
  Object.freeze({ id: 'reducedMotion', label: 'Reduced motion', on: 'On', off: 'Off' }),
  Object.freeze({ id: 'textSize', label: 'Text size', on: 'Large', off: 'Normal' }),
]);

export function sanitizeOptions(raw) {
  const s = raw && typeof raw === 'object' ? raw : {};
  return {
    v: 1,
    leftHanded: s.leftHanded === true,
    stickSize: s.stickSize === 'large' ? 'large' : 'normal',
    haptics: s.haptics !== false,
    reducedMotion: s.reducedMotion === true,
    textSize: s.textSize === 'large' ? 'large' : 'normal',
  };
}

export function optionOn(opts, id) {
  const o = sanitizeOptions(opts);
  if (id === 'stickSize') return o.stickSize === 'large';
  if (id === 'textSize') return o.textSize === 'large';
  if (id === 'haptics') return o.haptics === true;
  if (id === 'leftHanded') return o.leftHanded === true;
  if (id === 'reducedMotion') return o.reducedMotion === true;
  return false;
}

export function toggleOption(opts, id) {
  const o = sanitizeOptions(opts);
  if (id === 'leftHanded') o.leftHanded = !o.leftHanded;
  else if (id === 'haptics') o.haptics = !o.haptics;
  else if (id === 'reducedMotion') o.reducedMotion = !o.reducedMotion;
  else if (id === 'stickSize') o.stickSize = o.stickSize === 'large' ? 'normal' : 'large';
  else if (id === 'textSize') o.textSize = o.textSize === 'large' ? 'normal' : 'large';
  return o;
}

export function optionClasses(opts) {
  const o = sanitizeOptions(opts);
  const out = [];
  if (o.leftHanded) out.push('opt-left');
  if (o.stickSize === 'large') out.push('opt-stick-large');
  if (!o.haptics) out.push('opt-haptics-off');
  if (o.reducedMotion) out.push('opt-reduce-motion');
  if (o.textSize === 'large') out.push('opt-text-large');
  return out;
}

export function applyOptionClasses(body, opts) {
  if (!body || !body.classList) return;
  for (const c of OPTION_CLASSES) body.classList.toggle(c, false);
  for (const c of optionClasses(opts)) body.classList.toggle(c, true);
}

// Haptics off means no navigator.vibrate call at all.
export function haptic(pattern, opts = {}) {
  if (opts && opts.haptics === false) return false;
  try {
    const nav = opts && opts.nav ? opts.nav : (typeof navigator !== 'undefined' ? navigator : null);
    if (nav && typeof nav.vibrate === 'function') return nav.vibrate(pattern) !== false;
  } catch (e) { /* no vibration on this device */ }
  return false;
}

// Left-handed layout: the stick moves to the right thumb and every action orb,
// the Use button, the weapon strip, the needs bars and the prompt mirror to the
// left. Numbers match index.html (server 390x844): go 64 at 10/10; stick 104 at
// bottom 222; orbs at bottom 82/138/194. Nothing sits under the stick.
export function leftHandedCss() {
  const L = 'calc(10px + env(safe-area-inset-left,0px))';
  const R = 'calc(10px + env(safe-area-inset-right,0px))';
  const LL = (n) => `calc(${n}px + env(safe-area-inset-left,0px))`;
  const RR = (n) => `calc(${n}px + env(safe-area-inset-right,0px))`;
  return `
body.rsw-touch.survival-mode.opt-left #rsw-stick{left:auto !important;right:${R} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-go{right:auto !important;left:${L} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-ollie{right:auto !important;left:${LL(14)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-walk{right:auto !important;left:${LL(70)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-use{right:auto !important;left:${LL(14)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-swing{right:auto !important;left:${LL(70)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-dodge{right:auto !important;left:${LL(126)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-crouch{right:auto !important;left:${LL(14)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-radio{right:auto !important;left:${LL(70)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-cycle{right:auto !important;left:${LL(126)} !important;}
body.rsw-touch.survival-mode.opt-left #rsw-reload{right:auto !important;left:${LL(126)} !important;}
body.rsw-touch.survival-mode.opt-left #use-btn{right:auto !important;left:${L} !important;}
body.survival-mode.opt-left #rsw-weapon-strip{left:auto !important;right:${RR(10)} !important;}
body.survival-mode.opt-left #rsw-survival-hud .sh-needs{left:auto !important;right:calc(8px + env(safe-area-inset-right,0px)) !important;}
body.survival-mode.opt-left #rsw-survival-hud .sh-prompt{left:auto !important;right:calc(8px + env(safe-area-inset-right,0px)) !important;}
body.survival-mode.opt-left #toast{left:auto !important;right:calc(8px + env(safe-area-inset-right,0px)) !important;text-align:right;}
body.survival-mode.opt-left #rsw-survival-hud .sh-radio-card{left:50% !important;right:auto !important;transform:translateX(-50%) !important;}
`;
}

export function optionsCss() {
  return `
${leftHandedCss()}
body.rsw-touch.survival-mode.opt-stick-large #rsw-stick,body.rsw-touch.opt-stick-large #rsw-stick{width:132px !important;height:132px !important;}
body.opt-text-large #rsw-survival-hud .sh-goal{font-size:16px !important;}
body.opt-text-large #rsw-survival-hud .sh-prompt{font-size:14.5px !important;}
body.opt-text-large #rsw-survival-hud .sh-week{font-size:13px !important;}
body.opt-text-large #npc-dialogue p{font-size:20px !important;line-height:1.38 !important;}
body.opt-text-large #npc-dialogue h2{font-size:20px !important;}
body.opt-text-large #guide-text{font-size:15px !important;}
body.opt-text-large #toast{font-size:18px !important;}
body.opt-reduce-motion #rsw-touch *,body.opt-reduce-motion #rsw-survival-hud *,body.opt-reduce-motion #guide-hud *,body.opt-reduce-motion #toast,body.opt-reduce-motion #guide-hud.guide-pulse,body.opt-reduce-motion #rsw-survival-hud .sh-radio-card *{animation:none !important;transition:none !important;}
#f12-help-btn{position:fixed;right:calc(10px + env(safe-area-inset-right,0px));top:calc(312px + env(safe-area-inset-top,0px));width:46px;height:46px;border-radius:50%;border:2px solid var(--ink2,#2e2419);background:radial-gradient(circle at 50% 32%,#fffaf0,#eadfc4);color:#2e2419;font:900 20px/1 Georgia,serif;z-index:14;display:none;align-items:center;justify-content:center;pointer-events:auto;touch-action:manipulation;cursor:pointer;box-shadow:0 3px 0 rgba(46,36,25,.5);}
body.survival-mode #f12-help-btn{display:flex;}
body:has(.overlay.open) #f12-help-btn,body.build-mode #f12-help-btn,body.photo-mode #f12-help-btn,body.npc-talking #f12-help-btn,body.ending-open #f12-help-btn,body.guide-active #f12-help-btn,body:has(#npc-dialogue.open) #f12-help-btn,body:has(#rsw-survival-hud.sh-card-on) #f12-help-btn,body:has(#rsw-survival-hud.sh-radio-on) #f12-help-btn,body:has(#rsw-survival-hud.sh-intro-on) #f12-help-btn{display:none !important;}
#f12-help-btn:focus-visible{outline:3px solid #ffe2a0;outline-offset:3px;}
body.opt-left #f12-help-btn{right:auto;left:calc(10px + env(safe-area-inset-left,0px));}
#f12-options{position:fixed;inset:0;z-index:70;display:none;align-items:center;justify-content:center;background:rgba(8,10,12,.72);font-family:system-ui,-apple-system,"Segoe UI",sans-serif;}
#f12-options.open{display:flex;}
#f12-options .f12-opt-card{width:min(360px,calc(100vw - 24px));max-height:calc(100vh - 40px);overflow:auto;box-sizing:border-box;background:rgba(16,20,24,.97);border:1px solid #8a7a52;border-radius:14px;padding:14px 14px 12px;color:#f2ead8;box-shadow:0 12px 40px rgba(0,0,0,.6);}
#f12-options h2{margin:0 0 8px;font:800 18px/1.2 Georgia,serif;letter-spacing:.04em;color:#ffe9bd;}
#f12-options .f12-opt-row{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:56px;border-top:1px solid rgba(255,255,255,.08);}
#f12-options .f12-opt-row span{font:700 16px/1.2 system-ui,-apple-system,sans-serif;}
#f12-options .f12-opt-row button,#f12-options .f12-opt-done{min-height:50px;min-width:104px;padding:8px 14px;border-radius:10px;border:1px solid #8a7a52;background:#1c222b;color:#f2ead8;font:800 16px/1 system-ui,-apple-system,sans-serif;touch-action:manipulation;cursor:pointer;}
#f12-options .f12-opt-row button[aria-pressed="true"]{background:#3a2f1c;border-color:#ffbe46;color:#ffe9bd;}
#f12-options .f12-opt-done{width:100%;margin-top:10px;background:#2e2419;border-color:#ffbe46;color:#ffe9bd;}
#f12-options button:focus-visible{outline:3px solid #ffe2a0;outline-offset:2px;}
`;
}

// Options panel: one row per option, a single button that cycles the value.
// Built once; re-rendered from the options object the game owns.
export function createOptionsPanel({ doc, getOptions, onChange, onClose } = {}) {
  if (!doc) return null;
  let panel = doc.getElementById('f12-options');
  if (!panel) {
    panel = doc.createElement('div');
    panel.id = 'f12-options';
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-modal', 'true');
    panel.setAttribute('aria-label', 'Options');
    const card = doc.createElement('div');
    card.className = 'f12-opt-card';
    const h = doc.createElement('h2');
    h.textContent = 'OPTIONS';
    card.appendChild(h);
    for (const row of OPTION_ROWS) {
      const wrap = doc.createElement('div');
      wrap.className = 'f12-opt-row';
      wrap.dataset.opt = row.id;
      const lab = doc.createElement('span');
      lab.textContent = row.label;
      const btn = doc.createElement('button');
      btn.type = 'button';
      btn.id = 'f12-opt-' + row.id;
      btn.dataset.opt = row.id;
      btn.setAttribute('aria-label', row.label);
      btn.addEventListener('click', (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        let cur = {};
        try { cur = (getOptions && getOptions()) || {}; } catch (e) { cur = {}; }
        const next = toggleOption(cur, row.id);
        if (onChange) onChange(next, row.id);
        render();
      });
      wrap.appendChild(lab);
      wrap.appendChild(btn);
      card.appendChild(wrap);
    }
    const done = doc.createElement('button');
    done.type = 'button';
    done.id = 'f12-opt-done';
    done.className = 'f12-opt-done';
    done.textContent = 'Done';
    done.addEventListener('click', (ev) => {
      ev.preventDefault();
      ev.stopPropagation();
      close();
      if (onClose) onClose();
    });
    card.appendChild(done);
    panel.appendChild(card);
    panel.addEventListener('click', (ev) => { if (ev.target === panel) { close(); if (onClose) onClose(); } });
    doc.body.appendChild(panel);
  }
  function render() {
    let cur = {};
    try { cur = (getOptions && getOptions()) || {}; } catch (e) { cur = {}; }
    for (const row of OPTION_ROWS) {
      const btn = panel.querySelector('#f12-opt-' + row.id);
      if (!btn) continue;
      const on = optionOn(cur, row.id);
      btn.textContent = on ? row.on : row.off;
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    }
  }
  function open() { render(); panel.classList.add('open'); }
  function close() { panel.classList.remove('open'); }
  panel.open = open;
  panel.close = close;
  panel.render = render;
  render();
  return panel;
}

// F13: phone UI overhaul at 390x844 (and 360x780).
// Pure layout constants + audit helpers, plus the CSS the game injects once.
// No DOM is touched at import time.
//
// Rules this module owns:
//   - one modal rule: body.card-open hides the side rail, weapon strip, haul
//     pill, toast, teach highlight, help button, prompt, needs, hints, touch
//   - card layout: #npc-dialogue is a flex column; the body scrolls, the
//     actions pin to the bottom; max 3 primary actions, extra choices in one
//     compact row of two
//   - type scale: dialogue 18 px, body 15 px+, labels 12 px+
//   - toast: centred in the safe width, two lines max
//   - top band budget: haul, pause, objective plate, clock, week chip, goal
//   - orb budget: stick, Go, Use/Swing (context), Sneak, Dodge = 5 orbs;
//     Cycle and Reload sit on the weapon strip; Radio lives in Pause
//   - Map and Kit: one bottom sheet each (owned by risk_map_ui / field_kit)

export const PHONE_UI = Object.freeze({ w: 390, h: 844, smallW: 360, smallH: 780 });
// Notch + home-bar inset used for the budget audit (iPhone-class portrait).
export const SAFE_INSET = Object.freeze({ top: 44, right: 0, bottom: 34, left: 0 });
export const TYPE_SCALE = Object.freeze({ dialogue: 18, body: 15, label: 12 });
export const CARD_MAX_ACTIONS = 3;

// The five survival orbs a coarse-pointer phone keeps on screen.
export const ORBS_VISIBLE = Object.freeze(['stick', 'go', 'use', 'crouch', 'dodge']);
// Orbs that step down in survival, with the reason the player still has them.
export const ORBS_HIDDEN = Object.freeze([
  Object.freeze({ id: 'swing', sel: '#rsw-swing', why: 'Use is the one context orb; it reads Swing in a fight' }),
  Object.freeze({ id: 'radio', sel: '#rsw-radio', why: 'Radio lives in Pause and opens on a new call' }),
  Object.freeze({ id: 'cycle', sel: '#rsw-cycle', why: 'Cycle lives on the weapon strip' }),
  Object.freeze({ id: 'reload', sel: '#rsw-reload', why: 'Reload lives on the weapon strip' }),
  Object.freeze({ id: 'ollie', sel: '#rsw-ollie', why: 'Go is the one primary orb' }),
  Object.freeze({ id: 'walk', sel: '#rsw-walk', why: 'Go is the one primary orb; on-foot is in Pause' }),
]);

// Everything that steps aside while a card is open (body.card-open).
export const MODAL_HIDE = Object.freeze([
  '#rsw-map-btn', '#rsw-kit-btn', '#build-btn',
  '#rsw-weapon-strip', '#rsw-cycle', '#rsw-reload',
  '#rsw-touch', '#use-btn',
  '.sh-teach', '#f12-help-btn',
  '#guide-hud', '#rsw-survival-hud .sh-objective',
  '#rsw-survival-hud .sh-week', '#rsw-survival-hud .sh-goal', '#rsw-survival-hud .sh-raid',
  '#rsw-survival-hud .sh-haul', '#rsw-survival-hud .sh-haul-risk',
  '#rsw-survival-hud .sh-haul-bank', '#rsw-survival-hud .sh-yard',
  '#rsw-survival-hud .sh-prompt', '#rsw-survival-hud .sh-needs',
  '#rsw-survival-hud .sh-toast', '#toast', '#raid-banner',
  '#hint', '#minimap',
  // F13 fix: the corner glyphs, Pause and the clock step aside for a card too
  // (they sat over the first card button / behind the ending card).
  '#noir-btn', '#gb-btn', '#pause-btn', '#rsw-survival-hud .sh-clock',
]);

export function rect(x0, y0, x1, y1, id, extra = {}) {
  return { id, x0, y0, x1, y1, ...extra };
}

// Pure: overlaps between visible rects. Touching edges are not an overlap.
// opts.ignore = [[idA, idB], ...] pairs that are allowed to touch (e.g. a
// zero-size wrapper or a deliberate stack). opts.min = px threshold (0.5).
export function layoutAudit(rects, opts = {}) {
  const min = opts.min != null ? Number(opts.min) : 0.5;
  const ignore = new Set((opts.ignore || []).map((p) => p.join('|')));
  const live = (rects || []).filter((r) => r && !r.hidden && r.x1 - r.x0 > 0.5 && r.y1 - r.y0 > 0.5);
  const overlaps = [];
  for (let a = 0; a < live.length; a++) {
    for (let b = a + 1; b < live.length; b++) {
      const A = live[a], B = live[b];
      if (ignore.has(A.id + '|' + B.id) || ignore.has(B.id + '|' + A.id)) continue;
      const w = Math.min(A.x1, B.x1) - Math.max(A.x0, B.x0);
      const h = Math.min(A.y1, B.y1) - Math.max(A.y0, B.y0);
      if (w > min && h > min) overlaps.push({ a: A.id, b: B.id, w: Math.round(w * 10) / 10, h: Math.round(h * 10) / 10, area: Math.round(w * h) });
    }
  }
  return { ok: overlaps.length === 0, checked: live.length, overlaps };
}

// Pure: drop targets that sit under a modal layer. hits[id] = { target,
// layerId, layer } comes from elementFromPoint at the target's centre: a
// target whose centre hits itself (or a child) is reachable; one whose centre
// hits another interactive target in the SAME layer stays in the list, so the
// pairwise audit still flags two buttons on top of each other. Only a target
// behind a higher layer (a pause overlay, a map or kit sheet) is dropped.
export function reachableTargets(rects, hits, layers = {}) {
  return (rects || []).filter((r) => {
    const h = (hits || {})[r.id];
    if (!h || h.target !== false) return true;
    const mine = Number(layers[r.id] || 0);
    const theirs = h.interactive === false ? Infinity : Number(h.layer || 0);
    return !(theirs > mine);
  });
}

export function insideSafe(r, w, h, inset) {
  const s = inset || { top: 0, right: 0, bottom: 0, left: 0 };
  return r.x0 >= s.left - 0.5 && r.y0 >= s.top - 0.5 && r.x1 <= w - s.right + 0.5 && r.y1 <= h - s.bottom + 0.5;
}

// Top band budget at a portrait phone size. Numbers mirror phoneUiCss():
//   haul      top 8,  left 8,  right 52 (pause), 34 tall
//   pause     top 7,  right 8, 36 x 36
//   plate     top 50, left 8,  width min(56vw, 218, w - 182), worst-case 100 tall
//   clock     top 48, right 8,  154 x 62 (+ phase chip to y 135)
//   week      top 154, left 8,  width min(56vw, 218, w - 182), 46 tall
//   goal/raid top 204, left 8,  width min(56vw, 218, w - 182), 38 tall
//   radio     top 150, left 8,  width min(w - 84, 306), max-h min(h - 535, 344)
export function topBandLayout({ w = PHONE_UI.w, h = PHONE_UI.h, inset = { top: 0, right: 0, bottom: 0, left: 0 } } = {}) {
  const t = (n) => n + inset.top;
  const L = 8 + inset.left, R = 8 + inset.right;
  const plateW = Math.min(Math.round(0.56 * w), 218, w - 182);
  const out = {
    haul: rect(L, t(8), w - R - 52, t(8) + 34, 'haul'),
    pause: rect(w - R - 36, t(7), w - R, t(7) + 36, 'pause'),
    plate: rect(L, t(50), L + plateW, t(50) + 100, 'objective-plate'),
    clock: rect(w - R - 154, t(48), w - R, t(48) + 62, 'clock'),
    phase: rect(w - R - 98, t(115), w - R - 10, t(135), 'clock-phase'),
    week: rect(L, t(154), L + plateW, t(154) + 46, 'week-chip'),
    goal: rect(L, t(204), L + plateW, t(204) + 38, 'goal'),
    raid: rect(L, t(204), L + plateW, t(204) + 38, 'raid-line'),
  };
  return out;
}

export function topBandAudit({ w = PHONE_UI.w, h = PHONE_UI.h, inset = { top: 0, right: 0, bottom: 0, left: 0 } } = {}) {
  const r = topBandLayout({ w, h, inset });
  // goal and raid are alternative lines, never both on: audit them apart.
  const groups = [
    ['haul', 'pause', 'plate', 'clock', 'phase', 'week', 'goal'],
    ['haul', 'pause', 'plate', 'clock', 'phase', 'week', 'raid'],
  ];
  const all = [];
  for (const g of groups) {
    const res = layoutAudit(g.map((k) => r[k]));
    for (const o of res.overlaps) all.push(o);
  }
  const safe = [];
  for (const k of ['haul', 'pause', 'plate', 'clock', 'week', 'goal']) {
    if (!insideSafe(r[k], w, h, inset)) safe.push(k);
  }
  // Radio card budget: non-modal call card must clear the stick (top = h-222-104).
  const stickTop = h - 222 - 104;
  const radioTop = t(150), radioCap = Math.min(h - 535, 344);
  const radioBottom = radioTop + radioCap;
  return {
    ok: all.length === 0 && safe.length === 0 && radioBottom <= stickTop,
    overlaps: all, unsafe: safe,
    size: `${w}x${h}`, insetTop: inset.top,
    radioCard: { top: radioTop, cap: radioCap, bottom: radioBottom, stickTop },
  };
  function t(n) { return n + inset.top; }
}

// Control rects at a portrait phone size for the two thumb layouts. Bottom
// controls sit inside the home-bar inset, the right rail inside the notch.
export function controlLayout({ w = PHONE_UI.w, h = PHONE_UI.h, leftHanded = false, inset = { top: 0, right: 0, bottom: 0, left: 0 } } = {}) {
  const L = (n) => inset.left + n;
  const R = (n) => w - inset.right - n;
  const B = (n, size) => h - inset.bottom - n - size;
  const T = (n) => inset.top + n;
  const out = [];
  if (!leftHanded) {
    out.push(rect(L(10), B(222, 104), L(10) + 104, B(222, 104) + 104, 'stick'));
    out.push(rect(R(10) - 64, B(10, 64), R(10), B(10, 64) + 64, 'go'));
    out.push(rect(R(14) - 48, B(138, 48), R(14), B(138, 48) + 48, 'use'));
    out.push(rect(R(126) - 46, B(82, 46), R(126), B(82, 46) + 46, 'dodge'));
    out.push(rect(R(14) - 46, B(194, 46), R(14), B(194, 46) + 46, 'crouch'));
    out.push(rect(L(106), B(168, 46), L(106) + 46, B(168, 46) + 46, 'cycle'));
    out.push(rect(L(156), B(168, 46), L(156) + 46, B(168, 46) + 46, 'reload'));
    out.push(rect(R(10) - 46, T(312), R(10), T(312) + 46, 'help'));
    out.push(rect(R(10) - 46, T(150), R(10), T(150) + 46, 'build'));
    out.push(rect(R(10) - 46, T(204), R(10), T(204) + 46, 'map'));
    out.push(rect(R(10) - 46, T(258), R(10), T(258) + 46, 'kit'));
  } else {
    out.push(rect(R(10) - 104, B(222, 104), R(10), B(222, 104) + 104, 'stick'));
    out.push(rect(L(10), B(10, 64), L(10) + 64, B(10, 64) + 64, 'go'));
    out.push(rect(L(14), B(138, 48), L(14) + 48, B(138, 48) + 48, 'use'));
    out.push(rect(L(126), B(82, 46), L(126) + 46, B(82, 46) + 46, 'dodge'));
    out.push(rect(L(14), B(194, 46), L(14) + 46, B(194, 46) + 46, 'crouch'));
    out.push(rect(R(106) - 46, B(168, 46), R(106), B(168, 46) + 46, 'cycle'));
    out.push(rect(R(156) - 46, B(168, 46), R(156), B(168, 46) + 46, 'reload'));
    // Help mirrors to the left thumb; the side rail stays on the right.
    out.push(rect(L(10), T(312), L(10) + 46, T(312) + 46, 'help'));
    out.push(rect(R(10) - 46, T(150), R(10), T(150) + 46, 'build'));
    out.push(rect(R(10) - 46, T(204), R(10), T(204) + 46, 'map'));
    out.push(rect(R(10) - 46, T(258), R(10), T(258) + 46, 'kit'));
  }
  return out;
}

export function controlAudit(opts = {}) {
  const w = opts.w || PHONE_UI.w, h = opts.h || PHONE_UI.h;
  const inset = opts.inset || { top: 0, right: 0, bottom: 0, left: 0 };
  const rects = controlLayout({ ...opts, inset });
  const res = layoutAudit(rects);
  const out = rects.filter((r) => !insideSafe(r, w, h, inset)).map((r) => r.id);
  return { ok: res.ok && out.length === 0, overlaps: res.overlaps, outside: out, count: rects.length };
}

// Pure: what the card arranger does to #npc-dialogue's children, as data.
// Returns { body: [n], actions: [n], many }. Buttons are the card's actions;
// the heading stays on top; every other node goes into the scrolling body.
export function cardPlan(childTags) {
  const tags = childTags || [];
  const actions = tags.filter((t) => t === 'BUTTON').length;
  const body = tags.filter((t) => t !== 'BUTTON' && t !== 'H2').length;
  return { body, actions, many: actions > CARD_MAX_ACTIONS, primary: Math.min(actions, CARD_MAX_ACTIONS), extra: Math.max(0, actions - CARD_MAX_ACTIONS) };
}

export function phoneUiCss() {
  return `
/* ---------------- F13: one modal rule ---------------- */
body.card-open ${MODAL_HIDE.join(', body.card-open ')} { display: none !important; }
/* F13 fix: the guide plate's own rule (index.html, body.survival-mode
   #guide-hud.guide-on … display:flex !important) outranked the modal rule, so
   in free roam the guide plate stayed behind the ending card. This rule is
   injected later and carries one more class, so a card always wins. */
body.card-open #guide-hud,
body.card-open #guide-hud.guide-on,
body.survival-mode.card-open #guide-hud.guide-on,
body.survival-mode.card-open #rsw-survival-hud .sh-objective,
body.survival-mode.card-open #rsw-survival-hud .sh-objective.sh-on { display: none !important; }
/* ---------------- F13: card layout (body scrolls, actions pinned) -------- */
body.survival-mode #npc-dialogue {
  display: none;
  flex-direction: column;
  box-sizing: border-box;
  overflow: hidden;
  gap: 0;
  padding: 14px 14px 12px;
  top: calc(56px + env(safe-area-inset-top, 0px)) !important;
  left: 50%; transform: translateX(-50%);
  width: calc(100vw - 16px - env(safe-area-inset-left, 0px) - env(safe-area-inset-right, 0px)) !important;
  max-width: 374px;
  max-height: calc(100vh - 72px - env(safe-area-inset-top, 0px) - env(safe-area-inset-bottom, 0px)) !important;
  max-height: calc(100dvh - 72px - env(safe-area-inset-top, 0px) - env(safe-area-inset-bottom, 0px)) !important;
}
body.survival-mode #npc-dialogue.open { display: flex; }
#npc-dialogue h2 { flex: 0 0 auto; }
#npc-dialogue .dlg-body { flex: 0 1 auto; min-height: 0; overflow-y: auto; -webkit-overflow-scrolling: touch; }
#npc-dialogue .dlg-actions { flex: 0 0 auto; display: grid; grid-template-columns: 1fr; gap: 8px; margin-top: 10px; }
#npc-dialogue .dlg-actions button { margin: 0 !important; width: 100%; box-sizing: border-box; min-height: 50px; font-size: 18px; }
#npc-dialogue.dlg-many .dlg-actions { grid-template-columns: 1fr 1fr; }
#npc-dialogue.dlg-many .dlg-actions button:nth-child(-n+3) { grid-column: 1 / -1; }
#npc-dialogue.dlg-many .dlg-actions button:nth-child(n+4) { font-size: 16px; padding: 10px 8px; }
/* ---------------- F13: type scale ---------------- */
body.survival-mode #npc-dialogue h2 { font-size: 18px; line-height: 1.18; }
body.survival-mode #npc-dialogue p { font-size: 18px; line-height: 1.38; }
body.survival-mode #guide-text { font-size: 15px !important; line-height: 1.14 !important; white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
body.survival-mode #guide-meta { font-size: 12px !important; line-height: 1.12 !important; }
body.survival-mode #rsw-survival-hud .sh-objective {
  font-size: 15px !important; line-height: 1.14 !important; padding: 5px 8px !important;
}
body.survival-mode #rsw-survival-hud .sh-objective.sh-on {
  display: flex !important; flex-direction: column; align-items: flex-start;
  -webkit-line-clamp: unset !important; overflow: visible !important;
}
body.survival-mode #rsw-survival-hud .sh-objective .sh-step { font-size: 12px !important; line-height: 1.1 !important; }
body.survival-mode #rsw-survival-hud .sh-week-k { font-size: 12px !important; }
body.survival-mode #rsw-survival-hud .sh-goal, body.survival-mode #rsw-survival-hud .sh-raid {
  font-size: 15px !important; line-height: 1.15 !important;
}
/* ---------------- F13: top band budget (390x844 and 360x780) ------------- */
@media (max-width: 520px) {
  body.survival-mode #rsw-survival-hud .sh-week {
    top: calc(154px + env(safe-area-inset-top, 0px)) !important;
    left: calc(8px + env(safe-area-inset-left, 0px)) !important;
    right: auto !important;
    width: min(56vw, 218px, calc(100vw - 182px)) !important;
    min-height: 46px;
    padding: 5px 8px !important;
  }
  body.survival-mode #rsw-survival-hud .sh-goal, body.survival-mode #rsw-survival-hud .sh-raid {
    top: calc(204px + env(safe-area-inset-top, 0px)) !important;
    left: calc(8px + env(safe-area-inset-left, 0px)) !important;
    width: min(56vw, 218px, calc(100vw - 182px)) !important;
  }
  /* ---------------- F13: toast centred in the safe width, two lines max --- */
  body.survival-mode #toast {
    left: 50% !important; right: auto !important; transform: translateX(-50%) !important;
    text-align: center !important;
    max-width: min(84vw, 320px) !important;
    display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden;
  }
  body.survival-mode.opt-left #toast {
    left: auto !important; right: calc(8px + env(safe-area-inset-right, 0px)) !important;
    transform: none !important; text-align: right !important;
  }
  body.survival-mode #rsw-survival-hud .sh-toast {
    max-width: min(84vw, 320px) !important;
    text-align: center !important;
    display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden;
    overflow-wrap: break-word;
  }
  body.survival-mode #rsw-survival-hud .sh-toast.sh-on { display: -webkit-box; }
  /* F16: save-recovery and migration notices read in full (wide box, no clamp). */
  body.survival-mode #rsw-survival-hud .sh-toast.sh-toast-notice {
    width: min(84vw, 320px) !important;
    display: block !important;
    -webkit-line-clamp: unset !important; overflow: visible !important;
    overflow-wrap: break-word;
  }
  /* ---------------- F13: orb budget (5 orbs) + Cycle/Reload on the strip -- */
  body.rsw-touch.survival-mode #rsw-swing,
  body.rsw-touch.survival-mode #rsw-radio,
  body.rsw-touch.survival-mode #rsw-ollie,
  body.rsw-touch.survival-mode #rsw-walk { display: none !important; }
  body.rsw-touch.survival-mode #rsw-cycle,
  body.rsw-touch.survival-mode #rsw-reload {
    right: auto !important;
    left: auto !important;
    bottom: calc(168px + env(safe-area-inset-bottom, 0px)) !important;
    width: 46px !important; height: 46px !important; min-width: 46px !important;
    border-radius: 10px !important; font-size: 9px !important; padding: 0 !important;
  }
  body.rsw-touch.survival-mode #rsw-cycle { left: calc(106px + env(safe-area-inset-left, 0px)) !important; }
  body.rsw-touch.survival-mode #rsw-reload { left: calc(156px + env(safe-area-inset-left, 0px)) !important; }
  body.rsw-touch.survival-mode.opt-left #rsw-cycle { left: auto !important; right: calc(106px + env(safe-area-inset-right, 0px)) !important; }
  body.rsw-touch.survival-mode.opt-left #rsw-reload { left: auto !important; right: calc(156px + env(safe-area-inset-right, 0px)) !important; }
  body.rsw-touch.survival-mode #rsw-cycle.rsw-on { background: linear-gradient(170deg, #f3d9b8, #e0aa72) !important; }
}
/* ---------------- F13: Pause Radio button ---------------- */
#pause-radio-btn { width: 100%; }
/* F13 fix: the Claim / Move pill sat centred over the stick's right edge
   (195x74 at y 518 over the stick top 512). On portrait phones it now sits
   in the corner opposite the stick: right in the default layout (stick left),
   left in left-handed (stick right). Same bottom (252), so it stays clear of
   the prompt (bottom 340, y <= 504) and does not touch the stick. The width
   cap keeps the pill in its own column: the right-aligned box would otherwise
   shrink-to-fit wider and run back over the stick. */
@media (max-width: 520px) and (min-height: 700px) {
  body #bb-action { left: auto !important; right: calc(8px + env(safe-area-inset-right, 0px)) !important; transform: none !important; max-width: 196px !important; }
  body.opt-left #bb-action { right: auto !important; left: calc(8px + env(safe-area-inset-left, 0px)) !important; }
}
`;
}

// Default export for quick imports.
export default { PHONE_UI, SAFE_INSET, TYPE_SCALE, CARD_MAX_ACTIONS, ORBS_VISIBLE, ORBS_HIDDEN, MODAL_HIDE, layoutAudit, reachableTargets, topBandLayout, topBandAudit, controlLayout, controlAudit, cardPlan, phoneUiCss };

// Controller support (Xbox-first, standard Gamepad mapping).
//
// Pure logic, no DOM/game imports, so tests/js/gamepad_test.mjs can drive it
// with fake pads. web/game.js owns the wiring: it polls once per frame,
// merges padToInput() into the shared `input` object, fires edge actions
// (attack, cycle, pause, map, on-foot) and runs menu/dialogue navigation.
//
// Button map (standard mapping indices, Xbox names):
//   A ollie / menu confirm    B on-foot toggle / menu back
//   X use-interact            Y cycle weapon
//   LB build mode             RB cycle weapon
//   LT brake (held)           RT attack, or gas while driving (held)
//   View map                  Menu pause/resume
//   LS click wave             RS click photo mode
//   Left stick steer + gas/brake, right stick camera, D-pad move/menu nav.

export const PAD_BUTTONS = {
  a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7,
  view: 8, menu: 9, ls: 10, rs: 11,
  dUp: 12, dDown: 13, dLeft: 14, dRight: 15,
};
export const PAD_DEADZONE = 0.18;
export const PAD_TRIGGER = 0.25; // analog trigger counts as held past this

// Rescaled deadzone: 0 inside, then 0..1 across the remaining travel so
// small stick movements still steer gently instead of jumping.
export function deadzone(v, dz = PAD_DEADZONE) {
  const n = Number(v) || 0;
  const a = Math.abs(n);
  if (a <= dz) return 0;
  return Math.sign(n) * Math.min(1, (a - dz) / (1 - dz));
}

function buttonHeld(pad, idx) {
  const b = pad && pad.buttons && pad.buttons[idx];
  if (!b) return false;
  if (b.pressed) return true;
  // Triggers report analog value; some pads never set pressed until full pull.
  return (idx === PAD_BUTTONS.lt || idx === PAD_BUTTONS.rt)
    && (Number(b.value) || 0) > PAD_TRIGGER;
}

// Snapshot one pad against the previous snapshot for edge detection.
// pad may be null (nothing connected): returns a neutral snapshot.
export function readPad(pad, prev) {
  const axes = (pad && pad.axes) || [];
  const held = {};
  const pressed = {};
  const released = {};
  for (const [name, idx] of Object.entries(PAD_BUTTONS)) {
    held[name] = buttonHeld(pad, idx);
    const was = !!(prev && prev.held && prev.held[name]);
    pressed[name] = held[name] && !was;
    released[name] = !held[name] && was;
  }
  return {
    connected: !!pad,
    id: pad ? String(pad.id || '') : '',
    lx: deadzone(axes[0]), ly: deadzone(axes[1]),
    rx: deadzone(axes[2]), ry: deadzone(axes[3]),
    held, pressed, released,
  };
}

// Stateful poller: picks the first connected pad, keeps prev for edges.
// getPads is injectable for tests; defaults to navigator.getGamepads.
export function createPadTracker(getPads) {
  const source = getPads || (() => (
    typeof navigator !== 'undefined' && navigator.getGamepads
      ? navigator.getGamepads() : []));
  let prev = readPad(null, null);
  return {
    poll() {
      let pad = null;
      try {
        for (const p of source() || []) { if (p && p.connected !== false) { pad = p; break; } }
      } catch (e) { pad = null; }
      const snap = readPad(pad, prev);
      prev = snap;
      return snap;
    },
    get current() { return prev; },
  };
}

// Held-state fields merged into the shared game `input` object.
// driving: RT is gas instead of attack (attack is an edge action in game.js).
export function padToInput(snap, { driving = false } = {}) {
  const h = (snap && snap.held) || {};
  const lx = snap ? snap.lx : 0;
  const ly = snap ? snap.ly : 0;
  return {
    left: !!h.dLeft || lx < -0.35,
    right: !!h.dRight || lx > 0.35,
    gas: !!h.dUp || ly < -0.35 || (driving && !!h.rt),
    brake: !!h.dDown || ly > 0.35 || !!h.lt,
    ollie: !!h.a,
    use: !!h.x,
    steer: lx !== 0 ? lx : null,
    cameraX: snap ? snap.rx : 0,
    cameraY: snap ? snap.ry : 0,
  };
}

// Menu/dialogue focus navigation. items() returns the current focusable
// elements (buttons/sliders); the nav owns only the index and the visual
// 'pad-focus' class, so it works for title/pause/over/credits/dialogue.
export function navStep(current, count, dir) {
  if (count <= 0) return -1;
  if (current < 0 || current >= count) return dir < 0 ? count - 1 : 0;
  return ((current + dir) % count + count) % count;
}

export function createMenuNav(items) {
  let index = -1;
  function list() {
    try { return Array.from(items() || []); } catch (e) { return []; }
  }
  function paint(els) {
    els.forEach((el, i) => {
      if (el && el.classList) el.classList.toggle('pad-focus', i === index);
    });
    const el = els[index];
    if (el && el.focus) { try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); } }
    if (el && el.scrollIntoView) { try { el.scrollIntoView({ block: 'nearest' }); } catch (e) {} }
  }
  return {
    get index() { return index; },
    reset() {
      const els = list();
      index = els.length ? 0 : -1;
      paint(els);
      return index;
    },
    move(dir) {
      const els = list();
      index = navStep(index, els.length, dir);
      paint(els);
      return index;
    },
    current() {
      const els = list();
      return index >= 0 && index < els.length ? els[index] : null;
    },
    activate() {
      const el = this.current();
      if (!el) return false;
      if (el.tagName === 'INPUT' && el.type === 'range') return false; // adjusted, not clicked
      if (el.click) el.click();
      return true;
    },
    // Left/right on a focused slider; returns true if it consumed the step.
    adjust(dir) {
      const el = this.current();
      if (!el || el.tagName !== 'INPUT' || el.type !== 'range') return false;
      const step = Number(el.step) || 1;
      const min = Number(el.min || 0);
      const max = Number(el.max || 100);
      el.value = String(Math.max(min, Math.min(max, (Number(el.value) || 0) + dir * step * 5)));
      if (el.dispatchEvent && typeof Event !== 'undefined') {
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
      }
      return true;
    },
    clear() {
      index = -1;
      for (const el of list()) if (el && el.classList) el.classList.remove('pad-focus');
    },
  };
}

// Directional repeat for held D-pad/stick in menus: fire immediately, then
// after a delay repeat at a steady rate. nowMs is injected for tests.
export function createNavRepeater({ delayMs = 380, rateMs = 160 } = {}) {
  let dir = 0;
  let nextAt = 0;
  return {
    // Returns the direction to move this frame (0 = no move).
    update(wantDir, nowMs) {
      if (!wantDir) { dir = 0; return 0; }
      if (wantDir !== dir) { dir = wantDir; nextAt = nowMs + delayMs; return dir; }
      if (nowMs >= nextAt) { nextAt = nowMs + rateMs; return dir; }
      return 0;
    },
  };
}

// Load-screen gate: the opaque load screen sits over the already-open title
// menu, so pad input must not reach menu navigation until it is dismissed
// (or absent). While gated, an A/X press routes to loadScreen.dismiss()
// (tap-to-start when ready, retry/reload when failed, no-op while loading)
// and every other press is swallowed. Returns 'dismiss' | 'block' | null
// (null = not gated, normal pad handling).
export function padLoadGate(loadState, pressed) {
  if (loadState === 'dismissed' || loadState === 'absent') return null;
  return pressed && (pressed.a || pressed.x) ? 'dismiss' : 'block';
}

// Held-input gate across modal transitions (dialogue / pause / map /
// build / title / over). A button or stick held while a modal is up must
// not fall through to gameplay when the modal closes: X confirming a
// dialogue choice otherwise re-fires Use (reopening the talk, sleeping,
// swinging) and A confirming Resume/Begin charges an ollie. Fields held
// while blocked stay suppressed until released and pressed again; the
// blocked frame itself reports them released, which also clears any
// gas/steer latched from before the modal opened (riding up to an NPC
// with the stick held must not drive away behind the dialogue).
export const PAD_HELD_FIELDS = ['left', 'right', 'gas', 'brake', 'ollie', 'use'];
export function createHeldGate() {
  const suppressed = new Set();
  let steerSuppressed = false;
  return {
    update(now, blocked) {
      const out = { ...now };
      if (blocked) {
        for (const k of PAD_HELD_FIELDS) if (now[k]) suppressed.add(k);
        if (now.steer !== null && now.steer !== undefined) steerSuppressed = true;
      }
      for (const k of PAD_HELD_FIELDS) {
        if (!now[k]) suppressed.delete(k);
        else if (suppressed.has(k)) out[k] = false;
      }
      if (now.steer === null || now.steer === undefined) steerSuppressed = false;
      else if (steerSuppressed) out.steer = null;
      return out;
    },
    reset() { suppressed.clear(); steerSuppressed = false; },
  };
}

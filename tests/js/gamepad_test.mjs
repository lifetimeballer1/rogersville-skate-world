// Controller support: standard-mapping snapshot/edges, deadzone, held-input
// merge fields, menu/dialogue navigation, slider adjust, nav repeat.
// Run by tests/test_gamepad.py (pytest).
import assert from 'node:assert/strict';
import {
  PAD_BUTTONS, deadzone, readPad, createPadTracker, padToInput,
  navStep, createMenuNav, createNavRepeater, padLoadGate, createHeldGate,
} from '../../web/gamepad.js';
import { readFileSync } from 'node:fs';

let checks = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); checks++; };
const eq = (a, b, msg) => { assert.equal(a, b, msg); checks++; };

function fakePad({ axes = [0, 0, 0, 0], down = [], values = {} } = {}) {
  const buttons = Array.from({ length: 17 }, (_, i) => ({
    pressed: down.includes(i), value: values[i] ?? (down.includes(i) ? 1 : 0),
  }));
  return { id: 'Xbox Wireless Controller', connected: true, axes, buttons };
}

// Deadzone: silent inside, rescaled outside, clamped.
eq(deadzone(0), 0); eq(deadzone(0.17), 0); eq(deadzone(-0.18), 0);
ok(deadzone(0.5) > 0.3 && deadzone(0.5) < 0.45, 'rescaled mid travel');
eq(deadzone(1), 1); eq(deadzone(-2), -1); eq(deadzone(undefined), 0);

// Snapshot + edges.
let prev = readPad(null, null);
eq(prev.connected, false); eq(prev.held.a, false);
let snap = readPad(fakePad({ down: [PAD_BUTTONS.a, PAD_BUTTONS.menu] }), prev);
eq(snap.connected, true); eq(snap.held.a, true); eq(snap.pressed.a, true);
eq(snap.pressed.menu, true); eq(snap.pressed.b, false);
prev = snap;
snap = readPad(fakePad({ down: [PAD_BUTTONS.a] }), prev);
eq(snap.pressed.a, false, 'held is not re-pressed');
eq(snap.released.menu, true, 'release edge');
snap = readPad(null, snap);
eq(snap.released.a, true, 'disconnect releases');

// Analog triggers count past threshold even without pressed flag.
snap = readPad(fakePad({ values: { [PAD_BUTTONS.rt]: 0.6, [PAD_BUTTONS.lt]: 0.1 } }), null);
eq(snap.held.rt, true); eq(snap.held.lt, false);

// Tracker picks first connected pad, survives empty/throwing sources.
let pads = [null, fakePad({ down: [PAD_BUTTONS.x] })];
const tracker = createPadTracker(() => pads);
eq(tracker.poll().pressed.x, true);
eq(tracker.poll().pressed.x, false, 'edge only once');
pads = [];
eq(tracker.poll().connected, false);
eq(createPadTracker(() => { throw new Error('nope'); }).poll().connected, false);

// Held input mapping: sticks, d-pad, A/X, triggers, driving RT=gas.
snap = readPad(fakePad({ axes: [0.8, -0.9, 0.5, -0.5], down: [PAD_BUTTONS.a] }), null);
let input = padToInput(snap);
eq(input.right, true); eq(input.gas, true); eq(input.ollie, true);
ok(input.steer > 0.7, 'analog steer'); ok(input.cameraX > 0.3, 'right stick camera');
snap = readPad(fakePad({ axes: [-0.9, 0.9], down: [PAD_BUTTONS.lt, PAD_BUTTONS.x] }), null);
input = padToInput(snap);
eq(input.left, true); eq(input.brake, true); eq(input.use, true);
snap = readPad(fakePad({ down: [PAD_BUTTONS.rt] }), null);
eq(padToInput(snap).gas, false, 'RT is attack on foot/board');
eq(padToInput(snap, { driving: true }).gas, true, 'RT is gas driving');
snap = readPad(fakePad({ down: [PAD_BUTTONS.dUp, PAD_BUTTONS.dLeft] }), null);
input = padToInput(snap);
eq(input.gas, true); eq(input.left, true); eq(input.steer, null, 'd-pad leaves steer null');
input = padToInput(readPad(null, null));
eq(input.gas, false); eq(input.steer, null);

// Menu nav: wrap, focus class, activate, slider adjust.
eq(navStep(-1, 3, 1), 0); eq(navStep(-1, 3, -1), 2);
eq(navStep(2, 3, 1), 0); eq(navStep(0, 3, -1), 2); eq(navStep(0, 0, 1), -1);
function fakeEl(tag = 'BUTTON', type = '') {
  const classes = new Set();
  return {
    tagName: tag, type, value: '50', min: '0', max: '100', step: '1',
    clicks: 0, focused: false,
    classList: {
      toggle: (c, on) => (on ? classes.add(c) : classes.delete(c)),
      remove: c => classes.delete(c), contains: c => classes.has(c),
    },
    focus() { this.focused = true; },
    click() { this.clicks++; },
  };
}
const els = [fakeEl(), fakeEl(), fakeEl('INPUT', 'range')];
const nav = createMenuNav(() => els);
eq(nav.reset(), 0); ok(els[0].classList.contains('pad-focus'), 'first focused');
eq(nav.move(1), 1); ok(els[1].focused, 'focus follows');
eq(nav.move(1), 2);
eq(nav.activate(), false, 'slider not clicked');
eq(nav.adjust(1), true); eq(els[2].value, '55', 'slider steps');
eq(nav.adjust(-1), true); eq(els[2].value, '50');
eq(nav.move(1), 0, 'wraps to top');
eq(nav.activate(), true); eq(els[0].clicks, 1);
nav.clear(); ok(!els[0].classList.contains('pad-focus'), 'clear removes paint');
eq(createMenuNav(() => []).move(1), -1, 'empty menu safe');

// Nav repeater: immediate, delay, steady repeat, direction change.
const rep = createNavRepeater({ delayMs: 380, rateMs: 160 });
eq(rep.update(1, 0), 1); eq(rep.update(1, 100), 0); eq(rep.update(1, 380), 1);
eq(rep.update(1, 500), 0); eq(rep.update(1, 540), 1);
eq(rep.update(-1, 600), -1, 'direction change fires now');
eq(rep.update(0, 700), 0); eq(rep.update(-1, 800), -1);

// Load-screen gate: A/X at "Tap to start" dismisses the opaque load
// screen instead of activating Begin · Survival invisibly beneath it;
// every other press is swallowed while gated; after dismissal A reaches
// the menu again. Simulates pollGamepad's order (gate, then menu nav)
// with a fake load screen and the real menu nav over a Begin button.
{
  const begin = fakeEl();
  const menuNav = createMenuNav(() => [begin]);
  menuNav.reset();
  const fakeLoad = state => ({
    state, dismissals: 0,
    dismiss() { // mirrors load_screen.js: only ready/failed act
      this.dismissals++;
      if (this.state === 'ready') { this.state = 'dismissed'; return true; }
      return this.state === 'failed';
    },
  });
  const poll = (load, pressed) => {
    const gate = padLoadGate(load.state, pressed);
    if (gate) { if (gate === 'dismiss') load.dismiss(); return gate; }
    if (pressed.a || pressed.x) menuNav.activate();
    return null;
  };
  let load = fakeLoad('ready');
  eq(poll(load, { a: true }), 'dismiss', 'A at tap-to-start routes to dismiss');
  eq(load.state, 'dismissed'); eq(begin.clicks, 0, 'Begin not activated behind load screen');
  eq(poll(load, { a: true }), null, 'A after dismissal reaches menu');
  eq(begin.clicks, 1, 'A after dismissal activates Begin');
  load = fakeLoad('ready');
  eq(poll(load, { x: true }), 'dismiss', 'X at tap-to-start routes to dismiss');
  eq(begin.clicks, 1, 'X behind load screen does not activate Begin');
  load = fakeLoad('loading');
  eq(poll(load, { a: true }), 'dismiss', 'A while loading routes to dismiss (no-op there)');
  eq(load.state, 'loading', 'loading dismiss is a no-op');
  eq(begin.clicks, 1, 'A while loading does not activate Begin');
  for (const p of [{ b: true }, { menu: true }, { dDown: true }, {}]) {
    eq(poll(load, p), 'block', 'non-confirm press swallowed while gated');
  }
  eq(load.dismissals, 1, 'blocked presses never dismiss');
  load = fakeLoad('failed');
  eq(poll(load, { a: true }), 'dismiss', 'A on failed screen routes to dismiss (retry)');
  eq(padLoadGate('absent', { a: true }), null, 'absent load screen never gates');
  eq(padLoadGate('dismissed', { x: true }), null, 'dismissed load screen never gates');
  // Holding A through dismissal: the edge is consumed by the gate, so the
  // still-held button cannot fall through to Begin on the next frame.
  load = fakeLoad('ready');
  let s = readPad(fakePad({ down: [PAD_BUTTONS.a] }), null);
  eq(poll(load, s.pressed), 'dismiss');
  s = readPad(fakePad({ down: [PAD_BUTTONS.a] }), s);
  eq(s.pressed.a, false, 'held A is not a fresh press');
  eq(poll(load, s.pressed), null);
  eq(begin.clicks, 1, 'held A through dismissal does not activate Begin');
  s = readPad(fakePad({}), s);
  s = readPad(fakePad({ down: [PAD_BUTTONS.a] }), s);
  poll(load, s.pressed);
  eq(begin.clicks, 2, 'fresh A press after dismissal activates Begin');
}


// Held gate across modal transitions: a button/stick held while dialogue,
// pause, map or build is up must not fall through to gameplay on close.
{
  const gate = createHeldGate();
  const held = (over = {}) => ({ left: false, right: false, gas: false, brake: false,
    ollie: false, use: false, steer: null, cameraX: 0, cameraY: 0, ...over });
  // X confirms a dialogue choice (blocked), dialogue closes while X is
  // still held: Use must stay off (no reopen/sleep/swing) until re-press.
  eq(gate.update(held({ use: true }), true).use, false, 'X in dialogue is not Use');
  eq(gate.update(held({ use: true }), false).use, false, 'held X after dialogue close does not re-fire Use');
  eq(gate.update(held(), false).use, false, 'X released');
  eq(gate.update(held({ use: true }), false).use, true, 'fresh X press uses again');
  // A confirms Resume/Begin: no ollie charge from the held confirm.
  gate.reset();
  eq(gate.update(held({ ollie: true }), true).ollie, false);
  eq(gate.update(held({ ollie: true }), false).ollie, false, 'held A after Resume/Begin does not charge ollie');
  // Gas/steer latched on the way into dialogue/map: blocked frame reports
  // them released so the merge clears input, and they stay off on close.
  gate.reset();
  eq(gate.update(held({ gas: true, steer: 0.8 }), false).gas, true, 'gas in play');
  const inDlg = gate.update(held({ gas: true, steer: 0.8 }), true);
  eq(inDlg.gas, false, 'gas cleared behind dialogue'); eq(inDlg.steer, null, 'steer cleared behind dialogue');
  const after = gate.update(held({ gas: true, steer: 0.8 }), false);
  eq(after.gas, false, 'held stick does not drive off on dialogue close');
  eq(after.steer, null, 'held stick does not steer on dialogue close');
  gate.update(held(), false);
  eq(gate.update(held({ gas: true, steer: 0.8 }), false).gas, true, 'fresh stick input drives again');
  // Unblocked held input passes through untouched; reset forgets suppression.
  gate.reset();
  eq(gate.update(held({ brake: true, left: true }), false).brake, true);
  gate.update(held({ brake: true }), true);
  gate.reset();
  eq(gate.update(held({ brake: true }), false).brake, true, 'reset clears suppression (disconnect)');
}

// Wiring in game.js: poll in frame, menu/dialogue nav, actions, map/pause.
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
for (const needle of [
  "from './gamepad.js'", 'pollGamepad(dt);', 'padMenuContainer',
  "'npc-dialogue'", 'padMenuNav.activate()', 'pressUse()',
  'p.menu', 'p.view', 'p.rt', 'camLook.yaw -= now.cameraX',
  'gamepadconnected', 'gamepaddisconnected', 'pad-focus',
  'padLoadGate(loadScreen.state, snap.pressed)', 'loadScreen.dismiss()',
  'createHeldGate', 'padHeldGate.update', "'bb-panel'", "'bb-action'",
  'npcDialogueOpen = false;', 
]) ok(game.includes(needle), 'game.js wires ' + needle);
// Gate runs before menu navigation inside pollGamepad.
ok(game.indexOf('padLoadGate(loadScreen.state') < game.indexOf('padMenuNav.activate()'),
  'load-screen gate precedes menu activation');
// Title controls line documents the pad alongside phone/keys.
const index = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
ok(index.includes('Pad: A ollie, B on foot, X use, Menu pause'),
  'title controls line lists pad buttons');

console.log(`gamepad: ${checks} checks passed`);

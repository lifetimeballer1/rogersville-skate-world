// Controller support: standard-mapping snapshot/edges, deadzone, held-input
// merge fields, menu/dialogue navigation, slider adjust, nav repeat.
// Run by tests/test_gamepad.py (pytest).
import assert from 'node:assert/strict';
import {
  PAD_BUTTONS, deadzone, readPad, createPadTracker, padToInput,
  navStep, createMenuNav, createNavRepeater,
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

// Wiring in game.js: poll in frame, menu/dialogue nav, actions, map/pause.
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
for (const needle of [
  "from './gamepad.js'", 'pollGamepad(dt);', 'padMenuContainer',
  "'npc-dialogue'", 'padMenuNav.activate()', 'pressUse()',
  'p.menu', 'p.view', 'p.rt', 'camLook.yaw -= now.cameraX',
  'gamepadconnected', 'gamepaddisconnected', 'pad-focus',
]) ok(game.includes(needle), 'game.js wires ' + needle);

console.log(`gamepad: ${checks} checks passed`);

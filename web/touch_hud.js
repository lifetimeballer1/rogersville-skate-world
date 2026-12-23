// Phone touch HUD for Rogersville Skate World.
//
// Replaces the six-button bottom bar with what a thumb actually wants: an
// analog stick under the left thumb, two big action buttons under the right,
// and nothing else on screen that is not needed right now.
//
// What stays visible while riding:
//   • the stick, with a speed ring drawn around its base (no separate dial)
//   • Go and Ollie
//   • one compact score/time pill, top right
//   • pause, the minimap, and the momentary combo/toast/spot lines
// What steps out of the way until it is wanted:
//   • the control hint line, the credit line, the photo/time/build buttons
//     (dimmed to a whisper until touched), and the whole old button bar
//
// The module only ever writes the game's own `input` object, so gameplay code
// is untouched: steer is the new analog value, and left/right stay live for
// the keyboard. Everything is pointer-driven with per-control capture, so both
// thumbs and any extra finger work at once.
//
// API:
//   const hud = createTouchHud({ input, status });
//     input  — the game's input object ({ left, right, gas, brake, ollie, use })
//     status — optional () => ({ speed, mph, name }) for the speed ring
//   hud.setEnabled(false)   // put the old bar back
//   hud.dispose()

const STICK_SIZE = 132;      // px, the base disc
const STICK_RADIUS = 44;     // px, how far the knob travels
const DEADZONE = 0.20;       // fraction of STICK_RADIUS before a direction counts
const BRAKE_AT = 0.45;       // push-down fraction that engages the brake
const GAS_AT = 0.55;         // push-up fraction that engages the throttle

const SPEED_RING_R = 62;     // px, just outside the base disc
const SPEED_RING_C = 2 * Math.PI * SPEED_RING_R;
const SPEED_MAX_MPH = 40;    // full ring

const STYLE = `
/* ---------------------------------------------------------------- frame -- */
/* The stick and buttons own the bottom of the screen now; the old bar steps
   aside. It is hidden rather than removed so every handler keeps working and
   setEnabled(false) can bring it straight back. */
body.rsw-touch #pad { display: none !important; }
/* The game's hint line lists keyboard keys and is rewritten by the game, so
   on the joystick layout it steps aside rather than showing desktop keys. */
body.rsw-touch #hint { display: none !important; }

/* Credit sits under the pause menu instead of permanently on the glass. */
body.rsw-touch #credit {
  bottom: calc(6px + env(safe-area-inset-bottom, 0px)); opacity: .30;
  font-size: 9.5px;
}
body.rsw-touch:not(:has(.overlay.open)) #credit { display: none; }

/* ------------------------------------------------------------ score pill -- */
/* One glass pill in the top-right: score, then the clock, then speed. */
body.rsw-touch #hud {
  top: calc(10px + env(safe-area-inset-top, 0px));
  left: auto; right: calc(66px + env(safe-area-inset-right, 0px));
  gap: 0; align-items: flex-start;
}
body.rsw-touch #hud-left, body.rsw-touch #hud-right {
  background: linear-gradient(180deg, rgba(22,27,29,.80), rgba(8,12,15,.74));
  border: 1px solid rgba(255,255,255,.16);
  border-radius: 13px;
  padding: 6px 11px 7px;
  min-width: 0;
  -webkit-backdrop-filter: blur(9px) saturate(.95);
  backdrop-filter: blur(9px) saturate(.95);
}
/* The score pill carries the time under the score, so the left block only
   needs to speak when something is wrong (an error message or a retry). */
body.rsw-touch #hud-left {
  order: 2; margin-left: 6px;
  display: none;
}
body.rsw-touch #hud-left.rsw-urgent { display: block; }
body.rsw-touch #hud-right { order: 1; min-width: 84px; }
body.rsw-touch #hud-score { font-size: 25px; line-height: 1; }
body.rsw-touch #hud-time {
  margin-top: 2px; font-size: 11px; letter-spacing: .07em;
  color: #b9c4c9; font-variant-numeric: tabular-nums;
}
body.rsw-touch #hud-veh { font-size: 11px; line-height: 1.25; letter-spacing: .03em; }
body.rsw-touch #hud-speed { font-size: 10.5px; line-height: 1.2; color: #a8b6bd; }

/* Combo and guidance ride under the pill, aligned to it. */
body.rsw-touch #hud-combo {
  top: calc(74px + env(safe-area-inset-top, 0px));
  right: calc(66px + env(safe-area-inset-right, 0px));
  font-size: 16px; padding: 4px 10px; border-radius: 10px;
  background: linear-gradient(180deg, rgba(22,27,29,.82), rgba(8,12,15,.76));
  border: 1px solid rgba(255,190,70,.38);
  text-shadow: none;
}
body.rsw-touch #hud-combo.low {
  border-color: rgba(255,138,114,.55);
}
body.rsw-touch #spot-hint {
  top: calc(108px + env(safe-area-inset-top, 0px));
  right: calc(66px + env(safe-area-inset-right, 0px));
  left: auto; transform: none; max-width: min(58vw, 300px);
  font-size: 11px;
}
body.rsw-touch #toast {
  top: calc(18% + env(safe-area-inset-top, 0px));
  padding: 7px 12px; border-radius: 12px;
  background: rgba(10,14,18,.72);
  border: 1px solid rgba(255,255,255,.14);
  text-shadow: none;
  font-size: 16px;
}

/* ------------------------------------------------------------- minimap --- */
/* Smaller and calmer: it is a frame of reference, not a destination. */
body.rsw-touch #minimap {
  width: 96px !important; height: 96px !important;
  right: calc(12px + env(safe-area-inset-right, 0px)) !important;
  bottom: auto !important;
  top: calc(148px + env(safe-area-inset-top, 0px)) !important;
  border-radius: 12px !important;
  border-color: rgba(255,255,255,.16) !important;
  opacity: .62;
  transition: opacity .3s ease;
}
body.rsw-touch.rsw-touching #minimap { opacity: .92; }

/* --------------------------------------------------- corner button rail --- */
/* Photo / time of day / build stay reachable but stop competing for the eye. */
body.rsw-touch #photo-btn, body.rsw-touch #tod-btn, body.rsw-touch #build-btn {
  opacity: .40; transform: scale(.9);
  transition: opacity .22s ease, transform .22s ease;
}
body.rsw-touch #photo-btn:active, body.rsw-touch #tod-btn:active,
body.rsw-touch #build-btn:active,
body.rsw-touch #photo-btn.rsw-hot, body.rsw-touch #tod-btn.rsw-hot,
body.rsw-touch #build-btn.rsw-hot {
  opacity: 1; transform: scale(1);
}

/* -------------------------------------------------------------- survival -- */
/* Survival's Use button moves to the right thumb, above the action stack. */
body.rsw-touch.survival-mode #use-btn {
  right: calc(14px + env(safe-area-inset-right, 0px));
  bottom: calc(196px + env(safe-area-inset-bottom, 0px));
  width: 84px; height: 48px;
}

/* --------------------------------------------------------------- stage --- */
#rsw-touch {
  position: fixed; inset: 0; z-index: 6;
  pointer-events: none;
  font-family: -apple-system, system-ui, sans-serif;
  -webkit-user-select: none; user-select: none;
  -webkit-tap-highlight-color: transparent;
}
#rsw-touch .c-control { pointer-events: auto; touch-action: none; }

/* Overlays, photo mode and the title own the screen: the stick gets out. */
body:has(.overlay.open) #rsw-touch,
body.photo-mode #rsw-touch,
body.build-mode #rsw-touch,
body.npc-talking #rsw-touch { display: none !important; }

/* ----------------------------------------------------------------- stick -- */
#rsw-stick {
  position: absolute;
  left: calc(16px + env(safe-area-inset-left, 0px));
  bottom: calc(22px + env(safe-area-inset-bottom, 0px));
  width: ${STICK_SIZE}px; height: ${STICK_SIZE}px;
  border-radius: 50%;
  background:
    radial-gradient(circle at 50% 42%, rgba(30,36,38,.52), rgba(8,12,15,.44) 72%);
  border: 1px solid rgba(255,255,255,.14);
  box-shadow: 0 6px 22px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.06);
  -webkit-backdrop-filter: blur(7px);
  backdrop-filter: blur(7px);
  transition: border-color .16s ease, background .16s ease;
}
#rsw-stick.rsw-live { border-color: rgba(255,190,70,.42); }

/* The speed ring is the speedometer. It lives around the stick so it costs no
   screen space at all. */
#rsw-stick svg {
  position: absolute; left: 50%; top: 50%;
  width: ${(SPEED_RING_R + 10) * 2}px; height: ${(SPEED_RING_R + 10) * 2}px;
  transform: translate(-50%, -50%) rotate(-90deg);
  overflow: visible; pointer-events: none;
}
#rsw-stick .sw-track { stroke: rgba(255,255,255,.10); }
#rsw-stick .sw-fill {
  stroke: #ffbe46; stroke-linecap: round;
  filter: drop-shadow(0 0 4px rgba(255,190,70,.5));
  transition: stroke .2s ease;
}
#rsw-stick.rsw-fast .sw-fill { stroke: #ff9d4d; }
#rsw-stick.rsw-brake .sw-fill { stroke: #ff8a72; }

/* The knob. */
#rsw-knob {
  position: absolute; left: 50%; top: 50%;
  width: 62px; height: 62px; margin: -31px 0 0 -31px;
  border-radius: 50%;
  background:
    radial-gradient(circle at 50% 34%, rgba(255,255,255,.16), transparent 58%),
    linear-gradient(180deg, rgba(38,45,48,.92), rgba(12,17,20,.94));
  border: 1px solid rgba(255,255,255,.24);
  box-shadow: 0 4px 14px rgba(0,0,0,.36), inset 0 1px 0 rgba(255,255,255,.12);
  will-change: transform;
}
/* A small amber pip on the knob marks the grip point. */
#rsw-knob::after {
  content: "";
  position: absolute; left: 50%; top: 9px;
  width: 5px; height: 5px; margin-left: -2.5px;
  border-radius: 50%; background: rgba(255,190,70,.75);
  transition: background .16s ease, box-shadow .16s ease;
}
#rsw-stick.rsw-live #rsw-knob::after {
  background: #ffbe46; box-shadow: 0 0 8px rgba(255,190,70,.9);
}

/* ------------------------------------------------------------ the buttons -- */
#rsw-actions {
  position: absolute;
  right: calc(14px + env(safe-area-inset-right, 0px));
  bottom: calc(22px + env(safe-area-inset-bottom, 0px));
  display: flex; flex-direction: column; align-items: flex-end;
  gap: 10px;
}
.rsw-orb {
  width: 76px; height: 76px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 800; letter-spacing: .05em;
  color: #f4ecdd; text-transform: uppercase;
  background:
    radial-gradient(circle at 50% 32%, rgba(255,255,255,.10), transparent 60%),
    linear-gradient(180deg, rgba(34,41,44,.80), rgba(9,13,16,.78));
  border: 1px solid rgba(255,255,255,.22);
  box-shadow: 0 6px 18px rgba(0,0,0,.30), inset 0 1px 0 rgba(255,255,255,.09);
  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
  transition: transform .09s ease, background .09s ease, border-color .09s ease;
}
/* Go is the primary thumb target: it carries the accent. */
.rsw-orb.rsw-primary {
  background:
    radial-gradient(circle at 50% 32%, rgba(255,255,255,.22), transparent 60%),
    linear-gradient(180deg, #ffd36e, #ffb13b);
  border-color: #ffe19a; color: #241a0c;
  box-shadow: 0 7px 20px rgba(255,160,40,.24), inset 0 1px 0 rgba(255,255,255,.5);
}
.rsw-orb.rsw-held { transform: scale(.94); }
.rsw-orb.rsw-primary.rsw-held { background: linear-gradient(180deg, #ffe08c, #ffbe46); }
.rsw-orb:not(.rsw-primary).rsw-held {
  background: linear-gradient(180deg, rgba(255,190,70,.88), rgba(255,157,77,.88));
  border-color: #ffe19a; color: #241a0c;
}
/* Slice actions sit in a compact rail above the two ride orbs. */
#rsw-slice {
  display: flex; flex-wrap: wrap; justify-content: flex-end;
  gap: 8px; max-width: 196px;
}
.rsw-orb.rsw-slice {
  width: 52px; height: 52px;
  font-size: 10px; letter-spacing: .04em;
  text-transform: none;
}
body:not(.survival-mode) #rsw-slice { display: none; }
body.rsw-touch.survival-mode #use-btn { display: none !important; }
body.rsw-touch.survival-mode #rsw-slice { display: block; position: static; width: 0; height: 0; max-width: none; }
body.rsw-touch.survival-mode #rsw-use { right: calc(14px + env(safe-area-inset-right, 0px)); bottom: calc(138px + env(safe-area-inset-bottom, 0px)); width: 48px; height: 48px; font-size: 10px; }
body.rsw-touch.survival-mode #rsw-swing { right: calc(70px + env(safe-area-inset-right, 0px)); bottom: calc(138px + env(safe-area-inset-bottom, 0px)); width: 48px; height: 48px; font-size: 10px; }
body.rsw-touch.survival-mode #rsw-dodge { right: calc(126px + env(safe-area-inset-right, 0px)); bottom: calc(82px + env(safe-area-inset-bottom, 0px)); width: 46px; height: 46px; font-size: 10px; }
body.rsw-touch.survival-mode #rsw-crouch { right: calc(14px + env(safe-area-inset-right, 0px)); bottom: calc(194px + env(safe-area-inset-bottom, 0px)); width: 46px; height: 46px; font-size: 10px; }
body.rsw-touch.survival-mode #rsw-radio { right: calc(70px + env(safe-area-inset-right, 0px)); bottom: calc(194px + env(safe-area-inset-bottom, 0px)); width: 46px; height: 46px; font-size: 10px; }
body.rsw-touch.survival-mode #rsw-cycle { right: calc(126px + env(safe-area-inset-right, 0px)); bottom: calc(138px + env(safe-area-inset-bottom, 0px)); width: 44px; height: 44px; font-size: 10px; }
/* F4a: Reload is reachable on touch. It sits in the free rail slot and shows
   only while a gun is held (touch_hud.js sets display in tick()). */
body.rsw-touch.survival-mode #rsw-reload { right: calc(126px + env(safe-area-inset-right, 0px)); bottom: calc(194px + env(safe-area-inset-bottom, 0px)); width: 44px; height: 44px; font-size: 10px; }
body.rsw-touch.survival-mode #rsw-reload.rsw-empty { border-color: #B35C3E; box-shadow: 0 0 0 2px rgba(179, 92, 62, .45); }
body.rsw-touch.survival-mode #rsw-attack-btn { display: none !important; }

/* Walk is the small mode switch above the two action orbs; it lights when
   the rider is on foot. */
.rsw-orb.rsw-small {
  width: 54px; height: 54px;
  font-size: 10px; letter-spacing: .06em;
  opacity: .88;
}
.rsw-orb.rsw-on {
  border-color: #ffe19a; color: #ffe19a;
  background:
    radial-gradient(circle at 50% 32%, rgba(255,255,255,.14), transparent 60%),
    linear-gradient(180deg, rgba(255,190,70,.30), rgba(255,157,77,.22));
}

/* Reduced motion: no scale, no glow drift. */
@media (prefers-reduced-motion: reduce) {
  #rsw-touch * { transition: none !important; }
}

/* Short screens: shrink the whole rig so it never crowds the road. */
@media (max-height: 560px) {
  #rsw-stick { width: 108px; height: 108px; }
  #rsw-knob { width: 52px; height: 52px; margin: -26px 0 0 -26px; }
  .rsw-orb { width: 62px; height: 62px; font-size: 12px; }
  #rsw-stick svg { width: 124px; height: 124px; }
}
@media (max-width: 360px) {
  .rsw-orb { width: 68px; height: 68px; font-size: 12px; }
  #rsw-stick { width: 118px; height: 118px; }
}
`;

// F12: haptics off means no navigator.vibrate call at all. The game owns the
// option through window.__rswHaptic (options panel) so one switch covers all.
function rswVibrate(ms) {
  try {
    if (typeof window.__rswHaptic === 'function' && !window.__rswHaptic()) return false;
    if (window.__rswHaptic === undefined) return false;
    if (navigator && typeof navigator.vibrate === 'function') return navigator.vibrate(ms) !== false;
  } catch (e) { /* no vibration on this device */ }
  return false;
}

function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

// Rescale past the deadzone so the first degree of travel is still gentle but
// the full range is usable, rather than losing the deadzone's worth of input.
function afterDeadzone(v) {
  const a = Math.abs(v);
  if (a <= DEADZONE) return 0;
  const scaled = (a - DEADZONE) / (1 - DEADZONE);
  return Math.sign(v) * clamp(scaled, 0, 1);
}

export function createTouchHud({ input, status } = {}) {
  if (!input) throw new Error('createTouchHud needs the game input object');
  if (document.getElementById('rsw-touch')) return null; // already mounted
  // Fine-pointer desktops keep the keyboard bar; mounting here paints phone
  // orbs over the survival HEALTH panel and clips them off the right edge.
  if (window.matchMedia && !window.matchMedia('(pointer: coarse)').matches) return null;

  const style = document.createElement('style');
  style.id = 'rsw-touch-style';
  style.textContent = STYLE;
  document.head.appendChild(style);

  const stage = document.createElement('div');
  stage.id = 'rsw-touch';
  stage.innerHTML = `
    <div id="rsw-stick" class="c-control" role="application"
         aria-label="Steering stick. Left and right steer, push down to brake or hold a manual, push up to push off.">
      <svg viewBox="0 0 ${(SPEED_RING_R + 10) * 2} ${(SPEED_RING_R + 10) * 2}" aria-hidden="true">
        <circle class="sw-track" cx="${SPEED_RING_R + 10}" cy="${SPEED_RING_R + 10}"
                r="${SPEED_RING_R}" fill="none" stroke-width="3"></circle>
        <circle class="sw-fill" cx="${SPEED_RING_R + 10}" cy="${SPEED_RING_R + 10}"
                r="${SPEED_RING_R}" fill="none" stroke-width="3"
                stroke-dasharray="${SPEED_RING_C.toFixed(2)}"
                stroke-dashoffset="${SPEED_RING_C.toFixed(2)}"></circle>
      </svg>
      <div id="rsw-knob"></div>
    </div>
    <div id="rsw-actions">
      <div id="rsw-slice">
        <button id="rsw-radio" class="rsw-orb rsw-slice c-control" aria-label="Radio and letter — read Ruth's letter and replay the last radio call">Radio</button>
        <button id="rsw-use" class="rsw-orb rsw-slice c-control" aria-label="Use or interact">Use</button>
        <button id="rsw-crouch" class="rsw-orb rsw-slice c-control" aria-label="Crouch and sneak">Sneak</button>
        <button id="rsw-dodge" class="rsw-orb rsw-slice c-control" aria-label="Dodge">Dodge</button>
        <button id="rsw-swing" class="rsw-orb rsw-slice c-control" aria-label="Swing">Swing</button>
        <button id="rsw-cycle" class="rsw-orb rsw-slice c-control" aria-label="Cycle weapon">Cycle</button>
        <button id="rsw-reload" class="rsw-orb rsw-slice c-control" aria-label="Reload firearm">Reload</button>
      </div>
      <button id="rsw-walk" class="rsw-orb rsw-small c-control" aria-label="Walk on foot" aria-pressed="false"><svg viewBox="0 0 24 24" fill="none" stroke="#2e2419" stroke-width="2.2" stroke-linecap="round"><circle cx="15" cy="4" r="2" fill="#2e2419"/><path d="M13 8l-3 5 3 3 1 5M10 13l-4 2M13 16l4 2 1 4M13 8l4 3 3 1"/></svg></button>
      <button id="rsw-ollie" class="rsw-orb c-control" aria-label="Ollie"><svg viewBox="0 0 24 24" fill="none" stroke="#2e2419" stroke-width="2.2" stroke-linecap="round"><path d="M12 19V6M6 11l6-6 6 6"/><path d="M4 21h16" stroke="#b5502a"/></svg></button>
      <button id="rsw-go" class="rsw-orb rsw-primary c-control" aria-label="Push off"><svg viewBox="0 0 24 24" fill="none" stroke="#2e2419" stroke-width="1.8" stroke-linecap="round"><path d="M2 13c1 2 4 3 8 3h7c3 0 5-1 5-3-4 1-8 1-12 0-3-1-6-1-8 0z" fill="#b5502a"/><circle cx="7" cy="19" r="2" fill="#f4ead3"/><circle cx="17" cy="19" r="2" fill="#f4ead3"/><path d="M7 16v1M17 16v1"/></svg></button>
    </div>
  `;
  document.body.appendChild(stage);

  const stickEl = stage.querySelector('#rsw-stick');
  const knobEl = stage.querySelector('#rsw-knob');
  const ringFill = stage.querySelector('.sw-fill');
  const goBtn = stage.querySelector('#rsw-go');
  const ollieBtn = stage.querySelector('#rsw-ollie');
  const walkBtn = stage.querySelector('#rsw-walk');
  const useBtnHud = stage.querySelector('#rsw-use');
  const crouchBtn = stage.querySelector('#rsw-crouch');
  const dodgeBtn = stage.querySelector('#rsw-dodge');
  const swingBtn = stage.querySelector('#rsw-swing');
  const radioBtn = stage.querySelector('#rsw-radio');
  const cycleBtn = stage.querySelector('#rsw-cycle');
  const reloadBtn = stage.querySelector('#rsw-reload');

  document.body.classList.add('rsw-touch');

  // --------------------------------------------------------------- stick --
  // One pointer id at a time drives the stick; a second finger on Go or Ollie
  // keeps its own capture, so both thumbs always work together.
  let stickPointer = null;
  let stickVX = 0, stickVY = 0;

  function paintKnob() {
    knobEl.style.transform = `translate(${(stickVX * STICK_RADIUS).toFixed(2)}px, ${(stickVY * STICK_RADIUS).toFixed(2)}px)`;
  }

  function commitStick() {
    const steer = afterDeadzone(stickVX);
    const vertical = stickVY; // +1 is down

    // Analog steer for the physics, and the legacy booleans for anything that
    // still reads them. null (not 0) when centred so the keyboard keeps working.
    input.steer = steer === 0 ? null : steer;
    input.left = steer < -0.02;
    input.right = steer > 0.02;

    const braking = vertical > BRAKE_AT;
    const gas = vertical < -GAS_AT;
    input.brake = braking;
    input.gas = gas;

    stickEl.classList.toggle('rsw-brake', braking);
  }

  function releaseStick() {
    stickPointer = null;
    stickVX = 0; stickVY = 0;
    paintKnob();
    input.steer = null;
    input.left = false;
    input.right = false;
    input.brake = false;
    input.gas = false;
    stickEl.classList.remove('rsw-live', 'rsw-brake');
    document.body.classList.remove('rsw-touching');
  }

  function moveStick(e) {
    const rect = stickEl.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    let dx = e.clientX - cx;
    let dy = e.clientY - cy;

    // The knob only needs to travel STICK_RADIUS; anything past is pinned.
    const len = Math.hypot(dx, dy);
    const maxLen = STICK_RADIUS / 0.82; // a little slack so the rim is reachable
    if (len > maxLen && len > 0) {
      dx = (dx / len) * maxLen;
      dy = (dy / len) * maxLen;
    }
    stickVX = clamp(dx / STICK_RADIUS, -1, 1);
    stickVY = clamp(dy / STICK_RADIUS, -1, 1);
    paintKnob();
    commitStick();
  }

  stickEl.addEventListener('pointerdown', e => {
    if (stickPointer !== null) return;
    e.preventDefault();
    stickPointer = e.pointerId;
    try { stickEl.setPointerCapture(e.pointerId); } catch (err) { /* older browser */ }
    stickEl.classList.add('rsw-live');
    document.body.classList.add('rsw-touching');
    moveStick(e);
  });

  stickEl.addEventListener('pointermove', e => {
    if (stickPointer !== e.pointerId) return;
    e.preventDefault();
    moveStick(e);
  });

  // pointerleave is omitted: with capture, iOS can fire it while the thumb is
  // still down and dump steer mid-carve. lostpointercapture covers a stolen
  // pointer without dropping a live drag.
  for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    stickEl.addEventListener(ev, e => {
      if (stickPointer !== e.pointerId) return;
      e.preventDefault();
      releaseStick();
    });
  }

  // ------------------------------------------------------------- buttons --
  // Capture makes the release land on the button even if the thumb slides off,
  // which is the difference between a held key and a key stuck on.
  function bindOrb(el, key) {
    let held = null;
    const press = e => {
      if (held !== null) return;
      e.preventDefault();
      held = e.pointerId;
      try { el.setPointerCapture(e.pointerId); } catch (err) { /* older browser */ }
      input[key] = true;
      el.classList.add('rsw-held');
      document.body.classList.add('rsw-touching');
      rswVibrate(8);
    };
    const release = e => {
      if (held !== e.pointerId) return;
      e.preventDefault();
      held = null;
      input[key] = false;
      el.classList.remove('rsw-held');
    };
    el.addEventListener('pointerdown', press);
    for (const ev of ['pointerup', 'pointercancel']) el.addEventListener(ev, release);
    // Keyboard accessibility: Space/Enter on a focused orb presses and releases.
    el.addEventListener('keydown', e => {
      if (e.key !== ' ' && e.key !== 'Enter') return;
      if (held !== null) return;
      e.preventDefault();
      held = 'key';
      input[key] = true;
      el.classList.add('rsw-held');
    });
    el.addEventListener('keyup', e => {
      if (e.key !== ' ' && e.key !== 'Enter' || held !== 'key') return;
      e.preventDefault();
      held = null;
      input[key] = false;
      el.classList.remove('rsw-held');
    });
    el.addEventListener('blur', () => {
      if (held !== 'key') return;
      held = null;
      input[key] = false;
      el.classList.remove('rsw-held');
    });
  }
  bindOrb(goBtn, 'gas');
  bindOrb(ollieBtn, 'ollie');
  bindOrb(crouchBtn, 'crouch');
  function tapOrb(el, fn) {
    if (!el) return;
    el.addEventListener('pointerdown', e => {
      e.preventDefault();
      el.classList.add('rsw-held');
      document.body.classList.add('rsw-touching');
      rswVibrate(6);
      try { fn(); } catch (err) { /* game hook optional */ }
    });
    for (const ev of ['pointerup', 'pointercancel']) {
      el.addEventListener(ev, () => el.classList.remove('rsw-held'));
    }
  }
  tapOrb(useBtnHud, () => {
    const rsw = window.__rsw;
    if (rsw && typeof rsw.pressUse === 'function') rsw.pressUse();
    else input.use = true;
  });
  tapOrb(swingBtn, () => {
    const rsw = window.__rsw;
    if (rsw && typeof rsw.playerSwing === 'function') rsw.playerSwing();
    else input.swing = true;
  });
  tapOrb(dodgeBtn, () => {
    const rsw = window.__rsw;
    if (rsw && typeof rsw.playerDodge === 'function') rsw.playerDodge();
    else input.dodge = true;
  });
  tapOrb(radioBtn, () => {
    const rsw = window.__rsw;
    if (rsw && typeof rsw.openStoryPanel === 'function') rsw.openStoryPanel();
  });
  tapOrb(cycleBtn, () => {
    const rsw = window.__rsw;
    if (rsw && typeof rsw.playerCycleWeapon === 'function') rsw.playerCycleWeapon(1);
  });
  tapOrb(reloadBtn, () => {
    const rsw = window.__rsw;
    if (rsw && typeof rsw.playerReload === 'function') rsw.playerReload();
  });
  // The old pad's Walk button goes with the pad, so the mode switch lives
  // here: a tap toggles on foot and the button lights while walking.
  walkBtn.addEventListener('pointerdown', e => {
    e.preventDefault();
    const rsw = window.__rsw;
    if (rsw && typeof rsw.toggleOnFoot === 'function') {
      rsw.toggleOnFoot();
      const onFoot = !!rsw.onFoot;
      walkBtn.classList.toggle('rsw-on', onFoot);
      walkBtn.setAttribute('aria-pressed', String(onFoot));
    } else {
      walkBtn.classList.toggle('rsw-on');
      walkBtn.setAttribute('aria-pressed', String(walkBtn.classList.contains('rsw-on')));
    }
  });

  // The speed ring: the only readout the stick needs, drawn where the thumb
  // already is so it costs no screen space. Throttled to ~8 Hz.
  let lastRingMph = -1;
  function tick() {
    let mph = 0;
    if (typeof status === 'function') {
      try {
        const s = status();
        if (s && Number.isFinite(s.mph)) mph = s.mph;
        else if (s && Number.isFinite(s.speed)) mph = Math.abs(s.speed) * 2.237;
      } catch (e) { mph = 0; }
    }
    const rounded = Math.round(mph * 2) / 2;
    if (rounded !== lastRingMph) {
      lastRingMph = rounded;
      const frac = clamp(Math.abs(rounded) / SPEED_MAX_MPH, 0, 1);
      ringFill.setAttribute('stroke-dashoffset', (SPEED_RING_C * (1 - frac)).toFixed(1));
      stickEl.classList.toggle('rsw-fast', frac > 0.55);
    }
    // Error and refusal messages land in #hud-left; give it a voice only then.
    const left = document.getElementById('hud-left');
    if (left) {
      const text = (left.textContent || '').trim();
      const urgent = text.length > 0
        && !/^Loading town/.test(text)
        && !/^Building the town/.test(text);
      left.classList.toggle('rsw-urgent', urgent);
    }
    // Walk lights while the rider is on foot (the game owns the state).
    const rsw = window.__rsw;
    if (rsw && typeof rsw.onFoot === 'boolean') {
      walkBtn.classList.toggle('rsw-on', rsw.onFoot);
      walkBtn.setAttribute('aria-pressed', String(rsw.onFoot));
    }
    if (crouchBtn) crouchBtn.classList.toggle('rsw-on', !!input.crouch);
    const weapons = rsw && rsw.weapons;
    const def = weapons && weapons.activeDef ? weapons.activeDef() : null;
    const gun = !!(def && def.kind === 'gun');
    if (swingBtn) {
      swingBtn.textContent = gun ? 'Fire' : 'Swing';
      swingBtn.setAttribute('aria-label', gun ? 'Fire firearm' : 'Swing');
    }
    if (reloadBtn) {
      reloadBtn.style.display = gun ? 'flex' : 'none';
      const reloading = !!(weapons && typeof weapons.isReloading === 'function' && weapons.isReloading());
      const am = gun && typeof weapons.activeAmmo === 'function' ? weapons.activeAmmo() : null;
      const empty = !!(am && am.cur <= 0);
      const label = reloading ? '…' : 'Reload';
      if (reloadBtn.textContent !== label) reloadBtn.textContent = label;
      reloadBtn.classList.toggle('rsw-empty', empty && !reloading);
    }
  }

  const tickId = setInterval(tick, 125);
  tick();

  // A run has started: the control hint has done its job.
  function markPlaying() { document.body.classList.add('rsw-playing'); }
  const playGuards = ['survive-btn', 'play-btn', 'free-btn', 'again-btn', 'over-free-btn'];
  const removeGuards = [];
  for (const id of playGuards) {
    const el = document.getElementById(id);
    if (!el) continue;
    el.addEventListener('click', markPlaying);
    removeGuards.push(el);
  }

  // Corner buttons: reveal one while it is touched, then let it fade back.
  // Delegated on purpose — game.js creates these with cornerButton() at lines
  // far below this module's mount point, and build-btn only once a base
  // exists, so binding each element here would silently miss all of them.
  const CORNER_SELECTOR = '#photo-btn, #tod-btn, #build-btn';
  function wakeCorner(e) {
    const el = e.target && e.target.closest ? e.target.closest(CORNER_SELECTOR) : null;
    if (!el) return;
    el.classList.add('rsw-hot');
    clearTimeout(el.__rswCool);
    el.__rswCool = setTimeout(() => el.classList.remove('rsw-hot'), 1400);
  }
  document.addEventListener('pointerdown', wakeCorner, { passive: true });
  document.addEventListener('click', wakeCorner, { passive: true });

  let enabled = true;
  function setEnabled(on) {
    enabled = !!on;
    document.body.classList.toggle('rsw-touch', enabled);
    stage.style.display = enabled ? '' : 'none';
    if (!enabled) {
      releaseStick();
      input.ollie = false;
      input.gas = false;
      goBtn.classList.remove('rsw-held');
      ollieBtn.classList.remove('rsw-held');
    }
  }

  function dispose() {
    clearInterval(tickId);
    document.removeEventListener('pointerdown', wakeCorner);
    document.removeEventListener('click', wakeCorner);
    for (const el of removeGuards) el.removeEventListener('click', markPlaying);
    releaseStick();
    document.body.classList.remove('rsw-touch', 'rsw-playing', 'rsw-touching');
    stage.remove();
    style.remove();
  }

  return { setEnabled, dispose, markPlaying };
}

// Rogersville: After the Quiet — survival HUD.
//
// A self-contained DOM module. It injects its own CSS and builds its own
// elements, so index.html stays untouched and the module never imports
// three.js. The caller owns the game state; this module only shows it.
//
// API:
//   const hud = createSurvivalHud();
//   hud.show(); hud.hide(); hud.isVisible();
//   hud.setDay(1); hud.setClockText('06:00'); hud.setPhase('Dawn');
//   hud.setNeeds({ health: 100, stamina: 80, hunger: 70, thirst: 65 });
//   hud.setHaul({ wood: 3, metal: 1, meds: 1, food: 1, water: 2, fuel: 60, parts: 0 });
//   hud.setObjective('Reach the US-72 strip before dark');
//   hud.setGoal('Repair the gate');           // optional, additive line
//   hud.setRaidLine('Raid tonight — wave 2'); // optional, additive line
//   hud.prompt('E — Search the crate');
//   hud.toast('Found 2 scrap', 2.4);
//   hud.intro({ title: 'DAY 1', lines: ['Rogersville town limit.', 'Ride in.'], seconds: 5 });
//   hud.arrival({ title, lines, readLabel, dismissLabel, onRead, onDismiss });
//   hud.letter({ title, lines, call, closeLabel, replayLabel, onReplay, onClose });
//   hud.radioCall({ title, line, body, objective, seconds, replayLabel, dismissLabel, onReplay, onDismiss });
//   hud.setWeek({ title, value, expired });  // one-week counter; null clears it
//   hud.closeCards(); hud.isCardOpen();
//   hud.destroy();
//
// Every failure is shown in the HUD, never only in the console.

const STYLE_ID = 'rsw-survival-hud-style';
const ROOT_ID = 'rsw-survival-hud';
const LOW_CLOCK_SECONDS = 30;
const IDLE_AFTER_MS = 6000; // unchanged panels recede; alerts never do
const NEED_KEYS = ['health', 'stamina', 'hunger', 'thirst'];
const PHASES = {
  dawn: { label: 'Dawn', colour: '#f0b56a' },
  noon: { label: 'Noon', colour: '#ffd76a' },
  golden: { label: 'Golden', colour: '#ff9d4d' },
  dusk: { label: 'Dusk', colour: '#c77a5a' },
  night: { label: 'Night', colour: '#7f9bd6' },
};


const ICONS={
 wood:'<svg viewBox="0 0 24 24"><path d="M3 15l13-3 5 3-13 3zM5 11l13-3 4 2-13 3z" fill="#a9743f" stroke="#2e2419" stroke-width="1.4"/></svg>',
 metal:'<svg viewBox="0 0 24 24"><path d="M6 15l3-7h8l3 7-3 4H9z" fill="#9aa3a0" stroke="#2e2419" stroke-width="1.4"/></svg>',
 meds:'<svg viewBox="0 0 24 24"><rect x="6" y="4" width="12" height="17" rx="2" fill="#f4ead3" stroke="#2e2419" stroke-width="1.4"/><path d="M12 8v8M8 12h8" stroke="#b5502a" stroke-width="3"/></svg>',
 food:'<svg viewBox="0 0 24 24"><path d="M7 5h10l1 15H6z" fill="#c65f33" stroke="#2e2419" stroke-width="1.4"/><rect x="7" y="10" width="10" height="5" fill="#f4ead3"/></svg>',
 water:'<svg viewBox="0 0 24 24"><path d="M12 3c4 6 7 9 7 13a7 7 0 1 1-14 0c0-4 3-7 7-13z" fill="#5d8fa8" stroke="#2e2419" stroke-width="1.4"/></svg>',
 fuel:'<svg viewBox="0 0 24 24"><path d="M6 5h10v16H6zM16 9l4 3v7h-4" fill="#b5502a" stroke="#2e2419" stroke-width="1.4"/><path d="M9 9h4v5H9z" fill="#f4ead3"/></svg>',
 parts:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4" fill="#d99a3c" stroke="#2e2419" stroke-width="1.4"/><path d="M12 2v5M12 17v5M2 12h5M17 12h5M5 5l3 3M16 16l3 3M19 5l-3 3M8 16l-3 3" stroke="#2e2419" stroke-width="2.4"/></svg>',
 health:'<svg viewBox="0 0 24 24"><path d="M12 20S4 15 4 9a4.5 4.5 0 0 1 8-3 4.5 4.5 0 0 1 8 3c0 6-8 11-8 11z" fill="#c24a32" stroke="#2e2419" stroke-width="1.4"/></svg>',
 stamina:'<svg viewBox="0 0 24 24"><path d="M13 2L5 13h6l-2 9 9-12h-6z" fill="#d99a3c" stroke="#2e2419" stroke-width="1.4"/></svg>',
 hunger:'<svg viewBox="0 0 24 24"><path d="M4 14h16a8 6 0 0 1-16 0z" fill="#cf7a35" stroke="#2e2419" stroke-width="1.4"/><path d="M8 10c2-3 6-3 8 0" fill="none" stroke="#7d8b62" stroke-width="2.4"/></svg>',
   thirst:'<svg viewBox="0 0 24 24"><path d="M12 3c4 6 7 9 7 13a7 7 0 1 1-14 0c0-4 3-7 7-13z" fill="#5d8fa8" stroke="#2e2419" stroke-width="1.4"/></svg>',
  chits:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8" fill="#EDE3CC" stroke="#2E2B26" stroke-width="1.8"/><path d="M9 9.5h6M9 12h6M12 9.5v6" stroke="#B35C3E" stroke-width="1.8" stroke-linecap="round" fill="none"/></svg>',
  junk:'<svg viewBox="0 0 24 24"><path d="M5 9l7-4 7 4-7 4zM5 9v6l7 4 7-4V9" fill="#c9b891" stroke="#2E2B26" stroke-width="1.6"/></svg>',
  recipe:'<svg viewBox="0 0 24 24"><rect x="5" y="4" width="14" height="16" rx="2" fill="#EDE3CC" stroke="#2E2B26" stroke-width="1.6"/><path d="M8 9h8M8 13h8M8 17h5" stroke="#B35C3E" stroke-width="1.8" stroke-linecap="round"/></svg>'};

const SHORT_LABEL = { wood:'wood', metal:'metal', cloth:'cloth', parts:'parts', food:'food', water:'water', fuel:'fuel', junk:'junk', chits:'chits' };
const CSS = `
#rsw-survival-hud {
  position: fixed; inset: 0; z-index: 7; display: none;
  pointer-events: none; color: #f6f3ec;
  font-family: -apple-system, system-ui, "Segoe UI", sans-serif;
  text-shadow: 0 1px 3px rgba(0, 0, 0, .82);
  -webkit-user-select: none; user-select: none;
}
#rsw-survival-hud *, #rsw-survival-hud *::before, #rsw-survival-hud *::after { box-sizing: border-box; }
#rsw-survival-hud.sh-on { display: block; }
/* Ink-and-paint wash: translucent, warm-edged, irregular corners. Panels
   recede (sh-idle) when nothing has changed; alerts never recede. */
#rsw-survival-hud .sh-panel {
  background: linear-gradient(160deg, rgba(16, 22, 24, .46), rgba(10, 14, 16, .34));
  border: 1px solid rgba(247, 241, 228, .16);
  border-radius: 10px 14px 9px 13px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, .22);
  -webkit-backdrop-filter: blur(3px); backdrop-filter: blur(3px);
  transition: opacity .9s ease;
}
#rsw-survival-hud.sh-idle .sh-haul,
#rsw-survival-hud.sh-idle .sh-needs { opacity: .52; }
#rsw-survival-hud.sh-idle .sh-clock,
#rsw-survival-hud.sh-idle .sh-objective.sh-on { opacity: .78; }
#rsw-survival-hud.sh-alert .sh-clock,
#rsw-survival-hud.sh-alert .sh-needs { opacity: 1; }
/* Day/time: a weathered green road-sign plate — cream serif, riveted
   corners, rust speckle, sun-dot phase. One short plate, not a dashboard. */
#rsw-survival-hud .sh-clock {
  position: absolute; left: calc(10px + env(safe-area-inset-left, 0px));
  top: calc(8px + env(safe-area-inset-top, 0px));
  display: grid; grid-template-columns: auto auto; column-gap: 7px;
  align-items: end; padding: 4px 9px 5px 10px; max-width: 132px;
  font-family: Georgia, "Times New Roman", serif; color: #f3ead2;
  background:
    radial-gradient(circle 2.2px at 7px 7px, #d8c9a3 98%, transparent),
    radial-gradient(circle 2.2px at calc(100% - 7px) 7px, #d8c9a3 98%, transparent),
    radial-gradient(circle 2.2px at 7px calc(100% - 7px), #c9b891 98%, transparent),
    radial-gradient(circle 2.2px at calc(100% - 7px) calc(100% - 7px), #c9b891 98%, transparent),
    radial-gradient(ellipse 46px 12px at 82% 8%, rgba(146, 84, 44, .34), transparent 70%),
    radial-gradient(ellipse 30px 9px at 12% 96%, rgba(120, 66, 36, .3), transparent 70%),
    linear-gradient(165deg, rgba(52, 84, 62, .92), rgba(34, 60, 46, .94) 58%, rgba(27, 48, 38, .95));
  border: 1.5px solid rgba(243, 234, 210, .78);
  border-radius: 7px;
  box-shadow: inset 0 0 0 2px rgba(20, 36, 27, .55), 0 4px 14px rgba(0, 0, 0, .32);
  -webkit-backdrop-filter: none; backdrop-filter: none;
}
#rsw-survival-hud .sh-day {
  grid-column: 1 / -1; font-size: 9px; font-weight: 700;
  letter-spacing: .22em; color: #e9dcba; opacity: .96;
}
#rsw-survival-hud .sh-time {
  font-size: 21px; line-height: 1.02; font-weight: 700;
  font-variant-numeric: tabular-nums; letter-spacing: .01em;
}
#rsw-survival-hud .sh-time.sh-low { color: #ffb59d; }
#rsw-survival-hud .sh-phase {
  display: flex; align-items: center; gap: 4px; padding-bottom: 2px;
  font-size: 11.5px; font-style: italic; font-weight: 700; color: #f0dfae;
}
#rsw-survival-hud .sh-dot {
  width: 6px; height: 6px; border-radius: 50%;
  background: #f0b56a; box-shadow: 0 0 8px currentColor;
}
#rsw-survival-hud .sh-haul {
  position: absolute; right: calc(62px + env(safe-area-inset-right, 0px));
  top: calc(8px + env(safe-area-inset-top, 0px));
  display: flex; gap: 9px; padding: 5px 10px 6px;
}
#rsw-survival-hud .sh-item { text-align: center; min-width: 27px; }
#rsw-survival-hud .sh-item.sh-zero { display: none; }
/* F5: haul at risk + short banked flash under the haul items (muted palette). */
#rsw-survival-hud .sh-haul { flex-wrap: wrap; row-gap: 2px; }
#rsw-survival-hud .sh-haul-risk {
  flex-basis: 100%; text-align: right; font-size: 10px; font-weight: 800;
  letter-spacing: .08em; line-height: 1.2; color: #cfd8ce;
  font-variant-numeric: tabular-nums;
}
#rsw-survival-hud .sh-haul-risk.sh-risk-on { color: #EDE3CC; }
#rsw-survival-hud .sh-haul-risk.sh-risk-on::before {
  content: ''; display: inline-block; width: 6px; height: 6px; border-radius: 50%;
  background: #B35C3E; margin-right: 5px; vertical-align: 1px;
}
#rsw-survival-hud .sh-haul-bank {
  flex-basis: 100%; text-align: right; font-size: 10px; font-weight: 800;
  letter-spacing: .09em; line-height: 1.2; color: #EDE3CC; opacity: 0;
  transition: opacity .25s ease;
}
#rsw-survival-hud .sh-haul-bank.sh-on { opacity: 1; }
/* F6: yard status line while the player stands on the claimed lot. */
#rsw-survival-hud .sh-yard {
  flex-basis: 100%;
  text-align: right;
  font-size: 10.5px;
  font-weight: 800;
  line-height: 1.2;
  letter-spacing: 0.02em;
  color: #e7c68a;
  text-shadow: 0 1px 2px rgba(24, 22, 18, 0.85);
}
#rsw-survival-hud .sh-yard:empty { display: none; }
#rsw-survival-hud .sh-k {
  display: block; font-size: 9px; font-weight: 800;
  letter-spacing: .09em; color: #cfd8ce;
}
#rsw-survival-hud .sh-v {
  display: block; font-size: 15px; font-weight: 800;
  font-variant-numeric: tabular-nums; line-height: 1.12;
}
#rsw-survival-hud .sh-objective {
  position: absolute; left: calc(50% - 28px); top: calc(58px + env(safe-area-inset-top, 0px));
  transform: translateX(-50%); width: min(58vw, 480px);
  padding: 6px 12px; text-align: center;
  font-size: 12.5px; font-weight: 700; line-height: 1.3;
  background: linear-gradient(160deg, rgba(16, 22, 24, .38), rgba(10, 14, 16, .26)); border-radius: 9px 12px 8px 11px; transition: opacity .9s ease;
  display: none;
}
#rsw-survival-hud .sh-objective.sh-on { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; }
/* F2: the mission plate shows the ask on line 1 and the one next step (with
   its true distance) on line 2. */
#rsw-survival-hud .sh-objective { flex-direction: column; align-items: center; }
#rsw-survival-hud .sh-objective .sh-ask, #rsw-survival-hud .sh-objective .sh-step { display: block; width: 100%; }
#rsw-survival-hud .sh-objective .sh-step { margin-top: 2px; font-weight: 700; font-size: 11.5px; opacity: .9; }
#rsw-survival-hud .sh-goal {
  position: absolute; left: calc(50% - 28px); top: calc(104px + env(safe-area-inset-top, 0px));
  transform: translateX(-50%); width: min(58vw, 420px); padding: 4px 10px;
  text-align: center; font-size: 12px; font-weight: 700;
  line-height: 1.3; color: #fff4dc; background: rgba(12, 16, 20, .76);
  border: 1px solid rgba(255, 190, 70, .42); border-radius: 9px; display: none;
}
#rsw-survival-hud .sh-goal.sh-on { display: block; }
/* F1: while a modal story card (arrival, letter) is open the whole HUD rises
   above the fixed side rail (Build/Map/Kit), so no side button can paint
   over the card; the card's own dim overlay also covers the buttons. */
#rsw-survival-hud.sh-card-on { z-index: 70; }
#rsw-survival-hud .sh-raid {
  position: absolute; left: calc(50% - 28px); top: calc(136px + env(safe-area-inset-top, 0px));
  transform: translateX(-50%); width: min(58vw, 420px); padding: 4px 10px;
  text-align: center; font-size: 11.5px; font-weight: 700;
  line-height: 1.3; color: #ffd7c2; background: rgba(64, 12, 8, .72);
  border: 1px solid rgba(255, 120, 90, .48); border-radius: 9px; display: none;
}
#rsw-survival-hud .sh-raid.sh-on { display: block; }
body.guide-active #rsw-survival-hud .sh-goal { display: none !important; }
#rsw-survival-hud .sh-needs {
  position: absolute; left: calc(12px + env(safe-area-inset-left, 0px));
  bottom: calc(94px + env(safe-area-inset-bottom, 0px));
  width: 176px; padding: 6px 9px 7px;
}
#rsw-survival-hud .sh-need {
  display: grid; grid-template-columns: 52px 1fr 24px;
  align-items: center; gap: 6px; height: 14px;
  font-size: 10px; font-weight: 700;
}
#rsw-survival-hud .sh-nk { letter-spacing: .06em; color: #d5dde3; }
#rsw-survival-hud .sh-bar {
  height: 5px; border-radius: 3px; overflow: hidden;
  background: rgba(255, 255, 255, .16);
}
#rsw-survival-hud .sh-fill { height: 100%; width: 100%; border-radius: 3px; transition: width .18s linear; }
#rsw-survival-hud .sh-nv {
  text-align: right; font-variant-numeric: tabular-nums;
  font-size: 10px; opacity: .92;
}
#rsw-survival-hud .sh-health { background: #e86154; }
#rsw-survival-hud .sh-need.sh-low .sh-nk,
#rsw-survival-hud .sh-need.sh-low .sh-nv { color: #ff8a72; }
#rsw-survival-hud .sh-need.sh-low .sh-fill { animation: sh-pulse 1s ease-in-out infinite; }
@keyframes sh-pulse { 0%, 100% { opacity: 1; } 50% { opacity: .4; } }
#rsw-survival-hud .sh-stamina { background: #ffbe46; }
#rsw-survival-hud .sh-hunger { background: #e8953f; }
#rsw-survival-hud .sh-thirst { background: #57a9d6; }
#rsw-survival-hud .sh-storage {
  margin-top: 5px; padding-top: 4px; font-size: 10.5px; font-weight: 700;
  line-height: 1.35; color: #d9e2d5;
  border-top: 1px solid rgba(247, 241, 228, .16);
}
body.survival-mode:not(.rsw-touch) #rsw-survival-hud .sh-storage { display: none !important; }
#rsw-survival-hud .sh-storage-cue { color: #ffb59d; }
#rsw-survival-hud .sh-prompt {
  position: absolute; left: 50%; bottom: calc(178px + env(safe-area-inset-bottom, 0px));
  transform: translateX(-50%); padding: 7px 13px; z-index: 3;
  max-width: min(72vw, 360px); text-align: center; line-height: 1.25;
  font-size: 13px; font-weight: 800; white-space: normal;
  display: none;
}
#rsw-survival-hud .sh-prompt.sh-on { display: block; }
#rsw-survival-hud .sh-toast {
  position: absolute; left: 50%; top: 36%; transform: translate(-50%, -50%);
  max-width: min(72vw, 420px); padding: 8px 14px; text-align: center;
  font-size: 15px; font-weight: 800; line-height: 1.3;
  opacity: 0; transition: opacity .25s; display: none;
}
#rsw-survival-hud .sh-toast.sh-on { display: block; opacity: 1; }
#rsw-survival-hud .sh-intro {
  position: absolute; inset: 0; display: none;
  align-items: center; justify-content: center; padding: 18px;
  background: rgba(4, 7, 10, .22);
}
#rsw-survival-hud .sh-intro.sh-on { display: flex; }
#rsw-survival-hud .sh-intro-panel {
  max-width: 430px; padding: 22px 24px; text-align: center;
  background: rgba(10, 14, 18, .78);
  border: 1px solid rgba(255, 255, 255, .16);
  border-radius: 16px; box-shadow: 0 18px 50px rgba(0, 0, 0, .5);
  transition: opacity .45s; opacity: 1;
}
#rsw-survival-hud .sh-intro-panel.sh-fade { opacity: 0; }
#rsw-survival-hud .sh-intro-title {
  font-size: 22px; font-weight: 800; letter-spacing: .08em;
  margin-bottom: 8px; color: #ffbe46;
}
#rsw-survival-hud .sh-intro-line {
  font-size: 13.5px; line-height: 1.5; color: #e4dfd4;
}
/* Slice 1 story cards: modal arrival card, modal Ruth letter sheet, and a
   non-modal radio call card that clears the stick, Go, Ollie, Use and pause. */
#rsw-survival-hud .sh-arrival, #rsw-survival-hud .sh-letter {
  position: absolute; inset: 0; display: none;
  align-items: center; justify-content: center;
  padding: calc(12px + env(safe-area-inset-top, 0px)) calc(12px + env(safe-area-inset-right, 0px)) calc(12px + env(safe-area-inset-bottom, 0px)) calc(12px + env(safe-area-inset-left, 0px));
  background: rgba(4, 7, 10, .62);
  pointer-events: auto; text-shadow: none;
}
#rsw-survival-hud .sh-arrival { z-index: 5; }
#rsw-survival-hud .sh-letter { z-index: 6; background: rgba(4, 7, 10, .84); }
#rsw-survival-hud .sh-arrival.sh-on, #rsw-survival-hud .sh-letter.sh-on { display: flex; }
#rsw-survival-hud .sh-arrival-panel, #rsw-survival-hud .sh-letter-panel {
  width: min(100%, 400px); max-height: 100%; box-sizing: border-box;
  display: flex; flex-direction: column; gap: 10px;
  padding: 18px 16px 16px; text-align: left;
  background: linear-gradient(170deg, #f8f0da, #e7d8b4);
  color: #2b2118; border: 2px solid #2e2419;
  border-radius: 6px 18px 6px 16px;
  box-shadow: 0 18px 50px rgba(0, 0, 0, .55);
}
#rsw-survival-hud .sh-arrival-panel, #rsw-survival-hud .sh-letter-panel { overflow: hidden; min-height: 0; }
#rsw-survival-hud .sh-arrival-title, #rsw-survival-hud .sh-arrival-actions,
#rsw-survival-hud .sh-letter-title, #rsw-survival-hud .sh-letter-panel > button { flex: 0 0 auto; }
#rsw-survival-hud .sh-arrival-body {
  display: flex; flex-direction: column; gap: 8px;
  overflow-y: auto; -webkit-overflow-scrolling: touch; min-height: 0; flex: 1 1 auto;
}
#rsw-survival-hud .sh-arrival-title, #rsw-survival-hud .sh-letter-title,
#rsw-survival-hud .sh-letter-call-line {
  font-family: Georgia, "Times New Roman", serif; font-weight: 800; color: #8c3a22; line-height: 1.2;
}
#rsw-survival-hud .sh-arrival-title, #rsw-survival-hud .sh-letter-title {
  font-size: 20px; letter-spacing: .06em;
}
#rsw-survival-hud .sh-letter-title { color: #2b2118; font-size: 19px; letter-spacing: .01em; }
#rsw-survival-hud .sh-arrival-line, #rsw-survival-hud .sh-letter-line {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 18px; line-height: 1.42; color: #2b2118;
}
#rsw-survival-hud .sh-letter-body {
  overflow-y: auto; -webkit-overflow-scrolling: touch;
  display: flex; flex-direction: column; gap: 8px; min-height: 0; flex: 1 1 auto;
  padding-right: 2px;
}
#rsw-survival-hud .sh-arrival-actions { display: flex; flex-direction: column; gap: 8px; margin-top: 4px; }
#rsw-survival-hud .sh-arrival button, #rsw-survival-hud .sh-letter button,
#rsw-survival-hud .sh-radio-card button {
  font-family: Georgia, "Times New Roman", serif; font-size: 18px; font-weight: 800;
  min-height: 52px; padding: 12px 14px; border-radius: 12px; cursor: pointer;
  border: 2px solid #2e2419; background: #f4ead3; color: #2b2118;
  touch-action: manipulation;
}
#rsw-survival-hud .sh-arrival button.sh-primary, #rsw-survival-hud .sh-letter button.sh-primary {
  background: linear-gradient(180deg, #ffd36e, #ffb13b); border-color: #8c3a22; color: #241a0c;
}
#rsw-survival-hud .sh-letter-call {
  flex: 0 0 auto;
  margin-top: 2px; padding: 10px 2px 0; border-top: 2px solid rgba(46, 36, 25, .25);
  display: flex; flex-direction: column; gap: 8px;
}
#rsw-survival-hud .sh-letter-call[hidden] { display: none; }
#rsw-survival-hud .sh-letter-call-label, #rsw-survival-hud .sh-radio-label {
  font: 800 18px/1.2 -apple-system, system-ui, sans-serif; letter-spacing: .03em; color: #8c3a22;
}
#rsw-survival-hud .sh-letter-call-line { font-size: 24px; }
#rsw-survival-hud .sh-letter-call-body, #rsw-survival-hud .sh-radio-body {
  font-family: Georgia, "Times New Roman", serif; font-weight: 700;
  font-size: 18px; line-height: 1.3; color: #2b2118;
}
/* Non-modal call card: top-left under the objective plate, right of it the
   build/map rail stays free; bottom controls (stick, Go, Ollie, Use, radio,
   pause) are never under it. */
#rsw-survival-hud .sh-radio-card {
  position: absolute; z-index: 4;
  left: calc(8px + env(safe-area-inset-left, 0px));
  top: calc(150px + env(safe-area-inset-top, 0px));
  width: min(calc(100vw - 84px - env(safe-area-inset-left, 0px) - env(safe-area-inset-right, 0px)), 306px);
  max-height: 300px; overflow-y: auto; box-sizing: border-box;
  display: none; flex-direction: column; gap: 6px;
  padding: 10px 12px; text-align: left; text-shadow: none;
  background: linear-gradient(170deg, #f8f0da, #e7d8b4);
  color: #2b2118; border: 2px solid #2e2419; border-radius: 4px 14px 4px 12px;
  box-shadow: 0 8px 22px rgba(0, 0, 0, .4);
  pointer-events: auto;
}
#rsw-survival-hud .sh-radio-card.sh-on { display: flex; }
#rsw-survival-hud .sh-radio-line { font: 800 20px/1.15 Georgia, serif; color: #2b2118; }
#rsw-survival-hud .sh-radio-objective {
  font: 800 18px/1.25 Georgia, serif; color: #2b2118;
  padding-top: 6px; border-top: 1px solid rgba(46, 36, 25, .28);
}
#rsw-survival-hud .sh-radio-actions { display: flex; gap: 8px; position: sticky; bottom: -10px; z-index: 1;
  padding: 6px 0 10px; margin-bottom: -10px; background: #efe2c2; border-radius: 0 0 8px 8px; }
#rsw-survival-hud .sh-radio-card button { flex: 1 1 0; min-height: 50px; padding: 10px 10px; font-size: 18px; border-radius: 10px; }
/* F2 completion card: modal like the letter card. The panel never grows past
   the viewport; the body scrolls; the reward row, capability, the next ask and
   the two buttons stay readable at 390x844. Muted palette: cream, rust, sage,
   ink. Buttons are >= 52 px tall and pinned at the bottom of the panel. */
#rsw-survival-hud .sh-mission {
  position: absolute; inset: 0; display: none;
  align-items: center; justify-content: center;
  padding: calc(12px + env(safe-area-inset-top, 0px)) calc(12px + env(safe-area-inset-right, 0px)) calc(12px + env(safe-area-inset-bottom, 0px)) calc(12px + env(safe-area-inset-left, 0px));
  background: rgba(30, 26, 20, .64);
  pointer-events: auto; text-shadow: none; z-index: 7;
}
#rsw-survival-hud .sh-mission.sh-on { display: flex; }
#rsw-survival-hud .sh-mission-panel {
  width: min(100%, 400px); max-height: 100%; min-height: 0; box-sizing: border-box;
  display: flex; flex-direction: column; gap: 10px;
  padding: 18px 16px 16px; text-align: left; overflow: hidden;
  background: linear-gradient(170deg, #EDE3CC, #E0D2B4);
  color: #2E2B26; border: 2px solid #2E2B26;
  border-radius: 6px 18px 6px 16px;
  box-shadow: 0 18px 50px rgba(30, 24, 16, .55);
}
#rsw-survival-hud .sh-mission-kicker, #rsw-survival-hud .sh-mission-title { flex: 0 0 auto; }
#rsw-survival-hud .sh-mission-kicker {
  font: 800 11px/1.2 -apple-system, system-ui, sans-serif;
  letter-spacing: .16em; color: #B35C3E;
}
#rsw-survival-hud .sh-mission-title {
  margin: 0; font-family: Georgia, "Times New Roman", serif;
  font-weight: 800; font-size: 23px; line-height: 1.16; color: #2E2B26;
}
#rsw-survival-hud .sh-mission-body {
  flex: 1 1 auto; min-height: 0; overflow-y: auto; -webkit-overflow-scrolling: touch;
  display: flex; flex-direction: column; gap: 10px; padding-right: 2px;
}
#rsw-survival-hud .sh-mission-line { font-family: Georgia, "Times New Roman", serif; font-size: 18px; line-height: 1.4; color: #2E2B26; }
#rsw-survival-hud .sh-mission-rewards { display: flex; flex-wrap: wrap; gap: 8px; align-items: stretch; }
#rsw-survival-hud .sh-mission-chip {
  display: inline-flex; align-items: center; gap: 6px; min-height: 38px;
  padding: 4px 10px 4px 6px; border: 2px solid #2E2B26; border-radius: 6px 10px 6px 9px;
  background: #F2E9D4; font: 800 16px/1 Georgia, "Times New Roman", serif; color: #2E2B26;
}
#rsw-survival-hud .sh-mission-chip .sh-ic { flex: 0 0 22px; width: 22px; height: 22px; display: flex; }
#rsw-survival-hud .sh-mission-chip .sh-ic svg { width: 100%; height: 100%; }
#rsw-survival-hud .sh-mission-cap {
  display: flex; align-items: flex-start; gap: 8px; padding: 8px 10px;
  border: 2px dashed rgba(46, 43, 38, .55); border-radius: 6px 10px 6px 9px;
  background: rgba(122, 139, 107, .18);
  font-family: Georgia, "Times New Roman", serif; font-size: 16px; line-height: 1.32; color: #2E2B26;
}
#rsw-survival-hud .sh-mission-cap .sh-ic { flex: 0 0 22px; width: 22px; height: 22px; display: flex; margin-top: 1px; }
#rsw-survival-hud .sh-mission-cap .sh-ic svg { width: 100%; height: 100%; }
#rsw-survival-hud .sh-mission-cap-k { font: 800 11px/1.2 -apple-system, system-ui, sans-serif; letter-spacing: .12em; color: #4F5E45; display: block; margin-bottom: 2px; }
#rsw-survival-hud .sh-mission-next { font-family: Georgia, "Times New Roman", serif; font-size: 16px; line-height: 1.32; color: #2E2B26; }
#rsw-survival-hud .sh-mission-next b { color: #B35C3E; letter-spacing: .08em; font-family: -apple-system, system-ui, sans-serif; font-size: 11px; margin-right: 6px; }
#rsw-survival-hud .sh-mission-actions { flex: 0 0 auto; display: flex; gap: 8px; margin-top: 2px; }
#rsw-survival-hud .sh-mission-actions button {
  flex: 1 1 0; font-family: Georgia, "Times New Roman", serif; font-size: 18px; font-weight: 800;
  min-height: 52px; padding: 12px 14px; border-radius: 12px; cursor: pointer;
  border: 2px solid #2E2B26; background: #EDE3CC; color: #2E2B26; touch-action: manipulation;
}
#rsw-survival-hud .sh-mission-actions button.sh-primary { background: #B35C3E; color: #F2E9D4; }
#rsw-survival-hud .sh-mission-actions button:focus-visible { outline: 3px solid #7A8B6B; outline-offset: 2px; }
/* Slice 2: one-week deadline counter. Non-modal, non-interactive, never a
   fail state. Sits under the objective plate on the left, clear of the
   stick, Go/Ollie/Use rail, minimap and right-side buttons at 390x844. */
#rsw-survival-hud .sh-week {
  position: absolute; z-index: 4;
  left: calc(8px + env(safe-area-inset-left, 0px));
  top: calc(160px + env(safe-area-inset-top, 0px));
  width: min(calc(100vw - 84px - env(safe-area-inset-left, 0px) - env(safe-area-inset-right, 0px)), 224px);
  min-height: 44px; box-sizing: border-box;
  display: none; flex-direction: column; justify-content: center; gap: 2px;
  padding: 6px 11px 7px; text-align: left; text-shadow: none; pointer-events: none;
  background: linear-gradient(170deg, #f8f0da, #e7d8b4);
  color: #2b2118; border: 2px solid #2e2419; border-radius: 4px 14px 4px 12px;
  box-shadow: 0 6px 16px rgba(0, 0, 0, .38);
}
#rsw-survival-hud .sh-week.sh-on { display: flex; }
#rsw-survival-hud .sh-week-k {
  font: 800 11px/1.2 -apple-system, system-ui, sans-serif;
  letter-spacing: .12em; color: #8c3a22;
}
#rsw-survival-hud .sh-week-v {
  font: 800 18px/1.15 Georgia, "Times New Roman", serif;
  color: #2b2118; font-variant-numeric: tabular-nums;
}
  #rsw-survival-hud .sh-week.sh-week-up { border-color: #8c3a22; }
  #rsw-survival-hud.sh-radio-on .sh-week { display: none; }
  /* F4a: a health number a phone can read at arm's length. */
  #rsw-survival-hud .sh-need[data-need="health"] .sh-nv { font-size: 15px; font-weight: 800; color: #f7f1e4; line-height: 1; }
  #rsw-survival-hud .sh-need[data-need="health"] .sh-nk { color: #f7f1e4; }
  #rsw-survival-hud .sh-need[data-need="health"].sh-low .sh-nv,
  #rsw-survival-hud .sh-need[data-need="health"].sh-low .sh-nk { color: #ff8a72; }
  /* F4a: red edge flash from the hit direction; muted rust, never pure red. */
  #rsw-hit-edge { position: fixed; inset: 0; pointer-events: none; z-index: 64; opacity: 0; }
  #rsw-hit-edge.sh-on { animation: rsw-hit-edge-fade 420ms ease-out forwards; }
  @keyframes rsw-hit-edge-fade { 0% { opacity: 1; } 100% { opacity: 0; } }
  /* F4a: two-second down readout before the death card. */
  #rsw-down { position: fixed; left: 50%; top: 38%; transform: translate(-50%, -50%); z-index: 72; display: none;
    padding: 10px 18px; border-radius: 12px; background: rgba(46, 43, 38, .88); border: 2px solid #B35C3E;
    color: #EDE3CC; font-family: 'Special Elite', 'Courier New', monospace; font-size: 22px; font-weight: 700;
    letter-spacing: .08em; text-align: center; }
  #rsw-down.sh-on { display: block; }
  /* F4a: reticle for a held gun; the soft aim lock turns it rust. */
  #rsw-reticle { position: fixed; left: 0; top: 0; width: 34px; height: 34px; margin: -17px 0 0 -17px; z-index: 63;
    pointer-events: none; display: none; }
  #rsw-reticle.sh-on { display: block; }
  #rsw-reticle::before { content: ''; position: absolute; inset: 7px; border: 2px solid rgba(237, 227, 204, .9); border-radius: 50%;
    box-shadow: 0 0 0 1.5px rgba(46, 43, 38, .55); }
  #rsw-reticle::after { content: ''; position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%;
    background: #EDE3CC; box-shadow: 0 0 0 1.5px rgba(46, 43, 38, .6); }
  #rsw-reticle.sh-lock::before { border-color: #B35C3E; inset: 4px; }
  #rsw-reticle.sh-lock::after { background: #B35C3E; }
  /* F3 (E7): hollow counter and townsfolk health, muted warm ink panel. */
  #rsw-survival-hud .sh-hollow {
    display: none; align-items: center; justify-content: center; gap: 6px;
    padding: 6px 10px; border-radius: 10px;
    background: rgba(46, 43, 38, .82); border: 2px solid #B35C3E;
    color: #EDE3CC; font-family: 'Special Elite', 'Courier New', monospace;
    font-size: 12px; letter-spacing: .06em; text-align: center;
    box-shadow: 0 3px 0 rgba(46, 43, 38, .35);
  }
  #rsw-survival-hud .sh-hollow.sh-on { display: flex; }
  #rsw-survival-hud.sh-radio-on .sh-hollow { display: none; }
  /* F3 (E2): radio log lines in the letter sheet; the Day 3 call is locked. */
  #rsw-survival-hud .sh-letter-log { margin-top: 8px; display: flex; flex-direction: column; gap: 4px; }
  #rsw-survival-hud .sh-letter-log .sh-log-line {
    font-family: 'Special Elite', 'Courier New', monospace; font-size: 12.5px;
    color: #2E2B26; padding: 5px 8px; border-radius: 8px;
    border: 1.5px dashed rgba(46, 43, 38, .45); background: rgba(237, 227, 204, .65);
  }
  #rsw-survival-hud .sh-letter-log .sh-log-line.sh-log-heard { border-style: solid; }
  #rsw-survival-hud .sh-letter-log .sh-log-line.sh-log-live { border-color: #B35C3E; border-style: solid; }
  #rsw-survival-hud .sh-letter-log .sh-log-line.sh-log-locked { opacity: .72; font-style: italic; }
@media (max-height: 520px) {
  #rsw-survival-hud .sh-radio-card { top: calc(104px + env(safe-area-inset-top, 0px)); max-height: 180px; }
  #rsw-survival-hud .sh-arrival-panel, #rsw-survival-hud .sh-letter-panel { padding: 12px 14px; gap: 8px; }
  #rsw-survival-hud .sh-week { top: calc(104px + env(safe-area-inset-top, 0px)); width: 196px; }
}
#rsw-survival-hud .sh-error {
  position: absolute; left: 50%; bottom: 10px; transform: translateX(-50%);
  max-width: 90vw; padding: 5px 9px; font-size: 11px; font-weight: 700;
  color: #ffd4cc; background: rgba(120, 20, 10, .9); border-radius: 7px;
  display: none;
}
@media (max-width: 520px) {
  /* Portrait phone layout (360-430px): sign top-left (~118px), pause
     top-right, haul on its own row under pause, objective stack left of
     the right-hand button rail, needs above the pad. No two boxes share
     space even with all seven resources showing. */
  #rsw-survival-hud .sh-clock { padding: 4px 8px 5px 9px; column-gap: 6px; max-width: 124px; }
  #rsw-survival-hud .sh-day { font-size: 8.5px; }
  #rsw-survival-hud .sh-time { font-size: 19px; }
  #rsw-survival-hud .sh-phase { font-size: 11px; }
  #rsw-survival-hud .sh-haul { top: calc(60px + env(safe-area-inset-top, 0px));
    right: calc(10px + env(safe-area-inset-right, 0px)); gap: 5px; padding: 4px 7px 5px;
    max-width: calc(100vw - 20px); }
  #rsw-survival-hud .sh-item { min-width: 23px; }
  #rsw-survival-hud .sh-k { font-size: 8.5px; letter-spacing: .04em; }
  #rsw-survival-hud .sh-v { font-size: 14px; }
  #rsw-survival-hud .sh-objective { top: calc(106px + env(safe-area-inset-top, 0px));
    left: calc(50% - 34px); width: min(60vw, 300px); font-size: 12.5px; }
  #rsw-survival-hud .sh-goal { top: calc(152px + env(safe-area-inset-top, 0px));
    left: calc(50% - 34px); width: min(60vw, 300px); font-size: 11.5px; }
  #rsw-survival-hud .sh-raid { top: calc(184px + env(safe-area-inset-top, 0px));
    left: calc(50% - 34px); width: min(60vw, 300px); font-size: 11px; }
  #rsw-survival-hud .sh-needs { width: 168px; left: calc(10px + env(safe-area-inset-left, 0px));
    bottom: calc(76px + env(safe-area-inset-bottom, 0px)); padding: 6px 9px 7px; }
  #rsw-survival-hud .sh-need { grid-template-columns: 52px 1fr 24px; gap: 5px; font-size: 10px; }
  #rsw-survival-hud .sh-nk { letter-spacing: .03em; }
  #rsw-survival-hud .sh-nv { font-size: 11px; }
  #rsw-survival-hud .sh-storage {
  margin-top: 5px; padding-top: 4px; font-size: 10.5px; font-weight: 700;
  line-height: 1.35; color: #d9e2d5;
  border-top: 1px solid rgba(247, 241, 228, .16);
}
#rsw-survival-hud .sh-storage-cue { color: #ffb59d; }
#rsw-survival-hud .sh-prompt { bottom: calc(152px + env(safe-area-inset-bottom, 0px));
    max-width: min(68vw, 320px); font-size: 12.5px; }
  #rsw-survival-hud .sh-toast { top: 38%; max-width: min(76vw, 340px); }
  #rsw-survival-hud .sh-intro-title { font-size: 19px; }
}
@media (max-height: 520px) {
  /* Landscape phones: move the prompt clear of the pad and keep the toast
     below the top row so it cannot cover the objective or the prompt. */
  #rsw-survival-hud .sh-day, #rsw-survival-hud .sh-phase { font-size: 12px; }
  #rsw-survival-hud .sh-k { font-size: 10px; letter-spacing: .08em; }
  #rsw-survival-hud .sh-need { grid-template-columns: 54px 1fr 26px; font-size: 11px; }
  #rsw-survival-hud .sh-nk { letter-spacing: .03em; }
  #rsw-survival-hud .sh-nv { font-size: 11px; }
  #rsw-survival-hud .sh-clock { max-width: 124px; }
  #rsw-survival-hud .sh-time { font-size: 19px; }
  #rsw-survival-hud .sh-haul { top: calc(8px + env(safe-area-inset-top, 0px)); }
  #rsw-survival-hud .sh-objective { top: calc(56px + env(safe-area-inset-top, 0px)); left: calc(50% - 28px); width: min(52vw, 480px); font-size: 13px; }
  #rsw-survival-hud .sh-goal, #rsw-survival-hud .sh-raid { display: none !important; }
  /* Landscape: top-centre under the clock/haul row, clear of the objective,
     needs panel, Use button and touch pad. */
  #rsw-survival-hud .sh-storage {
  margin-top: 5px; padding-top: 4px; font-size: 10.5px; font-weight: 700;
  line-height: 1.35; color: #d9e2d5;
  border-top: 1px solid rgba(247, 241, 228, .16);
}
#rsw-survival-hud .sh-storage-cue { color: #ffb59d; }
#rsw-survival-hud .sh-prompt { top: calc(112px + env(safe-area-inset-top, 0px)); bottom: auto; font-size: 12.5px; }
  #rsw-survival-hud .sh-toast { top: 58%; max-width: 46vw; }
  #rsw-survival-hud .sh-needs { bottom: calc(94px + env(safe-area-inset-bottom, 0px)); }
  /* The intro card is modal for a few seconds; do not let the prompt or toast
     poke out behind it on a short screen. */
  #rsw-survival-hud.sh-intro-on .sh-prompt,
  #rsw-survival-hud.sh-intro-on .sh-toast { visibility: hidden; }
}
@media (max-width: 520px) and (min-height: 700px) {
  /* F10: portrait-phone radio cards (ending, council notice, Ruth reveal,
     bounty, toll seal) read in full at 390x844 with no inner scroll, clear of
     the stick, and every button >= 50 px. */
  #rsw-survival-hud .sh-radio-card { max-height: min(calc(100vh - 535px), 344px); gap: 4px; padding: 7px 11px; }
  #rsw-survival-hud .sh-radio-actions { position: static; padding: 4px 0 0; margin-bottom: 0; background: transparent; border-radius: 0; }
  #rsw-survival-hud .sh-radio-label { font-size: 15px; }
  #rsw-survival-hud .sh-radio-line { font-size: 16.5px; line-height: 1.12; }
  #rsw-survival-hud .sh-radio-body { font-size: 15px; line-height: 1.2; }
  #rsw-survival-hud .sh-radio-objective { font-size: 14.5px; line-height: 1.15; padding-top: 4px; }
  /* F11: the ending, epilogue and credits cards take the free height above
     the bottom edge (touch controls step aside while they are up), with the
     body in lines: no inner scroll and buttons >= 52 px at 390x844. */
  #rsw-survival-hud .sh-radio-card.sh-radio-tall {
    left: calc(8px + env(safe-area-inset-left, 0px));
    width: min(calc(100vw - 16px - env(safe-area-inset-left, 0px) - env(safe-area-inset-right, 0px)), 374px);
    max-height: calc(100vh - 170px - env(safe-area-inset-top, 0px));
    gap: 5px; padding: 9px 12px;
  }
  #rsw-survival-hud .sh-radio-card.sh-radio-tall .sh-radio-line { font-size: 18px; line-height: 1.12; }
  #rsw-survival-hud .sh-radio-card.sh-radio-tall .sh-radio-body { font-size: 13.5px; line-height: 1.22; white-space: pre-line; }
  #rsw-survival-hud .sh-radio-card.sh-radio-tall .sh-radio-objective { font-size: 13.5px; line-height: 1.15; padding-top: 4px; }
  #rsw-survival-hud .sh-radio-card.sh-radio-tall button { min-height: 52px; }
}
@media (prefers-reduced-motion: reduce) {
  #rsw-survival-hud .sh-panel, #rsw-survival-hud .sh-objective { transition: none; }
  #rsw-survival-hud .sh-need.sh-low .sh-fill { animation: none; }
}
@media (forced-colors: active) {
  #rsw-survival-hud .sh-panel, #rsw-survival-hud .sh-clock, #rsw-survival-hud .sh-week {
    background: Canvas; color: CanvasText; border: 1px solid CanvasText;
    forced-color-adjust: none;
  }
}
`;

function addStyle() {
  if (typeof document === 'undefined') return null;
  if (document.getElementById(STYLE_ID)) return document.getElementById(STYLE_ID);
  const style = document.createElement('style');
  style.id = STYLE_ID;
  style.textContent = CSS;
  (document.head || document.documentElement).appendChild(style);
  return style;
}

function make(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function pad2(n) {
  return String(n).padStart(2, '0');
}

function formatClock(seconds) {
  const s = Math.max(0, Math.ceil(Number(seconds) || 0));
  return Math.floor(s / 60) + ':' + pad2(s % 60);
}

function clamp01to100(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return 0;
  return Math.max(0, Math.min(100, Math.round(n)));
}

export function createSurvivalHud() {
  const api = {
    show() {}, hide() {}, isVisible() { return false; },
    setDay() {}, setClock() {}, setClockText() {}, setPhase() {},
    setNeeds() {}, setHaul() {}, setStorage() {}, setObjective() {}, setGoal() {}, setRaidLine() {}, prompt() {}, setWeek() {},
    toast() {}, intro() {}, destroy() {},
    arrival() {}, closeArrival() {}, letter() {}, closeLetter() {},
    radioCall() {}, closeRadioCall() {}, closeCards() {}, isCardOpen() { return false; },
    missionCard() {}, closeMissionCard() {}, isMissionCardOpen() { return false; }, isRadioCardOpen() { return false; },
    setHollow() {}, setDown() {}, hitEdge() {}, setReticle() {}, hideReticle() {},
  };

  if (typeof document === 'undefined') {
    return api;
  }

  let styleEl = null;
  let root = null;
  let errorEl = null;
  let mounted = false;
  const timers = new Set();
  let toastTimer = null;
  let introTimers = [];
  let arrivalCbs = {};
  let letterCbs = {};
  let radioCbs = {};
  let missionCbs = {};
  let radioTimer = null;

  function later(fn, ms) {
    const id = window.setTimeout(() => {
      timers.delete(id);
      try { fn(); } catch (err) { fail(err && err.message ? err.message : err); }
    }, ms);
    timers.add(id);
    return id;
  }

  function clearTimers() {
    for (const id of timers) window.clearTimeout(id);
    timers.clear();
  }

  function fail(message) {
    if (!root || !errorEl) return;
    errorEl.textContent = 'HUD error: ' + message;
    errorEl.style.display = 'block';
  }

  try {
    styleEl = addStyle();
    if (document.getElementById(ROOT_ID)) {
      document.getElementById(ROOT_ID).remove();
    }

    root = make('div');
    root.id = ROOT_ID;
    root.setAttribute('aria-hidden', 'true');

    // Top-left: day, clock, phase.
    const clock = make('div', 'sh-panel sh-clock');
    const dialEl = make('span','sh-dial'); dialEl.innerHTML='<svg viewBox="0 0 56 56"><g stroke="#2e2419" stroke-width="2"><path d="M28 5v5M28 46v5M5 28h5M46 28h5"/></g><path d="M28 28L18 38M28 28V15" stroke="#2e2419" stroke-width="3" stroke-linecap="round"/><circle cx="28" cy="28" r="3" fill="#b5502a"/></svg>';
    const dayEl = make('div', 'sh-day', 'DAY 1');
    const timeEl = make('div', 'sh-time', '4:00');
    timeEl.id = 'sh-time';
    const phaseEl = make('div', 'sh-phase');
    const dotEl = make('span', 'sh-dot');
    const phaseLabel = make('span', 'sh-phase-label', 'Dawn');
    phaseEl.append(dotEl, phaseLabel);
    clock.append(dialEl, timeEl, dayEl, phaseEl);

    // Top-right: haul.
    const haul = make('div', 'sh-panel sh-haul');
    const haulValues = {};
    const haulItems = {};
    const haulState = {};
    for (const [key, label] of [['wood', 'WOOD'], ['metal', 'METAL'], ['meds', 'MEDS'],
                                ['food', 'FOOD'], ['water', 'WATER'], ['fuel', 'FUEL'],
                                ['parts', 'PARTS']]) {
      const item = make('div', 'sh-item');
      const k = make('span', 'sh-k', label);
      const v = make('span', 'sh-v', '0');
      haulValues[key] = v;
      haulItems[key] = item;
      haulState[key] = 0;
      const ic=make('span','sh-ic'); ic.innerHTML=ICONS[key]||''; item.append(ic,k,v);
      haul.appendChild(item);
    }
    // F5: carried count + amount at risk, and the short "banked" flash.
    const haulRiskEl = make('div', 'sh-haul-risk');
    haulRiskEl.id = 'sh-haul-risk';
    haulRiskEl.textContent = 'HAUL 0 · AT RISK 0';
    const haulBankEl = make('div', 'sh-haul-bank');
    haulBankEl.id = 'sh-haul-bank';
    const yardEl = make('div', 'sh-yard');
    yardEl.id = 'sh-yard';
    haul.append(haulRiskEl, haulBankEl, yardEl);

    // Top-centre: objective, plus optional goal and raid lines below it.
    const objective = make('div', 'sh-objective');
    objective.id = 'sh-objective';
    const goalEl = make('div', 'sh-goal');
    goalEl.id = 'sh-goal';
    const raidEl = make('div', 'sh-raid');
    raidEl.id = 'sh-raid';

    // Bottom-left: needs.
    const needs = make('div', 'sh-panel sh-needs');
    const needRows = {};
    const NEED_LABELS = { health: 'HEALTH', stamina: 'STAMINA', hunger: 'HUNGER', thirst: 'THIRST' };
    for (const key of NEED_KEYS) {
      const row = make('div', 'sh-need');
      const label = make('span', 'sh-nk', NEED_LABELS[key]);
      const bar = make('div', 'sh-bar');
      const fill = make('div', 'sh-fill sh-' + key);
      const value = make('span', 'sh-nv', '100');
      bar.appendChild(fill);
      const nic=make('span','sh-nic'); nic.innerHTML=ICONS[key]||''; row.append(nic,label,bar,value);
      row.setAttribute('data-need', key);
      needs.appendChild(row);
      needRows[key] = { fill, value, el: row };
    }

    // Storage summary (backpack/trunk/crate + encumbrance + cues) rides
    // under the needs bars: one panel, no new screen real estate.
    const storageEl = make('div', 'sh-storage');
    storageEl.id = 'sh-storage';
    const storageLineEl = make('div', 'sh-storage-line');
    const storageCueEl = make('div', 'sh-storage-cue');
    storageEl.append(storageLineEl, storageCueEl);
    needs.appendChild(storageEl);

    // Bottom-centre: prompt.
    const promptEl = make('div', 'sh-panel sh-prompt');
    promptEl.id = 'sh-prompt';

    // Slice 2: one-week deadline counter (non-modal, non-interactive).
    // F3 (E7): hollow counter + townsfolk health line, shown only in the defend beat.
    const hollowEl = make('div', 'sh-hollow');
    hollowEl.id = 'sh-hollow';
    hollowEl.setAttribute('role', 'status');
    hollowEl.setAttribute('aria-live', 'polite');
    hollowEl.textContent = '';
    const weekEl = make('div', 'sh-week');
    weekEl.id = 'sh-week';
    const weekLabel = make('span', 'sh-week-k', 'ONE WEEK TO PREPARE');
    weekLabel.id = 'sh-week-label';
    const weekValue = make('span', 'sh-week-v', '');
    weekValue.id = 'sh-week-value';
    weekEl.append(weekLabel, weekValue);

    // Toast.
    const toastEl = make('div', 'sh-panel sh-toast');
    toastEl.id = 'sh-toast';

    // Intro card.
    const intro = make('div', 'sh-intro');
    const introPanel = make('div', 'sh-intro-panel');
    const introTitle = make('div', 'sh-intro-title', 'DAY 1');
    const introBody = make('div', 'sh-intro-body');
    introPanel.append(introTitle, introBody);
    intro.appendChild(introPanel);

    // Slice 1: arrival card (modal, one tap reads Ruth's letter).
    const arrival = make('div', 'sh-arrival');
    arrival.id = 'sh-arrival';
    arrival.setAttribute('role', 'dialog');
    arrival.setAttribute('aria-modal', 'true');
    arrival.setAttribute('aria-label', 'Arrival');
    const arrivalPanel = make('div', 'sh-arrival-panel');
    const arrivalTitle = make('div', 'sh-arrival-title');
    arrivalTitle.id = 'sh-arrival-title';
    const arrivalBody = make('div', 'sh-arrival-body');
    const arrivalActions = make('div', 'sh-arrival-actions');
    const arrivalReadBtn = make('button', 'sh-primary', 'Read Ruth\u2019s letter');
    arrivalReadBtn.type = 'button';
    arrivalReadBtn.id = 'sh-arrival-read';
    const arrivalDismissBtn = make('button', '', 'Ride on');
    arrivalDismissBtn.type = 'button';
    arrivalDismissBtn.id = 'sh-arrival-dismiss';
    arrivalActions.append(arrivalReadBtn, arrivalDismissBtn);
    arrivalPanel.append(arrivalTitle, arrivalBody, arrivalActions);
    arrival.appendChild(arrivalPanel);

    // Slice 1: Ruth's letter sheet (full text, scrollable, replay radio call).
    const letter = make('div', 'sh-letter');
    letter.id = 'sh-letter';
    letter.setAttribute('role', 'dialog');
    letter.setAttribute('aria-modal', 'true');
    letter.setAttribute('aria-label', 'Ruth\u2019s letter');
    const letterPanel = make('div', 'sh-letter-panel');
    const letterTitle = make('h2', 'sh-letter-title');
    letterTitle.id = 'sh-letter-title';
    letterTitle.style.margin = '0';
    const letterBody = make('div', 'sh-letter-body');
    letterBody.id = 'sh-letter-body';
    const letterCall = make('div', 'sh-letter-call');
    letterCall.id = 'sh-letter-call';
    const letterCallLabel = make('div', 'sh-letter-call-label');
    const letterCallLine = make('div', 'sh-letter-call-line', '\u2026help\u2026');
    const letterCallBody = make('div', 'sh-letter-call-body');
    const letterReplayBtn = make('button', '', 'Play call again');
    letterReplayBtn.type = 'button';
    letterReplayBtn.id = 'sh-letter-replay';
    letterCall.append(letterCallLabel, letterCallLine, letterCallBody, letterReplayBtn);
    const letterCloseBtn = make('button', 'sh-primary', 'Back to the road');
    letterCloseBtn.type = 'button';
    letterCloseBtn.id = 'sh-letter-close';
    // The call block scrolls with the letter body, so the close button stays
    // pinned at the bottom of a panel that fits 844 px with the longest letter.
    letterPanel.append(letterTitle, letterBody, letterCloseBtn);
    letter.appendChild(letterPanel);

    // Slice 1: radio call card (non-modal; clears stick, Go, Ollie, Use, pause).
    const radioCard = make('div', 'sh-radio-card');
    radioCard.id = 'sh-radio-card';
    radioCard.setAttribute('role', 'status');
    radioCard.setAttribute('aria-live', 'polite');
    const radioLabel = make('div', 'sh-radio-label');
    radioLabel.id = 'sh-radio-label';
    const radioLine = make('div', 'sh-radio-line', '\u2026help\u2026');
    const radioBody = make('div', 'sh-radio-body');
    const radioObjective = make('div', 'sh-radio-objective');
    radioObjective.id = 'sh-radio-objective';
    const radioActions = make('div', 'sh-radio-actions');
    const radioReplayBtn = make('button', '', 'Play call again');
    radioReplayBtn.type = 'button';
    radioReplayBtn.id = 'sh-radio-replay';
    const radioDismissBtn = make('button', '', 'Got it');
    radioDismissBtn.type = 'button';
    radioDismissBtn.id = 'sh-radio-dismiss';
    radioActions.append(radioReplayBtn, radioDismissBtn);
    radioCard.append(radioLabel, radioLine, radioBody, radioObjective, radioActions);

    // F2 completion card (modal, same overlay pattern as the arrival/letter
    // cards): kicker, title, one line, reward row (icons + counts), capability,
    // next ask, and two pinned buttons (Later, Continue).
    const mission = make('div', 'sh-mission');
    mission.id = 'sh-mission';
    mission.setAttribute('role', 'dialog');
    mission.setAttribute('aria-modal', 'true');
    mission.setAttribute('aria-label', 'Mission complete');
    const missionPanel = make('div', 'sh-mission-panel');
    const missionKicker = make('div', 'sh-mission-kicker', 'MISSION COMPLETE');
    missionKicker.id = 'sh-mission-kicker';
    const missionTitle = make('h2', 'sh-mission-title');
    missionTitle.id = 'sh-mission-title';
    missionTitle.style.margin = '0';
    const missionBody = make('div', 'sh-mission-body');
    missionBody.id = 'sh-mission-body';
    const missionLine = make('div', 'sh-mission-line');
    missionLine.id = 'sh-mission-line';
    const missionRewards = make('div', 'sh-mission-rewards');
    missionRewards.id = 'sh-mission-rewards';
    const missionCap = make('div', 'sh-mission-cap');
    missionCap.id = 'sh-mission-cap';
    const missionNext = make('div', 'sh-mission-next');
    missionNext.id = 'sh-mission-next';
    missionBody.append(missionLine, missionRewards, missionCap, missionNext);
    const missionActions = make('div', 'sh-mission-actions');
    const missionLaterBtn = make('button', '', 'Later');
    missionLaterBtn.type = 'button';
    missionLaterBtn.id = 'sh-mission-later';
    const missionContinueBtn = make('button', 'sh-primary', 'Continue');
    missionContinueBtn.type = 'button';
    missionContinueBtn.id = 'sh-mission-continue';
    missionActions.append(missionLaterBtn, missionContinueBtn);
    missionPanel.append(missionKicker, missionTitle, missionBody, missionActions);
    mission.appendChild(missionPanel);

    // A visible failure line, so a broken HUD is never silent on a phone.
    errorEl = make('div', 'sh-error');
    errorEl.style.display = 'none';

    clock.setAttribute('role', 'status');
    clock.setAttribute('aria-label', 'Day and time');
    haul.setAttribute('role', 'status');
    haul.setAttribute('aria-label', 'Carried resources');
    needs.setAttribute('role', 'status');
    needs.setAttribute('aria-label', 'Health, stamina, hunger and thirst');
    objective.setAttribute('role', 'status');
    promptEl.setAttribute('role', 'status');
    toastEl.setAttribute('role', 'status');
    toastEl.setAttribute('aria-live', 'polite');
    weekEl.setAttribute('role', 'status');
    weekEl.setAttribute('aria-live', 'polite');
    weekEl.setAttribute('aria-label', 'One-week deadline');
    root.append(clock, haul, objective, goalEl, raidEl, weekEl, hollowEl, needs, promptEl, toastEl, intro, radioCard, arrival, letter, mission, errorEl);
    document.body.appendChild(root);
    // F4a: hit edge flash, down readout and gun reticle ride on body (fixed).
    const edgeEl = make('div', '');
    edgeEl.id = 'rsw-hit-edge';
    edgeEl.setAttribute('aria-hidden', 'true');
    const downEl = make('div', '');
    downEl.id = 'rsw-down';
    downEl.setAttribute('role', 'status');
    downEl.setAttribute('aria-live', 'assertive');
    const reticleEl = make('div', '');
    reticleEl.id = 'rsw-reticle';
    reticleEl.setAttribute('aria-hidden', 'true');
    document.body.append(edgeEl, downEl, reticleEl);
    mounted = true;

    // Idle fade: panels recede after a stretch with no meaningful change.
    // The ticking clock does not count as change; a low need or low clock
    // is an alert and pins the HUD at full strength.
    let idleTimer = null;
    let alertOn = false;
    function armIdle() {
      if (idleTimer !== null) { window.clearTimeout(idleTimer); timers.delete(idleTimer); }
      idleTimer = later(() => {
        idleTimer = null;
        if (!alertOn) root.classList.add('sh-idle');
      }, IDLE_AFTER_MS);
    }
    function wake() {
      root.classList.remove('sh-idle');
      armIdle();
    }
    function setAlert(on) {
      alertOn = !!on;
      root.classList.toggle('sh-alert', alertOn);
      if (alertOn) root.classList.remove('sh-idle');
    }

    // ------------------------------------------------------------- controls --
    api.show = function show() {
      if (!mounted) return;
      root.classList.add('sh-on');
      root.setAttribute('aria-hidden', 'false');
      wake();
    };

    api.hide = function hide() {
      if (!mounted) return;
      api.closeCards();
      root.classList.remove('sh-on');
      root.setAttribute('aria-hidden', 'true');
      promptEl.classList.remove('sh-on');
      promptEl.textContent = '';
    };

    api.isVisible = function isVisible() {
      return mounted && root.classList.contains('sh-on');
    };

    api.setDay = function setDay(n) {
      if (!mounted) return;
      const day = Math.max(1, Math.round(Number(n) || 1));
      const text = 'DAY ' + day;
      if (dayEl.textContent !== text) { dayEl.textContent = text; wake(); }
    };

    api.setClock = function setClock(seconds) {
      if (!mounted) return;
      const s = Math.max(0, Number(seconds) || 0);
      timeEl.textContent = formatClock(s);
      const low = s <= LOW_CLOCK_SECONDS;
      if (low !== timeEl.classList.contains('sh-low')) {
        timeEl.classList.toggle('sh-low', low);
        setAlert(low || root.querySelector('.sh-need.sh-low') !== null);
        wake();
      }
    };

    api.setClockText = function setClockText(text) {
      if (!mounted) return;
      timeEl.textContent = text === undefined || text === null ? '' : String(text);
    };

    api.setPhase = function setPhase(name) {
      if (!mounted) return;
      const key = String(name || '').toLowerCase();
      const phase = PHASES[key] || PHASES.dawn;
      if (phaseLabel.textContent !== phase.label) wake();
      phaseLabel.textContent = phase.label;
      dotEl.style.background = phase.colour;
      dotEl.style.color = phase.colour;
      window.__rswSurvivalPhase = phase.label;
    };

    api.setNeeds = function setNeeds(values) {
      if (!mounted || !values) return;
      for (const key of NEED_KEYS) {
        if (!(key in values)) continue;
        const n = clamp01to100(values[key]);
        const row = needRows[key];
        if (row.value.textContent !== String(n)) wake();
        row.fill.style.width = n + '%';
        row.value.textContent = String(n);
        row.el.classList.toggle('sh-low', n < 30);
        row.el.setAttribute('aria-label', key + ' ' + n + ' of 100');
      }
      setAlert(timeEl.classList.contains('sh-low') ||
        NEED_KEYS.some((k) => needRows[k].el.classList.contains('sh-low')));
    };

    api.setHaul = function setHaul(values) {
      if (!mounted || !values) return;
      for (const key of Object.keys(haulValues)) {
        if (!(key in values)) continue;
        const n = Math.max(0, Math.round(Number(values[key]) || 0));
        if (haulState[key] !== n) wake();
        haulState[key] = n;
        haulValues[key].textContent = String(n);
        haulItems[key].classList.toggle('sh-zero', n === 0);
      }
      haul.setAttribute('aria-label', 'Carried: ' + Object.keys(haulState)
        .map((k) => k + ' ' + haulState[k]).join(', '));
    };

    api.setStorage = function setStorage(line, cue) {
      if (!mounted) return;
      const s = line === undefined || line === null ? '' : String(line).trim().slice(0, 110);
      const c = cue === undefined || cue === null ? '' : String(cue).trim().slice(0, 80);
      if (storageLineEl.textContent !== s) { storageLineEl.textContent = s; wake(); }
      if (storageCueEl.textContent !== c) { storageCueEl.textContent = c; wake(); }
      storageEl.style.display = s || c ? '' : 'none';
      storageEl.setAttribute('aria-label', [s, c].filter(Boolean).join('. '));
    };

    // F2: a mission plate passes the ask and the one next step (with its
    // distance) as a second line; plain callers keep the single string.
    api.setObjective = function setObjective(text, sub) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim();
      const subS = sub === undefined || sub === null ? '' : String(sub).trim();
      if (subS) {
        objective.textContent = '';
        objective.appendChild(make('span', 'sh-ask', s));
        objective.appendChild(make('span', 'sh-step', subS));
      } else {
        objective.textContent = s;
      }
      objective.classList.toggle('sh-on', (s + subS).length > 0);
      if (s || subS) wake();
    };

    api.setGoal = function setGoal(goal) {
      if (!mounted) return;
      let text = goal;
      if (goal && typeof goal === 'object') text = goal.text || goal.label || '';
      const s = text === undefined || text === null ? '' : String(text).trim().slice(0, 70);
      goalEl.textContent = s;
      goalEl.classList.toggle('sh-on', s.length > 0);
      if (s) wake();
    };

    api.setRaidLine = function setRaidLine(text) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim().slice(0, 80);
      raidEl.textContent = s;
      raidEl.classList.toggle('sh-on', s.length > 0);
      if (s) wake();
    };

    // Slice 2: one-week counter. Pass null to hide it outside the week beat.
    api.setWeek = function setWeek(info) {
      if (!mounted) return;
      if (!info || (!info.value && !info.text && !info.title) || info.hidden === true) {
        weekEl.classList.remove('sh-on', 'sh-week-up');
        return;
      }
      const title = info.title === undefined || info.title === null ? 'ONE WEEK TO PREPARE' : String(info.title);
      const value = info.value !== undefined && info.value !== null ? String(info.value) : String(info.text || '');
      const expired = !!info.expired;
      if (weekLabel.textContent !== title) weekLabel.textContent = title;
      if (weekValue.textContent !== value) { weekValue.textContent = value; wake(); }
      weekEl.classList.toggle('sh-week-up', expired);
      weekEl.classList.add('sh-on');
      weekEl.setAttribute('aria-label', (title + ': ' + value).trim());
    };

    // F3 (E7): "HALLOWS ×2 · TOWN 3/3". Pass null to hide it.
    api.setHollow = function setHollow(info) {
      if (!mounted) return;
      const text = info && info.text ? String(info.text) : '';
      if (!text) { hollowEl.classList.remove('sh-on'); return; }
      if (hollowEl.textContent !== text) hollowEl.textContent = text;
      hollowEl.classList.add('sh-on');
    };

    // F4a: red edge flash from the direction of the hit (deg = CSS gradient angle).
    api.hitEdge = function hitEdge(info) {
      if (!mounted) return;
      const deg = Math.round(Number(info && info.deg) || 0);
      edgeEl.style.background = 'linear-gradient(' + deg + 'deg, rgba(179, 92, 62, .62) 0%, rgba(179, 92, 62, .30) 20%, rgba(179, 92, 62, 0) 56%)';
      edgeEl.setAttribute('data-side', (info && info.side) || 'front');
      edgeEl.classList.remove('sh-on');
      void edgeEl.offsetWidth;
      edgeEl.classList.add('sh-on');
    };

    // F4a: two-second down readout. Pass null to clear it.
    api.setDown = function setDown(info) {
      if (!mounted) return;
      const text = info && info.text ? String(info.text) : '';
      if (!text) { downEl.classList.remove('sh-on'); downEl.textContent = ''; return; }
      if (downEl.textContent !== text) downEl.textContent = text;
      downEl.classList.add('sh-on');
    };

    // F4a: reticle follows the soft-locked target (or sits mid-screen).
    api.setReticle = function setReticle(pos) {
      if (!mounted) return;
      if (!pos || !Number.isFinite(Number(pos.x)) || !Number.isFinite(Number(pos.y))) {
        reticleEl.classList.remove('sh-on', 'sh-lock');
        return;
      }
      reticleEl.style.transform = 'translate(' + Math.round(pos.x) + 'px,' + Math.round(pos.y) + 'px)';
      reticleEl.classList.toggle('sh-lock', !!pos.locked);
      reticleEl.classList.add('sh-on');
    };
    api.hideReticle = function hideReticle() {
      if (!mounted) return;
      reticleEl.classList.remove('sh-on', 'sh-lock');
    };

    let bankFlashTimer = 0;
    // F5: carried haul and what is at risk if the player goes down or a raid hits.
    api.setHaulRisk = function setHaulRisk(info) {
      if (!mounted) return;
      const carried = Math.max(0, Math.round(Number(info && info.carried) || 0));
      const atRisk = Math.max(0, Math.round(Number(info && info.atRisk) || 0));
      const text = 'HAUL ' + carried + ' · AT RISK ' + atRisk;
      if (haulRiskEl.textContent !== text) haulRiskEl.textContent = text;
      haulRiskEl.classList.toggle('sh-risk-on', atRisk > 0);
    };
    // F5: short "banked" flash when the player stashes the haul.
    // F6: yard status line (fence count, lights, door condition) while on the lot.
    api.setYard = function setYard(text) {
      if (!mounted) return;
      const t = text ? String(text) : '';
      if (yardEl.textContent !== t) yardEl.textContent = t;
    };
    api.bankedFlash = function bankedFlash(info) {
      if (!mounted) return;
      const text = info && info.text ? String(info.text) : '';
      if (!text) return;
      haulBankEl.textContent = text;
      haulBankEl.classList.add('sh-on');
      if (bankFlashTimer) clearTimeout(bankFlashTimer);
      bankFlashTimer = setTimeout(() => { bankFlashTimer = 0; haulBankEl.classList.remove('sh-on'); }, 1800);
      wake();
    };

    api.prompt = function prompt(text) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim();
      promptEl.textContent = s;
      promptEl.classList.toggle('sh-on', s.length > 0);
      if (s) wake();
    };

    api.toast = function toast(text, seconds, opts) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim();
      if (toastTimer !== null) {
        window.clearTimeout(toastTimer);
        timers.delete(toastTimer);
        toastTimer = null;
      }
      // F16: a notice toast (save recovery / migration) reads in full: wide box,
      // no two-line clamp. Cleared as soon as any other toast takes the slot.
      const notice = !!(opts && opts.notice);
      if (!s) {
        toastEl.classList.remove('sh-on');
        toastEl.classList.remove('sh-toast-notice');
        return;
      }
      toastEl.classList.toggle('sh-toast-notice', notice);
      toastEl.textContent = s;
      toastEl.classList.add('sh-on');
      wake();
      toastTimer = later(() => {
        toastEl.classList.remove('sh-on');
        toastTimer = null;
      }, Math.max(0.3, Number(seconds) || 2) * 1000);
    };

    api.intro = function introCard({ title, lines, seconds } = {}) {
      if (!mounted) return;
      introTitle.textContent = title ? String(title) : 'DAY 1';
      introBody.textContent = '';
      const list = Array.isArray(lines) ? lines : (lines ? [lines] : []);
      for (const line of list) {
        const p = make('div', 'sh-intro-line', line);
        introBody.appendChild(p);
      }
      for (const id of introTimers) {
        window.clearTimeout(id);
        timers.delete(id);
      }
      introTimers = [];
      introPanel.classList.remove('sh-fade');
      intro.classList.add('sh-on');
      root.classList.add('sh-intro-on');
      const ms = Math.max(0.8, Number(seconds) || 5) * 1000;
      introTimers.push(later(() => introPanel.classList.add('sh-fade'), Math.max(200, ms - 450)));
      introTimers.push(later(() => {
        intro.classList.remove('sh-on');
        introPanel.classList.remove('sh-fade');
        root.classList.remove('sh-intro-on');
        introTimers = [];
      }, ms));
    };

    // ---------------------------------------------------- Slice 1 story cards --
    function syncCardClass() {
      const open = arrival.classList.contains('sh-on') || letter.classList.contains('sh-on') || mission.classList.contains('sh-on');
      root.classList.toggle('sh-card-on', open);
    }
    function fillLines(container, lines, cls) {
      container.textContent = '';
      const list = Array.isArray(lines) ? lines : (lines ? [lines] : []);
      for (const line of list) container.appendChild(make('div', cls, line));
    }
    function safeCall(fn) {
      if (typeof fn !== 'function') return;
      try { fn(); } catch (err) { fail(err && err.message ? err.message : String(err)); }
    }
    function focusEl(el) {
      try { if (el && el.focus) el.focus({ preventScroll: true }); } catch (e) { /* focus is best effort */ }
    }

    api.arrival = function arrivalCard({ title, lines, readLabel, dismissLabel, onRead, onDismiss } = {}) {
      if (!mounted) return;
      arrivalTitle.textContent = title ? String(title) : 'DAY 1 \u00b7 THE QUIET';
      fillLines(arrivalBody, lines, 'sh-arrival-line');
      arrivalReadBtn.textContent = readLabel ? String(readLabel) : 'Read Ruth\u2019s letter';
      arrivalDismissBtn.textContent = dismissLabel ? String(dismissLabel) : 'Ride on';
      arrivalCbs = { onRead, onDismiss };
      letter.classList.remove('sh-on');
      arrival.classList.add('sh-on');
      syncCardClass();
      wake();
      focusEl(arrivalReadBtn);
    };

    api.closeArrival = function closeArrival() {
      if (!mounted) return;
      arrival.classList.remove('sh-on');
      arrivalCbs = {};
      syncCardClass();
    };

    api.letter = function letterCard({ title, lines, call, upcoming, closeLabel, replayLabel, onReplay, onClose } = {}) {
      if (!mounted) return;
      arrival.classList.remove('sh-on');
      letterTitle.textContent = title ? String(title) : 'Ruth Bell\u2019s letter';
      fillLines(letterBody, lines, 'sh-letter-line');
      letterBody.appendChild(letterCall);
      const hasCall = !!(call && (call.body || call.line));
      letterCall.hidden = !hasCall;
      letterCall.style.display = hasCall ? '' : 'none';
      if (hasCall) {
        letterCallLabel.textContent = call.title || 'BAG RADIO \u00b7 STATIC';
        letterCallLine.textContent = call.line || '\u2026help\u2026';
        letterCallBody.textContent = call.body || '';
      }
      // F3 (E2): the radio log. Day 1 shows the Day 3 call as a locked line so
      // the player knows the voice comes back.
      const oldLog = letterBody.querySelector('.sh-letter-log');
      if (oldLog) oldLog.remove();
      const logLines = Array.isArray(upcoming) ? upcoming : [];
      if (logLines.length) {
        const logEl = make('div', 'sh-letter-log');
        logEl.id = 'sh-letter-log';
        for (const e of logLines) {
          const row = make('div', 'sh-log-line sh-log-' + (e.status || 'heard'));
          row.dataset.radioId = e.id || '';
          row.dataset.radioStatus = e.status || 'heard';
          row.textContent = (e.label || e.title || '') + (e.status === 'locked' ? ' \u00b7 locked' : e.status === 'live' ? ' \u00b7 on air' : ' \u00b7 heard');
          logEl.appendChild(row);
        }
        letterBody.appendChild(logEl);
      }
      letterReplayBtn.textContent = replayLabel ? String(replayLabel) : 'Play call again';
      letterCloseBtn.textContent = closeLabel ? String(closeLabel) : 'Back to the road';
      letterCbs = { onReplay, onClose };
      letterBody.scrollTop = 0;
      letter.classList.add('sh-on');
      syncCardClass();
      wake();
      focusEl(letterCloseBtn);
    };

    api.closeLetter = function closeLetter() {
      if (!mounted) return;
      letter.classList.remove('sh-on');
      letterCbs = {};
      syncCardClass();
    };

    api.radioCall = function radioCall({ title, label, line, body, objective, seconds, replayLabel, dismissLabel, onReplay, onDismiss, replay, variant } = {}) {
      if (!mounted) return;
      const tall = variant === 'tall';
      radioCard.classList.toggle('sh-radio-tall', tall);
      try { document.body.classList.toggle('ending-open', tall); } catch (e) {}
      radioCard.scrollTop = 0;
      radioLabel.textContent = (title || label || 'BAG RADIO \u00b7 STATIC') + (replay ? ' \u00b7 REPLAY' : '');
      radioLine.textContent = line || '\u2026help\u2026';
      radioBody.textContent = body || '';
      radioObjective.textContent = objective ? ('OBJECTIVE: ' + objective) : '';
      radioObjective.style.display = objective ? '' : 'none';
      radioReplayBtn.textContent = replayLabel ? String(replayLabel) : 'Play call again';
      // Cards with no replay callback (sighting, sabotage note) show Got it only.
      radioReplayBtn.style.display = typeof onReplay === 'function' ? '' : 'none';
      radioDismissBtn.textContent = dismissLabel ? String(dismissLabel) : 'Got it';
      radioCbs = { onReplay, onDismiss };
      if (radioTimer !== null) {
        window.clearTimeout(radioTimer);
        timers.delete(radioTimer);
        radioTimer = null;
      }
      root.classList.add('sh-radio-on');
      radioCard.classList.add('sh-on');
      wake();
      radioTimer = later(() => {
        radioTimer = null;
        const cb = radioCbs.onDismiss;
        radioCard.classList.remove('sh-on');
        radioCard.classList.remove('sh-radio-tall');
        root.classList.remove('sh-radio-on');
        try { document.body.classList.remove('ending-open'); } catch (e) {}
        radioCbs = {};
        if (cb) safeCall(cb);
      }, Math.max(0.5, Number(seconds) || 9) * 1000);
    };

    api.closeRadioCall = function closeRadioCall() {
      if (!mounted) return;
      if (radioTimer !== null) {
        window.clearTimeout(radioTimer);
        timers.delete(radioTimer);
        radioTimer = null;
      }
      radioCard.classList.remove('sh-on');
      radioCard.classList.remove('sh-radio-tall');
      root.classList.remove('sh-radio-on');
      try { document.body.classList.remove('ending-open'); } catch (e) {}
      radioCbs = {};
    };

    // F2 completion card. reward: {items:[{key,label,count}], recipes, trust,
    // capability, story}. nextAsk is the next beat's ask (or null).
    api.missionCard = function missionCard({ kicker, title, line, reward, nextLabel, nextAsk, continueLabel, laterLabel, onContinue, onLater } = {}) {
      if (!mounted) return;
      missionKicker.textContent = kicker ? String(kicker) : 'MISSION COMPLETE';
      missionTitle.textContent = title ? String(title) : '';
      missionLine.textContent = line ? String(line) : '';
      missionLine.style.display = line ? '' : 'none';
      missionRewards.textContent = '';
      const row = reward && typeof reward === 'object' ? reward : {};
      for (const it of Array.isArray(row.items) ? row.items : []) {
        const chip = make('span', 'sh-mission-chip');
        const ic = make('span', 'sh-ic');
        ic.innerHTML = ICONS[it.key] || ICONS.junk;
        chip.append(ic, make('span', 'sh-mission-chip-t', (Number(it.count) || 0) + ' ' + (SHORT_LABEL[it.key] || it.key)));
        chip.dataset.reward = it.key;
        missionRewards.appendChild(chip);
      }
      missionRewards.style.display = missionRewards.children.length ? '' : 'none';
      if (row.capability) {
        missionCap.textContent = '';
        missionCap.style.display = '';
        const ic = make('span', 'sh-ic');
        ic.innerHTML = ICONS.recipe;
        const tx = make('span');
        tx.appendChild(make('span', 'sh-mission-cap-k', 'UNLOCKED'));
        tx.appendChild(make('span', '', String(row.capability)));
        missionCap.append(ic, tx);
      } else {
        missionCap.textContent = '';
        missionCap.style.display = 'none';
      }
      if (nextAsk) {
        missionNext.textContent = '';
        missionNext.style.display = '';
        missionNext.appendChild(make('b', '', nextLabel ? String(nextLabel) : 'NEXT'));
        missionNext.appendChild(make('span', '', String(nextAsk)));
      } else {
        missionNext.textContent = '';
        missionNext.style.display = 'none';
      }
      missionLaterBtn.textContent = laterLabel ? String(laterLabel) : 'Later';
      missionContinueBtn.textContent = continueLabel ? String(continueLabel) : 'Continue';
      missionCbs = { onContinue, onLater };
      missionBody.scrollTop = 0;
      mission.classList.add('sh-on');
      syncCardClass();
      wake();
      focusEl(missionContinueBtn);
    };

    api.closeMissionCard = function closeMissionCard() {
      if (!mounted) return;
      missionCbs = {};
      mission.classList.remove('sh-on');
      syncCardClass();
    };

    api.isMissionCardOpen = function isMissionCardOpen() {
      return !!(mounted && mission.classList.contains('sh-on'));
    };

    api.isRadioCardOpen = function isRadioCardOpen() {
      return !!(mounted && radioCard.classList.contains('sh-on'));
    };

    api.closeCards = function closeCards() {
      if (!mounted) return;
      api.closeArrival();
      api.closeLetter();
      api.closeMissionCard();
      api.closeRadioCall();
    };

    api.isCardOpen = function isCardOpen() {
      return !!(mounted && root.classList.contains('sh-card-on'));
    };

    arrivalReadBtn.addEventListener('click', () => {
      const cb = arrivalCbs.onRead;
      if (cb) safeCall(cb);
    });
    arrivalDismissBtn.addEventListener('click', () => {
      const cb = arrivalCbs.onDismiss;
      api.closeArrival();
      if (cb) safeCall(cb);
    });
    letterCloseBtn.addEventListener('click', () => {
      const cb = letterCbs.onClose;
      api.closeLetter();
      if (cb) safeCall(cb);
    });
    letterReplayBtn.addEventListener('click', () => {
      const cb = letterCbs.onReplay;
      api.closeLetter();
      if (cb) safeCall(cb);
    });
    radioReplayBtn.addEventListener('click', () => {
      const cb = radioCbs.onReplay;
      if (cb) safeCall(cb);
    });
    radioDismissBtn.addEventListener('click', () => {
      const cb = radioCbs.onDismiss;
      api.closeRadioCall();
      if (cb) safeCall(cb);
    });
    missionContinueBtn.addEventListener('click', () => {
      const cb = missionCbs.onContinue;
      api.closeMissionCard();
      if (cb) safeCall(cb);
    });
    missionLaterBtn.addEventListener('click', () => {
      const cb = missionCbs.onLater;
      api.closeMissionCard();
      if (cb) safeCall(cb);
    });

    api.destroy = function destroy() {
      if (!mounted) return;
      clearTimers();
      mounted = false;
      root.remove();
      root = null;
      try { if (bankFlashTimer) { clearTimeout(bankFlashTimer); bankFlashTimer = 0; } edgeEl.remove(); downEl.remove(); reticleEl.remove(); } catch (e) { /* ignore */ }
      if (styleEl && styleEl.parentNode) styleEl.parentNode.removeChild(styleEl);
      styleEl = null;
      errorEl = null;
      try { delete window.__rswSurvivalPhase; } catch (e) { /* ignore */ }
    };

    // Default state: the first day, dawn, a readable day clock and a full belly.
    api.setDay(1);
    api.setClockText('06:00');
    api.setPhase('Dawn');
    api.setNeeds({ health: 100, stamina: 100, hunger: 80, thirst: 80 });
    api.setHaul({ wood: 0, metal: 0, meds: 0, food: 0, water: 0, fuel: 0, parts: 0 });
  } catch (err) {
    const message = err && err.message ? err.message : String(err);
    if (root && errorEl) {
      fail(message);
    } else if (document.body) {
      const fallback = make('div', 'sh-error', 'HUD error: ' + message);
      fallback.style.cssText = 'position:fixed;left:50%;bottom:10px;transform:translateX(-50%);' +
        'z-index:30;padding:5px 9px;font:700 11px system-ui;color:#ffd4cc;' +
        'background:rgba(120,20,10,.92);border-radius:7px;pointer-events:none';
      document.body.appendChild(fallback);
    }
  }

  return api;
}

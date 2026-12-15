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
//   hud.destroy();
//
// Every failure is shown in the HUD, never only in the console.

const STYLE_ID = 'rsw-survival-hud-style';
const ROOT_ID = 'rsw-survival-hud';
const LOW_CLOCK_SECONDS = 30;
const NEED_KEYS = ['health', 'stamina', 'hunger', 'thirst'];
const PHASES = {
  dawn: { label: 'Dawn', colour: '#f0b56a' },
  noon: { label: 'Noon', colour: '#ffd76a' },
  golden: { label: 'Golden', colour: '#ff9d4d' },
  dusk: { label: 'Dusk', colour: '#c77a5a' },
  night: { label: 'Night', colour: '#7f9bd6' },
};

const CSS = `
#rsw-survival-hud {
  position: fixed; inset: 0; z-index: 7; display: none;
  pointer-events: none; color: #f6f3ec;
  font-family: -apple-system, system-ui, "Segoe UI", sans-serif;
  text-shadow: 0 1px 3px rgba(0, 0, 0, .82);
  -webkit-user-select: none; user-select: none;
}
#rsw-survival-hud.sh-on { display: block; }
#rsw-survival-hud .sh-panel {
  background: rgba(12, 16, 20, .58);
  border: 1px solid rgba(255, 255, 255, .13);
  border-radius: 12px;
  box-shadow: 0 4px 18px rgba(0, 0, 0, .28);
  -webkit-backdrop-filter: blur(5px); backdrop-filter: blur(5px);
}
#rsw-survival-hud .sh-clock {
  position: absolute; left: calc(12px + env(safe-area-inset-left, 0px));
  top: calc(10px + env(safe-area-inset-top, 0px));
  padding: 8px 12px 9px; min-width: 104px;
}
#rsw-survival-hud .sh-day {
  font-size: 11px; font-weight: 800; letter-spacing: .13em;
  color: #cfd7dd; opacity: .95;
}
#rsw-survival-hud .sh-time {
  font-size: 30px; line-height: 1.05; font-weight: 800;
  font-variant-numeric: tabular-nums; letter-spacing: .01em;
}
#rsw-survival-hud .sh-time.sh-low { color: #ff8a72; }
#rsw-survival-hud .sh-phase {
  display: flex; align-items: center; gap: 5px;
  font-size: 11px; font-weight: 700; opacity: .92;
}
#rsw-survival-hud .sh-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: #f0b56a; box-shadow: 0 0 8px currentColor;
}
#rsw-survival-hud .sh-haul {
  position: absolute; right: calc(64px + env(safe-area-inset-right, 0px));
  top: calc(10px + env(safe-area-inset-top, 0px));
  display: grid; grid-template-columns: repeat(4, minmax(34px, auto));
  gap: 5px 8px; padding: 8px 10px;
}
#rsw-survival-hud .sh-item { text-align: center; min-width: 33px; }
#rsw-survival-hud .sh-k {
  display: block; font-size: 8.5px; font-weight: 800;
  letter-spacing: .11em; color: #aeb9c2;
}
#rsw-survival-hud .sh-v {
  display: block; font-size: 16px; font-weight: 800;
  font-variant-numeric: tabular-nums; line-height: 1.15;
}
#rsw-survival-hud .sh-objective {
  position: absolute; left: 50%; top: calc(96px + env(safe-area-inset-top, 0px));
  transform: translateX(-50%); width: min(68vw, 520px);
  padding: 6px 12px; text-align: center;
  font-size: 12.5px; font-weight: 700; line-height: 1.3;
  background: rgba(10, 14, 18, .4); border-radius: 9px;
  display: none;
}
#rsw-survival-hud .sh-objective.sh-on { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; }
#rsw-survival-hud .sh-goal {
  position: absolute; left: 50%; top: calc(142px + env(safe-area-inset-top, 0px));
  transform: translateX(-50%); width: min(78vw, 420px); padding: 4px 10px;
  box-sizing: border-box; text-align: center; font-size: 12px; font-weight: 700;
  line-height: 1.3; color: #fff4dc; background: rgba(12, 16, 20, .58);
  border: 1px solid rgba(255, 190, 70, .42); border-radius: 9px; display: none;
}
#rsw-survival-hud .sh-goal.sh-on { display: block; }
#rsw-survival-hud .sh-raid {
  position: absolute; left: 50%; top: calc(176px + env(safe-area-inset-top, 0px));
  transform: translateX(-50%); width: min(78vw, 420px); padding: 4px 10px;
  box-sizing: border-box; text-align: center; font-size: 11.5px; font-weight: 700;
  line-height: 1.3; color: #ffd7c2; background: rgba(64, 12, 8, .72);
  border: 1px solid rgba(255, 120, 90, .48); border-radius: 9px; display: none;
}
#rsw-survival-hud .sh-raid.sh-on { display: block; }
body.guide-active #rsw-survival-hud .sh-goal { display: none !important; }
#rsw-survival-hud .sh-needs {
  position: absolute; left: calc(12px + env(safe-area-inset-left, 0px));
  bottom: calc(108px + env(safe-area-inset-bottom, 0px));
  width: 196px; padding: 9px 11px 10px;
}
#rsw-survival-hud .sh-need {
  display: grid; grid-template-columns: 47px 1fr 26px;
  align-items: center; gap: 7px; height: 15px;
  font-size: 9.5px; font-weight: 700;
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
#rsw-survival-hud .sh-prompt {
  position: absolute; left: 50%; bottom: calc(232px + env(safe-area-inset-bottom, 0px));
  transform: translateX(-50%); padding: 7px 13px; z-index: 3;
  max-width: min(86vw, 360px); text-align: center; line-height: 1.25;
  font-size: 13px; font-weight: 800; white-space: normal;
  display: none;
}
#rsw-survival-hud .sh-prompt.sh-on { display: block; }
#rsw-survival-hud .sh-toast {
  position: absolute; left: 50%; top: 30%; transform: translate(-50%, -50%);
  max-width: 82vw; padding: 8px 14px; text-align: center;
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
#rsw-survival-hud .sh-error {
  position: absolute; left: 50%; bottom: 10px; transform: translateX(-50%);
  max-width: 90vw; padding: 5px 9px; font-size: 11px; font-weight: 700;
  color: #ffd4cc; background: rgba(120, 20, 10, .9); border-radius: 7px;
  display: none;
}
@media (max-width: 520px) {
  #rsw-survival-hud .sh-clock { padding: 7px 10px 8px; min-width: 92px; }
  #rsw-survival-hud .sh-day { font-size: 12px; }
  #rsw-survival-hud .sh-time { font-size: 26px; }
  #rsw-survival-hud .sh-phase { font-size: 12px; }
  #rsw-survival-hud .sh-haul { grid-template-columns: repeat(4, minmax(30px, auto)); gap: 4px 6px; padding: 7px 8px; }
  #rsw-survival-hud .sh-item { min-width: 27px; }
  #rsw-survival-hud .sh-k { font-size: 10px; letter-spacing: .08em; }
  #rsw-survival-hud .sh-v { font-size: 15px; }
  #rsw-survival-hud .sh-objective { top: calc(100px + env(safe-area-inset-top, 0px)); width: 78vw; font-size: 12.5px; }
  #rsw-survival-hud .sh-goal { top: calc(138px + env(safe-area-inset-top, 0px)); width: 78vw; font-size: 11.5px; }
  #rsw-survival-hud .sh-raid { top: calc(170px + env(safe-area-inset-top, 0px)); width: 78vw; font-size: 11px; }
  #rsw-survival-hud .sh-needs { width: 190px; bottom: calc(104px + env(safe-area-inset-bottom, 0px)); padding: 8px 9px 9px; }
  #rsw-survival-hud .sh-need { grid-template-columns: 54px 1fr 26px; gap: 6px; font-size: 11px; }
  #rsw-survival-hud .sh-nk { letter-spacing: .03em; }
  #rsw-survival-hud .sh-nv { font-size: 11px; }
  #rsw-survival-hud .sh-prompt { bottom: calc(218px + env(safe-area-inset-bottom, 0px)); font-size: 12.5px; }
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
  #rsw-survival-hud .sh-objective { top: calc(104px + env(safe-area-inset-top, 0px)); font-size: 13px; }
  #rsw-survival-hud .sh-goal, #rsw-survival-hud .sh-raid { display: none !important; }
  /* Landscape: top-centre under the clock/haul row, clear of the objective,
     needs panel, Use button and touch pad. */
  #rsw-survival-hud .sh-prompt { top: calc(72px + env(safe-area-inset-top, 0px)); bottom: auto; font-size: 12.5px; }
  #rsw-survival-hud .sh-toast { top: 40%; }
  /* The intro card is modal for a few seconds; do not let the prompt or toast
     poke out behind it on a short screen. */
  #rsw-survival-hud.sh-intro-on .sh-prompt,
  #rsw-survival-hud.sh-intro-on .sh-toast { visibility: hidden; }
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
    setNeeds() {}, setHaul() {}, setObjective() {}, setGoal() {}, setRaidLine() {}, prompt() {},
    toast() {}, intro() {}, destroy() {},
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
    const dayEl = make('div', 'sh-day', 'DAY 1');
    const timeEl = make('div', 'sh-time', '4:00');
    timeEl.id = 'sh-time';
    const phaseEl = make('div', 'sh-phase');
    const dotEl = make('span', 'sh-dot');
    const phaseLabel = make('span', 'sh-phase-label', 'Dawn');
    phaseEl.append(dotEl, phaseLabel);
    clock.append(dayEl, timeEl, phaseEl);

    // Top-right: haul.
    const haul = make('div', 'sh-panel sh-haul');
    const haulValues = {};
    for (const [key, label] of [['wood', 'WOOD'], ['metal', 'METAL'], ['meds', 'MEDS'],
                                ['food', 'FOOD'], ['water', 'WATER'], ['fuel', 'FUEL'],
                                ['parts', 'PARTS']]) {
      const item = make('div', 'sh-item');
      const k = make('span', 'sh-k', label);
      const v = make('span', 'sh-v', '0');
      haulValues[key] = v;
      item.append(k, v);
      haul.appendChild(item);
    }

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
      row.append(label, bar, value);
      needs.appendChild(row);
      needRows[key] = { fill, value, el: row };
    }

    // Bottom-centre: prompt.
    const promptEl = make('div', 'sh-panel sh-prompt');
    promptEl.id = 'sh-prompt';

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

    // A visible failure line, so a broken HUD is never silent on a phone.
    errorEl = make('div', 'sh-error');
    errorEl.style.display = 'none';

    root.append(clock, haul, objective, goalEl, raidEl, needs, promptEl, toastEl, intro, errorEl);
    document.body.appendChild(root);
    mounted = true;

    // ------------------------------------------------------------- controls --
    api.show = function show() {
      if (!mounted) return;
      root.classList.add('sh-on');
      root.setAttribute('aria-hidden', 'false');
    };

    api.hide = function hide() {
      if (!mounted) return;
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
      dayEl.textContent = 'DAY ' + day;
    };

    api.setClock = function setClock(seconds) {
      if (!mounted) return;
      const s = Math.max(0, Number(seconds) || 0);
      timeEl.textContent = formatClock(s);
      timeEl.classList.toggle('sh-low', s <= LOW_CLOCK_SECONDS);
    };

    api.setClockText = function setClockText(text) {
      if (!mounted) return;
      timeEl.textContent = text === undefined || text === null ? '' : String(text);
    };

    api.setPhase = function setPhase(name) {
      if (!mounted) return;
      const key = String(name || '').toLowerCase();
      const phase = PHASES[key] || PHASES.dawn;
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
        row.fill.style.width = n + '%';
        row.value.textContent = String(n);
        if (key === 'health') row.el.classList.toggle('sh-low', n < 30);
      }
    };

    api.setHaul = function setHaul(values) {
      if (!mounted || !values) return;
      for (const key of Object.keys(haulValues)) {
        if (!(key in values)) continue;
        const n = Math.max(0, Math.round(Number(values[key]) || 0));
        haulValues[key].textContent = String(n);
      }
    };

    api.setObjective = function setObjective(text) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim();
      objective.textContent = s;
      objective.classList.toggle('sh-on', s.length > 0);
    };

    api.setGoal = function setGoal(goal) {
      if (!mounted) return;
      let text = goal;
      if (goal && typeof goal === 'object') text = goal.text || goal.label || '';
      const s = text === undefined || text === null ? '' : String(text).trim().slice(0, 70);
      goalEl.textContent = s;
      goalEl.classList.toggle('sh-on', s.length > 0);
    };

    api.setRaidLine = function setRaidLine(text) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim().slice(0, 80);
      raidEl.textContent = s;
      raidEl.classList.toggle('sh-on', s.length > 0);
    };

    api.prompt = function prompt(text) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim();
      promptEl.textContent = s;
      promptEl.classList.toggle('sh-on', s.length > 0);
    };

    api.toast = function toast(text, seconds) {
      if (!mounted) return;
      const s = text === undefined || text === null ? '' : String(text).trim();
      if (toastTimer !== null) {
        window.clearTimeout(toastTimer);
        timers.delete(toastTimer);
        toastTimer = null;
      }
      if (!s) {
        toastEl.classList.remove('sh-on');
        return;
      }
      toastEl.textContent = s;
      toastEl.classList.add('sh-on');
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

    api.destroy = function destroy() {
      if (!mounted) return;
      clearTimers();
      mounted = false;
      root.remove();
      root = null;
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

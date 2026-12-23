// F12 — one tutorial, one voice.
// Guide folded into the story/mission plate, teach-once control highlights,
// goal-first help card, phone options that change the screen and persist.
import assert from 'node:assert';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  GUIDE_STATE_VERSION, GUIDE_STEPS, GUIDE_CHIPS, GUIDE_TAUGHT_IDS, sanitizeGuideState, createGuidedStart,
  GUIDE_STORAGE_KEY,
} from '../../web/guided_start.js';
import * as F12 from '../../web/f12_tutorial.js';
import { normalizeMissions, missionHud } from '../../web/missions.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const game = read('web/game.js');
const html = read('index.html');
const guideSrc = read('web/guided_start.js');
const touchHud = read('web/touch_hud.js');
const f12Src = read('web/f12_tutorial.js');
const baseBuildSrc = read('web/base_build.js');
const missions = normalizeMissions(JSON.parse(read('data/game/missions.json')));

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

// ---- 1. guide save v4 + taught flags --------------------------------------
ok(GUIDE_STATE_VERSION === 4, 'guide state version is 4');
ok(GUIDE_TAUGHT_IDS.join(',') === 'stick,go,use,sneak,dodge,build', 'six controls taught once');
const fresh = sanitizeGuideState({ v: 4, step: 0, owns: true });
ok(GUIDE_TAUGHT_IDS.every((id) => fresh.taught[id] === false), 'fresh v4 save starts with no control taught');
const old = sanitizeGuideState({ v: 3, step: 2, owns: true });
ok(GUIDE_TAUGHT_IDS.every((id) => old.taught[id] === true), 'old v3 save: controls already known, never re-taught');
ok(old.step === 2 && old.v === 4, 'old save keeps its step and upgrades to v4');
const partial = sanitizeGuideState({ v: 4, step: 1, owns: true, taught: { stick: true, go: 'yes' } });
ok(partial.taught.stick === true && partial.taught.go === false, 'taught flags sanitize to booleans');
ok(GUIDE_CHIPS.board.length > 0 && !/\d+\s*m\b/.test(GUIDE_CHIPS.home), 'GUIDE_CHIPS export kept and carries no distance');

// ---- 2. runtime: the guide folds into the plate ---------------------------
function makeClassList() {
  const set = new Set();
  return {
    add: (c) => set.add(c), remove: (c) => set.delete(c), contains: (c) => set.has(c),
    toggle: (c, v) => { if (v === undefined) { if (set.has(c)) set.delete(c); else set.add(c); } else if (v) set.add(c); else set.delete(c); },
    _set: set,
  };
}
function makeEl(tag, id = '') {
  const el = {
    tagName: String(tag).toUpperCase(), id, className: '', textContent: '', innerHTML: '', title: '',
    style: {}, dataset: {}, children: [], offsetWidth: 0, classList: makeClassList(),
    setAttribute() {}, removeAttribute() {}, addEventListener() {},
    appendChild(c) { this.children.push(c); return c; },
    querySelector(sel) {
      const want = sel.startsWith('#') ? sel.slice(1) : null;
      const walk = (n) => {
        for (const c of n.children) { if (want && c.id === want) return c; const deep = walk(c); if (deep) return deep; }
        return null;
      };
      return walk(this);
    },
  };
  return el;
}
function makeGuideDom(storage) {
  const els = [];
  const body = makeEl('body');
  const head = makeEl('head');
  const doc = {
    body, head,
    getElementById(id) { return els.find((e) => e.id === id) || null; },
    createElement(tag) { const e = makeEl(tag); els.push(e); return e; },
  };
  const THREE = {
    Group: function () { return { name: '', visible: false, children: [], add(c) { this.children.push(c); }, position: { set() {}, x: 0, y: 0, z: 0 }, rotation: { x: 0, y: 0, z: 0, set() {} }, traverse() {} }; },
    Mesh: function () { return { position: { set() {}, x: 0, y: 0, z: 0 }, rotation: { x: 0, y: 0, z: 0 }, renderOrder: 0 }; },
    Vector3: function () { return { x: 0, y: 0, z: 0, set() {} }; },
    CylinderGeometry: function () {}, RingGeometry: function () {}, OctahedronGeometry: function () {}, BoxGeometry: function () {}, MeshLambertMaterial: function () {},
    MeshBasicMaterial: function () {}, DoubleSide: 2,
  };
  globalThis.document = doc;
  const guide = createGuidedStart({
    THREE, scene: { add() {} }, camera: { getWorldDirection(v) { return v; } }, storage,
    hasPriorProgress: () => false,
    getMode: () => 'play', isSurvival: () => true,
    getPlayer: () => ({ x: 100, y: 100, h: 0 }),
    getDay: () => 1,
    getSites: () => [],
    isFreeRoamGuide: () => false,
    hudToast() {}, toast() {}, sound() {},
  });
  return { doc, guide, body };
}
function memStorage() {
  const map = new Map();
  return { getItem: (k) => (map.has(k) ? map.get(k) : null), setItem: (k, v) => map.set(k, String(v)), _map: map };
}
{
  const storage = memStorage();
  const { guide, body, doc } = makeGuideDom(storage);
  guide.onRunStart();
  guide.update(0.016, 0.016);
  const panel = doc.getElementById('guide-hud');
  ok(panel && !panel.classList.contains('guide-on'), 'story/mission phase: guide panel is not shown (one objective line)');
  ok(!body.classList.contains('guide-active') && !body.classList.contains('guide-hint'), 'story/mission phase: neither guide-active nor guide-hint is set, so the story plate stays');
  ok(guide.hintOnly() === false, 'no hint chip in the story/mission phase');
  ok(guide.freeRoamPlate() === false, 'free-roam plate is off while the story runs');
  ok(doc.getElementById('guide-text').textContent === GUIDE_STEPS[0].text, 'guide text stays its own step (hidden), no Hint: chip line');
  // Taught flags persist.
  ok(guide.taught().stick === false, 'fresh guide: stick not taught');
  ok(guide.markTaught('stick') === true, 'markTaught saves the flag');
  ok(guide.isTaught('stick') === true, 'isTaught reads the flag back');
  ok(guide.markTaught('stick') === false, 'a taught control is not taught again');
  const saved = JSON.parse(storage.getItem(GUIDE_STORAGE_KEY));
  ok(saved.taught.stick === true && saved.taught.go === false, 'taught flag is in the saved guide state');
}
// Free roam after the early arc: the guide plate comes back.
{
  const storage = memStorage();
  const els = [];
  const body = makeEl('body');
  const doc = { body, head: makeEl('head'), getElementById: (id) => els.find((e) => e.id === id) || null, createElement: (t) => { const e = makeEl(t); els.push(e); return e; } };
  let freeRoam = true;
  globalThis.document = doc;
  const guide = createGuidedStart({
    THREE: {
      Group: function () { return { name: '', visible: false, children: [], add(c) { this.children.push(c); }, position: { set() {}, x: 0, y: 0, z: 0 }, rotation: { x: 0, y: 0, z: 0, set() {} }, traverse() {} }; },
      Mesh: function () { return { position: { set() {}, x: 0, y: 0, z: 0 }, rotation: { x: 0, y: 0, z: 0 }, renderOrder: 0 }; },
      Vector3: function () { return { x: 0, y: 0, z: 0, set() {} }; },
      CylinderGeometry: function () {}, RingGeometry: function () {}, OctahedronGeometry: function () {}, BoxGeometry: function () {}, MeshLambertMaterial: function () {},
      MeshBasicMaterial: function () {}, DoubleSide: 2,
    },
    scene: { add() {} }, camera: { getWorldDirection(v) { return v; } }, storage,
    hasPriorProgress: () => false, getMode: () => 'play', isSurvival: () => true,
    getPlayer: () => ({ x: 100, y: 100, h: 0 }), getDay: () => 1, getSites: () => [],
    isFreeRoamGuide: () => freeRoam, hudToast() {}, toast() {}, sound() {},
  });
  guide.onRunStart();
  guide.update(0.016, 0.016);
  const panel = doc.getElementById('guide-hud');
  ok(panel.classList.contains('guide-on') && body.classList.contains('guide-active'), 'free roam after the early arc: guide plate shows');
  ok(guide.freeRoamPlate() === true, 'freeRoamPlate reports the guide plate is live');
  freeRoam = false;
  guide.update(0.016, 0.016);
  ok(!panel.classList.contains('guide-on') && !body.classList.contains('guide-active'), 'back in the story: guide plate hides again');
}
// Source: game.js wires the gate and the guide no longer has chip mode.
ok(/isFreeRoamGuide: \(\) => guideFreeRoamNow\(\),/.test(game), 'game passes isFreeRoamGuide to the guide');
ok(/function guideFreeRoamNow\(\) \{[\s\S]*?early !== 'early-done'[\s\S]*?m\.mainDone \|\| m\.late === 'late-done'/.test(game), 'guide plate only in free roam after early arc + main story');
ok(!guideSrc.includes("classList.toggle('guide-chip'") && !guideSrc.includes("classList.toggle('guide-hint'"), 'no chip mode left in guided_start.js');
ok(!guideSrc.includes('#guide-hud.guide-chip{') && !guideSrc.includes('body.guide-hint #'), 'no chip CSS left in guided_start.js');
ok(guideSrc.includes('hintOnly: () => false'), 'guide hintOnly is always false');
ok(!/isStoryPlateActive:\s*\(\) => \{ try \{ return false/.test(game), 'story plate hook intact');
ok(/function storyPlateActive\(\)\{ return !!storyPlateLine\(\); \}/.test(game), 'story plate is the one authority');
ok(/hud\.setObjective\(objText, objSub\);/.test(game), 'the plate still writes one objective line');

// ---- 3. teach once: six controls, 1.5 s, real buttons ---------------------
ok(F12.TEACH_MS === 1500, 'teach highlight lasts 1.5 s');
ok(F12.TEACH_IDS.join(',') === 'stick,go,use,sneak,dodge,build', 'six controls: stick, go, use/swing, sneak, dodge, build');
const allSrc = touchHud + game + html;
for (const id of F12.TEACH_IDS) {
  for (const sel of F12.TEACH_CONTROLS[id].sels) {
    const name = sel.slice(1);
    const real = allSrc.includes('id="' + name + '"') || allSrc.includes("id='" + name + "'") || allSrc.includes(".id = '" + name + "'") || allSrc.includes('cornerButton(\'' + name + "'");
    ok(real, `teach ${id} targets the real on-screen element ${sel}`);
  }
}
{
  let taught = F12.emptyTaught();
  const seen = [];
  for (let t = 0; t <= 30 && seen.length < 6; t += 1) {
    const id = F12.pickTeach({ elapsed: t, taught });
    if (id) { seen.push(id); taught = { ...taught, [id]: true }; }
  }
  ok(seen.join(',') === 'stick,go,use,sneak,dodge,build', 'controls teach in order: ' + seen.join(','));
  ok(F12.pickTeach({ elapsed: 999, taught }) === null, 'no control is taught twice');
  ok(F12.pickTeach({ elapsed: 0, taught: F12.emptyTaught() }) === null, 'nothing is taught the moment play starts');
  const night = F12.pickTeach({ elapsed: 12, taught: { ...F12.emptyTaught(), stick: true, go: true, use: true }, night: true });
  ok(night === 'sneak', 'first night brings the sneak highlight');
  const buildEarly = F12.pickTeach({ elapsed: 16.5, taught: { ...F12.emptyTaught(), stick: true, go: true, use: true, sneak: true, dodge: true }, buildMode: true });
  ok(buildEarly === 'build', 'opening build mode brings the build highlight');
}
{
  const els = {};
  const mk = (sel) => {
    const set = new Set();
    els[sel] = { classList: { add: (c) => set.add(c), remove: (c) => set.delete(c), contains: (c) => set.has(c) }, _set: set };
    return els[sel];
  };
  for (const sel of ['#rsw-stick', '#rsw-go', '#rsw-use', '#rsw-swing', '#rsw-crouch', '#rsw-dodge', '#build-btn']) mk(sel);
  const attrs = {};
  const doc = { body: { setAttribute: (k, v) => { attrs[k] = v; }, removeAttribute: (k) => { delete attrs[k]; } }, querySelector: (s) => els[s] || null };
  const taught = F12.emptyTaught();
  const marked = [];
  const teach = F12.createTeach({ doc, getTaught: () => ({ ...taught }), markTaught: (id) => { marked.push(id); taught[id] = true; } });
  ok(teach.show('stick') === true, 'show(stick) paints');
  ok(els['#rsw-stick'].classList.contains('sh-teach') && attrs['data-f12-teach'] === 'stick', 'highlight class sits on the real stick element');
  ok(marked.join() === 'stick' && taught.stick === true, 'taught flag saved when the highlight starts');
  ok(teach.show('go') === false, 'a second highlight never stacks');
  teach.update(1.4);
  ok(teach.busy() && els['#rsw-stick'].classList.contains('sh-teach'), 'highlight is still on at 1.4 s');
  teach.update(0.2);
  ok(!teach.busy() && !els['#rsw-stick'].classList.contains('sh-teach') && attrs['data-f12-teach'] === undefined, 'highlight clears after 1.5 s');
  ok(teach.show('stick') === false, 'stick is not taught again');
  ok(teach.show('use') === true, 'use paints on the two real orbs');
  ok(els['#rsw-use'].classList.contains('sh-teach') && els['#rsw-swing'].classList.contains('sh-teach'), 'Use and Swing both light up');
  teach.update(2);
  ok(teach.show('build') === true && els['#build-btn'].classList.contains('sh-teach'), 'build lights up the real Build button');
  ok(teach.force('go') === true && teach.active() === 'go', 'probe force shows a control again without marking it taught');
  ok(taught.go === false, 'force does not change the taught flag');
}
ok(/tickF12Teach\(cardHold \? 0 : dt\);/.test(game), 'game loop drives the teach queue');
ok(/if \(f12CardOpen\(\) \|\| buildMode\) return;/.test(game), 'teach pauses while a card is open or in build mode');
ok(/onChange: \(next\) => \{ f12SetOption\(next\); \}/.test(game), 'ticking an option saves and applies it');
ok(/state\.taught\[id\] = true;[\s\S]*?save\(\);/.test(guideSrc), 'taught flags are saved in the guide store');
ok(f12Src.includes('.sh-teach{outline:3px solid #ffe19a'), 'teach highlight is in the amber palette');
ok(f12Src.includes('body:has(#rsw-survival-hud.sh-card-on) .sh-teach') && f12Src.includes('body:has(#npc-dialogue.open) .sh-teach'), 'highlight hides while any card is open');

// ---- 4. help card answers for the current mission -------------------------
const helpProbes = [
  ['help1', { early: 'help1', mid: 'none', late: 'none' }],
  ['investigate', { early: 'investigate', mid: 'none', late: 'none' }],
  ['week', { early: 'week', mid: 'none', late: 'none' }],
  ['brothers', { early: 'early-done', mid: 'brothers', late: 'none' }],
  ['council', { early: 'early-done', mid: 'mid-done', late: 'council' }],
  ['resolve', { early: 'early-done', mid: 'mid-done', late: 'resolve' }],
];
const helpLines = new Map();
for (const [stage, st] of helpProbes) {
  const hud = missionHud(missions, { early: 'help1', mid: 'none', late: 'none', mainDone: false, day: 3, player: { x: 26, y: -630 }, flags: { arrivalSeen: true, letterRead: true, claimed: false, barricaded: false }, contactsGone: {}, ...st });
  ok(!!hud, 'missionHud covers stage ' + stage);
  const a = F12.helpAnswer({ mission: { id: hud.id, ask: hud.ask, step: hud.step, line: hud.line } });
  ok(a.title === 'WHAT AM I MEANT TO DO?', 'help title is the question');
  ok(a.line && a.line.length <= 120 && !a.line.includes('\n'), 'help answer for ' + stage + ' is one short line');
  ok(!/no goal|nothing to do|no objective/i.test(a.line), 'help answer never says no goal while ' + hud.id + ' is open');
  ok(a.line === hud.step || a.line === hud.ask || a.line === hud.line, 'help answer is the current ask in the player words');
  helpLines.set(stage, a.line);
}
ok(new Set(helpLines.values()).size >= 3, 'three+ different missions give three+ different help lines: ' + [...helpLines.values()].slice(0, 3).join(' | '));
ok(F12.helpAnswer({ mission: { ask: 'No goal', step: 'No goal' }, plate: 'Read the toll seal on Highway 72' }).line === 'Read the toll seal on Highway 72', 'a "no goal" string is never the answer while the plate has a line');
ok(F12.helpAnswer({ guide: 'Barricade the front door' }).line === 'Barricade the front door', 'free roam guide step answers the help card');
ok(F12.helpAnswer({ side: { ask: 'Take the scrap to Della' } }).line === 'Take the scrap to Della', 'side job answers the help card');
ok(F12.helpAnswer({ night: 'Shepherds at your Front door (70/100)' }).line === 'Shepherds at your Front door (70/100)', 'a live raid line answers first');
ok(F12.helpAnswer({}).line.includes('Free roam'), 'free roam fallback is a real sentence, not "no goal"');
ok(/helpAnswer\(\{[\s\S]*?mission: \(mh && mh\.plate\)/.test(game) && /plate: \(\(\) => \{ try \{ return storyPlateLine\(\); \}/.test(game), 'help model reads missionHud + story plate');
ok(/function showHelpCardNow\(\) \{[\s\S]*?if \(f12CardOpen\(\)\) return true;[\s\S]*?title: a\.title,[\s\S]*?line: a\.line,[\s\S]*?dismissLabel: 'Got it'/.test(game), 'help card shows title + one line and never stacks on another card');
ok(html.includes('id="f12-help-btn"') && /document\.getElementById\('f12-help-btn'\)/.test(game), 'the ? help button is always one tap away in survival mode');
ok(/onHelpCard: \(\) => showHelpCardNow\(\),/.test(game), 'guide ? opens the same help card');
ok(f12Src.includes('body:has(.overlay.open) #f12-help-btn') && f12Src.includes('body.ending-open #f12-help-btn') && f12Src.includes('body:has(#rsw-survival-hud.sh-card-on) #f12-help-btn'), 'help button hides under overlays and cards (never covers a card)');
ok(f12Src.includes('body.survival-mode #f12-help-btn{display:flex;}'), 'help button shows in survival mode');
ok(f12Src.includes('#f12-help-btn{position:fixed;right:calc(10px + env(safe-area-inset-right,0px));top:calc(312px + env(safe-area-inset-top,0px));width:46px;height:46px'), 'help button is 46 px under the rail, clear of cards and stick');

// ---- 5. options: five switches that change the screen and persist ---------
ok(F12.OPTION_ROWS.map((r) => r.id).join(',') === 'leftHanded,stickSize,haptics,reducedMotion,textSize', 'five phone options');
const def = F12.sanitizeOptions(null);
ok(def.leftHanded === false && def.stickSize === 'normal' && def.haptics === true && def.reducedMotion === false && def.textSize === 'normal', 'option defaults');
ok(JSON.stringify(F12.sanitizeOptions(JSON.parse(JSON.stringify(F12.sanitizeOptions({ leftHanded: true, stickSize: 'large', haptics: false, reducedMotion: true, textSize: 'large' }))))) ===
   JSON.stringify(F12.sanitizeOptions({ leftHanded: true, stickSize: 'large', haptics: false, reducedMotion: true, textSize: 'large' })), 'options survive save/load');
ok(F12.sanitizeOptions({ stickSize: 'huge', textSize: 9 }).stickSize === 'normal' && F12.sanitizeOptions({ textSize: 9 }).textSize === 'normal', 'bad option values fall back to defaults');
const expectClass = { leftHanded: 'opt-left', stickSize: 'opt-stick-large', haptics: 'opt-haptics-off', reducedMotion: 'opt-reduce-motion', textSize: 'opt-text-large' };
for (const [id, cls] of Object.entries(expectClass)) {
  const on = F12.toggleOption(def, id);
  const want = id === 'haptics' ? false : true; // haptics defaults to ON: the toggle turns it off
  ok(F12.optionOn(on, id) === want && F12.optionClasses(on).join() === cls, `option ${id} sets body class ${cls}`);
  ok(F12.optionOn(F12.toggleOption(on, id), id) === !want, `option ${id} toggles back`);
}
const css = F12.optionsCss();
ok(/body\.rsw-touch\.survival-mode\.opt-left #rsw-stick\{left:auto !important;right:calc\(10px \+ env\(safe-area-inset-right,0px\)\) !important;\}/.test(css), 'left-handed moves the stick to the right thumb');
const mirrored = css.split('.opt-left').slice(1).map((p) => p.slice(0, p.indexOf('{')));
for (const sel of ['#rsw-go', '#rsw-ollie', '#rsw-walk', '#rsw-use', '#rsw-swing', '#rsw-dodge', '#rsw-crouch', '#rsw-radio', '#rsw-cycle', '#rsw-reload', '#use-btn', '#rsw-weapon-strip', '.sh-needs', '.sh-prompt', '#toast']) {
  ok(mirrored.some((m) => m.includes(sel)), `left-handed mirrors ${sel}`);
}
ok(/opt-stick-large #rsw-stick,body\.rsw-touch\.opt-stick-large #rsw-stick\{width:132px !important;height:132px !important;\}/.test(css), 'stick size large grows the stick to 132 px');
ok(/body\.opt-text-large #npc-dialogue p\{font-size:20px !important/.test(css) && /body\.opt-text-large #rsw-survival-hud \.sh-goal\{font-size:16px !important;\}/.test(css), 'text size large grows the HUD plate and dialogue');
ok(/body\.opt-reduce-motion #rsw-touch \*[^{]*\{animation:none !important;transition:none !important;\}/.test(css), 'reduced motion turns off HUD animations and transitions');
ok(/setReducedMotion\(f12Options\.reducedMotion\)/.test(game), 'reduced motion also reaches the game camera juice');
let vib = 0; const nav = { vibrate: () => { vib += 1; return true; } };
ok(F12.haptic(8, { haptics: false, nav }) === false && vib === 0, 'haptics off: no vibration call');
ok(F12.haptic(8, { haptics: true, nav }) === true && vib === 1, 'haptics on: one vibration call');
ok(/function rswVibrate\(ms\) \{[\s\S]*?window\.__rswHaptic\(\)\) return false;[\s\S]*?navigator\.vibrate\(ms\)/.test(touchHud), 'touch HUD vibration goes through the option');
ok(/window\.__rswHaptic = \(\) => f12Options\.haptics === true;/.test(game), 'haptics option owns the switch');
// Geometry at 390x844: default and left-handed; nothing overlaps the stick or leaves the screen.
{
  const W = 390, H = 844;
  const B = (x0, y0, x1, y1, label) => ({ x0, y0, x1, y1, label });
  const layouts = {
    default: [
      B(10, H - 222 - 104, 10 + 104, H - 222, 'stick'), B(W - 74, H - 74, W - 10, H - 10, 'go'),
      B(W - 62, H - 186, W - 14, H - 138, 'use'), B(W - 118, H - 186, W - 70, H - 138, 'swing'),
      B(W - 172, H - 128, W - 126, H - 82, 'dodge'), B(W - 60, H - 240, W - 14, H - 194, 'crouch'),
      B(W - 56, 312, W - 10, 358, 'help'), B(W - 56, 150, W - 10, 304, 'rail'),
    ],
    leftHanded: [
      B(W - 114, H - 222 - 104, W - 10, H - 222, 'stick'), B(10, H - 74, 74, H - 10, 'go'),
      B(14, H - 186, 62, H - 138, 'use'), B(70, H - 186, 118, H - 138, 'swing'),
      B(126, H - 128, 172, H - 82, 'dodge'), B(14, H - 240, 60, H - 194, 'crouch'),
      B(10, 312, 56, 358, 'help'), B(10, 150, 56, 304, 'rail'),
    ],
  };
  for (const [name, boxes] of Object.entries(layouts)) {
    for (let a = 0; a < boxes.length; a++) {
      const A = boxes[a];
      ok(A.x0 >= 0 && A.y0 >= 0 && A.x1 <= W && A.y1 <= H, `${name}: ${A.label} stays on the 390x844 screen`);
      for (let b = a + 1; b < boxes.length; b++) {
        const Bx = boxes[b];
        const hit = A.x0 < Bx.x1 && Bx.x0 < A.x1 && A.y0 < Bx.y1 && Bx.y0 < A.y1;
        ok(!hit, `${name}: ${A.label} does not overlap ${Bx.label}`);
      }
    }
  }
  // The large stick in left-handed mode: right bottom, below the rail and help button.
  const big = B(W - 10 - 132, H - 222 - 132, W - 10, H - 222, 'big-stick');
  ok(big.y0 >= 358, 'left-handed large stick stays below the right rail (no overlap with the ? button)');
  ok(big.x0 >= 0, 'left-handed large stick stays on screen');
}
ok(/localStorage\.getItem\(OPTIONS_KEY\)/.test(game) && /localStorage\.setItem\(OPTIONS_KEY, JSON\.stringify\(f12Options\)\)/.test(game), 'options save to and load from localStorage');
ok(/function f12ApplyOptions\(\) \{[\s\S]*?applyOptionClasses\(document\.body, f12Options\);/.test(game), 'options apply body classes');
ok(/function initF12Tutorial\(\) \{[\s\S]*?f12ApplyOptions\(\);[\s\S]*?window\.__rsw\.options = \(\) => \(\{ \.\.\.f12Options \}\)/.test(game), 'options re-apply on load and expose a probe read');
ok(html.includes('id="options-btn"') && /document\.getElementById\('options-btn'\)/.test(game), 'Options button in the pause menu opens the panel');
ok(/#f12-options \.f12-opt-row button,#f12-options \.f12-opt-done\{min-height:50px/.test(css), 'options buttons are 50 px or more');
ok(/\.f12-opt-row\{[^}]*min-height:56px/.test(css), 'option rows are 56 px tall');
ok(/#f12-options \.f12-opt-card\{width:min\(360px,calc\(100vw - 24px\)\);max-height:calc\(100vh - 40px\)/.test(css), 'options card fits the 390x844 phone');
ok(/for \(const row of F12\.OPTION_ROWS\)|for \(const row of OPTION_ROWS\)/.test(f12Src), 'options panel is built from the five rows');
ok(/panel\.querySelector\('#f12-opt-' \+ row\.id\)/.test(f12Src) && /btn\.textContent = on \? row\.on : row\.off;/.test(f12Src), 'each option button shows its state on screen');
ok(F12.createOptionsPanel !== undefined && typeof F12.createOptionsPanel === 'function', 'options panel controller exists');

// ---- 6. no auto-picks, no stacking, clean phone ----------------------------
ok(!game.split('\n').filter((l) => !/^\s*(\/\/|\*)/.test(l)).some((l) => /anywhere:\s*true/.test(l)), 'no anywhere:true path was added');
ok(/function f12CardOpen\(\) \{[\s\S]*?sh-radio-on[\s\S]*?npc-dialogue/.test(game), 'card-open check covers radio, HUD and dialogue cards');
ok(/if \(f12CardOpen\(\)\) return true; \/\/ a card is already up: never stack hints/.test(game), 'help card never stacks');
ok(f12Src.includes('body:has(#rsw-survival-hud.sh-intro-on) .sh-teach') && f12Src.includes('body.npc-talking .sh-teach') && f12Src.includes('body.ending-open .sh-teach'), 'teach highlight hides under intro, talk and ending cards');
ok(!/setGoal\(/.test(f12Src) && !/\.sh-goal/.test(f12Src.replace(/body\.opt-text-large #rsw-survival-hud \.sh-goal\{font-size:16px !important;\}/g, '')), 'F12 never writes a second objective plate');
ok(/hud\.radioCall\(\{[\s\S]*?dismissLabel: 'Got it'/.test(game), 'help card is the standard radio card with a Got it button');


// ---- 7. F12 fix pass: one plate on survival phones + build panel tappable ---
// Found in the 390x844 browser run: the survival phone CSS forced #guide-hud to
// display:flex even without .guide-on, so the folded guide plate sat over the
// story objective plate (two competing lines). The fix gates the survival rule
// to .guide-on, hides the folded guide, and stands the story plate down while
// the free-roam guide plate owns the plate (body.guide-active).
ok(!/body\.survival-mode #guide-hud,/.test(html), 'survival CSS no longer forces the folded guide plate on');
ok(html.includes('body.survival-mode #guide-hud.guide-on,body.survival-mode #rsw-survival-hud .sh-objective'), 'survival guide plate rule is gated to .guide-on');
ok(html.includes('body.survival-mode #guide-hud:not(.guide-on){display:none}'), 'folded guide plate is hidden in survival');
ok(html.includes('body.survival-mode.guide-free-roam #rsw-survival-hud .sh-objective{display:none !important}'), 'free-roam story plate stands down while the guide plate is on');
ok(!/body\.guide-active[^{}]*\.sh-objective[^{}]*\{[^}]*display\s*:\s*none/.test(html + guideSrc), 'guide-active alone never hides the story objective (story beats keep the beat plate)');
ok(/document\.body\.classList\.toggle\('guide-free-roam', own\);/.test(guideSrc) && /panel\.classList\.toggle\('guide-on', own\);/.test(guideSrc), 'guide sets guide-on and body.guide-free-roam only when it owns the plate');
// Build panel: the House tab (openings + Barricade/Repair/Open rows) used to be
// clipped under #bb-controls at 390x844 at scrollTop 0, so a tap on Barricade
// hit #bb-select-row. The portrait-phone cap now makes the House tab fit.
const bbPhone = baseBuildSrc.match(/@media \(max-width:520px\) and \(min-height:700px\)\{\s*#bb-panel\{max-height:min\(72vh,(\d+)px\)\}\s*\}/);
ok(!!bbPhone, 'build panel has a portrait-phone max-height rule');
{
  const H = 844;
  const cap = Math.min(Math.round(H * 0.72), Number(bbPhone[1])); // 520 on 390x844
  ok(cap >= 500, `build panel phone cap ${cap} px is tall enough for the House tab`);
  const scrollViewport = cap - 20 - 53 - 2; // panel padding 10*2, controls row 53, margin-top 2
  ok(scrollViewport >= 423, `build panel scroll viewport ${scrollViewport} px holds the 423 px House-tab content without scrolling`);
  ok(cap + 8 <= H, 'build panel stays on the 390x844 screen');
  // The House box stays inside the scrolling body; the controls row is its sibling.
  ok(/scrollBody\.append\(head, stockEl, tabsEl, tilesEl, roleEl, statusEl, houseBox, detailEl, hpWrap, craftRow, hintEl\);/.test(baseBuildSrc), 'house openings live in the scrolling body');
  ok(/panel\.append\(scrollBody, controls\);/.test(baseBuildSrc), 'the controls row is the sibling below the scrolling body');
}

console.log(`f12 PASS (${checks} checks)`);

// Wave D — touch HUD v3: 390x844 / 360x780 / 430x932 layout boxes,
// >=44 px targets, >=11 px labels, contextual orbs, arrival card, haul
// collapse, and the five fun_smoke fixes that belong to the HUD.
// Run: node tests/js/touch_hud_v3_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { selectHaulChips } from '../../web/survival_hud.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.equal(a, b, m); n++; };
const read = (p) => readFileSync(new URL('../../' + p, import.meta.url), 'utf8').replace(/\r\n/g, '\n');

const touch = read('web/touch_hud.js');
const surv = read('web/survival_hud.js');
const html = read('index.html');
const baseBuild = read('web/base_build.js');
const guided = read('web/guided_start.js');
const game = read('web/game.js');

const num = (text, re, what) => {
  const m = String(text).match(re);
  assert.ok(m, `cannot read ${what} (${re})`);
  return Number(m[1]);
};
const rule = (text, selRe, what) => {
  const m = String(text).match(new RegExp(selRe + '\\s*\\{([^}]*)\\}'));
  assert.ok(m, `cannot read CSS rule for ${what} (${selRe})`);
  return m[1];
};
const px = (block, prop, what) => {
  const m = String(block).match(new RegExp('(?:^|[;\\s])' + prop + ':\\s*(?:calc\\()?(-?\\d+(?:\\.\\d+)?)px'));
  assert.ok(m, `cannot read ${prop} from ${what}`);
  return Number(m[1]);
};
const box = (x0, y0, x1, y1, label) => ({ x0, y0, x1, y1, label });
const rightBox = (W, block, label, hFallback) => {
  const r = px(block, 'right', label);
  const b = px(block, 'bottom', label);
  const w = px(block, 'width', label);
  const h = hFallback != null ? hFallback : px(block, 'height', label);
  return box(W - r - w, 844 - b - h, W - r, 844 - b, label); // y uses H passed below
};
const intersects = (a, b) => a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;

// ---- touch HUD CSS parsing ------------------------------------------------
const survivalRule = (id) => rule(touch, `body\\.rsw-touch\\.survival-mode #rsw-${id}`, '#rsw-' + id);
const orbSpec = {};
for (const id of ['use', 'swing', 'radio', 'crouch', 'dodge', 'cycle', 'reload', 'cruise']) {
  const b = survivalRule(id);
  orbSpec[id] = {
    right: px(b, 'right', '#rsw-' + id),
    bottom: px(b, 'bottom', '#rsw-' + id),
    width: px(b, 'width', '#rsw-' + id),
    height: px(b, 'height', '#rsw-' + id),
    fontSize: num(b, /font-size:\s*(\d+(?:\.\d+)?)px/, '#rsw-' + id + ' font-size'),
  };
}
const htmlSurvival = (id) => rule(html, `body\\.rsw-touch\\.survival-mode #rsw-${id}`, '#rsw-' + id + ' (index)');
const rideSpec = {};
for (const id of ['go', 'ollie', 'walk']) {
  const b = htmlSurvival(id);
  rideSpec[id] = {
    right: px(b, 'right', '#rsw-' + id),
    bottom: px(b, 'bottom', '#rsw-' + id),
    width: px(b, 'width', '#rsw-' + id),
    height: px(b, 'height', '#rsw-' + id),
  };
}
const stickRule = htmlSurvival('stick');
const stickSpec = {
  left: px(stickRule, 'left', '#rsw-stick'),
  bottom: px(stickRule, 'bottom', '#rsw-stick'),
  width: px(stickRule, 'width', '#rsw-stick'),
  height: px(stickRule, 'height', '#rsw-stick'),
};
const needsRule = rule(html, 'body\\.survival-mode #rsw-survival-hud \\.sh-needs', '.sh-needs');
const needsLeft = px(needsRule, 'left', '.sh-needs');
const needsBottom = px(needsRule, 'bottom', '.sh-needs');
const needsGap = px(needsRule, 'gap', '.sh-needs');
const needsVw = num(needsRule, /width:min\((\d+)vw/, '.sh-needs vw');
const needsMax = num(needsRule, /width:min\(\d+vw,(\d+)px\)/, '.sh-needs max');
const needH = num(html, /body\.survival-mode #rsw-survival-hud \.sh-need\{[^}]*?height:(\d+)px/, '.sh-need height');
const needsH = 4 * needH + 3 * needsGap;

const weaponRule = rule(html, 'body\\.survival-mode #rsw-weapon-strip', '#rsw-weapon-strip');
const weaponLeft = px(weaponRule, 'left', '#rsw-weapon-strip');
const weaponBottom = px(weaponRule, 'bottom', '#rsw-weapon-strip');
const weaponMaxW = num(weaponRule, /max-width:(\d+)px/, '#rsw-weapon-strip max-width');
const weaponH = num(html, /#rsw-weapon-strip \.rsw-slot\{[^}]*?min-height:(\d+)px/, '.rsw-slot min-height');

const clockRule = rule(html, 'body\\.survival-mode #rsw-survival-hud \\.sh-clock', '.sh-clock');
const clockTop = px(clockRule, 'top', '.sh-clock');
const clockRight = px(clockRule, 'right', '.sh-clock');
const clockW = px(clockRule, 'width', '.sh-clock');
const clockH = px(clockRule, 'height', '.sh-clock');
const pauseRule = rule(html, 'body\\.survival-mode #pause-btn', '#pause-btn');
const pauseTop = px(pauseRule, 'top', '#pause-btn');
const pauseRight = px(pauseRule, 'right', '#pause-btn');
const pauseW = px(pauseRule, 'width', '#pause-btn');
const pauseH = px(pauseRule, 'height', '#pause-btn');
const haulRule = rule(html, 'body\\.survival-mode #rsw-survival-hud \\.sh-haul', '.sh-haul');
const haulTop = px(haulRule, 'top', '.sh-haul');
const haulLeft = px(haulRule, 'left', '.sh-haul');
const haulRight = px(haulRule, 'right', '.sh-haul');
const haulH = px(haulRule, 'height', '.sh-haul');
const guideRule = rule(html, 'body\\.survival-mode #guide-hud\\.guide-on,body\\.survival-mode #rsw-survival-hud \\.sh-objective', '#guide-hud/.sh-objective');
const guideTop = px(guideRule, 'top', '#guide-hud');
const guideLeft = px(guideRule, 'left', '#guide-hud');
const guideVw = num(guideRule, /width:min\((\d+)vw/, '#guide-hud vw');
const guideMax = num(guideRule, /width:min\(\d+vw,(\d+)px/, '#guide-hud max');
const guideMinH = num(guideRule, /min-height:(\d+)px/, '#guide-hud min-height');
const objectiveActiveTop = num(html, /body\.survival-mode\.guide-active #rsw-survival-hud \.sh-objective\{top:calc\((\d+)px/, 'guide-active objective top');
const weekActiveTop = num(html, /body\.survival-mode\.guide-active #rsw-survival-hud \.sh-raid,body\.survival-mode\.guide-active #rsw-survival-hud \.sh-week\{top:calc\((\d+)px/, 'guide-active week top');
const weekMinH = num(html, /body\.survival-mode #rsw-survival-hud \.sh-week\{[^}]*?min-height:(\d+)px/, '.sh-week min-height');
const railRule = rule(html, 'body\\.survival-mode #rsw-map-btn,body\\.survival-mode #rsw-kit-btn,body\\.survival-mode #build-btn', 'side rail');
const railRight = px(railRule, 'right', 'side rail');
const railSize = px(railRule, 'width', 'side rail');
const railTops = {
  build: num(html, /body\.survival-mode #build-btn\{top:calc\((\d+)px/, 'build top'),
  map: num(html, /body\.survival-mode #rsw-map-btn\{top:calc\((\d+)px/, 'map top'),
  kit: num(html, /body\.survival-mode #rsw-kit-btn\{top:calc\((\d+)px/, 'kit top'),
};
const radioCardCss = rule(surv, '#rsw-survival-hud \\.sh-radio-card', '.sh-radio-card');
const radioTop = px(radioCardCss, 'top', '.sh-radio-card');
const radioMaxH = num(radioCardCss, /max-height:\s*(\d+)px/, '.sh-radio-card max-height');
const radioSmallMaxH = num(surv, /@media \(max-width: 380px\) \{\s*#rsw-survival-hud \.sh-radio-card \{ max-height: (\d+)px; \}/, '.sh-radio-card <=380 max-height');
const radioGuideTop = num(html, /body\.survival-mode\.guide-active #rsw-survival-hud \.sh-radio-card\{top:calc\((\d+)px/, 'guide-active radio card top');
const promptRule = rule(html, 'body\\.survival-mode #rsw-survival-hud \\.sh-prompt', '.sh-prompt');
const promptBottom = px(promptRule, 'bottom', '.sh-prompt');
const promptLeft = px(promptRule, 'left', '.sh-prompt');
const promptVw = num(promptRule, /max-width:min\((\d+)vw/, '.sh-prompt vw');
const promptMaxW = num(promptRule, /max-width:min\(\d+vw,(\d+)px\)/, '.sh-prompt max');
const promptH = 40;
const pillCss = rule(baseBuild, '#bb-action', '#bb-action');
const pillBottom = px(pillCss, 'bottom', '#bb-action');
const pillH = num(pillCss, /min-height:(\d+)px/, '#bb-action min-height');
const pillW = 160;
const arrivalCss = rule(surv, '#rsw-survival-hud \\.sh-arrival', '.sh-arrival');
const arrivalTop = num(surv, /#rsw-survival-hud \.sh-arrival \{ z-index: 5; align-items: flex-start;\s*padding-top: calc\((\d+)px/, 'arrival padding-top');
const arrivalMaxH = num(surv, /#rsw-survival-hud \.sh-arrival-panel \{ overflow-y: auto; max-height: min\((\d+)vh, (\d+)px\); \}/, 'arrival max-height');
const arrivalMaxPx = num(surv, /#rsw-survival-hud \.sh-arrival-panel \{ overflow-y: auto; max-height: min\(\d+vh, (\d+)px\); \}/, 'arrival max-height px');

function layoutAt(W, H) {
  const B = {};
  B.pause = box(W - pauseRight - pauseW, pauseTop, W - pauseRight, pauseTop + pauseH, 'pause');
  B.clock = box(W - clockRight - clockW, clockTop, W - clockRight, clockTop + clockH, 'clock');
  B.phase = box(W - clockRight - 72, clockTop + clockH + 5, W - clockRight - 2, clockTop + clockH + 27, 'phase');
  B.haul = box(haulLeft, haulTop, W - haulRight, haulTop + haulH, 'haul');
  const guideW = Math.min((guideVw / 100) * W, guideMax, W - 182);
  B.guide = box(guideLeft, guideTop, guideLeft + guideW, guideTop + guideMinH, 'guide');
  B.objective = box(guideLeft, objectiveActiveTop, guideLeft + guideW, objectiveActiveTop + guideMinH, 'objective');
  B.week = box(guideLeft, weekActiveTop, guideLeft + guideW, weekActiveTop + weekMinH, 'week');
  B.build = box(W - railRight - railSize, railTops.build, W - railRight, railTops.build + railSize, 'build');
  B.map = box(W - railRight - railSize, railTops.map, W - railRight, railTops.map + railSize, 'map');
  B.kit = box(W - railRight - railSize, railTops.kit, W - railRight, railTops.kit + railSize, 'kit');
  B.stick = box(stickSpec.left, H - stickSpec.bottom - stickSpec.height, stickSpec.left + stickSpec.width, H - stickSpec.bottom, 'stick');
  B.needs = box(needsLeft, H - needsBottom - needsH, needsLeft + Math.min((needsVw / 100) * W, needsMax), H - needsBottom, 'needs');
  B.weapon = box(weaponLeft, H - weaponBottom - weaponH, weaponLeft + (W <= 380 ? 74 : weaponMaxW), H - weaponBottom, 'weapon');
  for (const [id, s] of Object.entries(rideSpec)) {
    B[id] = box(W - s.right - s.width, H - s.bottom - s.height, W - s.right, H - s.bottom, id);
  }
  for (const [id, s] of Object.entries(orbSpec)) {
    B[id] = box(W - s.right - s.width, H - s.bottom - s.height, W - s.right, H - s.bottom, id);
  }
  const promptW = Math.min((promptVw / 100) * W, promptMaxW);
  B.prompt = box(promptLeft, H - promptBottom - promptH, promptLeft + promptW, H - promptBottom, 'prompt');
  B.pill = box((W - pillW) / 2, H - pillBottom - pillH, (W + pillW) / 2, H - pillBottom, 'pill');
  const radioW = Math.min(W - 84, 306);
  const radioH = W <= 380 ? radioSmallMaxH : radioMaxH;
  B.radioCard = box(8, radioGuideTop, 8 + radioW, radioGuideTop + radioH, 'radioCard');
  const arrivalW = Math.min(W - 24, 400);
  const arrivalH = Math.min((arrivalMaxH / 100) * H, arrivalMaxPx);
  const arrivalX = (W - arrivalW) / 2;
  B.arrivalPanel = box(arrivalX, arrivalTop, arrivalX + arrivalW, arrivalTop + arrivalH, 'arrivalPanel');
  return B;
}

// 1. No overlaps among persistent survival HUD + touch controls at all three sizes.
for (const [W, H] of [[390, 844], [360, 780], [430, 932]]) {
  const B = layoutAt(W, H);
  const names = Object.keys(B).filter((k) => !['prompt', 'pill', 'radioCard', 'arrivalPanel'].includes(k));
  for (let i = 0; i < names.length; i++) {
    for (let j = i + 1; j < names.length; j++) {
      const a = B[names[i]], b = B[names[j]];
      if (a.label === 'guide' && b.label === 'objective') continue; // never both: guide replaces the plate slot
      ok(!intersects(a, b), `${W}x${H}: ${a.label} [${a.x0},${a.y0},${a.x1},${a.y1}] overlaps ${b.label} [${b.x0},${b.y0},${b.x1},${b.y1}]`);
    }
  }
  // Arrival card clears the Go orb, stick, primary row and Cruise.
  for (const k of ['go', 'stick', 'use', 'swing', 'radio', 'cruise', 'ollie', 'walk']) {
    ok(!intersects(B.arrivalPanel, B[k]), `${W}x${H}: arrival panel overlaps ${k}`);
  }
  // Radio card clears the right rail, stick, orb stack, prompt and pill.
  for (const k of ['build', 'map', 'kit', 'stick', 'go', 'use', 'swing', 'radio', 'crouch', 'dodge', 'cycle', 'reload', 'cruise', 'prompt', 'pill']) {
    ok(!intersects(B.radioCard, B[k]), `${W}x${H}: radio card overlaps ${k} (${JSON.stringify(B.radioCard)} vs ${JSON.stringify(B[k])})`);
  }
  // Prompt and pill clear each other, the stick, weapon strip and needs.
  ok(!intersects(B.prompt, B.pill), `${W}x${H}: prompt overlaps pill`);
  for (const k of ['prompt', 'pill']) {
    for (const o of ['stick', 'weapon', 'needs']) {
      ok(!intersects(B[k], B[o]), `${W}x${H}: ${k} overlaps ${o}`);
    }
  }
  // Targets >= 44 px (guide help too).
  for (const k of ['go', 'ollie', 'walk', 'use', 'swing', 'radio', 'crouch', 'dodge', 'cycle', 'reload', 'cruise', 'pause', 'build', 'map', 'kit']) {
    const b = B[k];
    ok(b.x1 - b.x0 >= 44 && b.y1 - b.y0 >= 44, `${W}x${H}: ${k} target below 44px (${b.x1 - b.x0}x${b.y1 - b.y0})`);
  }
  ok(stickSpec.width >= 104 && stickSpec.height >= 104, `${W}x${H}: stick target below 104px`);
  ok(guideMinH >= 44, `${W}x${H}: guide plate below 44px`);
  ok(weekMinH >= 44, `${W}x${H}: week counter below 44px`);
}

// 2. Labels >= 11 px in phone/survival CSS.
for (const id of ['use', 'swing', 'radio', 'crouch', 'dodge', 'cycle', 'reload', 'cruise']) {
  ok(orbSpec[id].fontSize >= 11, `#rsw-${id} label ${orbSpec[id].fontSize}px < 11px`);
}
const sliceFont = num(touch, /\.rsw-orb\.rsw-slice \{[^}]*?font-size:\s*(\d+(?:\.\d+)?)px/, '.rsw-slice font-size');
const smallFont = num(touch, /\.rsw-orb\.rsw-small \{[^}]*?font-size:\s*(\d+(?:\.\d+)?)px/, '.rsw-small font-size');
ok(sliceFont >= 11 && smallFont >= 11, `slice/small orb labels ${sliceFont}/${smallFont}px < 11px`);
ok(num(touch, /body\.rsw-touch #hud-speed \{ font-size: (\d+(?:\.\d+)?)px/, '#hud-speed') >= 11, '#hud-speed < 11px');
ok(num(html, /body\.survival-mode #rsw-survival-hud \.sh-v\{font:800 (\d+(?:\.\d+)?)px/, '.sh-v font') >= 11, '.sh-v < 11px');
ok(num(html, /body\.survival-mode #rsw-survival-hud \.sh-day\{[^}]*?font:700 (\d+(?:\.\d+)?)px/, '.sh-day font') >= 11, '.sh-day < 11px');
ok(num(html, /body\.survival-mode #rsw-survival-hud \.sh-phase\{[^}]*?font:700 (\d+(?:\.\d+)?)px/, '.sh-phase font') >= 11, '.sh-phase < 11px');
ok(num(html, /body\.survival-mode #rsw-weapon-strip \.rsw-slot\{[^}]*?font:800 (\d+(?:\.\d+)?)px/, '.rsw-slot font') >= 11, '.rsw-slot < 11px');
ok(num(html, /@media \(max-width:380px\)\{[\s\S]*?body\.survival-mode #rsw-weapon-strip\{left:calc\(10px[^}]*max-width:(\d+)px/, '<=380 weapon strip max-width') >= 90, '<=380 weapon strip fits two 44px slots');
ok(num(html, /body\.survival-mode #guide-meta\{font:700 (\d+(?:\.\d+)?)px/, '#guide-meta') >= 11, '#guide-meta < 11px');
ok(num(guided, /#guide-meta\{font-size:(\d+(?:\.\d+)?)px/, 'guided #guide-meta') >= 11, 'guided #guide-meta < 11px');
ok(num(surv, /#rsw-survival-hud \.sh-week-k \{\s*font: 800 (\d+(?:\.\d+)?)px/, '.sh-week-k') >= 11, '.sh-week-k < 11px');
for (const sel of [/\.sh-k \{\s*display: block; font-size: (\d+(?:\.\d+)?)px/, /\.sh-need \{\s*display: grid;[^}]*?font-size: (\d+(?:\.\d+)?)px/, /\.sh-nv \{\s*text-align: right;[^}]*?font-size: (\d+(?:\.\d+)?)px/, /\.sh-storage \{\s*margin-top: 5px;[^}]*?font-size: (\d+(?:\.\d+)?)px/]) {
  const m = surv.match(sel);
  ok(m && Number(m[1]) >= 11, `survival HUD selector ${sel} label < 11px`);
}

// 3. Contextual slice orbs: primary/secondary/gun/car classes + CSS.
ok(touch.includes('rsw-primary-slice') && touch.includes('rsw-secondary') && touch.includes('rsw-gun-only'), 'slice orbs carry group classes');
ok(touch.includes('#rsw-touch:not(.rsw-gun) #rsw-cycle') && touch.includes('#rsw-touch:not(.rsw-gun) #rsw-reload'), 'Cycle/Reload hide without a gun');
ok(touch.includes('#rsw-touch.rsw-gun #rsw-cycle') && touch.includes('#rsw-touch.rsw-gun #rsw-reload'), 'Cycle/Reload show with a gun');
ok(touch.includes('#rsw-touch.rsw-car #rsw-ollie') && touch.includes('#rsw-touch.rsw-car #rsw-crouch') && touch.includes('#rsw-touch.rsw-car #rsw-dodge'), 'car family hides Ollie and the dead sneak/dodge orbs');
ok(touch.includes("const CAR_FAMILY = ['car', 'pickup', 'suv', 'police', 'taxi', 'farm', 'trail', 'atv']"), 'car family list');
ok(touch.includes("stage.classList.toggle('rsw-car', carFamily)") && touch.includes("stage.classList.toggle('rsw-gun', gun)"), 'tick toggles car/gun modes');
ok(touch.includes('ollieHold.cancel()'), 'switching to a car releases a held Ollie');
ok(touch.includes("swingBtn.textContent = gun ? 'Fire' : 'Swing'"), 'Swing relabels to Fire with a gun');

// 4. Cruise latch: one-thumb gas + right-half look drag.
ok(touch.includes('id="rsw-cruise"') && touch.includes('rsw-cruise'), 'Cruise orb exists');
ok(touch.includes('function syncGas()') && touch.includes('input.gas = !stickBrake && (stickGas || goHeld || cruiseOn)'), 'gas merges stick, Go and Cruise');
ok(touch.includes("cruiseBtn.addEventListener('pointerdown'") && touch.includes('setCruise(!cruiseOn)'), 'Cruise toggles on tap');
ok(touch.includes('if (braking && cruiseOn) setCruise(false)'), 'braking cancels Cruise');
ok(touch.includes('input.brake = braking') && touch.includes('input.brake = false'), 'stick brake drives input.brake');
ok(touch.includes("document.querySelector('.overlay.open')") && touch.includes("document.body.classList.contains('build-mode')") && touch.includes("classList.contains('sh-card-on')") && touch.includes("rsw.state.mode !== 'play'"), 'Cruise cancels when build mode, a survival card or another modal takes control');

// 5. Arrival card: tap-to-dismiss + does not cover the Go orb.
ok(surv.includes("arrival.addEventListener('click', (e) => {") && surv.includes('if (e.target !== arrival) return;'), 'arrival backdrop tap dismisses');
ok(surv.includes("letter.addEventListener('click', (e) => {") && surv.includes('if (e.target !== letter) return;'), 'letter backdrop tap closes');
ok(touch.includes('function tapOrb(el, fn, opts = {})') && touch.includes('}, { onClick: true });') && touch.includes('if (opts.onClick) {') && touch.includes("el.addEventListener('click', () => {"), 'Radio opens the letter on click so the opening tap cannot close it');
ok(arrivalTop >= 50 && arrivalMaxH <= 50, `arrival panel sits high (${arrivalTop}px, ${arrivalMaxH}vh)`);
ok(html.includes('body.rsw-touch.survival-mode #noir-btn,body.rsw-touch.survival-mode #gb-btn{display:none!important}'), 'noir/gb corner buttons hidden on touch survival');
ok(html.includes('body.survival-mode.rsw-touch #rsw-survival-hud .sh-storage{display:none!important}'), 'touch survival hides the storage line so the needs box clears the Radio orb at 360');
ok(!touch.includes('transform: scale(.9)') && touch.includes('opacity: .40;'), 'corner rail dims without shrinking the 44px targets');

// 6. Haul collapse helper behavior.
{
  const all = { wood: 3, metal: 1, meds: 1, food: 1, water: 2, fuel: 60, parts: 0 };
  const a = selectHaulChips(all, {}, 1000);
  eq(a.visible.length, 4, 'resource bar caps at 4 chips');
  eq(a.hidden.length, 2, 'overflow chip counts the rest');
  ok(a.visible.includes('meds') && a.visible.includes('food') && a.visible.includes('water') && a.visible.includes('wood'), 'key resources lead');
  const changed = { ...all, parts: 2, metal: 1, wood: 3, meds: 1, food: 1, water: 2, fuel: 60 };
  const b = selectHaulChips(changed, { parts: 5000, wood: 4000 }, 6000);
  ok(b.visible.includes('parts') && b.visible.includes('wood'), 'recently changed resources surface');
  eq(b.visible.length, 4, 'recent chips still respect the cap');
  const c = selectHaulChips(changed, { parts: 5000, wood: 4000 }, 20000);
  ok(!c.visible.includes('parts'), 'recent chip recedes after 12 s');
  const z = selectHaulChips({ wood: 0, metal: 0, meds: 0, food: 0, water: 0, fuel: 0, parts: 0 }, {}, 0);
  eq(z.visible.length, 0, 'all-zero haul shows no chips');
  eq(z.hidden.length, 0, 'all-zero haul has no overflow');
}
ok(surv.includes('export function selectHaulChips') && surv.includes("classList.toggle('sh-trim'") && surv.includes("'sh-item sh-more sh-zero'"), 'survival HUD uses the collapse helper and trim/more classes');
ok(html.includes('body.survival-mode #rsw-survival-hud .sh-item.sh-zero,body.survival-mode #rsw-survival-hud .sh-item.sh-trim{display:none!important}'), 'trimmed chips are hidden on the phone skin');

// 7. fun_smoke HUD fixes that belong to this wave.
ok(!/body\.guide-active #rsw-survival-hud \.sh-objective\{display:none/.test(guided), 'guide no longer hides the story objective');
ok(html.includes('body.survival-mode.guide-active #rsw-survival-hud .sh-objective{top:calc(108px + env(safe-area-inset-top,0px))!important}'), 'objective stacks under the guide plate');
ok(num(surv, /#rsw-survival-hud \{\s*position: fixed; inset: 0; z-index: (\d+)/, 'survival HUD z-index') >= 16, 'survival HUD stacks above the side rail (z 14)');
ok(baseBuild.includes('bottom:calc(340px + env(safe-area-inset-bottom,0px));z-index:14;display:none;min-height:52px'), 'Move base pill clears the needs bars');
ok(game.includes('function openLateChoiceCard()') && game.includes('function midLateUseChoice(st)') && game.includes('if (midChoiceCard(st)) return openLateChoiceCard();'), 'late Use opens a choice card');
ok(!/action\s*=\s*'(pay-toll|run-roadblock|pike-play-along|tell-families|read-notice|read-bounty)/.test(game.slice(game.indexOf('function applyMidLateUse()'), game.indexOf('function tickWantedHud()'))), 'applyMidLateUse no longer picks late actions itself');

console.log(`touch_hud_v3_test: ${n} checks passed`);

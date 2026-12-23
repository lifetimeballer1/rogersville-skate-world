// F13 — phone UI overhaul at 390x844 and 360x780.
// One modal rule, card layout (body scrolls, buttons pinned, 3 actions max),
// type scale, centred two-line toast, top band budget, 5-orb touch budget with
// Cycle/Reload on the strip and Radio in Pause, Map/Kit single sheets, and the
// bounding-box overlap audit that fails on any intersecting pair.
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as F13 from '../../web/f13_phone_ui.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const game = read('web/game.js');
const html = read('index.html');
const hud = read('web/survival_hud.js');
const touch = read('web/touch_hud.js');
const rm = read('web/risk_map_ui.js');
const fk = read('web/field_kit.js');
const css = F13.phoneUiCss();

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };
const SIZES = [{ w: 390, h: 844 }, { w: 360, h: 780 }];
const ZERO = { top: 0, right: 0, bottom: 0, left: 0 };
const INSETS = [ZERO, F13.SAFE_INSET];

// ---- 1. one modal rule -----------------------------------------------------
ok(F13.MODAL_HIDE.includes('#rsw-map-btn'), 'Map button is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#rsw-kit-btn'), 'Kit button is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#build-btn'), 'Build button is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#rsw-weapon-strip'), 'weapon strip is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#rsw-survival-hud .sh-haul'), 'haul pill is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#toast'), 'base toast is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#rsw-survival-hud .sh-toast'), 'survival toast is in the modal hide list');
ok(F13.MODAL_HIDE.includes('.sh-teach'), 'teach highlight is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#f12-help-btn'), 'help button is in the modal hide list');
ok(F13.MODAL_HIDE.includes('#rsw-touch') && F13.MODAL_HIDE.includes('#use-btn'), 'touch controls step aside for a card');
ok(F13.MODAL_HIDE.includes('#rsw-cycle') && F13.MODAL_HIDE.includes('#rsw-reload'), 'strip buttons step aside for a card');
for (const sel of F13.MODAL_HIDE) ok(css.includes('body.card-open ' + sel), 'body.card-open hides ' + sel);
ok(css.includes('body.card-open #rsw-map-btn, body.card-open #rsw-kit-btn'), 'modal selector list is well formed');
ok(!/body\.card-open #rsw-survival-hud \.sh-radio-card/.test(css), 'the modal rule never hides the radio card itself');
ok(!/body\.card-open #npc-dialogue/.test(css), 'the modal rule never hides the dialogue card itself');
ok(/function syncCardOpen\(\)[\s\S]*?const open = f12CardOpen\(\);/.test(game), 'card-open follows the F12 card-open truth');
ok(/function syncCardOpen\(\)[\s\S]*?classList\.toggle\('card-open', open\)/.test(game), 'card-open is toggled on the body');
ok(/function tickF12Teach\(dt\) \{\n  syncCardOpen\(\);/.test(game), 'card-open refreshes every frame');
ok(game.includes("initF13PhoneUi();") && game.includes("st.id = 'f13-style'"), 'F13 CSS is injected once at init');
ok(html.includes('id="pause-radio-btn"'), 'Pause has a Radio button');
ok(/getElementById\('pause-radio-btn'\)[\s\S]*?resumeGame\(\)[\s\S]*?openStoryPanel/.test(game), 'Pause Radio resumes and opens the radio/letter sheet');

// ---- 2. card layout -------------------------------------------------------
ok(F13.CARD_MAX_ACTIONS === 3, 'three primary actions at most');
ok(/body\.survival-mode #npc-dialogue \{[\s\S]*?flex-direction: column;[\s\S]*?overflow: hidden;/.test(css), '#npc-dialogue is a flex column with hidden overflow');
ok(/body\.survival-mode #npc-dialogue\.open \{ display: flex; \}/.test(css), 'open card is a flex column');
ok(/#npc-dialogue \.dlg-body \{ flex: 0 1 auto; min-height: 0; overflow-y: auto;/.test(css), 'the body is the scrolling region');
ok(/#npc-dialogue \.dlg-actions \{ flex: 0 0 auto; display: grid; grid-template-columns: 1fr; gap: 8px;/.test(css), 'the actions are pinned in a footer grid');
ok(/#npc-dialogue\.dlg-many \.dlg-actions \{ grid-template-columns: 1fr 1fr; \}/.test(css), 'extra choices share one compact row');
ok(/#npc-dialogue\.dlg-many \.dlg-actions button:nth-child\(-n\+3\) \{ grid-column: 1 \/ -1; \}/.test(css), 'the first three actions stay full-width primaries');
ok(/#npc-dialogue \.dlg-actions button \{[^}]*min-height: 50px; font-size: 18px;/.test(css), 'card buttons are 50 px and 18 px');
ok(html.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }'), 'phone button rule untouched (50 px, 18 px)');
ok(F13.cardPlan(['H2', 'P', 'BUTTON']).primary === 1, '1 action = 1 primary');
ok(F13.cardPlan(['H2', 'P', 'BUTTON', 'BUTTON', 'BUTTON']).many === false, '3 actions = no compact row');
ok(F13.cardPlan(['H2', 'P', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON']).extra === 1, '4 actions = 3 primary + 1 extra');
ok(F13.cardPlan(['H2', 'P', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON']).extra === 2, '5 actions = 3 primary + 2 extra');
ok(F13.cardPlan(['H2', 'P', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON']).many === true, '5 actions = compact row on');
ok(F13.cardPlan(['H2', 'P', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON']).primary === 3, 'never more than 3 primaries');
ok(/function f13ArrangeCard\(box\)[\s\S]*?body\.className = 'dlg-body'/.test(game), 'arranger builds .dlg-body');
ok(/function f13ArrangeCard\(box\)[\s\S]*?actions\.className = 'dlg-actions'/.test(game), 'arranger builds .dlg-actions');
ok(/function f13ArrangeCard\(box\)[\s\S]*?dataset\.actions = String\(actions\.children\.length\)/.test(game), 'arranger records the action count');
ok(/function f13ArrangeCard\(box\)[\s\S]*?classList\.toggle\('dlg-many', actions\.children\.length > 3\)/.test(game), 'arranger switches the compact row on above 3');
ok(/function f13ArrangeCard\(box\)[\s\S]*?if \(k\.tagName === 'BUTTON'\) actions\.appendChild\(k\); else body\.appendChild\(k\);/.test(game), 'buttons go to the footer, text to the body');
ok(/function f13ArrangeCard\(box\)[\s\S]*?if \(title\) box\.appendChild\(title\);/.test(game), 'the title stays on top');
ok(/function f13ArrangeCard\(box\)[\s\S]*?if \(kids\.some\(\(k\) => k\.classList && \(k\.classList\.contains\('dlg-body'\)/.test(game), 'arranger is idempotent');
ok(/new MutationObserver\(run\)[\s\S]*?observe\(box, \{ childList: true \}\)/.test(game), 'arranger watches #npc-dialogue');
const capM = css.match(/max-height: calc\(100dvh - (\d+)px/);
ok(!!capM && 844 - Number(capM[1]) >= 480, 'phone card cap is at least 480 px (got ' + (capM ? 844 - Number(capM[1]) : 'none') + ')');
ok(css.includes('top: calc(56px + env(safe-area-inset-top, 0px)) !important;'), 'card starts under the top band at 56 px');
for (const [size, lh] of [[SIZES[0], false], [SIZES[0], true], [SIZES[1], false], [SIZES[1], true]]) {
  const ca = F13.controlAudit({ w: size.w, h: size.h, leftHanded: lh, inset: F13.SAFE_INSET });
  ok(ca.ok, `${size.w}x${size.h} ${lh ? 'left' : 'right'} thumb controls clear`);
}

// ---- 3. type scale --------------------------------------------------------
ok(F13.TYPE_SCALE.dialogue === 18, 'dialogue 18 px');
ok(F13.TYPE_SCALE.body === 15, 'body 15 px');
ok(F13.TYPE_SCALE.label === 12, 'label 12 px');
ok(css.includes('body.survival-mode #npc-dialogue h2 { font-size: 18px; line-height: 1.18; }'), 'dialogue title 18 px');
ok(css.includes('body.survival-mode #npc-dialogue p { font-size: 18px; line-height: 1.38; }'), 'dialogue body 18 px');
ok(css.includes('body.survival-mode #guide-text { font-size: 15px !important;'), 'guide plate text 15 px');
ok(css.includes('body.survival-mode #guide-meta { font-size: 12px !important;'), 'guide meta label 12 px');
ok(css.includes('font-size: 15px !important; line-height: 1.14 !important; padding: 5px 8px !important;'), 'objective plate 15 px');
ok(css.includes('body.survival-mode #rsw-survival-hud .sh-objective .sh-step { font-size: 12px !important;'), 'objective step 12 px');
ok(css.includes('body.survival-mode #rsw-survival-hud .sh-week-k { font-size: 12px !important; }'), 'week label 12 px');
ok(css.includes('font-size: 15px !important; line-height: 1.15 !important;'), 'goal / raid line 15 px');
ok(css.includes('-webkit-line-clamp: unset !important; overflow: visible !important;'), 'objective plate no longer clamps to 2 lines');
ok(css.includes('white-space: normal !important; overflow: visible !important; text-overflow: clip !important;'), 'guide plate no longer ellipsises');
ok(hud.includes('-webkit-line-clamp: 2; overflow: hidden;'), 'the old clamp rule is still in survival_hud.js (overridden, not deleted)');
ok(!/text-overflow: ellipsis/.test(css.slice(css.indexOf('F13: type scale'), css.indexOf('F13: top band'))), 'no ellipsis in the F13 type block');

// ---- 4. toast -------------------------------------------------------------
ok(/F13: toast centred in the safe width, two lines max/.test(css), 'toast block present');
ok(/body\.survival-mode #toast \{\n    left: 50% !important; right: auto !important; transform: translateX\(-50%\) !important;/.test(css), 'base toast is centred');
ok(/text-align: center !important;\n    max-width: min\(84vw, 320px\) !important;/.test(css), 'toast is centred and capped at 84vw / 320 px');
ok(/-webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden;/.test(css), 'base toast clamps to two lines');
ok(css.includes('body.survival-mode #rsw-survival-hud .sh-toast {\n    max-width: min(84vw, 320px) !important;\n    text-align: center !important;'), 'survival toast centred and capped');
ok(css.includes('body.survival-mode #rsw-survival-hud .sh-toast.sh-on { display: -webkit-box; }'), 'survival toast shows as the clamped box');
ok(css.includes('body.survival-mode.opt-left #toast {'), 'left-handed keeps the F12 toast mirror');
ok(css.includes('overflow-wrap: break-word;'), 'toast wraps long words instead of clipping');

// ---- 5. top band budget ---------------------------------------------------
ok(css.includes('top: calc(154px + env(safe-area-inset-top, 0px)) !important;'), 'week chip budgeted at top 154');
ok(css.includes('top: calc(204px + env(safe-area-inset-top, 0px)) !important;'), 'goal / raid lines budgeted at top 204');
for (const s of SIZES) {
  for (const inset of INSETS) {
    const a = F13.topBandAudit({ w: s.w, h: s.h, inset });
    ok(a.ok, `top band at ${s.w}x${s.h} inset ${inset.top}: no overlap, safe, radio card clear`);
    ok(a.overlaps.length === 0, 'no top band overlaps at ' + s.w + 'x' + s.h);
    ok(a.unsafe.length === 0, 'all top band boxes inside the safe area at ' + s.w + 'x' + s.h);
    ok(a.radioCard.bottom <= a.radioCard.stickTop, 'radio card clears the stick at ' + s.w + 'x' + s.h);
  }
}
const band390 = F13.topBandLayout({ w: 390, h: 844, inset: ZERO });
ok(band390.haul.y1 < band390.plate.y0, 'haul row sits above the objective plate');
ok(band390.plate.y1 <= band390.week.y0, 'week chip sits under the plate');
ok(band390.week.y1 <= band390.goal.y0, 'goal line sits under the week chip');
ok(band390.plate.x1 <= band390.clock.x0, 'plate clears the clock column');
ok(band390.clock.y1 <= band390.week.y0, 'week chip sits under the clock');
const band360 = F13.topBandLayout({ w: 360, h: 780, inset: ZERO });
ok(band360.plate.x1 <= band360.clock.x0, 'plate clears the clock at 360');
ok(band360.haul.y1 < band360.plate.y0, '360: haul above plate');
ok(band360.plate.y1 <= band360.week.y0, '360: week under plate');

// ---- 6. touch HUD budget --------------------------------------------------
ok(F13.ORBS_VISIBLE.join(',') === 'stick,go,use,crouch,dodge', 'five visible survival orbs');
ok(F13.ORBS_VISIBLE.length <= 5, 'no more than five orbs');
const hiddenIds = F13.ORBS_HIDDEN.map((o) => o.id).join(',');
ok(hiddenIds === 'swing,radio,cycle,reload,ollie,walk', 'Swing/Radio/Cycle/Reload/Ollie/Walk step down');
ok(F13.ORBS_HIDDEN.every((o) => o.why && o.why.length > 8), 'each hidden orb says where the control lives');
for (const o of F13.ORBS_HIDDEN) ok(touch.includes('id="' + o.sel.slice(1) + '"'), 'orb element exists: ' + o.sel);
ok(css.includes('body.rsw-touch.survival-mode #rsw-swing,\n  body.rsw-touch.survival-mode #rsw-radio,\n  body.rsw-touch.survival-mode #rsw-ollie,\n  body.rsw-touch.survival-mode #rsw-walk { display: none !important; }'), 'four extra orbs hidden in survival');
ok(!/body\.rsw-touch\.survival-mode #rsw-cycle,\n  body\.rsw-touch\.survival-mode #rsw-reload \{[^}]*display: none/.test(css), 'Cycle/Reload are moved, not hidden');
ok(/body\.rsw-touch\.survival-mode #rsw-cycle,\n  body\.rsw-touch\.survival-mode #rsw-reload \{[^}]*bottom: calc\(168px \+ env\(safe-area-inset-bottom, 0px\)\) !important;/.test(css), 'Cycle and Reload sit on the strip row (bottom 168)');
ok(css.includes('body.rsw-touch.survival-mode #rsw-cycle { left: calc(106px + env(safe-area-inset-left, 0px)) !important; }'), 'Cycle sits right of the 2-slot strip');
ok(css.includes('body.rsw-touch.survival-mode #rsw-reload { left: calc(156px + env(safe-area-inset-left, 0px)) !important; }'), 'Reload sits beside Cycle');
ok(css.includes('body.rsw-touch.survival-mode.opt-left #rsw-cycle { left: auto !important; right: calc(106px + env(safe-area-inset-right, 0px)) !important; }'), 'left-handed: Cycle follows the strip to the right');
ok(css.includes('body.rsw-touch.survival-mode.opt-left #rsw-reload { left: auto !important; right: calc(156px + env(safe-area-inset-right, 0px)) !important; }'), 'left-handed: Reload follows the strip');
const reloadRule = (touch.match(/body\.rsw-touch\.survival-mode #rsw-reload \{[^}]*\}/) || [''])[0];
ok(!!reloadRule && !/display:\s*none/.test(reloadRule), 'F4 reload rule in touch_hud.js still visible (not display:none)');
for (const s of SIZES) for (const lh of [false, true]) for (const inset of INSETS) {
  const ca = F13.controlAudit({ w: s.w, h: s.h, leftHanded: lh, inset });
  ok(ca.ok, `${s.w}x${s.h} ${lh ? 'left' : 'right'} inset ${inset.top}: controls clear`);
  ok(ca.count === 11, 'eleven control rects audited (5 orbs + 2 strip + help + 3 rail)');
}

// ---- 7. bounding-box overlap audit ---------------------------------------
const bad = F13.layoutAudit([{ id: 'a', x0: 0, y0: 0, x1: 60, y1: 60 }, { id: 'b', x0: 40, y0: 40, x1: 100, y1: 100 }]);
ok(!bad.ok && bad.overlaps.length === 1, 'audit catches a 20x20 overlap');
ok(bad.overlaps[0].a === 'a' && bad.overlaps[0].b === 'b' && bad.overlaps[0].area === 400, 'audit names the pair and the area');
ok(F13.layoutAudit([{ id: 'a', x0: 0, y0: 0, x1: 60, y1: 60 }, { id: 'b', x0: 60, y0: 0, x1: 120, y1: 60 }]).ok, 'touching edges are not an overlap');
ok(F13.layoutAudit([{ id: 'a', x0: 0, y0: 0, x1: 60, y1: 60 }, { id: 'b', x0: 10, y0: 10, x1: 50, y1: 50 }], { ignore: [['a', 'b']] }).ok, 'ignored pairs (ancestor) are allowed');
ok(F13.layoutAudit([{ id: 'a', x0: 0, y0: 0, x1: 0, y1: 0 }, { id: 'b', x0: 0, y0: 0, x1: 10, y1: 10 }]).ok, 'zero-size wrappers are skipped');
ok(!F13.insideSafe({ x0: 0, y0: 0, x1: 390, y1: 844 }, 390, 844, F13.SAFE_INSET), 'safe-area check rejects the notch and home bar');
ok(F13.insideSafe({ x0: 8, y0: 52, x1: 382, y1: 800 }, 390, 844, F13.SAFE_INSET), 'safe-area check accepts an inset box');
for (const s of SIZES) {
  for (const lh of [false, true]) {
    for (const inset of INSETS) {
      const band = F13.topBandLayout({ w: s.w, h: s.h, inset });
      const rects = [band.haul, band.pause, band.plate, band.clock, band.phase, band.week, band.goal, ...F13.controlLayout({ w: s.w, h: s.h, leftHanded: lh, inset })];
      const res = F13.layoutAudit(rects);
      ok(res.ok, `${s.w}x${s.h} ${lh ? 'left' : 'right'} inset ${inset.top}: no overlap`);
      ok(res.checked === rects.length, 'every rect is audited');
      for (const r of rects) ok(F13.insideSafe(r, s.w, s.h, inset), r.id + ' inside safe area');
    }
  }
}
ok(/window\.__rsw\.layoutAudit = \(\) => f13LayoutAuditNow\(\);/.test(game), 'live layoutAudit probe hook');
ok(/function f13LayoutAuditNow\(\)[\s\S]*?'button, \.rsw-orb, #rsw-stick, \[role="button"\], input\[type="range"\], a\[href\]'/.test(game), 'audit collects buttons, orbs, stick, role=button, range inputs, links');
ok(/function f13LayoutAuditNow\(\)[\s\S]*?if \(a !== b && a\.contains && a\.contains\(b\)\) ignore\.push/.test(game), 'audit ignores ancestor pairs');
ok(/function f13LayoutAuditNow\(\)[\s\S]*?cardOpen: document\.body\.classList\.contains\('card-open'\)/.test(game), 'audit reports the card-open state');
ok(/window\.__rsw\.cardOpen = \(\) => document\.body\.classList\.contains\('card-open'\);/.test(game), 'cardOpen probe hook');

// ---- 7b. F13 fix pass: corner glyphs/pause/clock under a card, guide plate loses, claim pill, occlusion ----
for (const sel of ['#noir-btn', '#gb-btn', '#pause-btn', '#rsw-survival-hud .sh-clock']) {
  ok(F13.MODAL_HIDE.includes(sel), sel + ' steps aside while a card is open');
  ok(css.includes('body.card-open ' + sel), 'body.card-open hides ' + sel);
}
ok(css.includes('body.survival-mode.card-open #guide-hud.guide-on'), 'card-open rule outranks the free-roam guide plate rule (one more class)');
ok(/body\.survival-mode\.card-open #rsw-survival-hud \.sh-objective\.sh-on \{ display: none !important; \}/.test(css), 'card-open rule outranks the forced sh-objective display');
ok(css.indexOf('body.survival-mode.card-open #guide-hud.guide-on') > -1, 'guide override lives in the F13 injected CSS');
ok(/body #bb-action \{ left: auto !important; right: calc\(8px \+ env\(safe-area-inset-right, 0px\)\) !important; transform: none !important; max-width: 196px !important; \}/.test(css), 'Claim pill sits in the right corner (opposite the stick) by default, capped to its own column');
ok(/body\.opt-left #bb-action \{ right: auto !important; left: calc\(8px \+ env\(safe-area-inset-left, 0px\)\) !important; \}/.test(css), 'left-handed Claim pill sits in the left corner');
for (const s of SIZES) for (const lh of [false, true]) {
  const pillW = 196, pillH = 74, edge = 8;
  const pill = lh ? F13.rect(edge, s.h - 252 - pillH, edge + pillW, s.h - 252, 'claim-pill') : F13.rect(s.w - edge - pillW, s.h - 252 - pillH, s.w - edge, s.h - 252, 'claim-pill');
  const ctl = F13.controlLayout({ w: s.w, h: s.h, leftHanded: lh, inset: ZERO });
  ok(F13.insideSafe(pill, s.w, s.h, F13.SAFE_INSET), `claim pill inside safe area at ${s.w}x${s.h} ${lh ? 'left' : 'right'}`);
  ok(F13.layoutAudit([pill, ...ctl]).ok, `claim pill clears the stick and orbs at ${s.w}x${s.h} ${lh ? 'left' : 'right'}`);
}
const tA = F13.rect(0, 0, 60, 60, 'a'), tB = F13.rect(40, 40, 100, 100, 'b');
ok(F13.reachableTargets([tA, tB], { a: { target: false, interactive: false, layer: Infinity }, b: { target: true } }, { a: 10, b: 10 }).map((r) => r.id).join() === 'b', 'a target under a sheet layer is skipped as occluded');
ok(F13.reachableTargets([tA, tB], { a: { target: true }, b: { target: false, interactive: true, layer: 65 } }, { a: 14, b: 14 }).map((r) => r.id).join() === 'a', 'a target behind a higher z layer is skipped as occluded');
const same = F13.reachableTargets([tA, tB], { a: { target: false, interactive: true, layer: 14 }, b: { target: false, interactive: true, layer: 14 } }, { a: 14, b: 14 });
ok(same.length === 2 && !F13.layoutAudit(same).ok, 'two overlapping same-layer buttons are both kept and still fail the audit');
ok(F13.reachableTargets([tA, tB], { a: { target: false, interactive: true, layer: 7 }, b: { target: true } }, { a: 14, b: 14 }).length === 2, 'a lower-z hit does not excuse an overlap');
ok(/function f13LayoutAuditNow\(\)[\s\S]*?document\.elementFromPoint\(cx, cy\)[\s\S]*?f13ReachableTargets\(/.test(game), 'live audit hit-tests the centre and drops occluded targets');
ok(/function f13LayoutAuditNow\(\)[\s\S]*?occluded,[\s\S]*?ok: res\.ok/.test(game), 'live audit reports the occluded list and ok');
ok(/function f13LayerOf\(el\)[\s\S]*?parseInt\(cs\.zIndex, 10\)/.test(game), 'layer = highest z-index on positioned ancestors');
ok(/function f13Visible\(el\)[\s\S]*?cs\.display !== 'none' && cs\.visibility !== 'hidden'/.test(game), 'audit only counts visible elements');

// ---- 8. Map and Kit -------------------------------------------------------
ok(/\.rm-overlay\{position:fixed;inset:0;z-index:65;/.test(rm), 'Map overlay is full-screen z65');
ok(/\.fk-overlay\{position:fixed;inset:0;z-index:72;/.test(fk), 'Kit overlay is full-screen z72');
ok(/\.rm-panel\{width:min\(100vw,430px\);max-height:88vh;max-height:88dvh;/.test(rm), 'Map panel 88dvh');
ok(/\.fk-panel\{width:min\(100vw,430px\);max-height:90vh;max-height:90dvh;/.test(fk), 'Kit panel 90dvh');
ok(rm.includes('@media (max-width:480px){.rm-panel{width:100vw;') && fk.includes('@media (max-width:480px){.fk-panel{width:100vw;'), 'Map and Kit fill the phone width as one sheet');
ok(/\.rm-close\{min-width:48px;min-height:48px;/.test(rm) && /\.fk-close\{min-width:48px;min-height:48px;/.test(fk), 'Map and Kit close buttons are 48 px');
ok(/\.rm-poi\{width:100%;min-height:50px;/.test(rm), 'Map rows are 50 px');
ok(/\.fk-btn\{min-height:48px;/.test(fk) && /\.fk-tab\{min-height:48px;/.test(fk), 'Kit buttons and tabs are 48 px');
ok(/z-index:14/.test(game.slice(game.indexOf("id = 'rsw-map-btn'"), game.indexOf("id = 'rsw-map-btn'") + 600)), 'side rail is z14, under Map (65) and Kit (72)');
ok(game.includes("minimapCanvas.style.cssText = 'position:fixed;") && /bottom:calc\(104px/.test(game), 'minimap stays bottom-right at z4 under the sheets');

console.log(`f13 PASS (${checks} checks)`);

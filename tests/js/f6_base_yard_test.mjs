// F6 base building and holding the yard: phone ground fix (P1), piece roles,
// yard status line, E8 two-step build hint, pause-panel move-base pill,
// repair loop (one-tap rubble + dawn damaged list), toll price in the label,
// phone palette targets and muted palette.
//
// Run: node tests/js/f6_base_yard_test.mjs   (prints "f6 PASS (N checks)")
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  PIECE_ROLES, pieceRole, baseGroundAt, doorCondition, yardStatus,
  damageSummaryLine, repairPillText, buildHintStep, moveBaseOption,
} from '../../web/base_f6.js';
import { TOLL_COST, tollChoiceLabel, midLateObjective } from '../../web/mid_late_arcs.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const gameSrc = read('web/game.js');
const bbSrc = read('web/base_build.js');
const hudSrc = read('web/survival_hud.js');
const htmlSrc = read('index.html');
const raidSrc = read('web/night_raid.js');
const arcsSrc = read('web/mid_late_arcs.js');
const f6Src = read('web/base_f6.js');

let passed = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); passed += 1; };

// 1. Piece roles: the five boss-named roles, one short line each.
ok(pieceRole('door') === 'Slows them', 'door slows them');
ok(pieceRole('fence') === 'Stops them', 'fence stops them');
ok(pieceRole('campfire') === 'Light — they fear it' && pieceRole('torch') === 'Light — they fear it', 'light makes them fear it');
ok(pieceRole('beacon') === 'Beacon — draws them', 'beacon draws them');
ok(pieceRole('stash') === 'Keeps your haul safe', 'stash keeps the haul safe');
ok(Object.values(PIECE_ROLES).every((r) => typeof r === 'string' && r.length <= 28), 'every role is one short line');
ok(bbSrc.includes("b.appendChild(makeEl('span', { class: 'bb-role' }, pieceRole(type)));"), 'palette tiles show the role line');
ok(bbSrc.includes("const roleEl = makeEl('div', { id: 'bb-role' }, '');") && bbSrc.includes('roleEl.textContent = roleNow;'), 'selected piece description line shows the role');

// 2. P1 phone ground fix: grid when present, else the drawn ground; game wires it.
ok(baseGroundAt({ grid: () => NaN, fallback: () => 12.5 }, 158, -681) === 12.5, 'no grid (phone boot) falls back to the drawn ground');
ok(baseGroundAt({ grid: () => 7.25, fallback: () => 12.5 }, 158, -681) === 7.25, 'grid wins when it is loaded');
ok(Number.isNaN(baseGroundAt({ grid: () => NaN, fallback: () => NaN }, 0, 0)), 'no ground anywhere still answers NaN (honest no-ground)');
ok(gameSrc.includes('sampleGround: (x, y) => baseGroundSample(x, y)'), 'base system uses baseGroundSample');
ok(!gameSrc.includes('sampleGround: (x, y) => sampleGroundGrid(x, y), // grid-only'), 'old grid-only sampleGround is gone');
ok(gameSrc.includes('baseGroundAt({ grid: sampleGroundGrid, fallback: worldGroundHeight }, x, y)'), 'baseGroundSample uses grid then worldGroundHeight');
ok(/function baseGroundSample\(x, y\) \{[\s\S]{0,420}loadGroundGrid\(\);/.test(gameSrc), 'phone path kicks the grid load for later checks');
ok(gameSrc.includes('let groundGridKick = false;'), 'grid load is kicked once');

// 3. Yard status line: fence count, lights, door condition.
const pieces = [
  { type: 'fence', hp: 60, tier: 1 }, { type: 'fence', hp: 60, tier: 1 },
  { type: 'campfire', hp: 60, tier: 1 }, { type: 'stash', hp: 80, tier: 1 },
  { type: 'fence', hp: 0, tier: 1 },
];
const openings = [{ id: 'front_door', label: 'Front door', tier: 1, hp: 92, maxHp: 100 }];
const ys = yardStatus({ pieces, openings });
ok(ys.fences === 2 && ys.lights === 1, 'yard counts intact fences and lights');
ok(ys.text === 'YARD · 2 fences · 1 light · door 92%', 'yard status line text: ' + ys.text);
ok(yardStatus({ pieces: [], openings: [{ id: 'front_door', tier: 1, hp: 0, maxHp: 100 }] }).text === 'YARD · 0 fences · 0 lights · door rubble', 'rubble door reads rubble');
ok(doorCondition([{ id: 'front_door', tier: 0, hp: 0, maxHp: 100 }]) === 'open', 'unbarricaded door reads open');
ok(doorCondition([]) === 'house', 'no house openings reads house');
ok(hudSrc.includes("yardEl.id = 'sh-yard'") && hudSrc.includes('api.setYard = function setYard'), 'HUD has #sh-yard and api.setYard');
ok(hudSrc.includes('#rsw-survival-hud .sh-yard') && hudSrc.includes('#rsw-survival-hud .sh-yard:empty { display: none; }'), 'yard line CSS hides when empty');
ok(gameSrc.includes('yardText = yardStatus({ pieces: base.listPieces(), openings: hi && hi.openings }).text;') && gameSrc.includes('hud.setYard(yardText);'), 'game feeds yard status while on the claimed lot');
ok(gameSrc.includes('baseBuildUi && baseBuildUi.playerAtClaimedLot && baseBuildUi.playerAtClaimedLot()'), 'yard line uses the build controller playerAtClaimedLot (not the base system)');
ok(bbSrc.includes('#bb-undo{min-height:46px;min-width:64px;'), 'Undo is a 46 px target too');
ok(bbSrc.includes('scrollBody.append(head, stockEl, tabsEl, tilesEl, roleEl, statusEl, houseBox, detailEl'), 'role and status lines sit above the house box, inside the first screen of the palette');

// 4. E8/E1 two-step first build, one pulse per step.
ok(PIECE_ROLES && JSON.stringify(buildHintStep({})) === JSON.stringify({ id: 'barricade', text: 'Build: Barricade the front door. Tap Build.' }), 'step 1 points at the barricade');
ok(buildHintStep({ barricaded: true }).id === 'light' && /light/.test(buildHintStep({ barricaded: true }).text), 'step 2 points at the light');
ok(buildHintStep({ barricaded: true, lit: true }) === null, 'no hint once both are done');
ok(gameSrc.includes('buildHintShown=[]') && gameSrc.includes('if(hs&&!buildHintShown.includes(hs.id)){buildHintShown.push(hs.id);'), 'one highlight per step, never repeated');
ok(!/buildHintShown=true/.test(gameSrc), 'old single-shot boolean is gone');

// 5. Move-base pill: not on the health bar, only in the pause panel, never on the home lot.
ok(moveBaseOption({ onLotId: 'turner-1205-white-house', claimedSiteId: 'turner-1205-white-house' }).show === false, 'hidden on the home lot');
ok(moveBaseOption({ onLotId: null, claimedSiteId: 'turner-1205-white-house' }).show === false, 'hidden off any lot');
ok(moveBaseOption({ onLotId: 'lee-st-house', claimedSiteId: 'turner-1205-white-house' }).show === true, 'shown on another lot');
ok(moveBaseOption({ onLotId: 'lee-st-house', claimedSiteId: 'turner-1205-white-house' }).text === 'Move base here — archives your current lot', 'exact pause-panel text');
ok(!bbSrc.includes("actionMain.textContent = 'Move base here'"), 'the move pill is off the on-screen action button');
ok(!bbSrc.includes("else if (elsewhere) {\n      actionMain.textContent"), 'no move mode pill in updatePrompt');
ok(htmlSrc.includes('<button id="move-base-btn" hidden>Move base here — archives your current lot</button>'), 'pause panel has the move-base button');
ok(htmlSrc.indexOf('id="move-base-btn"') > htmlSrc.indexOf('id="pause"') && htmlSrc.indexOf('id="move-base-btn"') < htmlSrc.indexOf('id="npc-dialogue"'), 'button sits inside the pause overlay');
ok(gameSrc.includes('function syncPauseBaseBtn()') && gameSrc.includes("btn.hidden = !opt.show;") && gameSrc.includes("onClick('move-base-btn'"), 'pause button syncs and works');
ok(bbSrc.includes('getMoveOption: () => {') && bbSrc.includes('moveBaseHere: () => {'), 'build controller exposes move option and action');

// 6. Repair loop: one-tap rubble repair with cost, dawn report lists damaged pieces.
ok(repairPillText({ count: 1, label: 'Fence', rubble: true }).main === 'Repair Fence · rubble', 'single rubble piece is a named one-tap Repair');
ok(repairPillText({ count: 1, label: 'Fence', rubble: false }).main === 'Repair Fence', 'single damaged piece is named');
ok(repairPillText({ count: 3 }).main === 'Repair all (3)', 'several damaged pieces stay Repair all');
ok(bbSrc.includes('const pill = repairPillText(info);') && bbSrc.includes('repairAllMain.textContent = pill.main;'), 'repair pill text comes from repairPillText');
ok(gameSrc.includes("label: list.length === 1 ? lastName : '', rubble: list.length === 1 && lastRubble"), 'repair all info carries the single piece name and rubble flag');
ok(damageSummaryLine([{ label: 'Fence', hp: 34, maxHp: 60, destroyed: false }, { label: 'Barricade', hp: 0, maxHp: 90, destroyed: true }]) === 'Damaged: Fence 34/60 · Barricade rubble (0/90)', 'damage summary line names every damaged piece');
ok(damageSummaryLine([]) === '', 'no damage, no line');
ok(raidSrc.includes("import { damageSummaryLine } from './base_f6.js';") && raidSrc.includes('const summary = damageSummaryLine(damaged);'), 'dawn report uses the damage summary line');
ok(/const summary = damageSummaryLine\(damaged\);\n    if \(summary\) lines\.push\(summary\);/.test(raidSrc) && raidSrc.includes('dawnReportLines({ kind: currentMode'), 'summary line feeds the F7 three-line dawn report (what broke)');

// 7. Toll price in the choice label (TOLL_COST = 4 chits).
ok(TOLL_COST === 4, 'toll stays 4 chits');
ok(tollChoiceLabel(8) === 'Pay the toll — 4 chits', 'choice label shows 4 chits');
ok(tollChoiceLabel(0) === 'Run the roadblock — toll 4 chits', 'short on chits still shows the toll price');
ok(tollChoiceLabel() === 'Pay the toll — 4 chits', 'label without wallet context');
ok(arcsSrc.includes("'Toll checkpoint at Redrock — pay ' + TOLL_COST + ' chits, run, or choose a side'"), 'objective text shows the toll price');
ok(midLateObjective({ mid: 'mid-done', late: 'checkpoints' }, { earlyDone: true }).includes('4 chits'), 'midLateObjective shows 4 chits: ' + midLateObjective({ mid: 'mid-done', late: 'checkpoints' }, { earlyDone: true }));
ok(gameSrc.includes("label: tollChoiceLabel(inventory.chits || 0)"), 'game Use label uses tollChoiceLabel');

// 8. Phone build mode: 46 px minimum targets, palette fits 390x844, Done reachable.
ok(bbSrc.includes('#bb-done{min-height:46px'), 'Done is 46 px high');
ok(bbSrc.includes('.bb-tab{flex:1;min-height:46px;min-width:46px;'), 'tabs are 46 px targets');
ok(bbSrc.includes('.bb-opening{min-height:56px;min-width:46px;'), 'house openings are 46 px wide');
ok(bbSrc.includes('#bb-place-row{display:grid;grid-template-columns:repeat(4,46px) 52px minmax(60px,1fr);gap:5px}'), 'thumb row: four 46 px arrows + 52 px rotate + Place');
ok(bbSrc.includes('.bb-tile .bb-role{'), 'palette role line has CSS');
ok(bbSrc.includes('#bb-role{'), 'role description line has CSS');
ok(/#bb-panel\{[^}]*max-height:min\(60vh,400px\)/.test(bbSrc), 'palette stays inside 400 px of the 844 px screen');
ok(bbSrc.includes('#bb-tile') || bbSrc.includes('.bb-tile{flex:0 0 86px;min-height:108px;'), 'tile size fits four roles on a 390 px row');
ok(bbSrc.indexOf("const roleEl") > 0 && bbSrc.indexOf("scrollBody.append(head, stockEl, tabsEl, tilesEl, roleEl, statusEl, houseBox") > 0, 'role line sits above the status line, inside the scroll body');
// Done stays outside the scroll body, so it is always reachable.
ok(/const scrollBody = makeEl\('div', \{ id: 'bb-scroll' \}\);[\s\S]{0,400}panel\.append\(scrollBody, controls\);/.test(bbSrc) && htmlSrc === htmlSrc, 'Done and controls stay pinned below the scroll body');

// 9. Palette rules: muted warm hexes only in base_f6 and the new HUD line.
ok(!/0x[0-9a-fA-F]{6}/.test(f6Src) && !/#[0-9a-fA-F]{6}/.test(f6Src), 'base_f6 adds no colours');
ok(hudSrc.includes('color: #e7c68a;'), 'yard line uses a muted warm colour');

console.log('f6 PASS (' + passed + ' checks)');

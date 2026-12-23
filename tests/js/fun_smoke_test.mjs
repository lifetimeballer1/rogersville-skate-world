// F0 truth baseline — smoke checks for the regressions found in GAME_FUN_PLAN §2.2.
//
// Run: node tests/js/fun_smoke_test.mjs            (real build; fails while a regression is live)
//      node tests/js/fun_smoke_test.mjs --selftest (same checks on fixed fixtures; must all pass)
//
// Every check names the finding it guards. A check that cannot read the shipped
// source throws Lack and is reported as ERROR, never as a pass.
// Boxes are computed from the CSS the page ships at 390x844 (declared values),
// not measured in a rendered browser. The README says which checks are
// behavioural (real module) and which are source/CSS guards.

import assert from 'node:assert';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { createGuidedStart } from '../../web/guided_start.js';
import { HOME_SITE, defaultStoryState } from '../../web/story_state.js';
import {
  defaultMidLateState, advanceMidLateStory, lateChoiceCard, PIKE_SITE, TOLL_CHECKPOINT, BOUNTY_SITE, LEDGER_SITE,
  MID_STAGES, normalizeMidLateState, midChoiceCard, samPresence, samOutcome, samJournal, midLateObjective,
  hideRoll, kinshipGate, SAM_TRUST_KINSHIP,
} from '../../web/mid_late_arcs.js';
import { storyClipFor } from '../../web/story_actors.js';
import * as F11 from '../../web/f11_endings.js';
import * as F14 from '../../web/f14_sound.js';
import * as F15 from '../../web/f15_pacing.js';
import * as F16 from '../../web/f16_polish.js';
import { LANDMARK_SITES } from '../../web/landmarks.js';
import * as F10 from '../../web/f10_choices.js';
import {
  STORY_SITES, hazardsFromPois, sitesInsideHazards, nearestHazard,
} from '../../web/f8_tollmen.js';
import { normalizeMissions, missionHud, completeMission } from '../../web/missions.js';
import { createDrillFight, PHONE_FEEL } from '../../web/combat_f4.js';
import { createCombatState, tryDodge, incomingDamage } from '../../web/combat_feel.js';
import {
  pieceRole, baseGroundAt, yardStatus, damageSummaryLine, repairPillText, buildHintStep, moveBaseOption,
} from '../../web/base_f6.js';
import { tollChoiceLabel, TOLL_COST } from '../../web/mid_late_arcs.js';
import * as THREE from '../../web/three.module.js';
import {
  nightKindFor, nightSpawnPlan, duskWarning, dawnReportLines, homesteadCard,
} from '../../web/f7_nights.js';
import {
  normalizeChoiceLedger, recordChoice, consequences, sideOfferCard, sideJobCard, sideJobEffects,
  applySideChoice, combinedFailureSummary, defaultSideState, SIDE_JOB_IDS, chalkboardJobForDay,
} from '../../web/f10_choices.js';
import { RESOLVE_CHOICES_ALL } from '../../web/mid_late_arcs.js';
import * as F12 from '../../web/f12_tutorial.js';
import * as F13 from '../../web/f13_phone_ui.js';
import { nightProfile } from '../../web/night_ramp.js';
import { dayLengthFor } from '../../web/day_cycle.js';
import { createNightRaid } from '../../web/night_raid.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const VIEW = Object.freeze({ w: 390, h: 844 });
const read = (p) => readFileSync(join(ROOT, p), 'utf8');

class Lack extends Error {}

function loadFiles() {
  return {
    html: read('index.html'),
    survivalHud: read('web/survival_hud.js'),
    guidedStart: read('web/guided_start.js'),
    game: read('web/game.js'),
    baseBuild: read('web/base_build.js'),
    touchHud: read('web/touch_hud.js'),
    missions: normalizeMissions(JSON.parse(read('data/game/missions.json'))),
    combatF4: existsSync(join(ROOT, 'web/combat_f4.js')) ? read('web/combat_f4.js') : '',
    baseF6: existsSync(join(ROOT, 'web/base_f6.js')) ? read('web/base_f6.js') : '',
    nightRaid: read('web/night_raid.js'),
    midLateArcs: read('web/mid_late_arcs.js'),
    storyActors: read('web/story_actors.js'),
    story: read('web/story_state.js'),
    haulF5: existsSync(join(ROOT, 'web/haul_f5.js')) ? read('web/haul_f5.js') : '',
    fieldKit: read('web/field_kit.js'),
    riskMapUi: read('web/risk_map_ui.js'),
    weaponsJs: read('web/weapons.js'),
    lootTables: JSON.parse(read('data/game/loot_tables.json')),
    journalUi: existsSync(join(ROOT, 'web/journal_ui.js')) ? read('web/journal_ui.js') : '',
    baseSites: JSON.parse(read('data/game/base_sites.json')),
    livePagesPath: 'docs/evidence/fun_audit/live_pages.json',
    livePages: existsSync(join(ROOT, 'docs/evidence/fun_audit/live_pages.json'))
      ? JSON.parse(read('docs/evidence/fun_audit/live_pages.json')) : null,
    pois: JSON.parse(read('data/game/pois.json')),
    f10: read('web/f10_choices.js'),
    f11: existsSync(join(ROOT, 'web/f11_endings.js')) ? read('web/f11_endings.js') : '',
    f12: existsSync(join(ROOT, 'web/f12_tutorial.js')) ? read('web/f12_tutorial.js') : '',
    f13: existsSync(join(ROOT, 'web/f13_phone_ui.js')) ? read('web/f13_phone_ui.js') : '',
    f14: existsSync(join(ROOT, 'web/f14_sound.js')) ? read('web/f14_sound.js') : '',
    f15: existsSync(join(ROOT, 'web/f15_pacing.js')) ? read('web/f15_pacing.js') : '',
    f16: existsSync(join(ROOT, 'web/f16_polish.js')) ? read('web/f16_polish.js') : '',
    f16MigDoc: existsSync(join(ROOT, 'docs/design/F16_SAVE_MIGRATIONS.md')) ? read('docs/design/F16_SAVE_MIGRATIONS.md') : '',
    f16AccDoc: existsSync(join(ROOT, 'docs/design/F16_ACCESSIBILITY.md')) ? read('docs/design/F16_ACCESSIBILITY.md') : '',
    f16Sheet: existsSync(join(ROOT, 'docs/design/F16_DEVICE_TEST_SHEET.md')) ? read('docs/design/F16_DEVICE_TEST_SHEET.md') : '',
    f16Gate: existsSync(join(ROOT, 'docs/design/F16_FUN_GATE.md')) ? read('docs/design/F16_FUN_GATE.md') : '',
    survivalSave: read('web/survival_save.js'),
    f15Doc: existsSync(join(ROOT, 'docs/design/F15_UNLOCK_TABLE.md')) ? read('docs/design/F15_UNLOCK_TABLE.md') : '',
    f15PaceDoc: existsSync(join(ROOT, 'docs/design/F15_PACING_RESULTS.md')) ? read('docs/design/F15_PACING_RESULTS.md') : '',
    f15Test: existsSync(join(ROOT, 'tests/js/f15_pacing_test.mjs')) ? read('tests/js/f15_pacing_test.mjs') : '',
    gameAudio: read('web/game_audio.js'),
    lootInteriors: read('web/loot_interiors.js'),
  };
}

// ---- tiny geometry helpers ------------------------------------------------
function num(text, re, what) {
  const m = String(text).match(re);
  if (!m) throw new Lack(`cannot read ${what} from the shipped source (${re})`);
  return Number(m[1]);
}
function box(x0, y0, x1, y1, label) { return { x0, y0, x1, y1, label }; }
function intersects(a, b) {
  return a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;
}
function cssPx(value, axis) {
  const v = String(value).trim();
  const m = v.match(/calc\(\s*(-?\d+(?:\.\d+)?)px/);
  if (m) return Number(m[1]);
  const n = v.match(/^(-?\d+(?:\.\d+)?)px$/);
  if (n) return Number(n[1]);
  throw new Lack(`cannot parse length "${value}"`);
}
function vwMax(rule, axis) {
  const m = String(rule).match(axis === 'w'
    ? /max-width:\s*min\(\s*(\d+)vw\s*,\s*(\d+)px/
    : /max-height:\s*min\(\s*(\d+)vw\s*,\s*(\d+)px/);
  if (!m) return null;
  const size = axis === 'w' ? VIEW.w : VIEW.h;
  return Math.min((Number(m[1]) / 100) * size, Number(m[2]));
}

// ---- 1. guide home target (behavioural: real guided_start.js) -------------
function guideHomeTarget(files, getHouseSiteId) {
  const makeEl = () => ({
    id: '', type: '', textContent: '', innerHTML: '', title: '',
    style: {}, dataset: {}, children: [], _q: {},
    classList: { _s: new Set(), add(c) { this._s.add(c); }, remove(...c) { c.forEach((x) => this._s.delete(x)); }, toggle(c, on) { if (on) this._s.add(c); else this._s.delete(c); return !!on; }, contains(c) { return this._s.has(c); } },
    setAttribute() {}, appendChild(c) { this.children.push(c); return c; },
    addEventListener() {}, querySelector(sel) { if (!this._q[sel]) this._q[sel] = makeEl(); return this._q[sel]; },
    get offsetWidth() { return 0; },
  });
  const body = makeEl();
  const head = makeEl();
  const panel = makeEl();
  panel.id = 'guide-hud';
  globalThis.document = {
    body, head,
    getElementById(id) { return id === 'guide-hud' ? panel : null; },
    createElement() { return makeEl(); },
    head,
  };
  const vec = () => ({ x: 0, y: 0, z: 1, set(x, y, z) { this.x = x; this.y = y; this.z = z; } });
  const node = () => ({ position: vec(), rotation: { x: 0, set() {} }, visible: true, renderOrder: 0, isMesh: false, add() {}, traverse() {}, clone() { return node(); } });
  const geo = function Geo() {};
  class V3 { constructor() { this.x = 0; this.y = 0; this.z = 1; } set(x, y, z) { this.x = x; this.y = y; this.z = z; } }
  globalThis.THREE = {
    Group: function Group() { const n = node(); n.add = function (c) { this.children = this.children || []; this.children.push(c); }; return n; },
    Mesh: function Mesh() { return node(); },
    MeshBasicMaterial: function M() { return {}; },
    MeshLambertMaterial: function M() { return {}; },
    CylinderGeometry: geo, RingGeometry: geo, OctahedronGeometry: geo, BoxGeometry: geo,
    DoubleSide: 2, Vector3: V3,
  };
  const sites = files.baseSites.sites || [];
  const store = new Map();
  const guide = createGuidedStart({
    THREE: globalThis.THREE,
    scene: { add() {} },
    camera: { getWorldDirection(v) { v.x = 0; v.y = 0; v.z = -1; } },
    storage: { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)) },
    getSites: () => sites,
    getHouse: () => (getHouseSiteId ? { siteId: getHouseSiteId } : null),
    getClaimedSiteId: () => null,
    getPlayer: () => ({ x: 26, y: -630, h: 0 }),
    getDay: () => 1,
    getMode: () => 'play',
    isSurvival: () => true,
    getOnFoot: () => true,
    isIntroActive: () => false,
    getLoot: () => ({ nodes: () => [] }),
    groundHeight: () => 0,
    getBoardTemplate: () => null,
    roadRoute: null,
    sound: () => {},
  });
  guide.onRunStart();
  guide.debugForceStep(2);
  return { target: guide.targetInfo(), meta: panel._q['#guide-meta'].textContent };
}

function checkGuideHomeTarget(files, opts = {}) {
  const profileSite = opts.profileSiteId || 'lee-st-house'; // survival_save.js defaultProfile base.siteId
  let r;
  try { r = guideHomeTarget(files, profileSite); } catch (e) {
    throw new Lack(`could not run createGuidedStart() headless: ${e.message}`);
  }
  const t = r.target;
  if (!t) return { ok: false, detail: 'guide step "home" has no target' };
  const d = Math.hypot(t.x - HOME_SITE.x, t.y - HOME_SITE.y);
  const dist = Math.round(Math.hypot(t.x - 26, t.y + 630));
  if (d > 1 || t.siteId !== 'turner-1205-white-house') {
    return {
      ok: false,
      detail: `guide step "home" targets ${t.siteId} at ${t.x},${t.y} (${dist} m straight line from spawn, plate reads "${r.meta}"); `
        + `expected turner-1205-white-house at ${HOME_SITE.x},${HOME_SITE.y} (${Math.round(Math.hypot(HOME_SITE.x - 26, HOME_SITE.y + 630))} m). `
        + `Trigger: the guide resolves the lot from the profile default site "${profileSite}" (guided_start.js resolveSite, survival_save.js defaultProfile).`,
    };
  }
  return { ok: true, detail: `guide step "home" targets ${t.siteId} at ${t.x},${t.y}` };
}

// ---- 2. story objective hidden while the guide is active (CSS) ------------
function checkObjectiveHiddenByGuide(files) {
  const hideRe = /body\.guide-active[^{}]*\.sh-objective[^{}]*\{[^}]*display\s*:\s*none/;
  const sources = [['web/guided_start.js', files.guidedStart], ['index.html', files.html], ['web/survival_hud.js', files.survivalHud]];
  if (!/\.sh-objective/.test(files.survivalHud + files.html)) throw new Lack('no .sh-objective rule found in the shipped CSS');
  for (const [name, src] of sources) {
    const m = src.match(hideRe);
    if (m) {
      return {
        ok: false,
        detail: `${name} ships "${m[0].replace(/\s+/g, ' ')}": while body.guide-active is set, the story objective plate is display:none, `
          + 'so every story stage (help, hunter, watcher, Nathan, street fight, Sam, Shepherd search) is shown with the guide plate instead of the beat.',
      };
    }
  }
  return { ok: true, detail: 'no CSS rule hides .sh-objective while body.guide-active is set' };
}

// ---- 3. side buttons over story cards at 390x844 (CSS boxes) --------------
function sideRail(files) {
  const g = files.game;
  const right = num(files.html, /body\.survival-mode #rsw-map-btn,body\.survival-mode #rsw-kit-btn,body\.survival-mode #build-btn\{right:calc\((\d+)px/, 'side-rail right');
  const size = num(files.html, /body\.survival-mode #rsw-map-btn,body\.survival-mode #rsw-kit-btn,body\.survival-mode #build-btn\{[^}]*?width:(\d+)px/, 'side-rail width');
  const top = (id) => num(files.html, new RegExp(`body\\.survival-mode #${id}\\{top:calc\\((\\d+)px`), `${id} top`);
  const zInline = (idRe) => {
    const m = g.match(new RegExp(idRe + '[\\s\\S]{0,900}?z-index:(\\d+)'));
    if (!m) throw new Lack(`cannot read inline z-index for ${idRe} from web/game.js`);
    return Number(m[1]);
  };
  const zBuild = num(g.match(/function cornerButton[\s\S]{0,900}?\n}/)?.[0] || '', /z-index:(\d+)/, 'cornerButton z-index');
  const x0 = VIEW.w - right - size;
  const rail = [
    { ...box(x0, top('build-btn'), x0 + size, top('build-btn') + size, 'Build'), z: zBuild },
    { ...box(x0, top('rsw-map-btn'), x0 + size, top('rsw-map-btn') + size, 'Map'), z: zInline("riskBtn\\.id = 'rsw-map-btn'") },
    { ...box(x0, top('rsw-kit-btn'), x0 + size, top('rsw-kit-btn') + size, 'Kit'), z: zInline("kitBtn\\.id = 'rsw-kit-btn'") },
  ];
  const hudZ = num(files.survivalHud.match(/#rsw-survival-hud \{[\s\S]{0,500}?\n\}/)?.[0] || '', /z-index:\s*(\d+)/, '#rsw-survival-hud z-index');
  // F1: while a modal story card is open the HUD raises itself above the rail.
  const cardOnZ = (() => {
    const m = files.survivalHud.match(/#rsw-survival-hud\.sh-card-on\s*\{[^}]*z-index:\s*(\d+)/);
    return m ? Number(m[1]) : null;
  })();
  return { rail, x0, size, hudZ, cardOnZ };
}

function storyCards(files, railInfo) {
  const hud = files.survivalHud;
  const html = files.html;
  const arrivalZ = num(hud, /#rsw-survival-hud \.sh-arrival \{ z-index:\s*(\d+)/, 'sh-arrival z-index');
  const letterZ = num(hud, /#rsw-survival-hud \.sh-letter \{ z-index:\s*(\d+)/, 'sh-letter z-index');
  const dialogRule = html.match(/#npc-dialogue \{[^}]*\}/)?.[0] || '';
  const dialogZ = num(dialogRule, /z-index:\s*(\d+)/, '#npc-dialogue z-index');
  const dW = num(dialogRule, /width:\s*min\((\d+)px\s*,\s*92vw\)/, '#npc-dialogue width');
  const survRule = html.match(/body\.survival-mode #npc-dialogue \{[^}]*\}/)?.[0] || '';
  const dTop = num(survRule, /top:\s*calc\((\d+)px/, 'survival #npc-dialogue top');
  const mh = survRule.match(/max-height:\s*min\((\d+)vh\s*,\s*(\d+)px\)/);
  if (!mh) throw new Lack('cannot read survival #npc-dialogue max-height');
  const dH = Math.min((Number(mh[1]) / 100) * VIEW.h, Number(mh[2]));
  const dWpx = Math.min(dW, 0.92 * VIEW.w);
  const dx0 = (VIEW.w - dWpx) / 2;
  // Effective z of the in-HUD overlays: the HUD stacking context, raised to
  // .sh-card-on while an arrival/letter card is open (F1).
  const overlayZ = Math.max(railInfo.hudZ, railInfo.cardOnZ == null ? railInfo.hudZ : railInfo.cardOnZ);
  const overlayNote = `z ${arrivalZ}/${letterZ} inside HUD z ${railInfo.hudZ} (HUD z ${railInfo.cardOnZ == null ? 'unchanged' : railInfo.cardOnZ} while .sh-card-on)`;
  const cards = [
    { ...box(0, 0, VIEW.w, VIEW.h, 'arrival card (full-screen overlay)'), z: overlayZ, zNote: overlayNote },
    { ...box(0, 0, VIEW.w, VIEW.h, 'letter card (full-screen overlay)'), z: overlayZ, zNote: overlayNote },
    { ...box(dx0, dTop, dx0 + dWpx, dTop + dH, 'dialogue card (#npc-dialogue)'), z: dialogZ, zNote: `z ${dialogZ}` },
  ];
  return cards;
}

function checkSideButtonsOverCards(files) {
  const railInfo = sideRail(files);
  const cards = storyCards(files, railInfo);
  const bad = [];
  for (const c of cards) {
    for (const b of railInfo.rail) {
      if (!intersects(c, b)) continue;
      if (c.z <= b.z) {
        const tie = c.z === b.z ? ' (z tie; the button is appended to body later and paints on top: phone_letter_390x844.png)' : '';
        bad.push(`${c.label} [${Math.round(c.x0)}..${Math.round(c.x1)} x ${Math.round(c.y0)}..${Math.round(c.y1)}, ${c.zNote}] `
          + `under ${b.label} button [${b.x0}..${b.x1} x ${b.y0}..${b.y1}, z ${b.z}]${tie}`);
      }
    }
  }
  if (bad.length) {
    return { ok: false, detail: `at ${VIEW.w}x${VIEW.h} the side rail is drawn over story cards: ${bad.join('; ')}` };
  }
  return { ok: true, detail: 'no side-rail button stacks over an in-HUD story card at 390x844' };
}

// ---- 4. clipped toast (CSS box + Georgia-bold estimate) -------------------
const GEORGIA_BOLD = { // advance widths in em, bold serif, approximate
  ' ': 0.25, '·': 0.30, ',': 0.25, '.': 0.25, '-': 0.33, '—': 1.0,
  F: 0.58, C: 0.70, o: 0.56, u: 0.58, n: 0.58, d: 0.58, c: 0.50, l: 0.28, t: 0.36, h: 0.58, m: 0.88,
  a: 0.50, k: 0.55, s: 0.48, r: 0.40, e: 0.50, f: 0.35, g: 0.52, p: 0.58, w: 0.76, y: 0.52, b: 0.58, i: 0.27,
  S: 0.62, U: 0.74, R: 0.70, L: 0.64, P: 0.64, B: 0.66, T: 0.62, W: 0.94, M: 0.88, A: 0.72, E: 0.60, I: 0.34,
  N: 0.76, O: 0.78, G: 0.76, D: 0.74, H: 0.76, K: 0.70, V: 0.70,
};
function textWidthEm(s) {
  let em = 0;
  for (const ch of s) {
    if (/[0-9]/.test(ch)) em += 0.50;
    else if (GEORGIA_BOLD[ch] != null) em += GEORGIA_BOLD[ch];
    else em += 0.52; // unknown lowercase / symbol
  }
  return em;
}
function checkToastFits(files, opts = {}) {
  const rule = files.html.match(/body\.survival-mode #toast\{[^}]*max-width:min\((\d+)vw,\s*(\d+)px\)[^}]*\}/)?.[0];
  if (!rule) throw new Lack('cannot read the phone #toast max-width rule from index.html');
  const maxW = Math.min((Number(rule.match(/max-width:min\((\d+)vw/)[1]) / 100) * VIEW.w, Number(rule.match(/max-width:min\(\d+vw,\s*(\d+)px/)[1]));
  const pad = files.html.match(/#toast \{\s*padding:\s*(\d+)px\s+(\d+)px/);
  if (!pad) throw new Lack('cannot read #toast padding from index.html');
  const padX = Number(pad[2]);
  const fs = num(files.html.match(/#toast \{[^}]*\}/)?.[0] || '', /font-size:\s*(\d+)px/, '#toast font-size');
  const line = opts.line || 'Found 2 cloth · Common';
  const textW = textWidthEm(line) * fs;
  const fit = maxW - 2 * padX;
  const margin = fit - textW;
  if (textW > fit) {
    return { ok: false, unseen: true, detail: `toast line "${line}" estimates ${Math.round(textW)} px at ${fs} px Georgia bold; the one-line content box is ${Math.round(fit)} px (max-width ${maxW} px minus ${padX} px padding each side) at ${VIEW.w}x${VIEW.h}` };
  }
  if (margin > 0.15 * textW) {
    return {
      ok: true,
      detail: `toast line "${line}" fits: ${Math.round(textW)} px at ${fs} px Georgia bold against a ${fit.toFixed(1)} px content box `
        + `(max-width ${maxW.toFixed(1)} px minus ${padX} px padding each side) at ${VIEW.w}x${VIEW.h}: ${margin.toFixed(1)} px margin `
        + `(${Math.round(100 * margin / textW)}% of the estimate, more than the ~10% error of the font metric); the toast also wraps instead of clipping. `
        + 'Rendered measurement: docs/evidence/fun_f1/playtest_state.json',
    };
  }
  return {
    ok: true, unseen: true,
    detail: `CANNOT SEE the clipped toast: "${line}" estimates ${Math.round(textW)} px against a ${fit.toFixed(1)} px content box `
      + `(max-width ${maxW.toFixed(1)} px minus ${padX} px padding each side, ${fs} px Georgia bold): `
      + `${(fit - textW).toFixed(1)} px margin. The estimate's own error is larger than that margin, so the clip in phone_step2_cache_390x844.png `
      + 'is not confirmed or ruled out here; it needs a rendered-browser text measurement.',
  };
}

// ---- 5. base pill over the health bars at 390x844 (CSS boxes) ------------
function checkPillOverNeeds(files) {
  const bb = files.baseBuild;
  const pillRule = bb.match(/#bb-action\{[^}]*\}/)?.[0];
  if (!pillRule) throw new Lack('cannot read #bb-action from web/base_build.js');
  const bottom = num(pillRule, /bottom:calc\((\d+)px/, '#bb-action bottom');
  const h = num(pillRule, /min-height:(\d+)px/, '#bb-action min-height');
  const padX = Number(pillRule.match(/padding:\s*\d+px\s+(\d+)px/)?.[1] || NaN);
  const fs = Number(pillRule.match(/font:\s*800\s+(\d+)px/)?.[1] || NaN);
  if (!Number.isFinite(padX) || !Number.isFinite(fs)) throw new Lack('cannot read #bb-action padding/font from web/base_build.js');
  const label = 'Move base here';
  const pillW = textWidthEm(label) * fs + 2 * padX + 2;
  const pill = box((VIEW.w - pillW) / 2, VIEW.h - bottom - h, (VIEW.w + pillW) / 2, VIEW.h - bottom, 'Move base here pill (#bb-action)');

  const needsRule = files.html.match(/body\.survival-mode #rsw-survival-hud \.sh-needs\{[^}]*\}/)?.[0];
  if (!needsRule) throw new Lack('cannot read the phone .sh-needs rule from index.html');
  const left = num(needsRule, /left:calc\((\d+)px/, '.sh-needs left');
  const needW = Math.min((Number(needsRule.match(/width:min\((\d+)vw/) [1]) / 100) * VIEW.w, Number(needsRule.match(/width:min\(\d+vw,(\d+)px/) [1]));
  const gap = num(needsRule, /gap:(\d+)px/, '.sh-needs gap');
  const fineRule = files.html.match(/body\.survival-mode:not\(\.rsw-touch\) #rsw-survival-hud \.sh-needs\{bottom:calc\((\d+)px[^}]*\}/);
  if (!fineRule) throw new Lack('cannot read the pointer-fine .sh-needs bottom rule from index.html');
  const bottomFine = Number(fineRule[1]);
  const keys = files.survivalHud.match(/const NEED_KEYS = \[([^\]]+)\]/);
  if (!keys) throw new Lack('cannot read NEED_KEYS from web/survival_hud.js');
  const rows = keys[1].split(',').map((s) => s.trim().replace(/^'|'$/g, '')).filter(Boolean);
  // phone rule: .sh-need height 24px (index.html)
  const needH = num(files.html, /body\.survival-mode #rsw-survival-hud \.sh-need\{[^}]*?height:(\d+)px/, '.sh-need height');
  const totalH = rows.length * needH + (rows.length - 1) * gap;
  const needs = box(left, VIEW.h - bottomFine - totalH, left + needW, VIEW.h - bottomFine, 'needs bars (.sh-needs)');
  if (!intersects(pill, needs)) {
    return { ok: true, detail: `pill ${Math.round(pill.y0)}..${Math.round(pill.y1)} and needs ${Math.round(needs.y0)}..${Math.round(needs.y1)} do not overlap at 390x844` };
  }
  const covered = rows.filter((_, i) => {
    const y0 = needs.y0 + i * (needH + gap);
    return intersects(pill, box(needs.x0, y0, needs.x1, y0 + needH, rows[i]));
  });
  if (!covered.length) return { ok: true, detail: 'pill intersects the needs panel but no bar row' };
  return {
    ok: false,
    detail: `"Move base here" pill (x ${Math.round(pill.x0)}..${Math.round(pill.x1)}, y ${Math.round(pill.y0)}..${Math.round(pill.y1)}) covers the `
      + `${covered.join(' + ')} bar${covered.length > 1 ? 's' : ''} of .sh-needs (x ${needs.x0}..${needs.x1}, y ${Math.round(needs.y0)}..${Math.round(needs.y1)}) at 390x844; `
      + `#bb-action bottom ${bottom}px vs pointer-fine .sh-needs bottom ${bottomFine}px.`,
  };
}

// ---- 6. late stage consumes a Use with no choice card --------------------
function functionBody(src, name) {
  const m = src.match(new RegExp(`function\\s+${name}\\s*\\([^)]*\\)\\s*\\{`));
  if (!m) throw new Lack(`cannot find function ${name}() in web/game.js`);
  let i = m.index + m[0].length, depth = 1;
  for (; i < src.length && depth > 0; i++) {
    if (src[i] === '{') depth++;
    else if (src[i] === '}') depth--;
  }
  return src.slice(m.index, i);
}

function checkLateUseHasChoice(files) {
  const body = functionBody(files.game, 'applyMidLateUse');
  const lineOf = (idx) => files.game.slice(0, files.game.indexOf(body) + idx).split('\n').length;
  const hard = /action\s*=\s*'(pay-toll|run-roadblock|pike-play-along|tell-families|pike-contradict|pike-leave|confront-pike|take-cut|leave-pike|read-notice|read-bounty)/g;
  const hits = [...body.matchAll(hard)];
  const anywhere = /midLateWorldCtx\(\{\s*anywhere:\s*true\s*\}\)/.test(body);
  const opensLateCard = /openLateChoiceCard\s*\(|openLateChoice\s*\(/.test(body);

  // behavioural half: the state module accepts an anywhere action at a late choice stage
  let moduleNote = '';
  try {
    const st0 = { ...defaultMidLateState(), mid: 'mid-done', late: 'pike', pikeStance: 'unset' };
    const rAny = advanceMidLateStory(st0, { anywhere: true, action: 'pike-play-along', day: 9, x: 0, y: 0 });
    const rNear = advanceMidLateStory(st0, { action: 'pike-play-along', day: 9, x: 0, y: 0 });
    const anyText = `advanceMidLateStory({anywhere:true, action:'pike-play-along'}) -> late ${rAny.state.late}, pikeStance ${rAny.state.pikeStance}; far-away without anywhere -> event ${rNear.event}`;
    if (rAny.state.late !== 'bounty' || rAny.event == null) moduleNote = ` (module no longer advances: ${anyText})`;
    else moduleNote = ` ${anyText}.`;
  } catch (e) { moduleNote = ` (module probe skipped: ${e.message})`; }

  if (hits.length || (anywhere && !opensLateCard)) {
    const where = hits.map((m) => `${m[0].replace(/\s+/g, ' ')} (game.js:~${lineOf(m.index)})`).join(', ');
    return {
      ok: false,
      detail: `applyMidLateUse() picks the late action itself: ${where || 'no literal action'}; `
        + `passes ${anywhere ? 'midLateWorldCtx({ anywhere: true })' : 'no anywhere ctx'}; `
        + `choice card opener for late: ${opensLateCard ? 'yes' : 'none'}. `
        + `A late Use press resolves the beat with no choice card.${moduleNote}`,
    };
  }
  return { ok: true, detail: `applyMidLateUse() opens a late choice card before advancing${moduleNote}` };
}

// ---- F2: journal opens ----------------------------------------------------
// Source + module: #journal-btn lives in the Pause panel, the risk map gets a
// #rm-journal-btn, both call openJournal() (pause first, then journalUi.open),
// the sheet body scrolls while the close button sits pinned in the footer
// (>= 44 px, inside the safe area), and journalModel() gives the sheet an ask.
function checkF2JournalOpens(files) {
  const notes = [];
  const j = files.journalUi;
  if (!/id="pause"[\s\S]*?id="journal-btn"[\s\S]*?id="story-panel"/.test(files.html)) {
    return { ok: false, detail: 'index.html: #journal-btn is not in the Pause panel (next to #story-btn)' };
  }
  if (!/getElementById\('journal-btn'\)[\s\S]{0,160}?openJournal\(\)/.test(files.game)) {
    return { ok: false, detail: 'web/game.js: #journal-btn has no openJournal() click handler' };
  }
  if (!/id = 'rm-journal-btn'[\s\S]{0,420}?openJournal\(\)/.test(files.game)) {
    return { ok: false, detail: 'web/game.js: the risk map header has no Journal button wired to openJournal()' };
  }
  if (!/function openJournal\(\)\{[\s\S]{0,260}?pauseGame\(\)[\s\S]{0,260}?journalUi\.open\(journalModelNow\(\)\)/.test(files.game)) {
    return { ok: false, detail: 'web/game.js: openJournal() must pause the game and open the sheet with journalModel()' };
  }
  if (!j) return { ok: false, detail: 'web/journal_ui.js is missing' };
  if (!/\.jr-body \{[^}]*overflow-y:\s*auto/.test(j)) return { ok: false, detail: 'journal body does not scroll (no overflow-y:auto on .jr-body)' };
  const mh = j.match(/\.jr-close \{[^}]*min-height:\s*(\d+)px/);
  if (!mh) return { ok: false, detail: 'journal close button has no declared min-height' };
  if (Number(mh[1]) < 44) return { ok: false, detail: `journal close button is ${mh[1]} px, under 44 px` };
  if (!/env\(safe-area-inset-top/.test(j) || !/env\(safe-area-inset-bottom/.test(j)) {
    return { ok: false, detail: 'journal sheet ignores the safe areas (no env(safe-area-inset-*))' };
  }
  const foot = j.match(/const foot = el\(doc, 'div', 'jr-foot'\);([\s\S]*?)root\.append\(head, body, foot\)/);
  if (!foot || !/closeBtn/.test(foot[1]) || !/body\.appendChild|body\.append\(/.test(j)) {
    return { ok: false, detail: 'journal close button is not pinned in .jr-foot outside the scrolling body' };
  }
  // behavioural: the phone sheet gets a real ask from the shipped missions.
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  const e2 = missionHud(files.missions, { early: 'help1', player: { x: 26, y: -630 }, flags: {}, contactsGone: {} });
  if (!e2 || !e2.ask) return { ok: false, detail: 'journalModel source (missionHud) returned no ask for E2' };
  const jmSrc = read('web/missions.js');
  if (!/export function journalModel\(/.test(jmSrc) || !/story\.missionsDone\.slice\(-3\)\.reverse\(\)/.test(jmSrc)) {
    return { ok: false, detail: 'journalModel() does not cap the recent beats at the last 3' };
  }
  return { ok: true, detail: `journal opens from Pause (#journal-btn) and Map (#rm-journal-btn); body scrolls, close ${mh[1]} px pinned in the safe area; E2 ask "${e2.ask}"` };
}

// ---- F2: completion card fits 844 with its button visible -----------------
// CSS boxes at 390x844 from the shipped CSS + the DOM order in survival_hud.js:
// the panel is max-height:100% inside a 12 px safe-area overlay, the body is
// the only scrolling part (flex:1 1 auto; min-height:0; overflow-y:auto) and
// the action row is a flex:0 0 auto sibling outside the body, so Continue and
// Later stay pinned at the bottom inside the 844 px view.
function checkF2CardFits(files) {
  const css = files.survivalHud, src = files.survivalHud;
  const grab = (re, what) => { const m = css.match(re); if (!m) throw new Lack(`cannot read ${what} for the mission card from survival_hud.js`); return m; };
  const overlayPadT = num(css, /\.sh-mission \{[^}]*padding:\s*calc\((\d+)px \+ env\(safe-area-inset-top/, 'mission overlay top pad');
  const overlayPadB = num(css, /\.sh-mission \{[^}]*calc\((\d+)px \+ env\(safe-area-inset-bottom/, 'mission overlay bottom pad');
  const panelPad = grab(/\.sh-mission-panel \{[^}]*padding:\s*(\d+)px \d+px (\d+)px/, 'panel padding');
  const panelMax = grab(/\.sh-mission-panel \{[^}]*max-height:\s*([^;]+);/, 'panel max-height')[1].trim();
  grab(/\.sh-mission-body \{[^}]*flex:\s*1 1 auto[^}]*min-height:\s*0[^}]*overflow-y:\s*auto/, 'scrolling body');
  grab(/\.sh-mission-actions \{[^}]*flex:\s*0 0 auto/, 'pinned action row');
  const btnH = num(css, /\.sh-mission-actions button \{[^}]*min-height:\s*(\d+)px/, 'button min-height');
  if (panelMax !== '100%') return { ok: false, detail: `.sh-mission-panel max-height is "${panelMax}", so the card can grow past the view` };
  if (btnH < 44) return { ok: false, detail: `completion buttons are ${btnH} px, under 44 px` };
  // DOM: the action row is appended to the panel (not to the scrolling body).
  if (!/missionPanel\.append\(missionKicker, missionTitle, missionBody, missionActions\);/.test(src)) {
    return { ok: false, detail: 'mission actions are not a pinned sibling of the scrolling body' };
  }
  if (/missionBody\.append\([^)]*missionActions/.test(src)) {
    return { ok: false, detail: 'mission actions sit inside the scrolling body and can scroll out of view' };
  }
  // Geometry estimate at 844: panel max = view - overlay padding; fixed parts
  // (panel padding, kicker, 2-line title at 23px/1.16, 3 gaps, action row)
  // must leave a positive scrolling body.
  const panelMaxH = VIEW.h - overlayPadT - overlayPadB;
  const fixedH = Number(panelPad[1]) + Number(panelPad[2]) + 11 * 1.2 + 2 * 23 * 1.16 + 3 * 10 + btnH + 2;
  const bodyH = panelMaxH - fixedH;
  if (bodyH < 120) return { ok: false, detail: `scrolling body would get ${Math.round(bodyH)} px at 844 (panel ${panelMaxH} px, fixed parts ${Math.round(fixedH)} px)` };
  if (!/focusEl\(missionContinueBtn\)/.test(src)) return { ok: false, detail: 'Continue is not focused when the card opens' };
  return { ok: true, detail: `panel max ${panelMaxH} px at 844, fixed parts ${Math.round(fixedH)} px, body scrolls ${Math.round(bodyH)} px, Continue/Later pinned ${btnH} px` };
}

// ---- F2: the plate shows one step -----------------------------------------
// Behaviour on the real missions + source: missionHud() gives one ask, one
// step id, one string and at most one distance; game.js writes mh.ask as the
// first line and mh.stepText as the second.
function f2Ctx(early, extra = {}) {
  return {
    early, mid: 'none', late: 'none', mainDone: false, day: 1, player: { x: 26, y: -630 },
    flags: { arrivalSeen: false, letterRead: false, claimed: false, barricaded: false },
    contactsGone: {}, ...extra,
  };
}
function checkF2PlateOneStep(files) {
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  let n = 0;
  for (const m of files.missions.filter((x) => x.arc === 'early')) {
    for (const st of m.stages) {
      const hud = missionHud(files.missions, f2Ctx(st));
      if (!hud) return { ok: false, detail: `missionHud() returned nothing for early stage ${st}` };
      if (hud.id !== m.id) return { ok: false, detail: `stage ${st} shows mission ${hud.id}, expected ${m.id}` };
      if (typeof hud.step !== 'string' || !hud.stepId) return { ok: false, detail: `${m.id} step is not one step (${hud.stepId})` };
      const dist = hud.stepText.match(/— \d+ m/g) || [];
      if (hud.target && dist.length !== 1) return { ok: false, detail: `${m.id} step line carries ${dist.length} distances: "${hud.stepText}"` };
      if (hud.line !== hud.ask + ' — ' + hud.stepText) return { ok: false, detail: `${m.id} plate line is not ask + one step` };
      if (m.id === 'E1' && hud.plate !== false) return { ok: false, detail: 'E1 plate must stay off (guide owns it during arrival)' };
      n++;
    }
  }
  if (!/function storyPlateLine\(\)\{[\s\S]{0,900}?missionHudNow\(\)/.test(files.game)) {
    return { ok: false, detail: 'web/game.js storyPlateLine() does not read missionHud()' };
  }
  if (!/else if \(!night && mh && mh\.plate && storyPlateLine\(\)\) \{ objText = mh\.ask; objSub = mh\.stepText; \}/.test(files.game)) {
    return { ok: false, detail: 'web/game.js updateSurvivalHud() does not write the mission ask + one step' };
  }
  if (!/hud\.setObjective\(objText, objSub\);/.test(files.game)) {
    return { ok: false, detail: 'the HUD objective only receives one string; the step line is dropped' };
  }
  return { ok: true, detail: `${n} early stages each show one ask + one step + one distance (E2 from spawn ${missionHud(files.missions, f2Ctx('help1')).distanceM} m); plate writes mh.ask / mh.stepText` };
}

// ---- F2/F12: no competing guide line --------------------------------------
// Source + behaviour: F12 folds the guide into the story/mission plate. No
// hint chip, no guide-hint override: while a story plate is active the guide
// panel, marker and hint are hidden, and the guide's own plate shows only in
// free roam after the early arc. The plate keeps exactly one ask + step.
function checkF2NoCompetingDistance(files) {
  const chips = files.guidedStart.match(/export const GUIDE_CHIPS = \{([\s\S]*?)\};/);
  if (!chips) throw new Lack('GUIDE_CHIPS not found in web/guided_start.js');
  if (/\d+\s*m\b/.test(chips[1])) return { ok: false, detail: 'GUIDE_CHIPS contains a distance; the hint chip competes with the plate' };
  const g = files.guidedStart;
  if (g.includes("classList.toggle('guide-chip'") || g.includes("classList.toggle('guide-hint'") || g.includes('#guide-hud.guide-chip{') || g.includes('body.guide-hint #')) {
    return { ok: false, detail: 'the guide still runs a hint chip / guide-hint override beside the story plate (two objective lines)' };
  }
  if (!/const own = on && freeRoamGuide\(\) && !storyOwnsObjective\(\);/.test(g) || !/panel\.classList\.toggle\('guide-on', own\);/.test(g)) {
    return { ok: false, detail: 'the guide panel is not gated to free roam (guide-on must follow freeRoamGuide)' };
  }
  if (!/textEl\.textContent = step\.text;/.test(g)) return { ok: false, detail: 'the guide still writes a chip line beside the plate' };
  if (!/hintOnly: \(\) => false,/.test(g)) return { ok: false, detail: 'guide hintOnly still reports a chip' };
  if (!/isFreeRoamGuide: \(\) => guideFreeRoamNow\(\),/.test(files.game)) return { ok: false, detail: 'game.js does not tell the guide when free roam starts' };
  if (!/function guideFreeRoamNow\(\) \{[\s\S]*?storyState\.early !== 'early-done'[\s\S]*?m\.mainDone \|\| m\.late === 'late-done'/.test(files.game)) {
    return { ok: false, detail: 'free roam guide gate is not early-done + main story finished' };
  }
  if (!/isStoryPlateActive: \(\) => \{ try \{ return storyPlateActive\(\); \} catch \(e\) \{ return false; \} \}/.test(files.game)) {
    return { ok: false, detail: 'game.js no longer tells the guide that the story plate is active' };
  }
  if (!/function storyPlateActive\(\)\{ return !!storyPlateLine\(\); \}/.test(files.game)) {
    return { ok: false, detail: 'guide hint mode is not keyed off storyPlateLine()' };
  }
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  const hud = missionHud(files.missions, f2Ctx('help1'));
  const dist = (hud.stepText.match(/— \d+ m/g) || []).length;
  if (dist !== 1) return { ok: false, detail: `the plate carries ${dist} distances on E2, expected 1` };
  const plateFn = (files.game.match(/function storyPlateLine\(\)\{[\s\S]*?\n\}/) || [''])[0];
  if (!plateFn) throw new Lack('storyPlateLine() not found in web/game.js');
  if (!/if\(mh&&mh\.plate\)return mh\.line;/.test(plateFn)) {
    return { ok: false, detail: 'storyPlateLine() does not return the mission line (ask + one step + distance) when the mission plate is on' };
  }
  const distUses = plateFn.match(/earlyDistanceText/g) || [];
  if (distUses.length !== 1) {
    return { ok: false, detail: `storyPlateLine() calls earlyDistanceText ${distUses.length} times; only the no-mission fallback may add a distance` };
  }
  if (plateFn.indexOf('earlyDistanceText') < plateFn.indexOf('return mh.line;')) {
    return { ok: false, detail: 'earlyDistanceText is added before the mission branch (double distance on the plate)' };
  }
  return { ok: true, detail: `guide folded into the plate (no chip, panel only in free roam after early arc); the plate carries 1 distance on E2 (${hud.distanceM} m)` };
}

// ---- F2: fail-forward text names the thing --------------------------------
// Behaviour: when a contact is dead, hostile or missing the step swaps to the
// mission's fail-forward note and the ask/signal name the thing, not the person.
function checkF2FailForwardText(files) {
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  const people = /\b(Nathan|Della|May|Curtis|Leon|Sam|Vernon|Pike|Ruth|Eli)\b/;
  const probes = [
    ['E6', 'week', 'npc-nathan', 'Read the transmitter repair notes in the cabinet'],
    ['E6', 'nathan', 'npc-della', null],
    ['E7', 'council', 'npc-may-doss', null],
  ];
  for (const [id, stage, contact, wantAsk] of probes) {
    const hud = missionHud(files.missions, f2Ctx(stage, { contactsGone: { [contact]: true } }));
    if (!hud || hud.id !== id) return { ok: false, detail: `no mission for stage ${stage}` };
    if (!hud.failForward) return { ok: false, detail: `${id} stage ${stage} did not fail forward when ${contact} is gone` };
    if (wantAsk && hud.step !== wantAsk) return { ok: false, detail: `${id} fail-forward step is "${hud.step}", expected "${wantAsk}"` };
    if (people.test(hud.step + ' ' + hud.signal)) {
      return { ok: false, detail: `${id} fail-forward names a person: ask "${hud.step}", signal "${hud.signal}"` };
    }
  }
  for (const m of files.missions) for (const f of m.failForward) {
    if (people.test(f.ask) || people.test(f.signal)) return { ok: false, detail: `${m.id} fail-forward entry names a person: "${f.ask}" / "${f.signal}"` };
  }
  return { ok: true, detail: 'E6 nathan gone -> "Read the transmitter repair notes in the cabinet" / "Transmitter cabinet · repair notes"; no fail-forward text names a person' };
}

// ---- registry -------------------------------------------------------------
// ---- F3: every beat has an ask and one step, E5 never skips, one reward ----
function f3Ctx(early, extra = {}) {
  const flags = { arrivalSeen: early !== 'none', letterRead: early !== 'none', claimed: early === 'early-done',
    barricaded: false, lit: false, fallbackLead: false, ...(extra.flags || {}) };
  return { early, mid: 'none', late: 'none', mainDone: false, day: 3, player: { x: 26, y: -630 },
    flags, contactsGone: {}, ...extra, ...(extra.flags ? { flags } : {}) };
}
function checkF3BeatsAskOneStep(files) {
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  let n = 0;
  for (const m of files.missions.filter((x) => x.arc === 'early')) {
    if (typeof m.ask !== 'string' || m.ask.length < 4) return { ok: false, detail: `${m.id} has no ask` };
    for (const st of m.stages) {
      const dead = ['hunter-dead', 'hunter-escaped'].includes(st);
      const variants = dead ? [{ flags: { fallbackLead: false } }, { flags: { fallbackLead: true } }] : [{}];
      for (const v of variants) {
        const hud = missionHud(files.missions, f3Ctx(st, v));
        if (!hud || hud.id !== m.id) return { ok: false, detail: `stage ${st} shows ${hud && hud.id}, expected ${m.id}` };
        if (!hud.stepId || typeof hud.stepText !== 'string') return { ok: false, detail: `${m.id} ${st} has no single step` };
        const dist = hud.stepText.match(/\u2014 \d+ m/g) || [];
        if (hud.target && dist.length !== 1) return { ok: false, detail: `${m.id} ${st} step line carries ${dist.length} distances` };
        if (hud.line !== hud.ask + ' \u2014 ' + hud.stepText) return { ok: false, detail: `${m.id} ${st} plate is not ask + one step` };
        n++;
      }
    }
  }
  const e8 = missionHud(files.missions, f3Ctx('home'));
  if (!e8 || e8.stepId !== 'barricade') return { ok: false, detail: 'E8 first step must be the barricade' };
  const e8b = missionHud(files.missions, f3Ctx('home', { flags: { barricaded: true } }));
  if (!e8b || e8b.stepId !== 'light') return { ok: false, detail: 'E8 second step must be one light' };
  return { ok: true, detail: `${n} early stage variants each show one ask + one step (E5 dead: slate or note; E8: barricade -> light -> home)` };
}
function f3Walk(files, stages, opts = {}) {
  let save = { profile: { wallet: { wood: 4, chits: 0 }, economy: { learned: [] } }, story: defaultStoryState(), midLate: { samTrust: 0 } };
  const log = [];
  for (let i = 0; i < stages.length - 1; i++) {
    const st = stages[i], next = stages[i + 1];
    const hud = missionHud(files.missions, f3Ctx(st, opts));
    const nhud = missionHud(files.missions, f3Ctx(next, opts));
    if (!hud || !hud.id || (nhud && nhud.id === hud.id)) continue;
    const outcome = (next === 'hunter-dead' || next === 'hunter-escaped') ? next : null;
    const res = completeMission(save, files.missions, hud.id, { day: i + 1, outcome, ledger: hud.id === 'E5' ? hud.stepText : null });
    save = { profile: res.profile, story: res.story, midLate: save.midLate };
    log.push({ id: hud.id, atStage: next, already: res.already });
  }
  return { save, log };
}
const F3_BASE = ['none', 'help1', 'help2', 'investigate', 'trap', 'hunter-coming'];
const F3_TAIL = ['week', 'nathan', 'della', 'defend', 'council', 'power-out', 'power', 'home', 'early-done'];
const F3_WALKS = {
  caught: [...F3_BASE, 'caught', 'town', 'silent', ...F3_TAIL],
  dead: [...F3_BASE, 'hunter-dead', ...F3_TAIL],
  escaped: [...F3_BASE, 'hunter-escaped', ...F3_TAIL],
};
function checkF3E5NeverSkips(files) {
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  for (const [name, stages] of Object.entries(F3_WALKS)) {
    for (const flags of name === 'caught' ? [{}] : [{ fallbackLead: false }, { fallbackLead: true }]) {
      const w = f3Walk(files, stages, { flags });
      const e5 = w.log.find((e) => e.id === 'E5');
      if (!e5) return { ok: false, detail: `${name} path skips E5` };
      if (e5.atStage !== 'week') return { ok: false, detail: `${name} E5 completes at ${e5.atStage}, expected the week banner` };
      if (e5.already) return { ok: false, detail: `${name} E5 paid twice` };
      const done = w.save.story.missionsDone.map((e) => e.id);
      if (!done.includes('E4') || !done.includes('E5')) return { ok: false, detail: `${name} must finish E4 and E5` };
    }
  }
  const dead = f3Walk(files, F3_WALKS.dead, { flags: { fallbackLead: false } });
  const e5 = dead.save.story.missionsDone.find((e) => e.id === 'E5');
  if (!e5) return { ok: false, detail: 'dead hunter walk has no E5 row' };
  return { ok: true, detail: 'caught, dead and escaped hunters all complete E5 at the week banner; dead path reads slate (or note), never skips the beat' };
}
function checkF3OneRewardPerBeat(files) {
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  const w = f3Walk(files, F3_WALKS.caught);
  const ids = w.log.map((e) => e.id).join(',');
  if (ids !== 'E1,E2,E3,E4,E5,E6,E7,E8') return { ok: false, detail: `early walk completes ${ids}` };
  const rows = w.save.story.rewardLog.map((r) => r.id).join(',');
  if (rows !== 'E1,E2,E3,E4,E5,E6,E7,E8') return { ok: false, detail: `reward rows are ${rows}` };
  const again = completeMission(w.save, files.missions, 'E5', { day: 9 });
  if (!again.already || again.row !== null || again.story.rewardLog.length !== 8) return { ok: false, detail: 'repeat completion pays a second reward' };
  return { ok: true, detail: 'E1..E8 pay once each in order; a repeat completion is a no-op (8 reward rows)' };
}
function checkF3NoSecondPlate(files) {
  if (/grantMissionReward\(/.test(files.game)) return { ok: false, detail: 'web/game.js grants a mission reward itself (second reward path)' };
  const writes = (files.game.match(/hud\.setObjective\(objText, objSub\);/g) || []).length;
  if (writes !== 1) return { ok: false, detail: `web/game.js writes the two-line plate ${writes} times` };
  const other = (files.game.match(/hud\.setObjective\((?!objText, objSub\))/g) || []).length;
  // Single-argument objective writes (F1 radio hold, raid line, guide, night)
  // are not a plate; a second two-argument write would be.
  const twoArg = files.game.match(/hud\.setObjective\([^)]*,[^)]*\)/g) || [];
  if (twoArg.length !== 1 || twoArg[0] !== 'hud.setObjective(objText, objSub)') {
    return { ok: false, detail: `two-argument objective writes: ${twoArg.length} (${twoArg.join(' | ')})` };
  }
  void other;
  const mhAsk = (files.game.match(/mh\.ask/g) || []).length;
  if (mhAsk > 3) return { ok: false, detail: `mh.ask is written ${mhAsk} times (second plate writer)` };
  if (!/function storyPlateLine\(\)\{[\s\S]{0,900}?missionHudNow\(\)/.test(files.game)) return { ok: false, detail: 'storyPlateLine() does not read missionHudNow()' };
  if (/setObjective|missionHud/.test(read('web/early_scenes.js'))) return { ok: false, detail: 'web/early_scenes.js touches the plate' };
  return { ok: true, detail: 'one plate writer (mh.ask -> hud.setObjective(objText, objSub)), missionHudNow() is the only source, no reward grant in game.js' };
}

// ---- F4a: combat feel and enemies (headless guards) ------------------------
// F4a: wind-up exists before damage (behaviour: real combat_f4.js drill).
function checkF4WindupBeforeDamage() {
  const hits = [];
  const drill = createDrillFight({ onPlayerHit: (kind, dmg) => hits.push({ kind, dmg }) });
  const u = drill.spawn('hallow', 0, 1.6);
  const ctx = { px: 0, py: 0, noiseAge: 99 };
  drill.tick(0.016, ctx);
  if (!u.windup) return { ok: false, detail: 'Hallow in reach did not start a wind-up' };
  let t = 0;
  while (!hits.length && t < 2) { drill.tick(0.02, ctx); t += 0.02; }
  if (!hits.length) return { ok: false, detail: 'wind-up never landed' };
  if (t < PHONE_FEEL.windupSec - 0.06) return { ok: false, detail: `damage landed after ${t.toFixed(2)} s, before the ${PHONE_FEEL.windupSec} s hold` };
  return { ok: true, detail: `wind-up holds ${PHONE_FEEL.windupSec} s before the first hit (hit at ${t.toFixed(2)} s)` };
}

// F4a: dodge grants i-frames (behaviour: real combat_feel.js).
function checkF4DodgeIframes() {
  const s = createCombatState();
  if (!tryDodge(s)) return { ok: false, detail: 'dodge refused on a fresh state' };
  const d = incomingDamage(s, 9);
  if (d.damage !== 0 || !d.dodged) return { ok: false, detail: `hit during dodge dealt ${d.damage} damage` };
  const s2 = createCombatState();
  if (incomingDamage(s2, 9).damage !== 9) return { ok: false, detail: 'hit without a dodge did not land' };
  return { ok: true, detail: 'dodge gives i-frames: a hit during the dodge deals 0, a hit without it lands' };
}

// F4a: one reward path unchanged (source + module, same rule as F3).
function checkF4OneRewardPath(files) {
  if (/grantMissionReward\(/.test(files.game)) return { ok: false, detail: 'web/game.js grants a mission reward itself (second reward path)' };
  const calls = (files.game.match(/completeMission\(/g) || []).length;
  if (calls !== 1) return { ok: false, detail: `completeMission call sites: ${calls}` };
  const twoArg = files.game.match(/hud\.setObjective\([^)]*,[^)]*\)/g) || [];
  if (twoArg.length !== 1) return { ok: false, detail: `two-argument plate writes: ${twoArg.length}` };
  if (/rewardLog/.test(files.combatF4 || '')) return { ok: false, detail: 'combat_f4.js touches the reward log' };
  const E = ['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8'];
  let save = { profile: { wallet: { wood: 4, chits: 0 }, economy: { learned: [] } }, story: defaultStoryState(), midLate: { samTrust: 0 } };
  for (const id of E) {
    const res = completeMission(save, files.missions, id, { day: 5 });
    save = { profile: res.profile, story: res.story, midLate: save.midLate };
  }
  const again = completeMission(save, files.missions, 'E5', { day: 6 });
  const ids = save.story.rewardLog.map((r) => r.id).join(',');
  if (ids !== E.join(',')) return { ok: false, detail: `reward rows are ${ids}` };
  if (!again.already || again.row !== null) return { ok: false, detail: 'repeat completion paid again' };
  return { ok: true, detail: 'one completeMission call, one plate write, E1..E8 pay once, F4 code never touches rewards' };
}

// F4a: reload reachable on touch (source/CSS guards on the phone rig).
function checkF4ReloadOnTouch(files) {
  const touchRule = (files.touchHud.match(/body\.rsw-touch\.survival-mode #rsw-reload \{[^}]*\}/) || [''])[0];
  if (!touchRule) return { ok: false, detail: 'touch_hud.js has no survival-mode reload rule' };
  if (/display:\s*none/.test(touchRule)) return { ok: false, detail: 'touch_hud.js still hides #rsw-reload in survival-mode' };
  const htmlRule = (files.html.match(/body\.rsw-touch\.survival-mode #rsw-reload\{[^}]*\}/) || [''])[0];
  if (!htmlRule) return { ok: false, detail: 'index.html has no survival-mode reload rule' };
  if (/display:\s*none/.test(htmlRule)) return { ok: false, detail: 'index.html still hides #rsw-reload in survival-mode' };
  if (!files.touchHud.includes('<button id="rsw-reload"')) return { ok: false, detail: 'reload button missing from the touch rig' };
  if (!files.touchHud.includes('rsw.playerReload()')) return { ok: false, detail: 'reload tap is not wired to playerReload' };
  if (!files.game.includes('if (am && am.cur <= 0 && typeof weapons.reload === \'function\' && weapons.reload()) return true;')) {
    return { ok: false, detail: 'a fire tap on an empty gun does not reload' };
  }
  const m = htmlRule.match(/width:(\d+)px/);
  if (m && Number(m[1]) < 44) return { ok: false, detail: `reload target is ${m[1]} px, under 44 px` };
  return { ok: true, detail: 'Reload orb is visible in survival-mode with a gun out (44 px slot), tapped to playerReload, and an empty fire tap reloads' };
}

// ---- F5: loot, haul and economy -------------------------------------------
function checkF5HaulAtRisk(files) {
  if (!files.haulF5) return { ok: false, detail: 'web/haul_f5.js missing' };
  if (!files.haulF5.includes("line: 'HAUL ' + carried + ' · AT RISK ' + atRisk")) return { ok: false, detail: 'haulAtRisk line text missing' };
  if (!files.haulF5.includes('export function bankedFlash')) return { ok: false, detail: 'bankedFlash missing' };
  if (!files.survivalHud.includes("haulRiskEl.id = 'sh-haul-risk'")) return { ok: false, detail: 'HUD has no #sh-haul-risk element' };
  if (!files.survivalHud.includes('api.setHaulRisk = function setHaulRisk')) return { ok: false, detail: 'HUD has no api.setHaulRisk' };
  if (!files.survivalHud.includes('api.bankedFlash = function bankedFlash')) return { ok: false, detail: 'HUD has no api.bankedFlash' };
  if (!files.game.includes('hud.setHaulRisk(haulAtRisk({ haul }))')) return { ok: false, detail: 'game never feeds the haul risk to the HUD' };
  if (!files.game.includes('const bf = bankedFlash(r.moved);') || !files.game.includes('survival.hud.bankedFlash(bf)')) return { ok: false, detail: 'stash deposit does not fire the banked flash' };
  if (!files.survivalHud.includes('#rsw-survival-hud .sh-haul-risk') || !files.survivalHud.includes('#rsw-survival-hud .sh-haul-bank.sh-on')) return { ok: false, detail: 'haul risk CSS missing' };
  return { ok: true, detail: 'haul panel shows HAUL n · AT RISK n (#sh-haul-risk) from haulAtRisk, and fires BANKED +n on stash deposit' };
}

function checkF5PriceWhereSpent(files) {
  if (!files.haulF5.includes("export const PACK_CHITS = Object.freeze({ trail_pack: 8, frame_pack: 14, expedition_pack: 22 })")) return { ok: false, detail: 'pack chit prices missing' };
  if (!files.haulF5.includes("id: 'ammo', label: 'Ammo', cost: 6, rounds: 8")) return { ok: false, detail: 'ammo row (6 chits, 8 rounds) missing' };
  if (!files.game.includes('{ ...ammoRow(), gain: { ammo: AMMO_LINE.rounds } }')) return { ok: false, detail: 'ammo is not a Field Kit shop row' };
  if (!files.game.includes("label: 'Upgrade pack · ' + upgrade.chitCost + ' chits'")) return { ok: false, detail: 'workbench prompt does not show the chit price' };
  if (!files.game.includes('const paid = payCost(upgrade.cost);')) return { ok: false, detail: 'workbench pack upgrade does not charge the chit price' };
  if (!files.fieldKit.includes("item.cost + ' chits'")) return { ok: false, detail: 'Field Kit shop rows do not show the chit price' };
  if (!files.game.includes("rec.label + ' · ' + costStr")) return { ok: false, detail: 'build palette does not show piece costs' };
  return { ok: true, detail: 'prices show where spent: ammo 6 chits + rounds on the Field Kit row, pack upgrade 8/14/22 chits on the workbench prompt, piece costs on the build palette, toll 4 chits (gate)' };
}

function checkF5ReloadFromReserve(files) {
  const w = files.weaponsJs || '';
  if (!w.includes('reserve: Math.max(0, Math.round(Number(slot.reserve) || 0))')) return { ok: false, detail: 'activeAmmo does not expose the reserve' };
  if (!w.includes("if (reserve <= 0) { sfx('empty'); say('No spare rounds")) return { ok: false, detail: 'reload does not refuse an empty reserve' };
  if (!w.includes('slot.reserve = reserve - take;')) return { ok: false, detail: 'reload does not draw from the reserve' };
  if (!w.includes('strip[existing].reserve = res0 + add;')) return { ok: false, detail: 'ammo pickups do not go to the reserve' };
  if (!w.includes('function addReserve(rounds)')) return { ok: false, detail: 'no addReserve for bought ammo' };
  if (!files.game.includes('weapons.addReserve(item.gain.ammo)')) return { ok: false, detail: 'ammo purchase does not add reserve rounds' };
  return { ok: true, detail: 'pickups and bought ammo go to the reserve; the magazine stays the magazine; reload draws from the reserve and refuses when it is empty' };
}

// F6 P1: coarse-pointer boot (no baked ground grid) places pieces on the 1205 lot.
// F7: night 1 is one slow Hallow that bumps the barricade and leaves.
function checkF7Night1Hallow(files) {
  const kind = nightKindFor(1);
  const plan = nightSpawnPlan(1, { ramp: nightProfile(1) });
  if (kind !== 'hallow') return { ok: false, detail: 'night 1 kind is ' + kind };
  if (plan.kind !== 'hallow' || plan.wave !== 1 || !plan.passive || plan.maxHits !== 2) return { ok: false, detail: 'night 1 plan wrong: ' + JSON.stringify(plan) };
  if (plan.hitDamage * plan.maxHits >= 20 || plan.walkSpeed >= 1) return { ok: false, detail: 'night 1 Hallow is not small and slow' };
  if (nightProfile(1).label !== 'one slow Hallow' || nightProfile(1).raidCount !== 1 || nightProfile(1).hollowCap !== 0) return { ok: false, detail: 'night ramp row 1 not updated for D1' };
  if (!files.game.includes('...nightSpawnPlan(survivalDay, { deadlineNight: deadlineNightNow(), ramp: nightProfile(survivalDay) })')) return { ok: false, detail: 'nightfall does not start the F7 night plan' };
  if (!files.nightRaid.includes('const passive = !!(activePlan && activePlan.passive);') || !files.nightRaid.includes('if (maxHits > 0 && a.hitsDone >= maxHits) {')) return { ok: false, detail: 'night raid has no passive / maxHits bump path' };
  const dusk = duskWarning(1, { barricaded: false, lit: false });
  if (!dusk.includes('one slow Hallow') || !dusk.includes('Barricade the front door.') || dusk.includes('Light the yard')) return { ok: false, detail: 'night 1 dusk does not name one action: ' + dusk };
  const lit = duskWarning(1, { barricaded: true, lit: false });
  if (!lit.includes('Light the yard: one campfire.')) return { ok: false, detail: 'night 1 dusk after barricade does not point at the light: ' + lit };
  return { ok: true, detail: 'night 1 = one passive slow Hallow, 3 hp x 2 bumps (6 hp max), leaves on its own; dusk names one action (barricade door, then light the yard)' };
}

// F7: week deadline at zero = visible Shepherd night, never a game over.
function checkF7DeadlineShepherd(files) {
  if (nightKindFor(7, { deadlineNight: 7 }) !== 'shepherd') return { ok: false, detail: 'deadline night kind is not shepherd' };
  if (nightKindFor(6, { deadlineNight: 7 }) !== 'raider' || nightKindFor(8, { deadlineNight: 7 }) !== 'raider') return { ok: false, detail: 'Shepherd leaks outside the deadline night' };
  const ps = nightSpawnPlan(7, { deadlineNight: 7, ramp: { raidCount: 2 } });
  if (ps.kind !== 'shepherd' || ps.wave !== 2 || !ps.leaveIfLit) return { ok: false, detail: 'deadline plan wrong: ' + JSON.stringify(ps) };
  if (!files.story.includes('event:\'week-expired\'') || !files.story.includes('no game over')) return { ok: false, detail: 'story week-expired event / no-game-over line missing' };
  if (!files.game.includes("if(r.event==='week-expired'){") || !files.game.includes('SHEPHERD_NIGHT_TITLE')) return { ok: false, detail: 'week-expired has no visible Shepherd night card' };
  if (/weekExpired[^\n]*finishRun|finishRun[^\n]*weekExpired/.test(files.game)) return { ok: false, detail: 'the deadline reaches finishRun (game over)' };
  if (!files.game.includes("if (kind === 'shepherd') return modelPack.peek(MODEL_IDS.storyNpcs.shepherd)")) return { ok: false, detail: 'Shepherd does not use the Shepherd model' };
  if (!files.game.includes('isYardLit: () => homeLit(),')) return { ok: false, detail: 'raid does not know if the yard is lit' };
  if (!files.nightRaid.includes("if (currentMode === 'shepherd' && currentPlan && currentPlan.leaveIfLit")) return { ok: false, detail: 'Shepherd does not leave when the yard is lit' };
  const hb0 = files.nightRaid.indexOf('function hitBarrier(');
  const hb1 = files.nightRaid.indexOf('function beginLeaving(');
  const hb = hb0 > 0 && hb1 > hb0 ? files.nightRaid.slice(hb0, hb1) : '';
  const litAt = hb.indexOf('currentPlan.leaveIfLit');
  const dmgAt = hb.indexOf('opts.applyDamage(');
  if (!(litAt > 0 && dmgAt > 0 && litAt < dmgAt)) return { ok: false, detail: 'the Shepherd light check must run before any damage, in hitBarrier (one hit path, one light check)' };
  if (hb.slice(dmgAt).includes('currentPlan.leaveIfLit')) return { ok: false, detail: 'a second light check still sits after the damage' };
  if (!files.game.includes("title: 'NIGHT 3 · 1205', lines: [NIGHT3_EVENT_LINE]") ) return { ok: false, detail: 'night-3 line has no live HUD card' };
  return { ok: true, detail: 'deadline night = Shepherd kind (wave = raid count), lit yard makes it ride off, visible card at week-expired, no game over' };
}

// F7: dawn report = three short lines + banked.
function checkF7DawnThreeLines(files) {
  const a = dawnReportLines({ kind: 'raider', reason: 'held', damaged: [] });
  if (a.length !== 3) return { ok: false, detail: 'no-banked report has ' + a.length + ' lines' };
  if (a[0] !== 'Held: the raiders left at dawn.' || a[1] !== 'Broke: nothing.' || a[2] !== 'Cost: nothing stolen.') return { ok: false, detail: 'report lines wrong: ' + a.join(' | ') };
  const b = dawnReportLines({ kind: 'raider', reason: 'slain', kills: 2, damaged: [{ label: 'Fence', hp: 34, maxHp: 60, amount: 6 }], summary: 'Damaged: Fence 34/60', banked: 'Banked: 12 wood.' });
  if (b.length !== 4 || !b[0].includes('2 down') || b[1] !== 'Damaged: Fence 34/60' || !b[2].includes('6 hp off 1 piece') || b[3] !== 'Banked: 12 wood.') return { ok: false, detail: 'full report wrong: ' + b.join(' | ') };
  if (!files.nightRaid.includes("const reportLines = dawnReportLines({ kind: currentMode, reason: reason || 'raid', damaged, summary, stolen, kills: killsCount });")) return { ok: false, detail: 'night raid does not build the 3-line report' };
  if (!files.nightRaid.includes('killsCount += 1;') || !files.nightRaid.includes('kills: killsCount,')) return { ok: false, detail: 'kills are not counted in the report' };
  if (!files.game.includes('if (banked) dawnReport.lines.push(banked);')) return { ok: false, detail: 'dawn report has no banked line' };
  return { ok: true, detail: 'dawn report: Held / Damaged (what broke) / Cost, plus Banked when anything is held; kills counted' };
}

// F7: day 10 homestead card, then free roam with the night table held.
function checkF7HomesteadDay10(files) {
  if (homesteadCard(9).show) return { ok: false, detail: 'homestead card shows before day 10' };
  const c = homesteadCard(10, { shown: false });
  if (!c.show || c.title !== 'DAY 10 · HOMESTEAD' || c.lines.length !== 3) return { ok: false, detail: 'day 10 card wrong' };
  if (!c.lines.join(' ').includes('Free roam continues') || !c.lines.join(' ').includes('story ending')) return { ok: false, detail: 'card copy missing free roam / story ending' };
  if (homesteadCard(10, { shown: true }).show) return { ok: false, detail: 'homestead card repeats' };
  if (!files.game.includes('if (hc.show && !buildMode) showHomesteadCard();') || !files.game.includes('HOMESTEAD_FLAG')) return { ok: false, detail: 'homestead card is not wired at dawn' };
  if (nightProfile(10).raidCount !== 4 || nightProfile(14).raidCount !== 4 || nightProfile(14).hollowCap !== 16) return { ok: false, detail: 'night table not held after day 10' };
  return { ok: true, detail: 'day 10 dawn shows DAY 10 · HOMESTEAD once (free roam continues, story ending stays); night table held at 16 Hollow / 4 raiders' };
}

// F7: day lengths 600 / 660 / 720 / 780 / 840 and docs agree.
function checkF7DayLengths(files) {
  const want = [600, 660, 720, 780, 840];
  for (let d = 1; d <= 5; d++) if (dayLengthFor(d) !== want[d - 1]) return { ok: false, detail: 'day ' + d + ' is ' + dayLengthFor(d) + ' s, expected ' + want[d - 1] };
  if (dayLengthFor(12) !== 840) return { ok: false, detail: 'day 12 is ' + dayLengthFor(12) + ' s' };
  const docs = [files.gfp || read('docs/design/STORY_PLOT_DIAGRAM.md'), existsSync(join(ROOT, 'docs/design/FUN_CORE.md')) ? read('docs/design/FUN_CORE.md') : ''];
  if (/Day 1 is 240 s/.test(docs[0])) return { ok: false, detail: 'STORY_PLOT_DIAGRAM still says Day 1 is 240 s' };
  if (/dayLengthFor`: 240 s Day 1/.test(docs[1])) return { ok: false, detail: 'FUN_CORE still says dayLengthFor 240 s Day 1' };
  return { ok: true, detail: 'day lengths match: day 1 600 s, then 660 / 720 / 780 / 840 s; docs agree' };
}

// F7: a raid stops at the barricade AND at the fence (real night_raid module).
function checkF7BarricadeStops() {
  const run = (type, hp, day) => {
    const state = { pieces: [{ index: 0, type, hp, maxHp: hp, label: type === 'fence' ? 'Fence' : 'Barricade' }], banners: [] };
    const raid = createNightRaid({
      THREE, scene: new THREE.Scene(),
      getPieces: () => state.pieces,
      footprintOf: () => ({ cx: 0, cy: 0, hw: 1.0, hd: 0.15 }),
      maxHpOf: (p) => p.maxHp || 100,
      getSite: () => ({ id: 'site', centre_m: [0, 0], polygon_m: [[-8, -8], [8, -8], [8, 8], [-8, 8]] }),
      getClaimedSiteId: () => 'site',
      getPlayer: () => ({ x: 60, y: 60, crouch: false }),
      onPlayerHit: () => {}, onBanner: () => {},
      applyDamage: (index, amount) => { const p = state.pieces.find((x) => x.index === index); if (!p) return { ok: false }; const applied = Math.min(p.hp, amount); p.hp -= applied; return { ok: true, index, type: p.type, hp: p.hp, maxHp: p.maxHp, amount: applied, destroyed: p.hp <= 0 }; },
    });
    raid.start(day, { kind: 'raider', wave: 1, hitDamage: 3, interval: 0.4 });
    let stop = null;
    for (let i = 0; i < 700 && raid.isActive(); i++) {
      raid.update(0.1);
      const a = raid.state().actors[0];
      if (a && a.state === 'attacking') { stop = a; break; }
    }
    for (let i = 0; i < 40 && raid.isActive(); i++) raid.update(0.1);
    const rep = raid.getReport() || (raid.atDawn(), raid.getReport());
    return { stop, hp: state.pieces[0].hp, rep };
  };
  const b = run('barricade', 30, 4);
  if (!b.stop) return { ok: false, detail: 'barricade: raider never reached and stopped at it' };
  if (Math.abs(b.stop.y) <= 0.15) return { ok: false, detail: 'barricade: raider walked inside the footprint (y ' + b.stop.y + ')' };
  if (!(b.hp < 30)) return { ok: false, detail: 'barricade: no hp lost' };
  if (!b.rep || !b.rep.damaged.length || b.rep.damaged[0].type !== 'barricade' || !b.rep.lines[1].startsWith('Damaged: Barricade')) return { ok: false, detail: 'barricade: report does not list the barricade' };
  const f = run('fence', 24, 5);
  if (!f.stop || Math.abs(f.stop.y) <= 0.15 || !(f.hp < 24)) return { ok: false, detail: 'fence: raider did not stop outside and hit it' };
  if (!f.rep || f.rep.damaged[0].type !== 'fence') return { ok: false, detail: 'fence: report does not list the fence' };
  return { ok: true, detail: 'raiders stop outside the barricade (y ' + b.stop.y + ', hp 30->' + b.hp + ') and the fence (y ' + f.stop.y + ', hp 24->' + f.hp + '); dawn report lists each' };
}

function checkF6PhonePlace(files) {
  const lot = { x: 158, y: -681 };
  const phone = baseGroundAt({ grid: () => NaN, fallback: () => 9.5 }, lot.x, lot.y);
  if (phone !== 9.5) return { ok: false, detail: 'no grid (phone boot) does not fall back to the drawn ground: ' + phone };
  const desktop = baseGroundAt({ grid: () => 3.25, fallback: () => 9.5 }, lot.x, lot.y);
  if (desktop !== 3.25) return { ok: false, detail: 'grid is not used when it is loaded' };
  if (!Number.isFinite(phone)) return { ok: false, detail: 'phone ground is not finite' };
  if (!files.game.includes('sampleGround: (x, y) => baseGroundSample(x, y)')) return { ok: false, detail: 'base system is not wired to baseGroundSample' };
  if (files.game.includes('sampleGround: (x, y) => sampleGroundGrid(x, y), // grid-only')) return { ok: false, detail: 'old grid-only sampleGround is still wired' };
  if (!/function baseGroundSample\(x, y\) \{[\s\S]{0,420}loadGroundGrid\(\);/.test(files.game)) return { ok: false, detail: 'phone path does not kick the grid load' };
  return { ok: true, detail: 'coarse-pointer boot (grid NaN) places on the drawn ground (9.5), grid still wins when loaded (3.25), and the grid load is kicked once' };
}

// F6: piece roles in the palette (one short line each).
function checkF6Roles(files) {
  const want = { door: 'Slows them', fence: 'Stops them', campfire: 'Light — they fear it', beacon: 'Beacon — draws them', stash: 'Keeps your haul safe' };
  for (const [t, role] of Object.entries(want)) {
    if (pieceRole(t) !== role) return { ok: false, detail: `role for ${t} is "${pieceRole(t)}", expected "${role}"` };
  }
  if (!files.baseBuild.includes("makeEl('span', { class: 'bb-role' }, pieceRole(type))") ) return { ok: false, detail: 'palette tiles do not show the role' };
  if (!files.baseBuild.includes("const roleEl = makeEl('div', { id: 'bb-role' }, '');")) return { ok: false, detail: 'no selected-piece description line' };
  if (!files.baseBuild.includes('.bb-tile .bb-role{')) return { ok: false, detail: 'role line CSS missing' };
  return { ok: true, detail: 'roles: Door slows them · Fence stops them · Light they fear it · Beacon draws them · Stash keeps your haul safe, on every tile and the description line' };
}

// F6: yard status line while on the lot.
function checkF6YardStatus(files) {
  const s = yardStatus({ pieces: [{ type: 'fence', hp: 60, tier: 1 }, { type: 'fence', hp: 60, tier: 1 }, { type: 'campfire', hp: 60, tier: 1 }], openings: [{ id: 'front_door', tier: 1, hp: 80, maxHp: 100 }] });
  if (s.text !== 'YARD · 2 fences · 1 light · door 80%') return { ok: false, detail: 'yard line wrong: ' + s.text };
  if (yardStatus({ pieces: [], openings: [] }).fences !== 0) return { ok: false, detail: 'empty yard wrong' };
  if (!files.survivalHud.includes("yardEl.id = 'sh-yard'") || !files.survivalHud.includes('api.setYard = function setYard')) return { ok: false, detail: 'HUD has no yard line' };
  if (!files.game.includes('yardText = yardStatus({ pieces: base.listPieces(), openings: hi && hi.openings }).text;') || !files.game.includes('hud.setYard(yardText);')) return { ok: false, detail: 'game never feeds the yard line' };
  if (!files.game.includes('baseBuildUi && baseBuildUi.playerAtClaimedLot && baseBuildUi.playerAtClaimedLot()')) return { ok: false, detail: 'yard line asks the base system for playerAtClaimedLot (it lives on baseBuildUi) — the line stays empty on the lot' };
  return { ok: true, detail: 'yard line shows fence count, lights and door condition while on the claimed lot: ' + s.text };
}

// F6: move-base pill lives in the pause panel, never on the health bar or the home lot.
function checkF6MoveBasePause(files) {
  if (moveBaseOption({ onLotId: 'turner-1205-white-house', claimedSiteId: 'turner-1205-white-house' }).show) return { ok: false, detail: 'move option shows on the home lot' };
  const other = moveBaseOption({ onLotId: 'lee-st-house', claimedSiteId: 'turner-1205-white-house' });
  if (!other.show || other.text !== 'Move base here — archives your current lot') return { ok: false, detail: 'move option missing on another lot' };
  if (files.baseBuild.includes("actionMain.textContent = 'Move base here'")) return { ok: false, detail: 'move pill is still on the on-screen action button' };
  if (!files.html.includes('<button id="move-base-btn" hidden>Move base here — archives your current lot</button>')) return { ok: false, detail: 'pause panel has no move-base button' };
  const p = files.html.indexOf('id="pause"'); const b = files.html.indexOf('id="move-base-btn"');
  if (!(p > 0 && b > p && b < files.html.indexOf('id="npc-dialogue"'))) return { ok: false, detail: 'move-base button is not inside the pause overlay' };
  if (!files.game.includes('function syncPauseBaseBtn()') || !files.game.includes("onClick('move-base-btn'")) return { ok: false, detail: 'pause button is not wired' };
  return { ok: true, detail: 'Move base here sits in the pause panel only, hidden on the home lot and off the health bar' };
}

// F6: repair loop — one-tap Repair for a rubble piece with cost; dawn report lists damaged pieces.
function checkF6RepairLoop(files) {
  if (repairPillText({ count: 1, label: 'Door', rubble: true }).main !== 'Repair Door · rubble') return { ok: false, detail: 'rubble repair pill is not a named one-tap Repair' };
  if (repairPillText({ count: 2 }).main !== 'Repair all (2)') return { ok: false, detail: 'multi-piece repair pill wrong' };
  const line = damageSummaryLine([{ label: 'Fence', hp: 20, maxHp: 60 }, { label: 'Barricade', hp: 0, maxHp: 90, destroyed: true }]);
  if (line !== 'Damaged: Fence 20/60 · Barricade rubble (0/90)') return { ok: false, detail: 'dawn damaged line wrong: ' + line };
  if (!files.nightRaid.includes('const summary = damageSummaryLine(damaged);') || !files.nightRaid.includes('if (summary) lines.push(summary);')) return { ok: false, detail: 'dawn report does not use the damage summary' };
  if (!files.baseBuild.includes('repairAllMain.textContent = pill.main;')) return { ok: false, detail: 'repair pill does not use repairPillText' };
  if (!files.game.includes("label: list.length === 1 ? lastName : '', rubble: list.length === 1 && lastRubble")) return { ok: false, detail: 'repair info carries no rubble piece name' };
  return { ok: true, detail: 'a piece at 0 hp shows Repair <Piece> · rubble with its cost; the dawn report line lists every damaged piece: ' + line };
}

// F6: toll price in the toll choice label.
function checkF6TollLabel(files) {
  if (TOLL_COST !== 4) return { ok: false, detail: 'toll cost moved from 4' };
  if (tollChoiceLabel(8) !== 'Pay the toll — 4 chits') return { ok: false, detail: 'pay label: ' + tollChoiceLabel(8) };
  if (tollChoiceLabel(1) !== 'Run the roadblock — toll 4 chits') return { ok: false, detail: 'run label: ' + tollChoiceLabel(1) };
  if (!files.midLateArcs.includes("'Toll checkpoint at Redrock — pay ' + TOLL_COST + ' chits, run, or choose a side'")) return { ok: false, detail: 'objective text does not show the toll price' };
  if (!files.game.includes('label: tollChoiceLabel(inventory.chits || 0)')) return { ok: false, detail: 'game Use label does not show the toll price' };
  return { ok: true, detail: 'toll choice label says "Pay the toll — 4 chits" (or "Run the roadblock — toll 4 chits") and the objective says pay 4 chits' };
}

// F6: phone build mode targets and palette fit.
function checkF6PaletteTargets(files) {
  const b = files.baseBuild;
  const need = ['#bb-done{min-height:46px', '#bb-undo{min-height:46px', '.bb-tab{flex:1;min-height:46px;min-width:46px;', '.bb-opening{min-height:56px;min-width:46px;', '#bb-place-row{display:grid;grid-template-columns:repeat(4,46px) 52px minmax(60px,1fr);gap:5px}', '.bb-tile .bb-role{', '#bb-role{'];
  for (const s of need) if (!b.includes(s)) return { ok: false, detail: 'palette CSS missing: ' + s };
  if (!b.includes('scrollBody.append(head, stockEl, tabsEl, tilesEl, roleEl, statusEl, houseBox') ) return { ok: false, detail: 'role and status lines are below the house box (below the fold at 390x844)' };
  if (!/#bb-panel\{[^}]*max-height:min\(60vh,400px\)/.test(b)) return { ok: false, detail: 'palette can grow past 400 px on an 844 px screen' };
  if (!/const scrollBody = makeEl\('div', \{ id: 'bb-scroll' \}\);[\s\S]{0,400}panel\.append\(scrollBody, controls\);/.test(b)) return { ok: false, detail: 'Done is not pinned outside the scroll body' };
  if (!files.baseBuild.includes("const roleEl = makeEl('div', { id: 'bb-role' }, '');") || !/scrollBody\.append\(head, stockEl, tabsEl, tilesEl, roleEl, statusEl, houseBox/.test(b)) return { ok: false, detail: 'role/status lines are not above the house box in the palette' };
  return { ok: true, detail: 'phone palette: tiles with icon, cost and role; 46 px targets; rotate + place in the thumb row; Done pinned and reachable; role line above the status' };
}

function checkF5NoGunInLoot(files) {
  const t = files.lootTables || {};
  for (const [rarity, list] of Object.entries(t.bundles || {})) {
    for (const b of list || []) {
      for (const k of Object.keys(b)) {
        if (/pistol|shotgun|rifle|gun|ammo/i.test(k)) return { ok: false, detail: `loot bundle ${rarity} drops a gun/ammo key: ${k}` };
      }
    }
  }
  if (/pickLootSpots\(/.test(files.game)) return { ok: false, detail: 'the survival slice uses the old weapon-spot list' };
  const a = files.game.indexOf('const CHIT_SHOP = Object.freeze([');
  const b = files.game.indexOf('function trapDef(type)');
  const shop = a >= 0 && b > a ? files.game.slice(a, b) : '';
  if (!shop.includes('...ammoRow()')) return { ok: false, detail: 'ammo is not in the chit shop' };
  if (/pistol|shotgun|rifle/i.test(shop)) return { ok: false, detail: 'the chit shop sells a gun' };
  return { ok: true, detail: 'no gun or ammo key in any loot bundle; survival slice does not use the old weapon-spot list; the chit shop sells ammo, not guns' };
}

// ---- F12: one tutorial, one voice -----------------------------------------
function fakeTeachDoc() {
  const classes = new Map();
  const makeEl = (sel) => {
    const set = new Set();
    classes.set(sel, set);
    return { sel, classList: { add: (c) => set.add(c), remove: (c) => set.delete(c), contains: (c) => set.has(c) } };
  };
  const els = {};
  for (const sel of ['#rsw-stick', '#rsw-go', '#rsw-use', '#rsw-swing', '#rsw-crouch', '#rsw-dodge', '#build-btn']) els[sel] = makeEl(sel);
  const bodyAttrs = {};
  return {
    els, classes, bodyAttrs,
    body: { setAttribute: (k, v) => { bodyAttrs[k] = v; }, removeAttribute: (k) => { delete bodyAttrs[k]; } },
    querySelector: (sel) => els[sel] || null,
  };
}
function checkF12OneObjectiveLine(files) {
  const g = files.guidedStart, game = files.game, f12 = files.f12;
  if (!/export const GUIDE_STATE_VERSION = 4;/.test(g)) return { ok: false, detail: 'guide state version is not 4' };
  if (!/const own = on && freeRoamGuide\(\) && !storyOwnsObjective\(\);/.test(g)) return { ok: false, detail: 'guide panel is not gated to free roam' };
  if (g.includes("classList.toggle('guide-chip'") || g.includes("classList.toggle('guide-hint'")) return { ok: false, detail: 'guide still sets guide-chip / guide-hint beside the story plate' };
  if (!/isFreeRoamGuide: \(\) => guideFreeRoamNow\(\),/.test(game)) return { ok: false, detail: 'game.js does not pass isFreeRoamGuide to the guide' };
  if (!/function showHelpCardNow\(\) \{[\s\S]*?if \(f12CardOpen\(\)\) return true;[\s\S]*?survival\.hud\.radioCall\(\{/.test(game)) return { ok: false, detail: 'help card does not refuse to stack over an open card' };
  if (!f12.includes('body:has(#rsw-survival-hud.sh-card-on) .sh-teach') || !f12.includes('body:has(#rsw-survival-hud.sh-card-on) #f12-help-btn')) return { ok: false, detail: 'teach highlight or help button not hidden while a card is open' };
  if (!files.html.includes('body:has(#rsw-survival-hud.sh-radio-on) #guide-hud')) return { ok: false, detail: 'guide panel not hidden while a radio card is up' };
  // F12 fix: the survival phone CSS must not force the folded guide plate on.
  if (/body\.survival-mode #guide-hud,/.test(files.html)) return { ok: false, detail: 'survival CSS forces the guide plate on without .guide-on (two plates at once)' };
  if (!files.html.includes('body.survival-mode #guide-hud.guide-on,body.survival-mode #rsw-survival-hud .sh-objective')) return { ok: false, detail: 'survival guide plate rule is not gated to .guide-on' };
  if (!files.html.includes('body.survival-mode #guide-hud:not(.guide-on){display:none}')) return { ok: false, detail: 'folded guide plate is not hidden in survival' };
  if (!files.html.includes('body.survival-mode.guide-free-roam #rsw-survival-hud .sh-objective{display:none !important}')) return { ok: false, detail: 'free-roam story plate does not stand down while the guide plate owns the plate' };
  if (!/hud\.setObjective\(objText, objSub\);/.test(game)) return { ok: false, detail: 'the story plate does not write the one objective line' };
  return { ok: true, detail: 'one objective line: guide folded while story/mission plate is live, guide plate only in free roam after early arc + main story; highlights/help hide under cards' };
}
function checkF12TeachOnce(files) {
  const f12 = files.f12, g = files.guidedStart, game = files.game;
  if (!f12) return { ok: false, detail: 'web/f12_tutorial.js missing' };
  if (F12.TEACH_MS !== 1500) return { ok: false, detail: 'teach highlight is ' + F12.TEACH_MS + ' ms, expected 1500' };
  if (F12.TEACH_IDS.join(',') !== 'stick,go,use,sneak,dodge,build') return { ok: false, detail: 'teach controls: ' + F12.TEACH_IDS.join(',') };
  const src = files.touchHud + files.game + files.html;
  for (const id of F12.TEACH_IDS) {
    const c = F12.TEACH_CONTROLS[id];
    for (const sel of c.sels) {
      const name = sel.slice(1);
      const real = src.includes('id="' + name + '"') || src.includes("id='" + name + "'") || src.includes(".id = '" + name + "'") || src.includes('.id = "' + name + '"') || src.includes("cornerButton('" + name + "'");
      if (!real) return { ok: false, detail: `teach ${id} points at ${sel}, which is not a real on-screen element` };
    }
  }
  // Teaches once each, in order, never twice.
  let taught = F12.emptyTaught();
  const seq = [];
  for (let t = 0; t <= 30 && seq.length < 6; t += 1) {
    const id = F12.pickTeach({ elapsed: t, taught });
    if (id) { seq.push(id); taught = { ...taught, [id]: true }; }
  }
  if (seq.join(',') !== F12.TEACH_IDS.join(',')) return { ok: false, detail: 'teach order: ' + seq.join(',') };
  if (F12.pickTeach({ elapsed: 99, taught }) !== null) return { ok: false, detail: 'a taught control is offered again' };
  // Controller: real element gets the class, one at a time, cleared after 1.5 s.
  const doc = fakeTeachDoc();
  const marked = [];
  const taught0 = F12.emptyTaught();
  const teach = F12.createTeach({ doc, getTaught: () => ({ ...taught0 }), markTaught: (id) => { marked.push(id); taught0[id] = true; } });
  if (!teach.show('stick')) return { ok: false, detail: 'show(stick) failed on a real #rsw-stick element' };
  if (!doc.classes.get('#rsw-stick').has('sh-teach') || doc.bodyAttrs['data-f12-teach'] !== 'stick') return { ok: false, detail: 'stick highlight not painted on the real button' };
  if (marked.join() !== 'stick' || !taught0.stick) return { ok: false, detail: 'taught flag not saved on first teach' };
  if (teach.show('go')) return { ok: false, detail: 'a second highlight stacked while one was active' };
  teach.update(1.4);
  if (!teach.busy() || !doc.classes.get('#rsw-stick').has('sh-teach')) return { ok: false, detail: 'highlight cleared before 1.5 s' };
  teach.update(0.2);
  if (teach.busy() || doc.classes.get('#rsw-stick').has('sh-teach') || doc.bodyAttrs['data-f12-teach']) return { ok: false, detail: 'highlight not cleared after 1.5 s' };
  if (teach.show('stick')) return { ok: false, detail: 'a taught control taught again' };
  if (!teach.show('use')) return { ok: false, detail: 'use highlight failed on the real use orbs' };
  if (!doc.classes.get('#rsw-use').has('sh-teach') || !doc.classes.get('#rsw-swing').has('sh-teach')) return { ok: false, detail: 'use highlight does not cover Use and Swing' };
  if (!g.includes("state.taught[id] = true;") || !/markTaught: \(id\) => \{[\s\S]*?save\(\);/.test(g)) return { ok: false, detail: 'taught flag is not persisted in the guide save' };
  const legacy = F12.sanitizeTaught(undefined, true);
  if (!Object.values(legacy).every(Boolean)) return { ok: false, detail: 'legacy (old save) controls are not pre-taught' };
  const fresh = F12.sanitizeTaught(undefined, false);
  if (Object.values(fresh).some(Boolean)) return { ok: false, detail: 'fresh save starts with controls taught' };
  if (!game.includes('tickF12Teach(cardHold ? 0 : dt);') || !/function tickF12Teach\(dt\) \{[\s\S]*?pickTeach\(\{ elapsed: f12PlayT/.test(game)) return { ok: false, detail: 'game loop does not drive the control teach queue' };
  if (!f12.includes('.sh-teach{outline:3px solid #ffe19a')) return { ok: false, detail: 'teach highlight CSS missing' };
  return { ok: true, detail: 'six controls teach once on the real buttons, 1.5 s highlight, one at a time, taught flags saved in guide v4' };
}
function checkF12HelpAnswers(files) {
  const f12 = files.f12, game = files.game, html = files.html;
  if (!f12) return { ok: false, detail: 'web/f12_tutorial.js missing' };
  if (!Array.isArray(files.missions) || !files.missions.length) throw new Lack('data/game/missions.json did not normalize');
  const lines = new Map();
  for (const stage of ['help1', 'investigate', 'week', 'council', 'nathan', 'resolve']) {
    const hud = missionHud(files.missions, f2Ctx(stage));
    if (!hud) continue;
    const a = F12.helpAnswer({ mission: { id: hud.id, ask: hud.ask, step: hud.step, line: hud.line } });
    if (!a.line || /\n/.test(a.line)) return { ok: false, detail: 'help answer for ' + stage + ' is not one line' };
    if (/no goal|nothing to do/i.test(a.line)) return { ok: false, detail: 'help answer says no goal while mission ' + hud.id + ' is open' };
    if (a.title !== 'WHAT AM I MEANT TO DO?') return { ok: false, detail: 'help card title: ' + a.title };
    lines.set(stage, a.line);
  }
  if (lines.size < 3) return { ok: false, detail: 'fewer than 3 missions answered (' + lines.size + ')' };
  if (new Set(lines.values()).size < 3) return { ok: false, detail: 'help answers do not differ across missions: ' + [...lines.values()].join(' | ') };
  const noGoal = F12.helpAnswer({ mission: { ask: 'No goal', step: 'No goal' }, plate: 'Read the toll seal on Highway 72' });
  if (noGoal.line !== 'Read the toll seal on Highway 72') return { ok: false, detail: 'help answer accepted "no goal" instead of the plate line: ' + noGoal.line };
  const free = F12.helpAnswer({});
  if (!free.line || /no goal/i.test(free.line)) return { ok: false, detail: 'free roam help answer empty or says no goal' };
  if (!/helpAnswer\(\{[\s\S]*?mission: \(mh && mh\.plate\)/.test(game)) return { ok: false, detail: 'help model does not read missionHud()' };
  if (!/function showHelpCardNow\(\) \{[\s\S]*?survival\.hud\.radioCall\(\{[\s\S]*?title: a\.title,[\s\S]*?line: a\.line,/.test(game)) return { ok: false, detail: 'help card does not show the answer line' };
  if (!html.includes('id="f12-help-btn"') || !game.includes("document.getElementById('f12-help-btn')")) return { ok: false, detail: 'help button is not one tap away' };
  if (!/onHelpCard: \(\) => showHelpCardNow\(\),/.test(game)) return { ok: false, detail: 'guide help button does not open the help card' };
  return { ok: true, detail: `help card answers in one line for ${lines.size} missions, never "no goal"; answers: ${[...lines.entries()].slice(0, 3).map(([k, v]) => k + '="' + v + '"').join(', ')}` };
}
function checkF12OptionsWork(files) {
  const f12 = files.f12, game = files.game, html = files.html;
  if (!f12) return { ok: false, detail: 'web/f12_tutorial.js missing' };
  const ids = F12.OPTION_ROWS.map((r) => r.id).join(',');
  if (ids !== 'leftHanded,stickSize,haptics,reducedMotion,textSize') return { ok: false, detail: 'option rows: ' + ids };
  const o = F12.sanitizeOptions(null);
  if (o.leftHanded !== false || o.stickSize !== 'normal' || o.haptics !== true || o.reducedMotion !== false || o.textSize !== 'normal') return { ok: false, detail: 'option defaults changed' };
  // Each option changes the screen: class name + CSS rule that acts on it.
  const css = F12.optionsCss();
  const want = {
    leftHanded: /body\.rsw-touch\.survival-mode\.opt-left #rsw-stick\{left:auto !important;right:/,
    stickSize: /opt-stick-large #rsw-stick,body\.rsw-touch\.opt-stick-large #rsw-stick\{width:132px !important;height:132px !important;/,
    reducedMotion: /body\.opt-reduce-motion #rsw-touch \*[^{]*\{animation:none !important;transition:none !important;/,
    textSize: /body\.opt-text-large #npc-dialogue p\{font-size:20px !important/,
  };
  for (const [id, re] of Object.entries(want)) {
    const next = F12.toggleOption(o, id);
    const cls = F12.optionClasses(next);
    if (!F12.optionOn(next, id) || cls.length !== 1) return { ok: false, detail: 'option ' + id + ' does not set exactly one body class' };
    if (!re.test(css)) return { ok: false, detail: 'option ' + id + ' has class ' + cls[0] + ' but no CSS rule changes the screen' };
    if (F12.optionOn(F12.toggleOption(next, id), id)) return { ok: false, detail: 'option ' + id + ' does not toggle back' };
  }
  const off = F12.toggleOption(o, 'haptics');
  if (F12.optionClasses(off).join() !== 'opt-haptics-off') return { ok: false, detail: 'haptics off does not set its body class' };
  let calls = 0; const nav = { vibrate: () => { calls++; return true; } };
  if (F12.haptic(8, { haptics: false, nav }) !== false || calls !== 0) return { ok: false, detail: 'haptics off still vibrates' };
  if (F12.haptic(8, { haptics: true, nav }) !== true || calls !== 1) return { ok: false, detail: 'haptics on does not vibrate' };
  if (!/if \(typeof window\.__rswHaptic === 'function' && !window\.__rswHaptic\(\)\) return false;/.test(files.touchHud)) return { ok: false, detail: 'touch HUD does not honour the haptics switch' };
  const toggled = new Set();
  const body = { classList: { toggle: (c, v) => { if (v === undefined) { if (toggled.has(c)) toggled.delete(c); else toggled.add(c); } else if (v) toggled.add(c); else toggled.delete(c); } } };
  F12.applyOptionClasses(body, F12.toggleOption(o, 'leftHanded'));
  if (!toggled.has('opt-left')) return { ok: false, detail: 'applyOptionClasses does not put opt-left on the body' };
  F12.applyOptionClasses(body, o);
  if (toggled.size) return { ok: false, detail: 'applyOptionClasses leaves stale option classes' };
  // Left-handed geometry at 390x844: stick on the right, orbs left; nothing overlaps, nothing under the stick.
  const W = VIEW.w, H = VIEW.h;
  const def = [
    box(10, H - 222 - 104, 10 + 104, H - 222, 'stick'),
    box(W - 10 - 64, H - 10 - 64, W - 10, H - 10, 'go'),
    box(W - 14 - 48, H - 138 - 48, W - 14, H - 138, 'use'),
    box(W - 70 - 48, H - 138 - 48, W - 70, H - 138, 'swing'),
    box(W - 126 - 46, H - 82 - 46, W - 126, H - 82, 'dodge'),
    box(W - 14 - 46, H - 194 - 46, W - 14, H - 194, 'crouch'),
    box(W - 10 - 46, 312, W - 10, 358, 'help'),
    box(W - 10 - 46, 150, W - 10, 304, 'rail'),
  ];
  const left = [
    box(W - 10 - 104, H - 222 - 104, W - 10, H - 222, 'stick'),
    box(10, H - 10 - 64, 10 + 64, H - 10, 'go'),
    box(14, H - 138 - 48, 14 + 48, H - 138, 'use'),
    box(70, H - 138 - 48, 70 + 48, H - 138, 'swing'),
    box(126, H - 82 - 46, 126 + 46, H - 82, 'dodge'),
    box(14, H - 194 - 46, 14 + 46, H - 194, 'crouch'),
    box(10, 312, 56, 358, 'help'),
  ];
  for (const layout of [['default', def], ['left-handed', left]]) {
    for (let a = 0; a < layout[1].length; a++) {
      const A = layout[1][a];
      if (A.x0 < 0 || A.y0 < 0 || A.x1 > W || A.y1 > H) return { ok: false, detail: `${layout[0]}: ${A.label} leaves the 390x844 screen` };
      for (let b = a + 1; b < layout[1].length; b++) {
        if (intersects(A, layout[1][b])) return { ok: false, detail: `${layout[0]}: ${A.label} overlaps ${layout[1][b].label}` };
      }
    }
  }
  const mirrored = css.split('.opt-left').slice(1).map((part) => part.slice(0, part.indexOf('{')));
  for (const sel of ['#rsw-go', '#rsw-use', '#rsw-swing', '#rsw-dodge', '#rsw-crouch', '#use-btn', '#rsw-weapon-strip', '.sh-needs', '#toast']) {
    if (!mirrored.some((sel2) => sel2.includes(sel))) return { ok: false, detail: 'left-handed layout does not mirror ' + sel };
  }
  if (!/localStorage\.getItem\(OPTIONS_KEY\)/.test(game) || !/localStorage\.setItem\(OPTIONS_KEY, JSON\.stringify\(f12Options\)\)/.test(game)) return { ok: false, detail: 'options are not saved and reloaded from storage' };
  if (!/function initF12Tutorial\(\) \{[\s\S]*?f12ApplyOptions\(\);/.test(game)) return { ok: false, detail: 'options are not re-applied on load' };
  if (!html.includes('id="options-btn"')) return { ok: false, detail: 'no Options button in the pause menu' };
  if (!/#f12-options \.f12-opt-row button,#f12-options \.f12-opt-done\{min-height:50px/.test(css)) return { ok: false, detail: 'options buttons under 50 px' };
  return { ok: true, detail: 'five options each change the body class + CSS; haptics off stops vibration; left-handed layout mirrors all controls with no overlap or thumb-blocked stick at 390x844; saved and re-applied' };
}

const CHECKS = [
  { id: 'guide-home-target', finding: 1, kind: 'behaviour', run: (f, o) => checkGuideHomeTarget(f, o) },
  { id: 'objective-hidden-by-guide', finding: 2, kind: 'css', run: (f) => checkObjectiveHiddenByGuide(f) },
  { id: 'side-buttons-over-cards', finding: 6, kind: 'css-box', run: (f) => checkSideButtonsOverCards(f) },
  { id: 'toast-clipped', finding: 10, kind: 'css-box-estimate', run: (f, o) => checkToastFits(f, o) },
  { id: 'pill-over-needs', finding: 9, kind: 'css-box', run: (f) => checkPillOverNeeds(f) },
  { id: 'late-use-no-choice', finding: 3, kind: 'source+module', run: (f) => checkLateUseHasChoice(f) },
  { id: 'f2-journal-opens', finding: 'F2', kind: 'source+module', run: (f) => checkF2JournalOpens(f) },
  { id: 'f2-completion-card-fits', finding: 'F2', kind: 'css-box', run: (f) => checkF2CardFits(f) },
  { id: 'f2-plate-one-step', finding: 'F2', kind: 'behaviour', run: (f) => checkF2PlateOneStep(f) },
  { id: 'f2-no-competing-distance', finding: 'F2', kind: 'behaviour', run: (f) => checkF2NoCompetingDistance(f) },
  { id: 'f2-fail-forward-names-thing', finding: 'F2', kind: 'behaviour', run: (f) => checkF2FailForwardText(f) },
  { id: 'f3-every-beat-ask-one-step', finding: 'F3', kind: 'behaviour', run: (f) => checkF3BeatsAskOneStep(f) },
  { id: 'f3-e5-never-skips', finding: 'F3', kind: 'behaviour', run: (f) => checkF3E5NeverSkips(f) },
  { id: 'f3-one-reward-per-beat', finding: 'F3', kind: 'behaviour', run: (f) => checkF3OneRewardPerBeat(f) },
  { id: 'f3-no-second-plate', finding: 'F3', kind: 'source', run: (f) => checkF3NoSecondPlate(f) },
  { id: 'f4-windup-before-damage', finding: 'F4', kind: 'behaviour', run: () => checkF4WindupBeforeDamage() },
  { id: 'f4-dodge-iframes', finding: 'F4', kind: 'behaviour', run: () => checkF4DodgeIframes() },
  { id: 'f4-one-reward-path', finding: 'F4', kind: 'source+module', run: (f) => checkF4OneRewardPath(f) },
  { id: 'f4-reload-on-touch', finding: 'F4', kind: 'css+source', run: (f) => checkF4ReloadOnTouch(f) },
  { id: 'f5-haul-at-risk', finding: 'F5', kind: 'source+module', run: (f) => checkF5HaulAtRisk(f) },
  { id: 'f5-price-where-spent', finding: 'F5', kind: 'source', run: (f) => checkF5PriceWhereSpent(f) },
  { id: 'f5-reload-from-reserve', finding: 'F5', kind: 'source', run: (f) => checkF5ReloadFromReserve(f) },
  { id: 'f5-no-gun-in-loot', finding: 'F5', kind: 'data+source', run: (f) => checkF5NoGunInLoot(f) },
  { id: 'f6-phone-place', finding: 'F6', kind: 'behaviour+source', run: (f) => checkF6PhonePlace(f) },
  { id: 'f6-roles-in-palette', finding: 'F6', kind: 'module+source', run: (f) => checkF6Roles(f) },
  { id: 'f6-yard-status', finding: 'F6', kind: 'module+source', run: (f) => checkF6YardStatus(f) },
  { id: 'f6-move-base-pause', finding: 'F6', kind: 'module+source', run: (f) => checkF6MoveBasePause(f) },
  { id: 'f6-repair-loop', finding: 'F6', kind: 'module+source', run: (f) => checkF6RepairLoop(f) },
  { id: 'f6-toll-label', finding: 'F6', kind: 'module+source', run: (f) => checkF6TollLabel(f) },
  { id: 'f6-palette-targets', finding: 'F6', kind: 'css+source', run: (f) => checkF6PaletteTargets(f) },
  { id: 'f7-night1-hallow', finding: 'F7', kind: 'behaviour+source', run: (f) => checkF7Night1Hallow(f) },
  { id: 'f7-deadline-shepherd', finding: 'F7', kind: 'module+source', run: (f) => checkF7DeadlineShepherd(f) },
  { id: 'f7-dawn-three-lines', finding: 'F7', kind: 'module+source', run: (f) => checkF7DawnThreeLines(f) },
  { id: 'f7-homestead-day10', finding: 'F7', kind: 'module+source', run: (f) => checkF7HomesteadDay10(f) },
  { id: 'f7-day-lengths', finding: 'F7', kind: 'behaviour+docs', run: (f) => checkF7DayLengths(f) },
  { id: 'f7-barricade-stops', finding: 'F7', kind: 'behaviour', run: (f) => checkF7BarricadeStops(f) },
  { id: 'f8-no-anywhere-autopick', finding: 'F8', kind: 'behaviour+source', run: (f) => checkF8NoAnywhereAutopick(f) },
  { id: 'f8-pike-off-hazard', finding: 'F8', kind: 'module+data', run: (f) => checkF8PikeOffHazard(f) },
  { id: 'f8-no-site-in-hazard', finding: 'F8', kind: 'module+data', run: (f) => checkF8NoSiteInHazard(f) },
  { id: 'f8-late-cards-fit', finding: 'F8', kind: 'css+module', run: (f) => checkF8LateCardsFit(f) },
  { id: 'f9-mid-order', finding: 'F9', kind: 'module', run: (f) => checkF9MidOrder(f) },
  { id: 'f9-sam-actor-per-stage', finding: 'F9', kind: 'module+source', run: (f) => checkF9SamActor(f) },
  { id: 'f9-trust-not-in-hud', finding: 'F9', kind: 'module+source', run: (f) => checkF9TrustNotInHud(f) },
  { id: 'f9-mid-cards-fit', finding: 'F9', kind: 'css+module', run: (f) => checkF9MidCardsFit(f) },
  { id: 'f10-ledger-visible', finding: 'F10', kind: 'module+source', run: (f) => checkF10LedgerVisible(f) },
  { id: 'f10-side-jobs-fit', finding: 'F10', kind: 'css+module', run: (f) => checkF10SideJobsFit(f) },
  { id: 'f10-contacts-walk-ends', finding: 'F10', kind: 'module+source', run: (f) => checkF10ContactsWalkEnds(f) },
  { id: 'f10-radio-cards-fit', finding: 'F10', kind: 'css+source', run: (f) => checkF10RadioCardsFit(f) },
  { id: 'f11-ending-card-fit', finding: 'F11', kind: 'css+module', run: (f) => checkF11EndingCardFit(f) },
  { id: 'f11-ending-from-failures', finding: 'F11', kind: 'module', run: (f) => checkF11EndingFromFailures(f) },
  { id: 'f11-postgame-persists', finding: 'F11', kind: 'source+module', run: (f) => checkF11PostGamePersists(f) },
  { id: 'f12-one-objective-line', finding: 'F12', kind: 'source+css+module', run: (f) => checkF12OneObjectiveLine(f) },
  { id: 'f12-teach-once', finding: 'F12', kind: 'module+source', run: (f) => checkF12TeachOnce(f) },
  { id: 'f12-help-answers', finding: 'F12', kind: 'module+source', run: (f) => checkF12HelpAnswers(f) },
  { id: 'f12-options-work', finding: 'F12', kind: 'module+css+box', run: (f) => checkF12OptionsWork(f) },
  { id: 'f13-modal-rule', finding: 'F13', kind: 'css+source', run: (f) => checkF13ModalRule(f) },
  { id: 'f13-card-layout', finding: 'F13', kind: 'css+module+source', run: (f) => checkF13CardLayout(f) },
  { id: 'f13-type-scale', finding: 'F13', kind: 'css+module', run: (f) => checkF13TypeScale(f) },
  { id: 'f13-top-band', finding: 'F13', kind: 'module+box', run: (f) => checkF13TopBand(f) },
  { id: 'f13-orb-budget', finding: 'F13', kind: 'module+css+box', run: (f) => checkF13OrbBudget(f) },
  { id: 'f13-no-overlap', finding: 'F13', kind: 'module+box', run: (f) => checkF13NoOverlap(f) },
  { id: 'f13-map-kit-screens', finding: 'F13', kind: 'css', run: (f) => checkF13MapKit(f) },
  { id: 'f14-event-map', finding: 'F14', kind: 'module+source', run: (f) => checkF14EventMap(f) },
  { id: 'f14-duck-under-card', finding: 'F14', kind: 'module+source', run: (f) => checkF14Duck(f) },
  { id: 'f14-haptics-switch', finding: 'F14', kind: 'module+source', run: (f) => checkF14Haptics(f) },
  { id: 'f15-unlock-keys', finding: 'F15', kind: 'module+source', run: (f) => checkF15UnlockKeys(f) },
  { id: 'f15-waking-summary', finding: 'F15', kind: 'module+source', run: (f) => checkF15WakingSummary(f) },
  { id: 'f15-discoveries-safe', finding: 'F15', kind: 'module+source', run: (f) => checkF15DiscoveriesSafe(f) },
  { id: 'f15-route-cache-landmark', finding: 'F15', kind: 'module+source', run: (f) => checkF15RouteCacheLandmark(f) },
  { id: 'f15-difficulty-tiers', finding: 'F15', kind: 'module+doc', run: (f) => checkF15DifficultyTiers(f) },
  { id: 'f16-save-migrations', finding: 'F16', kind: 'module+doc', run: (f) => checkF16SaveMigrations(f) },
  { id: 'f16-corrupt-save', finding: 'F16', kind: 'module+source', run: (f) => checkF16CorruptSave(f) },
  { id: 'f16-contrast', finding: 'F16', kind: 'module+doc', run: (f) => checkF16Contrast(f) },
  { id: 'f16-reduce-motion', finding: 'F16', kind: 'module+source', run: (f) => checkF16ReduceMotion(f) },
];

// F16: one migration row per flag (F3-F15), every row tested; the doc mirrors the table.
function checkF16SaveMigrations(files) {
  if (!files.f16) return { ok: false, detail: 'web/f16_polish.js missing' };
  const rows = F16.MIGRATION_ROWS;
  if (!Array.isArray(rows) || rows.length < 80) return { ok: false, detail: 'migration rows: ' + (rows && rows.length) + ', want >= 80' };
  const names = new Set(rows.map((r) => r.flag));
  if (names.size !== rows.length) return { ok: false, detail: 'duplicate migration flag names' };
  if (new Set(rows.map((r) => r.test)).size !== rows.length) return { ok: false, detail: 'duplicate migration test names' };
  if (!rows.every((r) => /^f16-mig-/.test(r.test))) return { ok: false, detail: 'every migration row names an f16-mig-* test' };
  if (!files.f16MigDoc || !files.f16MigDoc.includes('Total rows: ' + rows.length)) return { ok: false, detail: 'F16_SAVE_MIGRATIONS.md row count does not match the table' };
  for (const r of rows) if (!files.f16MigDoc.includes('`' + r.flag + '`')) return { ok: false, detail: 'doc missing row ' + r.flag };
  const old = F16.normalizeAllFlags({ story: { early: 'hunter-dead', letterRead: true } });
  if (old.story.early !== 'hunter-dead' || old.story.letterRead !== true) return { ok: false, detail: 'old save lost a set flag' };
  if (old.story.wanted !== 0 || old.story.hunterOutcome !== 'none' || old.story.samTrust !== 0) return { ok: false, detail: 'old save did not land on defaults' };
  if (F16.normalizeAllFlags({ midLate: { mid: 'kinship' } }).midLate.mid !== 'brothers') return { ok: false, detail: 'old kinship arc save did not migrate to brothers' };
  if (!files.f16SrcTest) {
    const t = existsSync(join(ROOT, 'tests/js/f16_polish_test.mjs')) ? read('tests/js/f16_polish_test.mjs') : '';
    if (!t.includes('for (const r of MIGRATION_ROWS')) return { ok: false, detail: 'f16_polish_test.mjs does not walk every migration row' };
  }
  return { ok: true, detail: rows.length + ' migration rows, each with an f16-mig-* test; doc mirrors the table; old save lands on defaults and keeps set flags' };
}

// F16: corrupt / future saves get a copy + a plain message; both resets wired.
function checkF16CorruptSave(files) {
  const sv = files.survivalSave;
  for (const k of ['SAVE_BROKEN_KEY', 'SAVE_NEWER_KEY', 'save-future', 'save-older', 'save-corrupt', 'save-restored']) {
    if (!sv.includes(k)) return { ok: false, detail: 'survival_save.js missing ' + k };
  }
  const m = F16.LOAD_MESSAGES;
  for (const k of ['save-corrupt', 'save-future', 'save-older']) if (!m[k] || !m[k].endsWith('.')) return { ok: false, detail: 'load message missing/not plain: ' + k };
  const g = files.game;
  if (!/fullResetStorage\(profileStore \|\| window\.localStorage\)/.test(g) || !/function fullResetAll\(\)\{/.test(g)) return { ok: false, detail: 'full reset is not wired' };
  if (!/mk\('f16-reset-story','Reset story only'/.test(g) || !/mk\('f16-reset-all','Full reset'/.test(g)) return { ok: false, detail: 'reset buttons missing from the options panel' };
  if (!/if\(armed && now-armed<4000\)/.test(g)) return { ok: false, detail: 'reset buttons are not two-step' };
  // F16 fix pass: save notices are held until no card is on screen, shown wide
  // and unclamped, and the onboarding toast queues behind them.
  if (!/function f16TickNotices\(\)/.test(g) || !/const open = f12CardOpen\(\)/.test(g)) return { ok: false, detail: 'notice tick missing' };
  if (!/if \(f16NoticesOpen\(\)\) f16QueueNotice\('Scavenge, build, survive the night swarm\.'\)/.test(g)) return { ok: false, detail: 'onboarding toast does not queue behind a save notice' };
  if (/hud\.toast\(String\(e\.message\), 4\)/.test(g)) return { ok: false, detail: 'load error still fired as a plain toast under a card' };
  if (!/survival\.hud\.toast\(text, secs, \{ notice: true \}\)/.test(g)) return { ok: false, detail: 'notice toast variant not used' };
  const hudSrc = files.survivalHud || '';
  if (!/sh-toast-notice/.test(hudSrc)) return { ok: false, detail: 'hud.toast has no notice variant' };
  const f13 = files.f13 || '';
  if (!/\.sh-toast\.sh-toast-notice[\s\S]{0,220}-webkit-line-clamp: unset !important; overflow: visible !important;/.test(f13)) return { ok: false, detail: 'notice toast is still clamped to two lines' };
  const st = { a: '1' };
  for (const k of F16.RESET_KEYS) st[k] = 'x';
  const removed = F16.fullResetStorage({ getItem: (k) => (k in st ? st[k] : null), removeItem: (k) => { delete st[k]; }, setItem: (k, v) => { st[k] = v; } });
  if (removed.length !== F16.RESET_KEYS.length) return { ok: false, detail: 'fullResetStorage removed ' + removed.length + ' keys, want ' + F16.RESET_KEYS.length };
  if (F16.RESET_KEYS.some((k) => /\.json$|data\//.test(k))) return { ok: false, detail: 'reset targets a world data file' };
  if (!files.f16MigDoc || !files.f16MigDoc.includes('rsw.survival.v2.broken') || !files.f16MigDoc.includes('rsw.survival.v2.newer')) return { ok: false, detail: 'doc does not list the save copies' };
  return { ok: true, detail: 'garbage / half-written / future saves keep a copy under .broken / .newer with a plain message; story-only and full reset wired (two-step)' };
}

// F16: contrast on every paper plate and card (WCAG AA), doc carries the numbers.
function checkF16Contrast(files) {
  if (!files.f16) return { ok: false, detail: 'web/f16_polish.js missing' };
  const rep = F16.contrastReport();
  if (rep.length < 20) return { ok: false, detail: 'contrast pairs: ' + rep.length + ', want >= 20' };
  const bad = rep.filter((r) => !r.pass);
  if (bad.length) return { ok: false, detail: 'below AA: ' + bad.map((b) => b.id + ' ' + b.ratio + '<' + b.min).join(', ') };
  for (const p of F16.CONTRAST_PAIRS) {
    const src = read(p.file);
    for (const frag of p.css) if (!src.includes(frag)) return { ok: false, detail: 'colour drifted: ' + p.id + ' ' + frag + ' not in ' + p.file };
  }
  if (!files.f16AccDoc) return { ok: false, detail: 'F16_ACCESSIBILITY.md missing' };
  for (const r of rep) if (!files.f16AccDoc.includes(r.ratio.toFixed(2) + ':1')) return { ok: false, detail: 'accessibility doc missing ratio for ' + r.id };
  if (files.f16AccDoc.includes('| FAIL |')) return { ok: false, detail: 'accessibility doc has a FAIL row' };
  return { ok: true, detail: rep.length + ' pairs measured, all >= AA (' + Math.min(...rep.map((r) => r.ratio)).toFixed(2) + ':1 lowest); doc mirrors every ratio' };
}

// F16: reduced motion stops shake and flashes; haptics off stops vibration; text size reaches.
function checkF16ReduceMotion(files) {
  const g = files.game;
  if (!/function actionFlash\(color, ms\) \{[\s\S]{0,80}if \(f16ReducedMotion\(\)\) \{ actionFlashEl\.style\.opacity = '0'; return; \}/.test(g)) return { ok: false, detail: 'actionFlash does not honour reduced motion' };
  if (!/if \(!f16ReducedMotion\(\) && survival && survival\.hud && survival\.hud\.hitEdge\) survival\.hud\.hitEdge\(f\)/.test(g)) return { ok: false, detail: 'hit edge flash does not honour reduced motion' };
  const css = F16.f16Css();
  if (!css.includes('body.opt-reduce-motion #rsw-hit-edge.sh-on { animation: none !important; opacity: 0 !important; }')) return { ok: false, detail: 'flash kill CSS missing' };
  for (const sel of F16.F16_TEXT_SIZE_SELECTORS) if (!css.includes('body.opt-text-large ' + sel)) return { ok: false, detail: 'text size does not reach ' + sel };
  let vib = 0;
  const nav = { vibrate() { vib += 1; return true; } };
  if (F12.haptic([12], { haptics: false, nav }) !== false || vib !== 0) return { ok: false, detail: 'haptics off still vibrates' };
  if (F12.haptic([12], { haptics: true, nav }) !== true || vib !== 1) return { ok: false, detail: 'haptics on does not vibrate' };
  const a = F13.controlAudit({ w: 390, h: 844, leftHanded: true });
  if (!a.ok) return { ok: false, detail: 'left-handed controls overlap at 390x844' };
  return { ok: true, detail: 'flashes stopped by the reduced-motion switch (shake already in gameJuice); haptics off makes no vibrate call; text size reaches ' + F16.F16_TEXT_SIZE_SELECTORS.length + ' selectors; left-hand clear' };
}

// F15: ten unlock rows, every key a real key; the doc mirror and the journal match.
function checkF15UnlockKeys(files) {
  if (!files.f15) return { ok: false, detail: 'web/f15_pacing.js missing' };
  const table = F15.UNLOCK_TABLE;
  if (!Array.isArray(table) || table.length !== 10) return { ok: false, detail: 'unlock table has ' + (table && table.length) + ' rows, want 10' };
  const base = JSON.parse(read('data/game/base_pieces.json')).pieces.map((p) => p.type);
  const rec = JSON.parse(read('data/game/recipes.json')).recipes.map((r) => r.id);
  const ms = JSON.parse(read('data/game/missions.json')).missions;
  const side = new Set(ms.filter((m) => m.arc === 'side').map((m) => m.id));
  const docRows = files.f15Doc.split('\n').filter((l) => /^\| \d+ \|/.test(l));
  if (docRows.length !== 10) return { ok: false, detail: 'docs/design/F15_UNLOCK_TABLE.md table rows: ' + docRows.length + ', want 10' };
  for (const r of table) {
    if (r.piece.kind === 'piece' && !base.includes(r.piece.id)) return { ok: false, detail: 'piece key not in base_pieces.json: ' + r.piece.id };
    if (r.piece.kind === 'recipe' && !rec.includes(r.piece.id)) return { ok: false, detail: 'recipe key not in recipes.json: ' + r.piece.id };
    if (!/^[a-z0-9-]+$/.test(r.weapon.weapon)) return { ok: false, detail: 'weapon key missing on day ' + r.day };
    if (['pistol', 'shotgun', 'rifle'].includes(r.weapon.weapon)) return { ok: false, detail: 'firearm in unlock table: ' + r.weapon.weapon };
    if (!side.has(r.sideJob.id)) return { ok: false, detail: 'side job key not a side mission: ' + r.sideJob.id };
    if (!F15.UNLOCK_TABLE[r.day - 1] || F15.UNLOCK_TABLE[r.day - 1].day !== r.day) return { ok: false, detail: 'day rows out of order at ' + r.day };
    if (!docRows[r.day - 1].includes(r.piece.id) || !docRows[r.day - 1].includes(r.weapon.weapon) || !docRows[r.day - 1].includes(r.sideJob.id)) return { ok: false, detail: 'doc row ' + r.day + ' does not match the code table' };
  }
  if (!files.journalUi.includes("section('TEN DAYS — ONE NEW THING A DAY')")) return { ok: false, detail: 'journal does not render the TEN DAYS section' };
  if (!files.game.includes('f15: f15JournalInfo(raidDayNow(), f15State)')) return { ok: false, detail: 'game does not pass the ten days to the journal' };
  return { ok: true, detail: '10 day rows; piece/recipe, weapon (no firearm), side job and night keys all real; doc + journal show the same rows' };
}

// F15: waking summary is three lines (last night, today's ask, dark in X min) on the dawn card only.
function checkF15WakingSummary(files) {
  const m = F15.wakingSummary({ lastNight: 'the raiders left at dawn', todayAsk: 'Ride to 1205', darkInMin: 8 });
  if (m.length !== 3) return { ok: false, detail: 'waking summary has ' + m.length + ' lines, want 3' };
  if (!/^Last night: /.test(m[0]) || !/^Today: /.test(m[1]) || !/^Dark in \d+ min\.$/.test(m[2])) return { ok: false, detail: 'waking lines: ' + JSON.stringify(m) };
  if (F15.darkInMinutes(1, 0) !== 8 || F15.darkInMinutes(1, 0.8) !== 0) return { ok: false, detail: 'dark-in minutes wrong: ' + F15.darkInMinutes(1, 0) };
  if (!files.game.includes('lines: dawnReport.lines.concat(wakingLinesNow(survivalDay, dawnReport.lines, 0))')) return { ok: false, detail: 'waking lines not appended to the dawn card' };
  if (!/function wakingLinesNow\(day, reportLines, day01\)\{[\s\S]*?wakingCard\(day, \{ report: \{ lines: reportLines \|\| \[\] \}/.test(files.game)) return { ok: false, detail: 'wakingLinesNow missing' };
  if (!/function wakingLinesNow[\s\S]*?helpModelNow\(\)/.test(files.game)) return { ok: false, detail: 'today line is not the live mission ask' };
  const fn = files.game.slice(files.game.indexOf('function wakingLinesNow'), files.game.indexOf('function wakingLinesNow') + 500);
  if (/setObjective|sh-goal/.test(fn)) return { ok: false, detail: 'waking lines touch the objective plate' };
  return { ok: true, detail: '3 lines (last night / today ask / dark in X min) ride the dawn card; plate untouched' };
}

// F15: four discoveries along Turner Lindsey and the strip, clear of hazards, each pays back once.
function checkF15DiscoveriesSafe(files) {
  const d = F15.DISCOVERIES;
  if (!Array.isArray(d) || d.length !== 4) return { ok: false, detail: 'discoveries: ' + (d && d.length) + ', want 4' };
  const hz = hazardsFromPois(files.pois);
  const inside = sitesInsideHazards(d.map((x) => ({ id: x.id, x: x.x, y: x.y })), hz);
  if (inside.length) return { ok: false, detail: 'discovery in a hazard radius: ' + JSON.stringify(inside[0]) };
  const keys = ['chits', 'wood', 'metal', 'cloth', 'food', 'water'];
  for (const x of d) {
    if (!x.name || !x.prompt || !x.line || !x.journal) return { ok: false, detail: 'discovery text missing: ' + x.id };
    if (!Object.keys(x.reward).length || !Object.keys(x.reward).every((k) => keys.includes(k))) return { ok: false, detail: 'discovery reward uses something outside the existing economy: ' + x.id };
    if (Object.keys(x.reward).some((k) => /ammo|gun/i.test(k))) return { ok: false, detail: 'discovery gives ammo or a gun: ' + x.id };
  }
  if (!files.game.includes('const f15Act = f15UseAction();') || !files.game.includes("if (action === 'f15') return applyF15Use();")) return { ok: false, detail: 'F15 Use is not wired into the Use chain' };
  if (!/function applyF15Use\(\)\{[\s\S]*?Math\.hypot|function f15CandidateNow\(\)\{[\s\S]*?Math\.hypot\(player\.x - d\.x, player\.y - d\.y\)/.test(files.game)) return { ok: false, detail: 'discovery Use does not need the player at the site' };
  if (!files.game.includes('survivalProfile.flags.f15 = normalizeF15State(f15State);')) return { ok: false, detail: 'F15 state is not saved' };
  if (!files.journalUi.includes("section('FOUND ALONG THE WAY')")) return { ok: false, detail: 'journal has no FOUND section' };
  return { ok: true, detail: '4 discoveries outside every hazard radius, existing-economy rewards, real Use card at the site, saved once, journal FOUND section' };
}

// F15: the boss's call from F12 — risk-2 cache + named landmark on the spawn -> 1205 walk.
function checkF15RouteCacheLandmark(files) {
  const c = F15.ROUTE_CACHE, l = F15.LEANING_OAK;
  if (!c || c.risk !== 2) return { ok: false, detail: 'route cache risk is ' + (c && c.risk) + ', want 2' };
  if (!/Leaning Oak/.test(c.label)) return { ok: false, detail: 'route cache label: ' + c.label };
  const ax = 26, ay = -630, bx = 154, by = -683;
  const dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy;
  const t = Math.max(0, Math.min(1, ((c.x - ax) * dx + (c.y - ay) * dy) / L));
  const off = Math.hypot(c.x - (ax + t * dx), c.y - (ay + t * dy));
  if (off > 6) return { ok: false, detail: 'route cache is ' + off.toFixed(1) + ' m off the spawn -> 1205 line, want <= 6' };
  if (!LANDMARK_SITES.oak || LANDMARK_SITES.oak.name !== 'The Leaning Oak') return { ok: false, detail: 'The Leaning Oak is not a landmark site' };
  if (Math.hypot(l.x - c.x, l.y - c.y) > 10) return { ok: false, detail: 'landmark is not beside the cache' };
  if (!files.guidedStart.includes('Pass The Leaning Oak on your right.')) return { ok: false, detail: 'guide home hint does not name the landmark' };
  if (!files.game.includes('fixedPlaces: F15_FIXED_PLACES')) return { ok: false, detail: 'game does not hand the route cache to the planner' };
  if (c.kind !== 'container' || c.x !== 88 || c.y !== -657) return { ok: false, detail: 'route cache must be a ground container at (88, -657), got ' + c.kind + ' at (' + c.x + ', ' + c.y + ')' };
  if (!/if \(place\.fixed\) continue;/.test(files.lootInteriors)) return { ok: false, detail: 'relocateLootIndoors does not skip fixed ground places (cache would be moved indoors)' };
  if (!/after indoor relocation the fixed cache is still at its roadside spot/.test(files.f15Test)) return { ok: false, detail: 'f15 test has no relocation regression for the route cache' };
  if (!files.game.includes('relocateLootIndoors(lootPlaces, town.buildings')) return { ok: false, detail: 'indoor relocation call missing in game' };
  if (!files.game.includes('landmark: LEANING_OAK')) return { ok: false, detail: 'landmark missing from the F15 probe' };
  return { ok: true, detail: 'risk-2 cache ' + c.label + ' on the walk (' + off.toFixed(1) + ' m off the line) + The Leaning Oak beside it, named in the guide, the card and the journal' };
}

// F15: difficulty tiers measured by the scripted sim (numbers in the pacing doc).
function checkF15DifficultyTiers(files) {
  const f7 = read('web/f7_nights.js');
  if (!/WAKE_WINDOW_S = 8/.test(f7)) return { ok: false, detail: 'WAKE_WINDOW_S not 8' };
  if (!/d >= 10 \? 24 : 12/.test(f7)) return { ok: false, detail: 'raider barrier damage tuning missing in nightSpawnPlan (12 mid / 24 finale)' };
  const doc = files.f15PaceDoc;
  const rows = doc.split('\n').filter((x) => /^\| \d+ \| (hallow|raider|shepherd) \|/.test(x));
  if (rows.length !== 10) return { ok: false, detail: 'pacing doc night rows: ' + rows.length + ', want 10' };
  if (!doc.includes('**PASS**') || doc.includes('**FAIL**')) return { ok: false, detail: 'pacing doc verdicts are not all PASS' };
  if (!files.f15Test || !files.f15Test.includes('tierVerdicts()')) return { ok: false, detail: 'tests/js/f15_pacing_test.mjs does not assert tierVerdicts()' };
  if (!/fresh player holds nights 1–3/.test(doc) || !/nights 4–7 need a fence and a plan/.test(doc) || !/nights 8–10 need a prepared yard/.test(doc)) return { ok: false, detail: 'pacing doc does not state the three tiers' };
  return { ok: true, detail: 'tuned 12/24 barrier damage + 8 s wake window; 10 measured night rows; all three tiers PASS (sim run in f15_pacing_test.mjs)' };
}

// F14: one event map (13 events, each a clip + priority + fire site in game.js).
function checkF14EventMap(files) {
  const game = files.game, audio = files.gameAudio;
  const keys = ['mission-open', 'mission-done', 'radio-new', 'radio-old', 'help-voice', 'trap-spring', 'chase', 'raid-horn', 'breach', 'dawn', 'toll-horn', 'ledger-page', 'ending'];
  for (const k of keys) {
    if (!F14.SOUND_EVENTS[k]) return { ok: false, detail: 'event missing from map: ' + k };
    if (!existsSync(join(ROOT, 'web/audio', F14.SOUND_EVENTS[k].clip))) return { ok: false, detail: 'clip missing on disk: ' + k + ' ' + F14.SOUND_EVENTS[k].clip };
    if (!(F14.SOUND_EVENTS[k].priority >= 1 && F14.SOUND_EVENTS[k].priority <= 5)) return { ok: false, detail: 'priority missing: ' + k };
    if (!game.includes("f14Fire('" + k + "')")) return { ok: false, detail: 'no fire site in game.js for ' + k };
  }
  if (Object.keys(F14.SOUND_EVENTS).length !== 13) return { ok: false, detail: 'event map has ' + Object.keys(F14.SOUND_EVENTS).length + ' events, want 13' };
  if (!/function playCue\(/.test(audio) || !game.includes('gameAudio.playCue(spec, key)')) return { ok: false, detail: 'cue player not wired (game_audio.playCue)' };
  if (F14.NEW_SOUNDS.length !== 0) return { ok: false, detail: 'new sound files listed: ' + F14.NEW_SOUNDS.length };
  if (!/gameAudio\.onUnlock\(/.test(game) || !/onUnlock\(fn\)/.test(audio)) return { ok: false, detail: 'unlock listener not wired: queued cues must flush at the first tap' };
  return { ok: true, detail: '13 events, every clip on disk, every fire site in game.js, 0 new files, flush on unlock' };
}
// F14: ambience ducks under an open card (dB), important cue on top, voice never ducked.
function checkF14Duck(files) {
  const rest = F14.mixState({});
  const card = F14.mixState({ cardOpen: true });
  const imp = F14.mixState({ cardOpen: true, importantCue: true });
  if (rest.ambience !== -4) return { ok: false, detail: 'ambience at rest is ' + rest.ambience + ' dB, want -4' };
  if (card.ambience !== -22) return { ok: false, detail: 'ambience under card is ' + card.ambience + ' dB, want -22' };
  if (imp.ambience !== -28) return { ok: false, detail: 'ambience with important cue is ' + imp.ambience + ' dB, want -28' };
  if (card.voice !== rest.voice) return { ok: false, detail: 'voice bus ducked by a card' };
  if (Math.abs(F14.ambienceBusGain({ cardOpen: true }) - Math.pow(10, -22 / 20)) > 1e-6) return { ok: false, detail: 'ambience bus gain does not match -22 dB' };
  for (const k of ['raid-horn', 'breach', 'ending', 'radio-new']) if (!F14.isImportant(k)) return { ok: false, detail: k + ' is not an important cue' };
  const game = files.game, audio = files.gameAudio;
  if (!/cardOpen: !!\(document\.body && document\.body\.classList\.contains\('card-open'\)\)/.test(game)) return { ok: false, detail: 'game.js does not pass cardOpen to the audio mix' };
  if (!/applyCardDuck\(!!input\.cardOpen, !!input\.cueDuck\)/.test(audio)) return { ok: false, detail: 'audio engine does not apply the card duck' };
  if (!/voice\.connect\(master\)/.test(audio)) return { ok: false, detail: 'voice bus not connected to master' };
  return { ok: true, detail: 'ambience -4 dB -> -22 dB under a card -> -28 dB with an important cue; voice not ducked' };
}
// F14: haptics for hit and breach, stopped by the Options off switch.
function checkF14Haptics(files) {
  const game = files.game;
  if (!F14.hapticFor('hit', true) || !F14.hapticFor('breach', true)) return { ok: false, detail: 'haptic patterns missing for hit/breach' };
  if (F14.hapticFor('hit', false) !== null || F14.hapticFor('breach', false) !== null) return { ok: false, detail: 'haptics off still returns a pattern' };
  if (!/function f14Haptic\(kind\) \{[^}]*f12Options && f12Options\.haptics === true/.test(game)) return { ok: false, detail: 'f14Haptic is not gated by the F12 haptics option' };
  const sites = [/function hurtPlayer[\s\S]{0,700}f14Haptic\('hit'\)/, /function weaponMeleeStrike[\s\S]{0,2200}f14Haptic\('hit'\)/, /type === 'raid:breached'\) \{[\s\S]{0,300}f14Haptic\('breach'\)/];
  const names = ['hit taken (hurtPlayer)', 'melee land (weaponMeleeStrike)', 'breach (raid:breached)'];
  for (let i = 0; i < sites.length; i++) if (!sites[i].test(game)) return { ok: false, detail: 'haptic site missing: ' + names[i] };
  return { ok: true, detail: 'hit taken, melee land and breach fire haptics; Options off returns no pattern' };
}

// F10 fix pass: radio cards (ending, council notice, Ruth reveal, bounty, toll
// seal) fit 390x844 without an inner scroll, clear the stick, and every button
// is >= 50 px. The guide hint chip hides while a radio card is up.
function checkF10RadioCardsFit(files) {
  const hud = files.survivalHud, html = files.html, game = files.game;
  const btn = hud.match(/#rsw-survival-hud \.sh-radio-card button \{[^}]*min-height:\s*(\d+)px/);
  if (!btn || Number(btn[1]) < 50) return { ok: false, detail: 'radio card buttons are ' + (btn ? btn[1] : 'missing') + ' px, under 50 px' };
  const phone = hud.match(/@media \(max-width: 520px\) and \(min-height: 700px\) \{([\s\S]*?)\n\}/);
  if (!phone) return { ok: false, detail: 'portrait phone radio card block missing' };
  const cap = phone[1].match(/max-height:\s*min\(calc\(100vh - (\d+)px\), (\d+)px\)/);
  if (!cap) return { ok: false, detail: 'phone radio card max-height cap missing' };
  const H = VIEW.h, stickTop = H - 222 - 104; // same stick geometry as slice-1 check
  const maxH = Math.min(H - Number(cap[1]), Number(cap[2]));
  const bottom = 150 + 59 + maxH; // top 150 + max safe-area top
  if (bottom > stickTop) return { ok: false, detail: 'phone radio card cap ' + maxH + ' px reaches y ' + bottom + ', past the stick top ' + stickTop };
  if (!/\.sh-radio-actions \{[^}]*position: static/.test(phone[1])) return { ok: false, detail: 'phone radio actions still sticky (inner scroll)' };
  if (!/sh-radio-body \{[^}]*font-size:\s*15px/.test(phone[1])) return { ok: false, detail: 'phone radio body text rule missing' };
  if (!html.includes('body:has(#rsw-survival-hud.sh-radio-on) #guide-hud')) return { ok: false, detail: 'guide hint chip is not hidden while a radio card is up' };
  if (!hud.includes('radioCard.scrollTop = 0;')) return { ok: false, detail: 'radio call does not reset its scroll on open' };
  if (!game.includes("midLateArcs.load({ ...midLateArcs.getState(), mid: 'mid-done', mainDone: false, ...extra, late });")) return { ok: false, detail: 'stageLate does not reset mainDone' };
  return { ok: true, detail: `radio cards fit 390x844: cap ${maxH} px (bottom ${bottom} <= stick ${stickTop}), buttons ${btn[1]} px, actions static, hint chip hidden while a radio card is up` };
}

// F10: the choice ledger, consequences and side jobs.
function checkF10LedgerVisible(files) {
  if (!/let choiceLedger = migrateChoiceLedger\(/.test(files.game)) return { ok: false, detail: 'game.js does not keep a choice ledger in the save' };
  if (!/survivalProfile\.flags\.choiceLedger = normalizeChoiceLedger\(choiceLedger\)/.test(files.game)) return { ok: false, detail: 'the choice ledger is not persisted' };
  if (!/recordLedgerChoice\(MID_CHOICE_LEDGER_ID\[c\.id\]/.test(files.game)) return { ok: false, detail: 'mid choices do not reach the ledger' };
  if (!/recordLedgerChoice\(lid\)/.test(files.game)) return { ok: false, detail: 'late choices do not reach the ledger' };
  if (!/WHAT CAME BACK/.test(files.journalUi)) return { ok: false, detail: 'the journal does not show what came back' };
  if (!/window\.__rsw\.choiceLedger = /.test(files.game)) return { ok: false, detail: 'no choiceLedger probe' };
  let l = normalizeChoiceLedger(null);
  if (l.entries.length !== 0) return { ok: false, detail: 'a fresh ledger is not empty' };
  l = recordChoice(l, 'run-roadblock', { day: 15 });
  l = recordChoice(l, 'tell-families', { day: 16 });
  const cq = consequences(l, { arcState: {}, wanted: 2 });
  if (cq.rows.length !== 6) return { ok: false, detail: 'six consequence slots expected, got ' + cq.rows.length };
  if (cq.checkpoint.mode !== 'watched') return { ok: false, detail: 'run-roadblock did not set the checkpoint to watched' };
  if (cq.pikePosters.mode !== 'exposed' || cq.councilTone.tone !== 'warm') return { ok: false, detail: 'tell-families did not expose Pike and warm the council' };
  return { ok: true, detail: 'choice ledger saved + six consequence rows (checkpoint ' + cq.checkpoint.mode + ', pike ' + cq.pikePosters.mode + ', council ' + cq.councilTone.tone + ')' };
}

function checkF10SideJobsFit(files) {
  if (!files.html.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }')) return { ok: false, detail: 'side card buttons are under 50 px on phones' };
  if (!files.html.includes('body.survival-mode #npc-dialogue.late-card { max-height: min(56vh, 480px); }')) return { ok: false, detail: 'side cards use the late-card cap rule' };
  const CARD_MAX = Math.min(Math.round(VIEW.h * 0.56), 480);
  const INNER = (VIEW.w - 20) - 24;
  const glyph = (ch) => (ch === ' ' ? 0.28 : /[ilI1.,:;'\u2019!|]/.test(ch) ? 0.30 : /[mwMW]/.test(ch) ? 0.80 : /[A-Z]/.test(ch) ? 0.66 : /[\u2014\u2013\u201c\u201d]/.test(ch) ? 0.9 : 0.52);
  const linesOf = (s, width, px) => { let lines = 1, cur = 0; for (const w of String(s).split(/\s+/)) { const ww = [...w].reduce((n, ch) => n + glyph(ch), 0) * px + glyph(' ') * px; if (cur + ww > width && cur > 0) { lines++; cur = ww; } else cur += ww; } return lines; };
  const hOf = (card) => {
    const h2 = linesOf(card.name, INNER, 18) * 18 * 1.2 + 6;
    const p = linesOf(card.prompt, INNER, 18) * 18 * 1.42 + 10;
    let b = 0;
    card.choices.forEach((c, i) => { const l = linesOf((i + 1) + '. ' + c.label, INNER - 24, 18); b += Math.max(50, 24 + l * 18 * 1.2) + 8; });
    b += Math.max(50, 24 + 18 * 1.2) + 8;
    return Math.round(24 + h2 + p + b);
  };
  const story0 = { early: 'early-done', side: defaultSideState(), missionsDone: [] };
  const cards = [];
  for (const day of [1, 2, 3]) cards.push(sideOfferCard('board', story0, [], day, {}));
  cards.push(sideOfferCard('relay', story0, [], 1, {}), sideOfferCard('scrap', story0, [], 1, {}));
  for (const job of SIDE_JOB_IDS) {
    for (const step of [1, 2]) {
      for (const stock of [{ metal: 0, cloth: 0 }, { metal: 9, cloth: 9 }]) {
        const c = sideJobCard({ early: 'early-done', side: { v: 1, job, step, choice: 'unset' } }, [], 1, { stock });
        if (c) cards.push(c);
      }
    }
  }
  let worst = 0, worstName = '';
  for (const c of cards) {
    if (!c || !c.choices || !c.choices.length) return { ok: false, detail: 'a side card has no choices: ' + JSON.stringify(c && c.id) };
    const h = hOf(c);
    if (h > worst) { worst = h; worstName = c.id + ' (' + c.choices.length + ' choices)'; }
    if (h > CARD_MAX) return { ok: false, detail: `side card ${c.id} ${h} px is over the ${CARD_MAX} px phone cap` };
  }
  if (chalkboardJobForDay(1) === chalkboardJobForDay(2) || chalkboardJobForDay(2) === chalkboardJobForDay(3)) return { ok: false, detail: 'chalkboard jobs do not rotate by day' };
  const locked = applySideChoice(defaultSideState(), recordChoice(normalizeChoiceLedger(null), 'run-roadblock', { day: 4 }), 3, 'take-chalk', {});
  if (locked.side.job === 'S_CHALK_3') return { ok: false, detail: 'the note job opened while the Tollmen watch the road' };
  const open = applySideChoice(defaultSideState(), recordChoice(normalizeChoiceLedger(null), 'pay-toll', { day: 4 }), 3, 'take-chalk', {});
  if (open.side.job !== 'S_CHALK_3') return { ok: false, detail: 'the note job did not open with a pass' };
  return { ok: true, detail: `side cards fit 390x844: tallest ${worst} px (${worstName}) under the ${CARD_MAX} px cap; 3 chalk jobs rotate by day; note job locks on run, opens on pay` };
}

function checkF10ContactsWalkEnds(files) {
  if (!/window\.__rsw\.contactsWalker = /.test(files.game)) return { ok: false, detail: 'no contactsWalker probe in game.js' };
  const out = RESOLVE_CHOICES_ALL.map((c) => combinedFailureSummary(c));
  for (const r of out) {
    if (!r.ok) return { ok: false, detail: 'combined-failure walk failed for ' + r.resolveChoice + ': ' + r.mismatches.join('; ') };
    if (!r.beats.early || !r.beats.mid || !r.beats.late || !r.beats.ending) return { ok: false, detail: 'walk missed a phase for ' + r.resolveChoice + ' ' + JSON.stringify(r.beats) };
    if (r.resolveChoiceSet !== r.resolveChoice) return { ok: false, detail: 'resolve choice not recorded for ' + r.resolveChoice };
  }
  return { ok: true, detail: `all contacts dead + 0 chits + no letter + Sam gone + wanted 5: ${out.length}/${out.length} resolve paths reach the ending (early-done, mid-done, late-done, mainDone)` };
}

// F8: no anywhere auto-pick — every late Use is a real choice at the site.
function checkF8NoAnywhereAutopick(files) {
  const live = files.game.split('\n').filter((l) => !/^\s*(\/\/|\*)/.test(l));
  const bad = live.filter((l) => /anywhere\s*:\s*true/.test(l));
  if (bad.length) return { ok: false, detail: 'game.js still has { anywhere: true }: ' + bad[0].trim().slice(0, 80) };
  const a = files.game.indexOf('function applyMidLateUse()');
  const b = files.game.indexOf('function tickWantedHud()', a);
  const body = (a > 0 && b > a ? files.game.slice(a, b) : '').replace(/\/\/[^\n]*/g, '');
  if (!body) return { ok: false, detail: 'applyMidLateUse not found' };
  if (/'pay-toll'|'pike-play-along'|'tell-families'/.test(body)) return { ok: false, detail: 'applyMidLateUse still has pay-toll / pike-play-along / tell-families defaults' };
  if (!body.includes('return openLateChoiceCard();')) return { ok: false, detail: 'late Use does not open the choice card' };
  for (const [name, what] of [['checkpoints', 'pay-toll'], ['pike', 'pike-play-along'], ['resolve', 'tell-families']]) {
    const st = { ...defaultMidLateState(), mid: 'mid-done', late: name, ledgerFound: name === 'resolve', nathanChoice: 'silent' };
    const r = advanceMidLateStory(st, { chits: 9, letterTaken: true, deadContacts: [], hostileContacts: [], contacts: {}, ledgerBeat: true, anywhere: true, action: what });
    if (r.event) return { ok: false, detail: `mid_late_arcs still accepts ctx.anywhere for ${what}` };
    const site = name === 'checkpoints' ? TOLL_CHECKPOINT : PIKE_SITE;
    const okAt = advanceMidLateStory(st, { chits: 9, letterTaken: true, deadContacts: [], hostileContacts: [], contacts: {}, ledgerBeat: true, x: site.x, y: site.y, action: what });
    if (!okAt.event) return { ok: false, detail: `${what} at the site no longer advances` };
  }
  if (/const at = [^\n]*ctx\.anywhere/.test(files.midLateArcs.replace(/\/\/[^\n]*/g, ''))) return { ok: false, detail: 'a late at-guard still accepts ctx.anywhere' };
  return { ok: true, detail: 'no { anywhere: true } in game.js; late guards need the player at the site; anywhere alone cannot pay, play along with Pike or resolve' };
}

// F8: the Pike scene is off the Strip hazards.
function checkF8PikeOffHazard(files) {
  const haz = hazardsFromPois(files.pois);
  const strip = haz.filter((h) => h.poiId === 'strip');
  if (!strip.some((h) => h.id === 'h_strip_1' && h.radius === 10) || !strip.some((h) => h.id === 'h_strip_2' && h.radius === 12)) return { ok: false, detail: 'Strip fire/noise hazards missing from pois.json' };
  const n = nearestHazard(PIKE_SITE.x, PIKE_SITE.y, haz);
  if (!(n && n.clear > 0)) return { ok: false, detail: `PIKE_SITE (${PIKE_SITE.x}, ${PIKE_SITE.y}) is inside hazard ${n && n.hazard} (dist ${n && n.dist}, r ${n && n.radius})` };
  const dStrip = Math.hypot(PIKE_SITE.x - 2180, PIKE_SITE.y - (-2650));
  if (!(dStrip > 12 && dStrip <= 28)) return { ok: false, detail: `PIKE_SITE is ${dStrip.toFixed(1)} m from the Strip centre (must be > 12 and <= 28)` };
  return { ok: true, detail: `PIKE_SITE (${PIKE_SITE.x}, ${PIKE_SITE.y}) is ${dStrip.toFixed(1)} m from the Strip centre, clear of nearest hazard ${n.hazard} by ${n.clear} m` };
}

// F8: no story site sits inside any hazard radius.
function checkF8NoSiteInHazard(files) {
  const haz = hazardsFromPois(files.pois);
  if (haz.length < 20) return { ok: false, detail: 'hazard list too short: ' + haz.length };
  const inside = sitesInsideHazards(STORY_SITES, haz);
  if (inside.length) return { ok: false, detail: 'sites inside hazards: ' + inside.map((x) => `${x.site} in ${x.hazard} (${x.dist}/${x.radius})`).join(', ') };
  return { ok: true, detail: `${STORY_SITES.length} story sites checked against ${haz.length} hazard radii: none inside` };
}

// F8: late choice cards fit 390x844 without scrolling and every button is tappable.
function checkF8LateCardsFit(files) {
  if (!files.html.includes('body.survival-mode #npc-dialogue.late-card { max-height: min(56vh, 480px); }')) return { ok: false, detail: 'late-card cap rule missing' };
  if (!files.html.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }')) return { ok: false, detail: 'late card buttons are under 50 px on phones' };
  const radioBtn = files.survivalHud.match(/#rsw-survival-hud \.sh-radio-card button \{[^}]*min-height:\s*(\d+)px/);
  if (!radioBtn || Number(radioBtn[1]) < 50) return { ok: false, detail: 'radio card dismiss buttons are ' + (radioBtn ? radioBtn[1] : 'missing') + ' px, under 50 px' };
  const CARD_MAX = Math.min(Math.round(VIEW.h * 0.56), 480);
  const INNER = (VIEW.w - 20) - 24;
  const glyph = (ch, px) => (ch === ' ' ? 0.28 : /[ilI1.,:;'\u2019!|]/.test(ch) ? 0.30 : /[mwMW]/.test(ch) ? 0.80 : /[A-Z]/.test(ch) ? 0.66 : /[\u2014\u2013\u201c\u201d]/.test(ch) ? 0.9 : 0.53) * px;
  const linesOf = (s, width, px) => { let lines = 1, cur = 0; for (const w of String(s).split(/\s+/)) { const ww = [...w].reduce((n, ch) => n + glyph(ch, px), 0) + glyph(' ', px); if (cur + ww > width && cur > 0) { lines += 1; cur = ww; } else cur += ww; } return lines; };
  const hOf = (card) => {
    const h2 = linesOf(card.name, INNER, 18 * 1.06) * 18 * 1.2 + 6;
    const p = linesOf(card.prompt, INNER, 18) * 18 * 1.42 + 10;
    let b = 0;
    card.choices.forEach((c, i) => { const l = linesOf((i + 1) + '. ' + c.label, INNER - 24, 18); b += Math.max(50, 24 + l * 18 * 1.2) + 8; });
    b += Math.max(50, 24 + 18 * 1.2) + 8;
    return Math.round(24 + h2 + p + b);
  };
  const live = { deadContacts: [], hostileContacts: [], contacts: {}, letterTaken: true, ledgerBeat: true, wanted: 0 };
  const dead = { deadContacts: ['npc-nathan', 'npc-vernon-pike'], hostileContacts: [], contacts: { 'npc-nathan': 'dead', 'npc-vernon-pike': 'dead' }, letterTaken: false, ledgerBeat: true, wanted: 4 };
  const states = [
    { late: 'checkpoints' }, { late: 'council' }, { late: 'pike' }, { late: 'bounty' },
    { late: 'resolve' }, { late: 'resolve', ledgerFound: true, nathanChoice: 'unset' }, { late: 'resolve', ledgerFound: true, nathanChoice: 'silent' },
  ];
  let worst = 0, worstName = '';
  for (const ctx of [live, dead]) {
    for (const s of states) {
      const card = lateChoiceCard({ ...defaultMidLateState(), mid: 'mid-done', ...s }, ctx);
      if (!card) return { ok: false, detail: 'late card missing for ' + JSON.stringify(s) };
      const h = hOf(card);
      if (h > worst) { worst = h; worstName = card.id + ' (' + card.choices.length + ' choices)'; }
    }
  }
  if (worst > CARD_MAX) return { ok: false, detail: `tallest late card ${worst} px (${worstName}) is over the ${CARD_MAX} px cap` };
  return { ok: true, detail: `late cards fit 390x844: tallest ${worst} px (${worstName}) under the ${CARD_MAX} px cap; buttons 50 px, radio dismiss buttons ${radioBtn[1]} px, Walk away in the same card` };
}

// F9: the mid chain is the Bible order and old saves migrate.
function checkF9MidOrder(files) {
  const want = ['none', 'glimpse', 'sneak', 'hide', 'defend', 'search', 'brothers', 'secret', 'kinship', 'mid-done'];
  if (JSON.stringify(MID_STAGES) !== JSON.stringify(want)) return { ok: false, detail: 'MID_STAGES is ' + MID_STAGES.join('>') };
  const m1 = normalizeMidLateState({ v: 1, mid: 'kinship' });
  const m2 = normalizeMidLateState({ v: 1, mid: 'brothers' });
  if (m1.mid !== 'brothers') return { ok: false, detail: 'old save at kinship went to ' + m1.mid };
  if (m2.mid !== 'secret') return { ok: false, detail: 'old save at brothers went to ' + m2.mid };
  if (normalizeMidLateState({ v: 2, mid: 'kinship' }).mid !== 'kinship') return { ok: false, detail: 'new save at kinship was migrated' };
  const midBlock = files.midLateArcs.slice(files.midLateArcs.indexOf('// --- mid ---'), files.midLateArcs.indexOf('// --- late (starts after mid-done'));
  if (!midBlock || midBlock.includes('ctx.anywhere')) return { ok: false, detail: 'a mid guard still accepts ctx.anywhere' };
  return { ok: true, detail: 'mid order ' + want.slice(1).join('>') + '; old kinship→brothers, brothers→secret; mid guards site-bound' };
}

// F9: Sam is on screen in every mid stage he is present for, at fixed anchors.
function checkF9SamActor(files) {
  const hidden = { hideChoice: 'hide' };
  const want = { glimpse: 'ridge', sneak: 'ridge', hide: 'door', defend: 'fence', search: 'barn', brothers: 'fence', secret: 'yard', kinship: 'door', 'mid-done': 'barn' };
  for (const [mid, where] of Object.entries(want)) {
    const p = samPresence({ ...defaultMidLateState(), ...hidden, mid });
    if (!p.visible || p.where !== where) return { ok: false, detail: mid + ': Sam presence ' + JSON.stringify(p) + ', want visible at ' + where };
  }
  for (const [mid, m] of [['glimpse', false], ['sneak', false], ['hide', false], ['defend', false], ['search', false], ['brothers', false], ['mid-done', false], ['brothers', true]]) {
    const clip = storyClipFor('sam', { stage: mid, moving: m });
    if (!clip) return { ok: false, detail: 'no clip for sam at ' + mid };
  }
  if (storyClipFor('sam', { stage: 'search' }) !== 'ListenNod') return { ok: false, detail: 'search clip is not ListenNod' };
  if (storyClipFor('sam', { stage: 'brothers', moving: false }) !== 'RepairTech') return { ok: false, detail: 'brothers clip is not RepairTech' };
  if (storyClipFor('sam', { stage: 'glimpse' }) !== 'Walk') return { ok: false, detail: 'glimpse clip is not Walk' };
  if (samOutcome({ ...defaultMidLateState(), hideChoice: 'hide', samTaken: true }) !== 'taken') return { ok: false, detail: 'taken outcome missing' };
  const samSrc = files.game.split('\n').filter((l) => /earlySam/.test(l));
  if (samSrc.some((l) => /input\./.test(l))) return { ok: false, detail: 'player input is wired to Sam' };
  if (samSrc.some((l) => /placeEarly\(earlySam[^\n]*player\./.test(l))) return { ok: false, detail: 'Sam is placed or faced from the player position (follow risk)' };
  for (const anchor of ['SAM_DOOR_SITE.x', 'SAM_BARN_SITE.x', 'SAM_YARD_SITE.x']) {
    if (!files.game.includes('placeEarly(earlySam,' + anchor)) return { ok: false, detail: 'no fixed anchor ' + anchor };
  }
  return { ok: true, detail: 'Sam visible at ridge/door/fence/barn/yard per stage with stage clips; fixed anchors only, no input, no follow' };
}

// F9: trust and outcome are in the journal only (words), never a number in the HUD.
function checkF9TrustNotInHud(files) {
  for (const mid of ['glimpse', 'sneak', 'hide', 'defend', 'search', 'brothers', 'secret', 'kinship']) {
    for (const trust of [-4, 0, 3, 8]) {
      const obj = midLateObjective({ ...defaultMidLateState(), mid, hideChoice: 'hide', samTrust: trust }, { earlyDone: true });
      if (/trust|\btrust\b/i.test(obj) || /\b\d+\s*trust\b/i.test(obj)) return { ok: false, detail: mid + ' objective carries a trust word or number: ' + obj };
    }
  }
  for (const m of (files.missions || []).filter((x) => x.arc === 'mid')) {
    if (/trust/i.test(m.ask + ' ' + m.signal + ' ' + (m.steps || []).map((s) => s.ask).join(' '))) return { ok: false, detail: m.id + ' HUD ask/signal mentions trust' };
  }
  const j = samJournal({ ...defaultMidLateState(), mid: 'kinship', hideChoice: 'hide', samTrust: 8, samNameEarned: true, kinshipKnown: true });
  if (!j.active || !j.lastLine || !j.coatTag || !j.room) return { ok: false, detail: 'samJournal missing lines: ' + JSON.stringify(j) };
  if (/\d/.test(j.trustLine)) return { ok: false, detail: 'journal trust band carries a number: ' + j.trustLine };
  if (!files.journalUi.includes("section('SAM')") || !files.journalUi.includes('m.sam.trustLine')) return { ok: false, detail: 'journal sheet does not render the SAM section' };
  if (!files.midLateArcs.includes('export function samJournal') || !files.game.includes('sam:samJournal(midLateArcs.getState())')) return { ok: false, detail: 'journalModel is not fed the Sam journal' };
  return { ok: true, detail: 'HUD asks carry no trust number; journal shows trust band words, Sam\'s last line, the coat tag and his room' };
}

// F9: every mid card fits 390x844 without scrolling with 50 px buttons.
function checkF9MidCardsFit(files) {
  if (!files.html.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }')) return { ok: false, detail: 'mid card buttons are under 50 px on phones' };
  const CARD_MAX = Math.min(Math.round(VIEW.h * 0.48), 400);
  const INNER = (VIEW.w - 20) - 24;
  const glyph = (ch) => (ch === ' ' ? 0.28 : /[ilI1.,:;'\u2019!|]/.test(ch) ? 0.30 : /[mwMW]/.test(ch) ? 0.80 : /[A-Z]/.test(ch) ? 0.66 : /[\u2014\u2013\u201c\u201d]/.test(ch) ? 0.9 : 0.52);
  const linesOf = (s, width, px) => { let lines = 1, cur = 0; for (const w of String(s).split(/\s+/)) { const ww = [...w].reduce((n, ch) => n + glyph(ch), 0) * px + glyph(' ') * px; if (cur + ww > width && cur > 0) { lines++; cur = ww; } else cur += ww; } return lines; };
  const hOf = (card) => {
    const h2 = linesOf(card.name, INNER, 18) * 18 * 1.2 + 6;
    const p = linesOf(card.prompt, INNER, 18) * 18 * 1.42 + 10;
    let b = 0;
    card.choices.forEach((c, i) => { const l = linesOf((i + 1) + '. ' + c.label, INNER - 24, 18); b += Math.max(50, 24 + l * 18 * 1.2) + 8; });
    b += Math.max(50, 24 + 18 * 1.2) + 8;
    return Math.round(24 + h2 + p + b);
  };
  const states = [];
  for (const mid of ['hide', 'defend', 'search', 'brothers', 'secret', 'kinship']) {
    for (const extra of [{ hideChoice: 'hide', samTrust: 8, yardPieces: 10, defenseChoice: 'both' }, { hideChoice: 'send-away' }, { samAlive: false }, { hideChoice: 'hide', samTrust: 0, samTaken: true }]) {
      states.push({ ...defaultMidLateState(), mid, ...extra });
    }
  }
  let worst = 0, worstName = '';
  for (const s of states) {
    const card = midChoiceCard(s);
    if (!card) return { ok: false, detail: 'no mid card for ' + s.mid + ' ' + JSON.stringify({ h: s.hideChoice, t: s.samTrust }) };
    if (!card.choices.length) return { ok: false, detail: card.id + ' has no choices' };
    const h = hOf(card);
    if (h > worst) { worst = h; worstName = card.id + ' (' + card.choices.length + ' choices)'; }
    if (h > CARD_MAX) return { ok: false, detail: `mid card ${card.id} ${h} px is over the ${CARD_MAX} px phone cap (${card.prompt.slice(0, 60)})` };
  }
  if (hideRoll({ ...defaultMidLateState(), yardPieces: 6 }).success !== true || hideRoll({ ...defaultMidLateState(), yardPieces: 0 }).success !== false) return { ok: false, detail: 'hide roll is not tied to fence count' };
  if (kinshipGate({ ...defaultMidLateState(), hideChoice: 'hide', samTrust: SAM_TRUST_KINSHIP - 1 }).earned !== false || kinshipGate({ ...defaultMidLateState(), hideChoice: 'hide', samTrust: SAM_TRUST_KINSHIP }).earned !== true) return { ok: false, detail: 'kinship gate is not tested by trust' };
  return { ok: true, detail: `mid cards fit 390x844: tallest ${worst} px (${worstName}) under the ${CARD_MAX} px cap; hide roll tied to yard pieces; kinship gated at trust ${SAM_TRUST_KINSHIP}` };
}

// ---- fixed fixtures for --selftest (provably pass when the code is fixed) --
function fixedFixtures(files) {
  const out = {};
  out['objective-hidden-by-guide'] = {
    ...files,
    guidedStart: files.guidedStart.replace(/body\.guide-active #rsw-survival-hud \.sh-objective\{display:none !important;\}/, ''),
  };
  out['side-buttons-over-cards'] = {
    ...files,
    survivalHud: files.survivalHud.replace(/(#rsw-survival-hud\.sh-card-on\s*\{[^}]*z-index:\s*)\d+/, '$130'),
  };
  out['pill-over-needs'] = {
    ...files,
    baseBuild: files.baseBuild.replace(/(#bb-action\{[^}]*?bottom:calc\()204(px)/, '$1340$2'),
  };
  out['late-use-no-choice'] = {
    ...files,
    game: files.game.replace(/else if \(st\.late === 'checkpoints'\) action =[^\n]*\n/, '')
      .replace(/else if \(st\.late === 'council'\) action =[^\n]*\n/, '')
      .replace(/else if \(st\.late === 'pike'\) action =[^\n]*\n/, '')
      .replace(/else if \(st\.late === 'bounty'\) action =[^\n]*\n/, '')
      .replace(/else if \(st\.late === 'resolve'\) action =[^\n]*\n/, '')
      .replace(/(function applyMidLateUse\(\) \{\n)/, "$1  if (['checkpoints','pike','resolve'].includes(midLateArcs.getState().late)) return openLateChoiceCard();\n"),
  };
  return out;
}

function main() {
  const selftest = process.argv.includes('--selftest');
  const files = loadFiles();
  const fixtures = selftest ? fixedFixtures(files) : {};
  const live = files.livePages;
  const liveLine = live
    ? `live Pages: ${live.url} @ ${live.sha} (checked ${live.checked}, run: ${live.run})`
    : 'live Pages: no record (docs/evidence/fun_audit/live_pages.json missing)';
  console.log(`F0 fun smoke${selftest ? ' [SELFTEST: fixed fixtures]' : ''} @ ${VIEW.w}x${VIEW.h}`);
  console.log(`local tree: web/ at 802f59b7 + docs;  ${liveLine}`);

  let failed = 0, passed = 0, unseen = 0;
  for (const c of CHECKS) {
    let r;
    try {
      const f = fixtures[c.id] || files;
      const opts = c.id === 'guide-home-target' && selftest ? { profileSiteId: 'turner-1205-white-house' } : {};
      r = c.run(f, opts);
    } catch (e) {
      if (e instanceof Lack) r = { ok: false, error: true, detail: 'ERROR (cannot see): ' + e.message };
      else r = { ok: false, error: true, detail: 'ERROR: ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join(' | ') : String(e)) };
    }
    const tag = r.ok ? (r.unseen ? 'PASS*' : 'PASS ') : (r.error ? 'ERROR' : 'FAIL ');
    if (!r.ok) failed++;
    else { passed++; if (r.unseen) unseen++; }
    console.log(`[${tag}] ${c.id} (finding ${c.finding}, ${c.kind}): ${r.detail}`);
  }
  console.log(`${CHECKS.length} checks: ${failed} failed, ${passed} passed${unseen ? ` (${unseen} passes marked * cannot see the bug)` : ''}`);
  if (selftest) {
    assert.strictEqual(failed, 0, 'selftest: every check must pass on fixed fixtures');
    console.log('selftest OK: all checks pass when the regressions are fixed');
    return 0;
  }
  return failed ? 1 : 0;
}

process.exitCode = main();

// F11: endings, epilogue, credits fit 390x844; the four failure states land on
// an ending card; the post-game flag persists and new game resets story only.
function checkF11EndingCardFit(files) {
  const m = files.f11 || '';
  const hud = files.survivalHud, html = files.html, game = files.game;
  if (!m) return { ok: false, detail: 'web/f11_endings.js missing' };
  if (!/\.sh-radio-card\.sh-radio-tall \{[^}]*max-height:\s*calc\(100vh - 170px - env\(safe-area-inset-top, 0px\)\)/.test(hud)) return { ok: false, detail: 'tall ending card cap missing (844 - 170)' };
  if (!/\.sh-radio-card\.sh-radio-tall \.sh-radio-body \{[^}]*white-space:\s*pre-line/.test(hud)) return { ok: false, detail: 'tall card body shows line breaks' };
  const b = hud.match(/\.sh-radio-card\.sh-radio-tall button \{[^}]*min-height:\s*(\d+)px/);
  if (!b || Number(b[1]) < 50) return { ok: false, detail: 'tall card buttons under 50 px: ' + (b ? b[1] : 'missing') };
  if (!html.includes('body.ending-open #rsw-touch') || !html.includes('body.ending-open #use-btn')) return { ok: false, detail: 'touch controls do not step aside for the ending card' };
  if (!html.includes('body.ending-open #rsw-weapon-strip') || !html.includes('body.ending-open #rsw-survival-hud .sh-needs')) return { ok: false, detail: 'weapon strip or needs bars overlap the tallest ending card' };
  if (!html.includes('body.ending-open #toast') || !html.includes('body.ending-open #raid-banner') || !html.includes('body.ending-open #rsw-survival-hud .sh-toast')) return { ok: false, detail: 'toast or raid banner can draw over the ending card' };
  if (!game.includes("r.event !== 'late-done'") || !/function clearToastsForEnding\(\)\{[\s\S]*?raidBannerEl\.style\.display='none'/.test(game) || !/function showEndingCard\(\)\{[\s\S]*?clearToastsForEnding\(\);/.test(game)) return { ok: false, detail: 'the late-done toast is not held back from the ending card' };
  if (!/function returnToLot\(\)\{[\s\S]*?placePlayerAt\(HOME_SITE\.x, HOME_SITE\.y\);/.test(game) || !/function placePlayerAt\(x, y\) \{[\s\S]*?snapChaseCamera\(\);/.test(game)) return { ok: false, detail: 'returnToLot does not land Eli at the 1205 lot (placePlayerAt HOME_SITE)' };
  for (const s of ["dismissLabel: 'What came next'", "dismissLabel: 'Credits'", "dismissLabel: 'Return to the lot'", "newGameLabel: 'New game — story only'"]) {
    if (!m.includes(s)) return { ok: false, detail: 'ending model missing ' + s };
  }
  if (!/function showEndingCard\(\)[\s\S]*?variant:'tall'/.test(game) || !/function showEpilogueCard\(\)[\s\S]*?variant:'tall'/.test(game) || !/function showCreditsCard\(\)[\s\S]*?variant:'tall'/.test(game)) return { ok: false, detail: 'ending / epilogue / credits cards do not use the tall radio card' };
  const cards = m.match(/const lines = \[[\s\S]*?\]\.slice\(0, 8\);/);
  if (!cards) return { ok: false, detail: 'ending line block missing' };
  return { ok: true, detail: 'ending/epilogue/credits tall card: cap 844-170, pre-line body, buttons ' + b[1] + ' px, What came next > Credits > Return to the lot' };
}
function checkF11EndingFromFailures() {
  const m = F11, f10 = F10;
  let l = f10.defaultChoiceLedger();
  l = f10.recordChoice(l, 'hide-sam', { day: 12 });
  l = f10.recordChoice(l, 'talk-sam', { day: 14 });
  l = f10.recordChoice(l, 'tell-families', { day: 16 });
  const ids = new Set();
  for (const kind of m.FAILURE_STATES) {
    const e = m.endingFromFailure(kind, l, { arc: { resolveChoice: 'confront', hideChoice: 'hide', samNameEarned: true }, wanted: 0, chits: 4, day: 19, contactsGone: {} });
    if (!e || !e.title || e.lines.length < 5 || e.lines.length > 8) return { ok: false, detail: kind + ': no valid ending card' };
    if (!e.failures.includes(kind)) return { ok: false, detail: kind + ': failure not recorded' };
    ids.add(e.title);
  }
  for (const c of m.ENDING_CHOICES) {
    const e = m.resolveEnding(m.endingInputs({}, { resolveChoice: c, hideChoice: 'hide' }, l, { wanted: 0, chits: 4, day: 19, contactsGone: {} }), l);
    if (!e.title || e.lines.length < 5 || e.lines.length > 8) return { ok: false, detail: c + ': ending card invalid' };
    if (e.whatYouDid.map((w) => w.id).join() !== l.entries.map((x) => x.id).join()) return { ok: false, detail: 'what-you-did list does not match the ledger' };
  }
  return { ok: true, detail: 'no chits, Nathan dead, council gone, Sam gone each land on an ending card; 4 resolve endings; what-you-did equals the ledger' };
}
function checkF11PostGamePersists(files) {
  const m = F11, f10 = F10;
  const game = files.game;
  if (!/let postGame = normalizePostGame\(survivalProfile\.flags && survivalProfile\.flags\.postGame\)/.test(game)) return { ok: false, detail: 'post-game flag is not loaded from the save' };
  if (!game.includes('survivalProfile.flags.postGame = normalizePostGame(postGame);')) return { ok: false, detail: 'post-game flag is not persisted' };
  if (!game.includes("if (r.event === 'late-done') showEndingCard();")) return { ok: false, detail: 'late-done does not open the ending card' };
  if (!/function returnToLot\(\)[\s\S]*?markReturnedToLot\(postGame\)/.test(game)) return { ok: false, detail: 'Return to the lot does not mark the post-game save' };
  if (!game.includes('shouldPlayLastCall(postGame)') || !game.includes('markLastCallPlayed(postGame)')) return { ok: false, detail: 'the last call is not played once' };
  const ng = game.match(/function newGameStory\(\)\{([\s\S]*?)\n\}/);
  if (!ng) return { ok: false, detail: 'newGameStory missing' };
  if (/base\.reset|storageState\s*=|inventory\s*=|clearProfile/.test(ng[1])) return { ok: false, detail: 'new game resets more than the story state' };
  const l = f10.recordChoice(f10.defaultChoiceLedger(), 'hide-sam', { day: 12 });
  let pg = m.beginPostGame(m.defaultPostGame(), m.resolveEnding(m.endingInputs({}, { resolveChoice: 'confront' }, l, { wanted: 0, day: 18, contactsGone: {} }), l), 18);
  if (!pg.active || !m.shouldPlayLastCall(pg)) return { ok: false, detail: 'post-game flag does not start active with the last call pending' };
  pg = m.markLastCallPlayed(pg);
  if (m.shouldPlayLastCall(pg)) return { ok: false, detail: 'the last call plays more than once' };
  pg = m.markReturnedToLot(pg);
  if (JSON.stringify(m.normalizePostGame(JSON.parse(JSON.stringify(pg)))) !== JSON.stringify(pg)) return { ok: false, detail: 'post-game flag does not survive a reload' };
  return { ok: true, detail: 'post-game flag saved + reloaded, last call once, Return to the lot marked, new game resets story only' };
}

// F13: phone UI overhaul at 390x844 and 360x780.
function checkF13ModalRule(files) {
  const f13 = files.f13 || '';
  if (!/export function phoneUiCss\(/.test(f13)) return { ok: false, detail: 'web/f13_phone_ui.js missing' };
  const css = F13.phoneUiCss();
  const must = ['#rsw-map-btn', '#rsw-kit-btn', '#build-btn', '#rsw-weapon-strip', '#rsw-survival-hud .sh-haul', '#toast', '.sh-teach', '#f12-help-btn', '#rsw-touch', '#use-btn', '#rsw-cycle', '#rsw-reload', '#noir-btn', '#gb-btn', '#pause-btn', '#rsw-survival-hud .sh-clock'];
  for (const sel of must) {
    if (!F13.MODAL_HIDE.includes(sel)) return { ok: false, detail: sel + ' is not in the modal hide list' };
    if (!css.includes('body.card-open ' + sel)) return { ok: false, detail: 'no body.card-open rule hides ' + sel };
  }
  if (!/body\.card-open #rsw-map-btn, body\.card-open #rsw-kit-btn/.test(css)) return { ok: false, detail: 'modal rule list malformed' };
  if (!/body\.survival-mode\.card-open #guide-hud\.guide-on[\s\S]*?display: none !important;/.test(css)) return { ok: false, detail: 'the card-open rule does not outrank the free-roam guide plate (guide plate would stay behind the ending card)' };
  if (!/body\.survival-mode\.card-open #rsw-survival-hud \.sh-objective\.sh-on/.test(css)) return { ok: false, detail: 'the card-open rule does not outrank the forced .sh-objective.sh-on display' };
  if (/body\.card-open #rsw-survival-hud \.sh-radio-card/.test(css) || /body\.card-open #npc-dialogue/.test(css)) return { ok: false, detail: 'modal rule hides the card itself' };
  if (!/function syncCardOpen\(\)[\s\S]*?classList\.toggle\('card-open', open\)/.test(files.game)) return { ok: false, detail: 'game.js does not keep body.card-open in sync' };
  if (!/function tickF12Teach\(dt\) \{\n  syncCardOpen\(\);/.test(files.game)) return { ok: false, detail: 'card-open is not refreshed each tick' };
  if (!files.html.includes('id="pause-radio-btn"')) return { ok: false, detail: 'no Radio button in Pause (index.html)' };
  if (!/getElementById\('pause-radio-btn'\)[\s\S]*?openStoryPanel/.test(files.game)) return { ok: false, detail: 'Pause Radio button is not wired to the radio/letter sheet' };
  return { ok: true, detail: 'one modal rule: body.card-open hides rail, strip, haul, toast, teach, help and touch; card never hides itself; Radio lives in Pause' };
}
function checkF13CardLayout(files) {
  const css = F13.phoneUiCss();
  if (F13.CARD_MAX_ACTIONS !== 3) return { ok: false, detail: 'CARD_MAX_ACTIONS is not 3' };
  if (!/body\.survival-mode #npc-dialogue \{[\s\S]*?flex-direction: column;[\s\S]*?overflow: hidden;/.test(css)) return { ok: false, detail: '#npc-dialogue is not a flex column with hidden overflow' };
  if (!/#npc-dialogue \.dlg-body \{ flex: 0 1 auto; min-height: 0; overflow-y: auto;/.test(css)) return { ok: false, detail: 'card body is not the scrolling region' };
  if (!/#npc-dialogue \.dlg-actions \{ flex: 0 0 auto; display: grid;/.test(css)) return { ok: false, detail: 'card actions are not pinned in a grid footer' };
  if (!/#npc-dialogue\.dlg-many \.dlg-actions \{ grid-template-columns: 1fr 1fr; \}/.test(css)) return { ok: false, detail: 'extra choices do not share one compact row' };
  if (!/#npc-dialogue\.dlg-many \.dlg-actions button:nth-child\(-n\+3\) \{ grid-column: 1 \/ -1; \}/.test(css)) return { ok: false, detail: 'the first three actions are not the full-width primaries' };
  if (!/#npc-dialogue \.dlg-actions button \{[^}]*min-height: 50px; font-size: 18px;/.test(css)) return { ok: false, detail: 'card buttons under 50 px / 18 px' };
  if (!files.html.includes('#npc-dialogue button { min-height: 50px; font-size: 18px; }')) return { ok: false, detail: 'phone #npc-dialogue button rule changed' };
  const plan3 = F13.cardPlan(['H2', 'P', 'BUTTON', 'BUTTON', 'BUTTON']);
  const plan5 = F13.cardPlan(['H2', 'P', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON', 'BUTTON']);
  if (plan3.many || plan3.primary !== 3 || plan3.extra !== 0) return { ok: false, detail: 'a 3-choice card is not 3 primaries' };
  if (!plan5.many || plan5.primary !== 3 || plan5.extra !== 2) return { ok: false, detail: 'a 5-choice card is not 3 primaries + 2 extra' };
  if (!/function f13ArrangeCard\(box\)[\s\S]*?dataset\.actions = String\(actions\.children\.length\)[\s\S]*?classList\.toggle\('dlg-many', actions\.children\.length > 3\)/.test(files.game)) return { ok: false, detail: 'f13ArrangeCard does not wrap the card' };
  if (!/new MutationObserver\(run\)[\s\S]*?observe\(box, \{ childList: true \}\)/.test(files.game)) return { ok: false, detail: 'the card arranger is not wired to #npc-dialogue' };
  const mH = css.match(/max-height: calc\(100dvh - (\d+)px/);
  if (!mH || 844 - Number(mH[1]) < 480) return { ok: false, detail: 'phone card max-height is under 480 px' };
  return { ok: true, detail: `card = title + scrolling .dlg-body + pinned .dlg-actions; 3 primary actions max, extra choices in one 2-up row; buttons 50 px; phone cap ${844 - Number(mH[1])} px` };
}
function checkF13TypeScale(files) {
  const css = F13.phoneUiCss();
  if (F13.TYPE_SCALE.dialogue !== 18 || F13.TYPE_SCALE.body !== 15 || F13.TYPE_SCALE.label !== 12) return { ok: false, detail: 'type scale constants are not 18/15/12' };
  const want = [
    [/body\.survival-mode #npc-dialogue h2 \{ font-size: 18px;/, 'dialogue title 18 px'],
    [/body\.survival-mode #npc-dialogue p \{ font-size: 18px;/, 'dialogue body 18 px'],
    [/body\.survival-mode #guide-text \{ font-size: 15px !important;/, 'guide plate text 15 px'],
    [/\.sh-objective \{\n  font-size: 15px !important;/, 'objective plate 15 px'],
    [/\.sh-objective \.sh-step \{ font-size: 12px !important;/, 'step label 12 px'],
    [/\.sh-week-k \{ font-size: 12px !important;/, 'week label 12 px'],
    [/\.sh-goal, body\.survival-mode #rsw-survival-hud \.sh-raid \{\n  font-size: 15px !important;/, 'goal / raid line 15 px'],
  ];
  for (const [re, what] of want) if (!re.test(css)) return { ok: false, detail: 'missing: ' + what };
  if (!/-webkit-line-clamp: unset !important; overflow: visible !important;/.test(css)) return { ok: false, detail: 'objective plate still clamps/truncates' };
  if (!/white-space: normal !important; overflow: visible !important; text-overflow: clip !important;/.test(css)) return { ok: false, detail: 'guide plate still ellipsises' };
  if (!files.survivalHud.includes('-webkit-line-clamp: 2; overflow: hidden;')) return { ok: false, detail: 'base objective clamp rule missing from survival_hud.js' };
  return { ok: true, detail: 'type scale: dialogue 18, body 15+, labels 12+; objective plate wraps with no clamp and the guide plate has no ellipsis' };
}
function checkF13TopBand(files) {
  const css = F13.phoneUiCss();
  if (!/\.sh-week \{\n    top: calc\(154px \+ env\(safe-area-inset-top, 0px\)\) !important;/.test(css)) return { ok: false, detail: 'week chip is not budgeted at top 154' };
  if (!/\.sh-goal, body\.survival-mode #rsw-survival-hud \.sh-raid \{\n    top: calc\(204px \+ env\(safe-area-inset-top, 0px\)\) !important;/.test(css)) return { ok: false, detail: 'goal/raid lines are not budgeted at top 204' };
  const sizes = [[390, 844], [360, 780]];
  for (const [w, h] of sizes) {
    for (const inset of [{ top: 0, right: 0, bottom: 0, left: 0 }, F13.SAFE_INSET]) {
      const a = F13.topBandAudit({ w, h, inset });
      if (!a.ok) return { ok: false, detail: `top band at ${w}x${h} inset ${inset.top}: overlaps ${JSON.stringify(a.overlaps)} unsafe ${a.unsafe.join(',')} radio bottom ${a.radioCard.bottom} vs stick ${a.radioCard.stickTop}` };
    }
  }
  return { ok: true, detail: 'top band (haul, pause, plate, clock, week, goal) has no overlap and stays in the safe area at 390x844 and 360x780, with and without the 44 px notch inset; radio card clears the stick' };
}
function checkF13OrbBudget(files) {
  const css = F13.phoneUiCss();
  if (F13.ORBS_VISIBLE.length !== 5) return { ok: false, detail: 'survival orb budget is not 5' };
  for (const id of ['swing', 'radio', 'cycle', 'reload', 'ollie', 'walk']) if (!F13.ORBS_HIDDEN.some((o) => o.id === id)) return { ok: false, detail: 'orb ' + id + ' is not stepped down' };
  if (!/body\.rsw-touch\.survival-mode #rsw-swing,\n  body\.rsw-touch\.survival-mode #rsw-radio,\n  body\.rsw-touch\.survival-mode #rsw-ollie,\n  body\.rsw-touch\.survival-mode #rsw-walk \{ display: none !important; \}/.test(css)) return { ok: false, detail: 'Swing/Radio/Ollie/Walk orbs are not hidden in survival' };
  const strip = css.match(/body\.rsw-touch\.survival-mode #rsw-cycle,\n  body\.rsw-touch\.survival-mode #rsw-reload \{([^}]*)\}/);
  if (!strip || !/bottom: calc\(168px \+ env\(safe-area-inset-bottom, 0px\)\) !important;/.test(strip[1])) return { ok: false, detail: 'Cycle and Reload are not moved onto the weapon-strip row' };
  if (/display: none/.test(strip[1])) return { ok: false, detail: 'Cycle/Reload are hidden instead of moved to the strip' };
  const reloadRule = (files.touchHud.match(/body\.rsw-touch\.survival-mode #rsw-reload \{[^}]*\}/) || [''])[0];
  if (!reloadRule || /display:\s*none/.test(reloadRule)) return { ok: false, detail: 'touch_hud reload rule hides reload or is missing' };
  for (const [w, h] of [[390, 844], [360, 780]]) {
    for (const leftHanded of [false, true]) {
      for (const inset of [{ top: 0, right: 0, bottom: 0, left: 0 }, F13.SAFE_INSET]) {
        const r = F13.controlAudit({ w, h, leftHanded, inset });
        if (!r.ok) return { ok: false, detail: `${w}x${h} ${leftHanded ? 'left-handed' : 'default'} inset ${inset.top}: overlaps ${JSON.stringify(r.overlaps)} outside ${r.outside.join(',')}` };
      }
    }
  }
  return { ok: true, detail: 'survival shows 5 orbs (stick, Go, Use/Swing, Sneak, Dodge); Cycle + Reload moved to the weapon-strip row; Radio in Pause; control rects clear in both thumb layouts at 390x844 and 360x780' };
}
// Bounding-box overlap check: every top-band box, touch control, strip button and
// side button at both phone sizes is audited; any intersecting pair fails the
// build. A synthetic overlap must be caught (so the audit cannot pass silently).
function checkF13NoOverlap(files) {
  const css = F13.phoneUiCss();
  for (const [w, h] of [[390, 844], [360, 780]]) {
    const inset = F13.SAFE_INSET;
    const band = F13.topBandLayout({ w, h, inset });
    for (const leftHanded of [false, true]) {
      const rects = [band.haul, band.pause, band.plate, band.clock, band.phase, band.week, band.goal, ...F13.controlLayout({ w, h, leftHanded, inset })];
      const res = F13.layoutAudit(rects);
      if (!res.ok) return { ok: false, detail: `${w}x${h} ${leftHanded ? 'left-handed' : 'default'}: ${JSON.stringify(res.overlaps)}` };
      for (const r of rects) if (!F13.insideSafe(r, w, h, inset)) return { ok: false, detail: `${w}x${h}: ${r.id} leaves the safe area` };
    }
  }
  const bad = F13.layoutAudit([{ id: 'a', x0: 0, y0: 0, x1: 60, y1: 60 }, { id: 'b', x0: 40, y0: 40, x1: 100, y1: 100 }]);
  if (bad.ok || bad.overlaps.length !== 1) return { ok: false, detail: 'the overlap audit does not catch a real overlap' };
  const touch = F13.layoutAudit([{ id: 'a', x0: 0, y0: 0, x1: 60, y1: 60 }, { id: 'b', x0: 60, y0: 0, x1: 120, y1: 60 }]);
  if (!touch.ok) return { ok: false, detail: 'touching edges counted as an overlap' };
  if (!/window\.__rsw\.layoutAudit = \(\) => f13LayoutAuditNow\(\);/.test(files.game)) return { ok: false, detail: 'no live layoutAudit probe hook' };
  // F13 fix: the Claim pill sits in the corner opposite the stick on portrait phones.
  if (!/body #bb-action \{ left: auto !important; right: calc\(8px \+ env\(safe-area-inset-right, 0px\)\) !important; transform: none !important; max-width: 196px !important; \}/.test(css)) return { ok: false, detail: 'Claim pill is not moved to the corner opposite the stick with its own column width' };
  if (!/body\.opt-left #bb-action \{ right: auto !important; left: calc\(8px \+ env\(safe-area-inset-left, 0px\)\) !important; \}/.test(css)) return { ok: false, detail: 'left-handed Claim pill does not mirror' };
  for (const [w, h] of [[390, 844], [360, 780]]) {
    for (const leftHanded of [false, true]) {
      const pillW = 196, pillH = 74, edge = 8;
      const pill = leftHanded
        ? F13.rect(edge, h - 252 - pillH, edge + pillW, h - 252, 'claim-pill')
        : F13.rect(w - edge - pillW, h - 252 - pillH, w - edge, h - 252, 'claim-pill');
      const ctl = F13.controlLayout({ w, h, leftHanded, inset: { top: 0, right: 0, bottom: 0, left: 0 } });
      const res = F13.layoutAudit([pill, ...ctl]);
      if (!res.ok) return { ok: false, detail: `claim pill overlaps at ${w}x${h} ${leftHanded ? 'left-handed' : 'default'}: ${JSON.stringify(res.overlaps)}` };
    }
  }
  // F13 fix: occlusion-aware audit. A target behind a higher layer is skipped;
  // two targets in the same layer that overlap still stay in and fail.
  const tgtA = F13.rect(0, 0, 60, 60, 'a'), tgtB = F13.rect(40, 40, 100, 100, 'b'), tgtC = F13.rect(10, 10, 50, 50, 'c');
  const underSheet = F13.reachableTargets([tgtA, tgtB], { a: { target: false, interactive: false, layer: Infinity }, b: { target: true } }, { a: 10, b: 10 });
  if (underSheet.length !== 1 || underSheet[0].id !== 'b') return { ok: false, detail: 'a target under a sheet layer is not skipped' };
  const overModal = F13.reachableTargets([tgtA, tgtB], { a: { target: true }, b: { target: false, interactive: true, layer: 65 } }, { a: 14, b: 14 });
  if (overModal.length !== 1 || overModal[0].id !== 'a') return { ok: false, detail: 'a target behind a higher z layer is not skipped' };
  const sameLayer = F13.reachableTargets([tgtC, tgtB], { c: { target: false, interactive: true, layer: 14 }, b: { target: false, interactive: true, layer: 14 } }, { c: 14, b: 14 });
  if (sameLayer.length !== 2 || F13.layoutAudit(sameLayer).ok) return { ok: false, detail: 'two overlapping same-layer buttons are not both kept (overlap would hide)' };
  const lowerCover = F13.reachableTargets([tgtC, tgtB], { c: { target: false, interactive: true, layer: 7 }, b: { target: true } }, { c: 14, b: 14 });
  if (lowerCover.length !== 2) return { ok: false, detail: 'a lower-z hit must not excuse an overlap on a higher-z target' };
  if (!/function f13LayoutAuditNow\(\)[\s\S]*?document\.elementFromPoint\(cx, cy\)[\s\S]*?f13ReachableTargets\(/.test(files.game)) return { ok: false, detail: 'live audit is not occlusion-aware (no elementFromPoint + reachableTargets)' };
  return { ok: true, detail: 'bounding-box audit: no two interactive rects overlap at 390x844 or 360x780 in either thumb layout; audit catches a synthetic 20x20 overlap, ignores touching edges, skips targets behind a higher layer, and still fails two same-layer buttons on top of each other; claim pill clears the stick in both layouts; live [__rsw.layoutAudit()] hook present' };
}
function checkF13MapKit(files) {
  const rm = files.riskMapUi || '', fk = files.fieldKit || '';
  if (!/\.rm-overlay\{position:fixed;inset:0;z-index:65;/.test(rm)) return { ok: false, detail: 'risk map is not a full-screen sheet above the side rail' };
  if (!/\.fk-overlay\{position:fixed;inset:0;z-index:72;/.test(fk)) return { ok: false, detail: 'field kit is not a full-screen sheet above the side rail' };
  if (!/\.rm-panel\{width:min\(100vw,430px\);max-height:88vh;max-height:88dvh;/.test(rm)) return { ok: false, detail: 'risk map panel budget changed' };
  if (!/\.fk-panel\{width:min\(100vw,430px\);max-height:90vh;max-height:90dvh;/.test(fk)) return { ok: false, detail: 'field kit panel budget changed' };
  if (!/@media \(max-width:480px\)\{\.rm-panel\{width:100vw;/.test(rm) || !/@media \(max-width:480px\)\{\.fk-panel\{width:100vw;/.test(fk)) return { ok: false, detail: 'map/kit do not fill the phone width as one sheet' };
  const rmClose = rm.match(/\.rm-close\{min-width:(\d+)px;min-height:(\d+)px;/), fkClose = fk.match(/\.fk-close\{min-width:(\d+)px;min-height:(\d+)px;/);
  if (!rmClose || Number(rmClose[1]) < 44 || Number(rmClose[2]) < 44 || !fkClose || Number(fkClose[1]) < 48) return { ok: false, detail: 'map/kit close targets under 44 px' };
  if (!/\.rm-poi\{width:100%;min-height:(\d+)px;/.test(rm) || Number(rm.match(/\.rm-poi\{width:100%;min-height:(\d+)px;/)[1]) < 44) return { ok: false, detail: 'risk map rows under 44 px' };
  return { ok: true, detail: 'Map (z65) and Kit (z72) are one bottom sheet each (100vw on phones, 88/90dvh, 48 px close), above the minimap (z4) and the side rail (z14)' };
}

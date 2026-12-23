// F16: release polish — save migration audit, contrast numbers, accessibility
// CSS (text size reach, reduced-motion flash kill), full reset helper, and the
// fun-gate questions. Pure data + helpers; no DOM (node tests import this file).

import { SAVE_KEY, SAVE_BAK_KEY, SAVE_BROKEN_KEY, SAVE_NEWER_KEY } from './ids.js';
import { normalizeStoryState, defaultStoryState } from './story_state.js';
import { defaultMidLateState, normalizeMidLateState } from './mid_late_arcs.js';
import { migrateChoiceLedger } from './f10_choices.js';
import { normalizePostGame } from './f11_endings.js';
import { normalizeF15State } from './f15_pacing.js';
import { GUIDE_STORAGE_KEY, GUIDE_STATE_VERSION, GUIDE_TAUGHT_IDS, sanitizeGuideState } from './guided_start.js';
import { OPTIONS_KEY, sanitizeOptions, OPTION_DEFAULTS } from './f12_tutorial.js';

export const F16_VERSION = 1;

export { SAVE_BROKEN_KEY, SAVE_NEWER_KEY };

// Public plain messages for a save that did not load. game.js shows them as
// HUD toasts at Survival start (profileLoadErrors).
export const LOAD_MESSAGES = Object.freeze({
  'save-corrupt': 'Save could not be read — a copy was kept and a fresh run started.',
  'save-future': 'Save is from a newer version — a copy was kept and a fresh run started.',
  'save-older': 'Save is from an older format — a copy was kept and a fresh run started.',
  'save-restored': 'Main save was damaged; restored the last good backup.',
  'save-future-backup': 'Save is from a newer version — a copy was kept and the last good backup was restored.',
});

// ------------------------------------------------------------ reset keys ---
// Full reset clears the save, its copies, the guide and the options. World
// data files are never touched. Settings go back to defaults.
export const RESET_KEYS = Object.freeze([
  SAVE_KEY, SAVE_BAK_KEY, SAVE_BROKEN_KEY, SAVE_NEWER_KEY, GUIDE_STORAGE_KEY, OPTIONS_KEY, 'rsw.rider',
]);

export const RESET_ROWS = Object.freeze([
  Object.freeze({
    id: 'story', label: 'Reset story only', button: '#f16-reset-story', hook: 'newGameStory',
    keeps: 'base, inventory, storage, settings, guide, blueprints, starter car', resets: 'story, arc, wanted, choice ledger, post-game flag, F15 finds',
  }),
  Object.freeze({
    id: 'all', label: 'Full reset', button: '#f16-reset-all', hook: 'fullResetAll',
    keeps: 'nothing (world data files are never touched)', resets: 'save, backup, save copies, guide, options, rider choice',
  }),
]);

// Remove every survival key from a storage-like object. Returns the keys that
// really existed. Pure: a test passes a fake storage.
export function fullResetStorage(storage) {
  const removed = [];
  if (!storage || typeof storage.getItem !== 'function' || typeof storage.removeItem !== 'function') return removed;
  for (const key of RESET_KEYS) {
    try {
      if (storage.getItem(key) !== null) { storage.removeItem(key); removed.push(key); }
    } catch (e) { /* private mode */ }
  }
  return removed;
}

// ------------------------------------------------------- migration audit ---
// One row per flag added from F3 (slices 1-5) to F15. `where` names the save
// slot; `oldDefault` is the value an old save (made before the flag existed)
// must land on; `test` is the check name in tests/js/f16_polish_test.mjs.
const STORY_APPEARED = Object.freeze({
  v: 'F3 (slice 1)', letterRead: 'F3 (slice 1)', arrivalSeen: 'F3 (slice 2)',
  toldNathan: 'F3 (slice 1)', nathanContact: 'F3 (slice 1)', samTrust: 'F3 (slice 1)',
  wanted: 'F3 (slice 1)', early: 'F3 (slice 1)', helpDay: 'F3 (slice 2)', hunterDeadline: 'F3 (slice 2)',
  hallowWatched: 'F3 (slice 2)', trustNathan: 'F3 (slice 2)', trustDella: 'F3 (slice 2)',
  trustCouncil: 'F3 (slice 2)', trustHunter: 'F3 (slice 2)', dellaJob: 'F3 (slice 2)',
  nathanReaction: 'F3 (slice 2)', hunterAsk: 'F3 (slice 3)', councilPledge: 'F3 (slice 3)',
  hunterHits: 'F3 (slice 3)', hunterOutcome: 'F3 (slice 3)', hunterLostDay: 'F3 (slice 3)',
  fallbackLead: 'F3 (slice 3)', fallbackNoteDay: 'F3 (slice 3)', fallbackNoteRead: 'F3 (slice 3)',
  weekExpired: 'F3 (slice 3)', weekExpiredDay: 'F3 (slice 3)', hallowWatcherSeen: 'F3 (slice 3)',
  letterHanded: 'F3 (slice 3)', sabotageNoteRead: 'F3 (slice 3)', powerRestored: 'F3 (slice 3)',
  missionsDone: 'F3 (slice 3, F2 framework)', ledger: 'F3 (slice 3, F2 framework)', rewardLog: 'F3 (slice 3, F2 framework)',
  side: 'F10',
});

const MIDLATE_APPEARED = Object.freeze({
  v: 'F9 (save migration)', mid: 'F8 (slice 5), re-ordered F9', late: 'F8 (slice 5)',
  samTrust: 'F9', samPath: 'F9', hideChoice: 'F9', defenseChoice: 'F9', shepherdEscalation: 'F9',
  kinshipKnown: 'F9', prisonSecret: 'F9', hideDay: 'F9', searchDay: 'F9', samProbes: 'F9',
  yardPieces: 'F9', yardJobs: 'F9', samTaken: 'F9', samNameEarned: 'F9', brandChoice: 'F9',
  searchOutcome: 'F9', tollPath: 'F8 (slice 5)', pikeStance: 'F8 (slice 5)', resolveChoice: 'F8 (slice 5)',
  tollPaid: 'F8 (slice 5)', brandSeen: 'F5/F9', ledgerFound: 'F8 (slice 5)', ledgerRead: 'F8 (slice 5)',
  nathanChoice: 'F8 (slice 5)', toldNathanRuth: 'F8 (slice 5)', sealsSeen: 'F8 (slice 5)',
  samAlive: 'F9', mainDone: 'F8 (slice 5)', fallbacks: 'F9',
});

function shortValue(v) {
  const s = JSON.stringify(v);
  return s && s.length > 48 ? s.slice(0, 45) + '...' : s;
}

function buildMigrationRows() {
  const rows = [];
  const storyDef = defaultStoryState();
  for (const k of Object.keys(storyDef)) {
    rows.push({
      flag: 'story.' + k, where: 'flags.story', appeared: STORY_APPEARED[k] || 'F3',
      oldDefault: shortValue(storyDef[k]), test: 'f16-mig-story-' + k,
    });
  }
  const midDef = defaultMidLateState();
  for (const k of Object.keys(midDef)) {
    rows.push({
      flag: 'midLate.' + k, where: 'flags.midLate', appeared: MIDLATE_APPEARED[k] || 'F8 (slice 5)',
      oldDefault: shortValue(midDef[k]), test: 'f16-mig-midLate-' + k,
    });
  }
  const top = [
    ['reputation.wanted', 'flags.reputation', 'F4', '0', 'f16-mig-reputation-wanted'],
    ['reputation.standing', 'flags.reputation', 'F4', '50 each', 'f16-mig-reputation-standing'],
    ['blueprints.learned', 'flags.blueprints', 'F5/F6', '[]', 'f16-mig-blueprints-learned'],
    ['blueprints.taken', 'flags.blueprints', 'F5/F6', '[]', 'f16-mig-blueprints-taken'],
    ['baseHouse', 'flags.baseHouse', 'F6', 'null (no house)', 'f16-mig-baseHouse'],
    ['buildFeel', 'flags.buildFeel', 'F6', 'null (first hint unseen)', 'f16-mig-buildFeel'],
    ['lockpicks', 'flags.lockpicks', 'F3 (slice 2)', '0', 'f16-mig-lockpicks'],
    ['starterCar', 'flags.starterCar', 'F3 (slice 1)', 'default home pose, locked', 'f16-mig-starterCar'],
    ['comfortBuffDay', 'flags.comfortBuffDay', 'F4', '0', 'f16-mig-comfortBuffDay'],
    ['comfort', 'flags.comfort', 'F4', 'null (no buff)', 'f16-mig-comfort'],
    ['choiceLedger', 'flags.choiceLedger', 'F10', 'empty; rebuilt from arc fields, then kept', 'f16-mig-choiceLedger'],
    ['postGame', 'flags.postGame', 'F11', 'inactive', 'f16-mig-postGame'],
    ['f15.found', 'flags.f15', 'F15', '[]', 'f16-mig-f15-found'],
    ['f15.weapons', 'flags.f15', 'F15', '[]', 'f16-mig-f15-weapons'],
    ['guide.v', 'rsw.guide.v1', 'F12', String(GUIDE_STATE_VERSION) + ' (old v<4 keeps its step, taught = true)', 'f16-mig-guide-v'],
    ['guide.step', 'rsw.guide.v1', 'F12', 'kept from the old save', 'f16-mig-guide-step'],
    ['guide.taught.' + GUIDE_TAUGHT_IDS.join('|'), 'rsw.guide.v1', 'F12', 'true for an old save (no re-teach)', 'f16-mig-guide-taught'],
    ['guide.owns', 'rsw.guide.v1', 'F12', 'false', 'f16-mig-guide-owns'],
    ['guide.armedDay', 'rsw.guide.v1', 'F12', 'null', 'f16-mig-guide-armedDay'],
    ['guide.homeSiteId', 'rsw.guide.v1', 'F12', 'null', 'f16-mig-guide-homeSiteId'],
    ['options.v', 'rsw.options.v1', 'F12', String(OPTION_DEFAULTS.v), 'f16-mig-options-v'],
    ['options.leftHanded', 'rsw.options.v1', 'F12', 'false', 'f16-mig-options-left-handed'],
    ['options.stickSize', 'rsw.options.v1', 'F12', 'normal', 'f16-mig-options-stick-size'],
    ['options.haptics', 'rsw.options.v1', 'F12', 'true', 'f16-mig-options-haptics'],
    ['options.reducedMotion', 'rsw.options.v1', 'F12', 'false', 'f16-mig-options-reduced-motion'],
    ['options.textSize', 'rsw.options.v1', 'F12', 'normal', 'f16-mig-options-text-size'],
  ];
  for (const [flag, where, appeared, oldDefault, test] of top) rows.push({ flag, where, appeared, oldDefault, test });
  return rows;
}

export const MIGRATION_ROWS = Object.freeze(buildMigrationRows().map((r) => Object.freeze(r)));

// The same normalize chain game.js runs at load, for tests. Pass the flags
// object of an old save; get back the normalized story, arc, ledger, post-game
// and F15 state. Other flags pass through untouched.
export function normalizeAllFlags(flags) {
  const f = flags && typeof flags === 'object' ? flags : {};
  const story = normalizeStoryState(f.story);
  const midLate = normalizeMidLateState(f.midLate);
  const choiceLedger = migrateChoiceLedger(f.choiceLedger, story, midLate, 1);
  const postGame = normalizePostGame(f.postGame);
  const f15 = normalizeF15State(f.f15);
  return { ...f, story, midLate, choiceLedger, postGame, f15 };
}

// Normalize the guide slot (rsw.guide.v1) and the options slot (rsw.options.v1).
export function normalizeGuideSlot(raw) {
  return sanitizeGuideState(raw);
}
export function normalizeOptionsSlot(raw) {
  return sanitizeOptions(raw);
}

// ------------------------------------------------------------- contrast ---
// WCAG relative luminance and contrast ratio for CSS colours.
export function parseColor(value) {
  if (Array.isArray(value)) return value.slice(0, 3).map((n) => Math.max(0, Math.min(255, Number(n) || 0)));
  const s = String(value || '').trim();
  const m = s.match(/^rgba?\(([^)]+)\)$/i);
  if (m) {
    const p = m[1].split(',').map((x) => Number(x.trim()));
    return [p[0] || 0, p[1] || 0, p[2] || 0];
  }
  let h = s.replace('#', '');
  if (h.length === 3) h = h.split('').map((c) => c + c).join('');
  if (!/^[0-9a-fA-F]{6}$/.test(h)) return [0, 0, 0];
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16));
}
export function parseAlpha(value) {
  const m = String(value || '').match(/^rgba\(([^)]+)\)$/i);
  if (!m) return 1;
  const p = m[1].split(',').map((x) => Number(x.trim()));
  return p.length > 3 && Number.isFinite(p[3]) ? p[3] : 1;
}
// Composite a translucent background over `over` (worst case: white scene).
export function compositeOver(value, over = '#ffffff') {
  const a = parseAlpha(value);
  const fg = parseColor(value);
  const bg = parseColor(over);
  return [0, 1, 2].map((i) => Math.round(fg[i] * a + bg[i] * (1 - a)));
}
export function relativeLuminance(rgb) {
  const s = rgb.map((v) => {
    const c = Math.max(0, Math.min(255, Number(v) || 0)) / 255;
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * s[0] + 0.7152 * s[1] + 0.0722 * s[2];
}
export function contrastRatio(a, b) {
  const bg = Array.isArray(b) ? b : parseColor(b);
  const fg = Array.isArray(a) ? a : parseColor(a);
  const l1 = relativeLuminance(fg), l2 = relativeLuminance(bg);
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

// Every paper plate and card pair. `over` = the backdrop a translucent card
// sits on; worst case is a white scene (#ffffff). `min` is the WCAG AA floor
// for the pair's text size: 4.5 normal, 3.0 large.
// `css` lists the literal colour fragments that must exist in `file`, so this
// table cannot drift from the real styles.
export const CONTRAST_PAIRS = Object.freeze([
  // Dialogue card (dark card, talk cards).
  { id: 'dialogue-text', label: 'Dialogue card text / card', fg: '#f2ead8', bg: 'rgba(10,12,16,.94)', over: '#ffffff', large: false, min: 4.5, file: 'index.html', css: ['#f2ead8', 'rgba(10,12,16,.94)'] },
  { id: 'dialogue-button', label: 'Dialogue button text / button', fg: '#f2ead8', bg: '#1c222b', large: false, min: 4.5, file: 'index.html', css: ['background:#1c222b; color:#f2ead8'] },
  // Options panel.
  { id: 'options-text', label: 'Options text / panel', fg: '#f2ead8', bg: 'rgba(16,20,24,.97)', over: '#ffffff', large: false, min: 4.5, file: 'web/f12_tutorial.js', css: ['#f2ead8', 'rgba(16,20,24,.97)'] },
  { id: 'options-heading', label: 'Options heading / panel', fg: '#ffe9bd', bg: 'rgba(16,20,24,.97)', over: '#ffffff', large: true, min: 3.0, file: 'web/f12_tutorial.js', css: ['#ffe9bd', 'rgba(16,20,24,.97)'] },
  { id: 'options-button', label: 'Options button text / button', fg: '#f2ead8', bg: '#1c222b', large: false, min: 4.5, file: 'web/f12_tutorial.js', css: ['background:#1c222b;color:#f2ead8'] },
  { id: 'options-pressed', label: 'Options pressed button text / button', fg: '#ffe9bd', bg: '#3a2f1c', large: false, min: 4.5, file: 'web/f12_tutorial.js', css: ['background:#3a2f1c;border-color:#ffbe46;color:#ffe9bd'] },
  // Guide plate.
  { id: 'guide-text', label: 'Guide plate text / plate', fg: '#fff7e6', bg: 'rgba(12,16,20,.82)', over: '#ffffff', large: false, min: 4.5, file: 'web/guided_start.js', css: ['#fff7e6', 'rgba(12,16,20,.82)'] },
  { id: 'guide-meta', label: 'Guide plate meta / plate', fg: '#ffd88a', bg: 'rgba(12,16,20,.82)', over: '#ffffff', large: false, min: 4.5, file: 'web/guided_start.js', css: ['#ffd88a', 'rgba(12,16,20,.82)'] },
  // HUD (non-survival defaults; survival overrides use the paper pairs below).
  { id: 'hud-goal', label: 'HUD objective plate text / plate', fg: '#fff4dc', bg: 'rgba(12,16,20,.76)', over: '#ffffff', large: false, min: 4.5, file: 'web/survival_hud.js', css: ['#fff4dc', 'rgba(12, 16, 20, .76)'] },
  { id: 'hud-raid', label: 'HUD raid line text / plate', fg: '#ffd7c2', bg: 'rgba(64,12,8,.72)', over: '#ffffff', large: false, min: 4.5, file: 'web/survival_hud.js', css: ['#ffd7c2', 'rgba(64, 12, 8, .72)'] },
  { id: 'survival-raid', label: 'Survival raid plate text / plate', fg: '#ffe9d2', bg: '#6e2a16', large: true, min: 3.0, file: 'index.html', css: ['#ffe9d2', '#6e2a16'] },
  // Paper plates: objective, week chip, prompt, toast (gradient #f8f0da -> #e7d8b4; worst = #e7d8b4).
  { id: 'plate-ink', label: 'Plate ink / paper (week chip, prompt, toast)', fg: '#2e2419', bg: '#e7d8b4', large: false, min: 4.5, file: 'index.html', css: ['color:var(--ink2)', '#e7d8b4', '--ink2:#2e2419'] },
  { id: 'week-label', label: 'Week chip label (rust) / paper', fg: '#8c3a22', bg: '#e7d8b4', large: false, min: 4.5, file: 'index.html', css: ['sh-week-k{color:#8c3a22}'] },
  // Radio / paper cards.
  { id: 'radio-label', label: 'Radio card label (rust) / paper', fg: '#8c3a22', bg: '#e7d8b4', large: false, min: 4.5, file: 'web/survival_hud.js', css: ['color: #8c3a22', '#e7d8b4'] },
  { id: 'radio-body', label: 'Radio card body / paper', fg: '#2b2118', bg: '#e7d8b4', large: false, min: 4.5, file: 'web/survival_hud.js', css: ['#2b2118', '#e7d8b4'] },
  { id: 'radio-actions', label: 'Radio card button / action row', fg: '#2b2118', bg: '#efe2c2', large: false, min: 4.5, file: 'web/survival_hud.js', css: ['#efe2c2', '#2b2118'] },
  { id: 'paper-button', label: 'Paper card button text / button', fg: '#2b2118', bg: '#f4ead3', large: false, min: 4.5, file: 'web/survival_hud.js', css: ['background: #f4ead3; color: #2b2118'] },
  { id: 'paper-primary', label: 'Paper card primary button text / button', fg: '#241a0c', bg: '#ffb13b', large: false, min: 4.5, file: 'web/survival_hud.js', css: ['#241a0c', '#ffb13b'] },
  // Journal (paper sheet, gradient #EDE3CC -> #E3D5B8; worst = #E3D5B8).
  { id: 'journal-body', label: 'Journal body text / paper', fg: '#2e2b26', bg: '#e3d5b8', large: false, min: 4.5, file: 'web/journal_ui.js', css: ['#2E2B26', '#E3D5B8'] },
  { id: 'journal-kicker', label: 'Journal kicker (rust) / paper', fg: '#8c4630', bg: '#e3d5b8', large: false, min: 4.5, file: 'web/journal_ui.js', css: ['color: #8C4630;', '#E3D5B8'] },
  { id: 'journal-day', label: 'Journal day (sage) / paper', fg: '#4f5e45', bg: '#e3d5b8', large: false, min: 4.5, file: 'web/journal_ui.js', css: ['#4F5E45', '#E3D5B8'] },
  { id: 'journal-reward', label: 'Journal reward line (rust) / paper', fg: '#8c4630', bg: '#e3d5b8', large: false, min: 4.5, file: 'web/journal_ui.js', css: ['#8C4630', '#E3D5B8'] },
  { id: 'journal-signal', label: 'Journal italic signal line / paper', fg: 'rgba(46,43,38,.78)', bg: '#e3d5b8', large: false, min: 4.5, file: 'web/journal_ui.js', css: ['rgba(46, 43, 38, .78)', '#E3D5B8'] },
  { id: 'journal-empty', label: 'Journal empty line / paper', fg: 'rgba(46,43,38,.72)', bg: '#e3d5b8', large: false, min: 4.5, file: 'web/journal_ui.js', css: ['rgba(46, 43, 38, .72)', '#E3D5B8'] },
  { id: 'journal-close', label: 'Journal close button text / button', fg: '#f2e9d4', bg: '#8c4630', large: false, min: 4.5, file: 'web/journal_ui.js', css: ['#F2E9D4', 'background: #8C4630'] },
]);

export function pairRatio(pair) {
  let bg;
  if (pair.over) bg = compositeOver(pair.bg, pair.over);
  else bg = parseColor(pair.bg);
  const fgColor = pair.fg;
  const fg = /^rgba\(/i.test(fgColor) ? compositeOver(fgColor, bg) : parseColor(fgColor);
  return contrastRatio(fg, bg);
}

export function contrastReport() {
  return CONTRAST_PAIRS.map((p) => {
    const ratio = pairRatio(p);
    return { id: p.id, label: p.label, fg: p.fg, bg: p.bg, over: p.over || null, large: !!p.large, min: p.min, ratio: Math.round(ratio * 100) / 100, pass: ratio >= p.min };
  });
}

// ------------------------------------------------------- accessibility css ---
// F16 CSS: F12 text size reaches the journal, options panel and radio card
// labels; reduced motion stops the screen flashes too (gameJuice already stops
// the shake). Appended after the F12 style so it wins on equal specificity.
export const F16_TEXT_SIZE_SELECTORS = Object.freeze([
  '#rsw-journal .jr-beat-line', '#rsw-journal .jr-cons-line', '#rsw-journal .jr-choice-text',
  '#rsw-journal .jr-step', '#rsw-journal .jr-ask', '#rsw-journal .jr-ten-row', '#rsw-journal .jr-found-row',
  '#f12-options .f12-opt-row span', '#f12-options .f12-opt-row button', '#f12-options .f12-opt-done',
  '#rsw-survival-hud .sh-radio-label', '#rsw-survival-hud .sh-radio-line', '#rsw-survival-hud .sh-radio-objective',
  '#rsw-survival-hud .sh-toast', '#rsw-survival-hud .sh-raid', '#rsw-survival-hud .sh-goal', '#rsw-survival-hud .sh-prompt', '#rsw-survival-hud .sh-week', '#toast', '.sh-intro-panel p',
]);

// Stronger selectors for the survival phone overrides (index.html sets the
// survival plate font with the same specificity as the F12 rule, so the plain
// F12 rule lost there — live check: goal stayed 15 px instead of 16 px).
export const F16_TEXT_SIZE_SURVIVAL = Object.freeze([
  '#rsw-survival-hud .sh-goal', '#rsw-survival-hud .sh-prompt', '#rsw-survival-hud .sh-week',
  '#rsw-survival-hud .sh-raid', '#rsw-survival-hud .sh-toast', '#toast',
]);

export function f16Css() {
  return `
/* F16: text size in survival mode beats the survival-phone override (same specificity, later file). */
body.survival-mode.opt-text-large #rsw-survival-hud .sh-goal { font-size: 17px !important; }
body.survival-mode.opt-text-large #rsw-survival-hud .sh-prompt { font-size: 15.5px !important; }
body.survival-mode.opt-text-large #rsw-survival-hud .sh-week { font-size: 14px !important; }
body.survival-mode.opt-text-large #rsw-survival-hud .sh-raid { font-size: 15px !important; }
body.survival-mode.opt-text-large #rsw-survival-hud .sh-toast { font-size: 18px !important; }
body.survival-mode.opt-text-large #toast { font-size: 18px !important; }
/* F16: text size reaches the journal, options panel and radio card labels. */
body.opt-text-large #rsw-journal .jr-beat-line,
body.opt-text-large #rsw-journal .jr-cons-line,
body.opt-text-large #rsw-journal .jr-choice-text,
body.opt-text-large #rsw-journal .jr-step,
body.opt-text-large #rsw-journal .jr-ask { font-size: 18px !important; line-height: 1.4 !important; }
body.opt-text-large #rsw-journal .jr-ten-row,
body.opt-text-large #rsw-journal .jr-found-row { font-size: 17px !important; }
body.opt-text-large #f12-options .f12-opt-row span { font-size: 19px !important; }
body.opt-text-large #f12-options .f12-opt-row button,
body.opt-text-large #f12-options .f12-opt-done { font-size: 19px !important; }
body.opt-text-large #rsw-survival-hud .sh-radio-label { font-size: 16.5px !important; }
body.opt-text-large #rsw-survival-hud .sh-radio-line { font-size: 18.5px !important; }
body.opt-text-large #rsw-survival-hud .sh-radio-objective { font-size: 16px !important; }
body.opt-text-large #rsw-survival-hud .sh-toast { font-size: 18px !important; }
body.opt-text-large #rsw-survival-hud .sh-goal { font-size: 16px !important; }
body.opt-text-large #rsw-survival-hud .sh-prompt { font-size: 15px !important; }
body.opt-text-large #rsw-survival-hud .sh-week { font-size: 13.5px !important; }
body.opt-text-large #toast { font-size: 18px !important; }
body.opt-text-large #rsw-survival-hud .sh-raid { font-size: 15px !important; }
body.opt-text-large .sh-intro-panel p { font-size: 18px !important; }
/* F16: reduced motion stops the flashes (the shake is stopped in gameJuice). */
body.opt-reduce-motion #rsw-hit-edge.sh-on { animation: none !important; opacity: 0 !important; }
body.opt-reduce-motion #rsw-action-flash { transition: none !important; opacity: 0 !important; }
body.opt-reduce-motion #rsw-survival-hud .sh-intro-panel,
body.opt-reduce-motion #rsw-survival-hud .sh-radio-card { transition: none !important; animation: none !important; }
@media (prefers-reduced-motion: reduce) {
  #rsw-hit-edge.sh-on { animation: none !important; opacity: 0 !important; }
  #rsw-action-flash { transition: none !important; }
}
/* F16: reset rows at the end of the options panel (never in the five options). */
#f12-options .f16-reset-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 56px; border-top: 1px solid rgba(255,255,255,.08); }
#f12-options .f16-reset-row span { font: 700 15px/1.2 system-ui,-apple-system,sans-serif; color: #f2ead8; }
#f12-options .f16-reset-row button { min-height: 50px; min-width: 104px; padding: 8px 14px; border-radius: 10px; border: 1px solid #8a3a2a; background: #2e1a16; color: #ffe9d2; font: 800 16px/1 system-ui,-apple-system,sans-serif; touch-action: manipulation; cursor: pointer; }
#f12-options .f16-reset-row button.f16-armed { background: #5a2418; border-color: #ff8a6a; color: #fff3e6; }
`;
}

// --------------------------------------------------------------- fun gate ---
// The five testable things from the plan (§0, one paragraph) with the exact
// pass conditions from §1.1-§1.4. Column text for F16_FUN_GATE.md.
export const FUN_GATE_QUESTIONS = Object.freeze([
  Object.freeze({
    id: 'Q1', ref: '§1.1', short: 'Core loop: one real decision every 90 s, and you saw what it did',
    ask: 'In any 5-minute stretch of Survival, after the first 10 minutes, did you make at least 3 decisions with a visible trade-off and see the consequence of each (loot noise brought a Hallow; going home early saved the haul; spending wood on the gate meant no torch)? Say "I chose X and Y happened" at least twice in 15 minutes without a prompt.',
    pass: '4 of 5 first-time testers say "I chose X and Y happened" at least twice in 15 minutes without a prompt.',
  }),
  Object.freeze({
    id: 'Q2', ref: '§1.2', short: 'First 10 minutes: taught the whole loop, and you knew the next thing to do',
    ask: 'From "New game" on a phone, at 390×844, with no help: riding within 60 s; you can say what you are carrying and what the clock means; the plate names one place, one verb and a true distance; you made one real choice unprompted; at the lot you built or placed one thing and can state the next step.',
    pass: '5 of 5 testers riding within 60 s; 4 of 5 testers can state the next step.',
  }),
  Object.freeze({
    id: 'Q3', ref: '§1.3', short: 'First night: a readable threat and a defense that visibly worked',
    ask: 'By the end of game night 1: (a) did you see one readable threat that did not come out of nowhere, (b) do one thing that visibly changed the outcome, (c) read a dawn report that names what you did and what it cost, and (d) keep or lose haul for a reason you can name?',
    pass: 'Tester answers yes to (a)-(d) and can name the reason.',
  }),
  Object.freeze({
    id: 'Q4', ref: '§1.4', short: 'First weighted choice: yours, changed soon, changed later, and you can say what you gave up',
    ask: 'Was the choice (a) yours to make (no automatic line, no default pick), (b) did it change something within 10 minutes (a fight, a price, a door, wanted level), and (c) did it change something hours later (a character beat, an ending card, a road that closes)? Can you say what you gave up?',
    pass: 'Tester answers yes to (a)-(c) and names what they gave up.',
  }),
  Object.freeze({
    id: 'Q5', ref: '§0 / §1.2', short: 'Can say out loud what they are doing and why',
    ask: 'At any moment, can the player say out loud what they are doing and why, without asking the tester? (Ask at minute 5, minute 12 and after the first night: "What are you doing right now, and why?")',
    pass: 'Tester gives a clear answer at all three checkpoints.',
  }),
]);

export const FUN_GATE_COLUMNS = Object.freeze(['Tester', 'Date', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Notes (what they said)']);
export const FUN_GATE_ROWS = 5;

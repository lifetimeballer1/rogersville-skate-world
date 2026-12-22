// F8 — the Tollmen made real: pure helpers shared by the tests and the smoke
// checks. No DOM, no THREE, no game state.
//
// 1. Hazard sweep: no story site sits inside a hazard radius from
//    data/game/pois.json (the Pike scene moved off the Strip hazards).
// 2. Fail-forward: six conditions that must never block the player on the
//    late arc (Nathan dead, council gone, no letter, no chits, Sam gone,
//    wanted 5). Every one walks L1 -> L6 to late-done with real choices.
import {
  advanceMidLateStory, defaultMidLateState, normalizeMidLateState, mainStoryComplete,
  HOME_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, GLIMPSE_SITE,
  SAM_GATE, SAM_DOOR_SITE, SAM_YARD_SITE,
  PIKE_SITE, BOUNTY_SITE, BOUNTY_MARKER, LEDGER_SITE, LEDGER_MARKER, RELAY_SITE,
  TOLL_CHECKPOINT, TOLL_SEALS, HIGHWAY_72_WEST, HIGHWAY_72_EAST, TOLL_COST,
  RESOLVE_CHOICES_ALL,
} from './mid_late_arcs.js';
import { HELP_SITE, GENERATOR_SITE, WATCHER_SITE } from './story_state.js';

// Every story site with a world position, named by its exported constant.
export const STORY_SITES = Object.freeze([
  Object.freeze({ id: 'HOME_SITE', x: HOME_SITE.x, y: HOME_SITE.y }),
  Object.freeze({ id: 'TOWN_SITE', x: TOWN_SITE.x, y: TOWN_SITE.y }),
  Object.freeze({ id: 'NATHAN_SITE', x: NATHAN_SITE.x, y: NATHAN_SITE.y }),
  Object.freeze({ id: 'DELLA_SITE', x: DELLA_SITE.x, y: DELLA_SITE.y }),
  Object.freeze({ id: 'GENERATOR_SITE', x: GENERATOR_SITE.x, y: GENERATOR_SITE.y }),
  Object.freeze({ id: 'WATCHER_SITE', x: WATCHER_SITE.x, y: WATCHER_SITE.y }),
  Object.freeze({ id: 'HELP_SITE', x: HELP_SITE.x, y: HELP_SITE.y }),
  Object.freeze({ id: 'GLIMPSE_SITE', x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y }),
  Object.freeze({ id: 'SAM_GATE', x: SAM_GATE.x, y: SAM_GATE.y }),
  Object.freeze({ id: 'SAM_DOOR_SITE', x: SAM_DOOR_SITE.x, y: SAM_DOOR_SITE.y }),
  Object.freeze({ id: 'SAM_YARD_SITE', x: SAM_YARD_SITE.x, y: SAM_YARD_SITE.y }),
  Object.freeze({ id: 'TOLL_CHECKPOINT', x: TOLL_CHECKPOINT.x, y: TOLL_CHECKPOINT.y }),
  Object.freeze({ id: 'PIKE_SITE', x: PIKE_SITE.x, y: PIKE_SITE.y }),
  Object.freeze({ id: 'BOUNTY_SITE', x: BOUNTY_SITE.x, y: BOUNTY_SITE.y }),
  Object.freeze({ id: 'BOUNTY_MARKER', x: BOUNTY_MARKER.x, y: BOUNTY_MARKER.y }),
  Object.freeze({ id: 'LEDGER_SITE', x: LEDGER_SITE.x, y: LEDGER_SITE.y }),
  Object.freeze({ id: 'LEDGER_MARKER', x: LEDGER_MARKER.x, y: LEDGER_MARKER.y }),
  Object.freeze({ id: 'RELAY_SITE', x: RELAY_SITE.x, y: RELAY_SITE.y }),
  Object.freeze({ id: 'HIGHWAY_72_WEST', x: HIGHWAY_72_WEST.x, y: HIGHWAY_72_WEST.y }),
  Object.freeze({ id: 'HIGHWAY_72_EAST', x: HIGHWAY_72_EAST.x, y: HIGHWAY_72_EAST.y }),
  ...TOLL_SEALS.map((s) => Object.freeze({ id: 'TOLL_SEAL:' + s.id, x: s.site.x, y: s.site.y })),
]);

// Flat hazard list from data/game/pois.json (each POI hazard keeps the POI
// centre and the hazard radius).
export function hazardsFromPois(pois) {
  const doc = pois && typeof pois === 'object' ? pois : {};
  let list = doc.pois || doc.items || doc.records || [];
  if (!Array.isArray(list) && list && typeof list === 'object') list = Object.values(list);
  const out = [];
  for (const p of Array.isArray(list) ? list : []) {
    if (!p || typeof p !== 'object') continue;
    const hz = Array.isArray(p.hazards) ? p.hazards : [];
    for (const h of hz) {
      if (!h) continue;
      out.push({
        poiId: p.id || '', poiName: p.name || '', x: Number(p.x), y: Number(p.y),
        id: h.id || '', type: h.type || '', radius: Math.max(0, Number(h.radius) || 0),
      });
    }
  }
  return out;
}

// Sites whose centre is inside any hazard radius (distance < radius).
export function sitesInsideHazards(sites, hazards) {
  const out = [];
  for (const s of sites || []) {
    for (const h of hazards || []) {
      const d = Math.hypot((Number(s.x) || 0) - h.x, (Number(s.y) || 0) - h.y);
      if (d < h.radius) out.push({ site: s.id, hazard: h.id, poi: h.poiId, dist: Math.round(d * 10) / 10, radius: h.radius });
    }
  }
  return out;
}

// Closest hazard distance for one point (used in reports).
export function nearestHazard(x, y, hazards) {
  let best = null;
  for (const h of hazards || []) {
    const d = Math.hypot(x - h.x, y - h.y);
    const clear = Math.round((d - h.radius) * 10) / 10;
    if (!best || clear < best.clear) best = { hazard: h.id, poi: h.poiId, dist: Math.round(d * 10) / 10, radius: h.radius, clear };
  }
  return best;
}

// Fail-forward cases on the late arc. `ctx` is the overlay merged into the
// walker ctx; `expect` names the fallback the player still has.
export const FAIL_FORWARD_CASES = Object.freeze([
  Object.freeze({
    id: 'nathan-dead', label: 'Nathan dead',
    ctx: { deadContacts: ['npc-nathan'], hostileContacts: ['npc-nathan'], contacts: { 'npc-nathan': 'dead' } },
    expect: 'cannot-tell: Nathan is gone; say nothing and resolve.',
  }),
  Object.freeze({
    id: 'council-gone', label: 'Council gone',
    ctx: { deadContacts: ['npc-may-doss'], hostileContacts: ['npc-may-doss'], contacts: { 'npc-may-doss': 'dead' } },
    expect: 'The council notice stays up and the notice card still advances L2.',
  }),
  Object.freeze({
    id: 'no-letter', label: 'No letter',
    ctx: { letterTaken: false, letterHanded: false },
    expect: 'Nathan cannot be told (no letter); say nothing and resolve.',
  }),
  Object.freeze({
    id: 'no-chits', label: 'No chits',
    ctx: { chits: 0, money: 0 },
    expect: 'No-chits pay fails clean; run the roadblock on the skate.',
  }),
  Object.freeze({
    id: 'sam-gone', label: 'Sam gone',
    ctx: { samAlive: false, samDead: true, deadContacts: ['npc-sam'], contacts: { 'npc-sam': 'dead' } },
    expect: 'Mid arc still reaches mid-done; late arc runs the same.',
  }),
  Object.freeze({
    id: 'wanted-5', label: 'Wanted 5',
    ctx: { wanted: 5 },
    expect: 'Toll costs more at heat 5; the run or say-nothing paths still pass.',
  }),
]);

export function failForwardCase(id) {
  return FAIL_FORWARD_CASES.find((c) => c.id === id) || null;
}

// One walk of L1 -> L6 with real player choices only (site positions, no
// anywhere flag). Every case starts from the given fail-forward ctx.
export function walkLateFailForward(caseId, choice = 'confront') {
  const c = failForwardCase(caseId);
  if (!c) return null;
  const resolveChoice = RESOLVE_CHOICES_ALL.includes(choice) ? choice : 'confront';
  const base = {
    earlyDone: true, early: 'early-done', day: 15,
    chits: 3, money: 0, items: [], uniqueItems: [],
    wanted: 0, letterTaken: true,
    deadContacts: [], hostileContacts: [], contacts: {},
    ledgerBeat: true, runGate: true,
    ...c.ctx,
  };
  let s = normalizeMidLateState(defaultMidLateState());
  const steps = [];
  const at = (site, extra = {}) => ({ ...base, x: site.x, y: site.y, ...extra });
  const step = (name, action, site, extra = {}) => {
    const r = advanceMidLateStory(s, { ...at(site, extra), action: action || null, day: 15 });
    steps.push({ name, action: action || null, event: r.event || null, ok: r.ok !== false, reason: r.reason || null, mid: r.state.mid, late: r.state.late });
    s = r.state;
    return r;
  };
  // Mid arc (real choices at the sites) -> mid-done.
  step('glimpse', null, GLIMPSE_SITE);
  step('sneak', 'see-evidence', GLIMPSE_SITE);
  step('hide-arrive', 'follow-tracks', HOME_SITE);
  step('hide', 'hide-sam', HOME_SITE);
  step('defend', 'build-fence', HOME_SITE, { placed: 6 });
  step('defend-wait', null, HOME_SITE, { day: 17, forceSearch: true });
  step('search', 'defend-sam', HOME_SITE, { day: 17 });
  step('brothers-1', 'job-fence', HOME_SITE, { day: 17 });
  step('brothers-2', 'job-wood', HOME_SITE, { day: 17 });
  step('brothers-3', 'job-water', HOME_SITE, { day: 17 });
  step('secret', 'show-brand', HOME_SITE, { day: 17 });
  // A dead Sam cannot say his own name: the coat tag closes the kinship beat.
  step('kinship', c.ctx && c.ctx.samDead ? 'read-note' : 'talk-sam', HOME_SITE, { day: 17 });
  // Late arc L1 -> L6.
  step('seals', null, HIGHWAY_72_EAST);
  step('seal-read', 'see-seal', HIGHWAY_72_EAST);
  const pay = step('pay', 'pay-toll', TOLL_CHECKPOINT);
  step('run', 'run-roadblock', TOLL_CHECKPOINT, { onSkate: true, speed: 7 });
  step('council', 'read-notice', BOUNTY_MARKER);
  step('pike', 'pike-leave', PIKE_SITE);
  step('bounty', 'read-bounty', BOUNTY_MARKER);
  step('ledger', 'read-ledger', LEDGER_MARKER);
  const tell = step('tell-nathan', 'tell-nathan', LEDGER_MARKER);
  if (tell.ok === false) step('silent', 'keep-silent', LEDGER_MARKER);
  const actionFor = { confront: 'confront-pike', families: 'tell-families', cut: 'take-cut', leave: 'leave-pike' };
  step('resolve-' + resolveChoice, actionFor[resolveChoice], PIKE_SITE);
  const done = mainStoryComplete(s) && s.late === 'late-done' && s.mainDone === true;
  const ids = steps.map((x) => x.event).filter(Boolean);
  return {
    caseId, label: c.label, choice: resolveChoice, steps, state: s, complete: done,
    payFailedClean: pay.ok === false && pay.reason === 'no-chits',
    // L1..L6 all seen on the walk: seals, checkpoints, council, pike, bounty, resolve, late-done.
    beats: {
      seals: ids.includes('seals'),
      checkpoints: steps.some((x) => x.name === 'run' && x.late === 'council'),
      council: steps.some((x) => x.name === 'council' && x.late === 'pike'),
      pike: steps.some((x) => x.name === 'pike' && x.late === 'bounty'),
      bounty: steps.some((x) => x.name === 'bounty' && x.late === 'resolve'),
      ledger: steps.some((x) => x.name === 'ledger' && x.event === 'ledger'),
      resolve: done,
    },
  };
}

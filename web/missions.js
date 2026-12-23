// Rogersville: After the Quiet — F2 mission framework.
//
// Pure module (no DOM, no three.js, no storage). The beats live in
// data/game/missions.json with one Mission shape for early, mid and late:
//   {id, beat, arc, stages, plate, title, ask, signal, steps[], failForward[],
//    reward{material, capability, story}, next}
//
// One plate writer: missionHud() builds the story plate model (the ask, exactly
// one next step, and a true distance when the step has a target). game.js
// writes that model to the HUD; the guide stays a hint chip with no distance.
// Rewards (chits, items, recipes, trust) are granted in one call by
// completeMission(); the card row and the journal read the same data.

import { normalizeStoryState } from './story_state.js';

export const MISSIONS_URL = '../data/game/missions.json';
export const MISSION_SHAPE = Object.freeze([
  'id', 'beat', 'ask', 'signal', 'steps', 'failForward', 'reward', 'next',
]);
export const REWARD_SHAPE = Object.freeze(['material', 'capability', 'story']);
export const ARCS = Object.freeze(['early', 'mid', 'late', 'side']);

const TRUST_FIELD = Object.freeze({
  nathan: 'trustNathan', della: 'trustDella', council: 'trustCouncil',
  hunter: 'trustHunter', sam: 'samTrust',
});

function int(v, min, max) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(min, Math.min(max, n)) : min;
}

function text(v, max = 200) {
  return v === undefined || v === null ? '' : String(v).trim().slice(0, max);
}

function site(v) {
  if (!v || typeof v !== 'object') return null;
  const x = Number(v.x), y = Number(v.y);
  if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
  return { x, y };
}

function cleanStep(raw) {
  const s = raw && typeof raw === 'object' ? raw : {};
  const out = { id: text(s.id, 48), ask: text(s.ask), target: site(s.target) };
  if (Array.isArray(s.stages) && s.stages.length) out.stages = s.stages.map((x) => text(x, 32)).filter(Boolean);
  if (s.when) out.when = text(s.when, 40);
  if (s.contact) out.contact = text(s.contact, 48);
  if (s.radius !== undefined && Number.isFinite(Number(s.radius))) out.radius = Number(s.radius);
  return out;
}

function cleanFailForward(raw) {
  const f = raw && typeof raw === 'object' ? raw : {};
  return {
    when: text(f.when, 120), contact: f.contact ? text(f.contact, 48) : null,
    signal: text(f.signal), ask: text(f.ask), next: f.next ? text(f.next, 16) : null,
    outcomes: f.outcomes ? text(f.outcomes, 40) : null,
    ledger: text(f.ledger, 180),
  };
}

function cleanReward(raw) {
  const r = raw && typeof raw === 'object' ? raw : {};
  const mat = r.material && typeof r.material === 'object' ? r.material : {};
  const items = {};
  for (const [k, v] of Object.entries(mat.items && typeof mat.items === 'object' ? mat.items : {})) {
    const n = int(v, 0, 9999);
    if (n > 0) items[text(k, 24)] = n;
  }
  const cap = r.capability && typeof r.capability === 'object' ? r.capability : {};
  const trust = {};
  for (const [k, v] of Object.entries(cap.trust && typeof cap.trust === 'object' ? cap.trust : {})) {
    const n = int(v, -10, 10);
    if (n) trust[text(k, 24)] = n;
  }
  const st = r.story && typeof r.story === 'object' ? r.story : {};
  const outcomes = {};
  for (const [k, v] of Object.entries(st.outcomes && typeof st.outcomes === 'object' ? st.outcomes : {})) {
    const o = v && typeof v === 'object' ? v : {};
    outcomes[text(k, 40)] = { title: text(o.title, 80), line: text(o.line) };
  }
  const out = {
    material: { chits: int(mat.chits, 0, 9999), items },
    capability: { id: text(cap.id, 40), label: text(cap.label, 120) },
    story: { title: text(st.title, 80), line: text(st.line) },
  };
  if (cap.recipe) out.capability.recipe = text(cap.recipe, 60);
  if (Object.keys(trust).length) out.capability.trust = trust;
  if (Object.keys(outcomes).length) out.story.outcomes = outcomes;
  return out;
}

// Accept {missions:[...]} or a bare array. Drops records that cannot work
// (no id, no ask, no steps) and returns clean missions in file order.
export function normalizeMissions(raw) {
  const list = Array.isArray(raw) ? raw : (raw && Array.isArray(raw.missions) ? raw.missions : []);
  const out = [];
  const seen = new Set();
  for (const m of list) {
    if (!m || typeof m !== 'object') continue;
    const id = text(m.id, 16);
    const ask = text(m.ask);
    const steps = Array.isArray(m.steps) ? m.steps.map(cleanStep).filter((s) => s.ask) : [];
    if (!id || !ask || !steps.length || seen.has(id)) continue;
    seen.add(id);
    out.push({
      id, beat: text(m.beat, 40), arc: ARCS.includes(m.arc) ? m.arc : 'early',
      stages: Array.isArray(m.stages) ? m.stages.map((x) => text(x, 32)).filter(Boolean) : [],
      plate: m.plate !== false,
      title: text(m.title, 80), ask,
      signal: text(m.signal),
      steps,
      failForward: Array.isArray(m.failForward) ? m.failForward.map(cleanFailForward).filter((f) => f.ask) : [],
      reward: cleanReward(m.reward),
      next: m.next ? text(m.next, 16) : null,
    });
  }
  return out;
}

export function findMission(missions, id) {
  return (missions || []).find((m) => m && m.id === id) || null;
}

export function missionForStage(missions, arc, stage) {
  return (missions || []).find((m) => m && m.arc === arc && Array.isArray(m.stages) && m.stages.includes(stage)) || null;
}

// One place that decides which mission is active for a story state. Early
// missions cover stages before early-done; the mid arc starts at early-done;
// the late arc starts when mid is done.
export function activeMission(missions, ctx = {}) {
  const early = ctx.early || 'none';
  if (early !== 'early-done') {
    const m = missionForStage(missions, 'early', early);
    return m ? { mission: m, arc: 'early', stage: early } : null;
  }
  if (ctx.mainDone || ctx.late === 'late-done') {
    const lm = missionForStage(missions, 'late', 'late-done');
    if (lm) return { mission: lm, arc: 'late', stage: 'late-done' };
  }
  if ((ctx.mid || 'none') !== 'mid-done') {
    const mm = missionForStage(missions, 'mid', ctx.mid || 'none');
    if (mm) return { mission: mm, arc: 'mid', stage: ctx.mid || 'none' };
  }
  const lm = missionForStage(missions, 'late', ctx.late || 'none');
  return lm ? { mission: lm, arc: 'late', stage: ctx.late || 'none' } : null;
}

function whenTrue(key, ctx) {
  const f = ctx.flags || {};
  switch (key) {
    case 'not-arrival-seen': return !f.arrivalSeen && !f.letterRead;
    case 'not-claimed': return !f.claimed;
    case 'not-barricaded': return !f.barricaded;
    case 'not-lit': return !f.lit;
    case 'fallback-lead': return !!f.fallbackLead;
    case 'not-fallback-lead': return !f.fallbackLead;
    default: return true;
  }
}

function gone(ctx, contact) {
  if (!contact) return false;
  const g = ctx.contactsGone;
  if (!g) return false;
  if (typeof g.has === 'function') return g.has(contact);
  return !!g[contact];
}

// Exactly one next step: the first step for this stage whose lock is open and
// whose contact is still there. When a contact is dead, hostile or missing,
// the step becomes the mission's fail-forward entry for that contact: its
// signal and ask name the thing in the world, not the person.
export function pickStep(mission, stage, ctx = {}) {
  if (!mission) return null;
  let skipped = null;
  for (const s of mission.steps) {
    if (s.stages && !s.stages.includes(stage)) continue;
    if (s.when && !whenTrue(s.when, ctx)) continue;
    if (s.contact && gone(ctx, s.contact)) { skipped = s; continue; }
    return { step: { ...s }, failForward: false, entry: null };
  }
  if (skipped) {
    const entry = (mission.failForward || []).find((f) => f.contact === skipped.contact) || null;
    if (entry) {
      return {
        step: {
          id: skipped.id + ':note', ask: entry.ask, signal: entry.signal,
          target: skipped.target, contact: skipped.contact,
          ...(skipped.radius !== undefined ? { radius: skipped.radius } : {}),
        },
        failForward: true, entry,
      };
    }
  }
  const fallback = [...mission.steps].reverse().find((s) => !s.stages && !s.when) || mission.steps.find((s) => !s.when && (!s.stages || s.stages.includes(stage))) || null;
  return fallback ? { step: { ...fallback }, failForward: false, entry: null } : null;
}

// The single plate writer model. Returns null when no mission covers the
// stage. `plate` is false for E1: the guide owns the plate during arrival
// (F1 rule), but the journal still shows E1 as the active ask.
export function missionHud(missions, ctx = {}) {
  const act = activeMission(missions, ctx);
  if (!act) return null;
  const picked = pickStep(act.mission, act.stage, ctx);
  if (!picked || !picked.step) return null;
  const step = picked.step;
  const target = step.target || null;
  const p = ctx.player;
  let distanceM = null;
  if (target && p && Number.isFinite(Number(p.x)) && Number.isFinite(Number(p.y))) {
    distanceM = Math.round(Math.hypot(target.x - Number(p.x), target.y - Number(p.y)));
  }
  const stepText = step.ask + (distanceM !== null ? ' — ' + distanceM + ' m' : '');
  const ask = act.mission.ask;
  return {
    id: act.mission.id, arc: act.arc, stage: act.stage,
    title: act.mission.title, ask, step: step.ask, stepId: step.id, stepText,
    distanceM, target, signal: step.signal || act.mission.signal,
    line: ask + ' — ' + stepText,
    plate: act.mission.plate !== false,
    next: act.mission.next || null,
    failForward: !!picked.failForward, failForwardEntry: picked.entry || null,
  };
}

// Reward row for the completion card: icons + counts, capability, story line.
export function rewardRow(reward, outcome) {
  const r = reward && typeof reward === 'object' ? reward : {};
  const mat = r.material && typeof r.material === 'object' ? r.material : {};
  const items = [];
  const chits = int(mat.chits, 0, 9999);
  if (chits > 0) items.push({ key: 'chits', label: 'chits', count: chits });
  for (const [k, v] of Object.entries(mat.items && typeof mat.items === 'object' ? mat.items : {})) {
    const n = int(v, 0, 9999);
    if (n > 0) items.push({ key: k, label: k, count: n });
  }
  const cap = r.capability && typeof r.capability === 'object' ? r.capability : {};
  const st = r.story && typeof r.story === 'object' ? r.story : {};
  const alt = outcome && st.outcomes && st.outcomes[outcome] ? st.outcomes[outcome] : null;
  const trust = cap.trust && typeof cap.trust === 'object'
    ? Object.entries(cap.trust).filter(([, v]) => Number(v)).map(([who, delta]) => ({ who, delta: Number(delta) }))
    : [];
  return {
    items,
    recipes: cap.recipe ? [String(cap.recipe)] : [],
    trust,
    capability: text(cap.label, 120),
    story: {
      title: text((alt && alt.title) || st.title, 80),
      line: text((alt && alt.line) || st.line),
    },
  };
}

// Grant chits, items, recipes and trust in one call. Pure: takes {profile,
// story[, midLate]} and returns the new profile, new story, and what landed.
// Chits and items go to profile.wallet (the survival save); recipes go to
// profile.economy.learned; trust goes to the story state trust fields.
export function grantMissionReward(save, missionOrReward, opts = {}) {
  const reward = missionOrReward && missionOrReward.reward ? missionOrReward.reward : missionOrReward;
  const row = rewardRow(reward, opts.outcome);
  const profile = { ...(save && save.profile ? save.profile : {}) };
  profile.wallet = { ...(profile.wallet || {}) };
  profile.economy = { ...(profile.economy || {}) };
  profile.economy.learned = Array.isArray(profile.economy.learned) ? [...profile.economy.learned] : [];
  const granted = { chits: 0, items: {}, recipes: [], trust: {} };
  for (const it of row.items) {
    if (it.key === 'chits') {
      profile.wallet.chits = Math.max(0, Math.round(Number(profile.wallet.chits) || 0) + it.count);
      granted.chits += it.count;
    } else {
      profile.wallet[it.key] = Math.max(0, Math.round(Number(profile.wallet[it.key]) || 0) + it.count);
      granted.items[it.key] = (granted.items[it.key] || 0) + it.count;
    }
  }
  for (const rid of row.recipes) {
    if (!profile.economy.learned.includes(rid)) {
      profile.economy.learned.push(rid);
      granted.recipes.push(rid);
    }
  }
  let story = normalizeStoryState(save && save.story);
  let midLate = save && save.midLate ? { ...save.midLate } : null;
  for (const t of row.trust) {
    if (t.who === 'sam' && midLate) {
      midLate.samTrust = Math.max(-10, Math.min(10, (Number(midLate.samTrust) || 0) + t.delta));
    } else {
      const field = TRUST_FIELD[t.who];
      if (!field) continue;
      story = normalizeStoryState({ ...story, [field]: (Number(story[field]) || 0) + t.delta });
    }
    granted.trust[t.who] = (granted.trust[t.who] || 0) + t.delta;
  }
  return { profile, story, midLate, granted, row };
}

// Mission completion bookkeeping: grant the reward once, record the beat and
// the reward log in the story state. A second call for the same mission is a
// no-op, so a reload can never pay twice.
export function completeMission(save, missions, missionId, opts = {}) {
  const mission = findMission(missions, missionId);
  if (!mission) return null;
  const day = Math.max(1, Math.round(Number(opts.day) || 1));
  let story = normalizeStoryState(save && save.story);
  if (story.missionsDone.some((e) => e.id === mission.id)) {
    return { already: true, profile: save.profile, story, midLate: (save && save.midLate) || null, mission, row: null, granted: null, ledger: null };
  }
  const outcome = opts.outcome || null;
  const g = grantMissionReward({ profile: save.profile, story, midLate: save && save.midLate }, mission, { outcome });
  story = g.story;
  story = normalizeStoryState({
    ...story,
    missionsDone: [...story.missionsDone, { id: mission.id, day }].slice(-40),
    rewardLog: [...story.rewardLog, {
      id: mission.id, day, chits: g.granted.chits, items: g.granted.items,
      recipes: g.granted.recipes, trust: g.granted.trust,
    }].slice(-40),
  });
  const ledger = opts.ledger ? addLedger(story, { id: mission.id, beat: mission.beat, text: opts.ledger, day }) : story;
  return { already: false, profile: g.profile, story: ledger, midLate: g.midLate || (save && save.midLate) || null, mission, row: g.row, granted: g.granted, ledger: opts.ledger || null };
}

// ---- choice ledger (the player's own words) ------------------------------

const CHOICE_LEDGER = Object.freeze({
  'nathan-radio:warm': 'I told Nathan: “Your mama sent me.”',
  'nathan-radio:guarded': 'I was guarded with Nathan: “Relay delivery. Rogersville.”',
  'nathan-radio:silent': 'I said nothing on the radio. Let the static talk.',
  'nathan:mama': 'I gave Nathan the letter: “Your mama sent me.”',
  'nathan:silent': 'I handed Ruth’s letter to Nathan and said nothing.',
  'nathan:transmitter': 'I told Nathan: “Letter first. Then show me the transmitter.”',
  'hunter:sent': 'I asked the hunter: “Who sent you?”',
  'hunter:coming': 'I asked the hunter how many more are coming.',
  'hunter:power': 'I asked the hunter why they fish for towns with power.',
  'hunter-beat:beat': 'I beat the hunter until he talked.',
  'hunter-beat:beat-ask': 'I beat the hunter, then asked again.',
  'hunter-beat:water-then-beat': 'I offered the hunter water, then beat him anyway.',
  'della:accepted': 'I took Della’s job: haul generator parts before dark.',
  'della:asked-pay': 'I asked Della what the job paid.',
  'della:declined': 'I told Della: “Not today.”',
  'council:thanks': 'I asked the council for 1205: “Just a place outside town.”',
  'council:warn': 'I told the council: “Warn everyone: hunters in a week.”',
  'council:work': 'I told the council: “Put me to work. I earn my keep.”',
});

export function choiceLedgerText(npcId, choice) {
  const id = choice && choice.id !== undefined ? String(choice.id) : '';
  const key = String(npcId || '') + ':' + id;
  if (CHOICE_LEDGER[key]) return CHOICE_LEDGER[key];
  const label = text(choice && choice.label, 120);
  return label ? ('I chose: ' + label) : '';
}

// Append one line to the story state's choice ledger (max 40, no duplicates
// back to back). The ledger lives in the same story save as the beats.
export function addLedger(story, entry) {
  const s = normalizeStoryState(story);
  const line = text(entry && entry.text, 180);
  if (!line) return s;
  const rec = {
    id: text(entry.id, 48), beat: text(entry.beat, 40), text: line,
    day: Math.max(1, Math.round(Number(entry.day) || 1)),
  };
  const last = s.ledger[s.ledger.length - 1];
  if (last && last.text === rec.text && last.beat === rec.beat) return s;
  return normalizeStoryState({ ...s, ledger: [...s.ledger, rec].slice(-40) });
}

export function rewardLineText(entry, mission) {
  if (!entry) return '';
  const parts = [];
  if (entry.chits) parts.push(entry.chits + ' chits');
  for (const [k, v] of Object.entries(entry.items || {})) parts.push(v + ' ' + k);
  const cap = mission && mission.reward && mission.reward.capability ? mission.reward.capability.label : '';
  if (cap) parts.push(cap);
  if (entry.recipes && entry.recipes.length) parts.push('recipe: ' + entry.recipes.join(', '));
  return parts.join(' · ');
}

// Journal page model: active ask (same missionHud), the last 3 beats, and the
// choice ledger. Pure so the phone sheet only renders what it is given.
export function journalModel(missions, ctx = {}) {
  const story = normalizeStoryState(ctx.story);
  const hud = missionHud(missions, ctx);
  const active = hud ? {
    id: hud.id, title: hud.title, ask: hud.ask, step: hud.step, stepText: hud.stepText,
    distanceM: hud.distanceM, line: hud.line, signal: hud.signal, next: hud.next,
    failForward: hud.failForward,
  } : null;
  const logById = new Map();
  for (const r of story.rewardLog) logById.set(r.id, r);
  const recent = story.missionsDone.slice(-3).reverse().map((e) => {
    const m = findMission(missions, e.id);
    const log = logById.get(e.id) || null;
    return {
      id: e.id, day: e.day,
      title: m ? m.title : e.id,
      storyLine: m && m.reward && m.reward.story ? m.reward.story.line : '',
      rewardLine: rewardLineText(log, m),
    };
  });
  const ledger = story.ledger.slice(-12).reverse().map((e) => ({ ...e }));
  // F9: Sam's trust and outcome live in the journal only (never the HUD).
  // Words only: the trust band, Sam's last line, the coat tag, his room.
  const sj = ctx.sam && typeof ctx.sam === 'object' && ctx.sam.active ? {
    trustLine: text(ctx.sam.trustLine, 80),
    lastLine: text(ctx.sam.lastLine, 200),
    coatTag: text(ctx.sam.coatTag, 120),
    room: text(ctx.sam.room, 160),
    outcome: text(ctx.sam.outcome, 24),
    nameEarned: !!ctx.sam.nameEarned,
  } : null;
  // F10: what came back from the player's choices (one row per consequence
  // slot) and the side job in hand. Pure pass-through; game.js builds both.
  const cons = Array.isArray(ctx.consequences && ctx.consequences.rows)
    ? ctx.consequences.rows.map((r) => ({ slot: text(r.slot, 24), label: text(r.label, 24), line: text(r.line, 200), colour: text(r.colour, 16) }))
    : [];
  const side = ctx.side && typeof ctx.side === 'object' ? {
    job: text(ctx.side.job, 16), title: text(ctx.side.title, 80), ask: text(ctx.side.ask, 160), step: text(ctx.side.step, 160),
  } : null;
  // F15: the ten-day unlock table + what was found on the road (same rows as
  // docs/design/F15_UNLOCK_TABLE.md and web/f15_pacing.js).
  const f15raw = ctx.f15 && typeof ctx.f15 === 'object' ? ctx.f15 : null;
  const tenDays = f15raw && Array.isArray(f15raw.tenDays) ? f15raw.tenDays.map((r) => ({
    day: Math.max(1, Math.round(Number(r.day) || 1)), open: !!r.open, today: !!r.today,
    piece: text(r.piece, 40), weapon: text(r.weapon, 60), sideJob: text(r.sideJob, 48), night: text(r.night, 48), line: text(r.line, 200),
  })) : [];
  const found = f15raw && Array.isArray(f15raw.found) ? f15raw.found.map((f) => ({ id: text(f.id, 24), name: text(f.name, 60), journal: text(f.journal, 200) })) : [];
  const landmark = f15raw && f15raw.landmark && f15raw.landmark.name ? { name: text(f15raw.landmark.name, 40), line: text(f15raw.landmark.line, 160) } : null;
  return { active, recent, ledger, sam: sj, consequences: cons, side, tenDays, found, landmark, day: Math.max(1, Math.round(Number(ctx.day) || 1)) };
}

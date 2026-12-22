// Game Bible Slice 4 — Sam and the Shepherds (M1–M6).
// Proves: Sam is a visible, independent world figure at the ridge, the 1205
// door and the yard (never player-controlled); tracks lead from the ridge to
// 1205; Sam asks to hide; fences/torches map to real base-set pieces in the
// 1205 ditch; the Shepherd search is a world event at the 1205 gate with the
// existing Shepherd rigs and clips and no marker in the house footprint; Sam
// settle outcomes (hidden, handed in, sent away, dead) all let the story and
// late arc finish; dead/handed-in Sam still gives kinship via boot prints and
// coat tag; clues use the existing set (SAMUEL THADBERRY tag, tool marks on
// one post, bull-horn drawing); nobody tells Nathan Ruth is dead; phone-first
// numbers and build-blocked-while-card-open hold; combined-failure walker.
// Run: node tests/js/story_slice4_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  GLIMPSE_SITE, HOME_SITE, HIGHWAY_72_EAST, SAM, MID_STAGES, TOWN_CONTACTS,
  defaultMidLateState, normalizeMidLateState, advanceMidLateStory, applyMidLateChoice,
  failForwardLead, midLateObjective, midLateTarget, mainStoryComplete,
  SAM_RIDGE_SITE, SAM_GATE, SAM_DOOR_SITE, SAM_YARD_SITE, SAM_HOUSE_FOOTPRINT,
  SAM_TRACKS, SAM_DEFENSE_PLAN, SAM_CLUES, SHEPHERD_COUNT, SHEPHERD_APPROACH,
  SHEPHERD_GATE_SLOTS, SHEPHERD_SEARCH_LINE, SHEPHERD_SEARCH_CARD, SAM_DOOR_LINE,
  samOutcome, samPresence, shepherdSearch, midChoiceCard,
  walkSlice4Case, walkSlice4AllCases, SLICE4_WALKER_FAILURES,
} from '../../web/mid_late_arcs.js';
import { storyClipFor } from '../../web/story_actors.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };
const read = (rel) => readFileSync(new URL('../../' + rel, import.meta.url), 'utf8');
const basePieces = JSON.parse(read('data/game/base_pieces.json')).pieces;
const baseSites = JSON.parse(read('data/game/base_sites.json')).sites;
const lot = baseSites.find((s) => s.id === 'turner-1205-white-house');
const inPoly = (px, py, poly) => {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
    if (((yi > py) !== (yj > py)) && (px < (xj - xi) * (py - yi) / (yj - yi) + xi)) inside = !inside;
  }
  return inside;
};
const inRect = (x, y, r) => x >= r.x0 && x <= r.x1 && y >= r.y0 && y <= r.y1;

// ---------------------------------------------------------------------------
// 1. Sites: ridge, tracks, gate outside the house footprint, readable from porch
// ---------------------------------------------------------------------------
eq(SAM_RIDGE_SITE, GLIMPSE_SITE, 'Sam ridge is the glimpse site');
eq(SAM_TRACKS.length, 25, 'tracks are 25 points');
eq(SAM_TRACKS[0], { x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y }, 'tracks start at the ridge');
eq(SAM_TRACKS[SAM_TRACKS.length - 1], { x: SAM_GATE.x, y: SAM_GATE.y }, 'tracks end at the 1205 gate');
for (let i = 1; i < SAM_TRACKS.length; i++) {
  const d = Math.hypot(SAM_TRACKS[i].x - SAM_TRACKS[i - 1].x, SAM_TRACKS[i].y - SAM_TRACKS[i - 1].y);
  ok(d > 2 && d < 40, 'track step ' + i + ' is a readable spacing');
}
ok(!inRect(SAM_GATE.x, SAM_GATE.y, SAM_HOUSE_FOOTPRINT), 'gate is outside the 1205 house footprint');
ok(!inRect(SAM_DOOR_SITE.x, SAM_DOOR_SITE.y, SAM_HOUSE_FOOTPRINT), 'Sam door spot is outside the house footprint');
ok(!inRect(SAM_YARD_SITE.x, SAM_YARD_SITE.y, SAM_HOUSE_FOOTPRINT), 'Sam yard spot is outside the house footprint');
ok(inRect(HOME_SITE.x, HOME_SITE.y, { x0: 153, x1: 154.2, y0: -684, y1: -682 }),
  'HOME_SITE sits on the 1205 steps (why the mid marker uses the gate)');
ok(inPoly(SAM_GATE.x, SAM_GATE.y, lot.polygon_m), 'gate is inside the 1205 lot');
ok(inPoly(SAM_YARD_SITE.x, SAM_YARD_SITE.y, lot.polygon_m), 'yard spot is inside the 1205 lot');
const porchDist = Math.hypot(SAM_GATE.x - SAM_DOOR_SITE.x, SAM_GATE.y - SAM_DOOR_SITE.y);
ok(porchDist >= 2 && porchDist <= 12, 'gate is readable from the 1205 porch (' + porchDist.toFixed(1) + ' m)');
const gameSrc = read('web/game.js');
ok(gameSrc.includes('function midLateWorldTarget(st)'), 'game.js has a mid-arc marker override');
ok(/midLateWorldTarget[\s\S]{0,320}return SAM_GATE;/.test(gameSrc), 'mid-arc marker points at the gate, not the house');
ok(gameSrc.includes('earlyMarker, target.x, target.y'), 'marker is placed at the resolved target');
const mltBody = gameSrc.slice(gameSrc.indexOf('function midLateWorldTarget'), gameSrc.indexOf('function midLateWorldCtx'));
ok(mltBody.includes('return SAM_GATE;') && !mltBody.includes('HOME_SITE'), 'marker never falls back to the house site');
// The 1205 base site polygon matches the footprint used by the test.
eq(lot.polygon_m[0], [146, -691], '1205 lot origin matches base grid');
ok(SAM_HOUSE_FOOTPRINT.x1 <= 154.2 + 1e-6 && SAM_HOUSE_FOOTPRINT.y0 === -691, 'footprint covers the house body, carport and steps');

// ---------------------------------------------------------------------------
// 2. Real base-set pieces for fences and torches in the 1205 ditch
// ---------------------------------------------------------------------------
const fenceRec = basePieces.find((p) => p.type === 'fence');
const torchRec = basePieces.find((p) => p.type === SAM_DEFENSE_PLAN.torchPiece);
ok(fenceRec, 'fence piece exists in data/game/base_pieces.json');
ok(torchRec, 'torch piece (existing campfire piece) exists in the base set');
eq(SAM_DEFENSE_PLAN.fencePiece, 'fence', 'fences use the fence piece');
eq(SAM_DEFENSE_PLAN.torchPiece, 'campfire', 'torches use the existing campfire piece (base set has no torch type)');
ok(SAM_DEFENSE_PLAN.fences.length >= 4, 'fence plan places several fence pieces');
ok(SAM_DEFENSE_PLAN.torches.length >= 2, 'torch plan places several torch pieces');
const cellCentre = (c) => ({ x: 146 + (c[0] + 0.5) * 2, y: -691 + (c[1] + 0.5) * 2 });
const cells = [];
for (const [kind, rec, list] of [['fence', fenceRec, SAM_DEFENSE_PLAN.fences], ['torch', torchRec, SAM_DEFENSE_PLAN.torches]]) {
  for (const slot of list) {
    const c = cellCentre(slot.cell);
    const w = slot.rot ? rec.d : rec.w, d = slot.rot ? rec.w : rec.d;
    ok(c.x - w / 2 >= 146 - 0.25 && c.x + w / 2 <= 162 + 0.25, kind + ' fits the lot x ' + slot.cell);
    ok(c.y - d / 2 >= -691 - 0.25 && c.y + d / 2 <= -675 + 0.25, kind + ' fits the lot y ' + slot.cell);
    ok(inPoly(c.x, c.y, lot.polygon_m), kind + ' cell is inside the 1205 lot');
    ok(!inRect(c.x, c.y, SAM_HOUSE_FOOTPRINT), kind + ' cell is outside the house footprint');
    if (kind === 'fence') ok(c.y >= -677.5, 'fence sits in the north ditch beside Turner Lindsey Road');
    cells.push({ kind, x0: c.x - w / 2, x1: c.x + w / 2, y0: c.y - d / 2, y1: c.y + d / 2 });
  }
}
for (let i = 0; i < cells.length; i++) {
  for (let j = i + 1; j < cells.length; j++) {
    const a = cells[i], b = cells[j];
    const overlap = Math.abs((a.x0 + a.x1) / 2 - (b.x0 + b.x1) / 2) < (a.x1 - a.x0 + b.x1 - b.x0) / 2 - 1e-9
      && Math.abs((a.y0 + a.y1) / 2 - (b.y0 + b.y1) / 2) < (a.y1 - a.y0 + b.y1 - b.y0) / 2 - 1e-9;
    ok(!overlap, 'defense pieces do not overlap (' + i + ',' + j + ')');
  }
}
const placeBlock = gameSrc.slice(gameSrc.indexOf('function placeSamDefense('), gameSrc.indexOf('// One dialogue card for the current Sam beat'));
ok(placeBlock.length > 200, 'placeSamDefense found in game.js');
ok(placeBlock.includes('base.tryPlace(pieceType'), 'defense uses the real base placement call');
ok(!/chits|canAfford|cost\b/.test(placeBlock), 'defense placement needs no chits and no cost');
ok(placeBlock.includes('res.failed.push'), 'failed placements are recorded, not faked');
ok(gameSrc.includes("Could not place '"), 'game reports a piece it could not place');
ok(gameSrc.includes("c.id==='fences'||c.id==='torches'") && gameSrc.includes('SAM_DEFENSE_PLAN.fencePiece'), 'fence/torch choices call real placement');

// ---------------------------------------------------------------------------
// 3. Clues: coat tag, tool marks, bull-horn drawing, boot prints, door note
// ---------------------------------------------------------------------------
eq(SAM_CLUES.coatTag, 'SAMUEL THADBERRY', 'coat tag reads SAMUEL THADBERRY');
ok(SAM_CLUES.coatTagLine.includes('SAMUEL THADBERRY'), 'coat tag line carries the name');
ok(SAM_CLUES.toolMarksLine.includes('tool marks') && SAM_CLUES.toolMarksLine.includes('one post'), 'tool marks on one post');
ok(SAM_CLUES.hornDrawingLine.includes('bull-horn') && SAM_CLUES.hornDrawingLine.includes('coat'), 'bull-horn drawing in Sam\'s coat');
ok(SAM_CLUES.bootPrintsLine.includes('boot prints') && SAM_CLUES.bootPrintsLine.includes('SAMUEL THADBERRY'), 'boot prints + coat tag give kinship');
for (const prop of ['sam-tracks', 'sam-ridge-slate', 'sam-door-note', 'sam-boot-prints', 'sam-coat-tag', 'sam-post-marks', 'sam-horn-drawing']) {
  ok(gameSrc.includes(prop), 'world prop exists: ' + prop);
}

// ---------------------------------------------------------------------------
// 4. Sam is visible and independent for every mid stage
// ---------------------------------------------------------------------------
eq(SAM.age, 12, 'Sam is twelve');
const st = (extra) => ({ ...defaultMidLateState(), ...extra });
eq(samPresence(st({ mid: 'glimpse' })).where, 'ridge', 'glimpse: Sam on the ridge');
eq(samPresence(st({ mid: 'glimpse' })).visible, true, 'glimpse: Sam visible');
eq(samPresence(st({ mid: 'glimpse' })).clip, 'Walk', 'glimpse: Sam walks on his own');
eq(samPresence(st({ mid: 'sneak' })).where, 'ridge', 'sneak: Sam leaves the ridge on the move');
ok(samPresence(st({ mid: 'sneak' })).visible, 'sneak: Sam visible on the ridge');
eq(samPresence(st({ mid: 'hide' })).where, 'door', 'hide: Sam at the 1205 door');
ok(samPresence(st({ mid: 'hide' })).visible, 'hide: Sam visible at the door');
const whereWant = { defend: 'fence', search: 'barn', brothers: 'fence', secret: 'yard', kinship: 'door' };
for (const [m, w] of Object.entries(whereWant)) {
  const pres = samPresence(st({ mid: m, hideChoice: 'hide' }));
  ok(pres.visible && pres.where === w, m + ': hidden Sam visible at ' + w);
}
ok(samPresence(st({ mid: 'mid-done', hideChoice: 'hide' })).where === 'barn', 'hidden Sam has a place in the barn after the arc');
eq(samPresence(st({ mid: 'mid-done', hideChoice: 'turn-in' })).visible, false, 'handed-in Sam is gone');
eq(samPresence(st({ mid: 'mid-done', hideChoice: 'send-away' })).visible, false, 'sent-away Sam is gone');
eq(samPresence(st({ mid: 'kinship', samAlive: false })).where, 'boot-prints', 'dead Sam: boot prints');
eq(samPresence(st({ mid: 'kinship', samAlive: false })).visible, false, 'dead Sam: no figure');
// Sam never takes player input: no input writes on any line that names Sam.
const samLines = gameSrc.split('\n').filter((l) => /earlySam/.test(l));
ok(samLines.length >= 10, 'game.js stages earlySam');
ok(samLines.every((l) => !/input\./.test(l)), 'no player input is wired to Sam');
ok(gameSrc.includes("MODEL_IDS.storyNpcs.sam"), 'Sam uses the existing npc-sam rig');
ok(gameSrc.includes("MODEL_IDS.storyNpcs.shepherd"), 'Shepherds use the existing npc-shepherd rig');
ok(!gameSrc.includes('earlySam.rotation.y=Math.atan2(player'), 'Sam is not steered by the player');
ok(storyClipFor('shepherd', { moving: true }) === 'Walk', 'shepherd walk clip from the existing set');
ok(storyClipFor('shepherd', { moving: false }) === 'PatrolLookout', 'shepherd lookout clip from the existing set');
ok(storyClipFor('sam', { moving: true }) === 'Walk', 'Sam walk clip from the existing set');
// Sam visible in the ridge, door and yard ticks with his own movement timer.
ok(gameSrc.includes('samWorld.ridgeT+=dt') && gameSrc.includes('samWorld.yardT+=dt'), 'Sam walks on his own timers');
ok(gameSrc.includes('samWorld.tracks.visible=(mid===\'sneak\')'), 'tracks show on the sneak beat');

// ---------------------------------------------------------------------------
// 5. Shepherd search world event at the 1205 gate
// ---------------------------------------------------------------------------
eq(SHEPHERD_COUNT, 3, 'three Shepherds');
eq(shepherdSearch(st({ mid: 'hide' })).active, false, 'search event is off outside the search beat');
const searchInfo = shepherdSearch(st({ mid: 'search' }));
eq(searchInfo.active, true, 'search event is on at the search beat');
eq(searchInfo.gate, SAM_GATE, 'search event sits at the 1205 gate');
eq(searchInfo.slots.length, SHEPHERD_COUNT, 'one gate slot per Shepherd');
for (const s of SHEPHERD_GATE_SLOTS) {
  ok(!inRect(s.x, s.y, SAM_HOUSE_FOOTPRINT), 'Shepherd gate slot is outside the house footprint');
  ok(Math.hypot(s.x - SAM_GATE.x, s.y - SAM_GATE.y) <= 3, 'Shepherd slot is at the gate');
}
for (const a of SHEPHERD_APPROACH) ok(a.y > -675, 'Shepherd approach starts on the road side');
ok(SHEPHERD_SEARCH_LINE.includes('best since baby'), 'search line keeps the canon phrase');
ok(SHEPHERD_SEARCH_LINE.includes('1205 gate'), 'search line names the 1205 gate');
ok(SHEPHERD_SEARCH_CARD.title.includes('1205 GATE'), 'search card names the gate');
ok(SHEPHERD_SEARCH_CARD.objective.length <= 70, 'search card objective <= 70 chars');
ok(SAM_DOOR_LINE.includes('Hide me, hand me over, or send me off'), 'door line offers hide / hand over / send away');
ok(gameSrc.includes('gameJuice.kick') && gameSrc.includes('actionFlash(\'rgba(214,182,120,.32)\', 280)'), 'search moment has a short light game-feel cue');
ok(gameSrc.includes('earlyShepherds.push(f)') && gameSrc.includes("shepherdSearch(st)"), 'Shepherd figures follow the search state');

// ---------------------------------------------------------------------------
// 6. Mid objective lines stay <= 70 chars even on the fallback path
// ---------------------------------------------------------------------------
const deadCtx = {
  earlyDone: true, day: 12, wanted: 5, chits: 0, items: [],
  deadContacts: TOWN_CONTACTS.slice(), hostileContacts: TOWN_CONTACTS.slice(),
  contacts: Object.fromEntries(TOWN_CONTACTS.map((id) => [id, 'dead'])),
};
for (const m of ['none', 'glimpse', 'sneak', 'hide', 'defend', 'search', 'kinship', 'brothers', 'secret']) {
  const obj = midLateObjective(st({ mid: m }), deadCtx);
  ok(obj && obj.length <= 70, m + ' objective <= 70 chars (' + (obj && obj.length) + ')');
}
ok(failForwardLead(st({ mid: 'kinship' }), deadCtx).text.includes('SAMUEL THADBERRY'), 'dead-contact kinship lead names the coat tag');

// ---------------------------------------------------------------------------
// 7. Cards: every Sam/Search choice maps to a real advance; all outcomes stand
// ---------------------------------------------------------------------------
const nearHome = { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, anywhere: true, chits: 0 };
const hideCard = midChoiceCard(st({ mid: 'hide' }));
eq(hideCard.choices.map((c) => c.id), ['hide', 'turn-in', 'send-away'], 'hide card choices');
eq(hideCard.choices.map((c) => c.label), ['Hide Sam inside 1205', 'Hand Sam to the Shepherds', 'Send Sam away'],
  'hide card labels: no icon-only or colour-only meaning');
const defendCard = midChoiceCard(st({ mid: 'defend', hideChoice: 'hide' }));
eq(defendCard.choices.map((c) => c.id), ['fences', 'torches', 'skip-defense'], 'defend card choices');
eq(midChoiceCard(st({ mid: 'defend', hideChoice: 'send-away' })).choices.map((c) => c.id), ['skip-defense'], 'sent-away Sam: only the nights remain');
const searchCards = {
  hidden: midChoiceCard(st({ mid: 'search', hideChoice: 'hide' })),
  handed: midChoiceCard(st({ mid: 'search', hideChoice: 'turn-in' })),
  sentAway: midChoiceCard(st({ mid: 'search', hideChoice: 'send-away' })),
  dead: midChoiceCard(st({ mid: 'search', samAlive: false })),
};
ok(searchCards.hidden.choices.some((c) => c.id === 'defend-sam'), 'search card hidden: keep Sam hidden');
ok(searchCards.hidden.choices.some((c) => c.id === 'hand-over'), 'search card hidden: hand Sam over');
ok(searchCards.hidden.choices.some((c) => c.id === 'send-sam-away'), 'search card hidden: send Sam away');
eq(searchCards.handed.choices.map((c) => c.id), ['hand-over'], 'handed-in Sam: search closes');
eq(searchCards.dead.choices.map((c) => c.id), ['see-evidence'], 'dead Sam: boot prints and coat tag');
ok(searchCards.dead.prompt.includes('SAMUEL THADBERRY') && searchCards.dead.prompt.includes('boot prints'), 'dead search card names the clues');
const kinCard = midChoiceCard(st({ mid: 'kinship', hideChoice: 'hide' }));
eq(kinCard.choices.map((c) => c.id), ['talk-sam', 'read-note'], 'kinship card choices');
const broCard = midChoiceCard(st({ mid: 'brothers', hideChoice: 'hide' }));
eq(broCard.choices.map((c) => c.id), ['job-fence', 'job-wood', 'job-water'], 'brothers card: three small yard jobs');
const secretCard = midChoiceCard(st({ mid: 'secret', hideChoice: 'hide' }));
eq(secretCard.choices.map((c) => c.id), ['show-brand', 'hide-brand'], 'secret card: show the brand or keep the jacket on');
eq(midChoiceCard(st({ mid: 'secret', samAlive: false })).choices.map((c) => c.id), ['keep-drawing'], 'dead Sam still reaches the drawing beat');
eq(midChoiceCard(st({ mid: 'defend' })).choices.map((c) => c.id), ['skip-defense'], 'defend with no hidden Sam: wait out the nights');
// Each choice advances to a real next event or progress.
const stageBase = {
  hide: st({ mid: 'hide', hideDay: 12 }), defend: st({ mid: 'defend', hideChoice: 'hide', hideDay: 12 }),
  search: st({ mid: 'search', hideChoice: 'hide', searchDay: 12, yardPieces: 10, defenseChoice: 'both' }), kinship: st({ mid: 'kinship', hideChoice: 'hide', hideDay: 12, samTrust: 8 }),
  brothers: st({ mid: 'brothers', hideChoice: 'hide', hideDay: 12 }), secret: st({ mid: 'secret', hideChoice: 'hide', hideDay: 12 }),
};
for (const [stage, state] of Object.entries(stageBase)) {
  const card = midChoiceCard(state);
  for (const c of card.choices) {
    const r = applyMidLateChoice(state, c.id, { ...nearHome, day: 12 });
    ok(!!r.event, 'choice ' + stage + '/' + c.id + ' advances');
  }
}
for (const c of midChoiceCard(st({ mid: 'search', samAlive: false })).choices) {
  const r = applyMidLateChoice(st({ mid: 'search', samAlive: false, searchDay: 12 }), c.id, { ...nearHome, day: 12 });
  eq(r.state.mid, 'brothers', 'dead Sam search choice resolves to brothers');
}

// Four outcomes finish mid and open the late arc.
for (const mode of ['dead', 'handed', 'sent-away', 'hidden']) {
  const w = walkSlice4Case(mode);
  ok(w.ok, mode + ': combined-failure case passes');
  ok(w.lateOpened && w.lateComplete, mode + ': late arc opens (seals -> checkpoints)');
  ok(mainStoryComplete({ ...w.state, late: 'late-done', mainDone: true }), mode + ': main story can still complete');
  const back = normalizeMidLateState(JSON.parse(JSON.stringify(w.state)));
  eq(back.samAlive, w.state.samAlive, mode + ': samAlive survives save');
  eq(back.hideChoice, w.state.hideChoice, mode + ': hideChoice survives save');
  eq(back.kinshipKnown, true, mode + ': kinship saved');
  eq(back.prisonSecret, true, mode + ': secret saved');
  eq(samOutcome(back), mode === 'hidden' ? 'hidden' : mode === 'handed' ? 'handed-in' : mode === 'sent-away' ? 'sent-away' : 'dead', mode + ': outcome survives save');
}
// Dead-Sam path: boot prints and coat tag carry kinship; search resolves.
let dead = advanceMidLateStory(defaultMidLateState(), { earlyDone: true, day: 12 }).state;
dead = advanceMidLateStory(dead, { earlyDone: true, day: 12, x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y }).state;
dead = advanceMidLateStory(dead, { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y }).state;
eq(dead.mid, 'hide', 'dead path reaches hide');
const died = advanceMidLateStory(dead, { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y, action: 'sam-dies' });
eq(died.state.mid, 'search', 'Sam dies -> search still comes');
eq(died.state.samAlive, false, 'Sam is dead');
eq(samOutcome(died.state), 'dead', 'outcome dead');
ok(failForwardLead(died.state, deadCtx).text.length > 10, 'dead Sam still gives a lead');
eq(failForwardLead(died.state, deadCtx).milestone, 'search', 'dead Sam lead is the search');
const kd = advanceMidLateStory(died.state, { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y, action: 'see-evidence' });
eq(kd.state.mid, 'brothers', 'boot prints + coat tag resolve the search for dead Sam');
const kdLead = failForwardLead(kd.state, deadCtx);
ok(kdLead.text.includes('boot prints') && kdLead.text.includes('SAMUEL THADBERRY'), 'dead-Sam kinship lead: boot prints + coat tag');
// Hidden Sam stays hidden for good after the search.
const hid = applyMidLateChoice(st({ mid: 'search', hideChoice: 'hide', hideDay: 12, searchDay: 12, yardPieces: 10, defenseChoice: 'both' }), 'defend-sam', { ...nearHome, day: 12 });
eq(hid.state.hideChoice, 'hide', 'defending the gate keeps Sam hidden for good');
// Send away at the search: consequence stands.
const sent = applyMidLateChoice(st({ mid: 'search', hideChoice: 'hide', hideDay: 12, searchDay: 12 }), 'send-sam-away', { ...nearHome, day: 12 });
eq(sent.state.hideChoice, 'send-away', 'sending Sam away at the gate records the consequence');
eq(samPresence(sent.state).visible, false, 'sent-away Sam is gone from the yard');
// Hand over at the search: consequence stands.
const hand = applyMidLateChoice(st({ mid: 'search', hideChoice: 'hide', hideDay: 12, searchDay: 12 }), 'hand-over', { ...nearHome, day: 12 });
eq(hand.state.hideChoice, 'turn-in', 'handing Sam over records the consequence');
ok(hand.state.samTrust < 0, 'handing Sam over drops trust');
// Sam hidden for good: later defenders still finish and late opens.
let again = { ...defaultMidLateState() };
again = advanceMidLateStory(again, { earlyDone: true, day: 12 }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 12, x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y, action: 'hide-sam' }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 12, x: HOME_SITE.x, y: HOME_SITE.y, action: 'skip-defense' }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, action: 'shepherds-arrive', forceSearch: true }).state;
eq(again.mid, 'search', 'waiting brings the search even with no defenses');
again = advanceMidLateStory(again, { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, action: 'defend-sam' }).state;
eq(again.mid, 'brothers', 'the search resolves');
eq(again.samTaken, true, 'no fences: the Shepherds take Sam');
again = advanceMidLateStory(again, { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, action: 'job-fence' }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, action: 'job-wood' }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, action: 'job-water' }).state;
eq(again.mid, 'secret', 'three yard jobs done');
again = advanceMidLateStory(again, { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, action: 'keep-drawing' }).state;
again = advanceMidLateStory(again, { earlyDone: true, day: 14, x: HOME_SITE.x, y: HOME_SITE.y, action: 'read-note' }).state;
eq(again.mid, 'mid-done', 'taken Sam still reaches mid-done');
again = advanceMidLateStory(again, { earlyDone: true, day: 15 }).state;
eq(again.late, 'seals', 'late arc opens after mid-done');
again = advanceMidLateStory(again, { earlyDone: true, day: 15, x: HIGHWAY_72_EAST.x, y: HIGHWAY_72_EAST.y, action: 'see-seal' }).state;
eq(again.late, 'checkpoints', 'late arc advances on the road');

// ---------------------------------------------------------------------------
// 8. Nobody tells Nathan Ruth is dead; no cut names in slice 4 text
// ---------------------------------------------------------------------------
const slice4Text = [
  ...Object.values(SAM_CLUES), SHEPHERD_SEARCH_LINE, SHEPHERD_SEARCH_CARD.title, SHEPHERD_SEARCH_CARD.line,
  SHEPHERD_SEARCH_CARD.body, SHEPHERD_SEARCH_CARD.objective, SAM_DOOR_LINE,
  ...['hide', 'hide-dead', 'defend', 'search', 'kinship', 'brothers', 'secret'].flatMap((m) =>
    [midChoiceCard(st({ mid: m, hideChoice: 'hide' })), midChoiceCard(st({ mid: m, samAlive: false }))]
      .filter(Boolean).flatMap((c) => [c.name, c.prompt, ...c.choices.map((x) => x.label)])),
].join('\n');
const storySrc = read('web/mid_late_arcs.js');
ok(!/\bruth\b/i.test(slice4Text), 'slice 4 text never names Ruth');
ok(!/ruth is (dead|gone)|ruth died|she is dead|she's dead/i.test(storySrc), 'mid arc never tells Nathan Ruth is dead');
ok(!/npc-nathan[\s\S]{0,120}(dead|died|death)/i.test(slice4Text), 'no Nathan line reveals Ruth death');
for (const cut of ['Courier', 'Juno', 'Beacon', 'Remnant', 'Spokes', 'Choir', 'night 10', 'Hollow']) {
  ok(!new RegExp('\\b' + cut + '\\b', 'i').test(slice4Text), 'no cut term: ' + cut);
}
ok(storySrc.includes('no DOM') && !storySrc.includes('three.module'), 'mid_late_arcs stays pure logic');

// ---------------------------------------------------------------------------
// 9. Phone-first: card text >= 18 px, targets >= 44 px, fits 390 px, build blocked
// ---------------------------------------------------------------------------
const html = read('index.html');
const dlgCss = html.slice(html.indexOf('#npc-dialogue {'), html.indexOf('/*', html.indexOf('#npc-dialogue button:focus-visible')));
ok(/#npc-dialogue h2 \{[^}]*font-size:18px/.test(html), 'dialogue title is 18 px');
ok(/#npc-dialogue p \{[^}]*font-size:18px/.test(html), 'dialogue text is 18 px');
ok(/#npc-dialogue button \{[^}]*min-height:48px/.test(html), 'dialogue choices are 48 px tall');
ok(/#npc-dialogue button \{[^}]*font-size:18px/.test(html), 'dialogue buttons are 18 px');
ok(/#npc-dialogue \{ width: calc\(100vw - 20px/.test(html), 'dialogue card fits 390 px with no horizontal scroll');
ok(/#npc-dialogue button \{ min-height: 50px; font-size: 18px; \}/.test(html), 'phone dialogue choices are 50 px tall');
ok(dlgCss.length > 0 || html.includes('#npc-dialogue button'), 'dialogue CSS present');
const buildBlock = gameSrc.slice(gameSrc.indexOf('function enterBuildMode()'), gameSrc.indexOf('function exitBuildMode()'));
ok(buildBlock.includes('storyCardOpen() || npcDialogueOpen || hudCard'), 'building is blocked while a Story card or dialogue is open');
ok(buildBlock.includes("toast('Close the story card first'"), 'blocked build gives a HUD message');
ok(/function openMidChoiceCard\(\)\{[\s\S]{0,400}if\(buildMode\) exitBuildMode\(\);/.test(gameSrc), 'opening a Sam card closes build mode');
ok(gameSrc.includes("kind: 'story-midlate'") && gameSrc.includes('openMidChoiceCard()'), 'Use opens the Sam / Shepherd card');
// Search card radio text fits the HUD card rule (objective <= 70).
ok(SHEPHERD_SEARCH_CARD.objective.length <= 70, 'search card objective fits the HUD line');
ok(SHEPHERD_SEARCH_CARD.body.length < 240, 'search card body is short enough for the phone card');
// Fallback lead for hidden Sam exists in the world before it is needed.
ok(storySrc.includes('note: \'A note under the 1205 door') && storySrc.includes('radio: \'A thin voice on the bag radio'),
  'hide fallback: note under the 1205 door and thin radio voice');
ok(storySrc.includes('A torn Shepherd slate'), 'glimpse fallback: torn Shepherd slate');
ok(gameSrc.includes('sam-ridge-slate') && gameSrc.includes('sam-door-note') && gameSrc.includes('sam-boot-prints'),
  'fallback props sit in the world');
ok(!/pay-toll|TOLL_COST/.test(gameSrc.slice(gameSrc.indexOf('function placeSamDefense('), gameSrc.indexOf('function midLateWorldCtx'))),
  'Sam arc needs no money, key or unique item');

console.log(`story_slice4_test: ${n} checks passed`);

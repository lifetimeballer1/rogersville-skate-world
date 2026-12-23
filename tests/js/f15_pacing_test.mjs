// F15 — progression, pacing and content fill.
// Unlock table (real keys, gate, journal + doc mirror), waking summary,
// discoveries, the risk-2 route cache + Leaning Oak landmark, and the measured
// ten-day difficulty curve (scripted day-step sim on the real night raid).
// Run: node tests/js/f15_pacing_test.mjs   (prints "f15 PASS (N checks)")
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import {
  UNLOCK_TABLE, UNLOCK_DAYS, RECIPE_IDS, PIECE_IDS, SIDE_JOB_IDS, WEAPON_SITES,
  unlockForDay, opensOn, isUnlocked, unlocksUpTo, sideJobForDay, nightEventFor,
  F15_WEAPON_SPAWNS, weaponSpawnsOpen, weaponSpawnById,
  DISCOVERIES, discoveryById, ROUTE_CACHE, LEANING_OAK, F15_FIXED_PLACES, LANDMARK_WALK_LINE,
  normalizeF15State, f15IsFound, f15WeaponTaken, markFound, markWeaponTaken,
  darkInMinutes, lastNightFromLines, wakingSummary, wakingCard, tenDaysJournal, f15JournalInfo,
} from '../../web/f15_pacing.js';
import { NIGHT_KINDS, nightKindFor, nightSpawnPlan, WAKE_WINDOW_S, RAIDER_HIT_DAMAGE_MID, RAIDER_HIT_DAMAGE_FINALE } from '../../web/f7_nights.js';
import { nightProfile } from '../../web/night_ramp.js';
import { NIGHT_AT, dayLengthFor } from '../../web/day_cycle.js';
import { WEAPON_DEFS, FIREARM_IDS, raiderMaxHp } from '../../web/weapons.js';
import { LANDMARK_SITES, LANDMARK_IDS, buildLandmarkGeometry } from '../../web/landmarks.js';
import { sitesInsideHazards, hazardsFromPois, nearestHazard } from '../../web/f8_tollmen.js';
import { planLootPlaces } from '../../web/loot_director.js';
import { relocateLootIndoors } from '../../web/loot_interiors.js';
import { journalModel, normalizeMissions } from '../../web/missions.js';
import { START_1295, HOME_1205, BLUEPRINTS, PIECE_BLUEPRINT, KNOWN_FROM_START } from '../../web/start_route.js';
import { simulateNight, simulateTenDays, baselines, tierVerdicts, FRESH_CURVE, YARD_PRESETS, PIECE_BASE_HP, planForNight } from '../../web/f15_sim.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const json = (p) => JSON.parse(read(p));

let passed = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); passed += 1; };
const eq = (a, b, msg) => { assert.deepEqual(a, b, msg); passed += 1; };

const gameSrc = read('web/game.js');
const paceSrc = read('web/f15_pacing.js');
const simSrc = read('web/f15_sim.js');
const guideSrc = read('web/guided_start.js');
const journalSrc = read('web/journal_ui.js');
const missionsSrc = read('web/missions.js');
const lootSrc = read('web/loot_director.js');
const landmarksSrc = read('web/landmarks.js');
const f7Src = read('web/f7_nights.js');
const basePieces = json('data/game/base_pieces.json').pieces;
const recipes = json('data/game/recipes.json').recipes;
const missionsRaw = json('data/game/missions.json').missions;
const pois = json('data/game/pois.json');
const buildings = json('data/world/buildings.json').records;
const roads = json('data/world/roads.json').records;

// ---------------------------------------------------------------- geometry --
function inPoly(x, y, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [x1, y1] = poly[i], [x2, y2] = poly[j];
    if (((y1 > y) !== (y2 > y)) && x < (x2 - x1) * (y - y1) / (y2 - y1) + x1) inside = !inside;
  }
  return inside;
}
function segDist(x, y, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const L = dx * dx + dy * dy;
  const t = L ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / L)) : 0;
  return Math.hypot(x - (ax + t * dx), y - (ay + t * dy));
}
function roadDist(x, y) {
  let best = Infinity;
  for (const r of roads) {
    const g = r.geom;
    if (!g || !Array.isArray(g)) continue;
    for (let i = 0; i + 1 < g.length; i++) {
      const d = segDist(x, y, g[i][0], g[i][1], g[i + 1][0], g[i + 1][1]);
      if (d < best) best = d;
    }
  }
  return best;
}
function footprints() {
  const out = [];
  for (const r of buildings) {
    const g = r.geom;
    if (!g || typeof g !== 'object') continue;
    const poly = g.polygon_m || g.poly;
    if (Array.isArray(poly) && poly.length >= 3) out.push(poly);
  }
  return out;
}
const polys = footprints();
function bldgDist(x, y) {
  let best = Infinity;
  for (const poly of polys) {
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (const p of poly) { if (p[0] < minX) minX = p[0]; if (p[0] > maxX) maxX = p[0]; if (p[1] < minY) minY = p[1]; if (p[1] > maxY) maxY = p[1]; }
    if (x < minX - 30 || x > maxX + 30 || y < minY - 30 || y > maxY + 30) continue;
    if (inPoly(x, y, poly)) return 0;
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length];
      const d = segDist(x, y, a[0], a[1], b[0], b[1]);
      if (d < best) best = d;
    }
  }
  return best;
}
const hazards = hazardsFromPois(pois);

// ------------------------------------------------------------ 1. unlock table -
eq(UNLOCK_DAYS, 10, 'ten days in the unlock table');
eq(UNLOCK_TABLE.length, 10, 'ten rows');
const pieceTypes = new Set(basePieces.map((p) => p.type));
const recipeIds = new Set(recipes.map((r) => r.id));
const missionById = new Map(missionsRaw.map((m) => [m.id, m]));
const sideIds = new Set(missionsRaw.filter((m) => m.arc === 'side').map((m) => m.id));
for (let d = 1; d <= 10; d++) {
  const r = unlockForDay(d);
  eq(r.day, d, 'row day ' + d);
  // piece or recipe
  ok(r.piece.kind === 'piece' || r.piece.kind === 'recipe', `day ${d} piece kind`);
  if (r.piece.kind === 'piece') {
    ok(pieceTypes.has(r.piece.id), `day ${d} piece ${r.piece.id} exists in base_pieces.json`);
    ok(PIECE_IDS.includes(r.piece.id), `day ${d} piece ${r.piece.id} is a listed F15 piece key`);
    ok(r.piece.blueprint === null || BLUEPRINTS.some((b) => b.id === r.piece.blueprint) || KNOWN_FROM_START.includes(r.piece.id) || Object.values(PIECE_BLUEPRINT).includes(r.piece.id) || Object.values(BLUEPRINTS).some((b) => b.id === r.piece.id),
      `day ${d} piece blueprint key resolves`);
  } else {
    ok(recipeIds.has(r.piece.id), `day ${d} recipe ${r.piece.id} exists in recipes.json`);
    ok(RECIPE_IDS.includes(r.piece.id), `day ${d} recipe ${r.piece.id} is a listed F15 recipe key`);
  }
  ok(r.piece.opensOn === d && r.piece.label.length > 1, `day ${d} piece opens on its day and has a label`);
  // weapon spawn at a site (real weapon id, never a gun)
  ok(WEAPON_DEFS[r.weapon.weapon], `day ${d} weapon ${r.weapon.weapon} exists in WEAPON_DEFS`);
  ok(!FIREARM_IDS.includes(r.weapon.weapon), `day ${d} weapon ${r.weapon.weapon} is not a firearm`);
  ok(WEAPON_SITES[r.weapon.site], `day ${d} site ${r.weapon.site} exists`);
  ok(Number.isFinite(r.weapon.x) && Number.isFinite(r.weapon.y), `day ${d} weapon site has coords`);
  eq(r.weapon.x, WEAPON_SITES[r.weapon.site].x, `day ${d} weapon x matches the site`);
  eq(r.weapon.opensOn, d, `day ${d} weapon opens on its day`);
  // side job
  ok(sideIds.has(r.sideJob.id), `day ${d} side job ${r.sideJob.id} is a real side mission`);
  ok(SIDE_JOB_IDS.includes(r.sideJob.id), `day ${d} side job ${r.sideJob.id} is a listed F15 side key`);
  eq(r.sideJob.id, sideJobForDay(d), `day ${d} side job is the day's side job`);
  eq(r.sideJob.opensOn, d, `day ${d} side job opens on its day`);
  // night event
  ok(NIGHT_KINDS[r.night.kind], `day ${d} night kind ${r.night.kind} exists in NIGHT_KINDS`);
  eq(r.night.kind, nightKindFor(d), `day ${d} night kind matches nightKindFor`);
  eq(r.night.event, nightProfile(d).event || null, `day ${d} night event matches the NIGHT_RAMP row`);
  eq(r.night.event, nightEventFor(d).event, `day ${d} nightEventFor agrees`);
  ok(r.night.label.includes(nightProfile(d).label), `day ${d} night label names the ramp beat`);
}
// chalk rotation keeps the F10 rotation on chalk days
eq(sideJobForDay(1), 'S_OWH', 'day 1 side job is Della On the Way Home');
eq(sideJobForDay(5), 'S_SCRAP', 'day 5 is the scrap run');
eq(sideJobForDay(8), 'S_COURIER', 'day 8 is the courier run');
eq(sideJobForDay(2), 'S_CHALK_2', 'day 2 chalk rotation');
eq(sideJobForDay(3), 'S_CHALK_3', 'day 3 chalk rotation');
eq(sideJobForDay(4), 'S_CHALK_1', 'day 4 chalk rotation');
// distinct new things: 10 distinct pieces, at least 4 distinct weapon ids
eq(new Set(UNLOCK_TABLE.map((r) => r.piece.id)).size, 10, 'ten different pieces/recipes across the days');
ok(new Set(UNLOCK_TABLE.map((r) => r.weapon.weapon)).size >= 4, 'several different weapons across the days');
eq(new Set(UNLOCK_TABLE.map((r) => r.day)).size, 10, 'no repeated day rows');

// --------------------------------------------------------------- 2. the gate -
eq(opensOn('piece', 'barricade'), 1, 'barricade opens day 1');
eq(opensOn('piece', 'beacon'), 10, 'beacon opens day 10');
eq(opensOn('recipe', 'temper_barrier'), 8, 'temper barrier opens day 8');
eq(opensOn('weapon', 'hatchet'), 5, 'hatchet opens day 5');
eq(opensOn('sideJob', 'S_COURIER'), 8, 'courier opens day 8');
eq(opensOn('piece', 'no-such-thing'), null, 'unknown keys have no open day');
ok(isUnlocked('piece', 'barricade', 1) && !isUnlocked('piece', 'beacon', 9) && isUnlocked('piece', 'beacon', 10), 'piece gate by day');
ok(!isUnlocked('weapon', 'hatchet', 4) && isUnlocked('weapon', 'hatchet', 5), 'weapon gate by day');
ok(!isUnlocked('sideJob', 'S_COURIER', 7) && isUnlocked('sideJob', 'S_COURIER', 8), 'side job gate by day');
ok(!isUnlocked('piece', 'no-such-thing', 10), 'unknown key never unlocks');
for (let d = 1; d <= 10; d++) {
  const u = unlocksUpTo(d);
  eq(u.pieces.length, d, `unlocksUpTo(${d}) has ${d} pieces`);
  eq(u.weapons.length, d, `unlocksUpTo(${d}) has ${d} weapon spawns`);
  eq(u.sideJobs.length, d, `unlocksUpTo(${d}) has ${d} side jobs`);
}
eq(F15_WEAPON_SPAWNS.length, 10, 'ten weapon spawns (one per day)');
eq(weaponSpawnsOpen(1).length, 1, 'only day 1 spawn open on day 1');
eq(weaponSpawnsOpen(5).length, 5, 'five spawns open by day 5');
ok(weaponSpawnById('w-d3') && weaponSpawnById('w-d3').weapon === 'knife', 'spawn ids are day-keyed');
ok(weaponSpawnsOpen(10).every((s) => bldgDist(s.x, s.y) > 2), 'weapon spawn sites are outside building footprints');
ok(sitesInsideHazards(F15_WEAPON_SPAWNS.map((s) => ({ id: s.id, x: s.x, y: s.y })), hazards).length === 0, 'weapon spawn sites are outside hazard radii');
ok(WEAPON_SITES.spawn1295.x === START_1295.x && WEAPON_SITES.spawn1295.y === START_1295.y, 'day-1 weapon spawns at the 1295 spawn');

// --------------------------------------------- 3. journal + doc mirror ------
const td = tenDaysJournal(4);
eq(td.length, 10, 'journal ten days: ten rows');
ok(td.filter((r) => r.open).length === 4 && td.filter((r) => r.today).length === 1 && td[3].today, 'journal marks 4 open and day 4 today');
ok(td.every((r, i) => r.piece === UNLOCK_TABLE[i].piece.label && r.weapon === UNLOCK_TABLE[i].weapon.label && r.night === UNLOCK_TABLE[i].night.label), 'journal rows match the code table labels');
ok(td.every((r) => r.line.startsWith('Day ' + r.day + ' — ')), 'journal row line starts with the day');
const jinfo = f15JournalInfo(3, { found: ['note'] });
eq(jinfo.tenDays.length, 10, 'f15JournalInfo carries the ten days');
eq(jinfo.found.length, 1, 'f15JournalInfo carries the found discoveries');
ok(jinfo.landmark && jinfo.landmark.name === 'The Leaning Oak' && jinfo.landmark.line.includes('Leaning Oak'), 'journal landmark line names The Leaning Oak');
const mset = normalizeMissions(json('data/game/missions.json'));
const jm = journalModel(mset, { day: 4, f15: jinfo });
eq(jm.tenDays.length, 10, 'journalModel passes tenDays');
eq(jm.found.length, 1, 'journalModel passes found');
ok(jm.tenDays[0].open && !jm.tenDays[9].open, 'journalModel keeps open flags');
ok(journalSrc.includes("section('TEN DAYS — ONE NEW THING A DAY')") && journalSrc.includes("rsw-journal-ten-days"), 'journal UI renders the TEN DAYS section');
ok(journalSrc.includes("section('FOUND ALONG THE WAY')"), 'journal UI renders the FOUND section');
ok(journalSrc.includes('r.today ? \'TODAY\' : (r.open ? \'OPEN\' : \'LATER\')'), 'journal UI marks TODAY / OPEN / LATER');
ok(missionsSrc.includes('tenDays') && missionsSrc.includes('found') && missionsSrc.includes('landmark'), 'journalModel passes F15 fields');
ok(gameSrc.includes('f15: f15JournalInfo(raidDayNow(), f15State)'), 'game wires F15 into the journal model');
// design doc table matches the code table row by row
const doc = read('docs/design/F15_UNLOCK_TABLE.md');
const docRows = doc.split('\n').filter((l) => /^\| \d+ \|/.test(l)).map((l) => l.split('|').slice(1, -1).map((c) => c.trim()));
eq(docRows.length, 10, 'unlock doc has ten table rows');
for (let i = 0; i < 10; i++) {
  const r = UNLOCK_TABLE[i], c = docRows[i];
  eq(c[0], String(r.day), `doc row ${i + 1} day`);
  eq(c[1], r.piece.kind + ' ' + r.piece.id, `doc row ${i + 1} piece`);
  eq(c[2], r.weapon.weapon + ' at ' + r.weapon.site, `doc row ${i + 1} weapon`);
  eq(c[3], r.sideJob.id, `doc row ${i + 1} side job`);
  eq(c[4], r.night.kind + ' / ' + (r.night.event || 'none'), `doc row ${i + 1} night`);
}
ok(doc.includes('web/f15_pacing.js') && doc.includes('UNLOCK_TABLE'), 'doc names its source of truth');
ok(doc.includes(ROUTE_CACHE.label) && doc.includes(LEANING_OAK.name) && doc.includes(LANDMARK_WALK_LINE), 'doc names the route cache, landmark and walk line');

// ---------------------------------------------------------- 4. waking summary -
const w = wakingSummary({ lastNight: 'the raiders left at dawn', todayAsk: 'Ride to 1205', darkInMin: 8 });
eq(w.length, 3, 'waking summary is exactly three lines');
eq(w[0], 'Last night: the raiders left at dawn.', 'waking line 1');
eq(w[1], 'Today: Ride to 1205.', 'waking line 2');
eq(w[2], 'Dark in 8 min.', 'waking line 3');
eq(wakingSummary({}).length, 3, 'waking summary is still three lines with no inputs');
ok(wakingSummary({ todayAsk: 'A.' })[1] === 'Today: A.', 'waking strips trailing dot and re-adds one');
eq(lastNightFromLines(['Held: the raiders left at dawn.', 'Broke: nothing.']), 'the raiders left at dawn.', 'lastNightFromLines strips Held:');
eq(lastNightFromLines(['Held: no — the Door broke.']), 'no — the Door broke.', 'lastNightFromLines keeps a failed hold');
eq(darkInMinutes(1, 0), Math.round(NIGHT_AT * dayLengthFor(1) / 60), 'dark in minutes at dawn');
eq(darkInMinutes(1, 0), 8, 'day 1 dawn: dark in 8 min');
eq(darkInMinutes(1, NIGHT_AT), 0, 'at night: dark in 0 min');
eq(darkInMinutes(5, 0.4), 6, 'day 5 at 0.4: dark in 6 min');
const wc = wakingCard(2, { report: { lines: ['Held: the Hallow left at dawn.', 'Broke: nothing.', 'Cost: 4 hp off 1 piece.'] }, todayAsk: 'Barricade the front door', day01: 0 });
eq(wc.waking.length, 3, 'wakingCard adds three waking lines');
eq(wc.lines.length, 6, 'wakingCard keeps the report lines and appends the waking lines');
eq(wc.lines[3], 'Last night: the Hallow left at dawn.', 'wakingCard first waking line');
eq(wc.lines[4], 'Today: Barricade the front door.', 'wakingCard second waking line');
ok(/^Dark in \d+ min\.$/.test(wc.lines[5]), 'wakingCard third waking line names dark in X min');
eq(wc.title, 'DAY 2 · DAWN REPORT', 'waking card keeps the dawn report title');
ok(!wc.lines.some((l) => l === ''), 'waking lines are never blank');
// game wiring: waking lines ride the dawn intro card, never the plate
ok(gameSrc.includes('lines: dawnReport.lines.concat(wakingLinesNow(survivalDay, dawnReport.lines, 0))'), 'dawn intro appends the waking lines');
ok(gameSrc.includes('pendingDawn.lines.concat(wakingLinesNow(pendingDawn.day, pendingDawn.lines, 0))'), 'pending dawn intro appends the waking lines');
ok(/function wakingLinesNow\(day, reportLines, day01\)\{[\s\S]*?wakingCard\(day, \{ report: \{ lines: reportLines \|\| \[\] \}/.test(gameSrc), 'wakingLinesNow builds the three lines from the live ask');
ok(!/wakingLinesNow\([^)]*\)[\s\S]{0,80}setObjective/.test(gameSrc), 'waking lines never write the objective plate');
ok(gameSrc.includes("window.__rsw.waking = () =>"), 'waking probe hook exists');
ok(/function wakingLinesNow[\s\S]*?helpModelNow\(\)/.test(gameSrc), 'waking today line comes from the live mission ask (helpModelNow)');

// ------------------------------------------------------------- 5. discoveries -
eq(DISCOVERIES.length, 4, 'four discoveries');
eq(new Set(DISCOVERIES.map((d) => d.id)).size, 4, 'discovery ids are unique');
eq(DISCOVERIES.map((d) => d.id).sort(), ['cache', 'note', 'view', 'yard'], 'one note, one cache with a story, one safe yard, one view');
const REWARD_KEYS = ['chits', 'wood', 'metal', 'cloth', 'food', 'water'];
for (const d of DISCOVERIES) {
  ok(d.name && d.title && d.prompt && d.line.length > 30 && d.journal.length > 20, `discovery ${d.id} has name, card text and a journal line`);
  ok(Number.isFinite(d.x) && Number.isFinite(d.y), `discovery ${d.id} has coords`);
  ok(Object.keys(d.reward).length >= 1, `discovery ${d.id} gives something back`);
  ok(Object.keys(d.reward).every((k) => REWARD_KEYS.includes(k)), `discovery ${d.id} rewards use the existing economy only`);
  ok(Object.values(d.reward).every((v) => Number.isFinite(v) && v > 0), `discovery ${d.id} reward values are positive`);
  ok(d.rewardLine.startsWith('+'), `discovery ${d.id} has a reward line`);
  ok(bldgDist(d.x, d.y) > 3, `discovery ${d.id} is outside building footprints (${bldgDist(d.x, d.y).toFixed(1)} m)`);
  ok(roadDist(d.x, d.y) < 26, `discovery ${d.id} is reachable from a road shoulder (${roadDist(d.x, d.y).toFixed(1)} m)`);
  ok(d.y > -2900 && d.y < 0 && d.x > 0 && d.x < 2600, `discovery ${d.id} sits inside the map`);
}
ok(sitesInsideHazards(DISCOVERIES.map((d) => ({ id: d.id, x: d.x, y: d.y })), hazards).length === 0, 'no discovery sits inside any hazard radius');
ok(DISCOVERIES.filter((d) => nearestHazard(d.x, d.y, hazards).clear > 10).length === 4, 'every discovery has more than 10 m of hazard clearance');
ok(DISCOVERIES.filter((d) => Math.abs(d.x - 88) < 200 || d.x > 2000).length === 4, 'discoveries sit along Turner Lindsey and the strip');
ok(DISCOVERIES.some((d) => d.x > 2000), 'one discovery is on the strip');
ok(DISCOVERIES.some((d) => d.kind === 'note') && DISCOVERIES.some((d) => d.kind === 'cache' && /story|whoever|last/i.test(d.line)) && DISCOVERIES.some((d) => d.kind === 'safe-yard') && DISCOVERIES.some((d) => d.kind === 'view'), 'all four discovery kinds exist');
ok(discoveryById('note').name === 'The Folded Note' && discoveryById('nope') === null, 'discoveryById works');
// found state: once only, saved, survives normalize
let st = normalizeF15State(null);
eq(st, { v: 1, found: [], weapons: [] }, 'empty F15 state');
const f1 = markFound(st, 'note');
ok(f1.foundNow && f15IsFound(f1.state, 'note'), 'markFound records once');
const f2 = markFound(f1.state, 'note');
ok(!f2.foundNow && f2.state.found.length === 1, 'markFound never records twice');
ok(!markFound(st, 'no-such').foundNow, 'markFound rejects unknown ids');
eq(normalizeF15State({ found: ['note', 'note', 5, 'cache'], weapons: ['w-d1', 'w-d1'] }).found, ['note', 'cache'], 'normalizeF15State dedupes');
eq(normalizeF15State({ weapons: ['w-d1'] }).weapons, ['w-d1'], 'weapon taken list survives normalize');
const wt = markWeaponTaken(st, 'w-d1');
ok(wt.takenNow && f15WeaponTaken(wt.state, 'w-d1') && !markWeaponTaken(wt.state, 'w-d1').takenNow, 'weapon spawn taken once');
// game wiring: real Use at the site, card, reward, saved, journal
ok(/function f15CandidateNow\(\)\{[\s\S]*?Math\.hypot\(player\.x - d\.x, player\.y - d\.y\)/.test(gameSrc), 'discovery Use needs the player at the site');
ok(/function f15CandidateNow\(\)\{[\s\S]*?for\(const sp of weaponSpawnsOpen\(day\)\)/.test(gameSrc), 'weapon spawns only offer from their day');
ok(gameSrc.includes("return { kind: 'story-f15', label: c.data.prompt };"), 'F15 Use action uses the story- kind');
ok(gameSrc.includes('const f15Act = f15UseAction();') && gameSrc.includes("if (action === 'f15') return applyF15Use();"), 'F15 Use is wired into the Use chain');
ok(/function applyF15Use\(\)\{[\s\S]*?f15State = markFound\(f15State, data\.id\)\.state;[\s\S]*?grantF15Reward\(data\.reward\);[\s\S]*?noteLedger\('f15:' \+ data\.id, data\.journal\);[\s\S]*?persistStory\(\);/.test(gameSrc), 'applyF15Use grants the reward, notes the journal and saves');
ok(/function applyF15Use\(\)\{[\s\S]*?markWeaponTaken\(f15State, data\.id\)[\s\S]*?weapons\.addItem\(data\.weapon\)/.test(gameSrc), 'applyF15Use hands over the weapon spawn once');
ok(gameSrc.includes('survivalProfile.flags.f15 = normalizeF15State(f15State);'), 'F15 state is saved in the profile flags');
ok(gameSrc.includes('let f15State = normalizeF15State(survivalProfile.flags && survivalProfile.flags.f15);'), 'F15 state loads from the profile flags');
ok(/function applyF15Use\(\)\{[\s\S]*?Leave it/.test(gameSrc), 'discovery card has Take it and Leave it (two actions)');
ok(gameSrc.includes('window.__rsw.f15 = () =>') && gameSrc.includes('window.__rsw.f15Use = () =>'), 'F15 probe hooks exist');
ok(!paceSrc.includes('anywhere: true') && !simSrc.includes('anywhere: true'), 'no anywhere:true in F15 modules');

// ------------------------------------- 6. risk-2 route cache + the landmark --
eq(ROUTE_CACHE.risk, 2, 'the route cache is risk 2 (LOUD)');
ok(ROUTE_CACHE.noiseRadius >= 15, 'the route cache noise radius is a loud one');
ok(ROUTE_CACHE.id === 'f15-route-cache' && ROUTE_CACHE.label.includes('Leaning Oak'), 'route cache id + label');
ok(ROUTE_CACHE.kind === 'container', 'route cache is a ground container kind (a duffel, never a house kind that gets relocated indoors)');
const walkDist = segDist(ROUTE_CACHE.x, ROUTE_CACHE.y, START_1295.x, START_1295.y, HOME_1205.x, HOME_1205.y);
ok(walkDist < 6, `route cache sits on the spawn -> 1205 walk (${walkDist.toFixed(1)} m off the line)`);
const roadD = roadDist(ROUTE_CACHE.x, ROUTE_CACHE.y);
ok(roadD > 3.5 && roadD < 8, `route cache is visible from the road shoulder (${roadD.toFixed(1)} m off the road centreline)`);
ok(bldgDist(ROUTE_CACHE.x, ROUTE_CACHE.y) > 10, `route cache is clear of buildings (${bldgDist(ROUTE_CACHE.x, ROUTE_CACHE.y).toFixed(1)} m)`);
ok(sitesInsideHazards([{ id: ROUTE_CACHE.id, x: ROUTE_CACHE.x, y: ROUTE_CACHE.y }], hazards).length === 0, 'route cache is outside every hazard radius');
ok(nearestHazard(ROUTE_CACHE.x, ROUTE_CACHE.y, hazards).clear > 20, 'route cache has wide hazard clearance');
// planner places it with its explicit risk
const planned = planLootPlaces({
  bounds: { minX: 0, maxX: 300, minY: -900, maxY: -500 },
  baseSites: [{ id: 's', centre_m: [HOME_1205.x, HOME_1205.y] }],
  entrance: START_1295, seed: 7, max: 60, fixedPlaces: F15_FIXED_PLACES,
});
const fixed = planned.find((p) => p.id === ROUTE_CACHE.id);
ok(!!fixed, 'planner places the route cache');
ok(fixed && fixed.risk === 2 && fixed.noiseRadius === 15 && fixed.x === ROUTE_CACHE.x && fixed.y === ROUTE_CACHE.y, 'planned route cache keeps risk 2, noise 15 and its spot');
ok(fixed && fixed.label === ROUTE_CACHE.label && fixed.fixed === true && fixed.locked === null, 'planned route cache keeps its label, is fixed and unlocked');
ok(planned.filter((p) => p.id !== ROUTE_CACHE.id && p.risk >= 2 && segDist(p.x, p.y, START_1295.x, START_1295.y, HOME_1205.x, HOME_1205.y) < 80).length === 0, 'no other loud place on the walk competes with it');
ok(lootSrc.includes('opts.fixedPlaces') && lootSrc.includes('fixed: true'), 'planner supports fixed places with explicit risk');
ok(gameSrc.includes('fixedPlaces: F15_FIXED_PLACES'), 'game hands the route cache to the planner');
const FIXED_AT = gameSrc.indexOf('fixedPlaces: F15_FIXED_PLACES');
const RELOC = gameSrc.indexOf('relocateLootIndoors(lootPlaces');
ok(FIXED_AT > 0 && RELOC > FIXED_AT, 'route cache is planned before indoor relocation');
// the whole boot pipeline: planner -> relocateLootIndoors keeps the fixed cache on the road
// (regression: it was relocated into a building cupboard as f15-route-cache + :c1 child)
const relocated = relocateLootIndoors(planned, polys, { seed: 7, spawn: START_1295 });
const kept = relocated.find((p) => p.id === ROUTE_CACHE.id);
ok(!!kept && kept.access === 'ground' && kept.x === ROUTE_CACHE.x && kept.y === ROUTE_CACHE.y, 'after indoor relocation the fixed cache is still at its roadside spot (88, -657), ground access');
ok(kept && kept.risk === 2 && kept.noiseRadius === 15 && kept.label === ROUTE_CACHE.label && kept.fixed === true, 'after indoor relocation the cache keeps risk 2, noise 15, its label and fixed');
ok(kept && !kept.buildingIndex && !kept.container && !kept.door, 'route cache is not relocated into a building (no buildingIndex, container or door)');
ok(!relocated.some((p) => p.id && p.id.startsWith(ROUTE_CACHE.id + ':')), 'no interior child container (:c1) is generated for the route cache');
ok(relocated.some((p) => p.access === 'interior'), 'other house/shed places still relocate indoors (the skip is narrow)');
ok(read('web/loot_interiors.js').includes('if (place.fixed) continue;'), 'relocateLootIndoors never relocates a fixed ground place');
// landmark: real named landmark in the world
ok(LEANING_OAK.name === 'The Leaning Oak' && LEANING_OAK.id === 'oak', 'landmark name');
ok(LANDMARK_SITES.oak && LANDMARK_SITES.oak.name === 'The Leaning Oak', 'landmark is in LANDMARK_SITES');
ok(LANDMARK_IDS.includes('oak'), 'landmark is drawn (LANDMARK_IDS)');
eq(LANDMARK_SITES.oak.x, LEANING_OAK.x, 'landmark x matches');
eq(LANDMARK_SITES.oak.y, LEANING_OAK.y, 'landmark y matches');
ok(Math.hypot(LEANING_OAK.x - ROUTE_CACHE.x, LEANING_OAK.y - ROUTE_CACHE.y) < 10, 'landmark stands beside the route cache');
ok(segDist(LEANING_OAK.x, LEANING_OAK.y, START_1295.x, START_1295.y, HOME_1205.x, HOME_1205.y) < 14, 'landmark is on the spawn -> 1205 walk');
ok(roadDist(LEANING_OAK.x, LEANING_OAK.y) < 15 && roadDist(LEANING_OAK.x, LEANING_OAK.y) > 4, 'landmark is visible from Turner Lindsey');
ok(bldgDist(LEANING_OAK.x, LEANING_OAK.y) > 10, 'landmark is clear of buildings');
const oakGeo = buildLandmarkGeometry('oak');
ok(oakGeo && oakGeo.getAttribute('position').count > 24, 'landmark has silhouette geometry');
ok(landmarksSrc.includes('The Leaning Oak') && landmarksSrc.includes('buildOak'), 'landmarks.js builds the Leaning Oak');
ok(guideSrc.includes('Pass The Leaning Oak on your right.'), 'guide home hint names the landmark');
ok(LANDMARK_WALK_LINE.includes('The Leaning Oak') && LANDMARK_WALK_LINE.includes('140 m'), 'walk line names the landmark');
ok(journalSrc.includes('m.landmark.line'), 'journal shows the landmark line');
ok(gameSrc.includes('landmark: LEANING_OAK'), 'landmark is exposed on the F15 probe');

// ----------------------------------------------------- 7. difficulty curve ---
// The tuning that the sim asked for.
ok(f7Src.includes('WAKE_WINDOW_S = 8'), 'wake window constant is 8 s');
ok(RAIDER_HIT_DAMAGE_MID === 12 && RAIDER_HIT_DAMAGE_FINALE === 24, 'raider barrier damage constants: 12 mid, 24 finale');
const pr4 = nightSpawnPlan(4, { ramp: nightProfile(4) });
const pr9 = nightSpawnPlan(9, { ramp: nightProfile(9) });
const pr10 = nightSpawnPlan(10, { ramp: nightProfile(10) });
ok(pr4.kind === 'raider' && pr4.hitDamage === 12 && pr4.interval === 2.5, 'night 4 raider plan: 12 damage every 2.5 s');
ok(pr9.hitDamage === 12 && pr10.hitDamage === 24, 'night 9 is 12, night 10 finale is 24');
eq(planForNight(10).hitDamage, 24, 'sim plan matches the game merge (finale 24)');
eq(planForNight(4).wave, 1, 'sim plan night 4 wave 1');
eq(planForNight(10).wave, 4, 'sim plan night 10 wave 4');
ok(PIECE_BASE_HP.barricade === 45 && PIECE_BASE_HP.fence === 80, 'sim uses the real day-1 barrier HP');
ok(YARD_PRESETS.fresh.fences === 0 && YARD_PRESETS.fence.fences === 4 && YARD_PRESETS.prepared.fenceTier === 2 && YARD_PRESETS.prepared.barricadeTier === 3, 'yard presets: fresh, 4-fence ring, prepared T2 ring + T3 barricade');
ok(simSrc.includes('createNightRaid(') && simSrc.includes('raid.hurtAt(') && simSrc.includes('nightSpawnPlan('), 'sim drives the real night raid and real plans');
const curve = simulateTenDays();
eq(curve.length, 10, 'ten nights in the curve');
eq(curve.map((r) => r.day), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 'curve covers nights 1 to 10');
ok(curve.every((r) => r.ammoSpent === 0), 'ammo spent is 0 every night (no gun in the sim)');
ok(curve.every((r) => r.survived), 'the fresh curve survives every night');
ok(curve.every((r) => r.held), 'the fresh curve holds every night');
ok(curve.slice(0, 3).every((r) => r.yard === 'fresh' && r.hpLost === 0), 'nights 1-3: fresh yard + one blade, 0 HP lost');
ok(curve.slice(3, 7).every((r) => r.yard === 'fence'), 'nights 4-7: fence ring + plan');
ok(curve.slice(7).every((r) => r.yard === 'prepared'), 'nights 8-10: prepared yard');
ok(curve[7].hpLost <= 60 && curve[8].hpLost <= 60 && curve[9].hpLost <= 95, 'HP lost rises: ' + curve.map((r) => r.hpLost).join(','));
ok(curve[5].hpLost >= curve[3].hpLost && curve[9].hpLost >= curve[7].hpLost, 'later nights cost more than earlier ones in the same tier');
const v = tierVerdicts();
ok(v.fresh1to3 && v.fence4to7 && v.prepared8to10, 'tier verdicts: fresh 1-3, fence+plan 4-7, prepared 8-10 all hold');
ok(v.freshFails4to7 && v.fenceAloneFails4to7, 'nights 4-7 need both a fence and a plan');
ok(v.fenceT1FailsFinale && v.freshFails8to10, 'nights 8-10 need a prepared yard');
const b = baselines();
ok(b.noFence.length === 4 && b.noFence.every((r) => !r.held && r.reason === 'breach' && r.broken.includes('barricade')), 'bare barricade + plan breaks every night 4-7');
ok(b.noPlan.length === 4 && b.noPlan.every((r) => !r.held && r.reason === 'breach' && r.broken.includes('fence')), 'fence ring with no plan breaks every night 4-7');
ok(b.fenceT1Hard.find((r) => r.day === 10).broken.includes('fence'), 'T1 fence ring breaks on the night-10 finale');
ok(b.freshOut.every((r) => !r.held), 'fresh yard breaks every night 4-10');
ok(simulateNight(10, { yard: 'prepared', blade: 'hatchet', defend: true }).held, 'prepared yard + hatchet holds the finale');
ok(!simulateNight(10, { yard: 'fence', blade: 'hatchet', defend: true }).held, 'T1 fence ring + hatchet does not hold the finale');
eq(simulateNight(4, { yard: 'fence', blade: 'hatchet', defend: true }).hpLost, 0, 'night 4 fence + plan costs 0 HP');
// the doc numbers match the sim
const pace = read('docs/design/F15_PACING_RESULTS.md');
const simRows = pace.split('\n').filter((l) => /^\| \d+ \| (hallow|raider|shepherd) \|/.test(l)).map((l) => l.split('|').slice(1, -1).map((c) => c.trim()));
eq(simRows.length, 10, 'pacing doc has ten night rows');
for (let i = 0; i < 10; i++) {
  const r = curve[i], c = simRows[i];
  eq(Number(c[0]), r.day, `pacing doc night ${i + 1} day`);
  eq(c[1], r.kind, `pacing doc night ${i + 1} kind`);
  eq(Number(c[2]), r.wave, `pacing doc night ${i + 1} wave`);
  eq(c[3], r.yard, `pacing doc night ${i + 1} yard`);
  eq(c[4], r.blade, `pacing doc night ${i + 1} blade`);
  eq(Number(c[5]), r.hpLost, `pacing doc night ${i + 1} HP lost`);
  eq(Number(c[6]), r.ammoSpent, `pacing doc night ${i + 1} ammo spent`);
  eq(c[7], r.survived ? 'yes' : 'no', `pacing doc night ${i + 1} survived`);
  eq(c[8], r.held ? 'yes' : 'no', `pacing doc night ${i + 1} held`);
  eq(c[9], r.reason, `pacing doc night ${i + 1} reason`);
  eq(Number(c[10]), r.kills, `pacing doc night ${i + 1} kills`);
  eq(Number(c[11]), r.pieceLoss, `pacing doc night ${i + 1} piece HP lost`);
}
ok(pace.includes('**PASS**') && !pace.includes('**FAIL**'), 'pacing doc verdicts all read PASS');
ok(pace.includes('12 from night 4') && pace.includes('24 on the night-10 finale') && pace.includes('WAKE_WINDOW_S') && pace.includes('= 8 s'), 'pacing doc names the tuned numbers');
ok(pace.includes('Not measured') && pace.includes('Hollow swarm'), 'pacing doc is honest about what is not measured');

// ------------------------------------------------- 8. untouched: guns / loot -
ok(UNLOCK_TABLE.every((r) => !FIREARM_IDS.includes(r.weapon.weapon)), 'no firearm in the unlock table');
ok(DISCOVERIES.every((d) => !Object.keys(d.reward).some((k) => /ammo|gun|bullet|round/i.test(k))), 'no ammo or gun in discovery rewards');
ok(!/loot_tables|ammo|firearm|pistol|shotgun|rifle/i.test(paceSrc.replace(/\/\/.*$/gm, '')), 'F15 pacing module does not touch guns, ammo or the loot table');
const lt = json('data/game/loot_tables.json');
ok(lt.risk.container === 1 && lt.risk.wreck === 1 && lt.risk.shed === 1 && lt.risk.house === 2 && lt.risk.store === 3, 'loot table risk map is the F5 build (unchanged)');
ok(lt.noiseRadius.container === 10 && lt.noiseRadius.house === 15, 'loot table noise radii are the F5 build (unchanged)');

console.log(`f15 PASS (${passed} checks)`);

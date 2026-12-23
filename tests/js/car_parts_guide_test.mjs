// Car-parts guide beats: step order, hints, and the v1 -> v2 -> v3 save
// migrations. v2 inserted the sedan beats after 'build'. F1 (v3) moved
// 'morning' ahead of them: day 1 ends at the barricade and the radio call,
// the sedan parts are a day-2 job. Nobody replays or skips a beat.
import assert from 'node:assert';
import {
  GUIDE_STEPS, GUIDE_HINTS, GUIDE_CHIPS, GUIDE_STATE_VERSION, sanitizeGuideState,
} from '../../web/guided_start.js';
import { CAR_PARTS } from '../../web/starter_car.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

const ids = GUIDE_STEPS.map((s) => s.id);
assert.deepEqual(ids, [
  'board', 'loot', 'home', 'claim', 'build', 'morning',
  'car-tire', 'car-battery', 'car-fuel', 'car-install',
  'church', 'strip',
], 'F1 order: morning right after the barricade, sedan parts after the first night');
checks += 1;
ok(GUIDE_STATE_VERSION === 4, 'guide state version is 4 (F12 adds control-taught flags)');
ok(ids.indexOf('morning') === ids.indexOf('build') + 1, 'morning starts right after the barricade');
ok(ids.indexOf('car-tire') === ids.indexOf('morning') + 1, 'sedan hunt starts after the first night');
ok(ids.indexOf('car-install') === ids.indexOf('church') - 1, 'install before the chapel ride');
for (const step of GUIDE_STEPS) {
  ok(step.text.length > 0, `step ${step.id} has text`);
  ok((GUIDE_HINTS[step.id] || '').length > 0, `step ${step.id} has a hint`);
  ok((GUIDE_CHIPS[step.id] || '').length > 0, `step ${step.id} has a short chip text`);
  ok(!/\d+\s*m\b/.test(GUIDE_CHIPS[step.id]), `chip ${step.id} carries no distance`);
}
// Guide order matches the part definitions (barn -> garage -> shed).
assert.deepEqual(
  ids.filter((id) => id.startsWith('car-') && id !== 'car-install')
    .map((id) => id.slice(4)),
  CAR_PARTS.map((p) => p.id));
checks += 1;
ok(GUIDE_HINTS['car-tire'].includes('locked'), 'first part hint says the sedan is locked');
ok(GUIDE_HINTS['car-install'].includes('1295'), 'install hint sends you back to 1295');

// v1 saves (v1 order: board, loot, home, claim, build, morning, church, strip):
// every step keeps meaning the same beat.
for (const [v1, newId] of [[0, 'board'], [2, 'home'], [4, 'build'], [5, 'morning'], [6, 'church'], [7, 'strip']]) {
  const s = sanitizeGuideState({ v: 1, step: v1, owns: true });
  ok(GUIDE_STEPS[s.step].id === newId, `v1 step ${v1} is still ${newId}`);
}
const morningV1 = sanitizeGuideState({ v: 1, step: 5, armedDay: 2, owns: true });
ok(morningV1.step === 5 && GUIDE_STEPS[morningV1.step].id === 'morning', 'v1 morning is still morning');
ok(morningV1.armedDay === 2, 'armedDay survives the v1 migration');
ok(sanitizeGuideState({ v: 1, step: 8, owns: true }).step === GUIDE_STEPS.length,
  'v1 finished guide stays finished (objective line covers the sedan)');

// v2 saves (v2 order: board..build, car-tire..car-install, morning, church, strip):
// the sedan beats shift one later and morning moves to index 5.
for (const [v2, newId] of [[4, 'build'], [5, 'car-tire'], [6, 'car-battery'], [7, 'car-fuel'],
  [8, 'car-install'], [9, 'morning'], [10, 'church'], [11, 'strip']]) {
  const s = sanitizeGuideState({ v: 2, step: v2, owns: true });
  ok(GUIDE_STEPS[s.step].id === newId, `v2 step ${v2} remaps to ${newId}`);
  ok(s.step === ids.indexOf(newId), `v2 step ${v2} lands on the ${newId} index`);
}
const morningV2 = sanitizeGuideState({ v: 2, step: 9, armedDay: 3, owns: true });
ok(morningV2.step === 5 && morningV2.armedDay === 3, 'v2 morning remaps to 5 and keeps armedDay');
ok(sanitizeGuideState({ v: 2, step: 12, owns: true }).step === GUIDE_STEPS.length,
  'v2 finished guide stays finished');

// v3 saves are never shifted again.
ok(sanitizeGuideState({ v: GUIDE_STATE_VERSION, step: 5, owns: true }).step === 5
  && GUIDE_STEPS[5].id === 'morning', 'v3 morning step is stable');
ok(sanitizeGuideState({ v: GUIDE_STATE_VERSION, step: 6, owns: true }).step === 6
  && GUIDE_STEPS[6].id === 'car-tire', 'v3 car-tire step is stable');
ok(sanitizeGuideState({ v: GUIDE_STATE_VERSION, step: 9, armedDay: 3 }).armedDay === 3,
  'v3 armedDay kept');
ok(sanitizeGuideState(null).step === 0, 'no save starts at the board');
ok(sanitizeGuideState({ v: 1, step: 99 }).step === GUIDE_STEPS.length,
  'out-of-range step clamps to done');
ok(sanitizeGuideState({ v: 2, step: 99 }).step === GUIDE_STEPS.length,
  'out-of-range v2 step clamps to done');

console.log(`car_parts_guide PASS (${checks} checks)`);

// Car-parts guide beats: step order, hints, and the v1 -> v2 save
// migration that inserted them after 'build' without replaying or
// skipping morning/church/strip for anyone mid-guide.
import assert from 'node:assert';
import {
  GUIDE_STEPS, GUIDE_HINTS, GUIDE_STATE_VERSION, sanitizeGuideState,
} from '../../web/guided_start.js';
import { CAR_PARTS } from '../../web/starter_car.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

const ids = GUIDE_STEPS.map((s) => s.id);
assert.deepEqual(ids, [
  'board', 'loot', 'home', 'claim', 'build',
  'car-tire', 'car-battery', 'car-fuel', 'car-install',
  'morning', 'church', 'strip',
]);
checks += 1;
// Parts hunt fills the daylight after barricading, before morning.
ok(ids.indexOf('car-tire') === ids.indexOf('build') + 1, 'hunt starts after barricade');
ok(ids.indexOf('car-install') === ids.indexOf('morning') - 1, 'install before morning');
for (const step of GUIDE_STEPS) {
  ok(step.text.length > 0, `step ${step.id} has text`);
  ok((GUIDE_HINTS[step.id] || '').length > 0, `step ${step.id} has a hint`);
}
// Guide order matches the part definitions (barn -> garage -> shed).
assert.deepEqual(
  ids.filter((id) => id.startsWith('car-') && id !== 'car-install')
    .map((id) => id.slice(4)),
  CAR_PARTS.map((p) => p.id));
checks += 1;
ok(GUIDE_HINTS['car-tire'].includes('locked'), 'first part hint says the sedan is locked');
ok(GUIDE_HINTS['car-install'].includes('1295'), 'install hint sends you back to 1295');

// v1 saves: steps before the insertion are untouched...
for (const [v1, v2] of [[0, 0], [2, 2], [4, 4]]) {
  ok(sanitizeGuideState({ v: 1, step: v1, owns: true }).step === v2,
    `v1 step ${v1} stays ${v2}`);
}
// ...steps at/after it shift by the four inserted beats, armedDay kept.
const morning = sanitizeGuideState({ v: 1, step: 5, armedDay: 2, owns: true });
ok(morning.step === 9 && GUIDE_STEPS[morning.step].id === 'morning',
  'v1 morning is still morning');
ok(morning.armedDay === 2, 'armedDay survives migration');
ok(GUIDE_STEPS[sanitizeGuideState({ v: 1, step: 6, owns: true }).step].id === 'church',
  'v1 church is still church');
ok(GUIDE_STEPS[sanitizeGuideState({ v: 1, step: 7, owns: true }).step].id === 'strip',
  'v1 strip is still strip');
ok(sanitizeGuideState({ v: 1, step: 8, owns: true }).step === GUIDE_STEPS.length,
  'v1 finished guide stays finished (objective line covers the sedan)');
// v2 saves are never shifted again.
ok(sanitizeGuideState({ v: GUIDE_STATE_VERSION, step: 5, owns: true }).step === 5,
  'v2 car-tire step is stable');
ok(sanitizeGuideState({ v: GUIDE_STATE_VERSION, step: 9, armedDay: 3 }).armedDay === 3,
  'v2 armedDay kept');
ok(sanitizeGuideState(null).step === 0, 'no save starts at the board');
ok(sanitizeGuideState({ v: 1, step: 99 }).step === GUIDE_STEPS.length,
  'out-of-range step clamps to done');

console.log(`car_parts_guide PASS (${checks} checks)`);

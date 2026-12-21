// Game Bible Slice 2 — fail-forward walker (node).
// Runs the combined-failure cases for the outskirts/trap slice:
// hunter dead, hunter escaped, hunter caught; each with 0 chits, no car,
// empty pack and every important NPC dead. Every case must reach the same
// required discovery: "More are coming. One week." + the 7-day counter.
// Run: node tests/js/story_slice2_walker.mjs
import {
  walkSlice2AllCases, HUNTER_BREAK_LINE, WEEK_DAYS,
  SLICE2_WALKER_FAILURES,
} from '../../web/story_state.js';

const cases = walkSlice2AllCases();
let failed = 0;
console.log('STORY SLICE 2 FAIL-FORWARD WALKER');
console.log('failures in every case: chits=' + SLICE2_WALKER_FAILURES.chits
  + ' car=' + SLICE2_WALKER_FAILURES.car
  + ' wanted=' + SLICE2_WALKER_FAILURES.wanted
  + ' deadNPCs=' + SLICE2_WALKER_FAILURES.deadContacts.length);
for (const w of cases) {
  const status = w.ok ? 'PASS' : 'FAIL';
  if (!w.ok) failed++;
  console.log(`${status}  ${w.outcome.padEnd(7)} / ${w.route.padEnd(14)} beats=${w.steps.length}  beat=${w.beat}  discovery="${w.discovery.line}"  counter="${w.discovery.counter}"  deadline=day+${w.state.hunterDeadline - w.steps[w.steps.length - 1].day}`);
  if (w.mismatches.length) console.log('      mismatches: ' + w.mismatches.join('; '));
}
console.log(`required discovery: "${HUNTER_BREAK_LINE}" with ${WEEK_DAYS} days left`);
console.log(`story_slice2_walker: ${cases.length - failed}/${cases.length} combined-failure cases passed`);
if (failed) process.exit(1);

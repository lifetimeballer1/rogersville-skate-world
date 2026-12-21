// Game Bible Slice 3 — combined-failure walker (node).
// Runs the town / Hallow / power / 1205 chain with Della dead or hostile, all
// three council members dead or hostile, Nathan dead or hostile, wanted 5,
// 0 chits, no car, empty pack and no letter. Each case must reach 1205 home,
// restore and save town power, then open the mid game (glimpse -> sneak -> hide).
// Run: node tests/js/story_slice3_walker.mjs
import {
  walkSlice3AllCases, SLICE3_WALKER_FAILURES, SABOTAGE_NOTE_LINE, WATCHER_CARD,
  HOME_SITE, WATCHER_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, GENERATOR_SITE,
} from '../../web/story_state.js';
import { advanceMidLateStory, normalizeMidLateState, GLIMPSE_SITE } from '../../web/mid_late_arcs.js';
import { worstCaseReputation, contactDisposition } from '../../web/reputation_wanted.js';

const cases = walkSlice3AllCases();
const worst = worstCaseReputation();
const contacts = ['npc-della', 'npc-may-doss', 'npc-curtis-hale', 'npc-leon-ward', 'npc-nathan'];
const dispositions = Object.fromEntries(contacts.map((id) => [id, contactDisposition(worst, id)]));
let failed = 0;
console.log('STORY SLICE 3 FAIL-FORWARD WALKER');
console.log('failures in every case: chits=' + SLICE3_WALKER_FAILURES.chits
  + ' wanted=' + SLICE3_WALKER_FAILURES.wanted
  + ' letter=' + SLICE3_WALKER_FAILURES.letter
  + ' car=' + SLICE3_WALKER_FAILURES.car
  + ' deadNPCs=' + SLICE3_WALKER_FAILURES.deadContacts.length
  + ' hostileNPCs=' + SLICE3_WALKER_FAILURES.hostileContacts.length);
console.log('worst-case contacts: ' + contacts.map((id) => id + '=' + dispositions[id]).join(' '));
for (const w of cases) {
  const failCtx = {
    earlyDone: w.midReady, day: 3, wanted: 5, chits: 0, items: [],
    deadContacts: SLICE3_WALKER_FAILURES.deadContacts,
    hostileContacts: SLICE3_WALKER_FAILURES.hostileContacts,
  };
  let arc = advanceMidLateStory(normalizeMidLateState(), failCtx);
  const m1 = arc.state.mid;
  arc = advanceMidLateStory(arc.state, { ...failCtx, x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y });
  const m2 = arc.state.mid;
  arc = advanceMidLateStory(arc.state, { ...failCtx, x: HOME_SITE.x, y: HOME_SITE.y });
  const m3 = arc.state.mid;
  const midOk = m1 === 'glimpse' && m2 === 'sneak' && m3 === 'hide';
  const pass = w.ok && w.midReady && midOk;
  if (!pass) failed++;
  console.log(`${pass ? 'PASS' : 'FAIL'}  route=${w.route.padEnd(11)} della=${w.della.padEnd(7)} council=${w.council.padEnd(7)} beats=${w.steps.length}  early=${w.state.early}  beat=${w.beat}  power=${w.state.powerRestored}  letter=${w.state.letterHanded}  watcher=${w.state.hallowWatcherSeen}  mid=${m1}->${m2}->${m3}`);
  if (w.mismatches.length) console.log('      mismatches: ' + w.mismatches.join('; '));
  if (!midOk) console.log('      mid gate failed: ' + m1 + ' -> ' + m2 + ' -> ' + m3);
}
console.log(`required discoveries: watcher once (${WATCHER_CARD.title}), ${HOME_SITE.x},${HOME_SITE.y} home, power on (${SABOTAGE_NOTE_LINE.slice(0, 34)}...)`);
console.log(`sites: watcher=${WATCHER_SITE.x},${WATCHER_SITE.y} town=${TOWN_SITE.x},${TOWN_SITE.y} nathan=${NATHAN_SITE.x},${NATHAN_SITE.y} della=${DELLA_SITE.x},${DELLA_SITE.y} generator=${GENERATOR_SITE.x},${GENERATOR_SITE.y}`);
console.log(`story_slice3_walker: ${cases.length - failed}/${cases.length} combined-failure cases passed`);
if (failed) process.exit(1);

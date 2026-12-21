// Game Bible Slice 4 — combined-failure walker (node).
// Runs the Sam / Shepherds chain to the late arc in four outcomes (Sam dead,
// handed in, sent away, hidden) with Della, the council and every other town
// contact gone, 0 chits, no letter, no items and wanted 5. Each case must
// finish the mid arc, set kinship from the coat tag / boot prints, and open
// the late arc (seals -> checkpoints) without money, a key or a living NPC.
// Run: node tests/js/story_slice4_walker.mjs
import {
  walkSlice4AllCases, SLICE4_WALKER_FAILURES, SAM_CLUES, SAM_GATE, SHEPHERD_SEARCH_LINE,
} from '../../web/mid_late_arcs.js';

const cases = walkSlice4AllCases();
const contacts = SLICE4_WALKER_FAILURES.deadContacts;
let failed = 0;
console.log('STORY SLICE 4 FAIL-FORWARD WALKER');
console.log('failures in every case: chits=' + SLICE4_WALKER_FAILURES.chits
  + ' wanted=' + SLICE4_WALKER_FAILURES.wanted
  + ' letter=' + SLICE4_WALKER_FAILURES.letter
  + ' car=' + SLICE4_WALKER_FAILURES.car
  + ' deadContacts=' + contacts.length + ' (Della, council, Nathan, Sam, all gone)');
console.log('coat tag: ' + SAM_CLUES.coatTag + ' | gate=' + SAM_GATE.x + ',' + SAM_GATE.y);
for (const w of cases) {
  const ok = w.ok;
  if (!ok) failed++;
  console.log(`${ok ? 'PASS' : 'FAIL'}  sam=${w.mode.padEnd(9)} outcome=${w.state.outcome.padEnd(9)}`
    + ` samAlive=${w.state.samAlive} trust=${String(w.state.samTrust).padStart(3)}`
    + ` hide=${w.state.hideChoice.padEnd(9)} defense=${w.state.defenseChoice.padEnd(6)}`
    + ` mid=${w.steps.map((s) => s.mid).filter((m, i, a) => m !== a[i - 1]).join('>')}`
    + ` late=${w.lateOpened ? w.lateFrom + '>' + w.lateTo : 'no'}`
    + ` kinship=${w.state.kinshipKnown} secret=${w.state.prisonSecret} wanted=${w.state.wanted} chits=${w.state.chits} letter=${w.state.letter}`);
  if (w.mismatches.length) console.log('      mismatches: ' + w.mismatches.join('; '));
  if (!ok) console.log('      steps: ' + w.steps.map((s) => s.action || '-').join(' '));
}
console.log('search event: ' + SHEPHERD_SEARCH_LINE);
console.log(`story_slice4_walker: ${cases.length - failed}/${cases.length} combined-failure cases passed`);
if (failed) process.exit(1);

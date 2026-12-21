// Game Bible Slice 5 — combined-failure walker (node).
// Extends the combined-failure walker to the full end of the main story with
// everything gone: all town contacts dead (Nathan, Della, May, Curtis, Leon,
// Red, Sam, Pike and the hunter), wanted 5, 0 chits, empty pack, no keys and
// no letter. Runs the whole story for every resolve choice (confront, tell
// families, take a cut, leave) and proves the sandbox still runs after.
// Run: node tests/js/story_slice5_walker.mjs
import {
  walkSlice5AllCases, walkFullStoryAllChoices, SLICE5_WALKER_FAILURES,
  MAIN_DONE_OBJECTIVE, RUTH_DEATH, LEDGER_ENTRIES,
} from '../../web/mid_late_arcs.js';

let failed = 0;
console.log('STORY SLICE 5 FAIL-FORWARD WALKER (Tollmen and Ruth)');
console.log('failures in every case: chits=' + SLICE5_WALKER_FAILURES.chits
  + ' wanted=' + SLICE5_WALKER_FAILURES.wanted
  + ' letter=' + SLICE5_WALKER_FAILURES.letter
  + ' pack=' + SLICE5_WALKER_FAILURES.pack.length
  + ' keys=' + SLICE5_WALKER_FAILURES.keys.length
  + ' deadContacts=' + SLICE5_WALKER_FAILURES.deadContacts.length
  + ' (' + SLICE5_WALKER_FAILURES.deadContacts.map((id) => id.replace(/^npc-/, '')).join(', ') + ')');
console.log('ledger: ' + RUTH_DEATH.name + ' died ' + RUTH_DEATH.date + ' (before Eli arrived) | entries='
  + LEDGER_ENTRIES.map((e) => e.family + ' ' + e.charge + ' chits').join(', '));

const lateCases = walkSlice5AllCases();
for (const w of lateCases) {
  const pass = w.ok;
  if (!pass) failed++;
  console.log(`${pass ? 'PASS' : 'FAIL'}  late resolve=${w.resolveChoice.padEnd(8)} steps=${String(w.steps.length).padStart(2)}`
    + ` late=${w.state.late} mainDone=${w.state.mainDone} ledger=${w.state.ledgerFound} nathan=${w.state.nathanChoice}`
    + ` toldNathan=${w.state.toldNathanRuth} pike=${w.state.pikeStance} toll=${w.state.tollPath}`
    + ` wanted=${w.state.wanted} chits=${w.state.chits}`);
  if (w.mismatches.length) console.log('      mismatches: ' + w.mismatches.join('; '));
}

const fullCases = walkFullStoryAllChoices();
for (const w of fullCases) {
  const pass = w.ok;
  if (!pass) failed++;
  const early = w.steps.filter((s) => s.phase === 'early');
  const midLate = w.steps.filter((s) => s.phase === 'mid-late');
  console.log(`${pass ? 'PASS' : 'FAIL'}  full story resolve=${w.resolveChoice.padEnd(8)} totalSteps=${w.steps.length}`
    + ` early=${w.story.early}(${early.length}) midLate=${midLate.length}`
    + ` mid=${w.state.mid} late=${w.state.late} mainDone=${w.state.mainDone}`
    + ` letterHanded=${w.story.letterHanded} toldNathan=${w.state.toldNathanRuth}`
    + ` sandbox=${w.steps.some((s) => s.step === 'sandbox-after-done' && s.event === null) ? 'runs' : 'blocked'}`);
  if (w.mismatches.length) console.log('      mismatches: ' + w.mismatches.join('; '));
}
console.log('done objective: ' + MAIN_DONE_OBJECTIVE);
const total = lateCases.length + fullCases.length;
console.log(`story_slice5_walker: ${total - failed}/${total} combined-failure cases passed`);
if (failed) process.exit(1);

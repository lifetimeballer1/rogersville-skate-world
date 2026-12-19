import assert from 'node:assert';
import { BLUEPRINT_PICKUPS, nearestPickup, takePickup, normalizePickupState } from '../../web/blueprint_pickups.js';
assert.ok(BLUEPRINT_PICKUPS.some(p=>p.id==='workbench'));
const w=BLUEPRINT_PICKUPS.find(p=>p.id==='workbench');
assert.equal(nearestPickup(w.x,w.y).id,'workbench');
assert.equal(nearestPickup(w.x,w.y,['workbench'])?.id,'board_rack');
let r=takePickup({learned:[],taken:[],chits:0},'workbench');
assert.equal(r.learnedNow,true); assert.equal(r.taken.length,1);
r=takePickup({learned:['workbench'],taken:[],chits:0},'workbench');
assert.equal(r.chit,5); assert.equal(r.chits,5);
assert.deepEqual(normalizePickupState({learned:['workbench','x'],taken:['y']}),{learned:['workbench'],taken:[]});
console.log('blueprint_pickups PASS');

// Slice 4: all 11 blueprints spawn as pickups; each is takeable once.
assert.equal(BLUEPRINT_PICKUPS.length, 11);
for (const p of BLUEPRINT_PICKUPS) {
  assert.equal(nearestPickup(p.x, p.y, BLUEPRINT_PICKUPS.filter((q) => q.id !== p.id).map((q) => q.id))?.id, p.id, p.id + ' reachable');
  const t = takePickup({ learned: [], taken: [], chits: 0 }, p.id);
  assert.equal(t.ok, true); assert.equal(t.learnedNow, true);
  assert.equal(takePickup(t, p.id).ok, false, p.id + ' not retakeable');
}
console.log('blueprint_spawns PASS');

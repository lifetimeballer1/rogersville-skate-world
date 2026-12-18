import assert from 'node:assert';
import {sanitizeCorridor,fitScale,snapGrid,zoneCounts} from '../../web/layout_corridor.js';
assert.equal(snapGrid(11),12); assert.equal(fitScale([30,30],[10,10]),1.4);
const doc={zones:[{id:'homestead'}],landmarks:[{modelId:'base-house'},{modelId:'town-hall'}],
 placements:[{id:'a',zone:'homestead',modelId:'ranch-house',anchor:[0,0],footprint:[11,9]},
 {id:'b',zone:'homestead',modelId:'farmhouse',anchor:[0,0],footprint:[10,10]}]};
const out=sanitizeCorridor(doc,['ranch-house','base-house']);
assert.equal(out.placements.length,1); assert.deepEqual(out.placements[0].footprint,[12,10]);
assert.equal(out.landmarks.length,1); assert.equal(zoneCounts(out.placements).homestead,1);
console.log('layout_corridor PASS');

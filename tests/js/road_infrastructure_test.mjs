// Wave 6 Roads & Street Infrastructure verification test.
import assert from 'node:assert';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { MODEL_IDS } from '../../web/model_pack.js';
import { ROAD_INFRA_IDS, planRoadInfrastructure } from '../../web/road_infrastructure.js';

let checks = 0;
const ok = (cond, msg) => { checks++; assert.ok(cond, msg); };

const manifest = JSON.parse(readFileSync('models/manifest.json', 'utf8'));
const manifestById = new Map(manifest.models.map(m => [m.id, m]));

ok(ROAD_INFRA_IDS.length === 8, '8 street infrastructure GLBs registered');
for (const id of ROAD_INFRA_IDS) {
  const p = `models/${id}/${id}.glb`;
  ok(existsSync(p), `GLB exists: ${p}`);
  const bytes = statSync(p).size;
  ok(bytes > 10_000 && bytes <= 160_000, `${id} size ${(bytes/1024).toFixed(1)}KB within <=160KB mobile budget`);
  const rec = manifestById.get(id);
  ok(rec && rec.bytes === bytes, `${id} manifest entry matches byte size`);
  // Verify ink material exists in GLB JSON header
  const buf = readFileSync(p);
  const ln = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.subarray(20, 20 + ln).toString());
  ok((gltf.materials || []).some(m => m.name === 'ink'), `${id} has #14110F ink outline material`);
}

ok(MODEL_IDS.road && MODEL_IDS.road.utilityPole === 'road-utility-pole', 'MODEL_IDS.road wired');

// Deterministic planner check on synthetic town roads
const synthTown = {
  roads: [
    { highway: 'primary', pts: [[0, -630], [240, -630]] },
    { highway: 'residential', pts: [[40, -630], [40, -450]] },
    { highway: 'residential', pts: [[120, -630], [120, -450]] },
  ],
};
const plan = planRoadInfrastructure(synthTown, { spawn: [26, -630] });
ok(plan.utilityPole.length > 0, 'plans utility poles');
ok(plan.streetlight.length > 0, 'plans streetlights');
ok(plan.guardrail.length > 0, 'plans guardrails');
ok(plan.stopSign.length > 0, 'plans stop signs');
ok(plan.speedSign.length > 0, 'plans speed signs');
ok(plan.fireHydrant.length > 0, 'plans fire hydrants');
ok(plan.mailbox.length > 0, 'plans mailboxes');

// Verify web/game.js wires sidewalkMat, curbs/crosswalks, and createRoadInfrastructure
const gameSrc = readFileSync('web/game.js', 'utf8');
ok(gameSrc.includes('sidewalkMat'), 'game.js defines concrete sidewalkMat');
ok(gameSrc.includes('drawCrosswalk'), 'game.js draws downtown crosswalks');
ok(gameSrc.includes('createRoadInfrastructure'), 'game.js wires lazy-loaded street infrastructure');

console.log(`road_infrastructure_test PASS (${checks} checks)`);

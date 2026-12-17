// Mobile crash budget census: downtown/strip building triangles inside
// the mobile view radius must stay under budget (was 3.5-4.1M at 700 m).
import assert from 'node:assert';
import { readFileSync, existsSync } from 'node:fs';
import {
  LAYOUT_MOBILE_VIEW_RADIUS_M, LAYOUT_MOBILE_INK_RADIUS_M,
  LAYOUT_VIEW_RADIUS_M,
} from '../../web/layout_visual_consumer.js';

assert.ok(LAYOUT_MOBILE_VIEW_RADIUS_M <= 360, 'mobile radius capped');
assert.ok(LAYOUT_MOBILE_INK_RADIUS_M < LAYOUT_MOBILE_VIEW_RADIUS_M);
assert.ok(LAYOUT_VIEW_RADIUS_M > LAYOUT_MOBILE_VIEW_RADIUS_M, 'desktop unchanged');

const doc = JSON.parse(readFileSync('data/game/layout_corridor.json', 'utf8'));
function glbTris(id) {
  const p = `models/${id}/${id}.glb`;
  if (!existsSync(p)) return 0;
  const d = readFileSync(p);
  const ln = d.readUInt32LE(12);
  const j = JSON.parse(d.subarray(20, 20 + ln).toString());
  let t = 0;
  for (const m of j.meshes || []) for (const pr of m.primitives) {
    const a = j.accessors[pr.indices ?? pr.attributes.POSITION];
    t += Math.floor(a.count / 3);
  }
  return t;
}
const tris = {};
for (const p of doc.placements) tris[p.modelId] ??= glbTris(p.modelId);
for (const [name, x, y] of [['spawn', 26, -630], ['strip', 2196, -2446], ['downtown', 2300, -2600]]) {
  const near = doc.placements.filter(p =>
    Math.hypot(p.anchor[0] - x, p.anchor[1] - y) <= LAYOUT_MOBILE_VIEW_RADIUS_M);
  const total = near.reduce((n, p) => n + tris[p.modelId], 0);
  console.log(name, near.length, 'buildings', total, 'tris');
  assert.ok(total < 1_200_000, `${name} mobile building tris ${total} over budget`);
}
console.log('mobile_crash_budget PASS');

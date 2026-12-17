// QA route audit (road graph): 1295 -> 1205 -> church (51 Turner Lindsey)
// -> strip. Companion to docs/QA_ROUTE_1295_1205_CHURCH_STRIP.md.
// Run: node tests/js/qa_route_1295_1205_church_strip_test.mjs
// Known bugs use xfail(): they must keep failing until fixed, then this
// file fails loudly so the xfail (and the report) gets updated.
import assert from 'node:assert';
import fs from 'node:fs';
import { createRoadRouter } from '../../web/road_route.js';
import { START_1295, HOME_1205 } from '../../web/start_route.js';

const town = JSON.parse(fs.readFileSync(new URL('../../town.json', import.meta.url), 'utf8'));
const router = createRoadRouter(town.roads);

const CHURCH_51 = { x: 1108, y: -1091 }; // glb/authored/umc-51-turner-lindsey centroid
const STRIP = { x: 2180, y: -2650 };     // pois.json strip / strip base site centre

function xfail(label, fn) {
  try { fn(); } catch (e) { console.log(`XFAIL ${label}: ${e.message}`); return; }
  throw new Error(`XPASS ${label}: known bug fixed - remove the xfail and update the QA report`);
}

function leg(from, to, expectM, tolM, label) {
  const r = router.route(from, to);
  assert.equal(r.road, true, `${label}: must route on roads, not straight-line fallback`);
  assert.ok(Math.abs(r.distance - expectM) <= tolM,
    `${label}: road distance ${r.distance.toFixed(0)} m, expected ${expectM}+/-${tolM}`);
  console.log(`PASS ${label}: ${r.distance.toFixed(0)} m road, snap ${r.snapStart.dist.toFixed(1)}/${r.snapEnd.dist.toFixed(1)} m`);
  return r;
}

const day1 = leg(START_1295, HOME_1205, 152, 15, '1295->1205');
leg(HOME_1205, CHURCH_51, 1218, 40, '1205->church51');
leg(CHURCH_51, STRIP, 2411, 60, 'church51->strip');
leg(HOME_1205, STRIP, 3629, 80, '1205->strip direct');

// The driven corridor must not pass through a building footprint. Sample
// every ~2 m; the church leg legitimately ends inside the church polygon
// (anchor = centroid), so stop sampling 25 m short of that endpoint.
function pointInPoly(p, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j];
    if ((a[1] > p.y) !== (b[1] > p.y) && p.x < (b[0] - a[0]) * (p.y - a[1]) / (b[1] - a[1]) + a[0]) inside = !inside;
  }
  return inside;
}
function assertCorridorClear(route, label, trimEndM = 0, trimStartM = 0) {
  const pts = route.path;
  let travelled = 0;
  const total = route.distance;
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i];
    const segLen = Math.hypot(b.x - a.x, b.y - a.y);
    const steps = Math.max(1, Math.floor(segLen / 2));
    for (let s = 0; s < steps; s++) {
      const at = travelled + segLen * s / steps;
      if (at > total - trimEndM) { console.log(`PASS ${label}: corridor clear of building footprints`); return; }
      if (at < trimStartM) continue;
      const p = { x: a.x + (b.x - a.x) * s / steps, y: a.y + (b.y - a.y) * s / steps };
      for (const bld of town.buildings) {
        const xs = bld.pts.map(q => q[0]), ys = bld.pts.map(q => q[1]);
        if (p.x < Math.min(...xs) || p.x > Math.max(...xs) || p.y < Math.min(...ys) || p.y > Math.max(...ys)) continue;
        assert.ok(!pointInPoly(p, bld.pts), `${label}: path enters ${bld.id} at ${p.x.toFixed(0)},${p.y.toFixed(0)}`);
      }
    }
    travelled += segLen;
  }
  console.log(`PASS ${label}: corridor clear of building footprints`);
}
assertCorridorClear(day1, '1295->1205');
assertCorridorClear(router.route(HOME_1205, CHURCH_51), '1205->church51', 25);
assertCorridorClear(router.route(CHURCH_51, STRIP), 'church51->strip', 0, 25);

// Known bug: road_route graph edges are one-way along each polyline
// (addEdge(prev, i) only); the 7 m join edges mask it on dense vertices,
// so long segments make routes asymmetric. church<->strip differs by
// ~36 m, church-landmark<->redrock by ~131 m at audit time.
xfail('route symmetry church51<->strip within 5 m', () => {
  const fwd = router.route(CHURCH_51, STRIP).distance;
  const back = router.route(STRIP, CHURCH_51).distance;
  assert.ok(Math.abs(fwd - back) <= 5, `fwd ${fwd.toFixed(0)} m vs back ${back.toFixed(0)} m`);
});
xfail('route symmetry 1205<->strip within 5 m', () => {
  const fwd = router.route(HOME_1205, STRIP).distance;
  const back = router.route(STRIP, HOME_1205).distance;
  assert.ok(Math.abs(fwd - back) <= 5, `fwd ${fwd.toFixed(0)} m vs back ${back.toFixed(0)} m`);
});

console.log('qa_route_1295_1205_church_strip PASS (with xfails above)');

// Headless tests for the Lee St house front door (web/base_house_site.js):
// swings OUT only, animates toward its target, collider follows state.
// Run: node tools/test_house_door.mjs
import * as THREE from '../web/three.module.js';
import { createBaseHouseSite } from '../web/base_house_site.js';

let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

const house = createBaseHouseSite({ THREE, groundHeight: () => 0 });
const cam = { x: 0, y: 0, z: 0 };
const hasDoorCollider = () => house.getColliders().some(c => c.id === 'front_door');

function leafCenterX() {
  house.root.updateMatrixWorld(true);
  const leaf = house.root.getObjectByName('front_door_leaf');
  const p = new THREE.Vector3();
  leaf.getWorldPosition(p);
  return p.x;
}

ok(house.isDoorOpen() === true, 'door starts open');
ok(!hasDoorCollider(), 'open door has no collider (walk-in gap)');
house.updateLod(cam, 1 / 60);
const openAngle = house.doorAngleNow();
ok(openAngle <= -1.7, `open angle swings outward (got ${openAngle.toFixed(2)})`);
const openLeafX = leafCenterX();

ok(house.setDoorOpen(false).ok, 'close the door');
ok(hasDoorCollider(), 'closed door collider blocks the gap');
// Ease back to closed over frames; never swings inward past 0.
let prev = house.doorAngleNow(), inward = false, monotonic = true;
for (let i = 0; i < 40; i++) {
  house.updateLod(cam, 1 / 60);
  const a = house.doorAngleNow();
  if (a > 0.0001) inward = true;
  if (a < prev - 1e-9) monotonic = false;
  prev = a;
}
ok(!inward, 'leaf never swings inward (angle stays <= 0)');
ok(monotonic && Math.abs(house.doorAngleNow()) < 0.01, 'leaf eases fully closed');
const closedLeafX = leafCenterX();
ok(openLeafX > closedLeafX + 0.3,
  `open leaf sits east/outside closed leaf (${openLeafX.toFixed(2)} > ${closedLeafX.toFixed(2)})`);

ok(house.setDoorOpen(true).ok && !hasDoorCollider(), 'reopen clears the collider');
ok(house.barricade('front_door').ok, 'barricade the door');
ok(house.setDoorOpen(true).ok === false && hasDoorCollider(), 'barricaded door refuses to open, collider on');
house.updateLod(cam, 1);
ok(house.doorAngleNow() === 0, 'barricaded door leaf rests closed');

console.log(fails ? `\n${fails} FAIL` : '\nALL PASS');
process.exit(fails ? 1 : 0);

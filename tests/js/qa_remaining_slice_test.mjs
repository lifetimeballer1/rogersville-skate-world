import assert from 'node:assert';
import { HOME_1205_HOUSE_SPEC, staticCollisionRects, doorRect } from '../../web/base_house_site.js';
import { GUIDE_STEPS, GUIDE_DESTINATIONS } from '../../web/guided_start.js';
import { createBlueprintPickupMarkers, BLUEPRINT_PICKUPS } from '../../web/blueprint_pickups.js';
assert.equal(HOME_1205_HOUSE_SPEC.siteId, 'turner-1205-white-house');
assert.deepEqual(HOME_1205_HOUSE_SPEC.door_scene, [153, -683]);
assert.ok(staticCollisionRects(HOME_1205_HOUSE_SPEC).every(r => r.x0 > 100 && r.x1 < 200));
assert.deepEqual([doorRect(HOME_1205_HOUSE_SPEC).x0, doorRect(HOME_1205_HOUSE_SPEC).y0], [152.9, -683.66]);
assert.deepEqual(GUIDE_STEPS.slice(-2).map(s=>s.id), ['church','strip']);
assert.equal(GUIDE_DESTINATIONS.church.x, 1065); // west of Turner Lane, not in it
// Minimal THREE stub: markers clone the new loot-toolbox template only.
class G { constructor(){this.children=[];} add(c){this.children.push(c);} clone(){ const g=new G(); g.position={set(x,y,z){this.x=x;this.y=y;this.z=z;}}; return g; } }
const markers = createBlueprintPickupMarkers({ THREE:{Group:G}, scene:new G(), template:new G(), groundHeight:()=>3, taken:['workbench'] });
assert.equal(markers.visibleIds().length, BLUEPRINT_PICKUPS.length - 1);
markers.refresh(BLUEPRINT_PICKUPS.map(p=>p.id));
assert.equal(markers.visibleIds().length, 0);
console.log('qa_remaining_slice PASS');

// Physical blueprint pickups: thematic spots, permanent learning.
// Pure logic; game.js renders prompt/toast and persists flags.blueprints.
import { BLUEPRINTS, learnBlueprint } from './start_route.js';
import { collapseStaticClone } from './static_batch.js';
export const PICKUP_RADIUS_M = 4;
export const BLUEPRINT_PICKUPS = Object.freeze(BLUEPRINTS.filter(b=>b.at).map(b=>Object.freeze({
  id:b.id, name:b.name, foundAt:b.foundAt, x:b.at.x, y:b.at.y, radius:PICKUP_RADIUS_M,
  visual:'loot-toolbox', // new pack id only
})));
export function nearestPickup(x,y,taken=[]) {
  let best=null;
  for (const p of BLUEPRINT_PICKUPS) {
    if (taken.includes(p.id)) continue;
    const d=Math.hypot(p.x-x,p.y-y);
    if (d<=p.radius && (!best||d<best.distance)) best={...p,distance:d};
  }
  return best;
}
export function takePickup(state,id) {
  const s={learned:[...(state?.learned||[])],taken:[...(state?.taken||[])],chits:state?.chits||0};
  if (!BLUEPRINT_PICKUPS.some(p=>p.id===id)) return {...s,ok:false,reason:'unknown'};
  if (s.taken.includes(id)) return {...s,ok:false,reason:'taken'};
  const r=learnBlueprint(s.learned,id);
  s.learned=r.learned; s.taken.push(id); s.chits+=r.chit;
  return {...s,ok:true,learnedNow:r.learnedNow,chit:r.chit,
    message:r.learnedNow?`Blueprint learned: ${id.replaceAll('_',' ')}`:`Duplicate blueprint: +${r.chit} chits`};
}
export function normalizePickupState(raw) {
  const valid=new Set(BLUEPRINT_PICKUPS.map(p=>p.id));
  return { learned:[...new Set((raw?.learned||[]).filter(id=>valid.has(id)))],
           taken:[...new Set((raw?.taken||[]).filter(id=>valid.has(id)))] };
}

// Rendered new-asset toolbox at each untaken pickup. Template is the
// models/loot-toolbox GLB clone; no old stand-in is spawned if it is absent.
export function createBlueprintPickupMarkers({ THREE, scene, template, groundHeight, taken = [] }) {
  const group = new THREE.Group(); group.name = 'blueprint-pickups';
  const byId = new Map();
  if (template && typeof template.clone === 'function') {
    for (const p of BLUEPRINT_PICKUPS) {
      const m = collapseStaticClone(template.clone(true)); m.name = 'blueprint-' + p.id;
      const gy = groundHeight ? groundHeight(p.x, p.y) : 0;
      m.position.set(p.x, Number.isFinite(gy) ? gy : 0, -p.y);
      m.visible = !taken.includes(p.id); group.add(m); byId.set(p.id, m);
    }
  }
  if (scene) scene.add(group);
  let takenSet = new Set(taken);
  return { group,
           refresh(takenNow = []) {
             takenSet = new Set(takenNow);
             for (const [id,m] of byId) m.visible = !takenSet.has(id);
           },
           update(x, y, radiusM = 220) {
             for (const p of BLUEPRINT_PICKUPS) {
               const m = byId.get(p.id);
               if (!m) continue;
               m.visible = !takenSet.has(p.id) && Math.hypot(p.x - x, p.y - y) <= radiusM;
             }
           },
           visibleIds: () => [...byId].filter(([,m])=>m.visible).map(([id])=>id) };
}

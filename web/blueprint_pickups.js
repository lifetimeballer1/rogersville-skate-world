// Physical blueprint pickups: thematic spots, permanent learning.
// Pure logic; game.js renders prompt/toast and persists flags.blueprints.
import { BLUEPRINTS, learnBlueprint } from './start_route.js';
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

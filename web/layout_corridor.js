// Layout A — Homestead Corridor (pure logic, no THREE).
// Actual Rogersville roads stay exact (town.json is never edited here);
// building placement is close to the real footprint, not exact, and every
// placement carries a modular contract so an edited new-asset GLB still
// fits: ground-centre pivot, footprint snapped to the 2 m grid, uniform
// scale clamped to [0.7, 1.4] against the model's nominal footprint,
// 1 m clearance ring. Only modeled new-pack ids may spawn; ref-only ids
// are rejected, never substituted with old assets.
export const GRID_M = 2;
export const SCALE_MIN = 0.7, SCALE_MAX = 1.4, CLEARANCE_M = 1;
export const ZONES = Object.freeze([
  { id:'homestead', name:'Turner Lindsey Homestead', order:0, propSpacingM:[25,60], risk:1 },
  { id:'farm-belt', name:'South Farm Belt', order:1, propSpacingM:[20,50], risk:2 },
  { id:'strip-downtown', name:'US-72 Strip / Downtown', order:2, propSpacingM:[8,15], risk:3 },
  { id:'lake-shallows', name:'East / Lake Shallows', order:3, propSpacingM:[20,50], risk:3 },
  { id:'north-woods', name:'North Woods / County 92', order:4, propSpacingM:[25,60], risk:3 },
]);
export const REF_ONLY = Object.freeze(['auto-parts-store','bluebird-fuel-and-mart','broken-span-bridge','casa-rosita','cemetery-gate','corner-pocket-billiards','creekbank-winery','farmhouse','hearthstone-pizza','hometown-fuel','north-gate-checkpoint','route-72-grill','shoals-family-dental','sports-complex-fieldhouse','town-hall']);
export const snapGrid = v => Math.max(GRID_M, Math.round(v/GRID_M)*GRID_M);
export function fitScale(footprint, nominal){
  if(!footprint||!nominal||nominal[0]<=0||nominal[1]<=0) return null;
  const s = Math.min(footprint[0]/nominal[0], footprint[1]/nominal[1]);
  return Math.min(SCALE_MAX, Math.max(SCALE_MIN, s));
}
export function sanitizeCorridor(doc, modeledIds){
  const out={zones:[],landmarks:[],placements:[],mapClearBoxes:[],rejected:[]};
  if(!doc||typeof doc!=='object'){out.rejected.push({id:null,reason:'not-an-object'});return out;}
  const modeled = modeledIds ? new Set(modeledIds) : null;
  const zoneIds = new Set(ZONES.map(z=>z.id));
  out.zones = ZONES.filter(z=>(doc.zones||[]).some(d=>d&&d.id===z.id));
  for(const p of doc.placements||[]){
    const bad = !p||!zoneIds.has(p.zone)||!Array.isArray(p.anchor)||!Array.isArray(p.footprint)
      || REF_ONLY.includes(p.modelId) || (modeled && !modeled.has(p.modelId));
    if(bad){out.rejected.push({id:p&&p.id||null,reason:'invalid-or-ref-only'});continue;}
    out.placements.push({...p, footprint:[snapGrid(p.footprint[0]),snapGrid(p.footprint[1])],
      contract:{pivot:'ground-centre',gridM:GRID_M,clearanceM:CLEARANCE_M,scaleClamp:[SCALE_MIN,SCALE_MAX]}});
  }
  out.landmarks=(doc.landmarks||[]).filter(l=>l&&!REF_ONLY.includes(l.modelId)&&(!modeled||modeled.has(l.modelId)));
  // Clear-only boxes: cut old Blender-map mass at a site whose placement
  // moved (e.g. church out of Turner Lane); they spawn nothing.
  out.mapClearBoxes=(doc.mapClearBoxes||[]).filter(b=>b&&Array.isArray(b.anchor)
    &&Array.isArray(b.footprint)&&Number.isFinite(b.yaw))
    .map(b=>({...b,footprint:[snapGrid(b.footprint[0]),snapGrid(b.footprint[1])]}));
  return out;
}
export function zoneCounts(placements){
  const c={}; for(const p of placements||[]) c[p.zone]=(c[p.zone]||0)+1; return c;
}

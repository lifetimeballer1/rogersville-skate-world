// Pruner: old buildings/cars/props never spawn. New models/<id> pack only.
// Blender map keeps terrain, actual roads, water, vegetation, bridges;
// old building/car/prop layers baked into it are hidden before instancing.
export const OLD_MAP_LAYER = /^(?:Tier1_Rogersville_Buildings|Tier1_Steeple|Tier2_|Downtown_(?!Tree|BC_|CV_Crepe|CV_Flower)|Lot\w+_Details|Dressing_Details|US72TailsProps(?:_Details)?|AF001_|Arch_|Imp_Car(?:_|$)|Imp_Vehicle)/;
export const PROTECTED_MAP_LAYER = /Terrain|Roads?_|Sidewalk|Curb|Bridge|Water|Tree|Bush|Shrub|Flower|Crepe|Myrtle|Grass|Leaf|Trunk|Canopy|Snag/i;
export function isOldMapName(name) {
  return !!name && OLD_MAP_LAYER.test(name) && !PROTECTED_MAP_LAYER.test(name);
}
export function pruneBlenderMap(map) {
  const stats = { meshes: 0, hiddenMeshes: 0, hiddenTriangles: 0, byLayer: {} };
  if (!map || typeof map.traverse !== 'function') return stats;
  const hide = [];
  map.traverse(o => {
    if (!o.isMesh) return;
    stats.meshes++;
    let n = o, hit = null;
    while (n && n !== map.parent) {
      if (isOldMapName(n.name)) { hit = n.name; break; }
      if (n.name && PROTECTED_MAP_LAYER.test(n.name)) break;
      n = n.parent;
    }
    if (hit) { hide.push(o); stats.byLayer[hit] = (stats.byLayer[hit] || 0) + 1; }
  });
  for (const o of hide) {
    o.visible = false;
    stats.hiddenMeshes++;
    const g = o.geometry;
    if (g) stats.hiddenTriangles += Math.floor((g.index ? g.index.count : (g.getAttribute?.('position')?.count || 0)) / 3);
  }
  return stats;
}

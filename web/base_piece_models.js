// Drop-in node contracts for the buildable base-piece GLBs.
//
// Each spec in models/specs/base-<name>.md names three nodes for its merged
// ink-and-paint model: the root node <Prefix>_Root, the painted mesh
// <Prefix>_Paint and the ink shell <Prefix>_ink (same layout as the merged
// models/base-fence/base-fence.glb: BaseFence_Root, BaseFence_Paint,
// BaseFence_ink). A dropped-in GLB that misses any of them is rejected so the
// old stand-in stays; two meshes also keep the piece at two draw calls instead
// of shipping a multi-material legacy mesh per placed piece.
//
// Model ids come from MODEL_IDS.base in web/model_pack.js; the names below are
// copied verbatim from the specs, not invented.
//
// Exception: base-door is the house-kit door GLB, authored as separate part
// meshes (no merged Paint/ink pair) so web/doors.js can hinge the leaf nodes
// open. Its contract names the root, a frame node and leaf nodes that must
// exist for that split; a door GLB without them is rejected and the hinged
// placeholder stays.

export const BASE_PIECE_NODE_NAMES = Object.freeze({
  'base-gate': Object.freeze(['BaseGate_Root', 'BaseGate_Paint', 'BaseGate_ink']),
  'base-workbench': Object.freeze(['BaseWorkbench_Root', 'BaseWorkbench_Paint', 'BaseWorkbench_ink']),
  'base-garden-plot': Object.freeze(['BaseGardenPlot_Root', 'BaseGardenPlot_Paint', 'BaseGardenPlot_ink']),
  'base-board-rack': Object.freeze(['BaseBoardRack_Root', 'BaseBoardRack_Paint', 'BaseBoardRack_ink']),
  'base-campfire': Object.freeze(['BaseCampfire_Root', 'BaseCampfire_Paint', 'BaseCampfire_ink']),
  'base-bedroll': Object.freeze(['BaseBedroll_Root', 'BaseBedroll_Paint', 'BaseBedroll_ink']),
  'base-stash': Object.freeze(['BaseStash_Root', 'BaseStash_Paint', 'BaseStash_ink']),
  'base-water-collector': Object.freeze(['BaseWaterCollector_Root', 'BaseWaterCollector_Paint', 'BaseWaterCollector_ink']),
  'base-barricade': Object.freeze(['BaseBarricade_Root', 'BaseBarricade_Paint', 'BaseBarricade_ink']),
  'base-beacon': Object.freeze(['BaseBeacon_Root', 'BaseBeacon_Paint', 'BaseBeacon_ink']),
  'base-fence': Object.freeze(['BaseFence_Root', 'BaseFence_Paint', 'BaseFence_ink']),
  'base-door': Object.freeze(['BaseDoor_Root', 'BaseDoor_Header', 'BaseDoor_Jamb_L', 'BaseDoor_Plank_01', 'BaseDoor_Latch_Knob']),
});

export function basePieceContractNodes(id) {
  return BASE_PIECE_NODE_NAMES[id] || null;
}

export function sceneNodeNames(scene) {
  const names = new Set();
  if (!scene || typeof scene.traverse !== 'function') return names;
  scene.traverse((o) => {
    if (o && typeof o.name === 'string' && o.name) names.add(o.name);
  });
  return names;
}

export function checkBasePieceContract(id, scene) {
  const expected = BASE_PIECE_NODE_NAMES[id];
  if (!expected) return { ok: true, expected: [], missing: [] };
  const names = sceneNodeNames(scene);
  const missing = expected.filter((n) => !names.has(n));
  return { ok: missing.length === 0, expected: [...expected], missing };
}

// One cache entry per template scene so repeated base rebuilds do not traverse
// a large GLB again. Results depend on the id's contract, so keep a Map per id.
const contractCache = new WeakMap();

function cachedContract(id, scene) {
  let byId = contractCache.get(scene);
  if (!byId) {
    byId = new Map();
    contractCache.set(scene, byId);
  }
  let result = byId.get(id);
  if (!result) {
    result = checkBasePieceContract(id, scene);
    byId.set(id, result);
  }
  return result;
}

/**
 * Resolve a loaded template for a base-piece model id and enforce its node
 * contract. Returns null when the model is absent, unlisted, or drifted; the
 * caller then keeps the old builder/stand-in. `allowBaseFallback` keeps the
 * existing behaviour for material tiers: a missing tier variant falls back to
 * the tier-1 template. Pass false when the tier file must be exact.
 */
export function resolveBasePieceTemplate({ modelPack, id, tier = 1, allowBaseFallback = true } = {}) {
  if (!modelPack || !id) return null;
  const t = Math.round(Number(tier) || 1);
  let tpl = null;
  if (t >= 2 && typeof modelPack.peekTier === 'function') tpl = modelPack.peekTier(id, t);
  if (!tpl && allowBaseFallback && typeof modelPack.peek === 'function') tpl = modelPack.peek(id);
  if (!tpl) return null;
  const check = cachedContract(id, tpl);
  if (!check.ok) {
    if (typeof modelPack.warn === 'function') {
      modelPack.warn(id, 'missing nodes: ' + check.missing.join(', '));
    }
    return null;
  }
  return tpl;
}

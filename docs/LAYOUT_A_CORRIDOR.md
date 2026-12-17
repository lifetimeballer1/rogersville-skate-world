# Layout A — Homestead Corridor
Actual Rogersville roads are exact and read-only (`town.json` untouched).
Building placement is close, not exact: centroid of the real footprint,
facing nearest road segment, footprint snapped to 2m modular grid.
New assets only: every `modelId` is a modeled GLB in `models/manifest.json`;
ref-only assets spawn nothing.
Editable-fit contract: keep ground-centre pivot; nominal footprint within
0.7–1.4 uniform scale of snapped footprint; 1m clearance ring. Editing a
model inside that contract needs no placement changes.
Zones/density: homestead 25–60m props, farm 20–50m, strip 8–15m,
lake 20–50m, north woods 25–60m. Landmarks authored along corridor:
1295 spawn → 1205 base → church → Redrock/Vault/Archive/Gym.
Regenerate: `python3 tools/build_layout_corridor.py`
Runtime: `web/layout_corridor.js` sanitizes/rejects ref-only; game loads
data to `__rsw.layoutCorridor`.
Visual consumer (`web/layout_visual_consumer.js`, stacked on PR #152):
spawns every placement whose new GLB loaded — template measured at boot
(bbox ground-centre pivot + nominal footprint, uniform scale clamped
0.7–1.4), meshes merged per material, one InstancedMesh per model part,
instance set distance-selected to 700m around the player in `frame`.
No duplicates: active placements suppress the old town record with the
same id in the procedural town and cut old building geometry (never
roads/terrain) in the merged Blender map; missing/ref-only models spawn
nothing and the old building stays. Landmarks are not spawned here
(base-1205 + church/Redrock/Vault/Archive/Gym stay with the base-house /
building-override systems). Old colliders stay. Debug:
`__rsw.layoutVisual.debug()`, `__rsw.layoutRemoval`.
Scale audit (real GLBs): 1,538/2,536 placements hit the 0.7/1.4 clamp
(pool pick ignores nominal size; self-storage nominal is 41x21m) —
visible in `debug().scaleClamped`; fixing pool/footprint matching is a
data slice, not a consumer change.
Not yet verified: phone ride 1295→1205 and downtown frame rate (700m set
is ~44 buildings at spawn, ~402 / ~4.2M tris downtown before the old
building cut is credited), yaw facing on real models.

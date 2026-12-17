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
0.7–1.4), meshes merged per material (flat-colour material sets such as
ranch-house/orchard-coop-stand's 11 materials merge to one exact
vertex-coloured part; textured paint and ink stay separate).
Culling/perf lane: instancing is per model part per 150m spatial cell
with `frustumCulled=true` and a computed bounding sphere per cell, so
three culls cells against the camera frustum and the ±48m shadow
camera; `update(player)` in `frame` only toggles cell visibility
(700m distance set, ink outline part dropped past 260m where the
~30mm shell is sub-pixel in fog). Matrices are written once and on
ground-authority reseat, never per focus move. Before this lane one
whole-town InstancedMesh per part with `frustumCulled=false` submitted
every downtown building within 700m (~388 buildings, ~4.12M tris from
real GLB counts) to main + shadow passes (~8.23M tris); cell/frustum/
ink simulation on the real placements puts a downtown view at
~0.8–1.7M submitted tris depending on heading (draws rise from 38 to
~100–200 cell meshes; town total is already ~1,400 calls). Headless
estimate only — phone downtown fps still not verified.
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

Driveways/signs/cars lane (branch `lane-driveways-signs-cars-layout-a`,
own PR, no merge): `data/game/placement.json` regenerated from the same
hooks -- 184 street signs with verbatim road names (runtime text atlas,
147 unique names, both blade faces read), 196 parked cars each carrying
a deterministic new-asset `model_id` (sedan 68, pickup 48, farm-pickup
32, suv 28, trail-suv 17, prop-burned-car 3; county roads skew
farm/trail, highway pool has taxi/police), 374 full driveways from the
actual road end to the building end (252 concrete / 122 gravel by
length, 2,035 ground segments, road-end flare). Consumer
(`web/placement_consumer.js`) instances the car GLBs per model part,
distance-selected to 700 m, scaled to the record footprint with the
collider = scaled visible footprint; a missing GLB spawns nothing and
gets no collider. Clearances: signs/cars out of the Lee lot (30 m) and
1205 claim lot (20 m), cars out of the 1295 spawn (12 m); driveways at
1295/1205 exempt (the actual shared/1205 drives are the Day-1 look).
The layer now stays visible over the Blender map like the Layout A
buildings (previously hidden there, so invisible in the shipped build);
possible duplication against hand-detailed Blender lot cars/signs and
phone visual/frame-rate are not yet verified.
Not yet verified: phone ride 1295→1205, downtown frame rate on a real
phone (700m set is ~52 buildings at spawn; downtown estimate above),
yaw facing on real models, vertex-colour roughness flattening look.

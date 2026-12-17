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
data to `__rsw.layoutCorridor` (visual consumer is next slice, existing
building overrides remain the active visual layer — no duplicates spawned).

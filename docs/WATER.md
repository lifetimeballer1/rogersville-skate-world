# Water lane — actual creek/river geometry

## What was wrong

- The Blender map only carries OSM water **polygons** (`Water_Wheeler_Lake`
  in `src/rogersville_world/blender_scene.py`). Creek/river centrelines
  (First Creek, Weaver Branch, Neeley Branch, 35 streams) had no geometry
  in the shipped map.
- The procedural fallback drew every water line as one flat 12 m ribbon
  draped per-vertex onto the DEM (so it climbed valley sides), then hid it
  with the rest of the procedural town when the Blender map loaded.
- `scripts/export_web_town.py` stripped record identity: `town.json` water
  was bare polylines, so the game could not tell a river from a ditch.

## What this lane does

- Exporter keeps `{id, kind, water, name, pts}` per record (points byte-
  identical to before; roads/buildings/elevation untouched).
- `web/water_geometry.js` builds real channel geometry from the mapped
  centrelines/shorelines: resampled stations, five-point cross-section
  (outer bank on real ground → water edge → bed → water edge → outer
  bank), a smoothed slope-clamped water level below the banks, tapered
  ends. Ponds get one flat level in their basin plus a bank skirt.
  43 records, ~28.2 km of channel, 8,456 water + 33,664 bank triangles,
  2 draw calls, ~60 ms build on the DEM.
- The layer (`water-geometry` group) is excluded from the townMeshes hide
  set, so creeks survive the Blender map loading, and it rebuilds on every
  ground-authority upgrade (DEM → baked grid → terrain mesh) so banks stay
  seated on the visible ground. Probe: `window.__rsw.water`.
- Visual dressing clearance now follows channel width (river 9.5 m,
  stream 4.5 m from centreline) instead of a flat 2.5 m.

## Big named rivers (2026-12-19)

Elk River, Tennessee River and Second Creek never entered the records
above: none of their centrelines reaches the town corridor or the
terrain rect (measured against OSM: Tennessee centreline ~2.0 km
south-west of the terrain rect, Elk ~2.3 km south-east, Second Creek
~2.8 km west), so the corridor centroid rule dropped them whole, and
Wheeler Lake existed only as the Blender map's polygon (no mist, no
splash, nothing if the map layer is absent).

`build_river_water()` in `scripts/build_world_data.py` now appends their
real OSM reaches from the wider snapshot (`data/rogersville_osm.json`;
centreline ids/geometry re-verified against live Overpass 2026-12-19):

- Tennessee River `osm/way/163537193`, Elk River `osm/way/1064487530`,
  Second Creek `osm/way/653194467` (2 runs) + `osm/way/653194479` —
  centrelines clipped to the backdrop rect (the shipped road-data bbox,
  so `town.bounds` cannot grow), Douglas-Peucker 8 m, `scope: backdrop`.
  In-backdrop lengths: Tennessee ~6.2 km, Elk ~4.5 km, Second ~16.5 km.
- Wheeler Lake `osm/relation/1744778` — the Tennessee impoundment
  shoreline ring clipped to `TERRAIN_RECT` (same clip as the Blender
  `Water_Wheeler_Lake`), ~0.54 km² in the south-west lake arm,
  `scope: terrain`. Only this ring enters the terrain; the rest of the
  relation is backdrop lake the Blender clip also excludes.

Rendering: impounded Tennessee/Elk ribbons (240 m / 160 m) and the
Wheeler surface pin to `level: -32.25`, just under the Blender lake
plane (-32.1), because the DEM under them is lakebed (~-35.9) and a
bed-following surface would bury itself. Second Creek is free-flowing
in its upper reach, so it keeps the DEM-following channel at 20 m.
Area rings now ear-clip triangulate (a centroid fan flooded land on
the concave lake arm) and skirt along outward edge normals. Mist
anchors and splash follow automatically from the records; splash
half-width now reads the styled width. Cost: water+bank triangles
42,120 → 51,172, same 2 draw calls, no new preload or lights.

Honest limits: the Elk/Tennessee ribbons are channels inside the real
lake arms, not full shorelines (the shoreline polygon beyond the
terrain rect is not shipped); Second Creek's lower reach is impounded
but its channel still follows the DEM there; phone visual pending.

## Editable

`data/game/water.json` — per OSM class (`river`/`stream`/`pond`/`water`):
`width`, `depth`, `bankWidth`, `freeboard`, `stationStep`, colours,
`enabled`, plus absolute `level` for impounded water. `overrides` keyed
by OSM id, then exact name (First Creek 16 m, Weaver/Neeley Branch 6 m,
Tennessee 240 m / Elk 160 m / Second Creek 20 m, Wheeler Lake level).
No code change needed; defaults are mirrored in `web/water_geometry.js`
if the fetch fails.

## New-asset placement verification (measured, scene metres)

| Asset | Verdict |
|---|---|
| `fishing-pier` | **Moved** anchor (1622, -2374) → (1633, -2374). GLB 2.70 × 18.39 m, yaw 90 = east-west; shoreline at that latitude x≈1627, so only ~4 m of deck was over the pond. Now root ~5 m on land, ~14 m over water. |
| `lakeside-cabin` | **Not moved, name is wrong**: anchor (1521.1, -2376) is 103 m from the pond. It swaps a real mapped house (`osm/way/646104217`); moving it would orphan the old-building removal. Needs an owner call: rename, or re-site as a new placement with `old: null`. |
| `prop-bridge-out-board` | **Moved** (1683, -2470) → (1677, -2470): was 0.6 m from the Weaver Branch centreline (inside the channel), now 4.8 m clear, west of the US-72 crossing, 9.6 m from road centreline. |
| All other override anchors | Clear: nearest to mapped water is `self-storage` at 31.8 m. Test-enforced > 10 m (pier excepted). |

## Tests

- `node tests/js/water_geometry_test.mjs` — record identity, editable
  overrides, cross-section widths/levels, disable, legacy shape, pond level.
- `tests/test_water_lane.py` — exporter identity, config, wiring, and the
  placement measurements above.
- Full suite: 99 passed, 1 skipped, 1 pre-existing local failure
  (`test_businesses...` — sparse checkout excludes `assets/**`, so sign
  PNGs are absent locally; unrelated to this lane).

## Not verified

Phone visual (Weaver Branch at US-72, pier over pond, First Creek),
Blender-map overlap where polygon water and this layer coincide (ponds may
double-draw with the Blender lake mesh at slightly different levels),
collision/wading (water is visual only; no swim/slow yet), live Pages.

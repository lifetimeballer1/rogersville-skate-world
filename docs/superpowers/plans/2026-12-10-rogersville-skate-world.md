# Rogersville, AL — 5-Mile Skateboard Game World Implementation Plan

> **SUPERSEDED 2026-12-12.** This plan is history. Every step below that inspects
> or copies Google Maps / Street View is **void**: those sources are banned. The
> current rules, sources and phases are in `AGENTS.md`, `data/sources.json` and
> `docs/PROVENANCE_GOOGLE.md`; the data-first map is `data/world/`.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a skateable, detailed, small-file (`<= 15 MB` compressed `.blend`, `.glb`/`.fbx` export-ready) 3D Blender world of Rogersville, AL and a 5-mile (`8,047 m`) radius centered on Turner Lindsey Rd.

**Architecture:** Pure-Python geometry, projection, terrain grading, trim-atlas generation, road/bridge mesh construction, and skate-prop kit modules live in `src/rogersville_world/` and are unit-tested with `pytest`. A Blender builder module (`blender_scene.py`) loads those buffers into the live Blender `5.2.2 LTS` scene via `blender_mcp`, applies `<1 MB` packed PNG trim materials, instances outer buildings and existing scene trees (`dark_cypress`, `dead_tree`, `gothic_oak`), details the Tier 1 skate landmarks using Google Maps visual references, and saves a compressed `.blend`.

**Tech Stack:** Python 3.11, `pytest` 9.1, Blender `5.2.2 LTS` (`bpy`, `bmesh`, `mathutils`) via `blender_mcp`, OpenStreetMap Overpass + elevation JSON data, Google Maps visual recon via `browser` subagent.

**Spec:** `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world\docs\superpowers\specs\2026-12-10-rogersville-skate-world-design.md`

## Global Constraints

- Metric scale (`1 Blender unit = 1 meter`), Z-up, origin `(0, 0, 0)` anchored at `51 Turner Lindsey Rd` (`~34.82° N, -87.28° W`), radius `8,047 m`.
- Tier 1 boundaries (sidewalks `2.5–3.5 m`, `0.15 m` curbs, curb cuts, skate props): Turner Lindsey Rd corridor (Rose St / Lee St to Hannah Dr / Magnolia Trace), Downtown Rogersville (Wheeler St, Bank St, Cedar St, College St, Rose St, Lee St), and the `~2.5 km` US-72 town corridor.
- Tier 2 (outer 5-mile radius): all roads and river/creek bridges must be smoothly graded and skateable with zero terrain clipping.
- Tier 1 skate-flow proportions: grind rails `0.70–0.80 m` height, skate ledges `0.40–0.55 m` height, 4–8 step stair sets.
- Materials: standard `Principled BSDF` + packed PNG trim/decal textures (`<1 MB` total); zero Blender-only procedural shader nodes or Geometry Nodes scatter.
- Vegetation & buildings: instance existing `dark_cypress` (60 verts), `dead_tree` (62 verts), and `gothic_oak` (100 verts) near roads/parks + merged low-poly canopy masses for deep distant woods; reuse `6–8` low-poly Tier 2 building archetypes.
- Target compressed `.blend` file size: `<= 15 MB` at `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world\rogersville_skate_world.blend`.

## Review Focus

- Terrain triangles clipping through Tier 2 road ribbons on rolling hills → pinned by `test_terrain_never_clips_above_road_corridor` in Task 4.
- Abrupt vertical kinks at bridge approaches or steep grades → pinned by `test_smoothed_road_profile_max_grade_jump` (Task 4) and `test_bridge_deck_clearance_over_water` (Task 5).
- Out-of-bounds or overlapping trim-atlas UVs distorting road lines or facades → pinned by `test_uv_rects_within_bounds_and_disjoint` (Task 3) and `test_road_uvs_valid` (Task 5).
- Texture or mesh bloat breaking the file-size budget → pinned by `test_total_atlas_bytes_under_1mb` (Task 3), `test_archetype_vertex_budget` (Task 6), and `.blend`/`.glb` size check in Task 7.
- Inverted road normals or un-skateable rail/ledge heights breaking skate physics → pinned by `test_road_surface_normals_point_upward` (Task 5) and `test_skate_prop_ergonomic_heights` (Task 6).

---

### Task 1: Project Scaffolding, Google Maps Recon & Map Data Acquisition

**Files:**
- Create: `pyproject.toml`
- Create: `src/rogersville_world/__init__.py`
- Create: `scripts/fetch_map_data.py`
- Create: `data/rogersville_osm.json`
- Create: `data/rogersville_elevation.json`
- Create: `data/google_maps_notes.md`
- Create: `tests/test_data_files.py`

**Interfaces:**
- Produces:
  - `data/rogersville_osm.json` with keys `origin` (`{"lat": float, "lon": float}`), `roads` (`list[dict]` with `id`, `name`, `highway`, `bridge`, `coords`), `water` (`list[dict]` with `id`, `name`, `kind`, `coords`, `is_polygon`), `buildings` (`list[dict]` with `id`, `name`, `kind`, `coords`, `levels`), `parks` (`list[dict]`).
  - `data/rogersville_elevation.json` with keys `origin`, `grid_min_m`, `grid_max_m`, `step_m`, `rows`, `cols`, `heights_m` (2D list of floats in meters relative to origin elevation `0.0`).
  - `data/google_maps_notes.md` documenting observed lane counts, parking lot shapes, plaza stairs/fountain layout, and bridge crossings from Google Maps.

- [ ] **Step 1: Initialize git repo and Python package config**

Initialize git in `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world`, create `pyproject.toml` configuring `pytest` (`pythonpath = ["src"]`), and create empty `src/rogersville_world/__init__.py`.

- [ ] **Step 2: Write the failing data validation test**

Create `tests/test_data_files.py`:
```python
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

def test_osm_data_contains_turner_lindsey_us72_and_water():
    osm = json.loads((DATA_DIR / "rogersville_osm.json").read_text(encoding="utf-8"))
    assert 34.80 <= osm["origin"]["lat"] <= 34.85
    assert -87.32 <= osm["origin"]["lon"] <= -87.25
    names = { (r.get("name") or "").lower() for r in osm["roads"] }
    assert any("turner lindsey" in n for n in names)
    assert any("72" in n or "lee" in n for n in names)
    assert len(osm["roads"]) >= 40
    assert len(osm["water"]) >= 1
    assert len(osm["buildings"]) >= 20

def test_elevation_grid_covers_5_mile_radius():
    elev = json.loads((DATA_DIR / "rogersville_elevation.json").read_text(encoding="utf-8"))
    assert elev["grid_min_m"] <= -8050.0
    assert elev["grid_max_m"] >= 8050.0
    assert len(elev["heights_m"]) == elev["rows"]
    assert len(elev["heights_m"][0]) == elev["cols"]
```

- [ ] **Step 3: Run test to verify it fails**

Run: `pytest tests/test_data_files.py -v`
Expected: FAIL with `FileNotFoundError` for `rogersville_osm.json`.

- [ ] **Step 4: Implement `scripts/fetch_map_data.py` and fetch OSM + elevation data**

Write `scripts/fetch_map_data.py` with `fetch_rogersville_osm(lat0: float, lon0: float, radius_m: float = 8200.0) -> dict` (querying Overpass API for `highway`, `waterway`/`natural=water`, `building`, `leisure=park`) and `fetch_elevation_grid(lat0: float, lon0: float, half_extent_m: float = 8200.0, step_m: float = 500.0) -> dict` (batching Open-Elevation / USGS EPQS points, shifting `heights_m` so origin = `0.0 m`). Run it once with network enabled to populate `data/rogersville_osm.json` and `data/rogersville_elevation.json`.

- [ ] **Step 5: Inspect Google Maps via `browser` subagent and record `data/google_maps_notes.md`**

Use `browser` subagent (`Model: "flash"`) to open Google Maps centered on `Turner Lindsey Rd, Rogersville, AL` and inspect:
1. `51 Turner Lindsey Rd` (Rogersville UMC parking lot, building footprint, Rose St / Hannah Dr / Magnolia Trace)
2. Downtown `Wheeler St` / `50 Wheeler St` (Town Hall, fountain plaza, Bank St library, `201 Cedar St` Lauderdale County High School)
3. `US-72` strip & `Elk River / Wheeler Lake` bridges within 5 miles.
Record concrete layout notes (lane counts, parking areas, plaza shapes, bridge spans) in `data/google_maps_notes.md`.

- [ ] **Step 6: Run test to verify it passes and commit**

Run: `pytest tests/test_data_files.py -v`
Expected: PASS.
```powershell
git add pyproject.toml src/rogersville_world/__init__.py scripts/fetch_map_data.py data/ tests/test_data_files.py
git commit -m "chore: scaffold project and acquire Rogersville map and elevation data"
```

---

### Task 2: Metric Projection, Tier Classification & Bridge Detection (`geo.py`)

**Files:**
- Create: `src/rogersville_world/geo.py`
- Create: `tests/test_geo.py`

**Interfaces:**
- Consumes: `data/rogersville_osm.json` structure from Task 1.
- Produces:
  - `RADIUS_5_MI_M = 8047.0`
  - `latlon_to_meters(lat: float, lon: float, origin_lat: float, origin_lon: float) -> tuple[float, float]`
  - `clip_polyline_to_radius(points: list[tuple[float, float]], radius_m: float = RADIUS_5_MI_M) -> list[list[tuple[float, float]]]`
  - `classify_road_tier(name: str, highway: str, points_m: list[tuple[float, float]]) -> str` (`"tier1"` or `"tier2"`)
  - `road_width_for_highway(highway: str, tier: str) -> float`
  - `find_bridge_segments(road_points_m: list[tuple[float, float]], water_features_m: list[list[tuple[float, float]]], is_bridge_tag: bool = False) -> list[tuple[int, int]]` (inclusive vertex index spans needing bridge decks)

- [ ] **Step 1: Write failing tests in `tests/test_geo.py`**

```python
from rogersville_world.geo import (
    RADIUS_5_MI_M,
    classify_road_tier,
    clip_polyline_to_radius,
    find_bridge_segments,
    latlon_to_meters,
    road_width_for_highway,
)

def test_latlon_to_meters_origin_and_scale():
    x0, y0 = latlon_to_meters(34.828, -87.287, 34.828, -87.287)
    assert abs(x0) < 1e-6 and abs(y0) < 1e-6
    x1, y1 = latlon_to_meters(34.838, -87.287, 34.828, -87.287)
    assert 1100.0 < y1 < 1125.0 and abs(x1) < 1e-3

def test_clip_polyline_to_radius_keeps_inside_and_interpolates_boundary():
    clipped = clip_polyline_to_radius([(0.0, 0.0), (10000.0, 0.0)], RADIUS_5_MI_M)
    assert len(clipped) == 1
    assert clipped[0][0] == (0.0, 0.0)
    assert abs(clipped[0][-1][0] - RADIUS_5_MI_M) < 1.0

def test_classify_road_tier_separates_town_core_from_outer_roads():
    assert classify_road_tier("Turner Lindsey Road", "residential", [(0.0, 0.0), (200.0, 200.0)]) == "tier1"
    assert classify_road_tier("Wheeler Street", "tertiary", [(-200.0, -700.0), (100.0, -700.0)]) == "tier1"
    assert classify_road_tier("US 72", "trunk", [(-1200.0, -200.0), (1200.0, -200.0)]) == "tier1"
    assert classify_road_tier("County Road 99", "secondary", [(5000.0, 5000.0), (7000.0, 5000.0)]) == "tier2"

def test_find_bridge_segments_detects_water_crossing():
    road = [(-100.0, 0.0), (-20.0, 0.0), (20.0, 0.0), (100.0, 0.0)]
    water = [[(0.0, -100.0), (0.0, 100.0)]]
    spans = find_bridge_segments(road, water, is_bridge_tag=False)
    assert spans == [(1, 2)]

def test_road_width_for_highway_returns_positive_widths():
    assert road_width_for_highway("trunk", "tier1") >= 12.0
    assert road_width_for_highway("residential", "tier1") >= 6.5
    assert road_width_for_highway("unclassified", "tier2") >= 5.5
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_geo.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'rogersville_world.geo'`.

- [ ] **Step 3: Implement `src/rogersville_world/geo.py`**

Implement equirectangular local projection (`111320 * cos(origin_lat)` for X, `110574` for Y), exact ray-circle boundary intersection in `clip_polyline_to_radius`, Tier 1 bounding zone (`|x| <= 1400, -1350 <= y <= 1100` or named Tier 1 streets: Turner Lindsey, Rose, Lee, Hannah, Magnolia, Wheeler, Bank, Cedar, College, US-72 within `±1400 m` E/W), highway widths, and 2D segment-intersection detection for `find_bridge_segments` (also honoring `is_bridge_tag=True` directly).

- [ ] **Step 4: Run test to verify it passes and commit**

Run: `pytest tests/test_geo.py -v`
Expected: PASS.
```powershell
git add src/rogersville_world/geo.py tests/test_geo.py
git commit -m "feat: add metric projection, tier classification, and bridge detection"
```

---

### Task 3: Compact Export-Safe Trim Atlases (`trim_atlas.py`)

**Files:**
- Create: `src/rogersville_world/trim_atlas.py`
- Create: `tests/test_trim_atlas.py`

**Interfaces:**
- Produces:
  - `generate_all_trim_atlases(output_dir: Path) -> dict[str, Path]` (writes `trim_roads.png` `512×512`, `trim_arch.png` `512×512`, `trim_signs.png` `256×256`)
  - `get_uv_rect(atlas_name: str, tile_id: str) -> tuple[float, float, float, float]` returning `(u_min, v_min, u_max, v_max)` in `[0.0, 1.0]` with `2 px` inset padding to prevent mip bleed.
  - Tile IDs:
    - `trim_roads`: `"asphalt_plain"`, `"asphalt_dashed_yellow"`, `"asphalt_double_yellow"`, `"asphalt_white_edge"`, `"crosswalk"`, `"parking_stall"`, `"sidewalk_concrete"`, `"curb_concrete"`
    - `trim_arch`: `"brick_red"`, `"brick_tan"`, `"siding_white"`, `"siding_gray"`, `"window_storefront"`, `"window_residential"`, `"roof_shingle"`, `"roof_metal"`, `"concrete_wall"`, `"wood_deck"`
    - `trim_signs`: `"stop_sign"`, `"us72_shield"`, `"town_hall_sign"`, `"church_sign"`, `"school_sign"`, `"speed_limit"`

- [ ] **Step 1: Write failing tests in `tests/test_trim_atlas.py`**

```python
from pathlib import Path
from rogersville_world.trim_atlas import generate_all_trim_atlases, get_uv_rect

def test_total_atlas_bytes_under_1mb(tmp_path: Path):
    paths = generate_all_trim_atlases(tmp_path)
    assert set(paths.keys()) == {"trim_roads", "trim_arch", "trim_signs"}
    total_bytes = 0
    for p in paths.values():
        data = p.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        total_bytes += len(data)
    assert total_bytes < 1_000_000

def test_uv_rects_within_bounds_and_disjoint():
    road_tiles = [
        "asphalt_plain", "asphalt_dashed_yellow", "asphalt_double_yellow",
        "asphalt_white_edge", "crosswalk", "parking_stall",
        "sidewalk_concrete", "curb_concrete",
    ]
    rects = [get_uv_rect("trim_roads", tid) for tid in road_tiles]
    for u0, v0, u1, v1 in rects:
        assert 0.0 <= u0 < u1 <= 1.0
        assert 0.0 <= v0 < v1 <= 1.0
    for i, (au0, av0, au1, av1) in enumerate(rects):
        for bu0, bv0, bu1, bv1 in rects[i + 1:]:
            separated = au1 <= bu0 or bu1 <= au0 or av1 <= bv0 or bv1 <= av0
            assert separated
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_trim_atlas.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'rogersville_world.trim_atlas'`.

- [ ] **Step 3: Implement `src/rogersville_world/trim_atlas.py`**

Implement a pure-Python RGBA PNG encoder (`zlib` + `struct`), deterministic pixel drawers for horizontal road bands (`trim_roads.png`), architectural material & window bands (`trim_arch.png`), and crisp signs (`trim_signs.png`), plus `get_uv_rect` returning UV coordinates matching OpenGL/Blender bottom-left `(0, 0)` image convention with 2-pixel padding.

- [ ] **Step 4: Run test to verify it passes and commit**

Run: `pytest tests/test_trim_atlas.py -v`
Expected: PASS.
```powershell
git add src/rogersville_world/trim_atlas.py tests/test_trim_atlas.py
git commit -m "feat: add compact pure-Python PNG trim atlases under 1 MB"
```

---

### Task 4: Adaptive Terrain, Water & Road-Corridor Grading (`terrain_math.py`)

**Files:**
- Create: `src/rogersville_world/terrain_math.py`
- Create: `tests/test_terrain_math.py`

**Interfaces:**
- Consumes: `data/rogersville_elevation.json`, road polylines in meters from `geo.py`.
- Produces:
  - `ElevationSampler(elev_dict: dict)` with `.sample(x: float, y: float) -> float` (bilinear interpolation).
  - `smooth_road_profile(points_xy: list[tuple[float, float]], sampler: ElevationSampler, water_z: float | None = None, bridge_spans: list[tuple[int, int]] = ()) -> list[tuple[float, float, float]]`
  - `build_adaptive_terrain_grid(radius_m: float, sampler: ElevationSampler, graded_roads: list[tuple[list[tuple[float, float, float]], float]]) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int, int]]]` (verts, quad faces — depressing terrain vertices inside `half_width + 2.5 m` of any road to `<= road_z - 0.05 m` so terrain never clips roads).

- [ ] **Step 1: Write failing tests in `tests/test_terrain_math.py`**

```python
from rogersville_world.terrain_math import (
    ElevationSampler,
    build_adaptive_terrain_grid,
    smooth_road_profile,
)

def _hill_elev():
    # 5x5 grid from -1000 to +1000 with a ridge along x=0
    rows, cols = 5, 5
    heights = [[5.0 if c == 2 else 0.0 for c in range(cols)] for _ in range(rows)]
    return {"grid_min_m": -1000.0, "grid_max_m": 1000.0, "step_m": 500.0, "rows": rows, "cols": cols, "heights_m": heights}

def test_terrain_never_clips_above_road_corridor():
    sampler = ElevationSampler(_hill_elev())
    road_xy = [(-800.0, 0.0), (-200.0, 0.0), (0.0, 0.0), (200.0, 0.0), (800.0, 0.0)]
    road_xyz = smooth_road_profile(road_xy, sampler)
    verts, faces = build_adaptive_terrain_grid(1000.0, sampler, [(road_xyz, 4.0)])
    assert len(faces) > 100
    for vx, vy, vz in verts:
        if abs(vy) <= 5.0 and -800.0 <= vx <= 800.0:
            # Interpolate road z at vx
            road_z = min(p[2] for p in road_xyz if abs(p[0] - vx) <= 300.0)
            assert vz <= road_z + 0.01

def test_smoothed_road_profile_max_grade_jump():
    sampler = ElevationSampler(_hill_elev())
    pts = [(float(x), 0.0) for x in range(-600, 601, 50)]
    road_xyz = smooth_road_profile(pts, sampler)
    grades = []
    for (x0, y0, z0), (x1, y1, z1) in zip(road_xyz, road_xyz[1:]):
        dx = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        grades.append((z1 - z0) / dx)
    for g0, g1 in zip(grades, grades[1:]):
        assert abs(g1 - g0) < 0.04
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_terrain_math.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'rogersville_world.terrain_math'`.

- [ ] **Step 3: Implement `src/rogersville_world/terrain_math.py`**

Implement bilinear `ElevationSampler`, multi-pass Laplacian + max-slope smoothing on dense `25 m`-resampled road polylines (raising bridge spans at least `2.5 m` above `water_z`), and non-uniform Cartesian grid (`~25 m` spacing inside `|x|,|y| <= 1450 m`, expanding smoothly to `~100 m` out to `8,047 m`) with road-corridor grading skirt clamping so terrain vertices under/near road corridors sit below `road_z - 0.06 m`.

- [ ] **Step 4: Run test to verify it passes and commit**

Run: `pytest tests/test_terrain_math.py -v`
Expected: PASS.
```powershell
git add src/rogersville_world/terrain_math.py tests/test_terrain_math.py
git commit -m "feat: add adaptive terrain grid and non-clipping road corridor grading"
```

---

### Task 5: Skateable Road, Curb, Shoulder & Bridge Mesh Builders (`road_mesh.py`)

**Files:**
- Create: `src/rogersville_world/road_mesh.py`
- Create: `tests/test_road_mesh.py`

**Interfaces:**
- Consumes: 3D smoothed road polylines from `terrain_math.py`, UV rects from `trim_atlas.py`.
- Produces:
  - `MeshBuffer` dataclass (`verts: list[tuple[float, float, float]]`, `faces: list[tuple[int, int, int, int]]`, `uvs: list[list[tuple[float, float]]]`, `mat_indices: list[int]`)
  - `build_tier1_road_mesh(points_xyz: list[tuple[float, float, float]], road_width: float, sidewalk_width: float = 3.0, curb_height: float = 0.15) -> MeshBuffer`
  - `build_tier2_road_mesh(points_xyz: list[tuple[float, float, float]], road_width: float, shoulder_width: float = 1.5, skirt_drop: float = 0.8) -> MeshBuffer`
  - `build_bridge_mesh(points_xyz: list[tuple[float, float, float]], deck_width: float, rail_height: float = 0.9) -> MeshBuffer`

- [ ] **Step 1: Write failing tests in `tests/test_road_mesh.py`**

```python
from rogersville_world.road_mesh import (
    build_bridge_mesh,
    build_tier1_road_mesh,
    build_tier2_road_mesh,
)

def _face_normal_z(verts, face):
    p0, p1, p2 = verts[face[0]], verts[face[1]], verts[face[2]]
    ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
    return ux * vy - uy * vx

def test_road_surface_normals_point_upward():
    pts = [(0.0, 0.0, 0.0), (20.0, 0.0, 0.2), (40.0, 5.0, 0.4)]
    m1 = build_tier1_road_mesh(pts, road_width=8.0, sidewalk_width=3.0, curb_height=0.15)
    m2 = build_tier2_road_mesh(pts, road_width=7.0)
    assert len(m1.faces) > 0 and len(m2.faces) > 0
    # Center asphalt strip (mat_index == 0) must face upward
    for face, mat_idx in zip(m1.faces, m1.mat_indices):
        if mat_idx == 0:
            assert _face_normal_z(m1.verts, face) > 0.0
    for face, mat_idx in zip(m2.faces, m2.mat_indices):
        if mat_idx == 0:
            assert _face_normal_z(m2.verts, face) > 0.0

def test_road_uvs_valid():
    pts = [(0.0, 0.0, 0.0), (30.0, 0.0, 0.0)]
    m1 = build_tier1_road_mesh(pts, road_width=8.0)
    assert len(m1.uvs) == len(m1.faces)
    for face_uvs in m1.uvs:
        assert len(face_uvs) == 4
        for u, v in face_uvs:
            assert 0.0 <= u <= 1.0 and 0.0 <= v <= 1.0

def test_bridge_deck_clearance_over_water():
    pts = [(0.0, 0.0, 3.0), (30.0, 0.0, 3.0), (60.0, 0.0, 3.0)]
    mb = build_bridge_mesh(pts, deck_width=8.5, rail_height=0.9)
    zs = [v[2] for v in mb.verts]
    assert max(zs) >= 3.85
    assert min(zs) < 3.0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_road_mesh.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'rogersville_world.road_mesh'`.

- [ ] **Step 3: Implement `src/rogersville_world/road_mesh.py`**

Implement miter-tangent cross-section extrusion producing right-handed upward-facing quads:
- `build_tier1_road_mesh`: dropped outer terrain skirt + `3.0 m` left/right sidewalk + `0.15 m` vertical curb face + asphalt carriageway mapped to `trim_roads` UV strips.
- `build_tier2_road_mesh`: dropped shoulder skirt + graded shoulder + smooth asphalt carriageway mapped to `trim_roads` dashed/edge strips.
- `build_bridge_mesh`: solid deck soffit + carriageway + left/right `0.9 m` jersey barriers/guardrails.

- [ ] **Step 4: Run test to verify it passes and commit**

Run: `pytest tests/test_road_mesh.py -v`
Expected: PASS.
```powershell
git add src/rogersville_world/road_mesh.py tests/test_road_mesh.py
git commit -m "feat: add skateable road, curb, shoulder, and bridge mesh builders"
```

---

### Task 6: Skate-Flow Modular Prop Kit & Tier 2 Building Archetypes (`skate_kit.py`)

**Files:**
- Create: `src/rogersville_world/skate_kit.py`
- Create: `tests/test_skate_kit.py`

**Interfaces:**
- Consumes: `MeshBuffer` from `road_mesh.py`, `get_uv_rect` from `trim_atlas.py`.
- Produces:
  - `build_skate_handrail(length: float = 4.0, height: float = 0.75, slope_dz: float = 0.0) -> MeshBuffer`
  - `build_skate_ledge(length: float = 4.0, width: float = 0.8, height: float = 0.45) -> MeshBuffer`
  - `build_stair_set(width: float = 3.0, step_count: int = 6, step_run: float = 0.40, step_rise: float = 0.16) -> MeshBuffer`
  - `build_parking_block() -> MeshBuffer`
  - `build_bench() -> MeshBuffer`
  - `build_picnic_table() -> MeshBuffer`
  - `build_light_pole(height: float = 6.5) -> MeshBuffer`
  - `build_tier2_archetypes() -> dict[str, MeshBuffer]` (7 archetypes: `ranch_house`, `farmhouse`, `metal_barn`, `commercial_box`, `church_hall`, `lakeside_cabin`, `canopy_patch`)

- [ ] **Step 1: Write failing tests in `tests/test_skate_kit.py`**

```python
from rogersville_world.skate_kit import (
    build_bench,
    build_light_pole,
    build_parking_block,
    build_picnic_table,
    build_skate_handrail,
    build_skate_ledge,
    build_stair_set,
    build_tier2_archetypes,
)

def test_skate_prop_ergonomic_heights():
    rail = build_skate_handrail(length=4.0, height=0.75)
    rail_max_z = max(v[2] for v in rail.verts)
    assert 0.70 <= rail_max_z <= 0.80

    ledge = build_skate_ledge(length=4.0, width=0.8, height=0.45)
    ledge_max_z = max(v[2] for v in ledge.verts)
    assert 0.40 <= ledge_max_z <= 0.55

    stairs = build_stair_set(step_count=6)
    assert 4 <= 6 <= 8
    assert max(v[2] for v in stairs.verts) > 0.8

def test_archetype_vertex_budget():
    archetypes = build_tier2_archetypes()
    assert len(archetypes) >= 6
    for name, buf in archetypes.items():
        assert len(buf.verts) <= 160, f"{name} too dense: {len(buf.verts)}"
        assert len(buf.faces) > 0
    for prop_fn in (build_parking_block, build_bench, build_picnic_table, build_light_pole):
        buf = prop_fn()
        assert len(buf.verts) <= 120
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_skate_kit.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'rogersville_world.skate_kit'`.

- [ ] **Step 3: Implement `src/rogersville_world/skate_kit.py`**

Implement box/extrusion helpers producing clean quad `MeshBuffer` objects UV-mapped to `trim_arch` and `trim_roads`, keeping every archetype under 160 verts and every skate prop calibrated to skate-flow heights.

- [ ] **Step 4: Run test to verify it passes and commit**

Run: `pytest tests/test_skate_kit.py -v`
Expected: PASS.
```powershell
git add src/rogersville_world/skate_kit.py tests/test_skate_kit.py
git commit -m "feat: add skate-flow prop kit and low-poly Tier 2 building archetypes"
```

---

### Task 7: Live Blender World Assembly, Landmarks, Instancing & Verification (`blender_scene.py`)

**Files:**
- Create: `src/rogersville_world/blender_scene.py`
- Create: `scripts/build_in_blender.py`
- Output: `rogersville_skate_world.blend` (saved compressed)

**Interfaces:**
- Consumes: `data/rogersville_osm.json`, `data/rogersville_elevation.json`, `data/google_maps_notes.md`, `geo.py`, `trim_atlas.py`, `terrain_math.py`, `road_mesh.py`, `skate_kit.py`, plus existing Blender meshes `dark_cypress`, `dead_tree`, `gothic_oak`.
- Produces: Populated Blender collections (`00_Terrain_And_Water`, `01_Road_Network`, `02_Skate_Core_Landmarks`, `03_Outer_5Mile_Instances`, `04_Materials_And_Trim_Atlas`) and compressed `rogersville_skate_world.blend` (`<= 15 MB`).

- [ ] **Step 1: Implement `src/rogersville_world/blender_scene.py` and `scripts/build_in_blender.py`**

Implement Blender helpers:
- `ensure_collections()` creating the 5 spec collections and unhiding/preserving `dark_cypress`, `dead_tree`, `gothic_oak` as source meshes.
- `create_trim_materials(atlas_dir)` loading and packing `trim_roads.png`, `trim_arch.png`, `trim_signs.png` into `Principled BSDF` materials (`Mat_Trim_Roads`, `Mat_Trim_Arch`, `Mat_Trim_Signs`, `Mat_Water`, `Mat_Terrain`, `Mat_Metal_Rail`).
- `mesh_buffer_to_object(name, buffer, materials, collection)` creating UV-mapped `bpy.data.meshes` objects cleanly.
- `build_world_stage_terrain_and_roads()` assembling `00_Terrain_And_Water` and `01_Road_Network` (Tier 1 curbed roads, Tier 2 smooth graded roads, water crossings with bridges).
- `build_world_stage_tier1_landmarks()` placing Google Maps-accurate **51 Turner Lindsey Rd (Rogersville UMC)** campus + parking + stairs/rails, **Magnolia Trace / Rose St / Hannah Dr** neighborhood features, **50 Wheeler St (Town Hall + fountain skate plaza + Main St brick storefronts)**, **74 Bank St (Library)**, **201 Cedar St (Lauderdale County High School + bleachers/stairs/rails)**, **Rogersville/Heritage/Lovers Lane parks**, and **US-72 strip plazas/parking lots**.
- `build_world_stage_tier2_instances()` instancing Tier 2 buildings from OSM footprints via shared archetype mesh data-blocks, sparse roadside/park tree instances of `dark_cypress`/`dead_tree`/`gothic_oak`, and merged low-poly `canopy_patch` forest strips for distant woodlands.

- [ ] **Step 2: Execute Terrain, Water, and Road Network in live Blender & inspect via `look`**

Run stage 1 via `execute_blender_code`, then call Blender `look` from an aerial view and a street-level view on Turner Lindsey Rd and US-72 bridge crossings to confirm smooth road grading, zero terrain clipping, and clear water crossings.

- [ ] **Step 3: Execute Tier 1 Skate Landmarks and Tier 2 Instancing in live Blender & inspect via `look`**

Run stages 2–3 via `execute_blender_code`, then call `look` on:
1. Downtown Wheeler St / Town Hall fountain plaza
2. `51 Turner Lindsey Rd` (Rogersville UMC) & Magnolia Trace
3. Lauderdale County High School (`201 Cedar St`) & US-72 strip
4. Wide 5-mile aerial view toward Wheeler Lake / Elk River.

- [ ] **Step 4: Save compressed `.blend`, test `.glb` exportability & verify file size**

Save `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world\rogersville_skate_world.blend` with `bpy.ops.wm.save_as_mainfile(..., compress=True)`, run `pytest` on all unit tests, check `rogersville_skate_world.blend` file size (`<= 15 MB`), and commit scripts.
```powershell
git add src/rogersville_world/blender_scene.py scripts/build_in_blender.py
git commit -m "feat: add Blender world assembly for Rogersville 5-mile skate map"
```

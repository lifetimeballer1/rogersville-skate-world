# Rogersville Reconstruction — Accuracy & Confidence Report

> **Void notice (2026-12-12).** Every confidence claim below that rests on
> Google Street View is **void**: Street View and Google satellite are banned
> from this project (see `AGENTS.md`, `data/sources.json`). The classes A-E keep
> their meaning, but any sentence that reads "verified against Street View",
> "SV-verified", "pano", or "8/10 vs Street View" no longer describes evidence.
> Those values are D-class, they are being rebuilt from the local's photos and
> NAIP, and the work order is `docs/PROVENANCE_GOOGLE.md`. What stays valid:
> OSM geometry, Census limits, USGS lidar heights and roof shapes, and the
> numbers measured from imagery other than Google's.
>
> Also new since: `data/world/` is the authoritative data (EPSG:26916, source +
> confidence per record); the hand-drawn `FOCUS_RECT` is replaced by the Census
> place polygon plus buffered roads (`data/world/town.json`); §2's frame
> deviation is now expressible as `geo.scene_to_utm`.

Adopted master prompt: high-detail open-world reconstruction of Rogersville, AL
with Turner Lindsey Rd as the template corridor (2026-12-11).
World: `rogersville_skate_world.blend` (+ visual GLB, + collision GLB below).
This report is the section-3 accuracy classification and section-12.12
confidence deliverable. Estimated values are labelled estimated — nothing
below upgrades an estimate into a verified measurement.

## 1. Scope and verified road endpoints (Phase 1)

Extent (`FOCUS_RECT`, project meters): x −700…3900, y −3500…1900 — Rogersville
developed area + full Turner Lindsey + connecting roads. Terrain/water extend
12 m past the rect.

Turner Lindsey Road, OSM way 7774667 (128 nodes, single way, no gaps):

| End | Lat / Lon | Project XY (current) | UTM 16N (EPSG:26916) | Connects to |
|---|---|---|---|---|
| South | 34.840175, −87.307357 | (1109.9, −899.2) | E 471898.69, N 3855362.37 | Turner Lane |
| North | 34.862651, −87.320048 | (−49.5, 1586.1) | E 470746.32, N 3857858.46 | Lauderdale County 92 |

Length 3,900.4 m (current projection). Endpoints verified by shared-node
connectivity in the OSM snapshot (way starts/ends exactly at the adjoining
ways' nodes). Full numbers: `data/geodesy_audit.json`
(`python scripts/audit_geodesy.py`).

## 2. Coordinates / CRS status (Phase 2) — KNOWN DEVIATION

Requirement: NAD83 / UTM 16N, 1 unit = 1 m.
Status: **not yet migrated.** The scene was built in a legacy local frame
(`geo.latlon_to_meters`, equirectangular about origin 34.848307, −87.319506).
Everything geo-derived (OSM roads/buildings, DEM sampling, satellite-audit
crops, hero lots) shares that frame, so *relative* geometry (road↔house↔
driveway↔terrain) is internally consistent — the property the 8/10 satellite
and Street View audits verified. Absolute UTM divergence (UTM-relative minus
current, per point; `data/geodesy_audit.json`):

- Turner Lindsey: dx −2.13…+5.04 m, dy −6.07…+4.75 m, max magnitude **6.93 m** (mean |dx| 1.92, |dy| 2.26).
- All OSM roads: mean magnitude 22.5 m, max 76.5 m (fringe of the old 5-mile radius).

Added this session: tested `utm16n` / `latlon_to_utm_meters` /
`utm_meters_to_latlon` in `geo.py` (origin E 470790.79, N 3856267.63;
round-trip < 1e-7°; tests in `tests/test_geodesy.py`).

Migration is a defined future phase, **not** a search-and-replace: hundreds of
hero-lot coordinates are hardcoded in stage code in the legacy frame, the DEM
grid and satellite audit tooling assume it, and a half-migrated world would
shift roads several meters away from houses. Correct order when scheduled:
(1) switch `latlon_to_meters` internals to UTM-relative + inverse sampler,
(2) re-derive hero XYs from their lat/lon or imagery under UTM,
(3) re-run satellite pair audit + road/terrain audit. Until then, do not mix
frames and do not quote project XY as UTM.

Elevation: 20 m DEM grid from terrarium z14 tiles (native ~8 m,
`scripts/fetch_dem_tiles.py`), origin elevation 204.72 m ASL subtracted;
lake plane z = −32.1 in project datum. `Z_blender = elevation − origin` as
specified (origin z = 0 at the DEM origin point).

## 3. Accuracy classification by object group

- **A — Authoritative geographic data:** OSM road centerlines/footprints and
  the DEM (`data/rogersville_osm.json`: 803 roads, 6,949 buildings, 612 water;
  Overpass snapshot, fetch date not stored in the file — re-fetch before
  quoting currency). TL endpoints/connectivity above.
- **B — Measured from orthorectified imagery:** all 42 Turner Lindsey frontage
  buildings (footprint/orientation/setback from z18 satellite mosaic +
  Street View panos; `audit_renders/pair_*`); road widths verified against
  imagery (TL rural 6.2 m double-yellow, Coleman Dr 4.8 m track, US-72 town
  17 m ribbon, other Tier-1 1.5 m sidewalks); driveway positions/materials
  (round-5 audit: dirt vs concrete per lot); TL road profile clamped ±0.20 m
  to DEM, 10 m sampling. US-72 frontage (74 buildings, §4.5): footprints/
  orientation/pads measured from the z18 mosaic (`sat_us72_z18.png`, matched
  pairs `pair_us72_*` — road/building/pad alignment verified in plan) and
  street-facing materials/poles/cars/trees verified against a Street View
  360 sweep at 16060 AL-2 (panoid `wZEPcZNNGQpiySGHbagjJw`, Sep 2026 imagery,
  resolved via Google Maps in the in-app browser; matched renders
  `sv16060_yaw*` vs `bl16060_yaw*`). Sign lettering is color-band only.
- **C — Estimated from overhead imagery:** ~825 Tier-1 generic buildings
  (OSM footprint + archetype template, roof/walls not individually verified);
  woods-block tree placement (5 satellite forest rects, seeded jitter —
  positions approximate, canopy extent from mosaic); field patches.
- **D — Estimated from street-level imagery:** unseen sides/rears of hero
  buildings (conservative completion, not copies of the front); lot tree/
  shrub placement; parked-vehicle color/position per lot (Kenney bodies
  recolored to Street View); sign/pole/fence placement in streetscape stage.
- **E — Procedural approximation:** Tier-2 outer instances (archetypes on OSM
  footprints outside the focus core), skate props (Prop_* ledges/benches/
  rails are **gameplay additions, not real-world objects** — flagged here per
  section 6), collision prisms (section 8 below), grass texture (generated
  tileable texture, not a survey).

User verification: drive-through verdict 2026-12-10, “8/10 or better” for
houses/cars/environment vs Street View on the TL corridor (round record in
`data/google_maps_notes.md`). That verdict covers class B/D hero detail on TL
only — it does not extend to Tier-1 generic or downtown/US-72 detail.

## 4. Phase status (section 13)

1. **Geographic research — done for TL corridor** (endpoints, widths, DEM,
   satellite mosaic). Downtown/US-72 hero research not yet done.
2. **Map/measurement — done in legacy frame; UTM migration pending** (above).
3. **Road network — built network-wide** (Tier1/Tier2 ribbons + bridges from
   OSM centerlines, terrain-following profiles). TL verified 0 buried /
   0 submerged / 0 skirt gaps (`scripts/audit_road_terrain.py`, 2026-12-11
   after skirt-bury + profile-lift fixes; fixes mirror in stage 1 and the
   audit replica). Network-wide residuals, accepted/documented:
   **2 flush pavement samples** (US-72 at (304.7, −2011.2), margin −0.015 m;
   service spur id=1545394943 at (372.7, −2843.2), +0.001 m — pavement is
   above terrain at both, 1.5–3 cm short of the audit's 3 cm clearance) and
   **807 skirt-edge gaps** (mean 0.68 m, max 3.07 m; Jimmy Sims Trail,
   US-72, Lee St — skirt/terrain separation at ribbon edges on side banks,
   pavement intact; TL at 0). Full list:
   `data/road_terrain_audit_failures.csv`.
4. **Terrain — done** (adaptive 24 m grid refined to 4 m near roads, DEM
   grading under roads/drives, cut-only). Terrain mesh is the polygon-heavy
   outlier: 275,878 polys.
5. **Buildings — TL hero-complete (42/42 frontage, individually detailed
   exteriors: roofs, porches, windows/trim, garages, mailboxes, drives,
   landscaping; no interiors per the exterior-detail decision). US-72
   frontage hero-complete (2026-12-11): all 74 buildings < 62 m of the
   US-72 centerline in FOCUS_RECT (incl. SV-verified setbacks: Foodland, market, Subway) rebuilt parametrically on measured OSM
   footprints (`build_stage_us72_hero`, object `LotUS72_Details`) —
   commercial parapet/storefront/sign-band/HVAC, Shell + Marathon canopies
   with pumps, Economy Inn balcony, Rogersville Tire garage doors, Minnow
   Bucket, pitched houses on the west/east approaches, + parking pads and
   drive aprons; excluded from both Tier-1 generic (885→825) and Tier-2
   archetypes via the shared `_us72_frontage_records` helper. Materials/
   signage/poles/cars/trees verified by Street View 360 matched-render
   rounds (`sv16060_yaw*` vs `bl16060_yaw*`); sign lettering is real generated textures (`assets/textures/signs/`:
   FOODLAND, Dollar General Market, Coca-Cola, Advance, Nails & Spa);
   parked cars are procedural archetypes (sedan/crew pickup/SUV at
   manufacturer dimensions, `vehicles.py`) reused wherever the type
   appears.**
   Town core beyond TL/US-72 frontage remains Tier-1 generic (class C).
6. **Environment — TL corridor done** (72 poles + wires, 426 fence posts,
   38 culverts, signs at junctions, bins, 52 woods trees, imported trees/
   cars). **US-72 done** (179 poles + 5-wire south line, 28 parked cars,
   21 trees, lot lights, route-shield/pylon signs — SV-verified).
   Rest of town: generic tier only.
7. **Game optimization — collision done (below); LOD partial.** Current
   system is two-tier (hero vs generic) + decimated tree templates
   (728/492 verts). There are no per-object LOD0/1/2 meshes; plan: rely on
   Godot importer LOD generation at import time and/or add decimated LOD
   copies for the heaviest meshes (terrain first) if profiling demands.
   GLB is heavy: visual 100.4 MB (Godot 4.7.2 headless import + instantiation
   verified 2026-12-11 in a throwaway project: 617 nodes, 580 mesh
   instances, 1,478,631 tris, AABB X −756…3938 / Z −1912…4324 as predicted
   for the glTF axis conversion; collision GLB 7 meshes / 102,286 tris).
   Windowed drive test on current GLBs (throwaway Compatibility project):
   4 in-engine screenshots (TL1295, TL south, US-72 pano, Shell — archived
   as `audit_renders/godot_*.png`), collision shapes built from the
   collision GLB, raycast-down hits match DEM heights at road spots
   (TL1295 y=3.02, TL south y=1.70, US-72 pano y=−10.79; Shell lot spot
   misses by design — no terrain collider). Test lighting was a minimal
   env; project WorldEnvironment/tonemap is integration work.
   Size optimization is tracked future work, not claimed done.
8. **QA — TL corridor audited** (satellite pairs, matched panos, road/terrain
   audit, close-up car/window rounds). **US-72 audited** (z18 mosaic pairs
   `pair_us72_downtown/shell/motel/west/east`, front-view renders
   `us72_v2/v5/v7`, road/terrain audit above). **Standing workflow
   (2026-12-11):** at any delivered viewpoint, pull the exact Street View
   360 (panoid via Maps in the in-app browser — CBK/metadata endpoints are
   dead), render Blender at the same position/heading, compare all
   directions, and fix every visible discrepancy before moving on. Applied
   at 16060 AL-2 (`sv16060_yaw*`/`bl16060_yaw*`): three fix rounds (poles/
   wires, conforming pads, parked cars, trees, material overrides, faded
   markings, shield signs). Independent QA subagent scored the pre-fix
   iteration 4/3/2/4 (E/N/S/W); post-fix self-assessment ~7/7/6.5/7 —
   user verdict: Below 7/10, then **7/10 or better (2026-12-11)** after
   rounds 5-8 (archetype vehicles, sign textures, stall lines,
   treelines, 7 wires, critic loops). Side-street downtown blocks (Wheeler/Lee interiors
   beyond frontage) remain generic-tier QA.
9. **Delivery — this report + deliverables below.** Branch
   `feat/rogersville-skate-world` local commits; not pushed.

## 5. Collision (section 8) — delivered 2026-12-11

`build_stage_collision_meshes` in `blender_scene.py`:

- `Collision_Buildings_FocusRect`: single merged prism mesh from all 1,515
  OSM footprints inside FOCUS_RECT (terrain-skirted bases, flat roofs at
  2.8·levels + 1.8 m allowance; simplified by design — footprint-accurate
  plan, approximate height where OSM `building:levels` is absent).
- Linked copies of the six low-poly road/bridge ribbon meshes (roads are
  already simple ribbons; sidewalks/curbs ride along in Tier-1 geometry).
- Objects live in `11_COLLISION_MESHES` **and** `glTF_not_exported`
  (dual membership — verified: direct membership excludes from the visual
  GLB, including selection exports; nested-child does not). `hide_render`
  keeps them out of renders.
- `export_world_glbs()` writes `rogersville_skate_world.glb` (100,369,640 B,
  617 Godot nodes / 580 mesh instances, 0 collision nodes — verified by
  parsing the GLB and by Godot headless instantiation) and
  `rogersville_collision.glb` (6,773,884 B, 7 nodes, all collision) by
  temporarily unlinking the not-exported membership for the selection
  export. Full rebuild (`run_all`) was re-run end-to-end after this change:
  625 objects, camera preserved, collections below.

## 6. Blender organization (section 9)

`organize_master_collections()` runs at the end of `run_all()` and remaps
objects by name/parent rules into the 14 required collections. Verified
counts after full rebuild: 01_TERRAIN 2 · 02_MAIN_ROADS 2 ·
03_SECONDARY_ROADS 4 · 04_INTERSECTIONS 0 · 05_SIDEWALKS_AND_CURBS 0 ·
06_BUILDINGS 13 · 07_LANDMARKS 0 · 08_VEGETATION 189 ·
09_STREET_FURNITURE 120 · 10_VEHICLES 268 · 11_COLLISION_MESHES 7 ·
12_LIGHTING 1 · 13_CAMERAS 1 · 14_REFERENCE_DATA 18 (templates/prototypes).

Empty-by-construction: 04/05/07 — intersections and sidewalks are merged
into the road ribbons, landmarks into the Tier-1 building mesh, and lot
stages merge buildings+drives+furniture per stage. Splitting those requires
stage-buffer changes (future work if the organization must be literal);
the geometry is present and editable at stage granularity, not per-category.

Rebuild safety: `_clear_generated_collections` now scans legacy **and**
master collection names (prototypes, Camera, Sun preserved by name;
`ensure_collections` recreates Camera if absent), so organized → rebuild →
organize cycles are idempotent (verified 2026-12-11, two consecutive full
rebuilds, visual GLB byte-stable within camera-node delta).

## 7. Deliverables checklist (section 12)

1. `.blend` ✓ (compressed save; 4 textures packed — trim atlases + grass;
   external assets referenced from `assets/imported/`, listed in §2 below)
2. Generation scripts ✓ (`scripts/build_in_blender.py:run_all`, stages s1–s13)
3. External assets ✓ (`assets/imported/` Kenney CC0 + Quaternius; textures
   packed into the blend)
4. Geographic reference/measurement data ✓ (`data/rogersville_osm.json`,
   `data/rogersville_elevation.json`, `data/geodesy_audit.json`)
5. Road centerline/intersection data — partial: OSM snapshot (item 4) is the
   source; TL 3D profile is computed in code (`_turner_lindsey_profile`),
   not exported as a standalone file. Intersection inventory = shared-node
   connectivity in the snapshot.
6. Building footprint data ✓ (OSM snapshot; hero footprints measured from
   imagery live in stage code constants, cross-referenced in
   `docs/PROVENANCE_GOOGLE.md`)
7. Terrain mesh ✓ (in blend / visual GLB)
8. Collision meshes ✓ (`rogersville_collision.glb`, section 5 above)
9. Overview render ✓ (`audit_renders/top_tl_ortho.png`, `top_us72_ortho.png`,
    local/gitignored)
10. Street-level renders ✓ (`audit_renders/v13_*.png`, `v14_1295.png`/`v15_1295.png`
    post-rebuild regression checks — match; `us72_v2/v5/v7_*` front views)
11. Screenshots ✓ (same audit_renders set)
12. This report ✓

Tests: 29 passing (`python -m pytest tests -q`), including geodesy
round-trip/known-value tests added with the UTM functions.

## 7b. Round 9 update (2026-12-11)

- Wheeler St hero corrected by satellite overlay evidence: BrickDriven =
  west unit of strip 642669449 (tiger mural south, mountain mural +
  sign/awning west); Town Hall glass entrance/north door/FDC; lamps,
  flags, STOP sign placed; Wheeler centerline double-yellow.
- Shell canopy: yellow fascia, white underside, center columns/pumps,
  forecourt pad under canopy (pad winding bug fixed).
- TL688: grey roof, dirt drive narrowed, pine cluster, red outbuildings.
- Godot (throwaway test project): neutral ambient lighting fixed the
  blue wash; collision GLB hidden from rendering (pink duplicate-layer
  artifact removed); chase-cam follow drive (3 ping-pong passes along
  TL, grounded, collisions registered) + 19 route shots archived in
  `audit_renders/route_*.png`. In-engine visuals still stylized vs
  Blender (flat pink backs gone once collision hidden; water specular
  still bright at grazing angles — integration tuning item).
- Visual GLB 100.6 MB (unchanged class); collision 6.8 MB.

## 8. Next work, in priority order

1. **UTM migration phase** (section 2 here) — schedule deliberately;
   re-audit after.
2. **GLB size / terrain topology** pass (100.6 MB visual GLB; terrain
   275,878 polys) before Godot gameplay integration. In-engine lighting
   verified in throwaway Godot route test (neutral ambient + filmic;
   collision shapes grounded, 300 m drive, chase cam) — real integration
   into Midnight Manor (`art/rogersville/`) still pending — DEFERRED-BY-USER 2026-12-11, incl. terrain
   collider and water-specular tuning.
3. Downtown side-street hero infill continues (Lee/College blocks behind
   the US-72 frontage; Wheeler frontage done round 9) + parked cars on
   the new US-72 pads; remaining skirt-gap spots (Jimmy Sims
   Trail/US-72/Lee St) if side-bank dressing shows in close QA.
4. Literal 04/05/07 collection splits if required (stage-buffer refactor).

## 8b. Status update (2026-12-11, HEAD 8c49c93)

- Rural county-road shoulders fixed (12 pieces flip, downtown/TL
  unchanged, test_geo guard); audit failures 860 -> 826.
- NEcorr + SWwest + TLmids completed to code+rebuild stage; TLmids true
  pano (-235.8,-581.6) resolved by panoid, three wrong anchors corrected.
  Confidence for these loops unrated until rebuild/critic + user verdict.
- CC0 asset system (uncommitted): Quaternius Ultimate Nature + Kenney
  Suburban in assets/imported/ (License.txt per pack); registry expanded
  (10 Quaternius + 3 procedural); Kenney Tier2 rotation (ranch+5, cabin+u,
  as-is single-texture); tools/asset_variants_draft.py draft builders.
- Asset feedback: docs/ASSET_FEEDBACK.md; AF-001 coded (stage s16d);
  critic must emit AF work orders; ladder RECOLOR>RESCALE>REDESIGN>NEW.
- Scope (user 2026-12-11): skate world only, no Midnight Manor 2
  integration. Section 8 item 2 above annotated DEFERRED-BY-USER.
- Pending: integration rebuild results, critic round 16, remaining
  coverage (audit clusters).

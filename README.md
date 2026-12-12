# Rogersville Skate World

A stylized, game-ready 3D reconstruction of **Rogersville, Alabama** — the downtown block,
US-72, Turner Lindsey Road and the surrounding county roads — built procedurally in Blender
and exported as GLB for a Godot skate game.

Everything is placed from evidence: OpenStreetMap centrelines and building footprints, USGS
DEM elevation, and Google Street View panoramas for colour, proportion and objects. Nothing is
invented. Where Street View and the data disagree, Street View wins.

```
OSM / DEM / Street View  ->  Blender world factory  ->  .glb (+ collision .glb)  ->  Godot
```

**Scope rule:** this repository is the Rogersville world only. Do not port, copy or integrate it
into Midnight Manor 2 without an explicit request.

## Status (2026-12-11)

- World builds end to end in ~3 min from committed data (`run_all`, 24 stages). GLB ≈ 112 MB
  (grew from 85 MB after the tree-template fix restored ~1,000 dropped trees), collision GLB
  7.4 MB, `.blend` 32.8 MB.
- **Critic-passed spots (≥7/10 vs Street View):** Turner Lindsey frontage and 12 spot loops,
  Lee/College/Bank/Church/Spring/Wheeler × US-72 junctions, Civitan, Lamaloray, Turner Lane,
  TL bend/north, 16060, Shell/McDonald's, Wheeler hero, Jimmy Sims × McLean (yaw90),
  US-72 West north wall (yaw0), US-72W median (yaw270).
- **In progress:** Lee north woods wall (houses still visible), Jimmy Sims south slope
  (lake too open), US-72W westbound south side (sparse).
- 38 python tests pass; the pure-python road/terrain audit reports 58 findings (US-72 21,
  AL-207 17, Grisham 10, Lee 3, rest small).

## Quick start

```powershell
python -m pytest tests -q                                  # 38 tests, no Blender needed
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts/build_in_blender.py
python scripts/audit_road_terrain.py                       # writes data/road_terrain_audit_failures.csv
```

Blender outputs (`rogersville_skate_world.blend`, `.glb`, `rogersville_collision.glb`) and
`audit_renders/` are gitignored — rebuild them, they are not source. The CC0 asset pack zips
stay on disk but are not committed (the web preview refuses `.zip`); extract them into
`extracted/`, which is where the build reads them.

See `AGENTS.md` for the invariants an agent must not break (plain GLB only, one live Blender,
stale-module purge, placement guards, render evidence).

## Browser test build

`index.html` at the top level is a third-person 3D test build of the town: the real
Rogersville road centrelines, water and building footprints from `data/rogersville_osm.json`,
with the skateboard, bicycle and sedan and a chase camera behind the player. `web/game.js` is
the game; its player kit is the Blender kit ported number for number from
`player_transport.py` and `vehicles.py` (Blender local frame kept, mapped to three axes in
one place), so the models match the world build.

The detail is ported from the same modules that build it in Blender:

- **The ground is the real DEM.** The exporter writes the USGS elevation grid (every second
  cell, keys identical to `terrain_math.ElevationSampler`), the browser samples it bilinearly
  and drapes everything on it: the terrain mesh, the road ribbons, the buildings (one ground
  height per building so walls stay true), trees, props, the parked fleet, the player and the
  compare camera. Where the grid is missing the ground is flat, as before.
- **Colours, roofs and windows** come from the trim atlas itself (`trim_arch.png` /
  `trim_roads.png`, tiles from `trim_atlas.py`), cut into one repeating texture per tile:
  brick red and tan courses, white and grey siding laps, concrete, shingle and metal roofs,
  the storefront glass module and the residential window module, the pale sun-bleached asphalt
  and the concrete sidewalks the downtown arterials keep. The light is the world's high
  south-west sun (energy 3.0) with a pale haze, not a wash-out.
- **Every building is built as its own OSM record**, not one averaged archetype: the export
  carries each footprint's `building:levels`, `building` kind and `name`, and the browser
  classifies the kind (house, garage/shed, barn, church, civic, retail, industrial) to choose
  storeys, wall tile, window grid and roof shape — flat parapets on shops and warehouses,
  gables on houses, barns and churches, hips on halls and schools, none on sheds except a
  low flat roof — and the named landmarks (Town Hall, Foodland, the market, Shell,
  McDonald's, Advance, Subway, Marathon) take their kind from the name. Where OSM has no
  levels or kind, the kind's own rule stands and the building is class C/E in
  `docs/RECONSTRUCTION_CONFIDENCE.md`, not individually verified.
- **Buildings** get a plinth, a window grid, a cornice and a flat roof with a parapet
  downtown (shops: storefront glass, awnings and a fascia sign on the road-facing wall), and
  a gabled roof over the footprint's own long axis out in the neighbourhoods — the
  ranch / farmhouse / cabin / barn split of `skate_kit.build_tier2_archetypes`.
- **Trees** are `gothic_oak`, `dark_cypress` and `dead_tree` at their template heights
  (4.49 / 4.07 / 4.5 m), planted sparsely along the roadsides with the placement guards
  from `AGENTS.md` (>8 m from a centreline, >11 m from a footprint).
- **Street furniture** is the skate kit: street lights along the arterials (base, pole, arm
  over the road), benches on the downtown pavements, and ledges and grind handrails at the
  downtown corners.
- **Signs** use the committed `assets/textures/signs/` PNGs: fascia boards over the
  storefronts and street-name blades downtown. Parody names only, as generated.
- **Cars** are the repo's own CC0 Kenney GLBs (`sedan`, `truck`, `suv`, `suv-luxury`), loaded
  with GLTFLoader and placed where the Street View record puts them: the Turner Lindsey yards
  from `build_stage_imported_assets`, and the US-72 downtown lots (stall rows, market, motels,
  pumps, tenants) — the same positions, headings and body colours as the Blender stage, each on
  a stall pad. The player's car is the same sedan model.

`web/three.module.js` is three.js r169, MIT, vendored so the build needs no CDN and no
network at load (licence in `web/three.LICENSE.txt`).

`town.json` is exported from the OSM data by `scripts/export_web_town.py`; the `town-data`
workflow commits it, so the browser build always has it.

**Comparing against Street View.** The Compare button (or `c`) cycles the recorded audit
panos: it parks the camera exactly at the pano's project metres and yaw, 2.5 m eye height,
and the HUD shows a link that opens that Street View photo, so the game view and the photo
line up frame for frame. The panoids are the ones the world build audits against
(`data/google_maps_notes.md`). Moving the player leaves compare mode.

- FreeMilk preview: Run, or `publish_preview`, from the chat.
- GitHub Pages: `.github/workflows/pages.yml` deploys `index.html`, a freshly exported
  `town.json` and `web/`, once Pages is enabled (Settings > Pages > Build and deployment,
  Source: GitHub Actions).

## How it is built

`src/rogersville_world/blender_scene.py` is the world. Stages run in order from
`scripts/build_in_blender.py`:

| Stage group | What it does |
|---|---|
| `build_stage_terrain_and_roads` | materials, adaptive graded terrain, water, tier-1/tier-2 road ribbons, bridges, tree templates |
| `lot1205`, `infill`, `tl_east/south/remaining`, `detail`, `streetscape` | Turner Lindsey frontage lots, driveways, props |
| `imported`, `us72_hero`, `wheeler_hero`, `downtown` | landmark builds from OSM + Street View |
| `roseadams_*`, `swwest_*`, `necorr_*`, `tlmids_*` | neighbourhood spot loops (roads, terrain, props) |
| `jimmysims_*`, `us72tails_*`, `leemid_*` | rural loops: McLean × Jimmy Sims, US-72 tails, Lee St Rose–Bank |
| `collision_meshes` | merged collision GLB |
| `organize_master_collections`, `save_compressed_world`, `export_world_glbs` | collection layout, `.blend`, GLBs |

Helper modules: `geo.py` (projection, road tiers, bridge detection), `terrain_math.py`
(elevation sampling, ground grading, skirt drops, the lake-bed raise zones), `road_mesh.py`
(cross-sections, ribbons, guardrails), `skate_kit.py` (tier-2 archetypes).

### Design rules that keep it consistent

- **Camera + audit protocol.** Every Blender slot ends by parking the camera at the area's
  panorama in Rendered shading and saving last, so the world can be watched live.
- **Critic gate.** A view passes at ≥7/10 against its Street View partner. Every failure
  becomes an AF work order in `docs/ASSET_FEEDBACK.md`, fixed cheapest-first:
  RECOLOR > RESCALE/REPOSE > REDESIGN > NEW.
- **Placement guards.** >8 m from a road centreline, >11 m from a building footprint, pairwise
  spacing per pass, plus corridor rules (rural county roads get grass + ditch shoulders,
  downtown keeps concrete sidewalks).
- **Style.** Stylized low-poly (Quaternius + Kenney CC0 packs, procedural variants), flat-ish
  colour, readable silhouettes over polygon detail.

## Roadmap

**Next (active fix loop)**
1. Rebuild once with the template fix (gothic_oak / dark_cypress / dead_tree are now
   created instead of assumed) — restores hundreds of dropped trees world-wide.
2. Re-score Lee yaw0, Jimmy Sims yaw180, US-72W yaw0/270 in the same pass.
3. Critic round 20 across all six newest spots; AF orders for anything <7.

**Coverage still open**

| Area | Length / notes |
|---|---|
| Downtown interior streets | Cedar (344 m), Park, Taylor, Comer, Dement, Mackey (457 m), Dora (565 m) |
| Rolling Brook / Pine Ridge | residential loops, no spot loops yet |
| Long rural | Co.92 (4.8 km), Co.559/55 beyond the NE corridor, AL-207 past Wheeler, Co.26 east |
| Unnamed service tracks | 12.4 km, no Street View seed — lowest priority |

**Ideas / later**
- Per-area GLB split so the phone loads one neighbourhood at a time (the export path already
  supports `use_selection`); 85 MB in one file is the main Safari risk.
- Parked vehicles only where Street View shows them; traffic is deferred by design.
- Parody signage only — no real trademarks.
- After the world is accepted: Godot runtime integration (skating, collision, streaming) —
  only on request.

## Documentation

- `AGENTS.md` — agent onboarding and hard invariants.
- `docs/ASSET_FEEDBACK.md` — AF work-order ledger and the fix ladder.
- `docs/RECONSTRUCTION_CONFIDENCE.md` — per-spot confidence against Street View.
- `data/road_terrain_audit_failures.csv` — current audit findings.

## Data and licences

`data/rogersville_osm.json` and `data/rogersville_elevation.json` are derived from
OpenStreetMap (ODbL) and USGS 3DEP. Asset packs are CC0 (Quaternius Ultimate Nature,
Kenney City Kit Suburban); their zips are stored with their licence files.

# Rogersville skate world — agent onboarding

A stylized, game-ready 3D Rogersville, Alabama: Turner Lindsey Road, the roads
that connect it to town, and everything inside the Census town limits.

**Data first.** Every road, driveway, building, business, tree, fence, pole and
sign is a record in `data/world/` with a source and a confidence. One generator
(`scripts/build_world_data.py`) feeds both the Blender world and the web build;
one loader (`src/rogersville_world/world_data.py`) reads them. Do not hand-code a
house into a stage: hand fixes go in `data/world/overrides.json`.

**Scope: this world only.** Do not copy, port or integrate anything into
Midnight Manor 2 without an explicit request.

## Copyright: hard rules

Allowed as shipped-evidence sources (and nothing else): your own photos and video; USGS 3DEP lidar
`AL_17Co_1_2020`; USGS 3DEP DEM; NAIP aerial imagery; OpenStreetMap, Microsoft
building footprints, Overture; Census TIGER/Line; Mapillary (credit, reference
only); Kenney, Quaternius, ambientCG, Poly Haven (CC0). Every source is listed
with its licence in `data/sources.json`, and `CREDITS.md` + `web/credits.js` are
generated from it.

- **Google Maps / Street View / Earth: reference only, never shipped** (owner
  decision 2026-12-13, vetoing the earlier blanket ban): Street View MAY be
  viewed locally — including gitignored audit thumbnails — to model buildings
  and score renders, but NO Google imagery, screenshots, tiles or derived
  textures may be committed to the repo or shipped in the game. Everything the
  game displays must come from the allowed sources above.
- No Bing, Apple or Esri imagery. No ripped game assets. No real brand logos, no
  copied murals, no school mascots.
- Businesses: real names are inventory facts; the game shows an original name
  and an original mark of the same type. A local business may use its real name
  only with the owner's written OK.
- `reference/photos/` is gitignored: this repo is public, the photos are yours.
- Anything whose licence cannot be shown in `data/sources.json` is banned.

## Build

```powershell
python -m py_compile src/rogersville_world/blender_scene.py
python -m pytest tests -q                 # no Blender needed
python scripts/build_world_data.py        # data/world/ from OSM + Census (+ lidar/NAIP when fetched)
python scripts/export_web_town.py         # town.json + web/photo_spots.js
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts/build_in_blender.py
python scripts/audit_road_terrain.py      # writes data/road_terrain_audit_failures.csv
```

Inside a *live* Blender session, purge the `rogersville_world` modules **in a
separate call** before `runpy.run_path("scripts/build_in_blender.py")["run_all"]()`,
and reload `geo` before `blender_scene`. Stale modules silently revert work —
verify stage return dicts show the new counts.

## Hard invariants

- **Plain GLB only.** Draco / `EXT_meshopt_compression` are broken in the Godot
  4.7.2 importer.
- **One live Blender at a time.** A single `.blend` is the working world; serialize
  every write. Code-only agents never call Blender.
- **Render evidence, not counts.** A view passes only when a render matches the
  allowed evidence (`reference/photos/` and NAIP) and **the local scores it**;
  the critic is advisory, the user is the arbiter. Below 8/10, fix what the user
  names.
- **Confidence vocabulary** on every record: `measured`, `seen`, `estimated`,
  `unknown`. Never call an estimate verified, and never invent a value: an
  `unknown` record says what is missing.
- **Frames.** `data/world/` is NAD83 / UTM 16N (EPSG:26916), metres from the
  project origin (`geo.utm_project`). The Blender scene is still in the legacy
  scene frame (`geo.latlon_to_meters`, hand-entered hero constants). Convert
  only with `geo.scene_to_utm` / `geo.utm_to_scene`; never mix frames in one
  calculation, and never flip one without the other.
- **Corridor.** Scope is the Census place polygon plus buffered roads in scope
  (`data/world/town.json`), not the retired `FOCUS_RECT`.
- `_add_box` takes z as a **base**, not a centre. Imported Quaternius materials
  need alpha = 1.
- Placement guards: >8 m from road centreline, >11 m from building footprint,
  pairwise spacing per pass (5–9 m). Corridor rules: county-road shoulders are
  rural (grass + ditch, no concrete walk); downtown keeps tier-1 sidewalks.

## Layout

- `data/world/` — the map data (see its README): `town.json`, `roads.json`,
  `buildings.json`, businesses, water, and `overrides.json` (the only
  hand-edited file).
- `data/sources.json` — allowed sources + licences. `CREDITS.md`, `web/credits.js`.
- `docs/PROVENANCE_GOOGLE.md` — every old Google-derived value and what rebuilds
  it. `docs/LANDMARK_CHECKLIST.md`, `docs/PHOTO_LIST.md` — what the local fixes,
  what the local shoots.
- `src/rogersville_world/world_data.py` — loader, schema checks, overrides,
  town corridor (`TownCorridor`), clip.
- `src/rogersville_world/blender_scene.py` — the build stages (still the bulk).
- `src/rogersville_world/{geo,terrain_math,road_mesh,skate_kit}.py` — frame and
  geo helpers, elevation, road cross-sections, archetypes.
- `web/game.js` — the game. Compare parks at a **photo spot**
  (`web/photo_spots.js`), never at a pano. Business boards are drawn from
  `web/businesses.js`. `web/three.module.js` is vendored three.js r169 (MIT);
  never edit it.
- `assets/textures/signs/` — generated original business signs and the standards
  (STOP, DEAD END, street blades, flag). Never add a real brand or a mural copy.

## Not in the repo (regenerable / local evidence)

`rogersville_skate_world.glb`, `rogersville_collision.glb`, `*.blend`,
`audit_renders/`, `reference/photos/` are gitignored. Rebuild the first three
with the command above; the photos are the local's and never enter git.

## The game

`index.html` + `web/game.js` are the shipped game: title, 2:00 run, free skate,
pause, result, saved best, synthesised sound. Scoring: air tricks, grinds, a
combo to x8, bails that drop it. The gameplay extras (rails, ledges) are the
only skate obstacles and can be switched off; everything else in the town is the
real map. A change to the game must keep it playable with no console: every
failure goes to the HUD, and audio is always optional.

## Workflow

Boss reviews evidence; one serialized Blender rebuild+render slot; a critic
scores every view against the allowed evidence and issues AF work orders
(`docs/ASSET_FEEDBACK.md`) for <8; the local's score overrides the critic.
Build order: one 400 m Turner Lindsey template, then the rest of Turner Lindsey,
then the connecting roads, then downtown, then the rest of town — do not pass
the template until the local approves it. Do not commit, push or deploy unless
asked.

**Git history.** Commit history still holds the removed Google files and panoids.
The rewrite is prepared in `docs/HISTORY_PURGE.md` and
`.github/workflows/purge-history.yml` (manual dispatch, type `purge`); it changes
every commit id and must be the user's call, never an agent's.

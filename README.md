# Rogersville Skate World

A stylized, game-ready 3D reconstruction of **Rogersville, Alabama**: Turner
Lindsey Road, the roads that connect it to town, and everything inside the
Census town limits (`GEOID 0166216`), built from open data and the local's own
photographs, exported as GLB for a skate game.

```
OSM + Census + USGS lidar + NAIP + local photos
        -> data/world/  (one record per thing, with source + confidence)
        -> Blender world factory + web build   (one generator, two readers)
        -> .glb + collision .glb + town.json + tiles
```

**Data first.** The map is not hand-coded: every road, driveway, building,
business, tree, fence, pole and sign is a record in `data/world/`, and one
generator feeds both the Blender world and the browser build. Hand fixes live in
`data/world/overrides.json`, so a rebuild never loses them.

**Copyright rules (hard).** No Google Maps, Street View or Earth in any form.
No Bing, Apple or Esri imagery. No ripped assets, no real brand logos, no copies
of murals, no school mascots. Allowed sources, each with its licence and date,
are in [`data/sources.json`](data/sources.json) and [`CREDITS.md`](CREDITS.md);
the in-game credits screen reads the same list. See
[`docs/PROVENANCE_GOOGLE.md`](docs/PROVENANCE_GOOGLE.md) for what the old
Street View build left behind and what replaces it.

**Scope rule:** this repository is the Rogersville world only. Do not port, copy
or integrate it into Midnight Manor 2 without an explicit request.

## Status (2026-12-12)

- **The game is complete in `index.html`**: title, a 2:00 run with a session
  target, free skate, scoring with a combo multiplier, ollies with spin scoring,
  storefront grinds, bails, pause, restart, saved best and synthesised sound.
  It is built from the data and published from here, but this session had no
  browser screen to play it on: the first play test is yours (tap Run).
- **Phase 0 done.** The five Google-imagery scripts, the 13 real-brand/mural sign
  PNGs and the old Street View notes are gone. Sign art is regenerated with
  original identities (`scripts/generate_sign_textures.py`). Compare mode and
  the critic gate now compare against `reference/photos/` and NAIP, not panos.
- **Phase 1 begun.** Real OSM snapshot of the town and the Census place polygon
  are in `data/raw/`; `scripts/build_world_data.py` turns them into UTM records
  (roads, buildings, water, town limits) with source + confidence; the loader,
  overrides and corridor replace the hand-drawn `FOCUS_RECT` clip. The authored
  business inventory (`data/world/businesses.json`) carries real names as facts
  and original game names/signs.
- **Still open in the world, and not claimed:** NAIP/3DEP fetch, lidar collectors
  (roof shapes, heights, trees, bushes), driveways, props, lots, the photo run,
  the Blender rebuild from the new data, and the scene-frame switch to UTM
  (`geo.scene_to_utm` exists; the hero constants are still in the legacy frame —
  flipping one without the other moves roads metres off their houses; see
  `docs/RECONSTRUCTION_CONFIDENCE.md` §2).

## Quick start

```powershell
python -m pytest tests -q                    # no Blender needed
python scripts/build_world_data.py           # data/world/ from OSM + Census
python scripts/export_web_town.py            # town.json + web/photo_spots.js
python scripts/generate_credits.py           # CREDITS.md + web/credits.js
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts/build_in_blender.py
python scripts/audit_road_terrain.py         # writes data/road_terrain_audit_failures.csv
```

Blender outputs (`rogersville_skate_world.blend`, `.glb`, `rogersville_collision.glb`)
and `audit_renders/` are gitignored — rebuild them, they are not source. The CC0
asset pack zips stay on disk but are not committed (the web preview refuses
`.zip`); extract them into `extracted/`, which is where the build reads them.
`reference/photos/` is gitignored: the photos are the local's.

See `AGENTS.md` for the invariants (plain GLB only, one live Blender,
stale-module purge, confidence vocabulary, frames, placement guards).

## The world data

`data/world/README.md` is the schema. In short: **EPSG:26916** (NAD83 / UTM 16N),
1 unit = 1 m, metres relative to the project origin; every record carries `src`
(ids from `data/sources.json`) and `conf` (`measured` / `seen` / `estimated` /
`unknown`), and an `unknown` record says what is missing instead of guessing.

| File | Holds |
|---|---|
| `town.json` | Census town polygon + the corridor rule that replaces `FOCUS_RECT` |
| `roads.json`, `buildings.json`, `water.json` | generated from OSM (+ lidar/NAIP when fetched) |
| `businesses.json` | every store, station, restaurant, bank, church, school, town building: real name (fact) + original game name and sign |
| `overrides.json` | the only hand-edited file: one item per hand fix, applied last |

## The game

`index.html` is the game, and it runs from the repo with no build step: a
two-minute skate run through the real Rogersville, Alabama. The town is
`town.json` (road centrelines, water and building footprints, the elevation
grid), and the player kit is the Blender kit ported number for number from
`player_transport.py` and `vehicles.py`.

**How it plays.** Ride with arrows/WASD (or the on-screen pad), Space to ollie
(hold to charge a higher pop), P/Escape to pause. Ollie, spin in the air and
grind the storefront rails and ledges for points; air time, spin and grind
length all score, and the combo multiplier climbs to x8. Hitting a wall at
speed is a bail: combo lost. The run is 2:00, the session target is 2,500, and
the best score is kept on the device. Free skate drops the clock. Compare parks
the camera at a numbered photo spot; Extras hides the skate rails and ledges.

**The rides.** Skateboard, bicycle, sedan, crew-cab pickup and SUV, all built
from the same kit as the Blender models (`player_transport.py`, `vehicles.py`):
the board has its own deck tilt and truck/wheel spin, the bike has turning
cranks and a rider who leans, and the cars steer their front wheels, roll their
bodies, pitch on the throttle and light their brake lenses. The parked fleet
still uses the repo's CC0 Kenney GLBs.

**The character.** The rider is jointed, not a statue: hips, torso, head, two
arms (shoulder, elbow, hand) and two legs (hip, knee, shoe), each joint its own
group, with a face (eyes, brow, nose, ears, jaw), a cap with a brim and strap,
a hoodie with its hood, kangaroo pocket, seams and drawstrings, jeans with
seams and pockets, hands with fingers, and sneakers with soles, toe caps,
tongues and laces. Every state — stance, push cycle, loaded crouch, airborne
tuck, carve, landing compression, bail, sitting and pedalling — is a set of
targets and damped parameters, so transitions blend instead of snapping.

**The feet and hands are solved, not guessed.** Each foot and hand has a real
point it has to reach, and a two-bone solve puts it there (`solveTwoBone`): the
hips sit one straight-leg reach above the surface they stand on, so the knees
bend by themselves and a crouch lowers the hips over planted feet instead of
sinking the soles into the board. Both soles land exactly on the deck's grip
top (0.106 m up the kit), a pushing foot lands on the road beside the board
and the hips drop to the crouch that reaches it, and on the bike the feet ride
the pedals the drivetrain turns, the hips rest exactly on the saddle, and the
hands close on the riser bars at 0.34 m forward and 1.24 m up (they were at
0.42 and 1.12, past the end of a 0.55 m arm, so no hand could reach them).
The shoe stays level with the body (it cancels the thigh and knee aim), so a
pushing foot is flat on the ground and a planted foot lies flat on the deck or
pedal. The chest turns into a skater's sideways stance, so the shoulders and
arms turn while the feet stay across the deck. The rig itself sits on the slope
it stands on: four height samples pitch and roll it, so a pickup does not stand
level in a hill.

**Physics.** The ground is the real DEM, so the hills push and pull: the grade
2 m either side of the rider feeds gravity, coasting downhill gains speed and
climbing scrubs it. Steering tightens with speed, carving loses a little speed
on the tyres, an ollie is charged by holding Space, and only a board or a bike
can hop. Cars turn less at speed; every ride has its own acceleration, braking
and chase camera.

- **The ground is the real DEM.** `town.json` carries the elevation grid; the
  browser samples it bilinearly and drapes everything on it.
- **Colours, roofs and windows** come from the trim atlas (`trim_arch.png`,
  `trim_roads.png`, tiles from `trim_atlas.py`).
- **Every building is its own OSM record** — kind, levels, name — classified into
  house, garage, barn, church, civic, retail or industrial for storeys, wall
  tile, window grid and roof shape.
- **Signs** use the committed, generated `assets/textures/signs/` PNGs (original
  names and marks; real street blades and the public standards).
- **Business boards are drawn from the data.** Each building whose OSM name
  matches a record in `data/world/businesses.json` (exported to
  `web/businesses.js`) gets a board with that place's original game name and a
  colour pair for its kind — `Route 72 Grill`, `Bluebird Fuel`, `Pinewood
  Outlet`, `Cypress Savings Bank`. Unnamed shops get a generic word (`MARKET`,
  `HARDWARE`, `CAFE`). No brand image is loaded, and no board is a copy.
- **Sound** is synthesised in the browser (no audio assets): a roll that follows
  the speed, a chime for points, a thud for a bail. It starts on the Play tap,
  because iOS needs a gesture, and every audio call is optional.
- **Compare** (button or `c`) parks the camera at the numbered **photo spots** in
  `data/photo_spots.json` (`web/photo_spots.js`), at eye height and the station's
  yaw, and names the station and which way to face — so a photo taken there lines
  up with the render. There is no Street View link and nothing is fetched.
- **Extras** (button) hides the skate ledges and grind rails. They are gameplay
  additions, not real objects, and live in their own mesh so they can be switched
  off without hiding the benches, lights and mailboxes.

`web/three.module.js` is three.js r169, MIT, vendored so the build needs no CDN
(licence in `web/three.LICENSE.txt`). `town.json` is exported by
`scripts/export_web_town.py`; the `town-data` workflow commits it.

- FreeMilk preview: Run, or `publish_preview`, from the chat.
- GitHub Pages: `.github/workflows/pages.yml` deploys `index.html`, `town.json`,
  `web/` and the textures, once Pages is enabled (Settings > Pages > Build and
  deployment, Source: GitHub Actions).

## How it is built

`scripts/build_world_data.py` writes the data; the `build_stage_*` functions in
`src/rogersville_world/blender_scene.py` build the world from it and from the
remaining hero constants (being moved into `data/world/` chunk by chunk).
`scripts/build_in_blender.py` runs the stages in order.

Helper modules: `geo.py` (scene frame, UTM project frame, road tiers, bridge
detection), `world_data.py` (loader, validation, overrides, town corridor),
`terrain_math.py` (elevation sampling, grading, skirts), `road_mesh.py`
(cross-sections, ribbons, guardrails), `skate_kit.py` (archetypes).

### Design rules that keep it consistent

- **Build order.** One 400 m Turner Lindsey template, then the rest of Turner
  Lindsey, then the connecting roads, then downtown, then the rest of town. Do
  not pass the template until the local approves it.
- **Per chunk.** Generate from the data; render at eye height from the photo
  spots plus a top-down view; compare with the photos and NAIP; fix missing
  landmarks, then layout, then shapes, then colours, then detail; run the tests
  and the road/terrain audit; after at most three self-fix rounds show
  side-by-sides. **The local scores it.** Below 8/10, fix what they name.
- **Report honestly**: what is measured, what is seen in a photo, what is
  estimated, what is still unknown. Never call an estimate verified.
- **Gameplay extras** (rails, ledges) are flagged with an on/off switch, not
  passed off as real objects.
- **Tiles.** The map is split into tiles that load around the player, target
  under 5 MB per tile, shared tree/bush meshes, tested in a phone browser.

## Roadmap

**The game** is playable now: open `index.html` (or Run). What is left is the
world behind it, not the run:

1. **Photos** (`docs/PHOTO_LIST.md`): 10 numbered stations + 4 drive-through
   videos. Until they arrive, the world's street-level detail is class D.
2. **Collectors**: `fetch_naip.py`, `fetch_lidar.py`, `fetch_dem_3dep.py`,
   `fetch_ms_buildings.py`, `fetch_overture.py` → driveways, roofs, trees,
   bushes, props, lots into `data/world/`.
3. **Rebuild the D-class layer** in `docs/PROVENANCE_GOOGLE.md` from photos, and
   regenerate the sign atlas (`scripts/generate_sign_textures.py`).
4. **Rebuild the Blender world from `data/world/`**, then the UTM scene-frame
   switch (re-derive the hero anchors, flip in one step, re-audit).
5. **Tiles for the phone GLB** (under 5 MB per tile) if the Blender export goes
   to Godot; the browser game already streams nothing but `town.json`.

## Documentation

- `AGENTS.md` — agent onboarding and hard invariants.
- `data/world/README.md` — the world data schema.
- `docs/LORE.md`, `docs/LOOT.md` — **lore and loot**: the story bible
  (Quiet Week, the Charter, the runners) and the loot and loot tables, both
  working drafts.
- `docs/PROVENANCE_GOOGLE.md` — Google-derived values and their rebuilds.
- `docs/LANDMARK_CHECKLIST.md` — numbered landmark list for the local to fix.
- `docs/PHOTO_LIST.md` — numbered photo stations and drive-through videos.
- `docs/RECONSTRUCTION_CONFIDENCE.md` — per-spot confidence.
- `docs/UPDATE_PLAN_ROADS_AND_BUILDINGS.md` — the roads-and-buildings update plan
  (right place, real connection): frame, junctions, terrain contact, buildings.
  The game shows the same file in its **Update plan** panel (`web/plan.js`), so
  there is one copy of it and it cannot drift.
- `data/notes.md` — evidence log. `docs/ASSET_FEEDBACK.md` — AF work orders.

## Git history

The branch is `feat/rogersville-skate-world`. **History still contains** the
deleted Street View scripts, the brand/mural PNGs and `data/google_maps_notes.md`
(panoids and hand-entered Street View values). The purge is prepared, not run:
[`docs/HISTORY_PURGE.md`](docs/HISTORY_PURGE.md) is the exact `git filter-repo`
command, and `.github/workflows/purge-history.yml` runs the same rewrite on a
manual dispatch (type `purge` to confirm) and force-pushes the branch. It changes
every commit id, so every clone must be re-cloned, and GitHub keeps the old
objects until Support purges them. Nothing has been committed or pushed since
this cleanup.

## Data and licences

OSM (ODbL, © OpenStreetMap contributors), USGS 3DEP lidar and DEM, NAIP, Census
TIGER/Line (public domain), Kenney and Quaternius (CC0). Full list with dates:
`CREDITS.md` and `data/sources.json`.

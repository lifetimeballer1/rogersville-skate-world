# SWARM3 2026-12-14 — terrain/DEM provenance honesty audit (sourcesfix lane R3, demtruth)

Scope: junction `rogersville-world` only. Game HEAD `52dbde2` (verified:
`git rev-parse --short HEAD` → `52dbde2` "guard census probe (inert)…"
2026-12-14). CLOUD/LIGHT: **read-only audit — no fetch, build, or code/data
edits.** Sole write is this file. Prior lane:
`SWARM3_20261214_sourcesfix.md` (§ row 3, risk R3) flagged the triangle;
this audit traces the full pipeline behind it (fetch → Blender sampler →
`ground.bin` bake → web fallback → grade physics) at the new HEAD.

## Verdict

**FAIL — not honest as shipped; internally traceable, externally false.**
The shipped terrain grid is **terrarium z14, not USGS 3DEP**, and the repo
itself proves it three ways (`scripts/fetch_dem_tiles.py:33,116`,
`data/rogersville_elevation.json` `"source"` field,
`docs/RECONSTRUCTION_CONFIDENCE.md:70-73`). But the two authoritative/public
surfaces contradict that truth: `data/sources.json:38` says 3DEP
"Replaces the old terrarium z14 tiles" in the present tense, and
`data/world/town.json:32-33` claims the backdrop is `usgs_3dep_dem` at
confidence `measured`. No `scripts/fetch_dem_3dep.py` exists — the honest
half of the claim (`used:false`, "to fetch", `sources.json:39-40`) is
buried under the false tense. Text-only correction (Slice S) is boss-ready
today; the data cure (Slice M) is a real fetch + rebuild, not a rename.

## Glossary (6)

- **Shipped DEM grid** — `data/rogersville_elevation.json`: 827×827 @ 20 m
  over ±8260 m, heights relative to origin (204.72 m ASL subtracted).
- **Terrarium tiles** — AWS `elevation-tiles-prod` RGB-encoded PNGs
  (`r·256+g+b/256−32768` = metres); repo documents no underlying source or
  licence for them (`fetch_dem_tiles.py:33,80`; `sources.json:38`).
- **3DEP DEM** — the claimed replacement (3DEPElevation ImageServer/EPQS,
  `sources.json:33-41`); **not fetched** — no collector script exists.
- **ground.bin bake** — 3 m int16-cm raster of the Blender GLB terrain +
  road ribbons, `max()`-blended (`tools/bake_blender_ground.py:2-18`).
- **demHeight fallback** — web sampler over root `town.json` elevation
  (40 m decimation), used when the bake grid is absent/sentinel
  (`game.js:154-158,7024-7026`).
- **Provenance triangle** — the three disagreeing vertices in §3:
  `sources.json` ↔ `data/world/town.json` ↔ shipped grid/root `town.json`.

## 1. Provenance chain audit (actual pipeline, top to bottom)

**Fetch (the only real writer of the shipped grid).**
`scripts/fetch_dem_tiles.py` samples terrarium z14 (~8 m native px)
onto a 20 m grid, `±8260` m, heights minus origin elevation
(`:27-33,91-103`), decode `:64-81`, stamps
`"source": "terrarium z14 tiles via scripts/fetch_dem_tiles.py"` (`:116`)
into `data/rogersville_elevation.json` (`:118-119`). Probed this run:
origin lat 34.848307/lon −87.319506, `abs_elevation_m` 204.72, step 20,
827×827, source = terrarium. **Shadow writer:** `scripts/fetch_map_data.py`
writes the *same file* from Open-Meteo at 500 m (`:20`, `:184-189`, `:215`,
`:249-250`) with **no `source` key at all** (`:225-233`) — running it
silently destroys both resolution (20 m → 500 m) and provenance.

**Claimed fetcher does not exist.** `scripts/fetch*.py` = only
`fetch_map_data.py` + `fetch_dem_tiles.py` (glob, this run).
`fetch_dem_3dep.py` appears only as future intent: `sources.json:39`,
`README.md:190-192` (collectors roadmap). `fetch_lidar.py`/`fetch_naip.py`
likewise absent (context for the lidar row, out of this lane).

**Blender sampler.** `blender_scene.py:683-686` loads the terrarium grid
into `terrain_math.ElevationSampler` (bilinear, edge-clamped,
`terrain_math.py:9-37`). Turner Lindsey profile: smoothed sampler profile
clamped ±0.20 m to raw DEM (`blender_scene.py:706-711`;
`terrain_math.py:188-190,261-266`). Terrain mesh
`Terrain_Rogersville_5Mi` built from the same sampler (`:1788`), then
hand-raised in lakebed zones where the terrarium sampler dips to −32…−36,
below the −32.1 water plane (`terrain_math.py:40-56`;
`blender_scene.py:1789-1823`).

**ground.bin bake (second-order, no DEM input).**
`tools/bake_blender_ground.py` reads the GLB, **not** the DEM file:
terrain node (`:31-33,141-142,267`), rasterized at 3 m (`:292`), then
road/bridge ribbons rasterized max-accumulated and `max()`-blended per
cell (`:106-116,294-305`) because terrain sits up to ~4.8 m below graded
roads (`:5-12`). Output int16 cm, sentinel −32768 (`:15-18,311-313`);
`web/ground.json` meta carries only bounds/step/file (`:319-320`) — no
source, bake date, or GLB hash. Every height in it is terrarium-derived
*through* the Blender mesh, but nothing in the artifact says so.

**Web export strips the provenance.** `scripts/export_web_town.py:153-170`
decimates the grid stride-2 into root `town.json` elevation (probed:
step 40 m, 414×414) copying only `grid_min_m/step_m/rows/cols/heights_m`
— the `source` field is dropped. Root payload `"source":"data/world"`
describes roads/buildings clip, not elevation (`:148-151`).

**Game fallback chain + race.** `game.js:3381-3384`: town load sets
`demHeight = groundHeight = sampleElevation(...)` (40 m bilinear,
edge-clamped `:177-192`). Independently, ground load wraps:
`groundHeight = grid ? grid : demHeight` (`:7018-7029`, sentinel→NaN
`:161-175`). **Order race:** if ground wins, town's `:3383` assignment
clobbers the wrapper and grid preference is lost for the session; if town
wins, the wrapper composes correctly. On bake fetch failure the catch
keeps the DEM (`:7029`); before town loads, `demHeight` is `() => 0`
(`:158`). Terrain mesh is built from whichever `groundHeight` exists at
build time (`:3385-3395`).

## 2. Accuracy implications for gameplay

Grade physics samples `groundHeight` ±2 m ahead/behind and applies
`v -= 9.81·grade·0.85` (`game.js:6242-6247,6268`); comments call it "the
real DEM" (`:6242`) — true of sampler→Blender parity (`:150-151`), silent
on source. Consequences by path:

- **Bake path (intended):** grade follows the *graded road profile*
  (smoothed, ±0.20 m-clamped to terrarium DEM on TL) — smooth, intended
  feel; inherits terrarium error only via that clamp.
- **40 m fallback path:** ±2 m probes sit inside one bilinear cell →
  grade is piecewise-constant per 40 m cell with steps at cell edges;
  sub-40 m relief (crowns, driveways) invisible; hills arrive as kicks.
  In raise zones the fallback has no lakebed raise → dips to −32…−36
  under the −32.1 plane return.
- **No-bake path:** player rides the raw undersampled DEM while the
  visible GLB roads sit up to ~4.8 m above terrain (`bake…py:8-9`) —
  sinking/floating vs. the mesh the camera shows.
- **Off-grid:** `sampleElevation` clamps to the boundary row/col
  (`:181-182`) — silent flat edge height, never NaN.

None of this is a terrarium-vs-3DEP accuracy measurement (no fetch this
lane); it is the *resolution/datum* exposure: 8 m native → 20 m grid →
40 m web fallback, origin-relative datum (204.72 m subtracted) that any
3DEP replacement must reproduce exactly or the world shifts ~205 m.

## 3. Claim-vs-truth table

| Surface | Claim | Truth | Cite |
|---|---|---|---|
| `data/sources.json` terms | 3DEP "Replaces the old terrarium z14 tiles" | Replacement never fetched; terrarium still shipped | `:38` vs `:39-40`; grid source field |
| `data/sources.json` fetched/used | "to fetch in Phase 1 (`fetch_dem_3dep.py`)"; `used:false` | **Honest** — script absent (glob `scripts/fetch*.py`) | `:39-40`; `README.md:190-192` |
| `CREDITS.md` (generated) | Repeats present-tense replacement to public readers | Regen reproduces the false tense verbatim | `CREDITS.md:34-39`; `generate_credits.py:47` |
| `web/credits.js` (screen) | Title + `used:false`, terms dropped | Honest by omission; screen filters `!used` | `credits.js:17-21`; `generate_credits.py:62-64` |
| `data/world/town.json` backdrop | `src:[osm, usgs_3dep_dem, naip]`, `conf:"measured"` | **False vertex** — landform source is terrarium, unmeasured 3DEP | `:30-34` |
| `data/rogersville_elevation.json` | `"source":"terrarium z14 tiles via fetch_dem_tiles.py"` | **Truthful** (only authoritative stamp) | probed; `fetch_dem_tiles.py:116` |
| Root `town.json` elevation | No source key (exporter strips it) | Provenance lost at the shipped-artifact boundary | `export_web_town.py:164-170` |
| `RECONSTRUCTION_CONFIDENCE.md` | "20 m DEM grid from terrarium z14… 204.72 m subtracted" | **Truthful** internal doc | `:70-73` |
| `game.js` comments | "the real DEM", "same sampler Blender grades with" | Parity true; source unstated | `:150-157,3385-3386,6242` |
| Downstream coverage doc | "USGS 3DEP terrarium DEM (20 m…)" — conflates both | Terrarium XOR 3DEP; the conflation is now propagating | `SWARM3_20261214_terrainplay.md:85-86` |

Hard-rule tension: `sources.json:9` ("Nothing whose licence cannot be
shown") + `:4` ("add a row BEFORE using") vs. a shipped grid whose source
has no row and an unshowable licence (`:38`). Slice S makes the texts
honest; only Slice M cures the licence exposure.

## 4. Top risks

- **R1 Licence/public claim:** public `CREDITS.md` + town backdrop assert a
  completed public-domain replacement; the shipped derivative is from a
  source the repo itself says it cannot licence-show. Highest exposure.
- **R2 Silent fallback race:** town-first vs ground-first ordering decides
  whether graded-road heights or the 40 m DEM drive grade physics
  (`game.js:3383` vs `:7024`); no warning either way.
- **R3 Shadow writer:** `fetch_map_data.py:249-250` overwrites the grid
  at 500 m from Open-Meteo, unlabelled — one casual run erases provenance
  *and* 25× resolution with no diff alarm in `tests/test_data_files.py:19-24`
  (shape-only assert).
- **R4 Partial-tile corruption on refetch:** missing terrarium tile →
  weight dropped, no renormalisation or failure (`fetch_dem_tiles.py:58-81`);
  absolute-elevation decode (~200 m) means a dropped corner biases cells
  by metres-to-tens-of-metres, silently.
- **R5 Inverse lie on a naive swap:** flipping `sources.json`/`used:true`
  (or even replacing `elevation.json`) without Blender rebuild + rebake
  leaves `ground.bin`/GLB terrarium-derived while claims say 3DEP.
- **R6 Datum/resolution shift:** origin subtraction, ±0.20 m road clamp,
  and raise zones are all tuned to this grid (`RECONSTRUCTION…:70-73`);
  a replacement at different datum/step without re-deriving them shifts
  roads, pads, and water plane coherently-wrong.

## 5. Correction slices

**S — Sources text only (no data change; boss apply + regen).**
Rewrite `sources.json:38-39` terms/fetched to the conditional form
already specced in `sourcesfix.md:194` ("allowed replacement… once
fetched. Not fetched as of 2026-12-14…"), keep `used:false`; add the
explicit shipped-grid disclosure (terrarium z14 via
`fetch_dem_tiles.py`, licence unshowable, boss decision: replace before
public release). Fix `data/world/town.json:32-33`: drop `usgs_3dep_dem`
from backdrop `src`, `measured`→`estimated` for landform. Fix
`terrainplay.md:85-86` conflation. Run `scripts/generate_credits.py`.
Does **not** cure R1's underlying licence exposure — it stops claiming
otherwise.

**M — Real 3DEP fetch path (the data cure).**
Write `scripts/fetch_dem_3dep.py`: query 3DEPElevation ImageServer/EPQS
over the same ±8260 m extent, same origin (from OSM snapshot), same 20 m
step, heights **relative to origin absolute elevation** (datum parity),
fail hard on any missing sample (no partial-weight decode), stamp
`source`/URL/accessed-date/native-resolution into the grid. Generate a
*candidate* beside the shipped grid; publish Δstats (mean/p95/max vs
terrarium) before swapping. Only then: replace `elevation.json` →
`export_web_town.py` → serialized Blender rebuild (terrain + road
grading re-derived) → `tools/bake_blender_ground.py` → rerun
`audit_road_terrain.py`/`audit_road_connect.py` + terrainplay numbers.
Flip `used:true` **last**, in the same commit as the rebaked
`ground.bin`. (Blender slot is boss-serialized; this lane did none of it.)

**L — Structural provenance (prevent recurrence).**
Carry `elevation.source` through `export_web_town.py:164-170` into root
`town.json`; add source + GLB hash/bake date to `ground.json`
(`bake_blender_ground.py:319-320`). Guard test: elevation source id ∈
`sources.json` rows with `used:true` (fails today — desired). Neutralise
the shadow writer: stamp `source` in `fetch_map_data.py:225-233` output
or retire its elevation half. Fix the `game.js` race: town load sets
`demHeight` only; wrapper composition stays solely at `:7024`. Decide
raise-zone parity for the fallback or log it when entered.

## 6. Proof bar

- **S done when:** `grep "Replaces the old terrarium"` returns nothing
  present-tense; `CREDITS.md` regen diff shows conditional text +
  disclosure; `data/world/town.json` backdrop `src` lacks `usgs_3dep_dem`;
  no grid/GLB/`ground.bin` bytes changed.
- **M done when:** `scripts/fetch_dem_3dep.py` exists and ran; candidate
  grid metadata names the 3DEP service + date + resolution; Δreport vs
  terrarium published; road/terrain audits + terrainplay rerun pass on
  the new grid; `ground.bin` rebaked from the rebuilt GLB (hash/date in
  `ground.json`); `used:true` lands only after all of the above.
- **Runtime done when:** both load orderings (town-first, ground-first)
  and ground-404 probing show `groundHeight` preferring the bake grid at
  known road points (grid value ≠ 40 m DEM value discriminates), and the
  grade probe (`game.js:6245-6247`) on a known hill matches the baked
  profile to ±0.05 m — not merely "no console errors".

*Skipped this lane (by instruction): no fetch (real 3DEP Δstats unknown),
no Blender rebuild, no bake, no code edits. Risk carried to boss: the
licence exposure (R1) survives Slice S by design.*

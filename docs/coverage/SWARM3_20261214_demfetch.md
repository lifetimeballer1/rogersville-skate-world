# SWARM3 2026-12-14 — real 3DEP DEM fetch implementation path (demtruth lane M design)

Scope: junction `rogersville-world` only. Game HEAD `52dbde2` (verified:
`git log --oneline -1` → `52dbde2` "guard census probe (inert)…").
CLOUD/LIGHT: **design only — no fetch, probe, build, browser, or code/data
edits.** Sole write is this file. Builds on
`SWARM3_20261214_demtruth.md` (audit today: shipped grid is terrarium z14,
not 3DEP) and `SWARM3_20261214_sourcesfix.md` row 3 / `:193-195`
(conditional honesty text for `usgs_3dep_dem`). This doc specs the data
cure (demtruth Slice M, `:184-196`): `scripts/fetch_dem_3dep.py` +
candidate grid + promotion + Blender rebuild + `ground.bin` rebake.

## Verdict

**GO, probe-gated, smallest-path.** Do not write a new DEM format, a new
sampler, or a new grid extent. The cure is one new script that re-derives
the *exact same* `data/rogersville_elevation.json` schema (827² @ 20 m,
±8260 m, origin-relative) from USGS 3DEP, writes a **candidate beside**
the shipped grid, and publishes a Δreport vs terrarium. Promotion,
Blender rebuild, rebake, and the `used:true` flip happen only after that
report is reviewed. **Expected grade/elevation deltas vs terrarium are
unknown until measured** — this design promises licence honesty and
schema parity, not higher fidelity (§5).

## Glossary (6)

- **Shipped grid** — `data/rogersville_elevation.json`: 827×827 @ 20 m over
  ±8260 m, origin-relative (204.72 m ASL subtracted), `source` =
  terrarium z14 (probed this run; 4,883,792 B).
- **Terrarium chain** — AWS `elevation-tiles-prod` RGB PNGs decoded
  `r·256+g+b/256−32768` (`scripts/fetch_dem_tiles.py:33,80`); native
  ≈7.84 m/px at this latitude (computed: `40075016·cos(34.848°)/(256·2¹⁴)`);
  licence unshowable per `data/sources.json:38`.
- **3DEP ImageServer** — the claimed source
  (`data/sources.json:33-41`): `3DEPElevation` ArcGIS ImageServer / EPQS,
  public domain; **never fetched** — `scripts/fetch_dem_3dep.py` absent.
- **Candidate grid** — the new script's only output in v1:
  `data/rogersville_elevation.3dep-candidate.json`, same schema, never
  silently overwriting the shipped grid.
- **ground.bin bake** — 3 m int16-cm `max(terrain, roads)` raster of the
  Blender GLB (`tools/bake_blender_ground.py:2-18,292-323`); derived from
  the GLB, not the DEM file — rebake is downstream of a Blender rebuild.
- **Promotion** — the single-purpose swap candidate → shipped grid,
  followed by export, rebuild, rebake; `used:true` flips **last**
  (demtruth R5: flipping claims earlier is an inverse lie).

## 1. Current DEM chain audit (targeted, file:line)

| Stage | Fact | Cite |
|---|---|---|
| Terrarium fetch | z14, `GRID ±8260`, `STEP 20`, constants `110574` / `111320` duplicated locally | `scripts/fetch_dem_tiles.py:27-33` |
| Decode bug | Failed tile → `None` cached; sample weight silently dropped, **no renormalisation, no failure** — absolute-elevation decode (≈200 m) biases cells by metres-to-tens-of-metres | `scripts/fetch_dem_tiles.py:54-62,77-81` |
| Grid write | Point-sample every 20 m node, `round(z − origin_z, 2)`, stamp `"source":"terrarium z14 tiles via scripts/fetch_dem_tiles.py"`, write shipped path | `:91-103,108-119` |
| Shadow writer | `fetch_map_data.py` writes the **same file** from Open-Meteo @ 500 m with **no `source` key** — one casual run destroys 20 m→500 m + provenance | `scripts/fetch_map_data.py:184-233,249-250` |
| Frame constants | Scene frame = legacy equirectangular (`110574`, `111320·cos(lat0)`), **not UTM** (diverges up to 76 m at fringe); inverse `legacy_meters_to_latlon` exists | `src/rogersville_world/geo.py:10-11,34-45,135-141` |
| Origin | `34.848307, −87.319506` (`PROJECT_ORIGIN_*`, = OSM snapshot origin); grid nodes at `−8260+20k` ⇒ origin is exactly node **[413][413]** | `geo.py:119-120`; `data/rogersville_osm.json` probed |
| Sampler contract | Reads only `grid_min_m, grid_max_m, step_m, rows, cols, heights_m`; bilinear, edge-clamped; row 0 = ymin (south), col 0 = xmin | `src/rogersville_world/terrain_math.py:12-37` |
| Blender load | `_load_project_data` → `ElevationSampler(elev)`; TL profile smoothed + clamped **±0.20 m** to raw DEM, water −32.1 | `src/rogersville_world/blender_scene.py:683-686,706-711` |
| Terrarium-tuned fixes | Lakebed `RAISE_ZONES` raise sampler dips (−32…−36) above −32.1 plane; never lowers | `terrain_math.py:40-61,73-93` |
| Web export | Stride-2 decimation → root `town.json` elevation @ 40 m, 414²; **`source` copied nowhere (provenance stripped)** | `scripts/export_web_town.py:153-170`; probed root payload |
| Bake | Reads GLB `Terrain_Rogersville_5Mi` + road nodes, rasterizes 3 m, `fmax` blend, int16-cm/sentinel −32768; `ground.json` meta = bounds/step/file only (no source/date/hash) | `tools/bake_blender_ground.py:31-33,263-274,292-323` |
| Runbook order | Bake (§3) runs after Blender build, before chunking; required whenever terrain/roads change | `docs/coverage/REBUILD_RUNBOOK.md:83-93` |
| Claims | `sources.json` row: `used:false`, fetched="to fetch…(`fetch_dem_3dep.py`)" (honest) but terms present-tense "Replaces the old terrarium" (false); `data/world/town.json` backdrop claims `usgs_3dep_dem`/`measured` (falsest vertex) | `data/sources.json:33-41`; demtruth `:134` |
| Test guard today | Shape-only: covers ±8050 m, `rows/cols == len(heights)`; no source/step/datum assert | `tests/test_data_files.py:19-24` |
| Deps reality | `pyproject.toml:1-8` declares **no dependencies**; `Pillow` (`fetch_dem_tiles.py:22`) and `numpy` (`bake_blender_ground.py:28`) are de-facto env requirements; no rasterio/GDAL anywhere | probed |

Extent in degrees (computed via `geo.legacy_meters_to_latlon`, `:135-141`):
lat `34.773606 … 34.923008`, lon `−87.409921 … −87.229091` for ±8260 m.
Display-rounded here; code must use the float inverse, never these literals.

## 2. `fetch_dem_3dep.py` spec (v1, minimal)

**Shape:** one new script beside `fetch_dem_tiles.py`, mirroring its
structure (stdlib `urllib`, `sys.path` src insert, constants section,
`main()`), importing frame math from `geo` instead of re-copying constants
(single source: `geo.py:10-11,119-120,135-141`). No new dependency: TIFF
decode via the smallest path the M1 probe validates (§2.3). CLI:

```
python scripts/fetch_dem_3dep.py [--probe-only] [--refresh]
    [--candidate-out data/rogersville_elevation.3dep-candidate.json]
    [--raw-dir data/raw/3dep_tiles] [--manifest data/raw/3dep_manifest.json]
    [--report-vs data/rogersville_elevation.json]
```

No `--promote` in v1. The script **never writes** the shipped grid path;
promotion is a separate reviewed commit (§3 step 4).

### 2.1 Inputs (fail hard before any network)

- Read `BASE_URL` + licence from `data/sources.json` id `usgs_3dep_dem`
  (`:37`); abort if the row is missing.
- Read origin from `data/rogersville_osm.json`; assert it equals
  `geo.PROJECT_ORIGIN_LAT/LON` (`geo.py:119-120`) — abort on mismatch
  (the terrarium script trusts the OSM file alone, `:85-88`).
- Constants are the shipped ones: `GRID_MIN/MAX = ±8260`, `STEP = 20`,
  `steps = 827` (`fetch_dem_tiles.py:28-30,94`). Assert
  `(2·8260)/20 + 1 == 827` and origin node index `413`.

### 2.2 M1 probe (read-only network; ` --probe-only`, nothing written to `data/`)

The ImageServer's current layers/resolutions/parameter names are
**unverified in this lane** (no fetch by instruction). Probe must record
into the manifest and STOP the slice if any answer is adverse:

1. `GET {BASE}?f=json` → layers, service capabilities, formats offered,
   pixel types, nodata value, and the finest layer covering the bbox.
2. **Native resolution gate:** record finest available native res
   (expected candidates ≈10 m (⅓″) or ≈3 m (1/9″) — *expected, not
   verified*). If finer-than-20 m is unavailable (e.g. only ≈30 m (1″)),
   STOP: a 30 m source decimated to 20 m nodes is coarser than terrarium's
   7.84 m native px — licence-cured but fidelity-regressed; boss decides.
3. One `exportImage` test tile → decode check (§2.3) + alignment
   calibration (§2.4) + EPQS cross-check at origin.

### 2.3 Tile fetch + decode

- **Blocks:** 128×128 nodes (≈2560 m), 1-node halo each side ⇒
  7×7 = **49 requests**, sizes 130×130 interior, last edge 59+2.
  Per block: bbox from node-range corners via `legacy_meters_to_latlon`
  (`geo.py:135-141`), expanded 1 step (20 m in degrees) per side.
- **Request** (parameter names confirmed against probe `?f=json`, exact
  URLs + response sha256 recorded per tile in manifest):
  `exportImage?bbox=<lonMin,latMin,lonMax,latMax>&bboxSR=4326&imageSR=4326
  &sizeColumns=&sizeRows=&format=tiff&pixelType=F32&interpolation=RSP_Bilinear&f=json`
  (ArcGIS JSON envelope → href/etag handling exactly as probe finds it;
  degrees sent as-is — the OSM-snapshot frame the scene frame derives
  from — with `bboxSR/imageSR` recorded in the manifest. Never send UTM
  coords: scene↔UTM divergence is the `geo.py:36-37` trap.)
- **Sample semantics:** node-centre point sample (server bilinear to the
  requested size), **not** cell-mean — parity with the terrarium script's
  point sampling (`fetch_dem_tiles.py:98-103`) and the sampler's node
  meaning (`terrain_math.py:20-37`). The 40 m web fallback and ±0.20 m
  road clamp already smooth downstream; inventing a cell-mean here would
  silently change road-adjacent heights.
- **Decode:** F32 single-band TIFF. Preferred: stdlib `struct` strip
  reader (~40 lines: tags 256/257/273/277/278/279/284, BitsPerSample=32,
  SampleFormat=3) — only if probe returns plain striped uncompressed
  TIFF. If probe returns tiled/compressed, fall back to Pillow
  (already required by `fetch_dem_tiles.py:22`) and record which path
  decoded. rasterio/GDAL only via a separate boss-approved dep slice.
- **Fail hard (the terrarium bug, inverted):** HTTP error after 3 retries
  (exp. backoff), dimension mismatch, nodata/NaN/non-finite in any
  *interior* node, or sha mismatch on cache reuse ⇒ exit ≠ 0, **no
  candidate written** (temp file + atomic rename only on full success),
  shipped grid untouched. Halo nodata = warn only.
- **Cache/resume:** raw bytes `data/raw/3dep_tiles/r{br}_c{bc}.tiff`
  (add `data/raw/3dep_tiles/` to `.gitignore` — raw tiles regenerable
  from manifest URLs+sha; manifest itself committed). Rerun skips a tile
  only if sha256 matches manifest **and** request URL identical;
  `--refresh` forces refetch.

### 2.4 Alignment calibration (the #1 correctness risk)

ArcGIS `exportImage` pixel-centre convention is assumed, not verified.
Before the full run: sample 3 known points (origin node [413][413], one
TL-corridor node, one corner node) from the probe tile and from EPQS
(point endpoint named in `sources.json:34` title). Pass = tile-vs-EPQS
≤ 0.10 m at all 3 **and** no systematic half-pixel bias (a 10 m shift on
slopes reads as metre-scale Δ concentrated on gradients — check Δ vs
local gradient sign). On failure: shift bbox by half a step (10 m) once,
recalibrate, record `halo_offset_m` in manifest; second failure = STOP,
do not paper over with a fudge constant. Recorded calibration is part of
provenance, rechecked if the service layer changes.

### 2.5 Candidate output (schema parity is the contract)

Keys `terrain_math.ElevationSampler` reads (`terrain_math.py:12-18`) —
**identical names, types, order-of-rows semantics, rounding**:

```json
{"origin": {"lat": 34.848307, "lon": -87.319506, "abs_elevation_m": <float>},
 "grid_min_m": -8260.0, "grid_max_m": 8260.0, "step_m": 20.0,
 "rows": 827, "cols": 827, "heights_m": [[round(z_rel, 2), …], …],
 "source": "USGS 3DEP elevation via scripts/fetch_dem_3dep.py"}
```

- `abs_elevation_m` = candidate absolute height at node [413][413]
  (origin node exists exactly; deterministic, no invented interpolation —
  the terrarium script's continuous origin sample (`:91,103`) lands on
  the same node within its bilinear cell).
- `z_rel = z_abs(node) − abs_elevation_m` — datum parity is mandatory:
  −32.1 water plane, raise zones, and every baked height assume
  origin = 0 (`docs/RECONSTRUCTION_CONFIDENCE.md:70-73`).
- **Additive provenance keys only** (sampler ignores extras — it reads
  the 5 named keys, `terrain_math.py:13-18`): `source_url`,
  `accessed_date` (UTC ISO date at runtime), `native_resolution_m`
  (probe), `service_nodata`, `request_srid`, `tile_manifest` (relpath).
- Written as `json.dumps(elev)` single-line like `:119` (≈4.9 MB).

### 2.6 `--report-vs` (the Δgate; print-only, no writes)

Vs the shipped grid, same-shape assert first: mean/median signed Δ,
p50/p95/max **|Δ|**, % cells |Δ| > 0.1 / 0.5 / 2 m, for (a) whole grid,
(b) `RAISE_ZONES` subset (import `terrain_math.py:45-46`), (c) elevation
range. These are **investigate triggers, not pass claims**: e.g. p95 |Δ|
> 2 m or a gradient-correlated bias pattern ⇒ suspect alignment/datum
(§2.4) and STOP before promotion regardless of licence benefit.

## 3. Integration into the pipeline (slice order)

| # | Slice | Action | Gate |
|---|---|---|---|
| S | Honesty text (parallel, land first) | `sources.json:38-39` → conditional form (spec: sourcesfix `:193-195`); `data/world/town.json` backdrop drops `usgs_3dep_dem`, `measured`→`estimated`; regen credits | demtruth §6 S-bar |
| M1 | Probe | `--probe-only` (§2.2): service JSON, native-res gate, 1-tile decode + alignment calibration; manifest skeleton committed | Native < 20 m and calibration ≤0.10 m, else STOP |
| M2 | Fetch + tests | Full `fetch_dem_3dep.py`; offline tests (synthetic F32 TIFF fixture built in-test; nodata-fail; [413][413] anchor; schema-parity vs shipped keys; sampler smoke on candidate) — **no network in tests** | Candidate exists; shipped grid byte-identical (`git diff` empty on it) |
| M3 | Δgate | `--report-vs` published in the slice PR/doc; boss reviews raise-zone subset + gradient-bias check | Trigger thresholds (§2.6) reviewed, not auto-passed |
| M4 | Promote + export | Candidate → `data/rogersville_elevation.json` (one-purpose commit; terrarium grid recoverable via `git restore`); `export_web_town.py:153-170` gains one line carrying `"source": src.get("source")` into root `town.json` elevation (12-line JS sampler reads named keys only — `web/game.js:177` — additive key safe) | Root `town.json` shows 3DEP source |
| M5 | Rebuild + rebake (boss-serialized Blender slot) | **Pre-check first:** candidate stats inside `RAISE_ZONES` + lakebed depth vs −32.1 (if 3DEP does not dip, zones are harmless no-ops — `raised_ground_z` never lowers, `terrain_math.py:73-93`; if it dips deeper, zones need re-derivation *before* rebuild). Then full rebuild (terrain + roads regrade from new sampler, `blender_scene.py:683-686`), then bake per `REBUILD_RUNBOOK.md:83-93`; bake meta gains additive `source`/`baked_date`/`glb_sha256` keys (`bake_blender_ground.py:319-320`; game reads `params.file` etc. — `web/game.js:7045-7047` — additive safe) | Bake log: coverage ≥99.90%, no `new=…sentinel` road point, bytes == cols·rows·2 |
| M6 | Flip + guards | `sources.json` `usgs_3dep_dem`: `used:true`, `fetched:"<date> via scripts/fetch_dem_3dep.py"`, terms past-tense (§4); `generate_credits.py` regen (`:47,62-64`); rerun `audit_road_terrain.py` + `audit_road_connect.py` + terrainplay recompute; extend `tests/test_data_files.py:19-24` (step==20, `source` startswith "USGS 3DEP", source id ∈ `sources.json` used-rows); neutralise shadow writer — stamp `source` in `fetch_map_data.py:225-233` output or retire its elevation half | §6 proof bar |

Out of scope here: the `game.js` load-order race (town-first/ground-first,
demtruth R2 — separate lane), `fetch_lidar.py`/`fetch_naip.py` collectors,
any sampler/grid-format change (rejected: parity is the point).

## 4. Licence / attribution text (exact, post-promotion)

`data/sources.json` row `usgs_3dep_dem` after M6 (regenerates both
`CREDITS.md` and `web/credits.js` via `generate_credits.py:47,62-64`):

- `license`: `"Public domain (US Government work)"` (KEEP, `:36`)
- `url`: KEEP `:37` (3DEPElevation ImageServer)
- `terms`: `"Ground elevations for the terrain grid and road profiles, derived from USGS 3DEP elevation (3DEPElevation ImageServer), U.S. Geological Survey — public domain (U.S. Government work). Replaces the terrarium z14 tiles (licence could not be shown)."`
- `fetched`: `"<YYYY-MM-DD> via scripts/fetch_dem_3dep.py (data/raw/3dep_manifest.json)"`
- `used`: `true`

Credit line as rendered: *"USGS 3DEP elevation (3DEPElevation
ImageServer) — elevation grid derived via `scripts/fetch_dem_3dep.py`,
accessed `<date>`."* USGS public-domain works carry no legal attribution
requirement; the credit is repo policy (`sources.json:4` "add a row
BEFORE using") and recorded here so the cure is auditable, not courtesy
only. Until M6, Slice S text stays (not-fetched conditional + terrarium
disclosure) — never flip early.

## 5. Expected deltas vs terrarium 827² @ 20 m — honestly unknown

**No numeric delta is promised or predicted in this design.** Until M2/M3
measure `candidate − terrarium` node-by-node, all of the following are
open: mean/p95 |Δ|, lakebed depth in raise zones, and road-profile feel.
What can be said structurally:

- Node grid, extent, datum, sampler, and downstream smoothing/clamps are
  unchanged, so Δ is purely source difference (terrarium's undocumented
  underlying DEM + its epoch/datum, vs 3DEP's). Terrarium encoding
  quantisation (`b/256` ≈ 4 mm, `:80`) is negligible either way.
- **Fidelity is not automatically better:** terrarium native ≈7.84 m/px;
  if the probe finds only ≈10 m 3DEP native, the new grid is
  licence-clean but natively coarser (M1 gate exists for this). If ≈3 m
  native is served, point-sampling to 20 m nodes captures sub-20 m
  features *at nodes* that terrarium's 8 m px already mostly had — the
  20 m node spacing, not the source, is the binding resolution limit.
- Gameplay exposure is mostly insulated by design: bake-path grade
  follows the graded road profile (smoothed, ±0.20 m-clamped,
  `terrain_math.py:261-266`), so source Δ reaches roads only through
  that clamp + terrain mesh; the 40 m web fallback feels Δ directly.
- Any large or gradient-correlated Δ is evidence of *our* alignment/datum
  error (§2.4), not source truth — hence the M3 STOP triggers.

## 6. Top risks

1. **Half-pixel alignment** between ArcGIS export grid and our nodes —
   silent, slope-correlated error. Mitigated only by §2.4 calibration;
   never by eyeballing Δ stats.
2. **Datum/SRID shift** — feeding UTM or wrong SRID into the request
   shifts the grid (scene↔UTM diverges to 76 m at fringe, `geo.py:36-37`);
   origin-node anchoring + EPQS cross-check are the detectors.
3. **Coarser native than terrarium** (§5) — licence cure, fidelity
   regression. M1 native-res gate stops it from landing unnoticed.
4. **Partial@tiff decode variance** — tiled/compressed TIFF breaks a
   stdlib reader mid-run; fail-hard + sha-cached tiles (§2.3) mean a
   decode failure is loud and resumable, never silent-weight-drop.
5. **Inverse lie (promotion without rebuild/rebake)** — GLB/`ground.bin`
   stay terrarium-derived while claims say 3DEP (demtruth R5). Slice
   order M4→M5→M6 + flip-last prevents it; keep `used:false` until M6.
6. **Terrarium-tuned terrain fixes** — raise zones, −32.1 water plane,
   ±0.20 m clamp were tuned against this grid (`terrain_math.py:40-61`;
   `blender_scene.py:706-711`). M5 pre-check measures the candidate in
   exactly those zones before the serialized rebuild.
7. **Shadow writer recurrence** — `fetch_map_data.py:249-250` can still
   overwrite the promoted grid @500 m unlabelled. M6 stamps/retires it
   and the extended shape+source test (`test_data_files.py:19-24`) fails
   loudly if it happens again.

## 7. Proof bar

- **S done:** no present-tense "Replaces the old terrarium" remains;
  `CREDITS.md` regen shows conditional text; town backdrop lacks
  `usgs_3dep_dem`; zero grid/GLB/`ground.bin` bytes changed.
- **M1 done:** manifest probe section records service JSON facts,
  native res, nodata, decode path, alignment ≤0.10 m at 3 EPQS points
  (or STOP recorded with the adverse fact). No candidate yet.
- **M2 done:** candidate passes schema parity (5 sampler keys, 827²,
  step 20, row0=ymin spot-check vs sampler), [413][413] == origin_abs,
  offline tests green, shipped grid untouched, 49/49 tiles sha-logged.
- **M3 done:** Δreport (§2.6) published and boss-reviewed; triggers
  dispositioned in writing. Promotion without this = slice failure.
- **M5 done:** rebuild + rebake logs show coverage ≥99.90%, all 4 bake
  road points numeric (no sentinel), `ground.bin` bytes == cols·rows·2
  (`tools/verify_rebuild.py:280-286`), `ground.json` carries
  source/date/GLB-sha; raise-zone pre-check recorded.
- **M6 done:** `used:true` + past-tense terms land **in the same commit
  set** as the rebaked `ground.bin`; credits regen diff clean;
  road/terrain + road-connect audits rerun on the new grid; extended
  `test_data_files.py` guards (step/source/used-row) green; shadow
  writer stamped or retired.

*Skipped this lane (by instruction + ponytail): no probe (ImageServer
parameter names, layers, native resolution, nodata, and TIFF layout all
remain unverified until M1), no fetch, no Δ measurement, no Blender slot,
no bake, no code edits. Risk carried: every quantitative claim about
3DEP-vs-terrarium deltas is deferred to M3 measurement — anyone quoting
expected improvements before M3 is guessing.*

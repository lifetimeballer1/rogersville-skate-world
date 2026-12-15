# Rogersville Skate World — "Right Place, Real Connection" update plan

A plan for making the roads and buildings match the real Rogersville as closely as a
game needs to: everything in its true location, roads meeting each other properly,
and roads sitting on the terrain with no float, no sink and no lip.

Plan only: no world geometry, world data or world build stage is changed by this
document. The only code that changed with it is the panel that displays it
(`index.html`, `web/plan.js`, and the one staging line in `.github/workflows/pages.yml`
that serves this file).

---

## 1. What the project actually is right now

Two repositories hold this world, and they are not the same world.

| | `rogersville-skate-world` | `skate-game` |
|---|---|---|
| State | **the live line** — `origin/feat/rogersville-skate-world` at `ef1d38f` (2026-12-14) | a fork frozen around 2026-12-12 |
| Map geometry | Blender GLB pipeline (`rogersville_blender.glb`, ~16–29 MB, packed) | procedural `town.json` only |
| Ground the player rides | `web/ground.bin`, a 3 m baked raster (2271 × 2671, 12.1 MB) | 20 m DEM sampled in `game.js` |
| Audit trail | `docs/coverage/` — 14 critic rounds + 6 measurement audits | none |
| `data/world/roads.json`, `buildings.json` | present (600 KB / 656 KB) | absent |
| Local checkout | **39 commits behind origin** | up to date |

The local `rogersville-skate-world` working tree is also behind its own branch by 39
commits — the code in this folder is not the code that builds the current map. Any work
has to start from origin, or it will be building the wrong thing.

**Recommendation:** `rogersville-skate-world` is the only line of work; `skate-game` is an
archive. Two divergent worlds is itself a "wrong location" bug waiting to happen.

---

## 2. Three root causes behind "doesn't look like the real place"

### 2.1 Two coordinate frames, and one of them stretches

`data/world/` is true UTM 16N (EPSG:26916). The Blender scene and everything the browser
draws is in a *legacy equirectangular* frame (`geo.latlon_to_meters`: fixed
`cos(lat0)` scale, `110574 m/deg` north).

That approximation does not stay put as you leave the origin. Measured in
`data/geodesy_audit.json`:

| | mean | max |
|---|---|---|
| Turner Lindsey corridor | 1.9 / 2.3 m (dx / dy) | **6.93 m** |
| All 803 OSM roads | mean magnitude **22.5 m** | **76.5 m** |

The error is not random — it is a smooth stretch that grows with distance from the
origin, so the whole town is quietly sheared. Every road, house and driveway inside the
corridor is internally *consistent* (they were all projected the same wrong way), which
is why it looks fine close up and drifts at the edges. But "everything in the right
location" cannot be true in this frame, and no amount of geometry work fixes that.

### 2.2 There is no junction. At all.

`road_mesh.py` extrudes **one ribbon per OSM way**: a mitered offset profile swept along
the polyline. Junction handling is limited to this:

```python
# build_tier1_road_mesh, _profile()
ch = 0.02 if (i == 0 or i == n - 1) else curb_height   # curb taper, first/last point only
```

So at a T-junction the side street's ribbon runs to the edge of the crossing road's
carriageway and stops, and — because `strip_meta` is constant along the whole polyline —
**its 15 cm curb and 3 m sidewalk run straight across the mouth of the junction.** No
corner radius, no kerb return, no junction polygon, no stop bar placement, no suppression
of the crossing yellow line. Overlapping asphalt from two ribbons at the same nominal
z is the only thing making it look connected.

The same mechanism is why driveways read wrong: 48 of the town's service ways are treated
as ordinary roads, and 36 of those get `build_tier1_road_mesh` — a driveway with a raised
curb and a sidewalk running up it.

`docs/coverage/DOWNTOWN_DETAIL_AUDIT.md` already states the consequence plainly: the 48
downtown service ways get "no corridor grading, no `_add_drive_ribbon`", so their mouths
"sit on raw DEM under 24 m triangles". Only 38 hand-authored `DRIVE_CORRIDORS` exist, all
on Turner Lindsey.

### 2.3 Four different "grounds", and no single number for whether the road meets it

| What | Where | What it is |
|---|---|---|
| DEM sampler | `terrain_math.ElevationSampler` | 20 m USGS 3DEP grid — the raw truth |
| Terrain mesh | `Terrain_Rogersville_5Mi` | adaptive 24 m grid, refined to 6 m near roads, **cut only — never filled up to the road** |
| Road ribbons | `Roads_Tier1_Core`, `Roads_Tier2_Batch_*` | extruded profiles + skirt polygons hanging below |
| Baked ground | `web/ground.bin` | terrain rasterised at 3 m, then **MAX-blended with the road raster** so the player can't sink through the gap |

The two existing audits disagree by an order of magnitude, and nothing reconciles them:

- `scripts/audit_road_terrain.py` (pure Python, mirrors stage 1) writes
  `data/road_terrain_audit_failures.csv` with **59 findings, worst +0.13 m**. Essentially clean.
- `docs/coverage/FLOAT_ROAD_AUDIT.md` (measured on the shipped GLB) finds road surface above
  terrain **median +0.19 m, p90 +0.75 m, 17.4 % of horizontal road triangles > 0.5 m,
  worst +4.76 m**.

Both are honest measurements of different things. The Python one checks the world against
the terrain it built with the same rules (self-consistent); the GLB one checks the world a
player actually sees. The MAX-blend in `ground.bin` hides the difference from the player by
lifting the ground up to the road — which is why the float is invisible in the HUD and
visible in a screenshot.

Buildings have the same shape of problem. After the 2026-12-12 footprint-base rebuild:

| Metric | Before | After |
|---|---|---|
| Float > 0.3 m | 35.5 % | **3.3 %** |
| Float > 1 m | 5.6 % | 0.9 % |
| Sunk > 0.5 m | 26.8 % | **68.0 %** |

Floating was traded away for half-buried. Nothing sits on the ground correctly on a slope,
because one flat base cannot match terrain that varies across a footprint.

---

## 3. Fidelity targets (the definition of done)

Game-scale, not survey-grade. Measured on the **shipped artifacts**, not on the build code.

| # | Target | Measured by |
|---|---|---|
| P1 | Every road node and building vertex within **0.5 m p95** of true UTM ground truth | new frame audit |
| P2 | **0** ribbons crossing another road's carriageway | junction audit |
| P3 | **0** curb/sidewalk strips crossing a junction or driveway mouth | junction audit |
| P4 | Every junction has a corner radius sized to its road class, and its markings stop at the junction | junction audit |
| P5 | Road − ground: **≥ −0.02 m and ≤ +0.05 m p95** across the contact band; **≤ 0.30 m p95** at the shoulder edge; **0** cells where road sits > 0.10 m above the ground raster | ground audit |
| P6 | **0** buildings floating > 0.3 m, **0** sunk > 0.3 m, measured on rendered geometry | float audit |
| P7 | All ~106 in-rect service ways carry a graded corridor and a flush flared mouth | driveway audit |
| P8 | Every photo station 1–10 scores **≥ 8/10 by the local**, against allowed evidence only | local |
| P9 | Bare roadside: **< 2 km** of the audited 24 km (from 11.25 km) | rural tails audit |

---

## 4. The update, phase by phase

Each phase states what changes, where, and how we know it worked. Phases 0–4 are the
"right location / right connection" core; 5–7 are what makes it read as Rogersville rather
than as a generic town.

### Phase 0 — Put the work on solid ground (no geometry)

1. Fast-forward `rogersville-skate-world` to `origin/feat/rogersville-skate-world`, or
   re-clone. Confirm the working tree has `web/ground.bin`, `web/blender_buildings.json`,
   `tools/bake_blender_ground.py`, `tools/chunk_glb.py`, `docs/coverage/`.
2. Declare `skate-game` an archive. No new work there.
3. Fix the served-path bug found by the perf audit: the GLB references
   `Textures/colormap.png`; the file exists at `assets/imported/Textures/colormap.png`
   but resolves 404 on the live site, so materials fall back to a flat colour (dark
   building shells in every screenshot). Fix the path or embed it.
4. Decide the frame (see section 6).

*Verify:* a clean build runs; the colormap 404 is gone from the console; `pytest tests -q` green.

### Phase 1 — One audit of record for "does the road meet the ground"

Measurement only. No geometry changes. This phase exists because right now nobody can say
whether a fix helped.

1. New `scripts/audit_road_connect.py`. Inputs: the shipped GLB, `web/ground.bin`,
   `data/world/roads.json`. Outputs:
   - per 1 m station along every road: ribbon surface z, terrain-mesh z, ground.bin z, and
     the three pairwise deltas;
   - the same, measured on the **contact band** the player's foot/tyre actually uses;
   - percentile tables per road class and per named road;
   - a worst-20 list with coordinates (the current worst is one 15 m cluster at scene
     (60.8, -1598.5), `Roads_Tier2_Batch_2`, +4.76 m).
2. Add the junction inventory: how many shared OSM nodes join two or more ways; how many
   ribbons currently cross another carriageway; how many curb/sidewalk strips cross a mouth.
3. Write `docs/coverage/ROAD_CONNECT_AUDIT.md` with the baseline. Bridges are reported
   separately and excluded from the road-float metric — a deck floating 1.2–2.3 m over a
   creek is correct, and the current audit counts it as a defect (95.8 % of bridge
   triangles "> 1 m"), which obscures the real numbers.

*Verify:* one number, on the shipped artifact path, that every later phase must improve.
Reconcile it against both existing audits and state which one was wrong and why.

### Phase 2 — Flip the scene frame to UTM, in one step

The whole point of the update depends on this, and it must happen before junction
geometry is built — otherwise the junction work is done in a stretched frame and then
stretched again.

1. New `scripts/migrate_scene_frame.py`:
   - rewrite `geo.latlon_to_meters` to delegate to `utm_project` (so OSM-derived geometry
     lands in true UTM by construction);
   - convert every stored scene-frame constant through `geo.scene_to_utm`: `FOCUS_RECT`,
     `DRIVE_CORRIDORS`, `_drive_base_z` anchors, `RAISE_ZONES` in `terrain_math.py`,
     `_LEE_MID_JUNCTIONS` in `geo.py`, hero lot constants in `blender_scene.py`,
     `data/photo_spots.json` x/y, `tools/bake_blender_ground.py` `ROAD_POINTS`, probe points,
     and test fixtures;
   - leave the *relative* shape of each constant untouched — they were placed against the
     distorted map, so they move with it.
2. Verification, per converted constant: `scene_to_utm(p)` matches `p` after conversion to
   within 1e-6 m, and the round trip is exact (`geo.py` already implements both directions
   exactly). Then `scripts/audit_geodesy.py` must report zero divergence by construction.
3. Re-run the full build + the frame audit + Phase 1's audit.

*Verify:* P1. Every road node within 0.5 m p95 of true UTM. The 76.5 m fringe error is gone.
Road-to-house distances unchanged to < 0.01 m (they should be — same map, better frame).

*Consequence to accept up front:* every stored coordinate in the project changes value, so
all prior critic scores and screenshots become non-comparable. That is why this is one
atomic step, taken once, and never half-taken.

### Phase 3 — The junction system

The heart of "roads connect perfectly".

1. **Data.** New `data/world/junctions.json`, written by `scripts/build_world_data.py` from
   the OSM snapshot. A node referenced by two or more highway ways is a junction. Per
   junction: centre, incident way ids with approach bearings, the widest incident
   carriageway, turn angles, and whether it is a T, a cross or a fork. `conf: measured`
   (shared node ids are the evidence — `audit_geodesy` already proves the ways share nodes
   exactly). Ways are **split at every junction node** so every road piece terminates at a
   junction centre.
2. **Geometry.** New `src/rogersville_world/junction_mesh.py`:
   - **Junction polygon** = union of the terminal carriageway rectangles of its incident
     roads, plus a **corner fillet** at each corner. Fillet radius by class: ~6 m for a
     residential T, ~9–12 m for US-72 / AL-207, smaller where the data's turn angle is
     sharp. One asphalt surface, one set of UVs — no coincident overlapped triangles.
   - **Kerb return.** Each incident street's curb terminates in an arc that runs into the
     crossing street's curb. 3–5 segments is plenty at this scale, and it is the single
     detail that makes a junction read as a junction.
   - **Sidewalk suppression.** No sidewalk or curb within the junction polygon; the
     sidewalk crosses on the far side with a dropped-kerb crossing only where evidence
     shows one.
   - **Markings.** Centre lines stop at the junction edge. Stop bars at the approaches that
     OSM tags as minor; crosswalks only where a source shows one (NAIP or a photo).
3. **`road_mesh.py`** gains `trim_at` (terminate an approach on the junction boundary) while
   keeping the existing miter for the body of the road. The `i == 0 or i == n-1` curb taper
   becomes a real kerb return.
4. **Driveways as their own class.** A driveway is not a road: no curb, no sidewalk, a
   **flared mouth** (~0.5–1 m widening over the last 3 m), flush with the road edge, its own
   material, and its own graded terrain corridor. Extend `DRIVE_CORRIDORS` from 38
   Turner-Lindsey entries to all ~106 in-rect service ways by generalising `_drive_base_z`
   from the TL profile to a per-frontage profile.
5. Junction polygons feed the terrain grading list exactly like roads do (Phase 4), so the
   fillet corners are graded, not interpolated.

*Verify:* P2, P3, P4, P7. Junction audit: 0 pavement inside another road, 0 mouths with a
sidewalk, every fillet present, all ~106 driveways with a graded corridor.

### Phase 4 — Terrain conforms to the road, instead of being carved under it

Today the terrain is **cut only — "never filled up to the road"**, deliberately, because
filling the corridor buries driveways. That is the reason the road floats. Fix the cause,
then the behaviour can change:

1. Give driveways and parcels their own graded corridors (Phase 3.4). Once a house's
   driveway carries its own ground, filling the road corridor no longer swallows it.
2. Replace cut-only with **cut + fill inside the road corridor**, then a controlled
   **shoulder apron**: flush at the pavement edge, sloping away to -0.10 m at ~2 m and
   -0.18 m at ~26 m, i.e. a real verge, not a cliff. (The rural skirt already trends this
   way since R28/R29; make it universal and stop the near-vertical skirt lip that reads as
   a paved trench in the renders.)
3. Grade junction polygons and fillets exactly, at their true surface height.
4. **Widen the fine terrain band.** Today only cells within 8 m of pavement refine to 6 m;
   everything else is 24 m. The shoulder apron is therefore interpolated across triangles
   that cannot hold it. Refine to 3 m within the shoulder band.
5. **Regenerate `web/ground.bin` from the conformed terrain** and add an assertion that the
   terrain raster and the road raster agree under the carriageway within 0.05 m — so the
   MAX-blend stops being load-bearing and becomes a safety net.
6. Retire or re-point `scripts/audit_road_terrain.py`: it currently validates a world that
   is no longer the one shipped.

*Verify:* P5. Road − ground in the contact band between -0.02 and +0.05 m p95; at most
0.30 m p95 at the shoulder edge; zero cells with the road > 0.10 m above the ground raster.
The +4.76 m cluster is gone.

### Phase 5 — Buildings that sit on the ground, at their real height

1. **Footing, not a flat base.** Per footprint: `base_z = min(terrain over footprint) -
   0.05`; then a visible plinth/foundation of height `max(terrain) - min(terrain)` across
   the footprint, in concrete. Slopes over ~1.5 m get **stepped footings** (2–3 steps)
   rather than one long wall. This kills both numbers at once: 3.3 % float and 68 % sunk
   become about 0 and about 0, because a building on a slope visibly stands on a foundation
   instead of being pushed into the hill.
2. **Real heights from lidar.** Write `scripts/fetch_lidar.py` against the metadata already
   in `data/raw/usgs_lidar_AL_17Co_1_2020_ept.json` (the collector has been "planned" since
   2026-12-12 and does not exist). Per building, from DSM − DTM plus roof-plane
   segmentation: eave height, ridge height, roof shape (flat / gable / hip / shed), roof
   pitch, porch and carport detection from footprint concavity. Written into
   `buildings.json` as `conf: measured`, with the lidar tile cited in `src`.
3. **Footprints.** Cross-check OSM against Microsoft building footprints and Overture;
   where they disagree by more than ~1 m, resolve against the 2023 NAIP raster and record
   the resolution. Hand fixes go in `overrides.json` — never in stage code.
4. **Appearance stays honest.** Wall colour, doors, sign detail remain `seen` (photo) or
   `unknown` and therefore absent. The rules in `AGENTS.md` are the right call and this
   update does not weaken them.

*Verify:* P6 on the float audit, plus a new count: buildings whose eave height is `measured`
versus `estimated` (report both, claim neither as verified).

### Phase 6 — The roadsides and the geometry defects that make it read as Rogersville

1. **Bare roadside tails.** `docs/coverage/RURAL_TAILS_AUDIT.md` already root-caused 11.25
   km of bare ribbon with line numbers, and the fixes are small and surgical: the odd-road
   parity skip (`if r_idx % 2 != 0: continue`), the `FOCUS_RECT` gate on tier-2 trees and
   houses, `coords[::3]` sampling, the 75 m cell dedupe, and axis-aligned ±14 m offsets
   instead of perpendicular ones. Target under 2 km.
2. **The unlanded geometry defects.** The critic has re-issued the same orders since R7/R8
   and the total has sat at 94/280 for six rounds. These are the ones actually capping the
   score, and they are all connection defects of the kind this update is about:
   raised deck/slab seating on US-72, ditch and stream ribbons rendering as paved channels,
   the tl688 raised concrete ramp driveway (re-issued three times), white slab pads in five
   views, wire-less poles, the cupola steeple, the flowerless crepe-myrtle, and tiered pines
   rendering inside pano views.
3. **Re-anchor QA on allowed evidence.** The current critic rounds are scored `bl2_*`
   against `sv_*` — Street View panes. The repo's own hard rule is *"No Google Maps,
   Street View or Earth, in any form: no screenshots, downloads, tracing, scripted requests,
   panoids, tiles, or 'just checking'."* Every critic round from R21 onward breaks that rule,
   and it also explains the plateau: the target images cannot be used, so the loop is
   tuning toward something the project is forbidden to look at. Those `sv_*` references must
   not enter git, and the QA loop must be rebuilt on 2023 NAIP (aerial, allowed) plus the
   local's own photos from `docs/PHOTO_LIST.md`.

*Verify:* P8 and P9, with side-by-sides the local scores.

### Phase 7 — Ship it and hold the line

1. Add Phase 1's audits to `.github/workflows/` as a gate, so a rebuild that regresses
   junctions, float or road-to-ground fails before it deploys.
2. One build produces `rogersville_blender.glb` (chunked — `WEB_PERF.md` re-measured and
   reversed the earlier verdict: chunking wins, -23 % to -69 % triangles), `ground.bin`,
   `town.json`. No hand-edited generated files.
3. Write the numbers into `docs/coverage/` so the next person inherits measurements rather
   than claims.
4. Phone play test. The local scores it. Below 8/10, fix what they name.

---

## 5. What this update deliberately does not do

- **Not survey-grade.** Targets are "recognisable within a few seconds" and "nothing floats,
  sinks or has a lip". 5 cm is a target for the contact band, not for the whole town.
- **No invented appearance.** Wall colours, doors, signs stay absent until a photo shows
  them. `unknown` is a valid answer and stays one.
- **No interiors, no brand art, no copied murals, no mascots.** Unchanged.
- **No third-party dependency** for any of this. Junction and terrain maths stay pure
  Python in `src/rogersville_world/`, as the repo already is.
- **No new asset packs.** Lidar and NAIP are already in `data/sources.json`.

---

## 6. Order, size, dependencies

```
Phase 0  solid ground          S    <- blocks everything
Phase 1  one audit of record   M    <- blocks 4 and 7; can run beside 2
Phase 2  UTM frame flip        L    <- blocks 3 and 5; single atomic step
Phase 3  junction system       L    <- the core of the request
Phase 4  terrain conformed     L    <- needs 3.5 (driveway corridors)
Phase 5  buildings grounded    M    <- lidar collector is the long pole
Phase 6  roadsides + defects   M    <- independent, can be interleaved
Phase 7  ship + gate           S
```

Phases 3 and 4 are the ones that deliver exactly what was asked for and should not be
split across two sittings: a junction that is trimmed correctly but graded by 24 m
triangles still shows a lip.

**Three decisions needed before Phase 2 starts:**

1. **`rogersville-skate-world` as the only line, `skate-game` archived?** Two divergent
   worlds is the cheapest possible way to lose work.
2. **Approve the UTM flip as one atomic step?** It is the honest fix, it is what makes
   "right location" true at the fringe (up to 76.5 m), and it invalidates every prior
   critic score and screenshot. It cannot be done halfway — `AGENTS.md` is explicit that a
   half-flip moves roads metres away from their houses.
3. **The photo run (`docs/PHOTO_LIST.md`, 10 stations + 4 drive-throughs).** Without it,
   appearance stays `unknown` and the visual score is capped by what NAIP can show —
   roofs, footprints, trees, driveways and layout, but no walls and no street detail.

---

## 7. Evidence index

| Number used above | Source |
|---|---|
| 6.93 m / 22.5 m / 76.5 m frame divergence | `data/geodesy_audit.json` |
| Road +0.19 m median, p90 +0.75 m, 17.4 % > 0.5 m, worst +4.76 m | `docs/coverage/FLOAT_ROAD_AUDIT.md` |
| Buildings float 35.5 -> 3.3 %, sunk 26.8 -> 68.0 % | `docs/coverage/FLOAT_ROAD_AUDIT.md`, "After rebuild" |
| 59 findings, worst +0.13 m | `data/road_terrain_audit_failures.csv` |
| 38 `DRIVE_CORRIDORS`, all TL; 48 town service ways ungraded | `docs/coverage/DOWNTOWN_DETAIL_AUDIT.md` |
| 11.25 km bare of 24 km, with the five root causes | `docs/coverage/RURAL_TAILS_AUDIT.md` |
| 9 ways with no sidewalk; 26 of 249 in-rect ways referenced by id | `docs/coverage/DOWNTOWN_ROADS.md` |
| 94/280 for six rounds, same defects re-issued | `docs/coverage/CRITIC_ROUND2{9,30,31,32,33,34}.md` |
| `colormap.png` 404; submission and GLB size figures | `docs/coverage/WEB_PERF.md` |
| Ground raster MAX-blend of terrain + roads | `tools/bake_blender_ground.py` |
| No junction geometry; endpoint-only curb taper | `src/rogersville_world/road_mesh.py` |
| Scene frame is not UTM; flip is atomic | `AGENTS.md`, `docs/RECONSTRUCTION_CONFIDENCE.md` section 2 |

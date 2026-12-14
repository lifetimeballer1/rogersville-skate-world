# Set-dressing Blender pass spec (MODELS lane, one slice)

Consumes `data/world/dressing.json` (982 records: 978 driveways
[963 derived + 15 tagged-extended], 4 fences; **0 mailbox/hydrant/bin** —
the OSM snapshot has no tagged mailboxes/hydrants and its only 2
waste-basket nodes fall outside the corridor, so **no point props are
placed by this pass**, explicitly). All line refs are
`src/rogersville_world/blender_scene.py` unless named otherwise, verified
2026-12-14. Scene frame throughout (dressing.json coords are scene metres).

## 1. Consumption points

**New stage** `build_stage_dressing(project_root)` registered in
`scripts/build_in_blender.py` `run_all()` after the lot stages (which own
`_drive_path` wrappers at `:3911,:4195,:4717-20,:5087`), appending into one
or more `MeshBuffer`s converted with `mesh_buffer_to_object`
(`:650`, pattern `Lot1205_Details` `:3422`) into the landmarks collection.
One object name: `Dressing_Details` (see §4 for why the name matters).

**Driveways — reuse `_add_drive_ribbon` (`:785-887`), do not write a new
ribbon builder.** Per record, in `dressing.json` order:

- *Tagged* (`conf` measured or `extended:true`): polyline as-is.
  Dedup guard first: skip when the OSM way is already built as a stage-1
  road ribbon (service ways are road records; the stage-1 road jobs build
  them — cf. downtown service treatment `:1457-62`) or within 10m of an
  authored `DRIVE_CORRIDORS` path (mirror `:1471-73`). Expect most of the
  15 to skip; the rest place as measured/estimated geometry.
- *Derived* (`derived:true`): 2-point centreline hints. Trim the road end
  back along the connector direction by (road `width_m`/2 − 0.3m) so the
  ribbon ends **on the pavement edge**, not the centreline; extend the
  building end 0.5m past the footprint-edge point so no gap shows.
  Width: record `width_m` if present else 3.6m (authored corridors run
  3.4–4.2m, `:743-782`). Material: `material_hint` is advisory only —
  ribbons take the existing lots' gravel material index (the
  `_drive_path` default at `:4717-20`), texture from `_add_drive_ribbon`'s
  hardcoded `trim_roads/sidewalk_concrete` rect (`:822`).
- *Grading (required, stage 1):* dressing paths must be added to the
  stage-1 grading loop (`_grade_drive_corridor :1436-53`, driven by
  `DRIVE_CORRIDORS :743-782` + downtown OSM service ways `:1464-75`) with
  the same skip-within-10m-of-authored rule, or ribbons float/sink on raw
  24m DEM triangles. This mirrors the existing sync contract ("Mirrors the
  `_drive_path` calls in the lot stages below — keep in sync", `:740-42`).

**Fences — post-and-rail pattern from the lot stages** (`:3702-13`):
posts 0.16×0.16×1.15m boxes every ~4m along the polyline
(`trim_arch/wood_deck`), two rails at 0.55m/1.0m via `_beam`
(`:3712-13`). Generalise the straight-run code to polyline densification
(posts at path vertices + every ~4m interpolated, z from sampler).
4 records, 520m total. Do not use `_sv_fence_run` (`:7617`, downtown
chain-link variant) — wrong character for yard fences.

**Mailboxes/hydrants/bins: none.** Zero source records; the lot-stage
`_mailbox` helper (`:4722-28`) stays unused by this pass. No invented scatter.

## 2. Performance contract

- Static geometry only, appended to details buffers with **existing atlas
  materials** (`trim_roads`/`trim_arch` indices already in each stage's
  materials list) — opaque, so the merge step absorbs dressing prims by
  material like everything else. No new materials, no textures.
- **No collision:** dressing objects go to visual collections only, never
  `11_COLLISION_MESHES` (`COLLISION_COLLECTION :100`, built solely by
  `build_stage_collision_meshes :18034`), and produce no rects (§4).
- **Tri budget** from `_add_drive_ribbon` station math (stations every
  ~2m `:812`, 3 quads per gap = 6 tris `:867-76`, +2 end-cap quads `:879-87`):
  ≈ 3·length + 4 tris per driveway; fences ≈ 36 tris per 4m span
  (post box 12 + 2 rail boxes 2×12).

  | class | records | total length | est. tris |
  |---|---|---|---|
  | derived driveways | 963 | 20,976m | ~66,800 |
  | tagged driveways | 15 | 2,632m | ~8,000 |
  | fences | 4 | 521m | ~4,700 |
  | **total** | **982** | | **~79,500 (+1.7% of 4.8M world tris)** |

- **Caps:** upstream filters already bound the input — derived lengths
  2.0–39.9m (rule `(2m, 40m]`, none <2m or >40m in the file), tagged
  ≤390m. Placement-side guard: assert total dressing tris ≤150k in the
  stage return dict; if exceeded, Phase B records are halved by priority
  (tagged first, then shortest derived) — do not silently drop.

## 3. Scope / phasing

- **Phase A:** records with centroid in downtown rect
  x[1900,2700] y[−3400,−2600] (**111**, all derived) ∪ lot-1205 rect
  x[80,220] y[−800,−620] (**3**) = 114 records, ~8k tris.
  Prove renders: lot1205 before/after (existing lot stage views) + one
  downtown street from spawn. Boss-score target ≥8/10: yards read dressed,
  no floating ribbon ends (see tolerance below), no ribbon crossing a
  neighbouring building visibly.
- **Phase B:** remaining 868 corridor records (town-wide derived driveways
  + remaining tagged/fences), same stage, widened scope flag.
- **End tolerance (the contract):** data records validate ≤0.007m XY touch
  to road centreline and building edge. Grading changes only z, so plan-view
  touch is preserved exactly; z-touch comes from `_drive_base_z` flush logic
  — first 3m at road profile −0.05 (`:732-35`) with ribbon top_off +0.06
  when flush (`:838-41`) → ribbon meets pavement within ~0.1m vertically;
  elsewhere top sits 0.12±0.04m over capped ground (`:736-37`) with
  0.25–0.40m skirts burying edges (`:845-58`). Acceptance: no visible gap
  or float at either end in prove renders at eye level.

## 4. Risks

- **Derived connectors cross parcels/fences/other drives** (straight
  shortest segments, no parcel data exists to route them). Mitigation
  available now: none in data; visually acceptable at rural lot scale but
  flag for owner — Phase B may need a crossing check against buildings.json
  footprints (reject connectors whose segment intersects a third footprint)
  before placement. Downtown Phase A connectors are short (median ~21m
  townwide) and mostly across the host lot's own yard.
- **Z-fighting/sinking on slopes:** flush offsets above keep ribbons
  0.01–0.16m proud; the 0.6m-slope building rule does not apply to ribbons,
  but stage-1 grading (§1) is what makes this hold — skip it and ribbons
  will clip through 24m DEM triangles. Do not skip grading.
- **Extractor interference (collision must not see dressing):** the
  extractor (`tools/extract_blender_buildings.py`) name-excludes by regex
  (`:44`) — `Dressing_Details` matches **no** excluded token, so name alone
  does not protect it. The real guard is geometric and already sufficient:
  ribbon components are ~0.3–0.5m tall and fence runs ~1.15m, both below
  `HEIGHT_MIN = 2.2` (`:50`, filter at `:243`), so classify rejects them
  even though their hull areas pass. Belt-and-braces follow-up (extractor
  lane, not this slice): add `dressing` to `EXCLUDE_RE`.
- **Merge-step absorption:** merge groups by (cell, material) — dressing
  prims on atlas materials merge into neighbouring static geometry
  seamlessly; any dressing material with transparency would be excluded
  there, another reason to stay on opaque atlas mats.
- **Double-build:** tagged driveways and authored lot corridors overlap
  existing geometry (§1 dedup guards). Without them the symptom is z-fought
  double ribbons at lot mouths — the prove renders must include one
  authored-corridor lot (e.g. lot1295 drive) to check.

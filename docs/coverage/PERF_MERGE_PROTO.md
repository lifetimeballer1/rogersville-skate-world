# Static-merge prototype — measured results (PERF_MERGE_PROTO)

Prototype only: no shipped asset or repo code changed. Scripts ran from temp
copies of the `tools/chunk_glb.py` logic; outputs are in temp, not the repo.

## Raw material (what the game actually loads)

- Loader: `web/game.js` loads `assets/imported/rogersville_blender.glb`
  (29,248,848 bytes, `EXT_meshopt_compression` + `KHR_mesh_quantization`).
- Pages staging (`.github/workflows/pages.yml` line 37) copies
  `assets/imported/*.glb` verbatim — there are no separate chunk files.
  "Chunks" are the 3×3 spatial tile nodes (`*_t00`…`*_t22`, 143 of them)
  produced by `tools/chunk_glb.py` inside the one packed GLB, then meshopt
  repacked with gltfpack.
- Shipped packed structure: 10,199 nodes (10,191 with meshes), 580 meshes,
  574 materials, 0 skins, 0 animations, 0 instanced nodes. 28,362 primitive
  instances total (draw-call upper bound if everything were visible).

## Method

1. **Counts (packed JSON, no decode needed):** every mesh node assigned to a
   chunk tile by `_tNN` suffix (tile nodes) or world-AABB centre (per-node
   meshes), tiles = `chunk_glb.X_EDGES/Z_EDGES` thirds. Triangles from
   accessor counts. Mergeable = mode 4, no morphs, attrs ⊆
   POSITION/NORMAL/TANGENT/TEXCOORD_*/COLOR_* (the chunk_glb rule set).
2. **Geometry proof (tile t12, downtown/spawn):** ran the repo's unmodified
   `chunk_glb.py` on the plain source (`rogersville_skate_world.glb` →
   304MB plain chunked, tris preserved 4,798,443 = packed total exactly),
   then merged t12 in temp: per source primitive, bake world matrix into
   POSITION (float64→float32), NORMAL/TANGENT via inverse-transpose +
   renormalize, winding flipped when det<0, passthrough TEXCOORD/COLOR;
   concatenate per (material, attribute-signature) with index offsets.
3. **Repack:** gltfpack (`%TEMP%\opencode\gltfpack.exe`, v1.3) `-cc`, with
   and without the pipeline's `-kn -km`, on original vs merged t12 subsets.
4. **Headless A/B:** three.js page (vendored r169 + MeshoptDecoder), same
   spawn camera (2279.6, eye 6, looking north), screenshots compared.

## Per-tile measurements (packed shipped GLB)

| tile | nodes | prims | tris | materials | merged calls* |
|---|---|---|---|---|---|
| t00 | 11 | 15 | 81,277 | 13 | 13 |
| t01 | 493 | 1,096 | 459,605 | 195 | 195 |
| t02 | 6,660 | 19,254 | 2,137,091 | 146 | 146 |
| t10 | 12 | 16 | 122,496 | 13 | 13 |
| t11 | 216 | 640 | 410,257 | 34 | 34 |
| t12 | 2,732 | 7,194 | 1,408,101 | 294 | 294 |
| t20 | 2 | 2 | 11,969 | 2 | 2 |
| t21 | 13 | 17 | 107,170 | 14 | 14 |
| t22 | 52 | 128 | 60,477 | 24 | 24 |
| **total** | **10,191** | **28,362** | **4,798,443** | 574 distinct | **735** |

\* merged calls = distinct materials per tile (one merged primitive per
material per tile). Exclusions at this stage: **0** — no skinned, animated,
instanced, morph or non-triangle primitives exist in the shipped pack.

## Conservation proof (tile t12 geometry)

- Sources: 2,727 nodes (27 tile nodes), 7,189 prims, 1,407,897 tris,
  3,007,387 verts, 4,223,691 indices → merged: 294 groups (= 294 distinct
  materials; attribute signatures uniform per material), tris/verts/indices
  **identical** (1:1 concatenation, no dedup).
  (Track A counted 2,732 nodes / 1,408,101 tris by AABB-centre assignment —
  5 boundary nodes / 204 tris differ by assignment method.)
- Bbox: merged == union of sources, max abs diff 9e-7 m (float32 rounding).
- Normals: 8 sampled verts on rotated node `Tier1_Steeple_246` match an
  independent quaternion-rotation calculation at dot = 1.000000.
- Headless A/B at spawn camera (t12 subsets, both packed `-cc`):
  original **6,056 calls / 1,281,009 tris** vs merged **94 calls /
  1,405,243 tris** (−98.5% calls, +9.7% tris from coarser per-material
  bbox culling). Screenshots (`audit_renders/proto_orig_t12.png`,
  `proto_merged_t12.png`) are visually identical.
- Repack sizes (subset GLBs carry all textures, so absolute MB is not
  whole-map comparable; delta is): original 30.78 MB vs merged 36.25 MB
  (**+17.8%**) at default `-cc`; with `-kn -km`: 35.57 MB vs 43.82 MB
  (**+23.2%**). Merged vertex streams compress worse (long-range index
  offsets, interleaved source order). Both variants emit the same
  gltfpack quantization warnings the current pipeline already produces.

## Phone impact estimate (honest bounds)

- Whole map: 28,362 primitive instances → ≤735 merged calls (−97%).
- Spawn-forward (WEB_PERF baseline: chunked trial 1,058 calls / 1.35M tris;
  chunking note says the forward frustum intersects nearly every tile):
  merged submitted calls ≈ sum of visible per-tile material groups,
  measured 94 for t12 content alone at the spawn camera vs 6,056 before.
  Expect roughly −90% calls in dense views, ~600–735 worst-case ceiling
  whole-map. Shadow-pass calls drop by the same factor.
- Cost: submitted tris +~10% in the measured view (per-material bboxes span
  most of a tile, so culling weakens); packed size +18–23% (whole map
  29.2 MB → ~35 MB estimated). Net win if submission/CPU-bound (the
  SwiftShader evidence is submission-bound); roughly tris-neutral-to-negative
  if a real phone GPU is vertex-bound at ~1.4M tris/view.

## Risks

- **Culling granularity:** tiles are 2.27×2.67 km. Per-material merged
  bboxes still span most of a tile. A finer merge cell (500–1000 m) would
  recover culling at still-trivial call counts — recommended over tile-size
  merges if tris regress in-game.
- **Transparency sorting:** nil today — all 574 shipped materials are
  `OPAQUE` (no BLEND/MASK). Keep an exclusion guard for any future
  transparent material; merging those into one mesh would break per-object
  sort order.
- **Shadows:** merged casters reduce shadow-pass calls but rasterize by
  merged bbox; expect the same +~10% shadow tris profile.
- **Per-node toggling loss:** anything the game shows/hides by node
  (templates at origin, extras, dynamic sets) must be excluded from merge
  groups, or the toggles silently stop working.
- **Pack flags/quantization:** repack must use the shipped pipeline's exact
  gltfpack flags; default `-cc` and `-kn -km` differ by ~5 MB on t12 alone
  and both warn on position quantization (449% error metric) — that warning
  is pre-existing pipeline behaviour, but verify against the golden pack.

## Recommendation: SHIP (as a pipeline step, with guards)

Merge is proven conservative (tris/verts/bbox/normals) and cuts dense-view
draw calls by ~98% at +10% tris / +18–23% packed size. Integration point:
a new `tools/merge_glb.py` in the existing pipeline, run **after**
`chunk_glb.py`/`prune_glb.py` and **before** gltfpack, operating on the
plain chunked GLB (same Reader/world-matrix pattern as chunk_glb):

1. Group static mesh-node primitives by (tile or finer cell, material,
   attribute signature); bake transforms as prototyped here.
2. Exclude: transparent materials, skinned/animated/instanced/morph nodes,
   and any node sets the game toggles by name.
3. Re-measure the full pack (size, spawn/downtown/TL688 calls+tris via the
   WEB_PERF probe method) before publishing; consider 500–1000 m cells if
   tris regress.

## Boss decision 2026-12-14 (post hybrid measurement)
Cliff, no knee: --reuse-max 4 -> 33.2MB packed but prims 28,373 (vs 28,450 unmerged, -0.3%); bake-all -> 1,728 prims at 62.55MB. Ship this rebuild UNMERGED (29.6MB packed; chunk culling + auto-quality governor as before). Merge is post-beta: proper fix is instancing reused template meshes in the loader (shared accessors, ~1 draw call per template per tile) instead of baking occurrences. Tool default --reuse-max 4 kept (size-safe); a large value only if a future build accepts ~62MB packed.

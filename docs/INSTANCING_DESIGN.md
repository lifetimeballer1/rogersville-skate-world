# Loader instancing design — reuse template meshes at load, not in the pack

Status: DESIGN ONLY (2026-12-14). No code or asset changes. Boss decision
recorded in `docs/coverage/PERF_MERGE_PROTO.md:131-132`: the rebuild ships
UNMERGED (41.2 MB packed, build #4) because baking was a cliff — reuse-4
33.2 MB at 28,373 prims (no call win), bake-all 62.55 MB at 1,728 prims.
Deferred fix named there: "instancing reused template meshes in the loader
(shared accessors, ~1 draw call per template per tile) instead of baking
occurrences." This doc designs that fix and reuses the shipped module.

## 1. Current state

### 1.1 How the chunked GLB loads today (`web/game.js:2197-2233`)

`loadBlenderMap()` loads `assets/imported/rogersville_blender.glb` with
`GLTFLoader` + `MeshoptDecoder` (`game.js:2198-2200`), then traverses once:

- `o.updateMatrix()` + `o.matrixAutoUpdate = false` on every node — local
  matrices composed once, static thereafter (`game.js:2202-2204`).
- Every mesh: `castShadow = false`, `receiveShadow = true`
  (`game.js:2205-2207`). World meshes therefore cost zero shadow-pass calls.
- `scene.add(map)`; procedural town meshes and parked fleet hidden
  (`game.js:2209-2226`). On error the procedural town stays as fallback.
- Collision never touches this graph: footprints come from `town.json`
  (`pushOut`, `game.js:3640`) and the separate collision GLB.

Sharing at load is already real: three r169 `GLTFLoader` turns a
multi-primitive mesh into a Group of one Mesh per primitive
(`web/examples/jsm/loaders/GLTFLoader.js:3871-3883`), and nodes sharing a
mesh index receive `.clone()`s that share geometry/material references
(`GLTFLoader.js:2771-2775,4095-4097`). So today 6,160 tree nodes already
share one geometry in GPU memory — they just issue 12,320 draw calls.

Verified shipped pack (`assets/imported/rogersville_blender.glb`,
41,242,572 B, counted 2026-12-14): 10,410 nodes, 10,402 mesh nodes,
684 meshes, 549 materials (all OPAQUE, 547 double-sided), 0 skins,
0 animations, 21,261 primitive instances. Structure is flat: 9,892 mesh
nodes are scene roots, 510 sit one level down. The 207 `*_tNN` tile-baked
meshes carry world-baked verts + identity transforms (542 prims, stay
as-is); the other 10,195 are per-instance placements (trees, houses,
props) with TRS node transforms (9,133 scaled, 9,086 rotated). Placements
are NOT parented under tiles — any per-tile grouping must bucket by world
position using the chunk edges (`tools/chunk_glb.py:32-33`,
`tools/merge_chunks.py:61-62`), not by scene-graph parent.

Top reuse in the shipped pack (mesh uses × prims; plain-source names in
parens): mesh 23 — 6,160 × 2 (Tree2.002/.003/.004 deduped by gltfpack,
518 tris ea), mesh 20 — 1,430 × 3 (ProcTree_brush_wall, matches the
merge-lane histogram exactly), mesh 284 — 383 × 2 (ProcTree_pine_2),
mesh 9 — 249 × 1, mesh 24 — 230 × 2, mesh 8 — 168 × 1 (building-type-a),
mesh 135 — 120 × 1, mesh 22 — 105 × 3 (ProcTree_bush_2). The merge lane's
28,450-prim / 1,728-bake-all totals are from its own input build
(`PERF_MERGE_PROTO.md:132`); counts here are the shipped #4 pack — same
world, same shape, different intermediate.

### 1.2 What `web/instancing.js` (survival merge) already does

Already imported and wired: `instanceRepeatedMeshes(map)` runs behind
`?inst=1` (`game.js:26,2214-2222`), never by default. Measured on the real
map once (`docs/SURVIVAL_DESIGN.md:40-42`): 28,362 → ~1,134 estimated
calls (641 measured at the entrance), but visible tris rose to 3.46M, so
it was left off. That tris rise is the one flaw to fix (see §2).

API contract (`web/instancing.js`):

- `instanceRepeatedMeshes(root, {minCount=2, includeTransparent})`
  (`:71-79`) groups visible static meshes by signature =
  geometry.uuid + material uuid(s) + cast/receive shadow + renderOrder +
  layers + frustumCulled + group count (`:55-66`). Each group ≥ minCount
  becomes one `InstancedMesh` sharing the first mesh's geometry/material
  (`:124-131`), instance matrices = rootInverse × mesh.matrixWorld
  (`:139-140`), sources removed but retained (never disposed) under a
  `root.userData` record (`:141-160`) so `restoreInstancing()` puts the
  exact graph back (`:175-200`).
- Exclusions are conservative and correct for this map: skinned, points/
  lines/sprites, morphs, invisible, transparent (unless opted in)
  (`:37-46,97-98`). All 549 shipped materials are OPAQUE, so nothing is
  lost to the transparent exclusion today.
- Caller-loaded contract: it only collapses what the loader already
  shared (geometry.uuid equality) — no cloning, no re-decode. World
  template meshes plug in with zero new plumbing: trees (6,160-use mesh),
  brush walls (1,430), pines (383), house archetypes (168/81/61/46…),
  hydrants/signs/poles all arrive as shared-geometry clones.
- Known limitation: one global `InstancedMesh` per signature at root,
  `computeBoundingSphere()` over ALL instances (`:151`) → whole-world
  sphere → effectively never frustum-culled. The 6,160-tree mesh alone
  submits 518 × 6,160 ≈ 3.19M tris every frame (matches the measured
  3.46M). Shadows are copied from the first mesh (`:126`) — with the
  game's `castShadow=false` pass running first, that stays false. ✓

Verdict: reuse and extend this module. Do not write a second instancer.

## 2. Design

Extend `instanceRepeatedMeshes` with cell bucketing; keep every existing
behavior as the default (cell = whole root, as today, so
`instancing_test.html` is untouched).

1. **Bucket key = signature + cell.** New opt `cellSize` (metres, 0 =
   legacy global). Cell from the instance's world translation (matrixWorld
   element 12/13/14 — already computed at `instancing.js:139`), using the
   same XZ edges as the 3×3 chunk tiles for phase 1. Each (signature,
   cell) group with count ≥ minCount becomes one `InstancedMesh`, added
   under a per-cell `Group` (`instanced-cell-<i>-<j>`) under root.
   Singletons stay as ordinary meshes (correct for tile-baked meshes:
   unique geometry per tile → count 1 → never grouped; their identity
   transform at origin can never pollute a bucket because grouping needs
   a shared geometry.uuid first).
2. **Culling granularity: per-cell InstancedMesh.** `computeBoundingSphere`
   (`:151`) now spans one cell, so the renderer culls whole cells.
   Quantified in §3: whole-map ceiling rises slightly vs global
   (1,431 vs 1,343 calls) but submitted calls/tris drop whenever a cell
   is off-frustum or behind camera. Caveat from the merge prototype: at
   spawn the forward frustum "intersects nearly every tile"
   (`PERF_MERGE_PROTO.md:83-84`), and tiles are 2.27×2.67 km — so 3×3
   bucketing alone recovers little at spawn; the 500–1,000 m cell option
   (already recommended for merges, `PERF_MERGE_PROTO.md:97-100`) is the
   lever if tris regress. Cells are a runtime opt, not a re-pack.
3. **Shadows: unchanged.** `castShadow=false` set by `game.js:2206`
   before the pass; copied to every InstancedMesh (`instancing.js:126`).
   Zero shadow-pass cost, exactly as today.
4. **Materials/textures: unchanged.** Signature includes material uuid;
   atlas materials are shared today and stay shared. No per-instance
   color needed (world GLB carries no per-instance tint; tinted dynamic
   fleets are separate JS clones, `game.js:1532-1537,1676-1681`).
   `setColorAt` stays unused. Double-sided materials (547/549) behave
   identically on InstancedMesh.
5. **Dynamic objects: excluded by construction.** Pass runs only on
   `blenderMap` (`game.js:2216`). Traffic cars (`game.js:1669`), peds
   (`:1925`), player rigs are separate GLB clones with their own mixers;
   skinned meshes are skipped (`instancing.js:39`). Nothing moves.
6. **No node toggles exist on the map.** The game traverses the Blender
   map uniformly with no per-node show/hide (`tools/merge_chunks.py:38-42`),
   so collapsing placements cannot break a toggle. Template-original
   nodes at origin (`Arch_*_Template`, `Archetype_house_*` scene roots)
   become instance 0 of their signature — rendered exactly where they
   render today. (Merge tooling still excludes them,
   `merge_chunks.py:32`; instancing needs no such exclusion.)
7. **Gate change in `game.js:2214-2223`:** replace `?inst=1` with
   `?inst=global|tile|500` (cellSize choice), stats to
   `window.__rsw.instancing` as today. Default stays OFF until §4 proofs
   pass; flipping the default is then a one-line gate removal.

## 3. Measured projections

Basis: shipped #4 pack recount (above) + merge-lane totals
(`PERF_MERGE_PROTO.md:132`) + prototype t12 A/B (`:68-72`: original
6,056 calls/1.28M tris → merged 94 calls, +9.7% tris).

| Option | Packed size | Whole-map call ceiling | Submitted tris/view |
|---|---|---|---|
| Today, unmerged (#4 shipped) | 41.2 MB | 21,261 prims (28,450 on merge-lane build) | spawn baseline 1.35M (`:83`) |
| Bake-all merge (rejected) | 62.55 MB | 1,728 prims | +~10% vs today (`:90`) |
| Reuse-4 hybrid merge (rejected) | 33.2 MB | 28,373 prims (−0.3%) | — |
| **Loader instancing, global** | **41.2 MB (unchanged)** | **1,343** | **~3.46M measured** (`SURVIVAL_DESIGN.md:41-42`) — all cells always submitted |
| Loader instancing, 3×3 tiles | 41.2 MB (unchanged) | 1,431 (178 instanced meshes + 711 in-tile singletons + 542 tile prims) | t12 placements: 4,934 prims → 278 calls; spawn est. ~350–450 total vs 6,056 subset today |
| Loader instancing, 1000 m cells | 41.2 MB | 1,607 | fewer cells submitted/view than 3×3 |
| Loader instancing, 500 m cells | 41.2 MB | 1,867 | " |
| Loader instancing, 250 m cells | 41.2 MB | 2,412 | " |

Assumptions: every prim = 1 call when visible (three counts per
geometry+material group; loader emits per-prim meshes,
`GLTFLoader.js:3871-3883`); instance matrices from decoded node TRS are
bit-identical to what the renderer uses today (one extra matmul at
`instancing.js:139`, root is an untransformed scene so it is an exact
copy); GLB untouched so packed size, decode, and meshopt memory are
identical to today, plus ~20,008 instance matrices ≈ 1.3 MB.

Headline: loader-only instancing lands the bake-all call win
(21,261 → ~1.4k whole-map ceiling, −93%) at **zero packed-size cost**
(41.2 MB vs 62.55 MB bake-all) — the only option that gets both.

## 4. Implementation plan (phased, loader-only)

Files touched: `web/instancing.js` (cell bucketing opt),
`web/game.js:2214-2223` (gate modes). Nothing else; no pipeline change,
GLB unchanged throughout.

1. **Baseline (exists):** run shipped `?inst=1` on the real map; record
   `window.__rsw.instancing` stats + `renderer.info` at spawn/downtown.
   (Survival merge already measured ~1,134 est. / 641 at entrance.)
2. **Prototype on one template class — trees:** add `cellSize` bucketing
   to `instancing.js`; apply with a high `minCount` (e.g. ≥100) so only
   the mega tree mesh (6,160), brush wall (1,430) and pine (383) collapse,
   3×3 tile cells. Headless proof at spawn + downtown: `renderer.info`
   calls/tris before/after, screenshot pixel-diff = 0 (pattern in
   `web/instancing_test.html:151-175`).
3. **All templates:** drop minCount to 2 (houses 168…, props, signs) —
   same code path, no new logic. Re-measure; if tris regress at spawn,
   switch cellSize to 1000 m then 500 m (table §3) and re-measure.
4. **Ship gate:** pixel-identical screenshots at spawn/downtown/TL688,
   call drop confirmed, collision spot-check unchanged (footprints are
   town.json-driven, §1.1 — prove one blocked doorway still blocks),
   `restoreInstancing` round-trip on the real map. Then remove the flag
   gate (default ON, `?inst=off` escape hatch).

Risks:

- **Per-instance overdraw (main risk).** Global instancing already proved
  it: calls −90%+ but tris 1.35M → 3.46M (`SURVIVAL_DESIGN.md:41-42`).
  Per-tile cells only cull behind-camera tiles; spawn-forward sees
  nearly every tile (`PERF_MERGE_PROTO.md:83-84`). Mitigation is step 3's
  finer cells; if a phone GPU is vertex-bound at ~1.4M tris/view
  (`:91-93`), finer cells or fog-distance mesh hiding must follow —
  measure on device before calling it done.
- **Matrix precision in quantized pack.** Packed GLB uses
  `KHR_mesh_quantization` + meshopt; node TRS decode to float32 JS
  matrices and instance matrices reuse those exact values — no new error
  source beyond today's per-mesh modelMatrix. Pixel-diff proof covers it.
- **Meshopt-decoded shared geometry memory.** None added: loader already
  decodes each shared geometry once and clones share the buffer
  (`GLTFLoader.js:2775`); instancing adds only instanceMatrix buffers.
- **Future transparent materials.** Excluded by default
  (`instancing.js:98`); all 549 materials are OPAQUE today. Keep the
  guard; any future BLEND/MASK material simply stays un-instanced.
- **Multi-material geometry.** Loader emits per-prim meshes with single
  materials (`GLTFLoader.js:3871-3883`), so InstancedMesh never sees a
  material array from this loader path. If that changes, `signatureOf`
  (`instancing.js:58`) already distinguishes arrays — re-verify then.

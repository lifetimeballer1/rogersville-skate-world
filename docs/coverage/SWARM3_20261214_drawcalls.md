# SWARM3 2026-12-14 — Draw-call source analysis (Arm0 baseline)

Scope: read-only audit. No browser run, no GLB parse, no code edits for this
lane. Sources: `SWARM3_20261214_perfarm0.md` (Arm0 [M]), `web/instancing.js`,
`web/game.js` loader section, `tools/chunk_glb.py` + `tools/merge_chunks.py`,
`src/rogersville_world/blender_scene.py` (build stages), and prior measured
docs named inline. Junction HEAD at audit time was `93fc92e` (brief said
`80d325f`); `web/instancing.js` is unchanged between the two and the loader
lines below were read at current HEAD.

Labels: **[M]** measured (Arm0 or cited prior run), **[C]** code-evident in
current HEAD, **[I]** inferred estimate (arithmetic from [M]/[C], formula or
anchor shown), **[U]** unknown, **[T]** proposed threshold.

## Verdict

- The ~1,052 downtown calls are **not** ~1,000 unique building shells. The
  Blender builder already merges most content into per-material buffers
  (`Tier1_Rogersville_Buildings`, `Roads_Tier2_Batch_*`, `Trees_<species>`,
  `*_Details` — `blender_scene.py:2068,3297,3786`, grep of
  `mesh_buffer_to_object(`), `chunk_glb.py` then splits map-spanning buffers
  per material per 2.27×2.67 km tile, and loader instancing collapses the
  per-instance placements that remain. What is left submitting downtown is
  a mix of tile-baked prims, placements that are solo in their 150 m cell,
  and visible instanced cell groups — estimated below, not yet attributed
  by a per-class probe.
- Instancing already did the big collapse map-wide: 21,874 → 4,044 mesh
  calls ceiling, 19,442 meshes into 1,612 `InstancedMesh` groups over 458
  cells [M Arm0]. Downtown still submits 1,052 calls / 3,174,108 tris
  because the spawn frustum intersects roughly a quarter of that ceiling
  [I arithmetic §2] in the densest, highest-material-diversity tile.
- The structural floor is **materials**: 294 distinct materials in the
  downtown tile t12 in the proto pack [M `PERF_MERGE_PROTO.md:47`], and
  the instancing signature includes material uuid (`instancing.js:71`), so
  no per-material merge or instancing scheme can go below roughly one call
  per visible material per cell/tile it appears in.
- Cheap wins are loader-side and cost **0 MB**: coarser cells for sparse
  signatures, and stopping submission of fogged-out geometry between the
  1,500 m fog end and the 6,000 m far plane. The expensive axis (bake-all
  merge, +111% packed size for the call win [M spike §1.1]) stays rejected.
- Transparency is **not** a current call source: prior packs are all-OPAQUE
  (549 materials, 0 skins/animations [M `INSTANCING_DESIGN.md:34-37`;
  `PERF_MERGE_PROTO.md:54-55`]), so the transparent skip
  (`instancing.js:45-48,134`) costs ~0 today — but it is a trap for any
  future BLEND glass/water, which would fall out of instancing entirely.

## Glossary (6)

- **Draw call** — one geometry+material submission to the GPU; per-prim
  meshes from the loader make ~1 mesh ≈ 1 call in the main pass.
- **Signature** — the instancing grouping key: geometry uuid + material
  uuid(s) + shadow flags + renderOrder + layers + frustumCulled + group
  count (`instancing.js:68-79`). Only identical signatures collapse.
- **Cell group** — one `InstancedMesh` for a signature inside one spatial
  cell (150 m, or 100 m for heavy signatures); frustum-culls as one sphere.
- **Tile-baked prim** — a `*_tNN` primitive from `chunk_glb.py`: world-baked,
  grouped by material per 3×3 tile, unique geometry, never instanced.
- **Solo survivor** — a mesh the instancing pass leaves individual: its
  signature has <2 meshes in its cell, or it was skipped (transparent,
  invisible, skinned, morph, points/lines/sprites).
- **Fog/far band** — 1,500–6,000 m (`game.js:267,269`): beyond fog end the
  geometry is fully fog-coloured yet still submitted if in frustum.

## 1. Measured anchors

| Anchor | Value | Label / source |
|---|---|---|
| Downtown spawn, stationary (Arm0, shadows off, PR 1.0) | **1,052 calls / 3,174,108 tris** | [M] perfarm0 baseline table |
| TL688 mid-route (Arm0) | 81 calls / 428,479 tris | [M] perfarm0 |
| Downtown excess over TL688 | +971 calls / +2,745,629 tris | [I] subtraction of [M] rows |
| Map-wide instancing: before → after | 21,874 → 4,044 mesh calls; 19,442 instanced into 1,612 groups, 458 cells, 8 dense signatures | [M] perfarm0 (`__rsw.instancing`) |
| Non-instanced survivors map-wide | 2,432 = 4,044 − 1,612 (60% of post-pass mesh objects) | [I] arithmetic on [M] |
| Instances per group, average | 12.1 = 19,442 / 1,612 | [I] arithmetic on [M] |
| Downtown visible fraction of ceiling | 26% = 1,052 / 4,044; TL688 2% | [I] arithmetic on [M] |
| Instancing default at introduction | spawn 2,445 → 884 calls (+3.7% tris); downtown-east +1.3% tris | [M] commit `a302ad4` message |
| Tile-baked prims, prior pack (#4) | 542 prims in 207 `*_tNN` meshes | [M-cited] `INSTANCING_DESIGN.md:38-40` |
| Downtown tile t12 (proto pack) | 7,194 prims, **294 distinct materials**, merged ceiling 294 groups | [M-cited] `PERF_MERGE_PROTO.md:47,53-54` |
| Terrain alone | `Mat_Terrain` 669,004 unique tris / 9 prims (~74k tris per tile prim) | [M-cited] visuals S1 lane §0 |
| Back-view effect (old pinned probe) | downtown spawn back 49 calls vs fwd 954 (per-node pack era) | [M-cited] `WEB_PERF.md:247` — heading matters; Arm0 recorded no back read [U] |

Caveat carried from Arm0: downtown/TL reads are main-pass-only (governor had
stepped shadows off, PR 1.0); the 954-call WEB_PERF row is a different camera
and pack, not a trend line [M perfarm0:68-72].

## 2. Loader audit (code-evident)

**Signature (`instancing.js:68-79`).** Grouping key = geometry uuid +
material uuid(s) + castShadow + receiveShadow + renderOrder + layers.mask +
frustumCulled + `geometry.groups.length`. The loader normalises the shadow
bits before the pass (`game.js:2347-2348`: all `castShadow=false,
receiveShadow=true`), so those two bits cannot fragment groups today [C].
renderOrder, layers and frustumCulled are **not** normalised: if GLB nodes
vary in any of them, identical geometry+material splits into several
signatures (more groups, more solos). Whether they actually vary in the
shipped pack is [U] — `stats.signatures` (top 10 by triangles,
`instancing.js:241`) was not recorded in Arm0. Also: multi-material meshes
join material uuids with `+` (`:34-35`), and the per-prim loader meshes carry
one group each [I from `GLTFLoader` per-prim behaviour,
`INSTANCING_DESIGN.md:27-32`], so groups-length fragmentation is expected ~0.

**Transparency skip (`instancing.js:45-48,134`).** Skipped if *any* material
is `transparent===true` or `opacity<1`. BLEND materials hit this; MASK
(alphaTest) materials do not (and would instance fine), while the merge
tool excludes both BLEND and MASK (`merge_chunks.py:30-31`) — an inconsistency
to keep in mind, not a current cost. Prior packs: all 549 materials OPAQUE
[M §1], so skipped-by-transparency ≈ 0 today [I]. Invisible nodes are also
skipped (`:133`) but invisible objects emit no draw calls anyway.

**Cell culling (`instancing.js:89-94,149-163,179,209`).** Buckets key on the
instance origin (matrixWorld e[12]/e[14]) at 150 m; signatures with ≥300
global uses (`denseMinCount`, `:112`) use 100 m — only 8 such signatures in
Arm0 [M]. A bucket with <2 meshes stays solo (`:179`) — this is the main
solo-survivor factory: a signature used 20× map-wide but once per 150 m cell
near downtown never collapses. `computeBoundingSphere()` on the
`InstancedMesh` unions per-instance spheres (vendored three r169,
`three.module.js:33316-33345`), so a 150 m cell submits as one ~106 m+ radius
sphere: the whole cell's instances draw if the sphere intersects the
frustum, including instances behind the camera edge. `frustumCulled` is
copied from the first mesh (`:188`) — a `false` there disables culling for
that group; pack-wide value [U]. There is **no distance cull**: fog ends at
1,500 m (`game.js:267`) but far is 6,000 m (`:269`) and the sky sphere radius
is 2,600 m (`:291`), so fogged-out cells in the forward wedge still submit
[C]. At downtown spawn the forward frustum intersects nearly every tile
[M `WEB_PERF.md:226-227`], so cell culling saves little *at spawn* and most
on backs/corridors — consistent with TL688's 81 calls vs downtown's 1,052 [I].

**What the builder already merges (so "unique shells" is the wrong frame).**
Tier1 buildings, Tier2 archetypes (per archetype name), road batches, merged
tree species and every `*_Details` stage are single `MeshBuffer`s split by
material on export (`blender_scene.py:650,2068,3297,3649,3786` and ~25
`mesh_buffer_to_object` call sites) [C]. Per-instance placements (archetype
houses via `_place_archetype`, `blender_scene.py:2655-2660`, sharing cached
mesh data incl. the two weathered variants `:2568,2640-2642`) share geometry
and *do* instance when ≥2 land in a cell. The residual per-building cost is
therefore: tile prims of the merged Tier1/Tier2 buffers (per material per
tile), plus solo archetype/placement prims — not one call per building [I].

## 3. Call-source estimate — downtown stationary (1,052 calls)

No per-class attribution was measured in Arm0 (only `renderer.info` totals);
every row below is **[I]** anchored to §1–2. Ranges are per-row uncertainty
and do not sum jointly. Central column sums to the measured 1,052.

| # | Source | Central [I] | Range [I] | Anchor |
|---|---|---:|---:|---|
| A | InstancedMesh cell groups visible (trees/brush/pines, pooled props, repeated archetypes) | 410 | 280–520 | 1,612 groups map-wide [M]; 410 ≈ 25% visible ≈ ceiling fraction |
| B | Tile-baked `*_tNN` prims in touched tiles (terrain, roads, Tier1/Tier2 merged buffers, `*_Details`, per material per tile) | 210 | 120–320 | 542 prims map-wide prior pack [M]; ~60/tile [I], 2–4 tiles touched by spawn frustum [M `WEB_PERF.md:226-227`] |
| C | Solo placements: 1-per-cell signatures (signs, poles, hydrants, parked-car prims, low-count archetypes, hero detail objects) | 340 | 240–460 | Survivors 2,432 map-wide [I §1] minus tile prims; solo bucket rule `instancing.js:179` [C] |
| D | Skipped by instancing (transparent / skinned / morph / points-lines) | 12 | 0–60 | All-OPAQUE prior packs [M]; exact #5 skipped count [U] (`stats.skipped` not recorded) |
| E | Non-GLB scene: skater/vehicle rigs, traffic, peds, sky, survival props | 80 | 30–130 | Bounded by TL688 total of 81 *including* its map calls [M]; downtown traffic/peds denser [I] |
| | **Total** | **1,052** | — | measured total [M] |

Reading: survivors (B+C+D ≈ 562, ~53%) outweigh instanced groups (A, ~39%)
downtown [I]. The single largest *addressable* pool is C+B (~550 central):
neither finer cells nor bake-all merge heuristics aimed at shared templates
touch it — C needs coarser grouping, B needs per-material merging across
buffers or material consolidation. Tris attribution [I, wide]: A ≈1.55M
(whole-cell submission; tree template 518 tris/instance [M-cited
`INSTANCING_DESIGN.md:47-48`]), B ≈0.9M (terrain tile prims ~74k tris each
[M-cited §1]), C ≈0.55M, D+E ≈0.17M; sums to the measured 3.17M [M] by
construction, splits [U] until probed.

## 4. Top 5 reductions, ranked by calls-saved per MB of packed size

| # | Reduction | Downtown calls saved [I] | Packed size cost | Tris risk |
|---|---|---:|---:|---|
| 1 | **Coarser cells for sparse signatures.** Knob-first: `?inst=450:100` / `300:100` (dense heavy sigs stay 100 m); if it wins partly, add a sparse-cell size in phase 2 (`instancing.js:149-163`) so <300-use signatures group at 450 m instead of soloing per 150 m cell. Attacks row C (~340) + collapses A groups across cells. | **120–260** | **0 MB** (loader only; GLB untouched) | Low downtown (frustum already intersects the cells [M]); watch corridor/back views where bigger spheres submit more instances |
| 2 | **Stop submitting the fog/far band.** Far 6,000 → ~1,800 m + sky sphere shrink to fit (`game.js:269,291`), and/or hide instanced cell groups whose sphere lies beyond ~1,600 m (past fog end 1,500 m, `game.js:267`). Attacks the far wedge inside A/B. | 40–180 [I, wide] | **0 MB** | Negative (pure removal) if threshold stays past fog-far; sky-clip / pop-in risk if overshot |
| 3 | **Material consolidation downtown.** 294 materials in t12 [M-cited]; builder stages mint one-off solids per stage (e.g. `Mat_Downtown_*` ×8 + 9 sign mats, `blender_scene.py:7982-8004` [C]). Consolidate near-duplicates to a shared palette / sign atlas at export. Lowers the per-material floor for *both* instancing (signature) and any merge. | 80–180 [I] | ~0 MB (repack, atlas padding aside) | Neutral if UV/palette-faithful; visual A/B gate required |
| 4 | **Normalise signature bits before instancing.** Set map meshes to uniform renderOrder/layers/frustumCulled=true in the `game.js:2343-2349` traverse (shadow bits already uniform [C]). Probe fragmentation first (same geo+material, differing bits); if zero, this slice dies cheap. | 0–150 [U until probed] | **0 MB** | Neutral (correct per-cell spheres either way) |
| 5 | **Hybrid per-material merge of the solo/tile residue** (`merge_chunks.py`, Arm1 t12 @750 m → 500 m retry). Ceiling: B+C (~550) → visible per-material-per-cell groups; bake-all measured 94 calls for the t12 subset instancing-off [M `PERF_MERGE_PROTO.md:68-72`], but hybrid-4 excludes reuse>4 nodes (`merge_chunks.py:33-35`) so solo *signs/props* (globally reused, locally solo) are untouched. | 0–250 [U — the spike's key unknown, spike §2.2] | **+MB, worst ratio**: hybrid-4 whole-map precedent +12.2% size for −0.3% prims [M spike §1.1]; t12-only BIN delta [U], measure pre-pack | +9.7% tris measured for tile-granularity bake-all [M]; finer cells mitigate |

Not in the top 5 for *calls*: LOD tiers for trees/props (still 1 call per
cell group — a tris slice, e.g. pine 524 tris/tree [M-cited spike §3], keep
for L2), `includeTransparent` (row D ≈ 0 today [I]), and finer cells
(`150:50` *raises* calls via more buckets/solos while cutting tris — a
control arm in the sweep, not a reduction).

## 5. Slices feeding perf-spike Arm1 (sequence)

- **S — per-class probe (do first).** In-page count of visible meshes by
  class (InstancedMesh vs plain mesh; node/material-name prefix for
  tile-baked vs placement) at the Arm0 cameras + back headings. Turns §3
  from [I] to [M] and sizes rows A–E before any merge decision. Also record
  `stats.skipped` + `stats.signatures` (fields exist, `instancing.js:238-241`).
- **S — Arm0b knob sweep** (zero code, own session per variant per perfarm0):
  `?inst=450:100`, `?inst=300:100`, `?inst=150:50` (control), `?inst=off`,
  `?inst=tile`. Decides reduction 1's direction and prices the tris trade.
- **S — far/fog fix** (reduction 2): independent of Arm1, lands on knob/probe
  evidence alone.
- **M — sparse-cell instancing code** (reduction 1b) and, if the probe finds
  fragmentation, **signature normalisation** (reduction 4).
- **M — Arm1 merge spike proper** (reduction 5): t12 hybrid @750 m, instancing
  ON (shipped parity), geometry-BIN delta + `verts_occ/verts_stored`
  diagnostic before packing (spike §2.2). Kill early if the S-probe shows
  B+C ≪ 300 visible — then merge ceiling can't pay its MB.
- **L — material consolidation/atlas in export** (reduction 3), then tree/prop
  LOD tiers (tris). No bake-all rerun at any point [M boss decision,
  `PERF_MERGE_PROTO.md:131-132`].

## 6. Proof bar (per slice)

- **Calls/tris [T]:** Arm0 method (forced `renderer.info` read, governor
  state recorded) at downtown spawn stationary **and** TL688, plus back
  headings. Loader slices (1,2,4): ≥ −20% downtown calls with tris ≤ +5%
  and TL688 not regressed >10%. Merge arm (5): spike §2.3 bars — ≥ −30% GO,
  < −15% NO-GO, packed size ≤ +5% vs same-rebuild baseline [T].
- **Attribution:** S-probe class counts move with the total (no unexplained
  residue >10% of the delta).
- **Visuals:** screenshot A/B identical at spawn/downtown/TL688 (proto
  method [M `PERF_MERGE_PROTO.md:71-72`]); any pixel diff needs the repo
  ≥8/10 local score.
- **Phone:** median ≥50 fps on the fixed route, ≥ +5 fps vs Arm0, Safari
  portrait 390×844 (shared bar [M spike §4]; SwiftShader fps never
  acceptance [M perfarm0]).
- **Invariants:** GLB SHA unchanged for loader-only slices (0 MB claim);
  `restoreInstancing` round-trip still exact (`instancing.js:247-276`);
  collision spot-check (footprints are `town.json`-driven, unaffected [C]).

Skipped / not checked: no GLB recount of rebuild #5 (material/prim counts
above are prior-pack [M-cited] or [I] — the spike §1.3 recount is still
owed), no `stats.skipped`/`signatures` read, no back-heading or
beyond-fog call counts, no per-class visible probe (the S slice above),
no phone numbers of any kind. The §3 split and §4 savings are estimates
anchored to measured totals; treat row ranges, not centrals, as the claim.

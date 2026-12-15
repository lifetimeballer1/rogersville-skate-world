# SWARM3 2026-12-14 — Sparse-cell instancing sweep design

Scope: design only. No browser run, no GLB parse, no code edits. Verified at
junction HEAD `93fc92e`: `web/instancing.js`, `web/game.js` loader parser,
prior measured docs `SWARM3_20261214_drawcalls.md` (solo-factory analysis,
`?inst=450:100` est. 120–260 calls saved / 0 MB [I]) and
`SWARM3_20261214_perfarm0.md` (Arm0 baseline, [M]).

Labels: **[M]** measured, **[C]** code-evident at HEAD, **[I]** inferred
estimate with anchor, **[U]** unknown, **[T]** proposed threshold.

## Verdict

**GO for the sweep, NO-GO yet for any default change.** The sweep is
executable today with zero code via the existing `?inst=<sparse>:<dense>`
URL parser [C §1] and costs 0 MB (GLB untouched) [C]. But the 120–260-call
saving for `450:100` is an [I] estimate from drawcalls §3–4, not a
measurement, and coarser sparse cells trade calls for submitted tris
exactly where Arm0 never looked (corridor/back headings [U]). Run the
two-stage matrix in §3 under the Arm0 protocol (§2); ship nothing until
the §4 decision rules and §6 proof bar pass, including phone fps.

## Glossary (6)

- **Sparse signature** — a geometry+material signature with < `denseMinCount`
  (300) uses map-wide; it buckets at `cellSize` (the first `?inst=` number).
- **Dense/heavy signature** — ≥300 uses map-wide (trees/brush class); it
  buckets at `denseCellSize` regardless of the sparse size.
- **Solo survivor** — a mesh left un-instanced because its (signature ×
  cell) bucket has <2 meshes (`instancing.js:179`).
- **Cell group / sphere** — one `InstancedMesh` per signature per cell,
  frustum-culled as a single bounding sphere spanning that cell.
- **Straddler** — a mesh whose origin sits in one cell but whose geometry
  spills into a neighbour; bucketing keys on origin only.
- **Arm0 read** — one forced `renderer.info` render taken outside RAF
  windows with governor state recorded (§2, `perfarm0.md:48-56`).

## 1. Current bucket-rule audit [C unless noted]

**Defaults.** No `?inst=` ⇒ `{cellSize:150, denseCellSize:100,
denseMinCount:300}` (`game.js:2333`, applied at `:2372`). Arm0 measured
that default map-wide: 21,874 → 4,044 mesh-call ceiling, 19,442 instanced
into 1,612 groups / 458 cells / 8 dense signatures [M perfarm0:40-42].

**What the `?inst=` parser already accepts** (`game.js:2362-2372`,
verified line by line):

| URL | Resulting opts | Notes |
|---|---|---|
| (absent) | `INSTANCING_DEFAULT_OPTS` 150/100/≥300 | the Arm0 arm |
| `off` | no pass (`instOpts` stays null) | control arm |
| `global` | `{}` — whole-map groups, no cells | control arm |
| `tile` or `1` | `{cellTiles:true}` — 3×3 chunk tiles | control arm |
| `<n>` (n>0) | `{cellSize:n}` uniform; dense routing off (`denseSize=0`) | e.g. `?inst=150` |
| `<n>:<m>` (both >0) | `{cellSize:n, denseCellSize:m}` | e.g. `450:100`: sparse sigs at 450 m, ≥300-use sigs at 100 m |
| anything else (`abc`, `0`, `-150`, `450:0`, `450:100:x`) | **no pass — silently off, not default** | `parts.length===2` guard + `Number()>0` guards (`:2368-2370`); harness must assert `window.__rsw.instancing` exists per arm (§2) |

Not URL-exposed: `denseMinCount` (fixed default 300, `instancing.js:112`),
`minCount` (fixed 2, `:106`), `includeTransparent` (fixed false, `:107`).
Any matrix cell varying those needs code — flagged [needs-code] in §3.

**Bucket mechanics.** Phase 1 collects visible static meshes per signature
(`:124-144`); signature = geometry uuid + material uuid(s) + shadow bits +
renderOrder + layers + frustumCulled + group count (`:68-79`). Phase 2
(`:149-163`) routes a signature to `denseCellSize` iff `denseSize>0 && cell
&& !cell.tiles && globalCount >= denseMinCount` (`:150`), else to
`cellSize`. Cell key = `floor(matrixWorld.e[12]/size)`,
`floor(e[14]/size)` (`:89-94`) — origin only, correct for negatives.

**The solo factory.** `if (bucket.meshes.length < minCount) continue;`
(`:179`, minCount=2): a signature used 20× map-wide but once per 150 m
cell near downtown never collapses [C; drawcalls §2]. Coarsening the
*sparse* size is the only existing knob that attacks this without a
repack; the expected pool is the ~340-call solo row [I drawcalls §3].

**Culling side of the trade.** Each group `computeBoundingSphere()`s over
its instances (`:209`) and copies `frustumCulled` from the first mesh
(`:188`); a 450 m sparse cell therefore submits all its instances
whenever one ~225 m-radius sphere touches the frustum. Downtown spawn
already intersects nearly every cell [M-cited `WEB_PERF.md:226-227`], so
the tris tax should be ~0 there [I]; corridor/back views are where it
bites [U — Arm0 recorded no back heading].

**Transparent skip (invariant across the sweep).**
`hasTransparentMaterial` (`:45-48`) excludes any mesh with a transparent /
opacity<1 material *before* bucketing (`:134`), so cell size cannot
recover those meshes — `stats.skipped` must be identical in every arm
(use as a harness sanity check, §2). Prior packs are all-OPAQUE [M-cited
drawcalls §2], so today this costs ~0; it remains a trap for future
BLEND glass/water.

## 2. Measurement method (Arm0 protocol, per arm)

One browser session per variant — instancing runs synchronously in the
GLB-load callback (`game.js:2373-2376`) and Arm0 needed ~21 s to world
[ M perfarm0:94-97], so variants cannot share a load. Per arm:

1. **Freeze & assert:** GLB/game.js SHA unchanged for the whole sweep;
   assert `window.__rsw.instancing` present (guards the parser's
   silent-off failure mode, §1) and record its full return: `before,
   after, groups, instanced, cells, denseSignatures, skipped,
   signatures[0..9]` (`instancing.js:232-242`). `before`/`skipped` must
   be identical across arms; any drift = harness bug, discard the arm.
2. **Views (fixed player/camera per view, shadows forced off, pixelRatio
   frozen at 1.0 — record both, as Arm0's governor had already stepped
   down before its play reads [M perfarm0:79-84]):**
   V1 downtown spawn stationary (Arm0 anchor: 1,052 calls / 3,174,108
   tris [M]); V2 downtown spawn, heading reversed (back view — new, the
   culling-loss detector); V3 TL688 mid-route (Arm0 anchor: 81 calls /
   428,479 tris [M]); V4 TL688 reversed heading.
3. **Read:** forced render per Arm0 — `info.reset(); info.autoReset=false;
   renderer.render(scene,camera); read info.render` outside RAF windows
   [M perfarm0:48-54]. Take 3 reads per view; calls/tris must be
   identical (deterministic given fixed camera/state) — variance means
   camera or governor drift, reject and re-settle.
4. **No fps claims from this rig.** SwiftShader fps is order-of-magnitude
   only [M perfarm0:115-129]; fps acceptance happens on phone (§4).
   Record time-to-world (poll `__rsw.blenderMap` + instancing stats) as
   the load-cost column.

## 3. Sweep matrix

Stage 1 — sparse axis, dense fixed at the shipped 100 m (isolates the
solo factory; 5 sessions). Stage 2 — dense axis at the Stage-1 winner
(4 sessions). Stage 3 — one interaction spot-check. All cells are
`?inst=<sparse>:<dense>` unless noted; Arm0 default `150:100` is S0.

| ID | URL | Question it answers |
|---|---|---|
| S0 | (absent) ≡ `150:100` | Arm0 baseline re-read under §2 views (V2/V4 are new) |
| S1 | `300:100` | half-step: does doubling sparse cells already harvest most solo pairs? |
| S2 | `450:100` | the drawcalls candidate (est. −120–260 calls [I]) |
| S3 | `600:100` | plateau probe: marginal gain vs S2 prices the tris tax curve |
| S4 | `900:100` | near-global sparse (still cell-culled) — bounds the sparse axis |
| C1 | `off` / `global` / `tile` | controls: no-instancing floor, whole-map ceiling, tile granularity |
| C2 | `150` (uniform) | proves dense routing itself matters (no dense pass) |
| D1–D4 | `<S-winner>:50`, `:75`, `:150`, `:225` | dense axis: tris relief at spawn vs call multiplication from more/finer buckets + solos |
| X1 | `450:50` (or winner-pair) | interaction check: confirms sparse/dense effects are separable |
| [needs-code] | sparse=∞ + dense=100; `denseMinCount∈{100,600}`; `minCount=3` | only if Stage 1–2 leave money on the table: one small parser/opts addition, separate slice |

Predicted direction [I, anchors shown]: sparse ↑ ⇒ solo survivors ↓
(stat `after` falls, `groups` falls slower) ⇒ downtown calls fall toward
the ~550-call B+C floor of drawcalls §3; submitted tris flat at V1,
rising at V2–V4 as spheres grow. Dense ↓ ⇒ tree-tris at V1 fall (the
reason 100 m dense exists [M game.js:2328-2332]) but dense buckets
multiply and may re-solo, raising calls.

## 4. Decision rules

**Pixel-identical A/B (gate before any perf claim).** Screenshot V1–V4
under S0 and the candidate at identical camera/governor state. Instancing
preserves every source transform (`instancing.js:197-198`) and all
current materials are opaque, so the correct result is **bit-identical**
pixels [I from C]. Bar [T]: 0 differing pixels passes; ≤0.05% of pixels
differing by ≤1 LSB is driver noise, investigate-and-note; anything
structural (missing/duplicated instance, edge crawl) fails the arm —
suspect boundary straddlers (§5) or a non-uniform `frustumCulled` bit
copied at `:188`.

**Per-view perf bars [T]** (vs S0, §2 reads; Arm0 deltas <20% on *fps*
were noise [M], but call/tri counts are deterministic, so tighter bars
are honest here):

- V1 downtown: calls **−12% or better** to proceed, **−20%** = strong GO
  (drawcalls' loader-slice bar); tris ≤ **+5%**.
- V3 TL688: calls ≤ **+10%**, tris ≤ **+15%** — the corridor is where
  coarse spheres tax; a downtown win bought with a corridor loss fails.
- V2/V4 back headings: calls and tris each ≤ **+10%** vs S0 (culling-loss
  detector; V2/V4 have no Arm0 anchor, S0 re-read is the baseline).
- Plateau rule: pick the **smallest** sparse size within 2% of the best
  Stage-1 call count — prefer `300:100` over `450:100` if they tie,
  because the smaller sphere is strictly safer off-axis.
- Kill rule: if `450:100` saves <5% V1 calls, the solo pool is smaller
  than drawcalls §3 estimated — stop, no code slice, revisit §3 row C
  attribution before any merge work.

**Phone go/no-go [T]** (the acceptance that actually counts; SwiftShader
never accepts [M perfarm0:117-119]): candidate vs S0 default, same phone
(Safari portrait 390×844), same fixed route (downtown spawn → TL688
segment), ≥3 runs each, median reported.

- GO: median **≥50 fps** on the route **and ≥ +5 fps vs S0**, p95 frame
  time not worse than S0 by >5%, time-to-world ≤ +10% vs S0.
- NO-GO: call win on desktop but phone median flat or down (tris/CPU-form
  cost ate it), or any new hitch tied to instancing load (time-to-world
  breach).
- 0 MB check: GLB SHA-256 identical S0 vs candidate [T] — any drift
  invalidates the "loader-only" claim.

## 5. Edge cases (≤2-per-cell and neighbours)

- **Exactly-2 buckets** become one `InstancedMesh` saving exactly 1 call
  (`:179-182`) — at 450 m sparse, many such pairs are metres-hundreds
  apart, so the sphere submits both instances' tris whenever either is
  near-frustum. This *is* the V3/V4 tax; it is priced by the §4 bars,
  not assumed away.
- **Boundary straddlers:** bucketing keys on origin (`:89-94`); a house
  archetype or brush-wall run crossing a cell edge contributes its full
  geometry to its(origin) cell's sphere, so nothing clips — but pairs
  split by a boundary solo at 150 m and merge only if a coarser boundary
  happens to fall elsewhere. **Grid-phase artefact [C]:** boundaries are
  at multiples of the cell size from origin 0 (no offset knob exists),
  so part of any measured saving is luck of alignment against the
  downtown cluster. Mitigation: require the win at V1 *and* no loss at
  V3/V4 (§4), and report `cells`/`groups` deltas — a win that is pure
  phase luck shows up as a big V1 delta with flat V3.
- **Dense-threshold cliff:** a signature at 299 vs 300 global uses flips
  between sparse and dense sizes (`:150`) — Stage-2 conclusions can
  invert after any rebuild recount shifts a signature across 300.
  Record `denseSignatures` + top-10 `signatures` every arm (§2) so a
  flip is visible, not silent.
- **Transparent / skipped meshes** are outside bucketing entirely
  (`:134`); cell size cannot change their count. If a future pack adds
  BLEND glass/water, those meshes solo regardless of this sweep — the
  `skipped` invariance check (§2) is the early-warning.
- **`frustumCulled=false` poisoning:** the flag is copied from each
  bucket's first mesh (`:188`); one false bit disables culling for that
  whole cell group at any size and would flatten the sweep's V2/V4
  signal. The S-probe in drawcalls §5 should confirm the pack-wide value
  [U] before Stage 1 is read as culling evidence.
- **Tile-baked prims** (unique geometry per tile) count 1 per signature
  and can never instance at any cell size [C drawcalls §2]; they are the
  hard floor under every arm — expect `after` to plateau well above
  `groups`.

## 6. Proof bar (what "done" means for this lane)

1. §2 harness output for S0–S4 + D1–D4 + controls C1/C2: per-view
   calls/tris table (V1–V4), `__rsw.instancing` stats per arm with
   `before`/`skipped` invariant, governor state per read, GLB SHA
   unchanged.
2. §4 bars evaluated per view; chosen cell named by the plateau rule,
   not by the single best V1 number.
3. Pixel A/B per §4 at V1–V4 (hashes + diff counts recorded).
4. Phone median/p95/time-to-world vs S0 per §4 — desktop-only "GO" is
   explicitly not a ship decision.
5. If the winner needs a knob the parser lacks (sparse=∞, denseMinCount
   sweep), that is a *new* small code slice with its own before/after —
   not smuggled into this sweep's verdict.

Skipped / not checked: no sweep run (design only, per brief); no phone
numbers; no recount of rebuild #5 signatures (`denseSignatures=8` and the
top-10 list are Arm0's, may have drifted); no `frustumCulled` pack-wide
probe; grid-phase sensitivity (no offset knob to test it with); shadowed
reads (all §2 reads are main-pass, matching Arm0 play rows [M]).

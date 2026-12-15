# SWARM2 2026-12-14 — Perf spike: reconciling the merge cliff (t12-first)

Scope: design only. No GLB parse, no browser run, no code edit, no phone
measurement made for this spike. Sources read: `SWARM_20261214_perf.md`,
`PERF_MERGE_PROTO.md` (incl. boss decision 2026-12-14), `WEB_PERF.md`,
`EXTERNAL_REVIEW_QUEUE.md:11,38-40`, `CRITIC_CHECKPOINT_20261214-2055.md:24-28`,
`tools/merge_chunks.py`, `web/instancing.js`, `web/game.js` (renderer,
governor, instancing call). HEAD verified `9a35bbd`.

## Evidence labels (every number below carries one)

- **[M] prior-measured** — measured earlier, cited file:line. Populations age:
  see §1.3 before reusing any count.
- **[C] code-evident** — read in current HEAD.
- **[P] predicted** — arithmetic/mechanism derived from [M]/[C]; formula shown.
- **[T] proposed threshold/target** — a decision bar for owner/boss to ratify.
  Not a measurement.
- **[U] unknown** — not measured anywhere yet; the spike exists to get it.

## 1. Reconciling the cliff: three different "merges" were conflated

### 1.1 The measured points [M]

| Config | Packed size | Prims | Source |
|---|---|---|---|
| Unmerged, proto-era pack | 29,248,848 B [M] | 28,362 prim instances; 4,798,443 tris in GLB [M] | `PERF_MERGE_PROTO.md:9,16-17,51` |
| Hybrid, `--reuse-max 4` | 33.2 MB [M] | 28,373 vs 28,450 unmerged (−77, −0.3%) [M] | `PERF_MERGE_PROTO.md:132` |
| Bake-all (`--reuse-max` large) | 62.55 MB [M] | 1,728 prims [M] | `PERF_MERGE_PROTO.md:132`; shorthand `CRITIC_…_2055.md:26-28` |
| Unmerged shipped today (rebuild #5) | 41.25 MB [M] | [U] recount needed | `CRITIC_…_2055.md:15-17` |

Derived from the [M] points [P]: hybrid-4 = +3.6 MB / **+12.2% size for −0.3%
prims**; bake-all = **+111% size** (62.55 vs its contemporary 29.6 MB
unmerged [M `PERF_MERGE_PROTO.md:132`]) for −93.9% prims (1,728 vs 28,450).
Do **not** ratio 62.5 MB against today's 41.2 MB [M `CRITIC_…_2005.md:22`]:
different rebuilds (29.6 MB-era vs #4/#5) — that comparison is invalid.

### 1.2 Mechanism [C] — why hybrid is a no-op and bake-all is a cliff

`tools/merge_chunks.py` bakes each selected node's world transform into
copied vertex data and concatenates per (cell, material, attribute
signature) [C `merge_chunks.py:7-12`]. Meshes used by **more than
`--reuse-max` nodes (default 4) are kept shared**, because "baking every
occurrence … would multiply its vertex data per use" [C `:32-35,309-314,
382-383`]. Runtime instancing already collapses those shared meshes
(identical geometry+material signature, ≥2 per cell) [C `instancing.js:3-4,
68-79`], on by default at 150 m cells / 100 m for heavy signatures ≥300 uses
[C `game.js:2328-2332`].

So the prim population is dominated by reused template meshes (trees etc.):
hybrid-4 merges only the small unique-mesh residue → −0.3% prims [M], yet
still pays +12% size [P]. Bake-all additionally copies every template
occurrence → prims collapse but vertex data multiplies per use [C], and
merged streams compress worse (long-range index offsets): t12 subset
+17.8% at default `-cc`, +23.2% with `-kn -km` [M `PERF_MERGE_PROTO.md:74-76`].
There is no knee on the reuse axis at whole-map scope [M boss decision,
`PERF_MERGE_PROTO.md:132`: "Cliff, no knee"].

### 1.3 Why the proto looked like a win, and why its size estimate is dead

The t12 prototype measured **bake-all on one tile, instancing apparently
off**: 6,056 → 94 calls (−98.5%), tris 1,281,009 → 1,405,243 (+9.7%)
[M `PERF_MERGE_PROTO.md:68-72`], screenshots identical [M `:71-72`]. Two
caveats kill the extrapolation to today:

1. **Baseline mismatch.** Today's shipped baseline already runs runtime
   instancing 150/100 by default [C `game.js:2371`]. The incremental call
   benefit of baking over *that* baseline is [U] — the proto's −98.5% is
   **not** today's delta. Checkpoint shorthand "62.5 MB, no-benefit"
   [M `CRITIC_…_2055.md:26-28`] reads as: no demonstrated benefit over the
   instanced baseline justifying the size. That is a boss assessment, not
   a phone measurement.
2. **Diluted size delta.** Proto subset GLBs carried all textures, so
   +17.8% was percent of a texture-heavy subset; applying it to the
   whole map ("29.2 → ~35 MB estimated" [M `:90-91`]) understated
   bake-all, superseded by the full-pack 62.55 MB measurement [M `:132`].

Also stale: proto t12 counts (2,732 nodes, 7,194 prims, 1,408,101 tris,
294 materials [M `:47`]) describe the 29.2 MB pack, not rebuild #5's
41.25 MB [M]. **Spike step 0 is a recount of the current pack** (packed
JSON only, boss-serialized heavy slot [M `CRITIC_…_2055.md:96-99`: max-1]).
All predictions below are anchored to [M] points and must be re-based
after that recount.

## 2. Spike experiment — ONE downtown tile (t12) first

Tile t12 = downtown/spawn tile [M `PERF_MERGE_PROTO.md:26,47`]; tile edges
2270.7 × 2670.7 m [P from C `merge_chunks.py:61-62`]. The tool already
supports `--tile t12`, `--cell METRES` (default 750; 0 = whole 3×3 tile),
`--reuse-max` (default 4) [C `:250-256`]. Triangles are assigned to cells
by centroid, never split [C `:11`].

### 2.1 Arms (same plain chunked source, same gltfpack flags as shipped pipeline [M `PERF_MERGE_PROTO.md:110-113`], instancing ON in all arms — shipped parity)

| Arm | What | Why |
|---|---|---|
| 0 | Baseline: current shipped unmerged pack, instancing default 150/100 [C] | The honest comparator the proto lacked |
| 0b | Baseline pack + `?inst=` sweep (`off`, `tile`, `150:100`, `150:50`) [C `game.js:2354-2371`] | Zero-rebuild test of existing knobs on phone |
| 1 | `--tile t12 --reuse-max 4 --cell 750` hybrid merge, rest of map untouched | Tests the unique-mesh residue where density is highest |
| 1b | Arm 1 with `--cell 500` (only if Arm 1 tris regress) | Finer cells recover culling [M `PERF_MERGE_PROTO.md:97-100` recommends 500–1000 m] |
| 2 | Arm 1 with `--reuse-max` raised one step at a time (e.g. 8, then 16), **each step packed+measured separately** | Finds any per-tile knee the whole-map run skipped; never jump straight to bake-all |

Exclusions stay as coded: transparent, skinned/animated/instanced/morph,
*Template* archetypes, singular matrices [C `merge_chunks.py:28-36`];
runtime toggles act only on JS-built objects, not world-GLB nodes
[C `:38-42`]. Conservation (tris/verts identical, bbox/normals) is asserted
in-tool [C `:25-26`] and was proven for t12 bake-all [M
`PERF_MERGE_PROTO.md:59-67`].

### 2.2 Predicted deltas (labelled; re-base after recount)

| Metric | Prediction | Basis |
|---|---|---|
| t12 prims, bake-all ceiling | 294 groups vs 7,194 prims (−96%) | [P] from [M] counts `PERF_MERGE_PROTO.md:47,53-54` — **upper bound only**, this is the rejected axis |
| t12 prims, hybrid-4 (Arm 1) | Small; whole-map precedent −0.3% | [P, weak] from [M] `:132`. Point value [U] until recount — do not budget on it |
| Submitted calls, bake-all t12, instancing OFF | 6,056 → 94 (−98.5%) | [M] `:69-70` — **not** today's baseline |
| Submitted calls, Arm 1 vs Arm 0 (instancing ON) | [U] | The spike's key unknown. Working hypothesis [P]: much smaller than −98.5%, because instancing already collapses the reused majority [C `instancing.js:3-4`] |
| Submitted tris, tile-granularity merge | +9.7% in measured view (coarser per-material bbox → weaker culling) | [M] `:69-71,89-93` |
| Submitted tris, Arm 1 at 750 m cells | ≤ tile-granularity penalty | [P] mechanism [M] `:97-100`; magnitude [U] |
| Packed size, whole-map bake-all | +111% vs contemporary unmerged | [P] from [M] `:132` (see §1.1) |
| Packed size, Arm 1 (t12-only) | [U] — measure **geometry BIN delta**, not subset % (texture dilution, §1.3) | Method fix from [M] `:73-76` |
| Duplication diagnostic per reuse step | Report `verts_occ / verts_stored` for newly-baked meshes before packing | [C] variables exist `merge_chunks.py:362,387-397`; a large ratio predicts the cliff pre-pack [P] |

Worst-case merged-group bound at 750 m cells [P]: groups ≤ (distinct
materials in tile) × (cells intersecting tile). Tile area / 750² ≈ 10.8
[P arithmetic from C edges], so finer cells trade call count for culling —
actual group count comes from the tool run [U].

### 2.3 Go / no-go thresholds [T — proposed, owner ratifies]

Ship **no** merge on proto evidence. Arm 1/2 proceeds past t12 only if ALL
hold, measured with instancing ON at pinned downtown cameras (spawn fwd/
back probe method [M `WEB_PERF.md:216-217,246-247`], plus downtown-east/
west where instancing was "measured within the tris bar" [C `game.js:2328-2331`]; bar value itself [U]):

| Bar | GO | NO-GO | Anchor |
|---|---|---|---|
| Packed size (whole GLB vs same-rebuild baseline) | ≤ +5% | > +5% | [T]; precedent rejected +12.2% for −0.3% prims [P from M `:132`] — bar must sit below a known-bad point |
| Submitted calls, downtown views | ≥ −30% | < −15% (15–30% = grey: one 500 m retry, then decide) | [T] |
| Submitted tris, downtown views | ≤ +5% | > +5% | [T]; tile-granularity +9.7% [M] would fail — deliberately, hence 750/500 m cells |
| Phone median fps, fixed route (§4) | ≥ 50 fps **and** ≥ +5 fps vs Arm 0 | < 50 fps floor | 50 fps floor = shared proof bar [M `SWARM_20261214_perf.md:102-107`]; +5 fps increment [T] |
| Visuals | Screenshot A/B identical at spawn/downtown (proto method [M] `:71-72`) | Any visible diff | [T] gate, [M] method |

Stop rule for Arm 2: the first reuse step that fails the size or tris bar
ends the axis — no further steps, no whole-map bake-all rerun. If Arm 1
fails on calls (< −15%), per-material merging is dead for this pack and
effort moves to §3 LOD + loader-side template instancing (boss's stated
proper fix [M `PERF_MERGE_PROTO.md:132`]), not to bigger merges.

Owners: recount + merge/pack/probe = technical-artist (pipeline step
[M] `:118-129`), boss-serialized heavy slot max-1 [M `CRITIC_…_2055.md:96-99`];
HUD diagnostics + any loader change = engine-programmer. This lane writes
no code and runs no rebuild.

## 3. Screen-space LOD plan

Current state [C]: no `THREE.LOD` anywhere [M `SWARM_20261214_perf.md:66-68`];
camera far 6000 m (`game.js:268` [C]), fog ends 1500 m (`:266` [C]), sky
sphere radius 2600 m (`:290` [C]) — geometry in the 1500–6000 m band is
still vertex-processed when in frustum [M `SWARM_20261214_perf.md:66-68`].
Cell culling is 150 m / dense 100 m [C `game.js:2332`], distance-only.

Trigger (all tiers): projected pixel height, not raw distance —
`h_px ≈ worldHeight × (screenHeightPx/2) / (dist × tan(fovY/2))` [P,
standard perspective]. Switch per **cell**, not per instance, re-bucketed
every ~0.25 s with a hysteresis band [T design; cadence from M
`SWARM_20261214_perf.md:117`]. Proposed switch points [T, tune from
renders]: full → LOD1 below ~32 px projected height; LOD1 → LOD2/cull
below ~8 px.

| Tier | Work | Predicted effect | Proof |
|---|---|---|---|
| L0 (S, no new assets) | Far 6000 → ~1800 m **and** shrink sky sphere (2600 m [C]) to fit inside far; fog unchanged [M `SWARM_20261214_perf.md:115`] | Removes 1500–6000 m band submission [P]; tris drop on long views [U magnitude] | No sky clipping any heading; probe tris at corridor views |
| L1 (S–M, no new geometry) | Distance-cull heavy-signature cells beyond fog end (~1500 m [C]): invisible-in-fog instances stop submitting [P from M `:65-68`]. Buildings/unique shells excluded | Tris/call drop in corridor/long views [U]; near view unchanged [P] | Probe at spawn/downtown-east/west fwd+back; near screenshots identical |
| L2 (M–L, export tiers) | 2–3 tiers for heavy repeaters only (trees/props first [M `:117`]); technical-artist exports, engine-programmer switches per cell | Per-instance tris scale with tier: e.g. pine measured 524 tris/tree [M `CRITIC_…_2055.md:15`]; LOD1 target ≤150 tris/tree [T] ⇒ −71% per far pine [P arithmetic] | Distant views: tris drop, near unchanged; phone §4 bar |

Sequencing: L0/L1 do not depend on the merge spike and can land first
(S-size, engine-programmer [M `SWARM_20261214_perf.md:115-117`]). L2 asset
work waits for the §4 discriminator (if fill-bound, LOD outranks merge;
if CPU-bound and Arm 1 passes, merge first). No LOD for unique building
shells in v1 — merged-group LOD is incoherent until §2 verdict.

## 4. Phone-default preset vs the <28 fps governor

Current boot [C `game.js:258-261,300`]: `antialias:true` (MSAA), coarse-pointer
pixel-ratio cap 1.5, `PCFSoftShadowMap`, sun shadow map 1024². Governor
[C `:2176-2223`]: sustained <28 fps for 4 s → step pixel ratio
[init→1.5→1.25→1], shadows off only after the pixel-ratio floor; it accepts
28–59 fps indefinitely [M `SWARM_20261214_perf.md:75-80`]. AA cannot change
at runtime, so the phone default must be chosen at boot [M `:79-80`]. No
explicit quality presets exist [M `EXTERNAL_REVIEW_QUEUE.md:38-40`]; no
`?quality=`/`?pr=` boot switch was found in current code [C grep: only
init + governor call `setPixelRatio`].

Proposed phone preset (coarse-pointer boot default; desktop unchanged)
[M `SWARM_20261214_perf.md:112`, values labelled):

| Knob | Today [C] | Phone preset [T] | Predicted saving |
|---|---|---|---|
| Pixel ratio | cap 1.5 | 1.25 | Fill ×(1.25/1.5)² = ×0.694 (−31%) [P arithmetic] |
| Antialias | on | off (boot-time only) | MSAA resolve cost removed [P qualitative] |
| Shadow map | 1024² PCFSoft | 512² PCF | Shadow render pixels ×0.25 [P arithmetic] |
| Instancing | 150/100 default on | unchanged | Keep — boss: "instancing (150/100) stays default" [M `CRITIC_…_2055.md:28`] |

Proposed governor retune [T, from M `SWARM_20261214_perf.md:113`]: trigger
<50 fps for 3 s (not <28 for 4 s); step pixel ratio, then shadows off
after the 1.25 step (not after 1.0); never step up mid-run; show trigger
reason in HUD (today console-only [C `game.js:2215-2221`] — invisible on
phone). Rationale: at 16.7 ms/60 fps budget [M `SWARM_20261214_perf.md:42-43`],
the current governor's floor accepts 35.7 ms frames (28 fps [P arithmetic])
forever and pays ~12 s of shadow rendering before relief [M `:82-88`].

Interaction with §2/§3: the preset is an S-slice that can ship/test
independently of any GLB rebuild — but it only passes the §4 bar if the
phone is fill-bound. If the discriminator says CPU/draw-bound, preset +
governor alone will not reach 50 fps [P mechanism] and merge/LOD outrank
it. Do not tune governor thresholds further until §5 readings exist.

## Performance report — current honest state

Frame-time budget: 16.7 ms @60 fps target, ≥50 fps median floor [M
`SWARM_20261214_perf.md:102-107`]. Phone: Safari portrait ~390×844 [M
`EXTERNAL_REVIEW_QUEUE.md:60-69`].

| Category | Budget | Actual (phone) | Status |
|---|---|---|---|
| Gameplay logic | — | [U] no breakdown exists | NOT ASSESSED |
| Rendering (calls/tris submitted) | ≤16.7 ms frame [T bar §2.3] | [U] proto-era offline: spawn fwd 954 calls / 1,744,634 tris, corrected pack [M `WEB_PERF.md:247,265`]; today's pack [U] | NOT ASSESSED |
| Physics / AI / Audio | — | [U] | NOT ASSESSED |
| Memory (download) | — | 41.25 MB packed [M]; decoded resident [U] | NOT ASSESSED |

Regressions since last report: none assessable — no two phone measurements
exist to compare [U]. Headless/SwiftShader fps (~1–2 fps software [M
`WEB_PERF.md:140-145,168-172`; cloud ~2 fps M `EXTERNAL_REVIEW_QUEUE.md:4`])
is never phone evidence.

## 5. Discriminator test — owner runs on phone (HUD readings needed)

Prerequisite S-slice (engine-programmer): a boot-time pixel-ratio switch
(e.g. the §4 preset itself, or `?pr=1`) — it does not exist today [C].
The `?inst=` sweep needs no code change [C `game.js:2354-2371`]. Also
needed for honest phone reads: persisted diagnostics line (instancing
before→after + `renderer.info.render` calls/tris) — today stats write to
`hudSpeed` and are overwritten by `updateHud` [C `:2376-2377`; M
`SWARM_20261214_perf.md:94-98`], and HUD fps is a 0.95-EMA that hides
hitches [M `:96-98`]. Until that lands, record the *worst dip seen* and
whether shadows visibly turned off, not just spot fps.

Protocol [T design; bar from M `SWARM_20261214_perf.md:102-107`]:
owner's real phone, Safari, portrait 390×844, cold load, same fixed route
from downtown spawn each run (boss pins exact turns before the run;
stationary reads first to remove driving variance):

1. **Stationary A/B:** at downtown spawn facing north (probe heading [M
   `PERF_MERGE_PROTO.md:36`]) 15 s → read HUD fps at 10 s. Turn 180° →
   read at +10 s. Repeat run with pixel ratio forced 1.0 (preset switch).
2. **Route runs:** fixed loop, HUD fps at 10 s / 30 s / 60 s moving.
   Arms: (i) default, (ii) PR 1.0, (iii) `?inst=off`, (iv) `?inst=150:50`
   if time permits. Same device/network/session conditions per arm.
3. **Record per arm:** phone model + iOS/Safari version; seconds cold-load
   → first playable; HUD fps at each checkpoint above; worst dip;
   governor shadow-off observed (y/n, approx time); any Safari tab
   reload/kill; screenshot of HUD at spawn facing north.

Interpretation [T decision bands on M mechanism `SWARM_20261214_perf.md:111`]:
PR 1.5→1.0 barely moves fps (≤ ~10%) ⇒ CPU/draw-call-bound → §2 merge /
§3 LOD first, preset second. FPS jumps (≥ ~25%) ⇒ fill-bound → §4 preset
+ governor first. Between ⇒ mixed: ship preset (S) anyway, then merge
spike. `?inst=off` vs default delta sizes instancing's current contribution
[U] — the missing baseline for every merge claim above.

**Exact readings needed from owner:** for each arm — fps@10 s/30 s/60 s
(route) + fps@10 s stationary fwd/back, worst dip, load seconds, tab-kill
y/n, shadow-off y/n. No other owner input required for §§2–4 to proceed
in order (discriminator → diagnostics → t12 spike → phone A/B).

## 6. Sequence & owners

1. Phone discriminator (§5) — owner phone; engine-programmer S-slice for
   PR switch + HUD diagnostics first.
2. L0 far-plane fix + L1 fog-distance cull (§3) — engine-programmer, S;
   independent of merge verdict.
3. t12 spike (§2): recount current pack → Arm 0/1 (→1b/2 only on pass) →
   offline probe → phone A/B per §5 protocol. Technical-artist owns
   merge step; boss-serialized, max-1 heavy.
4. Phone preset + governor retune (§4) — engine-programmer, S; ship when
   discriminator says fill matters, before any whole-map rebuild.
5. L2 LOD tiers — only after 1–4 verdicts.

Not doing: whole-map bake-all rerun (measured cliff, §1); ray-traced
anything at runtime (rasterizer only, phone GPU [M
`SWARM_20261214_perf.md:127-129`]); KTX2/atlas/streaming until decoded
memory is measured on device [M `:133-134`]; occlusion culling before
merge/LOD evidence [M `:131-132`].

Skipped / not checked: no GLB counts for the current 41.25 MB pack, no
texture/decoded-memory audit, no phone fps of any kind, no check whether
a `?quality=` param exists outside the files read — so current-pack
prim/material counts and every phone number above remain [U] until
steps 1 and 3 run. Thresholds in §2.3/§4/§5 are [T] proposals awaiting
owner/boss ratification, deliberately anchored below/above [M] precedent
points rather than presented as measurements.

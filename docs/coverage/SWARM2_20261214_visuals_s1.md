# SWARM2 20261214 — VISUALS S1 feasibility spec

Scope: read-only. Prior lane `docs/coverage/SWARM_20261214_visuals.md` (S1–S5), this
lane re-read `web/game.js` / `web/daynight.js` / `web/instancing.js` shadow + TOD code
at HEAD `9a35bbd`, plus a JSON-chunk parse of `assets/imported/rogersville_blender.glb`
(no Blender, no browser, no render, no code edits — all diffs below are **spec text,
not applied**). Runtime ray tracing is excluded everywhere in this spec; the only
ray-traced step allowed is the offline sky bake in §2.

## Verdict: S1 GO, staged and governor-gated — not a blanket flip

S1 (GLB `castShadow=true`) is a one-flag web change with a pre-measured cost shape and
an existing runtime kill-switch. It ships only behind a query flag, staged
trees→buildings, and rolls back to the §4 blob fallback on governor trip. §2 (PMREM)
and §3 (Golden unification) are independent and should land first — they are cheaper
and make the §5 proofs readable.

## Measured GLB facts (this lane, JSON chunk only)

| Fact | Value | Consequence |
|---|---|---|
| Meshes / primitives / materials | 689 / 1350 / 549 | — |
| Mesh names | **all 689 empty** (`''`) | Classification cannot use mesh names; use node names + material names |
| Named nodes | 9958 of 10410 (e.g. `Archetype_house_a.003`, `Arch_*_Template`) | Node name is the primary classifier |
| Instance-weighted tris (whole map) | 8,971,285 over 10,402 node mesh refs | Shadow pass only sees the 96 m frustum; whole-map number is not the per-frame cost |
| `Mat_Terrain` alone | 669,004 unique tris (9 prims) | Must never cast — fills the shadow map, pure acne risk |
| Heuristic flat-ground mats (terrain/water/roads/lines/grass-fields/dirt/gravel) | ~885k instance-weighted tris (~10%) | Exclusion set below removes the worst rasterizers |
| Vertex attributes | `POSITION+NORMAL` ×1071 prims, `+TEXCOORD_0` ×279 prims, **`COLOR_0` ×0** | Vertex AO is impossible on the shipped GLB — §4 decision hinges on this |
| Key PBR scalars | `Mat_Metal_Rail` m0.85/r0.28, `Mat_US72_Chrome` m0.70/r0.30, `Mat_Water` r0.08, `Mat_Lot_Glass` m0/r0.35 | Confirms prior lane issue 2: metallic/glass/water have nothing to reflect today |

## 1. S1 — `castShadow` on GLB casters

### Current code (evidence)

- `web/game.js:2347-2348` — every GLB mesh: `castShadow=false; receiveShadow=true`.
- `web/game.js:2374` — instancing runs **after** that traverse, and
  `web/instancing.js:72-73,184-185` folds both shadow flags into the instancing
  signature and copies them onto the `InstancedMesh`. So classification **must**
  happen in the `:2343-2349` traverse, before `instanceRepeatedMeshes`; a mixed-flag
  signature correctly refuses to merge.
- Shadow rig already exists: `sun.shadow` 1024², ±48 m ortho box (96 m), near 1 / far
  240, bias −0.0005, normalBias 0.035 (`game.js:299-308`), `PCFSoftShadowMap` (`:261`),
  sun recentred on the player every frame (`:6670`).
- Vehicles/rider already cast (`:975`, `:1018-1019`) — the rig is proven on small casters.

### Classification rule (spec — replaces blanket `false` at `:2347`)

Classify each leaf mesh in the load traverse, in this order:

1. **Never cast** if any material name matches
   `Terrain|Water|Trim_Roads|SkirtGrass|Field(Tan|Brown|Green)|_Line(White|Yellow)|Lot_(Dirt|Soil|Gravel)|Downtown_Gravel|Gravel` — flat ground receives, never casts.
2. **Never cast** if any material is transparent or matches `Glass` — glazing planes
   casting window-shaped ribbons onto facades is acne, not architecture. (Instancing
   already skips transparent meshes at `instancing.js:134`; the flag must still be set
   on the non-instanced originals.)
3. **Never cast** if the mesh or an ancestor is invisible, or the node name contains
   `_Template` — 689 shared geometries sit under template nodes; casting templates at
   the origin would put a phantom town shadow somewhere. (Tokenizer: `visible` chain
   walk in the same traverse.)
4. **Cast** everything else opaque and visible: buildings, roofs, porches, tree
   canopy/bark, poles, signs, fences, parked vehicles.

First-run instrumentation (required, removable after proof): log counts by class
(`cast / excluded-flat / excluded-glass / excluded-template`) and expose
`window.__rsw.shadowProbe = {cast, excluded, tris}`. Three.js GLTFLoader naming of
multi-primitive meshes (one Mesh per primitive under a Group vs flattened) is
**unverified in this lane (no browser)** — the probe log is how the implementer
confirms leaf meshes each carry a material name before the flag defaults on.

### Staging (each stage = 60 s phone-viewport soak, §5 views 4–6 route)

| Stage | Casters | Question it answers |
|---|---|---|
| A | Trees + poles + props only (no buildings) | Dense instanced foliage cells (100 m dense bucket, `game.js:2332`) — worst-case caster count |
| B | A + buildings/roofs | The actual S1 look; buildings are few, large, and depth-only rasterization is cheap per tri |

If A trips but B-shaped cost was the fear, invert: buildings-first staging is a
one-line class-list change, not a redesign.

### Governor trip criteria (GO / NO-GO)

Existing governor (`game.js:2176-2223`): `fpsEma < 28` accumulated over 4 s wall-clock
steps pixelRatio `[init, 1.5, 1.25, 1]` (`:2181-2189`), then sets
`sun.castShadow=false` (`:2217-2221`); restore only via `resetGovernor()` on vehicle
change (`:2191-2200`). S1 acceptance is stricter than "governor eventually copes":

| # | Criterion (phone, 390×844-class, coarse pointer, views 4–6 loop) | Verdict |
|---|---|---|
| T1 | Governor logs `shadows off` (`:2220`) at any point in 60 s | **TRIP → rollback §4** |
| T2 | Governor reaches pixelRatio floor 1.0 step | **TRIP → rollback** (shadow pass consumed all headroom) |
| T3 | Median `fpsEma` (HUD speed line, `:5487`) < 30 over the soak, or >1 pixelRatio step taken | **TRIP → mitigation ladder below, one retry, then rollback** |
| T4 | A/B delta vs casters-off baseline on same device/route: median fps drop > 20% | **TRIP** |
| GO | Zero governor steps beyond one pixelRatio step, no shadow-off log, delta ≤ 20% | Ship default-on |

Mitigation ladder before rollback (in order, each re-soaked): (i) shrink shadow camera
±48 m → ±36 m (fewer casters submitted, texel 9.4 cm → 7 cm — sharper, not softer);
(ii) drop tree canopy from casting, keep trunks/buildings; (iii) shadow map stays
1024² (already the budget; do not grow it to buy quality). Growing the map or the box
to fix acne is out of budget — bias/normalBias already tuned at `:307-308`.

**Trade-off called out:** merging/casting more geometry into the shadow pass cuts
nothing from the main pass but submits whole 150 m instancing cells into a 96 m
frustum (`instancing.js:184-188` frustumCulled copied per cell) — correct but wasteful;
cell size is a tuning knob only if stage A trips on submission cost (calls), distinct
from raster cost (tris).

### Rollback

One constant, default **off** until phone proof passes:

```js
const GLB_CAST_SHADOWS = new URLSearchParams(location.search).get('cast') === '1';
```

Rollback = ship without `?cast=1` (or delete the param read). No GLB rebuild, no
instancing change (signature reverts automatically). The governor's shadow-off is the
runtime backstop, not the rollback mechanism — planned rollback is a flag, unplanned
is §4 blobs.

## 2. PMREM / IBL — offline bake only, phone file budget

### Source (offline, one serialized Blender slot)

Bake from the builder's existing Nishita sky (`blender_scene.py:547`
`MULTIPLE_SCATTERING`, exposure −0.25 at `:569`) — the same sky the audit renders use,
so reflections match the audit look instead of inventing a third sky:

1. Empty world-only scene per canonical TOD key (Dawn/Noon/Golden/Dusk/Night from §3).
   Sun elevation/rotation from the preset `sunPos`: elevation `atan2(y, hypot(x,z))`,
   azimuth from `(x,z)` — **axis mapping three→Blender unverified in this lane**;
   the `downtown_949` proof (sun blob must sit opposite the cast-shadow direction)
   is the check, and a mirrored azimuth is a one-sign fix in the bake script.
2. Camera: panoramic equirectangular, 1024×512, world only. EEVEE is enough for a
   sky gradient (this is not a scene render); Cycles ≤16 samples if EEVEE's Nishita
   path disagrees with audit frames.
3. Python post (no Blender): replace the below-horizon half with a horizon→`hemiGround`
   gradient (the shipped game has no sky below the horizon; an env sampled downward
   must return ground bounce, not blue), downsize 512×256, PNG-optimize.

No runtime ray tracing anywhere: runtime does one `PMREMGenerator.fromEquirectangular`
per TOD **switch** (a filtered cubeUV precompute, existing three.js raster compute —
not per-frame, not a path tracer), which is the standard rasterizer approximation the
prior lane specified (§ "offline ray tracing" (a)).

### File-size / GPU budget (proposed caps — implementer asserts at bake time)

| Item | Cap | Basis |
|---|---|---|
| Per-TOD equirect PNG (512×256) | ≤ 100 KB | Gradient+sundisc compresses tiny; assert in bake script, fail loud |
| Full env set (5 TODs) | **≤ 512 KB on wire** | Phone-first; the GLB alone is 41 MB, env must stay noise |
| Live PMREM targets | 1 (dispose previous on switch) | CubeUV half-float target is a few MB; 5 cached = waste on Safari |
| Per-frame cost | 0 extra passes | `scene.environment` feeds existing GGX; env intensity is one scalar (`scene.environmentIntensity`, vendored r169 core) |

Fallback if LDR PNG clips the sun disc too hard at Golden (proof `golden_us72_westbound`):
half-float DataTexture 512×256 for Golden only (~786 KB raw) — needs a loader decision
then, not now. Do not pre-build it.

### Runtime integration spec

- Load equirects lazily on first TOD apply; cache PNG textures, never more than one
  PMREM render target (dispose on swap).
- `scene.environmentIntensity`: per-TOD starting points **Dawn 0.35 / Noon 0.45 /
  Golden 0.5 / Dusk 0.3 / Night 0.18 — proposed, art-director owns final values**;
  tune at `downtown_949` (rail/glass sheen, no crushed black) and
  `lot_yard_close_noon` (no washout). If washout: cut `environmentIntensity` first,
  not hemisphere — hemisphere is the TOD truth from §3.
- Manual `T`: swap at `applyTimeOfDay` (one hitch on a deliberate keypress is fine).
- Survival continuous cycle: texture swaps only when `daynight` phase name changes
  (nearest-key, `daynight.js:83-91`); `environmentIntensity` lerps continuously inside
  the existing `write()` lerp (`:93-125`) — masks the snap, zero per-frame PMREM.

## 3. Golden preset unification (diff spec — NOT applied)

### Divergence (measured)

Dawn/Noon/Dusk are byte-identical between `game.js:4166-4179` and `daynight.js:15-48`.
Only Golden differs:

| Field | `game.js:4173-4175` (manual `T`) | `daynight.js:30-32` (survival) |
|---|---|---|
| `sunI` | 3.1 | 2.85 |
| `sunPos` | `[-120, 78, 60]` (elev ≈30°) | `[-120, 42, 60]` (elev ≈17°) |
| `hemiGround` | `0x8a7a58` | `0x77684a` |
| `hemiI` | 0.72 | 0.42 |

`daynight.js:4-6` claims the keys "copy the shipped TOD_PRESETS values" — Golden is
drift, not design. **Second bug, worse than the table:** write order per frame.
Survival calls `night.setProgress` + `night.update` (`game.js:6455,6461`), which writes
sun colour/intensity and sun position from the daynight offset — then the camera block
at `:6670` **unconditionally overwrites `sun.position` from manual `SUN_OFFSET`**
(set only by `applyTimeOfDay`, `:5293`). In survival the sun direction is therefore
always the manual preset (Noon unless `T` was pressed) while intensity/colour follow
the cycle: split-brain lighting, independent of the Golden table.

### Canonical pick (needs art-director sign-off — palette is their call)

**Recommendation: `game.js` Golden wins** (single-cell change in `daynight.js`, manual
`T` is the shipped default look, survival `p=0.5` brightens to match it). The
`daynight` values (y=42, hemiI 0.42) are the more dramatic long-shadow golden — if the
art director prefers that read, the same diff applies in reverse. No values are
invented either way; the proof view `golden_us72_westbound` is where the pick is judged.

### Unification diff spec (three hunks, implementer applies after sign-off)

1. `daynight.js:30-32` — Golden row becomes the canonical row (above table).
2. `web/game.js` — delete the local `TOD_PRESETS` table (`:4166-4180`); import the
   exported `PRESETS`/keys from `daynight.js` and keep `TOD_ORDER`/`applyTimeOfDay`
   as a thin adapter over `night.apply(name)` (`daynight.js:150-155`), so manual and
   survival share one apply path and one `window.__rsw.timeOfDay` write (`:5304`).
   Night key stays survival-only (not in `TOD_ORDER`).
3. `web/game.js:6670` — guard the manual sun-position writer:
   `if (!state.survival) sun.position.set(...)`. In survival, `night.update`
   (`daynight.js:138-148`) is the sole position writer. In free skate, `SUN_OFFSET`
   still set by `applyTimeOfDay` from the unified table.

## 4. Blob / vertex-AO fallback — decision tree

Trigger is governor state, not preference. `govShadowOff` (`game.js:2217-2221`) is the
hook point; `resetGovernor()` (`:2191-2200`) is the restore point.

```
sun.castShadow on (governor healthy, ≤1 pixelRatio step)
└─ dynamic shadows only. Blobs OFF (double-shadow darkening).
governor steps pixelRatio, shadows still on
└─ dynamic shadows only. Blobs OFF.
governor shadows-off trip  OR  S1 rolled back by flag (§1)
└─ blobs ON, same frame as the trip log; log '[rsw] blob shadows on'
   ├─ player/vehicle blob always follows the actor in this state
   └─ restore (resetGovernor): blobs OFF, dynamic shadows back
S1 permanently rolled back (T1/T2 on stage B)
└─ blobs ON by default; sun.castShadow stays true for the small
   already-casting set (vehicles/rider/props, game.js:975,1018) —
   actor grounding retained, town grounded by blobs.
Vertex-AO escalation (only if triggered below)
└─ next scheduled GLB rebuild (rides S2 metal downgrade) bakes COLOR_0;
   blobs then shrink to tree discs only.
```

### Tier 0 — blob shadows (ships with S1, zero rebuild)

- One `InstancedMesh`, one canvas radial-gradient texture (256², black 0.85→0),
  `depthWrite:false`, ~2 tris/instance, `frustumCulled:false` (one draw call;
  instances are vertex-cheap, fragment cost is screen-bounded).
- Instances from the **same load traverse** as §1 classification: cast-class meshes
  with world bbox height ≥3 m get a disc sized `0.62 × footprint diagonal`, centred on
  the bbox XZ centre, `y = groundHeight(cx, cy) + 0.03` (DEM sampler already in
  `game.js:149ff`). Low per-blob opacity (~0.18) because overlaps stack.
- Honest limitation: blobs are sun-static — at Golden they will not rake. That is the
  degraded mode working as intended; the proof (`golden_us72_westbound` under forced
  shadow-off) accepts grounding, not direction.
- Failure mode to check at `lot_yard_close_noon`: rectangle/disc edges on sloped
  yards (flat blob vs terrain slope → clipped or floating edge), and stacked-dark
  corners where discs overlap. **Either failure visible at close range is the
  vertex-AO escalation trigger** — not a reason to tune blob opacity forever.

### Tier 1 — vertex AO (rides next GLB rebuild; not available today)

Verified: shipped GLB has **no `COLOR_0`** (0/1350 prims), so this is a Blender-side
bake + re-export, never a web trick. Bake per **unique** mesh (689 — instances share
geometry, so the bake is once per unique mesh, not per placement): AO darkening into a
vertex-colour layer, exported as `COLOR_0`, consumed by three.js `vertexColors` from
GLB (round-trip prove on one material first — prior lane M2 caveat stands, exporter
defaults at `blender_scene.py` export call were not re-verified in either lane).
Escalate only on the Tier-0 trigger above or if base-contact mush persists at
`lot_yard_close_noon` with dynamic shadows on.

## 5. Proof bar (named views; unchanged from prior lane, mapped to this spec)

All captures: web `saveShot` (`game.js:5327-5339`) at phone viewport, plus the
governor log + `__rsw.timeOfDay` readback. Blender frames are composition checks only.

| View | Proves |
|---|---|
| `golden_us72_westbound` | §1 long shadows rake the road at Golden (direction matches canonical `sunPos`); §3 canonical Golden read; §2 metal rim-light, no crushed blacks |
| `downtown_949` | §1 building cast shadow on sidewalk; §2 rail/glass sky sheen with PMREM on |
| `roadside` | §1 stage-A tree casters ground the canopy; forced-off variant = Tier-0 tree discs |
| `pullguard_*_square/oblique` | §1 west-wall slot shadow-darkening at Golden (long shadows exist, not just tint) |
| `lot_yard_close_noon` | §4 blob edge/slope failure check → vertex-AO trigger; §2 env washout check |
| `dusk_downtown_street` | §3 single truth: manual-`T` Dusk frame ≡ survival `p=0.75` frame (values + `__rsw.timeOfDay` readback both paths); §2 dusk env not crushed |

Pass per view (inherits prior lane): shadow direction consistent with preset `sunPos`;
no governor `shadows off` log in the 60 s soak (or blobs visibly active instead);
TOD readback matches the named preset on both paths.

## Appendix — diff snippets (SPEC ONLY, NOT APPLIED)

Hunk 1 — S1 classification in the GLB load traverse (`web/game.js:2343-2349`):

```diff
+const GLB_CAST = new URLSearchParams(location.search).get('cast') === '1';
+const NO_CAST_MAT = /Terrain|Water|Trim_Roads|SkirtGrass|Field(Tan|Brown|Green)|_Line(White|Yellow)|Gravel|Dirt|Soil|Glass/;
     map.traverse(o => {
       o.updateMatrix();
       o.matrixAutoUpdate = false;
       if (!o.isMesh) return;
-      o.castShadow = false;
+      const mats = [o.material].flat().map(m => m && m.name || '');
+      o.castShadow = GLB_CAST && !NO_CAST_MAT.test(mats.join(' '));
       o.receiveShadow = true;
     });
```

(Visibility-chain/`_Template` exclusion and the `__rsw.shadowProbe` counts join this
hunk at implementation; keep the regex out of the hot path — load-time only.)

Hunk 2 — Golden canonical row (`web/daynight.js:30-32`) + single position writer
(`web/game.js:6670`):

```diff
-    sun: 0xffb36b, sunI: 2.85, sunPos: [-120, 42, 60],
-    hemiSky: 0xe8d9b8, hemiGround: 0x77684a, hemiI: 0.42,
+    sun: 0xffb36b, sunI: 3.1, sunPos: [-120, 78, 60],
+    hemiSky: 0xe8d9b8, hemiGround: 0x8a7a58, hemiI: 0.72,
```
```diff
-  sun.position.set(player.x + SUN_OFFSET.x, SUN_OFFSET.y, -player.y + SUN_OFFSET.z);
+  if (!state.survival) sun.position.set(player.x + SUN_OFFSET.x, SUN_OFFSET.y, -player.y + SUN_OFFSET.z);
```

Hunk 3 — governor blob toggle (`web/game.js:2217-2221` / `:2198`):

```diff
     govShadowOff = true;
     sun.castShadow = false;
+    setBlobShadows(true);
     console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
       ' still <28, shadows off');
```
```diff
   sun.castShadow = true;
+  setBlobShadows(false);
   console.log('[rsw] auto-quality reset (vehicle change): …');
```

Hunk 4 — env swap on TOD apply (manual path shown; survival swaps on phase change):

```diff
 function applyTimeOfDay(name, silent) {
   …existing unified-table writes (§3 hunk 2)…
+  applyEnvForTod(name); // PMREM from baked equirect, dispose previous target
   window.__rsw.timeOfDay = name;
```

## Files when approved (implementer, after boss OK)

`web/game.js` (S1 flag+classification, §3 hunks 2–3, blob tier-0, env runtime),
`web/daynight.js` (Golden row, `envI` per preset), `web/env_<tod>.png` ×5 (baked §2);
`web/instancing.js` — **no change expected** (flag copied at `:184-185` already).
Offline: one Blender bake session + Python post script (new `tools/` script is the
implementer's call). No GLB rebuild for S1/S3/Tier-0; Tier-1 vertex AO rides the next
scheduled rebuild only.

## Unverified / risks

- GLTFLoader multi-primitive mesh naming/grouping not browser-verified (no-browser
  lane): the `__rsw.shadowProbe` classification log is mandatory on first run.
- Three→Blender azimuth mapping for the §2 bake sun blob unverified; `downtown_949`
  shadow-direction check is the gate, fix is in the bake script only.
- Whether stage A (dense tree cells) or stage B (buildings) is the expensive caster
  set is unmeasured — staging exists precisely because the answer is not known from
  code. Desktop/headless fps is not evidence (project rule); T1–T4 are phone-only.
- `scene.environmentIntensity` (r169 core, vendored) interacts with per-material
  `envMapIntensity` (default 1, untouched by this spec) — final lever is the scene
  scalar; verify no shipped material overrides it darker before blaming the env.
- `resetGovernor` restore path also clears blobs (hunk 3) — vehicle-change during a
  blob-proof soak would mask a trip; proof soaks must not change vehicle.

# SWARM3 lamps — street-lamp registry + night street lighting (2026-12-14)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified
`git rev-parse --short` = `93fc92e` this pass). Read-only audit of
`web/game.js`, `web/daynight.js`, `src/rogersville_world/{skate_kit,blender_scene,world_data}.py`,
`scripts/export_web_town.py`, `data/world/*`, `town.json`; no browser, no code
edits. Builds on `SWARM3_20261214_camplight.md` (§1 street lights geometry-only;
§2.5/§3-M pointer to this lane).

## Verdict

**Build a lamp registry once, render it twice with zero real lights: shared
emissive lamp-head material ramped by the night factor + one merged fake-pool
mesh per town (1 draw, hidden by day).** Today lamps are anonymous boxes in a
merged vertex-colour mesh, placed by two divergent rules (web: ~564 invented
US-72 poles; Blender: 4 poles, 2 of them headless), with no data record
anywhere — so night has no local readability anchors and cannot gain any
without a registry. Ship S web-only first (registry-in-memory, split heads,
pools, governor rung, GLB material-name hook); prove fps; then M moves the
one placement rule into `data/world/props.json` so Blender and web read the
same records. Per-lamp `PointLight`s are rejected at any count > the
camplight pool: 564 lamps × a light term each is shader cost for what is
really wayfinding paint.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Registry | The ordered lamp record list (`{x, y, heading, height, type, …}`) built where lamps are placed and consumed by rendering/gameplay; precedent shapes: `grindSpots`/`signSpots` (`game.js:3498, 3749`). |
| Night factor | 0 by day → 1 at night from day-cycle progress `p` (`daynight.js`); the single scalar driving head emissive + pool opacity. |
| Lamp-head material | One shared material for every glass head (`MeshStandardMaterial` emissive in web; `*LampGlass*` in the GLB); intensity written once per `p` change, never per lamp. |
| Light pool | Flat additive radial-gradient quad on the ground under a head — fake spill, 0 lights, 1 merged draw for the whole town. |
| GLB hook | On Blender-map load, find GLB materials by name (`*LampGlass*`, brake-light clone precedent `game.js:1035-1040`) and drive their emissive from the same night factor. |
| lampScale | Governor multiplier (1 → 0.5 → 0) on emissive + pool opacity; restored by `resetGovernor()`. One scale shared with the camplight pool. |

## 1. Current lamp audit (HEAD `93fc92e`)

### 1.1 Web procedural lamps — geometry only, positions discarded

| Fact | Evidence |
|---|---|
| `streetLight()` = 4 boxes: base, pole, arm, head; head is `COL.lamp #f3e2b0` (`game.js:2593`), a flat vertex colour — no emissive, no light | `game.js:2984-2989` |
| Heads are merged into the `props` Paint mesh under shared `paintMat` (`vertexColors`, roughness 0.92, **no emissive channel**) — indistinguishable from pole steel once merged | `game.js:2483-2485, 3728, 3778` |
| Placement rule: every 30 m from 14 m, alternating side, offset `width/2+1.5`, height 6.5 fixed, heading `atan2(-nx*side,-ny*side)` | `game.js:3706, 3714, 3727-3729` |
| The `lit` branch (`width>=9`) is only reached when `plant` (`width<12`) is false — i.e. effectively **width ≥ 12 only**. In shipped `town.json` that is solely US-72 (17 m by name rule, `game.js:2737`). Replicating the rule over `town.json` (510 roads): **20 lit roads, ≈564 lamps, all US-72** | `game.js:3704-3730, 2735-2739`; count replicated this pass |
| No building-clearance check for lamps (trees check `clearOfBuildings(…,11)`, lamps don't) — a lamp can spawn inside a frontage mass | `game.js:3720` vs `3726-3730` |
| Positions are **not retained**: no `lampSpots` array exists anywhere; contrast `grindSpots.push`/`signSpots.push` which do record theirs | grep `streetLight` = 1 call site, 0 records; `game.js:3498, 3749` |
| Downtown gets **no** lamps from this system: Wheeler St is below the width gate, so the flagship street is tree-planted, not lit | `game.js:3704-3726` |

### 1.2 Blender lamps — a second, divergent placement

| Fact | Evidence |
|---|---|
| `build_light_pole(height=6.5)` = base + pole + arm — **no head box, no lamp material** (arm ends bare; web adds the head Blender lacks) | `skate_kit.py:186-192` vs `game.js:2988` |
| Template `Prop_LightPole` built once, placed **exactly twice** (high-school lot) | `blender_scene.py:3309, 3352-3353` |
| Downtown vintage posts: 2 hardcoded `(x,y)` tuples, 4 boxes each, glass = `Mat_Wheeler_LampGlass` solid (0.85, 0.82, 0.70) via `_make_solid_material` — which has **no emission parameter** | `blender_scene.py:7834-7839, 7607, 410-431` |
| Wheeler glass is material index 9 in the merged detail mesh (`M_LAMP`) — name/slot-addressable in the GLB, but static pale by night | `blender_scene.py:7615-7616` |
| Everything else pole-like in Blender is utility poles (no lamp function) | `blender_scene.py:7221, 7858-7866` (representative) |

### 1.3 Data records — the registry does not exist

| Fact | Evidence |
|---|---|
| `data/world/` contains no `props.json` and no lamp collection — yet `world_data.COLLECTIONS` already lists `"props"` and README promises "`props.json` … lights" | `data/world/` listing; `world_data.py:28-31`; `data/world/README.md:58` |
| `load_world` silently skips a missing collection, so adding `props.json` later needs no loader change | `world_data.py:133-151` |
| `dressing.json` (982 records, driveways/fences) contains **zero** lamp/light records | counted this pass |
| Shipped `town.json` keys are roads/water/buildings/focus/source/clip/elevation — no lamps; exporter writes exactly those | `scripts/export_web_town.py:148-151`; `town.json` keys this pass |
| OSM snapshot has **zero lamp features** (roads/buildings/water/parks/woods only) — arterial lamp positions cannot be `measured` from current sources; honesty requires `estimated` (rule-derived) / `seen` (the 2 Wheeler posts) | `data/rogersville_osm.json` scanned this pass |

### 1.4 Night/TOD and lights today

| Fact | Evidence |
|---|---|
| Scene lights are exactly hemi + sun (1024² shadow, ±48 m); zero `PointLight` in game code (camplight audit) | `game.js:296-311` |
| Night preset (`daynight.js:43-46`): cool sun 0.7, hemi 0.9, exposure 0.84, fog 110–750 — readable but **uniform**; no local bright anchors downtown or on US-72 | `web/daynight.js:40-47` |
| `daynight.write()` drives sun/hemi/fog/sky/exposure only; no lamp/emissive hook; `setProgress` already throttles repeat writes (<1e-6) | `web/daynight.js:93-134` |
| Survival owns `p` (`cycle/dayLength`, `game.js:6464-6465`); lamps in free/timed mode would sit at the Noon default = off — acceptable, no night there today | `game.js:6464-6471, 6680` |
| Night gameplay stakes: swarm/raid `p>=0.75` (`game.js:6113`), `SWARM_NIGHT_AT=0.8` (`game.js:106, 6467`); Town Hall hole-up objective is a 24 m target downtown (`game.js:6861-6863`) | above |
| GLB map **hides all procedural town meshes** on load (`townMeshes`, incl. props) — procedural lamp heads vanish in GLB mode, leaving only the 4 Blender poles (2 headless) | `game.js:2384, 6974` |
| Governor ladder: pixelRatio steps → `sun.castShadow=false`; **no lamp rung**; `resetGovernor()` restores pixelRatio+shadows on vehicle change | `game.js:2192-2224` |
| Emissive-drive precedent exists and works: cloned taillight mats, `emissiveIntensity` written per state | `game.js:1035-1040, 6559` |

Net: at night the town is one uniform moonlit wash. The two places a player
actually navigates — the US-72 spine and downtown Wheeler/Town Hall — have
either invented-but-dark poles (web) or two pale vintage posts (GLB), and no
code path can brighten any of them.

## 2. Registry + rendering spec

### 2.1 Registry record (M; S builds the same shape in memory)

Collection: `data/world/props.json`, `kind: "street_lamp"` (loader + overrides
already support it, §1.3). Frame: **EPSG:26916 project-relative metres** like
`roads.json` (Blender converts once via `geo.utm_to_scene`, web export via the
existing `_scene_geom` path, `export_web_town.py:73-75`) — never hand-copy
scene metres into the record (the §1.2 Blender tuples convert at generation).

```json
{"id": "props/lamp/osm/way/<road>@<station>", "kind": "street_lamp",
 "type": "arterial_arm | vintage_post | school_pole",
 "geom": [x, y], "heading": 0.0, "height_m": 6.5,
 "road": "osm/way/7752163", "side": 1, "station_m": 44,
 "src": ["osm"], "conf": "estimated"}
```

- `heading` (radians, scene-frame, arm direction) is defined **once** here;
  web `streetLight`'s current `atan2(-nx*side,-ny*side)` (`game.js:3729`) and
  Blender `rot_z` both derive from it — today those two conventions have
  never been reconciled because the records don't exist.
- Head world position = base + heading × 1.1 m at `height_m − 0.27`
  (web head offset, `game.js:2988`); pools centre there, not at the base.
- `conf` honesty (§1.3): arterial rule-derived = `estimated` (src `osm` for
  the road it hangs on); the 2 Wheeler vintage posts = `seen` (src
  `user_photos`, coords converted from `blender_scene.py:7834`); HS poles =
  `seen` likewise. No `measured` claim is available until a lamp source is
  actually read.
- Hand fixes go through `overrides.json` (`props/<id>`), per repo rule —
  never by editing generated records.

### 2.2 The one placement rule (generator-owned, not duplicated)

In `scripts/build_world_data.py` from `roads.json` records: width ≥ 12
arterials (`roadWidth` parity: US-72-class), station 14 m + 30 m steps,
side = parity of step index (matches `game.js:3706, 3714` today), offset
`width/2 + 1.5`, **plus** `clearOfBuildings`-equivalent guard the web rule
currently lacks (§1.1). Downtown vintage + HS poles enter as `seen` records.
Expected yield ≈ 564 arterial + 2 vintage + 2 school ≈ **568**. Blender
stages and the web export both consume this file; the duplicated rules in
`game.js:3706-3730` and `blender_scene.py:7834, 3352-3353` are deleted, not
kept as fallbacks (one generator, two readers — repo invariant).

### 2.3 Web rendering — 0 extra lights, +2 draws max

1. **Heads split out.** Lamp heads leave the merged `props` Paint and build
   one `lampHeads` mesh: shared `MeshStandardMaterial({color:#7a7d74,
   emissive:#ffb45c, emissiveIntensity:0})`. Day = pale glass; night =
   emissive ramp. Poles/arms stay in `props` exactly as now.
2. **Pools.** One merged quad mesh (9×9 m arterial, 6×6 m vintage, centred
   under the head, `groundHeight+0.08`), radial-gradient `CanvasTexture`,
   `AdditiveBlending`, `depthWrite:false`, `transparent`, `fog:true`.
   568 quads ≈ 2.3k verts; whole-town bbox means frustum culling never
   fires — accepted in S (1 draw), quadrant-split is an M option.
3. **Drive.** `nightFactor = clamp01((p − 0.72)/0.16)` (half-on ≈ p 0.8 =
   swarm nightfall; full by p 0.88, inside the Night preset approach).
   `emissiveIntensity = 2.4 × nightFactor × lampScale`;
   `pool.opacity = 0.5 × nightFactor × lampScale`; `pools.visible =
   nightFactor > 0.02`. Written only when quantized `p` changes (×1000
   rounding already applied at `game.js:6465`; reuse that tick — zero
   per-frame cost on static nights).
4. **GLB mode.** On map load, traverse for materials named `*LampGlass*`
   (catches `Mat_Wheeler_LampGlass`), clone + collect (brake precedent),
   drive the same `emissiveIntensity`; procedural `lampHeads` hides with
   `townMeshes` as today, **pools stay** — they are registry-placed, not
   mesh-bound, so the US-72 spine still reads even though GLB arterial
   poles don't exist yet (§1.2). This asymmetry is documented, not hidden:

   > In GLB mode S, pools show the full registry while only the 2 Wheeler
   > heads glow. M closes it by giving `build_light_pole` a head.

### 2.4 Blender rendering (M)

- `build_light_pole` (`skate_kit.py:186-192`) gains the missing head box
  (0.5×0.34×0.16 at arm end, matching web dims) in a shared
  `Mat_LampGlass` — requires an emission-capable variant of
  `_make_solid_material` (add `emission` param, `blender_scene.py:410-431`;
  GLB exports it as emissive, web drives intensity from §2.3.4 anyway).
- Vintage builder generalizes the 4-box post (`blender_scene.py:7836-7839`)
  behind `type`; hardcoded tuples at `:7834` and HS placements at
  `:3352-3353` become registry reads. GLB lamp *count* may grow (arterial
  poles enter the Blender world for the first time) — that is a deliberate
  visual-fidelity change needing its own render check, sized in M.

### 2.5 Survival/night gameplay value (and its limit)

- **Navigation:** US-72 becomes a lit spine you can follow home at night;
  Wheeler vintage pools mark the Town Hall objective block
  (`game.js:6861-6863`) — the two routes night play actually uses.
- **Readability:** pools are the only local value contrast at night;
  orbit/3rd-person camera (§1.4 uniform wash) gains ground landmarks.
- **Explicitly not in S/M:** light-as-safety (Hollow repulsion/detection),
  per-lamp outages, raid damage to lamps. Those are boss gameplay decisions
  (camplight L3 owns the same question for campfires); lamps here are
  infrastructure that is simply on. Tension note: a lit spine also
  advertises the route — acceptable default, revisit only with a boss call.

### 2.6 Governor cost

Proposed ladder: pixelRatio steps (`game.js:2212-2217`) → **lamp rung**
(`lampScale 1 → 0.5 → 0`; at 0 pools hide = −1 draw and −all pool fill;
emissive is a uniform write) → shadows off (`game.js:2218-2222`). Lamps sit
before shadows because pool fill is pure overdraw with zero shadow value,
and after pixelRatio because lamps are survival readability. `lampScale`
must reset in `resetGovernor()` (`game.js:2192-2200`) and is shared with
the camplight pooled light so there is exactly one lamp rung, not two.
Steady-state cost when on: +1 opaque draw (heads, tiny screen area at
night) + 1 additive draw (pools; visible quads on screen downtown ≈ 10–20
of 568) + 0 lights, 0 shadow passes. Day cost: pools hidden, heads are
already drawn inside `props` today — net +1 draw only if split in S;
measure, don't assume.

## 3. Slices

### S — web-only registry + glow (no Blender rebuild, no data files)

1. `lampSpots` registry built in `buildTown` where `streetLight` is called
   (`game.js:3728`) + the 2 vintage + 2 HS positions (scene coords as-is);
   heads split into `lampHeads` mesh (§2.3.1); poles unchanged.
2. Pool mesh (§2.3.2) + night-factor drive (§2.3.3) hooked beside
   `survival.night.setProgress` (`game.js:6465`); off outside survival.
3. GLB name hook (§2.3.4) for `*LampGlass*`.
4. Governor lamp rung + `resetGovernor` restore (§2.6), shared `lampScale`.
Proves §5 before any data-path investment.

### M — data path: one rule, both builders

1. `props.json` generation in `build_world_data.py` (§2.1–2.2, ≈568 records,
   honest `conf`), `export_web_town.py` emits `lamps` in `town.json`
   payload; web reads `town.lamps` and deletes its placement rule.
2. Blender consumes registry: delete hardcoded tuples/placements
   (`blender_scene.py:7834, 3352-3353`), head + `Mat_LampGlass` emission in
   `build_light_pole`; one serialized GLB rebuild slot, arterial poles
   enter the GLB (render-checked).
3. Quadrant-split pools only if §5 fps/fill numbers demand it.

### L — state and real light (boss decisions)

1. Per-lamp state: outages/flicker subset, raid damage, repair economy.
2. Pooled real `PointLight`s for the nearest 2–4 lamps (camplight pool
   slots) — only with device proof S left headroom.
3. Light-as-safety radii for Hollow — gameplay spec, not a lighting change.
4. Minimap lamp dots / buildable lamp piece — economy+UX calls.

## 4. Top risks

| # | Risk | Mitigation in spec |
|---|---|---|
| 1 | **GLB/procedural divergence:** web invents 564 lamps Blender lacks; GLB mode hides procedural heads, leaving pools glowing over pole-less streets (and 2 headless HS poles) | §2.3.4 pools are registry-based (correct in both modes); M adds GLB heads + arterial poles. Proof bar requires both modes shot. |
| 2 | **Frame/heading sign errors:** UTM↔scene conversion or heading convention flips pools to the wrong side of the road; map-Y→−Z (`game.js:2481`) | Single conversion point per consumer (§2.1); heading defined once in the record; proof shots from opposite headings catch mirrors. |
| 3 | **Pool clipping/z-fighting** on sloped terrain (flat quad at centre height) | `+0.08 m`, `depthWrite:false`, renderOrder after roads; steep-site shots in proof bar; subdivide 2×2 only if seen failing. |
| 4 | **Dusk washout:** additive pools over a still-bright road read as fog blobs | Ramp starts p 0.72 with low opacity curve; p=0.8 shot gates the numbers (§5). |
| 5 | **Governor traps lamp off** after vehicle-change reset (same failure camplight §4.7) | `resetGovernor` restores `lampScale` (§2.6); proof bar toggles vehicle at night. |
| 6 | **Registry rot / false precision:** `estimated` arterial lamps quietly treated as `measured`; rule duplicated and drifted again | `conf` carried in record (§2.1); M deletes both duplicate rules (§2.2) — no fallback copies. |
| 7 | **Lamp sits inside a building** (current web rule has no clearance check, §1.1) | Guard enters the generator rule (§2.2); S keeps web behaviour but proof bar counts in-building heads downtown. |
| 8 | Scope creep into safety/outage gameplay | §2.5: S/M are readability only; L items are boss calls. |

## 5. Proof bar (all required before "done")

**Night downtown views** (survival, forced `night.apply('Night')`
`daynight.js:150-155`, portrait phone viewport + desktop):

1. Photo spot 10, Wheeler/Town Hall (`data/photo_spots.json:16`): p=1.0 —
   2 vintage heads glow, pools read on the sidewalk strip, storefronts
   legible; p≈0.8 dusk ramp (half pools, no washout); p≈0.1 dawn (heads
   pale, pools hidden).
2. US-72 spine view: pool chain recedes along the road, alternating sides
   correct from both headings (mirrored pools = fail, risk #2).
3. **GLB on and GLB off** both shot at spot 10 + US-72: off = 568 glow;
   on = Wheeler heads glow via hook, pools present, no double poles.
4. Count check: registry length printed; S expects ≈568 (564 arterial +
   2 + 2); in-building heads downtown = 0 tolerated unexplained.

**fps / cost** (60 s night downtown + US-72, phone-class viewport):

5. `fpsEma` steady-state ≥ baseline −2 fps with lamps on vs S-disabled;
   day free-skate delta reported (heads split = +1 draw is the only day cost).
6. Governor: forced low fps steps pixelRatio → lampScale 0.5 → 0 (pools
   hidden, draw count −1) → shadows off, in that order; vehicle change at
   night restores lampScale to 1.
7. No recompiles on enter/leave survival ×3 (material count constant;
   pools toggle `visible` only).

> Skipped: browser run + Blender rebuild (brief: cloud/light lane, no
> browser/code edits) — all counts are code-replicated from `93fc92e`
> (`town.json` rule replay ≈564), not device-measured. Risk: pool fill
> cost at glancing angles on US-72 and the emissive intensity under ACES
> both need the §5 screenshots before M's GLB lamp-count growth.

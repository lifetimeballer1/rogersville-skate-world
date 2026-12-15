# SWARM 2026-12-14 — Performance & Rendering (cloud/light review)

Scope read: `web/game.js` renderer/load/instancing sections, `web/instancing.js`
(the pass those sections call), latest critic checkpoint
`CRITIC_CHECKPOINT_20261214-2005.md`, `EXTERNAL_REVIEW_QUEUE.md`.
No Blender, no browser run, no GLB parse, no phone measurement made today —
every number below is prior-reported or code-evident, labelled as such.

## 1. Verdict

Phone performance is **unproven, not failed**: the renderer is a conventional
WebGL rasterizer with genuinely good bones (meshopt GLB, static-map
`matrixAutoUpdate=false`, Blender map castShadow-off, runtime instancing on by
default at 150 m/100 m cells, a pixel-ratio/shadow governor), but the two
costs that dominate a phone GPU are still open — unique (non-repeated) meshes
are neither merged per material per tile nor given LODs, and fill cost starts
high (MSAA + 1.5× pixel ratio + PCFSoft shadows) with a governor that only
reacts below 28 fps. The only hard pre-instancing numbers on record
(7,413 draw calls, 2.6M tris, 28k meshes — `EXTERNAL_REVIEW_QUEUE.md:11`) and
the "~2 fps" cloud figure (software rendering, `:4`) cannot be extrapolated to
the phone; the next step is not more polish, it is merge + LOD + a phone-default
preset, proven on the owner's phone.

## 2. Glossary (one line each)

- **Rasterization** — WebGL/three.js shading path used here: triangles are
  projected to pixels and shaded; it is not ray tracing.
- **Ray tracing** — per-pixel rays against geometry (reflections/shadows);
  not used anywhere in this game — shadows are shadow maps (see risk 4).
- **Draw call** — one submission of one mesh/material to the GPU; thousands of
  calls tax the CPU/driver before the GPU shades a pixel.
- **Batching / merging** — combining many static meshes sharing a material
  into one geometry, cutting draw calls (trades per-mesh flexibility away).
- **GPU instancing** — one geometry drawn many times with a per-instance
  matrix (`InstancedMesh`); cuts draw calls for *repeated* meshes only.
- **Frustum culling** — skipping objects outside the camera's view volume via
  bounding spheres; for instanced groups it works per cell, not per instance.
- **LOD (level of detail)** — swapping geometry for a cheaper version as an
  object gets farther/smaller; none exists in `game.js` today.
- **Screen-space size** — how many pixels an object projects to; the correct
  LOD trigger because it already accounts for distance, FOV, and resolution.
- **Frame budget** — total time per frame: 16.7 ms at 60 fps (CPU + GPU),
  i.e. the whole town must submit and shade inside 16.7 ms, every frame.
- **SwiftShader** — Chrome's *software* (CPU) rasterizer used by headless/
  cloud browsers; ~2 fps there measures a CPU, never a phone GPU.

Also used below: **fill cost** scales with drawing-buffer pixels
(CSS size × pixel-ratio²), and **texture/memory** means decoded resident
GPU/CPU memory — a 41.2 MB download (`CRITIC_CHECKPOINT_20261214-2005.md:22`)
expands well past 41.2 MB once decoded, which is what Safari's tab limit sees.

## 3. Top 5 perf risks (evidence)

1. **Draw calls / triangle submission from unmerged unique meshes.**
   Prior measurement: 7,413 calls, 2.6M tris, 28k meshes
   (`EXTERNAL_REVIEW_QUEUE.md:11`); merging per material per tile is queued,
   "not started" (`:11`), and the 20:05 checkpoint confirms "merge deferred"
   (`CRITIC_CHECKPOINT_20261214-2005.md:26-27`). Instancing (default on,
   `game.js:2332,2371-2377`) only collapses meshes sharing an identical
   geometry+material signature (`instancing.js:68-79,179-182`), ≥2 per cell,
   and skips transparent materials (`instancing.js:134`) — unique building
   shells/materials stay individual submissions. At 60 fps that CPU submission
   alone can eat the 16.7 ms budget on a phone.

2. **No LOD and no distance culling; fog hides but does not cull.**
   No `THREE.LOD` / LOD tier exists in `game.js` (grep: zero hits). Camera far
   is 6000 m (`game.js:268`) while fog ends at 1500 m (`:266`); geometry
   between 1500–6000 m is still vertex-processed if inside the frustum.
   Cell-level frustum culling (150 m, dense trees 100 m —
   `instancing.js:21-26,209`) helps sideways, never by screen-space size:
   a far tree costs the same vertices as a near one.

3. **Fill cost starts phone-high; governor reacts late and narrowly.**
   `antialias:true` (MSAA), coarse-pointer pixel ratio cap 1.5, PCFSoft
   shadow map (`game.js:258-262`). The governor only steps below 28 fps
   sustained 4 s, one pixel-ratio step per 4 s ([1.5→1.25→1]), shadows off
   only after that (`game.js:2176-2223`) — i.e. it accepts 28–59 fps
   (24–35 ms/frame) forever and takes ≥8 s to reach relief. No explicit
   quality presets exist (`EXTERNAL_REVIEW_QUEUE.md:38-40`); AA cannot be
   changed at runtime, so the phone default must be chosen at boot.

4. **Shadow pass is paid before relief arrives.**
   Sun follows the player every frame (`game.js:6670-6672`) with a 1024²
   PCFSoft map (`:300-306`); procedural kit/player meshes cast
   (`:367-368,975,1018-1019`). The Blender map correctly sets
   `castShadow=false, receiveShadow=true` (`:2347-2348`) — the win to keep —
   but governor puts shadows *last* (`:2217-2222`), after pixel ratio is
   already at 1.0, so a fill-bound phone pays the shadow render for ~12 s.

5. **Monolithic load + no durable on-phone numbers.**
   One GLB, one `loader.load` (`game.js:2339-2341`) with meshopt decode
   (`:2340`); no tile streaming, so the whole 41.2 MB world decodes before it
   appears and decoded memory (geometry+textures) is never reported on
   device. Diagnostics are headless-only (`window.__rsw`, `:269-270`), the
   instancing stats write into `hudSpeed` (`:2376-2377`) and are overwritten
   next frame by `updateHud` (`:5486-5487`), and the HUD fps is a 0.95-EMA
   (`:6909`) — smoothed, so brief hitches vanish from the only reading the
   owner trusts.

## 4. Prioritized fixes (S ≤ ~1 day · M ≤ ~1 week · L = export-pipeline work)

**Shared proof bar (all items):** owner's real phone, Safari, portrait
390×844, cold load, fixed repeatable route from downtown spawn, HUD fps
(top-left) read at 10 s/30 s/60 s. Pass = median ≥50 fps with no downward
trend in the last 30 s (60 fps = the 16.7 ms budget is the target; 50 is the
floor). Record phone model/iOS. Headless/software fps is never acceptance.
One diagnostic first (S, below) decides merge-vs-fill priority honestly.

| # | Fix | Size | Owner | Proof on phone |
|---|---|---|---|---|
| 0 | Discriminator test: same route at pixel-ratio 1.5 vs forced 1.0. FPS barely moves ⇒ CPU/draw-call-bound (risk 1 first); FPS jumps ⇒ fill-bound (risk 3 first). | S | engine-programmer | Two HUD readings, same route/device |
| 1 | Boot-time phone preset (`?quality=low` or coarse-pointer default): pixel ratio 1.25, `antialias:false`, shadow map 512 + PCF (not Soft); show preset in HUD. Desktop keeps current look. | S | engine-programmer | Preset HUD line + ≥50 fps bar above |
| 2 | Governor: trigger at <50 fps for 3 s; step pixel ratio, then shadows at 1.25 (not after 1.0); never step *up* mid-run. Keep console log, add HUD reason. | S | engine-programmer | HUD shows steps; fps recovers ≥50 within ~10 s on a slow stretch |
| 3 | Persist diagnostics: instancing before→after calls + `renderer.info.render` (calls/tris) on a toggleable HUD line, not overwritten by `updateHud`. | S | engine-programmer | Owner can read calls/tris live on phone |
| 4 | Tighten far plane + fog pair: far 6000→~1800 m **and** shrink sky sphere (2600 m radius, `game.js:290`) to fit inside it; fog end unchanged. | S | engine-programmer | No sky clipping at any heading; calls/tris drop on long views |
| 5 | Static merge per material per tile in the Blender export (the queued "next perf step", `EXTERNAL_REVIEW_QUEUE.md:11`); keep collision separate; runtime instancing then handles repeats within merged tiles. | L | technical-artist | Calls/view collapses vs #3 baseline at same spawn; ≥50 fps |
| 6 | LOD by screen-space size for the heavy repeaters (trees/props first): export 2–3 tiers, switch per instanced cell by distance band (re-bucket every ~0.25 s, not per frame). | M–L | technical-artist | Distant corridor views: tris drop, near view unchanged; ≥50 fps |
| 7 | Chunked/streamed tiles: load/visible nearby GLB chunks only, dispose far ones; loading screen shows real progress. Memory ceiling set with technical-director. | L | technical-artist + engine-programmer | Cold load to first frame faster; no Safari tab kill on 5-min soak |
| 8 | Texture budget audit on device: report decoded texture memory via `renderer.info.memory`; cap anisotropy (already 4, `game.js:2579,3102,3289`) per preset if needed. | M | technical-artist | Memory line on phone; no tab kill |

Keep, don't regress: meshopt decode, `matrixAutoUpdate=false` on the static
map (`game.js:2345`), Blender-map castShadow-off (`:2347-2348`), cell-level
instancing (`instancing.js:209`), `StaticDrawUsage` (`instancing.js:208`).

## 5. What NOT to optimize yet

- **Ray tracing / path-traced anything** — wrong tool; this is a rasterizer
  and a phone GPU cannot afford it. (Shadow maps are not ray tracing.)
- **Per-frame JS micro-opts, minimap, animation ticks** — no phone frame-time
  breakdown exists yet; fix #0/#3 measurement first, profile before guessing.
- **Occlusion culling/portals** — open-road town; frustum cells + merge + LOD
  (risks 1–2) are the cheaper 90% first.
- **Texture compression formats (KTX2/Basis) or atlas rebuilds** — until #8
  shows decoded memory is actually the binding constraint on Safari.
- **Chasing headless/SwiftShader fps** — software rendering numbers are not a
  phone budget; optimizing for them tunes the wrong machine.
- **Post-processing (bloom/SSAO/etc.)** — none exists; do not add any before
  the 16.7 ms budget is met on the phone preset.
- **Engine switch for perf** — no measured phone frame breakdown justifies it;
  merge/LOD/preset fixes are engine-agnostic and measurable first.

Skipped / not checked: no build run, no GLB parse, no texture-size audit of the
shipped GLB, no HUD-position code read (fps location taken from the brief) —
so texture memory and exact draw-call count *today* remain unmeasured, and
the real risk ranking between #1 and #3 awaits the #0 phone discriminator.

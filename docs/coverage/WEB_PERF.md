# Web performance audit (live site) — 2026-12-12

Read-only browser audit of https://lifetimeballer1.github.io/rogersville-skate-world/
No game code changed. Method: Python Playwright, Edge channel (`msedge`)
headless with ANGLE/D3D11 on Intel Graphics, phone 390x844 (mobile ctx,
deviceScaleFactor=1) and desktop 1280x800. Waited for
`rogersville_blender.glb` response (≤120 s), title screenshot, JS click on
`#play-btn`, +3 s, gameplay screenshot, then 5 s injected-rAF counter.

Caveats that bound every number below:
- Default Playwright Chromium headless fell back to SwiftShader (CPU):
  1.4 fps phone / 0.8 fps desktop. That is a software-renderer artifact,
  discarded; the D3D11 hardware numbers below are the reportable ones.
- This host's display/browser vsync caps rAF at ~30 Hz: a blank page
  measured 30.7 fps. So "30.0 fps" = at the vsync ceiling, not proof the
  GPU can only do 30. A headed-Edge desktop spot check (3 s, after Play):
  25.7 fps avg, p50 33.4 ms, p95 66.9 ms — near the cap with occasional
  dropped (double) frames.
- Phone ctx used DPR=1; a real phone at DPR 2–3 renders at the game's
  capped pixelRatio 2 (see below), i.e. up to 4× the pixels measured here.
  These fps do not establish real-phone performance.

## Load breakdown (PerformanceResourceTiming)

| Resource | Phone | Desktop |
|---|---|---|
| Navigation (document) duration | 865 ms | 765 ms |
| `web/game.js` | start 451 ms, dur 127 ms, 35,012 B transferred | start 228 ms, dur 209 ms, 35,012 B |
| `town.json` | start 864 ms, dur 100 ms, 565,167 B transferred / 1,817,171 B decoded | start 764 ms, dur 161 ms, same sizes |
| `assets/imported/rogersville_blender.glb` | start 1,642 ms, dur 1,271 ms, 8,943,051 B transferred / 15,886,216 B decoded | start 1,614 ms, dur 1,273 ms, same sizes |
| GLB wall-clock (nav start → response complete) | ~2,609 ms | ~2,578 ms |

Decode/parse of the meshopt GLB (GLTFLoader onLoad path) finishes after the
network response; screenshots were taken ≥2 s after GLB completion.

## Runtime (5 s rAF after Play, hardware GPU)

| Viewport | Avg fps | p50 frame | p95 frame | Frames in 5 s |
|---|---|---|---|---|
| Phone 390x844 | 30.2 (vsync-capped) | 33.3 ms | 33.5 ms | 151 |
| Desktop 1280x800 | 30.0 (vsync-capped) | 33.3 ms | 33.4 ms | 150 |

`performance.memory.usedJSHeapSize` after gameplay: phone 174,482,463 B
(~166 MiB, total heap 234,554,847 B); desktop 176,053,963 B (~168 MiB,
total 238,507,703 B). Limit ~4.28 GB in this Edge build — desktop-Chromium
figure, not a phone Safari budget.

Console: repeated `THREE.GLTFLoader: Couldn't load texture
Textures/colormap.png` (404). The GLB references an external
`Textures/colormap.png` that the live site does not serve; affected
materials render with fallback colour. Not a load failure of the map, but
a visual-correctness bug and wasted requests.

## Renderer / GLB code (web/game.js, read-only grep)

- `new THREE.WebGLRenderer({ antialias:true, powerPreference:'high-performance' })`
- `renderer.setPixelRatio(Math.min(2, window.devicePixelRatio||1))`
- Shadows on: `PCFSoftShadowMap`; sun castShadow with 2048×2048 map,
  shadow camera ±48 m, near 1 / far 240, bias −0.0005, normalBias 0.035.
- `scene.fog = Fog(0xcfd6d2, 260, 1500)`; camera far 6000 (fog hides
  beyond 1500 m visually, geometry still submitted).
- ACESFilmic tone mapping, exposure 0.95.
- `loadBlenderMap()` (game.js:883–904): `GLTFLoader` +
  `loader.setMeshoptDecoder(MeshoptDecoder)`,
  loads `assets/imported/rogersville_blender.glb`; on load traverses
  meshes → `castShadow=false, receiveShadow=true`, adds map, hides
  `townMeshes`, parked cars and pads; progress % shown in HUD; error →
  HUD text (procedural town stays). No LOD, no manual frustum splits,
  no Draco.

## Screenshot verdicts

Screenshots: `C:\Users\Bubs\AppData\Local\Temp\opencode\rsw_shots\`
(`phone_title.png`, `phone_gameplay.png`, `desktop_title.png`,
`desktop_gameplay.png`, `desktop_player_crop.png`).

- Title screens: Rogersville Skate World card (§Play · 2:00 run_ with the
  Blender-map road scene already rendering dimmed behind it.
- Gameplay (both viewports, +3 s after Play at spawn): **Blender map, not
  the flat procedural town** — graded asphalt road climbing uphill with
  painted yellow centre dashes, curbs/sidewalks, grass verges, low-poly
  dark-green trees, long beige storefront building (right) and dark
  gabled building (left). Consistent with loadBlenderMap() hiding the
  procedural townMeshes on GLB success.
- Player on road: **yes**. Blocky skater (red cap, blue torso) centred,
  trouser blocks terminate exactly on the asphalt surface with contact
  shadow attached; not sunk below or floating above the road. The board
  itself is not discernible from behind/under the legs at spawn.
- The missing `colormap.png` shows on some surfaces (very dark building
  shell at left in desktop shot).

## Top 3 perf risks + cheapest fix

1. **Frustum culling defeated by giant merged meshes** (~119 meshes /
   ~1.3M tris spanning ~5 km, camera far 6000): fog to 1500 m does not
   stop submission; every merged mesh whose bounds intersect the frustum
   draws its full triangle count every frame — main phone-GPU risk.
   Cheapest fix: in `loadBlenderMap()`, split/clip by distance or set a
   tighter camera far (~1600) and rely on fog; proper fix is spatial
   chunking/LOD in the packed GLB.
2. **PixelRatio cap 2 + antialias + 2048 PCFSoft shadows on phones:**
   DPR-2 rendering is 4× the pixels of this DPR-1 test; shadow map
   re-renders casters each frame. Cheapest fix: cap pixelRatio at 1.5 on
   touch/coarse pointers (or dynamic resolution by fps), drop shadow map
   to 1024 on small screens.
3. **15.9 MB decoded GLB + ~166 MiB JS heap before first frame, plus the
   404 `Textures/colormap.png`:** slow networks/phones pay ~2.6 s here
   (fast desktop network) and meshopt decode blocks the main thread;
   missing texture wastes requests and breaks material colours.
   Cheapest fix: embed the colormap in the GLB (or serve the path),
   then consider a reduced-detail near-spawn GLB / progressive load
   (procedural town visible until Blender map lands — already the
   fallback path).

Skipped (per brief): no code edits, no real-phone Safari measurement,
no long-session soak; fps capped by this host's 30 Hz vsync (see caveats).

## A/B uncapped SwiftShader

2026-12-12. OLD vs NEW Blender GLB pack, uncapped (no vsync) harness:
Playwright Chromium headless, `--use-gl=angle --use-angle=swiftshader
--enable-unsafe-swiftshader --disable-frame-rate-limit
--disable-gpu-vsync --no-sandbox`. One local serve dir (repo `index.html`,
`town.json`, `web/`, `assets/` copied once to temp, `python -m http.server`
on 127.0.0.1:8765); only `assets/imported/rogersville_blender.glb` swapped
between runs. OLD bytes extracted binary-safe via
`git show 63339b1:assets/imported/rogersville_blender.glb` (15,886,216 B,
119 merged meshes); NEW is the working-tree file (16,284,392 B, 458 meshes /
3,156 nodes, per-node culling). Per variant: waited for the GLB response
(≤120 s; landed in ~0.4–2.0 s on localhost), clicked `#play-btn`, waited 1 s,
sampled rAF timestamps for 6 s. Phone = 390×844, touch, DPR 2; desktop =
1280×800, DPR 1. Phone was repeated 3× per variant (alternating order,
fresh browser each trial) because a single 6 s sample yields only 5–17
frames at SwiftShader speed; desktop was run once per variant. Scripts/results:
`C:\Users\Bubs\AppData\Local\Temp\opencode\rsw_ab\` (`run_ab.py`,
`run_repeat.py`, `results.json`, `repeat_phone.json`, `old.png`, `new.png`,
`old_desktop.png`, `new_desktop.png`). Playwright's own screenshot timed out
under SwiftShader; screenshots were captured via CDP `Page.captureScreenshot`.

| Variant | Viewport | Avg fps (per trial) | Mean / median fps | p95 frame (first run) | Frames in 6 s (first run) | GLB transfer (localhost) |
|---|---|---|---|---|---|---|
| OLD (63339b1) | Phone 390×844 DPR2 | 0.98 / 2.17 / 0.59 | 1.25 / 0.98 | 1,751.8 ms | 6 | 1,975 ms cold; 370–1,649 ms warm |
| NEW (per-node) | Phone 390×844 DPR2 | 2.10 / 1.55 / 2.15 | 1.93 / 2.10 | 1,208.6 ms | 15 | 353 ms; 353–401 ms warm |
| OLD (63339b1) | Desktop 1280×800 | 1.04 | — (n=1) | 2,324.1 ms | 8 | 382 ms (warm) |
| NEW (per-node) | Desktop 1280×800 | 0.88 | — (n=1) | 3,091.8 ms | 6 | 385 ms (warm) |

GLB sizes are near-identical (15.9 vs 16.3 MB), so localhost transfer time is
warmup/cache noise, not a variant signal: first-ever request in a session
~1.6–2.0 s, later requests ~0.35–0.40 s for both packs. First phone run's
`PerformanceResourceTiming` for OLD: duration 2,521 ms, 15,886,516 B
transferred. No console errors in any run.

Verdict: **no measurable regression from the per-node pack; directionally
NEW ≥ OLD on phone, unproven on desktop.** Phone means/medians favour NEW
(1.93/2.10 vs 1.25/0.98 fps) over 3 alternating trials each, but the trial
ranges overlap (OLD best trial 2.17 fps beats NEW worst 1.55) and each
6 s sample holds only 5–17 frames, so p95 is within noise of the max frame.
The single desktop pair (OLD 1.04 vs NEW 0.88 fps, 8 vs 6 frames) is far too
small to read either way. Honest read: per-node culling does not hurt under
SwiftShader and may help on the phone viewport; this harness cannot size
the gain. Screenshots (phone + desktop, both variants): same Blender map in
all four — graded road with yellow dashes, beige storefront right, dark
gabled building left, trees — and the player centred on the road at spawn,
identical framing in OLD and NEW (red cap/head and blue torso visible; lower
body/board not discernible in either, pre-existing spawn framing, not a
variant difference).

Caveat: SwiftShader is software rendering — absolute fps (0.6–2.2) massively
understates a real phone GPU and must never be quoted as phone performance.
The OLD-vs-NEW delta under identical software rendering is the meaningful
signal, and here it is small relative to run-to-run variance. A real-phone
or hardware-GPU uncapped run is still needed to size the culling benefit.

## Submitted triangles (renderer.info, spawn view, phone viewport)

Frame times under SwiftShader are raster-bound, so the decisive uncapped
metric is what the renderer actually submits. Measured via the `window.__rsw`
probe hook after Play, forcing renders at spawn facing forward (rot 0) and
rotated 180° (rot π). OLD = merged pack (63339b1), NEW = per-node pack
(8de926f, gltfpack -kn -km):

| variant | facing | draw calls | triangles |
|---|---|---|---|
| OLD merged | forward | 784 | 1,722,152 |
| OLD merged | +180° | 32 | 1,303,152 |
| NEW per-node | forward | 139 | 612,746 |
| NEW per-node | +180° | 25 | 605,712 |

Forward view: −64% triangles, −82% draw calls. The ~606k floor in both
directions is always-visible spans: the single terrain mesh (~345k tris,
bounding sphere covers the map) plus Tier1/Tier2 merged batch meshes.
Further cuts would need spatial chunking of those batch meshes; at
~0.6M tris / ~140 calls the phone GPU load at spawn is modest. Real-phone
fps is now readable in-game (HUD speed line shows mph · fps).

## Runtime collision + ground proof (headless drive test)

SwiftShader Chromium, local serve, probe hook `window.__rsw` (player, town,
pushOut, ground). Target: Blender-only rect bbox x 345.7–364.9, y −2095.3…−2081.9
(139 m², no OSM footprint); 3,248 collision polys loaded.

- Ground contact: player teleported to TL688 road point (684.3, −834.5);
  `player.z` settles at 1.0887 m = baked grid value (DEM there differs).
- Eject: player teleported into the rect centroid is pushed outside the
  polygon within ~1 s wall; landing point is inside no Blender rect.
- Drive-through: car placed 4 m west of the rect at v=12 m/s heading east,
  throttle held 45 s wall: first sample x=343.5, v=0.1 (impact killed
  velocity); pinned at x≈343.6 for the whole hold — never entered the
  polygon, never passed through. No page errors.

## Spatial chunking trial (measured, rejected)

31 map-spanning meshes (terrain, merged tree species, Tier batches) split
into 3×3 tiles by triangle centroid (tools/chunk_glb.py + prune_glb.py),
repacked identically (16.4 MB, tris unchanged 1,755,066). Submitted
tris/calls re-measured with a pinned deterministic camera at spawn
(2279.6, −3041.1), forward = looking north up the map, back = 180°:

| pack | view | calls | tris |
|---|---|---|---|
| per-node (8de926f) | forward | 137 | 614,154 |
| per-node (8de926f) | back | 24 | 605,710 |
| chunked 3×3 | forward | 1,058 | 1,347,872 |
| chunked 3×3 | back | 46 | 361,432 |

Verdict: at spawn the forward frustum widens with distance and intersects
nearly every tile, so chunking raises forward tris +119% and calls ×7.7;
it only wins looking backward (−40% tris). The per-node pack already
culls instanced templates (the 614k forward floor is the single terrain
mesh + merged species meshes). Chunked GLB rejected; per-node pack
restored. Earlier non-deterministic spawn measurements (camera settle
state varied run to run) are superseded by this pinned-camera table.

## Submitted tris at more spots

Same pinned-camera probe as above (`probe_tris.py` method: teleport,
settle to ground, `camera.position.set(px, pz+3, -py+10)`,
`lookAt(px, pz+2, -py)` forward / `-py+20` back, read
`renderer.info.render`), phone 390×844 DPR2 SwiftShader, current
per-node GLB. Downtown re-measured first as sanity:

| spot (scene x, y) | fwd calls / tris | back calls / tris |
|---|---|---|
| TL688 (684.3, −834.5) | 127 / 1,294,928 | 2,166 / 2,312,128 |
| US72W (−310.6, −1678.7) | 603 / 1,559,653 | 56 / 1,261,352 |
| Jimmy×McLean (1039.0, −3290.0) | 1,281 / 1,951,365 | 85 / 1,258,206 |
| Downtown spawn (2279.6, −3041.1) | 954 / 1,744,634 | 49 / 1,257,152 |

Heaviest is looking toward the downtown corridor (TL688 back 2.31M tris /
2,166 calls, Jimmy×McLean fwd 1.95M / 1,281); everywhere else the floor is
~1.26M tris in <90 calls, so submission is terrain/merged-span bound at
baseline with town density added on top toward centre. Sanity note:
downtown fwd is now 954 / 1,744,634 vs 137 / 614,154 in the chunked-trial
table above — re-running the original `probe_tris.py` unchanged on the
8de926f GLB today gives 962 / 1,744,814, so the submission baseline has
shifted since that table (game/pack changed); the probe itself reproduces
exactly across runs and contexts.

## Correction: early per-node numbers measured the wrong town

The first pinned-camera sweep (137 calls / 614k tris "per-node") and the
spawn sanity expectation built on it were measured ~3 s after Play click �
before the meshopt GLB finished decoding, i.e. on the procedural fallback
town. Superseded by descendant-stability measurements (map actually in
scene, 9,474 descendants): per-node spawn fwd = 954 calls / 1,744,634 tris.
Correct A/B (pinned camera, map loaded): chunked spawn fwd 1,058 /
1,347,872 (-23% tris), TL688 fwd per-node 127 / 1,294,928 vs chunked
163 / 407,687 (-69%), backs -71%/-35% tris. Chunking verdict reversed:
ship chunked tiles. Downtown-props rebuild packed chunked (606 meshes,
16.7 MB, 1,798,282 tris).

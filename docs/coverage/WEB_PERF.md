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

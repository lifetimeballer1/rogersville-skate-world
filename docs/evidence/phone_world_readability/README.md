# Wave E — phone world readability pass

Branch `wave-e-phone-world-readability`, cut from `feat/rogersville-skate-world`
at `53675c5d` (Waves A–D merged: #395, #397, #400, #399, #402). Phone path only:
no new assets, no Blender, no new textures, no changes to the Wave B boot probe,
Wave C boot diet or Wave D touch HUD.

## What changed

- **`web/game.js`**
  - `PHONE_FOG_NEAR_MAX = 52`, `PHONE_FOG_FAR_MAX = 330`: on `PHONE_SUSTAINED`
    the fog is clamped into a 52–330 m band in both `tickAtmosphere` (after
    `composeGrade`) and `applyTimeOfDay`. The procedural town ends at the
    240 m Layout A view radius with ground tiles to 340 m, so the desktop fog
    far (700–3200 m) exposed the world edge; the 320 m readability floor stays
    the hard minimum.
  - Night lift on `PHONE_SUSTAINED` (`nightK = clamp((progress - 0.72) / 0.28)`):
    fog blended 28% toward `#3a4e62`, exposure and hemisphere +8%, vignette
    ×0.74, post lift +0.010 (capped at 0.08) so the raid night reads.
  - Road material lift (`hookRoadSurfaceLift(roadMat, 1.05, 0.72, 0.30)`): the
    asphalt/concrete map is used as a luminance wash (`vColor * (0.72 + 0.30 *
    clamp(mapLum * 2.2, 0, 1))`) plus an emissive ambient lift driven by the
    shared `uRoadNight` uniform (`rswSetRoadNight`, moved above `roadMat`),
    matching the desktop road-paint shader instead of multiplying the vertex
    palette by the ~0.43-linear map and crushing the road to near-black.
  - Road palette brightened to the sheet base colours (`asphaltCol #6d635b`,
    `asphaltWideCol #5d544e`, `gravelCol #c8b8a2`, `dirtCol #9a8a6c`,
    `edgeCol #efe8d8`, `dashYellow #e2b64a`, `sidewalkCol #d8cfc0`,
    `curbCol #cfc6b6`); `WEAR_COL` lightened (`dark #3a342e`, `cream #c4b79a`,
    `rustA #9a6a48`, `rustB #7a5238`, `dirtRust #8a6044`); road segment shade
    `vary` amplitude softened 0.014 → 0.007 in `ribbon` and `wearRibbon` to
    stop horizontal banding on the long downtown strip.
  - `fullDetail = minSpawnDist < 1600 || minDowntownDist < 260` (new
    `DOWNTOWN_BOOT = [2279, -3050]`, also reused by the layout gate): the
    downtown strip now gets edge lines, double-yellow, wear bands and
    crosswalks.
  - `GROUND_TILE_VIEW_M = PHONE_SUSTAINED ? 340 : 780` so the ground reaches
    the 330 m fog far.
  - `applyLoadedNatureModels` skips `overgrowth.applyNatureModels` on
    `PHONE_SUSTAINED`: the overgrowth nature GLB swap costs ~1.8M tris at the
    320 m collect radius (matureA 453k, matureB 399k, brush 863k, log 100k) and
    pushed the downtown frame to 2.4M tris. Phones keep the procedural 64-tri
    canopies; desktop keeps the GLB swap. `world_dressing` nature swap is kept.
- **`web/overgrowth.js`**
  - `DOWNTOWN_CORE = { x: 2279, y: -3050, r: 230, fade: 90 }` + `downtownThin`:
    inside the downtown core the roadside canopy is thinned (mature ×(1 − 0.62·thin),
    sapling ×(1 − 0.45·thin), brush ×(1 − 0.4·thin); mature boost = 0 when
    `thin > 0.5 && (rg < 3.4 || bg < 6)`) so the Layout A storefronts,
    self-storage and apartment blocks stay in view. The `rng()` draw still runs
    so the tile stream is unchanged.
  - Procedural palette muted to sage/moss (mature greens, sapling, brush, vine,
    moss, roof, grass, log, snag) so the canopy reads as the sheet's sage family
    instead of saturated green.
- **`web/world_dressing.js`**: `TREE_PALETTE` lifted (`light #9aab74`,
  `mid #6c8458`, `dark #4e6446`, `underside #3c4e3e`); grass clump emissive
  lifts reduced (`tallMat` 0.30 → 0.16, `dryMat` 0.85 → 0.32) so clumps keep
  their sage/straw hue instead of reading pale mint-white on the phone
  composite. `GRASS_PALETTE` hexes are unchanged (pinned by tests).
- **`web/surface_textures.js`**: `paintGrass` repainted to muted sage/olive
  (`#6f7a5a` base, blades `#5e6a4c` / `#7c8660` / `#8f9068`).
- **`web/layout_visual_consumer.js`**: `SHELL_HEIGHT_M` map (apartment-block
  7.9, commercial-storefront 6.0, deli-mile 5.1, self-storage 3.7,
  country-church 17.3, metal-barn 7.0, garage-shed 4.0, lakeside-cabin 4.9,
  ranch-house 4.6, orchard-coop-stand 4.1, mobile-home 3.8); shell colour
  `0x8a8174` → `0xa89b86`; LOD shells use the per-model height
  `(SHELL_HEIGHT_M[p.modelId] || 4.2) * entry.scale` seated at
  `seatY + sh * 0.5`, so distant storefronts, apartment blocks and the church
  steeple read through the fog instead of dark 4.2 m boxes.

## Evidence

Headless Microsoft Edge on this Windows device, 390×844 CSS pixels, DPR 3,
iPhone Safari 17 UA (`--headless=new`, `--ignore-gpu-blocklist`,
`--enable-unsafe-swiftshader`), URL `?qa=1&perf=1&phonepost=1` (Q1 composite
forced on). **Not a real iPhone**; all frame times are desktop Chromium on this
device's GPU/SwiftShader.

Probe: `headless-edge-probe-wave-e.mjs` → `before_probe.json`,
`after_probe.json`. Budget checks: calls ≤ 320, tris ≤ 650k at all four views.

- **Before** (`before_probe.json`, 2026-12-22T21:58:15Z–22:07:04Z): 28 passed,
  3 failed — only the budget checks (downtown 234 calls / 2,395,716 tris;
  downtownNoon 237 / 2,397,658; raidNight 134 / 2,120,162).
- **After** (`after_probe.json`, 2026-12-22T22:21:11Z–22:29:50Z): **31 passed,
  0 failed**, 0 console errors, 0 page errors, 0 log errors, 0 HTTP errors, no
  frame/visual errors. All four views within budget; Q1 composite intact
  (`scene-hdr,composite-phone`, compositeCalls 1); governor clean (step 0,
  shadowOff true, pixelRatio 1.25, atmosphereShed/postShed false, locked30
  false); visualQuality 1, phonePost true.

### Before / after stats

| View | Metric | Before | After |
|---|---|---|---|
| Spawn 1295 (Dawn) | calls / tris | 262 / 390,460 | 261 / 390,558 |
| | fog near / far | 218.6 / 950 | 52 / 330 |
| | overgrowth tris | 143,068 | 143,068 |
| | fps p50 / p95 | 29.9 / 4.3 | 30 / 15 |
| Downtown strip (Dawn) | calls / tris | 234 / 2,395,716 | 235 / 589,704 (−75%) |
| | fog near / far | 215.9 / 950 | 52 / 330 |
| | overgrowth tris | 1,969,870 | 149,808 |
| | fps p50 / p95 | 29.9 / 29.8 | 30 / 15 |
| Downtown strip (Noon) | calls / tris | 237 / 2,397,658 | 238 / 591,646 (−75%) |
| | fog near / far | 105.6 / 705.2 | 52 / 330 |
| | overgrowth tris | 1,969,870 | 149,808 |
| | fps p50 / p95 | 30 / 29.8 | 29.9 / 15 |
| Raid night at 1205 | calls / tris | 134 / 2,120,162 | 132 / 301,214 (−86%) |
| | fog near / far | 66.8 / 565.3 | 52 / 330 |
| | fog colour | #57626e | #525e6c |
| | grade exposure / vignette | 0.961 / 0.268 | 1.012 / 0.223 |
| | overgrowth tris | 1,965,982 | 145,920 |
| | raid cards total / maxAlpha | 6 / 0.45 | 6 / 0.45 |
| | fps p50 / p95 | 0.3 / 0.3 (3133 ms) | 0.3 / 0.3 (3067 ms) |

The raid-night headless fps stays ~0.3 fps p50 on SwiftShader both before and
after (the scene is dominated by the base-house/night lighting and HUD on the
software rasteriser, not by tris; `diag.frame_ms` p50 is 33.3 ms with p95
700 ms / max 2633 ms). It is not a regression and is not a phone number.

### Screenshots (390×844 CSS, DPR 3 → 1170×2532 PNG, HUD on)

| File | View | What it shows |
|---|---|---|
| `spawn_1295_before_390x844_dpr3.png` | Spawn 1295, Day 1 Dawn | Dark road, saturated green canopy, fog far 950 (world edge visible) |
| `spawn_1295_after_390x844_dpr3.png` | Same spawn | Pale warm-grey road with dashes and edge lines, sage grass clumps, fog 52–330 |
| `downtown_before_390x844_dpr3.png` | Downtown strip, Day 1 Dawn | Dark unmarked road, forest-tunnel canopy, 2.4M tris |
| `downtown_after_390x844_dpr3.png` | Same downtown view | Pale grey road with double-yellow centre, white edge lines, wear bands, crosswalk, sidewalks, thinned sage trees, distant building masses/shells at the vanishing point and right edge, warm fog hiding the world edge |
| `downtown_noon_before_390x844_dpr3.png` | Downtown strip, Day 1 Noon | Same dark road/canopy at noon |
| `downtown_noon_after_390x844_dpr3.png` | Same noon view | Same readable road/canopy with noon grade |
| `raid_night_before_390x844_dpr3.png` | Raid night at 1205, Day 4 Night | Base house porch, player, fence, road; raid cards at the gate |
| `raid_night_after_390x844_dpr3.png` | Same raid night view | Slightly brighter/warmer night (exposure 1.012, vignette 0.223, fog #525e6c); base house porch, player, fence and road read; raid cards mostly at the player's feet/under the porch so subtle |

## Remaining fidelity distance vs the desktop Blender map

- **Phones never load the Blender hero map** (`blenderMapSkippedPhone: true`):
  the phone world is the procedural town + 8 Layout A building templates +
  scattered props + dressing + LOD shells. The desktop map's bespoke storefront
  geometry, signs, road-paint terrain shader and hero landmarks are not on the
  phone path.
- **No shadows** on the sustained phone profile (`shadowOff: true`), no MSAA
  (pixel cap 1.25), and the S8 composite is a single HDR target + one composite
  pass (no bloom, no depth ink on overgrowth canopies).
- **Overgrowth canopies are procedural** (64-tri lobes) on phone; the desktop
  GLB nature swap (matureA/B, brush, log) is skipped for the 650k tri budget.
- **Raid cards are subtle at the 1205 view** because the gate pool and wedge
  sit under the porch from that camera; the card count/alpha is unchanged
  (6 cards, maxAlpha 0.45).
- **Headless SwiftShader is not a real iPhone**: frame times here do not
  establish iPhone 14 Safari performance; the owner's device run is still the
  gating measurement.

## Reproduce

```powershell
node docs/evidence/phone_world_readability/headless-edge-probe-wave-e.mjs . docs/evidence/phone_world_readability/after_probe.json docs/evidence/phone_world_readability after
```

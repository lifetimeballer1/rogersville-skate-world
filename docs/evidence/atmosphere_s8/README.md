# Atmosphere S8 — Cheap phone screen pass

Branch `feat/atmosphere-s8-screenpass`, cut from S7 head `095c8cfe`.
Skills used: `performance-optimization` (fill-rate budget: one HDR target, one
composite, no MSAA/depth/bloom/blur on the phone tier) and
`gamedev-craft-visual-readability` (ink, value bands, horizon rule, HUD/road
contrast).

## What changed

- `web/visual_post.js`: new `PHONE_COMPOSITE_FRAG` shader and Q1 path.
  - Q1 (phone path; desktop Q1 uses it too): scene -> **one** HDR target
    (`samples: 0`, no depth texture) -> **one** composite quad. No depth
    prepass, no bright/blur passes, no bloom, no MSAA, no grain, no wobble.
  - Inside the one composite: exposure, white balance, ACES, §2.3 grade,
    shadow lift, luma-only ink edge with the existing Q1 ink math
    (`rel = abs(lN*0.25-lC)/(0.22+lC)`, `smoothstep(0.14, 0.55, rel)`),
    4 soft value bands (softness 0.75; strength 0.55; ratio clamped
    0.8..1.3) masked off the player with a screen-space mask, screen-fixed
    paper tooth (no time term), soft vignette (uniform clamped to
    `PHONE_PASS.vignetteMax = 0.36`), dither. The composite has **no** time
    uniform at all.
  - Far horizon: ink is multiplied by `nearFade = smoothstep(0.04, 0.16,
    fogRel)` where `fogRel = |scene - uFogColor| / (luma(scene) + luma(fog))`.
    Sky and fog-washed far ridge get no ink; near poles, roofs, boards and
    the skater keep it. `uFogColor` is the live `scene.fog.color`.
  - Q2 chain unchanged (4x MSAA, depth prepass, bright, blur H, blur V,
    composite); fixed a missing `quadMesh.material = blurMaterial` on the
    vertical blur.
  - `debug()` adds `phonePost`, `passes`, `bloomActive`, `bandCount`,
    `bandSoftness`, `vignetteMax`. New `setPlayerScreen(x, y, z)`.
- `web/visual_grade.js`: new `PHONE_PASS` (ink tint, paper tint, 4 bands,
  softness 0.75, strength 0.55, vignette max 0.36). Grade math unchanged.
- `web/game.js`:
  - Governor: `postShed` is rung 2, right after `atmosphereShed` (rung 1).
    When `postShed` is set, `visualQualityLevel()` returns 0 (direct render,
    targets freed) before pixel-ratio steps, radius and shadows, which stay.
    `resetGovernor()` clears it; governor debug prints both rungs.
  - `const PHONE_POST_BOOT = false`: phones stay Q0 (true off path) because
    the iPhone frame-time check has not run. The gate is in
    `visualQualityLevel()`; flip it only with numbers from the iPhone test
    device. Phone Q0 is reached after the governor has shed twice
    (atmosphere, then post).
  - Frame loop: one call `filmicPost.setPlayerScreen(player.x, player.y,
    player.z)` before the fog colour sync, for the player mask.
- `tests/js/vfx_screen_pass_test.mjs`: old checks unchanged, S8 source guards
  added (file now 89 checks).

## Evidence (390x844, SwiftShader headless Chromium, iPhone UA, HUD on)

Route: spawn teleport (26.1, -629.6), heading 90, variant `clearDawn`,
weather clear, Q1 forced with `__rsw.visual.filmic().setQuality(1)` (coarse
pointer boot is Q0). `s8_report.json` has the full probe.

| File | What it shows |
|---|---|
| `s8_phone_q1_on_390x844.png` | Phone Q1 composite, HUD on: ink-and-paper grade, value bands on road/trees/sky, paper tooth, crisp road and lane paint, HUD text crisp (DOM above canvas) |
| `s8_phone_q0_off_390x844.png` | Same frame with post off (Q0 direct render), for comparison |
| `s8_phone_q1_on_390x844_gray.png` | Clean grayscale copy of the post-on frame |
| `s8_clearDawn_on_vs_off_diff_x4.png` | Abs diff on vs off, gain x4: dark ink contours on skater, trees, roof and poles; band/paper shifts on sky and road; HUD rectangles black (unchanged by the composite) |
| `crop_skater_on_3x.png` / `_off_3x.png` / `_gray_3x.png` | Skater: dark ink contour on the post frame (none on the off frame); skater body stays out of the value bands |
| `crop_leftnear_on_3x.png` / `_off_3x.png` | Near left: tree trunks, poles and roofline get dark ink contours; road shows soft value bands |
| `crop_roof_boards_on_3x.png` | Roofs, storefront boards and street poles; far end of the road is fog-washed with no ink |
| `crop_sky_paper_on_4x.png` / `_off_4x.png` | Flat sky: paper tooth and soft value bands on the post frame; smooth on the off frame |
| `s8_phone_q1_dpr3_390x844.png` | Same frame at CSS 390x844 with dpr 3 |
| `s8_phone_q1_moonlit_on_390x844.png` (+ `_gray`, `_off`) | Second view: S7 Moonlit Night road pose (2200,-2436), HUD on |
| `base_q2_s7_moonlit.png` | S7 head (`095c8cfe`) desktop Q2 chain at the same Moonlit pose, parity reference for the Q1 grade |

Probe (`s8_report.json`, final build):
- Q1 on: `phonePost: true`, `passes: ["scene-hdr","composite-phone"]`,
  `msaa: 0`, `hdr: true`, `half-float`, `bloomActive: false`,
  `depthActive: false`, `bandCount: 4`, `bandSoftness: 0.75`,
  `vignetteMax: 0.36`, `grainActive: 0`, `fbFallback: null`, no console or
  page errors, `visualError: null`.
- Draw calls for one `post.render()`: **Q1 on = 189** (188 scene + 1 composite
  quad), **Q0 off = 188** (scene only). The composite adds **+1 draw call**.
  Tris 254,408 vs 254,406.
- dpr 3 check (deviceScaleFactor 3, viewport 390x844): `pixelRatio: 1`,
  `dpr: 3`, canvas 390x844, composite target 390x844
  (`s8_phone_q1_dpr3_390x844.png`). Earlier run at pixel ratio 1.25 gave
  487x1055. The composite never runs at 3x (1170x2532).
- HUD: DOM elements (top resource bar, quest card, clock, buttons, vitals)
  render normally over the canvas in the screenshots; the on/off diff shows
  their rectangles unchanged, because the composite runs under the DOM HUD.

## Frame time (raw)

Tool: same `frameTime(20)` rAF loop and same route/variant as S3 (`shoot_s3`),
extracted to `ft_s8.mjs`, run on the S7 head (port 8090, checked out at
`095c8cfe`) and on this branch (port 8080), 2 runs of 20 frames per quality
level, iPhone UA context 390x844, dpr 1, pixel ratio 1. These are
**SwiftShader (CPU rasteriser in a shared cloud VM), not an Intel laptop and
not a phone**.

S7 head `095c8cfe` (`ft_s7head_run1.json`, `ft_s7head_run2.json`):

| Post tier | Run 1 median / p95 (ms) | Run 2 median / p95 (ms) | Chains |
|---|---|---|---|
| Q0 | 449.6 / 570.7, 441.3 / 513.1 | 444.2 / 529.1, 425.1 / 481.8 | direct |
| Q1 (old) | 620.1 / 840.1, 542.4 / 645.2 | 603.9 / 756.7, 596.9 / 669.8 | 2x MSAA, scene + bright + blur H + blur V + composite |
| Q2 | 691.9 / 996.2, 620.9 / 856.9 | 658.7 / 1611.1, 879.4 / 1033.2 | 4x MSAA, depth prepass, bloom, composite |

S8 branch (`ft_s8_run1.json`, `ft_s8_run2.json`):

| Post tier | Run 1 median / p95 (ms) | Run 2 median / p95 (ms) | Chains |
|---|---|---|---|
| Q0 | 520.5 / 676.1, 539.8 / 785.3 | 464.4 / 584.9, 472.3 / 682.2 | direct (unchanged code) |
| Q1 (phone) | 394.8 / 627.5, 389.1 / 1128.5 | 321.6 / 362.9, 324.6 / 359.0 | **one HDR target, one composite** (no MSAA) |
| Q2 | 1050.4 / 1923.4, 870.8 / 1569.3 | 625.6 / 676.8, 701.8 / 1282.9 | unchanged Q2 chain |

Reading of the numbers:
- Q1 (the phone path) is cheaper than the old Q1 on every run: median
  322-395 ms vs 542-620 ms (about -35% to -45% on this runner).
- Q0 and Q2 code paths are unchanged, yet their medians move by 15-35%
  between runs (Q0 425-540 ms, Q2 621-1050 ms). The runner is noisy, so a
  "median within 10% of today" statement on this machine is not reliable.
- p95 is far above 33 ms everywhere on SwiftShader (300-1900 ms). The 30 fps
  p95 bar is for the weak Intel laptop, which this workspace does not have.

**Thermal note:** no 10-minute phone test was run. There is no phone here;
all captures and frame times are headless Chromium on SwiftShader.

## Not checked

- Weak Intel laptop frame time and the 10% median / p95 <= 33 ms bar.
- Real iPhone (Safari/iOS) behaviour and thermal throttling; phones stay Q0
  (`PHONE_POST_BOOT = false`) until that check runs.
- Real-device colour (band strength 0.55, ink on pale near boards in fog)
  was tuned on SwiftShader captures only.
- Governor rung order is proven by source guards, not by an fps-drop run in
  the browser.

## Tests

`vfx_screen_pass_test` 89, `vfx_fog_sky_test` 43, `noir_toggle_test` 98,
`visual_grade_test` 55, `raid_light_cards_test` 95, `night_ramp_test` 68,
`base_house_raid_test` pass, `atmosphere_mist_test` 1308,
`atmosphere_variants_test` 15499, `day_cycle_test` 104,
`mobile_crash_budget_test` 50, `world_dressing_test` 207,
`vfx_comic_sprites_test` 161, `atmosphere_clouds_test` 29524,
`ambient_air_test` 4251.

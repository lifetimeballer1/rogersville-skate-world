# Atmosphere S4 — overgrown grass, wildflowers, ragged road edge (evidence)

Branch `feat/atmosphere-s4-grass` off `feat/atmosphere-s3-fog` at `ce367962`.
Not merged. Files touched: `web/world_dressing.js`, `web/overgrowth.js`,
`web/game.js` (road paint only), the three grass/overgrowth tests and this
folder. Cloud, mist and variant work untouched.

## Plan (written before code)

1. `web/world_dressing.js` — sage/moss palette, taller shoulder clumps, a
   wildflower clump inside the tall mesh, dense shoulder pass.
2. `web/overgrowth.js` — crack grass and edge moss on the shoulder band only
   (>= 0.6 m outside the painted white line, never in the lane).
3. `web/game.js` — vertex-colour wear band on the asphalt edge and rust-brown
   shoulder tint on the gravel/apron ribbons (same Paint mesh, no draw call).
4. Rust streaks: no existing rust decal mesh exists in the road/shoulder layer
   (`entrance.js` rust is fixed to the barricade car, `landmarks.js` rust is
   the relay box), so no new atlas and no new decals were added.
5. Prove with the three required tests plus the dressing suites, and a Q0 phone
   start-view shot before and after.

## What changed

- **Palette**: tall base `#465A4A`, mid `#5F6F5A`, tip `#8A9A7B`, dry tip
  `#A09468`. Each blade is 3 tris (deep-sage base quad, moss mid, light-sage
  tip); every 3rd tall blade and every 2nd dry blade takes the dry straw tip.
  No saturated green. Dry stays umber/sand.
- **Clump shape**: tall clump = 3 clusters x 4 fuller blades (0.074 m wide,
  max 0.62 m) = 36 tris + 6 blossom diamonds = 12 tris = **48 tris**, the same
  count the clump had before, so the worst-case phone census is unchanged
  (80,766 <= 80,780). Dry clump = 9 blades x 3 tris = 27 tris (was 36).
- **Scale**: 1.15-1.45 within 3 m of the road edge (the shoulder band), 1.0
  elsewhere, for every clump kind. 0.62 m x 1.45 = 0.899 m: the 0.9 m shoulder
  height cap holds.
- **Shoulder pass** in `generateGrassCell`: slots are shared along the in-cell
  road length (up to 34 of 45 per 48 m cell, both sides), so tall sage clumps
  stand on the gravel shoulder band (gap 0.45-1.75 m beyond the asphalt edge
  = 0.6-1.9 m outside the painted white line). A new `grass-shoulder` guard
  allows that band and still rejects the lane; plain `grass` keeps its old
  1.9 m pad and the strip roads keep 2.95 m (US-72 min gap 2.96 m).
- **Wildflowers**: a third clump kind inside the tall InstancedMesh: 6 cream
  diamonds (`#F6F1E2` / `#EFE6CF`, 12-20 cm at shoulder scale), flagged per
  vertex with `aDot` and per instance with an `aFlower` InstancedBufferAttribute.
  The tall material collapses the blossoms to zero on plain instances
  (`aDot > 0.5 && aFlower < 0.5`) and shades them cream in the fragment stage.
  No second mesh, no texture, no extra draw call. 343 of 2068 sampled tall
  clumps are flowers (16.6%); 55 of the 360 live Q0 clumps are flowers (15.3%),
  on shoulders and fence/lot lines in 9 m drifts. Tall cap stays 360/600/900
  with flowers inside it; dry stays 100/180/280.
- **Ragged edge** (`web/overgrowth.js`): crack grass and edge moss are only
  placed on the shoulder band (off = width/2 + 0.39 .. +1.64 m for grass,
  +0.39 .. +1.34 m for moss), re-checked against every road with
  `roadEdgeGap >= 0.39` so a corner never drops them near the next segment.
  Nothing is placed inside the lane; the 1.7 m centreline floor stays.
- **Wear strip** (`web/game.js`): `wearRibbon` builds the apron, gravel
  shoulder and asphalt ribbons as across-columns with per-vertex colours
  (`Paint.quadVC`): a 0.55 m dark/cream wear band along both asphalt edges, a
  0.55 m rust-brown outer tint on the gravel and a 0.8 m rust-brown outer ring
  on the apron. Same road Paint mesh, same 195 road chunks, no new draw call,
  no new material or texture. Road ribbon geometry, lane width and the yellow
  line are unchanged.

## Decision log

| Question | Decision |
|---|---|
| How to add a wildflower kind inside "the same instanced mesh" without new tris | blossoms live in the tall geometry (12 tris) and the blade count goes 12 x 4 -> 12 x 3 tris, so 48 tris stay 48; `aFlower` collapses blossoms per instance |
| Flower share | probability 0.05 + 0.34 x 9 m drift noise on the shoulder pass, 0.25 + 1.0 x drift on the general pass -> 15-17% sampled, 55 of 360 live at Q0 (15.3%) |
| Shoulder grass distance | first tried gap 2.0-3.25 m (behind the gravel); it read as a distant line, so moved to the gravel shoulder 0.45-1.75 m with a dedicated `grass-shoulder` guard |
| Height cap | lowered tall and dry blade heights to 0.62 m so the 1.45 scale tops out at 0.899 m |
| Grass brightness | tall emissive factor 0.85 -> 0.30 so sage stays olive under the dawn grade; measured brightest blade pixels (125,128,92) / (108,118,74) = sage, not cyan |
| Per-cell clump cap | 28 tall + 11 dry -> 34 tall + 11 dry so a road cell can hold 34 shoulder clumps; the 360/600/900 and 100/180/280 caps are unchanged |
| Rust streaks | no existing rust material on roads/shoulders, so nothing reused and nothing added |

## Phone Q0 stats (390x844, start view, counted render in the live boot)

Same script `shoot_s4.mjs`, Q0 phone context, one counted render
(`renderer.info.autoReset=false; reset(); render(); read()`).

| Probe | Before (`ce367962`) | After (this branch) |
|---|---|---|
| Renderer draw calls (counted) | 192 | 188 |
| Renderer tris (counted, incl. shadow) | 248,768 | 253,058 |
| Overgrowth tris (census 80,766) | 80,646 | 80,646 |
| Overgrowth draw calls | 11 | 11 |
| World dressing draw calls | 38 | 38 |
| World dressing grass live | tall 270, dry 100, flowers 0 | tall 360, dry 100, flowers 55 |
| Road paint tris (all built chunks) | 183,756 | 225,748 (+41,992 for the wear columns) |
| SwiftShader frame median (20 frames) | 417 ms | 393 ms |
| Console/page errors | 0 | 0 |

The 80,780 cap is the overgrowth census: 80,646 live / 80,766 worst-case caps
x geometry, unchanged. No new InstancedMesh, no new material, no new texture.
Draw calls are flat (the 4-call difference is animated sprites in the frame
count, not a layer change). Frame time is SwiftShader only, not a phone.

## Done bar check (390x844 start view)

- Tall sage grass above the road edge on the left shoulder from the near
  foreground to the trees; a fringe on the right shoulder too.
- White/cream wildflower clumps on both shoulders (left by the lamp post, two
  on the right shoulder).
- Soft ragged edge: grass and moss only on the gravel band, wear band on the
  asphalt edge, rust-brown shoulder; lane clear, white lines and yellow dashes
  readable, skater not hidden.

## Adversarial review (own 390 px shot)

- Still weak: the clumps are spiky tufts, not a continuous mass; the left
  fringe reads pale grey-sage under the dawn sun and still looks a little
  frosty next to the dark trees.
- The near-left is a junction (side road joins at spawn), so the first tall
  clumps start ~4 m ahead, not at the bottom-left corner.
- Flower drifts are clumps of 4-6 dots, not a field-wide drift; at 390 px a
  clump reads as a small white cluster.
- The rust-brown shoulder tint is subtle under the dawn grade; it reads more
  at noon (not captured at 390 px this turn).
- The wear band is a paint band; it has no cracks or holes (no texture).

## Files

| File | What it shows |
|---|---|
| `before_start_390x844.png` | Q0 phone start view on `ce367962` |
| `after_start_390x844.png` | Q0 phone start view on this branch |
| `before_shoulder_left_crop3x.png` | 3x crop of the left shoulder before |
| `shoulder_left_crop3x.png` | 3x crop of the left shoulder after (fringe, flower, wear band) |
| `shoulder_right_crop3x.png` | 3x crop of the right shoulder after (fringe, flower drift, rust tint) |
| `s4_before_q0_report.json`, `s4_after_q0_report.json` | full `__rsw` stats + frame times |

## Tests

`overgrowth_test` 3691, `world_dressing_test` 207, `vfx_grass_test` 74 pass;
`mobile_crash_budget` 50, `ambient_air` 4251, `atmosphere_clouds` 29524,
`atmosphere_variants` 15499, `atmosphere_mist` 1308, `vfx_fog_sky` 43,
`vfx_ground_tint` pass, `visual_grade` 55, `night_ramp` 68, `weather_teeth`
36132, `day_cycle` 104, `zone_scatter` pass, `vfx_integration` 28,
`road_infrastructure` 44, `road_travel_beats` pass, `procedural_roads` 30/30.

## Skills used

- `gamedev-craft-visual-readability`: three-band value structure per clump
  (deep sage base / moss mid / light sage tip), shoulder contrast at 390 px,
  flower dots sized to read at 10-20 m, lane and yellow line kept clear, own
  cropped review of the 390 px frame.
- `performance-optimization`: kept the flower kind inside the existing tall
  InstancedMesh with zero extra tris and zero extra draw calls, reused the
  road Paint mesh for the wear strip, no per-frame work added (grass still
  rebuilds only after > 25 m of travel, tiles cached and evicted).

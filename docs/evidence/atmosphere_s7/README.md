# Atmosphere S7 — Night raid lighting and Moonlit Night

Branch `feat/atmosphere-s7-nightraid` off `8f64d279` (S6 accepted).
Skills used: `gamedev-craft-visual-readability`, `performance-optimization`.

## 1. Plan

Plan source: `docs/design/ATMOSPHERE_VFX_PLAN.md`, section S7.

**Read first:** the player figure (brightest near shape), then the raiders as
hooded silhouettes with a cool cone toward the gate; the gate pool, window
gaps and low fog are found second. Every card alpha is 0.45 or less.

**Files**
- `web/raid_light_cards.js` (new, no THREE import): pure planner. `raidFlicker`
  (1.3 Hz, 4% peak), `planGate`, `planFlashlights`, `planWindowGaps`,
  `planRoadSmears`, `planMoonCard`, `composeRaidCards`, limits and colours.
- `web/visual_lighting.js`: ONE instanced mesh `rsw_raid_cards` draws every S7
  card (gate pool, cone, shadow wedge, 4 flashlight beams, 4 window gaps,
  2 road smears, Q0 crescent moon) with one 512->768x128 atlas (6 cells) and
  one premultiplied material (glow adds, dark wedge cuts). No real lights.
- `web/game.js`: adapter only. `tickRaidLights` reads gate/fence pieces
  (`base.listPieces`), raid actors (`listActors()`, logic untouched), boarded
  openings (`baseHouse.getOpenings()`), night factor and the moon. Road night
  colour is the same mesh's vertex colours (asphalt `#3A4448` only).
  `night_raid.js` has no THREE import and no behaviour change.
- `web/visual_atmosphere.js`: crescent canvas (one texture, alpha cut), moon
  quad NW +18 deg; Q1+ shows the quad + halo, Q0 draws the crescent as a card.
- `web/atmosphere_variants.js`: Moonlit Night `moonDir` NW, +18 deg.
- `web/atmosphere_mist.js`: Moonlit Night road-approach sheet inside the S3
  pool (3/4/5 cards, no second pool).

## 2. P1 fix pass (placement, road, draw calls, fog)

What changed against the first S7 commit:

1. **Placement.** Diagnosed in a live probe: the ground slopes about 0.5 m
   across the old pool footprint, so the flat pool quad was buried and only a
   thin sliver showed. Ground cards now carry the local slope (`sx`, `sy`)
   and the renderer lays them on the terrain plane. Pool moved inside the
   gate toward the house door (`gate.x - 1.0`), 7.0 x 5.8 m, lift 0.06 m.
   Cone rises from the pool centre (`gate.x - 0.6`) 4.4 m to the lamp head.
   Wedge is a 2.0 x 8.6 m shadow band on the fence line inside the gate.
   Window gaps were 0.7 m BELOW the glass (wrong y) and behind the solid
   barricade; they now sit in the glass rows (world y 1.96 / 2.56 m) at
   `wall + 0.40 m`, clear of the GLB barricade (board faces reach +0.35 m).
   Alphas raised inside the cap: pool 0.45, cone 0.38, beams 0.45, gaps
   0.45/0.40, wedge 0.42.
2. **Road.** The vertex-colour streaks made hard diagonal bands on the big
   road triangles. Removed: the road mesh now only gets the flat wet-asphalt
   night colour `#3A4448` (no streaks). The streaks are two soft road cards
   (atlas cell 4: ellipse that fades to zero at every edge) inside the same
   card batch: warm `#F5D9A0` @ 0.26 outside the gate, cool `#DCE6F2` @ 0.24
   ahead of the player (under the moon). No second pass, no extra draw.
3. **Draw calls.** Three fixes: `moonMat.forceSinglePass = true` (the
   double-sided transparent moon quad was drawn twice, 2 calls); the Q0
   crescent is now a card in the batch (cell 5, alpha 0.45, brightness in the
   colour = opacity/0.45, `moonOff` delta is now 0); at Q0 while the batch is
   on screen the faint cloud band (1 draw) is hidden (`setPhoneCloudBudget`)
   so the batch pays for itself.
4. **Moonlit fog.** Sage tint 0.40 -> 0.72, L2 alpha 0.14-0.22, lane alpha
   0.17-0.22, h up to 2.2 m, far 55 m. Still the S3 pool, 3 cards at Q0.

## 3. Measurements (390x844, Q0, phone UA, SwiftShader)

Scene (QA-driven, same in before and after): claimed
`turner-1205-white-house` site, gate at 156,-683 + 4 fence posts through
`base.load()`, both front windows boarded through `baseHouse().barricade()`
(tier 2), `forceRaidNight = true`, `nightRaid.start(4, {wave:4})`,
`overgrowth-century` hidden (canopy covers the house front), HTML UI hidden
for the frames, Sun shadow pass dropped on the Q0 night path
(`phoneShadowOff: true`).

**Cards in the raid frame (`s7p1_after_report.json`, linear colour x 255)**
| card | cell | colour | alpha | position (x, y, z) |
|---|---|---|---|---|
| gate pool | 0 | `#e9b15a` (warm `#F5D9A0`) | 0.450 | 155.0, 0.68, 683 |
| gate cone | 1 | `#e9b15a` | 0.384 | 155.4, 2.80, 683 |
| shadow wedge | 2 | `#000001` | 0.420 | 155.7, 0.65, 683 |
| flashlight beam x4 | 1 | `#b7cae2` (cool `#DCE6F2`) | 0.450 each | raider heads toward gate |
| window gap x4 | 3 | `#de9543` (warm) | 0.450 / 0.400 | x 153.4, y 2.56 / 1.96, z 685.2 / 680.8 |
| road smear warm | 4 | `#e9b15a` | 0.260 | 162.0, 0.57, 683 |
| road smear cool | 4 | `#b7cae2` | 0.240 | 152.5, 0.85, 683 |
| moon (Q0 card) | 5 | `#ffffff` (opacity/0.45) | 0.450 | moon world pos |

Counts: flood 3, beams 4, gaps 4, road 2, sky 1, total 14 in 1 draw call.
Max alpha 0.45. Flicker at capture 1.010 (range 0.96..1.04, 1.3 Hz).
Raiders at capture: 2.7 m (hunting), 9.7 m, 14.6 m, 24.3 m (walking).

**Draw calls at Q0, fixed pose (165,-695 facing the gate), same variant**
| run | 16 real frames | settled counted frame | tris |
|---|---|---|---|
| base `8f64d279` run 1 | 132 / 118 | 132 | 159,834 |
| base `8f64d279` run 2 | 136..140 | 140 | 166,139 |
| branch (same script) | 142 | 142 (cards off 141) | 167,471 |
| branch earlier repeats | 128 / 140 / 144 | 128 / 140 / 144 | 165,835..176,885 |

- Same-run cards off vs cards on: **141 vs 142 = +1 call**. That is the S7
  cost proof: the whole card batch (all 14 cards incl. the moon) is one call.
- `moonOff` delta on the branch: **0** (moon is in the batch at Q0).
- S7 net at Q0: batch +1, cloud band hidden -1, moon folded in (was +2).
- **Base vs branch:** base gave 132 and 140 in two runs of the identical
  script with no code change; the branch gave 128, 138, 140, 142, 144. The
  base itself moved 8 calls and 6,305 triangles between runs without any
  change. The branch's fixed-pose triangle count is 165,835..176,885, i.e.
  6,000..17,000 triangles MORE than base, while the S7 cards and moon are
  28 triangles. The extra calls are streamed world content, not S7. I could
  not get a clean "equal or lower" base-vs-branch total because of that
  streaming noise; the +1 batch is offset by the -1 cloud band, so S7 adds
  no net Q0 call.

**Moonlit Night (`after_moonlit_night_390x844.png`)**
- Fog hex `#374655` (variant row `0x283a4c`), quality 0, clear.
- Crescent visible high left (`moon: true`, `moonMesh: false` at Q0, the card
  draws it), moon NW +18 deg. `cloudBudgetDrop: true`.
- Low fog: 3 L2 cards from the S3 pool, card colour `#7a8a7f` (fog mixed 72%
  toward sage `#8A9B8B`), alphaMax 0.22, far 55 m, 2 lane cards on the road
  approach. It reads as a soft sage band across the road ahead.
- Road: no hard lines or diagonals; asphalt is flat night wet colour, the
  cool smear ahead is a faint soft patch, the warm smear is at the gate site
  (outside this frame).

**Before vs after (pixels)**
- `before_raid_night_390x844.png`: dark X-boarded windows, no pool, no gaps,
  no cones, no moon. `before_gate_crop_2x.png`: same, clean boards.
- `after_raid_night_390x844.png`: warm pool on the ground inside the gate
  with the fence posts cutting into it, pale warm cone from the gate up to
  the lamp head, both boarded windows glow warm, a raider at 2.7 m and a
  hooded raider silhouette with a pale cool cone at the gate.
- `after_gate_crop_2x.png` (DPR 2 clip of the same frame): pool, cone above
  the roof line, fence silhouettes, both window gaps.
- `after_raid_night_bw_390x844.png`: player brightest near figure, raider
  dark hooded shape, boards and posts keep their edges, no grey fog wall.
- `before_moonlit_night_390x844.png`: no crescent, dark road, no low fog.

## 4. Tests

| test | checks |
|---|---|
| `raid_light_cards_test.mjs` | 94 |
| `night_ramp_test.mjs` | 68 |
| `base_house_raid_test.mjs` (night_raid logic) | pass |
| `atmosphere_mist_test.mjs` | 1308 |
| `atmosphere_variants_test.mjs` | 15499 |
| `visual_grade_test.mjs` | 55 |
| `day_cycle_test.mjs` | 104 |
| `mobile_crash_budget_test.mjs` | 50 |
| `world_dressing_test.mjs` | 207 |
| `vfx_comic_sprites_test.mjs` | 161 |
| `atmosphere_clouds_test.mjs` | 29524 |

## 5. What I could not check / limits

- SwiftShader headless Chromium at 390x844, not a real phone, not in motion.
- The hero frame is taken from inside the yard facing the gate (chase camera
  needs ~20 frames to settle after a teleport). The nearest raider is 2.7 m;
  the 9.7 m raider reads as the hooded silhouette. A 12-16 m raider frame was
  not captured this pass.
- Warm/cool road smears are faint in both frames (alpha 0.26/0.24); the warm
  one sits at the gate site and is not in the Moonlit frame.
- The moon card uses brightness in the colour to stay at alpha 0.45; on a
  real sRGB phone check that the crescent is as bright as the old quad.
- Base-vs-branch draw-call totals are dominated by streamed world content
  (see table); only the on/off delta (+1) is stable.

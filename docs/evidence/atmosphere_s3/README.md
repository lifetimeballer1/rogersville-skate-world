# Atmosphere S3 — fog layers L1-L4, valley and ground mist (evidence)

Branch `feat/atmosphere-s3-fog` off `feat/atmosphere-s2-clouds` at `8b3bed8f`.
PR base `feat/atmosphere-s2-clouds`. Not merged.

## What was built

- **L1 valley haze** (in `web/visual_atmosphere.js`, no new mesh): the sky dome
  shader takes a new `uFogAmount` uniform (set from each variant's
  `fogAmount`) and the eye-level fog band plus the far-ridge wash both widen
  with it: band edge `0.16 + 0.20 * fogAmount` deg, far haze edge
  `0.34 + 0.46 * fogAmount` deg, wash strength `0.62 + 0.22 * fogAmount`.
  Clear Dawn (0.10) keeps a thin horizon strip; Misty Morning (0.60) and Storm
  (0.85) get a tall soft wash that swallows the far ridge.
- **L2 / L3 / L4** (new `web/atmosphere_mist.js`): one `InstancedMesh` of
  soft mist cards, one `ShaderMaterial`, one draw call. The card texture is a
  procedural 128x64 RGBA gradient (white, alpha 0 at the top, bottom and both
  side edges; peak in the lower-middle), put on a canvas texture in the
  browser and a `DataTexture` under node tests.
- **Alpha caps**: L2 and L3 <= 0.22, L4 <= 0.34. **Quality caps**:
  Q0 6 / Q1 12 / Q2 24 cards (hard cap 24 instances).
- **Placement** (deterministic PRNG, rebuilt only when the player moves > 25 m):
  cards sit on the game ground sampler (`groundHeight`), low over fields and
  the road corridor (near the road centreline, <= 140 m so they stay in the
  fields beside it), never closer than 8 m to the wake centre, never on the
  road lane within 8 m ahead (the 6 m rule with 2 m margin), never inside a
  building footprint (`buildingClearGrid` + `clearOfBuildings` at 1.6 m).
- **Billboards**: yaw only (`atan2(camX - x, camZ - z)`), never pitch or roll,
  so a rider never sees a card edge-on.
- **Near/far fade**: no card draws inside 3 m of the camera (alpha 0), alpha
  ramps 0 -> full over 3..8 m, then fades out toward the layer's far edge
  (L2 45-50 m, L4 90 m, L3 140 m).
- **Colour**: the card colour is the live scene fog colour lifted toward the
  recipe's mist tint (cream `#F2EAD8` 45 % for Misty Morning, lighter grey
  `#A8B2B8` 30 % for Storm, sage `#8A9B8B` 40 % for Night patches), so a sheet
  reads against the fogged ground behind it.
- **Close the far town**: runtime `scene.fog.far` cap for the L3/L4 variants
  (Misty Morning 220 m, Storm 250 m). The cap only lowers fog far; the variant
  table numbers stay as tested by `atmosphere_variants_test`.
- **Water mist**: `ambient_air.js` is unchanged; its creek/river/pond mist
  stays and is not duplicated (the mist module has no water geometry).
- **QA probe**: `__rsw.atmosphere.mist()` returns `{ variant, quality,
  layers, activeLayers, count, target, cap, max, alphaMax, quads, cards, far,
  fogFarCap, wake, color, texture, fogFar }`. `force({ variant, quality })`
  still works; `quality` is a new QA-only override of the mist tier for the
  headless captures (the governor keeps `__rsw.visualQuality` at 0 on this
  SwiftShader VM).

## Files

| File | What it shows |
|---|---|
| `clearDawn_390x844.png` | 01 Clear Dawn: L1 only, 0 mist cards, crisp near road, soft far hills |
| `mistyMorning_390x844.png` | 02 Misty Morning: L2 + L3, 24 cards, cream mist sheet across the road at ~8-20 m, far town gone (fog far 220 m) |
| `storm_390x844.png` | 04 Storm: L2 + L4, 24 cards, grey fog (fog far 250 m), mist veils across the road; the cloud wall is the S2 pool |
| `moonlitNight_390x844.png` | 06 Moonlit Night: L2 patches, 5 small low cards, sage tint |
| `q0_phone_mistyMorning_390x844.png` | Q0 phone: L2 + L3, 6 cards |
| `q0_phone_storm_390x844.png` | Q0 phone: L2 + L4, 6 cards |
| `ride_mistyMorning_q2_step00/06/12/18/24.png` | Ride 1205 (150,-685) -> 1295 (26,-630), Misty Morning Q2, 25 sampled positions |
| `ride_mistyMorning_q2_report.json` | Per-step card distance, alpha, drawn count, fog far |
| `s3_q2_report.json`, `s3_q0_report.json` | Per-variant `__rsw.atmosphere` probes, draw calls, frame times, error counts |
| `drawcalls/q0_probe_s2_8b3bed8f.json`, `q0_probe_s3_fog.json` | Q0 storm frame-by-frame probes of S2 (before) and S3 (after) |
| `drawcalls/q0_mist_pool_toggle.json` | Same S3 Q0 boot and frame, mist pool hidden every other frame |

## Variant table (390x844, road spot 26.1,-629.6, forced clear)

| Variant | Layers (probe) | Cards | Alpha max | Fog far (runtime) | Q2 draw calls | Frame time source |
|---|---|---|---|---|---|---|
| clearDawn | L1 (dome only), no card layers | 0 | 0 | 3199 m | 333 | SwiftShader headless, median 847.3 ms p95 965.2 ms (not phone) |
| mistyMorning | L1 + L2 + L3 | 24 (Q2), 6 (Q0) | 0.22 | 220 m (cap) | 332 (Q2), 186 (Q0) | SwiftShader: 847.3 ms Q2 / 332.3 ms Q0 median |
| storm | L2 + L4 (no L1 band) | 24 (Q2), 6 (Q0) | 0.34 | 250 m (cap) | 332 (Q2), 186 (Q0) | SwiftShader: same run as above |
| moonlitNight | L1 + L2 patches | 5 (Q2) | 0.18 | 618 m (no cap) | 236 | SwiftShader: same run as above |

Q2 here means mist tier 2 through `force({ quality: 2 })`; `__rsw.visualQuality`
itself reads 0 on this headless SwiftShader VM. Frame times are CPU software
rendering on this VM, not phone numbers.

## Q0 draw calls (budget: +1 over S2 at most)

- Same boot, same frame, mist pool hidden every other frame
  (`drawcalls/q0_mist_pool_toggle.json`, storm Q0, 6 cards): frames with the
  pool 189, 189, 189, 189 calls; frames with the pool hidden 188, 188, 188,
  188. **The mist pool is exactly 1 draw call** at Q0.
- Cross-boot probes (storm Q0, 9 frames each): S2 `8b3bed8f` 188 every frame,
  S3 193 every frame. The +5 is boot-to-boot streaming variance, not the mist:
  the visible-object diff is `atmosphere-mist-pool` (+1) against loot-fridge
  +6, loot-crate -2, loot-toolbox -6 (mesh + ink pairs) and static batches
  swapped by hash. The same variance was measured in S2 P2 (+/-1-3 draws).

## Ride capture (1205 -> 1295, Misty Morning Q2)

25 positions along the 136 m leg, camera facing the travel direction
(heading 270, view az ~215): drawn cards 21-24, nearest card 3.9 m at alpha
0.015, **0 frames with a card under 3 m, 0 frames with alpha > 0.02 under 3 m,
0 flashes**, fog far 220 m on every step, 0 console/page errors. Step shots
are in `ride_mistyMorning_q2_step*.png`.

## Skills used

- **gamedev-craft-visual-readability** — value bands and colour meaning: L1
  widens the horizon wash with fogAmount so Misty Morning loses the far town
  band and Storm gets a tall grey wash; mist cards are tinted warmer/lighter
  than the live fog (cream for mist, lighter grey for storm, sage for night)
  so the low sheet separates by value from the fogged road behind it, while
  the warm-light / cool-distance rule stays intact; storm cards stay grey.
- **performance-optimization** — measured before claiming the phone budget:
  one instanced pool, one material, one draw call proven by same-frame
  toggle (189 vs 188 at Q0); 6 cards at Q0, 12 at Q1, 24 at Q2; no allocation
  in `update()` (fixed arrays, reused vectors), spots rebuilt only after 25 m
  of travel; frame times recorded from SwiftShader and labelled as not phone
  numbers. No real-device or thermal measurement was done.

## Honest weak points

- No real phone frame time or thermal measurement: only SwiftShader numbers.
- Valley bowls are not detected as terrain features: cards are placed along the
  road corridor and the fields beside it, seated on the ground sampler, which
  looks right on the road view but is not a terrain-dip detector.
- In the Q0 Misty Morning shot one near card reads as a soft pale patch on the
  dark asphalt (alpha 0.2, cream on dark road); it is soft, but at Q0 with only
  6 cards it is a visible patch rather than a continuous sheet.
- In Storm the mist cards are subtle against the already fogged road; the main
  closure comes from the 250 m fog far cap.
- The Misty Morning far-town closure is a runtime fog-far cap (220 m) in
  `game.js`; the variant table still says 420 m (kept for the S1 tests).

## S3 fix pass (head `a1179f93`)

Re-taken at the same road spot, 390x844, forced clear, Q2 mist tier.

### 1. Sky ceiling (S2 clouds, PR #383, head `cc5e7fb4`)

- `web/cloud_sky.js`: stratocumulus and altostratus cells erase their lower
  edge with a ragged 34-column `destination-out` wipe (`raggedBase` 0.34 /
  0.30); the nimbus rain base gets a ragged 16 % wipe. No straight horizontal
  cut across open sky in any variant.
- Misty Morning is a stepped ceiling in three overlapping distance tiers
  (near 540-560 m, mid 650-660 m, far 740-750 m, y 232 down to 116) plus three
  alto sheets woven between, two strato wrapping the back. Each tier's ragged
  bottom dissolves before the next tier's solid body starts.
- Storm adds five low wide strato bands (dist 735-745 m, y 112-122 m) under
  the nimbus base, across the lane and to both sides; at cover 0.5 the first
  7 slots are still the 5 nimbus + 2 lead low bands.
- Q0 still 3 cloud quads; cloud pool still one draw call (no new object).

### 2. Mist on the road (S3, `web/atmosphere_mist.js`)

- Near band: Misty Morning L2 cards are placed along the road ahead of the
  camera at 8.6-20.4 m, lateral +-2.6 m, width 24-31 m (wider than the lane,
  full plateau over both lanes), height 1.9-2.9 m, alpha 0.19-0.22 (cap is
  0.22). L3 cards: 60 % follow the road at 40-140 m, lateral +-24 m.
- Storm: all L2 cards sit over the lane at 9-30 m (lateral +-2.8 m, 22-32 m
  wide, alpha 0.18-0.22); 70 % of L4 cards follow the road at 10-60 m, lateral
  +-6 m, alpha 0.24-0.34. Cards spread over the lane and low ground, not only
  the right verge.
- Value: Misty card tint mix 0.45 -> 0.62 toward cream `#F2EAD8`; Storm tint
  `#A8B2B8` 0.30 -> `#C2CACE` 0.50, so the cards sit clearly lighter than the
  asphalt. Alpha caps unchanged (0.22 L2/L3, 0.34 L4).

**Measured road pixels** (`road_pixels.json`, sRGB luma, 5x5 patch on the
lane; 390x844, road spot, heading 90):

| Distance | Misty Morning before | Misty Morning after | Storm before | Storm after |
|---|---|---|---|---|
| 10 m (in front of the near band) | 34 | 34 | 27 | 27 |
| 20 m (first card) | 91 | 146 | 93 | 148 |
| 30 m | 82 | 117 | 101 | 152 |
| 60 m | 96 | 124 | 105 | 163 |
| 90 m | 89 | 108 | 91 | 134 |

The lane and centre line now fade into the mist from 20 m out: the road rises
from luma 34 at 10 m to 124 at 60 m in Misty Morning (+90) and from 27 to 163
in Storm (+136), before the far town. In the Q2 Misty shot the far town is
gone behind the 220 m fog far.

### 3. Gathering tower (S2 clouds, PR #383)

- `web/cloud_sky.js` `heapOutline`: tower sides are now one smooth width
  curve (linear base half-width 78 -> shoulder 66 with one gentle waist
  pinch down to ~54 at mid height, no S-wave); the crown is 3 broad low lobes
  (height ~0.5 rx, smooth power 0.82) instead of 4 narrow fingers; the base
  keeps its 17 % taper into the haze.
- Matched against sheet panel 03: "One tall bright congestus tower bank west
  with virga hanging to the horizon and blue gaps to the right" — one tall
  tower, virga under it, open right side. The "bright" part is still grey-white
  (the variant cloud tint).

### 4. Re-run checks

- Q0 mist-pool toggle (`drawcalls/q0_mist_pool_toggle.json`): same boot, same
  frame, storm Q0, 6 cards: 187 calls with the pool, 186 with the pool hidden
  -> the mist pool is still exactly 1 draw call.
- Q0 headless captures: `q0_phone_mistyMorning_390x844.png` and
  `q0_phone_storm_390x844.png` (6 cards each). Frame time median 441.6 ms Q0
  and 798-944 ms Q2 on SwiftShader CPU rendering; phone frame time is
  unmeasured.
- Ride 1205 -> 1295, Misty Morning Q2: 25 positions, 20-24 cards drawn,
  nearest card 3.96 m at alpha 0.021, 0 frames with a card under 3 m, 0
  flashes. `ride_mistyMorning_q2_step00.png` is the start under the shed roof.
- `atmosphere_mist_test`: 1308 checks (adds lane-band and storm cross-lane
  placement checks); `atmosphere_clouds_test`: 29518 checks (adds ceiling tier
  and ragged-base checks).

## Merge with S2 final return (S2 head `be4a1e9d`, merge `a4c2ea26`)

Merged `feat/atmosphere-s2-clouds` (`be4a1e9d`) into this branch: the S3 tree
(mist band, `web/atmosphere_mist.js`, S3 evidence) is unchanged; the merge brings
the S2 final congestus cell, the gathering layout with one cloud at cover 0.75,
and the noise-blended ceiling fade (plus continuous heap rim paths, which
removed a hairline vertical stroke from every stratocumulus / alto sheet).

Re-taken on this merged tree (390x844, Q2 forced unless noted):

- `mistyMorning_390x844.png`, `storm_390x844.png`, `clearDawn_390x844.png`,
  `moonlitNight_390x844.png`: ceiling clouds now have soft blobby undersides
  with no vertical streaks; the mist sheet on the road is the accepted S3 one.
  Q2 report: calls 337, mist L2+L3 24 cards (Misty Morning) / L2+L4 24 cards
  (Storm), fog far 220 / 250 m, clouds 14, console/page errors 0,
  `visualError` null; SwiftShader frame median 779 ms (Q2), 475 ms (Q0).
- `q0_phone_mistyMorning_390x844.png`, `q0_phone_storm_390x844.png`: 6 mist
  cards, 3 clouds, 187 calls.
- `ride_mistyMorning_q2_step*.png` + report: 25 steps, 21-24 cards drawn,
  nearest card 3.99 m, 0 frames with a card under 3 m, 0 flashes, fog far 220.

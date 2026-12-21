# Atmosphere S7 — Night raid lighting and Moonlit Night

Branch `feat/atmosphere-s7-nightraid` off `8f64d279` (S6 accepted).
Skills used: `gamedev-craft-visual-readability`, `performance-optimization`.

## 1. Plan (written before code)

Plan source: `git show e0df98ad:docs/design/ATMOSPHERE_VFX_PLAN.md`, section S7.

**What players must see first (readability skill):** (1) the player figure, which
stays the brightest near shape; (2) the raiders as hooded shapes with a cool
cone toward the gate. The gate pool, window gaps and low fog are found second.
Every card alpha is 0.45 or less, so the night keeps its value floor and the
black-and-white frame still reads as a raid, not as grey fog.

**Files and ownership**
- `web/raid_light_cards.js` (new, no THREE import): pure card planner.
  `raidFlicker(t)` (1.3 Hz, 4% peak), `planGate`, `planFlashlights`,
  `planWindowGaps`, `composeRaidCards`, exported limits and colours.
- `web/visual_lighting.js` (extended): one instanced mesh `rsw_raid_cards`
  draws every S7 card (pool, cone, shadow wedge, flashlight cones, window
  gaps) with one 512x128 4-cell atlas, one premultiplied material (glow adds,
  dark wedge cuts). API `setRaidCards(cards)`. Existing street-lamp cards and
  the campfire halo are unchanged.
- `web/game.js`: adapter only. Reads gate/fence pieces (`base.listPieces`),
  the raid actor list (`listActors()`, logic untouched), boarded openings
  (`baseHouse.getOpenings()`) and the night factor; sends card descriptors to
  `lighting.setRaidCards()`. `night_raid.js` has no THREE import and no
  behaviour change. Road night colours and QA probes live here too.
- `web/visual_atmosphere.js`: moon is a 128x128 canvas crescent (alpha cut in
  one texture) on a camera-facing quad, shown at Q0..Q2; glow sprite stays Q1+.
- `web/atmosphere_variants.js`: Moonlit Night `moonDir` -> NW, +18 deg up.
- `web/atmosphere_mist.js`: Moonlit Night two-card lane sheet on the road
  approach inside the existing S3 pool (total 3/4/5 cards, no second pool).

**Card budget**
- Gate floodlight: 3 cards (1 warm ground pool `#F5D9A0`, 1 warm cone card
  from the lamp head, 1 hard dark shadow wedge under the fence posts).
  Flicker 1.3 Hz, peak 4%.
- Raider flashlights: up to 4 cool beam cards `#DCE6F2`, alpha 0.42, from each
  raider head to the gate, nearest four living raiders, same instanced mesh.
- Window gaps: 2 warm slat gaps per boarded front window, 2-4 cards, hidden in
  day (`night <= 0.05` -> no cards).
- Q0: 3 gate + 4 beams = 7 flood/cone cards, 4 gaps, 11 cards total in one
  draw call. No real lights, no reflection pass, no new render target.
- Q0 phone: at night when raid cards are on, the sun shadow pass is dropped
  (`syncPhoneShadow`) because the moon is low and painted cards carry the
  night.

**Road** (`web/game.js`, same road mesh, vertex colours, no pass):
wet asphalt `#3A4448` at night, weak warm streak around the gate pool, weak
cool streak along the road toward the moon (NW). S5 wet seam untouched.

## 2. Measurements (390x844, Q0, phone UA, SwiftShader)

Scene: claimed `turner-1205-white-house` site (house at 150,-683), gate at
156,-683 with 4 fence posts, both front windows boarded through
`baseHouse().barricade()` (tier 2), real night raid started with
`nightRaid.start(4, {wave:4})`, `forceRaidNight = true`, Moonlit Night
sample, clear weather. QA-only: `overgrowth-century` hidden so the house front
is not behind the century canopy.

**Cards in the raid frame (live instance buffers, `s7_after_report.json`)**
| card | cell | colour (linear stored) | alpha |
|---|---|---|---|
| gate pool | 0 | `#e9b15a` (warm `#F5D9A0`) | 0.430 |
| gate cone | 1 | `#e9b15a` (warm) | 0.307 |
| shadow wedge | 2 | `#000001` | 0.380 |
| flashlight beams x4 | 1 | `#b7cae2` (cool `#DCE6F2`) | 0.420 each |
| window gaps x4 | 3 | `#de9543` (warm) | 0.420 / 0.360 |

Max alpha = 0.430 <= 0.45. Counts: flood 3, beams 4, gaps 4, total 11.
Flicker at capture 1.023 (range 0.96..1.04, 1.3 Hz carrier tested).
Raiders at capture: 11.3 m (hunting), 23.4 m, 26.9 m, 31.4 m from player.

**Draw calls at Q0, fixed camera pose (165,-695 facing the gate), same scene**
| run | frames (16 real frames) | counted single frame | S7 cards off / on |
|---|---|---|---|
| base `8f64d279` | 134 all | 134 | n/a (no mesh) |
| branch | 141 all | 141 | 140 / 141 (+1) |

Cards on vs off = exactly 1 draw call (`rsw_raid_cards`).
**ISSUES:** in the final run the branch total (141) is 7 above base (134) at
the fixed pose. An earlier run of the same script measured base 111 vs branch
102 (branch lower), and another measured base 138-140 frames vs branch 121
frames. The headless world streams buildings/models asynchronously between
page loads, so the base-vs-branch total moved by more than the card cost; the
reliable number is the on/off delta: the whole S7 card set costs 1 draw call.
The Q0 night shadow drop is active (`phoneShadowOff: true` on the branch).

**Moonlit Night (`after_moonlit_night_390x844.png`)**
- Variant `moonlitNight`, fog hex from grade `#394858` (variant row
  `fog: 0x283a4c`), quality 0, clear.
- Moon: crescent canvas visible high left (`atmoDebug.moon = true`,
  `moonCrescent = true`), moon direction NW, +18 deg elevation.
- Low fog: S3 mist pool, `moonlitNight`, 3 L2 cards (target 3, cap 6 at Q0),
  card colour `#647370` (fog mixed 40% toward sage `#8A9B8B`), far 50 m,
  2 lane cards on the road approach.
- Road: `roadNight` `{night: 1, warmVerts: 24, coolVerts: 57, verts: 672600}`
  on the same road mesh; frames read darker and cooler than base.

**Black-and-white check (`after_raid_night_bw_390x844.png`)**
Grayscale copy of the same live frame: player is the brightest near figure,
the raider is a dark hooded shape with rim, the house and gate keep their
edges; no grey fog wall over the raid. `after_raid_night_390x844.png` shows
the warm gate pool on the ground at the gate, the pale warm cone above it,
the boarded windows, the fence, and one raider at ~11 m.

## 3. Tests

| test | checks |
|---|---|
| `raid_light_cards_test.mjs` (new) | 72 |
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

## 4. What I could not check / known gaps

- **Window gap cards**: in the 390 px raid frame they are hard to see against
  the dark X-board barricade model (the cards sit just in front of the boards
  at wall x + 0.42 m after the first pass was fully hidden by the GLB). Their
  colour/alpha are proven in the instance buffer, not in the pixels.
- **Flashlight cones**: 4 cool beams are live in the buffer at 0.42 alpha, but
  in the captured frame they are faint (one pale cool wedge right of the gate).
  A viewer should check a close raider frame in motion.
- **Draw-call base-vs-branch total** moved between runs (see table); only the
  +1 card-batch delta is stable. The +1 is not avoidable without merging the
  S7 cards into the existing lamp-card mesh, which is off at Q0 today.
- **Capture setup is QA-driven**: SwiftShader headless Chromium at 390x844,
  not a phone; `base.load()` for gate/fence (terrain grid not streamed),
  `baseHouse().barricade()` without cost, `overgrowth-century` hidden for the
  frames, raiders walked to the barrier by the real `nightRaid` update loop.
- Player stays the brightest near figure by design (no new real lights; cards
  max 0.45). Not checked on a real device or in motion.

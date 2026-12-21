# Atmosphere S5 — rain and storm teeth (evidence)

Branch `feat/atmosphere-s5-rain` off `feat/atmosphere-s4-grass` at `758d9462`.
Not merged. S4 branch untouched. Plan §S5 read from
`git show e0df98ad:docs/design/ATMOSPHERE_VFX_PLAN.md` (the file is still not in
the tree).

Files touched: `web/rain_particles.js`, `web/rain_hook.js`, `web/rain_shaft.js`
(new), `web/atmosphere_variants.js`, `web/weather_teeth.js`,
`web/visual_grade.js`, `web/comic_sprites.js` (rain splash fresh window only),
`web/game.js` (hooks and road paint), `tests/js/weather_teeth_test.mjs`,
`tests/js/rain_s5_test.mjs` (new) and this folder. Cloud, mist, grass and
overgrowth files are not touched.

## Plan (written before code)

1. Rain slant in `rain_particles.js` + the render in `game.js`: drop x/z drift =
   0.35 x wind (wind = `windBoost` x 12 m/s), streak line drawn along the fall
   path, 900 cap / 360 at Q0, one `LineSegments`.
2. Per-variant rain colour and opacity as data on the variant rows in
   `atmosphere_variants.js` (Storm `#B9C4CC` 0.62, Gathering `#C7D3D8` 0.35,
   Night `#7E8FA0` 0.40, Clear Dawn and Misty `null`) plus `rainLookFor()`.
3. New `rain_shaft.js`: one curved card (partial cylinder, 160 m from the
   camera, 150 m tall, 0.95 rad arc, alpha 0.18, procedural streak texture),
   shown only while `rainRate > 0.4` and quality >= 1 (off at Q0).
4. Storm flash in `visual_grade.js`: the sky colour and the sky-dome colours
   (top, mid, horizon, ground, cloud) blend toward pale blue-grey with the
   same flash share as the fog. Envelope untouched.
5. Wet ground: Storm `wetGrade` adds road darken and seam numbers; the road
   paint mesh keeps a compact dry copy and a seam flag per vertex, and Storm
   wetness writes darker road colours plus a wet seam line as vertex colours.
6. Splashes: `weather_teeth` spawn tries 3 points in its 14 m ring, takes the
   first on asphalt, gives road rings a bigger radius and longer life; one
   pool, one emitter. `comicSprites.rainSplashes` keeps its contract.
7. Tests: new `rain_s5_test.mjs` for slant, caps, look data, shaft gating and
   flash sky; `weather_teeth_test.mjs` gets the wet road numbers and the road
   vs grass splash checks.

## What changed

- **Slant**: `rainWindDrift(windBoost, windDir)` = 0.35 x (windBoost x 12 m/s)
  along the wind direction (storm 0.8 -> 3.36 m/s drift, about 16 deg lean at
  11.5 m/s fall). The streak tail is drawn up and upwind of the drop
  (`drift * length / speed`), so the line follows the fall velocity.
- **Caps**: `RAIN_Q0_MAX = 360`, `RAIN_DEFAULT_MAX = 900`; `applyVisualQuality`
  sets the live cap by tier. `windBoost` added to the Gathering, Misty and
  Storm sample weather so a forced variant storm has its real wind.
- **Colour data**: `VARIANTS.<id>.rain = { id, color, opacity } | null`;
  `rainLookFor(progress, weather, variantId)` picks night rain in the Moonlit
  Night band (a night storm reads #7E8FA0, not storm white), else the variant
  row, else the weather weight. The render only reads `atmoRainLook`.
- **Shaft**: `createRainShaft({ THREE, scene })`: `CylinderGeometry(160, 160,
  150, 24, 1, true, -0.475, 0.95)` shifted so the bottom is 8 m below the
  camera, `MeshBasicMaterial` with a 64x256 seeded canvas streak texture
  (curtain bands, denser at the top), `opacity 0.18`, `BackSide`, no depth
  write, no fog, no lighting. Follows the camera, rotated `PI - player.h`. One
  draw call when visible; `rainShaftVisible(rate, q)` = `rate > 0.4 && q >= 1`.
- **Flash**: `composeGrade` blends `sky` toward `#d9e2ea` and the sky-dome
  colours toward `#c9d4de` by `f * 0.55` (same share as the fog blend). At
  flash 0.41 the corridor sky goes from (25,32,36) to (44,53,59); fog
  `#7e8486` -> `#8e969b`. Peak 0.5, first delay 12 s and 20 s floor unchanged.
- **Wet road**: `wetGrade(w, f)` adds `roadDarken01 = 0.30 w` and
  `roadSeam01 = w^1.5`. Road chunks store a Uint8 dry copy + Uint8 seam flags
  (2.7 MB total, 672,600 vertices, 31,494 seam vertices); `setRoadWetness`
  darkens and cools every road vertex and lifts the seam vertex (inner edge of
  the S4 wear band) toward a pale wet line, then sets `needsUpdate`. Applied
  from `tickAtmosphere` whenever wetness moves more than 0.02 (or hits 0/1).
  No new mesh, pass, material or puddle.
- **Splash**: `SPLASH_ROAD_RADIUS [0.18, 0.36]` vs `SPLASH_GRASS_RADIUS [0.08,
  0.16]`, road life `[0.40, 0.74]` vs `[0.34, 0.64]`, 3 placement tries
  preferring asphalt. In the test road strip (|x| < 3 in a 14 m ring, ~14% of
  the area) the rings land ~36% on the road. `comicSprites.rainSplashes` fresh
  window is now `0.05 + sp.dt` so a ring still spawns on the first rendered
  frame at low fps (at 2-3 fps the fixed 0.05 window dropped every splash).

## QA probes used for the captures

`__rsw.atmosphere.force({ variant, rain, storm, quality, holdQuality })` is
unchanged; S5 adds `wet` (sets `teeth._setWetness`, the same wetness a long
storm drives; a 1 fps SwiftShader run needs ~4 minutes of real time to soak
the road, so the storm shots set 0.8 directly) and `quality` (for the shaft
shot only, because the headless phone context boots at Q0 where the shaft is
off). `__rsw.rainShaft()`, `__rsw.rain()` (adds `look`, `maxActive`, wind) and
`__rsw.roadWet()` are new probes.

Stats method: counted render on the main pass (two renders after reset, the
first consumes any pending shadow-map update so the 1M-tri shadow pass does
not pollute the steady frame). Tiers are Q0 (headless coarse pointer).

## Before / after numbers (390x844, SwiftShader)

| Probe (main pass) | Before `758d9462` | After S5 |
|---|---|---|
| Clear: calls / tris | 181 / 250,440 | 187 / 254,126 |
| Storm: calls / tris | 183 / 250,390 | 190 / 254,204 |
| Storm drops | 365 (no Q0 cap) | **360** (Q0 cap holds) |
| Rain line layer (same frame, on-off) | n/a | **+1 call, +0 tris** |
| Shaft at Q0 | n/a | hidden (`visible:false, q:0`) |
| Shaft at Q1/Q2, rain > 0.4 | n/a | visible, 1 call, opacity 0.18 |
| SwiftShader median clear / storm | 445.7 / 430.1 ms | 444.2 / 445.8 ms |

Calls and tris move a few units between boots (animated comic sprites, debris,
ambient air); the measured rain layer delta is exactly 1 call and 0 tris in
the same frame. Frame times are SwiftShader only, not a phone.
Full reports: `s5_before_q0_report.json`, `s5_final_q0_report.json`,
`ft_before_after.json`.

## Done bar (390x844, all in this folder)

- **Storm** (`after_storm_390x844.png`, crop `crops/storm_road_splashes_crop2x.png`):
  slanted streaks (drift 2.69 / 2.02 m/s, ~16 deg lean), rain colour `#B9C4CC`
  at 0.62, cap 360, shaft hidden at Q0, splash rings on the road in front of
  the skater, wet road. Asphalt behind the skater: (5.7,5.9,6.1) before ->
  (4.6,4.9,5.2) after (-21%, cooler). Seam band right of the white line at
  y=530: 11-12 before -> 18-22 after. `roadWet` = w 0.8, darken 0.24, seam
  0.487, 672,600 verts.
- **Gathering light rain** (`after_gathering_390x844.png`, crop
  `crops/gathering_streaks_crop2x.png`): thin streaks (colour `#C7D3D8`, 0.35),
  shaft hidden (`visible:false`, rain 0.35 < 0.4).
- **Night** (`after_night_390x844.png`, crop `crops/night_streaks_crop2x.png`):
  rain colour `#7E8FA0` at 0.40; streak pixels ~ (24-28 grey, blue > red), dim
  blue-grey on the dark sky, not white.
- **Shaft** (`after_shaft_on_390x844.png` vs `after_shaft_off_390x844.png`,
  crops `crops/shaft_corridor_crop2x.png` / `shaft_off_corridor_crop2x.png`,
  both at forced quality 2, rain 0.9 vs 0.3): the corridor under the cloud
  wall goes from (22.3,28.2,32.5) to (29.1,35.4,39.9); calls 192 -> 193
  (+1), opacity 0.18.
- **Flash** (`after_flash_390x844.png`, flash 0.41): corridor sky
  (25.3,32.0,36.2) -> (43.9,52.7,58.6), fog `#7e8486` -> `#8e969b`, exposure
  0.834 -> 1.05; the sky itself goes pale, not only the ground.
- **Before pair**: `before_clear_390x844.png`, `before_storm_390x844.png`,
  `crops/before_storm_left_edge_crop3x.png` (rain 365 drops, vertical lines,
  default `#c7d3d8` 0.55 everywhere, no shaft, road dry).

## Decision log

| Question | Decision |
|---|---|
| How to slant with `windBoost` 0..1 | wind = windBoost x 12 m/s, drift = 0.35 x wind (3.36 m/s in storm); the renderer uses `state.windX/windY` for the streak tail, so the line angle matches the drift |
| Where rain colour lives | `rain` field on each `VARIANTS` row + `rainLookFor()`; the render never hard-codes a colour |
| Night storm | night band (progress >= 0.86) wins the rain look, so a night storm is `#7E8FA0` 0.40, not storm white |
| Shaft texture | seeded 64x256 canvas of curtain bands (gaps/soft/dense columns), denser at the top; alpha 0.18 as specified; first pass was a flat veil and read as haze, so the bands were added |
| Shaft rate when forced | follows the forced `rain` override first, so the shaft and the rain lines always agree |
| Wet road storage | Uint8 dry copy + Uint8 seam flag per road vertex (2.7 MB) instead of two float copies (16 MB); seam flag written in `wearRibbon` on the inner edge of the S4 wear band |
| Seam strength | first 0.55 mix read at 12 -> 15 pixels (too weak), raised to 0.85 mix; measured 11-12 -> 18-22 at y=530 |
| Splashes at low fps | `rainSplashes` fresh window widened by the frame step (`sp.dt`), so rings render at any frame rate; no new emitter |
| 360 cap | live cap via `setRainMaxActive` from `applyVisualQuality`; buffers stay 900 |
| Flash sky | blend `sky` and `skyLook` colours by `f * 0.55` in `composeGrade` (one writer, same share as fog) |

## Adversarial review (own 390 px shots)

- The shaft at alpha 0.18 is subtle: it reads as soft vertical grey bands in
  the gap between the trees under the cloud wall (+6.8 mean brightness), not
  as a bold pillar. On a darker storm sky it would read more.
- The wet seam line is only ~+8 grey levels above the wet road in the storm
  exposure; visible on a bright screen, easy to miss at low brightness.
  The lane darken (-21%) is the clear part of "wetter".
- Storm still carries the pre-existing Q0 cloud-wall slabs (S2) and the
  gameplay beacon line; neither is S5.
- Wetness set by the QA probe (0.8) instead of a 4-minute soak in the slow
  headless renderer; the same `wetGrade` path is used either way.
- The shaft shot needed `quality: 2` forced because the phone context is Q0;
  the header still says 390x844 but that one frame is a Q2 look.
- No splash rings visible on the road in the clear pair (expected, dry).

## Files

| File | Shows |
|---|---|
| `before_clear_390x844.png`, `before_storm_390x844.png` | base `758d9462` clear and storm |
| `after_clear_390x844.png`, `after_storm_390x844.png` | S5 clear and storm |
| `after_gathering_390x844.png` | light rain, thin streaks, no shaft |
| `after_night_390x844.png` | dim blue-grey night rain |
| `after_shaft_off_390x844.png`, `after_shaft_on_390x844.png` | same storm frame rain 0.3 / 0.9 at Q2 (shaft off / on) |
| `after_flash_390x844.png` | flash 0.41, pale sky and fog |
| `crops/` | 2x/3x crops of splashes, wet left edge (before/after), shaft corridor, gathering and night streaks |
| `s5_before_q0_report.json`, `s5_final_q0_report.json` | full stats per shot, rain layer delta, frame time |
| `ft_before_after.json` | 30-frame before/after frame times |

## Tests

`vfx_particles_test` pass, `weather_teeth_test` 36145, `rain_s5_test` 56,
`overgrowth_test` 3691, `world_dressing_test` 207, `vfx_grass_test` 74,
`atmosphere_clouds_test` 29524, `atmosphere_mist_test` 1308,
`atmosphere_variants_test` 15499, `visual_grade_test` 55, `night_ramp_test` 68,
`day_cycle_test` 104, `road_infrastructure_test` 44, `procedural_roads_test`
30/30, `vfx_comic_sprites_test` 86, `vfx_fog_sky_test` 43,
`vfx_ground_tint_test` pass, `mobile_crash_budget_test` 50, `ambient_air_test`
4251, `zone_scatter_test` pass, `vfx_integration_test` 28,
`road_travel_beats_test` pass.

## Skills used

- `create-game-assets`: drew the rain shaft texture procedurally (seeded
  64x256 canvas of curtain bands and gaps, denser under the cloud base,
  deterministic grid in `rainShaftAlphaGrid`), kept it a single small card
  with no new file or atlas, and checked the card at 390 px in the corridor
  crop against the shaft-off frame (added bands after the flat veil read as
  haze).
- `performance-optimization`: one `LineSegments` and one shaft card, 360-drop
  Q0 cap, rain layer measured at +1 draw call and 0 tris in the same frame
  (on vs off), shaft off at Q0, wet road as vertex colours on the existing
  road mesh (no pass, 2.7 MB Uint8 storage, throttled to >0.02 wetness steps),
  splash rings from the existing pool with no second emitter, frame times
  before/after measured on SwiftShader.

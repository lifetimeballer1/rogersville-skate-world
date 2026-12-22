# Atmosphere S6 — comic VFX polish and single ownership (evidence)

Branch `feat/atmosphere-s6-comic` off `d83c49f3` (S5). Not merged. S4 and S5
branches are untouched. Plan §S6 read from
`git show e0df98ad:docs/design/ATMOSPHERE_VFX_PLAN.md` (the file is still not in
the tree).

Files touched: `web/comic_sprites.js` (sizes, tints, variant/rain hooks),
`web/game.js` (event call sites, campfire fallback, variant/rain hook, one QA
probe `__rsw.comicEvent`), `tests/js/vfx_comic_sprites_test.mjs` (86 -> 161
checks) and this folder. Cloud, mist, grass, rain and overgrowth files are not
touched. No new atlas, texture, mesh, material or emitter.

Skills used: `game-feel` (sizes, timing and colour as readable game feedback
per event) and `performance-optimization` (one draw call, fixed pools, no new
objects in the spawn path).

## Plan (written before code)

1. **One owner per event.** `vfxBailFx` and `vfxLandingFx` drop `vfx.dust`;
   the water-landing `vfx.splash` and the touchdown `vfx.asphaltDust` are
   dropped while comic sprites are live; `juiceBurstLive` skips the vfx juice
   dust burst for `land`/`bail`/`push`/`asphalt` when comic sprites are live.
   `vfx.js` keeps the extras with no comic sprite: gravel, ring, grind sparks,
   speed lines, search dust, build dust, hit ring, water-riding splash.
   Campfires: the existing `fireSmoke`/`fireEmbers` handles draw smoke and
   embers; `vfx.smoke`/`vfx.embers` stay only as fallback without comic sprites.
2. **Sizes in metres at 390 px** (`COMIC_SIZES`, pure mappers exported for
   tests): impact star 0.9-1.3, landing dust ring 0.7-1.1, muzzle flash 0.45
   with 5 sparks, campfire smoke puff 1.2-1.8 at rate <= 6/s (4/s at quality 2),
   rain splash 0.12-0.22.
3. **Tints per variant.** Day dust warm sand `#E8D9C3`; night smoke slate
   `#5B6566` and embers warm `#F5D9A0`; storm dust dark `#3D403C`; rain rings
   take the S5 variant rain colour through `setRainLook` (from `atmoRainLook`),
   with a saturation clamp so a ring never reads saturated cyan.
4. **Campfire smoke** stays on the nearest two fires from
   `selectNearestFires(fires, player.x, player.y, 2, 60)` and the existing
   `comicVfx.fireSmoke` / `comicVfx.fireEmbers` handles. No new emitter.
5. **Caps and cost.** Pool caps stay 180 / 420 / 900, every kind still shows at
   Q0, one sheet, one mesh, one sprite draw call.

## What changed

- `web/comic_sprites.js`: `COMIC_SIZES`, `comicImpactStarSize`,
  `comicLandingRingSize`, `comicRainSplashSize`, `setVariant(id)`,
  `setRainLook(hex)`, `calmRainColor()`, new `PRESETS` tints, `VARIANT_TINTS`
  (`storm` dust, `moonlitNight` smoke + ember), `debug()` now reports `variant`,
  `rainColor`, `tints` and `sizes`. `fireEmbers` uses the tint as-is (no 1.25
  boost) so night embers read `#F5D9A0`. `muzzleFlash` always spawns 5 sparks
  (also at Q0). `fireSmoke` rate is `min(6, 4 * qf)` per second.
- `web/game.js`:
  - `vfxBailFx`: no `vfx.dust`; keeps `vfx.gravel` + `vfx.ring`; comic
    `landingDust` + `impactStar`.
  - `vfxLandingFx`: no `vfx.dust`, no water-branch `vfx.splash`; keeps gravel
    and hard-fall ring; comic `landingDust` + `impactStar`, or `rainSplash` in
    water.
  - `juiceBurstLive`: `comicOwns` for `land`/`bail`/`push`/`asphalt`; vfx keeps
    `ink`/`hallow`/`grind`/`speed`.
  - touchdown `asphaltDust` only when `!comicVfx`.
  - campfire loop: `smoke: comicVfx ? null : vfx.smoke(...)`,
    `embers: comicVfx ? null : vfx.embers(...)`, existing comic handles kept;
    stop/update guarded for null.
  - `tickAtmosphere`: `comicVfx.setVariant(g.variant)` and
    `comicVfx.setRainLook(atmoRainLook ? atmoRainLook.color : null)` every
    frame, next to the S5 rain look writer.
  - QA probe `window.__rsw.comicEvent('bail')` calls the real `bail()`.
- `tests/js/vfx_comic_sprites_test.mjs`: 75 new checks for S6 sizes (mappers
  and live instance attributes), spark count, smoke rate and puff size, tint
  hexes, actual spawned colours, cyan clamp, Q0 coverage, caps and source
  ownership guards.

## Sizes (metres, 390x844)

| Effect | Plan range | Code (`COMIC_SIZES`) | Read in capture |
| --- | --- | --- | --- |
| Impact star | 0.9-1.3 | star quad ends 0.95-1.3 (visible peak stays in 0.9-1.3) | bail star 1.289 before / 1.194 after; landing star 0.942 before / 0.919 after |
| Landing dust ring | 0.7-1.1 | ring diameter `clamp(0.62 + 0.34 p, 0.7, 1.1)` | puffs 0.26 x ring, ring 0.7-1.1 (test maps p 0.3-2.2 -> 0.7-1.1) |
| Muzzle flash | 0.45 + 5 sparks | flash quad 0.30 -> 0.45, 5 sparks at all qualities | 7 sprites per shot (flash + ring + 5 sparks) |
| Campfire smoke puff | 1.2-1.8, <= 6/s | puff quad 1.2-1.8 x scale, rate `min(6, 4 qf)`/s | unit test: single puff peak 1.65 m, 12 puffs in 3 s = 4.0/s |
| Rain splash ring | 0.12-0.22 | quad `0.12 + 0.10 * clamp((r-0.08)/0.28)` | storm 0.086-0.186, gathering 0.093-0.190, night 0.087-0.144 (mid-life) |

## Ownership: before vs after counts (`__rsw.comicVfx()` / `__rsw.vfx()`)

Both runs: 390x844 phone context, Q0, headless Chromium with SwiftShader (not a
phone), same script and same events on base `d83c49f3` (`before`) and the S6
branch (`after`). Live sprite colours and sizes are read from the pool instance
attributes (`aColor`, `aSize`, `aCell`). `comic` = live sprites before -> after
and spawned delta; `vfx` = live/solid/glow before -> after.

| Event | Before (S5) | After (S6) | One owner? |
| --- | --- | --- | --- |
| Landing (real ollie + touchdown) | comic +7 (dust `#e0d1b8`); vfx solid 0 -> 23 (dust + gravel) | comic +7 (dust `#e8d9c3`, star 0.919); vfx solid 0 -> 4 (gravel only, allowed extra) | yes: landing dust only in comic sprites, vfx keeps gravel |
| Bail (`bail()`, same function a wall hit calls) | comic +10 (dust `#e0d1b8`, star 1.289, blood); vfx solid 21 -> 28 (+dust +gravel) | comic +10 (dust `#e8d9c3`, star 1.194, blood); vfx solid 1 -> 6 (+5 gravel only) | yes: bail dust only in comic sprites, vfx keeps gravel + ring |
| One gun shot (`weapons.attack()` on pistol) | comic +2 (flash + ring; 0 sparks at Q0) | comic +7 (flash + ring + 5 sparks); vfx 5 -> 3 (old particles expiring, no vfx call) | yes: one muzzle sprite set |
| One campfire (3 placed, nearest 2 picked -> `fires = 2`) | comic embers `#ffcd60` + vfx smoke/embers `solid 2, glow 4` (live 6) | comic embers `#f5d9a0`/day `#ffb25c` + smoke `#5b6566`; vfx live 0, solid 0, glow 0, `fires = 2` | yes: comic smoke + embers own it, vfx is fallback |
| Rain shower (storm) | 31 rings `#b8dbed` (saturated blue), quad 0.28-1.22 m; vfx 0 -> 0 | 31 rings `#b9c4cc` (S5 storm rain), quad 0.086-0.186 m; vfx 0 -> 0 | yes: rings from comic pool only |
| Rain shower (gathering) | 36 rings `#b2dbf2`, quad 0.30-0.90 m | 35 rings `#c7d3d8` (S5 gathering rain) + 1 old ring, quad 0.093-0.190 m; vfx 0 -> 0 | yes |
| Rain shower (night) | 37 rings `#94b8cc` + 4 `#b2dbf2`, quad 0.27-1.24 m | 30 rings `#7e8fa0` (S5 moonlit night rain) + 14 old, quad 0.087-0.144 m; vfx 0 -> 0 | yes |

Notes: rain splashes come from the existing `weather_teeth` splash pool drawn by
`comicVfx.rainSplashes(sp, groundHeight)`; no color is hard-coded in `game.js`,
the ring colour is the S5 `atmoRainLook.color` (`rainLookFor`). `vfx` live
counts on the gun shot fell because older particles expired; no vfx emit is
called on `onShot`.

## Tints (captured `__rsw.comicVfx().tints` and live `aColor` bytes)

| Case | Expected | Read |
| --- | --- | --- |
| Day landing dust (`clearDawn`) | warm sand `#E8D9C3` | dust + dustB cells `#e8d9c3`, 3 puffs |
| Storm landing dust (`storm`) | dark `#3D403C` | dust cells `#3d403c` (run 1), `tints.dust #3d403c` (run 2) |
| Night campfire smoke (`moonlitNight`) | slate `#5B6566` | smoke cells `#5b6566` (2), `tints.smoke #5b6566` |
| Night campfire embers (`moonlitNight`) | warm `#F5D9A0` | ember + emberB cells `#f5d9a0` (follow-up capture, old day embers expired) |
| Storm rain rings | `#B9C4CC` | 31 `rainRing` cells `#b9c4cc` |
| Gathering rain rings | `#C7D3D8` | 35 `rainRing` cells `#c7d3d8` |
| Night rain rings | `#7E8FA0` | 30 `rainRing` cells `#7e8fa0` |
| Cyan clamp | never saturated cyan | unit test: `0x00ffff` -> `#96d6d6`-class tone, saturation 0.25-0.26 |

## Draw calls (Q0, counted main pass = second of two renders after reset)

| Frame | Before S5 | After S6 |
| --- | --- | --- |
| Idle clear, no sprites live | 185 calls / 253,700 tris | 191 calls / 254,834 tris |
| Campfire live (2 fires, comic sprites on) | 102 / 198,452; hiding sprite mesh: 101 / 198,444 (delta 1) | 102 / 199,328; hiding sprite mesh: 101 / 199,320 (delta 1) |
| Storm rain live (59-64 sprites) | 132 / 1,116,750; hiding sprite mesh: 131 / 1,116,622 (delta 1) | 132 / 1,117,590; hiding sprite mesh: 131 / 1,117,480 (delta 1) |

The sprite pool is still one mesh and adds exactly 1 draw call when sprites are
live (0 when the pool is empty). Idle call counts vary by a few calls between
runs from streamed world chunks; the sprite share is unchanged (1). One sheet
(256x256, 16 cells), one canvas, one mesh.

## Tests

Run with `node tests/js/<name>.mjs` on `feat/atmosphere-s6-comic`:

- `vfx_comic_sprites_test.mjs`: PASS, 161 checks (was 86)
- `vfx_particles_test.mjs`: all assertions passed
- `weather_teeth_test.mjs`: PASS, 36145 checks
- `vfx_integration_test.mjs`: 28 checks passed
- `rain_s5_test.mjs`: PASS, 56 checks
- `overgrowth_test.mjs`: 3691 checks passed
- `world_dressing_test.mjs`: PASS, 207 checks
- `vfx_grass_test.mjs`: PASS, 74 checks
- `atmosphere_clouds_test.mjs`: 29524 checks passed
- `atmosphere_mist_test.mjs`: 1308 checks passed
- `atmosphere_variants_test.mjs`: 15499 checks passed
- `visual_grade_test.mjs`: 55 checks passed
- `night_ramp_test.mjs`: 68 checks passed
- `day_cycle_test.mjs`: PASS, 104 checks
- `mobile_crash_budget_test.mjs`: PASS, 50 checks

## Limits and honesty

- Captures use headless Chromium + SwiftShader at 390x844 with a phone UA
  (Q0). Frame time is about 0.4-0.6 s, so game time advances up to 0.1 s per
  frame; timings are not a phone measurement.
- The PNG frames are the live 390x844 game frames. Muzzle flash lasts 75 ms and
  rain rings are small at 390 px, and the campfire pieces sit outside the
  camera frame in the campfire shots (camera stays behind the rider), so the
  visual proof of colour and size is the live instance-buffer read in the JSON
  reports, not the pixels in every shot. Rain (storm/gathering/night) and the
  day landing dust are visible in their frames.
- The campfire QA setup loads three `campfire` pieces through `base.load()`
  because the terrain grid is not streamed at headless Q0, so `tryPlace`
  refuses with `no-ground`; `tickVfx` then picks the nearest two fires exactly
  as in play (`fires = 2`).
- The bail event uses the QA probe `__rsw.comicEvent('bail')` that calls the
  real `bail()`. The same 4-line probe was added to a throwaway base worktree
  copy for the before run only; base code is otherwise untouched.
- The gathering rain capture forces weather-driven rain (`variant: null,
  rain: 0.85`) so the live variant is `gathering` and splashes spawn; forcing
  the `gathering` variant alone reports its sample `rainRate: 0`, which spawns
  no splashes.

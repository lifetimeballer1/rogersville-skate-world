# Atmosphere and VFX plan — matching the reference art

Status: plan only, 2026-12-21. No game code changes.
Branch: `feat/atmosphere-vfx-plan`. Base: `958b22b1dbd99b89ea12d77aaa4a3761fc6c5bf2`.
Owner: jesce. Author: Buffy (planning job).

Goal (jesce): "we need to start working on making the game look like the
atmosphere and vfx from the refs we need to plan that out."

Refs used (attached to the brief, no web sources):
- **Key art** — watercolor and ink painting, Highway 72 at dawn. Skater with a
  backpack rolls down the middle of the road. Peach sunrise behind trees, cool
  grey-blue cloud bank on the right, valley mist, birds, leaning telephone
  poles, heavy overgrown grass, rust, boarded houses.
- **SKY & WEATHER sheet** (ENV_07, v1.0) — six variants on one locked west
  view: 01 Clear Dawn, 02 Misty Morning, 03 Gathering Rain Clouds, 04 Storm,
  05 Golden Dusk, 06 Moonlit Night. Fog layers L1–L4, cloud shape library,
  sun/moon path, global palette.
- **Night raid sheet** (ENV_04, v1.0) — hero view, house base, fence and
  floodlight gate, road approach, player, raiders, palette, lighting mood.

Notes on evidence. Every claim below is tagged **[measured]** (read in the
repo or the refs), **[inferred]** (reasoned from code) or **[judgment]** (my
call). The text `roger-vfx-atmosphere-plan.md` is cited in comments in
`web/weather_teeth.js`, `web/ambient_air.js`, `web/comic_sprites.js` and
`web/visual_grade.js`, but that file is **not in the repo** [measured]. This
document replaces it as the written plan.

---

## 1. Audit: what the game has today

Audited at `958b22b1`. The visual stack landed in PRs #358, #363, #364, #367
and #372 (commit dates in git read 2026-12-20; several other passes landed
around 2026-12-18). All modules below are optional in `web/game.js`: a failure
goes to `window.__rsw.visualError` and the shipped look stays.

### 1.1 Sky (dome, clouds, stars, sun, moon)

| Fact | File / line |
|---|---|
| Procedural shader dome, radius 830 m (inside `CAMERA_FAR` 950). The old canvas-gradient sky sphere is hidden. | `web/visual_atmosphere.js:34`, `120–241`, `game.js:921` |
| Gradient: 3 stops + horizon haze band + two sine "wash" streaks + sun disk/glow + a dither. | `web/visual_atmosphere.js:157–203` |
| Horizon band (height 0.16) takes the live `scene.fog.color`. | `web/visual_atmosphere.js:196`, `365–376` |
| Clouds: **8 sprites**, one shared 256×128 canvas daub texture, y 70–175 m, radius 460–650 m, slow yaw. | `web/visual_atmosphere.js:58–88`, `263–304`, `387–395` |
| Stars: 700 points. Moon: one sphere + glow sprite. Sun: one glow sprite. | `web/visual_atmosphere.js:243–262`, `306–362` |
| Five fixed looks in `SKY_LOOKS`: Dawn, Noon, Golden, Dusk, Night. | `web/visual_atmosphere.js:20–30` |
| Quality: Q2 = 8 clouds + 700 stars + moon/glow/sun glow. Q1 = 4 clouds + 385 stars. **Q0 = gradient + sun disk only** (no clouds, no stars, no moon, no glow). | `web/visual_atmosphere.js:385–405` |
| Cloud sprites are hidden from the depth prepass so the ink pass does not outline the quad. | `web/visual_atmosphere.js:364–383` |
| Presets switch on time of day only: `applyTimeOfDay`, `syncSurvivalVisualTod`. | `game.js:11590–11642` |

### 1.2 Sun, moon, light, shadows

| Fact | File / line |
|---|---|
| One `THREE.DirectionalLight` sun and one hemisphere light; 5 presets in `GRADE_PRESETS`. | `web/visual_grade.js:27–73`, `game.js:8641` |
| Dawn: sun `#ffa870` I 2.70; hemi sky `#9fb0b8` / ground `#756a58` I 0.92; fog `#b8b6aa` 85→620 m; exposure 0.95. | `web/visual_grade.js:31–36` |
| Noon: sun `#ffd2a0` I 3.25; hemi `#aeb8b8`/`#6f6758` 0.48; fog `#c9bea6` 105→700 m; exposure 0.94. | `web/visual_grade.js:38–43` |
| Golden: sun `#f59a52` I 3.0; hemi `#b7a58e`/`#6b5942` 0.46; fog `#c2a386` 85→560 m; exposure 0.95. | `web/visual_grade.js:45–50` |
| Dusk: sun `#d98a5f` I 1.90; hemi `#8593a2`/`#706e58` 1.22; fog `#7f8894` 65→480 m; exposure 0.99. | `web/visual_grade.js:52–62` |
| Night: moon-coloured sun `#b4c6da` I 1.74; hemi `#6d8098`/`#47545f` 1.26; fog `#1c2c3e` 70→470 m; exposure 0.97. | `web/visual_grade.js:64–72` |
| One grade composer writes fog, exposure, hemi, post. Clamps: fogFar ≥ 320 m, exposure 0.55–1.25, saturation 0.35–0.80, contrast 1.0–1.12, vignette 0.08–0.36, bloom threshold 0.85–1.5. | `web/visual_grade.js:158–262` |
| Sun offset comes from the preset `sunPos` (Dawn `[118,64,52]`, Noon `[-105,82,44]`, Golden `[-135,42,58]`, Dusk `[135,26,34]`, Night `[78,60,-42]`). | `web/visual_grade.js:30–70` |
| Fill light, bounce hemisphere, PMREM environment per preset; shadow tiers Q0 512 px/30 m, Q1 1024/38, Q2 2048/40. | `web/visual_lighting.js:18–50` |
| Night light cards: one instanced mesh for lamp pools, cones and halos + one campfire halo quad. 64-card cap. No real lights added. | `web/visual_lighting.js:79–190`, `400+` |
| Eight zones and light pooling are in place (`ZONE_TINTS`, `canopy`). | `web/visual_grade.js:84–92`, `165–175` |

### 1.3 Fog

| Fact | File / line |
|---|---|
| One linear distance fog (`near`, `far`), one colour, written only by `composeGrade`. | `web/visual_grade.js:158–262`, `game.js:1525–1554` |
| Weather scales fog distance and greys the colour after the grade. | `web/weather_systems.js:178–231`, `game.js:13638–13656` |
| Weather kinds: `clear`, `mist`, `rain`, `storm`. Fog far scale 1 / 0.38 / 0.55 / 0.32. | `web/weather_systems.js:35–42` |
| Graphic Black appends distance-ink lines to three's fog chunk. | `web/graphic_black.js:1–20` |
| Ambient air mist cards hug **real water records only** (creek, river, pond). | `web/ambient_air.js:1–30`, `game.js:1530–1540` |

**No height fog. No L1–L4 layer stack. No valley or field mist. No fog patches.**

### 1.4 Weather and rain

| Fact | File / line |
|---|---|
| Seeded weather: 2–3 systems per phase (dawn / morning / night), gather over the last 35% of the current system, rate-smoothed with tau 6 s. State: `kind`, `gather`, `intensity`, `cloudCover`, fog scales, `fogGrey`, `lightDim`, `rainRate`, `windBoost`. | `web/weather_systems.js:24–176` |
| Scene applier uses only fog near/far/colour and sun dim. **`cloudCover` is produced and never read by the sky.** | `web/weather_systems.js:178–231` |
| Rain module: pure state, max 900 drops, fall 9–14 m/s, streak 0.35–0.80 m, radius 26 m, height 18 m, follows the player. | `web/rain_particles.js:18–22`, `95–125` |
| Rain render: one `LineSegments`, colour `#c7d3d8`, opacity 0.55, `depthWrite` false. | `game.js:1326–1372` |
| Weather teeth: rain splash pool (220 ring fallback, hidden when comic sprites exist), wind debris (90 cards), wet-sheen grade, lightning flash (peak 0.5, first delay 12 s, min interval 20 s), thunder delay = distance / 343. | `web/weather_teeth.js:54–66`, `game.js:1388–1409`, `1481–1524` |
| Wet sheen is a grade change only (saturation, temperature, exposure). No wet road, no puddles, no specular. | `web/weather_teeth.js:143–200` |

### 1.5 Ground, grass, road blend, water

| Fact | File / line |
|---|---|
| Terrain colour is painted from its own shape (rock / deep green / sand / straw) as vertex colours; the tiled grass map is a faint paper grain. | `web/vfx_ground_tint.js:1–12` |
| Grass: two `InstancedMesh` kinds, `tall` + `dry`, in 48 m cells. Caps Q0/Q1/Q2: tall 360/600/900, dry 100/180/280. Radius 110/150/190 m. | `web/world_dressing.js:91–103`, `1725–1726` |
| Grass palette: tall base `#4A6150`, mid `#6A7E5E`, tip `#A09468`; dry `#7A5E46`, `#B8965C`, `#D4C18C`. | `web/world_dressing.js:91–94` |
| Overgrowth: vines, moss, leaf litter, fallen branches, rubble, crack grass, shade pools, `canopyAt()` greens/dims the grade under trees. 10 draw calls, phone census 80,766 tris. | `web/overgrowth.js:1–36` |
| Street dressing: flowers, rocks, bushes, benches, bins, mailboxes, poles with wires — one InstancedMesh per type. | `web/visual_dressing.js:1–25` |
| Roads and ground use procedural canvas textures (asphalt, concrete, grass, etc.). | `web/surface_textures.js:1–14` |
| Water: real channel geometry from mapped centrelines and shorelines, split in 160 m cells on phones (~50k tris town-wide). Material is `MeshStandardMaterial` vertex colours, roughness 0.14, metalness 0.4. No shader, no reflection, no planar mirror. | `web/water_geometry.js:1–28`, `game.js:5471`, `6954–7009` |

### 1.6 Screen pass and comic VFX

| Fact | File / line |
|---|---|
| Default post is `visual_post.js`: HDR target → (Q2 depth prepass) → bright pass → separable blur → composite (bloom, exposure, ACES, warm/cool grade, hand-inked edge from luma on all tiers and depth on Q2, wobble, vignette, screen-fixed paper grain, grain, dither). Default `ink` = 0.45. | `web/visual_post.js:1–27`, `356–372` |
| Q0 is a true off path (`renderer.render`). **Phones boot at Q0** (`visualQualityLevel` returns 0 for a coarse pointer), so a phone has no screen pass today. | `web/visual_post.js:24–27`, `game.js:4746–4754` |
| `comic_look.js` (prepass ink, cel bands, hatch, halftone, impact ring, 5 styles) is reachable **only** through the Noir toggle and is capped at Q1 (luma ink, no prepass) everywhere. | `web/comic_look.js:10–49`, `game.js:938–947` |
| Comic sprites: one 256×256 sheet (4×4 cells), one pooled instanced billboard, **one draw call**. Kinds: footstep, landingDust, impactStar, muzzleFlash, hitSparks, raidDust, fireSmoke, fireEmbers, rainSplash, rainSplashes, bloodSplatter. Caps Q2 900 / Q1 420 / Q0 180. | `web/comic_sprites.js:1–34`, `game.js:1034–1076` |
| Older physics particle pool `vfx.js` is also live: additive cards, alpha cards, streaks, rings — about 4 draw calls, caps 900 phone / 360 boot. Some events fire **both** pools (bail: `game.js:1082–1093`). | `web/vfx.js:1–22`, `game.js:967–976` |
| Ambient air: one instanced pool, max 250 cards (Q caps 60/150/250): day ash/motes, wind leaves, night moths at lit lamps + fireflies, water mist. | `web/ambient_air.js:1–30` |

### 1.7 Existing docs

- `docs/COMIC_VFX.md` — lab page, wiring notes, quality tiers. Written before
  anything was rendered.
- `docs/VISUAL_QUALITY_GLOSSARY.md` — older "stylized realism" target that
  says watercolor and ink hatching are "not our target". Later commits
  (`4cdcd11b` "Unify exterior ink-and-watercolor look", `4879b9da`, `1719af30`)
  reversed that for the exterior look. The glossary now contradicts the shipped
  direction and should be marked as historical.
- `docs/PALETTE_DIAGNOSIS.md` — facade colour diagnosis (build side, out of
  scope here).
- `docs/design/` has `FUN_CORE`, `MISSIONS`, `AUDIENCE_HOOKS`,
  `STORY_PLOT_DIAGRAM`, `BIBLE_GAMEPLAY_PLAN`. `BIBLE_GAMEPLAY_PLAN.md:68`
  says "Existing ink-and-watercolor look stays (`web/comic_look.js`)".
  No atmosphere or VFX spec exists in `docs/design/`.
- `refs/` holds 13 model/place ref sheets, no sky/weather sheet [measured].
  The sky/weather and night-raid sheets exist only on the brief.

### 1.8 Honest summary: close, weak, missing

**Already close to the refs**
- Ink-and-watercolor intent is in the code: ink edge in the default post,
  ink outlines baked into trees, props and cast, paper grain, warm paper
  highlights, cool wash shadows (`visual_grade.js:9–14`, `visual_post.js`).
- Palette family is near the sheet: muted sage/moss/sand/umber, zinc-grey
  wet asphalt, navy night (`visual_grade.js`, `world_dressing.js:91`).
- Night mood is built: cool moon key, blue-grey fog, warm-only lamp and fire
  glow, 64-card lamp pools, dark-ground readability floors.
- Event VFX is broad and cheap: impact stars, dust, sparks, muzzle flash,
  fire smoke/embers, rain splashes, raid dust, blood, one draw call.
- Weather gather and rain streak motion are smooth and seeded.
- Comic sprite palette and daub shapes already read as drawn, not airbrushed.

**Weak**
- Sky is a gradient with 8 soft sprites. No watercolor cloud bank, no cloud
  shape library, no layer depth, no virga, no storm wall, no birds.
- Sky ignores `cloudCover`; a storm dims the sun but the sky barely changes.
- Cloud and star counts drop to **zero on a phone** (Q0), so the phone player
  never sees clouds.
- Clear Dawn fog is 85→620 m, not the sheet's 10 km visibility (hazy distance
  reads far shorter than Clear Dawn, Misty Morning and Golden Dusk ask).
- No height fog and no L1–L4 layers. Valley mist and field ground fog do not
  exist. Mist exists only on water records.
- Grass is one clump palette in two kinds; shoulders are tidy, not heavy and
  ragged; no ragwort/white wildflower drifts along the road edge like the key
  art.
- No wet road, puddles or specular in Storm. Wet sheen is grade only.
- Rain is one constant pale colour with no slant from wind, no shaft, no roof
  splash, no splash colour change.
- The 6 sheet variants do not exist as variants; there are 5 TOD presets ×
  4 weather kinds, with no named stop for "Gathering Rain Clouds, not yet
  raining".
- Night raid ref is almost all missing: floodlight pool and hard shadow at the
  gate, raider flashlight cones, raider silhouettes, boarded-window interior
  glow, low fog sheet, wet asphalt reflection.
- On a phone the screen pass is off, so none of the ink/paper look reaches
  the main audience.
- Sun/moon path does not follow the sheet (Dawn east off-frame, Noon high
  south, Dusk west, Moon high NW ~22:00, moon arc offset +18°).

---

## 2. What "looks like the refs" means (testable)

Every item below is checked on a **390×844 portrait capture** at the locked
west view (Highway 72 toward town from the old fill station pull-off) and in
one normal play frame. "Pass" means an owner can see it and a probe can
measure it. Numbers come from the sheets unless marked.

### 2.1 Global palette (from the sheets)

| Name | Hex | Use |
|---|---|---|
| Cream paper | `#F2EAD8` | Sky paper warm, highlights, HUD light text |
| Warm sand | `#E8D9C3` | Road wear, dust, sunlit walls |
| Rust clay | `#C97A4E` | Signs, rust, low sun rim |
| Burnt umber | `#A65A3A` | Deep rust, roof streaks, poles |
| Sage | `#8A9A7B` | Mid foliage, hills |
| Moss | `#5F6F5A` | Deep foliage, ditches |
| Slate | `#5B6566` | Overcast sky, wet roof |
| Night ink | `#1E2A38` | Night sky top, ink shadow |
| Navy | `#2A3A48` | Night mid sky, far ridge |
| Asphalt | `#3D403C` | Road base |
| Wet leaf | `#4A5A50` | Wet grass, puddles, creek |
| Night: cream house | `#E8DFC8` | Lit facade base |
| Night: sage fog | `#8A9B8B` | Moonlit ground fog |
| Night: rust | `#B15E3A` | Rust, warning |
| Night: weathered wood | `#8C7A64` | Boarded plywood, fence |
| Night: wet asphalt | `#3A4448` | Road at night |
| Night: floodlight warm | `#F5D9A0` | 3000 K lamp pool |

Rule: **one meaning per colour.** Warm light (`#F5D9A0`–`#C97A4E`) means
safe, lit, fire or lamp. Cool blue (`#1E2A38`–`#5B6566`) means night, shade,
distance. The danger colour stays red-orange and is not used on scenery glow.
Test: in the six-variant sheet capture, the warm hues (hue 15–45°) sit only
on the sun side, lamps, fire and rust. Saturation floor on the road and grass
never falls under the grade clamp (0.35). No flat pure black in the frame.

### 2.2 Value bands (ink-and-watercolor structure)

Four bands, top to bottom, as read in the key art and the six panels:

| Band | Share of frame | Value (0–1, luma) |
|---|---|---|
| Paper sky | 25–40% | 0.78–0.92 (Storm 0.42–0.58) |
| Far ridge / mist | 10–20% | 0.55–0.70, contrast ≤ 35% |
| Mid town / trees | 20–30% | 0.35–0.58 |
| Near road, grass, player | 20–35% | 0.18–0.48 |

- **Ink edges**: present on near and mid silhouettes (poles, roofs, boards,
  figures, grass tips). Width about 1.2–1.8 px at 390 px wide. **No ink on
  the far horizon band** (far town dissolves into wash). Today's post already
  suppresses ink far away (`visual_post.js:227–238`); keep that.
- **Wash**: no hard band between sky stops. Cloud edges are soft on top and
  firm-wet on the underside. No visible sprite quad edge, no sharp circle.
- **Paper**: a light screen-fixed paper tooth (today's paper grain) stays
  visible at 100% but never over the HUD text.
- Test: grayscale capture of each variant shows the four bands in order. The
  road and the skater stay in the darkest 35% against the sky. A pixel probe
  at 3–5 px either side of a near pole edge finds an ink line (luma drop ≥
  0.15) and at the far horizon finds none.

### 2.3 Six variants (sky, light, fog, visibility, mood)

Each panel gives light, fog amount, visibility and mood. "Fog amount" is the
layer strength from the sheet: 0 dry, 1 solid mist. Engine strip = the four
swatches on the panel bottom (sky, light, fog, ground), plus the dark ink.

| # | Variant | Map to today's clock | Light (sheet) | Fog | Visibility | Mood | Fog layers |
|---|---|---|---|---|---|---|---|
| 01 | Clear Dawn (06:10–07:30) | Dawn, weather `clear` | Warm low key, long shadows, sun off-frame E behind camera left | 0.10 | 10 km | Calm, safe, new day | L1 valley haze only |
| 02 | Misty Morning (07:00–10:00) | Dawn/morning, weather `mist` | Flat diffused, no hard shadow | 0.60 + ground layer | 400 m | Quiet, uneasy, stealth-favourable | L1 + L2 + L3 |
| 03 | Gathering Rain Clouds (15:30–17:00) | afternoon (Golden), weather gather to `rain` | Directional, broken | 0.20 | 6 km | Pressure building, cover up | L1 + virga |
| 04 | Storm (17:20–19:00) | Dusk/afternoon, weather `storm` | Low, flash + wet specular | 0.85 + rain | 250 m | Danger, loud, shelter-seeking | L2 + L4 |
| 05 | Golden Dusk (18:40–19:50) | Golden → Dusk | Strong warm low, full disc, long shadows | 0.15 | 8 km | Reflective, last light, return risk | L1 + cirrus |
| 06 | Moonlit Night (22:00–04:00) | Night, any weather | Cool moon + point lights | 0.30 patches | 2 km | Still, exposed, listen closely | L1 patches + moon low fog |

Engine numbers to hit (all [judgment] starting points, tuned in slice 1):

| Variant | Sun/moon colour, I | Hemi sky / ground, I | Fog colour | Fog near → far | Exposure | Sky top / mid / horizon |
|---|---|---|---|---|---|---|
| 01 Clear Dawn | `#FFA870`, 2.9 | `#9FB0B8` / `#756A58`, 0.92 | `#E7D5BE` | 220 → 3200 m | 1.00 | `#7E8E9E` / `#C9B8A6` / `#F2D7AE` |
| 02 Misty Morning | `#D8D2C4`, 1.1 | `#B4BCBC` / `#8C8878`, 1.10 | `#C9CCC4` | 25 → 420 m | 0.94 | `#A9B0AE` / `#C2C4BC` / `#D9D6CC` |
| 03 Gathering Rain | `#FFD2A0`, 2.6 | `#A9B0B4` / `#746C5C`, 0.62 | `#B9B8AC` | 140 → 1900 m | 0.96 | `#5A6B7C` / `#8E969E` / `#D2C7B4` |
| 04 Storm | `#C4CCD4`, 1.2 | `#7C8894` / `#4C5250`, 0.95 | `#6F7980` | 20 → 260 m | 0.86 | `#2E3844` / `#4C5862` / `#7E8890` |
| 05 Golden Dusk | `#F59A52`, 3.1 | `#B7A58E` / `#6B5942`, 0.50 | `#D9A47C` | 180 → 2500 m | 1.00 | `#5A5868` / `#C98A62` / `#F6C27A` |
| 06 Moonlit Night | `#B4C6DA`, 1.7 | `#6D8098` / `#47545F`, 1.20 | `#283A4C` | 70 → 640 m | 0.95 | `#101A28` / `#1C2A3A` / `#2E4256` |

Notes on the numbers:
- Fog amount in metres follows the sheet's visibility. Today's default fog
  far for Dawn is 620 m [measured]; Clear Dawn needs ~3.2 km to read as 10 km
  visibility with the L1 haze doing the soft work. The readability floor
  (fog far ≥ 320 m) stays for Rain/Storm/Dusk, where the sheet itself asks for
  250–480 m. This is a lead call — see §9.
- Misty Morning visibility 400 m is near the dusk preset today (480 m); the
  change is mostly light: flat sun (I ≈ 1.1), no long shadow, grey-cream fog.
- Storm keeps a floor of 250 m (sheet) instead of today's 0.32 × 620 ≈ 198 m.
- Moonlit Night visibility 2 km at fog layer 0.3 is patches, not a wall: clear
  far 640 m with soft low fog cards is the starting point.
- Six variants are **time of day × weather kind**, not six clock stops. Clock
  stays 0 dawn, 0.25 noon, 0.5 golden, 0.75 dusk, 1 night (`visual_grade.js:24`).
  Variant selection = `progress` + weather state. No new clock times.

### 2.4 Fog layers L1–L4 (sheet)

| Layer | Sheet amount | What it is | Game form |
|---|---|---|---|
| L1 valley haze | 0.15 | Far hills only | Sky/ridge wash: far ridge and horizon band take fog colour, plus a soft far ridge tint. No extra geometry. |
| L2 ground fog | 0.35 | Fields and low road | Instanced soft mist cards (8–24) low over fields and the road ahead, 0.6–2.0 m high, alpha ≤ 0.22. |
| L3 town mist | 0.60 | Mid-ground soft | Distance fog + a second card band at 40–140 m, plus the existing water mist. |
| L4 dense fog | 0.85+ | Stealth / storm | Distance fog close + stronger card alpha (≤ 0.34) + fog colour grey. |

Test: in Misty Morning a card sits at the road surface at 8–20 m and the
white line fades into it at 200 m. In Storm the far ridge is gone past 250 m.
No card shows a hard rectangle or crosses through a wall.

### 2.5 Cloud shape library (sheet)

Six shapes, all drawable in the one existing canvas atlas + billboard pool:
Stratocumulus (Dawn / Night), Cumulus humilis (Clear Day), Cumulus congestus
(Gathering), Cumulus nimbus (Storm), Altostratus (Overcast), Cirrus (Dusk /
High). Plus a **virga** curtain under congestus in variant 03.
Cloud colour per variant: tops from cream paper `#F2EAD8`, undersides toward
slate `#5B6566`; at stadium/dusk, lit rims from `#F6C27A` toward burnt umber
`#A65A3A`; at night, tops slate-navy `#2A3A48`, undersides night ink
`#1E2A38` with the moon behind them.

Test: Clear Dawn has 3–5 small cumulus humilis low and one cirrus streak; Misty
Morning has **no cloud shapes**, only a flat stratocumulus blanket; Gathering
has one tall congestus bank west with virga under it; Storm is fully covered
with a running nimbus wall; Golden Dusk has warm cirrus and alto streaks with
sun on the horizon; Night has pale lit stratocumulus patches around the moon.
No variant looks like the same 8 sprites tinted differently.

### 2.6 Sun and moon path (sheet, west view)

- Dawn 06:10: sun low east, off-frame behind the camera left. Glow on the left
  horizon, long shadows toward the camera right.
- Noon 12:30: sun high south (off-frame in the locked view).
- Golden Dusk 18:40–19:50: sun low west, full disc on the horizon, long
  shadows toward camera.
- Moon ~22:00 high NW, waxing crescent; path offset +18° from the sun arc.
- Horizon geometry stays locked. Only sky/light change.

Test: the sun glow in Dawn sits on the left edge; in Golden Dusk the disk sits
on the horizon centre-right; the crescent moon is high left in Night. Ground
shadows point the right way in the locked capture.

### 2.7 Night raid look (ENV_04 sheet)

- Moon key cool, fog cool sage `#8A9B8B`, low fog layer at the road approach.
- Floodlight at the gate: warm 3000 K `#F5D9A0` pool on the ground with a hard
  shadow, cone card from the lamp head, board and fence silhouettes in front.
- Raider flashlight cones, raider group of 2–4 read as dark hooded silhouettes.
- Boarded house: cream base `#E8DFC8`, dark boarded windows, one warm interior
  glow gap; rust `#B15E3A` and weathered wood `#8C7A64` accents.
- Road: wet asphalt `#3A4448`, weak wet reflection of the warm pools and the
  moon.

Test: 390×844 night raid frame shows the warm gate pool, two cool cones, lit
board gaps, and a warm streak on the road under the floodlight. A raider
silhouette is still readable against the fog at 12 m. The player remains the
brightest near figure.

---

## 3. Gap table

| Ref feature | Game has now | Missing / weak | Slice |
|---|---|---|---|
| Six named variants with light, fog, visibility, mood | 5 TOD presets × 4 weather kinds; weather only scales fog and sun | Named variant table; Cloud cover drives sky; time × weather selection; Clear/Golden far visibility | S1 |
| Paper sky wash, soft top, wet underside | 3-stop shader + 2 sine streaks; 8 soft daubs | Wash texture / atlas with layered watercolor shapes; paper tooth in sky; no banding at 390 px | S1, S2 |
| Cloud shape library (6 shapes) + virga | 1 daub texture, 8 identical sprites, same all variants | 6 shape cells in one atlas; per-variant layout and count; virga curtain; `cloudCover` input | S2 |
| Cloud bank on the right, sunrise left (key art) | Even ring around horizon | Locked-view layout: west bank, warm left rim, open right | S2 |
| Birds | None | 2–3 small bird flecks in clear/golden variants | S2 |
| Sky visible on a phone | Q0 hides all clouds, stars, moon | A 2–3 cloud phone tier (one draw call) | S2 |
| Sun/moon path | preset `sunPos`; moon fixed `[0.18,0.14,-0.97]` | Sheet path: dawn left glow, noon high south, dusk horizon west, moon high NW +18°; crescent | S1 |
| Fog layers L1–L4 | One linear fog; mist cards on water only | L1 ridge wash, L2 field/road ground fog, L3 town mist, L4 dense storm fog; patchy night fog | S3 |
| Valley mist and ground mist | None | Low instanced mist cards over fields, road and valley bowls | S3 |
| Misty Morning flat light | Dawn sun 2.70 golden, shadows on | Flat diffused variant; sun dim, soft shadow | S1 |
| Overgrown grass, wildflowers, ragged shoulders | Two clump kinds, tidy placement; flowers separate | Sage/moss/umber palette match; taller clumps at road edge; white wildflower drifts; ragged road/grass edge | S4 |
| Road wear, rust, ink edge along asphalt | Procedural asphalt texture; crack grass ≥ 1.7 m off centre | Edge wear strip along road ribbon (paint only), rust streak decals on boards and poles | S4 |
| Wet road, puddles, wet specular (Storm, Night) | Grade sheen only | Wet road darkening + warm/ moon streak under lamps, puddle patches, storm specular | S5, S7 |
| Rain: slant, shaft, colour per variant | 900 constant pale lines, vertical | Slant from `windBoost`; per-variant opacity/colour; rain shaft curtain from cloud base; roof/surface splash | S5 |
| Storm: lightning + thunder | Flash 0.5, min 20 s, thunder delay | Good. Add sky flash shape (flash lights sky and fog, not flat) and wet ground response | S5 |
| Comic VFX: impact, dust, muzzle, campfire smoke, rain splash | All present in `comic_sprites.js`; some double-emitted with `vfx.js` | Tune to the sheet daub style; one owner per event; sheet-sized sizes at 390 px; campfire smoke colour at night | S6 |
| Night raid: floodlight pool + hard shadow at gate | Lamp cards + campfire halo only; no floodlight | Floodlight pool, cone, hard shadow card, flicker | S7 |
| Night raid: raider flashlight cones, silhouettes | Raider logic only (`night_raid.js` has no visuals) | Two-card cool cones, raider rim/backlight | S7 |
| Night raid: boarded-window glow, cream facade | No interior glow in the world | Warm gap cards behind boards at the base house | S7 |
| Phone screen pass (ink edge + paper + wash grade) | Phones boot at Q0 = no post | One cheap composite at Q1 for phones: luma ink, paper, vignette, variant grade; no prepass, no bloom | S8 |
| Screen pass value bands / watercolor grade | Filmic ACES + warm/cool tint + ink 0.45 | Soft value bands matched to §2.2; exposure and shadow lift tuned per variant | S8 |
| Ink look on phones | `comic_look.js` only via Noir, capped Q1 | Default phone path gets the same ink-and-paper language without Noir | S8 |

---

## 4. Build slices (ordered)

Order: cheap wins first (S1, S2, S3, S4, S6, S5), heavy last (S7, S8).
One agent per slice, one slice at a time where files overlap. `game.js` is
shared by S1, S2, S3, S5, S6, S7 and S8: keep each slice's `game.js` edit to
new call sites plus wiring, and land one at a time.

**Shared flame-keeping rules for every slice**
- New work stays behind the existing module pattern (`try { ... } catch`,
  record `window.__rsw.visualError`), and every new effect has `setQuality`.
- No new external assets. Procedural canvas or vertex data only.
- No new collision, no save-key change, no data/world edit.
- `window.__rsw.atmosphere.force({ progress, rain, storm })` stays the QA
  probe; each slice adds its numbers there.
- Every slice asks for a 390×844 screenshot and a `__rsw` probe print in the
  report. No "I changed it" without a capture.

### S1 — Variant table, sun/moon path, sky looks (cheap; data only)

Goal: six named variants exist as data and can be forced on a phone.
Scope: new `web/atmosphere_variants.js` (pure data + variant selection from
progress + weather state + zone); `web/visual_grade.js`, `visual_atmosphere.js`
read the numbers in §2.3 from it. No new meshes, no new passes.
- Data shape:
  `VARIANTS = { clearDawn: { name, clock, weather: ['clear'], sun, sunI, hemiSky, hemiGround, hemiI, fog, fogNear, fogFar, exposure, skyTop, skyMid, skyHorizon, cloudSet, cloudCount, starOpacity, moonOpacity, fogAmount, visibilityM, layers: ['L1'] }, ... }`
  for the six ids: `clearDawn`, `mistyMorning`, `gathering`, `storm`,
  `goldenDusk`, `moonlitNight`. `pickVariant(progress, weatherState)` returns
  one id and never jumps: reuse the weather gather + rate smoothing.
- Sun/moon path: dawn glow left, noon high south, dusk horizon west, moon high
  NW; light direction from the sheet. Keep all horizon geometry untouched.
- `window.__rsw.atmosphere.variant` prints the active id, fog, far, exposure,
  cloud cover, layer list. `force({ variant: 'storm' })` works.
- `applyVisualQuality` unchanged.

Done bar (390×844): the T button, `force()`, and a fresh survival day at
dawn/morning/afternoon/dusk/night each hit the right variant. Captures of 01,
02, 04, 05, 06 show the §2.3 fog far to ±10%. Clear Dawn shows the left glow
and long shadows right; Golden Dusk shows the disc on the horizon; Night shows
the moon high left. No NaN, no console error, `__rsw.visualError` empty.
Existing `tests/js/visual_grade_test.mjs`, `night_ramp_test.mjs` pass.

Risk: raising fog far from 620 m to 3.2 km exposes weak far geometry (pop-in,
flat ridge). Mitigation: L1 haze colour band and far-ridge wash come first
(S1 sets ridge colour in the dome; S3 adds the wash). Keep the 320 m floor.

### S2 — Watercolor cloud sky, cloud cover, virga, birds (cheap–mid)

Goal: the sky reads as a painted watercolor cloud bank, not 8 soft blobs, and
it responds to weather.
Scope: `web/visual_atmosphere.js` mostly; `game.js` passes `weatherState.cloudCover`
into `atmosphere.update()` or `setWeather()`.
- One 512×512 canvas atlas: 4×2 cells, 6 cloud shapes from §2.5 (stratocumulus,
cumulus humilis, cumulus congestus, cumulus nimbus, altostratus, cirrus) plus
one virga curtain cell, one soft wash/blank cell. Soft top, wet firm underside,
cream→slate shading. No hard cell edge (bleed each cell by 8 px).
- Cloud pool: keep the existing single `SpriteMaterial` + one atlas, grow to
  14 sprites max (Q2), 8 (Q1), **3 (Q0 phone)**. All sprites share one
  material = one draw call. Per-variant layout: west bank + open right for
  Clear Dawn and Gathering; full cover for Storm; blanket for Mist; warm cirrus
  for Golden; patches around the moon for Night.
- `cloudCover` 0..1 (weather) drives sprite visibility/opacity and the nimbus
  count. Storm 1.0 = 14 sprites incl. 5 nimbus.
- Virga: one card under the congestus bank, variant 03 only.
- Birds: one 5-bird `Points` or one 32×16 canvas sprite set, 2–3 flecks on a
  slow circle, clearDawn and goldenDusk only, Q1/Q2 only (off on Q0).
- Keep cloud sprites out of the depth prepass (existing hook).

Done bar (390×844): captures of the six variants in the locked view show the
§2.5 layout and no repeating identical cloud. Switching weather clear→storm
over time raises sprites smoothly (no pop) and `__rsw.atmosphere` reports
cloud count and cloudCover. Q0 phone capture shows 3 clouds. Draw calls on
Q0 phone capture +≤1. `vfx_fog_sky_test.mjs` passes.

Risk: extra translucent sky area = overdraw. Cap Q0 at 3 sprites and alpha
0.55; measure with the phone capture's frame time before/after.

### S3 — Fog layers L1–L4, valley and ground mist (cheap–mid)

Goal: layered mist like the key art and the L1–L4 guide; Clear Dawn stays
open, Misty Morning and Storm close in.
Scope: new `web/atmosphere_mist.js` (one instanced billboard pool, reuse the
comic/ambient pattern of injected THREE); `visual_grade.js` fog numbers from
S1; `visual_atmosphere.js` L1 ridge band; `game.js` wiring.
- L1: dome far-ridge wash — horizon band widens with `fogAmount`; far ridge
  geometry gets a fog-colour vertex wash from the grade (no new mesh).
- L2/L3/L4: one `InstancedMesh` of soft vertical-gradient mist cards,
  procedural 128×64 canvas, alpha ≤ 0.22 (L2/L3) / ≤ 0.34 (L4). Counts Q2 24 /
  Q1 12 / Q0 6. Wake around the player every 25 m (same rule as ambient_air
  water anchors); cards placed low over fields, road dips and valley bowls
  using the existing ground sampler; never on the driving line closer than
  6 m ahead; no card inside a building footprint.
- Variant patches: Night = 3–5 small low patches; Misty Morning = full L2+L3
  band; Storm = L2+L4 plus grey fog colour; Clear Dawn / Golden = L1 only.
- Keep existing water mist in `ambient_air.js` (do not duplicate).

Done bar (390×844): Misty Morning capture shows a low mist sheet across the
road at 8–20 m and the far town gone past ~200 m. Storm shows nothing past
~250 m. Clear Dawn shows crisp near road and soft far hills. No card shows a
quad edge or clips through a wall (walk the 1205 → 1295 route). Q0 phone pool
= 6 cards, draw calls +1. `ambient_air_test.mjs`, `mobile_crash_budget_test.mjs`
pass.

Risk: camera clipping through a card (grey flash). Mitigation: cards face
camera on yaw only, fade alpha within 3 m of the camera, never place within
6 m of player. Prove with a short ride capture.

### S4 — Overgrown grass, wildflowers, ragged road edge (cheap–mid)

Goal: heavy sage/moss grass with white wildflower drifts and a ragged,
rusty road edge, like the key art foreground.
Scope: `web/world_dressing.js` (palette and clump heights, edge bias already
exists at `generateGrassCell`), `web/overgrowth.js` (crack grass / edge moss
caps), `web/visual_dressing.js` (flowers), `web/surface_textures.js` (no new
maps unless needed).
- Palette: tall base `#465A4A`, mid `#5F6F5A`, tip `#8A9A7B` + dry tip `#A09468`
  (sheet sage/moss). Dry stays umber/sand.
- Clump shape: taller near road edge and ditch (scale 1.15–1.45 within 3 m of
  shoulder, 1.0 elsewhere); a third "wildflower" clump kind with 4–6 white/
  cream dots (same instanced mesh, no new texture) on shoulders and fence
  lines, ~15% of tall count. Caps: tall stays 360/600/900; fold the flower
  count inside the tall cap; dry stays 100/180/280.
- Ragged road edge: overgrowth crack grass and edge moss allowed closer at
  the shoulder only (≥ 0.6 m outside the painted white line, never inside
  the driving lane 1.7 m centreline rule stays for the lane). Paint-only
  wear strip on the road ribbon: a vertex-colour dark/cream edge band and
  rust-brown shoulder tint in `vfx_ground_tint`-style vertex data. No new
  draw call.
- Rust streaks: 4–6 reused pole/board rust decals only where an existing
  rust material already exists; no new atlas if avoidable.

Done bar (390×844): start-view capture shows tall sage grass above the road
edge, white flower drifts, and a soft ragged grass/asphalt edge; road lane and
yellow line unchanged and readable. Phone Q0 stats: tris ≤ 80,780, draw calls
not higher than today (capture `__rsw` stats before and after).
`overgrowth_test.mjs`, `world_dressing_test.mjs`, `vfx_grass_test.mjs` pass.

Risk: taller grass hides the road or skater. Mitigation: height cap 0.9 m
within 2 m of shoulder, none inside driving line; check the skater silhouette
at 390×844.

### S5 — Rain and storm teeth (cheap–mid)

Goal: storm rain reads as a slanted curtain with a shaft from the cloud base
and wet ground response, and each variant tints its own rain.
Scope: `web/rain_particles.js` (add slant + per-variant colour from data),
`game.js` rain render (one LineSegments), `web/weather_teeth.js` (splash
rate/colour, sky flash), `web/visual_grade.js` wet numbers.
- Rain: add wind slant from `windBoost` (drop x/z drift 0.35 × wind), colour
  and opacity per variant (Storm `#B9C4CC` 0.62, Gathering light `#C7D3D8`
  0.35, Night `#7E8FA0` 0.40). Keep 900 cap; Q0 cap 360 drops. One draw call.
- Rain shaft: one tall curved translucent card (or two) under the nimbus base
  at 120–220 m, alpha 0.18, only when `rainRate > 0.4`. One draw call.
- Surface splash: keep `weather_teeth` + `comicSprites.rainSplashes`; add
  splash size/density on the road vs grass difference (already sampled).
- Storm flash: flash brightens sky uniform and fog, not only exposure/hemi;
  flash envelope unchanged (peak 0.5, 20 s floor).
- Wet ground: in Storm wetGrade adds a darker road tint and a wet-seam line
  on the road ribbon (vertex colour, no new pass); puddles wait for S7.

Done bar (390×844): storm capture shows slanted streaks, a grey shaft under
the cloud wall, splash rings on the road, and a visibly darker/wetter road.
Light rain shows thin streaks and no shaft. Night rain is dim blue-grey, not
white. Q0 phone: 1 rain draw call + shaft off. `vfx_particles_test.mjs`,
`weather_teeth_test.mjs`, `rain` tests pass.

Risk: line streaks at 390 px look like noise; fade streak opacity with
`rainRate` and cap 360 on phone. Prove with a held storm capture.

### S6 — Comic VFX polish and single ownership (cheap)

Goal: impact, dust, muzzle, campfire smoke and rain splash match the sheet's
daub style and fire once per event.
Scope: `web/comic_sprites.js` (sizes, tints, shapes), `game.js` event call
sites, `web/vfx.js` (turn off the doubled emit where both fire).
- Remove double emission: bail (`game.js:1082`), landing, footsteps, rain
  splash — one owner per event. Keep `vfx.js` for the physics extras that
  have no comic sprite (gravel, streaks, ring).
- Sizes at 390 px: impact star 0.9–1.3 m, landing dust ring 0.7–1.1 m,
  muzzle flash 0.45 m + 5 sparks, campfire smoke 1.2–1.8 m per puff at
  rate ≤ 6/s, rain splash 0.12–0.22 m.
- Tints per variant: day puffs warm sand `#E8D9C3`; night smoke slate
  `#5B6566` with warm `#F5D9A0` embers; storm dust dark `#3D403C`.
- Campfire smoke: use the existing `fireSmoke`/`fireEmbers` handles for the
  nearest two fires (already selected at `game.js:1202`); no new emitters.
- Pool caps stay 180/420/900; every kind shows at Q0.

Done bar (390×844): a bail, a landing, one gun shot, one campfire and a rain
shower each show exactly one sprite set (count via `__rsw.comicVfx()` and
`__rsw.vfx()` before/after). Night smoke reads slate, day dust reads sand.
No draw-call increase (still 1 sprite draw). `vfx_comic_sprites_test.mjs`,
vfx particle and integration tests pass.

### S7 — Night raid lighting and Moonlit Night (heavy)

Goal: the ENV_04 night raid look on the base house and gate, and a Moonlit
Night variant that reads as "still, exposed, listen closely".
Scope: new `web/raid_light_cards.js` or extend `visual_lighting.js`; wiring in
`game.js` at the base-house site and `night_raid.js` adapter (logic module
stays pure, no THREE import there).
- Floodlight at the gate: one ground pool quad (warm `#F5D9A0`, 3000 K look),
  one cone card from the lamp head, one hard shadow wedge card under fence
  posts, flicker ≤ 4% at 1.3 Hz. 3 cards, 2 draw calls in one instanced
  batch if possible.
- Raider flashlights: up to 4 cool cones (`#DCE6F2`, alpha 0.35) from raider
  heads toward the gate; reuse one instanced cone mesh. Silhouette rim via
  the existing night grade (no new light).
- Boarded-window interior glow: 2–4 warm gap cards behind the base house
  boards, hidden at day. One instanced mesh.
- Road: wet asphalt `#3A4448` + a weak warm streak under the gate pool and a
  cool streak under the moon on the road ribbon (vertex colour / existing
  material, no planar reflection).
- Low fog sheet at the road approach: reuse S3 mist pool with Night patch
  setting (no second pool).
- Moonlit Night variant: fog colour `#283A4C` → sage fog `#8A9B8B` near the
  ground, moon NW +18°, crescent shape on the moon sprite (alpha cut in the
  existing moon canvas, one texture), 3–5 low L2 patches.
- Phone: cards stay at Q0 (max 8 flood/lamp/cone cards); no real lights added;
  no reflection pass.

Done bar (390×844): night raid capture shows the warm gate pool with board
and fence silhouettes, 2–4 cool flashlight cones, 2–4 warm window gaps, a
warm streak on the road, low mist, and raiders readable as hooded silhouettes
at 12–16 m. Moonlit Night capture shows the crescent high left and cool sage
low fog. Player stays the brightest near figure. Phone capture unchanged or
lower draw calls than today. `night_raid_test` scripts and
`night_ramp_test.mjs` pass.

Risk: raid becomes unreadable or skull-fog too dark. Mitigation: keep the
player rim and road floor; every card ≤ alpha 0.45; check the night raid
black-white capture. The raid logic does not change.

### S8 — Cheap phone screen pass (heavy; last)

Goal: the ink-and-paper look reaches a phone with one composite pass, no
prepass, no bloom targets.
Scope: `web/visual_post.js` (or a small `phone_post` mode inside it),
`game.js` governor (`visualQualityLevel`), `web/visual_grade.js` grade tint.
- Phone Q1 path (desktop Q1 uses it too): scene → one HDR target → **one**
  composite to screen. In the composite: exposure, ACES, §2.3 grade,
  luma-only ink edge (existing Q1 ink math), soft value bands (4 bands,
  softness 0.75, never on the player or HUD), screen-fixed paper tooth,
  vignette, dither. No depth texture, no normal prepass, no bright/blur
  passes, no MSAA, no grain animation.
- Rendering resolution: keep the existing pixel-ratio steps; at 390×844
  CSS × dpr 3 the composite runs at the throttled buffer, not 3×.
- Phone Q0 stays a true off path (only when the governor has shed twice).
  Phones boot at Q1 for post only if the S8 frame-time check passes on the
  iPhone test device; otherwise they stay Q0 and S8 is desktop-only until a
  cheaper variant is measured.
- Governor: post is the second thing shed, after atmosphere (`atmosphereShed`
  stays first).
- Value bands: match §2.2; the far horizon band gets no ink.

Done bar (390×844): phone capture shows visible ink on near poles, roofs,
boards and skater, a paper tooth, no ink on the far horizon, and the road and
HUD text still crisp. Frame time on the iPhone test device and the weak Intel
laptop: median within 10% of today's capture on the same route and same
variant, p95 ≤ 33 ms (30 fps floor) on the Intel laptop. If either misses,
ship it desktop-only and report the numbers. `vfx_screen_pass_test.mjs`,
`vfx_fog_sky_test.mjs`, `noir_toggle_test.mjs`, `visual_grade_test.mjs` pass.

Risk: fill rate. One full-screen composite at phone resolution is cheap on an
iPhone and can be heavy on a weak Intel iGPU at 2× dpr. Mitigation: measure
both; keep the pixel-ratio governor; no second full-screen target.

---

## 5. Phone budget per effect

Targets: iPhone (Safari WebGL2, A15 or newer) and a weak Intel laptop iGPU.
Smooth = median frame ≤ 16.7 ms where the route held it before, never over
33 ms at p95; thermal test on the phone: minute 1 vs minute 10 within 15%.
The budget is split as a ceiling per added effect relative to today's Q0
phone (direct render, 240 m view radius, 80,766 tris, shadow map 1024).

| Effect | Draw calls added | Extra passes | Fill rate | Q0 phone | Notes |
|---|---|---|---|---|---|
| Sky dome (today) | 1 | 0 | 0.35 screen | on | gradient + dither only |
| Cloud atlas pool (S2) | 0–1 (one material, 3 sprites) | 0 | 3 × ≤ 0.12 screen | 3 sprites | Q1 8, Q2 14 |
| Stars (today) | 1 | 0 | points ≤ 0.01 | **off** | 0 on Q0 |
| Moon + glow (S7) | 1–2 | 0 | 2 × ≤ 0.02 | on at Night | crescent is an alpha cut in the existing texture |
| Sun glow (today) | 1 | 0 | ≤ 0.03 | **off** | 0 on Q0 today; keep off or 1 card |
| Birds (S2) | 1 | 0 | ≤ 0.002 | **off** | 5 points |
| Mist cards L1–L4 (S3) | 1 (instanced) | 0 | 6 cards × ≤ 0.06 screen | 6 cards | Q1 12, Q2 24; alpha ≤ 0.22–0.34; fade at 3 m |
| Rain lines (today) | 1 | 0 | ≤ 0.01 | 360 drops | 900 desktop |
| Rain shaft card (S5) | 1 | 0 | ≤ 0.10 | **off** | only `rainRate > 0.4`; 1 card at 120–220 m |
| Splash rings + debris (today) | 2 (rings from comic pool) | 0 | ≤ 0.01 | on | 220 fallback hidden when comic sprites exist |
| Comic sprites (today) | 1 | 0 | ≤ 0.04 | 180 sprites | 420 Q1, 900 Q2 |
| Physics VFX pool (today) | up to 4 | 0 | ≤ 0.03 | 360 particles | 900 Q1/Q2 |
| Ambient air (today) | 1 | 0 | ≤ 0.03 | 60 cards | 150 Q1, 250 Q2 |
| Night lamp cards (today) | 2 | 0 | ≤ 0.04 | on | 64-card cap |
| Raid cards: flood pool, cone, shadow wedge, 4 flashlight cones, 2–4 window gaps (S7) | 1–2 instanced | 0 | ≤ 8 cards × 0.04 | on, ≤ 8 cards | no real lights, no reflection pass |
| Graphic Black shafts (today) | 1 instanced | 0 | ≤ 0.05 | 2 cards | 3 Q1, 4 Q2 |
| Wet road streak (S5/S7) | 0 | 0 | 0 | on | vertex colour / paint only |
| Phone post composite (S8) | 1 full-screen | **1** | 1 × 0.8 screen (one texture set: scene + paper) | **only if measured** | Q0 off; no prepass, no bloom, no MSAA, no depth texture |
| Default post on desktop Q2 (today) | 3 full-screen | 4 (deep prepass, bright, blur h, blur v) | ~3.5 screen | never | desktop only |
| Comic look prepass (Noir, today) | 1 full-scene prepass | 4–5 | > 3 screen | never | capped Q1 everywhere; unchanged |
| Real extra Point/SpotLight | 0 draws, but per-fragment cost on every lit material | 0 | unbounded | **forbidden** | all light is cards + grade |
| Volumetric / ray-march fog | — | — | full screen | **forbidden** | no SSAO, SSR, volumetric pass on phones |

Hard rules:
- **Stay off on phones (Q0/Q1):** normal+depth ink prepass, bloom bright/blur
  targets, MSAA on the HDR target, real shadow-map size raises (512 on
  Q0 → 1024 max on Q1), planar reflections for water or wet road, per-pixel
  3D noise clouds, animated full-res film grain, extra real lights, SSAO/SSR,
  any second full-screen target, birds, sun glow sprite, rain shaft card.
- Total added draw calls over today's phone Q0 frame across S1–S8: **≤ 6**
  (cloud 1, mist 1, shaft 0 on phone, raid cards 2, post 1, spare 1).
- Fill-rate ceiling added on phone Q0: **≤ 0.35 screen total** (clouds 0.36
  worst with 3 sprites is the one line to measure; cut to 2 sprites if over).
- Every module's caps still drop with `applyVisualQuality`; atmosphere and
  mist are shed before post (`atmosphereShed` stays first).
- Governor truth: a phone today starts at Q0 with post off; S8 only changes
  that if the measurement in S8's done bar passes.
- Measure with `window.__rsw` probes and the existing mobile perf audit, on
  the same route and variant before/after. Numbers, not adjectives.

---

## 6. What to leave alone

- **Models and Blender.** No GLB rebuild, no `.blend`, no `models/` edits,
  no `scripts/build_*.py`, no Blender calls. New art is procedural canvas /
  vertex data in `web/` only.
- **Story slices.** `story_state.js`, `story_actors.js`, story objectives and
  dialogue in `game.js` are not touched.
- **Map data.** No edits under `data/world/` or `data/game/`.
- **Save key.** `survival_save.js` key and profile shape stay unchanged. New
  settings (if any) need an explicit owner call.
- **Skater files.** `skater_three.js`, `skater_three_test.mjs`, rider motion,
  player look, and the recent skater preview are off limits.
- **Other PRs.** Do not edit files owned by an open PR; rebase on
  `feat/rogersville-skate-world` if it moves.
- **Horizon layout.** The weather sheet says: "Do not change horizon
  geometry without ENV lead approval". Ridge, hills, trees line, town
  silhouette positions and camera stay as they are. Sky colour, light
  direction, cards and fog only.
- **Existing mechanics.** Weather seeding, rain rate easing, dread, night
  raid logic, siege, day clock, loot. The look reads their state; it does not
  change it.

---

## 7. Risks and how each slice proves it did not happen

| Risk | What can go wrong | How the slice proves it did not |
|---|---|---|
| Unreadable road or skater | Mist cards or ink cover the lane or the player; dark storm hides the road edge; tall grass hides wheels | S3: lane clear with no card within 6 m; S4: skater silhouette check at 390×844; S5: white/yellow line readable in storm; S8: grayscale check that the player and road stay in the dark band with an outline |
| Unreadable raiders at night | Fog too thick, cones blow out, warm cards swallow silhouettes | S7: 12–16 m silhouette capture; card alpha ≤ 0.45; grayscale capture |
| Slower on a phone | Fill-rate from sky/mist/post, memory from extra targets, triangle growth from grass | S2/S3/S8: same-route frame time before/after on the iPhone and weak Intel laptop; caps table in §5; `mobile_crash_budget_test.mjs` and mobile perf audit pass; tris ≤ 80,780 |
| Thermal drop on a long session | Post or mist runs every frame with heavy alpha | S8: minute 1 vs minute 10 frame time on the iPhone within 15%; else desktop-only |
| Pop / hard pop-in at distance | Longer fog far shows cheap far geometry and stream-in; cloud count flips | S1: far-ridge wash before raising fog far; S2: cloud count driven by gather, no step; S3: fog near/far move with the existing 6 s tau |
| Banding in sky | More subtle gradient at 390 px | S1/S2: dither stays; capture at 390 px; grayscale band check |
| Photosensitivity | Lightning + ink flash stacked | S5: flash peak 0.5, min interval 20 s, single decay tail; no added full-screen flashes; the existing flash envelope tests stay green |
| Motion sickness / input lag | More camera-coupled motion or hit stop | No slice adds camera shake or hit stop. S6 keeps `game_juice` as the only shake owner, reduced-motion honoured |
| Unreadable HUD | Post ink/paper over text; vignette too strong | S8: composite runs under the DOM HUD; caption with HUD on; vignette clamp 0.36 stays |
| Cloud quad / ink rim artifacts | Billboards outlined by the ink prepass | S2: clouds stay in the existing prepass-hide hook; depth edge check at Q2 |
| Duplicate or doubled FX | Two pools firing the same event; wasted fills | S6: before/after `__rsw.comicVfx()` and `__rsw.vfx()` counts for bail, landing, step, shoot, splash |
| Merge collisions | Slices all touch `game.js` and `visual_grade.js` | One slice at a time where files overlap; each slice's `game.js` diff is wiring only; rebase on the base branch before PR |
| Save / story regressions | A look change touches profile or story flags | No slice edits `survival_save.js`, story modules, or `data/world/`. Existing tests stay green |
| Colour drift across PRs | Each slice picks its own palette | All palettes read from §2.1 and the S1 variant table; one place to change |

---

## 8. Decision log

| # | Decision | Why | Evidence | Result |
|---|---|---|---|---|
| D1 | Six variants = time of day × weather kind, not six clock stops | The game clock is 5 stops shared with day length, sleep and save; the sheet's six are named weather/light states on one view | `visual_grade.js:24`, `DAY_LENGTH_DEATH.md` day table, sheet panels 01–06 | Proposed; needs jesce OK |
| D2 | Replace the missing `roger-vfx-atmosphere-plan.md` with this doc | Code comments cite a plan that is not in the repo | `weather_teeth.js:3`, no file found by name | Done in this doc |
| D3 | Do not copy the sky ref sheets into `refs/` | Sheets are on the brief only; repo refs are model sheets. Copying art is an owner call; the plan works from the brief | `refs/` listing | Open for jesce |
| D4 | Keep the default filmic post; `comic_look.js` stays behind Noir | Noir is user-facing and capped Q1; replacing the default look is a bigger call than this plan should make | `game.js:938–947`, `comic_look.js:44–49` | Proposed |
| D5 | Phones get one composite pass only if measured | Phones boot at Q0 today; a default post on a phone is the largest single risk to frame time and thermal | `game.js:4746–4754` | Proposed; S8 gates on numbers |
| D6 | No new real lights, no extra full-screen targets, no planar reflections | Per-fragment light cost hits every lit material; fill rate is the phone limit | `performance-optimization` notes, §5 budget | Locked for this plan |
| D7 | Raise Clear Dawn / Golden / Gathering fog far toward the sheet (3.2 / 2.5 / 1.9 km) but keep the 320 m floor | Sheet visibility 10 / 8 / 6 km vs today 620–700 m; the floor protects readability in storm and night | `visual_grade.js:170–175`, `comic_look`/`visual_grade` layout notes | Needs jesce OK (see §9) |
| D8 | Horizon geometry locked | Sheet dev note and brief | Sky & weather sheet | Locked |
| D9 | One owner per event particle before adding more | Bail/landing/step fire both `vfx.js` and `comic_sprites.js` | `game.js:1082–1110` | S6 |
| D10 | Slice order: data → sky → mist → ground → VFX → rain → night raid → phone post | Cheap wins and shared data first; heaviest and riskiest last so earlier slices are useful even if S7/S8 slip | `pstack-agent-direction` | Locked |

---

## 9. Skills used and how

- **pstack-agent-direction** — this doc is a slice brief set: goal, exact
  scope per slice, file list first, how to verify, what to report (PASS /
  ISSUES / BLOCKED with a capture and probe numbers). Claims tagged
  measured / inferred / judgment. Decision log in §8. One writer per file.
- **game-feel** — S6 uses the tier table (small / medium / large) to decide
  which events get a sprite burst and which get a tick only; one owner per
  effect so a hit does not double; no shake or hit-stop added; keep effects
  off collision bodies; reduced-motion respected.
- **gamedev-craft-visual-readability** — §2.2 value bands, one meaning per
  warm/cool colour, ink kept off the far horizon, danger colour reserved,
  player kept the brightest near figure at night, grayscale proof per slice,
  and the `390×844` normal-scale capture with the HUD present.
- **performance-optimization** — §5 budget: turn the look into numbers per
  effect (draw calls, passes, fill rate, caps), same-route before/after
  frame time, p95, thermal minute 1 vs minute 10, phone-safe off list,
  and pool caps instead of per-frame allocation.

---

## 10. Open questions for jesce

1. **Clear Dawn / Golden Dusk / Gathering visibility.** OK to raise fog far
   from ~620 m to 1.9–3.2 km (with L1 haze) so Clear Dawn reads as an open
   morning like the sheet? This is the biggest single visual change from
   today.
2. **Default look vs Noir.** Does the default filmic post stay the shipped
   everyday look, with the sheet's ink-and-watercolor coming through it (this
   plan), or should `comic_look.js` replace it?
3. **Phone post.** OK for phones to run one composite pass (ink + paper) if
   the S8 measurement holds on a real iPhone? If not, phones stay on the
   direct look and S8 goes desktop-only.
4. **Ref copies.** Should the sky/weather and night-raid sheets be added to
   `refs/` (or concept art under its existing licence rules) so slices can
   compare against them locally?
5. **Night raid lighting ownership.** Is `web/raid_light_cards.js` a new
   module (plan default) or part of `visual_lighting.js`? Other PRs touch
   `night_raid.js` and `siege.js`.

---

## 11. First slice I would build

**S1 — Variant table, sun/moon path, sky looks.** It is data and wiring in
three files, needs no new meshes or passes, and every later slice (sky, mist,
rain, night raid, phone post) reads its numbers. It also gives the owner six
named captures to approve before anyone builds geometry.

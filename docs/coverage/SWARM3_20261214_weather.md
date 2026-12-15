# SWARM3 2026-12-14 — Weather + Time systems design (cloud/light)

Scope: design only. No code, Blender, render, asset, or phone work. New
visuals specified only as procedural/synth (no new asset files). Sources:
`web/daynight.js`, `web/game.js` (renderer/fog, `VEH`, `TOD_PRESETS`,
`update()`, governor, audio synth, night swarm, survival cycle),
`web/base.js`, `web/survival_hud.js`, `SWARM_20261214_perf.md`,
`SWARM2_20261214_perf_spike.md`. HEAD per dispatch: `9a35bbd`.

Evidence labels: **[C]** code-evident in HEAD · **[M]** measured earlier ·
**[T]** proposed target/threshold, owner ratifies · **[U]** unknown.

## 0. Verdict

**GO, phased — fog, wind, and rain-as-lines are WebGL-cheap; true heat-haze
is not.** Ship S = visual+audio+sight weather with zero gameplay penalty,
M = wetness/grip + Hollow senses + water utility (three dependent systems
that do not exist yet and must not be promised early), L = reflections,
splashes, and a real haze post-process only if phone headroom is proven.

Weather is **one multiplier layer composed after day/night**, never a second
writer of `scene.fog`/sun/exposure. Gameplay effects (grip) are
**survival-only**; timed/free skate gets visuals+audio only, so scoring
stays comparable run-to-run.

## 1. What exists today [C]

| Piece | State |
|---|---|
| `web/daynight.js` (171 lines) | 5 keys Dawn→Night (p 0/.25/.5/.75/1) lerping sun, hemi, fog near/far, sky tint, exposure. Caller owns clock via `setProgress(t)`; `update()` only trails the sun to the player. No weather, wetness, wind, or temperature state. |
| `game.js` TOD (`TOD_PRESETS`, `applyTimeOfDay` :5287) | A **second, instant** writer of the same sun/hemi/fog/sky/exposure (duplicate of daynight's 4 daylight keys) for photo mode / `T` key. Two fog writers already; weather must not become a third. |
| Survival clock | Wall-clock `survival.cycle`, day length 240 s (D1) / 210 s (D2–4) / 120 s (D5+) [C :98-106]; `setProgress` called per frame (:6455), **paused in build mode** (:6420). Weather clock must inherit exactly this pause behaviour. |
| Night threshold | `SWARM_NIGHT_AT = 0.8`; Hollow spawn 24–38 m ring, chase the player vector directly, contact hit 1.35 m [C :6757-6825]. **No sight, hearing, cone, or LOS anywhere** — Hollow always know where you are. |
| Skate physics | One static row per vehicle in `VEH` (:196-223): `accel/brake/drag/turn`. `update()` consumes them at brake/drag (:6203-6208), turn+carve scrub (:6219-6225), manual balance noise (:6266-6271), grind lock-on (:6365-6411). No surface/grip variable exists — one multiplier hook serves all. |
| Needs | `hunger/thirst` init 80, displayed, **never decay** (grep: no decrement in `web/*.js`) [C]. `stamina` does drain/regen (:6172-6176). `water_collector` is a visual base piece only [C `base.js:133`]; inventory `water` exists via scavenging. |
| Audio | Fully synth [C :5575-5721]: one shared noise buffer, persistent `loopNoise` chains gain-managed per frame in `rollSound()`. Rain/wind = two more chains in the same pattern, no assets. |
| Renderer/governor | WebGL, MSAA on, coarse-pointer PR cap 1.5, PCFSoft 1024² shadows, `Fog(260,1500)`, far 6000, sky sphere r2600 `fog:false` [C :258-293]. Governor: <28 fps for 4 s → step PR [init→1.5→1.25→1] → shadows off last [C :2176-2223]. Shared proof bar on phone: **≥50 fps median** on a fixed route [M `SWARM_20261214_perf.md:102-107`]; no post-processing before that budget is met [M ibid:137-138]. |

## 2. Glossary (6)

1. **WX state** — the single per-frame weather object
   `{rain 0–1, windX, windZ, heat 0–1, gust}` owned by a future
   `weather.js`, seeded per survival day. The only weather writer.
2. **Wetness** — 0 (dry) → 1 (soaked) surface state. Rises fast in rain,
   dries slowly (slower at night, faster at hot noon). Drives grip and
   (in M) water yield. Lags rain deliberately so a 5 s shower matters less
   than a front.
3. **GripMult** — per-category multiplier set (brake/turn/drag/accel)
   derived from wetness, clamped ≥ 0.6. Applied once per frame where
   `VEH` values are read.
4. **SightMult** — multiplier on day/night fog far (and, in M, Hollow
   detection radius). Floor: effective fog far never below ~120 m.
5. **Concealment** — combined fog + rain + wind masking applied to Hollow
   senses. **Not stealth until M adds senses** (see §5 risk 1).
6. **Heat** — 0–1 midday index (clear noon ≈ 1, night/rain ≈ 0). Drives
   fake haze in S; thirst-rate multiplier in M, once a thirst tick exists.

## 3. Feasibility per effect

| Effect | Procedural method | WebGL cost | Gameplay hook | Verdict |
|---|---|---|---|---|
| **Fog boost** | Compose `fogFar *= SightMult`, warm/grey the fog colour, after daynight's write. Fog is already in every material shader. | **Zero** new draws/fill | Player sight range now; Hollow sight in M | **Cheap — S** |
| **Rain** | One `LineSegments` buffer (~1,200 drops × 2 verts), vertex-shader wrap by time uniform + wind slant, group follows player. No CPU per-drop update, no texture. | **Cheap**: 1 draw call, ~2.4 k verts vs ~1.7 M tris downtown [M]; small alpha fill | Wetness driver; sound mask (M); sight ×(1−0.25·rain) | **Cheap — S** (as lines). Per-drop CPU particles, splash rings, planar reflections: **not cheap — L/defer** |
| **Wind** | Numbers only: slants rain, gusts modulate audio + balance noise. No tree sway (instanced/merged static world cannot sway cheaply). | **Zero** | Lateral push, manual noise, hearing mask (M) | **Cheap — S visual/audio, M force** |
| **Heat haze (fake)** | Noon/golden: shrink fog far, warm fog colour, small exposure lift. Reads as distance shimmer at town scale. | **Zero** | Thirst rate (M only) | **Cheap — S** |
| **Heat haze (true)** | Refraction post pass (render target + fullscreen shader) | **Not cheap**: extra full-screen fill on a phone that already trips a <28 fps governor; perf lane bars post before 16.7 ms is met [M] | Same as fake | **Defer — L, gated on proven headroom** |
| **Overcast sky** | Sky material is a tinted sphere [C :289-293]; rain greys its tint + dims sun/hemi via composer | **Zero** | Sight | **Cheap — S** (no cloud mesh/shader) |
| **Lightning** (optional) | 1-frame sun-intensity spike + synth thunder (`noiseBurst` lowpass already exists [C :5636]) | **Zero** | None proposed | Cheap but **optional M**; needs flash/photosensitivity cap — not in S |

Wet-road look in S is exposure/sun dimming only. A global roughness change
would touch the merged vertex-colour world materials; per-surface wet
sheen is L work, not assumed here.

## 4. Gameplay effects (values are [T] proposals)

### 4.1 Skate grip — survival only, from wetness

Applied to the `VEH` reads in `update()`; airtime untouched (no contact,
no grip). At wetness = 1 [T]:

| Category | brake | turn | drag | other |
|---|---|---|---|---|
| skate/longboard | ×0.80 | ×0.85 | ×1.15 | carve scrub ×1.5, manual noise ×1.3 |
| bike/ebike | ×0.75 | ×0.88 | ×1.10 | — |
| car-category (incl. atv) | ×0.65 | ×0.90 | — | accel ×0.92 |

Wetness dynamics [T]: in full rain ≈ +0.05/s (soaked in ~20 s); drying
−0.01/s clear, ×1.5 at hot noon, ×0.6 at night. Grind entry thresholds and
scoring unchanged in S/M (wet-grind scoring is a defer, §7). The first
rain each day gets one HUD toast + wet icon — wet sliding must never read
as a bug.

### 4.2 Sight

`fogFar_eff = fogFar_daynight × SightMult`,
`SightMult = clamp(1 − 0.55·fogWx − 0.25·rain − 0.15·heatFake, floor≈120 m/fogFar)`.
Dawn ground-fog events (near 60–120 m) are the readable case. Minimap is
**not** fogged in S (separate consent decision). Readability floor: night +
rain + fog stacked must still show the road — exposure floor in composer.

### 4.3 Sound

S: two synth loop chains beside the existing ones [C :5596-5607] — rain
(bandpass noise, gain ≤ ~0.05 so roll feedback stays readable) and wind
(bandpass, gain/freq following gust). M adds masking: player noise radius
by type (skate quiet < bike < car loud) shrunk by rain/wind —
`hearR ×= (1 − 0.35·rain − 0.25·gust)`.

### 4.4 Hiding from Hollow — honest sequencing

Today hiding is impossible: Hollow spawn around the player and chase the
true vector [C]. Weather must not be sold as stealth until M lands a
minimal sense model: detection if `dist < detectR` where
`detectR = 28 m [T] × SightMult × hearMult`, hard floor 6 m (contact
sense, any weather), lose-target after 3 s beyond `detectR`, and spawn
ring/interval scaled by concealment so the player is not simply spawned
surrounded. Fog/rain then genuinely help twice: you see them late, they
detect you late. Until then, fog helps **only the player's** eyes.

### 4.5 Survival water utility — prerequisite honesty

Rain→water is attractive but rests on systems that are stubs: thirst never
drains, the collector yields nothing (§1). M therefore sequences: (1) a
needs tick (thirst drain, heat ×(1+0.5·heat)); (2) collector yield
+TBD water/min while raining, capped, banked at the base; (3) only then
claim rain as a water strategy. S ships the WX interface
(`wx.rain`, `wx.heat`) and changes no needs values.

### 4.6 Time/forecast

WX schedule seeded by survival day number (deterministic, reload-fair):
dawn fog common, afternoon convection rain, evening wind fronts [T
weights]; night rain is the hard case (Hollow + wet grip). Weather clock
pauses with the survival cycle (build mode) — never wall-clock.
Free skate/photo: WX tied to the TOD preset (Dawn=fog, Noon=clear/hot,
Golden=haze, Dusk=wind) for looks only. HUD shows one weather word+icon
beside the clock; dawn toast previews the day's front (same pattern as the
existing raid telegraph).

## 5. Top design risks

1. **The stealth lie.** Hollow have no senses [C]. Promising "hide in fog"
   before M's detect model ships breaks trust and balance (spawn ring
   ignores concealment). Mitigation: concealment marketed only from M;
   S copy says weather limits *your* sight.
2. **Three writers, one fog.** `TOD_PRESETS` instant-apply [C :5287] and
   `createDayNight` [C `daynight.js:93-125`] already both write fog/sun.
   Weather multiplying `scene.fog` per frame without a base snapshot
   compounds every frame. **Prerequisite:** composer reads a base snapshot
   (daynight needs a small readback of its current fog/sun/exposure) and
   is the sole final writer each frame. Unifying the two TOD paths is M
   hygiene, flagged not assumed.
3. **Wet = unfair/invisible.** Grip loss that reads as input lag or bail
   inflation will be reported as a bug. Caps (≥0.6), survival-only,
   first-rain toast/icon, and a probe-measurable braking-distance delta
   are required, not polish.
4. **Perf vs governor.** The phone already trips the governor without
   weather [M]. Rain must be the **first thing shed** (density 100→50→off)
   before pixel-ratio/shadow steps, cosmetic-only so shedding never
   changes gameplay. S must pass the ≥50 fps bar with rain on (§6).
   Fog shrinkage is *not* claimed as a saving — fogged pixels still shade.
5. **Fake utility.** Rain refilling a thirst meter that never drains, or
   a collector that yields nothing, is worse than no utility claim.
   Sequence per §4.5.
6. **Stacked unreadability.** Night (fogFar 750, low exposure [C
   `daynight.js:43-47`]) × fog event × rain can go black. Floors on fog
   far and exposure in the composer; photo mode gets weather-off.

## 6. Phased spec (S / M / L) with proof bars

Shared bar (all phases): owner's phone, Safari portrait 390×844, cold
load, fixed downtown route, HUD fps at 10/30/60 s — **median ≥50 fps, no
downward trend** [M bar]. Headless fps is never acceptance.

### S — visual + audio + sight (no penalties)

- `weather.js` beside `daynight.js`: seeded WX schedule, rain
  `LineSegments` (GPU-wrapped, follows player), fake haze, overcast tint.
- Composer: base snapshot → apply SightMult/overcast to fog, sun, hemi,
  sky, exposure; sole writer per frame. `daynight.js` gains a readback.
- Synth rain+wind chains in `rollSound()` pattern; HUD weather word/icon.
- Governor: rain density steps shed before PR/shadows; gameplay (none
  yet) unaffected.
- **Proof:** ≥50 fps bar **with heavy rain on** at downtown spawn + route;
  rain-on vs clear delta ≤3 fps median [T]; dawn-fog / noon-rain /
  dusk-wind screenshots readable; zero console errors; photo-mode weather
  reversible by `T` without fog fighting.

### M — gameplay (survival only)

- Wetness model + GripMult table (§4.1) at the `VEH` read sites;
  wind gust lateral force (grounded ≤1.2 m/s² skate/bike, air ≤2.0,
  car ≤0.3 [T]; announce via HUD arrow so pushes never feel random).
- Hollow sense v1 (§4.4) + hearing mask (§4.3); spawn scaled by
  concealment.
- Needs tick prerequisite, then heat thirst-rate + collector yield (§4.5).
- Unify TOD writers behind the composer; forecast dawn toast.
- **Proof:** probe A/B on `window.__rsw` — wet vs dry braking distance
  and turn radius measurably differ, dry unchanged; scripted Hollow
  detect/lose-target at fogged vs clear ranges; ≥50 fps bar; owner
  readability pass on night+rain+fog (floors hold).

### L — advanced looks (only on evidence)

- True heat-haze post pass, wet-road roughness/sheen shader, puddle
  discs, instanced splash/debris particles, per-surface wetness by road
  class (dirt vs asphalt at different [T] rates — data exists via OSM
  highway class [C `ROAD_W` :235-238]), lightning with flash cap +
  accessibility toggle.
- **Proof:** stricter — ≥50 fps bar with the effect **on** at the phone
  preset, plus an accessibility review (flash/motion) signed off before
  it can default on.

Owners: `weather.js` + composer + governor hook = engine-programmer;
grip/Hollow/needs hooks = gameplay-programmer with game-designer tuning
sign-off (mechanics values above are proposals to that owner); HUD
word/icon/forecast = UI; no art assets at any phase.

## 7. Explicit defer list

- Volumetric fog, cloud meshes/shaders (overcast = tint only), puddle
  planar reflections, splash particles, snow/ice and seasons (out of
  Tennessee-Valley climate scope for this world), tornado/severe-storm
  events, flood road closures, fire/campfire extinguishing (no fire
  system today), scent tracking, per-building shelter/cover maps,
  positional rain audio, wet effects on grind scoring or pedestrian/
  traffic behaviour, minimap fogging, garden-growth sim beyond collector
  yield, and true haze post-processing until L's proof bar is met.
- Timed-run grip effects permanently (visuals only there) unless the
  owner later wants seeded-weather score runs as a separate mode.

## 8. Canon / consistency check

- Climate plausible for Rogersville, AL: dawn ground fog, humid midday
  haze, afternoon convection rain, evening fronts. No lore contradiction:
  Hollow remain a night phenomenon; daytime weather is neutral.
- Canon level: **Provisional** (design proposal; numbers [T]). Visible to
  player: S effects fully; M grip/senses discoverable via HUD icon/toast.
- Cross-references: `SWARM_20261214_perf.md` (proof bar, post-processing
  ban), `SWARM2_20261214_perf_spike.md` (governor/phone preset context),
  `web/daynight.js`, `web/game.js` survival/swarm/audio sections above.
- Contradictions check: none found against code cited; the one
  inconsistency in the codebase (duplicate TOD writers) is flagged as
  risk 2, not silently papered over.

Skipped / not checked: no phone/browser run, no render, no code edit, no
minimap or `daynight_test.html` runtime check — every cost figure above
is [C]/[M]-derived or [T], and the S proof bar exists precisely because
rain fill cost on the real phone is [U]. Risk the owner must know: do not
announce weather-hiding or rain-water before the M prerequisites (Hollow
senses, needs tick) exist; S alone delivers looks, sound, and your own
limited sight.

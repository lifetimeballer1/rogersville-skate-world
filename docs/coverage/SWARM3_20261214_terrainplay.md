# SWARM3 20261214 — Terrain as gameplay (DEM hills/ditches as skate features)

Sources read 2026-12-14 via junction (brief HEAD `a2ffe75`; junction now at
`80d325f`, docs-only after it — line numbers are the tree actually read):
`web/game.js` (sampler `:149-191`, VEH `:196-223`, grade `:6183-6210`,
air/ollie `:6226-6244,6285-6315`, landing `:5429-5482`, z-snap
`:6480-6483`, baked-grid preference `:6937-6948`), `src/rogersville_world/
terrain_math.py` (sampler, `smooth_road_profile`, grading, swale),
`road_mesh.py:186-234`, `blender_scene.py:706-711,1685-1708`,
`tools/bake_blender_ground.py`, `docs/coverage/DOWNTOWN_TERRAIN.md`,
`SWARM3_20261214_handling.md`, `SWARM_20261214_skatefeel.md`,
`SWARM3_20261214_physics.md`, `SWARM3_20261214_roads.md`. Profiles below
recomputed this run from `data/rogersville_elevation.json` (20 m sampler)
+ `data/world/roads.json` with the build's tight profile
(`max_dem_deviation=0.20, max_seg_len=10, smooth_passes=5`); segment
speeds simulated at 60 fps on the shipped 3 m baked grid
(`web/ground.bin`) using the exact code equations (gas held, ±2 m grade
window). No browser/phone run; no code changed.

## Verdict

**Terrain is currently scenery with a gentle speed tax/subsidy, not a
feature set.** The DEM is real and dramatic (36 m downtown relief, 10%
grades on Turner Lindsey), and the grade term is honest physics
(`v -= 9.81·grade·0.85·dt`, grounded only, `:6209`). But the three
headline features mostly do not exist in code:

- **Natural jumps / air off crests: absent.** The rider's z is snapped to
  `groundHeight` every frame (`:6480`); the only way to leave the ground
  is an ollie pop (`airV` set at `:6294`). Rolling over a crest at speed
  never sets `trick.air`, never accumulates airtime, never scores. And
  the build pipeline actively deletes launch bumps: `smooth_road_profile`
  pulls grade-jump spikes over 0.04 back to the neighbour line
  (`terrain_math.py:238-259`, comment: "a launch bump for a skater").
- **Downhill speed runs: inverted per family.** Cars sit at the
  `maxV×1.25` clamp on flat, uphill *and* downhill (their drag
  equilibrium 32.5 m/s exceeds the 27.5 clamp) — hills are invisible to
  them. The skateboard, whose flat equilibrium (5.8 m/s) is below its
  own maxV, is the only rig that genuinely feels hills — and only with
  gas held: coasting down a −10% grade it decays toward 1.5 m/s
  (3.4 mph), because drag (0.55·v) dwarfs the grade push (0.83 m/s²).
- **Ditch traps for cars: absent.** The rural "ditch" is a deliberate
  −0.16…−0.18 m grassy swale (`road_mesh.py:209-224`,
  `terrain_math.py:319-327`); there is no surface/grip stat, no lateral-
  grade term, no terrain collision (`pushOut` is buildings only,
  `:3801`), and water is visual only (`:3437-3456`). A car crosses the
  swale, a creek valley, or the pond bowl at clamped speed, z-snapped
  to whatever the grid says.

The opportunity is real but smaller than the fantasy: recomputed
ballistics (§Inventory) show DEM crests give a skateboard ~1–2 m /
0.15–0.25 s of hypothetical air (apex 3–7 cm — below the 0.16 s scoring
floor in `landTrick`), while cars at clamp get 10–25 m / 0.5–0.9 s.
Terrain-as-gameplay is therefore a **car/bike launch + skateboard
downhill-line** feature unless selected crests are deliberately
re-sharpened in the build — which fights the smoothing/anti-launch
intent and must be decided per named feature, not globally.

## Glossary (6)

- **Grade:** `(ahead−behind)/4.0` sampled ±2 m along heading from
  `groundHeight` (`:6185-6188`); positive = uphill. Only the
  longitudinal component exists — lateral slope is never sampled.
- **Clamp overshoot:** hard speed cap is `maxV×1.25` (`:6210`), so any
  rig whose drag equilibrium exceeds it cruises 25% over its listed
  top speed on flat ground.
- **Baked grid vs DEM:** `groundHeight` prefers the 3 m
  `web/ground.bin` (graded Blender terrain+roads, element-wise MAX,
  `bake_blender_ground.py:298-305`) and falls back to the bilinear DEM
  (`:6943-6946`). On roads, physics feels the *graded* profile (±0.20 m
  of DEM), not raw DEM.
- **Crest launch:** ballistic air when ground falls away faster than
  gravity curves the trajectory after a +grade → −grade kink. Not
  implemented; estimated in §Inventory.
- **Swale (rural ditch):** monotonic shoulder slope to −0.16 m at
  shw+2.2 m, terrain ceiling −0.18 m, 26 m blend band
  (`road_mesh.py:209-224`, `terrain_math.py:399-409`). Cosmetic by
  design (R29 replaced the −0.45 m V-ditch).
- **Pump:** gaining speed through a valley (down −, up +) with no
  pedalling. Here grade is near-conservative (×0.85), so a pump loses
  only drag/carve — the closest thing to a terrain-native line.

## Terrain-feature inventory (from data/height code, recomputed)

Height stack, top to bottom: USGS 3DEP terrarium DEM (20 m,
`data/rogersville_elevation.json`, 827²) → `town.json` 40 m fallback
(414²) → build grading: resample 10 m (TL tier1) / 25 m, 5–14 passes of
0.25/0.5/0.25 smoothing, grade-jump limiter Δgrade>0.04 pulled halfway
to the neighbour line over ≤40 iterations, then clamped to ±0.20 m of
raw DEM (`blender_scene.py:706-711`, `terrain_math.py:170-268`) →
terrain mesh graded cut-only below pavement (0.10 m clearance, 14 m
blend, 26 m rural; `terrain_math.py:310-424`) → baked back to the 3 m
game grid, roads MAX-blended over terrain.

| Feature | Where (scene metres / arc) | Numbers (tight profile, 50 m windows unless noted) |
|---|---|---|
| Downtown relief | `FOCUS_RECT` clip; downtown rect x600–2750, y−2800…−800 | z −28.8…+7.5 (36 m); NE ridge high, SW/SE Weaver Branch valleys low (`DOWNTOWN_TERRAIN.md:16-18`) |
| Turner Lindsey downhill | arc ≈1200–1500, start (−29,−618) → (−175,−592) area | 3908 m way, z −26…+9; steepest 50 m **−10.1%**; baked ±2 m grade min −13.3% on segment; drops ~16 m over the 300 m segment |
| Turner Lindsey uphill | arc ≈3200–3450, (−16,886)→(−40,1034) | **+8.7%** steepest 50 m; baked grade spikes −16.8…+9.2% at ±2 m window (junction/grid jitter, see Risk 5) |
| TL sharpest crest | arc 798, (356,−736), z≈−1.9 | rise 3.07 m / drop 2.92 m in ±50 m; valley kink nearby at arc ≈734 (grade −7.1%→+5.6% in 10 m) — a pump dip, inverse of a crest |
| TL secondary crests | arc 594 (550,−797); arc 1166 (4,−627); arc 3751 (−43,1434) | rises/drops 1.4–2.0 m per 50 m — rollers, not jumps |
| Lee St × Weaver Branch | arc ≈1850–2150, (1674,−2124)→(1854,−2199) | way z −26.4…−2.1; uphill **+9.5%** @ arc1963 (1780,−2165), crest arc2046 (1854,−2199) rise 1.73/drop 2.06; downtown-doc raw DEM there 8.5% |
| Rose St valley pair | arc ≈250–550, (2032,−1697)→(1811,−1690) | −5.6% @ arc327, +5.3% @ arc721; crest arc471 (1811,−1690) rise 1.76/drop 1.11; grade kink −0.7→+6.0% @ arc413 (valley bottom) |
| Church St crest | arc 448, (2698,−2172), z≈−0.5 | rise 2.0 m / drop 0.89 m; +5.4% just before @ arc399 — the cleanest small crest downtown |
| Wheeler Hills Rd | (405,−2664)→(678,−2199) | name promises hills; tight profile: +7.8% @ arc39, crest arc239 (565,−2545) rise/drop ≈1.2 m. The looser 14-pass/25 m profile *deletes* the crest entirely (0 found) — profile choice decides features |
| Pond bowl + streams | pond (1621…1685,−2417…−2342) z≈−23.1; Weaver Branch + 12 streams | closed DEM bowls 2–6 m deep, 2–5 m below street grade (`DOWNTOWN_TERRAIN.md:90-94,118`) — drivable today (no water collision) |
| Rural swale (TL + rural tier2) | every rural roadside | −0.04 @ shw, −0.12 @ +0.9 m, −0.16 @ +2.2 m; terrain ceiling −0.18 m; baked transects (3 m grid): dips 0.12–0.24 m within ±5 m, crossing grade ≤6.6% at sampled TL points |
| Cross-slopes (off-road) | block interiors | max 10–20 m offset: 18.0% TL, 16.8% Hickory, 15.2% Rose (`DOWNTOWN_TERRAIN.md:49-79`) — felt only as z-snap, never as lateral pull |
| Raise zones (lakebed) | Z1 x0…1550,y−3480…−3260; Z2 x−680…80,y−1660…−1380 | DEM −32…−36 raised to ≥−31.9 (ditch floor) / −31.15 target (`terrain_math.py:40-93`) — flat causeway feel where DEM says lakebed |
| Bridges | ±18 m arc around real crossings | deck floor local+1.2 m (≥water+1.0), exempt from DEM-deviation clamp (`terrain_math.py:115-193`) — the only deliberately non-DEM lips in town |

Hypothetical crest ballistics (projectile vs ±G V-ground, flat-relative
apex; *not* current code — z-snap prevents it):

| Rig @ speed | G=3% | G=5% | G=8% |
|---|---|---|---|
| Skate cruise 5.8 m/s | 0.07 s / 0.4 m / 1 cm | 0.12 s / 0.7 m / 2 cm | 0.19 s / 1.1 m / 4 cm |
| Skate TL peak 7.4 m/s | 0.09 s / 0.7 m | 0.15 s / 1.1 m / 3 cm | 0.24 s / 1.8 m / 7 cm |
| Car clamp 27.5 m/s | 0.34 s / 9.3 m / 14 cm | 0.56 s / 15.4 m / 39 cm | 0.90 s / 24.7 m / 99 cm |

## Top 5 risks / opportunities (evidence)

1. **No crest launch — and DEM crests are too smooth to matter for
   skate anyway (RISK, the headline).** Air exists only via ollie
   (`:6293-6314`); `landTrick` needs airtime ≥0.16 s to score at all
   (`:5459`). Even with a ballistic launch bolted on, skate at TL-peak
   speed over a G=5% crest gets 0.15 s/1.1 m — unscored noise. Cars at
   clamp get real air (0.56–0.90 s) but cars cannot ollie/score air
   tricks today (`canOllie` skate/bike only, `:6289`; the airborne
   block at `:6226` is type-agnostic spin only). Opportunity: exempt
   *named* crests (Church arc448, Lee arc2046) from the 0.04 grade-jump
   limiter in the build so G≈8–10% kinks survive — a data decision per
   feature, verified by render, not a global un-smoothing.
2. **The 1.25× clamp erases hills for every car — and contradicts the
   handling audit's cruise table (RISK).** Handling §Method capped
   cruise at `maxV`, but code caps at `maxV×1.25` (`:6210`) and car
   equilibria (accel/drag = 32.5/28.2/25.6 m/s) all exceed their clamps
   (27.5/26.25/25). Recomputed gas-held equilibria: sedan 62 mph at
   *every* grade −10…+9%; pickup 59→53 mph; SUV 56→48 mph. Listed
   49/47/45 mph tops are unreachable as ceilings — flat cruise *is*
   the overshoot. Downhill "speed runs" for cars are therefore just
   driving. (Skate/bike/ebike equilibria sit below clamp, so grade
   genuinely moves them: skate 16 mph @−10% → 10 mph @+9%.)
3. **Downhill skate needs the motor — grade can't beat drag (RISK +
   opportunity).** Max grade push at −10% is 0.83 m/s² vs skate drag
   decel 3.2 m/s² at cruise; coast equilibrium downhill is 3.4 mph.
   Simulated TL downhill (arc1200–1500, gas held): skate peaks
   **16.5 mph** (vs 13.0 flat, clamp 22.4), bike 21.7, ebike 26.5 —
   the hill is worth +27% for skate, +16% bike, and <5% (clamp-bound)
   for cars. Opportunity: the existing skatefeel S-slice (drag
   0.55→0.40, equilibrium = maxV flat) makes downhill the *only* way
   past 18 mph for skate — turning TL arc1200–1500 into a real
   speed-run line with zero new systems.
4. **Ditches/valleys/water are drivable at full clamp (RISK, feel +
   survival).** No surface term anywhere (`:6203-6210` is
   accel/brake/drag/grade only); `pushOut` tests buildings/extras
   only (`:3801,3835,6332-6347`); z snaps to grid (`:6480`). Baked
   transects across TL rural show a 0.12–0.24 m swale dip — a car at
   27.5 m/s crosses it in ~0.4 s with a ≤6.6% longitudinal blip when
   crossing perpendicular. Off-road, the same snap lets cars climb
   18% cross-slopes and ford Weaver Branch/pond bowls. Any "ditch
   trap" needs a lateral-grade or surface-band term (new code, §M) or
   a deliberately deepened ditch segment in the build (L) — neither
   exists today.
5. **Grade sampling is fragile at exactly the features gameplay wants
   (RISK).** (a) ±2 m window over a 3 m bilinear grid: recomputed
   baked grades on TL arc3200–3450 swing −16.8…+9.2% vs the smoothed
   profile's −10.1…+8.7% — junction overlaps (independent ribbon
   heights +0.05/+0.08 lifts, `blender_scene.py:1701-1708`) and grid
   jitter read as phantom bumps. (b) Grade is sampled *before* the
   move (`:6186` before `:6318`), one stale frame behind at speed.
   (c) Ollie landing ignores terrain slope entirely (`air≤0` vs flat
   datum, `:6311-6314` before z-snap `:6480`): downhill ollies float
   past the visual ground then snap; uphill land early/high
   (physics audit Risk 3). Any crest feature built on this sampler
   inherits fps- and route-dependent feel unless landing/grade are
   made slope-aware.

## S/M/L slices (reuse existing physics; constants first)

### S — tuning only, existing literals (no new systems)

- **Car-cat clamp honesty:** at `:6210`, cap car-category at
  `maxV×1.10` (sedan 54 mph) instead of 1.25, keep 1.25 for
  skate/bike (they need overshoot to reach listed tops). One ternary,
  reuses `canRev` branch pattern. Effect: hills become visible to
  cars again below clamp on +6…+9% grades (pickup/SUV equilibria fall
  under 1.10× there).
- **Grade factor `0.85 → 1.0`** (`:6209`): full-g grade feel; skate
  −10% push 0.83→0.98 m/s², flat equilibrium unchanged. Pair with the
  skatefeel drag trial (0.55→0.40) as separate A/B builds, never both
  blind.
- **Ollie-at-crest scoring via existing air:** none needed — a
  downhill ollie already extends slightly (ground falls away under
  the flat-datum `air` integrator while z follows the grid). Measure
  first (Proof P3) before claiming it.

### M — small code, existing trick machinery

- **Crest launch:** in the grounded branch, if the ±2 m grade flips
  +→− with Δgrade > 0.04 (the build's own limiter threshold) and
  v > 5 (skate/bike) / > 15 (car-cat), enter the existing airborne
  state with `airV = v·sin(prev_grade)` clamped ≥0, `air=0.001` —
  exactly the ollie pop at `:6294`, minus input. Scoring, spin/flip
  tolerances, cam-dip and `chalAdd('airT')` already handle the rest
  (`:6226-6244,5429-5482`). Cars: allow `landTrick` airtime-only
  award (no flip/spin labels) or bail-on-flat-landing for cars —
  decide in playtest, default to airtime points via existing `award`.
- **Slope-aware landing (physics L-slice (a), pulled forward):** land
  when `takeoffZ + trick.air <= groundHeight(newX,newY)` sampled
  *after* the horizontal move. Makes downhill ollies genuinely longer
  and crest landings honest. Touches `:6310-6315` ordering only.
- **Lateral grade bleed (ditch-lite):** sample the same ±2 m pair
  rotated 90°; if |cross grade| > 10% add drag decel
  `v -= 9.81·|cross|·0.5·dt` — cars/skate slow crossing swales and
  creek banks instead of z-snapping through. No new stat; one sample
  pair reusing `groundHeight`.

### L — build/data features (per-feature, render-scored)

- **Named crest exemptions:** tag Church arc448 / Lee arc2046 / TL
  arc798 in the profile builder to skip the grade-jump limiter within
  ±25 m, creating deliberate G≈8% kinks; local score vs NAIP/photo
  evidence per repo rule (a sharpened kink that reads wrong loses).
- **Timed downhill line:** TL arc1200–1500 as a challenge segment
  (existing challenge store/`chalAdd` plumbing) — "hold 16+ mph on
  skate, gas held" is a real, recomputed bar today.
- **Real ditch segments:** re-deepening *selected* rural segments to
  the old −0.45 m V profile (`road_mesh.py` history, R29) only where
  a car trap is wanted (e.g. Wheeler Hills descent), paired with the
  M lateral-bleed term so the trap is felt, not just seen. Water
  collision (pond/Weaver) as a slow-band surface is a new system —
  explicitly out of S/M scope.

## Proof bar (named drives, phone 390×844, HUD mph visible)

Simulated expectations below are from this run's recomputation
(baked grid, exact equations, 60 fps, gas held from segment start
unless noted). Phone pass = HUD plateau within ±2 mph of sim for two
runs per vehicle; air numbers are the acceptance test for M/L.

| # | Drive | Segment | Expected today (mph) | Pass signal |
|---|---|---|---|---|
| P1 | TL downhill run | arc1200–1500 (−29,−618)→(−175,−592) | skate peak **16.5**, bike 21.7, ebike 26.5, car/pickup/SUV 61.5/58.7/55.9 (clamp) | skate ≥16 mph; cars pinned at clamp = Risk 2 confirmed on device |
| P2 | TL uphill test | arc3200–3450 (−16,886)→(−40,1034) | skate sags to ~10–12 (peak 13.6 from run-in), car still ~60 | skate dip ≥3 mph vs P1; car dip <2 mph |
| P3 | Crest ollie (existing) | Church crest arc448 (2698,−2172), approach +5.4% | full-charge ollie airtime ~1.33 s downhill side vs 1.26 flat (sim: +0.07 s); **no auto-air without ollie** | record airtime via challenge counter; confirms z-snap (no launch) pre-M |
| P4 | Crest launch (post-M) | same, no ollie input, skate ≥15 mph into crest | today: 0.00 s air (snap). Post-M target: ≥0.16 s scored air (needs G≥8% kink, §L) | HUD/challenge air registers without pressing ollie; car at clamp ≥0.4 s |
| P5 | Ditch cross | TL rural perpendicular cross at (−87,491) area, car 40+ mph | today: no slowdown (dip ≤0.24 m, cross grade ≤6.6% blip) | post-M lateral bleed: ≥15% speed loss crossing; pre-M pass = confirm no trap exists |
| P6 | Coast downhill | TL arc1200–1500, no gas, enter at 13 mph skate | decays toward ~3–5 mph (coast eq 3.4 @−10%) | proves grade-alone speed run impossible for skate pre-drag-trial |
| P7 | Valley pump | Rose arc250–550 (−5.6% then +5.3%) | skate holds ~13–15 mph gas-held; coast loses only drag (≈0.55·v) | pump line exists today but pays nothing — baseline for a timed-segment challenge |

Per-vehicle flat references for the same phone session (HUD):
skate 13.0, bike 16.6, ebike 21.7, sedan 61.5 (!), pickup 58.7,
SUV 55.9 mph — sedan/pickup/SUV numbers are the clamp-overshoot
finding; if the phone shows ~49/47/45 instead, the handling audit's
cap assumption was right and `:6210` behaves differently in the
shipped build — either outcome must be recorded before S is tuned.

## Method & limits

Profiles recomputed from the 20 m DEM sampler with the build's tight
parameters; the shipped game feels the 3 m baked grid (graded-profile
MAX-blend), so segment sims used `web/ground.bin` directly with the
game's own ±2 m grade window and 0.85 factor at fixed 60 fps — real
phone fps (30–120, dt-capped slow-motion below 20 fps per physics
audit) will move numbers by a few %. Crest ballistics are
small-angle projectile-vs-V-ground estimates, not measurements.
Cross-slope and transect figures are DEM/baked-grid samples, not
render-scored. No browser, Blender, or phone run was performed
(cloud/light); P1–P7 are the measurement plan. Skipped: traffic/ped
grade behaviour (they drape z only), bridge-deck lips as features,
and any build change to crest sharpening — each needs the serialized
Blender slot and local render scoring.

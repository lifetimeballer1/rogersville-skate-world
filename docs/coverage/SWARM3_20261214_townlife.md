# SWARM3 2026-12-14 — Town life rhythm audit (design)

Scope, light/cloud only: targeted reads of `web/game.js` (traffic
L1619–1899, pedestrians L1901–2050, buildings/signs/windows L3255–3654,
TOD presets L4166–4180, survival clock L94–106/L6455/L6830–6840),
`web/daynight.js` (full), `web/businesses.js` +
`data/world/businesses.json` (schema), plus prior SWARM `ai`, `level`,
`audio`, and SWARM3 `nightloop` reports. Game HEAD `85415a4` as supplied,
not re-verified. No browser/Blender/phone run; no code edited. Original
game names only throughout (businesses are kind + game name, never real
brands). Confidence: `seen` = read in code at cited line.

## Verdict

**The town has a sky rhythm but no life rhythm — FAIL (fixable cheap).**
Two clocks exist and neither drives a single citizen. Survival mode runs
a continuous day (`day01` 0→1 over 240/210/120 s, clock keys 06:00→24:00,
L6831) through the 5-key `daynight.js` sky; skate/free modes run four
discrete lighting presets (Dawn/Noon/Golden/Dusk, T-key, L4166–4180,
default Noon) with no clock at all. Ambient life ignores both:
`updateTraffic`/`updatePedestrians` run unconditionally every frame
(L6476/L6478) at fixed counts — **12 cars, 8 pedestrians, 24 hours a day,
in every zone, at the same speed**. The 2 a.m. street is exactly as busy
as noon, a bank fascia reads as "open" as brightly as a fuel mart at
midnight, 1-in-11 windows are "lit" identically at noon and midnight
(build-time hash, L3615), and there is no wildlife code or asset anywhere
in `web/` (grep: no bird/dog/deer/owl/cat agents). What life exists is
good spare parts — a town-wide road graph, downtown-seeded walkers,
per-kind sign materials — so a believable rhythm is mostly a
`densityAt(day01, zone)` multiplier and a per-kind hours table away,
with zero new actors. Until then every time-of-day feature reads as a
lighting filter on a frozen diorama, and the night loop (SWARM3
nightloop) fights a street that never goes to sleep.

## Glossary (6)

1. **Ambient density** — how many ambient agents (cars, walkers) are
   active per zone per hour. Here: constants (12 / 8), no curve, no zone
   term; the word "ambient" in code (`initTraffic` L1712) means "always on".
2. **Diurnal cycle** — the 24 h pattern of activity (dawn commute build,
   midday plateau, evening peak, night trough). Here: only the *sky*
   cycles (`daynight.js` progress); activity has no cycle to read.
3. **Zone** — a place class with its own rhythm: downtown core
   (`DOWNTOWN_R = 420` m, L3433), US-72 strip, residential streets,
   rural roads (Turner Lindsey), parks/civic. Geometry knows zones
   (storefronts, tier-1 sidewalks, L3600/L3468); actors do not.
4. **Storefront state** — open vs closed face of a business: lit sign +
   glass vs dim sign + dark glass. Here: absent — every board is one
   shared `MeshStandardMaterial` per texture (L3305), always full-bright.
5. **Parked vs moving stock** — static lot/driveway cars (`svCars`,
   L1519+) vs traffic-graph cars. Parked stock never arrives or leaves;
   moving stock never parks. The two never exchange, so lots are full at
   3 a.m. and empty of turnover at noon.
6. **Ambient wildlife** — non-hostile animal life (birds at dawn, dogs on
   porches, deer at field edges, crickets/frogs as sound). Here: zero
   agents, zero assets (`assets/**/*{bird,dog,deer,animal}*`: no files);
   the only night fauna is the hostile Hollow.

## Current vs possible activity map

Clock anchors are survival keys (L6831): p0=06:00 dawn, 0.25=12:00 noon,
0.5=18:00 golden, 0.75=21:00 dusk, 0.8≈21:48 Hollow on, 1=24:00.
"Current" is code-seen; "possible" is the small-town rhythm the existing
systems can already express (estimate, for boss tuning) — peaks are
relative, 0 = empty street, 3 = busy.

| Band (clock) | Downtown core | US-72 strip | Residential | Turner Lindsey / rural | Current (all zones) |
|---|---|---|---|---|---|
| Dawn 06–08 | 1→2 commute build | 1 fuel/coffee | 2 departures: cars leave, 1–2 walkers | 1 outbound | 12 cars + 8 walkers, cruise 7–12 m/s, full speed |
| Morning 08–11 | 3: bank/library/office hours, most peds | 2 | 0–1 quiet | 1 | identical |
| Midday 11–14 | 3 lunch peak (fast food/restaurant kinds) | 3 | 1 | 1 | identical |
| Afternoon 14–17 | 2–3 school-out pulse near school | 2 | 1–2 returns | 1 | identical |
| Evening 17–21 | 2→1 shops dim by kind class | 3 dinner/fuel | 2 home, porch life | 1 inbound | identical |
| Night 21–06 | 0: dark glass, 0–1 car/hr pass | 1: fuel/convenience only stay lit | 0: occasional lit window, no walkers | 0 | **identical to noon** + Hollow |

Zone truth today, precisely:

- **Traffic** is town-wide (`buildTrafficGraph` L1634, every road except
  path/footway/track) but player-anchored: seeded 35–600 m from spawn
  (L1721), far cars (>900 m for 20 s) respawn 300–500 m ahead of the
  player (L1854–1866). So east/north get cars (level SWARM gap: no POIs),
  but every road class gets the *same* density — a rural lane at dawn
  and the strip at lunch are indistinguishable, and no car ever parks.
- **Pedestrians** start downtown-only (paths ≤500 m of spawn anchor,
  L1929; fixed 3.2 m sidewalk offset, L1905) but `relocatePedestrian`
  (L1963) reseeds them town-wide 200–400 m ahead — including rural
  roads the corridor rules explicitly keep sidewalk-free (grass/ditch
  shoulders), so relocated walkers stroll ditches at 1.4 m/s, ping-pong,
  at 3 a.m. equally.
- **Storefronts**: records carry `kind` + game name + sign only — no
  hours field in `data/world/businesses.json` or `web/businesses.js`
  (31 records). Sign boards are drawn per kind (L3258 `SIGN_STYLES`) and
  are separate meshes with one shared material per texture (L3297–3316)
  — dimmable per business tomorrow, never dimmed today. Storefront
  glass and the white fascia band are merged static quads (L3631–3637),
  identical open or closed, day or night. Lit windows: `(i*31+k*17+b*7+s*3) % 11 === 0`
  hashed at build (L3615) — a bank and a bedroom share the same
  perpetual 9% lit pattern.
- **Parked cars** (`svCars` L1519+, incl. US-72 lots L1536): placed once,
  never touched by the clock or the traffic system.
- **Sound**: `rollSound` takes no time-of-day input (SWARM audio gap 2);
  the ≤25 m traffic whoosh fires at the same rate at noon and 2 a.m.
  because traffic count never changes.

## Top 5 deadness gaps

1. **Night streets never empty — the town fights its own night loop.**
   12 cars cruising 7–12 m/s and 8 walkers ambling at 21:48–24:00 (and
   in dusk presets) make "dark" a lighting tint, not a state. SWARM3
   nightloop already lacks a telegraph and a beacon; a busy midnight
   street additionally removes the *silence* that makes Hollow dread
   work, and walkers at night read as bugs (why is anyone strolling
   toward the swarm?). One multiplier fixes most of it (S1 below).
2. **No rush-hour or lunch shape — density is a constant, so time is
   unreadable from anywhere but the sky.** A player cannot tell 08:00
   from 18:00 by the street; the only temporal signal is sun colour.
   Worse, the two clocks disagree: survival's `day01` and skate mode's
   discrete presets (incl. a *Night* key only `daynight.js` has, presets
   L4170–4179 stop at Dusk) mean any future rhythm must hook two
   sources — cheap if designed once (S1), permanent tax if hacked twice.
3. **Businesses are 24-hour illusions.** Bank, dentist, library, school
   and fuel mart all wear full-bright signs and white storefront glass
   at every hour; there is no closed face to read, no kind-based
   schedule, and no data field to hang one on. This is the cheapest
   believability in the whole audit — the sign materials are already
   per-business (L3305) — and it is also the one players read first:
   a lit bank at midnight says "nothing here changes."
4. **Downtown vs residential is geometry-only.** `downtownAt` (420 m)
   drives storefronts, awnings and sidewalks (L3468/L3600/L3607) but no
   actor system reads it: peds seed downtown then drift rural via
   relocate; traffic density is uniform per respawn ring; the school,
   church and park records (kinds exist: `school`, `church`, `park`)
   generate no pulses — no school-out walkers, no Sunday-morning church
   cars, no evening park use. Places with distinct real rhythms are
   rhythm-identical to a wheat road.
5. **Edges are silent and animal-free.** No wildlife agents or assets,
   flat soundscape (audio SWARM gap 2), static parked stock, and street
   lamps are painted boxes (`COL.lamp`, L2987) with no light objects —
   at Night the brightest things in town are storefront signs that
   should be closed. The rural tails (Turner Lindsey north, LeeMid,
   US-72 west — level SWARM dead zones for POIs) are doubly dead: no
   destination *and* no passing life rhythm to read on the way.

## Slices (reuse existing actors/systems; no new actor models)

### S — small (hours–a day, existing structures)

- **S1 Density curve, one function, both clocks.**
  `townDensity(day01)` returning 0–1 (e.g. dawn ramp 0.4→1 by 08:00,
  plateau to 17:00, taper to **0.08–0.15 after 21:00**, 0.05 pre-dawn —
  numbers for boss tuning, curve shape is the deliverable). Sources:
  survival `day01` (L6455) and, in skate mode, the preset index from
  `applyTimeOfDay` (L5287 — Dawn 0.35 / Noon 1.0 / Golden 0.75 / Dusk 0.35 /
  Night 0.1 as map values). Application: in `updateTraffic`/
  `updatePedestrians`, park agents beyond `round(N × density)` —
  `obj.visible = false`, skip update, un-park staggered (no pop-in
  clusters: release at respawn points ≥300 m via existing
  `randomEdgeNear`/`relocatePedestrian`). Cruise and `PED_SPEED` scale
  ±20% with density. This single slice closes Gap 1 and most of Gap 2,
  and *saves* phone cost at night (fewer live agents — measurable).
- **S2 Per-kind hours → sign dimming.** Add `hours` profile *by kind*
  (not per record: `bank`/`dentist`/`library`/`school` 08–17,
  `fast_food`/`restaurant` 10–22, `fuel`/`convenience` 24h,
  `church` mornings, `park` dawn–dusk) as a small table next to
  `SIGN_STYLES` (L3258) or an exported field in `businesses.js`.
  Closed = the existing per-texture material (L3305) gets
  `color` multiplied ~0.35 and no emissive; open at dusk gets a slight
  emissive lift. ~31 materials, one loop per phase change, zero new
  meshes. Closes Gap 3's readable half.
- **S3 Night window pass from the same quads.** At build, collect the
  already-computed lit windows (L3615–3618) into a *separate* merged
  mesh with its own material instead of the shared facade paint; at
  night set its colour warm-dim, by day return it to façade tone.
  Same quads, one extra draw call, turns the perpetual 9% into a
  *night* signal — residential streets gain porch-light life exactly
  when S1 empties them of walkers.
- **S4 Soundscape follows density (synth only, from audio SWARM).**
  Gate the existing traffic-whoosh trigger rate and overall loop gains
  by `townDensity(day01)` inside `rollSound`; add the already-scoped
  cricket/dawn layers (audio SWARM S-slices) keyed to the same curve —
  night gets quieter *and* different, not just dimmer.

### M — medium (days; needs the S1 harness + one design call each)

- **M1 Zone weighting.** Split `townDensity` into
  `density(day01, zone)` using the two zone facts already in code:
  `downtownAt(x,y)` (420 m, L3434) for the core, and road
  `highway`/`width` classes already carried on traffic edges/ped paths
  (L236 widths, L1925 `highway` field) for strip vs residential vs
  rural. Ped relocation (L1963) then only reseeds into zones whose
  current density budget is unspent — downtown keeps its walkers,
  rural lanes get 0–1, and walkers stop strolling sidewalk-free ditches
  at night (relocate becomes zone-aware, not just player-ahead).
- **M2 Place pulses from existing records.** Kind-anchored mini-surges
  reusing the same agents: school-out (15:00±, 2 peds + 1 car biased to
  the school record's road), Sunday-morning church (cars parked on the
  church lot edges + 2 walkers — parked `svCars` pattern, timed
  visibility), evening park (1–2 walkers on park-bound paths 17–20:00).
  All are density-budget spends inside S1/M1, not new systems; needs
  boss call on whether a weekday/weekend distinction is worth one flag
  (survival `day` counter already exists, L101).
- **M3 Parked-stock turnover (visual only).** The static lot cars
  (`svCars`) get per-lot `density`-keyed visibility swaps at phase
  boundaries (strip lots fuller at lunch/evening, emptier at night;
  residential carports inverse). No driving-to-park behaviour — just
  presence rhythm on stock that already exists. Must not pop in view:
  only swap lots >150 m from the player (same spirit as far-respawn).

### L — large (only if "living town" becomes a pillar)

- **L1 Wildlife agents.** Dawn birdsong is S4 (audio). Visible fauna
  needs new low-poly assets (none exist — glob-verified) riding the
  ped pattern (path-follow + far-relocate): 2–3 bird flocks crossing
  at dawn/dusk, 1–2 porch dogs stationary with head-turn, deer at
  field edges after dark that flee like peds yield (SWARM ai S-fix).
  Asset cost is the gate, not code.
- **L2 Destination behaviour.** Cars/peds with actual endpoints
  (SWARM ai M6 routing on the existing graph; ped paths to named
  records) so density surges become *arrivals* — a car that parks at
  the mart at lunch is worth ten density multipliers. This is where
  town life stops being ambience and becomes simulation; scope it
  only after S1–S3 prove the rhythm reads on phone.
- **L3 Interior light/shutter states.** Storefront glass is merged
  geometry (L3631); per-shop open/closed glass needs a rebuild-time
  split (like S3's windows) plus shutter/awning variants. Do S3 first;
  if window light alone sells night, L3 may never be needed.

## Proof bar

Headless/deterministic (seeded where SWARM ai S3 lands; existing probes
`__rsw.trafficCars`, `__rsw.pedestrians`, sign materials via scene
traverse) **plus** the phone gate — desktop numbers are supporting
evidence only.

| Scenario | Setup → assert |
|---|---|
| `town_density_night_calm` | Survival `day01` forced 0.9 (21:48+) → ≤2 traffic cars + ≤1 ped active/visible; at 0.25 (noon) → 12 + 8 |
| `town_density_curve_shape` | Sample `townDensity` 06/09/12/17/19/22/02 → dawn < noon, evening peak ≥ noon on strip zone (after M1), night ≤ 0.15 |
| `town_preset_parity` | Skate mode: Dusk preset active count ≤ 50% of Noon; Night preset (if added) ≤ 15% — both clocks drive the same function |
| `town_signs_closed_at_night` | `day01 = 0.9` → bank/library/dentist/school sign materials dimmed (colour mult ≤ 0.4), fuel/convenience unchanged full-bright |
| `town_windowsign_night` | Night: lit-window mesh material warm-dim; Noon: façade tone; draw calls +1 max |
| `town_zone_no_ditch_walkers` | After M1: zero peds active on rural-shoulder paths at night density; downtown retains ≥2 walkers at noon |
| `town_no_popin` | Agent un-parks only ≥300 m from player or off-minimap-view; zero visible toggles within 150 m during a scripted ride |
| `town_phone_cost` | Phone Safari: night scene (density low) fps ≥ noon scene at same spot; governor never steps down for rhythm on/off Δfps ≤ 1 |

Phone acceptance (boss device, portrait): one full survival day ridden
one-handed — the player can *say* "it's evening, shops closing, street
emptying" eyes-off the clock HUD; at 21:48 the town feels asleep before
the first Hollow toast; a fuel mart glowing on an otherwise dark strip
reads as the one safe-lit place (sets up nightloop M1 beacon later).
Not proof: agent counts in code without the named-clock captures,
screenshots without the density/sign assertions, or desktop fps.

*Skipped/not checked (light pass): no scene was run at any hour, no
density curve playtested — S1 numbers are starting points for boss
tuning, not measured fun; timed-mode "Night" preset absence noted as
seen (L4170–4179), not filed as a bug. Risk: S1 un-parking must reuse
the far-respawn distances or density changes will pop cars in front of
the player — `town_no_popin` is the guard, run it before tuning.*

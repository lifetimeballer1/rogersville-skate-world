# SWARM3 2026-12-14 — Live minimap actor blips (traffic, pedestrians, Hollow swarm, raid)

> Cloud/light audit only: no browser, device, or code edits. Source read via
> junction `midnight-manor/rogersville-world/` at HEAD `80d325f`, targeted
> reads of `web/game.js` (`drawMinimap`/`tickMinimap`, traffic, pedestrians,
> swarm, raid) and `index.html` (minimap visibility CSS). Guidance/POI/outdoor
> navigation is the sibling lane's (`SWARM3_20261214_navigation.md`); this doc
> covers **live moving actors only** — what blips exist, what they cost, and
> the per-mode rules they need.

## Verdict: CONCERNS — one actor class blips today, and it's the safe one

Exactly one live-actor class is plotted: ambient traffic cars, as orange dots
(`web/game.js:2127-2133`). Pedestrians (8 walkers) and the Hollow swarm (up to
18 hostiles) are never drawn. Worse, the two failures are mode-inverted:

- **Survival hides the whole minimap** (`index.html:110-113`), so the only mode
  where Hollow and raids exist has *no map at all*, while `drawMinimap` keeps
  redrawing to a `display:none` canvas every 0.1 s or 5 m (`web/game.js:2169-2174`,
  called unconditionally at `web/game.js:6919`).
- **Skate mode draws traffic blips for cars that survival has already hidden**:
  in survival `trafficGroup.visible = false` and `updateTraffic` is skipped
  (`web/game.js:6471-6477`), but the unguarded traffic loop at
  `web/game.js:2128` would still plot their frozen positions the moment the
  navigation lane's "unhide minimap in survival" suggestion lands — ghost cars.

Naively adding the missing dots does not fix the hostile case: at the fixed
±350 m window (`web/game.js:2093`) the Hollow spawn ring (24–38 m,
`web/game.js:6759`) sits 5–8 px from screen centre, underneath the player
arrow, and up to 18 of them converge on one point. A survival threat layer
needs aggregation or a tighter night window, not 18 red dots (see Slices).

## Glossary (6)

- **Blip** — a flat canvas dot/tick standing for one live actor. Today only
  traffic cars get one (orange, r2.5 px, `web/game.js:2127-2133`).
- **Window scale** — the fixed mapping 150 px ↔ 700 m (`web/game.js:2093`,
  `half = 350, sc = S / 700`): 0.214 px/m, so 1 px ≈ 4.7 m and a 2.5 px-radius
  blip is a ~23 m-wide blob.
- **Live actor** — a simulated mover with world `x,y` updated per frame:
  traffic cars (`car.x/y`, `web/game.js:1688-1689`), pedestrians
  (`ped.x/y`, `web/game.js:1947-1948`), Hollow (`e.x/y`, `web/game.js:6769,6807-6808`).
- **Ghost blip** — a blip for an actor that is hidden/frozen in 3D. Traffic in
  survival: group hidden and not updated (`web/game.js:6473-6477`), loop
  unguarded (`web/game.js:2128`).
- **Spawn ring** — the Hollow's 24–38 m spawn annulus around the player
  (`web/game.js:6758-6761`); at window scale that is 5–8 px from centre.
- **Telegraph, not direction** — the raid's only signal is a timed banner
  (strength at 0.5 day-fraction, gate/perimeter hp at 0.75;
  `web/game.js:4915-4942`). No raider actors exist to take a bearing from
  (`web/game.js:4693-4695`: "no raider actors in E1").

## Current minimap draw audit

Canvas: JS-created, backing store 150×150 (`web/game.js:2054-2062`), CSS
150×150 px fixed bottom-right (`web/game.js:2058`) — i.e. 1:1 with no
`devicePixelRatio` scaling, so dots are soft on a retina phone. On a 390 px
wide phone the map is ~38% of screen width.

`drawMinimap()` (`web/game.js:2090-2167`) paints, in order:

| Layer | Source | Style | Actors? |
|---|---|---|---|
| Roads in ±370 m box | `web/game.js:2099-2119` | grey polylines, width clamped 0.6–2.4 px | — |
| Grind spots | `web/game.js:2120-2126` | cyan `#7ad7ff`, r2 | static, not live |
| **Traffic cars** | `web/game.js:2127-2133` | **orange `#ff7043`, r2.5, in-window only** | **the only live blips** |
| Landmark labels | `web/game.js:2136-2154` (data `2069-2088`) | gold dot + 9 px label, decluttered 34×11 px | — |
| Player arrow + `N` | `web/game.js:2155-2165` | yellow heading triangle, ~10×14 px at centre | self |

What is **not** drawn: `pedestrians[]` (8, `web/game.js:1907,1987`), Hollow
`enemies[]` (cap 18, `web/game.js:6727,6782`), any heading/speed tick on the
traffic dots, any off-window edge clamp (anything outside ±350 m is simply
skipped, `web/game.js:2130`), and any raid marker — there is no raid position
in the data to plot (abstract resolver, `web/game.js:4862-4896`; its output
entries carry `{index, amount}` only, `web/game.js:4869`).

### Cadence and draw cost per frame

- Not per frame: `tickMinimap(dt)` redraws at most every 0.1 s, or sooner once
  the player has moved >5 m (`web/game.js:2169-2174`); `drawMinimap` resets
  both accumulators (`web/game.js:2166`). At 10 Hz the actor loops are
  irrelevant next to the road pass, which rescans **every** road polyline and
  re-strokes every in-window road from scratch on each redraw
  (`web/game.js:2103-2118`) — no cached offscreen road layer, no segment
  clipping. That road pass is the whole minimap cost; adding ≤26 actor arcs
  (8 peds + 18 Hollow) in the existing per-actor `beginPath/arc/fill` style
  (`web/game.js:2124,2131`) is noise by comparison, and batching same-colour
  blips into one path makes it smaller still. (Analytic only — no browser
  timing was run for this lane; proof steps below.)
- The map redraws even when invisible: no mode/photo/survival gate inside
  `drawMinimap` (`web/game.js:2090-2092` checks only the 2D context). In
  survival and photo mode the canvas is `display:none`
  (`index.html:112`, `web/game.js:4188`) yet the 10 Hz road pass still runs.
- Actor motion at window scale is sub-pixel per tick: pedestrians at
  1.4 m/s (`web/game.js:1905`) move 0.3 px/s; traffic cruise 7–12 m/s
  (`web/game.js:1753`) moves 1.5–2.6 px/s. Blips will appear to crawl/jump
  ~1 px per redraw at best — legible as "something there", not as tracking.

### Visibility rules today (per mode)

| Mode | Minimap visible? | Traffic 3D / blip | Pedestrians 3D | Hollow 3D |
|---|---|---|---|---|
| Skate (timed/free) | yes | visible / **blip** | walk, no blip | none (never spawned) |
| Survival | **no** (`index.html:112`) | hidden, frozen / blip drawn to hidden canvas (ghost if unhidden) | **still updated & visible** (`web/game.js:6478`, unconditional) | active from day-fraction 0.8 (`web/game.js:106,6772`), no blip possible |
| Photo mode | no (`web/game.js:4188`) | visible / drawn hidden | walk / — | — |

## Top 5 gaps

1. **Hostiles exist only where the map is hidden.** Hollow active ⇒ survival
   ⇒ `body.survival-mode #minimap { display:none !important }`
   (`index.html:112`). The night-death threat has zero off-screen awareness on
   the map; the only cues are the 3D models and the "Hollow hit you" toast
   after contact (`web/game.js:6821`).
2. **Naive Hollow dots are geometrically useless at ±350 m.** Spawn ring
   24–38 m = 5–8 px from centre (`web/game.js:6759` vs `2094-2095`), inside
   the player arrow's footprint (spans −8…+6 px, `web/game.js:2159`), and
   18 chasers (`web/game.js:6782`) converge to the centre point. Direction to
   the *nearest* Hollow — the one survival fact a blip could add — is the
   first thing lost.
3. **Ghost traffic in survival (latent bug).** Cars are hidden and frozen in
   survival (`web/game.js:6473-6477`) but plotted unguarded
   (`web/game.js:2128`). Invisible today only because the whole canvas is
   hidden; any unhide (navigation lane M-slice) ships phantom orange cars on
   empty US-72.
4. **Pedestrians are the second live class and get nothing.** 8 walkers
   (`web/game.js:1905,1987`), first one seeded ~35 m ahead of spawn
   (`web/game.js:2009-2017`), stopping when the player is within 2.5 m
   (`web/game.js:2037`) — i.e. they are near-field obstacles the player
   cannot anticipate from the map, in skate mode where the map *is* shown.
   They also keep walking, visible, in survival (`web/game.js:6478`) with no
   rule stated anywhere.
5. **No heading, speed, or off-window treatment — and no raid direction
   exists to draw.** A stopped car braking for the player
   (`web/game.js:1803-1825`) and an oncoming car at cruise are the same
   orange dot; cars/peds just outside ±350 m vanish with no edge tick. For
   raids, `resolveRaidNight` picks pieces by type order, not geography
   (`web/game.js:4866-4893`), and telegraphs carry strength/hp only
   (`web/game.js:4920,4932-4936`) — any "raid direction" arrow today would be
   invented, not read from state.

## Slices (actor blip rules per mode)

**S — correctness + skate-mode pedestrians (no CSS change).**
- Guard the traffic loop: draw cars only when `!state.survival` (kills the
  ghost; matches `trafficGroup.visible` at `web/game.js:6474`).
- Add pedestrian blips in skate mode only: iterate `pedestrians` beside the
  traffic loop, pale dot (e.g. `#e8f5e9`, r1.8, dark stroke to separate from
  cyan grind dots), in-window only, batched into one path per colour.
- Skip the redraw entirely when the canvas is hidden (survival/photo):
  bail in `tickMinimap` if the canvas has no layout box — removes the wasted
  10 Hz road pass and is a prerequisite for trusting survival timing.
- Explicit ped-in-survival rule: either hide ped bodies in survival
  (apocalypse-empty streets) or document them as ambient survivors; do not
  blip them in survival either way in this slice.

**M — survival threat layer (depends on the navigation lane unhiding the
minimap in survival; coordinate, don't duplicate).**
- Rules: survival only, `swarm.active` only (day-fraction ≥ 0.8,
  `web/game.js:6772`); traffic and ped blips stay off in survival.
- Do **not** plot 18 dots: plot (a) a red direction tick on a fixed ring
  (r≈16 px) toward the *nearest* Hollow and the *centroid of the cluster
  within 30 m*, and (b) a count-free pulse when the nearest Hollow is <10 m.
  Aggregation is the fix for gap 2 at this window scale.
- Raid: still no direction blip — there is no raider position. At most, flash
  the *targeted* perimeter piece after resolution, which first requires
  the resolver to return piece world positions (today: `{index, amount}`,
  `web/game.js:4869`). Keep the banner as the raid channel.

**L — scale-aware threat display.**
- Night window: in survival at night, shrink the window (e.g. ±100 m), so
  the Hollow spawn ring lands 36–57 px from centre and individual red dots
  (≤18, batched) become honest tracking; restore ±350 m by day. This is the
  only version where per-Hollow blips beat the M-slice ring tick.
- Heading ticks: orient traffic blips by `car.yaw`, ped blips by `ped.h`
  (both already maintained, `web/game.js:1692,1950`); Hollow heading is
  computed ephemerally at `web/game.js:6816` — store it on the enemy if
  ticks are wanted.
- Edge-clamped indicators for the nearest approaching car / Hollow cluster
  just outside the window, and a future-raider inbound arrow **only when**
  raider actors with spawn positions exist (the E1 contract at
  `web/game.js:4810-4812` is where that data would come from).
- Priority declutter mirroring the landmark pass (`web/game.js:2145`):
  hostile > traffic > ped > grind, with a per-colour cap; consider
  `devicePixelRatio` backing-store scaling while touching the canvas.

## 390×844 proof steps (phone, after slices land — not run in this lane)

1. Serve the web build; open on a 390×844 phone (Safari target). Confirm the
   minimap is 150×150 CSS px bottom-right and readable at arm's length;
   screenshot the canvas region in skate mode at spawn — the first ped is
   seeded ~35 m ahead (`web/game.js:2017`), so one pale ped dot should sit
   ~7 px north of the player arrow, distinct from cyan grind dots.
2. Drive toward a traffic car braking for you (`__rsw.trafficCars`, length 12
   per `web/game.js:1626,1775`): orange dot present, no heading tick in S/M,
   tick aligned to travel in L. Count: in-window dots never exceed cars
   inside ±350 m.
3. Start survival (`__rsw.survival`, `web/game.js:6899`): with the S guard,
   verify **zero** orange dots even though `trafficCars` still holds 12
   frozen entries; with the hidden-canvas bail, confirm via a frame-time
   sample that the 10 Hz road pass no longer runs while hidden.
4. Advance the survival day cycle past 0.8 (`SWARM_NIGHT_AT`,
   `web/game.js:106`; `__rsw.survival.swarm.enemies` grows to the day cap):
   in M, the red ring tick tracks the nearest Hollow's bearing as it closes
   from the 24–38 m ring; in L-night-window, individual red dots are
   separable, not a centre blob. Screenshot at first spawn and at contact.
5. Raid night (day ≥4, `isRaidNight` `web/game.js:4722-4725`, or the
   `forceRaidNight` probe): confirm **no** raid arrow/dot is fabricated —
   banner telegraph at 0.5/0.75 only (`web/game.js:4917-4942`); in L, an
   inbound indicator appears only if/when raider actors spawn.
6. Performance sanity on the phone: sample fps (`fpsEma` path,
   `web/game.js:6909`) downtown with all blip classes on vs. the S build —
   actor arcs are ≤26 per redraw at ≤10 Hz, so any regression implicates the
   road pass, not the blips; the governor (`web/game.js:2176-2199`) must not
   step pixelRatio down because of the minimap.

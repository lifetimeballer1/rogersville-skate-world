# SWARM3 2026-12-14 — Compass / heading-strip design (top-edge strip spec)

> Cloud/light audit only: no browser, device, or code edits. Source read via
> junction `midnight-manor/rogersville-world/`: `index.html`,
> `web/game.js` (heading/minimap/spot-arrow/photo slices), `web/objectives.js`,
> `web/survival_hud.js`, `web/photo_spots.js`. Line numbers junction-accurate
> as read; tip `80d325f` is docs-only over game-code HEAD `a2ffe75`. Companion:
> `SWARM3_20261214_navigation.md` (its L3 "compass strip" deferred slice —
> this doc specs it), `SWARM3_20261214_camera.md`.
>
> Phone premise, verified arithmetic: portrait 390×844 aspect 0.462 with
> vertical FOV 58–68° base (`web/game.js:196-223`, +5 skate/+10 vehicles at
> speed `web/game.js:6658-6664`) gives horizontal FOV
> `2·atan(tan(v/2)·0.462)` = **28.8° (car) to 34.6° (skateboard)** — the brief's
> ~29–35°. At any instant the phone shows under a twelfth of the compass rose;
> left/right of frame is guesswork without an absolute reference.

## Verdict: CONCERNS — no compass exists, but every input is already computed

Searched `web/` for compass/heading-readout: none. What exists is a north-up
minimap with a heading arrow and a lone `N` (hidden in survival and photo
mode), a relative-bearing spot arrow keyed to *travel* heading (also hidden
in survival), and a yaw number printed only inside photo-spot compare. The
player heading (`player.h`, 0 = north, clockwise-positive), objective coords,
nearest-photo-spot selection, and camera FOV are all live values — a strip is
pure presentation over existing state, no new math systems. The one
load-bearing choice is **what the strip centres on**: travel heading (what
the spot arrow and minimap use today) vs. actual view azimuth (what drag-orbit
shows). Spec below ships travel heading first (S), then view azimuth +
travel wedge (M), because a strip centred on the wrong azimuth while orbited
is worse than no strip — it actively lies about screen edges.

## Glossary (6)

- **Travel heading** — `player.h`: direction of motion/steering, 0 = map
  north (+y), positive clockwise toward east (+x), from
  `atan2(dx, dy)` (`web/game.js:5526,6713`). What the minimap arrow
  (`web/game.js:2157`) and spot arrow (`web/game.js:5526`) already use.
- **View azimuth** — where the camera centre-ray points, projected to the
  map plane. Equals travel heading only when orbit is centred;
  `camLook.yaw` (drag-orbit, `web/game.js:4126`) separates the two, and it
  auto-recentres while rolling (`web/game.js:6667`).
- **Heading strip (tape)** — a top-edge band showing a fixed angular window
  (±60° spec below) sliding under a fixed centre caret. Opposite of the
  north-up minimap: the world rotates, the player/caret stays put.
- **Bearing marker** — a glyph on the strip at a target's absolute bearing
  (objective, photo spot, site). Straight-line bearing, not a route — same
  caveat as the spot arrow (`SWARM3_20261214_navigation.md` risk 3).
- **hFOV band** — the sub-segment of the strip (±hFOV/2 about centre, only
  ~±15–18° on phone) that is actually on screen right now. Marks outside it
  are off-screen in the world; dimming them teaches "strip ≠ view width".
- **Edge clamp** — a bearing marker pinned to the strip edge with an outward
  chevron when its relative bearing exceeds the ±60° window (e.g. goal
  behind you). Without it, markers vanish exactly when the player is most
  lost.

## Current heading-feedback inventory (every system found, targeted)

| # | System | Mode(s) | Heading content | Source |
|---|---|---|---|---|
| 1 | Minimap heading arrow + `N` | Play; **hidden in survival & photo mode** | Amber arrow rotated by `player.h` at map centre; static `N` top-right of the north-up canvas. The game's only absolute-orientation cue. | `web/game.js:2052-2063,2155-2165`; hidden `index.html:110-113`, `web/game.js:4186-4194`; redraw tick `web/game.js:2169-2174` |
| 2 | Spot arrow (`#spot-hint` ▲) | Play, non-survival | ▲ rotated by relative bearing `atan2(dx,dy) − player.h` to nearest unvisited photo spot (else nearest ledge on skate). Relative only — no cardinal reference, so "arrow right" never says east. | `web/game.js:5505-5534` (rel at `:5526`); CSS `index.html:26-30,134` |
| 3 | Compare `yaw` readout (`#cmp-info`) | Photo-spot compare only | Text `yaw <spot.yaw>` + face phrase; the only place an absolute heading number is ever shown. Camera is then fixed to that yaw. | `web/game.js:2810-2822,6561-6567`; data `web/photo_spots.js:3-114` |
| 4 | Survival objective line | Survival | Step text only ("Reach the US-72 strip"). No heading, and the distance `web/objectives.js:38-45` emits is dropped by the shell (`web/game.js:6876` keeps `{step, index}`). | `web/game.js:5554-5559,6844-6854`; `web/survival_hud.js:86-94` |
| 5 | Spawn facing (environmental) | Run start | `player.h` seeded from road tangent / survival spawn heading — the rider starts already facing somewhere sensible, but nothing on screen names that direction. | `web/game.js:6677-6713` |
| 6 | Chase-camera orbit cues | Play (drag-look) | Dragging swings the camera (`camLook.yaw`, `web/game.js:4082-4127`); riding decays it to 0 (`:6667`). When orbited, screen-left/right no longer matches travel heading, and no HUD element reflects the orbit angle. | `web/game.js:6579,6622-6627,6667` |

Not found (searched): compass strip/rose, heading degrees readout, rose on
the minimap beyond the single `N`, sun-position cue tied to heading (the sun
is a light, not labelled), street-blade world signs as a heading system
(unverified from the chase cam — see navigation audit). The manual/wheelie
balance meter (`web/game.js:5494-5503`) is pitch, not heading — excluded.

## Strip design spec

### Geometry (390×844 first, desktop reuses)

- **Window:** ±60° (120° total) about centre; linear px/deg =
  `stripWidth/120`. At the spec width `min(300px, 72vw)` = 281 px on phone →
  **2.34 px/deg**; a 13 px cardinal letter spans ~5.6°, 15° ticks sit 35 px
  apart. Wider than the ±15–18° hFOV on purpose: bearings enter the strip
  ~30° before they enter the view, which is the early-warning value.
- **Placement, non-survival:** `top: calc(44px + safe-area-inset-top)`,
  height 26 px, centred — directly under `#hud` (`index.html:14-24`). The
  existing `#spot-hint` line moves from 46 px to 74 px (same slot family;
  `#hud-combo` at 78 px is right-aligned, `index.html:31-34`).
- **Placement, survival:** `top: calc(88px + inset-top)` — below the clock
  panel (left, ~92–116 px wide, `web/survival_hud.js:49-61`) and haul panel
  (right, `:71-76`), which both end near y≈80. The objective line
  (`:86-94`, top 96/92 px) shifts down 26 px to clear it; survival `#toast`
  at 172 px (`index.html:114`) then sits ~10 px under a 2-line objective —
  proof step 8 must confirm no overlap. Strip gets its **own id**, never a
  child of `#spot-hint`/`#minimap`, so the survival hide-list
  (`index.html:110-113`) cannot swallow it.
- **Chrome:** translucent dark band (`rgba(10,14,18,.55)`, radius 8 px —
  matches minimap/survival panels), `pointer-events:none`, centre caret
  (▼/▲ fixed triangle in accent `#ffbe46`, `index.html:9`) plus a degree
  readout under the caret inside the band: 8-wind name + tabular degrees,
  e.g. `NE 042°` (10 px). Caret/readout never move; marks slide beneath.

### Marks and declutter (priority order, top wins collisions)

1. **Centre caret + readout** — always visible, never displaced.
2. **Objective bearing marker** (M slice) — amber diamond ◆ (accent) at the
   bearing of `survival.objectives.current()` (`web/objectives.js:93-95`,
   coords in `web/game.js:6844-6854`) in survival, or the existing
   nearest-unvisited-photo-spot selection (`web/game.js:5510-5516`) in
   skate play. Distance (`NNN m`, existing `nearD`/objective distance)
   printed under the diamond only when |rel| ≤ 55° and it doesn't hit the
   centre readout. Beyond ±60°: **edge-clamped** — diamond pinned at the
   strip edge with the outward half-chevron and its distance; this is the
   "goal is behind you" state and must never blank.
3. **Photo-spot marker** (M) — smaller cyan diamond with the spot number
   (`web/photo_spots.js` `n`, 1–10) at 8 px above the glyph; nearest
   unvisited only (same selection as marker 2 in skate — then they merge,
   see rule 6). Visited spots: no marker (declutter beats completeness;
   all-spots is L).
4. **Cardinals N/E/S/W** — 13 px bold letters; `N` in `#ff8a72` (fast to
   find, matches the low-time warning hue `index.html:25`), E/S/W white at
   85%. Letter yields to markers (rule 6).
5. **Intercardinals NE/SE/SW/NW** — 9 px, shown **only inside the hFOV
   band** (they add texture where the eye already is, vanish off-screen).
6. **Collisions:** if photo marker lands within 18 px (~8°) of the objective
   marker, merge — objective diamond keeps position, gains a cyan ring
   (it *is* the photo target). If a marker lands within 10 px of a cardinal
   letter, that letter degrades to its 45° tick (markers never yield;
   precedent: minimap label declutter `web/game.js:2134-2153`).
7. **Ticks:** 15° minor (6 px, 35% white), 45° major (10 px, 55%). No degree
   numbers except the centre readout.
8. **hFOV band:** the central ±hFOV/2 segment (computed live:
   `2·atan(tan(camera.fov/2)·innerWidth/innerHeight)`, `camera.fov` already
   speed-lerped at `web/game.js:6658-6664`) gets a lighter ground
   (`rgba(255,255,255,.08)`) with 1 px end ticks in accent at 60%. Marks
   outside the band render at 35% opacity. On phone the band is ~67 px
   (car) to ~81 px (skate) of the 281 px strip — the visual lesson that
   most of the rose is off-screen.

**Excluded from the strip:** ledge/grind target (keeps the `#spot-hint`
text job, `web/game.js:5518-5523`), traffic, loot, minimap landmarks. One
objective + one photo marker max in S/M.

### Centre azimuth (the load-bearing choice)

- **S:** centre = travel heading `player.h` — identical convention to the
  minimap arrow and spot arrow, reuses their proven sign math. Known limit:
  while drag-orbited, strip cardinals describe travel, not screen edges
  (orbit auto-recentres on roll, `web/game.js:6667`, so the lie is brief
  unless the player holds an orbit while stopped — declutter note in S).
- **M:** centre = **view azimuth** — camera forward projected to the map
  plane, `atan2(fwdX, fwdY)` in map coords (three.js z is −y,
  `web/game.js:2479`). Strip then always matches screen left/right including
  at full rear-orbit. Add a small white travel wedge (8 px triangle, bottom
  edge of band) at `player.h` when it differs from view azimuth by >10°, so
  "which way am I rolling" survives looking back. Compare mode: view azimuth
  ≡ station yaw by construction (`web/game.js:2810,6563`).

### Mode rules

| Mode | Strip | Markers |
|---|---|---|
| Play (timed/free skate) | Visible | Photo marker (= spot-arrow target); objective marker merges into it |
| Survival play | Visible (primary beneficiary) | Objective marker on current step; on chain-complete, marker retargets to claimed site if any, else suppresses (no fake target) |
| Survival raid hold | Visible — this is when the objective *text* is replaced (`web/game.js:5557-5559`) and the strip is the surviving destination cue | Objective marker persists on the step target through the hold |
| Photo-spot compare | Visible (inspection aid, game is paused) | Station-yaw tick at `spot.yaw` labelled with spot `n`; objective/photo markers suppressed (player is teleported to the station, bearings meaningless). Centre readout must equal `spot.yaw`. |
| Photo mode (F) | **Hidden** — add `#compass` to the `body.photo-mode` hide list (`web/game.js:4186-4194`); saves stay clean via `saveShot` (`:5327-5339`) | — |
| Build mode | Visible | Objective marker only |
| Title / pause / over / loading | Hidden (mode gate, not just overlay cover — avoids DOM writes behind overlays) | — |

### Performance spec

Modular-positioned DOM (≤14 mark elements computed per frame), `transform`
only — no canvas (the minimap's 2D redraw at `web/game.js:2169-2174` is the
wrong tool at turn rates up to 155°/s, where a 100 ms tick steps 15°).
Per frame: ~14 × (wrap + multiply + transform string) — sub-0.1 ms class.
Readout `textContent` written **only when the rounded degree changes**;
hFOV band recomputed on resize + when `camera.fov` crosses 0.5° (speed FOV
lerp, `web/game.js:6660-6664`). No layout reads in the frame path
(cache `innerWidth/innerHeight` on resize). Gate updates on the same
play/compare visibility as the mode table.

## Top risks

1. **Wrong centre azimuth lies about screen edges.** Travel-heading strip
   while orbited 90° shows `E` centred while the player sees south. S ships
   this knowingly (orbit recentres on roll); M must land before anyone
   trusts the strip while stopped-and-looking-around. Proof step 9 gates M.
2. **E/W mirror flip.** Three sign conventions meet here: map `atan2(dx,dy)`
   clockwise-positive, three.js `rotation.y = π/2 − h` (`web/game.js:6484`),
   canvas y-flip in the minimap (`web/game.js:2095,2157`). One flipped sign
   puts `E` where `W` belongs and every marker mirrored — plausible-looking
   and wrong. Proof step 2 is mandatory, not ceremonial.
3. **Survival top-edge crowding.** Clock + haul + strip + objective + toast
   stack into the top ~200 px on a 390-wide phone; the strip is the new
   tenant in a full building. If proof step 8 shows collisions, degrade by
   shrinking strip width to 240 px (2.0 px/deg) before touching panels.
4. **Bearing ≠ route.** Markers point through blocks/fields (same straight-
   line math as the spot arrow, `web/game.js:5526`). A diamond alone implies
   "goal that way" — acceptable, but copy must never promise a path; route
   bearing is L.
5. **Photo-marker flip-flop.** Nearest-unvisited selection changes target as
   the player rides (`web/game.js:5511-5516`), so the cyan diamond can jump
   between clusters (Turner Lindsey spots 2–6 vs strip spots 8–10,
   `web/photo_spots.js`). S/M accept this for consistency with the existing
   arrow text; pinned-sequence targeting is L.
6. **Off-screen = invisible (S without edge clamp).** If M's edge clamp
   slips, a behind-you goal shows nothing — the exact lost-player state the
   strip exists to prevent. Edge clamp is in M's definition of done, not a
   polish item.

## Slices

### S — cardinals + hFOV band, travel-heading centred (presentation only)

- Strip element + centre caret/readout + N/E/S/W, intercardinals inside
  band, 15°/45° ticks, hFOV band shading; centred on `player.h`.
- Mode gates per table (own id; hidden in `body.photo-mode`, title/pause/
  over/loading). Survival placement below clock/haul + objective shift.
- No markers yet. Proves geometry, sign conventions, crowding, perf.

### M — bearing markers + view-azimuth centre

- Objective diamond (survival step / skate photo target) with distance and
  edge clamp; photo number glyph and merge-ring rule; ledge stays text-only.
- Centre switches to view azimuth; travel wedge when |orbit| > 10°.
- Compare-mode station-yaw tick + marker suppression.

### L — route-aware and complete

- Route bearing: marker follows next road turn toward target (road-graph
  precedent: `planRouteNodes`, `web/game.js:6862-6868`) instead of
  straight-line.
- All unvisited photo spots as ticks with minimap-style declutter
  (≥18 px separation, nearest survives); visited spots as dim ticks.
- Pinned photo-tour sequence marker (replaces nearest-flip-flop); claimed
  site/home marker after the survival chain completes (site polygons in
  `web/base.js`).

## 390×844 proof bar (phone-first acceptance per slice)

Code-only completion is not completion. Captures at 390×844 (Safari, real
device or trusted device-toolbar) at 100% zoom:

1. **Cardinal sanity (S):** survival spawn and downtown skate spawn —
   centre readout (name + degrees) matches the minimap arrow's pointing
   direction against its `N` in the same frame (both visible in skate;
   survival: readout vs. known spawn road direction east).
2. **Mirror test (S):** face due east (readout `E 090°`) — `E` centred, `N`
   letter one quarter-window *left*, objective marker for an east target
   *right* of centre. Then due north: `N` centred, `E` right. Any swap =
   sign flip, stop and fix before proceeding.
3. **hFOV band (S):** skateboard band wider than car band in the same
   orientation (~81 px vs ~67 px at 281 px strip width); band widens again
   at top speed (speed FOV, `web/game.js:6660`). Off-band cardinal dimmed.
4. **Edge clamp (M):** survival, ride away from the strip objective until
   its bearing exceeds ±60° — diamond pinned at the correct edge (left when
   goal is behind-left), chevron outward, distance still legible; ride back
   and it slides in off the edge without popping.
5. **Photo merge (M):** skate, target the nearest unvisited spot — cyan
   number glyph present; steer to within 8° of the objective/photo bearing
   alignment case and confirm single merged diamond with ring, no double
   glyph. `#spot-hint` text and strip marker name the same spot number.
6. **Photo mode + compare (M):** F toggles strip off (clean capture, and a
   `saveShot` PNG contains no strip); raised again on exit. In compare,
   readout equals the station's `spot.yaw` (e.g. spot 2 → `214°`-class
   readout, SW) and the station tick sits at centre; objective marker gone.
7. **Orbit truth (M):** stopped, drag-orbit 90° left/right — strip cardinals
   track the view (screen-left world direction sits left of caret), travel
   wedge appears once |orbit| > 10° and vanishes on recenter.
8. **Survival crowding (S):** mid-lane capture plus a raid-hold capture at
   dusk — strip clear of clock/haul, objective (shifted) clear of strip and
   of the 172 px toast, marker still on the step target while raid text
   holds the objective line (`web/game.js:5557-5559`).
9. **Perf sanity (S/M):** 60 s ride including a full-spin turn — strip
   updates are transform-only (no per-frame `textContent` except on degree
   change; check via HUD text flicker at 100% zoom), fps governor does not
   step down (`web/game.js:2176-2209`), pad/buttons unaffected
   (`pointer-events:none`).

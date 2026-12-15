# SWARM3 2026-12-14 — Navigation / wayfinding audit (spot-dist arrow, objective guidance, minimap, photo spots)

> Cloud/light audit only: no browser, device, or code edits. Source read via
> junction `midnight-manor/rogersville-world/`: `index.html`, `web/game.js`
> (guidance slices), `web/objectives.js`, `web/survival_hud.js`,
> `web/photo_spots.js`, `web/entrance.js` (targeted), `web/base.js` (targeted).
> Line numbers junction-accurate as read; brief HEAD `9a35bbd`. Companion:
> `SWARM3_20261214_onboarding.md` (the discarded distance is its finding too;
> this doc covers *all* guidance surfaces, not just the survival lane).

## Verdict: CONCERNS — three guidance systems exist, and survival mode disables two of them

The non-survival game actually guides well: a relative-bearing arrow with live
distance to the nearest photo spot or ledge (`web/game.js:5505-5534`), a
north-up road minimap with heading arrow, `N`, and decluttered landmark labels
(`web/game.js:2052-2174`), and an entrance lane that spawns you already facing
the first objective (`web/entrance.js:19,181`). Sorted by mode, though, the
player who needs guidance most gets least: **survival mode hides both the
arrow and the minimap** (`index.html:110-113`), leaving the ~795 m onboarding
leg (`web/game.js:6848-6850`) with a text line, one 3.6 s hint toast, and a
distance the tracker already computes (`web/objectives.js:38-45,84-89`,
5 m-bucketed) that the shell discards (`web/game.js:6876` destructures only
`{step, index}`). The test harness spends that distance fine
(`web/objectives_test.html:115-119`) — the API is ready, the game just doesn't
render it. Meanwhile the minimap is goal-blind (no objective/photo/base marker
is ever plotted), so even in skate mode "where am I" works and "where's my
goal" doesn't, beyond a ±350 m window.

Fix order is cheap-first: render the already-computed objective distance (S),
then reuse the existing arrow math inside the survival objective line and add
edge-clamped goal dots to the minimap (M), then route-aware cues (L).

## Glossary (6)

- **Wayfinding** — the whole loop: knowing where you are, where the goal is,
  and which way to turn *right now*. This game has orientation (minimap `N` +
  heading) and goal distance (photo arrow) but never both at once in survival.
- **Breadcrumb** — a persistent, glanceable cue to the *current* goal that
  survives looking away: objective text + live distance + direction. Today the
  survival breadcrumb is text-only; the distance half is computed and dropped.
- **Landmark label** — a named place pinned on the minimap (Town Hall, Church,
  Turner Lindsey, US-72 strip; `web/game.js:2075-2087`). Only 4 exist, only
  render inside the ±350 m window, at 9 px (`web/game.js:2136-2153`).
- **Bearing vs route** — a bearing is the straight-line direction to a goal
  (what the spot arrow shows, `web/game.js:5526-5530`); a route is the road
  path there. Every cue in the game is a bearing; none follows roads, so the
  arrow routinely points through blocks and fields.
- **Goal-blind map** — a minimap that shows terrain/roads/heading but never
  plots the player's current goal. The minimap here plots roads, grind spots,
  and traffic (`web/game.js:2099-2133`) — never the objective, a photo spot
  (except spot 8 borrowed as the strip label, `web/game.js:2085-2086`), loot,
  or a base site.
- **Edge-clamped marker** — a goal dot pinned to the map edge pointing toward
  an off-window goal. Absent: anything outside ±350 m simply isn't drawn
  (`web/game.js:2142`), so the minimap gives zero "goal is that-a-way" signal
  for most of the onboarding leg.

## Guidance inventory (every system found, targeted)

| # | System | Mode(s) | What it shows | Source |
|---|---|---|---|---|
| 1 | Spot arrow + distance (`#spot-hint`) | Play, non-survival; photo tour unfinished wins, else nearest ledge if skating | Rotating ▲ by relative bearing + `NNN m · Photo spot n · x/10`, or `NNN m to a ledge` | `web/game.js:5505-5534`; CSS `index.html:26-30,134` |
| 2 | Survival objective line + hint toasts | Survival | Step text (`Pass the sign` → `Reach the US-72 strip` → `Find… Town Hall`), hint toast 3.6 s on advance only. **No distance, no arrow.** | `web/game.js:6844-6854,6874-6893`; `web/survival_hud.js:86-94,394-395` |
| 3 | Minimap (150×150, ~700 m window, north-up) | Play; **hidden in survival & photo mode** | Roads, blue grind dots, orange traffic, 4 landmark labels, player heading arrow, `N` | `web/game.js:2052-2174`; hidden `index.html:110-113`, `web/game.js:4186-4194` |
| 4 | Photo-spot system | Play (stamp), compare anywhere | Stamp at 25 m radius with toast + count; compare teleports camera to station, `#cmp-info` gives spot name/yaw/face + stamped-or-not; exit restores saved pose | `web/game.js:1284-1335,2748-2824`; spots `web/photo_spots.js` |
| 5 | Entrance set piece (environmental lane) | Survival spawn | Spawn facing the town sign ~44 m in; QUARANTINE/BRIDGE OUT boards channel the first metres. Lane guidance ends at the sign. | `web/entrance.js:16-19,172-285`; step coords `web/game.js:6845-6847` |
| 6 | Loot-node lane | Survival | ≤10 scavenge nodes planned along spawn→strip route (55 m spacing); prompt only appears in proximity (`E / USE · …`). No marker or distance. | `web/game.js:6862-6872` |
| 7 | Raid telegraph override | Survival, raid nights | At 0.5/0.75 day progress the objective line is *replaced* by raid text and re-asserted every HUD tick until dawn | `web/game.js:4915-4942,5554-5559` |
| 8 | Base-site claim cue | Survival build | `Walk to <site> to claim it` toast, 2 s, when switching to a site you're not standing in. No distance/marker (site polygon exists, `web/base.js:338-339,654-660`). | `web/game.js:4965-4970` |
| 9 | Controls hint line (`#hint`) | All play starts | Ride/ollie/pause keys for 7 s, then fades. Controls, not direction. | `web/game.js:5849-5858`; `index.html:39-43,138` |

Not found (searched): compass strip or heading readout in HUD, breadcrumb
trail of travelled path, route line on minimap, off-screen goal indicator,
distance-to-home/site anywhere, turn-by-turn cues. Street-blade signs exist as
world assets but nothing in the audited slices guarantees they read from the
phone chase camera — treated as unverified, not as a guidance system.

## Top 5 lost-player risks (phone-first)

1. **Survival onboarding lane is guidance-free for ~800 m.** Survival hides
   `#spot-hint` and `#minimap` (`index.html:110-113`), and the objective
   distance is discarded (`web/objectives.js:44` emits it, bucketed at 5 m in
   `web/objectives.js:13,84-89`; `web/game.js:6876` keeps `{step, index}`).
   Wrong-way feedback is zero: the text is identical at 10 m or 700 m out, the
   "Follow US-72 east" hint fires once for 3.6 s on step entry
   (`web/game.js:6886`), and there is no `N` on screen. On a 390 px phone with
   drag-look, riding west reads exactly like riding east (the softlock shape
   named in the onboarding audit).
2. **The minimap can't answer "which way is my goal?"** It plots roads/grind/
   traffic only (`web/game.js:2099-2133`), labels are skipped outside the
   ±350 m window (`web/game.js:2142`), and the one strip label sits at photo
   spot 8 (`2081,-2598`, `web/game.js:2085-2086`) — ~180 m from the actual
   strip objective point (`2255,-2655`, `web/game.js:6850`), a near-miss
   landmark that can strand a player who "arrives" at the label. Labels are
   9 px on a 150 px canvas (`web/game.js:2138,2056-2058`) competing with the
   pad at bottom-right.
3. **The spot arrow points at the nearest unvisited spot, not the next sane
   one.** Selection is pure straight-line distance over unvisited spots
   (`web/game.js:5511-5516`); spots 2–6 cluster on Turner Lindsey while 7 is
   ~2.2 km north and 8–10 sit ~3 km south-east (`web/photo_spots.js`), so the
   arrow flips targets as you ride and points through buildings (bearing, not
   route). The label gives a number, not a name/face — `spot.name`/`face`
   only appear after compare teleports you there (`web/game.js:2817-2820`).
   Stamp radius is 25 m (`web/game.js:1284`) with no in-range cue beyond the
   shrinking distance.
4. **Guidance switches off at completion edges.** Tour done + non-skate
   vehicle → no arrow target at all (`web/game.js:5518` gates the ledge
   fallback on `player.type === 'skate'`; opacity 0 at `web/game.js:5532-5534`),
   leaving a timed/free run with a blank top-centre. In survival, chain
   complete collapses to "Survive the swarm — build and hold"
   (`web/game.js:6884,6890`) with no direction to your site, loot, or home;
   claiming another site is a 2 s "Walk to X" toast (`web/game.js:4968`).
5. **Guidance gets overwritten exactly when it's darkest.** Raid telegraphs
   replace the objective text at day-progress 0.5/0.75 and
   `updateSurvivalHud` re-asserts the hold every 200 ms until dawn
   (`web/game.js:4920-4940,5557-5559`) — a player still mid-lane at dusk loses
   their destination text with no distance/arrow compensation. All hint-tier
   text is transient (3.6 s objective hint, 7 s controls line at
   `web/game.js:5856`) and the two persistent cues are the smallest text in
   the game: spot-hint 12 px (`index.html:27`), minimap labels 9 px. Phone
   legibility of both is unproven (no captures in this audit — see proof bar).

## Slices (spend existing distances first)

### S — render what is already computed (no new systems)

- **S1 · Objective distance in the survival line.** Cache the `distance`
  already emitted by `web/objectives.js:38-45` (guard `objMuted`,
  `web/game.js:6877`) and append `· NNN m` where step text is set
  (`web/game.js:6885,5933,5557`). The 5 m bucketing throttles DOM writes to
  existing behaviour; the harness at `web/objectives_test.html:115-119`
  proves the payload shape. Keep `raidObjectiveHold` text clean — append
  distance only on the step-text branch so raid text isn't mangled.
- **S2 · Name the arrow's target.** The photo label already knows the spot;
  swap `Photo spot n` for `spot.name` short form (data at
  `web/photo_spots.js:6-13` etc.) and add metres via the existing `nearD`
  (`web/game.js:5530`). Same line, zero new math.

### M — reuse existing surfaces, add direction

- **M1 · Arrow glyph inside the survival objective line.** Reuse the
  relative-bearing math at `web/game.js:5526-5530` against the current step's
  `x/y` (steps already carry coords, `web/game.js:6844-6854`) and rotate a ▲
  span in the objective line instead of unhiding `#spot-hint` (survival CSS at
  `index.html:110-113` stays untouched). Wrong-way rides get instant feedback.
- **M2 · Minimap goal dot, edge-clamped.** Plot current objective (survival)
  / nearest unvisited photo spot (play) as a dot, clamped to the edge with the
  existing label declutter pattern (`web/game.js:2134-2153`) when outside
  ±350 m. Also unhide the minimap in survival *only* with goal dot + roads
  (suppress grind/traffic dots there — they're skate/traffic info,
  `web/game.js:2120-2133`).
- **M3 · Site distance on the claim toast.** Site polygons already exist
  (`web/base.js:654-660`, corner origin at `web/base.js:338-339`); append
  `· NNN m` to the `Walk to …` toast (`web/game.js:4968`) from player pos to
  polygon centroid — same one-`hypot` pattern as `web/objectives.js:48-50`.

### L — route-aware guidance (new logic, defer until S/M prove out)

- **L1 · Route bearing instead of straight-line bearing** for the spot arrow
  and objective arrow: next road-turn cue along `town.roads` polylines
  (precedent: `planRouteNodes` routing at `web/game.js:6862-6868`).
- **L2 · Breadcrumb trail**: faint visited-path line on the minimap (photo
  stamps already tracked at `web/game.js:1286,1313-1314`) so "back the way I
  came" is always answerable.
- **L3 · Compass strip** in the survival HUD (heading `N` already drawn on the
  minimap at `web/game.js:2163-2165`; a strip needs no map at all).

## 390×844 proof bar (phone-first acceptance for any slice above)

Code-only completion is not completion. Each slice ships with captures at
390×844 (Safari, real device or trusted device-toolbar capture) showing:

1. **Wrong-way test (S1/M1):** survival spawn, ride *west* 3 s — objective
   line distance visibly *increases* and arrow (M1) points back east; then
   ride the correct lane and confirm distance shrinks in 5 m steps without
   layout jump (the 2-line clamp at `web/survival_hud.js:94` and 78 vw width
   at `web/survival_hud.js:166` must not clip the appended distance).
2. **Mid-lane glance (S1):** screenshot mid-strip-leg; objective text +
   distance readable at 100% zoom, no overlap with toast/clock slots
   (`web/survival_hud.js:86-94`), pad untouched (guidance stays
   `pointer-events:none`).
3. **Minimap legibility (M2):** crop at 100% — 9 px labels and goal dot
   identifiable beside the pad; goal dot at map edge when objective is
   >350 m out (spawn shot), centred when in-window.
4. **Arrow target (S2):** non-survival capture >1 km from target spot —
   label shows spot *name* + metres, fits one line at 390 px (`index.html:26-30`
   has no `max-width`; confirm no horizontal overflow).
5. **Dusk override (S1):** raid-night telegraph capture — destination
   distance still visible or explicitly replaced by design, not silently
   blanked (`web/game.js:5557-5559`).
6. **Perf sanity:** guidance DOM writes stay on existing throttles (objectives
   5 m bucket, survival HUD 200 ms at `web/game.js:5544`, minimap 0.1 s tick
   at `web/game.js:2169-2174`) — capture shows no new per-frame text writes.

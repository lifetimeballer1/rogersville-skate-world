# SWARM3 2026-12-14 — Free-skate sandbox content (minute 10–60 audit)

Scope: untimed free skate + post-objective survival, code at HEAD `85415a4`
(per spawn brief). Sources: `web/game.js`, `web/objectives.js`,
`web/photo_spots.js`, `web/base.js`, `web/scavenge.js`, `index.html`.
Code audit only — no browser run, no edits.

## Verdict: FAIL for minute 10–60, PASS for minute 0–10

The sandbox has real affordances (12 vehicles, 10 photo stations, build
mode, traffic, TOD cycle, emotes) but **no goal generator after the finite
lists run out**. Both untimed modes end in the same place: free skate's
9 challenges + 10-spot tour reset only on Restart; survival's 3-step chain
ends at Town Hall and is replaced forever by the literal text
"Survive the swarm — build and hold" (`game.js:6884,6890`). MDA-wise the
design delivers Challenge/Discovery for ~10 min, then only Sensation
(riding around) — no new Dynamics can emerge because nothing issues a new
goal, route, or constraint. SDT Competence needs readable "what next +
why did I improve"; after the lists complete, feedback collapses to score
with no target (timed runs have 2,500; free skate has none, `game.js:93,5489`).

## Glossary (6)

- **Free skate** — `startRun(timed=false, survival=false)`: no clock,
  `hudTime='free'`, ends only via pause → Restart/Quit (`game.js:5804-5805,5489`).
- **Photo Tour** — 10 stations (`PHOTO_SPOTS`), 25 m proximity stamp;
  lifetime `rsw.photo.v1`, per-run set resets each `startRun` (`game.js:1284-1334`).
- **Chain** — survival's 3 position steps (`SURVIVAL_STEPS`, `game.js:6844-6854`);
  `objectives.js` completes a step inside radius, never revisits, `progress()=1` at end.
- **Extras** — toggleable grind rails/ledges (`grindSpots`, `game.js:2423-2425,3478`).
- **Build mode** — `base.js` palette, 8 piece types, ≤64 pieces, `rsw.base.v1`;
  free-skate anywhere (`!state.timed`), survival only inside the active site (`game.js:5143-5145`).
- **Directive** — (proposed) the missing post-list goal unit: one ephemeral
  position/count prompt generated from existing coordinates, ≤15 min cycle.

## Sandbox affordance inventory

| Affordance | Free skate | Survival post-chain | Limit |
|---|---|---|---|
| Vehicles | 12 types, never locked (`3899-3900` early-return when `!survival`) | tiered by day: bike D2, cars D5, pickup D7, SUV D8; bike/ebike early-unlock on chain complete (`3884-3907`) | 5 variants are param clones of base cars; longboard ≡ skate params (`game.js:207-222`) |
| Scoring tricks | ollie/spin/grind/manual, combo, `state.spots` grind-hit set | score suppressed (`award` gates on `state.survival` paths, `138,5400`) | `state.spots.size` only displayed on the over screen (`6044`) — which free skate never reaches |
| Challenges | 9 one-shot per run, lifetime bests in `rsw.challenges`, Victory emote on complete (`1256-1366`) | n/a (haul instead) | reset only via Restart; no tiers |
| Photo Tour / Compare | stamp by proximity; Compare (`C`) pauses, teleports to station, advances index, **never stamps** (`1306-1309,2780-2824`) | compare = inspection only, no stamp (`2819-2820`) | stamp is presence, not photography |
| Photo mode | hide-HUD (`F`) + `saveShot()` PNG download (`5312-5339`) | button hidden in survival (`index.html:113`) | no album, no in-game credit for framing a shot |
| Time of day | manual cycle Dawn/Noon/Golden/Dusk, `T` (`3994,4166-4180,5308`) | automatic day clock drives `daynight` + swarm | free-skate TOD never advances on its own; no TOD-linked goals |
| Town life | ambient traffic + pedestrians as obstacles; Traffic Dodge ×5 challenge (`1263,1884`) | traffic hidden ("apocalypse emptied US-72", `6471-6477`) | traffic is hazard, not toy/interactable |
| Build | anywhere, 8 pieces (campfire…garden_plot, `base.js:70-156`) | active site only; pauses day clock + swarm while building (`6419`) | pieces are survival-functional; none are skateable ramps/ledges |
| Scavenge | — | ≤10 loot nodes on entrance→strip route, refill at dawn (`6862-6868,6431-6432`) | same route every day |
| Emotes/riders | Wave/Point manual; Victory queued on challenge complete (`1416-1463`) | same rigs | expression only, no goal attached |
| Guidance arrow | nearest unvisited photo spot, else nearest ledge (skate only) (`5510-5534`) | objective line only | after tour complete + on bike/car, arrow goes dark |

Survival's genuine post-chain loop is the repeating day: cycle
240 s (D1) → 210 s (D2–4) → 120 s (D5+) (`98-105`), loot refill and
vehicle unlocks at dawn (`6426-6452`), night raid from 0.8 of cycle
(`6457-6460`), build/repair at the site. That is a *maintenance* loop —
it repeats, it does not escalate goals (contrast
`SWARM3_20261214_endless.md`, which audits the Day-8→30 tail; this doc
covers the first hour, where the chain ends on Day 1).

## Top 5 emptiness gaps

1. **No goal generation after finite lists exhaust (the core gap).**
   Free skate: 9 challenges (`1256-1266`) + 10 stamps, then `chalDone`
   stays full until Restart. Survival: `createObjectives` is a one-way
   linear chain (`objectives.js:55-82`); `current()` returns `null`
   forever after step 3. A player who speed-runs Town Hall (~2–3 min at
   skate speed from spawn) or finishes Tour+challenges by minute ~10
   faces a HUD with no next action except "build and hold". This is the
   minute-10 cliff: every existing system is a *once* system.

2. **Progress that exists but is never shown in free skate.**
   `state.spots` (every grind spot ever hit this run, `6378`) is
   collected but only rendered in `finishRun` — unreachable in free
   skate, which has no finish. No elapsed-time display either
   (`hudTime='free'`, `5489`). The player cannot answer "what have I
   done this session / how long have I been out?" — Competence feedback
   (SDT) and the natural stopping-point/return-reason of a macro-loop
   both fail. Pause menu shows challenge rows only if the player opens it.

3. **Photo/compare is a QA tool wearing a goal's clothes.**
   The stamp triggers on 25 m proximity (`1312`), not on taking a photo;
   Compare explicitly never stamps and teleports with `v=0`
   (`1308,2809-2811`); `saveShot()` downloads a PNG but grants nothing
   and keeps no album (`5327-5339`). There is no framed-shot, TOD-variant,
   or vehicle-variant tier — so the richest Discovery system in the game
   (10 real photographed stations) is exhausted by *visiting*, not by
   *making*. In survival it is disabled as a goal entirely.

4. **Vehicle playgrounds are a menu, not a set of routes.**
   12 selectable types but most are cosmetic clones (police/taxi = sedan
   params verbatim, `208-211`); the only vehicle-specific goals are
   Top Speed 40+ mph and Traffic Dodge (`1263-1264`), both one-shot.
   No checkpoint routes, laps, or per-vehicle lines exist — despite
   `PHOTO_SPOTS` already being an ordered, geographically spread
   checkpoint list and `trafficGraph` already modelling routable roads.
   Survival gates vehicles by day (to D8) but unlocks are the *only*
   macro-milestones, and nothing asks the player to *do* anything with
   each new tier.

5. **No toys, no return hooks: static TOD + identical days.**
   Free-skate time-of-day is manual-only (4 presets, `T` key) — the town
   never drifts to Golden Hour on its own, so ambience stops being a
   reason to stay. Survival days repeat the same ≤10-node loot route
   (`planRouteNodes` from sign to strip, `6862-6868`) and same raid
   pattern at a *shorter* cycle after D5 (120 s), i.e. repetition
   accelerates. There are no movable props, no placeable skateable
   pieces (build palette is campfire/fence/stash…), no rotating prompts,
   and no daily/session seed — nothing differs between minute 12 and
   minute 40 except what the player invents unaided. Supporting docs:
   challenge repeatability (`SWARM3_20261214_challenges.md` gap 2),
   endless tail (`SWARM3_20261214_endless.md`).

## Slices reusing existing systems (no new assets/files beyond data)

### S — hours, tuning/display only (ship first, in order)

- **S1 Surface the session.** Show elapsed free-skate time (`free 12:34`)
  and `spots.size` + Tour `x/10` in HUD/pause. Pure display of values
  already tracked (`state.spots:6378`, `photoRunVisited:5510`). Kills Gap 2.
- **S2 Ephemeral Directive card (the Gap-1 fix, minimal form).** On
  Tour-complete (free skate) or chain-complete (survival), generate one
  directive at a time from existing coordinates — next unvisited
  `grindSpots` cluster, a named `PHOTO_SPOTS` station at a different TOD,
  a loot route run, "repair one damaged piece" — rendered through the
  existing objective line/toast (`hud.setObjective`, `5557-5559`), and
  advanced via `objectives.setSteps()` (`objectives.js:112`). **Ephemeral
  per session, never persisted into `objIndex`** (persisting a generated
  list would corrupt the replay-restore at `5880-5886`); regenerate on
  `startRun`. Refreshes every completion, ≤15 min cadence.
- **S3 Stamp the shot, not the postcode.** In `saveShot()` (`5327`), if
  photo mode is on and the camera is within the station radius, call the
  existing stamp path; add "★ framed" variant flag in `photoLife`
  (already a versioned object, `1285`). Makes Photo Tour a verb again.
- **S4 Golden-hour drift.** In free skate only, auto-advance
  `applyTimeOfDay` every N minutes (data knob next to `TOD_ORDER`), so a
  long session visibly changes light without input. Zero new systems.

### M — one systems pass each, still no new assets

- **M1 Challenge tiers II/III.** Extend `CHALLENGES` entries with tier
  multipliers; `chalBest` persistence (`1271-1279`) already stores
  lifetime bests, so Tier II = target×2 with the same `chalSet/award`
  plumbing. Restart stops being the only replay button.
- **M2 Skateable build pieces.** Add ramp/ledge/box builders to
  `base.js` `BUILDERS` (rotated boxes — the parts system already supports
  `rot`, `base.js:69`), register placements into `grindSpots` on build
  exit (`rebuildBaseColliders` hook, `5165`), free-skate placement only
  (gate exists, `5143`). Turns build mode into a toy, not just shelter.
- **M3 Town Loop routes.** Chain `PHOTO_SPOTS` (or a road-graph route
  from `trafficGraph`) via `createObjectives` as a vehicle-tagged
  checkpoint run ("Town Loop — sedan"), timed optionally with existing
  `state.time`. Gives each vehicle tier a *job* (Gap 4) with zero new geometry.
- **M4 Survival daily directive.** At dawn (hook exists, `6452`), issue
  one directive from existing pools: extend the loot route beyond
  entrance→strip using `planRouteNodes` over `town.buildings` (already
  the input, `6863`), a build-count, or a repair. Vehicle unlock days
  D5/D7/D8 become directive destinations instead of silent menu changes.

### L — owner calls, larger swings

- **L1 Photo album / postcards.** Persist framed shots per station×TOD×
  vehicle (thumbnails are the risk: phone storage/perf — prefer
  download + in-game checklist, no stored pixels, v1).
- **L2 Best-line ghost.** Record `{x,y,h,v}` for the best-scoring
  segment and replay it (rigs already keyframe-driven). The strongest
  minute-30 hook for trick players; also the most work — defer until
  S1–M1 prove retention moves.
- **L3 Seeded daily town.** Date-seeded directive set + TOD + traffic
  density, so "come back tomorrow" exists. Needs a save-version decision
  alongside `rsw.survival.v1`/`rsw.photo.v1` — owner call, not a slice.

## Proof bar

- **Headless probes (existing handles):** `__rsw.chalDone()`,
  `chalRun()`, `photoTour()`, `survival.objectives.progress()/stepIndex()`
  (`5354-5359,6899`). Scripted check: force all challenges + Tour
  complete in free skate → within one frame a Directive is displayed
  (S2); force chain complete in survival → directive replaces
  "build and hold" and `objIndex` save/reload still replays correctly
  (no regression at `5880-5886`).
- **Playtest (the real bar):** fresh player, free skate, no instructions
  beyond title. At minute 15 (≈ after lists plausibly complete) the
  player can name their current goal without opening pause; at minute
  30 they have completed ≥2 generated directives. Survival: a Day-1
  completionist still has a named objective (not "build and hold") at
  minute 20. Phone-verifiable at 390×844: directive text + toast stack
  must not overlap the survival toast slot (`index.html:110-114`).
- **Non-goals confirmed unchanged:** timed 2:00 run untouched; build mode
  still pauses survival clock (`6419`); compare still never stamps
  during teleport (`1308`) — S3 stamps only via `saveShot` in photo mode.

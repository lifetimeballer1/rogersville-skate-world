# SWARM3 2026-12-14 — Timed-run challenge variety + scoring design

> Cloud/light audit only: no browser, code, or Blender edits. Source read via
> junction `midnight-manor/rogersville-world/`: `web/game.js` (challenges
> :1252-1407, scoring :5375-5482, grind :6364-6413, run lifecycle
> :5795-5861/:6020-6050, spot generation :3482-3505/:3658-3668),
> `web/photo_spots.js`, `docs/coverage/SWARM_20261214_level.md` §3.
> Line numbers are junction-accurate as read; re-grep before fixing on live HEAD.

## Verdict: CONCERNS — a sound core loop wearing a 9-item list, not a challenge system

The timed run has real bones: a fixed 2:00 clock (`RUN_SECONDS=120`,
`game.js:92`), a binary pass mark (`RUN_TARGET=2500`, `:93`), an escalating
combo (`x1→x8`, `:5375-5377`), readable trick payoffs, and a per-run trick log
on the results panel (`:51-87`). The 9 session challenges (`:1256-1266`) pay
through the same `award()` path as tricks, persist lifetime bests, and reset
cleanly per run.

But as a *variety + scoring* system it is one fixed shopping list plus one
grind farm. Every run shows the same 9 challenges in the same order at the
same targets; several are impossible for the vehicle in hand (top-speed is
hard-gated off skate, kickflip/grind off bike/car, Photo Tour off a 120 s
skate run); challenge bonuses alone sum to 2,800 base — more than the 2,500
pass mark — and are multiplied by the combo they themselves feed, up to x8.
Grindable surface is a guaranteed 3 props (2 ledges + 1 rail, 4 m each) at the
downtown spawn block plus an uncounted 16 % roll on downtown storefronts —
nothing on Turner Lindsey, US-72, or at any photo spot. At skate speed a 4 m
ledge is traversed in ~0.5–0.7 s, so the grind combo-tick (>1.2 s) almost
never fires, while a held manual on any straight road is the dominant score
engine and its only counter (pitch bail) is the sole risk. No test pins any
of it (`tests/` has zero hits for `CHALLENGES`/`grindSpots`/`comboMult`).

Fix order: S-slices (feasible set per vehicle, flat challenge pay, 2 extra
grind clusters on the downtown lane) before any new challenge content.

## Glossary (6)

- **Feasible set** — the challenges actually completable by the current
  vehicle inside 120 s. Today the game shows the union across all vehicles
  (9) while the feasible set is ~6 skate / ~4 bike / ~2–3 car. Variety that
  cannot be attempted is not variety; it is menu noise.
- **Loop farm** — a repeatable score action whose pay grows faster than its
  risk. Held manual: 25 pts/s × rising multiplier, combo timer floored at
  1.2 s while held, exit pop ×2 — the only stop is a pitch bail past 35°.
- **Combo leverage** — `award()` pays `points × comboMult()` *and* adds +1
  combo (`:5388-5397`), so bonuses both scale with and extend the multiplier.
  At x8 a 300-pt bonus pays 2,400 — nearly the whole pass mark — for a
  one-time checklist tick.
- **Lane** — a chain of grind spots spaced for run-up + traverse + landing
  (≥15 m apart, ≥6 m long), as opposed to a *cluster* (3 props within 32 m at
  spawn). The town has one cluster; it has no lane.
- **Spot reuse decay** — diminishing pay for grinding the same spot/index
  again in a run. Absent today: `state.spots` counts unique spots for the
  results line (`:6044`) but pay never decays, so 15 passes on one ledge is
  optimal play, not degenerate play.
- **Tiered target** — a second, harder completion of the same sampler
  (Kickflip ×3 → ×10) reusing the existing per-run counter. The monotonic
  `chalSet` max-counter (`:1351`) already supports this; nobody ships it.

## Challenge inventory (the whole set — `game.js:1256-1266`)

All 9 always listed in pause (`buildChallengesMenu`, `:1378-1406`), reset per
run (`resetChallenges`, `:1368-1374`, called from `startRun` `:5821`), bonus
paid **once per run** through `award()` (:1354-1356), lifetime best persisted
to `rsw.challenges` (:1271-1280). Base bonuses sum to **2,800** (pass mark
2,500) before any multiplier.

| # | Challenge | Target | Bonus | Sampler (existing hook) | Feasible in 120 s |
|---|-----------|--------|-------|------------------------|-------------------|
| 1 | First Blood — score 500 | 500 pts | 300 | per-frame `chalSet` at `state.score>=500` (`:6469`) | skate/bike yes; car only via challenge bonuses themselves |
| 2 | Kickflip ×3 | 3 flips | 250 | `landTrick` flip turns (`:5479`) — skate only | skate only |
| 3 | Shove-it ×3 | 3 landed | 250 | `landTrick` odd 180 steps (`:5480`) — skate only | skate only |
| 4 | Grind 50 m total | 50 m | 300 | `chalAdd('grind',\|v\|·dt)` while grinding (`:6406`) — skate only | skate only; ≥15 edge-to-edge passes on 4 m spots |
| 5 | Manual 5 s total | 5 s | 250 | `chalAdd('manualT',dt)` (`:6281`) — skate tail / bike wheelie | skate, bike |
| 6 | Airtime 10 s total | 10 s | 250 | airborne `chalAdd('airT',dt)` (`:6227`) | skate, bike (car cannot ollie) |
| 7 | Traffic Dodge ×5 | 5 near-misses | 400 | within 0.05–1.5 m of car box at v>6, 4 s/car cooldown (`:1888-1896`) | bike/car realistically; skate terminal ~5.8 m/s flat |
| 8 | Top Speed 40+ mph | 40 mph | 300 | `chalSet('topSpeed', v·2.237)`, **non-skate only** (`:6468`) | car-cat only (bike terminal ≈7.4 m/s ≈17 mph; skate capped ~22) |
| 9 | Photo Tour — all 10 spots | 10/10 | 500 | 25 m proximity stamp (`:1308-1335`), lifetime bank `rsw.photo.v1` | free skate / car tour; not a 120 s skate run (route >4 km vs ~960 m max skate range) |

Scoring rates feeding the same score (all pre-multiplier unless noted):
air trick `30 + 70·air + 0.45·spin°`, +120/flip-turn, +80/shove-step, ×2 pop
out of manual (`:5465-5477`); manual/wheelie 25 pts/s (`:6278`); grind 16 pts/s
(`:6407`) **plus an exit lump `10 + 20·timer` paid flat, unmultiplied**
(`:6389-6394`); bail −25 pts, combo 0, v=0 (`:5405-5417`). Combo: +1 per
`award`, +1 per 1.2 s of manual/grind after 1.2 s, 4 s idle timer, multiplier
`min(8, 1+floor(combo/2))` — x8 at combo 14 (`:5375-5394`, `:6152-6155`).

## Top 5 gaps

### 1. Variety is vehicle-fragmented, and the menu hides it
The 9-item list is a union over skate/bike/car; per run, 3–7 items are dead
on arrival (see feasibility column) with no marker, grey-out, or vehicle
filter. The two biggest bonuses (Photo Tour 500, Dodge 400) are the two least
available to the default skate run the 2:00 mode is named for. A skate player
chasing "Session made!" sees a 9-item checklist of which ~6 can fire; a car
player sees 2–3. This is the variety problem in one line — the set is fixed,
so it cannot adapt.

### 2. Repeatability: same list, same targets, same order, forever
`resetChallenges` zeroes counters but nothing rotates, draws, tiers, or
escalates. Completion is once-per-run with flat pay; lifetime best is a
monotonic max (`:1351-1353`) that never asks for more. After run ~10 a player
has seen every tick the system owns; runs 11+ differ only in score. There is
no per-run draw (e.g. 4-of-feasible), no Tier-II target, no time bonus, no
spot-chain challenge — despite `state.spots` (unique grind spots), spin
classes (180/360/720 labels exist at `:5463-5464`), pop kind, and bails all
being counted already and none of them fed to a challenge.

### 3. Scoring curve: bonuses out-pay the pass mark, combo pays for itself
Worked numbers (base, before multiplier): all-challenge sum 2,800 > target
2,500; a charged flat ollie ≈119, +kickflip+360 ≈401 → at x8 ≈3,208, passing
the run with one trick; Manual 5 s + Grind 50 m + Airtime 10 s are 800 of
low-risk accumulation available on one straight street. Because `award()`
multiplies by current combo *and* increments it (`:5389-5394`), late-run
completions are worth up to 8× early ones for identical acts — the curve
rewards order, not effort, and First Blood (300) pays out *after* reaching
500, i.e. the bonus helps reach the score it celebrates. Meanwhile the grind
exit lump bypasses the multiplier entirely — the two continuous tricks are
inconsistent with each other. Bail cost (−25) is noise against any of the
above, so trick spam has no economy brake.

### 4. Grind scarcity: one 3-prop cluster, 4 m spots, no lane
Guaranteed surface is exactly the spawn block loop (`:3485-3504`): candidates
at along ∈ {−16,−6,6,16} × side ±11 m, hard cap `placed>=3` (2 ledges + 1
rail, len 4.0, lift 0.47), gated by `clearOfBuildings`. The only other source
is `rnd()<0.16` per downtown/retail street building (`:3658-3668`, seeded LCG
`:2609-2612`) — real, but uncounted in any data file or test, downtown-only,
and still 4 m. Consequences: (a) the 50 m grind target needs ≥15 full passes
(usable along-window ≈3.45 m: entry `|along|≤1.7`, exit `>1.75`, `:6372/:6388`);
(b) at skate terminal speed a pass lasts ~0.5–0.7 s, under the 1.2 s combo
tick and barely over the 0.6 s exit-combo tick (`:6395-6410`) — the grind
combo loop is effectively decorative; (c) Turner Lindsey, US-72 and all 10
photo spots are grind-dead, so the HUD's "nearest ledge" hint
(`:5518-5524`) and minimap dots (`:2120-2126`) faithfully point at one
downtown cluster forever (SWARM level §3 says the same; code has since added
the downtown 16 % roll, which does not change the lane picture).

### 5. Feedback: progress lives only in pause; results don't report the set
Challenge progress is visible only by pausing (`:1378-1406`); the HUD shows
no challenge line, and completion is a toast that shares the 1.7 s message
slot. The results panel shows score/best/spot-count and a trick log sorted by
points (`:64-87`) — challenge completions appear only as buried log lines,
there is no x/9 summary, no completion time, no peak combo, no bail count,
and unfinished feasible challenges are not named as the reason for the miss
(the miss line is generic, `:6041`). A design system whose outcomes are
invisible at the moment they are judged cannot teach the next run.

## Slices (existing systems only — no new mechanics, assets, or files beyond data)

### S — days, data + small code
- **S1. Feasible-set filter in pause.** Tag each `CHALLENGES` entry with its
  vehicle gate (the gates already exist at the samplers: skate-only
  kickflip/shove/grind, non-skate topSpeed, ollie-capable airT/manualT) and
  render infeasible rows dimmed with "skateboard only" / "needs a car" text
  in `buildChallengesMenu`. Zero sampler changes; makes the real variety
  (6/4/3) legible instead of fake.
- **S2. Flat challenge pay (curve knob).** Pay `def.bonus` at ×1 — add a
  no-multiplier path beside `award()` for `chalSet` completion (`:1356`) —
  and multiply the grind exit lump by `comboMult()` for consistency with
  manual/air. Keeps combo for tricks, stops bonuses out-paying the target.
  Re-tune candidates for boss: bonuses as listed, or First Blood 300→150
  (it is a milestone, not a trick).
- **S3. Two more grind clusters on the downtown lane.** Generalise the spawn
  loop (`:3485-3504`) over anchors: photo #10 Wheeler/Town Hall (already the
  spawn area), #9 fuel forecourt (2255,−2680) and #8 US-72 strip (2081,−2598)
  — ~215–300 m legs, inside a 120 s skate run at 8 m/s cap. Same
  `clearOfBuildings` gate, `extras` paint buffer, `ledgeProp`/`handrailProp`,
  `len:4.0, lift:0.47`. Minimap dots and HUD nearest-ledge hint pick them up
  for free. Turner Lindsey clusters are deliberately *not* in S — unreachable
  in a timed skate run (see M2/L2).

### M — one systems pass each, still no new assets
- **M1. Tier-II targets + 4 new samplers from counters that already exist.**
  (a) Tier-II entries reusing the same ids' counters (kickflip ×10, grind
  150 m, manual 20 s, airtime 30 s) with their own bonus rows — `chalSet`'s
  monotonic counter supports it, `landTrick`/manual/grind hooks unchanged.
  (b) `spots` challenge ("grind 5 different spots") fed by the existing
  `state.spots` Set at grind start (`:6378`). (c) "360 ×2" from the existing
  spin classes (`:5463-5464`). (d) "Manual pop ×3" from `popKind` (`:5474-5477`).
  Each is 1–3 lines at an existing hook.
- **M2. A real lane, Wheeler → US-72.** Extend S3 anchors into a spaced lane:
  clusters every ~60–100 m along the Wheeler/US-72 frontage roads using the
  same prop functions, but with `len` 6–8 m at lane anchors (the `len`
  parameter already exists in `ledgeProp`/`handrailProp` `:2997-3007`; spots
  store it at `:3500/:3666`). 8 m at ~4 m/s entry ≈2 s traverse — the grind
  combo tick and exit lump start to mean something, and chaining
  spot→spot→spot within one combo becomes the intended skilled line.
- **M3. Results-screen challenge summary.** In `finishRun` (`:6031-6049`),
  render `chalDone` as x/9 (feasible-adjusted per S1) with missing feasible
  items named, reusing the trick-log panel container; optionally track peak
  combo (one `Math.max` beside `:5376`) and bail count (beside `:5405`).
  The 2:00 verdict should say *why*.

### L — owner calls, larger swings
- **L1. Per-run draw.** Each `startRun` draws 4–5 challenges from the
  vehicle-feasible pool (seeded by the existing LCG pattern), others hidden;
  lifetime bests unchanged. Kills the identical-list problem without new
  content. Needs a small persisted run counter — boss decides if a new
  `localStorage` key is acceptable.
- **L2. Turner Lindsey lane + spot challenges.** Clusters at photo #5 (bend),
  #1 (south end) and #7 (north terminus) for free skate, plus proximity
  challenges reusing the Photo Tour stamp pattern (`:1308-1335`, 25 m radius)
  — e.g. "grind the TL bend spot". Timed relevance stays limited by distance;
  this is a free-skate/longboard investment, honestly labelled.
- **L3. Medal tiers replacing the binary target.** 2,500 made / 5,000 /
  10,000 with S2 flat pay — pure tuning on `RUN_TARGET` + labels
  (`:6038-6041`), gives the score curve a top end. Only worth it after S2;
  at x8 bonus pay the top tier is noise.

## Proof bar

This audit ran no browser. Before any slice above is called done:

1. **Counts (headless probe, existing handles `:5351-5360`):** dump
   `__rsw.grindSpots.length` + coords and `__rsw.chalDone()`/`chalRun()`
   after world build — today this is the *only* way to count the downtown
   16 % spots; the count must be pinned by a test so lane claims are numbers,
   not impressions.
2. **Feasibility runs (scripted or manual, one per vehicle):** a 120 s timed
   run each on skate/bike/car logging score at 60 s/120 s and which of the 9
   completed — expected today: skate ~6, bike ~4, car ~2–3, Photo Tour and
   Top Speed never on skate. Any slice claiming "variety" must move these
   numbers, not the menu.
3. **Curve checks:** single x8 kickflip-360 score (today ≈3,208 > target),
   20 s held-manual farm score, and all-9-bonuses sum at flat pay (S2) —
   recorded before/after; bail −25 vs trick pay stated in the same table.
4. **Grind traverse:** passes-to-50 m counted on a 4 m spot (expect ≥15) and
   on an 8 m lane spot (M2), with combo ticks per pass.
5. **Results screen:** screenshot showing the M3 summary line; pause menu
   screenshot showing S1 dimming. Phone-size viewport, no console errors —
   per repo rule, desktop/headless passes are supporting evidence only.

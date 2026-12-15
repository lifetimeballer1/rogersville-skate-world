# SWARM3 20261214 — Grindable extras system (mechanics)

Sources read 2026-12-14 via junction (game HEAD `80d325f`): `web/game.js`
(vehicle cats `:196-232`, `Paint`/`P` `:2449-2480`, `findDowntown`
`:2832-2854`, props `:2996-3007`, `buildWorld` extras `:3338,3478-3505,
3588-3668,3778-3779`, `setVeh` `:3930-3965`, Extras toggle `:4049-4057`,
probes `:2418-2426,5351-5360`, scoring `:5375-5427`, run reset
`:5805-5845`, HUD guidance `:5505-5534`, minimap `:2120-2126`, update
`:6172-6413`, rig placement `:6480-6484`), `index.html:198,202`.
Challenges lane owns scarcity/count; this lane is system mechanics only.
Cloud/light: no browser run, no code changed. **Code governs**; no test in
`tests/` mentions grind (grep: no matches).

## Verdict

**FAIL as a system; the core skate grind works.** One context does function:
a skate-category rider rolling aligned onto a spot locks on, snaps to the
line at `lift`, ticks points, pays an exit lump, and accrues the 50 m
challenge. Around that core the system contradicts itself: Extras-off hides
the mesh but leaves detection, minimap dots, hint arrow, challenge metres
and scoring fully live (ghost grind); the exit lump bypasses the combo
multiplier that the per-frame tick uses and is never logged/toasted; rails
and ledges carry no `kind`, so a handrail whose bar top is 0.75–0.78 m is
ground at the ledge lift 0.47 m (board sunk ~0.3 m below the bar); the
`setVeh` comment says "a board or a bike grinds" but only the `skate`
category ever grinds; spots have no collision (slow/perpendicular/car
approaches pass through the mesh) and no reuse decay or cooldown, so one
4 m spot pays full freight forever. Slices in §S-M-L close the worst of
this without new placement (count is the other lane's remit).

## Glossary (6)

- **Grind spot:** runtime record `{x,y,ang,dx,dy,len,lift}` in `grindSpots`
  (`game.js:2425,3497-3501,3663-3667`); no `kind`, hits, or cooldown field.
- **Extras mesh:** the separate `Paint` buffer (`extrasMesh`, `:2742,
  3778-3779`) holding only ledge/rail props; the Extras toggle flips its
  `visible` (`:4054`) and nothing else on the gameplay side.
- **Lock-on / snap:** entry test at `:6365-6382` then per-frame position,
  heading and `player.lift` forced onto the spot line (`:6402-6405`).
- **Score tick:** continuous `scoreTick(16*dt,'Grind')` (`:6407`) added as
  `points × comboMult()` (`:5379-5386`).
- **Lump:** exit payment `round(10 + timer*20)` added raw to score and to
  the Grind bucket at `:6389-6394` — not multiplied, not via `award()`.
- **Reuse decay:** per-spot diminishing payout/cooldown on repeat hits.
  **Absent:** no field, timer, or decay term exists for spots (§Risks 2, 5).

## Extras inventory (what the player can grind)

Both kinds are 4.0 m, built only in `buildWorld` into the `extras` Paint
buffer (`:3481`, `:3778-3779`). Spots array is cleared on every build
(`grindSpots.length = 0`, `:3339`).

| Kind | Mesh (`:2996-3007`) | Top height | Spot lift | Count source |
|---|---|---|---|---|
| Ledge | concrete box 4×0.8×0.43 + steel coping 0.43–0.46 (`ledgeProp` `:2997-2999`) | 0.46 m | 0.47 (`:3500,3666`) ✓ | both sources below |
| Rail | two 0.07² posts to 0.72 m + bar 0.72–0.78 (`handrailProp` `:3002-3006`) | 0.75 m centre | **0.47** ✗ (same hardcode) | both sources below |

1. **Spawn cluster (downtown anchor).** `findDowntown` (`:2832-2854`)
   picks the widest-road point fronted by most buildings; `town.spawn =
   anchor` (`:3431`). Candidates at along ∈ {−16,−6,6,16} × side ±11.0 m
   from the anchor (`:3485-3493`), each gated only by
   `clearOfBuildings(bGrid,x,y,3.0)` at its centre (`:3494`); cap 3 placed —
   `placed===1` is a rail, the other two ledges (`:3495-3496,3502`). So
   0–3 spots (fewer if every candidate is blocked or `anchor` is null),
   all `len:4.0, lift:0.47` (`:3497-3501`). Axis note: the recorded
   direction is `dx,dy = (cos h, sin h)` (`:3499`) while the road heading
   from `findDowntown` is `(sin h, cos h)` (`:2853`, cf. placement frame
   `:3486-3487`). Mesh and spot agree with each other (both use `ang=h`
   through `lbox`/`at` `:2857-2860`), so grinding works, but spot-to-road
   angle is `sin2h`-dependent — parallel only on exact diagonals; the
   approach bearing the player must match (§Detection) therefore varies
   with the Wheeler St bearing. Verify against the live anchor bearing
   before "fixing" (§Proof).
2. **Storefront scatter.** For each building with a detected street front
   (downtown or retail, area > 70, road within 42 m; `:3600-3605`), one
   seeded roll `rnd() < 0.16` (`:3658`; `rnd` is the LCG at `:2609-2613`,
   so the set is deterministic for a given data/call order, but its size
   is data-dependent and nowhere enumerated). Position is facade midpoint
   + outward normal × 2.6 m (`:3659`), `ang = atan2(street.uy, street.ux)`
   (parallel to frontage, `:3660`), then a second 50/50 roll picks
   rail vs ledge (`:3661-3662`), same `len:4.0, lift:0.47` record
   (`:3663-3667`). **No `clearOfBuildings` check here** — a spot can sit
   on a bench (benches go at normal×2.3, 34% roll, `:3654-3656`), a
   doorway, or the sidewalk edge. This corrects the level lane's older
   "3 props is the whole town" (`docs/coverage/SWARM_20261214_level.md:91-94`):
   the guaranteed spawn cluster is 3; the town total is 3 + this scatter,
   readable at runtime only via `__rsw.grindSpots.length` (`:5351`).

No spot record stores which kind built it, its source cluster, approach
side, or any hit history — the root of Risks 2–3.

## Detection + scoring audit

Entry (`:6364-6383`) — only when **all** hold: `player.type==='skate'`,
not already grinding, `trick.air<=0.0001` (grounded), `player.v > 2.0`
(`:6365`). Then a linear scan of every spot (`:6366`): project player onto
the spot axis; reject if `|across| > 0.9` m (`:6371`), if
`|along| > len/2 − 0.3` (centre 1.7 m of a 4 m spot, `:6372`), or if
`|alongV| < 1.4` where `alongV = v·(heading·spotDir)` (`:6373-6374`) —
i.e. heading must be mostly **aligned** with the spot; a perpendicular
(boardslide-style) approach never locks. First matching spot wins
(`break`, `:6381`), regardless of which is nearest. On lock: `timer=0`,
direction sign frozen, `manual` cancelled, `state.spots.add(i)`, toast
"Grind!", entry scrape sound (`:6375-6380`). There is **no height/ground
check** — the test is purely 2D in map metres; a spot on a slope is
draped per-vertex by `Paint.tri` (`:2452-2456`) and the rider height
follows `groundHeight` at the snapped point (`:6480-6483`).

Hold (`:6384-6410`): each frame `along += sign·v·dt` (steering cannot
leave the line — heading is overwritten at `:6404`), `player.lift =
spot.lift` (`:6405`), challenge distance accrues `|v|·dt` (`:6406`,
feeds `{id:'grind', 50 m, bonus 300}` at `:1260`), `scoreTick(16·dt)`
pays 16 pts/s × combo multiplier (`:6407` → `:5380`), combo timer floored
at 1.2 s (`:6408`) with +1 combo roughly every 1.2 s via a
`timer % 1.2 < dt` test (`:6409`, frame-rate-sensitive). Gas still
accelerates (applied earlier at `:6203`) and brake still decelerates
(`:6204-6206`), so the player can pump or brake out. Ollie is blocked
while grinding (`:6290,6293`): there is **no jump-off and no
airborne drop-in** — you must roll on at ground level (an ollie over a
spot locks only after landing, if still in the window and aligned).
Survival drains stamina 3/s (`:6172-6173`) but stamina never gates entry.

Exit (`:6388-6400`): when `|along| > len/2 − 0.25` (1.75 m) or `v < 1.4`,
pay lump `round(10 + 20·timer)` **raw** into score and the Grind bucket
(`:6389-6394`), then if `timer > 0.6` add +1 combo and set timer 3.0 s
(`:6395-6398`) — the combo the grind earned arrives *after* the lump it
should have multiplied. The lump does not go through `award()`
(`:5388-5397`), so no `comboMult`, no trick-log entry, no "+N" toast;
the bucket (`:6392-6393`) mixes multiplied tick points with raw lump
points under one label. Exit frame pays the lump but **not** that frame's
tick or challenge metres (the `else` branch, `:6401-6410`, is skipped).
Bail (`:5405-5416`), run reset (`:5817`), finish (`:6022`), quit
(`:6001`) all clear `grind` and `lift` with no lump — collision bail is
explicitly suppressed while grinding (`:6345,6359`), so a grind can only
be lost voluntarily (slow down / run out) or by bail-from-elsewhere,
vehicle switch (Risk 4), or mode change.

Per-vehicle eligibility (category via `VEH_CAT`/`rigCat`, `:228-232`;
gate `:6365`):

| vehType(s) | Category | Grinds? | Notes |
|---|---|---|---|
| skate, longboard | `skate` | **Yes** | identical path; longboard maps at `:230` |
| bike, ebike | `bike` | **No** | ollie + wheelie only (`canOllie :6289`, manual `:6192-6193`); contradicts `setVeh` comment "Only a board or a bike grinds and hops" (`:3938`) |
| sedan, police, taxi, atv | `car` | No | no ollie/manual/grind |
| farm / pickup | `pickup` | No | — |
| trail / suv | `suv` | No | — |

HUD agrees with code for the arrow: nearest-ledge guidance renders only
for `skate` (`:5518-5523`). The minimap does not: cyan dots draw for
**every** spot regardless of vehicle or Extras state (`:2120-2126`).

Extras-off behaviour: the toggle (`:4051-4056`, button `index.html:198`,
copy `:202`) flips only `extrasMesh.visible` and its own `.on` class.
Nothing in entry (`:6366`), hold, minimap (`:2121`), guidance (`:5519`),
challenge (`:6406`) or scoring checks visibility. Toggling off in pause
mid-grind keeps the live `grind` object and `lift` — on resume the rider
continues locked to an invisible line. There is no persistence: no
localStorage read/write for extras exists, and a rebuild resets
`grindSpots` (`:3339`) with the mesh visible by default. The advertised
"see the world exactly as the data describes it" (`:4049-4050`) is
therefore visual-only; the gameplay extras remain fully active.

Spot reuse: spots are immutable records; the only history is
`state.spots`, a per-run `Set` of indices added at lock (`:6378`, reset
`:5809`), shown as "Skate spots hit" at run end (`:6044`). It is a
display counter, never read by scoring. No cooldown, decay, per-spot
cap, or cross-run memory exists (grep for decay/cooldown/lastHit in
`game.js` finds only unrelated systems). The same spot pays the same
tick+lump on every pass, indefinitely, within and across runs.

## Top 5 risks

1. **Extras-off is a ghost state (functional lie + exploit).** Hiding the
   mesh leaves a fully grindable, scoreable, challenge-crediting
   invisible obstacle set (`:4054` vs `:6366,6406-6407,2121,5519`).
   A player who turns Extras off to see the "real" town can still farm
   the 50 m grind challenge and score on rails they cannot see; a player
   mid-grind toggling off grinds thin air. Either the toggle must gate
   the system or the copy must stop claiming it hides gameplay.
2. **Scoring integrity: raw lump + infinite reuse = farmable, mislabelled.**
   Tick pays `16·dt × comboMult` continuously (`:6407,5380`) and exit adds
   an unmultiplied lump (`:6389`) whose combo bonus is granted afterwards
   (`:6395-6397`); bucket pts mix the two bases and the lump never reaches
   the trick log/toast. Combined with no decay, a near-end micro-entry
   (`|along| ≤ 1.7` in, exit at 1.75, `:6372,6388`) pays ~10 raw pts for a
   ~0.01 s touch at speed, and a full slow pass pays the same forever.
   Payout scales with `timer` (time on spot) rather than distance, so
   slow drags on one 4 m ledge out-earn fast clean grinds.
3. **Rails are ground at ledge height; kind is not recorded.** Both push
   sites hardcode `lift:0.47` (`:3500,3666`) with no `kind` field, while
   the rail bar sits at 0.72–0.78 m (`:3002-3006`): the board rides
   ~0.28 m *below* the bar top, intersecting the posts. Entry tolerance
   `|across| ≤ 0.9` (`:6371`) is also kind-blind — wider than the ledge
   (0.8 m) and 15× the rail bar width (0.06 m) — so lock-on teleports up
   to 0.9 m sideways in one frame (`:6402-6403`). Trick label is always
   "Grind" (`:6376,6407`): 50-50 vs boardslide vs ledge grind are
   indistinguishable to scoring, pose and audio.
4. **Vehicle truth is split three ways.** Code: skate-category only
   (`:6365`). Comment: "board or bike" (`:3938`). Minimap: dots for all
   vehicles (`:2121`). Guidance arrow: skate only (`:5518`). Bike/ebike
   players see dots suggesting grinds that can never trigger, and the
   50 m grind challenge (`:1260`) is silently skate-only. Switch
   semantics compound it: `setVeh` clears grind only when leaving
   `skate` (`:3939`), so skate↔longboard preserves a live grind while
   skate→bike discards it *without* the exit lump (tick already paid,
   lump lost, `lift` zeroed at `:3944`).
5. **Spots are triggers, not obstacles.** Extras have no colliders (they
   are not in `buildingBB`/push-out paths; collisions run before the
   snap at `:6320-6362` and bail is suppressed while grinding): a slow,
   perpendicular, or airborne approach passes *through* the mesh, and
   car-category vehicles drive through ledges/rails invisibly colliding
   with nothing. Combined with instant lock-on (no ollie drop-in, no
   steer-off, `:6290,6404`), the ledge behaves as a scoring railgun
   segment rather than a physical ledge — approach craft (speed,
   alignment, landing) matters only for the two scalar gates at
   `:6365-6374`.

## S / M / L slices

- **S1 — Make Extras-off mean off (½–1 day).** Gate entry, minimap dots
  and guidance on `extrasMesh.visible` (or an `extrasOn` flag set by the
  toggle); if toggled off mid-grind, end the grind explicitly (pay or
  void the lump — one rule, stated in code + HUD copy). Persist the
  choice with the other pause preferences. Fixes Risk 1 outright.
- **S2 — Record kind + per-kind lift (hours).** Add `kind:'ledge'|'rail'`
  at both push sites (`:3497,3663`) with `lift` 0.47 / 0.75; use kind for
  entry tolerance. Fixes the sunken-rail visual and unblocks distinct
  scoring/labels. (Spawn-cluster axis at `:3499` vs `:2853`: verify live
  bearing first — one-line change to `ang`/`dx,dy` if skewed.)
- **S3 — One scoring rule for grinds (½ day).** Route the exit lump
  through the same multiplier path as the tick (or drop the lump and pay
  a pure per-metre rate), apply the earned combo before paying, and log
  one Grind entry with total pts. Correct the `:3938` comment and gate
  minimap dots to `skate` (two one-liners). Fixes Risks 2 (accounting
  half) and 4.
- **S4 — Reuse floor (½ day).** Track per-spot hits in-run (extend
  `state.spots` from Set to Map): full payout first pass, diminishing
  (e.g. ×0.5ⁿ) or a short re-lock cooldown after exit. Kills micro-pass
  farming; decay *rate* is a design number for the boss, not invented here.
- **M1 — Physical spots (2–4 days).** Colliders for ledges when not
  grinding (push-out/bail like buildings), kind-scaled entry windows,
  airborne drop-in (lock if descending onto the line), steer/jump-off
  exit. Turns Risk 5's trigger into an obstacle.
- **M2 — Single spot registry (1–2 days).** Replace the two ad-hoc push
  sites with one builder emitting `{kind,len,lift,approach,cluster}` so
  inventory, spawn cluster and shopfront scatter share validation
  (clearance at endpoints, not just centre). Placement *count* stays the
  challenges/level lane's call.
- **L1 — Grind vocabulary (multi-day, only if S–M prove out).** Entry-angle
  trick types (50-50/boardslide/nose), bike peg grinds if the `:3938`
  comment was intent rather than error, persistent per-spot mastery/
  depletion across runs, grind lines chaining spots at POIs.
  Depends on M1/M2; do not build before S1–S4 land.

## Proof bar (scripted grind runs per vehicle)

No browser was run for this audit (cloud/light). Acceptance for any fix
above is a scripted harness driving the existing probes —
`__rsw.player/input/state/grindSpots` (`:2418-2421,5351`), live
`__rsw.grind` getter (`:5353`), `__rsw.chalRun()` (`:5354`) — teleporting
the rider to `spot − dir·3 m` at set heading/`v`, stepping frames, and
asserting per case (12 vehTypes × cases; run in timed mode, then repeat
the ledge case in survival to check the stamina drain at `:6173`):

1. **Eligibility matrix.** Aligned pass at v=5 over spot 0: `grind`
   non-null mid-pass **only** for skate + longboard; bike/ebike/cars/
   pickup/suv show `grind===null` throughout, zero `chalRun.grind`.
   (Today: passes by construction at `:6365`; the test pins it.)
2. **Full ledge pass, both directions, v=3 and v=7.** Assert lock,
   `state.spots.size===1`, score delta decomposes exactly into
   tick+lump under the *new* single rule (S3), combo increments once,
   `chalRun.grind ≈ 3.4 m` (1.7→1.75 window each end; exit frame
   excluded per `:6406` placement), one Grind bucket/log entry in sync.
3. **Rail pass visual.** Screenshot + `player.lift` probe mid-rail:
   board at bar top (0.75) after S2, not 0.47; ledge pass still 0.47.
4. **Extras-off.** Click `[data-extra]`, repeat case 2: no lock, no
   score/challenge change, no minimap dots, no guidance arrow; toggle
   off *mid-grind* → grind cleared, `lift===0` within one frame.
   Toggle back on → case 2 behaviour restored.
5. **Reuse.** Same spot ×3 back-to-back passes and one micro-pass
   (enter at `along`=1.6 moving out): payouts recorded; after S4,
   pass 2 < pass 1 and micro-pass lump ≈ 0 (or cooldown-blocked).
6. **Vehicle switch mid-grind.** Skate→bike: grind ends, lump rule per
   S3 stated in one place (paid or voided, never phantom-paid later).
   Skate→longboard: behaviour explicitly asserted either way.
7. **Negative approaches.** Perpendicular (`alongV<1.4`), slow (v=1.5),
   and airborne flyover at the same spot: no lock while airborne/slow;
   land-and-roll aligned entry (if M1 adopts drop-in) locks only after
   touchdown inside the window.

Cases 1–2 are expected to pass on HEAD today (they pin current-correct
behaviour); 3–6 fail today by the defects in §Risks 1–4 and are the
acceptance gate for S1–S4. Case 7 pins Risk 5 until M1.

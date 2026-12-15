# SWARM3 near-miss / close-call feedback audit (2026-12-14)

Scope: `web/game.js` only, HEAD a2ffe75 (brief said 85415a4; `web/game.js`
is byte-identical between them — `git diff 85415a4 HEAD -- web/game.js`
empty). No code edited. All line refs are `web/game.js`. Bail/crash
handling itself is covered by SWARM3_20261214_bail.md; this doc covers
the almost-crashes: detection, rewards, toasts, sound, risk signalling.

## Verdict

**PARTIAL detection, FAIL feedback.** Exactly one near-miss detector
exists: a traffic-car side/front band check in `updateTraffic`
(game.js:1884–1897) that silently increments the `dodge` challenge
(game.js:1263, 1895). It pays out nothing, toasts nothing, and plays no
sound per event — the player only finds out on completing 5 dodges
(400 pts via `award()`), with progress visible solely in the pause
menu. The detector counts on *entering* the band, not on completing
the pass, so it can bank credit for a head-on approach that ends in a
bail the next frames, and can be re-farmed by pacing one car. Its
`player.v > 6` gate (1888) is above a skateboard's flat-ground
terminal velocity (≈3.2/0.55 ≈ 5.8 m/s, constants at 197–198), so the
primary "dodge traffic on a board" fantasy mostly cannot trigger it.
Pedestrians and buildings have no near-miss detection at all, despite
`pushOut` already computing the exact edge distance a building graze
would need (3816–3817) and discarding it.

## Glossary (≤6)

- **Near miss / dodge credit** — the single existing event: player
  within 1.5 m of a traffic car's body box at `v > 6`, counted by
  `chalAdd('dodge', 1)` (game.js:1893–1895).
- **edgeD** — Euclidean distance from the player point to the car OBB
  surface (excess beyond half-length and half-width 1.35 m, both
  clamped ≥ 0), game.js:1889–1891. Player body size is not included.
- **nearCd** — per-car 4 s cooldown (`car.nearCd`, game.js:1887,
  1894); dt-driven, so pause-safe.
- **Graze** — *(absent)* a tighter band (edgeD ≈ <0.35 m) or building
  clearance (0 < bd−r < ~0.5 m) signalling brushes that almost scrape.
  No code, term, or tier exists today.
- **chalAdd/chalSet** — challenge counter API (game.js:1347–1367);
  monotonic per run, completion pays once through `award()` (1356).
- **Close call** — *(proposed umbrella)* any survived pass inside a
  risk band — car, pedestrian, building, parked car — with its own
  feedback. Today only the car case exists, under "near miss".

## Current near-miss detection inventory

### 1. Traffic cars — the only detector (game.js:1786–1899)

`updateTraffic(dt)` loops all 12 ambient cars (1626, 1752–1768;
survival excluded at 6471–6477). Per car, in order:

| Stage | Lines | Behaviour |
|---|---|---|
| Car brakes for player | 1793–1824 | Player-as-obstacle: if player ahead in a lateral corridor, car follows a braking profile (2.0 m gap skate/bike, 1.2 m vehicles). Risk signal exists only as the car slowing — no horn, lights, or HUD cue. |
| Hit test (bail lane) | 1870–1882 | OBB `hl = halfLen+0.35`, `hw = 1.35`; push-out, `bail()` if `sp > 3`. |
| **Near miss** | **1884–1897** | If `player.v > 6` and `car.nearCd ≤ 0`: `edgeD` to the *unexpanded* box (`halfLen`, 1.35); counts when `!inside && 0.05 < edgeD < 1.5`, sets `nearCd = 4`, `chalAdd('dodge', 1)`. |

Feedback attached to that event: **none directly**. The only payout is
challenge completion — `chalSet` (1347–1366) calls
`award(400, 'Challenge ✓ Traffic Dodge ×5')` (1356), which toasts,
plays `sound('point')` (5396), adds combo+1 and 400×mult (5388–5395),
and queues a Victory emote (1360–1363). Progress shows only in the
pause-menu Challenges section (`chal-dodge` row, 1337–1345, built
1378–1405); per-run reset at 1368–1374 via `startRun` (5820–5821).

Adjacent (not event feedback):

- **Traffic whoosh loop** — `rollSound` (5702–5717): nearest car
  within 25 m by *centre* distance drives a looped bandpass-noise
  gain. Continuous proximity audio; fires for safe passes too, is not
  synced to the detection band, and ignores edgeD.
- **Minimap dots** — traffic cars drawn as 2.5 px orange dots
  (2127–2133): positional awareness, no risk state.

Detection flaws visible in the code as written:

- **Entry-triggered, not pass-completed.** Credit lands the first
  frame edgeD < 1.5 (1893–1895) — including a head-on approach to the
  front face/corner (`hypot(ex, ey)`, 1891) that bails one frame
  later. Nothing cancels armed credit on `bail()`.
- **Parallel-pacing farm.** Riding alongside a car inside the band:
  after the 4 s `nearCd` expires (1894) the same still-beside-you car
  counts again — cooldown expiry is not gated on having exited.
- **No relative-motion requirement.** Car speed is never read (a
  stopped, braking car counts); player heading vs car heading is not
  checked, so overtaking parked-speed traffic and threading oncoming
  traffic pay identically.
- **Player size ignored.** edgeD is point-to-car-box (1889–1890) while
  the hit box (1873) and the player's own VEH dims (197–222, e.g.
  sedan half-width 0.92 m vs skate 0.13 m) differ per vehicle — the
  effective "gap to body" of a credited pass varies by rig.
- **No height/air check.** `along`/`plat` are purely 2D (1871–1872);
  an airborne player over a car roof is tested exactly like a rolling
  one (the hit test has the same property — bail lane's concern, but
  shared).
- **Skate lockout.** Gate `v > 6` (1888) vs skate terminal ≈5.8 m/s on
  flat ground (accel/drag, 197; bail doc table): only downhill/air
  assists qualify. Bike terminal ≈7.4 m/s (199) barely qualifies;
  cars qualify trivially.

### 2. Pedestrians — no detection (game.js:1901–2050)

8 walkers (`PED_N`, 1905) on sidewalk-offset paths. `updatePedestrians`
(2032–2050) only freezes a ped (movement *and* gait) while the player
is within 2.5 m of its centre (2037). There is no player–ped collision
(player passes through), no near-miss band, no startle/flinch event,
and no reuse of the 2.5 m proximity read for feedback. The freeze is
the closest thing to a reaction, and it reads as the ped simply
stopping.

### 3. Buildings / extra colliders — distance computed, discarded (game.js:3788–3871, 6332–6362)

`pushOut(x, y, r)` (3801–3830) already finds the minimum distance `bd`
from the sample point to every nearby building polygon edge
(3810–3817) and tests `inside || bd < r` (3819) — a graze band
(`r ≤ bd < r + 0.5`) is one comparisons away, but only the boolean
`hit` leaves the function. Call sites sample up to 3 points along the
player vehicle (`offs`, 6334; `r = max(0.3, V.w/2)`, 6333) and
collapse to `hitAny` → bail at `v > 4.2` (6344–6347). Same shape for
`pushOutExtra` (3835–3871, called 6350–6362; entrance barricades/
burned car only — `extraColliders.push` sole site 6898). No clearance
value survives to any feedback path.

### 4. Parked cars — visual only (game.js:1588–1617)

`placeCars` clones parked-car GLBs and paints asphalt pads
(1610–1614, visual `Paint` only). No collider registration: the
player can ride through a parked car with no hit, bail, or graze —
so passing one closely (arguably the most natural near-miss in town)
is indistinguishable from passing empty air.

### 5. Feedback channels available (all unused by near-miss)

- `toast(text, s)` (5369–5373): single HUD line, overwrites
  `state.messageTimer` — no queue; last writer wins (the photo-spot
  code explicitly arbitrates award-vs-stamp priority at 1328–1332,
  the precedent any near-miss toast must follow).
- `award(points, label)` (5388–5396): score×mult + combo+1 + toast +
  `sound('point')`. The risk-reward plumbing already exists.
- `sound(kind)` (5726–5793): note map at 5761–5773 has `point`,
  `grind`, `bail`, build kinds — **no `nearmiss`/`whoosh` one-shot**;
  `noiseBurst` (5636–5647) is the ready primitive for a pass-by swish.
- Camera: `camDipT` dip is landing-only (5446 setting, 6651–6656
  consuming); speed-FOV lerp (6658–6664) keys off `v` alone. Nothing
  reacts to proximity.

## Top 5 gaps

1. **Silent counter — no per-event feedback.** A dodge produces no
   toast, sound, HUD tick, or camera beat (1895 is the whole event);
   the only signal is the 5th dodge's challenge award, whose toast
   names the challenge, not the pass just survived. Players cannot
   learn the 1.5 m / `v>6` rules, so the risk-reward loop is invisible
   until the pause menu is opened. Worst on phone, where the pause
   menu is the last thing a thumb reaches mid-run.
2. **Counts entry, not survival — farmable and bail-then-banked.**
   Credit fires on band entry (1893–1895) with no requirement to exit
   the far side, clear the car, or stay out of the hit box afterwards;
   head-on approaches bank credit then bail, and side-by-side pacing
   re-earns every 4 s after `nearCd` expiry without ever leaving the
   band. The challenge measures *entering* danger near cars, not
   threading them.
3. **Speed gate excludes the skateboard.** `v > 6` (1888) sits above
   skate's flat terminal ≈5.8 m/s (197) and near bike's ≈7.4 (199):
   the flagship "skate past traffic" fantasy earns ~nothing on flat
   ground, while cars (terminal 25–32 m/s) farm it at 1/4 speed. An
   absolute gate where a per-vehicle fraction was needed.
4. **Cars only — peds, buildings, parked cars untested by design.**
   Pedestrians freeze at 2.5 m (2037) but never register a pass;
   buildings compute edge distance then throw it away (3816–3819);
   parked cars have no collider at all (1588–1617). Three of the four
   classic close-call sources produce zero detection, so the one car
   counter carries a fantasy the rest of the town doesn't support.
5. **Binary reward, no risk gradient.** edgeD 1.49 m at 6.1 m/s
   overtaking a braking car pays the same 1 credit as 0.06 m at
   22 m/s threading oncoming traffic (1888–1895); no graze tier, no
   closing-speed or oncoming weighting, and the flat 400×mult
   completion (1263) is the only payout. Nothing distinguishes a
   brush from a near-touch, so there's no reason to push closer.

## Slices (reuse the dodge challenge hooks)

**S (small, inside existing functions):**

- S1. **Per-event feedback on the existing detection.** In the
  1893–1895 block, alongside `chalAdd('dodge', 1)`: throttle-toast
  `Near miss! Dodge n/5` (read `chalRun.dodge`; arbitrate against the
  completion award toast per the 1328–1332 precedent — if this dodge
  completes the challenge, `award()`'s toast wins and S1 stays
  silent) and add a `nearmiss` kind to `sound()` (5761 map +
  `noiseBurst` bandpass sweep, higher centre for closer edgeD).
  Zero new state beyond a 1 s global toast throttle.
- S2. **Per-vehicle speed gate.** Replace `player.v > 6` (1888) with
  `player.v > Math.max(3, 0.62 * (VEH[player.vehType||player.type]||VEH.skate).maxV)`
  (VEH lookup pattern already at 1811): skate ≈ 5.0, bike ≈ 6.8,
  cars ≈ 12–13.6 — hmm, that raises the car gate; tune fraction per
  category (skate/bike 0.55, car 0.35) so cars keep today's feel.
  One line, un-locks gap 3 for boards.
- S3. **Arm-on-enter, pay-on-exit.** Replace immediate `chalAdd` with
  `car.nearArmed = true` on band entry; pay + set `nearCd = 4` only
  when the player exits the band having crossed the car's transverse
  axis (sign change of `along`, 1871) without entering the hit box.
  Cancel on hit/bail (the 1874 block) and on `nearCd` expiry while
  still armed. Kills gap 2's bank-then-bail and pacing farm with
  state stored on the existing car object.

**M (medium):**

- M1. **Graze tier + scaled reward.** Split the band: edgeD < 0.35 m
  at speed = "Edge graze!" → `award(25, …)` (combo/toast/sound free)
  plus dodge credit; 0.35–1.5 m = credit only (S1 feedback). Weight
  oncoming (`player dir · car dir < 0`, both already tracked: 1809,
  1805) over same-direction overtakes in the toast wording at
  minimum. Reuses `award()`/`chalAdd()` untouched.
- M2. **Pedestrian close-call.** In `updatePedestrians` (2032–2050),
  track per-ped min centre distance while player `v > 4`; when the
  player exits 2.5 m (2037 radius) with minD in [0.7, 1.5], fire S1's
  toast/sound (no challenge credit v1, no points — avoids sidewalk
  farming). Ped objects already carry per-frame state fields.
- M3. **Building graze.** Extend `pushOut` to also return
  `minClear = bd − r` over candidate buildings (3819 loop; bbox cull
  at 3806 keeps cost flat), aggregate the min over the 3 samples at
  6337, and when `0 < minClear < 0.5 && player.v > 6 && !hitAny`
  fire a throttled scrape toast/sound (reuse `grind` noise kind,
  5750). No points v1; cancel if bail follows within the window.

**L (large):**

- L1. **Unified proximity director.** One per-frame pass computing
  closest-obstacle risk across traffic OBBs (1889 edgeD), peds (2044
  pd), buildings (M3 clearance), and parked cars — the last requiring
  collider registration in `placeCars` (1610 area, cf.
  `extraColliders` 6898), which is a gameplay change (riding through
  parked cars stops working) and must be coordinated with the bail
  lane. Director outputs tiers (close/graze/threading) driving a
  directional HUD edge flash, a one-shot whoosh synced to tier, a
  micro FOV punch added into the 6658–6664 lerp, and `chalAdd` fed by
  the same armed-on-enter/pay-on-exit state machine as S3. Touches
  `updateTraffic`, `updatePedestrians`, `pushOut` call sites, HUD,
  and `sound()` — needs the proof bar below as regression.

## Proof bar (scripted pass scenarios)

Headless via existing `window.__rsw` probes: `trafficCars` and
`trafficGraph` (1775, 5351), `chalRun()`/`chalDone()` (5354–5356),
`state` (5351). Driver places a traffic car via its graph edge
(`edge`/`dir`/`s`/`speed` fields, recomputed each frame at 1844–1850 —
set `cruise`/`speed` high so braking at 1815 doesn't distort the pass)
and the player at a chosen lane offset/speed, then steps frames.
Each scenario asserts counters/events, not screenshots:

1. **Clean oncoming pass (car player):** lane offset edgeD ≈ 0.8 m,
   `v = 12`, opposite directions. Assert exactly 1 dodge credit,
   granted only after the player clears the car (S3), 1 nearmiss
   toast, 1 `nearmiss` sound invocation; no second credit while
   lingering in-band (cooldown + exit requirement).
2. **Too far / too slow:** edgeD ≈ 2.0 m pass → 0 credits, 0 events.
   Same 0.8 m pass at `v = 5` in a car → 0 (gate); on a skateboard at
   `v = 5` → 1 post-S2, 0 pre-fix (pins gap 3).
3. **Head-on bank-then-bail:** approach front corner inside 1.5 m,
   then steer into the hit box → `bail()` fires (1882), dodge credit
   0 post-S3 (1 today — pin the current bug), armed state cleared.
4. **Parallel pacing farm:** ride abreast inside the band for 8 s at
   matched speed. Assert exactly 1 credit total (exit required to
   re-arm); today it yields 2 (t=0 and t=4 s).
5. **Graze tier (post-M1):** edgeD ≈ 0.15 m pass at `v = 15` → graze
   award 25×mult once, toast mentions graze, dodge +1; repeat pass on
   the same car within 4 s → nothing.
6. **Pedestrian pass (post-M2):** cross a ped's path at `v = 6`,
   min centre distance ≈ 1.0 m → ped froze inside 2.5 m (2037),
   exactly 1 close-call event on exit, 0 while lingering inside
   2.5 m; slow walk-by at boots-on-ground `v < 4` → 0 events.
7. **Building skim (post-M3):** trajectory parallel to a wall face at
   clearance ≈ 0.2 m, `v = 8` → 1 graze event, no bail; at ≈1 m → 0;
   into the wall → bail, graze cancelled/no double event.
8. **Completion integrity:** 5 legit passes (scenario 1 shape,
   distinct cars or cooldown-respecting re-passes) → `dodge = 5`,
   exactly one 400-pt award toast (1354–1356 guard), combo +1 from
   the award only, S1's per-event toast suppressed on the completing
   pass. Pause mid-band for 3 s wall-time → no credit drift
   (dt-driven `nearCd`, 1887); `startRun` resets armed/cooldown state
   (5821).
9. **Silent-audio safety:** with `audio = null` (never tapped Play,
   5732), scenario 1 still credits and toasts; no throw from
   `sound('nearmiss')`.

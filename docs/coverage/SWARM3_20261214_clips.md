# SWARM3 2026-12-14 — Rider clip + pose quality audit (state × vehicle)

Scope: read-only, junction `midnight-manor/rogersville-world/`, game HEAD
`93fc92e` (verified `git rev-parse --short HEAD`). No browser/render/code edits.
Clip inventory from the builder (`tools/build_player_variants.py:881-886`) plus
the briefed emote-lane GLB parse (Wave 2.0 s / Point 1.0 s / Victory 1.5 s,
identical across all 5 rider GLBs; `SWARM3_20261214_emotes.md:33-35`) — GLBs
were **not** re-parsed here. All `game.js` refs are current at `93fc92e`.

## Verdict: NEEDS WORK — skate covered, bike/cars pose-starved, fallback is a cliff

One selector, three very different realities (`tickPlayerAnimations`,
`web/game.js:1437-1498`):

- **Skate (skateboard+longboard): PASS-ish.** Six clips selected by state —
  `Idle`/`IdleLook`/`SkatePush`/`SkateGlide`/`SkateOllie`/`Bail`
  (`:1459-1485`). But manual, grind, charge, spin/flip/shove and landing
  never change the clip (see gaps).
- **Bike (bicycle+e-bike): FAIL.** Exactly one clip for every state:
  `BikePedal` at `:1487-1493` — pedalling through air, wheelie, coast and
  bail; frozen mid-stroke at a standstill (`timeScale→0`, `:1491-1492`).
  **There is no bike air pose.**
- **Cars (sedan/police/taxi/ATV, pickup/farm, SUV/trail): FAIL.** Exactly
  one clip, `CarDrive`, for all 8 types and all states including stopped,
  reversing and bailing (`:1494-1496`). Standing on-foot emote clips play
  at the seat offset (`:1415-1416` owns the absurdity, unlabelled).
- **Procedural fallback: VISIBLE CLIFF, silent.** Tube riders only for
  skate/bike with frozen limbs (`RIDER_POSES :579-600`, built `:790-808`);
  **car-category procedural rigs have no rider at all** (`:822-846`); and a
  third tier — vehicle GLB loaded, rider GLB failed — is a detailed vehicle
  with an invisible driver (`:1096-1106`). All loads fail silently
  (`catch(() => {}) :1121-1146`), so the player cannot tell degraded from
  intended. `tickPlayerAnimations` early-returns without a mixer (`:1439`),
  so fallback poses never animate limbs at all.

Reuse-first fix path exists: every rider GLB already carries all 12 clips
including unused-on-bike/car `Bail` and `Idle`, and `action.time` seeks can
freeze existing frames as new poses — S-slice below needs zero new assets.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Clip / action / mixer | A named GLB animation; `rig.actions[name]` on the rider's `AnimationMixer`, all forced `LoopRepeat, Infinity` at build (`web/game.js:978-984`). `currentAnim` names the live one (probe-readable). |
| Category (`rigCat`) vs vehType | `player.type` is the category (`skate|bike|car|pickup|suv`, `VEH_CAT :229-233`); `player.vehType` is the selected file type (12 types, `PLAYER_VEH_FILES :863-876`). Clip logic keys off category only. |
| Fallback tier | (1) full GLB rider+vehicle; (2) procedural vehicle, tube/no rider; (3) GLB vehicle, `rider=null`/no mixer (`:1096-1106`). Tiers 2–3 get no clip selection and no emotes (`:1420`). |
| Clip seek / freeze (proposed reuse) | Setting `action.time` to a specific frame and `timeScale 0`/`paused` to hold that pose. Not used today anywhere; the S-slice mechanism. |
| Transform pose | Whole-rider/deck/crank lerps in `update()` (`:6499-6542`) — crouch squash, leans, crank spin. This is the *only* "animation" on procedural rigs and the only pose change for manual/wheelie/grind on GLB rigs. |
| Hip offset | Per-type rider-root offset solving clip hips onto saddle/seat/deck (`GLB_RIDER_OFFSET :888-906`, derived from `BikePedal`/`CarDrive` hips `:881-887`). One offset per type, **not** per clip — the constraint on reusing other clips. |

## Clip inventory (builder truth, `tools/build_player_variants.py:881-886`)

12 clips in every rider GLB A–E: `SkatePush` (`:510`), `SkateGlide` (`:487`),
`SkateOllie` (`:552`, 24f: glide→crouch→pop→tuck→land→glide, `:553,580`),
`BikePedal` (`:631`, legs IK-solved onto the pedal circle `:632-636`),
`CarDrive` (`:664`, seated, ±3° wheel-hand drift `:667`, head glances `:666`),
`Idle` (`:469`), `Bail` (`:404`, 36f non-loop intent: slip→windmill→seated
slump `:405-409`), `IdleLook` (`:449`), `Walk` (`:742`), `EmoteWave`
(`:780`), `Victory` (`:805`), `Point` (`:858`).

Selected by game code: all except `Walk` (pedestrians B/C only,
`web/game.js:1992-2003`). **Never selected despite existing:** `Idle` and
`IdleLook` on bike/car, `Bail` on bike/car, `Walk` on player. Note the
builder's loop/non-loop intent is overridden: every action is
`LoopRepeat, Infinity` (`:982`), so `Bail`/`Victory` loop if held.

## State × vehicle clip matrix (GLB rigs; `tickPlayerAnimations :1437-1498`)

| State | skateboard, longboard | bicycle, e-bike | sedan, police, taxi, ATV | pickup, farm | SUV, trail | Code |
|---|---|---|---|---|---|---|
| Stopped, no gas ≥3 s | `IdleLook` (head turns) | `BikePedal` frozen mid-stroke (timeScale 0) | `CarDrive` loop (breathing/head glance while parked) | = car | = car | `:1481-1496` |
| Stopped brief / held brake | `Idle` | `BikePedal` frozen (effV 0) | `CarDrive` | = car | = car | `:1484,1491-92,1495` |
| Push off / accel from low speed | `SkatePush` (gas & v<3) | `BikePedal` (timeScale ∝ effV `:1491-92`) | `CarDrive` | = car | = car | `:1485,1488-1493` |
| Cruise / roll / carve | `SkateGlide` | `BikePedal` (incl. coasting, no gas) | `CarDrive` (steer/brake/reverse: same loop) | = car | = car | `:1485,1488,1495` |
| Charge ollie (hold) | *no clip change* — Glide/Push continues; crouch is `rider.scale.y` squash only | `BikePedal` continues | n/a (`canOllie :6299`) | n/a | n/a | `:6300-6303`, transform `:6520-6521` |
| Air: takeoff → mid | `SkateOllie` once, time-scaled to airtime (0.4–1.1 s); falls through to `SkateGlide` if timer expires mid-air | `BikePedal` — **pedals through the air**, cranks keep turning | `CarDrive` (drops only; no ollie) | = car | = car | `:1469-1485`, `:1487-1493`, crank `:6530` |
| Air tricks (spin/flip/shove) | Same generic `SkateOllie`→Glide; board rolls/yaws under planted feet (rider is deck child, board is not `:1104,6514-6517`) | No flip/shove; spin = whole-rig yaw, pose unchanged | n/a | n/a | n/a | `:1470-1473,6511-6517` |
| Landing instant | *No land clip* — Ollie clip ends on its glide frame (`builder :578`); crouch-scale relaxes | `BikePedal` resumes | `CarDrive` | = car | = car | `:1476-1485` |
| Manual / wheelie | `SkateGlide` + deck pitch 25°+balance, rider `rotation.z` 0.18 | `BikePedal` + whole-bike pitch 20°+balance, rider `rotation.z` 0.15 | n/a | n/a | n/a | `:1483-1488`, transforms `:6505-6508,6524,6535-6542` |
| Grind | `SkateGlide`, unchanged (skate-cat only) | n/a (gate `:6375`) | n/a | n/a | n/a | `:1485`, gate `:6375` |
| Bail | `Bail` clip, held 1.2 s of its 1.5 s (looped repeat) | **none** — `v=0`, pedal freezes wherever it was | **none** — `CarDrive` idle loop continues at v=0 | = car | = car | `bail() :5425-5428`, hold `:1459-1465` |
| Reverse | n/a (no reverse) | n/a | `CarDrive`, same loop, no head-check | = car | = car | `:1495` |
| Emote Wave/Point; auto-Victory | Standing clip on deck ✓ | Standing clip at saddle offset — feet leave cranks | Standing clip at seat offset, inside car | = car | = car | `:1417-1425,1443-1456` |
| **Procedural fallback (any state)** | Static tube pose (`riderKit('skate') :792`) + transform crouch/lean only; push foot never pushes | Static tube pose (`:806`) + lean transforms; **cranks rotate under fixed feet** (`:6530` vs fixed ankles `:597`) | **No rider mesh at all** (`:822-846`) | = car: none | = car: none | mixer guard `:1439` |

Rider variant A–E changes nothing above: same 12 clips, per-type offsets
only (`:966-985,1099-1106`).

## Top 5 pose gaps

1. **Bike: one clip for six states (worst).** `BikePedal` covers cruise,
   coast, standstill (frozen mid-stroke — feet unlevel, `:1491-1492`), air
   (pedalling, cranks `:6530`), wheelie (saved only by lean pitch
   `:6539-6542`) and bail (frozen pedal at v=0). A capture of any bike
   state except cruise/wheelie reads wrong. `Idle`/`Bail` exist in the
   same GLB and are never selected for bikes.
2. **Cars: one clip for 8 types × all states.** `CarDrive` is the only car
   pose: parked, reversing, braking, turning (hands fixed apart from the
   authored ±3° drift, `builder:667` — not steer-linked), bailing, and
   ATV (sedan seat solve `:903-905`). Emotes compound it: standing Wave
   inside a sedan at full speed (`:1421` has no speed/seat gate; prior
   lane `SWARM3_20261214_emotes.md` G3).
3. **Skate trick states are pose-invisible.** Manual, grind, charge,
   flip/shove/spin and landing all ride on `SkateGlide`/`SkateOllie`:
   the rider never catches a flip (feet planted while board rolls under
   them, by hierarchy `:1104`), never adopts a grind stance, and landing
   absorb is a `scale.y` squash (`:6520-6521`) — applied to the skinned
   GLB rider too, so even the good rig shows squash, not knee bend, on
   charge. Ollie timer capped 1.1 s vs ~1.26 s max air (`:1470`) can also
   drop to Glide mid-air.
4. **Bail asymmetry + truncation.** `Bail` is skate-only (`:5425`); bike
   and car bails keep their locomotion pose frozen/looping at v=0 —
   the pose contradicts the toast. And the skate `Bail` is held 1.2 s
   (`:5427`) against a 1.5 s authored clip (36f @24fps, `builder:405`),
   loop-forced (`:982`): it crossfades out before the seated slump ends.
5. **Procedural cliff is player-visible and silent.** Cars: driver
   vanishes entirely (tier 2) or a detailed GLB car carries an invisible
   driver (tier 3, `:1096-1106`). Skate: push/glide legs frozen — the
   signature push never happens. Bike: cranks orbit (`:6530`) under
   static tube feet (`ankle :597`) — feet visibly detach from pedals.
   All silent (`:1121-1146` catches), no HUD/aspect note; only the
   rider-variant buttons disable (`:1210-1211`).

## Slices (proposed; reuse existing clips first)

### S — code-only, zero new assets (seek/freeze + selection)

1. **Bike air/coast/stop freeze.** In air, when coasting (`!gas`), and at
   standstill: seek `BikePedal` to a horizontal-crank frame (p=2 or 6 of
   the 8-phase rev, `builder:639-641` → `action.time ≈ 0.5 s` of the 2 s
   loop) and hold (`timeScale 0`), instead of pedalling/frozen-mid-stroke.
   Gate crank spin (`:6530`) to match. Kills gap 1's worst frames.
2. **Bail for bikes from the existing `Bail` clip.** `bail()` gate
   (`:5425`) and the hold branch (`:1459`, inside the skate branch) are
   the only skate-only parts — list already exists in every rider GLB.
   Move the hold above the category split; bike first. Car bail: owner
   check required (Bail hips drop ~0.67 m — through the seat); interim
   car bail = freeze `CarDrive` frame 0 rather than looping idle.
3. **Grind/manual/landing poses by seek.** Grind: hold `SkateOllie` tuck
   frame (key f14, `builder:569-571` → `≈0.58 s`) paused. Manual: hold
   the crouch/pop frame (f6, `≈0.25 s`). Landing: on touchdown restart
   at the land key (f20, `≈0.83 s`) for ~0.25 s absorb, then Glide.
   All are `action.time` writes in `tickPlayerAnimations`.
4. **Car parked freeze.** `CarDrive` at `v==0 && !gas`: hold frame 0
   (no breathing loop while parked/bailing). One branch at `:1495`.
5. **Fallback honesty (cheap half).** Stop procedural cranks in
   air/coast so tube feet don't detach (same gate as S1, `:6530`);
   procedural skate push: bob `rider.position.y` (transform exists)
   to hint the push cycle — limbs stay frozen, label the limit.

### M — small code + verification, still no new clips

6. **Per-clip hip compensation.** Extend `GLB_RIDER_OFFSET` (`:888`) to
   type×clip using builder hip data (e.g. `CAR_HIP_DZ builder:684`,
   bike bob `:642-643`) so S2/S3 seeks land on seat/saddle/deck;
   verify Bail-on-bike and emote-on-bike foot contact after swap.
7. **Steer-linked car life.** Scrub a narrow `CarDrive` window by steer
   (hands drift exists, `builder:667`) and freeze on brake; head-glance
   keys (`:666`) already loop harmlessly. No new clip; accepts that
   breathing/head also scrub.
8. **Flip-catch cue.** Rider bob on the deck child (transforms
   `:6519-6525`) timed to `trick.flip` crossing a multiple of 2π —
   sells the catch the clip selection can't.

### L — new authored clips (Blender lane, builder `CLIPS :881`)

9. Add to all 5 GLBs (parity is the current contract): `BikeCoast`,
   `BikeHop`, `BikeBail`, `CarIdle` (seated, hands on wheel),
   `CarReverse` head-check, `Grind`, `ManualStand`, `LandAbsorb`,
   seated `Wave`/`Point` per category. Selection in
   `tickPlayerAnimations` by `rigCat`. ATV wants its own `CarDrive`
   variant eventually — needs mesh-seat solve, not just code.

## Proof bar (named-view captures per state; headless asserts + images)

Views: **chase** (default cam), **side** (profile close on rider —
feet/pedal/board contact), **driver** (front ¾ on car glass/cabin).
Files: `clip_<cat>_<state>_<view>.png`, contact sheet per vehicle.
Probe asserts via `window.__rsw` (`currentAnim`, `action.time/timeScale`,
`player.type`) sampled on the named frame; zero console errors.

1. **Skate:** idle>3 s, push, glide, charge, ollie-mid, flip-mid,
   manual, grind, land+0.1 s, bail@0.6 s — × {chase, side}. Pass:
   flip frame shows board rolled under planted feet (accepted as
   hierarchy truth), grind shows seek pose post-S3, bail@0.6 s in slump.
2. **Bike:** stopped, coast, pedal, air, wheelie, bail — × {chase,
   side}. Pass post-S1: air/coast/stop feet level on pedals, cranks
   still; post-S2: bail pose present. Today expected FAIL on all but
   pedal/wheelie — captures are the baseline.
3. **Car sample (sedan + pickup + SUV + ATV):** parked, cruise, reverse,
   bail, Wave — × {chase, driver}. Pass post-S4: parked pose still;
   driver visible in tier-1, documented absent in fallback pairs (5).
4. **Emote regression:** Wave/Victory on skate/bike/car stopped —
   asserts emote still gated out of manual/grind/air/bail (`:1421`),
   and (owner call) car/bike-at-speed behaviour labelled or refused.
5. **Fallback pairs:** same three states × {skate push, bike pedal,
   car cruise} with rider GLBs blocked vs loaded — side/driver views.
   Pass criterion is honesty, not parity: car driver absence and bike
   crank/foot detach must be *documented known limits* or fixed by S5.

Skipped: live-device run and visual quality judgement of clip content
(Blender lane). Risk: `game.js` line numbers drift fast — re-grep
`tickPlayerAnimations|GLB_RIDER_OFFSET|bail()` before implementing.

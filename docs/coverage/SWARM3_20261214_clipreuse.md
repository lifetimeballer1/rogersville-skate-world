# SWARM3 2026-12-14 — Clip reuse implementation spec (lane S, code-only)

Scope: junction `midnight-manor/rogersville-world/`, game HEAD `93fc92e`
(verified `git rev-parse --short HEAD`). No browser/render/code edits —
diff snippets below are **proposed, NOT applied**. This doc turns the
S-slice sketched in `SWARM3_20261214_clips.md:124-149` into a diff-ready
spec: seek/freeze the existing `BikePedal` / `SkateOllie` / `CarDrive`
clips per state, existing `Bail` clip on bikes, zero new assets.

## Verdict: FEASIBLE — one helper, three branches, two capture-gated unknowns

All 12 builder clips already ship in every rider GLB (`tools/
build_player_variants.py:881-886`, `CLIPS`), and selection is a single
function (`web/game.js:1437-1498`). Freezing is three.js-native:
`action.time = t; action.paused = true` on the existing mixer.
Unknowns that captures must settle before merge (not blockers to coding):
(a) the crank-phase alignment formula for the bike freeze (§3, R1);
(b) whether the skate-authored `Bail` hip-drop penetrates the bike
frame (§4, R4). Everything else is branch plumbing in
`tickPlayerAnimations` + one predicate shared with the crank transform
in `update()`.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Seek-hold | `playClip(rig,name)` then `action.time=t; action.paused=true`. Must be applied *after* `playClip` (its `reset()` zeroes time/timeScale, `:1158`) and re-checked on exit (same-clip `playClip` no-ops, `:1156`). |
| Pedal-live | Bike only: `input.gas && trick.air<=0.0001` and not bailing. Inverse = the freeze predicate (air / coast / stop / reverse-no-gas). |
| Category vs type | Clip logic keys off `player.type` (`skate\|bike\|car\|pickup\|suv`, branches `:1458,1487,1494`); `vehType` (12 files) only picks offsets (`GLB_RIDER_OFFSET :888-906`). Spec tables use categories. |
| Bail hold | `rig.bailT` (1.2 s, set in `bail() :5427`, decremented in tick `:1460`). Today skate-only; §4 widens it to all categories. |
| Transform pose | Whole-rider/deck/crank lerps in `update()` (`:6499-6542`). The only animation on fallback rigs; the only pose change for manual/wheelie/grind today. Seek spec must not double-apply with it (R8). |
| Fallback tier | (1) GLB rider+vehicle: full spec. (2) Procedural vehicle, tube/no rider (`makeRig :760-847`): no mixer, tick early-returns `:1439`, seeks no-op. (3) GLB vehicle, rider GLB failed (`:1096-1106`): mixer null, same no-op; bike cranks still exist (`:1075-1086`). |

## 1. Current selection audit (HEAD `93fc92e`)

| Mechanism | Where | Behaviour the spec builds on |
|---|---|---|
| Selector | `tickPlayerAnimations :1437-1498`, called after `update()` (`:6922-6923`) | Emote branch `:1443-1451` early-returns; victory `:1452-1457`; skate `:1458-1486` (bail hold, ollie timer, idle/push/glide); bike `:1487-1493` (`BikePedal` + `setEffectiveTimeScale(effV·BIKE_TS_PER_V)` every frame); cars `:1494-1496` (`CarDrive` loop). One `mixer.update(dt)` at `:1497`. |
| `playClip` | `:1154-1164` | No-op if `currentAnim===name`; else `reset()` + weight 1 + 0.15 s crossfade. **Consequence:** same-clip seeks survive `playClip`, cross-clip seeks must follow it. |
| Loop forcing | `:980-984` | Every action `LoopRepeat, Infinity`. Builder non-loop intent (Bail `:405`) overridden — holds must end before wrap or pause at the last frame. |
| Ollie timing | `:1469-1473` | Takeoff edge (`_airPrev`) → `ollieT = clamp(2·airV/9.81, 0.4, 1.1)`, `oa.timeScale = 1/ollieT`. Expired `ollieT` mid-air falls through to Glide/Push selection (`:1476-1485`). |
| Bail | `bail() :5407-5429` | Clears emote for every rig (`:5424`); `Bail` clip + `bailT=1.2` **skate only** (`:5425-5428`). Callers: bad landing `:5458`, manual pitch `:6286`, collisions `:6355,6369`. |
| Emotes | `startEmote :1418-1426`, cancel `:1444` | Guards manual/grind/air/`bailT`; in-tick cancel on manual/grind/air/`bailT`/`input.ollie`, then falls through to normal selection same tick. New holds must sit **below** this branch. |
| Crank transform | `:6529-6530` | `cadence = max(v, gas?1.6:0)/0.34`; spins whenever `rig.cranks` exists (GLB `:1075-1086` or procedural `:810-819`), in air/coast/bail alike. Rate-matched to the clip by `BIKE_TS_PER_V :912-915`; foot−crank offset constant −125° (`BIKE_CRANK_PHASE :916-919`). |
| Skate transforms | `:6499-6525` | Deck pitch (manual `:6505`, air `:6509`), board flip/shove on board subgroup only (`:6514-6517`), rider `scale.y` crouch from `trick.charge` + air (`:6520-6521`) — applies to GLB rider too (double-crouch risk, R8). |
| Rider swap | `swapRiderVariant :1173-1196` | Preserves prev `time`/`timeScale` (`:1181-1195`) but not `paused`; `prevTS=0` is falsy so a frozen clip would resume at 1×. Spec S5 fixes. |
| Mixer-less rigs | `:1439` guard; procedural poses `:579-600`, cars no rider `:822-846` | All seeks no-op by construction. Crank freeze must therefore live in `update()` (state predicate), not only in tick. |

State signals available to tick: `player.v/type`, `input.gas/brake/
ollie`, `trick.air/airV/charge` (`:6300-6306`), `manual` (`:6263-6273`,
kinds `tail`/`wheelie`), `grind` (`:6385`), `rig.bailT/ollieT/idleT/
emoteT/_airPrev`.

## 2. Seek fractions (builder truth, FPS 24 `tools/build_player_variants.py:27`)

Duration = last key frame / 24. Fractions are of clip duration.

| Clip | Keys (frames) | Duration | Seek targets used by this spec |
|---|---|---|---|
| `BikePedal` (`clip_bike :631-661`) | 9 keys × 6 f, 8 phases, crank angle `p·45°` from top (`:641`), bob `:642` | 48 f = **2.00 s** | Horizontal cranks at p2 (f12, **t=0.50 s, frac 0.25**) or p6 (f36, t=1.50 s, 0.75). **Spec picks p2.** At p2 hips bob is at max (`cos2a=−1`, `+0.01 m`) — negligible. |
| `SkateOllie` (`clip_ollie :552-593`) | `[0,6,10,14,17,20,24]` (`:580`): glide→crouch→pop→tuck→descend→land→glide | 24 f = **1.00 s** | Crouch f6 **0.25 / 0.25**; pop f10 0.417; tuck f14 **0.583 / 0.583**; descend f17 0.708; land f20 **0.833 / 0.833**; glide f24≡f0 (loop-safe). |
| `CarDrive` (`clip_car :664-685`) | 5 keys × 6 f, last = first (`:666-669`) | 24 f = **1.00 s** | Parked f0 **t=0, frac 0** (loop seam — invisible). |
| `Bail` (`clip_bail :404-446`) | `[0,6,12,18,24,30,36]` (`:436`): slip→windmill→drop→seated slump, hips dz −0.67 m (`:429-434`) | 36 f = **1.50 s** | Play from 0 at 1×; existing 1.2 s hold ends at f≈29 (frac 0.80) before the loop wrap (R5). |

## 3. Per-state spec table

Helper (proposed, in `playClip` vicinity `:1164`):

```js
function seekHold(rig, name, t) {           // NOT applied — spec snippet
  playClip(rig, name);
  const a = rig.actions && rig.actions[name];
  if (!a) return null;
  a.time = t; a.paused = true;
  return a;
}
function releaseHold(rig, name) {
  const a = rig.actions && rig.actions[name];
  if (a) a.paused = false;
}
```

Priority inside `tickPlayerAnimations` (top→bottom; each row's branch
returns after `mixer.update(dt)` where noted): **emote (existing
`:1443`) → victory (existing `:1452`) → bail-hold (moved up, §4) →
per-category rows below.** Within skate: bail > landing > grind >
manual > charge > air > ollie-timer > idle/push/glide. Within bike:
bail > freeze (air/coast/stop) > pedal-live. Cars: bail > parked > drive.

### Skate (`player.type==='skate'`, replaces `:1458-1486` body)

| State | Predicate | Clip + seek | Hold/play | Exit |
|---|---|---|---|---|
| Charge | `trick.charge>0` grounded (`:6300-6301`) | `SkateOllie`, scrub `t = 0.25·(charge/0.4)` (crouch f6) | Paused, re-seeked per frame while charging | Release → takeoff row (explicit `oa.reset()` first, R2); neutralise `scale.y` charge term while scrubbing (R8) |
| Air, early | takeoff edge (`:1469`) | `SkateOllie` from 0, `timeScale=1/ollieT` (existing `:1470-1473`) + explicit `oa.reset()` if charge-seek was active | Playing | `ollieT` expiry → air-late row |
| Air, late | `trick.air>0.0001 && ollieT<=0` | `SkateOllie` tuck f14 (t=0.583) | Paused (replaces fall-through to Glide, `:1478-1485`) | Touchdown → landing row |
| Grind | `grind!=null` (`:6385`) | `SkateOllie` tuck f14 (t=0.583) | Paused | `grind==null` → normal selection |
| Manual | `manual && manual.kind==='tail'` (`:6269`) | `SkateOllie` crouch f6 (t=0.25) | Paused; deck pitch/lean transforms unchanged (`:6505,6524`) | `manual==null` → normal |
| Landing | edge `_airPrev>0 && airNow<=0` (mirror `:1469`; `landTrick` zeroes air `:5441`, bad landing bails `:5458` → bail row wins) | `SkateOllie` land f20 (t=0.833), `rig.landT=0.25` | Playing at 1× (f24≡glide, loop-safe) | `landT` expiry → normal; guard: do not also run ollie-timer branch while `landT>0` |
| Bail | `rig.bailT>0` | `Bail` from 0 (existing `:1459-1465`, moved up) | Playing, 1.2 s | Expiry → normal |
| Idle/push/glide | existing `:1481-1485` | unchanged | — | — |

### Bike (`player.type==='bike'`, replaces `:1487-1493`)

| State | Predicate | Clip + seek | Hold/play | Exit |
|---|---|---|---|---|
| Air | `trick.air>0.0001` | `BikePedal` p2 (t=0.50, frac 0.25) | Paused; cranks frozen (§3.1) | Touchdown → coast/pedal row |
| Coast | `!input.gas && !manual && grounded` | `BikePedal` p2 | Paused; cranks frozen | `input.gas` → pedal-live |
| Stop | `player.v<=0.05 && !input.gas` (subset of coast predicate — one branch covers both; reverse-no-gas likewise) | `BikePedal` p2 | Paused; cranks frozen | `input.gas` → pedal-live |
| Pedal-live (cruise/start) | `input.gas && grounded` | `BikePedal` (existing `:1488-1493` incl. `effV` floor 1.6) | Playing; `releaseHold` on entry | Gas release/air → freeze row |
| Wheelie | `manual.kind==='wheelie'` (`:6269`; requires gas held `:6203,6264`) | `BikePedal` live (gas ⇒ pedal-live) + lean pitch unchanged (`:6539-6542`) | Playing | Release → coast freeze |
| Bail | `rig.bailT>0` | `Bail` from 0 at 1× (§4) | Playing 1.2 s; cranks frozen (v=0 already stops `:6530` integration) | Expiry → stop freeze (v=0, !gas) |

### Cars (`car|pickup|suv` categories, replaces `:1494-1496`)

| State | Predicate | Clip + seek | Hold/play | Exit |
|---|---|---|---|---|
| Parked | `Math.abs(player.v)<0.05 && !input.gas` | `CarDrive` f0 (t=0) | Paused (kills breathing/head-glance loop while parked) | `input.gas` → drive |
| Drive / reverse / brake | otherwise | `CarDrive` loop (existing) | Playing; `releaseHold` on entry | Stop → parked |
| Bail | `rig.bailT>0` | `CarDrive` f0 paused (§4 — no Bail clip through the seat) | Paused 1.2 s | Expiry → parked (v=0 from `bail() :5417`) |
| Emote | existing `:1443` (top priority, unchanged) | standing clip at seat offset — known absurdity, unchanged by this lane | — | — |

### 3.1 Crank freeze (the coupling that makes the bike rows work)

`update()` runs **before** tick (`:6922-6923`), so the crank gate must
be a pure state predicate called from both, not a flag set in tick
(R7):

```js
function bikeFreezeActive(rig) {            // NOT applied — spec snippet
  return player.type === 'bike' && rig.cranks &&
    !(input.gas && trick.air <= 0.0001) && !(rig.bailT > 0);
}
```

- In `update()` bike block (`:6529-6530`): if `bikeFreezeActive`,
  set `rig.cranks.rotation.z` to the p2 target **once per entry**
  (edge-detect via `rig._crankFrozen`), else integrate as today.
- Target derivation: live pedalling keeps clip time and crank angle
  locked (equal rates by construction, `:912-915` vs `:6530`;
  constant foot−crank offset `:916-919`). Hence at clip time `t`:
  `crankZ = BIKE_CRANK_PHASE − π·t (mod 2π)` (one rev per 2 s clip).
  At p2 (t=0.50): `−2.18 − 1.57 = −3.75 ≡ 2.53 rad`. Normalise with
  `atan2(sin,cos)`.
- Procedural bike: same gate; snap to nearest multiple of π (crank
  arms lie along rig-X at rot 0, `:814-818`) — feet stay tube-fixed,
  detach documented (§5).
- If captures show feet level but pedals a quarter-turn off, flip to
  the decay variant: on freeze entry keep playing/integrating at the
  current rate until the next p2/p6 boundary, then pause both (≤0.5 s
  at 1×, longer at low cadence — acceptable at standstill, not in air;
  hence direct seek is primary).

## 4. Bail widening (all categories)

```js
// bail() :5425-5428 — proposed change, NOT applied
if (rig && rig.actions) {
  if (player.type === 'car' || player.type === 'pickup' || player.type === 'suv') {
    playClip(rig, 'CarDrive'); /* parked-freeze branch in tick seeks f0 */
  } else if (rig.actions.Bail) {
    playClip(rig, 'Bail');
  }
  rig.bailT = 1.2;
}
```

And the hold branch (`:1459-1465`) moves above the category split
(below emote/victory), dispatching by category: skate/bike → let the
`Bail` clip play; cars → `seekHold(rig,'CarDrive',0)` each tick while
`bailT>0`. `bail()` already cancels emotes for every rig (`:5424`), and
`startEmote`/emote-cancel already respect `bailT` (`:1421,1444`), so no
emote changes are needed. Bike `Bail` hip penetration is capture-gated
(R4); mitigation if it fails: pause `Bail` at f18 (t=0.75, windmill,
dz −0.42) or add a temporary rider-lift during `bailT` — owner call,
not in S.

## 5. Fallback rig behaviour (tiers 2–3)

Seeks are automatic no-ops (tick guard `:1439`; `seekHold` guards
`!rig.actions[name]`). Per tier:

| Rig | Skate rows | Bike rows | Car rows |
|---|---|---|---|
| Tier 2 procedural (`makeRig`) | Charge = existing `scale.y` crouch (`:6520`); manual = deck pitch (`:6505`); grind/landing: no pose change (accepted limit, captured as known) | Crank gate applies (shared predicate, §3.1, nearest-π snap); tube feet never move (`:597`) | No rider mesh (`:822-846`) — parked freeze is a no-op; document invisible driver |
| Tier 3 GLB vehicle, no rider | n/a (skate GLB rig carries rider or falls back whole) | GLB cranks freeze correctly via §3.1 even with no rider feet to align | Invisible driver unchanged |

No new fallback code except the crank gate — deliberately: tier-2/3
honesty is a capture/document item (§7), not S-scope.

## 6. Top risks

- **R1 Crank phase formula sign.** `crankZ = BIKE_CRANK_PHASE − πt`
  is derived, not measured (`:916-919` measured the −125° offset at
  build-sync only). Wrong sign/offset ⇒ pedals quarter-turn off
  frozen feet. Gate: `clip_bike_air_side.png` + `clip_bike_stop_side.png`.
  Fallback: decay-to-boundary variant (§3.1).
- **R2 `playClip` reset/no-op semantics** (`:1154-1164`). Seek after
  `playClip`, always; charge→takeoff must `oa.reset()` explicitly or
  the scaled-from-crouch ollie underruns airtime and drops to Glide
  early (`:1470-1473` assumes full-clip mapping).
- **R3 Paused + crossfade + rider swap.** A paused seek still blends
  0.15 s from the previous pose (feet sweep during fade-in — likely
  invisible at phone chase cam, check side view). `swapRiderVariant`
  drops `paused` and falsy-`prevTS=0` (`:1181-1195`) — S5 preserves
  both, else a mid-air rider swap unfreezes pedalling.
- **R4 Bail-on-bike penetration.** `Bail` hips fall 0.92→0.25 m with
  sprawled legs (`:407,429-434`) authored for a skateboard drop; on
  the saddle offset (`:890`) the slump likely passes through frame/
  wheel. Gate: `clip_bike_bail_side.png`. Mitigations §4 if it fails.
- **R5 Loop-forced Bail.** `LoopRepeat, Infinity` (`:982`) vs authored
  non-loop (`:405`): the 1.2 s hold stays clear of the 1.5 s wrap;
  any future extension must pause at f36 instead of holding longer.
- **R6 Emote precedence.** Holds sit below the emote branch (`:1443`);
  emote start during bike-coast is legal today (`:1421` guards only
  manual/grind/air/bail) — on emote end the freeze seek re-applies via
  `playClip` reset + seek (order in `seekHold` makes this automatic).
  Air cancels emote (`:1444`) and falls through same-tick into the
  freeze row — verify no one-frame `BikePedal` play at 1× (reset
  timeScale=1 then paused same tick: invisible, but assert in probe).
- **R7 Tick/update ordering** (`:6922-6923`). Crank gate as a
  tick-set flag lags one frame and desyncs during emote early-return
  (tick returns before selection but `update()` still integrates
  cranks). Pure predicate in both call sites (§3.1) avoids both.
- **R8 Double crouch.** Charge-seek crouch (clip) + `scale.y` charge
  squash (`:6520`, GLB rider included) stack. S4 zeroes the charge
  term of `:6520` while charge-seek is active; manual/grind/landing
  seeks have no charge term (charge resets on release, `:6319`).

## 7. Slice order (each independently capturable)

| Slice | Change | Touches |
|---|---|---|
| S1 | `seekHold/releaseHold` + bike freeze rows + crank predicate/snap | `:1487-1493`, `:6529-6530`, helper near `:1164` |
| S2 | Car parked freeze + car bail freeze | `:1494-1496` |
| S3 | Bail widening (bike clip / car freeze) + hold branch moved above category split | `:1459-1465`, `:5425-5428` |
| S4 | Skate seeks: charge scrub, grind tuck, manual crouch, landing absorb, air-late tuck, double-crouch guard | `:1458-1486`, `:6520` |
| S5 | `swapRiderVariant` preserves `paused`; probe exposure (`__rsw.rigState()`: currentAnim, action time/paused/timeScale, cranks.rotation.z) | `:1181-1195` |
| S6 | Procedural crank nearest-π snap (rides on S1 predicate) | `:6530` |

## 8. Proof bar

Views: **chase** (default), **side** (profile close — feet/pedal/board
contact), **driver** (front ¾ cabin). Naming `clip_<cat>_<state>_<view>.png`.
Probe asserts (via S5 `__rsw.rigState()`, zero console errors):

| Capture | Assert |
|---|---|
| `clip_bike_air_side`, `clip_bike_coast_side`, `clip_bike_stop_side` | `BikePedal` paused, `time≈0.50±0.02`; `cranks.rotation.z` constant (±0.01) over 0.5 s; feet level on pedals in side view (R1 gate) |
| `clip_bike_pedal_side`, `clip_bike_wheelie_side` (regression) | Playing, `timeScale = effV·BIKE_TS_PER_V` (`:1492`); wheelie pitch unchanged |
| `clip_bike_bail_side`, `clip_bike_bail_chase` | `Bail` playing from ≈0, `bailT` counting; R4 pass/fail decided here |
| `clip_car_parked_driver` (sedan + pickup + SUV + ATV spot-check) | `CarDrive` paused at t=0 |
| `clip_car_drive_driver`, `clip_car_bail_driver` | Drive: playing loop. Bail: paused t=0 for 1.2 s |
| `clip_skate_charge_side` | `SkateOllie` paused, `time = 0.25·charge/0.4 ±0.03`; no double squash (R8) |
| `clip_skate_airlate_side`, `clip_skate_grind_side` | `SkateOllie` paused at 0.583±0.02 |
| `clip_skate_manual_side` | `SkateOllie` paused at 0.25±0.02 + deck pitched |
| `clip_skate_land_side` (+0.1 s after touchdown) | `SkateOllie` playing, `time∈[0.833,1.0)` |
| `clip_skate_ollie_side`, `clip_skate_bail_side` (regression) | Takeoff reset-to-0 with `timeScale=1/ollieT`; bail unchanged |
| `clip_bike_emote_chase`, `clip_car_emote_driver` (regression) | Emote still overrides holds (`:1443`); on end, freeze/parked seek re-applies (probe: paused state back within 1 tick of `emoteT<=0`) |
| `clip_bike_air_side_fb`, `clip_car_parked_driver_fb` (rider GLB blocked) | Tier 2/3: crank frozen level, no errors; car driver absence documented as known limit |

Skipped: live-device run; seated emote clips and per-clip hip
compensation beyond S4/S5 (M/L lanes in `SWARM3_20261214_clips.md:151-172`).
Risk: `game.js` line numbers drift fast — re-grep
`tickPlayerAnimations|playClip|BIKE_CRANK_PHASE|bail()` before applying.

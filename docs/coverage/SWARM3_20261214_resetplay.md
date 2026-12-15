# SWARM3 resetPlayback — central helper spec (2026-12-14, HEAD `93fc92e`)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified by
grep this pass: `docs/coverage/` pins `93fc92e`, and every line anchor below
re-read at `web/game.js` matches `SWARM3_20261214_mixerleaks.md` exactly —
`playClip:1154-1164`, `swapRiderVariant:1173-1203`, tick `:1437-1498`,
`setVeh:3931-3966`, `startRun:5799-5865`, pause/resume/quit
`:5976-6026`). Cloud/light: no browser, **no code edits — all snippets are
proposals, NOT applied.** Builds on mixerleaks lanes S1–S4 + M2
(`mixerleaks.md:302-362`); this doc is the diff-ready narrowing of M2 plus
the S1–S4 contracts it depends on. Line numbers drift fast: re-grep
`playClip|tickPlayerAnimations|swapRiderVariant|setVeh|startRun|quitToTitle`
before patching.

## Verdict: SPEC READY — land S1–S4 before/with first seek-hold, M2 as backstop

Today the leak is vacuous: grep-verified **zero `action.paused` writes and
no `resetPlayback` symbol** in `web/game.js` (all 13 `paused` hits are
`state.mode='paused'` strings, e.g. `:2793-2797,:5982`). Nothing can freeze
a rider clip yet, so nothing can leak a freeze. The moment clipreuse's
`seekHold` (`action.time=t; action.paused=true`,
`SWARM3_20261214_clipreuse.md:70-76`) lands, five paths strand a frozen
rider with no recovery except a coincidental cross-clip `reset()`:
vehicle swap-back, same-vehicle restart, charge→takeoff, rider swap
(drops the hold), and resume (no mixer touch at all).

`resetPlayback(rig)` is warranted **as a backstop at hard boundaries only**
(`setVeh`, `startRun`, `quitToTitle`) — never in `resumeGame`, never per
tick. Primary defence stays S1 (unpause-on-play) + S3 (mode-gated tick);
M2 covers paths that bypass `playClip` selection (quit→title pose,
refused-`setVeh` restarts, future direct-action writers).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Seek-hold | Proposed freeze by caller *after* `playClip` in the same tick: `a.time=t; a.paused=true` (clipreuse §3). Per-frame predicate re-seek, never edge-triggered. Does not exist yet. |
| No-op trap | `playClip` early-returns when `currentAnim===name` (`:1156`) without touching `paused` — a same-clip paused action survives every "play it again" call (swap-back, restart, takeoff). |
| Virtual pause | `timeScale=0, paused=false`: bike standstill via `setEffectiveTimeScale(0)` (`:1491-1492`). Frozen pose today; dropped by the swap's truthy check (L2). |
| Hard boundary | Vehicle swap / run start / quit-to-title: predicate re-derivation cannot be trusted, playback state is reset wholesale. Vs **soft boundary** = resume: predicate still valid, tick re-derives it. |
| Skip-update freeze | Freeze by not advancing the mixer (peds `:2038-2042`; S3's `update(0)`). No `paused` write → no leak class. The ped-proven pattern. |
| reset() semantics | three `AnimationAction.reset()` (`three.module.js:50350-50361`): `paused=false, enabled=true, time=0`, stops fade/warp — does **not** restore `timeScale=1`. Reached only via cross-clip `playClip` (`:1158`). |

## 1. Transition matrix audit (HEAD `93fc92e`, file:line)

Columns: what is touched today · leak with seek-hold · covering slice.
"Today" is vacuous for `paused` (zero writes) except where noted live.

| # | Transition | Sites | Today | With seek-hold | Fix |
|---|---|---|---|---|---|
| T1 | `playClip` same-clip | `:1154-1156` | No-op; scale writers after it rewrite (`:1473,:1492`) | **Trap:** paused stays paused through swap-back tick, restart tick, takeoff (`:1471`) | S1 |
| T2 | `playClip` cross-clip | `:1158-1163` `reset()+fadeIn+play()` | Unpauses via `reset()`; **stale `timeScale` survives** (`reset()` doesn't restore it) | Stale scale until same-tick writer; skate/car have no writer — harmless only because their scales are never non-1 | S1 (`timeScale=1` after `reset()`) |
| T3 | Vehicle swap `setVeh` | `:3931-3966`; loop `:3955-3959` clears `emoteT` only; keys `:3979-3988` + buttons `:4036-4037`, no mode gate | `bailT/ollieT/idleT` strand on hidden rigs (tick reads current rig only, `:1438`) — live-latent L3 | **Frozen rider on swap-back (R1):** `currentAnim`+`paused` survive; cars have no scale rewrite; bike `:1492` write inert while paused (`three:50480,:50700-50702`) | S4 + M2 |
| T4 | Rider swap `swapRiderVariant` | `:1173-1203`; capture `:1181-1182`, restore `:1191-1195` | **Live bug L2:** `if (prevTS)` drops `0` → 1 frame pedalling at standstill; `paused` never copied (vacuous today) | Drops hold: new rider plays from seek time at 1×/prevTS — pedals spin airborne, parked driver breathes (R5) | S2 |
| T5 | Emote start/cancel | `:1418-1430` (`startEmote` play-gated `:1421`); tick `:1443-1451` | No paused leak; `emoteT` drains behind pause (L1, via T10) | End-of-emote cross-clip resets loco, then predicate must re-seek **same tick after playClip** or coast pedals live (R4/R6) — caller-order duty, not helper duty | S1 + M1 predicate order |
| T6 | Bail | entry `:5407-5429` (`playClip('Bail')+bailT=1.2` `:5425-5427`); hold `:1459-1465` | Entry safe (cross-clip reset); hold drains behind pause; `setVeh` mid-bail strands `bailT` (T3) | Safe iff bail entry always cross-clips/seeks per-tick; expiry must re-seek parked/coast row same tick | S3 + S4 |
| T7 | Ollie takeoff | `:1469-1473` | `playClip('SkateOllie')` then `oa.timeScale=1/ollieT` | **R3:** charge-seek left `SkateOllie` current+paused → no-op trap + `:1473` write inert while paused → frozen ollie pose until `ollieT` expiry | S1 (explicit `oa.reset()` at `:1471` remains clipreuse's option) |
| T8 | Bike cadence | `:1488-1492` every tick | Self-healing: scale rewritten per frame | Works **iff** S1 unpauses before `:1492` (playClip is called first, `:1488` — order already correct) | S1 |
| T9 | Car branch | `:1494-1496` `playClip(rig,'CarDrive')` only | No scale writer; nothing to go stale | No defence at all: parked-freeze + swap-back/restart = statue driver (R1/R2) | S1 + M2 |
| T10 | Pause / resume / hidden | `pauseGame:5976-5986`, `resumeGame:5988-6006`, `document.hidden:4080` | **No mixer touch anywhere.** `frame()` calls tick unconditionally (`:6923`) while `update()` is play-gated (`:6156-6159`) → all rig timers + mixer drain behind pause/title/over (live L1) | Resume-tick predicate re-derivation self-heals **iff** S3 gate + per-frame seeks; pause-menu swaps mutate rigs while tick drains (racy) | S3; **M2 explicitly NOT here** |
| T11 | Restart `startRun` | `:5799-5865`; all-rigs loop `:5823` (`emoteT` only), then `setVeh:5847` | `currentAnim/paused/timeScale/bailT/ollieT/idleT` all survive restart | **R2:** restart into same vehicle from parked/coast freeze → frozen from frame 1 (`playClip` no-op) | S4 + M2 (double-fire with T3 is idempotent, §2) |
| T12 | Quit `quitToTitle` | `:6008-6026`; no rig loop today | Timers/mixer strand into title; tick keeps draining behind title (T10) | Title pose frozen/paused state carried into next `startRun` — covered there, but title itself is a hard boundary | M2 |
| T13 | Finish `finishRun` | `:6028+` | No rig reset | **No call:** `over` is not a playback entry — every path back to play passes `startRun` (T11) or `quitToTitle`→`startRun`. Adding M2 here is redundant (deviation from mixerleaks M2 wording, deliberate) | — |
| T14 | Photo (future) | `setPhotoMode:5314-5320`, `saveShot:5329-5331` | HUD-hide only, no freeze exists | Safe **iff** photpose skip-update design; `paused=true` photo freeze would inherit T1/T3/T4/T11 | L-slice note (§3) |
| T15 | Peds (control case) | build `:2002-2007`, `updatePedestrians:2033-2051`, caller `:6488` inside play-gated `update()` | **Correct already:** skip-update freeze <2.5 m (`:2038-2042`), `timeScale=PED_TS` once (`:2005`), never paused/swapped | Immune by construction — no seek-hold will ever apply | Parity target (§2.4) |

## 2. `resetPlayback` — helper contract (M2)

### 2.1 Signature and body (placement: immediately after `playClip`, `:1164`)

```js
// Hard-boundary backstop (setVeh/startRun/quitToTitle): unpause every
// action and neutralize stale scales. Pose continuity kept: no time
// reset, no stop(), no currentAnim change — next tick re-selects and
// per-tick writers (:1473/:1492) re-derive scales. NOT for resumeGame
// (predicate re-derivation owns soft boundaries) and NOT per-tick
// (would undo same-tick seek-holds).
function resetPlayback(rig) {
  if (!rig || !rig.actions) return;
  for (const k of Object.keys(rig.actions)) {
    const a = rig.actions[k];
    a.paused = false;
    a.timeScale = 1;
  }
}
```

Contract, point by point:

- **Guard mirrors `playClip:1155`** (`rig.actions && …`): procedural rigs
  have no `actions` field at all (makeRig return `:846`), GLB-missing
  rigs have `mixer=null, actions={}` (`:1096-1097`) — both no-op safely.
  Do not guard on `rig.mixer` (empty-actions loop already no-ops).
- **Writes only `paused=false` + `timeScale=1`, every cached action.**
  Direct assignment, not `setEffectiveTimeScale(1)`: `_updateTimeScale`
  reads `this.timeScale` when unpaused (`three:50700-50702`); warping is
  never used by game code, so `stopWarping()` side-effect is moot. (If
  warp ever lands, switch helper to `setEffectiveTimeScale(1)`.)
  Order inside the loop is free — no `mixer.update` runs between the two
  writes. Setting only the scale would be inert while paused (`:50480`,
  `:50700`) — that's R4; both writes are the point.
- **Explicitly does NOT:** `a.time=0` / `a.reset()` (pose continuity;
  cross-clip `playClip` zeroes time itself when selection changes),
  `stop()`/`enabled`/weights (faded-out prev stays scheduled at weight 0,
  harmless), `currentAnim` (selection unchanged — S1 owns unpause-on-
  select), timers (`S4` owns them, §3), `emoteT/pendingVictory` (existing
  loops `:3956,:5823` own them). Not `mixer.stopAllAction()` — that's
  `swapRiderVariant:1183` teardown-only.
- **Idempotent and double-fire-safe:** unpausing an unpaused action and
  setting `timeScale=1` twice is a no-op. Required, because `startRun`
  fires it in its `:5823` loop and again via `setVeh:5847` (T11).
- **Returns nothing**, allocates one `Object.keys` array per rig per
  boundary — boundary-only cost (~8 rigs × ~5 actions), never per frame.
- **Scope: player rigs only.** It iterates `rig.actions`; ped actions
  live on `pedestrians[]` (`:2008`), never in `rigs` — see §2.4 warning.

### 2.2 Call sites (the whole M2 diff besides the helper)

| Site | Placement | Rigs | Why here |
|---|---|---|---|
| `setVeh` | Inside existing all-rigs loop `:3955-3959`, beside S4 timer clears | **All** | Incoming rig is the swap-back defence (R1); all-rigs removes incoming/outgoing asymmetry — hidden rigs aren't ticked (`:1438`) or visible (`:3957`), so poking them is invisible, and the invariant becomes "after any swap, no rig carries a freeze" |
| `startRun` | Inside existing loop `:5823`, beside S4 | **All** | Restart defence (R2) even when `setVeh:5847` refuses/no-ops; precedent: `emoteT` is already cleared in both loops today |
| `quitToTitle` | New one-line loop right after `clearTransientOverlays()` (`:6009`), with the `grind/manual=null` clears (`:6011-6012`) | **All** | Title entry is a hard boundary (T12); after `clearTransientOverlays` so any photo-exit release has already run |

Rejected alternative: incoming-rig-only at `setVeh` (mixerleaks M2
wording). Sufficient in theory — every re-entry passes a boundary — but
all-rigs costs nothing at boundaries and eliminates the patcher-error
class "reset the wrong rig". Boot `setVeh('skate')` (`:1150,:6990`) fires
it on fresh actions (`paused=false,timeScale=1` already) — harmless.

**Explicit non-sites:**

- **`resumeGame` (`:5988-6006`) — the brief's key exclusion.** Soft
  boundary: the freeze predicate (coast/parked/charge) is usually still
  valid on resume; S3's gate + S1 + per-frame seek re-derivation restore
  correct playback within 1 tick invisibly. A blanket unpause+`timeScale=1`
  there would (a) fight a still-valid hold for exactly one selection
  cycle, (b) break any future edge-triggered hold outright, and (c) risk
  firing on the compare-origin early return (`:5995-6001`, title/over
  origins) if placed before the branch. Keep resume mixer-clean — exactly
  like peds, which have no resume logic at all (§2.4).
- **`pauseGame`** — freeze must *persist* across pause (S3 holds pose);
  unpausing there reintroduces drain.
- **`finishRun`** — T13: redundant, `startRun` covers every exit path.
- **`tickPlayerAnimations` / `frame`** — per-frame cost and would undo
  same-tick seek-holds (ordering §2.3). Boundary-only, by contract.
- **`swapRiderVariant`** — opposite job: S2 *preserves* the hold across
  rebuild. Calling M2 there would unpause mid-freeze.
- **`bail`/`startEmote`** — event entries already cross-clip via
  `playClip` (S1 unpauses); predicate rows own re-seek.

### 2.3 Ordering vs `playClip` reset semantics (the patcher trap)

One-sentence contract to paste at `playClip:1154`:
**"`playClip` always leaves the named action unpaused at neutral scale;
freeze callers pause after it, every tick."**

Consequences, in order:

1. **Cross-clip:** `reset()` (`:1158`, `paused=false,time=0`, TS kept) →
   **S1 adds `next.timeScale=1`** → weight/fade/play (`:1159-1162`). Neutral
   base; same-tick writers overwrite where needed — ollie `:1473` (after
   `:1471`), bike `:1492` (after `:1488`). Seek-hold callers then set
   `time`+`paused` after `playClip` returns (clipreuse `seekHold` order,
   `:70-76`) — per tick, so S1's unpause never sticks.
2. **Same-clip no-op (S1):** `next.paused=false` only — **not**
   `timeScale=1`. This path runs every tick for bike/car (`:1488,:1495`);
   the scale writers run right after it in the same tick and own the
   scale (`effV` cadence, `1/ollieT`). Touching TS here is redundant and
   would fight a future charge-scrub scale. Unpause alone closes
   R1/R2/R3 by construction.
3. **`resetPlayback` vs `playClip`:** helper is selection-blind (all
   actions, no `currentAnim`, no time). Called at a boundary *before*
   the next tick, either path then converges: same-clip → S1 no-op
   unpause (already unpaused); cross-clip → `reset()` (already
   `paused=false`, TS already 1). The dangerous order is helper *after*
   a seek-hold in the same tick — hence boundary-only placement (§2.2).
   Never insert M2 between `playClip` and a seek row.
4. **S2 restore order** (swap): capture `prevPaused`/`prevTS` *before*
   teardown (`:1181-1182`), restore *after* `playClip` (`:1192-1195`) —
   S1's cross-clip `timeScale=1`/`reset()` inside `playClip` is then
   overwritten by the preserved values, which is exactly right.

### 2.4 Ped control-case parity

Peds are the shipped proof of the safe pattern; rider slices converge to
it, with one deliberate exception:

| Ped property (today) | Rider parity |
|---|---|
| Caller-gated: `updatePedestrians` called from play-gated `update()` (`:6488` ⇒ `:6156-6159`); pause/title/over freeze for free | **S3** gives the rider tick the same gate (currently unconditional in `frame:6923`) |
| Freeze-by-skip: `mixer.update(dt)` skipped <2.5 m (`:2038-2042`), pose held by last bind; zero `paused` writes | S3's `update(0)` is the rider equivalent. Future seek-hold is the *deliberate exception* (needs `paused=true` for pose-scrub) — S1/S2/M2 are the unpause discipline peds never needed |
| Never swapped, never re-selected: action played once (`:2007`), `timeScale=PED_TS` set once (`:2005`) | Rider has no such invariant (selection every tick), hence S1 |
| No resume/swap/quit logic anywhere | M2 non-sites mirror this: resume stays logic-free |

**Warning for the patcher:** never generalize `resetPlayback` to "all
mixers". Resetting ped `timeScale` to 1 would silently slow gait
(`PED_TS≈1.77`, `:2005`). Helper scope is `rigs[*].actions` only; ped
paths are untouched by every slice in §3.

## 3. Slices S1–S4 (contracts; snippets NOT applied)

**S1 — `playClip` unpause-on-noop + neutral scale** (`:1154-1156`).
Behaviour-neutral today (zero paused writes; TS writers rewrite same-tick).

```js
function playClip(rig, name) {
  const next = rig.actions && rig.actions[name];
  if (!next) return;
  if (rig.currentAnim === name) { next.paused = false; return; } // S1: no-op trap escape
  const prev = rig.currentAnim ? rig.actions[rig.currentAnim] : null;
  next.reset();
  next.timeScale = 1; // S1: reset() does not restore scale (three:50350)
  next.setEffectiveWeight(1);
  /* …unchanged :1160-1163… */
}
```

**S2 — rider-swap preservation** (`:1181-1182` capture, `:1195` restore).

```js
const prevPaused = prevAction ? prevAction.paused : false; // beside prevTS :1182
/* …rebuild unchanged… */
action.time = prevTime;
if (prevAction) action.timeScale = prevTS; // was: if (prevTS) — drops 0 (L2)
action.paused = !!prevPaused;              // S2: hold survives the rebuild
```

Missing-clip edge unchanged: `currentAnim=null` (`:1190`), tick re-selects;
preserved pause dies with the absent clip — correct.

**S3 — tick mode gate** (after guard `:1439`, before emote branch `:1443`).

```js
if (state.mode !== 'play') { rig.mixer.update(0); return; }
```

`update(0)` re-binds the current pose without advancing time or draining
`emoteT/bailT/ollieT/idleT` (closes live L1; three `_updateTime` returns
time unchanged at dt=0, `three:50749-50751`). Known cosmetic delta: a
vehicle/rider swap made *while paused* shows bind pose behind the panel
until the resume tick selects — panel covers it; proof bar asserts
resume-tick recovery, not pause-menu preview (risk K4).

**S4 — boundary timer clears** (append to both existing all-rigs loops).

```js
// setVeh :3956 and startRun :5823, both gain:
rigs[k].bailT = 0; rigs[k].ollieT = 0; rigs[k].idleT = 0;
```

Safe on every rig shape: fields are plain-object writes; reads already
tolerate `undefined` (`rig.bailT > 0`, `(rig.idleT || 0)` `:1481`,
`ollieT` init `:1468`). Closes L3 stale-bail-on-swap-back. Deliberately
**not** at quit: title tick is S3-frozen and next `startRun` clears.

## 4. Top risks

| # | Risk | Severity | Mitigation in spec |
|---|---|---|---|
| K1 | **Swap-back frozen rider (R1)** — seek-paused rig parked via `setVeh`, swapped back: no-op trap, no car scale writer, bike writer inert while paused | Critical-latent | S1 primary + M2 at `setVeh`; proof §5.1 gates landing |
| K2 | **Restart-into-freeze (R2)** — same-vehicle `startRun` from parked/coast hold | Critical-latent | S1 + S4/M2 at `:5823`; proof §5.2 |
| K3 | **Charge→takeoff frozen ollie (R3)** — `:1473` scale write inert while paused | High-latent | S1 no-op unpause (before `:1473` in tick order — already the code order) |
| K4 | **Patcher misplacement** — M2 in tick/resume/swap, or S2 restore before `playClip`, or `if (prevTS)` kept | High (process) | §2.2 non-site table + §2.3 ordering contract; snippets show exact anchors |
| K5 | **S3 bind-pose behind pause panel** after pause-menu swap (T10/S3 note) | Low cosmetic | Accept + phone-verify resume recovery; panel covers the interval |
| K6 | **Ped collateral** — helper generalized to all mixers resets `PED_TS`→1, gait slows ~44% | Medium (process) | §2.4 scope warning; ped regression row §5.6 |
| K7 | **`LoopOnce` emotes (future M7)** finish-pause internally (`three:50786,50837`); S1 unpause replays nothing without loop | Medium-latent | Out of scope: needs `startEmote` replay semantics (mixerleaks L1) before any `LoopOnce` lands |
| K8 | **Line drift** — anchors at `93fc92e` rot as game.js churns | Low | Re-grep symbols before patching (§header) |

## 5. Slice order: S1 → S2 → S3 → S4 → M2

1. **S1** — neutral today, closes R1/R2/R3 by construction. Land first,
   alone if necessary.
2. **S2** — fixes live L2 (bike standstill frame) + completes clipreuse S5.
3. **S3** — fixes live L1 (timer drain); only slice with a visible
   behaviour change today (poses freeze behind pause/title) → phone check.
4. **S4** — fixes live-latent L3; two one-line appends.
5. **M2** — helper + 3 call sites (§2). Belt-and-braces after S1–S4;
   neutral today. Landing M2 before S1 would also work for swap/restart
   but leave the in-tick trap (T7 takeoff) open — hence last, not first.

Each slice is independently revertible; none depends on seek-hold existing.

## 6. Proof bar (probe + phone; headless alone ≠ acceptance)

Prerequisite: mixerleaks M3 probe seam `__rsw.rigState()` (per current rig
`{currentAnim,paused,timeScale,time,emoteT,bailT,ollieT}`) or equivalent
direct action inspection — asserts below are on fields, not screenshots
alone. Fixture viewport 390×844, zero console errors throughout.

1. **Swap-back frozen rider (primary, K1):** with seek-hold landed (or
   probe-forced `paused=true` on the current action —
   slices are neutral today, so force it): bike coasting →
   `setVeh('car')`, drive 2 s → `setVeh('bike')` with gas held. Within
   1 tick: `BikePedal.paused===false`, `timeScale≈effV·BIKE_TS_PER_V`,
   `time` advancing. Repeat parked-car → skate → car with gas:
   `CarDrive` playing. *This row must fail on HEAD+seek-hold and pass
   after S1 (mechanism) and after M2 (backstop, S1 reverted in probe
   build to prove the backstop independently).*
2. **Restart (K2):** parked-car freeze → `startRun` same vehicle: frame 1
   not paused; `bailT/ollieT/idleT/emoteT===0` all rigs (S4).
3. **Charge→takeoff (K3):** charged ollie from charge-seek: at takeoff
   `SkateOllie.paused===false`, `timeScale===1/ollieT`.
4. **Rider swap mid-hold (S2):** bike coast-freeze (`paused=true`) and
   bike standstill virtual-pause (`timeScale=0`) → `swapRiderVariant`
   each variant: `paused` preserved, `timeScale===0` preserved,
   `time` within ±0.02 s; gas → playing within 1 tick.
5. **Pause invariance (S3):** Wave emote + separately mid-bail +
   mid-coast-freeze: snapshot timers + `action.time`, pause 4 s (incl.
   `document.hidden` path `:4080`), resume: **all values unchanged**
   during pause, remainder plays after. Pause-menu vehicle + rider
   swaps while paused → resume: predicate-correct playback within
   1 tick (K5 recovery assert).
6. **Quit boundary + regressions:** freeze → `quitToTitle` → `startRun`:
   not paused, timers 0. Regression: ollie/bail timings unchanged, bike
   cadence scale unchanged, **ped gait speed unchanged** (`PED_TS`
   intact, K6) and ped freeze <2.5 m intact, procedural-fallback rigs
   (no `actions`) no-op with zero errors on every boundary.

Skipped: live-device run (CLOUD/LIGHT — no browser opened this pass);
three.js fade-interpolant behaviour of a paused fading-out prev action
(visually negligible at 0.15 s, flagged not modelled). Risk: `game.js`
line numbers drift fast in this tree — re-grep before implementing.

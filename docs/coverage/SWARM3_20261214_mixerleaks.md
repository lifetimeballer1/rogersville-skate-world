# SWARM3 — Animation-mixer paused-state leak audit (2026-12-14)

Scope: junction `midnight-manor/rogersville-world/` only, game HEAD
`93fc92e` (verified this pass: `git rev-parse --short HEAD` = `93fc92e`
"boss batch1…", and grep of `docs/coverage/` for `93fc92e`). Read-only
audit — no browser, no code edits; all snippets are proposals, NOT
applied. Trigger: clipreuse S5 (`SWARM3_20261214_clipreuse.md:205-206,238`
— `swapRiderVariant` preserves `time`/`timeScale` but not `paused`, and
falsy-`prevTS=0` drops a frozen scale), emotes G5 (timer drains behind
pause), photpose M6 (future photo freeze). All refs are `web/game.js`
at `93fc92e` unless noted.

## Verdict: PASS today (vacuous) — UNSAFE to land seek-holds without a central fix

There is **not one `action.paused` write in game code** (grep-verified,
§1). Nothing today can freeze a rider clip, so nothing today can leak a
freeze. Two leak classes are already live in milder form: (a) `timeScale=0`
(the bike's standstill cadence) is dropped by the rider swap, and (b)
every rig timer (`emoteT`, `bailT`, `ollieT`, `idleT`) plus the player
mixer itself drain behind pause/title/over because `frame()` calls
`tickPlayerAnimations(dt)` unconditionally while `update()` is
play-gated.

The moment clipreuse's `seekHold` (`action.time=t; action.paused=true`,
`clipreuse.md:70-80`) or a `paused=true` photo freeze lands, the current
code has **no unpause path except a cross-clip `reset()`**: `playClip`
no-ops on the same clip name and never touches `paused`, `setVeh` never
touches actions, `resumeGame` never touches the mixer, and
`swapRiderVariant` actively drops a preserved pause. A frozen rider
survives vehicle swap-back, restart from the same vehicle, and
charge→takeoff — frozen forever until an unrelated clip switch happens
to reset it. Fix order: S1–S3 below (three small central changes) before
or with the first seek-hold, not after.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Seek-hold | Proposed freeze: `playClip(rig,name)` then `action.time=t; action.paused=true` (clipreuse §3). Does not exist yet. |
| No-op trap | `playClip` returns early when `currentAnim===name` (`:1156`) without touching `paused`/`timeScale`/`time` — a same-clip paused action stays paused through every "play it again" call. |
| reset() | three.js `AnimationAction.reset()` (`three.module.js:50350-50361`): `paused=false, enabled=true, time=0`, stops fade/warp — but does **not** restore `timeScale=1`. The only de-pause mechanism game code ever triggers, via cross-clip `playClip` (`:1158`). |
| Timer drain | `emoteT/bailT/ollieT/idleT` decrement + `mixer.update(dt)` run in every mode because `frame()` calls the tick unconditionally (`:6923`) while `update()` early-returns off-play (`:6156-6159`). |
| Virtual pause | `timeScale=0` with `paused=false`: the bike at standstill (`setEffectiveTimeScale(0)`, `:1491-1492`). Frozen pose today without the `paused` flag — and mishandled by the swap's truthy check (L2). |
| Skip-update freeze | Freeze by not calling `mixer.update` (peds `:2038-2042`; photpose's timer-skip design). No `paused` write → no paused-leak class. The safe pattern already in the codebase (§3.7). |

## 1. Write-site inventory (grep-verified at `93fc92e`)

### 1.1 `action.paused` writes — game code: **zero**

| Site | Kind |
|---|---|
| `web/game.js` | **none.** `grep '\.paused'` over `web/game.js` matches only `state.mode='paused'` strings (`:2793-2797,:5982,:5989`). |
| `three.module.js:50352` (`reset()`) | internal: `paused=false` (+`enabled=true,time=0`). Vendored — never edit; reachable only via `playClip:1158` cross-clip or `stop()` (game never calls `stop()`). |
| `three.module.js:50786,50837` (`_update`, finished+`clampWhenFinished`) | internal: `paused=true`. Unreachable today: game never sets `clampWhenFinished` (default false) and every action is `LoopRepeat,Infinity` (`:982` rider, `:2004` ped), which never "finishes". Becomes live if emotes-M7's proposed `LoopOnce` emotes land — see L1/R7. |
| `three.module.js:50480` (`setEffectiveTimeScale`) | reads `paused`: `_effectiveTimeScale = paused ? 0 : timeScale`. A `timeScale` write on a paused action is stored but has **zero effect** until unpaused — the key interaction in R4. |

`mixer.timeScale`: never written by game code (three default 1.0,
`three.module.js:50972`). No `mixer.stopAllAction()` except the rider
swap's old-mixer teardown (`:1183`, caught).

### 1.2 `timeScale` / `time` writes — game code (complete list)

| Site | Write | Notes |
|---|---|---|
| `:1195` `swapRiderVariant` | `if (prevTS) action.timeScale = prevTS` (read `:1182`) | **truthy check drops `0`** — the one live bug-pattern (L2). `action.time = prevTime` unconditional (`:1194`). `paused` never read or copied. |
| `:1473` ollie takeoff | `oa.timeScale = 1.0 / rig.ollieT` | only skate writer; same-tick after `playClip('SkateOllie')` (`:1471`). |
| `:1492` bike, every tick | `action.setEffectiveTimeScale(effV * BIKE_TS_PER_V)`, `effV=max(v, gas?1.6:0)` (`:1491`) | per-frame rewrite = self-healing; `effV=0` at standstill = virtual pause. |
| `:2005-2006` ped build | `action.timeScale = PED_TS; action.time = rand` | once at spawn; never touched again. |
| `:1158` (via `reset()`) | `time=0, paused=false` — **timeScale untouched** | stale scale survives every clip switch; harmless today only because `:1473`/`:1492` rewrite same-tick and skate/car locomotion actions are never scaled. |

### 1.3 Mixer construction + `mixer.update` call sites (complete)

Construction: rider `new THREE.AnimationMixer(riderClone)` (`:978`) in
`buildGlbRider`, actions cached per clip name, all
`LoopRepeat,Infinity` (`:980-984`), fresh defaults `paused=false,
timeScale=1`. Ped mixer (`:2002-2007`). Procedural rigs: `mixer=null`
(`:1096-1109`) — every freeze path must no-op there (`:1439` guard).

Player-rig updates — all inside `tickPlayerAnimations` (`:1437-1498`),
guard `!rig || !rig.mixer || dt <= 0` (`:1439`):

| Site | Branch | Timer drained in same branch |
|---|---|---|
| `:1448` | emote hold, early-return | `emoteT -= dt` (`:1447`) |
| `:1456` | pendingVictory fired, early-return | (via `startEmote`) |
| `:1463` | skate bail hold, early-return | `bailT -= dt` (`:1460`) |
| `:1497` | fall-through (all locomotion) | `ollieT` (`:1477`), `idleT` (`:1481`) |

Sole caller: `frame()` — `tickPlayerAnimations(dt)` at `:6923`,
**unconditional** (loading/title/play/paused/over), `dt` real elapsed
capped 0.05 s (`:6915`). Contrast `updatePedestrians(dt)` (`:2042` ped
update): called from `update()` (`:6488`), which returns early when
`state.mode !== 'play'` (`:6156-6159`, also zeroing `player.v`) — peds
freeze correctly in pause; the player rig does not.

`playClip` (`:1154-1164`) full semantics: no-op if `!next ||`
`currentAnim===name` (`:1156`); else `reset()` + weight 1 + `play()` +
0.15 s crossfade from prev (`:1158-1162`), `currentAnim=name`. Prev is
faded, never stopped — it stays scheduled at weight 0 (`LoopRepeat`
forever) until a later `reset()` on re-entry. No caller branch
re-checks `paused` after `playClip` anywhere (there is no `paused`).

## 2. Per-transition matrix

Columns: state touched today · leak today · leak once seek-hold (or any
`paused=true`) lands · self-heal?

### 2.1 Vehicle swap — `setVeh` (`:3931-3966`)

Clears trick/air/manual/charge (`:3940-3954`) and, all rigs,
`emoteT=0; pendingVictory=false` + visibility (`:3955-3959`). Does
**not** touch: `actions`, `currentAnim`, `paused`, `timeScale`, nor
`bailT/ollieT/idleT` on any rig. Reachable in every mode: keys `1-5`/
Shift+digits (`:3979-3989`, no mode gate), `[data-v]` buttons incl.
pause menu (`:4036-4038`).

- **Today:** no paused leak (vacuous). Live minor leaks: `bailT` set on
  the skate rig (`:5427`) never drains while another rig is current
  (tick reads only `rigs[player.vehType]`, `:1438`) — swap
  skate→car→skate within the window resumes a stale Bail hold whose
  `currentAnim` is still `'Bail'` (L3). `timeScale` side is safe:
  bike rewrites per tick (`:1492`), ollie rewrites on takeoff (`:1473`).
- **With seek-hold:** **fatal latent.** Swap away from a seek-paused
  rig (parked `CarDrive`, coast `BikePedal`): the frozen action stays
  on the hidden rig. Swap back: tick calls `playClip(rig,'CarDrive')`
  → no-op trap (currentAnim unchanged — `setVeh` never clears it) →
  `paused` never cleared, and the `CarDrive` branch (`:1495`) has no
  unpause → **driver statue while driving**, until an emote/bail
  cross-clip reset coincidentally fires. Cars have no per-frame
  `timeScale` rewrite to mask it; bikes survive only because `:1492`
  rewrites the scale — but on a paused action that write is inert
  (`three.module.js:50480`), so bikes freeze too.
- **Self-heal:** none for cars; bike only if the freeze branch itself
  re-seeks/releases per frame (predicate rows, clipreuse §3) — the
  `setVeh` path alone never releases.

### 2.2 Rider-variant swap — `swapRiderVariant` (`:1173-1203`; clipreuse S5)

Stops old mixer (`:1183`), rebuilds rider+mixer+actions fresh
(`buildGlbRider`, `:1185`), restores by name: `playClip` then
`action.time = prevTime` and `if (prevTS) action.timeScale = prevTS`
(`:1191-1196`). `paused`, `enabled`, fade state: dropped (fresh action
via `reset()` is `paused=false`). Timers on the rig (`emoteT`,
`bailT`, `ollieT`, `idleT`) survive by design (`:1169-1170`). Reachable
in pause (menu buttons `:1230`) and play (rider keys `:3990-3992`, no
mode gate).

- **Today:** the **one live leak-shape bug**: `prevTS=0` (bike
  standstill virtual pause, `:1492`) is falsy → new `BikePedal` plays
  at 1× until the next tick's `:1492` rewrite — one frame of pedalling
  at standstill, visible in side view (L2). Skate/car scales are never
  0/scaled, so today it's bike-only and self-healing.
- **With seek-hold:** exactly clipreuse's S5/R3: swap mid-air/mid-coast
  (bike freeze), parked (car freeze), or charge-scrub (skate) → new
  rider **plays** the clip from `prevTime` at `prevTS` (or 1× if 0)
  instead of holding the seek — pedals spin frozen feet, parked driver
  breathes. If the swapped-in variant lacked the clip,
  `currentAnim=null` (`:1190`) and the tick re-selects next frame;
  `emoteT>0` still early-returns on an empty mixer until it drains
  (emotes G5 latent, parity holds today).
- **Self-heal:** per-frame predicate seek re-applies the pause next
  tick — *if* landing behind pause is also fixed (S3): swaps from the
  pause menu currently tick behind pause, so re-seek timing is
  racy today.

### 2.3 Emote start / cancel (`:1418-1430`, tick `:1443-1451`)

`startEmote`: guards (`:1420-1421`) → `playClip` → `emoteName`,
`emoteT=EMOTE_DUR` (`:1422-1424`). `cancelEmote` (`:1427-1430`, drive
keys/pad `:3978,:4019`), tick trick-cancel (`:1444-1445`), and the
three direct writes (`setVeh:3956`, `bail:5424`, `startRun:5823`) set
`emoteT=0` only — none touches actions. Resume is next tick's
fall-through selection (`:1458+`).

- **Today:** no paused leak (no paused writes). Same-name re-tap is the
  playClip no-op + `emoteT` reset (`:1424`) = infinite Wave (emotes G2)
  — cosmetic, documented.
- **With seek-hold:** emote start cross-clips away from a seek-paused
  locomotion action (`reset()` unpauses the *emote*, faded prev stays
  paused at weight 0 — harmless). Emote end: `playClip(locomotion)`
  cross-clip `reset()` → `time=0, paused=false`, stale `timeScale`
  (reset doesn't restore it, §1.2) for one tick-frame until `:1492`
  (bike) rewrites — but the coast/parked freeze must then re-seek
  **after** `playClip` in the same tick (clipreuse `seekHold` order,
  R6 there). Edge-triggered "seek on entry only" designs leak here:
  coast-resume pedals live until the next entry edge. Also, same-emote
  re-tap during a future paused emote: no-op trap keeps it paused —
  correct for a hold, wrong for a replay (see photo, §2.5).
- **Bail-during-emote** is covered at `bail()` (`:5424` clears
  `emoteT`/`pendingVictory`; skate `playClip('Bail')` cross-fades the
  emote out).

### 2.4 Bail (`bail()` `:5407-5429`; tick hold `:1459-1465`)

Clears emote on current rig (`:5424`); skate-only
`playClip('Bail')` + `bailT=1.2` (`:5425-5428`). Tick skate branch
holds Bail, draining `bailT` (`:1460`) — **no mode gate**: drains and
advances the mixer behind pause/title/over (§1.3). Callers: bad
landing (`:5458`), manual pitch, collisions — all inside `update()`
(play-only), but the *hold* runs in every mode.

- **Today:** entry is safe (cross-clip `reset()` unpauses Bail;
  missing-clip guard falls through to locomotion selection). Expiry
  fall-through cross-clips back — safe. Leaks: pause mid-bail burns
  the 1.2 s behind the menu (mixer animates visibly behind the pause
  panel, `renderer.render` still runs `:6930`); `setVeh` mid-bail
  strands `bailT` on the old rig (§2.1/L3). Bike/car bail today plays
  no clip and sets no `bailT` — `BikePedal` at `effV` floor 1.6 if gas
  held (`:1491`), no animation integrity issue.
- **With seek-hold / clipreuse bail-widening (S3):** bail *entry*
  always cross-clips (`Bail` from skate/bike, parked-freeze seek for
  cars) so prior pauses are superseded — safe **provided** the car
  freeze is a per-tick seek (re-applied each tick while `bailT>0`),
  not a one-shot pause in `bail()`. Expiry → parked/coast row must
  re-seek same-tick as §2.3. Bail during a seek-paused `BikePedal`:
  prev fades out paused — fine.

### 2.5 Photo freeze — future (photpose M6 design)

Current photo mode is HUD-hide only (`setPhotoMode :5314-5320`); no
freeze exists. `saveShot` renders on demand without touching the mixer
(`:5329-5331`), so either freeze flavour captures the last pose.

- **Photpose's chosen design (timer+mixer skip, no `paused` write)** —
  `poseHold` branch returns before `:1447` drain and `:1448` update
  (photpose §3.2): **inherits none of this audit's paused leaks.** Its
  own risk is flag-clearing at five sites (tick cancel, `cancelEmote`,
  `:3956`, `:5424`, `:5823` — photpose §0.2/§4.1); a missed clear
  sticks `poseHold` but `emoteT>0` still gates the branch, so
  locomotion resumes and only a *new* emote freezes instantly.
- **If instead implemented as `action.paused=true`** (shorter-looking):
  inherits every row above — exit-photo release must be added to
  `setPhotoMode(false)`'s loop, pause-from-photo reaches it only via
  `pauseGame→clearTransientOverlays→setPhotoMode(false)` (`:5971,5976`),
  vehicle swap-back no-ops it frozen, rider swap drops it mid-shoot,
  and same-emote re-tap can't unpause (no-op trap). **Recommendation:
  never use `paused=true` for photo; keep skip-update (L-slice).**
  Pause-from-photo today additionally drains `emoteT` behind pause
  either way until S3 lands.

### 2.6 Pause menu, resume, restart, quit

`pauseGame` (`:5976-5986`): `clearTransientOverlays` (photo/build off,
input zeroed `:5970-5974`), `mode='paused'`, panel open. **No mixer,
action, or timer touch.** `resumeGame` (`:5988-6006`): mode + screens
only — no unpause, no re-sync, no timer restore. `startRun` (`:5799+`):
clears `emoteT/pendingVictory` all rigs (`:5823`), then `setVeh`
(`:5847`) — `currentAnim`, `paused`, `timeScale`, `bailT`, `ollieT`
all survive a restart. `quitToTitle` (`:6008-6026`) / `finishRun`
(`:6028+`): no rig reset at all. `document.hidden` auto-pause
(`:4080`) hits the same path.

- **Today:** timer drain behind pause (emphasised in emotes G5 —
  contradicts the `:1411-1412` "never jumps across a pause" comment);
  on title/over the tick also keeps selecting clips and advancing
  mixers behind overlays (wasted work, pose drift). Restart into the
  same vehicle+clip is a `playClip` no-op — harmless today because
  nothing is paused and scales self-rewrite.
- **With seek-hold:** resume is the trap's other jaw. Pause during a
  coast-freeze: tick keeps running selection behind pause; on resume
  the first tick re-derives from the live predicate — **safe iff the
  freeze is a per-frame predicate seek** (re-applied after `playClip`
  every tick). Restart-from-parked-freeze into the same car:
  `playClip('CarDrive')` no-op → frozen driver in the new run (R2).
  Pause-menu vehicle/rider swaps (§2.1/§2.2 entry points) mutate rigs
  mid-pause while the tick drains — compounding, though S3's gate
  makes resume-tick re-derivation authoritative.

### 2.7 Pedestrians — the control case

Own mixer/action (`:2002-2007`), `LoopRepeat`, `timeScale=PED_TS` set
once, never paused, never swapped. Freeze = skip `mixer.update` while
player within 2.5 m (`:2038-2042`), and the whole system is inside
play-gated `update()` (`:6488` ⇒ `:6156`). No emote/bail/swap/photo
path touches peds. **Verdict: correct pattern, already shipped** —
skip-update + caller gating, zero `paused` writes.

## 3. Leak scenarios, ranked (today vs latent)

| # | Scenario | Today | With seek-hold | Severity |
|---|---|---|---|---|
| R1 | Vehicle swap-back to a seek-paused rig: `playClip` no-op trap keeps `paused=true` forever (cars: no rewrite at all; bikes: `:1492` write inert while paused) | — (no paused writes) | **Frozen rider, no recovery** short of emote/bail cross-clip | **Critical-latent.** Fix: S1 (+S4 backstop) |
| R2 | Restart (`startRun`) into same vehicle from parked/coast freeze: `currentAnim`+`paused` survive (`:5823` clears timers only) | — | Frozen driver/pedals from frame 1 of new run | **Critical-latent.** Fix: S1+S4 |
| R3 | Charge-seek → takeoff: `SkateOllie` already current+paused, `playClip` no-op (`:1471`), `:1473` scale write inert while paused → ollie pose frozen mid-air until `ollieT` expiry cross-clips to Glide (clipreuse R2, with the paused dimension it is fatal, not just mistimed) | — (no charge seek yet) | Broken ollie from any charged jump | **High-latent.** Fix: S1 (unpause-on-noop) or explicit `oa.reset()` on takeoff edge |
| R4 | Bike pedal-live after coast-freeze via emote/bail end: `setEffectiveTimeScale` written but `_effectiveTimeScale=0` while `paused` (`three:50480`) if release relies on the scale write alone | — | Bike never pedals again until a cross-clip reset | **High-latent.** Fix: per-frame seek rows must `paused=false` explicitly on pedal-live entry (M1 `releaseHold`) |
| R5 | Rider swap mid-freeze drops `paused` (and `prevTS=0`): clip plays from seek time at 1×/prevTS (clipreuse S5/R3) | L2 below (1-frame, bike standstill only) | Pedalling in air / breathing parked driver after a pause-menu rider tap | **High-latent, tiny fix.** S2 |
| R6 | Edge-triggered (not per-frame) freeze re-seek after emote/bail ends frozen-clip-resumed locomotion plays live while coasting/parked | — | Wrong-but-moving rider; self-inflicted by spec choice | Medium — mandate per-frame predicate seeks (clipreuse §3 order) |
| R7 | Emotes-M7 `LoopOnce`+finish: three internal `paused=true` on finish (`three:50786,50837`); same-name replay no-ops → stuck at end frame, `startEmote` still returns true (`:1425`) | — (LoopRepeat forever today) | Dead replay / silent stick | Medium-latent. L1 |
| R8 | Photo freeze via `paused=true` instead of photpose's skip-update: inherits R1/R2/R5 + needs release at every exit (§2.5) | — (no photo freeze) | Stuck pose across swaps/pauses | Medium — avoided by design choice (L2-slice note) |
| L1 | **Timer+mixer drain behind pause/title/over** (`:6923` unconditional; `emoteT:1447`, `bailT:1460`, `ollieT:1477`, `idleT:1481` all drain; poses advance behind overlays) | **Live** (emotes G5) | Same, plus racy re-seek during pause-menu swaps | Medium-live. S3 |
| L2 | Rider swap drops `prevTS=0`: bike standstill pedal at 1× for one tick (`:1195` truthy) | **Live, bike-only, self-heals** | Same for any 0-scaled freeze | Low-live. S2 |
| L3 | Stale `bailT`/`ollieT` across `setVeh` (per-rig timers, tick only drains current rig `:1438`): swap away/back resumes stale Bail hold; `ollieT>0` on return decrements without clip selection (`:1476-1485` skipped) — visually benign today | **Live-latent** (bailT skate-only) | Worse with bail-widening (all categories carry `bailT`) | Low. S4 |

Answer to the brief's question, per surface: **vehicle swap** — safe
today, fatal-latent (R1). **Emote cancel** — safe today; latent only
as R4/R6 ordering hazards. **Bail** — safe entry today (cross-clip
reset), drains behind pause (L1), strands `bailT` on swap (L3).
**Photo freeze (future)** — safe *iff* photpose's skip-update design;
unsafe if done via `paused=true` (R8). **Pause menu** — timers drain
today (L1); resume/restart are the missing reset sites (R2).

## 4. Hardening slices (proposed, NOT applied)

### S — prerequisite fixes (land before/with first seek-hold)

1. **S1 — central `playClip` unpause (the one-line heart).** On the
   same-clip no-op path, unpause instead of returning bare:
   `if (!next) return; if (rig.currentAnim===name) { next.paused=false; return; }`
   (`:1156`). Add `next.timeScale = 1` on the cross-clip path after
   `reset()` (kills stale-scale §1.2; every current caller rewrites
   scale same-tick where it needs non-1: `:1473`, `:1492`; seek rows
   set `paused` *after* `playClip`, so per-tick seeks still hold).
   No caller today depends on paused-persistence (zero paused writes),
   so this is behaviour-neutral today and closes R1/R2/R3/R4 by
   construction. Document the contract at `:1154`: "playClip always
   leaves the named action unpaused; freeze callers pause after it,
   every tick."
2. **S2 — rider-swap preservation (clipreuse S5, completed).** Capture
   `prevPaused` beside `prevTS` (`:1181-1182`); after restore set
   `action.paused = !!prevPaused` and replace the truthy check with
   `if (prevAction) action.timeScale = prevTS` (`:1195`) so `0`
   survives. Closes R5/L2. (With S1, order is still restore-after-
   `playClip`, so preserved pause re-applies.)
3. **S3 — tick mode gate (one decision for all rig timers, emotes M8).**
   In `tickPlayerAnimations` after the `:1439` guard:
   `if (state.mode !== 'play') { rig.mixer.update(0); return; }` —
   `update(0)` evaluates the current pose without advancing time or
   draining `emoteT/bailT/ollieT/idleT`. Closes L1, makes resume-tick
   re-derivation authoritative, and matches the ped precedent (§2.7).
   Coordinate title-screen look: pose freezes at last evaluated frame
   (acceptable; title is an overlay) — call it out in proof (§5.6).
4. **S4 — boundary timer clears.** Append `bailT=0; ollieT=0; idleT=0`
   to the existing all-rigs statements at `setVeh` (`:3956`) and
   `startRun` (`:5823`) — or fold into M2's helper and call it there.
   Closes L3, hardens R2.

### M — coherent pass (with clipreuse S1–S4 / photpose)

5. **M1 — `seekHold`/`releaseHold` pair next to `playClip`** (clipreuse
   §3 snippet, hardened): `releaseHold` sets `paused=false` **and**
   restores a sane scale (`timeScale=1`; bike pedal-live immediately
   rewrites via `:1492`, ollie takeoff does explicit `oa.reset()`+
   scale at `:1471-1473`). Freeze rows are per-frame predicate seeks
   (re-applied after `playClip` every tick) — never edge-triggered
   pauses (R4/R6).
6. **M2 — central boundary reset helper (yes, warranted — as backstop,
   not primary).** `resetPlayback(rig)`: for every action in
   `rig.actions`: `paused=false; timeScale=1` (not `time=0`, not
   `stop()` — pose continuity preserved; scales re-derive per tick).
   Call from `setVeh` (incoming rig), `startRun` (all rigs, `:5823`
   loop), `quitToTitle`/`finishRun`. **Not** from `resumeGame`:
   blanket-unpause on resume would break a still-valid coast/parked
   predicate for exactly one tick — invisible under per-frame seeks,
   but the predicate re-derivation (S3+M1) already self-heals resume,
   so keep resume clean and reserve the helper for hard boundaries
   where predicate re-derivation cannot be trusted (restart, swap).
   Primary defence remains S1+S3 (unpause-on-play + predicate ticks);
   M2 is belt-and-braces for paths that bypass `playClip` selection.
7. **M3 — probe seam** `__rsw.rigState()` (clipreuse S5, extended):
   per current rig `{currentAnim, paused, timeScale, time, emoteT,
   bailT, ollieT}` — prerequisite for §5 asserts. One getter, no
   gameplay surface.

### L — only if the triggering features land

8. **L1 — `LoopOnce` emotes (emotes M7)** only with same-name replay
   semantics in `startEmote`: if the emote action is finished
   (`time >= duration`) `reset()` it before/without relying on
   `playClip` (R7). S1's unpause alone replays nothing (no loop).
9. **L2 — photo freeze stays skip-update** (photpose §3.2); if a future
   pose-scrub needs `paused=true`+`action.time` control, route every
   exit (photo off, pause, cancel ×5 sites, vehicle/rider swap) through
   M1 `releaseHold` and add the §5 photo rows to the proof bar (R8).

## 5. Proof bar (headless probe + phone viewport; headless alone ≠ acceptance)

Zero console errors, clean HUD error line throughout. Probe:
`__rsw.rigState()` (M3) sampled per rig; fixture per row at 390×844.
Before/after asserts are on `paused/timeScale/time` + timers, not
screenshots alone; screenshots `mix_<scenario>_<view>.png` (chase +
side) for the visual rows.

1. **Vehicle swap-back (R1):** bike coasting (seek-hold landed) →
   `setVeh('car')` → drive → `setVeh('bike')` with gas: within 1 tick
   `BikePedal.paused===false`, `timeScale≈effV·BIKE_TS_PER_V`. Repeat
   parked-car → skate → car with gas: `CarDrive` playing, time
   advancing.
2. **Restart (R2):** parked car freeze → `startRun` same vehicle →
   frame 1: not paused; `bailT/ollieT/emoteT===0` all rigs (S4).
3. **Charge→takeoff (R3):** charged ollie from charge-seek: at takeoff
   `SkateOllie.paused===false`, `timeScale===1/ollieT`, `time` from ≈0.
4. **Rider swap mid-freeze (R5/L2):** bike coast-freeze and bike
   standstill virtual-pause → `swapRiderVariant` each variant: new
   action `paused` preserved, `timeScale===0` preserved (standstill),
   `time` within ±0.02 of pre-swap; resume gas → playing within 1 tick.
5. **Bail paths:** bail from seek-paused pedal; bail during emote;
   `setVeh` mid-bail → swap back after >1.2 s: no stale Bail hold
   (`bailT===0`, §2.1). Car bail (clipreuse S3): paused-seek held
   1.2 s, released on expiry to parked row.
6. **Pause invariance (L1):** start Wave (and separately mid-bail,
   mid-coast-freeze), pause 4 s (incl. `document.hidden` path),
   sample timers+`action.time` before/after: **unchanged**; resume →
   remainder plays. Title/over: rig pose frozen, no timer drift.
   Pause-menu vehicle + rider swaps while paused, then resume:
   predicate-correct playback within 1 tick (assert paused/scale).
7. **Emote interplay (R4/R6):** coast-freeze → Wave → expiry/cancel
   (drive key): pedal-live/coast predicate correct within 1 tick of
   `emoteT<=0` (probe), no live-pedal coast frame beyond the
   playClip-reset tick.
8. **Photo (photpose rows, R8 guard):** skip-update hold: two
   `saveShot`s 2 s apart byte-identical (stopped fixture); exit via
   photo-off, pause-from-photo, drive-cancel, `setVeh`, bail,
   `startRun` — each from a fresh hold: playback normal within 1 tick,
   `poseHold===false`. If L2 ever lands, same rows assert
   `paused===false` after each exit.
9. **Regression:** existing ollie/bail timings, bike cadence scale,
   ped gait freeze in/out of 2.5 m, procedural-fallback rigs (no
   mixer: all paths no-op, zero errors).

Skipped: live-device run (CLOUD/LIGHT — no browser opened); three.js
internal fade/weight behaviour of a paused fading-out prev action
(weight interpolant vs paused `_update` — visually negligible at
0.15 s, flagged not modelled). Risk: `game.js` line numbers drift
fast in this tree — re-grep `playClip|tickPlayerAnimations|
swapRiderVariant|setVeh|pauseGame|resumeGame` before implementing.

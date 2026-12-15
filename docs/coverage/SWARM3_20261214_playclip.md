# SWARM3 — `playClip` unpause-on-noop (S1) + swap preservation (S2) spec (2026-12-14)

Scope: junction `midnight-manor/rogersville-world/` only, game HEAD
`93fc92e` (verified this pass: `git rev-parse --short HEAD` = `93fc92e`
"boss batch1…"). CLOUD/LIGHT: no browser, **no code edits — every diff
snippet below is a proposal, NOT applied.** Narrowing of mixerleaks
S1/S2 (`SWARM3_20261214_mixerleaks.md:306-323`) + resetplay S1/S2
(`SWARM3_20261214_resetplay.md:201-230`); this doc is the diff-ready
`playClip` contract those slices assume. Line numbers drift fast —
re-grep `playClip|tickPlayerAnimations|swapRiderVariant` before patching.

## Verdict: SPEC READY — land S1+S2 before clipreuse `seekHold`

Today vacuous: grep-verified **zero `.paused` writes in `web/game.js`**
(all hits elsewhere are `state.mode='paused'` strings; no `resetPlayback`
or `seekHold` symbol exists). Nothing can freeze a clip yet, so nothing
leaks — until clipreuse's `seekHold` (`action.time=t; action.paused=true`
after `playClip`, `SWARM3_20261214_clipreuse.md:70-76`) lands. The moment
it does, `playClip:1156` is a trap with **no recovery except a coincidental
cross-clip `reset()`**: same-clip calls (vehicle swap-back tick, restart
tick, ollie takeoff) return bare and never clear `paused`; the bike's
per-frame scale write (`:1492`) is inert while paused
(`three.module.js:50480`), and the car branch (`:1495`) has no writer at
all. S1 (unpause-on-noop + neutral scale on cross-clip) closes that by
construction and is behaviour-neutral today; S2 completes the rider swap
so a preserved hold (and `timeScale=0`) survives a variant rebuild
instead of being dropped. Both are prerequisite, not follow-up, to
clipreuse. resetplay's S3/S4/M2 are **not** this slice (§5).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Seek-hold | Proposed caller freeze *after* `playClip`, same tick: `a.time=t; a.paused=true`, re-applied per frame while the predicate holds (clipreuse §3). Does not exist yet. |
| No-op trap | `playClip` early-return at `:1156` when `currentAnim===name`, touching neither `paused` nor `timeScale` — a same-clip paused action survives every "play it again" call. |
| reset() semantics | three `AnimationAction.reset()` (`three.module.js:50350-50361`): `paused=false, enabled=true, time=0`, stops fade/warp — does **not** restore `timeScale=1`. Reached only via cross-clip `playClip:1158`. |
| Neutral scale | S1's cross-clip rule: entry to a clip starts at `timeScale=1` regardless of that action's previous life; same-tick writers overwrite where a clip needs non-1. |
| Virtual pause | `timeScale=0, paused=false`: bike standstill via `setEffectiveTimeScale(0)` (`:1491-1492`). Independent of `paused` — S2 must preserve both separately. |
| Swap preservation (S2) | `swapRiderVariant` carries `prevPaused` + `prevTS` (incl. `0`) across the mixer rebuild, restored *after* `playClip` overwrites them with neutral defaults. |

## 1. `playClip` audit (HEAD `93fc92e`, `web/game.js`)

### 1.1 Semantics today (`:1154-1164`)

```js
function playClip(rig, name) {
  const next = rig.actions && rig.actions[name];
  if (!next || rig.currentAnim === name) return;          // :1155-1156
  const prev = rig.currentAnim ? rig.actions[rig.currentAnim] : null; // :1157
  next.reset();                                           // :1158
  next.setEffectiveWeight(1);                             // :1159
  if (prev && prev !== next) next.fadeIn(0.15);           // :1160
  next.play();                                            // :1161
  if (prev && prev !== next) prev.fadeOut(0.15);          // :1162
  rig.currentAnim = name;                                 // :1163
}
```

| Path | Today | Consequence once seek-hold lands |
|---|---|---|
| Missing clip / no `actions` (`:1155`) | Bare return; `currentAnim` unchanged | Correct — procedural rigs (`mixer=null`, tick guard `:1439`) and absent clips no-op. S1 must not disturb this guard's `!next` half. |
| Same clip (`:1156`) | Bare return — `paused`, `timeScale`, `time` all untouched | **Trap.** Swap-back (`setVeh:3931-3966` clears `emoteT` only, loop `:3955-3959`; never touches `currentAnim`/actions), restart (`startRun` loop, resetplay T11), and takeoff (`:1471`) all re-select the clip the rig already has → stays paused forever short of a cross-clip. |
| Cross-clip (`:1158-1163`) | `reset()` → weight 1 → `play()` + 0.15 s fade from prev | Unpauses via `reset()`, but **stale `timeScale` survives** (`reset()` never writes it) until a same-tick writer rewrites. Prev is faded to weight 0, never stopped/paused — a seek-paused prev stays paused at weight 0, harmless. |

### 1.2 `reset()` and the paused-scale interaction (vendored three, never edit)

- `three.module.js:50350-50361`: `paused=false` (`:50352`), `enabled=true`,
  `time=0` (`:50355`), `stopFading().stopWarping()`. **No `timeScale`
  write** — the gap S1's neutral-scale line fills.
- `three.module.js:50477-50484` (`setEffectiveTimeScale`):
  `_effectiveTimeScale = paused ? 0 : timeScale` (`:50480`). A scale write
  on a paused action is stored but has zero effect until unpaused — why
  bike `:1492` and ollie `:1473` writes cannot self-heal a paused action,
  and why S1's unpause must run *before* them (tick order already does:
  `:1488` before `:1492`, `:1471` before `:1473`).

### 1.3 Callers + `timeScale` writers (complete grep inventory)

Callers of `playClip` (all player-rig; peds never call it — §4):
swap restore `:1192`, emote start `:1422`, ollie takeoff `:1471`, skate
locomotion `:1483-1485`, bike `:1488`, car `:1495`, bail `:5426`.
Every tick for bike/car — the no-op path is the hot path, which is why
S1's no-op fix must be minimal (§2).

`timeScale` writers in game code: ollie takeoff `:1473`
(`oa.timeScale = 1.0/ollieT`, same tick after `:1471`), bike every tick
`:1492` (`setEffectiveTimeScale(effV * BIKE_TS_PER_V)`, after `:1488`),
rider-swap restore `:1195`, ped spawn `:2005` (`PED_TS`, §4). **No caller
depends on a scale surviving a cross-clip entry** — every non-1 need
rewrites same-tick after `playClip`. That fact is what makes the neutral
rule safe (§2.2).

## 2. S1 spec — unpause-on-noop + neutral cross-clip scale

Contract sentence to paste at `:1154` (resetplay §2.3):
**"`playClip` always leaves the named action unpaused at neutral scale;
freeze callers pause after it, every tick."**

```js
function playClip(rig, name) {
  const next = rig.actions && rig.actions[name];
  if (!next) return;
  if (rig.currentAnim === name) { next.paused = false; return; } // S1: escape the no-op trap
  const prev = rig.currentAnim ? rig.actions[rig.currentAnim] : null;
  next.reset();
  next.timeScale = 1; // S1: reset() does not restore scale (three:50350-50361)
  next.setEffectiveWeight(1);
  /* …unchanged :1160-1163… */
}
```

### 2.1 Placement rules (the diff is two lines; placement is the spec)

| Path | S1 writes | Explicitly does NOT | Why |
|---|---|---|---|
| Same-clip no-op | `next.paused = false` only, before return | `timeScale=1`, `time=0`, `reset()` | Runs every tick (bike `:1488`, car `:1495`). Scale owners rewrite right after in the same tick (bike `:1492`, ollie `:1473`) and must stay authoritative — touching TS here is redundant at best and fights a future charge-scrub scale at worst. Preserving `time` keeps emote/bail pose continuity. Unpause alone closes swap-back/restart/takeoff. |
| Cross-clip | `reset()` then `timeScale = 1` then weight/fade/play | anything else | Neutral base (§2.2). Order vs `reset()` is functionally free (`reset()` never writes TS) — after it reads as the contract. Direct assignment matches house style (`:1473`, `:2005`); warping is never used, so `setEffectiveTimeScale(1)` buys nothing. |
| Missing clip | nothing (unchanged `!next` return) | `currentAnim` clear | Existing guard semantics; tick re-selects next frame. |

**Forbidden variants:** unpausing in callers instead of `playClip`
(misses the car branch, which has no writer); unpause *after* the
`currentAnim` assignment on the cross-clip path only (leaves the trap —
the trap is the no-op path); `next.reset()` on the no-op path (zeroes
`time` every tick → bike/car clips restart each frame).

### 2.2 TS-neutral cross-clip rule — justification and limits

Entry via cross-clip starts at `timeScale=1` irrespective of the action's
previous life (bike-scaled, ollie-scaled, seek-held). Honest scope: this
is **invariant hygiene, neutral today** — bike and ollie entries rewrite
same-tick before `mixer.update(dt)` (`:1497`), and emote/bail/skate/car
actions are never scaled, so no visible frame changes. It earns its line
by killing the stale-scale class for any future writer (charge scrub,
pedal-live release) and by making "leaves at neutral scale" true without
exceptions. It does **not** fix `LoopOnce`-emote finish-pause replay
(three internally pauses finished once-clips; unpause ≠ replay — out of
scope, mixerleaks L1).

### 2.3 Ordering vs seek-hold callers

Seek-hold is `playClip(rig,name); a.time=t; a.paused=true` **per tick**
(clipreuse `seekHold:70-76`). S1's unpause firing first every tick is
correct and intended: the predicate re-pauses after it in the same tick,
invisible. Corollary patchers must not miss: a one-shot (edge-triggered)
pause followed by same-clip `playClip` calls will be unpaused by S1 —
by design. Freeze rows are per-frame predicate seeks, never edge
pauses; pedal-live/drive exits rely on S1 (or explicit
`releaseHold`) rather than on their `:1492` scale write alone.

## 3. S2 spec — rider-swap paused + TS=0 preservation

`swapRiderVariant:1173-1203` rebuilds rider+mixer+actions fresh
(`buildGlbRider:1185`, fresh actions `paused=false,timeScale=1`,
`LoopRepeat,Infinity :982`), so any hold on the old action dies at
teardown unless carried across explicitly. Today it carries `time`
(`:1194`) and `timeScale` *if truthy* (`:1195` — drops `0`, the one live
bug: bike standstill pedals one frame at 1×) and never reads `paused`.

```js
// capture, beside prevTS at :1182 — BEFORE stopAllAction teardown :1183
const prevPaused = prevAction ? prevAction.paused : false;
/* …rebuild unchanged (:1183-1190; currentAnim=null at :1190)… */
if (prevAnim && built.actions[prevAnim]) {
  playClip(rig, prevAnim);                    // S1: reset()+TS=1+unpause (cross-clip, currentAnim was nulled)
  const action = built.actions[prevAnim];
  action.time = prevTime;                     // existing :1194
  if (prevAction) action.timeScale = prevTS;  // was `if (prevTS)` — drops 0 (live L2)
  action.paused = !!prevPaused;               // S2: hold survives the rebuild
}
```

Precedence is the point: because `:1190` nulls `currentAnim`, the inner
`playClip` is cross-clip, so S1 neutralizes first and S2's restore —
placed **after** it — overwrites with the preserved values. Restore
before `playClip` would be silently erased by S1; that ordering trap is
the main patcher risk (§6). `paused` and `timeScale` restore
independently: seek-hold (`paused=true`, any TS) and virtual pause
(`paused=false`, TS=0) must both survive verbatim — never collapse into
one "frozen" boolean. Missing-clip edge unchanged: branch `:1191` false,
`currentAnim=null`, preserved values die with the absent clip — correct.

## 4. Ped parity (control case — untouched by S1/S2)

Peds are the shipped proof of the safe pattern; S1/S2 converge the rider
toward it with one deliberate exception:

| Ped property (today) | Rider parity under S1/S2 |
|---|---|
| Own mixer/action (`:2002-2007`), played once, `timeScale=PED_TS` set once (`:2005`), never re-selected, never swapped | Rider re-selects every tick — hence S1 owns unpause-on-select. `playClip` is player-rig-only (callers §1.3); ped actions are never in `rig.actions` and never pass through it. |
| Freeze-by-skip: `mixer.update(dt)` skipped while player <2.5 m (`:2038-2042`); zero `paused` writes; caller play-gated (`:6488`) | Deliberate exception: seek-hold needs `paused=true` for pose-scrub, which peds never do. S1/S2 are the unpause discipline that exception requires; peds need none. |
| No swap/resume/quit logic anywhere | S2's preservation is rider-only; no ped path gains logic. |

**Warning:** never generalize S1's neutral-scale rule beyond `playClip`.
Applied to a ped action it would reset `PED_TS≈1.77` → 1 and slow gait
~44%. Scope is `rig.actions` player actions only.

## 5. Slice order (before clipreuse)

1. **S1** (`playClip`, §2) — two lines, neutral today (zero paused
   writes; TS writers rewrite same-tick). Land alone if necessary.
2. **S2** (swap preservation, §3) — fixes live L2 (standstill frame) and
   completes clipreuse S5; meaningless-but-harmless before seek-hold,
   essential the tick seek-hold lands.
3. **Then clipreuse `seekHold`** may land: its per-tick
   playClip-then-pause order (§2.3) now has a safe `playClip` beneath it.

Out of scope here (resetplay owns them; none blocks S1/S2): S3 tick
mode gate (timer drain behind pause — live L1), S4 boundary timer
clears, M2 `resetPlayback` hard-boundary backstop. S1+S2 are verifiable
today by probe-forcing `paused=true` (§7), so they need not wait for
seek-hold to exist — which is precisely why they go first.

## 6. Top risks

| # | Risk | Severity | Mitigation in spec |
|---|---|---|---|
| K1 | **Swap-back frozen rider** — seek-paused rig hidden by `setVeh`, swapped back: no-op trap (cars: no writer; bike: `:1492` inert while paused, `three:50480`) | Critical-latent | S1 no-op unpause; proof §7.1 gates landing |
| K2 | **Restart-into-freeze / charge→takeoff** — same-vehicle `startRun`, `:1471` after charge-seek: same trap, `:1473` write inert | High-latent | S1 (unpause order precedes both writers in tick) |
| K3 | **Patcher misplacement** — TS=1 on no-op path; `reset()` on no-op; S2 restore before `playClip`; `if (prevTS)` kept | High (process) | §2.1 forbidden-variant table; §3 precedence note; snippets show exact anchors |
| K4 | **Edge-triggered pause** by a future freeze caller, silently unpaused by S1 next tick | Medium | §2.3 corollary: per-frame predicate seeks only |
| K5 | **Ped collateral** — neutral rule generalized beyond `playClip` resets `PED_TS`→1 | Medium (process) | §4 scope warning; ped regression §7.3 |
| K6 | **Overclaim on LoopOnce emotes** — internal finish-pause ≠ replayable by unpause | Medium-latent | §2.2 explicit non-goal |
| K7 | **Line drift** at `93fc92e` anchors | Low | Re-grep symbols before patching (header) |

## 7. Proof bar (probe + phone 390×844; headless alone ≠ acceptance)

Prerequisite: mixerleaks M3 probe seam `__rsw.rigState()` (per current
rig `{currentAnim,paused,timeScale,time}`) or equivalent direct action
inspection. Until seek-hold exists, force the fixture by setting
`paused=true` on the current action in the probe — S1/S2 are neutral
today, so forced-pause rows are the honest before/after. Zero console
errors throughout; screenshots chase+side for visual rows.

1. **Swap-back frozen rider (primary, K1) — must fail on HEAD, pass after S1:**
   force `BikePedal.paused=true` (coast) → `setVeh('car')`, drive 2 s →
   `setVeh('bike')` with gas held. Within 1 tick: `paused===false`,
   `timeScale≈effV·BIKE_TS_PER_V`, `time` advancing. Repeat parked-car
   (`CarDrive` paused) → skate → car with gas: `CarDrive` playing, time
   advancing. (After S2-only/reverted-S1 probe builds this row must
   still fail — M2 backstop is resetplay's slice, not this one's claim.)
2. **Same-clip siblings (K2):** restart same vehicle from forced-pause →
   frame 1 not paused. Charge-seek fixture (`SkateOllie` current+paused)
   → takeoff edge: `paused===false`, `timeScale===1/ollieT` (`:1473`
   now effective). Cross-clip neutral (direct probe):
   `rig.actions.BikePedal.timeScale=2.5` → cross-clip via emote/bail →
   target action `timeScale===1` before any same-tick writer.
3. **Swap preservation (S2):** forced seek-hold (`paused=true`) and
   separately bike standstill virtual pause (`timeScale=0,paused=false`)
   → `swapRiderVariant` each variant: `paused` preserved *as set*,
   `timeScale===0` preserved in the virtual case, `time` within ±0.02 s;
   gas → playing within 1 tick. Missing-clip variant: no error,
   tick re-selects.
4. **Regressions:** ollie/bail timings unchanged; bike cadence scale
   unchanged; emote same-name re-tap unchanged (`startEmote:1422,1424`);
   **ped gait speed + <2.5 m freeze unchanged** (K5); procedural-fallback
   rigs (no `actions`) no-op on every path with zero errors.

Skipped: live-device run (CLOUD/LIGHT — no browser opened this pass);
three fade-interpolant behaviour of a paused fading-out prev action
(0.15 s, visually negligible, flagged not modelled).

# SWARM3 — `mixer.update(0)` pose re-bind semantics audit (2026-12-14)

Scope: junction `rogersville-world/` only, game HEAD `726782d` (verified:
`git rev-parse --short HEAD` = `726782d`). CLOUD/LIGHT: read-only audit, no
browser, **no code edits**. Vendored `web/three.module.js` REVISION `'169'`
(`three.module.js:6`) read only, never edited. Builds on
`SWARM3_20261214_tickgate.md` §2.2/§4 (the `update(0)` gate line + the
explicitly deferred note there, `:120-124,267-268`: *"faded-prev weight under
`update(0)` — negligible, flagged not modelled"* — this doc models it),
`SWARM3_20261214_mixerleaks.md` §1.3/§4-S3, `SWARM3_20261214_pedguard.md`.
Headline correction up front: **at HEAD there is no `mixer.update(0)` call in
game code** (grep `update(0)` over `web/` = 0 hits). The gate is tickgate's
diff-ready proposal (`tickgate.md:24,92`), not landed code. This audit is of
that proposal's semantics against r169 source, so it can land knowing exactly
what `update(0)` does — including the faded-prev case tickgate skipped.

## Verdict: GO — `update(0)` is a sound, deterministic freeze; tickgate's §2.2 fade note is wrong in an interesting way

`mixer.update(0)` in r169 genuinely re-binds the pose at frozen action times
without advancing `action.time`, `mixer.time`, or any fade/warp interpolant
(§2 below, source-traced). Repeated calls are pose-idempotent: `apply()`
change-detection makes call N+1 a no-op once call N has bound the blend.
No drift, no accumulation across calls, no wrap/finish surprises in normal
flow. **GO for the tickgate one-liner as specified — no change to the line
itself.**

But two tickgate claims need correcting (they do not block the line):

1. *"Frozen-fade … visually negligible at 0.15 s … identical to the ped
   outcome"* (`tickgate.md:120-124`) — **not negligible in duration, and not
   identical to peds.** A pause landing mid-crossfade freezes a *blended*
   pose (next + fading prev at frozen complementary weights) for as long as
   the pause lasts — 30 s, 5 min, indefinitely in title. Peds never crossfade
   (single action, `weight=1`, no interpolant at `game.js:2003-2007`), so
   ped skip-update has no blend to hold. The frozen blend is arguably the
   *correct* pause semantics (pause = time stops, including fade time), and
   it resumes correctly (§3.1) — but in compare-as-paused (no panel,
   `game.js:2810-2814`) and on the title backdrop a half-faded ghost rider
   is a visible product outcome the boss should accept explicitly, not a
   negligible detail. See risk U1.
2. *"update(0) advances nothing"* (`tickgate.md:148`) — true for `time`,
   `mixer.time`, weights-as-values; **false for `_effectiveWeight` /
   `_effectiveTimeScale` caches and for first-bind application**: `update(0)`
   *does* write bone/node properties on the first call after any mutation
   (that's its purpose), and it rewrites the effective-value caches every
   call. Harmless here (§3.4), but "advances nothing" must not be read as
   "touches nothing" by whoever writes the proof probe.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Re-bind freeze | Freeze by calling `mixer.update(0)` (tickgate's proposed rider gate). Re-evaluates every active action at its current `time` and re-applies bindings. `dt=0` special-cased in three (`three.module.js:50749-50753`). |
| Skip-update freeze | Freeze by not calling `mixer.update` at all (peds `game.js:2038-2042`). Last applied pose persists in the nodes; nothing re-evaluates. |
| Frozen `mixer.time` | Fade/warp control interpolants are keyed to *mixer* time, not action time (`_scheduleFading` `three.module.js:50933-50955`). `update(0)` never advances `mixer.time` (`51573`), so fades freeze wherever they were scheduled. |
| Faded-prev (stranded blend) | In `playClip` (`game.js:1154-1164`) the outgoing action is `fadeOut(0.15)`, never stopped. Mid-fade under `update(0)` it keeps accumulating at its frozen weight behind pause — the "prev" is never stranded *disabled*, it's stranded *half-visible*. |
| Endings | Per-action interpolant settings (`endingStart/endingEnd`, `three.module.js:50896-50931`) set only on the first `dt>0` update. A fresh action (`_loopCount=-1`) under `update(0)` still has constructor defaults (ZeroCurvature) — first/last-segment cubic curves can differ from post-first-tick curves (U3). |
| Pose-invariance | Bit-identical bound pose (bone world transforms) + identical `{action.time, _loopCount, mixer.time, effective weights}` across N `update(0)` calls and across wall-clock pause durations. The proof bar's (§6) core assert. |

## 1. Mixer-call audit (HEAD `726782d`, `web/game.js` unless noted)

### 1.1 Every `mixer.update` in game code today — none is `update(0)`

Guard for all rider sites: `!rig || !rig.mixer || dt <= 0` (`game.js:1439` —
note `dt<=0` already excludes a hypothetical gate call on a `dt<=0` frame;
tickgate §2.1 keeps this order). Sole rider caller: `frame()` →
`tickPlayerAnimations(dt)` unconditional (`game.js:6974`, after play-gated
`update(dt)` at `:6973`, gate `:6185-6188`).

| Site | Branch | dt | Notes for `update(0)` semantics |
|---|---|---|---|
| `:1448` | Emote hold (`emoteT>0`, early return) | `dt` | Drains `emoteT` (`:1447`) in same branch — the gate must sit *above* this (tickgate TG1). |
| `:1456` | `pendingVictory` fired (early return) | `dt` | Emote just started via `playClip` (`:1422`←`:1455`): this tick is the δ≈dt crossfade sample. |
| `:1463` | Bail hold (early return, `bailT -= dt` `:1460`) | `dt` | `Bail` entered via cross-clip `playClip` at `bail()` (`:5454`). |
| `:1497` | Fall-through locomotion (skate/bike/car) | `dt` | Bike rewrites scale same-tick (`:1492`), ollie sets scale on takeoff (`:1473`). |
| `:2042` | Ped walk, only if player ≥2.5 m (`:2038`) | `dt` | **The skip-update control.** Inside play-gated `update()` via `:6537`; entire ped loop unreachable off-play. No fade exists to freeze. |

Proposed (tickgate, NOT in code): `if (state.mode !== 'play') { rig.mixer.update(0); return; }`
after `:1439`, before `:1443`. Grep-verified absent at HEAD.

### 1.2 Mixer/action mutation sites that interact with a freeze

| Site | Mutation | Freeze interaction |
|---|---|---|
| `:978,980-984` `buildGlbRider` | `new AnimationMixer(riderClone)`; every clip `clipAction` + `setLoop(LoopRepeat, Infinity)` | All rider actions LoopRepeat/∞ — no `finished` path reachable (§2.3). Fresh action: `paused=false, time=0, _loopCount=-1, weight=1`, endings=ZeroCurvature (`three.module.js:50303-50328,50277-50280`). |
| `:2002-2007` ped build | own mixer, `LoopRepeat`, `timeScale=PED_TS`, `time=random*duration`, `play()` | Ped `time` is `<duration` by construction; never manually re-set. Control case stays untouched. |
| `:1154-1164` `playClip` | same-name no-op (`:1156`); else `reset()` (`time=0, paused=false, enabled=true`, stops fade/warp), `setEffectiveWeight(1)`, `fadeIn(0.15)`, `play()`, `prev.fadeOut(0.15)` — **prev scheduled, never stopped** | Source of every faded-prev. Fades scheduled against *current* `mixer.time` (`three.module.js:50948-50951`). `prev.weight` stays 1; interpolant scales it. |
| `:1191-1196` `swapRiderVariant` restore | `playClip(rig, prevAnim)` then `action.time = prevTime`, `if (prevTS) timeScale = prevTS` | `rig.currentAnim=null` was just set (`:1190`) ⇒ `playClip` sees `prev=null` ⇒ **no crossfade on the new mixer** (clean weight-1 bind). But `time` is written *after* `play()` with no bind until next update — under skip-freeze the restored pose would not appear; under `update(0)` it binds next frame. This is tickgate §2.2's load-bearing case; §3.3 verifies it. |
| `:1183` | old mixer `stopAllAction()` (try/catch) | `_deactivateAction` restores original state into old (discarded) nodes. Irrelevant to the new mixer. |
| `:1473` | `oa.timeScale = 1.0/ollieT` (direct write) | `timeScale` is inert at `dt=0` (multiplied by 0) and never read by `_updateWeight`. Safe under gate. |
| `:1492` | bike `setEffectiveTimeScale(effV·BIKE_TS_PER_V)` every tick, `0` at standstill | At `dt=0`: `deltaTime(0) × _updateTimeScale` = 0 regardless. Stale TS from pause-entry simply stands (tickgate §2.3) — first play tick rewrites it. |
| `:1195` | `if (prevTS)` truthy — drops `prevTS=0` (mixerleaks L2) | Under `update(0)` the dropped 0 is invisible (0×anything). Live bug stays live for exactly one resume frame until `:1492` rewrites; gate neither worsens nor fixes it. |
| — | **zero** `action.paused` writes, zero `startAt/warp/halt/clampWhenFinished/setLoop(LoopOnce\|PingPong)/stop()` in `game.js` (grep-verified) | §3.2's paused-under-`update(0)` analysis is entirely latent (future clipreuse seek-hold). No scheduled starts ⇒ the `_startTime`/`timeDirection===0` branch (`three.module.js:50596-50613`) is dead here. |

### 1.3 `three.module.js` (r169) call chain for `update(0)`

`AnimationMixer.update` (`:51566-51601`) → per active action
`AnimationAction._update(time, 0, 0, accuIndex)` (`:50581-50657`) →
`_updateTimeScale` (`:50696-50737`) → `_updateTime(0)` (`:50739-50894`,
dt=0 shortcut `:50749-50753`) → `_updateWeight` (`:50659-50694`) →
`interpolants[j].evaluate(clipTime)` + `PropertyMixer.accumulate`
(`:48925-48960`) → `bindings[i].apply(accuIndex)` (`:48985-49031`).

## 2. Semantics findings (source-traced, r169)

### 2.1 `mixer.update(0)` step by step

`update(0)`: `deltaTime *= this.timeScale` → still 0 (game never writes
`mixer.timeScale`; default 1.0, `:50972`). `time = this.time += 0` —
**`mixer.time` unchanged** (`:51573`; this single fact freezes every fade,
since `_scheduleFading` stamps interpolant times as `[mixer.time,
mixer.time+duration]`, `:50948-50951`). `timeDirection = Math.sign(0) = 0`.
`accuIndex ^= 1` — **toggles every call** (`:51576`): successive calls
alternate accu0/accu1 buffers in each `PropertyMixer`.

Per action `_update(T, 0, 0, accu)`:

- `!enabled` (a fully faded-out prev): `_updateWeight(T)` → 0, return. No
  evaluate, no accumulate. (`:50585-50592`)
- `_startTime !== null`: `timeDirection===0` forces `deltaTime=0` and does
  **not** unschedule. Dead in this game (no `startAt` calls).
- `deltaTime *= _updateTimeScale(T)` → 0 (paused ⇒ 0; TS=0 ⇒ 0; warp
  interpolant, if any, evaluated at frozen T — game has no warps).
- `clipTime = _updateTime(0)` → **`this.time` verbatim** for LoopRepeat
  (see §2.3). `this.time` is not written.
- `weight = _updateWeight(T)`: `this.weight × fadeInterpolant.evaluate(T)`
  if a fade is scheduled, else `this.weight`. At frozen T this is the
  **same number every call**. Fade finalisation (`stopFading`,
  `enabled=false` at value 0) requires `T > interpolantEnd` — **strictly
  greater** (`:50674`) — unreachable while T never advances (§3.1).
- `weight > 0` ⇒ `evaluate(clipTime)` into the binding's incoming buffer,
  `accumulate(accuIndex, weight)`: first contributor copies incoming,
  subsequent ones mix by `weight/cumulativeWeight` (`:48936-48956`) — a
  weighted average (for quaternions, incremental slerp; deterministic given
  the fixed active-action order, which `update(0)` never permutes — no
  lend/take-back occurs).
- `apply(accuIndex)`: resets `cumulativeWeight` to 0 **in the same call**
  (`:48996-48997`) ⇒ **no cross-call accumulation is possible**. Blends
  with the saved original state iff cumulative `< 1` (`:48999-49008`).
  Writes to the node only if the new accu differs from the *other* accu
  slot (`:49018-49029`) ⇒ the second and later consecutive `update(0)`
  calls with unchanged inputs are true no-ops on the scene graph. First
  call after a mutation differs from the stale slot ⇒ binds. This is the
  mechanism behind pose-invariance (§6).

### 2.2 Weight accumulation / fades at dt=0 — the model tickgate skipped

`playClip` at mixer-time T0 schedules next: fadeIn `[T0, T0+0.15]` 0→1,
prev: fadeOut `[T0, T0+0.15]` 1→0 (both `weight=1`; prev's weight field is
never lowered, the interpolant does it — `_updateWeight` `:50665-50672`).

Pause at T0+δ, 0<δ<0.15. Every `update(0)`:

- next weight = δ/0.15, prev weight = 1−δ/0.15 (LinearInterpolant at
  frozen T; ends only shape cubic *clip* tracks, control interpolants are
  `LinearInterpolant`, `:51432`).
- Both enabled, both active. Both accumulate at their frozen `time`s.
  Cumulative = 1 ⇒ `apply` adds **no** original-state blend. Pose =
  blend(next@next.time, prev@prev.time) at frozen weights — a half-faded
  ghost if δ≈0.075, held for the whole pause.
- Deterministic: same inputs, same active order, alternating accu slots
  with equal contents ⇒ after the first bind, nodes untouched.

Boundary instants:

- **δ=0 exactly** (pause in the same instant `playClip` scheduled, before
  any `dt>0` evaluated it — reachable in this game only via a paused-mode
  `playClip`, i.e. `swapRiderVariant`, where prev=null so no fade exists;
  in play it needs an event-handler pause between `playClip` inside a tick
  and that tick's `update(dt)`, which cannot interleave): next weight 0
  (accumulates nothing — `_update` gates on `weight>0`, `:50625`), prev
  weight 1 ⇒ pose = pure prev. Correct-as-freeze.
- **δ=0.15 exactly** (T == fade end): next=1, prev=0 (prev accumulates
  nothing) ⇒ clean next pose, **but** `stopFading`/`enabled=false` do not
  fire (`T > end` false, `:50674`) and never will under `update(0)`. The
  prev stays enabled-but-weightless at the boundary; first resume tick
  with any `dt>0` pushing T strictly past end disables it. Pose-identical
  either way; only bookkeeping differs.
- **δ>0.15 with interpolant still attached**: unreachable by construction —
  crossing the end only happens inside a `dt>0` update, which evaluates
  `_updateWeight` at the new T in the same call and finalises there. The
  one exception would be `playClip` schedules at T, then mixer.time is
  manually jumped — game never touches `mixer.time`.

Chained crossfades (emote→locomotion→bail inside one 0.15 s window):
`_scheduleFading` always stamps `values[0]=weightNow` (1 for fadeOut) —
it does **not** read the action's current effective weight (`:50948-50951`).
A re-faded prev therefore *snaps back* toward weight 1 over its new window
(pre-existing play behaviour, not an `update(0)` artefact). Under
`update(0)` any resulting weight sum (≠1) is frozen as-is; `apply`
normalises via the incremental mix (`:48952-48954`) when cumulative >1,
and blends original state when <1. Deterministic, but the proof bar (§6
row 2) should include one chained case so nobody is surprised later.

### 2.3 `action.time` advancement and LoopRepeat wrap at exact boundaries

`_updateTime(deltaTime)` with `deltaTime===0` (`:50749-50753`) returns
`this.time` (LoopRepeat; ping-pong odd rounds return `duration−time` —
no ping-pong in game code) **without** writing `this.time`, without
touching `_loopCount`, without `_setEndings`, without wrap, clamp, or
`loop`/`finished` events. All of that lives in the `deltaTime!==0` path
(`:50822-50880`: wrap iff `time>=duration || time<0`, `loopDelta =
floor(time/duration)`, event dispatch).

Consequences, case by case:

| Case | Under `update(0)` | On resume (`dt>0`) |
|---|---|---|
| Normal play (stored `time∈[0,duration)`, `_loopCount≥0`) — every rider/ped action after its first tick | Binds sample at `time`. Identical every call. | Advances from `time`; crossing `duration` wraps + fires `loop` then. |
| `time == duration` exactly (manual write only — post-wrap stored time is always `<duration` for LoopRepeat/∞; swap restores a previously stored time; ped init is `<duration`) | **No wrap.** `evaluate(duration)` returns the last keyframe sample (`Interpolant.evaluate` after-end branch, `:42690-42694`) ⇒ binds the *end* pose. | First `dt>0`: `time+dt>=duration` ⇒ wraps to `dt−ε`, fires `loop`, binds near-start pose. One-frame end→start jump is *deferred to resume*, not caused by the gate. |
| `time > duration` or `<0` (manual write only) | No wrap/clamp; `evaluate` clamps to last/first sample. Binds end/start pose. | Wraps/clamps then. |
| Fresh action, `_loopCount==−1` (just `playClip`'d; or swap-restored) | Returns `time` (0, or restored `prevTime`) **without `_setEndings`** — endings stay ZeroCurvature/ZeroCurvature. | First `dt>0` sets endings (LoopRepeat/∞: start=ZeroSlope, end=WrapAround, `:50907-50927`) *and* advances. See U3 for cubic-track divergence in first/last segments. Value at interior times and at exact keyframes is endings-independent; only cubic slope shaping in the edge segments differs. Linear/step tracks (the glTF default for quaternion/vector tracks) are unaffected entirely. |

`LoopOnce`/`finished`/`clampWhenFinished` paths (`:50757-50797,
50833-50847`) are unreachable: every action is `LoopRepeat, Infinity`
(`game.js:982,2004`), pending never reaches 0. If emotes-M7's proposed
LoopOnce emotes land (mixerleaks R7), `update(0)` still cannot fire
`finished` or set `paused=true` — a LoopOnce action parked at
`time>=duration` under the gate binds its end pose indefinitely and only
finishes on the resume tick. That's the behaviour to spec then, not now.

### 2.4 Paused actions under `update(0)` (latent — zero writes today)

If a future clipreuse `seekHold` does `action.paused=true; action.time=t`
(clipreuse.md:70-80, mixerleaks §2) and the tickgate gate keeps calling
`mixer.update(0)`:

- `_updateTimeScale` returns 0 (`:50700`), `_effectiveTimeScale=0`
  (`:50734`); `_updateTime(0)` returns `t`; `_updateWeight` runs normally —
  **paused does not zero weight** (only `enabled=false` does). A paused
  action *does* accumulate and bind under `update(0)`, at frozen
  `mixer.time`-keyed weights. Pose = seek pose, blended with any faded
  prev exactly as §2.2. This is the desired seek-hold behaviour.
- Warp interpolants are not evaluated while paused (`:50706` inside
  `!paused`) — game has no warps; noted for completeness.
- The dangerous combination is the *other* one: `paused=true` **plus**
  continued `mixer.update(dt>0)` behind pause. Then action `time` freezes
  but `mixer.time` advances ⇒ fades complete behind the panel (prev
  disables, blend collapses to the held action) and any warp finalises —
  pose changes behind pause despite "paused". The tickgate gate (dt=0) is
  precisely what forbids this. Any future seek-hold spec must state:
  freeze rides on `update(0)`, never on `paused`+live-tick.
- Conversely `paused=false, timeScale=0` (bike standstill, `game.js:1492`)
  under `update(0)` is indistinguishable in outcome: time held, weight
  evaluated, pose bound. Two spellings, one freeze — at dt=0.

### 2.5 `update(0)` vs skip-update — where they actually diverge

Identical outcome **iff** nothing mutates mixer/action/binding state
between the last `dt>0` bind and the freeze. Diverges exactly where
tickgate needs it to:

| Mutation while frozen | Skip-update (ped-style) | `update(0)` (rider gate) |
|---|---|---|
| `action.time` rewritten (swap restore `:1194`, future seek) | Stale pose shown until resume tick | New-time pose bound next frame (§3.3) |
| `playClip` while frozen (swap `:1192`; any future paused-mode clip change) | New action never binds; nodes keep old pose | Binds new clip at its `time` (fade state at frozen `mixer.time`) |
| `stop()/stopAllAction` deactivation | Nodes show restored-original state; remaining actions not re-bound | Remaining active actions re-bind over it same frame |
| External write to a bound track property | Persists (nothing overwrites) | Overwritten by re-bind |
| Nothing mutates | Pose persists verbatim | Pose re-bound to identical values; after 1st call, `apply` change-detection skips writes (§2.1) |

In this game, off-play bound-track writes from outside the mixer do not
occur: `update()` (root/lean/board/wheel transforms, `game.js:6541+`) is
play-gated (`:6185`), and those transforms are parents/unbound nodes, not
rider clip tracks. So row 4 is theoretical here; rows 1–2 are the gate's
entire justification and both are real (pause-menu swaps).

## 3. Effect on the frozen pose — pause / title / over / compare

### 3.1 Mid-crossfade pause (the skipped model, completed)

Sequence: `playClip` crossfades over 0.15 s of *play* time. Pause at δ.
Gate: every frame `update(0)` — weights frozen at (δ/0.15, 1−δ/0.15),
both clip times frozen, blend pose bound once then untouched. Duration of
pause is irrelevant (30 frames ≡ 30 000 frames ≡ title dwell): `mixer.time`
is the only clock fades know, and it is stopped. Resume: first play tick
advances `mixer.time` by dt, weights slide by dt/0.15, fade completes
0.15−δ later, prev disables on the first tick with T strictly past end.
**Semantics: pause stops fade-time. Correct.** Product caveat is U1
(ghost visibility in panel-less contexts), not correctness.

### 3.2 Title / over / loading

- `title` (`quitToTitle game.js:6037,6048`; boot `:7043`): gate binds the
  *current* rig's held blend behind the title backdrop indefinitely.
  Other rigs are not re-bound (skip-equivalent — their nodes keep their
  last binds; they're `visible=false` via `setVeh`, `:3974`, so invisible).
  Timers stranded frozen are inert until `startRun` clears (tickgate §2.3;
  the gate must not clear them).
- `over` (`finishRun :6057,6060`): same — final pose, possibly a frozen
  mid-bail blend, held behind the over panel. `playClip` is not called by
  `finishRun`, so no new fade starts at the boundary.
- `loading` (init mode): rigs may be procedural (`mixer=null`, `:1096`) —
  the `:1439` guard precedes the gate (tickgate §2.1), so `update(0)` is
  never dereferenced on null. A built rig in loading binds its bind pose
  (no action ever played ⇒ `_nActiveActions=0`, update loops over nothing,
  `PropertyMixer`s never lent — nodes already at bind pose). No-op in
  effect, zero risk.
- Compare-as-paused (`:2810-2814`, no panel, camera orbits a transparent
  scene over the frozen rider): the *only* context where U1's ghost blend
  and §2.3's end-pose are fully visible. Pose-invariance proof rows must
  include compare (§6 row 5).

### 3.3 Swap-while-paused (the gate's load-bearing case — verified)

`swapRiderVariant` (`game.js:1173-1203`) builds a fresh mixer
(`mixer.time=0`), `playClip`s the restored clip with `prev=null` (no fade,
weight 1), writes `action.time=prevTime` (`:1194`). Under skip-freeze this
pose never binds until resume; under the gate the next frame's `update(0)`
binds it — tickgate §2.2 correct. Two footnotes tickgate didn't model:
(a) the action is fresh (`_loopCount=-1`) so its bind uses constructor
endings until the first resume tick (U3 — linear tracks unaffected);
(b) `prevTS=0` drop (`:1195`) is invisible at dt=0 (§1.2) — the one-frame
standstill-pedal artefact (mixerleaks L2) is *masked* by the gate while
paused and still occurs for exactly the resume frame, unchanged.
`setVeh` while paused (−menu) touches no mixer state (`:3948+`, only
timers/visibility at `:3972-3975`): the newly current rig's mixer is bound
by the gate at *its* frozen `mixer.time` — including a mid-fade blend
frozen whenever that rig was last current. Correct held-pose semantics;
proof row 4 covers it.

### 3.4 What `update(0)` does *not* disturb in this game

Rig root/lean/board transforms are written in play-gated `update()`
(`:6541-6554+`), not by the mixer; `update(0)` re-binding rider bones
cannot fight them. `state.mode='paused'` strings are the only `.paused`
matches in `game.js` (grep; mixerleaks §1.1) — no game code reads
`action.paused`, so the gate cannot strand a flag. Cost: one rig's active
actions per frame off-play. Active set grows by one per distinct clip ever
`playClip`'d on that rig (prev actions are lent, never taken back —
`_deactivateAction` only via `stop()`, which game code never calls on
actions) — but faded-out ones are `enabled=false` and cost one
`_updateWeight` call each (`:50585-50592`); enabled contributors are ~2
during/after a crossfade. Negligible next to the render that still runs
behind every overlay (`game.js:6981`). A dirty-flag optimisation
(call `update(0)` only when rig/time changed while off-play) is possible
but is *not* recommended now — it reintroduces exactly the mutation-tracking
complexity the gate exists to avoid (U7).

## 4. Top risks

| # | Risk | Sev | Evidence / mitigation |
|---|---|---|---|
| U1 | **Mid-crossfade ghost held indefinitely.** Pause/title/compare at δ≈0.075 shows a permanent 50/50 blend; looking "broken" in panel-less compare is a product call, not a bug. Tickgate §2.2's "negligible/identical-to-ped" understates it. | Medium (product) | Semantics are correct-as-freeze (§3.1). Mitigation is an explicit boss accept-or-snap decision recorded with the slice; proof row 2/5 makes the ghost measurable. Do **not** "fix" by completing fades in the gate — that changes pose behind pause (worse). |
| U2 | **Deferred wrap jump.** `time==duration` (manual/future seek writes only) binds end pose under gate, wraps to start pose on first resume tick. | Low today | Unreachable in normal flow (§2.3 table). Future seek-hold must not seek to exactly `duration` expecting wrap-under-gate; seek to `duration−ε` or accept end-hold. Proof row 3 forces it. |
| U3 | **Fresh-action endings divergence.** Swap-restored action binds under ZeroCurvature endings during pause; first resume tick switches to ZeroSlope/WrapAround — cubic tracks' first/last segments could shift pose at equal `time`. | Low (conditional) | Only if any rider/ped clip has CubicSpline tracks (glTF linear is default). Proof row 4 samples edge-segment times on the swapped rig; if no cubic tracks exist, row closes trivially — record the check, don't assume it. |
| U4 | **Future `paused=true` + live-tick freeze.** A seek-hold implemented as paused-flag while something keeps calling `update(dt>0)` would complete fades behind pause (pose drifts) — the exact failure `update(0)` prevents. | Medium (latent) | §2.4. Clipreuse/photpose specs must freeze via dt=0 (gate or skip), never paused-over-live-tick. Proof row 6 contrasts both spellings. |
| U5 | **Chained-crossfade weight sums ≠1 frozen.** Re-fade stamps weightNow=1 regardless of progress (§2.2); sums >1 or <1 persist under gate (orig-blend or normalised blend). | Low | Pre-existing play behaviour, frozen faithfully. Proof row 2 includes one chain so the pose is on record before anyone "tidies" `_scheduleFading` usage. |
| U6 | **Only the current rig is re-bound.** Inactive rigs keep last binds (incl. stale mid-fade blends from when they were last current). | Low | By design (invisible rigs). `setVeh`-while-paused surfaces that rig's held blend — intended, proof row 4. |
| U7 | **Per-frame `update(0)` cost behind title/pause on phone.** | Low | §3.4: ~2 enabled actions evaluate+accumulate; rest early-out. Render dominates. Revisit only if a profiler implicates it; dirty-flag optimisation explicitly not now. |
| U8 | **Doc drift in tickgate §2.2** ("identical to ped", "advances nothing") misleads the patcher/probe writer. | Low (process) | This doc supersedes those two sentences; cite §2.1/§2.2 here in the slice commit message. |

## 5. Slice recommendations (proposed, NOT applied — docs-only pass)

1. **U-S1 — land tickgate's gate unchanged.** One line after `game.js:1439`:
   `if (state.mode !== 'play') { rig.mixer.update(0); return; }`.
   No semantic amendment needed; this audit is its safety case. Commit
   message cites U1 (ghost-blend acceptance) so the decision is on record.
2. **U-S2 — probe seam (prerequisite for §6).** Extend/land mixerleaks M3
   `__rsw.rigState()` with, per rig: `mixer.time`, and per action
   `{name→time, timeScale, paused, enabled, getEffectiveWeight(), _loopCount}`,
   plus pose hash: sample world positions of a fixed bone subset (or
   riderClone matrixWorld elements) — probe-only surface, no gameplay.
3. **U-S3 — proof rows (§6) before clipreuse seek-hold lands.** Rows 1–5 are
   the gate's bar; row 6 (paused-under-update(0)) is a *simulation* via
   probe-only `paused=true` writes, gating clipreuse's design choice (U4).
4. **Explicitly not recommended:** fade-completion/snap logic inside the
   gate; paused-flag freezes over a live mixer tick; dirty-flag
   optimisation of the gate; touching `three.module.js`.

Ordering vs known lanes: U-S1 is tickgate S3 (after resetplay S1/S2, before
clipreuse/photpose — tickgate §6 stands). U-S2/U-S3 ride with it.

## 6. Proof bar — pose-invariance across pause durations

Seam: U-S2 probe (`rigState()` + pose hash). Zero console errors, clean HUD
error line. **Pose hash is the primary assert; screenshots are the secondary
visual (ghost-blend) record.** Headless alone ≠ acceptance (repo phone rule):
repeat rows 1–2 by touch at 390×844.

Pause durations are sampled at **1, 60, and 3600 consecutive `update(0)`
calls** (headless loop) *and* wall-clock pauses of **0.5 s, 4 s, 30 s**
(device/probe timer) — both axes must be invariant, since `mixer.time`
(the only fade clock) freezes under both.

| Row | Fixture | Asserts |
|---|---|---|
| 1. Clean single action | CarDrive playing; separately BikePedal at standstill (`timeScale=0`); separately SkateGlide | Pose hash + all `rigState()` fields bit-identical at 1/60/3600 `update(0)` and at 0.5/4/30 s wall pause (title, paused, over each). Resume: time advances from frozen value within 1 tick. |
| 2. Mid-crossfade (U1/U5) | Force `playClip` A→B; pause after measured δ≈0.05, 0.075, 0.149 (probe: read effective weights to confirm δ). Repeat with a chained A→B→C inside one window. | Weights frozen at (δ/0.15, 1−δ/0.15) (chain: recorded sums); pose hash invariant across all durations above; ghost blend visible in side capture (recorded, boss-accepted per U-S1). Resume: weights slide, prev `enabled=false` within 0.15−δ+1 tick; no pose jump beyond normal fade motion. |
| 3. Boundaries (U2) | Probe-only writes: `action.time = duration`, `duration−0.001`, `duration+0.5`, `0`. Fade-end boundary: pause at δ=0.15 exactly. | `update(0)`×60: no `loop` event, `time`/`_loopCount` unchanged, end/start pose held per §2.3 table; prev at δ=0.15 weight 0 but still `enabled` (bookkeeping assert). Resume: wrap fires exactly once on first `dt>0` where applicable; prev disables when T strictly passes end. |
| 4. Swap-while-paused + endings (U3) | Pause → `swapRiderVariant` (each variant) → sample pose at restored `time`, incl. times in first/last segments (0, ε, mid-first-segment, mid-last-segment, duration−ε via probe seeks on the *new* rig while paused). `setVeh` cycle while paused. | Restored-time pose bound on first gate frame (hash == hash of same action/time/`dt>0`-bound after one resume tick, ±cubic-endings caveat recorded per track type); invariant ×3600. Resume: BikePedal TS = cadence writer, CarDrive advancing, within 1 tick. |
| 5. Panel-less contexts | Compare-as-paused (`:2810`) with camera orbit; `quitToTitle` mid-fade; `finishRun` mid-bail. | Pose hash invariant while camera moves / overlay dwells 0.5/4/30 s; captures `update0_compare_*.png`, `update0_title_*.png` for the U1 ghost decision. `startRun` after: timers 0 (resetplay S4), frame-1 predicate playback. |
| 6. Paused-flag simulation (U4, latent) | Probe-only: set current action `paused=true`, `time=`seek; gate `update(0)` ×60. Contrast (probe-only, NOT shipped behaviour): `paused=true` + `update(0.016)` ×30. | Under `update(0)`: seek pose bound, weights frozen, hash invariant. Under live-tick contrast: fades complete (prev disables) — documented as the forbidden combination; clipreuse spec must cite this row. |
| 7. Ped control | Peds both ≥2.5 m and <2.5 m from player, around pause/resume/`setVeh`. | Unchanged (pedguard §5.1): `PED_TS`, `paused=false`, skip-freeze in/out of 2.5 m; ped pose hash invariant across pause via caller-gate alone, no `update(0)` involved. |

Then rows 1–2 on device 390×844 (touch pause/resume, 0.5/5/30 s dwells,
chase+side captures) before the slice is called done.

Skipped/not checked: live-device run (CLOUD/LIGHT — no browser opened this
pass); whether any shipped rider clip actually contains CubicSpline tracks
(U3 conditionality — row 4's segment samples settle it empirically);
additive-blend clips (none in game code paths audited — `accumulateAdditive`
`three.module.js:48963-48982` freezes identically at dt=0 by the same
`mixer.time` argument, but no fixture exercises it); `three.module.js`
beyond the animation classes cited (no other consumer of `mixer.time`).
Risk to know: line numbers are HEAD `726782d` — this tree drifts fast;
re-grep `tickPlayerAnimations|playClip|swapRiderVariant|mixer.update`
before patching.

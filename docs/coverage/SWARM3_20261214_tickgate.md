# SWARM3 — Rider tick mode-gate implementation spec (resetplay S3 / pedguard S-P2)

Date: 2026-12-14 · HEAD `726782d` (verified `git rev-parse --short HEAD`)
Scope: junction `rogersville-world/` only. CLOUD/LIGHT: no browser, **no code
edits — every snippet is a diff-ready proposal, NOT applied.** Builds on
`SWARM3_20261214_pedguard.md` §2.4 (S-P2), `SWARM3_20261214_resetplay.md`
S3/T10, `SWARM3_20261214_mixerleaks.md` live L1, `SWARM3_20261214_photpose.md`
M6. This doc is the diff-ready narrowing of the gate itself: exact placement,
what freezes per mode, and its contract with the photpose skip-update hold.
Line refs are `web/game.js` at `726782d` — re-grep
`tickPlayerAnimations|state.mode|photoMode` before patching.

## Verdict: GO — one line, one placement, three coordination rules

The defect is live and single-sited: `frame()` calls
`tickPlayerAnimations(dt)` unconditionally (`web/game.js:6974`) while
`update()` early-returns off-play (`:6185-6188`) — so peds freeze behind
pause/title/over (caller `:6537` inside gated `update()`, skip-update
`:2038-2042`) but every rider timer and `mixer.update(dt)` drains behind the
same overlays (mixerleaks L1). The fix is one line **inside** the tick, after
the existing `:1439` guard and before the emote branch `:1443`:

```js
if (state.mode !== 'play') { rig.mixer.update(0); return; }
```

Three rules make it land safely, all specified below: (1) the gate sits
above **every** timer — emote/bail/ollie/idle/`pendingVictory` — not just the
mixer; (2) photo mode is **not** an exception to this gate (it never sets
off-play, `:5342-5348`) — photpose's skip-update hold nests *below* it and
must not replace `update(0)` with its own bare return here; (3) it lands
after resetplay S1/S2 and **before** clipreuse seek-hold and photpose M6
(§6). No ped code changes, ever (pedguard S-P2).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Tick mode-gate | Proposed S3 line: `state.mode!=='play'` → `mixer.update(0)` + return, inside `tickPlayerAnimations` after `:1439`. The rider mirror of the ped caller-gate. |
| Skip-update freeze | Freeze by not calling `mixer.update` (peds `:2038-2042`; photpose's photo hold). Pose persists from the last bind. No re-bind. |
| Re-bind freeze | Freeze by `mixer.update(0)`: re-evaluates bindings at current action times without advancing them (three `_updateTime` at dt=0 returns time unchanged). Pose persists *and* is re-applied. |
| Timer set | The five dt-driven rider fields the gate protects: `emoteT` (`:1447`), `bailT` (`:1460`), `ollieT` (`:1477`), `idleT` (`:1481`), and the `pendingVictory` consume-check (`:1452`). None may drain off-play. |
| Orthogonal photo flag | `photoMode` (`let :4200`, set `:5343`): a HUD-hide boolean independent of `state.mode`; stays `true` only while `mode==='play'`. Not a mode — the gate never reads it. |
| Compare-as-paused | Photo-spot inspection forces `state.mode='paused'` from any origin (`:2810-2814`, origin saved `:2807`). The gate freezes compare for free; no compare exception exists or is wanted. |

## 1. Tick audit (HEAD `726782d`, `web/game.js`)

### 1.1 The two callers — the asymmetry

| Path | Caller | Gate today |
|---|---|---|
| `updatePedestrians(dt)` (`:2033-2051`) | `:6537` inside `update(dt)` | `update()` returns at `:6185-6188` when `state.mode!=='play'`. Peds never tick in paused/title/over/loading. Local freeze is skip-update `<2.5 m` (`:2038-2042`). |
| `tickPlayerAnimations(dt)` (`:1437-1498`) | `:6974` in `frame()`, unconditional after `update(dt)` (`:6973`) | **None.** Guard `:1439` (`!rig \|\| !rig.mixer \|\| dt<=0`) is shape-only. Sole caller (grep-verified). |

### 1.2 Everything the gate must cover — full body inventory

Definition `:1437-1498`; guard `:1439`. In execution order:

| # | Site | Drains / mutates today | Behind pause/title/over today |
|---|---|---|---|
| 1 | Emote branch `:1443-1450` | `emoteT -= dt` `:1447`; trick-cancel writes `emoteT=0` `:1444-1445`; `mixer.update(dt)` `:1448` | **Live:** emote plays out behind the panel; a trick-state change can't occur off-play (`update` gated) but the timer still expires, so resume lands on locomotion mid-gesture-chain |
| 2 | Victory queue `:1452-1456` | Consumes `pendingVictory` (set `:1363`, cleared by bail `:5452`, `setVeh`/`startRun` loops `:3973`/`:5851`); `startEmote` itself is play-gated `:1421` | Check is already mode-aware, so **no wrong fire** — but the flag-clear `:1454` + start only run in play, meaning the queue survives pause correctly *today by accident of `:1452`*. The gate must preserve, not consume, it (§2). |
| 3 | Bail hold `:1459-1465` | `bailT -= dt` `:1460` (set 1.2 s at `:5455`); `idleT=0`, `_airPrev=trick.air` writes `:1461-1462`; `mixer.update(dt)` `:1463` | **Live:** bail hold expires behind pause; resume mid-fall shows locomotion instead of the held Bail remainder |
| 4 | Ollie edge + timer `:1467-1477` | Takeoff edge via `_airPrev` `:1469`, `playClip('SkateOllie')` `:1471`, scale `:1473`; `ollieT -= dt` `:1477`; `_airPrev` sync `:1475` | **Live:** `ollieT` drains; `_airPrev` stays in sync only because `trick.air` is also frozen by the `update` gate — fragile coincidence, the gate makes it structural |
| 5 | Idle accumulation `:1481-1485` | `idleT += dt` standing still; `IdleLook` after 3 s `:1483` | **Live:** stand still, pause ≥3 s, resume → instant `IdleLook` (timer pre-accumulated behind the panel) |
| 6 | Bike cadence `:1488-1492` | `playClip` + `setEffectiveTimeScale(effV·…)` every tick | Advances + rewrites scale behind pause (pose pedals frozen-frame at standstill TS=0, but `time` moves once rolling) |
| 7 | Car branch `:1494-1496` | `playClip(rig,'CarDrive')` every tick | `CarDrive` advances behind title/over (invisible, but `action.time` is not the pose you paused on) |
| 8 | Final update `:1497` | `mixer.update(dt)` locomotion | See 6/7 |

Entry gates that already exist and stay untouched: `startEmote` refuses
off-play (`:1421`); queue consume refuses off-play (`:1452`); `bail()` is
play-path only (`:5435`, called from gated `update`). The gate closes the
**drain**, which none of those guards address (mixerleaks §L1).

### 1.3 Mode inventory (what `state.mode` can be at the gate)

`'loading'` (init `:108`, →`'title'` `:7043`) · `'play'` · `'paused'`
(`pauseGame :6011`; `document.hidden` → `pauseGame` `:4097`; compare
`:2810-2814`) · `'title'` (`quitToTitle :6048`) · `'over'` (`finishRun
:6060`). Every value except `'play'` is gated. Compare is not a mode — it is
`'paused'` + `compare.origin` (`:6022-6030` resume returns to origin without
entering play; the tick stays gated through the round trip, correctly).

## 2. Gate spec (diff-ready; NOT applied)

### 2.1 Placement — the whole spec in one snippet

```js
function tickPlayerAnimations(dt) {
  const rig = rigs[player.vehType || player.type];
  if (!rig || !rig.mixer || dt <= 0) return;
  if (state.mode !== 'play') { rig.mixer.update(0); return; } // S3/S-P2: mirror ped caller-gate (:6185⇒:6537)
  /* …emote branch :1443 onward unchanged… */
}
```

Placement rules, each load-bearing:

- **After `:1439`.** Procedural rigs / missing GLBs (`mixer=null` `:1096`)
  and `dt<=0` keep their existing early-outs; the gate never dereferences a
  null mixer. `dt<=0` frames get no re-bind — same as today.
- **Before `:1443`.** Above the emote branch, the victory check, and the
  category split — so rows 1–8 of §1.2 all freeze, including the
  `_airPrev`/`idleT` writes. One line above the branch would leave the
  emote/backlog drains (§1.2 #1–2) alive.
- **Inside the tick, not at the `frame()` caller `:6974`.** Rejected
  alternative (pedguard §2.4): `if (state.mode==='play') tick…` freezes by
  absence-of-bind, splits the mode rule across two functions, and forfeits
  re-bind after pause-menu mutations (§4). Inside-the-tick keeps `frame()`
  untouched and self-documents next to the ped precedent.

### 2.2 `update(0)` vs bare return — why re-bind, per branch

| Freeze site | Mechanism | Why |
|---|---|---|
| **This gate (off-play)** | `mixer.update(0)` + return | Re-binds the held pose at frozen times. Covers mutations made while paused (pause-menu `setVeh`/`swapRiderVariant` rebuild the rig/mixer — `:1173-1203` restores `action.time` `:1194`; `update(0)` binds it). A bare return would leave a swapped-while-paused rig at unbound bind pose until the resume tick (panel covers it, but compare-as-paused `:2810` has **no panel** — transparent scene over the frozen rider). |
| Ped `<2.5 m` (`:2038-2042`) | Skip (no call) | Peds are never rebuilt mid-freeze; last bind persists. Unchanged — S-P2 touches no ped code. |
| Photpose hold (§3) | Skip (bare return in emote branch) | Deliberate determinism for `saveShot` render-on-demand (`:5358`); pose-shopping flow owns the branch. Nested below this gate; unreachable off-play. |

Frozen-fade note: `update(0)` also freezes any in-flight crossfade weight
(three fade interpolants advance by dt=0) — visually negligible at 0.15 s
(`:1160-1162`), and identical to the ped outcome. A fading-out prev action
stays at its frozen weight behind pause; resume tick completes it. Accepted,
not modelled (mixerleaks/resetplay proofs carry the same note).

### 2.3 Per-mode behaviour (normative)

| Mode | Tick does | Timers | Pose |
|---|---|---|---|
| `loading` (`:108`) | `update(0)` on any built rig; no-op pre-build via `:1439` | All preserved (all zero/absent) | Bind/last pose held; zero console risk — guard order §2.1 |
| `play` | **Unchanged** — full current body | Drain as today | Advances as today. Photo hold (§3) may skip inside the emote branch only |
| `paused` (incl. compare, `document.hidden` `:4097`) | `update(0)` + return | `emoteT/bailT/ollieT/idleT` frozen at pause values; `pendingVictory` **preserved unconsumed**; `_airPrev` frozen in sync with frozen `trick.air`; bike TS not rewritten (last write stands) | Held pose re-bound every frame; pause-menu swaps show restored-time pose, not bind pose (§2.2) |
| `title` (post-`quitToTitle :6048`) | `update(0)` + return | Preserved. **Not cleared here** — `quitToTitle` has no rig loop today; `startRun`'s loop (`:5851`) + resetplay S4 own clearing. Gate guarantees no further drain in title, so stranded values are inert until `startRun` | Last play pose held behind title (_rider visible in world backdrop — frozen is the intent) |
| `over` (post-`finishRun :6060`) | `update(0)` + return | Preserved (`finishRun` clears `grind/manual`, `v=0`, exits photo via `clearTransientOverlays :6000` — but no timers). A mid-bail `bailT` freezes at its over-value; next `startRun` S4 clears. `pendingVictory` likewise inert until `startRun` clears (`:5851`) | Final pose held behind the over panel |

Resume contract (all modes → `play`): the first play tick re-derives
everything from frozen state — emote remainder plays out, bail remainder
holds, `idleT` resumes from its held value (no free `IdleLook`), ollie edge
compares against the held `_airPrev`, `pendingVictory` fires on the first
clean grounded frame (existing `:1452` predicate). No `resumeGame` mixer
touch is added or needed (resetplay §2.2 non-site, unchanged).

### 2.4 What the gate deliberately does NOT do

- Does not clear/reset any timer (S4 at `setVeh`/`startRun` owns clearing;
  title/over values are inert, §2.3).
- Does not touch `action.paused`/`timeScale`/`time` (no seek-hold exists
  yet; clipreuse owns that join, §6). `update(0)` advances nothing.
- Does not gate `frame()`'s other calls (`updateCamera`, `updateHud`,
  `tickUi`, `tickMinimap`, render `:6973-6981`) — camera/UI behaviour behind
  pause is their own lanes' business.
- Does not read `photoMode`, `buildMode`, or `compare` — mode is the only
  input. Build mode runs inside `play` (`v=0`, tick drains `idleT`); that is
  pre-existing and out of scope.

## 3. Photo-mode coordination (photpose M6 — the exception that isn't)

`setPhotoMode` (`:5342-5348`) toggles a body class + button state only;
`state.mode` stays `'play'` and the clock/`update()` continue. Therefore:

1. **The mode-gate is inert in photo mode.** Rider tick runs normally;
   photpose's hold is the *only* photo freeze, and it is emote-branch-local
   (photpose §3.2): after settle, bare `return` — no timer drain, no
   `mixer.update`, locomotion unreachable while the branch returns.
2. **Stacking order is fixed:** mode-gate (`:1439`→gate) **above** emote
   branch **above** photpose hold-inside-branch. Pause-from-photo cannot
   stack them: `pauseGame` (`:6005`) → `clearTransientOverlays` →
   `setPhotoMode(false)` (`:6000`) releases the hold *before* `mode='paused'`
   engages the gate on the next frame. Photpose's release loop in
   `setPhotoMode(false)` + five cancel-site clears (photpose §0.2/§3.2)
   remain photpose's duty; this gate assumes them.
3. **Photpose's `emoteCd` decrement must land below this gate**, not at the
   literal top of the tick (photpose §3.4 says "top of
   `tickPlayerAnimations`"). Above the gate, cooldown would drain behind
   pause while `emoteT` freezes — the exact L1 class in miniature.
   One-line coordination note for the photpose patcher; no change to the
   photpose design otherwise.
4. **Identical-frame guarantee is preserved:** in play+photo the gate never
   fires, so photpose's double-`saveShot` byte-identical proof (`:5358`
   render-on-demand) is unaffected. Conversely, behind pause the gate's
   `update(0)` re-binds the *same* frozen times every frame — deterministic,
   no drift between the pause-frame and the resume-frame pose.

## 4. Frozen-pose comparison (ped skip vs rider re-bind vs photo skip)

| Property | Peds, skip `<2.5 m` (`:2038`) | Rider gate, `update(0)` (§2.1) | Photpose hold, skip (M6) |
|---|---|---|---|
| Timers advance | n/a (no timers; `s` path frozen) | **No** — all five frozen | `emoteT/emoteAge` frozen; world timers (traffic, peds) keep running by design |
| Action `time` | Held (mixer not called) | Held (dt=0) | Held (mixer not called) |
| Skeleton re-bound per frame | No — last bind persists | **Yes** — binds restored times after pause-menu swaps | No — last bind persists; `saveShot` renders it verbatim |
| Visible if overlay transparent | n/a (no overlay state) | Held pose (correct behind compare) | Held pose (the point) |
| Strand risk | None (no `paused` writes) | None — no `paused` writes; nothing to leak (resetplay verdict) | Stuck-pose risk owned by photpose §4.1 (five clear sites) |

## 5. Top risks

| # | Risk | Sev | Mitigation in this spec |
|---|---|---|---|
| TG1 | **Misplacement below emote branch** (`:1443`): gate after emote/victory handling — `emoteT` still drains, L1 half-alive | High (process) | §2.1 pins `1439 → gate → 1443`; proof row 2 asserts `emoteT` invariance specifically |
| TG2 | **Caller-gate instead of in-tick**: `frame() :6974` wrap loses re-bind; swap-while-paused/compare shows unbound bind pose | Medium | Rejected with reasons §2.1/§2.2; in-tick gate keeps `frame()` untouched |
| TG3 | **Photpose stacking error**: implementer swaps gate to skip-style bare return "for consistency", or puts `emoteCd` decrement above gate | Medium | §2.2/§3 table + coordination note §3.3; photpose proof §5 runs with gate present |
| TG4 | **Resume edge false-fire**: `_airPrev`/`idleT` desync — stale `_airPrev` fires a phantom ollie, or pre-accumulated `idleT` jumps to `IdleLook` on frame 1 | Medium | Gate above *all* writes (§1.2 #4–5) freezes both fields in sync with frozen `trick.air`/`player.v`; proof row 4 |
| TG5 | **Title/over stranded timers read as leaks**: frozen `bailT>0` in title looks broken if a future title-tick reader appears | Low | §2.3: inert by construction, cleared at `startRun` (S4); noted so nobody "fixes" it by clearing in the gate |
| TG6 | **Line drift** — anchors moved `93fc92e→726782d` already (caller `6923→6974`, ped `6488→6537`) | Low | Re-grep symbols before patching; this spec pins `726782d` |

## 6. Slice order vs resetplay / clipreuse / photpose

This gate **is** resetplay S3 (pedguard S-P2 attachment) — no new slice
number. Order preserved from resetplay §5, with the two downstream joins:

1. **resetplay S1** (`playClip` unpause + neutral TS) — first; neutral today.
2. **resetplay S2** (swap preservation incl. `paused`) — fixes live L2.
3. **S3 — this gate.** Only slice with visible change today (poses freeze
   behind pause/title/over) → phone check mandatory. Lands **before**
   clipreuse: seek-hold's per-tick re-seek must never fight a draining tick
   behind pause (clipreuse `seekHold` assumes the tick is the single writer;
   the gate makes that true in every mode).
4. **resetplay S4** (boundary timer clears at `setVeh`/`startRun`).
5. **resetplay M2** (`resetPlayback` backstop, rigs-only per pedguard S-P1b).
6. **clipreuse slices** (seek-hold predicates) — after S1+S3, per clipreuse
   §5 order; its proof inherits §7 rows 1–4 unchanged.
7. **photpose M6** (pose-hold) — after S3, with the §3.3 `emoteCd`
   placement note; its identical-frame proof (§7 row 5) runs gate-inert in
   play+photo and gate-frozen in pause-from-photo.

Each slice independently revertible; this gate reverting alone reopens L1
and nothing else (no other slice writes `paused`).

## 7. Proof bar (probe + phone 390×844; headless alone ≠ acceptance)

Seam: direct rig-field inspection (or mixerleaks M3 `__rsw.rigState()` if
landed): per current rig `{currentAnim, emoteT, bailT, ollieT, idleT,
pendingVictory, _airPrev}` + current action `{time, timeScale, paused}`.
Zero console errors throughout. Rows 1–4 are this gate's bar; row 5 is the
photpose join; row 6 is the ped control (pedguard §5.1, must stay green).

1. **Pause invariance:** Wave emote, mid-bail (`bailT≈0.6`), mid-ollie
   (`ollieT>0`), standing-still (`idleT≈2.9`): snapshot all fields +
   `action.time`, pause 4 s (plus `document.hidden` path `:4097`
   separately): **every value bit-identical** throughout. Today this fails
   on all four (L1). Resume: remainder plays within 1 tick; no `IdleLook`
   jump; no phantom ollie.
2. **Victory queue preservation:** force `pendingVictory=true` (challenge
   completion mid-manual `:1361`), pause before the clean grounded frame,
   resume → fires exactly once on first clean grounded frame, flag false
   after. Bail during a later run still clears it (`:5452`).
3. **Title/over invariance:** mid-emote `quitToTitle` (`:6037`) → 3 s in
   title: timers + `action.time` unchanged, held pose visible frozen;
   mid-bail `finishRun` → `over`: same. `startRun` after either: timers 0
   (S4), frame-1 playback from predicate (no frozen rider).
4. **Pause-menu mutation recovery:** while paused, `setVeh` cycle +
   `swapRiderVariant`: behind-panel pose is the restored-time pose
   (`update(0)` bound it), and resume reaches predicate-correct playback
   within 1 tick (`BikePedal` TS = cadence writer, `CarDrive` playing).
   Compare round-trip from title (`:2809-2814` → resume `:6024-6030`):
   mode returns to `title`, tick gated throughout, zero drift.
5. **Photpose join (gate inert + gate stacked):** photo-mode hold §5
   identical-frame double-save still byte-identical with gate landed;
   pause-from-photo → gate frozen, hold released (`setPhotoMode(false)`
   loop), resume → emote remainder plays, `emoteCd` value unchanged across
   the pause (TG3 assert).
6. **Ped control:** `PED_TS===1.77`, `paused===false`, same action objects
   after pause/resume/`setVeh`/restart (pedguard §5.1 row 1); `<2.5 m`
   skip-freeze unchanged.

Then repeat rows 1–2 by touch at 390×844 (pause gesture, resume, photo
entry/exit). Headless alone is not acceptance (repo phone rule). Skipped:
live-device run (CLOUD/LIGHT — no browser opened this pass); faded-prev
weight under `update(0)` (§2.2, negligible, flagged not modelled).

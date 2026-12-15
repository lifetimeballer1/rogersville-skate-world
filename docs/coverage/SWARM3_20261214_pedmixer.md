# SWARM3 — pedestrian mixer parity audit (2026-12-14, HEAD `93fc92e`)

Scope: junction `rogersville-world/` only, game HEAD `93fc92e` (verified by
grep this pass: `93fc92e` pinned across `docs/coverage/` + `storyboard.html:87`,
and every anchor below re-read at `93fc92e:web/game.js` via `git show`).
Cloud/light: no browser, **no code edits — all snippets/slices are proposals,
NOT applied.** Lane inputs: `SWARM3_20261214_playclip.md` (peds never via
`playClip`, §4), `SWARM3_20261214_mixerleaks.md` (skip-update control §2.7),
`SWARM3_20261214_resetplay.md` (`PED_TS` collateral warning §2.4/K6). Line
numbers drift fast — re-grep `PED_TS|updatePedestrians|playClip|tickPlayerAnimations`
before patching.

> **HEAD-drift note (verified this pass):** live junction HEAD at write time
> is `726782d` ("boss batch2a…"), past the brief's `93fc92e`. The ped-core
> ranges below are **byte-identical** between the two revisions (`1154-1203`
> playClip/swap, `1437-1498` rider tick, `1902-2051` peds — diff-checked), so
> all §1–§2 anchors hold at both. Only downstream anchors shifted (`setVeh`
> `3931→3948`, `update()` gate `6156→6185`, ped caller `6488→6537`, rider tick
> caller `6923→6974`); `93fc92e` numbers are primary, live in parentheses.

## Verdict: PASS — peds are the correct-pattern control; rider alignment must copy the gate+skip, not the TS

The pedestrian mixer is leak-immune **by construction**, not by discipline:
one clip selected once, `timeScale=PED_TS` written once, never re-selected,
never swapped, never paused, and driven only from inside the play-gated
`update()` — so pause/title/over freeze it for free, and the local <2.5 m
freeze is the same trick at smaller scope (skip the advance, hold the pose).
Grep-verified at `93fc92e`: zero `.paused` writes in `web/game.js`; the only
`ped.mixer` use after spawn is `ped.mixer.update(dt)` (`:2042`); no `playClip`
caller passes a ped (all 8 call sites take a player `rig`, §2); the sole
`timeScale` write for peds is spawn (`:2005`).

Riders mirror this in exactly two places (**S3** mode gate = ped caller
gating; photo/pause freezes = ped skip-update) and deliberately diverge in
one (future seek-hold needs `paused=true` pose-scrub, hence playclip **S1**
unpause-on-select + **S2** swap preservation). The one hard rule this audit
adds: **any neutral-scale/reset helper is scoped to `rigs[*].actions` only —
generalizing it to peds resets `PED_TS≈1.77→1` and slows the gait ~44%**
(playclip §4, resetplay §2.4). Ped-visible defects found are cosmetic/latent
(mid-stride statue freeze, no boundary hysteresis, heading still lerps during
local freeze), ranked in §4 — none is a mixer leak.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Skip-update freeze | Freeze by not calling `mixer.update` (peds `:2038-2042`). No `paused` write → no paused-leak class. The ped-proven pattern. |
| Play-once selection | Ped clip choice happens once at spawn (`Walk` found by name, `:1992`, `play()` `:2007`) and is never revisited — no `currentAnim`, no per-tick select. |
| `PED_TS` | Constant gait scale `1.77` (`:1906`, set once `:2005`): clip authored 0.79 m/s at 1×, ground speed 1.4 m/s ⇒ 1.4/0.79≈1.77. Open-loop coupling to `PED_SPEED`. |
| No-op trap | Rider `playClip` early-return `:1156` (`currentAnim===name`) touching neither `paused` nor `timeScale` — peds cannot hit it (no `playClip`, no reselection). |
| Neutral-scale reset | Proposed rider rule (playclip S1): cross-clip entry starts `timeScale=1` after `reset()`. Safe for `rig.actions` (writers rewrite same-tick); **collateral hazard** if generalized to ped actions. |
| Seek-hold | Proposed rider-only freeze *after* `playClip`: `a.time=t; a.paused=true`, per-frame predicate (clipreuse). The deliberate ped-parity exception. |

## 1. Pedestrian mixer audit (HEAD `93fc92e`, `web/game.js`)

### 1.1 Construction + clip selection — once, at spawn (`:1982-2031`)

Constants `:1906`: `PED_N=8, PED_SPEED=1.4, PED_TS=1.77, PED_OFFSET=3.2`.
`initPedestrians()` is **one-shot**: early-return if `pedestrians.length` or
neither template B/C loaded (`:1983`), called once after GLB load inside
`try/catch` (`:1148`, "no pedestrians: game unaffected"); load failure = no
peds at all (`:1902-1905` comment), no procedural fallback.

Per slot `i<8` (`:1988`): kind alternates B/C by parity (`:1989`), template
falls back B↔C if one missing (`:1990`). Clip selection is a single exact-name
lookup — `find(c => c.name === 'Walk')` (`:1992`); **missing `Walk` ⇒ slot
skipped silently** (`continue`, `:1993`, count only in the `:2027-2030` log).
There is no Idle/stand clip, no fallback clip, no state machine: "walk" and
"freeze" (§1.2) are the *same* clip under different control flow.

Mixer wiring (`:2002-2008`), the whole selection story:

```js
const mixer = new THREE.AnimationMixer(clone);        // :2002 own mixer per ped
const action = mixer.clipAction(walkClip);            // :2003
action.setLoop(THREE.LoopRepeat, Infinity);           // :2004
action.timeScale = PED_TS;                            // :2005 once, never again
action.time = Math.random() * (walkClip.duration || 2); // :2006 desync phase
action.play();                                        // :2007 once, no reset/fade
const ped = { obj, mixer, action, kind, …, speed: PED_SPEED }; // :2008-2009
```

Notes: fresh action ⇒ `paused=false, timeScale=1` defaults before `:2005`;
no `reset()` (nothing to reset), no fade-in. After spawn the stored
`ped.action` handle is **never read again** in game code (grep `ped.action`:
only the literal at `:2008`) — the mixer drives the playing action opaquely.
That is the structural reason no no-op trap, stale-clip, or re-selection
hazard can exist here. Spawn placement (`:2010-2022`, first ped ~35 m past
spawn point, others random on downtown paths) touches path state only.

### 1.2 Per-tick states: walk vs freeze (`updatePedestrians:2033-2051`)

```js
if (!pedestrians.length || dt <= 0) return;                 // :2034
const pd0 = Math.hypot(player.x - ped.x, player.y - ped.y); // :2037 pre-move
if (pd0 >= 2.5) {                                           // :2038
  ped.s += ped.dir * ped.speed * dt;                        // :2039 advance
  /* clamp + ping-pong dir flip at path ends */             // :2040-2041
  ped.mixer.update(dt);                                     // :2042 advance gait
}
applyPedTransform(ped, dt);                                 // :2044 ALWAYS
const pd = Math.hypot(player.x - ped.x, player.y - ped.y);  // :2045
if (pd > 700) { ped.farT += dt; relocate… } else farT = 0   // :2046-2049
```

- **Walk** (`pd0>=2.5`): distance `s` and gait `action.time` advance together
  in the same tick (`:2039` + `:2042`, TS=PED_TS applied internally by three).
  Path-end ping-pong (`:2040-2041`) flips `dir` only — mixer/phase untouched,
  body yaw settles via heading lerp in `applyPedTransform` (`:1953`).
- **Freeze** (`pd0<2.5`): *both* advances skipped — gait pose held at its
  current `action.time`, feet planted mid-stride if mid-stride (comment
  `:2038` "stop (gait frozen too)"). No `paused` write, no `timeScale=0`, no
  Idle clip, no blend. Release is implicit: next tick with `pd0>=2.5` calls
  `mixer.update(dt)` from the held `time` — **no reset, no catch-up burst**
  (dt is frame-capped upstream, `:6915`), so the gait resumes mid-cycle.
- **Quirk:** `applyPedTransform(ped, dt)` runs even while locally frozen
  (`:2044` is outside the `if`): position recomputes from frozen `s` (no
  slide), but heading still lerps toward path heading and `groundHeight`
  re-samples (`:1953-1955`). In practice the target heading is unchanged
  while frozen (dir flips only inside the walk branch), so yaw merely
  settles; strictly, gait and heading are decoupled during local freeze
  (risk P4). The far-relocate bookkeeping also runs (`:2045-2049`) but
  `pd<2.5` forces the `farT=0` branch.

### 1.3 `timeScale` handling — write-once open loop

Inventory at `93fc92e` (grep `timeScale`): rider swap restore `:1195`, ollie
`:1473`, ped spawn `:2005` — plus rider bike `setEffectiveTimeScale` per tick
(`:1492`, capital-T, outside that grep). For peds: **exactly one write ever**
(`:2005`), direct assignment (not warp-aware `setEffectiveTimeScale`),
`mixer.timeScale` never written (three default 1.0). The freeze does **not**
zero the scale — `action.timeScale` reads 1.77 throughout a freeze; the pose
holds because the mixer isn't advanced.

Sync model is open-loop constants: ground advance uses `ped.speed`
(= `PED_SPEED` 1.4, `:2009`, consumed `:2039`); gait advance uses `PED_TS`.
The 1.4/0.79 arithmetic lives only in the `:2005` comment — nothing derives
TS from the clip at runtime, and nothing asserts stride sync. If the Walk
clip is re-authored (stride/duration change), feet slide silently (P5).
Contrast rider bike, which *derives* its scale every tick from velocity
(`effV * BIKE_TS_PER_V`, `:1491-1492`) and therefore cannot drift.

### 1.4 Swap / reset paths — inventory of non-events

Every path that resets or rebuilds a rider mixer misses peds by construction:

| Path | Ped contact | Evidence |
|---|---|---|
| `playClip` | Never called with a ped. All callers take player `rig`: swap `:1192`, emote `:1422`, ollie `:1471`, skate `:1483`, bike `:1488`, car `:1495`, bail `:5426`. Ped has no `actions` dict / `currentAnim` (`:2008`) for it to act on anyway. | grep §1.3 |
| `swapRiderVariant` (`:1173-1203`) | Explicitly untouched: "Pedestrians are separate clones with their own mixers" (`:1166-1168`); loop is `rigs` only, `stopAllAction` `:1183` rider-teardown only. B/C templates are *shared* with peds (`:1125`) but instances are independent clones (`cloneSkinnedScene` `:1994` vs rider `:973`) — swapping rider to B does not rebuild a single ped. | `:1176-1178` |
| `setVeh` (`:3931`), `startRun` (`:5799`), `pauseGame`/`resumeGame` (`:5976/:5988`), `quitToTitle` (`:6008`), `finishRun` (`:6028`) | No ped loop anywhere (grep `pedestrians` hits only `:1908-1909,:2024-2029` + probe exposure). Ped `s/dir/action.time/timeScale` simply **carry over** restart/quit — no re-place, no reset (P7). | — |
| Relocate (`relocatePedestrian:1964-1980`, `>700 m` for `>20 s`, `:2046-2048`) | `placePedestrian` resets path/`s`/`dir`/`farT`/`h=null` only (`:1958-1961`); heading snaps via `applyPedTransform(ped,0)` (`:1952`). **Mixer untouched** — same action, `time`, `PED_TS` ride along; gait phase survives the teleport. | `:1964-1979` |
| Teardown | None exists: no `stop()`, no removal, no dispose; `initPedestrians` guard `:1983` makes re-init a no-op. Lifetime = page load. | — |

One exposure note: `window.__rsw.pedestrians = pedestrians` (`:1909`, re-set
`:2026`) publishes the live array — a probe (or console) *can* mutate
`ped.action.timeScale/paused`, but no game path does. This doubles as the
proof-bar seam (§5): ped rows need **no new probe code**, unlike rider rows
which still await mixerleaks M3 `__rsw.rigState()`.

### 1.5 Pause behavior — two-layer freeze, zero resume logic

1. **Global (mode) layer:** sole caller is inside `update()` (`:6488`),
   which early-returns when `state.mode !== 'play'` (`:6156-6159`). Paused,
   title, and over therefore never call `updatePedestrians` — `s`,
   `action.time`, heading, and `farT` all hold exactly, with no
   pause/resume handlers anywhere in ped code.
2. **Local (proximity) layer:** §1.2 — same skip trick at <2.5 m during play.

Resume needs nothing: the first play tick after unpause advances from the
held state by one capped `dt` (`:6915` cap 0.05 s). Contrast the rider tick:
called **unconditionally** from `frame()` (`:6923`), so `emoteT/bailT/ollieT/
idleT` and the mixer drain behind pause/title/over today (mixerleaks L1) —
the exact divergence resetplay/mixerleaks **S3** closes by giving the rider
tick the ped's caller-gate semantics (`update(0)` when not play). Ped
`dt<=0` guard (`:2034`) mirrors rider guard (`:1439`).

## 2. Parity table — pedestrian vs rider

| Dimension | Pedestrian (reference) | Rider rig | Alignment (§3) |
|---|---|---|---|
| Mixer ownership | Own `AnimationMixer(clone)` per ped `:2002` | One per rig via `buildGlbRider` `:978`, cached `actions{}` `:979-984` | Already parallel; no change |
| Clip registry | Singular stored `ped.action`, unread after spawn `:2008` | `rig.actions[name]` dict + `rig.currentAnim` `:1109` | Rider keeps dict (multi-clip need) |
| Clip selection | Play-once `Walk` by name at spawn `:1992,2007`; never re-selected | Per-tick `playClip` selection `:1483-1495` + emote `:1422` / bail `:5426` / ollie `:1471` overrides | **S1** owns unpause-on-select (rider-only burden) |
| Loop mode | `LoopRepeat, Infinity` `:2004` | `LoopRepeat, Infinity` `:982` | Identical today; `LoopOnce` = L-slice both sides |
| Phase init | Random `time=rand*duration` `:2006` (desync) | `reset()` → `time=0` on cross-clip `:1158` | Cosmetic difference only |
| `timeScale` | `PED_TS=1.77` written once `:2005`, never rewritten; open-loop vs `PED_SPEED` | Bike per-tick derived `:1492`; ollie `1/ollieT` `:1473`; skate/car implicit 1, stale survivors via `reset()` | Protect ped write-once; rider neutral rule scoped to `rig.actions` |
| Freeze mechanism | Skip `s`+`mixer.update` <2.5 m `:2038-2042`; `paused` never written | None today except bike virtual pause (`TS=0`, `:1491-1492`); proposed seek-hold `paused=true` | Copy skip-update for photo/pause; seek-hold is the deliberate exception |
| Mode (pause) gate | Caller-gated: `update()` play-only `:6156` ⇒ caller `:6488` | Ungated: `frame()` calls tick always `:6923` — timers drain (live L1) | **S3**: gate rider tick like ped caller |
| Vehicle swap | Not in `rigs`; unaffected | `setVeh` rigs-only; `currentAnim`/actions survive (swap-back trap once seek-hold lands) | S1 + resetplay **M2** backstop, rigs only |
| Variant swap | Explicitly untouched `:1166-1168` | Rebuilds mixer; carries `time`+truthy `TS`, drops `paused` and `TS=0` `:1179-1196` | **S2** preservation, rider-only |
| Reset/boundary | None needed; phase+TS carry everywhere (§1.4) | None today; M2 `resetPlayback` proposed at hard boundaries | M2 scope = `rigs[*].actions` only (P1) |
| Resume | No logic; implicit next-tick continue | No logic today; S3+predicate re-derivation proposed | Mirror: keep rider `resumeGame` mixer-clean |
| Missing clip | Slot skipped at spawn, no retry `:1993` | `playClip` bare return `:1155`, tick re-selects next frame | Acceptable divergence (spawn- vs tick-time) |
| Relocate/respawn | Teleport keeps mixer phase (`:1958-1961`) | n/a (no teleport path) | Ped-only; proof row §5.4 |
| Fallback rigs | None — load failure ⇒ zero peds (`:1905,:1148`) | Procedural rigs `mixer=null`, guarded `:1439` | n/a |

## 3. Alignment slices (proposed, NOT applied)

### S — protect the control case + copy the gate (zero ped behaviour change)

1. **S-P1 — scope guard on playclip S1 / resetplay M2.** When S1
   (`next.paused=false` on no-op, `next.timeScale=1` after cross-clip
   `reset()`, `playclip.md:99-110`) or M2 `resetPlayback(rig)`
   (`resetplay.md:78-85`) lands, confine both to `rig.actions` player
   actions. Ped actions are never in any `rig.actions`, so this is automatic
   *unless* a patcher generalizes to "all mixers / `__rsw.pedestrians`" —
   add the §5.1 TS-invariant probe row to that patch's proof bar so the
   mistake fails loudly instead of silently slowing gait.
2. **S-P2 — rider S3 mode gate mirrors the ped caller.** `tickPlayerAnimations`
   returns (with `mixer.update(0)`) when `state.mode !== 'play'`
   (mixerleaks S3 / resetplay S3). Ped precedent is the justification:
   caller-gating already ships and freezes correctly (`:6156`+`:6488`). No
   ped code changes.

### M — coherent pass (with clipreuse seek-hold / photpose)

3. **M-P1 — freeze flavour discipline.** Simple holds (pause, photo) copy
   the ped skip-update pattern (photpose §3.2 design); `paused=true`
   seeks only for per-frame predicate pose-scrubs, always *after* `playClip`
   same-tick, with S1 unpausing first and S2 preserving across rider swaps.
   Edge-triggered pauses are forbidden (playclip §2.3).
4. **M-P2 — ped freeze polish, only on phone evidence.** Candidates if
   §5 visual rows show judder/statue complaints: hysteresis on the 2.5 m
   boundary (freeze <2.5, resume >3.0), and/or skip the heading lerp while
   locally frozen (pass `dt=0`-equivalent hold so yaw truly freezes with
   gait, P4). Both change ped feel — gate on 390×844 evidence, not spec.
5. **M-P3 — gait-sync lock.** Probe-assert measured sync (Δ`s` rate vs
   Δ`action.time` rate ≈ `PED_SPEED`/`PED_TS` over 2 s) so a future Walk
   re-author that breaks the 0.79 m/s assumption fails proof instead of
   shipping foot-slide (P5). No runtime derivation (stride isn't in clip
   metadata); the fix stays a constant update in the same commit as a
   re-authored clip.

### L — only if triggering features land

6. **L-P1 — multi-clip peds (idle/emote/startle).** Requires a TS-aware ped
   selection layer, **not** reuse of rider `playClip` (ped lacks
   `actions`/`currentAnim`). Minimum shape: per-ped action cache +
   crossfade mirroring `:1158-1163`, with Walk re-entry restoring
   `timeScale=PED_TS` explicitly (neutral-1 would be the P1 bug in miniature).
7. **L-P2 — `LoopOnce` ped clips** only with finished-action replay
   semantics (three internal finish-pause, `three.module.js:50786,50837`);
   unpause alone replays nothing (mixerleaks L1, same as rider emotes).

Slice order: **S-P1+S-P2 with playclip S1/S2 + resetplay S3** (before/with
first seek-hold) → M-P1 with clipreuse → M-P2/M-P3 on evidence → L only if
features land. No slice touches ped runtime behaviour.

## 4. Top risks

| # | Risk | Severity | Mitigation |
|---|---|---|---|
| P1 | **Neutral-reset collateral** — S1/M2 generalized past `rig.actions` resets `PED_TS→1`: gait freq −44% while ground speed stays 1.4 m/s (foot skate). Process risk, not a live bug (zero such writes today). | High (process) | S-P1 scope guard; §5.1 probe row in every mixer patch |
| P2 | **Mid-stride statue** — local freeze holds arbitrary gait phase indefinitely (`:2038`); player standing <2.5 m watches a frozen raised foot. By-design (comment), visual only. | Low–Med (visual) | Accept, or M-P2 if phone QA complains; rider seek-hold should pose-scrub deliberately, not copy blindly |
| P3 | **Boundary stutter** — single 2.5 m threshold, pre-move distance (`:2037`), no hysteresis: player oscillating at the boundary alternates advance/hold per tick. | Low | M-P2 hysteresis on evidence |
| P4 | **Heading-during-freeze** — `applyPedTransform(dt)` runs while gait frozen (`:2044`): yaw lerps under held pose. Practically near-static (target unchanged while frozen). | Low | M-P2 candidate; §5.2 asserts `h` stability |
| P5 | **Open-loop TS coupling** — `PED_TS`/`PED_SPEED` sync rests on a comment (`:2005`); Walk re-author breaks stride silently. | Med-latent | M-P3 measured-sync probe lock |
| P6 | **Silent undercount** — missing `Walk` skips the slot (`:1993`), one-shot init never retries (`:1983`); only the `:2027` count log reveals <8. | Low | §5.6 fixture; log already exists |
| P7 | **Cross-run carry-over** — restart/quit/vehicle-swap never re-place peds; after a new run they may be 700 m away until the 20 s relocate fires (`:2046-2048`). Intended persistence, but spawn-adjacent staging (`:2010-2018`) happens only once per page load. | Low (behaviour) | Document; change only if QA flags empty downtown on restart |
| P8 | **Anchor drift** — live HEAD already past `93fc92e` (see header); downstream caller/gate lines moved +17…+51. | Low | Ped-core ranges diff-verified identical; re-grep symbols before patching |

## 5. Proof bar (probe + phone 390×844; headless alone ≠ acceptance)

Seams: ped rows use the existing `__rsw.pedestrians` (`:1909`) — per ped
sample `{action.time, action.timeScale, action.paused, s, h, farT}`; rider
rows need mixerleaks M3 `__rsw.rigState()` (not yet landed). Zero console
errors throughout; field asserts primary, chase+side screenshots
(`pedmix_<scenario>_<view>.png`) for visual rows. Rows 1–3 must pass
**before and after** any S1/S2/S3/M2 patch (control case stays green).

1. **TS invariant (P1 gate):** after spawn, after cycling `setVeh` through
   all types, `swapRiderVariant` each variant, pause→resume,
   `startRun` restart, and quit→`startRun`: every
   `ped.action.timeScale === 1.77` and `ped.action.paused === false`.
   (Force-fail check: temporarily generalize the helper in a probe build —
   this row must catch it.)
2. **Walk/freeze/resume:** player parked 5 m away, 2 s sample: Δ`s` rate
   ≈1.4 m/s, Δ`action.time` rate ≈1.77×dt (mod duration). Move player
   <2.5 m: `s` and `action.time` frozen (Δ=0), `h` stable (P4 observe).
   Move away ≥2.5 m: resumes from held `time` + one tick — no reset to 0,
   no jump >1 tick of phase. Screenshot the frozen pose (P2 record).
3. **Mode freeze:** pause 4 s (incl. `document.hidden` path), separately
   title and over: `s`/`action.time`/`h`/`farT` unchanged throughout;
   resume → advance resumes. (Ped passing today is the S-P2 acceptance
   precedent for the rider gate.)
4. **Relocate continuity:** force `farT` expiry (probe-set `farT>20` with
   `pd>700`, or player teleport): position jumps to the 200–400 m band,
   `action.time`/`timeScale` continuous (mod duration), gait uninterrupted.
5. **Path-end ping-pong:** walk a ped to `s=path.total`: `dir` flips,
   `action.time`/`timeScale` continuous, yaw settles without snap.
6. **Missing-Walk fixture:** template variant with `Walk` renamed/removed
   at load: ped count <8 visible in the `:2027` log, zero console errors,
   game otherwise unaffected (P6). Manual fixture acceptable.
7. **Rider parity regressions** (after S1/S2/S3/M2 land, per playclip §7 /
   resetplay §6): swap-back unpause, restart-into-freeze, charge→takeoff,
   rider-swap mid-hold incl. `TS=0`, pause invariance — with ped rows 1–3
   re-run green in the same session (collateral guard).

Skipped: live-device run (CLOUD/LIGHT — no browser opened this pass); three.js
fade/weight behaviour of a frozen ped action (no fades exist on ped path —
nothing to model); whether statue-freeze interacts with ped shadows
(`castShadow=false`, `:1995` — no visual question). Risk: `game.js` line
numbers drift fast in this tree — re-grep `PED_TS|updatePedestrians|playClip|
tickPlayerAnimations|swapRiderVariant` before implementing; ped-core ranges
above are `93fc92e` = live-HEAD identical as of this pass.

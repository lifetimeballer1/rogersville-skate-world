# SWARM3 — `resetPlayback`/`playClip` scope-guard spec, pedmixer S-P1/S-P2 (2026-12-14, HEAD `726782d`)

Scope: junction `rogersville-world/` only, HEAD verified `726782d` by
`git rev-parse --short HEAD` this pass. Cloud/light: no browser, **no code
edits — every snippet below is a diff-ready proposal, NOT applied.**
Lane inputs: `SWARM3_20261214_pedmixer.md` (S-P1 §3.1, S-P2 §3.2, proof §5.1),
`SWARM3_20261214_playclip.md` (S1 §2, S2 §3, ped warning §4),
`SWARM3_20261214_resetplay.md` (helper M2 §2, S3 §3, slice order §5).
Line numbers are at `726782d` unless marked `93fc92e` (drift table §1.3) —
re-grep `playClip|resetPlayback|PED_TS|tickPlayerAnimations|updatePedestrians`
before patching.

## Verdict: READY — guards are process constraints on two already-specified slices; no live ped bug

There is **no ped defect to fix**. Peds are unreachable by both proposed
helpers by construction: `playClip` resolves only `rig.actions[name]`
(`web/game.js:1155`) and every one of its 7 callers passes a player `rig`
(§1.1); a ped object carries a singular `action`, not an `actions` dict
(`:2008`), so both guards reject it shape-first (§2.1). The risk S-P1
closes is purely a **patcher-generalization hazard**: widening the
neutral-scale rule (`timeScale=1`) or `resetPlayback` from
`rigs[*].actions` to "all mixers" would reset `PED_TS≈1.77→1` on ped
actions — gait frequency −44% while ground speed stays 1.4 m/s
(foot-skate), silently. S-P2 needs no new code either: it is the
acceptance rationale for resetplay **S3** (rider tick mode-gate), whose
ped precedent is caller-gating inside play-gated `update()` (§1.3).
This spec therefore adds **zero new runtime slices**: S-P1 rides inside
playclip/resetplay S1 and M2, S-P2 rides inside S3, and one ped
assertion row (§5.1) joins every mixer patch's proof bar.

## Glossary (6)

| Term | Meaning here |
|---|---|
| `rig.actions` scope | The player-rig action dictionary (`rig.actions[name]`, `:1155`). The **only** legal target of neutral-scale/unpause writes. Ped actions live outside it (`ped.action`, `:2008`). |
| Shape guard | The existing `rig.actions && …` check (`:1155`, proposed helper `:79` in resetplay §2.1). A ped-shaped object (`.action`, no `.actions`) no-ops through it — rejection by structure, not by a ped-specific branch. |
| `PED_TS` | Constant ped gait scale `1.77` (`:1906`, written once at spawn `:2005`): authored clip 0.79 m/s at 1×, ground speed 1.4 m/s ⇒ 1.4/0.79≈1.77. Open-loop vs `PED_SPEED`. |
| Neutral-scale rule | Proposed playclip S1 rule: cross-clip entry starts `timeScale=1` immediately after `reset()`. Safe on `rig.actions` (same-tick writers re-derive); collateral hazard anywhere else. |
| No-op trap | `playClip` same-clip early-return (`:1156`) touching neither `paused` nor `timeScale` — a same-clip paused action survives every "play it again" call. Peds cannot hit it (no `playClip`, no reselection). |
| Tick mode-gate (S3) | Proposed rider freeze: `tickPlayerAnimations` returns via `mixer.update(0)` when `state.mode!=='play'`, mirroring ped caller-gating. Holds pose, drains no timers. |

## 1. Call-site audit (HEAD `726782d`, `web/game.js`)

### 1.1 `playClip` definition + all callers — player rigs only

Definition `:1154-1164`: `const next = rig.actions && rig.actions[name]`
(`:1155`); bare return if `!next || rig.currentAnim === name` (`:1156`);
cross-clip path `reset()`+weight+fade+`play()` (`:1158-1163`).

| Caller | Site | Rig passed | Notes for the guard |
|---|---|---|---|
| Rider swap restore | `:1192` (`swapRiderVariant:1173-1203`) | Player rig; `currentAnim` nulled `:1190`, so this is always cross-clip | S1 neutralizes here; S2 restore must follow (§2.1). **Ped-swap does not exist.** |
| Emote start | `:1422` (`startEmote:1418-1426`) | Player rig, play-gated at entry `:1421` | Cross-clip unpause via `reset()`; S3 gate (§2.4) is what stops `emoteT` draining behind pause. |
| Ollie takeoff | `:1471` (`tickPlayerAnimations`) | Player rig | Same-tick writer `:1473` (`oa.timeScale=1/ollieT`) runs **after** — neutral rule safe (§2.1). |
| Skate locomotion | `:1483-1485` | Player rig | Per-tick selection; no-op path is hot. |
| Bike cadence | `:1488` | Player rig | Same-tick writer `:1492` (`setEffectiveTimeScale(effV*BIKE_TS_PER_V)`) runs after. No-op path must **not** touch TS (§2.1). |
| Car drive | `:1495` | Player rig | **No scale writer after it** — S1's no-op unpause is its only defence. |
| Bail entry | `:5454` (`bail:5435-5457`) | Player rig, skate-only | Cross-clip entry; hold drained in tick `:1459-1465`. |

Zero callers pass a ped. A ped has no `actions` dict and no `currentAnim`
(struct `:2008`: `{obj, mixer, action, kind, …}`), so `playClip(ped,'Walk')`
already returns at `:1155` — the shape guard is load-bearing, keep it first.

### 1.2 `timeScale` writers + `paused` writes — the complete inventory

Grep `timeScale\s*=|setEffectiveTimeScale|\.paused\s*=` at `726782d`:
exactly four TS writes exist — swap restore `:1195` (truthy-guarded,
drops `0` — the live L2 bug S2 fixes), ollie `:1473`, bike `:1492`, and
**ped spawn `:2005` (`action.timeScale = PED_TS`, the only ped write)**.
**Zero `.paused` writes exist in game code today.** Conclusion: S1's
neutral rule and M2's `timeScale=1` are behaviour-neutral on player rigs
today (every non-1 need rewrites same-tick after `playClip`), and the
ped TS is write-once — any second writer anywhere is by definition new
code that must justify itself against §5.1.

### 1.3 Ped caller vs rider tick caller — the S-P2 mirror (with drift map)

| Path | Caller site at `726782d` | Gate |
|---|---|---|
| `updatePedestrians(dt)` (`:2033-2051`) | `:6537`, inside `update()` | `update()` early-returns `:6185-6188` when `state.mode!=='play'` — peds **never tick** in paused/title/over. Local freeze is skip-update `<2.5 m` (`:2038-2042`). |
| `tickPlayerAnimations(dt)` (`:1437-1498`) | `:6974` in `frame()`, unconditional after `update(dt)` (`:6973`) | **None.** Guard `:1439` checks rig/mixer/`dt` only; emote/bail timers drain and `mixer.update(dt)` runs (`:1448,:1463,:1497`) behind pause/title. This is resetplay live L1. |

Drift note: pedmixer/playclip/resetplay cite the `93fc92e` anchors
ped-caller `:6488` + gate `:6156`; at `726782d` they are `:6537` + `:6185`
(same code, moved by batch1/2a). Rider tick caller `6923→6974`.
Ped-core ranges (`:1154-1203`, `:1437-1498`, `1902-2051`) are unchanged.

### 1.4 Proposed `resetPlayback` sites (resetplay M2, anchors refreshed)

Helper does not exist yet (zero `resetPlayback` hits in `web/game.js`).
Proposed placement: immediately after `playClip` (`:1164`). Proposed
call sites, all iterating `Object.keys(rigs)` — never `pedestrians`:

| Site | Anchor at `726782d` | Rigs |
|---|---|---|
| `setVeh` loop | `:3972-3976` (today clears `emoteT`/`pendingVictory` only) | All |
| `startRun` loop | `:5851` (beside `emoteT` clear); double-fires via `setVeh:5875-5877` — must stay idempotent | All |
| `quitToTitle` | New loop after `clearTransientOverlays()` `:6038`, beside `grind/manual=null` `:6040-6041` | All |

Explicit non-sites (from resetplay §2.2, unchanged): `resumeGame`
(`:6017-6035`, soft boundary — predicate re-derivation owns it, and the
compare-origin return `:6024-6031` must never see a blanket unpause),
`pauseGame` (`:6005-6015`, freeze must persist), `tickPlayerAnimations`/
`frame` (per-frame; would undo same-tick seek-holds), `swapRiderVariant`
(opposite job — S2 preserves), `bail`/`startEmote` (event entries already
cross-clip through S1).

## 2. Guard spec (diff-ready; snippets NOT applied)

Contract sentence to paste above `playClip:1154` (playclip §2, verbatim):
**"`playClip` always leaves the named action unpaused at neutral scale;
freeze callers pause after it, every tick."** S-P1 adds one clause the
patcher sees at both sites: **"…and only ever touches `rig.actions`
player actions — ped actions (`ped.action`, `PED_TS=1.77`) are out of
scope by shape."**

### 2.1 S-P1 in `playClip` — neutral-scale placement (rides inside S1)

```js
// S-P1 scope: `next` is rig.actions[name] ONLY (:1155). Never iterate
// pedestrians[] / all mixers here — ped timeScale=PED_TS (1.77) is
// write-once at spawn (:2005) and must not be neutralized.
function playClip(rig, name) {
  const next = rig.actions && rig.actions[name];
  if (!next) return;
  if (rig.currentAnim === name) { next.paused = false; return; } // S1 no-op escape: unpause ONLY
  const prev = rig.currentAnim ? rig.actions[rig.currentAnim] : null;
  next.reset();
  next.timeScale = 1; // S1 neutral scale: ONLY on cross-clip, ONLY `next`, after reset()
  next.setEffectiveWeight(1);
  /* …unchanged :1160-1163… */
}
```

Placement rules (each line is a patcher trap if moved):

| Path | Writes | Must NOT | Why |
|---|---|---|---|
| Missing clip (`!next`) | Nothing — return | Clear `currentAnim`, touch any other action | Existing semantics; also the ped-shape rejection path. |
| Same-clip no-op | `next.paused=false` only | `timeScale=1`, `time=0`, `reset()` | Hot per-tick path (bike `:1488`, car `:1495`); same-tick writers own TS right after (`:1492`, and ollie `:1473` via `:1471`). `reset()` here would restart the clip every frame. |
| Cross-clip | `reset()` → `timeScale=1` → weight/fade/play | Neutralizing `prev`, any other action, or any ped action | Neutral base is a property of the **selected** action only. Writers after `playClip` in the same tick overwrite it where needed — that ordering is what makes the rule safe. |

Forbidden variants: TS=1 on the no-op path; unpausing in callers instead
of `playClip` (misses car `:1495`, which has no writer); generalizing
to a loop over mixers/`__rsw.pedestrians`; restoring S2 values **before**
the inner `playClip:1192` (S1's `reset()`+TS=1 would erase them —
restore stays after, playclip §3).

### 2.2 S-P1 in `resetPlayback` — rigs-only loop (rides inside M2)

```js
// Hard-boundary backstop: unpause + neutralize STALE scales on PLAYER
// rigs only. Iterates rig.actions — the shape guard rejects ped objects
// (ped.action singular, :2008; no `actions` key) and procedural rigs.
function resetPlayback(rig) {
  if (!rig || !rig.actions) return;
  for (const k of Object.keys(rig.actions)) {
    const a = rig.actions[k];
    a.paused = false;
    a.timeScale = 1;
  }
}
```

Call-site diffs (exact anchors; boundaries only, §1.4):

```js
// setVeh, inside loop :3972-3976:
for (const key of Object.keys(rigs)) {
  resetPlayback(rigs[key]); rigs[key].emoteT = 0; /* …existing… */
}
// startRun, loop :5851 (double-fire via setVeh:5875 is idempotent — keep):
for (const k of Object.keys(rigs)) { resetPlayback(rigs[k]); rigs[k].emoteT = 0; /* … */ }
// quitToTitle, after clearTransientOverlays() :6038:
for (const k of Object.keys(rigs)) resetPlayback(rigs[k]);
```

Hard rules: signature takes a **rig**, never a mixer or a ped; no
`pedestrians` iteration anywhere in the diff; writes only
`paused=false`+`timeScale=1` (no `time=0`, no `reset()`, no `stop()`,
no `currentAnim` change — resetplay §2.1); direct assignment, not
`setEffectiveTimeScale(1)` (warping is never used in game code).

### 2.3 S2 interaction (swap) — where the guard is most likely broken

`swapRiderVariant` is the one place S1's neutral rule is deliberately
overwritten: capture `prevPaused` beside `prevTS` (`:1181-1182`, **before**
`stopAllAction` teardown `:1183`), restore `time`/`timeScale`/`paused`
**after** `playClip(rig, prevAnim)` (`:1192-1195`, with `if (prevTS)`
replaced by `if (prevAction)` so TS=0 survives). S-P1 note for the
patcher: this preservation is player-rig-only by the same shape — the
swap loop iterates `Object.keys(rigs)` (`:1176`) and peds are never
rebuilt there (`initPedestrians` is one-shot, `:1983`). Do not "fix"
the asymmetry; it is the guard.

### 2.4 S-P2 — S3 tick mode-gate mirroring the ped caller

```js
function tickPlayerAnimations(dt) {
  const rig = rigs[player.vehType || player.type];
  if (!rig || !rig.mixer || dt <= 0) return;
  if (state.mode !== 'play') { rig.mixer.update(0); return; } // S3/S-P2: mirror ped caller-gate (:6185→:6537)
  /* …emote branch :1443 onward unchanged… */
}
```

Placement is the spec: **after** the `:1439` rig/mixer/`dt` guard (so
procedural rigs and `dt<=0` keep their existing early-outs) and
**before** the emote branch `:1443` (so `emoteT`/`bailT`/`ollieT`/`idleT`
and the `pendingVictory` check `:1452` cannot drain behind pause).
`mixer.update(0)` re-binds the held pose without advancing time — the
rider equivalent of the ped skip-update freeze (`:2038-2042`), and the
only visible behaviour change of S1–S4 (poses freeze behind
pause/title; a swap made while paused shows bind pose behind the panel
until the resume tick — acceptable, panel covers it; proof §5 row 4).
Rejected alternative: gating the `frame()` caller `:6974` instead —
would freeze by absence-of-bind rather than re-bind, and splits the
mode rule across two functions; the in-tick gate keeps `frame()`
untouched and self-documents next to the ped precedent. No ped code
changes in S-P2, ever.

## 3. Slice order vs resetplay S1–S4/M2

This spec introduces **no new slices** — it attaches guards and proof
rows to the existing sequence (resetplay §5: S1 → S2 → S3 → S4 → M2):

| Resetplay slice | S-P attachment | Lands as |
|---|---|---|
| **S1** `playClip` unpause + neutral | **S-P1a** §2.1 (scope comment + placement rules) | Same commit; guard costs two lines. Neutral today. |
| **S2** swap preservation | **S-P1 proof** (§5.1 swap matrix is mandatory in S2's bar — swap is where ped collateral would first appear) | Same commit as S2. |
| **S3** tick mode-gate | **S-P2** §2.4 (ped caller as justification + acceptance precedent) | Same commit as S3. Only slice with visible change today → phone check. |
| **S4** boundary timer clears | — | Unchanged. |
| **M2** `resetPlayback` | **S-P1b** §2.2 (rigs-only loop + shape guard) | Same commit as M2; lands last per resetplay §5 (backstop after S1). |

Each slice stays independently revertible; the §5.1 ped row must be
green **before and after** every one of S1/S2/S3/M2 (control case).
Nothing here waits for clipreuse seek-hold — S-P1/S-P2 are what make
seek-hold safe to land later (playclip §5 order preserved).

## 4. Top risks

| # | Risk | Severity | Mitigation in this spec |
|---|---|---|---|
| PG1 | **Neutral-reset collateral** — S1/M2 generalized past `rig.actions` resets `PED_TS 1.77→1`: gait −44%, ground speed unchanged (foot-skate). Process risk; zero such writes today (§1.2). | High (process) | §2.1/§2.2 shape guard + scope comments; §5.1 swap-matrix assertion + force-fail check. |
| PG2 | **"All mixers" helper** — patcher iterates `__rsw.pedestrians` or accepts a mixer param in `resetPlayback`. | High (process) | Signature takes `rig` only (§2.2); `.actions` shape rejects peds; §5.2 probe calls helper/`playClip` on a ped object and asserts no-op. |
| PG3 | **TS=1 on the no-op path** — redundant today (writers rewrite same-tick) but fights a future charge-scrub scale; `reset()` on no-op restarts bike/car clips every frame. | Medium | §2.1 placement table: no-op writes `paused` only. |
| PG4 | **S2 restore misplacement** — restore before inner `playClip:1192` (erased by S1) or keeping `if (prevTS)` (drops TS=0, live L2 standstill frame). | High (process) | §2.3 precedence note; anchors `:1181-1182`/`:1192-1195`. |
| PG5 | **S3 gate misplaced** — after emote branch `:1443`: timers still drain behind pause (L1 persists). At `frame()` caller: no re-bind, split rule. Cosmetic edge: swap-while-paused shows bind pose until resume tick. | Medium | §2.4 exact placement (`:1439` guard → gate → `:1443`); §5 row 4 asserts resume-tick recovery. |
| PG6 | **Future multi-clip peds (pedmixer L-P1)** reuse rider `playClip` neutral-1 for Walk re-entry — PG1 in miniature. | Medium-latent | Out of scope here; any such feature must restore `timeScale=PED_TS` explicitly on Walk re-entry and re-run §5.1. |
| PG7 | **Line drift** — anchors already moved `93fc92e→726782d` (ped caller `6488→6537`, gate `6156→6185`). | Low | Re-grep symbols (§1.3 drift map) before patching; this spec pins `726782d`. |

## 5. Proof bar (probe + phone 390×844; headless alone ≠ acceptance)

Seam: `window.__rsw.pedestrians` (`:1909`, refreshed `:2026`) — per ped
sample `{action.time, action.timeScale, action.paused}` plus identity of
the action object. Rider rows use direct `rig.actions` inspection (or
mixerleaks M3 `__rsw.rigState()` if landed). Zero console errors
throughout. **Row 1 must pass before and after every S1/S2/S3/M2 patch.**

1. **PED_TS swap-matrix invariant (S-P1 gate, mandatory in S1/S2/S3/M2
   bars):** capture baseline immediately after ped spawn, then after
   **each** step assert for every ped: `action.timeScale === 1.77`,
   `action.paused === false`, `pedestrians.length` unchanged, and each
   `action` is the **same object** as baseline (peds are never rebuilt):
   (a) `setVeh` cycling all built types (`skate,bike,car,pickup,suv`
   `VEH:197-207`, plus `police/taxi/farm/trail:209-216` if built);
   (b) `swapRiderVariant` through `A–E` (`RIDER_VARIANTS:925-931`);
   (c) pause→resume; (d) `startRun` restart; (e) `quitToTitle`→`startRun`.
   Force-fail check: in a scratch probe build only, temporarily
   generalize the helper to `pedestrians` — this row **must** fail
   (`timeScale→1`); if it passes, the row is not wired. Never ship the
   probe build.
2. **Shape-guard rejection (S-P1 structural):** probe-only calls
   `resetPlayback(ped)` and `playClip(ped,'Walk')` on a live ped object:
   both no-op, `ped.action.timeScale` still `1.77`, `ped.action.time`
   continuous (no reset). (After M2 lands; before M2, assert the
   `playClip` half only.)
3. **Ped control regression:** player parked 5 m away, 2 s sample:
   Δ`s` rate ≈1.4 m/s, Δ`action.time` rate ≈1.77×dt (mod duration);
   player <2.5 m: `s`/`action.time` frozen, resume from held `time`
   with no jump >1 tick (pedmixer §5.2, unchanged).
4. **S3/S-P2 gate:** Wave emote + separately mid-bail + mid-coast:
   snapshot timers + `action.time`/pose, pause 4 s (incl.
   `document.hidden` path) and separately title/over: rider values
   unchanged throughout (no drain — currently fails, L1); resume →
   predicate-correct playback within 1 tick. Pause-menu vehicle/rider
   swap while paused → resume recovery within 1 tick (PG5 cosmetic).
5. **Rider mechanism rows** (resetplay §6 / playclip §7, restated):
   swap-back unpause (`BikePedal`/`CarDrive` playing within 1 tick,
   bike TS ≈ cadence writer's value); restart-into-freeze frame-1
   unpaused + S4 timers 0; charge→takeoff `SkateOllie.paused===false`,
   `timeScale===1/ollieT`; rider-swap mid-hold preserves `paused` and
   `timeScale===0` verbatim. Re-run row 1 in the same session after
   each (collateral guard).

Skipped: live-device run (CLOUD/LIGHT — no browser opened this pass);
three.js fade/weight behaviour of a frozen fading-out prev action
(visually negligible at 0.15 s, flagged not modelled); ped
statue/boundary polish (pedmixer M-P2, phone-evidence-gated, out of
scope). Risk: `game.js` line numbers drift fast — re-grep before
implementing.

# SWARM3 2026-12-14 — Entrance loot-toggle timing audit (enttoggle)

Scope: junction `rogersville-world` only, game HEAD `726782d` (verified this
pass: `git rev-parse --short HEAD` = `726782d`). Cloud/light — no code edits,
no browser. Parents: `SWARM3_20261214_entgate.md` (gate spec, written at
`93fc92e`), `SWARM3_20261214_entsplit.md` (ratified subgroup spec G1–G4 at
`726782d`). This lane audits **timing only**: when each visibility/collider
write fires relative to `state.survival`, and what state survives each path.
Anchor drift from the brief (brief quoted entgate-era lines): `startRun`
state-write `:5804`→`:5832`, quit clear `:6016`→`:6045`, over-inert guard
`:6156`→`:6185` at `726782d`. Re-grep by symbol before patching.

## Verdict: SOUND-BY-CONSTRUCTION — if unconditional + clear-then-push; today FAIL by construction

`setEntranceGate` **does not exist at `726782d`** (grep `web/`: 0 hits; §1).
The timing design inherited from entsplit — helper writes beside loot-show
`game.js:5905`, loot-hide `:5990`, init default-off replacing `:6959` — is
correct on every path **iff** the stop-side write is the literal
`setEntranceGate(false)`, never keyed on `state.survival`. The two stop
callers clear that flag at opposite moments (`startRun :5832` *before*
dispatch `:5878`; `quitToTitle :6045` *after* stop `:6044`), so any keyed
write works on the start path and silently no-ops on the quit path — the
existing `syncVehButtons` call inside stop already exhibits exactly this
divergence (`:5994` comment claims "already false here", true only via
`startRun`). `finishSurvival*`, dawn-cycle, and pause correctly need **no**
write: frozen-inert in `over`, intra-run, and mode-preserving respectively.
Headline answer: **state at title after quit from a survival night** —
spec: barricade hidden, `extraColliders.length === 0`, signage on; today at
`726782d`: barricade visible + 4 live (inert) colliders, because nothing
ever toggles them off.

## Glossary (6)

- **Gate write** — one `setEntranceGate(on)` call: `barricade.visible = on`
  + in-place collider swap. Spec-only today; three callsites (entsplit G2–G4).
- **Loot precedent** — the coupled show/hide the gate mirrors: hidden at
  init `:6932`, shown `:5905`, hidden `:5990`. Loot writes are unconditional
  literals inside null-guards — the gate must copy that, not invent keying.
- **Keyed vs unconditional write** — `setEntranceGate(state.survival)` (or
  `if (!state.survival) …off`) reads a flag whose value differs between the
  two stop callers; unconditional `setEntranceGate(false)` cannot diverge.
- **Clear-then-push** — `extraColliders.length = 0` then conditional push
  (entsplit G1). Makes ON idempotent across restarts; push-alone duplicates.
- **Frozen-in-over** — gate (and loot) left as survival left them when
  `finishRun` enters `over`; `update` early-returns `:6185`, so nothing
  consumes the stale state until the next `startRun` re-dispatches `:5878`.
- **XOR divergence** — `barricade.visible ≠ (extraColliders.length === 4) ≠
  probe-hit`. Impossible with one helper; guaranteed by any second writer
  or a keyed/dropped write (§4).

## 1. Toggle-site inventory (every point, `726782d`)

Current writers of entrance visibility/colliders: **none for visibility,
one push for colliders.** Grep `web/` for `entrance.group|group.visible|
extraColliders|setEntranceGate`: visibility writes exist only for loot
(`:5905/:5990/:6932`); `extraColliders` appears at decl `:2426`, loop
`:3855`, length-gate `:6389`, push `:6959` — never cleared, never reassigned
(`const`, consumers read the live array).

| # | Site | File:line | Today | Spec (entsplit) |
|---|---|---|---|---|
| T0 | Build | `entrance.js:163-164,280` group `rogersville-entrance`, `scene.add`; colliders `:212`×3 jerseys, `:230` car; merge `:269-272`; return `:282-287` | `visible` never written → three.js default `true`; subgroup absent (flat 10 children) | E1/E2 subgroup `barricade` (concrete/burnt/steel/rust), default visible *in the builder* |
| T1 | Init push / default | `game.js:6917-6961` `initSurvival`: `createEntrance :6919`, loot hidden `:6932`, `survival=` `:6955`, `extraColliders.push(...) :6959` | **Unconditional push, never cleared** — gate ON from load, all modes incl. title | G2: replace `:6959` with `setEntranceGate(false)` (helper resolves: `survival` assigned `:6955` first) |
| T2 | Init order / hide-loop | `game.js:7025-7028` town-mesh capture excludes `rogersville-entrance`; Blender-load hide `:2401` iterates `townMeshes` only | Entrance can never be hidden by the town hide-set (by name, belt-and-braces after capture `:7021-7024`) | Unchanged; subgroup is not a scene child → never captured |
| T3 | Start ON | `game.js:5896-5905` `startSurvivalMode`: `loot.reset() :5903` → `loot.group.visible = true :5905` | Loot only | G3: `setEntranceGate(true)` beside `:5905` |
| T4 | Stop OFF | `game.js:5986-5996` `stopSurvivalMode`: guard `if (survival) :5988`, `hud.hide :5989`, loot hide `:5990`, swarm clear `:5991`; then `syncVehButtons :5994`, `applyTimeOfDay('Noon') :5995` | Loot only | G4: `setEntranceGate(false)` beside `:5990`, **unconditional literal**, inside `:5988` guard |
| T5 | Helper (proposed) | after `pushOutExtra :3889` (entsplit G1) | — | `e.barricade.visible = on; extraColliders.length = 0; if (on) push(...e.colliders)`; null/`barricade` guard first |
| — | `quitToTitle` | `game.js:6043-6047` | Delegates to stop; **no own write** (correct, §2.3) | No write (a second site = second divergence chance) |
| — | `finishSurvival` / `finishSurvivalDeath` | `game.js:6095-6127` / `:6134-6168` via `finishRun :6066-6068` | Hide HUD/useBtn (+swarm clear in `:6109` only); loot stays visible; **no stop, no gate write** | Deliberately untouched (§2.5) |
| — | Dawn (cycle wrap) | `game.js:6463-6492`, wrap `:6465`, loot refill `:6471` | Day+1, refill, flags reset; **no mode toggle, no visibility write** | No write needed (§2.6) |
| — | Pause/resume, tab-hide | `pauseGame :6005`, `resumeGame :6017`, `visibilitychange :4096-4097` | Mode-only; gate untouched | No write (§2.7) |
| — | Reload (page) | no `location.reload` anywhere in `web/` (grep 0); fresh `fetch town.json :7011` → `initSurvival :7029` | Full reset: fresh array `:2426`, T0/T1 replay → today's always-on | T1 default-off replayed; gate state is **never persisted** (store keys: day/emptied/objIndex/lastReport — no entrance key) |
| — | Standalone test page | `entrance_test.html:114,122` | `createEntrance` direct; expects visible set piece | Unchanged by design: builder defaults visible, `game.js` init hides; test page never calls the helper |

Consumers (readers, never writers): `pushOutExtra` loop `:3855` (accumulates
dx/dy per hit — duplicates double-push, §3); player pass length-gate
`:6389-6401` (bail/halve `:6397-6400`); exposed on `window.__rsw :2436-2437`.
No consumer caches the array, and no toggle can fire mid-`update`: all
writers run synchronously in event handlers/`startRun`, while `update`
runs only inside `frame()` between events (`:6973`).

## 2. Timing traces per path

Notation: `S` = `state.survival`, `G` = gate (barricade visible ⇔
`extraColliders.length===4` ⇔ probe-hit), today → spec.

### 2.1 Fresh load / reload → title
`fetch :7011` → `buildWorld :7020` → capture excludes entrance `:7025-7028`
→ `initSurvival :7029` (T1) → `placePlayer :7033` → park at
`survival.spawn :7035-7040` → `mode='title' :7043`. `startRun`/`stop` never
called, so **init is the only write that can set title state**. Today:
`G=ON` behind the title camera parked at the spawn. Spec: `G=OFF`, signage
on. Reload = identical trace (no persisted gate state to resurrect wrongly —
but also nothing to save a missing T1: omit G2 and reload is always-on).

### 2.2 `startRun` survival (survive-btn `:4082`; Enter-from-title `:4026-4028` forces `true`; R/restart/again preserving `:4021-4023,:4086-4087`)
`:5831 isSurvival = survivalMode===true && !!survival` (pre-init `null`
forces skate) → **`:5832 S=isSurvival` BEFORE dispatch** → `placePlayer
:5867` → `setVeh :5875` (reads S; comment `:5874` relies on this timing) →
`:5878 startSurvivalMode()` → loot reset/show `:5903/:5905` → spec `G=ON`
here (T3). No frame renders between `:5832` and `:5905` (synchronous;
render at `:6981` only after `update`), and collision runs only in
`update`, so placing the player (`:5867`) before the gate opens is safe —
nothing can consume the intermediate state.

### 2.3 `startRun` non-survival (play `:4083`, free `:4084`, over-free `:4088` — all `false`)
`:5832 S=false` first → `:5878 stopSurvivalMode()` → T4 `G=OFF` beside loot
hide `:5990`; `syncVehButtons :5994` here **does** see `S=false` (comment
accurate on this path only). Fires on *every* skate start incl. the first
from title — spec OFF must be a safe no-op when already off (it is:
assignment + `length=0`, §3). Pre-init (`survival===null`): `:5988` guard
skips T4; helper's own guard (T5) covers any placement outside it.

### 2.4 Quit to title from survival night — the divergent path (headline)
Survival night, `G=ON` → pause (`P`/Esc `:4017-4019` or tab-hide `:4096`)
→ quit-btn `:4089` (paused) / over-quit `:4090` (over) → `quitToTitle
:6037`: → **`:6043 if (S)` still TRUE** → `:6044 stopSurvivalMode()` (T4:
spec `G=OFF` — works *only* because the write is unconditional; inside the
same call `syncVehButtons` still reads `S=true`, so `survivalVehBlock
:3917` keeps vehicles dimmed — pre-existing divergence, §4 risk 1) →
**:6045 `S=false` AFTER stop returns** → `mode='title' :6048`. No
re-park: `quitToTitle` never calls `placePlayer`/spawn-reset, so the title
backdrop is wherever the player quit (fresh-load park `:7035` is load-only).
Spec end state: **`G=OFF` at title** (signage on, 0 colliders, probes
miss). Today: **`G=ON` at title** (visible barricade + 4 inert colliders;
`update` returns `:6185` in title, so the error is visual-only until the
next `startRun` resyncs — which is why the proof must assert *at title*,
§5 P2). Quit from skate: `:6043` false → stop not called at all → relies on
the already-OFF invariant (§2.3 left it off; assert it).

### 2.5 Death / day-end → `over` (deliberately untouched)
Routes: health `<=0` `:6216`, swarm hit `:6882` → `finishRun('death')
:6057`: `mode='over' :6060` **first**, then `:6066 if (S)` (still true —
nothing clears S here) → `finishSurvivalDeath :6134`: HUD hide `:6148`,
useBtn `:6149`, **no loot hide, no stop, no gate write**. `finishSurvival
:6095` (timer path; unreachable in untimed survival per `:6092-6094` — S
runs are untimed `:5836`, `finishRun('timer') :6207` needs `state.timed`)
mirrors it plus swarm clear `:6109`. In `over`, `update` early-returns
`:6185-6188`: no player pass `:6389`, no traffic/ped update — `G=ON` (and
loot visible) frozen behind results is **inert**, exactly the loot
precedent. Every exit resyncs via `:5878`/stop: again `:4087` (S preserved
true → T3 ON), over-free `:4088` (`false` → T4 OFF), over-quit `:4090`
(S still true → stop → OFF), Enter-from-over `:4026-4028` (preserved → ON).
Adding gate-off here buys over-screen cosmetics only, at the price of a
write from inside `update` (death fires mid-tick at `:6216`/`:6882`) and a
second writer — spec's "leave it" is correct; assert frozen, don't patch.

### 2.6 Dawn (untimed cycle wrap, intra-run)
Inside `update` survival branch `:6454`: `cycle += clockDt :6463` → wrap
`:6465` → day+1 `:6467`, store `emptied=[] :6469`, `loot.load :6471`, flags
reset `:6473-6477`, `syncVehButtons :6479`. Mode never leaves survival-play;
loot stays visible, so the gate correctly stays **ON with no write**. Dawn
in `startSurvivalMode` (`:5920-5937`, day-adopt/refill) is run-start, not a
second dawn — T3 at `:5905` precedes it and is day-independent. Hazard to
guard in review: a future "dawn = stop+start" refactor would flicker the
gate mid-frame (after this frame's player pass `:6389`); assert `G`
unchanged across the wrap tick (§5 P3).

### 2.7 Pause / resume / in-place restart
`pauseGame :6005` / `resumeGame :6017` change mode only — `G` untouched,
correct (loot likewise). `R` while paused `:4022` routes through §2.2 with
S preserved. Idempotence load-bearing case is §2.2-from-play: survive → `R`
×3 → T3 fires 4× with no intervening T4.

### 2.8 Failed/pre-init load
`loading` guard `:5828`; `!!survival` forces skate `:5831` → T4 null-guarded
`:5988`. Builder defaults (T0) mean no visible-write is even possible before
`initSurvival :7029`. Safe no-op iff T5 keeps its guard (§4 risk 3).

## 3. Double-toggle idempotence

| Repeat | Visibility write | Collider write (spec clear-then-push) | Verdict |
|---|---|---|---|
| T3 ×N (R/again/Enter-from-over, survival→survival) | `visible=true` ×N — idempotent | `length=0` + push 4 each time → stays 4 | Safe **only with clear**; push-alone: 4→8→12, `pushOutExtra :3855` re-hits same pts, accumulates dx/dy (`:3884-3885`) → double-eject through far face |
| T4 ×N (every skate `startRun :5878`; quit after frozen-over) | `visible=false` ×N — idempotent | `length=0` ×N → stays 0 | Safe; also safe when already off from T1 |
| T4 then T3 (quit→survive) | off→on | 0→4 | Safe (§2.4→§2.2) |
| T3 without T4 (death→again) | on (already on) | stays 4 | Safe — this is why frozen-in-over needs no write |
| Hypothetical finish-write (rejected) | off in `over` | 0 in `over` | Harmless but pointless: next start re-dispatches anyway; costs a mid-`update` writer (§2.5) |

`survival.entrance.colliders` (source array, `entrance.js:212,230`) is
never mutated — spread copies refs — so `entrance_test.html:115,163-167`
(`colliders.length===4`) holds in every mode. Contrast traffic: re-hidden
*every frame* in survival `:6532-6533`; the gate has no per-frame re-assert,
which is precisely why its state persists (and why frozen-in-over is a
feature to assert, not a leak to chase).

## 4. Top 5 risks

1. **Keyed write diverges quit vs start (highest).** `setEntranceGate(
   state.survival)` or `if (!state.survival) off` in stop: works via
   `startRun` (`:5832` first), no-ops via `quitToTitle` (`:6044` before
   `:6045`) → `G=ON` at title, visual-only, invisible to collision probes
   in title (`update` inert `:6185`). Precedent already bitten:
   `syncVehButtons` in stop (`:5994` comment vs `:3917` read) leaves
   vehicles dimmed after quit-from-survival until the next sync — the gate
   must not copy that pattern. Fix is one literal (T4); proof is P2's
   quit-row.
2. **Clear dropped in editing → restart duplication.** T3 without
   `length = 0`: `R`/again/Enter-from-over grow 4→8→12…; sequential push
   accumulation `:3884-3885` ejects the player. Load-bearing line; P3
   counts it.
3. **Partial patch / second writer → XOR.** Builder-without-helper → T5
   guard no-ops → walk-through ghost wall; helper-without-builder →
   `e.barricade` undefined → always-on (today); any later "cleanup" write
   in `finishSurvival*`/`quitToTitle`/dawn recreates divergence. Single
   helper + P1 grep is the mitigation; guard fails *safe-direction varies
   by half* — P1 must catch both halves, not just runtime.
4. **Init/reload default missed or misplaced.** Omit T1 → title/fresh-load
   `G=ON` (today's bug persists behind a passing start/stop matrix).
   Misplace it inside `createEntrance` → `entrance_test.html` blank.
   No persisted gate state exists to backstop either error (§2.1).
5. **Frozen-in-over misread as a bug → reflexive finish-write.** Loot has
   the identical frozen-visible-in-over behaviour (`:6148` hides HUD only);
   "fixing" only the gate makes the two coupled sets inconsistent in
   `over`, adds a mid-`update` writer (`:6216`/`:6882` call sites), and
   still resyncs redundantly at next start. Same reflex risk at dawn
   (§2.6). Assert inert; revisit only as a deliberate cosmetics slice
   covering loot too.

## 5. Slices (sequenced)

- **S — proof harness (test-only, do first/with M):** headless mode-matrix
  asserts (§6 P1–P3) via existing `window.__rsw` exposure (`pushOutExtra
  :2437`, `survival :6960`, `state :2437`). No game change. Catches risks
  1–4 before any patch lands; fails today by construction.
- **S — adjacent pre-existing fix (separate call, not bundled):**
  `syncVehButtons()` once more in `quitToTitle` after `:6045` so quit-path
  dimming clears like the start path (§2.4). One line, different writer —
  bundle only on boss confirm; do not let it smuggle a gate write into
  `quitToTitle` (T4 already covers the gate).
- **M — entsplit gate patch (the audited design):** `entrance.js` E1+E2 +
  `game.js` G1–G4 (T5/T1/T3/T4), slot E3 only if boss confirms CLOSE.
  Passes §6 in full. Unconditional T4 + clear-then-push T5 are
  non-negotiable per risks 1–2.
- **L — post-gate actors:** Hollow `pushOutExtra` wiring (hollowextra
  S1/S2, after M so Hollow never meets skate colliders) and survival ped
  masking (entgate §3.2 residual). Independent; neither blocks M.

## 6. Proof bar — mode-matrix asserts (binding; assertions to run, not results)

Counters via `window.__rsw`: `barricade.visible` (spec `survival.entrance.
barricade`), signage = outer-group children visible (6: 3 planes + wood +
green + skirt), `extraColliders.length` (probe via `pushOutExtra(
1540,-2412.6,0.45)[2]` jersey centre and `(1540,-2420,0.45)[2]` car
centre), `survival.loot.group.visible` (parity column), `state.survival`,
`state.mode`. **XOR assert in every row:
`barricade.visible === (length===4) === (either probe hits)`; signage
visible in every row** (separate assert so a whole-group-A regression fails
loud). Pre-patch prediction at `726782d`: every OFF row fails (T1 always-on).

- **P1 Static.** Grep `web/` for `setEntranceGate|barricade|extraColliders|
  entrance.*\.visible`: writers = T5 helper + T1/T3/T4 calls only; zero
  writes in `quitToTitle`, `finishSurvival*`, dawn block `:6465-6492`;
  hide-loop exclusion `:7027` intact; skirt parent = outer group.
- **P2 Mode matrix (rows = transitions, assert full state vector each).**
  (a) fresh load → title: signage on, barricade off, len 0, probes miss,
  loot off. (b) title → survive: all flip ON (barricade on, len 4, both
  probes hit, loot on). (c) **survival-night → pause → quit → title:
  barricade off, len 0, probes miss, signage on, loot off** (headline;
  run it specifically — the play-btn path (d) passing proves nothing about
  (c)). (d) title → timed/free: OFF row. (e) over → over-free `:4088`:
  OFF row; over → over-quit `:4090`: OFF at title. (f) pause → resume:
  state vector identical pre/post pause.
- **P3 Idempotence + frozen states.** Survive → `R`×3 → again: len stays 4,
  probe push-out delta equals single-collider value each time. Survive →
  death → `over`: assert **frozen ON** (barricade on, len 4, loot on) with
  `update` inert (no `pushOutExtra` consumption observable), then again →
  ON/len 4, over-free → OFF. Dawn wrap (force `cycle` past `:6465`):
  barricade/len/loot unchanged ON across the tick, day incremented.
  Reload mid-survival-night → row (a) exactly.
- **P4 Behaviour.** Skate US-72 x=1540 crossings: player passes former
  barricade line, no bail/`hitAny` slow (`:6397` path untaken); rendered
  traffic incursion 0 (centres may cross coordinates — assert visibility-
  ANDed form, entgate §Glossary). Survival head-on jersey/car outcomes
  identical to pre-patch (bail/halve `:6397-6400`).
- **P5 No-regression.** Rendered entrance meshes: survival 10, skate/title
  6; `entrance_test.html` still renders full set piece,
  `__entranceTest.entranceCalls===10`, `colliders.length===4`, spawn
  `{1500,-2405,1.885}` unchanged; survival objective step 1 (`:6905-6906`)
  still completes in survival.
- **P6 Acceptance.** Desktop counters supporting; phone spot-check
  (390×844: title → survive → pause → quit → title backdrop → free skate
  crossing x=1540) is acceptance per repo rules — desktop alone never
  closes M. Screenshot title-after-quit-from-night specifically.

---
Skipped: no browser/device run (lane), so P2–P6 are code-traced asserts
from `entrance.js` + `game.js:2426,3853,4021-4029,4082-4090,5827-6055,
6095-6188,6388-6401,6463-6492,6882,6917-7043` at `726782d`; the entsplit
patch itself (T5/T1/T3/T4, E1–E3) is **not applied** — every spec-state
claim above is conditional on it landing as written. Unresolved: only
boss calls carried from entsplit (E3 slot bundle timing; §5 S-adjacent
`syncVehButtons` bundle) — timing design itself needs no further decision.
Risk: anchors rot with `game.js` churn — re-grep by symbol at apply time.

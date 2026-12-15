# SWARM3 2026-12-14 — Objectives test hook + drift-fix spec

> Design only (cloud/light): no browser, no code edits. Verified at junction
> HEAD `93fc92e`: `web/objectives.js`, `web/objectives_test.html`,
> `web/game.js` (steps/boot/bank/HUD slices), `web/survival_hud.js:391-396`,
> prior lanes `SWARM3_20261214_testpages.md` (§2 objectives row, §3.3, §4 R1/R2,
> §5 slice M) and `SWARM3_20261214_onboarding.md` (M1 distance, L1 micro-chain).
> Line numbers are HEAD-accurate; the brief's `:6876` distance-discard ref has
> shifted to `:6886` (see §2).

## Verdict

**GO, in this order: extract `SURVIVAL_STEPS` to one imported module →
page hook + in-page self-check → ship distance at both HUD sites → runner
consumes `__testResult`.** Today the objectives page proves nothing about the
shipped chain: its `STEPS` copy differs from `SURVIVAL_STEPS` on all 3 steps
2 of the 3 shipped centres fail the page's own radii (§2), it exposes no hook
and asserts nothing, and no runner exists. The fix is small because the seams
already exist: `objectives.js` is a pure module (`web/objectives.js:1-10`)
whose `onUpdate` already emits distance (`:38-46`), the page already renders
it (`objectives_test.html:119`), and the shipped game already exposes
`__rsw.survival` + `__rsw.survivalStore()` (`web/game.js:6909,5248`). What is
missing is (a) a single source for the steps both sides import, (b) a hook
contract on the page, and (c) the shell keeping the emitted distance instead
of discarding it at two sites (§3). The post-chain generic void
(`web/game.js:6894,6900,5561`) is onboarding L1/L3 scope — this spec makes it
observable and length-parameterised, it does not redesign it.

## Glossary (6)

- **Hook** — a `window.__*` object a page publishes for an external driver;
  the only contract a runner may depend on (testpages glossary). Here:
  `__objectivesTest` (live controls) + `__testResult` (verdict) on the page.
- **Bank** — persisted chain progress: shell writes `objIndex` to
  `rsw.survival.v1` on advance (`web/game.js:6891`) and replay-restores it,
  muted, at survival start (`:5878-5891`). Test-page-local; the synthetic
  page has no storage and must never gain any.
- **Emit / bucket** — `objectives.js` calls `onUpdate` only when the target
  changes or the 5 m distance bucket moves (`web/objectives.js:84-89`); there
  is no per-frame distance. Any "live distance" assertion that ignores
  bucketing is wrong by construction.
- **Drift** — page copy ≠ shipped source at HEAD; undetectable while nothing
  imports the shipped value or runs the page (testpages glossary).
- **Synthetic page** — a `web/*_test.html` around one module; it never loads
  `town.json`/GLB/`game.js` (testpages glossary). The drift fix must preserve
  this: the page imports a data module, it does not boot the game.
- **Post-chain void** — after the hall step the objective line becomes the
  generic "Survive the swarm — build and hold" (`web/game.js:6894,5561`) with
  no sequenced next lesson (onboarding glossary). Out of scope to fill here;
  in scope to expose `done` so filling it later is testable.

## 1. Current objectives + test audit (HEAD `93fc92e`)

| Surface | Evidence (file:line) |
|---|---|
| Pure tracker | `createObjectives({steps,onUpdate,onComplete})` → `{update,current,stepIndex,progress,reset,setSteps}` (`web/objectives.js:10,119`). `normalize` drops non-finite / `radius<=0` steps (`:16-36`); advance when `distance <= radius`, tests current step only (`:55-91`); `onComplete` once, before final `emit(0)` (`:68-74`); `reset()` clears index/bucket/done but does **not** emit (`:106-110`). |
| Shipped steps | `SURVIVAL_STEPS` = sign `(1536,-2430,r16)` "Pass the Rogersville town sign", strip `(2255,-2655,r45)`, hall `(2318,-2568,r24)` "…: Town Hall" (`web/game.js:6854-6864`). Local `const`, not exported; `game.js` is a boot module with no exports (`:16-27` imports, `index.html:285`). Comment already claims "single source" (`:6852-6853`) — true in-game, false for the test page. |
| Page steps (drift) | `STEPS` = sign `(1560,-2422,r22)` "Leave…", strip `(2250,-2680,r35)`, hall `(2318,-2540,r26)` "Find a place to hole up" (`web/objectives_test.html:60-64`). Centre offsets vs shipped: sign 25.3 m, strip 25.5 m, hall 28.0 m (computed, §2). |
| Page assertions/hook | **None.** Visual advance via `onUpdate` (`:115-131`), completion text (`:123`), distance in `#dist` (`:119`). Manual WASD/click-teleport (`:36-37,243-251`); dead `stepAt()` (`:145-151`, never called); Reset button rebuilds a **new** instance via `build()` (`:137-143,252`), never calls `objectives.reset()`. No `window.__*` anywhere. |
| Shell distance discard | `onUpdate: ({ step, index }) => …` (`web/game.js:6886`) destructures away `distance`/`total`; renders `step.text` only (`:6895`). **Second site the onboarding lane did not name:** the 200 ms HUD refresh re-reads `objectives.current()` and overwrites the line with `step.text` (`:5556-5561`) — fixing only `:6886` flashes distance for ≤200 ms then erases it. |
| Bank / restore | Advance banks `saveSurvivalStore({objIndex:index})` (`:6891`, key `rsw.survival.v1` `:4258`); start resets then muted-replays centres (`:5878-5891`), presets `lastObjective`. `sanitizeObjIndex` clamps to a **hardcoded `3`** (`:4295-4298`) — a second copy of chain length. No test references objectives anywhere in `tests/` (grep: 0 hits); `tools/run_testpages.py` does not exist yet. |
| Game probe surface | `window.__rsw.survival` = `{hud,objectives,lastObjective,…}` (`:6906-6909`); `__rsw.survivalStore()` (`:5248`). Missing: steps identity, last emitted distance. |

### Why the drift is functional, not cosmetic

Computed from the two literal tables above: the **shipped sign centre is
25.3 m from the page sign centre — outside the page radius (22) and the page
centre is outside the shipped radius (16)**; same mutual miss at hall
(28.0 m vs radii 26/24). Only strip centres mutually satisfy their radii
(25.5 m < 35 and < 45). So a hook that teleported to shipped centres against
the page copy would stall at steps 1 and 3 while passing step 2 — exactly
the false-confidence class testpages R1 warns about. Re-syncing literals
today fixes nothing structurally; the next balance edit re-drifts silently.

## 2. Drift-proof single source (Slice 0 — prerequisite)

Extract, don't copy, don't police:

```js
// web/survival_steps.js — pure data, no three/DOM/storage (objectives.js:3-4 contract)
// Survives-in-steps legend: one active step at a time; see objectives.js.
export const SURVIVAL_STEPS = Object.freeze([ /* current game.js:6855-6863, verbatim */ ]);
```

- `web/game.js`: delete the local const (`:6854-6864`, keep the §2.3 comment
  intent on the import), add `import { SURVIVAL_STEPS } from './survival_steps.js';`
  beside `:25`. `Object.freeze` is safe: `normalize` copies fields into fresh
  objects (`web/objectives.js:26-33`), and nothing mutates the source.
- `web/objectives_test.html`: delete the `STEPS` literal (`:60-64`), add
  `import { SURVIVAL_STEPS } from './survival_steps.js'; const STEPS = SURVIVAL_STEPS;`
  next to the existing `objectives.js` import (`:57`). Canvas bounds/start
  (`:81-111`) then derive from shipped centres automatically.
- `sanitizeObjIndex`: `Math.min(3, n)` → `Math.min(SURVIVAL_STEPS.length, n)`
  (`web/game.js:4297`). Safe only post-extraction: imports initialise before
  the module body, so no TDZ hazard for early `loadSurvivalStore()` calls —
  this is a concrete reason extraction beats reading `game.js` text.
- Rejected: page `fetch`es/evals `game.js` (boots three/DOM/store — breaks
  the synthetic-page contract); runner re-derives coordinates (testpages
  §3.3 R2, the drift factory); python regex tripwire over copies (polices a
  copy instead of removing it). `pages.yml` ships the whole `web/` tree, so
  the new module deploys with no workflow change.

## 3. Hook contract (Slice 1 page, Slice 2 game surface)

### 3.1 Page hook — `objectives_test.html` (new)

Published once, synchronously after `build()` and **before** the first RAF
frame (`:254-255`), so headless drivers never race the loop:

```js
window.__objectivesTest = {
  steps: SURVIVAL_STEPS,                 // imported ref; identity-checkable in-page
  player, objectives,                    // live refs (player is the mutable dot :111)
  teleport(x, y),                        // set player + update(0,player) → state()
  reset(),                               // objectives.reset() in place + player=start + update(0) → state()
  state(),                               // plain-JSON snapshot, below
  events: [],                            // append-only log: {type:'update',index,total,currentId,distance} | {type:'complete'}
};
window.__testResult = { pass, checks: [{ name, pass, detail }] };  // testpages slice-M shape
```

- `state()` → `{ index, total, currentId, currentText, emittedDistance, done, progress }`.
  `emittedDistance` = last `onUpdate` distance (the instance has no distance
  getter — emit-only, `objectives.js:38-46`); named *emitted* so nobody
  asserts it as live distance inside a bucket. `done` = one `onComplete`
  fired (`index>=total` alone is true pre-start for an empty list,
  `objectives.js:101-104` — don't reuse it raw).
- `reset()` must call the in-place `objectives.reset()` (`objectives.js:106-110`),
  not `build()`'s new instance (`objectives_test.html:137-143`), so a
  runner-held `objectives` ref stays valid; align the Reset button (`:252`)
  to the same path. Note reset does not emit — the following `update(0)`
  emits because `lastBucket` is null. The event log is **not** cleared on
  reset (append-only audit); `state()` is the fresh view.
- Self-check runs on load (survival_hud_test pattern), drives only
  `teleport/reset`, records checks into `__testResult`, renders a one-line
  verdict into the existing `#status`/`#count` area, and **ends with
  `reset()` + pristine-state assertion** so manual WASD play starts at the
  sign. Zero `localStorage` on this page — keep it that way (no bank surface,
  no save-clobber class).

### 3.2 Game surface — minimal additions only (Slice 2)

Existing `__rsw.survival`/`__rsw.survivalStore()` stay the bank/step surface.
Add exactly:

- `window.__rsw.survivalSteps = SURVIVAL_STEPS;` beside `:6909` — runner
  deep-equals canonical `(id,x,y,radius,text,hint)` tuples from the page
  lane vs the game lane (cross-load identity is impossible; tuple equality
  is the honest check).
- `survival.objDistance` — set from `distance` in `onUpdate` (destructure it
  at `:6886`), initialised in `startSurvivalMode`, cleared on completion.
  Muted replay (`:6887`) must not leave a stale value: assign **before** the
  `objMuted` early return or reset it right after the replay block
  (`:5884-5891`). Known acceptable artefact, spec'd not hidden: first live
  emit may wait for a 5 m bucket change (objectives internal `lastBucket`
  was set during replay), so HUD shows text-only until then.

### 3.3 Distance rendering — post-fix expectations (both sites)

- `:6886` callback: `step.text + ' · ' + Math.round(distance) + ' m'`
  (onboarding M1 format, precedent: photo-spot distance HUD), set
  `survival.objDistance = distance`; hint toast behaviour (`:6896`) unchanged.
- `:5559` refresh: same suffix from `survival.objDistance` when `step` and
  `Number.isFinite(objDistance)`. Without this site the fix is a ≤200 ms
  flash — the synthetic page **cannot** catch that (no refresh loop), so
  §5 proof 4 is a game-lane assertion, labelled probe evidence.
- Null step (complete/night): generic texts unchanged (`:6894,6900,5560-5561`),
  no suffix. Distance is bucket-steppy (5 m) by design — preserved, not fixed.

## 4. Per-step assertions (page self-check, length-parameterised)

All expectations read fields from the imported `steps` — no retyped
coordinates/text (one structural literal allowed: ids are non-empty strings).
Loop `i = 0..steps.length-1`; nothing hardcodes 3, so onboarding L1's
extended chain extends coverage for free.

1. **Initial**: after `build()`/`reset()`+update at page start
   (`steps[0]` offset −120/+60, `:110`): `index 0`, `currentId === steps[0].id`,
   `emittedDistance ≈ hypot(120,60)` (±0.01 raw), `#dist` = rounded + ` m`.
2. **Boundary-out per step**: teleport to `(steps[i].x + steps[i].radius + 1, steps[i].y)`
   (having reached step *i* via prior centres) → no advance, `index` unchanged.
3. **Boundary-in / advance per step**: teleport to centre → exactly one
   advance event, `currentId === steps[i+1]?.id ?? null`; on the last step
   exactly one `complete` event, `done`, page text "All objectives complete" (`:123`).
4. **Idempotent centre**: teleport to the same centre again → no second
   advance (next leg ≫ radius), `complete` count stays 1 on the last step
   (`objectives.js:69-72` guard).
5. **Bucket suppression**: from a emitted position, move <5 m within the same
   bucket → no new `update` event, `emittedDistance` unchanged; cross a
   bucket → one event with the new raw distance.
6. **Reset**: mid-chain `reset()` → `index 0`, `currentId === steps[0].id`,
   `done false`; next `update` emits despite identical position/bucket;
   re-completing fires `complete` a second time (log count 2, `done` guard
   cleared at `objectives.js:109`).
7. **Drop-incomplete step**: scratch-negative only (§5.3) — a `radius:0`
   step is dropped by `normalize` (`:25`), changing `total`; the
   `total === steps.length` check (raw imported length vs normalised total)
   must fail loud rather than silently shorten the chain.

Bank assertions (game lane, §5.4): seed `rsw.survival.v1` `objIndex` ∈
{0, 1, 3, 99, −5, absent/corrupt} → after survival start, `stepIndex()` equals
clamp-to-`steps.length`, store value unchanged by muted replay, first live
advance banks `index+1`.

## 5. Runner integration + proof bar (not run in this lane)

Runner shape is testpages §3 (`tools/run_testpages.py`, one root server,
sequential fresh contexts, hook polls, JSON contract, exit 0/1/2). For this
page it **replaces** the §3.3 pointer-driving row (screen-coord
re-derivation, R2) with:

- Readiness: `window.__objectivesTest?.state` (not `#objective` text).
- Checks: `__testResult.checks` transported verbatim, page labelled
  `page-asserted` (testpages §4 R1); runner adds one independent spot-check
  (final `state().done === true` after load) so a vacuous all-pass page
  cannot sail through. Console/page errors fail the page regardless (§3.1).
- Objectives joins the manifest only when Slice 1 lands; until then the
  runner lists it `pending-hook`, never fake-pass. Screenshots evidence-only.

Proof bar for the implementing slices:

1. **Single source**: grep shows one `SURVIVAL_STEPS` definition
   (`web/survival_steps.js`); `game.js` and `objectives_test.html` import it;
   no step-coordinate literals remain in the page (1560/2250/2318-page values
   absent; shipped values present only in the module).
2. **Page self-check**: headless load → `__testResult.pass === true`, checks
   count = array length (initial + 4×steps.length + bucket + reset ≈ 16 at
   length 3, computed not asserted as a literal), zero console errors,
   page ends in pristine reset state.
3. **Negative controls (each must FAIL named, exit 1)**: (a) scratch steps
   module with one centre moved 500 m → game-lane tuple deep-equal fails;
   (b) scratch `radius: 0` → `total` check fails; (c) scratch page copy with
   self-check neutered → runner's independent spot-check fails it.
4. **Game lane**: bank seeds per §4 behave as spec'd; mid-step HUD matches
   `/· \d+ m$/` **after** >200 ms (refresh-site proof) and keeps the last
   bucketed value through a <5 m move; completion clears suffix and shows
   the generic line. Labelled SwiftShader/probe evidence per testpages R3 —
   phone first-session pass remains the onboarding lane's bar, not claimed here.
5. **Determinism**: two consecutive runner runs → identical objectives
   status; boot regression: survival start replay positions/`objIndex`
   restore unchanged vs pre-extraction (Slice 0 is behaviour-identical).

## 6. Top risks

1. **Distance fixed at one site only.** Onboarding M1 as written patches
   `:6886`; the `:5559` refresh overwrites within 200 ms. §3.3 fixes both;
   §5.4 is the only proof that can see it. Highest-risk item in this spec.
2. **Extraction touches boot order** (`game.js` const → import). Mitigated
   by imports-initialise-first semantics and the `sanitizeObjIndex` tie
   (§2); risk if any consumer enumerates `web/` files — none found
   (`index.html:248-285` importmap + module src only; `pages.yml` ships the
   tree). Boot-smoke is proof 5, not optional.
3. **Hook ships publicly.** Test pages deploy on Pages (`pages.yml:33`);
   `teleport/reset` are console-only curiosities — same accepted class as
   shipped `__rsw` probes. No storage on the page keeps save-clobber (the
   `base_test` hazard class) out of this lane.
4. **Bucket semantics misread as bugs.** Suppressed emits and stale
   `objDistance` after muted replay (§3.2) will look like "distance not
   updating" in manual QA. Named here so the fix lane doesn't "repair"
   `objectives.js:84-89` incidentally — changing emit cadence is a separate
   decision with HUD-refresh cost.
5. **Self-check races manual play.** Load-time teleports must finish and
   reset before first RAF (§3.1 ordering); a future edit moving the check
   into the frame loop reintroduces flake. The pristine-end assertion is
   the tripwire.
6. **Chain-length extension (onboarding L1) silently clamped** at the old
   hardcoded `3` (`web/game.js:4297`) if §2's tie is skipped — steps 4+
   would bank but never restore. Length-parameterised assertions (§4) catch
   the page half; only the sanitize tie catches the bank half.

## 7. Slice order

| Slice | Content | Gate |
|---|---|---|
| **0 — extraction** (S) | `web/survival_steps.js`; `game.js` import + delete const + sanitize tie (§2). No behaviour change. | Proof 1, 5. |
| **1 — page hook** (S/M) | Import steps in page; `__objectivesTest`/`__testResult`; self-check §4 ending pristine; Reset button aligned to in-place reset. | Proof 2, 3b/3c (page half). |
| **2 — distance + game surface** (S) | `objDistance` both HUD sites (§3.3); `__rsw.survivalSteps`. Independent of 1 once 0 lands; parallelisable. | Proof 3a, 4. |
| **3 — runner entry** (M, with testpages S) | `tools/run_testpages.py` objectives row per §5; `pending-hook` until Slice 1. | Proof 5; testpages §6.1/6.2 for the suite run. |

Deliberately out: filling the post-chain void with micro-objectives
(onboarding L1/L3 — hook exposes `done`/length so it lands testably later),
changing emit cadence, any spec re-sync of literals, touching `tests/`
pytest lane (a static "one definition" tripwire is proof 1 by grep; add to
pytest only if the runner lane wants it).

Skipped / not checked: no page or game was executed in this lane (design
only, per brief); Playwright runner behaviour inherited from testpages §3
by reference, not re-verified; whether `Object.freeze` interacts with any
`game.js` mutation of `SURVIVAL_STEPS` — grep shows none at HEAD (reads at
`:5885-5888,6885` only), stated as checked-at-HEAD, not guaranteed future.

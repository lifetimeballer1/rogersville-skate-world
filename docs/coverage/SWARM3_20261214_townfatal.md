# SWARM3 2026-12-14 — Town/WebGL fatal call-site spec for the watchdog

Scope: the `fatal()` contract between watchdog S1 (`SWARM3_20261214_watchdog.md`,
implemented nowhere yet — grep-verified: `__rswFatal`/`__rswBoot` exist only in
docs, never in `web/`/`index.html` at HEAD) and `web/game.js`, narrowed to the
town + WebGL failure classes. Diff snippets **NOT applied**. No browser run, no
code edits. Builds on watchdog (stage machine, deadlines, banner DOM),
`_failures.md` (rows 1/3/4, dead title, clobbered HUD), `_loadflow.md` (title≠ready,
ground sampler race), `_modfail.md` (graph/credits independence).

## Verdict

**Fold into watchdog S1 as an amendment; two game.js call sites suffice.**
At HEAD `726782d` (verified `git rev-parse --short`) the renderer
(`web/game.js:259`) is unguarded and the town catch (`:7061-7063`) writes only
to `#hud-veh` behind the open title — both are the normal-looking dead title
the failures lane documented. The contract below adds exactly the two fatal
call sites watchdog S1 already sketched, pins their kind/copy/retry semantics,
and draws the bright line S1 must not cross: **every other boot catch is soft
by design and must never call `fatal()`** — rects, `ground.bin`, cars, rigs,
Blender GLB, audio, credits. Calling fatal from any of those converts a
playable degraded game into a false banner. One optional one-line amendment
(`armed`, §3.3) closes the last messenger gap: top-level body throws after
stage 1 but before the town fetch is even registered.

## Glossary (6)

- **Fatal** — watchdog banner above the title (z 40) + Retry ≥44px; first-wins,
  shown only pre-stage-2. The only boot-failure surface a phone user can see.
- **Stage / armed** — watchdog progress: 0 = graph not evaluated, 1 = graph
  evaluated, 2 = procedural town ready (`state.mode='title'`). *Armed* (proposed)
  = stage 1 **and** top-level body finished, fetches registered (`game.js:6989`).
- **Kind** — closed vocabulary passed to `__rswFatal`: `webgl | town | error`
  (plus watchdog-synthesized `files` for the stage-0 deadline). Kind, never the
  error message, drives headline copy.
- **Soft fallback** — degraded-but-playable substitute (DEM heights, procedural
  town/rigs, OSM-only collision). Correct strategy; excluded from `fatal()`.
- **Dead title** — title overlay open from first paint (`index.html:149`, z 8)
  with live-looking buttons over a boot that already failed; `startRun`
  silently returns while `state.mode==='loading'` (`web/game.js:5828`).
- **Mislabelled catch** — the town `.catch` (`:7061`) also catches every
  synchronous throw in its `.then` chain (build/init/storage), not just
  `town.json` fetch failures. Kind `town` therefore means "town-boot chain".

## 1. `fatal()` contract

`window.__rswFatal(kind, msg[, phase])` — defined by the inline watchdog in
`index.html` (watchdog.md §shim); game.js only *calls* it, guarded.

| Rule | Spec |
|---|---|
| Signature | `(kind, msg, phase?)`. `kind` ∈ closed set below; unknown kind → `error` copy (never throw). `msg` = `err.message` best-effort, shown only as a parenthesised suffix. `phase` optional diagnostic (`fetch\|build\|init`), appended to suffix only; not required in S1. |
| First-wins | First fatal per page load wins; later calls are no-ops (copy never thrashes). |
| Disarm | No-op once `stage >= 2`. Post-stage-2 runtime errors are the game's HUD/toast lanes (`game.js:6982-6985` frame catch, context-lost) — the watchdog must never resurrect over a running game. |
| Never throws | Watchdog wraps the body; call sites guard existence (`if (window.__rswFatal)`) so a cached pre-watchdog shell cannot break boot. |
| Text safety | All msg/culprit text via `textContent`, never `innerHTML` (filenames/messages untrusted). |
| Late success | Poll auto-hides banner + soft line when stage 2 lands, even after a fatal raced at a deadline boundary. |
| Retry | `location.reload()` only, one reload per tap, tally in guarded `sessionStorage`. **No auto-reload loop, ever.** In-place retry is rejected for every fatal class (below). |
| No title surgery | Fatal does not hide/disable the title or its buttons; the banner overlays them (boss: banner is the affordance, Play's silent no-op while `loading` is acceptable *under* a visible banner). Loadflow's button-disabling slice is separate. |

### Kinds, copy, retry semantics

| Kind | Raised by | Headline (exact) | Hint suffix | Retry semantics |
|---|---|---|---|---|
| `webgl` | Renderer guard (§3.1); optionally pre-stage-2 `webglcontextlost` (§3.4) | `WebGL unavailable on this device.` | `Try another browser, or close other graphics-heavy tabs or apps, then tap Retry.` (no stale-cache hint — reload will likely reproduce a device/browser limit; offered for transient context-creation failure / settings changed) | Reload-only. In-place retry rejected: a failed/poisoned canvas context is not reliably revivable by re-calling `getContext` on the same canvas. |
| `town` | Town catch (§3.2); stage-1 deadline while armed | `The town didn't finish loading.` | Repeat attempt (tally ≥1): `A stale copy may be cached — wait a minute, then tap Retry.` | Reload-only. In-place retry rejected: `buildWorld`/init may have partially mutated the scene before throwing (`townMeshes` captured `:7025-7028` only on the happy path; re-running duplicates meshes / half-init survival+base). Reload is the only safe reset. |
| `error` | Watchdog bubble handler at stage 1 (§2.A3); stage-1-not-armed deadline (§3.3) | `Game didn't start.` | Repeat: stale-cache hint as `town`. | Reload-only. Partial top-level state is unknown by definition; no safe resume point exists. |
| `files` (synthesized) | Watchdog stage-0 deadline only — **no game.js call site can exist** (graph never evaluated) | `Game files didn't load.` | Repeat: stale-cache hint. Culprit filename if captured, hedged `(may be unrelated)`. | Reload-only; may refetch the same cached copy inside the cache window — copy must not promise a cure (pairing is offline-lane S3/S4). |

Headline is kind-driven, message is suffix-only: Safari's strings
(`"Load failed"`, `"Script error."`, WebGL creation phrasing) are unstable
across engines and must never become the copy (§5).

## 2. Call-site inventory (every boot catch, HEAD 726782d)

Boot window = HTML parse → stage 2 (`game.js:7043`). Classes: **A** must call
fatal · **B** must never call fatal (soft) · **C** post-stage-2, fatal disarmed ·
**D** no call site possible.

### A — fatal-eligible (the whole S1 game.js surface)

| # | Site | File:line | Spec |
|---|---|---|---|
| A1 | `new THREE.WebGLRenderer` | `web/game.js:259` | Wrap ctor only: `__rswFatal('webgl', e.message)` then existing behavior (rethrow — module aborts, nothing else can run). Load-bearing for *correct copy*: without it the stage-1 bubble rule fatals generically as `error` ("Game didn't start") for a device that simply lacks WebGL. `window.__rsw` (`:271`) stays after the ctor, untouched. Adjacent `:260-264` (pixelRatio/shadows/toneMapping) deliberately unwrapped — they cannot meaningfully throw on a live renderer; a throw there falls to A3. |
| A2 | Town chain `.catch` | `web/game.js:7061-7063` | Add `__rswFatal('town', err && err.message)` **before** the existing `hudVeh` write (keep the write: harmless, and the only surface if a pre-watchdog shell served old `game.js`… in that shell `__rswFatal` is undefined and the guard skips). Catches: `town.json` HTTP/parse failure (`:7011-7012`), **and** every sync throw in the `.then` body — `buildWorld` (`:7020`), `initSurvival` (`:7029`), `initBase` (`:7030`, incl. bare `storage: localStorage` `:5253`), `mergeBlenderCollision` (`:7032`), `placePlayer` (`:7033`), `loadBest` is internally caught (`:7042`, returns 0), `updateHud` (`:7045`), sync `loadBlenderMap()`/`initPlayerVehicles()` throws (`:7056-7057`). Headline copy is deliberately chain-neutral ("didn't finish loading") because of this mislabel. |
| A3 | Watchdog bubble `error` at stage 1 | `index.html` shim (watchdog.md) | Sync top-level body throws after stage 1 (DOM refs `:29-49`, trick-log block `:59-63`, scene/sky/lights `:266-322`, wiring `:4053-4158`) record-then-fatal `error` immediately — the messenger for everything between imports and the town fetch that A1/A2 don't cover. Accepted cost: a pre-stage-2 click-handler throw also fatals, then auto-hides if town lands. Credits-module throws cannot reach this rule (they run at stage 0, record-only). |

### B — soft by design: must NEVER call fatal

| # | Site | File:line | Why soft / what happens instead |
|---|---|---|---|
| B1 | `blender_buildings.json` `.catch(() => null)` + 4 s race | `web/game.js:6994-6996, 7015-7016` | OSM-only collision/downtown anchor for the session. Degradation is real but playable; surface via loadflow status/toast in its own slice, never a banner. Adding fatal here would kill the game over an optional enhancement file. |
| B2 | `ground.json` → `ground.bin` chain `.catch(() => { /* DEM stays */ })` | `web/game.js:6998-7009` | DEM sampler fallback by design. **Sampler race is not a fatal:** bin-first ⇒ `buildWorld`'s `demHeight = groundHeight = DEM` (`:3376`) permanently clobbers the bin-preferring sampler installed at `:7004-7007`; bin-late ⇒ sampler swaps under meshes already draped to DEM (float/sink until Blender swap, permanent if GLB fails). Fix = loadflow slice (order-independent assignment at `:3376`), proof = no-banner + correct sampling in both orderings (§6 #8). Watchdog interplay: an early `ground.bin` 404 may be capture-recorded as culprit pre-stage-2 — capture never fatals, stage-2 disarm discards it, and if town later fails the hint already hedges `(may be unrelated)`. |
| B3 | Per-car `onError → resolve()`, boot `loadCars().catch` | `web/game.js:1583, 7046-7055` | Post-stage-2 by construction (`:7046` after `:7043`) so fatal would no-op anyway; the `hudSpeed` write is clobbered next frame by `updateHud` (`:5514-5517`) — failures-lane toast territory. The catch is near-dead (loader never rejects; only `placeCars`/`initTraffic` sync throws reach it). |
| B4 | `initPlayerVehicles()` — per-asset, `makeGlbRig`, `initPedestrians`, outer catch | `web/game.js:1126, 1130, 1146, 1148, 1151` | Procedural rigs/rider remain; explicitly "never breaks boot" (`:1112-1114`). Post-stage-2. |
| B5 | `loadBlenderMap()` loader `onError`; instancing-pass catch | `web/game.js:2394-2398, 2407-2409` | Procedural town stays (the designed fallback); post-stage-2. Announce via toast (failures slice), never resurrect the fatal banner over a playable procedural town. |
| B6 | `loadBest`/`saveBest` storage try/catch | `web/game.js:121-136` | Private-mode tolerance by design (session-only best). Contrast `initBase`'s bare `localStorage` reference (`:5253`): that one *does* throw into A2 today — accepted for S1 (visible > silent dead title), root-caused by failures S3 safe getter, after which it becomes B-class soft. |
| B7 | Audio creation/`resume()`/one-shot catches | `web/game.js:5822-5824` (+ `:5656-5664`) | Repo rule: audio always optional, created only on gesture, never gates play. |
| B8 | Credits module (no catch; imports `web/credits.js`) | `index.html:256-284` | Independent graph: its death must degrade to dead Credits buttons only. Watchdog rules already enforce this (capture = record-only; stage-0 bubble = record-only; deadlines read game.js stages only). |
| B9 | `base_sites.json` shell fetch `.catch` | `web/game.js:5245-5248` | Falls back to `base.getSite()` line; soft (inside `initBase`, post-town-fetch). |

### C — post-stage-2 runtime: fatal disarmed, do not add call sites

| # | Site | File:line | Owner |
|---|---|---|---|
| C1 | Frame-loop catch → `hudVeh` + rethrow (kills rAF) | `web/game.js:6982-6985` | Failures lane (toast surface so it's visible in survival). A `__rswFatal` call here would be dead code (stage ≥ 2 no-op) — spec forbids adding it. |
| C2 | `webglcontextlost/restored` mid-run (no game listener; Three only logs) | `web/three.module.js:28962-28963` (vendored, never edit) | Failures S4 (canvas listener → pause + reload prompt). Reserve: the *pre-stage-2* case is §3.4. |

### D — no call site possible

| # | Site | File:line | Messenger |
|---|---|---|---|
| D1 | Static import graph (12 edges + transitives) | `web/game.js:16-27` | Watchdog stage-0 deadline → synthesized `files` fatal. No in-module catch can intercept its own imports. |
| D2 | Watchdog shim itself | `index.html:232-247` (today) | Whole-body try/catch in S1; if the shim dies, nothing can report — keep ES5, no imports, same placement. |

## 3. Diff snippets (NOT applied)

### 3.1 A1 — renderer guard (`web/game.js:259`)

```diff
-const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
+let renderer;
+try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); }
+catch (e) { if (window.__rswFatal) window.__rswFatal('webgl', e && e.message); throw e; }
```

### 3.2 A2 — town catch (`web/game.js:7061-7063`)

```diff
   .catch(err => {
+    if (window.__rswFatal) window.__rswFatal('town', err && err.message);
     hudVeh.textContent = 'Could not load the town map: ' + err.message;
   });
```

(Existing `hudVeh` write kept verbatim — zero behavior change on the happy
path and in pre-watchdog shells.)

### 3.3 Recommended amendment — `armed` flag (1 line + watchdog poll branch)

Stage 1 (set after imports, watchdog.md) proves the graph evaluated, not that
the body survived to register the town fetch. A silent body throw
(`:29-4158`) with no Safari window-error event would then wait out the 60 s
town deadline under the wrong headline. One line closes it:

```diff
 // web/game.js, beside :6989 ('Building the town…')
+if (window.__rswBoot) window.__rswBoot.armed = true;
```

Watchdog poll: `stage===1 && !armed && now-stage1At > 25000` → fatal `error`
("Game didn't start."), instead of the stage-1 town deadline. If the boss
keeps watchdog.md byte-exact instead, A3's bubble rule is the only cover and
the silent-throw case degrades to a 60 s mislabelled town banner — visible,
never silent. Either way this doc's proof row #12 is conditional on the choice.

### 3.4 Optional S1.5 — pre-stage-2 context loss (failures-lane owned)

```diff
+canvas.addEventListener('webglcontextlost', () => { if (window.__rswFatal) window.__rswFatal('webgl', 'context lost'); });
```

Registered after `:259`; the stage≥2 disarm makes the post-stage-2 case a
no-op automatically, and failures S4's own banner owns that case. Covers the
edge where the context dies during the town fetch: town could otherwise reach
stage 2 over a dead canvas — title honest, world invisible. Not an S1 blocker;
kind `webgl` is reserved so adopting it later needs no watchdog change.

## 4. Interaction with loadflow honesty (title ≠ ready)

- **Stage 2 ≠ world ready.** Stage 2 is set at `:7043` beside
  `state.mode='title'`, *before* `loadCars()`/`loadBlenderMap()`/
  `initPlayerVehicles()` start (`:7046-7057`). It means exactly: "procedural
  town built, title buttons honest, run can start in the procedural town."
  Fatal copy inherits this scope: `town` = procedural-town stage. A later
  Blender-GLB failure is B5-soft and must never re-raise the banner.
- **Title from first paint** (`index.html:149`) is why fatal must be
  pre-rendered DOM at z 40 (watchdog.md), never written into `#hud-veh`
  (z-covered, and clobbered every frame by `updateHud` `:5514-5517` once the
  loop runs). Call sites A1/A2 must not be "simplified" into HUD writes.
- **Soft lines are loadflow's, fatals are watchdog's.** Module/town waiting
  states (10 s/20 s soft) may later be replaced by loadflow's in-panel status;
  the fatal contract is unchanged either way — banner above title, reload retry.
- **Ground race stays out.** B2's ordering bug produces wrong heights, not a
  failed boot; folding it into `fatal()` would punish a playable game. Its
  proof is visual/probe-based (§6 #8), owned by the loadflow slice.

## 5. Safari unknowns (flagged, not assumed)

1. Static-import failure may fire **no** window event on iOS Safari (no
   `e.target`, empty/`"Script error."` message) — stage-0 deadline is the only
   messenger; A3's bubble rule cannot be relied on for module-graph deaths.
2. Capture-phase resource events may not cover transitive importmap edges
   (bare `three`, addons) — culprit may legitimately stay empty. Deadline and
   kind copy must never depend on it.
3. Top-level *runtime* throws (A1/A3 territory) are ordinary JS exceptions and
   should reach window `error` — but delivery for module-eval throws on mobile
   Safari is **unverified**; hence §3.3's armed deadline as backstop.
4. WebGL-creation failure text is engine-specific (or a null context inside
   Three) — kind-driven copy (§1) exists precisely so this doesn't matter.
5. Mid-boot GPU memory pressure can lose a successfully created context
   (iOS) — the §3.4 edge; behavior during the town fetch is unobserved.
6. `sessionStorage` may throw (private mode) — tally degrades to plain reload;
   guarded in watchdog.md's shim.
7. Background-tab throttling delays the 250 ms poll: deadlines fire late,
   never early. Accepted.

## Top risks

1. **Mislabelled town catch (A2).** Any sync throw in build/init/storage
   reports as `town`. Mitigated by chain-neutral copy + msg suffix in S1;
   fully fixed only by splitting the chain or failures S3's safe storage
   getter. Proof rows #6/#7 pin the acceptable S1 behavior so it can't regress
   to silent.
2. **False fatal over soft legs.** The single most likely implementation
   error is adding `fatal()` to a B-site (ground/rects/GLB 404 → banner over a
   playable game). §2.B is the guardrail; proof rows #8/#10 assert *no banner*.
3. **Silent stage-1 body throw.** Covered loudly by A3, silently only by the
   60 s deadline (wrong copy) unless §3.3 is adopted. Boss decision, priced
   at one line.
4. **Credits coupling.** Any "resource error → fatal" shortcut banners the
   game for a credits 404 (B8). Capture/record-only discipline is load-bearing.
5. **Deadline-boundary race.** Fatal shown, town lands a frame later → poll
   auto-hide must win; first-wins prevents copy thrash. Exercised in §6 #4/#5.
6. **Retry overpromise.** Reload cannot purge HTTP cache or conjure WebGL;
   copy (§1) must stay honest or users learn the banner lies. Pairing cure is
   offline-lane S3/S4, not this contract.

## Slice order vs watchdog S1

- **S1 (watchdog.md, amended by this doc) — one slice.** `index.html` banner/
  shim/deadlines + game.js: stage flags, A1 renderer guard, A2 town-catch line,
  optionally §3.3 `armed` (recommended). This doc adds no file and no second
  slice to S1; its B/C/D inventory is the negative-space spec S1's reviewer
  checks the diff against.
- **Gate:** S1 lands before any new static sibling module (e.g. proposed
  `survival_steps.js` extraction) — that extraction uses dynamic-import-with-
  fallback or ships behind S1 (modfail S2).
- **Independent, anytime (own proofs):** loadflow sampler fix (`:3376`,
  re-run §6 #8 both orderings); title-button disabling/status panel.
- **After S1:** failures S3 safe storage getter (moves `:5253` throw from A2
  to B6-soft — re-run §6 #6 expectation flip); failures S4 context-lost
  runtime banner (adopts §3.4's reserved kind for the pre-stage-2 case);
  watchdog S2 device deadline ratification; offline S3 stamps / S4 service
  worker (watchdog logic unchanged).

## 6. Proof bar — failure-injection table (none run here)

Route interception / response rewriting, phone-feeling profile; final pass on
iPhone Safari, desktop headless supporting only. Global pass: **no silent
dead title**, and the healthy control in every row shows no banner and no
soft line before its deadline. Rows extend watchdog.md's 12 with the
town/WebGL-specific mislabel, soft-leg, and ordering cases.

| # | Injection | Pass iff |
|---|---|---|
| 1 | WebGL blocked (context creation fails) | Immediate `webgl` banner (≤~1 s, not a deadline): headline names WebGL, Retry ≥44px; reload with fault persisting reproduces banner, exactly 1 reload/tap, no loop. |
| 2 | `town.json` → 404 | Immediate `town` banner via A2 (stage-1 + ε, not 60 s), msg suffix shows HTTP status; Play tap under banner never silently no-ops *without* the banner visible. |
| 3 | `town.json` served malformed JSON | As #2 (parse error suffix). |
| 4 | `town.json` delayed 30 s | Soft line at stage-1+20 s, auto-clears on arrival, **no fatal**, town playable. |
| 5 | `town.json` delayed 65 s | `town` fatal at stage-1+60 s; town lands after → banner auto-hides (boundary race), game playable without tapping Retry. |
| 6 | `localStorage` access throws at boot (getter sabotage) | **S1 expectation:** immediate `town` banner (A2 mislabel accepted), msg suffix visible — never a silent dead title. **Post-failures-S3 expectation (flip):** no banner; game boots, session-only storage notice. Record which phase a run asserts. |
| 7 | `town.json` valid JSON, wrong shape (`buildings` missing → `:3368` throws) | Immediate `town` banner via A2. |
| 8 | `ground.bin` 404 fast (pre-town) **and** delayed past town build (late) | **No banner in either ordering**, game playable on DEM/bin sampler respectively; spawn contact screenshot shows player on visible ground (no float/sink). Culprit may record `ground.bin` — banner must never appear for it alone. |
| 9 | `ground.json` 404; `ground.bin` truncated/wrong size | No banner; DEM fallback (`Number.isFinite` guard `:7005-7006`), playable. |
| 10 | `blender_buildings.json` 404; and delayed >4 s | No banner; boots OSM-only (rects null), playable. |
| 11 | `web/credits.js` → 404 | **No fatal, no soft line.** Game boots and plays; Credits button alone dead. |
| 12 | Injected top-level body throw after stage 1 (test-build patch at wiring, e.g. `~:4053`) | With §3.3: `error` banner ≤25 s from stage 1 (or immediate via A3 if the event fires), headline "Game didn't start." — explicitly **not** the 60 s town copy. Without §3.3: `town` banner at 60 s is the documented degraded expectation; never silent. |
| 13 | (Exploratory, gates §3.4 adoption) Lose WebGL context during a delayed town fetch | If §3.4 adopted: immediate `webgl` banner pre-stage-2. If not adopted: record observed behavior as a known gap — town reaching stage 2 over a dead canvas is a **fail** for §3.4, informational only for S1. |
| 14 | Retry with fault cleared / fault persisting (town + webgl separately) | Cleared: exactly 1 reload → normal playable title, banner gone. Persisting: banner returns; town/error/files show stale-cache hint on repeat, webgl shows its browser/tabs hint instead; navigation count per 65 s window = number of taps. |
| 15 | Healthy control (cold load, test phone) | No banner, no soft line before deadlines; deadlines ratified/frozen from this timing (watchdog S2). |

## Limits of this audit

Static reads only (`index.html`, `web/game.js` boot/town/frame sections,
`_watchdog.md`, `_failures.md`, `_loadflow.md`, `_modfail.md`); no browser,
network, or device run. Safari event behavior, the armed-deadline choice, and
the mid-boot context-loss edge are spec'd from platform behavior and must be
confirmed by §6 on the phone. Line refs at HEAD `726782d`. Diff snippets NOT
applied.

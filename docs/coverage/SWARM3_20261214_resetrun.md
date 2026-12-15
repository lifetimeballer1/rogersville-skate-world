# SWARM3 2026-12-14 — `resetRunFields()` helper implementation spec (quitclean lane S)

Scope: junction `rogersville-world` only, game HEAD `33ca7a0` (verified:
`git rev-parse HEAD` = `33ca7a051098fa28b919c29da3e1b9eb9ec2d4e0`). Cloud/light —
no code edits, no browser. Diff snippets below are **NOT applied**; this is the
diff-ready spec for the patcher. Parent: `SWARM3_20261214_quitclean.md`
(written at `726782d`; its §5 S/M slices are what this doc freezes). Entrance
gate mechanics are **not** re-specced here — `SWARM3_20261214_entsplit.md`
§4.2 (G1–G4) is the source, re-anchored to HEAD in §3. `resetRunFields` does
not exist in code today (grep `web/`: 0 hits; only quitclean §5 names it).
`tests/`: still zero `quitToTitle`/`stopSurvivalMode` coverage.

## Verdict: SPEC READY — stop literals first, helper second, `finishRun` never

One helper, exactly two callers (`quitToTitle` + `startRun` backstop).
`finishRun` (`web/game.js:6100-6133`) and `pauseGame` (`:6048-6058`) are
explicitly **excluded**: the over screen renders live score/log/spots
(`:6125-6128`) and pause freezes the run — a shared reset there zeroes the
evidence or unfreezes play. Re-audit at `33ca7a0` confirms every quitclean
LEAK→RUN row is still live (matrix §2): `trafficGroup.visible` sole writer
`:6597` sets `false`, no `= true` anywhere in `web/`; `campLight` written
only `:6580-6582`; entrance colliders pushed once `:7023`, never gated;
`camReady` never written by `startRun`; `quitToTitle` (`:6080-6098`) still
has no `state.timed` write. One quitclean hazard **landed** since: the
compare-origin stealth-resume (`resumeGame` F3 fix, `:6060-6078`) — but the
R-key path into it is still unguarded (`:4060-4064`, no `compare.active`
check), so the stale-`timed` fix below remains load-bearing.

Slice order (binding): **S1** stop-funnel literals + quit ordering/one-liners
→ **S2** entrance gate via stop (entsplit G1–G4) → **S3** helper extraction.
Helper-before-literals is rejected: the helper cannot repair world state
(traffic/camp/colliders live outside the run vector), so landing it first
would make Q-rows pass on fields while the session-sticky leaks persist.

## Glossary (6)

- **Run vector** — the flavour-neutral per-run fields `startRun` re-initialises
  (`:5880-5908` at HEAD): score/combo/needs/trick/grind/rigs/challenges. The
  helper's whole payload; nothing outside this set belongs in it.
- **Flavour-owned fields** — `timed`, `survival`, `best`, `time`: decided by
  the caller (`startRun` args; title defaults at quit), never by the helper.
  `bestBucket()` (`:139`) reads `timed`, so reload order is caller business.
- **Stop funnel** — `stopSurvivalMode` (`:6029-6039`), the single teardown
  both quit-from-survival and skate `startRun` (`:5921`) pass through. World
  literals (traffic/camp/gate) live here, unconditional, never keyed.
- **Keyed-write trap** — cleanup inside stop that reads `state.survival`:
  `startRun` clears it before dispatch (`:5874`→`:5921`), `quitToTitle`
  clears it after stop returns (`:6086-6089`). `syncVehButtons` (`:6037`,
  called from stop) is the bitten instance; §4 makes "already false" true
  on both paths instead of deleting the read.
- **Frozen-in-over** — survival sub-state left as-is behind the results
  screen (`finishRun :6109-6111` delegates, never stops). Untouched by this
  spec; quit-from-over is where it ends, via the funnel.
- **Title-pristine** — post-quit state where the run vector reads neutral
  *at title* (not merely repaired by the next start). S3's acceptance bar;
  today those fields are START-class residue behind the title overlay.

## 1. Field matrix audit at `33ca7a0` (delta vs quitclean §2)

Classes as in quitclean §2. Only rows the helper/S1/S2 slices touch are
re-listed; unchanged PERSIST/benign-stale rows stand as quitclean §2d/2e.

### 1a. LEAK→RUN — survives quit **and** the `startRun` backstop (the S1/S2 targets)

| Field/group | Sole writer(s) at HEAD | Quit | Next `startRun` | Fix site |
|---|---|---|---|---|
| `trafficGroup.visible` (decl `:1647`) | `= false` every survival frame `:6597`; **no `= true` in `web/`** | no write | no write (`:5921` stop doesn't restore) | S1: unconditional literal in stop |
| `campLight.intensity` (decl `:2196`, init `:7021`) | survival branch `:6580` / zero `:6582`; skate never rewrites | no write | skate: never; survival: rewritten | S1: unconditional `= 0` in stop |
| Entrance barricade + 4 colliders | push once `:7023` (`extraColliders` decl `:2441`); player pass `:6433-6445` mode-blind; no gate helper exists | no write | **live in next skate run** | S2: entsplit `setEntranceGate`, stop-side G4 only |
| `camReady` (decl `:6681`, snap `:6752-6755`) | `leaveCompare :2816` only | only via compare | **no write** — swoop from quit spot | S1: `camReady = false` in `startRun` after `placePlayer` (`:5910`) |
| `state.timed` (decl `:108` `true`) | `startRun :5878` only | **no write** → stale `false` at title | re-decided `:5878` | S1: `state.timed = true` in quit; load-bearing via R-key `:4060-4064` (compare unguarded) + `bestBucket :139` |

### 1b. START-class absorbed by the helper (title residue today — §2 of spec)

| Field/group | `startRun` reset at HEAD | Quit today |
|---|---|---|
| `score/combo/comboTimer/spots/messageTimer/trickLog/trickBuckets` | `:5881-5887` | stale until next start |
| `health/stamina/hunger/thirst` (100/100/80/80) | `:5888-5891` | stale |
| `grind/manual` | `:5892-5893` | ✓ already quit `:6083-6084` (helper subsumes; delete dup) |
| rigs `emoteT/pendingVictory` | loop `:5894` | stale (drains in title) |
| challenges (`resetChallenges :1384-1390`) | `:5896` | stale; `chalBest/photoLife` PERSIST untouched either way |
| `trick.air/airV/airTime/spin/charge/flip/shove/shoveTarget/popBonus/popKind` | `:5897-5906` | stale (title camera base reads `lift+air`) |
| `player.lift`, `player.v` | `:5907-5908` | `v` ✓ `:6092`; `lift` stale |

### 1c. Explicit exclusions (helper must NOT contain — caller/funnel-owned)

| Field/group | Owner | Why excluded |
|---|---|---|
| `state.timed/survival` + `body.survival-mode` | `startRun :5874-5878`; quit §4 order | flavour decision; helper is flavour-free by construction |
| `state.best` reload (`:5879`) | `startRun` only | flavour-bucketed (`bestBucket :139` ← `timed`); quit just banked via `rememberBest :6082`, reloading the timed bucket at title corrupts nothing visible (`paintBest :140-144` reads storage) but is still caller state |
| `state.time` (`:5880` survival 0 / `RUN_SECONDS`) | caller | flavour value; quit writes `RUN_SECONDS` as its title-neutral (§4) |
| pose/`placePlayer` (`:5910`), `leaveCompare` (`:5909`) | `startRun`; quit `:6085` | respawn ≠ reset; quit keeps backdrop spot by design |
| `camReady` | `startRun` post-`placePlayer` only | in helper it would run pre-placement on start (harmless) but snap the title backdrop camera at quit (visible pop) — S1 start-side write covers both paths |
| `setVeh`/governor, screens/`mode`, hint/toast/sound | `startRun :5911-5935`; quit tail `:6091-6097` | presentation, not run vector |
| loot/swarm/night/objectives/store | `startSurvivalMode :5942-5963` / stop funnel | survival subsystem; quit path already ends via stop; duplicating here forks teardown |
| persisted (`best`, `chalBest`, `photoLife`, wallet, survival store, base) | event-saved | quit writes nothing new; helper must not flush or zero |

## 2. Helper spec (`resetRunFields`, S3)

Placement: immediately above `startRun` (anchor `:5869`, after the start
jingle `sound()` block ending `:5867`). Pure run-vector writes, no flavour
reads, no DOM, no audio. Exact payload = HEAD `:5881-5894,5896-5908` minus
`:5895` (`chalSyncScore` — see ordering note):

```js
+// Run-vector reset (quitclean S3): flavour-neutral fields only. Callers own
+// timed/survival/best/time (startRun args; title defaults at quit), the
+// stop/startSurvival funnel, pose and screens. NOT called by finishRun
+// (the over screen renders these fields) or pauseGame (freeze is the point).
+function resetRunFields() {
+  state.score = 0;
+  state.combo = 0;
+  state.comboTimer = 0;
+  state.spots = new Set();
+  state.messageTimer = 0;
+  state.trickLog = [];
+  state.trickBuckets = {};
+  state.health = 100;
+  state.stamina = 100;
+  state.hunger = 80;
+  state.thirst = 80;
+  grind = null;
+  manual = null;
+  for (const k of Object.keys(rigs)) { rigs[k].emoteT = 0; rigs[k].pendingVictory = false; }
+  resetChallenges();
+  trick.air = 0;
+  trick.airV = 0;
+  trick.airTime = 0;
+  trick.spin = 0;
+  trick.charge = 0;
+  trick.flip = 0;
+  trick.shove = 0;
+  trick.shoveTarget = 0;
+  trick.popBonus = 0;
+  trick.popKind = '';
+  player.lift = 0;
+  player.v = 0;
+}
```

`chalSyncScore` ordering (decision D2, pinned): at HEAD the call sits at
`:5895`, *after* `score = 0` (`:5881`) — a no-op by construction (`chalSet`
is max-only, `:1363-1369`), despite its comment. S3 keeps that behaviour on
the start path (call stays in `startRun` after the helper; outcome
identical) and does **not** silently "fix" it. On the quit path the helper
is preceded by an explicit `chalSyncScore()` while score is still live —
max-only and idempotent (pause/finish entries already synced), so banking
First Blood at quit-from-play is safe and closes the direct-probe hole.
If the boss wants the start-path banking bug fixed, that is a separate
one-line slice (move `:5895` above the helper call), not bundled here.

## 3. S1/S2 diff-ready hunks (NOT applied)

### S1a — stop-funnel literals (`stopSurvivalMode :6029-6039`)

Unconditional, **not** keyed on `state.survival` (survival origins enter
with it `true`, skate-start with `false` — keyed writes pass start tests
and no-op on the exact quit-from-night path). Beside loot-hide `:6033`:

```js
     survival.loot.group.visible = false;
+    if (trafficGroup) trafficGroup.visible = true;
+    if (campLight) campLight.intensity = 0;
     if (survival.swarm) survival.swarm.clear();
```

Placement note: inside `if (survival)` (`:6031-6035`) is safe (the funnel
is only reached post-init on both paths; `startRun :5921` dispatch proves
it), outside is equally fine — patcher picks one, proof bar asserts the
behaviour, not the brace. Traffic/camp are session-sticky: a skate-origin
quit that skips stop is already covered, because the skate run's own
`startRun` funnelled through stop (`:5921`) and restored both.

### S1b — `camReady` snap (`startRun`, after `placePlayer :5910`)

```js
   placePlayer();
+  camReady = false; // snap behind the spawn; never swoop from the quit spot
```

### S2 — entrance gate via stop (entsplit G1–G4, re-anchored)

Source of truth: `SWARM3_20261214_entsplit.md` §4.2. HEAD anchors moved:
`extraColliders` decl `:2441`; helper G1 goes after `pushOutExtra` (loop
`:3894`, re-grep its end at apply time); G2 replaces the unconditional push
`:7023` with `setEntranceGate(false)` (after `survival = {...}` `:7019-7020`
and `campLight` init `:7021-7022`); G3 beside loot-show `:5948`
(`setEntranceGate(true)` in `startSurvivalMode`); G4 beside loot-hide
`:6033` (`setEntranceGate(false)`, unconditional-off, inside `if (survival)`).
Explicitly **no quit-side write** — quit inherits via stop on survival
origins; skate origins are OFF from G2/G3 state. `entrance.js` subgroup
split (E1/E2) is entsplit's, unchanged.

### S3 — call sites

`startRun` (replaces `:5880-5908` block; flavour lines survive around it):

```js
   state.best = loadBestBucket(bestBucket());
-  state.time = isSurvival ? 0 : RUN_SECONDS;
-  state.score = 0; … (whole neutral block, incl. resetChallenges at :5896)
+  resetRunFields();
+  state.time = isSurvival ? 0 : RUN_SECONDS;
+  chalSyncScore(); // stays the HEAD no-op (score already 0); see D2
   leaveCompare(); // restore-then-respawn: placePlayer below wins
   placePlayer();
+  camReady = false;
```

`quitToTitle` — full ordering in §4; the helper call lands after stop:

```js
   if (state.survival) { … }          // restructured per §4
+  resetRunFields();                  // banked above; title lands pristine
   state.mode = 'title';
+  state.timed = true;                // title default (:108); kills stale=false
+  state.time = RUN_SECONDS;          // title-neutral; flavour-owned, not helper's
```

## 4. Ordering vs the keyed-write trap + stale `timed=false`

Current `:6029-6039` comment at `:6037` claims "`state.survival` already
false here" — true only via `startRun` (`:5874` set, `:5921` dispatch).
Via quit (`:6086-6089`: stop **then** clear) it is `true`, so
`syncVehButtons` (`:3978-3985`) → `survivalVehBlock` (`:3955-3956`:
`if (!state.survival) return null`) keeps day-lock dimming applied at
title. Self-heals at next start; invisible at title (buttons live in the
pause panel) — user impact ~nil, pattern risk total (any future keyed
stop-write inherits the divergence). S1 fix: make the comment true on
both paths by establishing stop's precondition — **`state.survival ===
false` on entry, both callers** — and assert it in the proof bar.

`quitToTitle` final order (each step constrained):

1. `clearTransientOverlays()` (`:6081`) — unchanged first.
2. `rememberBest()` (`:6082`) — **must precede the flag clear**: it is
   survival-guarded (`:154`); clearing first would bank survival trick
   score into `best`. 
3. `chalSyncScore()` (NEW) — while score live; max-only, safe (§2 D2).
4. `leaveCompare()` (`:6085`) — pose/FOV/`camReady` restore; helper does
   not touch pose, so relative order vs step 6 is free; keep here.
5. `state.survival = false` + body class (MOVED above stop) — now true
   for every stop reader: `syncVehButtons` undims, S1 literals unaffected
   (unconditional), G4 unaffected (reads the `survival` object).
6. `stopSurvivalMode()` — funnel; Noon/`applyTimeOfDay :6038` unchanged.
7. `resetRunFields()` (NEW) — subsumes `:6083-6084` grind/manual and
   `:6092` `player.v`; delete those two quit-local writes in the same
   hunk so the helper is the single writer (grep-provable).
8. `state.mode='title'`; `state.timed = true`; `state.time = RUN_SECONDS`;
   screens/`paintBest` tail (`:6091-6097`) — title defaults beside mode.

Stale-`timed` closure: step 8 kills the compare+R stealth-free-run
(`:4060-4064` reuses `state.timed` with no compare guard; `resumeGame` F3
`:6063-6074` covers the II path only). Post-fix a compare-from-title R
starts the title-default flavour (timed, non-survival) — acceptable per
quitclean Q7(c) alternative. Optional belt (decision D3, not required):
add `&& !compare.active` to the R handler. Either alone closes the traced
path; proof bar pins the outcome either way.

`finishRun` interaction (explicit non-goal): `:6100` untouched. Survival
death-over keeps `state.survival === true` through `over` — that stale
flag is exactly what makes quit-from-over funnel through stop (step 5/6).
Any future "clear survival in finish" must re-audit this order (quitclean
§5 M slice, out of scope here).

## 5. Top risks

1. **Keyed-write regression (highest).** S1 literals or G4 written as
   `if (!state.survival)` pass every start-path test and silently no-op
   on quit-from-survival-night. Mitigation: unconditional literals +
   precondition in §4 + proof rows Q3/Q4 run the *quit* path specifically.
2. **Helper creep.** Pulling `best`/`time`/`timed` into the helper breaks
   flavour bucketing (`bestBucket :139`) or double-decides at quit.
   Mitigation: exclusions table §1c is normative; grep reviewers check
   the helper body against it.
3. **Finish/pause contamination.** A future tidy-up calling the helper
   from `finishRun` zeroes `overScore/overSpots/trickLog` renders
   (`:6125-6128`). Mitigation: exclusion is in the helper comment + Q6/Q8
   non-interference rows; grep `resetRunFields(` must yield exactly 2 sites.
4. **`chalSyncScore` "fix" bundled accidentally.** Moving it above the
   reset on the start path changes banking/award timing (victory-emote
   side effects via `chalSet :1370-1379`). Mitigation: D2 pins HEAD
   behaviour; any change is its own slice with its own proof.
5. **Entrance duplication without in-place clear.** Entsplit G1 must keep
   `extraColliders.length = 0` before push; `startSurvivalMode` fires on
   every R/again restart — push-alone grows 4→8→12. Mitigation: entsplit
   §6 risk 2 + Q4/idempotence collider-count asserts.
6. **Line drift.** All anchors are HEAD `33ca7a0`; `game.js` churns daily
   (this spec already re-anchors quitclean's `726782d` lines, e.g. the
   `:6014`→`:6037` trap). Re-grep every cited symbol at apply time.

Prerequisite (test-only, lands before S1 asserts): expose `trafficGroup`
and `campLight` on `window.__rsw` (neither is exposed today — grep: only
decls `:1647/:2196` + init writes). Entrance probes need no new exposure:
`pushOutExtra` is on `__rsw` (`:2452`).

## 6. Slice order

| Slice | Content | Size |
|---|---|---|
| S0 | `__rsw` exposures (`trafficGroup`, `campLight`) — test-only | 2 lines |
| S1 | Stop literals (traffic/camp) + quit reorder (§4 steps 5–8, `chalSyncScore`, dup-write deletion) + `timed/time` title defaults + `camReady` in `startRun` | ~10 lines, `game.js` only |
| S2 | Entrance gate: entsplit E1/E2 (`entrance.js`) + G1–G4 (`game.js`), re-anchored per §3 | per entsplit (~27 lines) |
| S3 | `resetRunFields()` extraction (§2 placement/payload) + 2 call sites (§3) | ~35 lines moved, net ~0 logic |
| — | `finishRun`/`pauseGame` split-brain teardown (quitclean §5 M) | **out of scope**; decide separately |

Decisions for the boss (one line each, defaults in spec): **D1** title ToD
policy (preserve skate preset vs always-Noon — S1 does not change it;
survival quit already Noons via stop `:6038`). **D2** `chalSyncScore`
start-path no-op: pin (spec) vs fix (separate slice). **D3** R-key compare
guard: optional belt (§4).

## 7. Proof bar — Q1–Q9 adapted (binding; not run here)

Counters via `window.__rsw` (`state/trick/input/player/pushOutExtra :2452`,
`survival :7024`, S0-exposed `trafficGroup.visible`/`campLight.intensity`).
Entrance probes: `pushOutExtra(1540,-2412.6,0.45)[2]` (jersey) and
`pushOutExtra(1540,-2420,0.45)[2]` (car) — must miss outside survival.
**Title vector (new in S3, asserted at title in every row)**: `mode='title'`,
exactly one `.open` screen (title), `pauseBtn.hidden`, body classes
off ⇔ flags, `input` all-false, `grind/manual=null`, run vector neutral
(score/combo/time=RUN_SECONDS/spots empty/log empty/needs 100-100-80-80/
trick all-zero/`lift=v=0`), `survival.hud` hidden, loot hidden, swarm
empty, `trafficGroup.visible=true`, `campLight.intensity=0`, entrance
probes miss, `state.timed=true`, `state.survival=false`, vehicle buttons
undimmed (opacity `''`).

- **Q1 timed:** Play → mid-air + mid-grind → P → Quit. Title vector; then
  Play-btn → timed run (score 0, time 120, camera snapped: `camReady`
  false-then-true at spawn, no swoop frames), traffic visible in-run.
  `finishRun` untouched: a separate timer-expiry row asserts over-screen
  score/log intact (helper-not-called proof).
- **Q2 free:** Free → build open → P → Quit. Title `timed=true` (fails
  today), run vector neutral. Then Free-btn: build eligible, palette clean.
- **Q3 survival day:** Survive (cycle < 0.8) → search node → P → Quit.
  Stop fired: hud/loot/useBtn off, Noon, **veh buttons undimmed** (fails
  today — keyed trap), traffic visible (fails today), camp 0. Re-enter:
  day/haul semantics per store unchanged by S1–S3.
- **Q4 survival night (headline):** force cycle ≥ 0.8 → swarm → P → Quit.
  Title: enemies 0, banner hidden, camp 0 (fails today), probes miss
  (fails today, post-S2), traffic visible. Then Free: cross US-72
  x=1540 — no bail/push-out; traffic visible+moving; camp dark all run.
- **Q5 death:** night → die → `over` frozen (asserted, not patched) →
  over-Quit. Same title vector; veh undimmed (fails today). Re-enter same
  day: raid not double-resolved.
- **Q6 timed-over:** timer expiry (photo-on variant) → over visible,
  `finishRun` renders from live fields (helper absent — assert
  `overScore`/`trickLog` populated) → over-Quit. No exception; stop not
  called (survival already false).
- **Q7 compare:** from play/title/over + photo variant → (a) II returns to
  origin (F3 `:6063-6074`); (b) direct `quitToTitle()`: pose restored,
  title vector holds; (c) compare-from-title → R must not stealth-start
  free (fails today) — post-S1 it starts title-default timed, or with D3
  does not start at all. Pin chosen outcome.
- **Q8 photo:** F in play → P (pause visible, photo cleared) → Quit;
  direct-quit variant clears `photoMode`/body/`__rsw.photoMode`. Helper
  never runs on the F/P path (pause-freeze row: score unchanged across P).
- **Q9 build direct:** Free → build open → probe `quitToTitle()`: build
  off, palette hidden, `base` inactive, site archived, collider count
  stable quit→re-enter; run vector neutral without touching base layout.
- **Idempotence:** Survive→Quit→Free→Quit→Survive→Quit ×2: gate
  hit/miss alternates exactly, collider len 4⇔0 (post-S2), traffic
  visible ⇔ non-survival at every title, no duplicates on R/again ×3.
- **Static:** grep writers — `trafficGroup.visible` = {`:6597` false,
  stop true}; `campLight.intensity` = {survival branch, stop 0};
  `resetRunFields(` definition + exactly 2 call sites, zero in
  `finishRun`/`pauseGame`; `quitToTitle` contains no traffic/camp/entrance
  writes (delegation only); helper body contains no
  `timed/survival/best/time` writes; zero `state.survival`-keyed cleanup
  inside stop. `tests/`: add a headless quit-matrix page/asserts (S0 lane)
  — today zero coverage.
- **Phone acceptance (390×844, touch):** Survive → night → II → Quit →
  title screenshot (no barricade block, traffic present, no camp glow) →
  Free → cross x=1540 → traffic visible. Desktop counters supporting only.

---
Skipped: no browser/device run (lane). Anchors re-grepped at `33ca7a0`:
`web/game.js:107-116,139-159,1363-1393,1647,2196,2441-2452,2800-2819,
3894,3955-3985,4035-4131,5921-5936,5938-6039,6041-6133,6428-6445,
6555-6601,6681,6745-6769,7015-7024` + `entrance.js:162-288`, parents
`SWARM3_20261214_quitclean.md` (§2 matrix, §5 slices, §6 Q-bar) and
`SWARM3_20261214_entsplit.md` §4.2 (G1–G4). Unlanded specs assumed, not
applied: entsplit gate (S2), S0 exposures. Risk: `game.js` churn —
re-grep cited symbols at apply time.

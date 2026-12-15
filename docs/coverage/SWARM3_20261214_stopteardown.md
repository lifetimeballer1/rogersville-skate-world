# SWARM3 2026-12-14 — stopSurvivalMode teardown completeness audit (stopteardown)

Scope: junction `rogersville-world` only, game HEAD `33ca7a0` (verified:
`git log --oneline -1` = `33ca7a0…`). Cloud/light — no code edits, no
browser. Lanes combined: quitclean (`SWARM3_20261214_quitclean.md`, written
at `726782d`, re-verified here), enttoggle (entrance gate timing), buildstyle
§3.1/§6 (skyhoist Hunk E missing), resetrun (stop-funnel S1a/S2 spec).
All line refs `web/game.js` unless named; re-grep by symbol before patching.

## Verdict: FAIL — `stopSurvivalMode` is a 5-line partial funnel; 5 survival-owned states leak through it

`stopSurvivalMode` (`:6029-6039`) resets exactly: raid banner, survival HUD,
loot visibility, swarm, useBtn, vehicle-button dimming, and the *visual*
time-of-day props (forced Noon). Everything else survival-owned is either
reset only by the next `startSurvivalMode` (title/skate residue, mostly
inert), deliberately persisted (day counter, pending raid report), or
**leaked into title and into the next skate run for the rest of the
session**:

1. **`trafficGroup.visible`** — sole writer in `web/` sets `false` every
   survival-play frame (`:6596-6597`); no `= true` anywhere. Stop never
   restores it: traffic moves invisibly in every later skate run.
2. **Entrance barricade + 4 colliders** — pushed once at init (`:7023`),
   never gated (`setEntranceGate` does not exist; builder defaults
   visible, `entrance.js:163-164,280`). Live in title view and colliding/
   bailing in the next skate run at US-72 x=1540 (`:6433`).
3. **`campLight.intensity`** — written only inside the survival branch
   (`:6580/:6582`); stop never zeroes it. Last night flicker glows through
   title and the whole next skate run.
4. **`pendingDawn` (+ `dawnWarned`)** — set at build-mode dawn
   (`:6534`/`:6547`), cleared only by the in-play flush (`:6556`) or a
   successful dawn (`:6513`). **Skyhoist Hunk E (`pendingDawn = null` in
   the startSurvival flag cluster `:5995-5998`) is still missing**, and
   stop doesn't clear it either: quit (or a skate interlude) carrying a
   pending dawn flushes a stale `DAY N` intro on the next survival start —
   and the flush unconditionally writes `lastReport: null` (`:6558`),
   which can eat a report stored after the stale dawn.
5. **`night` internal progress** — `daynight.js:71,127-133` `progress`
   is left at the quit-time value (≈0.9 after a night quit). Stop forces
   the *props* to Noon via `applyTimeOfDay` (`:6038`) but never calls
   `setProgress`, so `getProgress()` and `todIdx` disagree until the next
   `startSurvivalMode` resets it (`:5963`).

Plus the standing keyed-write trap: stop's two callers set
`state.survival` at opposite moments (`startRun :5874` **before** dispatch
`:5921`; `quitToTitle :6088` **after** stop `:6087`), so the
`syncVehButtons()` inside stop (`:6037`, comment claims "already false
here") undims correctly only on the start path. Any new stop-side cleanup
keyed on that flag silently no-ops on quit-from-survival-night — the
headline path. All funnel fixes must be unconditional literals.

## Glossary (6)

- **Stop funnel** — `stopSurvivalMode` (`:6029-6039`), the single teardown
  both `quitToTitle` (`:6087`) and skate `startRun` (`:5921`) delegate to.
  Survival-side `startRun` never calls it.
- **Unconditional literal** — a write like `trafficGroup.visible = true`
  that cannot diverge between the funnel's two keyed-timing callers.
- **Frozen-in-over** — `finishSurvival*` hide HUD/useBtn but leave loot,
  swarm (death), traffic, camp, entrance, night progress as-is behind the
  results screen; `update` returns off-play (`:6229-6232`). Inert until
  quit/next start resyncs. Deliberate for loot; load-bearing that
  `state.survival` stays `true` in `over` so quit-from-over still funnels.
- **START residue** — stale until next `startSurvivalMode` resets it;
  inert at title/skate because every consumer is survival-gated. Cheap,
  but each is a future keyed-read accident.
- **Pending dawn** — `{day, lines}` deferred at a build-mode dawn
  (`:6534`), flushed at `:6553-6559` when `!buildMode && mode==='play'`.
  Its report is *not* consumed until flush (`:6541-6544` gated), so
  clearing the variable (not the store) on teardown is lossless — the
  next start's due-report path (`:6013-6026`) re-presents it.
- **Split-brain mirrors** — paired state that teardown updates only half
  of: `todIdx`/props vs `night.progress`; `survivalDay` let vs
  `__rsw.survivalDay`; store day/report vs in-memory copies.

## 1. Teardown inventory — every survival-owned state

Classes: **STOP** reset in `stopSurvivalMode` · **START** reset only by
next `startSurvivalMode`/`startRun` · **LEAK→RUN** survives into title +
next skate run · **KEYED** works on start path, fails on quit path ·
**PERSIST** intentional · **FROZEN** left in `over`, resynced on exit.

| State (decl) | stopSurvivalMode `:6029-6039` | finishSurvival `:6139` / finishSurvivalDeath `:6178` | Next-start backstop | Class |
|---|---|---|---|---|
| Raid banner + timer (`:4798-4818`) | ✓ `hideRaidBanner :6030` (display+timer) | ✓ `:6150` / conditional `:6191` (resolved banner kept) | — | STOP ✓ |
| `survival.hud` root/prompt (`survival_hud.js:331-337`) | ✓ `hide :6032` | ✓ both `:6152/:6192` | `show :6000` | STOP ✓ (intro/toast timers not cleared by `hide`; fire into hidden root, benign) |
| `loot.group.visible` (+ring child) | ✓ `= false :6033` | **no write** — frozen visible | shown `:5948` | STOP ✓ / FROZEN in over |
| Loot internals (inv, `active` channel) | no write | no write | ✓ `reset() :5946` | START (hidden + no off-survival update) |
| Swarm (`:6851`, clear `:6873-6879`) | ✓ `clear :6034` (dispose, `active/spawnT/useWas` reset) | ✓ `clear :6153` / **✗ death leaves actors** | ✓ again `:5945` | STOP ✓ / FROZEN (death-over only) |
| `useBtn` display | ✓ `none :6036` | ✓ both | restored `:5941` | STOP ✓ |
| Vehicle dimming (`syncVehButtons :3978`) | **KEYED bug** `:6037` — runs with `S=true` on quit path, `survivalVehBlock :3955` keeps dimming; comment true only via startRun | untouched | self-heals next start | KEYED (invisible at title; pattern is the hazard) |
| ToD props: `todIdx`, sun/hemi/fog/sky/exposure, `__rsw.timeOfDay` (`:5359-5377`) | ✓ `applyTimeOfDay('Noon',true) :6038` | **no write** — night props frozen in over | ✓ startSurvival `:5963-5964` | STOP ✓ / FROZEN |
| `night.progress` internal (`daynight.js:71`) | **no write** — props Noon but `getProgress()` stays ≈quit value | no write | ✓ `setProgress(0) :5963` | **LEAK (split-brain)** — consumers today survival-gated (`enterBuildMode :5216` needs `S` via `:5203`); probe-visible |
| `trafficGroup.visible` (`:1647`, init `:1747`) | **no write**; sole writer `=false :6597` | no write | **no write anywhere** (`updateTraffic :6599` moves invisible cars in skate) | **LEAK→RUN R1** |
| `campLight.intensity/position` (`:2196`, init `:7021-7022`) | **no write**; writers `:6580/:6582` survival-only | no write | skate never rewrites; `setVeh→resetGovernor` clears `govLampOff` (`:2212`) but not intensity | **LEAK→RUN R3** (only armed at dusk ramp ≥0.7, `:6577`) |
| Entrance group + `extraColliders[4]` (`:2441`, push `:7023`; `entrance.js:212,230` colliders) | **no write** — no gate helper exists | no write | colliders consumed every play mode (`:6433`, loop `:3894`) | **LEAK→RUN R2** + title-visible |
| `pendingDawn` (`:4767`) | **no write** | no write (flush needs `mode==='play'`, frozen) | **missing at start too** (Hunk E; cluster `:5995-5998` resets raid flags only) | **LEAK→NEXT SURVIVAL R4** — stale intro + unconditional `lastReport:null` at flush `:6558` |
| `dawnWarned` (`:4768`) | no write | no write | cleared only by successful dawn `:6513` | LEAK (minor): suppresses next save-fail dawn toast |
| Raid flags `raidAutoResolved/GoldenWarned/DuskWarned/ObjectiveHold` (`:4763-4766`) | no write | death may set `raidAutoResolved :6188` | ✓ recomputed/reset `:5995-5998`, dawn `:6520-6523` | START (telegraph tick survival-only `:6552`) |
| `cycle` / `banked` / `lastObjective` / `objMuted` / objectives step (`:7019-7020`) | no write | read for over labels only | ✓ `:5942-5944`, reset+store-replay `:5949-5962` | START; `objMuted` stuck only if replay throws (synchronous, no try) |
| `lastHaulSeen` (`:4409`) | no write | no write | ✓ nulled `:5947`, dawn `:6519` | START (read only in survival branch `:6498-6500`) |
| `survivalDay` + `__rsw.survivalDay` mirror (`:4762`) | no write | advance+persist `:6147-6149` (timer path, unreachable untimed — `state.timed` gate `:6239`, survival untimed `:5878`) / death pins `:6180` | adopted from store `:5966-5979` | PERSIST ✓ (store authoritative; mirror written at every change) |
| `lastRaidReport` (`:4769`) + store `lastReport` | no write (**correct** — unconsumed report must survive quit) | persists report at resolve | consumed once if due `:6013-6018`, dawn `:6541-6558` | PERSIST-until-consumed ✓ |
| `state.survival` + `body.survival-mode` | stop touches neither (caller-owned) | **both left true/on** — load-bearing for quit-from-over funnel (`:6086` guard) | ✓ decided `:5874-5875` | Ordering hazard (§2), not a leak today |
| In-hand haul + `banked` persistence | quit/stop save nothing | death banks penalty only | discarded at `loot.reset :5946` | PERSIST-gap by design ("a quit day replays", `:6143`) — pin, don't silently change |

Non-survival-owned but quit-adjacent (already correct, for completeness):
`clearTransientOverlays()` first in both quit (`:6081`) and startRun
(`:5871`) exits build/photo and zeroes input — note it exits build
*without* flushing `pendingDawn` (flush gate `:6553` needs play+survival),
which is exactly how R4 arms on a build-mode quit.

## 2. Leak table per origin path

"Stop?" = `stopSurvivalMode` fires. End-state is asserted **at title**
(quit rows) or **in the next run** (start rows).

| Origin path | Stop? | Reset at transition | Leaked / stale at destination |
|---|---|---|---|
| **A. Quit from survival night** (pause → quit-btn `:4128`) | ✓ `S=true` (`:6086-6087`) | banner, HUD, loot hidden, swarm disposed, useBtn, Noon props | 🔴 traffic invisible, campLight lit, entrance visible+colliders live, `night.progress`≈0.9; 🔴 `pendingDawn/dawnWarned` if a build dawn fired; KEYED veh dimming stale. `S=false`+class only after stop (`:6088-6089`) |
| **B. Quit from survival day** | ✓ as A | as A | traffic + entrance leaks armed regardless; camp leak only if past dusk ramp (`:6577`); pendingDawn only if dawn-in-build occurred earlier that day |
| **C. Quit from death-over** (`finishSurvivalDeath :6178` → over-quit `:4129`) | ✓ (only because `S` stays true in over) | at quit: as A | Pre-quit over is FROZEN: swarm actors rendered (`:6192` hide HUD only, no clear), loot visible, camp lit, traffic hidden. Quit ends all but A’s leaks. Penalty/report already persisted at death (`:6190`, `:6187`) |
| **D. Quit from timer-over** (`finishSurvival :6139`) | ✓ as C | at quit: as A | Unreachable in untimed survival (`:5878` forces `timed=false`; timer branch `:6239` needs `timed`). If ever reached: swarm cleared at finish (`:6153`) but loot still frozen-visible. No proof row needed beyond C |
| **E. Skate `startRun`** (title/over/pause/play/R) | ✓ with `S=false` first (`:5874`→`:5921`) | as A, veh dimming correct here | 🔴 Same R1/R2/R3 leaks **into the skate run itself**: invisible moving traffic, entrance bail at x=1540, camp glow. `pendingDawn` survives the entire skate interlude |
| **F. Survival `startRun` from survival** (R/again `:4062,:4125-4126`, Enter-over `:4065-4067`) | ✗ never called | start resets cycle/banked/loot/objectives/night-0/raid flags/HUD (`:5942-6009`) | 🔴 `pendingDawn` flushes stale on first play frame (`:6553`) — Hunk E gap; `dawnWarned` suppresses warning. camp/traffic/entrance self-heal or already-on today |
| **G. Survival `startRun` from title/skate** (fresh enter) | ✗ | as F | as F — pending dawn from a previous quit segment flushes here |
| **H. Pause/resume, dawn wrap** | n/a | nothing (by design) | Correct: mode-only / intra-run. `pendingDawn` correctly deferred by pause (`mode==='play'` gate) |

## 3. Top risks

1. **R1 — `trafficGroup.visible` is write-once-false per session**
   (`:6597` only writer; grep `web/`: zero `= true`). Ghost traffic
   brakes invisibly for the player in every post-survival skate run.
   Fix shape: unconditional `trafficGroup.visible = true` in stop.
2. **R2 — Entrance always-on** (`:7023` push, no gate API). Visual at
   title, physical in next skate run (`:6433` bail/halve). Fix is the
   already-specced entsplit gate: unconditional
   `setEntranceGate(false)` beside loot-hide `:6033`, clear-then-push,
   init default-off replacing `:7023`, start-ON beside loot-show `:5948`.
   Quit must grow **no** entrance write of its own.
3. **R4 — `pendingDawn` cross-run leak** (buildstyle §3.1, still live).
   Wrong-day intro/toast on re-entry, plus flush's unconditional
   `saveSurvivalStore({lastReport:null})` (`:6558`) can consume a report
   stored after the stale dawn. Clearing the variable in stop *and* at
   start (Hunk E) is lossless: the store report is re-presented by the
   start due-report path (`:6013-6026`) / next dawn.
4. **Keyed-write trap (pattern risk, already bitten)** — `syncVehButtons`
   `:6037` comment is false on the quit path. Any `if (!state.survival)`
   stop-write passes start-path tests and no-ops on
   quit-from-survival-night. Mitigation: unconditional literals + assert
   stop's precondition (`S===false` on entry, both callers) per resetrun §4.
5. **Frozen-over load-bearing `S=true`** — quit-from-over funnels through
   stop *only* because `finishSurvival*` never clears `state.survival`/
   class (`:6086` guard). A future tidy that "cleans up in finish" breaks
   quit-from-death silently. Either pin frozen-in-over with a test, or
   make quit call stop unconditionally and re-audit — never half-way.

(Honourable: night-progress split-brain §1 — one-line fix in stop,
`night.setProgress(0.25)` beside the Noon props, matching `daynight.js:71`
default; probe-visible today, consumer-safe only because reads are
survival-gated.)

## 4. Slices (batched with the quitclean/resetrun funnel)

**S — stop-funnel literals + Hunk E + keyed-trap precondition (~8 lines,
one patch; is quitclean S1 + resetrun S1a/S2-stop-half):** inside
`if (survival)` beside loot-hide `:6033`, unconditional:
`trafficGroup.visible = true` (guarded), `campLight.intensity = 0`
(guarded), `pendingDawn = null; dawnWarned = false;`,
`survival.night.setProgress(0.25);`, and (with M below)
`setEntranceGate(false)`. Plus Hunk E proper: `pendingDawn = null;
dawnWarned = false;` in the startSurvival flag cluster after `:5998`
(covers F/G, where stop never runs). Plus quit ordering per resetrun §4:
move `state.survival=false` + body-class removal above the stop call in
`quitToTitle` (after `rememberBest :6082`, which is survival-guarded
`:154`) so `:6037`'s comment becomes true on both paths — or re-run
`syncVehButtons()` after `:6088`. No keyed writes, no quit-side
entrance/traffic/camp writes.

**M — entrance gate (entsplit G1–G4, unlanded):** `entrance.js` subgroup
split + clear-then-push helper (`length=0` then conditional push —
push-alone duplicates 4→8→12 on R/again and double-ejects, enttoggle §3);
init-off replaces `:7023`; start-ON beside `:5948`; stop-OFF is the S
literal above. Sequence in the same patch series as S (S first so proof
rows can assert the OFF vector). Signage stays visible in every mode
(assert separately so a whole-group regression fails loud).

**M — `resetRunFields()` helper (quitclean/resetrun S3):** extract
`startRun :5880-5908` neutral block, call from startRun and quitToTitle
(after `rememberBest`+`chalSyncScore` while score live); `state.timed=true`
at quit (title default, kills compare+R stale-flavour path). Quit then
lands with a pristine run-vector. `finishRun`/`pauseGame` untouched.

**M — finish split-brain decision (pin or funnel):** either
`finishSurvival*` keeps frozen-in-over (loot+gate+swarm-death asserted
frozen, quit-from-over || title vector = path A) **or** finish calls stop
and quit's `:6086` guard becomes unconditional. One test pins whichever
is chosen; do not land half.

**L — transition funnel + probe exposure:** single-screen-transition
owner (modes M6), `trafficGroup`/`campLight` on `window.__rsw` exist
today only as closure vars — the S proof rows need them exposed (test-only
lines). Window-blur `zeroInput`, `#credits.open` in
`clearTransientOverlays`. Only if a 4th overlay / 2nd KEYED incident lands.

Policy pins for boss (one line each, blockers for M only): title ToD
always-Noon vs preserve skate preset (stop currently forces Noon on every
skate start too); quit haul discard = intentional day-replay (`:6143`)
vs flush-on-quit.

## 5. Proof bar — quit-from-night title vector (binding)

Counters via `window.__rsw` (S/L-exposed `trafficGroup`, `campLight`;
existing `state`, `survival :7024`, `survivalDay`, `pushOutExtra` probe).
Entrance probes: `pushOutExtra(1540,-2412.6,0.45)[2]` (jersey) and
`(1540,-2420,0.45)[2]` (car) — must **miss** outside survival, hit inside.
XOR assert every row: `barricade.visible ⇔ extraColliders.length===4 ⇔
probe-hit`; signage visible every row.

**Headline row Q-NIGHT (quit-from-survival-night):** Survive → force
night (`survival.cycle` ≥ 0.8·len via probe) → swarm spawned + camp lit →
**enter build at site → force dawn** (arms `pendingDawn`) → P → Quit.
Assert **at title** (not after next start): `mode='title'`, exactly one
`.open` screen, `pauseBtn.hidden`, body classes
`survival-mode/photo-mode/build-mode` all off ⇔ flags, `input` all-false,
`grind/manual=null`, `player.v=0`, `survival.hud.isVisible()=false`, loot
group hidden, swarm `enemies` empty, raid banner hidden + timer cleared,
**`trafficGroup.visible=true`, `campLight.intensity=0`, entrance probes
miss + signage on, `night.getProgress()≈0.25` (today ≈0.9 — fails),
`pendingDawn===null && dawnWarned===false` (probe-expose or infer via
row Q-REENTER), veh buttons undimmed (today fails), `todIdx`=Noon-polarity
per pin, store `lastReport` **still present** (stop must not consume it).
Then Free-btn skate: cross US-72 x=1540 — no bail/push-out; traffic cars
visible+moving; camp dark all run.

- **Q-DAY:** quit cycle<0.7 → same title vector (camp-0 row passes
  trivially; traffic/entrance rows fail today).
- **Q-DEATH:** night death → assert frozen-in-over first (swarm actors
  present, loot visible, `S=true`, class on — pinned, not patched) →
  over-Quit → title vector = Q-NIGHT; same-day re-enter: raid not
  double-resolved, death report consumed only at dawn (`:6013-6018`).
- **Q-REENTER (Hunk E):** arm `pendingDawn` in build → P → Quit →
  Survive again (and a skate-interlude variant): first play frames show
  **no stale `DAY N` intro/toast**, exactly one dawn presentation (start
  due-report path), store `lastReport` consumed exactly once, no
  wrong-day flush at `:6553`.
- **Q-STARTPATH:** title → timed → quit → title: stop not called (or safe
  no-op), Noon-polarity per pin, vector holds — proves quit rows, not
  start rows, are the discriminating tests.
- **Idempotence:** Survive(night)→Quit→Free→Quit→Survive→Quit ×2;
  survival R×3: collider count stays 4, traffic `visible ⇔ !state.survival`
  at every title.
- **Static:** grep writers — `trafficGroup.visible` = {`:6597` false,
  stop true}; `campLight.intensity` = {survival branch, stop 0};
  `pendingDawn =` = {decl null, dawn set, flush null, stop null, start
  null}; `extraColliders` writes only in gate helper (post-M); zero
  `state.survival`-keyed cleanup writes in stop; `quitToTitle` contains
  no entrance/traffic/camp/pendingDawn writes (delegation only).
- **Phone acceptance (390×844):** Survive → night → build→dawn → II →
  Quit → title screenshot (signage on, no barricade glow/camp light,
  traffic present) → Free → cross x=1540. Desktop counters supporting only.

---
Skipped: no browser/device run (lane) — all rows code-traced at `33ca7a0`
from `web/game.js:1647,1728-1789,2196,2212,2441,3955-3985,4051-4129,
4382-4440,4743-4818,5198-5256,5359-5417,5869-6039,6041-6212,6228-6261,
6433,6498-6600,6780-6840,6868-6887,6953-7025` + `daynight.js:71,127-164`,
`survival_hud.js:325-341`, `entrance.js:153-288`. Unlanded specs assumed,
not applied: entsplit gate (R2/M), resetrun helper (M), skyhoist Hunk E
(R4/S). Risk: `game.js` churn — re-grep cited symbols at apply time.

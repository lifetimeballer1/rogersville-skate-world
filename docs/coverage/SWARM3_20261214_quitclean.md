# SWARM3 2026-12-14 — quitToTitle state-cleanup completeness audit (quitclean)

Scope: junction `rogersville-world` only, game HEAD `726782d` (verified:
`git rev-parse --short HEAD` = `726782d`). Cloud/light — no code edits, no
browser. Lanes combined: modes R3 (`SWARM3_20261214_modes.md`, written at
pre-`clearTransientOverlays` code — its photo-at-quit row is **superseded**,
see §1) and enttoggle (`SWARM3_20261214_entsplit/enttoggle.md`, entrance gate
spec, also unlanded). All line refs are `web/game.js` unless named. Every
claim below was re-grepped at `726782d`; runtime claims are code-traced, §6
is the binding proof bar. `tests/` has **zero** `quitToTitle` coverage today
(grep: 0 hits).

## Verdict: FAIL — `startRun` backstop saves run state, but 3 world leaks survive it

`quitToTitle` (`:6057-6075`, 19 lines) is a thin delegator: transient overlays
→ `rememberBest` → grind/manual null → `leaveCompare` → conditional
`stopSurvivalMode` → mode/screens. Almost everything else is **not reset at
quit**; it is reset (or re-decided) by the next `startRun` (`:5847-5913`),
which is thorough for run-scoped state — score/time/needs/trick/challenges/
grind/manual/rigs all re-initialise there. So a button-started next run is
clean *except* for state `startRun` never repairs, all in
`stopSurvivalMode`'s blind spots:

1. **`trafficGroup.visible`** — its only writer in the repo sets `false`
   every survival-play frame (`:6553`); nothing anywhere sets `true`.
   After any survival visit, traffic moves invisibly in title and in every
   later skate run until reload.
2. **Entrance barricade + 4 colliders** — pushed once at init (`:6979`),
   never cleared or gated (the entsplit `setEntranceGate` helper does not
   exist). Inert at title (`update` early-return `:6205`), **live in the
   next timed/free run** (`pushOutExtra` pass `:6409-6421` is mode-blind):
   the survival set piece blocks/bails skaters at US-72 x=1540.
3. **`campLight.intensity`** — last written inside the survival branch
   (`:6536-6538`); neither `stopSurvivalMode` nor skate `startRun` zeroes
   it. A lit campfire light from survival night glows through title and
   the whole next skate run.

Plus one load-bearing stale flavour: `quitToTitle` never resets
`state.timed`, so title sits in the previous run's flavour — harmless for
title buttons (they pass flavour explicitly, `:4102-4104`) and for
Enter-on-title (forces survival `:4046-4049`), but live via
compare-from-title → R-key stealth start (`:4041-4044`, no compare guard),
which reuses the stale pair. And `camReady` survives every non-compare
restart, so the next run opens with a camera swoop from the quit spot
instead of a snap.

## Glossary (6)

- **Origin** — the combined state `quitToTitle` is entered from: paused
  (timed/free/survival-day/survival-night), over (timer/death), or the
  overlay states compare/photo/build layered on play/paused/over.
- **Backstop** — `startRun`'s reset block (`:5857-5885`) + its
  `stopSurvivalMode` dispatch (`:5898`). Fields only the backstop clears
  are title-residue, not next-run leaks — unless the backstop itself
  relies on the stale value (it does for `camReady`, §4 R5).
- **Keyed vs unconditional write** — `stopSurvivalMode` is called with
  `state.survival` already `false` from `startRun` (`:5852` before
  `:5898`) but still `true` from `quitToTitle` (`:6064` before `:6065`).
  Any cleanup keyed on that flag works on one path and no-ops on the
  other (§4 R5, already bitten by `syncVehButtons :6014`).
- **Frozen-in-over** — survival sub-state (swarm/loot/night/gate) left as
  the run left it behind the results screen; `update` is inert in `over`,
  so it is cosmetic there and resynced by the next dispatch. Deliberate
  for loot/gate (enttoggle §2.5); quit-from-over is where it must end.
- **Title-only residue** — stale values visible to probes/HUD writers at
  title but re-decided by the backstop before any consumer runs. Cheap,
  but every such field is a future keyed-write accident waiting to happen.
- **Next-run leak** — state neither quit nor the backstop repairs;
  survives into the following run's play. The failing class (§4 R1–R3).

## 1. What quitToTitle actually does (`:6057-6075`)

| Step | Call | Clears |
|---|---|---|
| `:6058` | `clearTransientOverlays()` (`:6018-6023`) | `pauseBuildHint` text; photo (`setPhotoMode(false)` `:6020` → flag/body class/photoBtn/`__rsw.photoMode :5362-5368`); build (`exitBuildMode :6021` → `:5208-5217`); `zeroInput()` (`:6022`, every `input.*` false `:5176`) |
| `:6059` | `rememberBest()` (`:138-145`) | Banks score→`best`+`saveBest()`; survival-guarded (`:139` returns) — survival quit banks nothing, correct |
| `:6060-6061` | `grind = null; manual = null` | Active grind/manual objects dropped (no score settlement — grind lump only pays on natural exit `:6448`, quit forfeits it; pre-existing, pin in §6) |
| `:6062` | `leaveCompare()` (`:2778-2800`) | `compare.active/origin=false/null`, saved pose restored (x/y/h/v/z + rig root `:2782-2793`), FOV restored (`:2795`), `camReady=false` (`:2797`), `#cmp-info` hidden. **No-op if compare inactive — including no `camReady` reset** |
| `:6063-6067` | `if (state.survival) { stopSurvivalMode(); state.survival=false; body class off }` | Only on survival-flagged origins. `stopSurvivalMode :6006-6016`: `hideRaidBanner()` (timer+display `:4794-4797`), `survival.hud.hide()` (`:6009`), `loot.group.visible=false` (`:6010`), `swarm.clear()` (`:6011` → enemies removed/disposed, `active/spawnT/useWas` reset `:6829-6835`), `useBtn` none (`:6013`), `syncVehButtons()` (`:6014`, **keyed-buggy here**, §4 R5), `applyTimeOfDay('Noon',true)` (`:6015` → todIdx/sun/hemi/fog/sky/exposure/todBtn/`__rsw.timeOfDay :5337-5356`) |
| `:6068-6074` | `mode='title'`; `player.v=0`; pause/over close, title open; `pauseBtn.hidden=true`; `titleBest` refresh | Mode/screens only. No player/trick/camera/state-field writes beyond `v` |

Callers (only two, both buttons): `quit-btn` `:4109` (pause panel) and
`over-quit-btn` `:4110` (over screen). There is **no** quit control in play,
compare, photo, or build — those percent-enter quit only via
pause/over first (§3), or a direct probe call.

**Correction to modes-lane R1:** photo/build/input at quit are now
**cleared** (`clearTransientOverlays` exists at HEAD and is called by
`startRun :5849`, `pauseGame :6026`, `quitToTitle :6058`, `finishRun :6079`).
The residual photo hole is elsewhere: F toggles photo in any mode
(`:4031`, guard only refuses build `:5371`), so photo can still hide the
*title* the player just quit to — but that is re-entry, not quit residue.

## 2. Per-field cleanup matrix (`726782d`)

Classes: **QUIT** cleared at quit · **START** cleared only by next
`startRun` (title residue, inert) · **LEAK→RUN** survives into next play ·
**KEYED** works on start path, fails on quit path · **PERSIST**
intentional cross-run/world state · **benign-stale** never reset anywhere,
guarded at every consumer.

### 2a. Core run state (`state` `:107-113`, `player` `:2418`, `trick` `:2445-2446`)

| Field/group | quitToTitle | Next startRun | Class |
|---|---|---|---|
| `mode`, screens, `pauseBtn.hidden`, `titleBest` | ✓ `:6068-6074` | — | QUIT |
| `state.timed` | **no write** | re-decided `:5856` | **TITLE-residue, load-bearing** via compare+R (`:4042-4044`) and `refreshBuildBtn` `:5226` / build eligibility `:5186` |
| `state.survival` + `body.survival-mode` | ✓ conditional `:6063-6067` (after stop) | ✓ `:5852-5853` | QUIT — but ordering creates KEYED bug in stop (§4 R5) |
| `state.time/score/combo/comboTimer/spots/trickLog/trickBuckets` | no write (`rememberBest` banks best `:6059`) | ✓ all `:5857-5864` | START (title HUD writers `:5538-5543` show stale behind overlay) |
| `health/stamina/hunger/thirst` | no write | ✓ `:5865-5868` (100/100/80/80) | START |
| `messageTimer` + toastEl opacity | no write; drains in title `tickUi :5613-5615` | ✓ `:5862` | START (toast fades behind title within its timer) |
| `trick.*` air/airV/airTime/spin/charge/flip/shove/shoveTarget/popBonus/popKind | no write | ✓ all `:5874-5883` | START — title camera base still adds stale `lift+air` (`:6699`) |
| `player.lift` | no write (grind height persists) | ✓ `:5884` | START |
| `player.v` | ✓ `:6069` (+ `update` `!play` guard `:6205-6207`) | ✓ `:5885` | QUIT |
| `player.x/y/h/z` | no write, **no re-park** (fresh-load park `:7054-7061` is load-only) | ✓ `placePlayer :5887` (survival spawn `:6758-6763` / town spawn `:6765-6770`) | START — title backdrop = quit spot, by apparent design |
| `grind`, `manual` | ✓ `:6060-6061` | ✓ `:5869-5870` | QUIT |
| `ollieWas`, `brakeWas` (`:114-115`) | no write | **no write either** (`setVeh` doesn't touch them) | benign-stale: pop needs `charge>0` (`:6352`, charge reset), shove needs fresh press in air (`:6298`) |
| `revEngaged :116` | no write | ✓ via `setVeh :3979` (called `:5895-5897`) | START |
| `state.frames` | no write | no write (`:6209` monotonic) | benign-stale probe counter |

### 2b. Camera / rigs / input / overlays

| Field/group | quitToTitle | Next startRun | Class |
|---|---|---|---|
| `camReady/camPos/camTarget` (`:6637`) | only via `leaveCompare :2797`; plain quit: untouched | **no write** (`leaveCompare :5886` early-returns when compare inactive) | **LEAK→RUN (visual)**: respawn lerps/swoops from quit spot (`:6712-6717`) instead of snapping (`:6708-6711`) |
| `camLook` yaw/pitch/zoom (`:4121`) | no write | no write (yaw recentres rolling `:6746`) | benign-stale user orbit preference |
| `camDipT :117` | no write; drains in title `updateCamera :6732-6734` | ✓ `setVeh :3991` | START |
| `camera.fov` | via `leaveCompare :2795` if comparing; else speed-FOV lerps home in title (`v=0`, `:6738-6743`) | ✓ `setVeh :3997-3998` | START/self-healing |
| rig `emoteT/pendingVictory` | no write; `emoteT` drains/cancels in title (`tickPlayerAnimations :1443-1449`, air-stale cancels), `pendingVictory` play-gated (`:1452`) holds | ✓ loop `:5871` + `setVeh :3993` | START |
| rig `bailT/idleT/ollieT/_airPrev`, mixer clock | no write; drains in title (skate `bailT :1459-1464`) | no write | benign-stale cosmetic (≤1.2 s bail clip if quit→start is instant) |
| rig deck/board/rider rotations | no write (manual pitch pose held in backdrop; `update` play branch owns them `:6574-6594`) | board x/y ✓ `setVeh :3995`; deck z lerps back first play frame | START (cosmetic) |
| `input.*` | ✓ `zeroInput :6022` | ✓ again `:5849` | QUIT (touch-button `.on` class `:4055-4062` can outlive until pointerup — cosmetic) |
| `photoMode` + body class + photoBtn + `__rsw.photoMode` | ✓ `:6020`→`:5362-5368` | ✓ `:5849` | QUIT — but unreachable by click while on (CSS `:4224-4232` hides `#pause/#over/#pause-btn`); all UI paths already cleared it at pause/finish entry |
| `buildMode` + `body.build-mode` + palette + `base` active/ghost | ✓ `:6021`→`exitBuildMode :5208-5217` (archives site `:5214`, rebuilds colliders `:5215`, `base.exit` `base.js:637-641` clears ghost/active) | ✓ `:5849` | QUIT — selection inside base module retained (`exit` clears ghost only), revalidated on next entry (`base.js:634`) |
| `compare.active/origin/saved` + `#cmp-info` | ✓ `leaveCompare :6062` | ✓ `:5886` (before `placePlayer`, restore-then-respawn `:5886-5887`) | QUIT; `index/spot :2773,2829-2830` persist = intentional station cycling |
| pause-menu `data-v` `.on` (vehicle choice) | untouched | ✓ reapplied `setVeh :3999-4001` | PERSIST vehicle preference |

### 2c. Survival subsystem (only via `stopSurvivalMode`, survival-flagged origins)

| Field/group | quitToTitle | Next startRun/startSurvivalMode | Class |
|---|---|---|---|
| `survival.hud` root/prompt | ✓ `hide :6009` (`survival_hud.js:331-337`) | ✓ `show :5977` | QUIT; intro/toast timers **not** cleared by `hide` (`clearTimers :235-238` unused there) — fire into hidden root, benign; next `intro` clears its own (`:434-438`) |
| `survival.loot.group.visible` + ring | ✓ `:6010` (ring is group child, `scavenge.js:272`) | ✓ shown `:5925` | QUIT |
| loot internal inv/`active` search/channel | no write (group hidden; `loot.update` play-only `:6475`) | ✓ `reset()` zeroes inv, un-empties, `active=null`, ring off (`scavenge.js:400-407`, called `:5923`) | START |
| swarm `enemies/active/spawnT/useWas` | ✓ `clear :6011`→`:6829-6835` (dispose all) | ✓ again `:5922` | QUIT (§3 death-over: frozen until quit, by design) |
| `survival.cycle/banked/lastObjective/objMuted`, objectives step | no write | ✓ `:5919-5921`, reset+store-replay `:5926-5938` | START |
| `night` internal progress | lit props overwritten Noon (`:6015`); internal `progress` stale (`daynight.js:127-134`) | ✓ `setProgress(0)` `:5940` | START (title lighting correct via applyTimeOfDay props) |
| `survivalDay` (`:4743`, `__rsw.survivalDay`) | no write | adopted from store `:5943-5952` | PERSIST day counter |
| `raidAutoResolved/GoldenWarned/DuskWarned/ObjectiveHold` (`:4744-4747`) | no write | ✓ recomputed/reset `:5972-5975` (dawn `:6493-6496`) | START — inert at title (telegraph only `:6518`) |
| `lastRaidReport :4748` | no write | consumed once if due `:5990-5996` (dawn `:6503-6510`) | PERSIST-until-consumed, by design |
| `lastHaulSeen :4390` | no write | ✓ nulled `:5924` (dawn `:6492`) | START; skate runs never read it (`syncHaul` survival-branch only `:6476`) |
| `useBtn.style.display` | ✓ none `:6013` | ✓ restored `:5918` | QUIT |
| vehicle-button dimming (`syncVehButtons :3959-3966`) | **KEYED bug**: runs inside stop while `survival=true` (`:6064` before `:6065`), so `survivalVehBlock :3937` keeps day-locked dimming at title. Comment `:6014` ("already false here") is true only via startRun | self-heals: skate start stop-with-false (`:5852`→`:5898`) or survival `sync :5959` | KEYED — invisible at title (buttons live in pause panel), but the pattern is the hazard (§4 R5) |

### 2d. World visibility / colliders / environment / governor

| Field/group | quitToTitle | Next startRun | Class |
|---|---|---|---|
| `trafficGroup.visible` (`:1632`) | **no write** (stop doesn't touch) | **no write** — sole writer `:6553` sets `false` every survival frame; grep: no `= true` anywhere in `web/` | **LEAK→RUN R1** |
| `campLight.intensity/position` (`:6977-6978`) | **no write** | skate: **never rewritten**; survival: rewritten `:6534-6538` | **LEAK→RUN R3** (skate legs + title) |
| entrance `group.visible` + `extraColliders[4]` | **no write**: builder default visible (`entrance.js:163-164,280`), pushed once (`:6979`), never cleared/gated; hide-loop excludes it (`:7046-7049`) | colliders **live in any play** (`:6409-6421`); gate helper spec-only (entsplit) | **LEAK→RUN R2** + title-visible |
| base pieces / gate visuals / `baseTailPolys` in `town.buildings`+`buildingBB` | rebuilt on build-exit (`:5215`); otherwise untouched | persist; `pushOut` applies in all modes | PERSIST intentional world — flag: survival-built colliders/gates also block timed runs; boss may dispute, not quit-specific |
| `extrasMesh.visible` + button `.on` | untouched | untouched | PERSIST user toggle (`:4091-4093`) by design |
| parked cars/pads, `townMeshes`, blenderMap visibility | untouched | untouched | load-time only (`:7070`, `:2401-2403`) — no leak |
| `trafficCars[]`, `pedestrians[]` positions/speeds | untouched; frozen off-play (`updateTraffic`/`updatePedestrians` only via play branch `:6555-6557`) | resume mid-route, never re-placed | benign-stale ambient carry-over |
| `todIdx`/sun/hemi/fog/sky/exposure/todBtn/`__rsw.timeOfDay` | survival/death origin ✓ Noon `:6015`; timed/free origin **preserved preset** (stop not called) | ✓ both branches (`:5898` stop-Noon / `:5940` night-0) | START — title backdrop lighting differs by origin (bright Noon vs cycled Dusk): pin one policy (§5) |
| governor rungs `govStep/govShadowOff/govLampOff`, pixelRatio, shadows | no write; `tickGovernor` play-gated (`:2208`) freezes rungs at title | ✓ `setVeh→resetGovernor :3970,2193-2202` | START (title backdrop render-degraded after a hot run) |
| `hint` opacity + 7 s timeout (`:5907-5908`) | no write; timeout still fires | ✓ re-shown `:5901-5909` | START (≤7 s cosmetic behind title) |

### 2e. Persisted / preference state (quit writes nothing; correct unless noted)

| Field/group | Handling | Class |
|---|---|---|
| `best` + `rsw.best` | banked at quit `:6059`, saved `:143`, title refreshed `:6074` | PERSIST ✓ |
| `chalBest` (`:1271`), `photoLife` (`:1286`) | saved at improvement/stamp (`:1354`, `:1315-1327`); `chalRun/chalDone/photoRunVisited` reset only at next start (`:5873`→`:1369-1375`) — note `chalSyncScore :5872` runs after `score=0`, a pre-existing no-op, so quit relies on pause/finish syncs (`:6029/:6083`) | PERSIST ✓ / START |
| wallet `inventory` (wood/cloth/metal) | saved on grant/place/remove/repair events (`:4375,4449,4478,4718`); `syncHaulToInventory` runs every survival play frame (`:6476`), so no unsaved delta normally pending at quit | PERSIST ✓ |
| loot haul inventory + `banked` | **never persisted**: store keys are day/emptied/lastReport/objIndex only (`:4355-4372`); zeroed at next survival start (`:5921-5923`). Quit→survival-restart discards haul; the day replays (comment `:6119`) | gap-by-design? — pin, don't silently change (§5/§6 Q3) |
| survival store day/emptied/objIndex/lastReport | merge-written at events (`:4419,4947,5956,6125,6489,6960`); quit flush = none needed for emptied (saved per haul delta) | PERSIST ✓ |
| base layout/gates/site archives (`rsw.base.*`) | module saves on mutate; build-exit archives (`:5214`→`:4545-4553`) — quit-while-building and normal pause-exit both archive | PERSIST ✓ |
| `muted`, `player.vehType/type`, rider variant | untouched by quit; vehicle reapplied at next start (`:5895-5897`, survival may downgrade locked vehicle) | PERSIST pref ✓ |
| `#credits.open` | **not cleared** by quit/start/pause (sole writers `index.html:278-283`) | TITLE-residue, direct-call only (overlay covers quit buttons) |
| audio loops | `rollSound` play-gated (`:5722`) — silent at title regardless of stale `v` (also zeroed) | ✓ |

## 3. Origin traces — how each origin actually reaches quit

Quit buttons exist only in pause (`index.html:171`) and over (`:216`);
several origins below therefore arrive pre-cleaned by their entry
transition. "Stop?" = `stopSurvivalMode` fires at quit (`state.survival`
true at `:6063`).

| Origin | Path to quit | Stop? | Distinctive title/next-run residue |
|---|---|---|---|
| Timed play | P/Esc or tab-hide (`:4116-4118`) → `pauseGame` (clears overlays `:6026`, banks best+chal `:6028-6029`) → quit-btn | no | `timed` stays **true** (only origin where stale flavour is harmless); tod preset preserved; R1–R3 leaks only if a prior survival visit armed them (traffic/entrance/camp are session-sticky, §2d) |
| Timed over (timer `:6219-6227` → `finishRun :6077`) | over-quit-btn | no | Same as above; score/log frozen for over screen (`:6101-6104`) then quit keeps them stale until next start (START class) |
| Free play (+build open) | build is play-only; `pauseGame` exits it first (`:6026`→`:6021`) → quit-btn | no | `timed=false` stale at title → compare+R stealth-free-run (§4 R4); tod preserved |
| Free over | over-quit-btn | no | As free play |
| Survival day (cycle < 0.8, swarm empty) | pause → quit-btn | **yes** | Loot hidden, hud hidden, Noon; KEYED veh-dimming stale; traffic/camp/entrance leaks armed |
| Survival night (cycle ≥ 0.8, swarm spawned, telegraphs fired) | pause → quit-btn | **yes** | `swarm.clear()` disposes all Hollow ✓; night/camp/traffic/entrance leaks (§4 R1–R3); raid flags stale until next start (START) |
| Survival death → over (`finishSurvivalDeath :6154-6188` via health `:6236`/swarm `:6902`) | over-quit-btn | **yes** (survival still true in `over` — this stale flag is what makes quit-from-death clean up at all) | Pre-quit `over` is frozen-in-over: swarm actors + loot visible behind results, night dark, camp lit. Quit ends all but R1–R3 + KEYED dimming. Penalty/report already persisted at death (`:6166,4947`); same-day re-enter must not double-resolve raid (§6 Q5) |
| Survival timer-over (`finishSurvival :6115`) | — | — | **Unreachable dead path**: survival forced untimed (`:5856`), timer branch needs `timed` (`:6215`). Listed so no proof row wastes time on it |
| Compare (origin play/title/over/paused, `:2814`) | pause screen closed (`:2827-2828`), pauseBtn = resume (`:4111-4114`); quit **unreachable by click** | n/a | Direct `quitToTitle()`: `leaveCompare` restores pose ✓ but stale `trick.air/lift` elevate title camera (`:6699`) until next start. The live hazard is around compare, not through quit: R in compare-from-title stealth-starts in stale flavour (`:4041-4044`) |
| Photo (F any mode `:4031`) | `#pause/#over` CSS-hidden (`:4224-4232`) → quit unreachable by click; pause/finish entries already cleared it | n/a | Direct quit clears ✓ (`:6058`). Residual: F on title/over hides those screens again (re-entry, not residue) |
| Build (free play or survival@site `:5186`) | pause exits build first; direct quit exits via `:6058` | if survival | Complete via `exitBuildMode` (§2b); archive+collider rebuild ✓. Nature-auto-exit at nightfall (`:6515`) unaffected |

## 4. Top 5 stale-state risks

**R1 — `trafficGroup.visible` is write-once-false for the whole session.**
Sole writer `:6553` (survival play branch); grep `web/` finds no
`= true`. `stopSurvivalMode` (the unit both quit and skate-start funnel
through) never restores it, and `updateTraffic :6555` keeps moving the
invisible cars in skate runs — ghost traffic that brakes for the player.
Armed by the first survival frame, never disarmed except reload. Fix
shape: unconditional `trafficGroup.visible = true` in stop (beside
`:6015`), **not** keyed (R5).

**R2 — Entrance colliders are always live outside survival (enttoggle).**
`extraColliders.push(...)` once at init (`:6979`), never cleared/gated;
the player pass applies them in every play mode (`:6409-6421`). Title
shows the barricade; the next timed/free run collides with it (bail if
`v>4.2`, `:6417-6420`). Inert at title only because `update` returns
(`:6205`) — assert at title *and* in the next skate run. The ratified
fix is entsplit's `setEntranceGate` (clear-then-push, unconditional
stop-side literal beside loot-hide `:6010`, init default-off, start-ON
beside loot-show `:5925`); quit must **not** grow its own write — it
inherits via stop on survival origins, and skate origins are already OFF
once init/start writes land.

**R3 — `campLight` stuck at last survival-night intensity.**
Written only at `:6536-6538` inside the survival non-build branch.
Quit-from-night, death-over, title, and entire skate runs inherit the
last flicker value/position at the nearest campfire; `govLampOff`
(`:6534`) only gates the survival-side write. Fix shape: unconditional
`if (campLight) campLight.intensity = 0` in stop. (Also note the
symmetric gap: stop hides loot but never the light — same site, same fix.)

**R4 — Stale `timed=false` at title is load-bearing through compare+R.**
Quit never resets `timed` (§2a). Title buttons and Enter-on-title
override it, but compare-from-title aliases to `paused`
(`:2818-2819`) where the R handler (`:4041-4044`, no `compare.active`
guard) calls `startRun(state.timed, state.survival)` — a free run the
user never chose, from a screen that never started one. Same stale flag
drives pause-build visibility (`:5226`) and build eligibility
(`:5186`) for any stealth-paused state. Fix shape: `state.timed = true`
in `quitToTitle` (title's declared default `:108`) **and/or** compare
guard on R — belt and braces, either alone closes the traced path;
pin both in §6 so a future handler can't reopen it.

**R5 — Two stop callers, opposite `state.survival` timing (keyed-write
trap).** `startRun` clears survival before dispatch (`:5852`→`:5898`);
`quitToTitle` clears after stop returns (`:6064`→`:6065`). Inside stop,
`syncVehButtons :6014` therefore dims correctly on the start path and
wrongly on the quit path (comment claims the opposite). Vehicle dimming
self-heals at next start and is invisible at title, so user impact is
~nil today — the risk is the *pattern*: R1/R2/R3 fixes written as
`if (!state.survival) …` in stop will pass every start-path test and
silently no-op on quit-from-survival-night, the exact path enttoggle
flags. Mitigation: unconditional literals in stop + the §6 quit-rows run
specifically (start-path rows passing proves nothing about quit).

Honourable mentions (below top 5): `camReady` swoop on every
non-compare restart (next-run visual, §2b — fix: `camReady=false` in
`startRun` after `placePlayer :5887`); tod-preset title lighting varies
by origin; `#credits.open` never cleared on transitions; haul/`banked`
discarded on quit→survival-restart (§2e — pin the replay-day policy
before calling it a bug).

## 5. Slices (sequenced)

**Single reset helper? Yes for quit, no as a universal funnel.**
`quitToTitle` and `startRun` both need "run fields to neutral"; today
quit hand-lists 4 writes and relies on the backstop for ~20. Extracting
the backstop block into one helper called by both is the smallest
complete fix for §2a/2b START-class residue. But `finishRun` must
**not** take the full helper — the over screen renders score/log
(`:6101-6104`) — and `pauseGame` must not (freeze is the point). So:
one helper, two callers (quit + start), with flavour decided outside it.

- **S — proof harness first (test-only):** headless Q-matrix (§6) via
  `window.__rsw`. Needs two one-line exposures (`trafficGroup`,
  `campLight` — neither is on `__rsw` today; entrance via
  `getObjectByName('rogersville-entrance')`, colliders via the existing
  `pushOutExtra` probe `:2437`). Fails today on R1–R4 rows by
  construction; lands the asserts before any patch.
- **S — stop-funnel literals + quit one-liners (~6 lines, one patch):**
  in `stopSurvivalMode` beside `:6010-6015`, unconditional:
  `trafficGroup.visible = true` (guarded), `campLight.intensity = 0`
  (guarded). In `quitToTitle`: `state.timed = true` (next to `:6068`),
  and move `state.survival=false` + body-class removal **above**
  `stopSurvivalMode()` (or re-`syncVehButtons()` after `:6065`) so the
  `:6014` comment becomes true on both paths. In `startRun`:
  `camReady = false` after `placePlayer()` (`:5887`). No new helper, no
  keyed writes.
- **M — entrance gate (entsplit, already specced):** `entrance.js`
  subgroup + `setEntranceGate` clear-then-push; calls at init-off,
  startSurvival-ON, stop-OFF (unconditional, beside loot writes). Quit
  inherits; explicitly no quit-side write. Sequence after S so the
  Q-rows can assert OFF-state at title (§6).
- **M — `resetRunFields()` helper:** extract `startRun :5857-5885`
  (score/time/needs/spots/log/buckets/combo/trick/grind/manual/rigs/
  challenges/lift/v) minus the flavour decides (`:5852-5856` stay in
  `startRun`); call from `startRun` and from `quitToTitle` after
  `rememberBest()` (+ `chalSyncScore()` before the reset, fixing the
  `:5872` ordering no-op for the quit path). Quit then lands at title
  with a pristine run-vector (probe-clean); title HUD writes zeros.
  `finishRun`/`pauseGame` untouched.
- **M — split-brain teardown decision (survival finish):** either
  `finishSurvival*` calls `stopSurvivalMode()` (over backdrop loses
  frozen swarm/loot; quit-from-over then must not depend on stale
  `survival=true` at `:6063`) or the frozen-in-over behaviour is pinned
  as deliberate with a test. Do not let a future "clear survival in
  finish" land without re-auditing `:6063` — today quit-from-death is
  clean *because* of the stale flag.
- **L — transition funnel (only if landed fixes drift):** `transitionTo`
  owning screens/`pauseBtn`/overlay-clear (modes M6), `window blur →
  zeroInput()` beside `visibilitychange :4116`, `#credits.open` added
  to `clearTransientOverlays`, explicit overlay state machine. Worth it
  only with a 4th overlay or a second KEYED incident.

Policy pins needed before M (boss, one line each): title ToD always
Noon vs preserve skate preset; quit zeroes run display fields (M helper)
vs stale-until-start (status quo); haul/`banked` discard-on-quit =
intentional day-replay (current comment `:6119`) vs flush-on-quit.

## 6. Proof bar — quit-from-each-origin scenarios (binding, not run here)

Counters via `window.__rsw` (`state/trick/input :2437,5401`,
`pushOutExtra :2437`, `survival :6980`, `photoMode :5367`,
`buildMode() :5281`, `chalRun/chalDone :5404-5406`) + S-exposed
`trafficGroup.visible`, `campLight.intensity`. Entrance probes:
`pushOutExtra(1540,-2412.6,0.45)[2]` (jersey) and
`pushOutExtra(1540,-2420,0.45)[2]` (car) — must miss outside survival.
Title vector asserted **at title** (not just after next start) in every
row: `mode='title'`, exactly one `.open` screen (title),
`pauseBtn.hidden`, `body.photo-mode/build-mode/survival-mode` all off ⇔
flags, `input` all-false, `grind/manual=null`, `player.v=0`,
`survival.hud.isVisible()=false`, loot group hidden, swarm empty,
`trafficGroup.visible=true`, `campLight.intensity=0`, entrance probes
miss, signage (`rogersville-entrance` outer group) visible,
`todIdx` per pinned policy, `state.timed=true` (post-S2).

- **Q1 timed:** Play → mid-air + mid-grind variants → P → Quit.
  Title vector; then Play-btn → timed run (score 0, time 120, air 0,
  camera snapped — `camReady` false-then-true at spawn, no swoop
  frames), traffic visible in-run.
- **Q2 free:** Free → open build (free-eligible) → P (build already
  exited) → Quit. Title `timed=true` (fails today). Then Free-btn:
  build eligible, palette clean, base inactive.
- **Q3 survival day:** Survive (cycle < 0.8) → search a node → P →
  Quit. Stop fired: loot/hud/useBtn off, Noon, veh buttons **undimmed**
  (fails today), traffic visible (fails today), camp 0. Re-enter
  Survive: day replays per store (emptied locked today, haul reset per
  pinned policy), swarm empty, traffic hidden again in-play.
- **Q4 survival night (headline):** Survive → force night (probe/
  `sleep`-skip: set `survival.cycle` ≥ 0.8·len) → swarm spawned →
  P → Quit. Title: enemies 0, raid banner hidden, camp 0 (fails today),
  probes miss (fails today), traffic visible (fails today). Then Free:
  cross US-72 x=1540 in-run — no bail, no push-out; traffic cars
  visible and moving; camp light dark all run.
- **Q5 death:** Survive → night → die (swarm hits `:6902`) → `over`
  frozen (swarm/loot visible-behind-results asserted, **not** patched)
  → over-Quit. Same title vector as Q4 + veh undimmed (fails today);
  re-enter same day: raid not double-resolved, death report consumed
  only at dawn per `:5970-5996`.
- **Q6 timed-over:** timer expiry in photo-on (F before expiry) → over
  visible (photo cleared at finish `:6079`) → over-Quit. Title vector;
  `stopSurvivalMode` must be a safe no-op (not called, `state.survival`
  already false) — assert no exception and tod per policy.
- **Q7 compare:** enter compare from play/title/over (C `:4035`) +
  photo-on variant → (a) II/resume returns to origin screen; (b) direct
  `quitToTitle()` probe call: `compare.active=false`, pose restored to
  pre-compare spot, FOV base, title vector holds (air/lift residue per
  pinned policy); (c) compare-from-title → R must **not** stealth-start
  (fails today: starts free) — or, if guard rejected by boss, R must
  start the title-default flavour.
- **Q8 photo:** F in play → P (pause must be visible, photo cleared
  `:6026`) → Quit; F in over → over hidden (assert CSS guard is the
  only barrier) → direct quit clears `photoMode`/body/`__rsw.photoMode`.
- **Q9 build direct:** Free → build open → probe `quitToTitle()`:
  `buildMode=false`, palette `display:none`, `base.isActive()=false`,
  ghost cleared, site archive written (`rsw.base.sites.v1` contains
  site), `baseColliders` count stable across quit→re-enter.
- **Idempotence:** Survive→Quit→Free→Quit→Survive→Quit sequence ×2:
  survival legs probes-hit/len-4 (post-gate), skate legs miss/len-0,
  traffic visible ⇔ non-survival at every title, no duplicate colliders
  (`R`/again ×3 in survival: push-out delta equals single-collider value).
- **Static:** grep writers — `trafficGroup.visible` = {`:6553` false,
  stop true} only; `campLight.intensity` = {survival branch, stop 0};
  `extraColliders` writes only in gate helper (post-M); zero
  `state.survival`-keyed cleanup writes in stop; `quitToTitle` contains
  no entrance/traffic/camp writes of its own (delegation only).
- **Phone acceptance (390×844, touch):** Survive → night → II → Quit →
  title screenshot (no barricade block, traffic present, no camp glow)
  → Free → cross x=1540 → traffic visible. Desktop counters are
  supporting evidence only.

---
Skipped: no browser/device run (lane), so Q1–Q9 are code-traced asserts
from `web/game.js:107-116,138-145,1148,1632-1752,2181-2229,2420-2450,
2773-2830,3873-3895,3936-4031,4041-4118,4355-4420,4496-4553,4743-4797,
5176-5234,5337-5373,5401-5410,5419-5427,5534-5618,5718-5748,5832-5913,
5916-6075,6077-6188,6204-6280,6408-6421,6474-6560,6637-6750,6799-6906,
6937-7084` + `entrance.js:162-288`, `scavenge.js:373-411`,
`survival_hud.js:231-448`, `daynight.js:121-171`, `base.js:630-646`,
`index.html:147-283` at `726782d`. Unlanded specs assumed, not applied:
entsplit gate (R2 fix), modes S/M slices beyond `clearTransientOverlays`
(which has landed). Risk: `game.js` churn — re-grep cited symbols at
apply time.

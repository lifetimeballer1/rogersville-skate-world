# SWARM3 dawnbuild — dawn-fires-while-building interaction audit (2026-12-14, HEAD `726782d`)

Scope: junction `rogersville-world` only; game HEAD `726782d` verified this pass
(`git rev-parse --short` + `git show 726782d` + grep/read of `web/game.js`,
`web/survival_hud.js`, `web/scavenge.js`, `web/daynight.js`, `index.html`).
Cloud/light: no browser, **no code edits**. This aspect only: batch2a's
consequence that the dawn block now sits outside the night-systems gate.
Dawn save-ordering itself is owned by `SWARM3_20261214_dawnorder.md` (S0,
pre-batch2a HEAD) — cross-referenced, not re-litigated, below.

## Verdict

**Latent, not live — conditional pass.** At `726782d` dawn cannot fire while
`buildMode` is true through any shipped clock path: batch2a added an entry
gate at nightfall (`web/game.js:5174-5176`) and a forced exit at
`SWARM_NIGHT_AT` (`:6494-6495`), and the arithmetic makes the exit
unmissable (proof below). Every mid-build dawn effect in the ungated block
(`:6463-6492`) is therefore currently unreachable in normal play, and most
are benign-by-ordering even if reached. Two effects would bite if a future
change makes it reachable (probe/state jumps today): the night's raid +
swarm are silently skipped, and the dawn report is consumed the same frame
it is shown over the palette while taps still place pieces underneath it.
Recommend the small S slice (defer dawn UI to build-exit + live
`setProgress` in build + one `refreshPalette()`), not an exit-at-dawn.

### Reachability proof (why dawn-in-build is unreachable today)

- Cycle advances `survival.cycle += cycleDt` (`:6462-6463`) with
  `cycleDt ≤ 0.5 s/frame` (cap at `:6967`); day lengths are 240/210/120 s
  (`:101-105`). Transit from the 0.8 exit threshold (`SWARM_NIGHT_AT`,
  `:106`) to wrap (1.0) is ≥ 0.2×120 s = 24 s ≈ **48 frames minimum**.
- The build branch checks `day01 >= SWARM_NIGHT_AT → exitBuildMode()`
  every play frame (`:6494-6495`, computed after the dawn block at `:6493`),
  so exit strictly precedes wrap. Pause cannot stall it:
  `update()` early-returns when not `play` (`:6185`), and
  `clearTransientOverlays()` force-exits build on pause/quit/finish
  (`:5998-6003`, called `:6005`, `:6038`, `:6059`) — before any
  day-boundary save (`finishSurvival` `:6105` is only reached via
  `finishRun` `:6067`, after `:6059`).
- Entry past the threshold is refused (`:5174-5176`, "building closed
  until dawn") reading `night.getProgress()`, which is live-refreshed
  every non-build play frame (`:6497`) — no stale-read window in play.
- Residual entries are all non-clock: probe/state manipulation
  (`__rsw.survival` exposure `:6960` makes `survival.cycle` assignable;
  `setSurvivalDay` `:5278-5282` can shrink `dayLengthFor` 240→120 s under
  a live cycle >120 s, wrapping next frame), or future edits (raising the
  `:6967` cap, removing `:6495`, new `buildMode` setters — today it is
  module-local, written only at `:5179`/`:5190`).

## Glossary (6)

| Term | Meaning |
|---|---|
| Dawn commit | The ungated block `web/game.js:6465-6492`: day++, emptied reset, loot refill, raid-flag reset, HUD day/sync/intro/toast |
| Night systems | The `else` branch `:6497-6521` (`setProgress`, telegraphs, raid resolve, night/swarm update, camp light) — skipped while `buildMode` |
| Deferred dawn UI | Showing intro/toast and consuming `lastReport` at build-exit instead of inside the dawn frame (S slice) |
| Probe jump | Reaching dawn-in-build by assigning `cycle`/`survivalDay` via `__rsw` (`:6960`, `:5278`) rather than by clock |
| Wallet vs store | Build costs read the wallet (`inventory`, `:4406-4408`); `rsw.survival.v1` holds day/emptied/lastReport (`:4335-4352`) — separate keys, merge-written |
| Blind tap | A canvas/palette tap landing while the dawn intro covers it: HUD root is `pointer-events:none` (`survival_hud.js:36`), so taps pass through to placement (`game.js:4106`, `:4154`) |

## 1. Interaction audit — dawn block × `buildMode` (HEAD `726782d`)

Frame order context: `loot.update` + `syncHaulToInventory()` +
`objectives.update` run **before** the clock block every frame, build or
not (`:6455-6457`); the dawn block runs next (`:6463-6492`); only then
does the `buildMode` branch split (`:6494-6521`). `base.update(dt)` runs
in build at `:6976`.

| # | Dawn-block effect | × buildMode finding |
|---|---|---|
| 1 | Wrap + day++ (`:6465-6468`) | Unreachable by clock (proof above). If reached, `day01` recomputes small (`:6493`) so the `:6495` exit does **not** fire — player stays building into the new morning. Ghost/armed type persist (nothing in the block touches `base.getGhostType()`). |
| 2 | `saveSurvivalStore({day, emptied: []})` (`:6469`) | **Safe.** Merge-write preserves `lastReport`/`objIndex` (`:4335-4352`). Same-frame order is correct: `syncHaulToInventory()` earlier (`:6456`) may write today's emptied (`:4399`); dawn overwrites with `[]` last. Palette costs unaffected — costs read the wallet, not `emptied` (`:4406-4408`); charge is revalidated at arm (`:5091`) and at placement (`:4415`), refreshed after every spend (`:4431`). |
| 3 | Loot refill `loot.load({inventory: loot.inventory(), empty: []})` (`:6471`) + `lastHaulSeen = null` (`:6472`) | **Safe by ordering.** A search completing this frame transfers to the wallet first (`:6455`→`:6456`→`:4383`, palette refreshed via `grantResources` `:4356`), so the preserved inventory includes it. `load()` resets the search channel (`scavenge.js:395-398`) — an in-progress search (below, #8) loses progress but no yield; nodes repaint (`scavenge.js:391-394`) behind the palette, intended dawn refill. `lastHaulSeen=null` correctly re-baselines (`:4375-4376` guard) so no phantom re-grant next frame. |
| 4 | Raid flags reset + banner hide (`:6473-6477`; banner `:4774-4777`) | **The one real loss (latent).** Resolve/telegraph/swarm live only in the night-systems `else` (`:6498-6503`, `:6520`); a dawn-in-build resets `raidAutoResolved=false` and the warn flags without ever running them for the skipped night — no damage, no steal (`:4917`), no report. Cadence then keys off the new day (`isRaidNight` `:4742-4745`). Banner itself is `z-index:30;pointer-events:none` (`:4759-4763`), hiding mid-build is fine. |
| 5 | `hud.setDay(survivalDay)` (`:6478`) | Benign DOM write; `updateSurvivalHud` re-asserts every ~200 ms (`:5578`). |
| 6 | `syncVehButtons()` (`:6479`) | **Benign mid-build.** Only styles `[data-v]` pause-panel buttons — opacity/title/`aria-disabled` (`:3939-3946`); does not touch palette/`buildBtn`; `setVeh` revalidates via `survivalVehRefuse` (`:3949`). Order is correct: day commit (`:6468`) precedes sync, and `survivalVehBlock` reads `raidDayNow()` (`:4738-4741`, `:3919`). Same benign class as objective-complete sync (`:6941`). |
| 7 | Dawn report intro + consume (`:6483-6490`) | **Latent UX defect.** `hud.intro({…, seconds: 6})` (`:6485`) then same-frame `lastRaidReport=null` + `saveSurvivalStore({lastReport:null})` (`:6488-6489`) — consumed whether read or not (intro fades at 6 s, `survival_hud.js:441-447`). Z-order: palette `z-index:7` (`:5027-5031`) vs HUD root `z-index:7` (`survival_hud.js:35`), HUD appended later (`survival_hud.js:321`) ⇒ intro paints **over** the palette; but HUD root is `pointer-events:none` (`survival_hud.js:36`) and the intro layer doesn't re-enable it (`:133-138`), so canvas placement taps (`:4115`, `:4154`) and palette buttons still fire under the intro panel — blind placement while reading repair costs. Centered panel (`max-width:430px`, `survival_hud.js:139-145`) covers most of a 390 px phone width. |
| 8 | Search channel while building (not dawn-block, but dawn-adjacent) | `loot.update(dt, player, input.use)` is ungated (`:6455`); `input.use` is zeroed on enter (`:5181`) but re-pressable — E key (`:3991`, `:3994-3995`, no `buildMode` guard) and the touch Use button, which sits **outside** `#pad` (`index.html:145` vs pad `:140-143`) so `body.build-mode #pad{display:none}` (`:5019`) doesn't hide it. Mid-build search completion is coherent (wallet grant + `refreshPalette`, `:4383`/`:4356`); at a dawn frame the channel reset (#3) silently discards progress. Intent undecided — decide in M. |
| 9 | `hud.toast('Dawn — day N.', 4)` (`:6491`) | Cosmetic overlap only: toast is centered at 30% (`survival_hud.js:126-132`), pointer-transparent like the intro. |
| 10 | Frozen night progress (branch structure) | While building, `setProgress` never runs (`:6497` is else-only), so sun/phase/entry-gate read the entry-time value: HUD clock comes from `cycle` (`:5577-5579`) but phase from frozen progress (`:5580`) — they diverge for the whole build session, and dawn-in-build would leave phase stale into the new morning until manual exit + one frame. Entry gate (`:5174`) reading stale progress is currently harmless (entry <0.8 ⇒ stale <0.8; initial value 0.25, `daynight.js:71`). |
| 11 | Asymmetry: dawn is the only day-boundary transition without a build exit | Pause/quit/finish all force-exit via `clearTransientOverlays` (`:6001`); dawn doesn't. Harmless while unreachable; this asymmetry is exactly what S/M must formalize if reachability ever changes. |

## 2. Top 5 risks

1. **Silent night-skip (latent, high if reached).** Raid resolve, telegraphs,
   swarm and camp-light ramp are else-only (`:6498-6521`); dawn-in-build
   resets the flags (`:6473-6476`) and the skipped night leaves no damage,
   steal, or report trace. Free night = free defense. Today: unreachable.
2. **Report consumed unseen + blind taps (latent, medium).** Intro over
   palette for 6 s (`:6485`), consumed same frame (`:6488-6489`), taps pass
   through (`survival_hud.js:36`) to placement (`:4154`) — player can spend
   wallet under the damage report they haven't read.
3. **Frozen-progress desync (live in mild form).** Every build session
   already runs with stale `night.getProgress()`/phase (`:6497` skipped,
   `:5580` vs `:5577`); dawn-in-build extends it across the day boundary
   (dusk visuals into morning, snap on exit). Cosmetic today; corrupts the
   `:5174` entry gate's input if build entry ever moves.
4. **Search alive in build, progress silently dropped at dawn (live,
   low–medium).** Ungated `loot.update` (`:6455`) + unguarded E/Use
   (`:3995`, `index.html:145`); gains are coherent, but a dawn-frame
   channel reset (`scavenge.js:395-396`) discards a 1.2 s search near
   completion with no feedback. Decide intent (bless or gate).
5. **Dependency: dawn commit-before-save (`:6467` before unchecked
   `:6469`) is unchanged by batch2a** and interacts with any deferral:
   if `SWARM3_dawnorder` S0 (deferred dawn) lands first, build deferral
   must reuse its mechanism, not stack a second one. Palette staleness
   itself is **not** a risk — dawn doesn't change the wallet, and charges
   revalidate at `:4415`/`:5091`; only `aria-disabled` paint (`:5140`)
   can lag, fixed by the S `refreshPalette()`.

## 3. Slices

**S — defer dawn UI, unfreeze progress (recommended, ~20 lines, no schema).**
(a) In the dawn block, if `buildMode`: skip intro/toast/consume — leave
`lastReport` in store+memory; flush once in `exitBuildMode()` (`:5188-5197`,
after palette hide: `hud.intro(...,6)` + toast, then consume). (b) Hoist
`survival.night.setProgress(day01)` above the build split so sun/phase/
entry-gate stay truthful in build (telegraph/raid/swarm stay gated).
(c) One `refreshPalette()` in the dawn block (parity with
`grantResources` `:4356`; insurance, not a fix). Keeps building
uninterrupted; kills risks 2–3; risk 1 stays latent-by-unreachability.

*Boss alternative B (1 line, not recommended):* `if (buildMode)
exitBuildMode()` in the dawn block — symmetry with `:6001`, but dawn
becomes a hard build interruption for zero current benefit.

**M — whole-dawn deferral + intent decisions (after `dawnorder` S0).**
Pending-dawn flag reusing S0's deferred-dawn rewind/retry: while building,
pin `cycle` at `lenBefore-ε` and commit on the first non-build frame.
Bundle the decisions S exposes: search-in-build blessed or gated at
`:6455`; `input.use` zeroed per-frame in build or left. Needed only if
S0 lands (mechanism reuse) or reachability changes.

**L — dawn-in-build as a designed state (product decision, defer).**
E.g. removing the `:6495` exit so night building exists: then raid
resolve must run in build (doable — `applyBaseDamage` already
`refreshPalette()`s `:4827` and re-selects `:4823-4826`), plus
telegraph/swarm-in-build policy, `setProgress` ownership, and a probe
suite. Not a bugfix; do not fold into S/M.

## 4. Proof bar (boss/browser turn — no harness in repo; `__rsw` hooks only)

Scenario "dawn-in-build" (probe jump, the only current entry):

1. Survival at base site → `__rsw.toggleBuild()` (`:5262`); assert
   `__rsw.buildMode() === true` (`:5261`), palette visible.
2. Seed a report: `__rsw.setSurvivalDay(4)` (`:5278`) → `__rsw.runRaidNow()`
   (`:5271`) persists `lastReport` (`:4927`); assert
   `__rsw.survivalStore().lastReport` non-null (`:5276`) and record a
   piece's hp + wallet `invLine` text.
3. Arm the wrap: `__rsw.survival.cycle = __rsw.dayLengthFor(4) - 0.3`
   (`:6960`, `:5283`; day-4 length 210 s, `:103`) → one frame batch fires dawn.
4. **Pre-fix RED:** `buildMode()` still true AND intro has `sh-on`
   (`survival_hud.js:440`) over palette; store `lastReport === null` same
   frame; piece hp unchanged (night skipped); `night.getProgress()` stale
   (<0.8) while HUD clock reads new-day dawn.
5. **Post-fix GREEN (S):** still building, palette visible, intro **not**
   shown, `lastReport` intact, `night.getProgress()` ≈ new `day01`,
   store `emptied: []` + nodes repainted, `invLine` == wallet; then
   `toggleBuild()` exit → intro appears once (6 s), consumed after;
   next dawn does not re-show. Screenshot at 390×844 for intro legibility
   over the bottom-left palette.

Skipped / not checked: no browser run this pass (cloud/light constraint);
`base.js` ghost internals beyond the named hooks; `objectives.update`
side effects in build beyond the `:6941` veh-sync class; the
`dawnorder` S0 save-failure path (owned there — if S0 lands first, re-run
step 4 to confirm the deferred dawn doesn't re-enter build mid-retry);
phone Safari performance of the added per-dawn `refreshPalette()` (one
DOM pass per dawn, not per frame — negligible, but unmeasured).

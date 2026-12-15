# SWARM3 skyhoist — setProgress hoist implementation spec (lane S, 2026-12-14, HEAD `726782d`)

Scope: junction `rogersville-world` only; game HEAD `726782d` verified this pass
(`git rev-parse --short` = `726782d`; grep/read of `web/game.js`,
`web/daynight.js`, `web/survival_hud.js`). Cloud/light: no browser, **no code
edits** — every snippet below is a diff-ready spec, NOT applied. This is the
implementation slice for `SWARM3_20261214_dawnbuild.md` §3-S(b) plus its
telegraph extension: hoist `night.setProgress` + `raidTelegraphTick` above the
build split so sky/telegraph track the clock during build, defer dawn
intro/toast to build-exit, one `refreshPalette()` at dawn. Dawn save-ordering
(S0) stays owned by `SWARM3_20261214_dawnorder.md` (§5 notes the interaction);
dawn-in-build reachability proof stays owned by `dawnbuild.md` (summarized §1).

## Verdict

**GO — one slice, ~25 lines, no schema, no new probe surface.** Batch2a already
ungated the clock (`game.js:6463`, comment `:6458` "Day clock always runs …
night systems freeze while building"); the freeze that remains is exactly two
lines (`:6497-6498`, else-only). Moving them above the split (:6494) is a
zero-net-line move; the only new logic is a captured `pendingDawn` flushed on
the first non-build play frame, plus one `refreshPalette()` per dawn. Raid
resolve, swarm, camp light and `night.update` deliberately stay else-only
(§2.4). Landing order vs dawnorder S0 is specified in §4 — either order works
if the placement notes there are followed.

## Glossary (6)

| Term | Meaning |
|---|---|
| Build split | The `if (buildMode) {…} else {…}` at `game.js:6494-6521` dividing build-frozen systems from live ones |
| Hoist | Moving `setProgress` (:6497) + `raidTelegraphTick` (:6498) from the `else` branch to immediately after `day01` (:6493), above the split |
| Else-only systems | Resolve (:6499-6502), `night.update` (:6503), camp light (:6504-6519), swarm (:6520) — unchanged by this slice |
| Pending dawn | A dawn that fired while `buildMode`: commit applies immediately, but intro/toast/consume are captured into `pendingDawn` and flushed at build-exit |
| Dawn commit | The ungated wrap block `:6465-6492` (day++, refill, flag reset, HUD day/veh sync, report intro/consume, toast) |
| Probe jump | Reaching a state by assigning `__rsw.survival.cycle` (`:6960`) / `setSurvivalDay` (`:5278`) instead of by clock |

## 1. Current split audit (HEAD `726782d`, `web/game.js` unless noted)

Frame order in the survival block (`:6454`): `loot.update` +
`syncHaulToInventory()` + `objectives.update` (`:6455-6457`, build-agnostic) →
clock block (`:6459-6522`): cycle advance → dawn commit → `day01` → build split.

| # | Element | Lines | State at `726782d` |
|---|---|---|---|
| 1 | Cycle advance | `:6462-6463` | **Ungated** (batch2a): `cycleDt` = wall `clockDt` capped 0.5 s/frame (`:6967`). Comment `:6458` states the intent. |
| 2 | Dawn commit | `:6465-6492` | **Ungated**: wrap+day++ (`:6466-6468`), unchecked save (`:6469`, S0's subject), loot refill (`:6471`), raid flags/banner reset (`:6473-6477`), `hud.setDay` (`:6478`), `syncVehButtons` (`:6479`), report intro+consume (`:6483-6490`), dawn toast (`:6491`). No `refreshPalette()` anywhere in the block. |
| 3 | `day01` | `:6493` | Computed **after** the dawn block, against the *new* day's length (`raidDayNow()`, `:4738-4741`; lengths 240/210/120 s, `:101-105`). On a dawn frame `day01` ≈ 0–0.004. |
| 4 | Build branch | `:6494-6495` | `if (day01 >= SWARM_NIGHT_AT) exitBuildMode();` — `SWARM_NIGHT_AT = 0.8` (`:106`). |
| 5 | `setProgress` | `:6497` | **Else-only.** Sole per-frame writer of sun/hemi/fog/sky/exposure (`daynight.js:93-125` `write()`; throttle `<1e-6`, `daynight.js:130`; caller rounds to 0.001). In build, all five stay at entry-time values. |
| 6 | `raidTelegraphTick` | `:6498` → def `:4935-4962` | **Else-only.** Golden ≥0.5 (`:4937`), Dusk ≥0.75 (`:4945`), latched by `raidGoldenWarned`/`raidDuskWarned`; self-guards on raid night + `!raidAutoResolved` (`:4936`). Fires `raidSay` (banner z-30 pointer-none `:4760-4763` + global toast, `:4766-4773`) and sets `raidObjectiveHold`, re-asserted by `updateSurvivalHud` every 200 ms whenever it runs (`:5587`). |
| 7 | Raid resolve | `:6499-6502` | **Else-only, must stay** (§2.4): latch then `resolveRaidNight('nightfall')`. |
| 8 | `night.update` | `:6503` → `daynight.js:138-148` | **Else-only.** Sun-follow only (`sun.position = player + offset`); the offset itself is written by `setProgress`. |
| 9 | Camp light | `:6504-6519` | **Else-only.** Ramp from `day01` (`:6513`), nearest-campfire search. |
| 10 | Swarm | `:6520` → `update:6830-6835` | **Else-only.** Self-clears below 0.8 (`:6831`). |
| 11 | Frozen consumers in build | `:5580`, `:5174` | HUD phase reads `night.getPhase()` (`:5580`) while HUD clock reads live `cycle` (`:5577`) — they diverge all build session. Entry gate reads `night.getProgress() >= 0.8` (`:5174-5176`); today harmless (entry <0.8 ⇒ stale <0.8), hoist makes it truthful on the exit frame too. |
| 12 | `exitBuildMode` | `:5188-5197` | Sets `buildMode=false` (`:5190`), unclasses body, `base.exit()`, archive, rebuild colliders, hides palette (`:5196`). Callers: toggle (`:5198`), nightfall exit (`:6495`), `clearTransientOverlays` on pause/quit/finish (`:6001`; via `:6005`/`:6038`/`:6059`). |
| 13 | `refreshPalette` | def `:5116-5144` | Writes `invLine` (`:5118`, before the `!base` return `:5119`, so safe pre-init), site/gate/repair labels, per-button `aria-disabled`/`aria-pressed` (`:5139-5143`). Dawn never calls it today. |

Reachability (from `dawnbuild.md`, not re-proved): dawn-in-build is
clock-unreachable — the `:6495` exit fires ≥24 s (≈48 frames at the 0.5 s cap)
before wrap. So §2's deferral is probe/future-proofing, while the hoist itself
fixes the *live* mild desync (#11) on every build session today.

## 2. Hoist spec (diff-ready, NOT applied)

Four hunks, all in `web/game.js`. Net: hoist ±0 lines, deferral/helper ≈ +20.

### 2.1 Hunk A — pending state (after `:4728`)

```js
let lastRaidReport = null;
let pendingDawn = null; // {day, lines, hadReport}: dawn fired in buildMode; flushed at build-exit (§2.3)
```

### 2.2 Hunk B — dawn block: defer UI in build, one `refreshPalette()` (`:6480-6491` replaced)

Keep the wrap/commit lines `:6466-6479` byte-identical. Replace the report
presentation (`:6483-6491`) with:

```js
        // E3a §1.1: store is authoritative (survives reload); shown once here
        // at cycle dawn, then consumed from store+memory so a later restart
        // dawn cannot show it twice. In buildMode: capture, don't show —
        // flushPendingDawnUi() shows it at build-exit (palette would be
        // under the intro and taps land blind, dawnbuild #7).
        const dawnReport = loadSurvivalStore().lastReport || sanitizeSurvivalReport(lastRaidReport);
        if (buildMode) {
          pendingDawn = { day: survivalDay, lines: (dawnReport && dawnReport.lines) || null, hadReport: !!dawnReport };
        } else {
          if (dawnReport && dawnReport.lines && dawnReport.lines.length) {
            survival.hud.intro({ title: 'DAY ' + survivalDay + ' · DAWN REPORT', lines: dawnReport.lines, seconds: 6 });
          }
          if (dawnReport) {
            lastRaidReport = null;
            saveSurvivalStore({ lastReport: null });
          }
          survival.hud.toast('Dawn — day ' + survivalDay + '.', 4);
        }
        refreshPalette(); // one per dawn: invLine/aria-disabled parity (insurance; charges revalidate at :4415/:5091)
```

Semantics preserved outside build (identical intro/consume/toast, same order).
In build: report stays in store+memory (merge-write at `:6469` already
preserves `lastReport`), captured lines ride `pendingDawn`. `hadReport` keeps
today's consume rule (consume iff a report object existed, even with empty
lines, `:6487-6490`) separable from the intro rule (lines non-empty).

### 2.3 Hunk C — helper + flush point

Define beside `exitBuildMode` (function declaration, hoisted; e.g. right
after `:5198`):

```js
function flushPendingDawnUi() {
  if (!pendingDawn || !survival || !state.survival) return;
  const p = pendingDawn;
  pendingDawn = null; // clear first: a throw below can never double-flush
  if (p.lines && p.lines.length) {
    survival.hud.intro({ title: 'DAY ' + p.day + ' · DAWN REPORT', lines: p.lines, seconds: 6 });
  }
  if (p.hadReport) {
    lastRaidReport = null;
    saveSurvivalStore({ lastReport: null });
  }
  survival.hud.toast('Dawn — day ' + p.day + '.', 4);
}
```

Call it **once**, at the end of the clock block, gated on having left build
(see Hunk D tail). This placement — not inside `exitBuildMode` — is load-bearing:

- Manual toggle exit: palette already hidden (`:5196` ran between frames);
  flush fires on the next play frame (≤1 frame later, invisible against a 6 s intro).
- Nightfall exit (`:6495`): branch sets `buildMode=false` *before* the flush
  check in the same frame → flushes same frame, after palette hide.
- Pause/quit/finish exits (`clearTransientOverlays :6001`): `update()`
  early-returns while not `play` (`:6185`), so the flush waits for the first
  resumed play frame — never consumed unseen behind the pause panel. On
  quit-to-title it simply never fires; Hunk E clears it and the stored report
  is shown by start's existing `reportDue` path (`:5949-5976`).

### 2.4 Hunk D — the hoist itself (`:6493-6503` restructured)

```js
      const day01 = Math.max(0, Math.min(1, survival.cycle / dayLengthFor(raidDayNow())));
      // Sky + telegraphs track the clock in build too (sun/phase/entry-gate stay
      // truthful); resolve/swarm/camp/night.update stay gated below.
      survival.night.setProgress(Math.round(day01 * 1000) / 1000);
      raidTelegraphTick(day01);
      if (buildMode) {
        if (day01 >= SWARM_NIGHT_AT) exitBuildMode();
      } else {
        if (day01 >= SWARM_NIGHT_AT && isRaidNight() && !raidAutoResolved) {
          raidAutoResolved = true;
          resolveRaidNight('nightfall');
        }
        survival.night.update(dt, player.x, player.y);
        // …camp-light block :6504-6519 unchanged…
        if (survival.swarm) survival.swarm.update(dt, day01, cycleDt);
      }
      if (!buildMode) flushPendingDawnUi();
```

Ordering rules (why exactly here):

1. **After `day01` (`:6493`), never before the dawn block.** The dawn commit
   resets the warn latches (`:6474-6475`) earlier in the same frame; a hoist
   placed above `:6465` would fire a stale-day telegraph at `day01≈1.0` on the
   dawn frame and write night sky over the new morning. After `:6493`,
   `day01` is already the new day's small value: `setProgress` snaps to dawn,
   telegraph no-ops (<0.5). ✓
2. **Resolve stays else-only.** Frame crossing 0.8 in build: hoisted telegraph
   fires (Dusk latch if newly crossed), branch exits build, resolve runs
   *next* frame in the `else` with `raidAutoResolved` still false — a ≤1-frame
   delay, latch-before-resolve (`:6500`) still guarantees exactly-once. Running
   resolve in build would apply raid damage under an open palette/ghost; that
   is `dawnbuild.md` L-scope, not this slice.
3. **`night.update` stays gated.** Only the sun *offset/colour* tracks via
   `write()` (`daynight.js:104`); sun *position* anchors at the last non-build
   frame. Player velocity is zeroed on entry (`:5182`) and no locomotion path
   runs in build (all `buildMode` refs are tap/photo/base-update, `:4115-4149`,
   `:6976`), so the anchor is correct in normal play. Probe-teleporting the
   player mid-build exposes it — accepted, see risk 4.
4. **Camp/swarm stay gated.** Swarm self-clears <0.8 (`:6831`) and the `:6495`
   exit precedes activation; camp intensity freezing at entry value is the
   known residual (risk 5), unchanged from today.

### 2.5 Hunk E — stale-pending reset at run start (`:5952-5955` cluster)

```js
  raidAutoResolved = !!storedReport && storedReport.day === survivalDay;
  raidGoldenWarned = false;
  raidDuskWarned = false;
  raidObjectiveHold = '';
  pendingDawn = null; // quit-with-pending: stored report still shows via reportDue below
```

One line, inside the existing flag-reset cluster in `startSurvivalMode`.
Without it, quit-to-title with a pending dawn then re-entry would flush a
stale `DAY N` toast on the first build-exit of the new run.

## 3. Top risks

1. **Telegraph-over-palette is new visible behaviour in build (by design).**
   Golden/Dusk banners (z-30, `pointer-events:none`, `:4763`) and the global
   toast now appear over the palette mid-build, and `raidObjectiveHold`
   persists until dawn (`:5587`). Taps still land (pointer-transparent), text
   is a snapshot — a Dusk "repair now" line can be overtaken by in-build
   repairs. This is the intended payoff (warn while you can still act); flag
   for boss screenshot review in the proof (§5 P1), do not pre-emptively mute.
2. **One-frame resolve delay on the nightfall-exit frame** (§2.4 rule 2), and
   on a probe jump straight to ≥0.8 in build the Dusk banner fires the same
   frame as the forced exit. Exactly-once is preserved by the `:6500` latch;
   no double-resolve path is introduced (`runRaidNow` probe also latches, `:5271`).
3. **Dawn-in-build night-skip remains unfixed.** If dawn fires in build (probe
   only today), the dawn commit resets the raid latches (`:6473-6476`) and the
   skipped night still leaves no damage/steal/report — `dawnbuild.md` risk 1.
   This slice must not be described as fixing it; the clock proof (exit at
   0.8 precedes wrap) is what keeps it latent.
4. **Stale sun anchor in build** (§2.4 rule 3). Correct while the player is
   stationary; a probe that moves `player.x/y` mid-build will show shadows
   anchored at the exit position until build-exit. Upgrade path if ever hit:
   hoist `night.update` too (one line, same slot) — explicitly out of this slice.
5. **Frozen camp light in build** (unchanged): entry at `day01` 0.7–0.8 leaves
   `campLight.intensity` at its entry ramp value through dusk-in-build until
   exit. Cosmetic; noted so it isn't filed as a hoist regression.
6. **Double-dawn-in-one-build (probe only)** overwrites `pendingDawn` — latest
   wins. If a second dawn's store read still holds the first night's report
   (no raid between jumps), the flushed title day and lines can mismatch.
   Clock play cannot reach it (0.8 exit precedes any second wrap).
7. **S0 interaction** (§4): if `dawnorder` S0 lands first, Hunks B/D anchors
   move into its commit branch; if this slice lands first, S0 must carry
   `pendingDawn` capture + `refreshPalette()` into its success branch
   verbatim. A deferred (save-failed) dawn must capture nothing — under S0
   its cycle is rewound to `lenBefore-1`, `day01≈0.995`, so the hoist writes
   near-night sky and the build branch exits build immediately; the dawn then
   retries in the field ~1 s later. Acceptable (storage-failure path only),
   but the proof must not combine S0-stub + build without expecting that exit.
8. **Phone cost unmeasured:** `setProgress` now also runs in build (same
   per-frame lerp cost as field play today, throttled at `daynight.js:130`);
   `refreshPalette()` is once per dawn. Negligible on paper, unverified on
   device — §5 requires the 390×844 pass before calling this done.

## 4. Slice order

| Order | Slice | Relationship |
|---|---|---|
| **S (this spec)** | Hoist + pending-dawn deferral + dawn `refreshPalette()` (~25 lines, hunks A–E) | Lands independently of S0. Hunk D is separable: if boss wants the smallest first step, land D alone (fixes live sky/phase desync, zero behaviour change outside build), then B/C/E. |
| S0 (`dawnorder.md`, not yet landed at `726782d` — dawn save still unchecked `:6469`) | Compute→save→commit dawn | Either order. **S first:** S0 then moves the dawn block as one unit, carrying Hunk B's capture+refresh into the commit-success branch only; hoist (Hunk D) sits after `day01` regardless. **S0 first:** apply hunks A–E against S0's restructured block — `refreshPalette()` and `pendingDawn` capture go inside the success branch, never in the deferred-rewind branch (risk 7). Never land both dawn blocks; the second applier rebases onto the first's structure. |
| M (later, not this spec) | Whole-dawn deferral / search-in-build intent / `night.update`+camp in build / raid-resolve-in-build policy | `dawnbuild.md` M/L scope. This slice deliberately does not decide search-in-build (`:6455` ungated) or resolve-in-build. |

## 5. Proof bar (boss/browser turn — `__rsw` hooks only, no harness in repo)

Hooks: `__rsw.toggleBuild()` (`:5262`), `__rsw.buildMode()` (`:5261`),
`__rsw.survival` object incl. `.cycle` assignment + `.night.getProgress()/
getPhase()` (`:6960`; `daynight.js:162-163`), `__rsw.setSurvivalDay(n)`
(`:5278`), `__rsw.dayLengthFor` (`:5283`), `__rsw.runRaidNow()` (`:5271`),
`__rsw.survivalStore()` (`:5276`), `__rsw.lastRaidReport()` (`:5273`).
`raidDayNow()` prefers the probe mirror (`:4738-4740`), so every cycle jump
below computes against `dayLengthFor(raidDayNow())` at jump time.
Phase names are nearest-key (`daynight.js:83-91`): p<0.125 Dawn, <0.375 Noon,
<0.625 Golden, <0.875 Dusk, else Night.

**P1 — dusk-in-build sky progression (the headline proof).**
Survival, raid night (`setSurvivalDay(4)` → `runRaidNow()` persists a report,
`raidAutoResolved` latched by the probe — then reset expectation: use a fresh
non-raid-resolved day or accept latch state and assert telegraphs against
`isRaidNight()`; simplest: seed day 4, resolve via probe only to create the
report, then `setSurvivalDay(5)` cadence permitting, or assert on sky only
and fire telegraphs on the following raid night). Concretely:
1. Enter build at day01≈0.4 (`cycle = 0.4·len`); assert `buildMode()===true`,
   `getProgress()≈0.4`, phase Noon.
2. Jump `cycle = 0.6·len`, one frame: **still building**, palette visible,
   `getProgress()≈0.6`, phase Golden, sky visibly warmer (screenshot vs step 1);
   Golden telegraph fired exactly once (objective line = "Tonight: … Repair
   or run.", `:4940`).
3. Jump `cycle = 0.78·len`: still building (0.78<0.8), phase Dusk, Dusk
   telegraph fired exactly once (banner/objective updated), **no raid damage
   yet** (piece hp unchanged — resolve still gated), swarm still inactive.
4. Jump `cycle = 0.85·len`: build force-exits (`buildMode()===false`); next
   frame raid resolves exactly once (report written to store, hp/steal
   applied); phase still Dusk until 0.875.
**Pre-fix RED on steps 2–3:** progress/phase frozen at 0.4/Noon while HUD
clock reads the jumped time.

**P2 — dawn-in-build deferral.** From build at 0.7 with a stored report:
jump `cycle = len-0.3` → dawn commits (both day vars +1 —
`__rsw.survivalDay` and store `day`; `emptied:[]`), **no intro, no dawn
toast that frame**, `survivalStore().lastReport` intact, `getProgress()≈0`
phase Dawn, `invLine` == wallet (the dawn `refreshPalette()`), still building.
Then `toggleBuild()` exit → intro appears once with the captured `DAY N`
title, toast once, store `lastReport===null` after; re-enter+re-exit build
does **not** re-show.

**P3 — regressions.** (a) Non-build dawn byte-identical to today: intro same
frame, toast, consume, overshoot carried. (b) Non-build telegraph/resolve
unchanged (golden→dusk→resolve at 0.8, each once). (c) Quit-to-title with a
pending dawn (P2 setup, quit instead of exit), re-enter survival: no stale
toast on first build-exit; stored report shows once via start `reportDue`.
(d) Pause with pending dawn: exit build via pause, resume — intro/toast fire
on first resumed play frame, not behind the pause panel.

**P4 — phone pass (390×844 Safari):** P1 screenshots at 0.4/0.6/0.78 legible
(sky progression obvious, banner over palette readable, palette buttons
unobscured — banner is pointer-transparent), zero console errors, no frame
hitch attributable to per-frame `setProgress` in build. Desktop/headless
evidence is supporting only, per repo rules.

Skipped / not checked: no browser run and no code applied (cloud/light brief);
`base.js` ghost internals; search-in-build intent (`:6455`, M-scope);
camp-light-in-build ramp (risk 5, unchanged); S0 storage-failure × build
combination beyond risk 7's prediction (needs S0 landed to test).

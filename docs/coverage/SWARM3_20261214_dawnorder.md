# SWARM3 dawnorder — dawn day-advance save-order fix spec (2026-12-14, HEAD `93fc92e`)

Scope: junction `rogersville-world` only; game HEAD `93fc92e` verified this pass
(`git rev-parse --short` + grep: `survivalDay` 34 hits, dawn block
`web/game.js:6436-6463`). Cloud/light: no browser, **no code edits** — the
snippet in §3 is NOT applied. Scope is this fix only: the untimed cycle-dawn
day advance, save-checked, **without** needs fields. The future needs
transaction is `SWARM3_20261214_needspersist.md` D6 (its steps 6–8 already
assume this ordering); dawnidempotence acceptance is
`SWARM3_20261214_dawntest.md`, whose needs assertions stay RED until S3.

## Verdict

**Land as a standalone S0 slice before needspersist S1 and before queued
batch2a.** Today's live dawn is commit-before-save with the save result
discarded (`survivalDay += 1` `:6438`, unchecked `saveSurvivalStore` `:6440`,
loot refill `:6442`): on a quota/private-mode throw at the dawn instant,
memory, HUD, vehicle unlocks, and node refill all advance to Day N+1 while
the store stays on Day N — reload replays the dawn (nodes re-searchable,
day scum-able), and only an incidental later search save (`:4382` writes
`day: raidDayNow()`) heals it. The fix inverts six lines to the house law
**compute → save → commit** with no schema change: no in-memory day rollback
is needed if the day is never committed before the save; the only rollback
is rewinding `survival.cycle` to `lenBefore - 1` so the dawn re-fires ~1 s
later as a *deferred* dawn. Cost: one moved save, one branch, one warn flag.
If needspersist S3 jumps the queue instead, S0 is subsumed by D6 — do not
land both.

## Glossary (6)

| Term | Meaning |
|---|---|
| Commit | Applying the new day in memory (`survivalDay`, `__rsw.survivalDay`, loot refill, dawn flags, HUD) — legal only after the dawn save returns `true` |
| Deferred dawn | A dawn whose save failed: nothing committed, cycle rewound, dawn re-attempted ~1 s later until a save lands |
| Rollback (cycle) | `survival.cycle = lenBefore - 1` on failure — undoes the `:6437` wrap and paces the retry; there is no day-variable rollback under compute→save→commit |
| Failure streak | Consecutive failed dawn attempts; the warn flag toasts once per streak and resets on first success |
| Heal-by-search | Today's accidental recovery: a post-dawn search save (`:4382`, `day: raidDayNow()`) incidentally persists the advanced day before any reload |
| Probe mirror | `window.__rsw.survivalDay`, read first by `raidDayNow()` (`:4721`) — must commit/rollback together with the module `survivalDay` or the day source desyncs |

## 1. Dawn-path audit (HEAD `93fc92e`, file:line)

| Path | Evidence | Posture today |
|---|---|---|
| Cycle gate | `:6429-6434` — `if (!buildMode)` `:6430` wraps cycle advance on wall `clockDt` (`:6433-6434`, capped 0.5 s/frame `:6916`); `lenBefore = dayLengthFor(raidDayNow())` `:6435` (bands `:100-105`) | Build freezes the cycle, so dawn (and any retry) waits for build exit. batch2a changes this — see §4 |
| Dawn wrap | `:6436-6437` `cycle >= lenBefore` → `cycle -= lenBefore` | Wrap happens **before** the save: a naive check-and-return loses the dawn for a full day. Rewind is mandatory, not optional |
| Day commit (bug) | `:6438-6444` — `survivalDay += 1`, probe mirror sync `:6439`, unchecked save `{day, emptied: []}` `:6440`, loot refill keeping haul `:6442`, `lastHaulSeen = null` `:6443`, raid flags cleared `:6444-6448` | **Commit-before-save, return discarded.** Saver already returns `false` + `noteSaveOutcome(false)` on throw (`:4334`) — the dawn block just never looks |
| Dawn presentation | `:6449-6462` — `hud.setDay` `:6449`, `syncVehButtons()` `:6450` (vehicle unlocks key off committed day), report read `:6454`, intro `:6456`, report consume save `{lastReport: null}` `:6460` (unchecked), dawn toast `:6462` | Second SURV_KEY write per dawn when a report is due; consume failure leaves the report stored → re-shown on reload (duplicate, not loss) |
| Saver | `:4318-4335` — fresh load `:4319`, explicit `next` `:4320`, `setItem` `:4332`, fail → `return false` `:4334`; merge-write preserves `lastReport` across the day write (`:4315-4317`) | Single-write patch is already atomic for `{day, emptied}`; success path never calls `noteSaveOutcome(true)`, so `lastSaveOk` stays stale-false after a healed streak until an unrelated wallet save (`:4412`) |
| Probe mirror | Seed `:5247`; `raidDayNow()` prefers `__rsw.survivalDay` `:4720-4723`; `setSurvivalDay` syncs both `:5250-5254` | Rolling back only the module var leaves `raidDayNow()`/`dayLengthFor` on N+1 — the classic half-rollback trap |
| Reload/restart | `startSurvivalMode` adopts stored day `:5895-5903`, same-day `emptied` re-apply `:5905-5906`, stored-behind unchecked save `:5908`, `cycle = 0` at start `:5872` | A failed dawn + reload replays Day N from store (clean), but any nodes searched in phantom Day N+1 become re-searchable — the scum vector |
| Adjacent day writes (**out of scope**) | Stored-behind start save `:5908`; timer `finishSurvival` day++ `:6074-6076` (unreachable in untimed survival, `:6062-6065`); search save `:4382` | Same unchecked shape at `:5908`/`:6076` — known, deliberately not this slice. Search save is the heal path, not a bug |
| Warn surfaces | Save chip `noteSaveOutcome` `:4233-4239` (palette-only element, invisible in the field — failures doc row 15); `survival.hud.toast` (`web/survival_hud.js:405-423`, top-30% overlay `:126-132`); raid banner `:4739-4755` (raid-dedicated); `hudSpeed`/`hudVeh` clobbered per frame by `updateHud` (failures doc risk 1) | Only `survival.hud.toast` is both survival-visible and dawn-appropriate. Chip alone violates the repo rule (every failure to the HUD) |

## 2. Fix spec

Order is load-bearing — **compute → one save → commit** (the inverse of
`:6438-6442`). No rollback of any day variable exists because nothing is
committed before the save; the branch structure is:

1. **Compute:** `newDay = survivalDay + 1` (module var, preserving today's
   day source exactly — do not switch to `raidDayNow()` in this slice; the
   `__rsw` direct-assignment desync hazard, dawntest F4, is unchanged).
   Do **not** subtract the cycle yet.
2. **Save:** the existing single write `saveSurvivalStore({day: newDay,
   emptied: []})`, its return now checked. Merge-write keeps `lastReport`
   (`:4315-4317`), so the report read at `:6454` still works after commit.
3. **On `false` — defer:** commit nothing (no day vars, no probe mirror, no
   loot refill, no flag clears, no `setDay`, no vehicle sync, no report
   read/intro/consume). Rewind `survival.cycle = lenBefore - 1`: retry
   fires after ~1 s of wall clock at any frame rate (`clockDt` is
   wall-elapsed capped at 0.5 s, `:6916`), never per-frame. Warn once per
   failure streak via `survival.hud.toast('Dawn not saved — storage
   unavailable', 4)` — the exact string needspersist D6 coined, on the
   same channel as the dawn toast `:6462`. The saver's internal
   `noteSaveOutcome(false)` (`:4334`) still fires for the palette chip.
   No sound (a dawn-ambient error sting is new UX, not this fix). No
   retry cap: storage either returns or the dawn stays deferred; death
   re-enter and quit/reload both reset `cycle = 0` (`:5872`) and replay
   the stored day cleanly, so deferral is self-healing.
4. **On `true` — commit:** clear the warn flag; `noteSaveOutcome(true)`
   (dawn-local only — the saver never notes success, and the proof bar
   needs `lastSaveOk` to go false→true across the streak); then the
   existing `:6442-6462` sequence verbatim, with `survival.cycle -=
   lenBefore` preserving today's ≤0.5 s overshoot into the new day.
5. **Report consume (`:6460`) stays best-effort** inside the commit branch:
   if it throws, the saver notes false and the report stays stored —
   re-shown once at the next dawn/start (`:5921-5947` `reportDue`). No
   toast (the intro just showed it), no warn-flag involvement (setting it
   would suppress the *next* dawn's genuine failure warn), no retry loop.
   The merge-write fresh load (`:4319`) guarantees the consume patch can
   never clobber the just-committed day.
6. **Rejected alternative — commit-anyway with dirty flag:** advancing
   memory on failed save and healing via the next search save is today's
   accidental behavior; formalizing it splits memory/store truth and
   forces needspersist S3 to reconcile which day `needsDay` guards.
   Deferral keeps one truth (the store) at the cost of a frozen day under
   permanently broken storage — accepted, see risk 3.

### Diff snippet (NOT applied — anchors at `93fc92e`)

```js
// near :4706 raid flags
let dawnSaveWarned = false;

// replaces :6436-6440 head; :6442-6462 move verbatim into the success branch
if (survival.cycle >= lenBefore) {
  const newDay = survivalDay + 1;
  if (saveSurvivalStore({ day: newDay, emptied: [] })) { // E2 T2, now checked
    dawnSaveWarned = false;
    noteSaveOutcome(true); // saver never notes success; clears the false streak
    survival.cycle -= lenBefore;
    survivalDay = newDay;
    if (window.__rsw) window.__rsw.survivalDay = survivalDay;
    // …existing :6442-6462 verbatim (loot refill, flags, setDay, report, toast)…
  } else {
    survival.cycle = lenBefore - 1; // deferred dawn: retry ~1s, nothing committed
    if (!dawnSaveWarned) {
      dawnSaveWarned = true;
      survival.hud.toast('Dawn not saved — storage unavailable', 4);
    }
  }
}
```

## 3. Failure matrix

Stub = `Storage.prototype.setItem` filtered to `SURV_KEY`, restored after.
"Commit" asserts module `survivalDay`, `__rsw.survivalDay`, raw parsed store,
`hud` day, and `loot.serialize().empty` together.

| ID | Setup | Act | Assert (fixed behavior) | Today |
|---|---|---|---|---|
| O1 | Mid-Day N, `emptied=[1,6]` | Stub throws on dawn write; cross dawn | No commit anywhere: day N (both vars + HUD), loot still emptied `[1,6]`, raw store unchanged, `lastSaveOk()` false, warn toast once, zero console errors | FAIL — day/loot/HUD commit regardless (`:6438-6449`) |
| O2 | O1 continued, stub still on | Wait 5 s (~5 retries) | ≥1 s between attempts (≤6 dawn writes), exactly one toast per streak, `day01` pinned ≈0.995, no per-frame storm | FAIL — n/a (no deferral exists) |
| O3 | O1, then un-stub (no search, no reload) | Wait for retry | Exactly one commit: day N+1 in store+memory+mirror, loot refilled once, flags cleared, dawn toast/intro once, `lastSaveOk()` true, warn flag reset | FAIL — day already phantom-committed; heal-by-search may mask it |
| O4 | Stub throws only on 1st SURV_KEY write of dawn; due `lastReport` seeded | Cross dawn | Attempt 1 defers (report untouched in store); retry lands day write; report intro shows once; consume write clears it; reload → report gone, day N+1 intact | FAIL — commit-before-save; consume ordering unexercised |
| O5 | Stub throws only on consume write (`:6460`) | Cross dawn with due report | Day commit stands (N+1 everywhere); intro shows once; no warn toast for the consume failure; reload → report re-shows once (accepted duplicate), day never regresses | FAIL shape differs — day uncommitted in store until heal-by-search |
| O6 | O1 state (deferred) | Reload page while stubbed; un-stub; enter survival | Store never left Day N: start adopts N, `emptied` locks intact, cycle replays; dawn fires once at the *replayed* cycle end into N+1 — not zero, not two | FAIL — reload replays phantom dawn; nodes searched in phantom N+1 re-searchable |
| O7 | O1 state | Search a node while deferred (stub still on) | Search save (`:4382`) also fails silently as today; no day change either side (memory day is still N, so even a healed search writes N — no phantom heal, no corruption) | Today this same search *heals* the phantom day — proof tests must not search between fail and assert |
| O8 | O1 state | Die (`finishSurvivalDeath` same-day) → re-enter | Start resets `cycle = 0` (`:5872`); stored Day N adopted; dawn due again at cycle end; no double-advance, no stuck deferral state (`dawnSaveWarned` harmlessly stays true until first success) | FAIL — phantom day survives into death re-enter via `raidDayNow()` |
| O9 | O1 state | Pause → quit to title → re-enter | Quit saves nothing (today's semantics, unchanged here); re-enter adopts stored Day N, cycle replays; warn flag irrelevant across restart | Same replay, but today with possible heal-by-search day skew |
| O10 | Normal dawn, storage healthy | Cross dawn | Success path byte-identical to today: one day write (+ consume write iff report due), loot refill keeping haul, intro/toast/flags unchanged, overshoot carried into new cycle | PASS today — regression guard |
| O11 | Two tabs same store (dawntest E-shape, day-only) | Tab A dawns to N+1; Tab B (stale Day N, deferred or crossing later) saves | B's retry patch `{day: N+1, emptied: []}` is day-idempotent (same value, no regression); B's stale `emptied: []` can still clobber A's new-day locks — same-field LWW, accepted (multitab/storbanner scope), day never regresses | FAIL — `:4322` blind day overwrite from stale snapshots |

## 4. Interaction with queued batch2a (clock-runs-in-build)

batch2a (queued per brief; cf. nightbuild Option B/L1
`SWARM3_20261214_nightbuild.md:219-223` and its gate-restructure note
`:111-115` — cycle advance computed outside the `!buildMode` gate,
per-consumer gating; freeze doc R2 keeps cycle+checks atomic in one
block/frame, `SWARM3_20261214_freeze.md:194-200`) changes *when* the dawn
block runs, not its transaction shape. Interface requirements:

1. **The compute→save→commit unit moves as one block.** batch2a must not
   split cycle advance from the dawn check across the build gate: if
   cycle advancing in build while the dawn check stays gated, `cycle`
   accumulates unboundedly and on build exit the one-subtract-per-frame
   wrap (`:6437`) bursts multiple dawns on consecutive frames (day +2, +3…)
   — freeze R2's "one frame adds ≤0.5 s ≪ len" invariant is exactly what
   in-build advancement breaks. Either the whole dawn block leaves the
   gate, or batch2a clamps `cycle < lenBefore` while a dawn is pending in
   build. This is batch2a's design burden; S0 makes it visible, not worse.
2. **Deferral works identically in build:** retry rewind is gate-agnostic;
   under batch2a retries continue ~1 s/palette-open with the warn toast at
   top-30% (`survival_hud.js:127`) clear of the bottom-left palette
   (`:5027-5028`). Today (gate intact) entering build while deferred
   freezes the retry until exit — correct under both regimes.
3. **Commit-in-build side effects batch2a must proof:** loot refill,
   `hud.intro` over the palette (both z-7 roots — DOM order decides;
   assert intro visibility or defer intro rendering to build exit in
   batch2a), `syncVehButtons`, `hideRaidBanner`. None block S0 landing
   first under today's gate.

## 5. Top risks

1. **Half-rollback via the probe mirror.** `raidDayNow()` reads
   `__rsw.survivalDay` first (`:4721`); a fix attempt that restores only
   the module var leaves day-length, raid cadence, and search saves on
   N+1. Compute→save→commit avoids the rollback entirely — any
   implementation that commits first must revert both vars and is
   rejected by this spec.
2. **The `:6437` wrap trap.** Checking the save without rewinding cycle
   silently eats the dawn for a full day (cycle already wrapped). The
   `lenBefore - 1` rewind is the load-bearing line; O2 proves cadence.
3. **Permanent storage failure freezes progression in-session.** Vehicle
   unlocks (`syncVehButtons` on commit, `:6450`) and node refills never
   land; the player skates a permanent Day N night (≈0.995 darkness) with
   one warn per streak. Accepted for S0 (restart replays cleanly;
   failures rules require visibility, not progression guarantees under
   broken storage) — flagged for boss if private-mode sessions are a
   real constituency; the dirty-commit hybrid is the rejected fix.
4. **Heal-by-search masks the bug in manual testing.** Any post-dawn
   search before reload persists the phantom day today (O3/O7 note).
   Proof rows must reload/search in the pinned order or they pass
   spuriously against the old code.
5. **batch2a gate split** (§4.1) — the only interaction that can turn S0's
   correct block into a multi-dawn burst. Land S0 first so batch2a moves
   a proven transaction and inherits its proof rows.
6. **Adjacent unchecked day writes remain** (`:5908` stored-behind,
   `:6076` timer): same shape, intentionally out of scope. If S0 lands,
   apply the identical pattern there in a follow-up rather than
   rediscovering it — `:6076` is unreachable in untimed survival today,
   so its risk is latent only.

## 6. Slice order vs needspersist

| Order | Slice | Relationship |
|---|---|---|
| **S0 (this spec)** | Dawn save-checked ordering, day-only patch | Lands first: ~15 lines, no schema, testable today with O-rows; gives batch2a and S3 a correct skeleton |
| batch2a | Clock-runs-in-build restructure | Anytime after S0; moves the dawn block verbatim per §4. Independent queue item |
| S1 | needspersist schema (D1+D2) | Unchanged by S0; additive fields ride the same merge-write |
| S2 | Restore + search-persist + quit flush (D3–D5) | Unchanged; restore adopts the store day S0 now guarantees |
| S3 | Dawn transaction (D6) | **Replaces S0's save line** with the full tuple `{day, hunger, thirst, haulFood, haulWater, needsDay}` + guard, reusing S0's cycle rewind and `dawnSaveWarned` verbatim. S0 is deleted as subsumed if S3 lands first instead — never both |
| S4 | HUD low class + stamina caps (D7) | Unchanged |

The needspersist §9 gate is untouched: no dawn yield or eat verb ships
before S3, and S0 does not unlock them (no `needsDay` guard exists until
S3 — day-only idempotence comes from the persisted day itself).

## 7. Proof bar

Against an S0 build (day-only assertions; needs-field assertions from
dawntest stay RED until S3):

- **O1–O3 exactly:** stubbed dawn → zero commits in module var, probe
  mirror, HUD day, loot empties, and raw store; ≤1 attempt/s; one toast
  per streak; un-stub → exactly one commit with `lastSaveOk()` false→true.
- **O4:** first-write-only stub → deferred, then one levy-free day commit
  and one report showing; reload shows no report and Day N+1.
- **O6/O8/O9:** reload, death, and quit while deferred all replay stored
  Day N and fire the dawn exactly once at the replayed cycle end.
- **O10 regression:** healthy-storage dawn indistinguishable from today
  (write count, loot refill keeping haul, intro/toast, overshoot carried).
- **batch2a (when it lands):** dawn during build commits once (or defers
  with visible warn in palette), build exit never bursts a second dawn;
  `cycle` never exceeds `lenBefore + 0.5` entering the dawn block.
- **Phone (390×844):** warn toast readable at dawn position for its 4 s;
  HUD day number never shows N+1 before the store does; zero console
  errors throughout the stub runs.

Skipped: browser execution and any code change (cloud/light brief);
needs-field/idempotence rows (dawntest matrix, S3 gate); multitab locking
(O11 day-regression floor only — storbanner scope); the adjacent `:5908`/
`:6076` unchecked writes (risk 6, follow-up slice).

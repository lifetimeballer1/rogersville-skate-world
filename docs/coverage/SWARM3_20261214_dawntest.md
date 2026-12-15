# SWARM3 dawntest — dawn transaction idempotence test design (2026-12-14, HEAD `93fc92e`)

Scope: junction `rogersville-world` only; game HEAD `93fc92e` verified this pass
(`git rev-parse --short` + grep: `needsDay` has **zero** hits under `web/`).
Cloud/light: no browser, no code edits — this is a test design against the
adopted needs-S spec (`SWARM3_20261214_needspersist.md` D1–D6, drain −20/−30,
pay 1 food + 1 water, restore +40/+50), not a test run.

## Verdict

**RED — not testable today; matrix is ready to execute the moment S1–S3 land.**
At `93fc92e` there is no dawn levy, no persisted needs/haul fields, and no
`needsDay` guard: hunger/thirst are constants reset every run
(`web/game.js:111,5819-5820`), haul food/water are wiped at survival start
(`:5875`), and the store carries only `{version, day, emptied, lastReport,
objIndex}` (`:4258-4264`). Worse for idempotence, today's live dawn inverts the
required order — `survivalDay += 1` commits in memory (`:6438`) *before* the
unchecked save (`:6440`, return discarded), then applies loot (`:6442`). Every
"Today" cell below is therefore FAIL/absent by construction; the matrix is the
acceptance gate for needspersist S1 (schema), S2 (restore/persist), S3 (dawn
transaction). No dawn yield or eat verb may ship before S3 passes it
(needspersist §9 gate).

## Glossary (6)

| Term | Meaning |
|---|---|
| Dawn transaction | The single compute→save→commit levy at cycle dawn (needspersist §3 steps 1–8) |
| `needsDay` guard | Persisted last day whose levy ran; `stored.needsDay === newDay` ⇒ skip the transaction |
| Commit | In-memory application (`survivalDay`, `state.hunger/thirst`, `loot.load`) — legal only after the dawn save returns `true` |
| Field-drop | Saver writes a store missing a field because the explicit `next` list (`:4320`) wasn't extended — silent data loss on the next unrelated write |
| Probe jump | `__rsw.setSurvivalDay` (`:5250-5254`) moves memory-only day state with no store write and no `needsDay` sync |
| Same-field race | Two tabs patching the same store field from stale snapshots (last-write-wins), e.g. both running the dawn levy |

## Dawn-path audit (HEAD `93fc92e`, file:line)

| Path | Evidence | Idempotence posture today |
|---|---|---|
| Store loader | `web/game.js:4299-4314` — version/day gate `:4304`, sanitized return `:4308-4309`, silent default `:4313`, **no quarantine** | Corrupt raw is overwritten by the next save (`:4332`) — only copy lost |
| Store saver | `:4318-4335` — fresh load `:4319`, **explicit field list `next` `:4320`**, patch branches `:4321-4329`, `setItem :4332`, fail → `noteSaveOutcome(false)` + `return false :4334` | Merge-write protects *listed* fields only; any unlisted field (the five needs fields, pre-S3) is dropped by every write. Most callers ignore the `false` |
| Live cycle dawn | `:6430-6463` — gated `!buildMode :6430`; `cycle += clockDt :6434`; on `cycle >= lenBefore :6436`: `survivalDay++ :6438`, unchecked save `{day, emptied:[]} :6440`, loot refill keeping haul `:6442`, report read `:6454`, report consume save `:6460` | **Commit-before-save, unchecked** — the exact inverse of compute→save→commit. Two SURV_KEY writes per dawn when a report is due |
| Run start reset | `:5817-5820` (health/stamina/hunger/thirst hard reset) then `startSurvivalMode :5868ff` | Restore must overwrite `:5819-5820` from store before first HUD push (`:5933`) or the reset wins |
| Survival start restore | `:5872-5876` (`cycle=0`, `loot.reset()` wipes haul), day adopt `:5895`, stored-ahead adopt `:5901-5903`, same-day `emptied` re-apply `:5905-5906`, stored-behind → unchecked save `{day, emptied:[]} :5908`, HUD haul **hard-zeroed `:5935`** | Today resets needs/haul unconditionally — restore-only semantics (needspersist §4) do not exist yet |
| Report consume at start | `:5921-5947` — due-report clear `{lastReport:null} :5944` (unchecked) | A second same-dawn-adjacent write that must preserve needs fields (field-drop surface) |
| Search save | `:4382` `saveSurvivalStore({day: raidDayNow(), emptied})` per haul delta; transfer rollback precedent `:4373-4377` | Highest-frequency unrelated write — the R1 field-drop tripwire |
| Timer finish | `finishSurvival :6066-6076` — `day++` memory `:6074`, unchecked save `:6076`; comment `:6062-6072` (unreachable in untimed survival) | Spec: levy must **not** run here; `needsDay` carried untouched by merge-write |
| Death | `finishSurvivalDeath :6105-6139` — same-day, no day advance, no emptied clear; raid-resolve at `p>=0.75 :6113` | Re-enter goes through start restore; must not reset or re-run levy |
| Quit | `quitToTitle :6008-6026` → `stopSurvivalMode :5958-5968` — **saves nothing** | Intraday haul/meters since last search-save are lost today; S2 adds the quit flush (needspersist D5) |
| Probe bridge | `__rsw.survivalDay` seed `:5247`; `raidDayNow()` reads `__rsw.survivalDay` first `:4720-4723`; `setSurvivalDay :5250-5254` (memory only); `survivalStore() :5248` (fresh *sanitized* load); `lastSaveOk() :5238`; `state` `:5353`; `survival` (`cycle`, `loot`) `:6906-6909` | Probe jumps desync memory/store/`needsDay` — matrix §F pins the expected semantics |
| Day lengths | `:98-105` (240s/210s/120s bands) | Dawn is per-day, not per-second; harness fast-forwards via `__rsw.survival.cycle`, never by waiting |

## Test matrix

Seed shorthand: store = raw `rsw.survival.v1` JSON written directly to
`localStorage` *before* page load (the only seed that survives module boot,
`survivalDay=1` at `:4705` → seeded from store at `:5247`). "Reload" = real
page reload. Every row asserts on **both** `__rsw.survivalStore()` (sanitized
view) and a raw `JSON.parse(localStorage.getItem('rsw.survival.v1'))` — the
former alone masks field-drops and clamp bugs. `state = __rsw.state`,
`loot = __rsw.survival.loot`.

### A. Reload at the dawn boundary

| ID | Setup | Act | Assert | Today |
|---|---|---|---|---|
| A1 | Store `{day:1, hunger:80, thirst:80, haulFood:1, haulWater:2, needsDay:0}`; in run, set `__rsw.survival.cycle = dayLengthFor(1)-ε` | Let cycle cross dawn (one frame) | Exactly one dawn write carrying `{day:2, hunger:100, thirst:100, haulFood:0, haulWater:1, needsDay:2}`; `state.hunger/thirst` 100/100; `loot.inventory().food/water` 0/1; `survivalDay` 2 | FAIL — no fields, day-only write `:6440` |
| A2 | Continue A1 into Day 2 morning | **Reload page**, re-enter survival | Restore-only: meters 100/100, haul f0·w1, `needsDay==day==2`, **no second drain/pay** (store byte-identical except no-op saves); `emptied` refilled | FAIL — reset 80/80 + zeroed haul (`:5819-5820,:5875,:5935`) |
| A3 | As A1 but stub `setItem` to throw on the dawn write | Cross dawn; then un-stub, wait ~1s | Rollback: `survivalDay` still 1, `state`/loot unchanged, `cycle` re-fires once; after un-stub exactly one levy lands (100/100, f0·w1, `needsDay` 2) — not zero, not two | FAIL — commit-before-save `:6438-6442`, return ignored |
| A4 | A1 but reload *between* compute and save (stub throws; reload while stubbed) | Reload, un-stub, play to next dawn | Morning 2 never existed in store: still Day 1, 80/80, f1·w2, `needsDay` 0; levy runs **once** at the replayed dawn | FAIL — Day 2 persisted at `:6440` despite failure, meters reset anyway |
| A5 | Store post-dawn `{day:2, hunger:100, thirst:100, haulFood:0, haulWater:1, needsDay:2}` | Reload, enter survival, force a same-day cycle restart (death/A6 path) | Guard: no dawn block executes on start under any path; store needs tuple unchanged | FAIL — fields absent |
| A6 | A2 state, mid-Day-2 | Kill player (`__rsw.applyDamage` lethal or dev kill), "Run day 2 again" | Same-day re-enter: meters/haul restored post-levy values, `needsDay==2`, wallet −1 only (death penalty), no re-levy, `emptied` locks intact | FAIL — meters/haul reset |

### B. Save-failure rollback (dawn write stubbed)

| ID | Setup | Act | Assert | Today |
|---|---|---|---|---|
| B1 | Mid-run Day 1, haul f1·w2, `emptied=[1,6]` | Stub throws for SURV_KEY; cross dawn | No commit anywhere: `__rsw.survivalDay` 1, `state` 80/80, `loot.serialize().empty` still `[1,6]`, raw store unchanged, `lastSaveOk()` false, toast once per failure streak, zero console errors | FAIL — day/loot committed regardless (`:6438-6442`) |
| B2 | B1 continued (stub still on, several frames) | Wait 5 frames | No per-frame retry storm: ≤1 failed dawn attempt/sec (`cycle = lenBefore-1`); no repeated toasts | FAIL — n/a (no rollback) |
| B3 | B1, then un-stub | Wait for retry | Levy lands exactly once with the A1 tuple; failure flag resets; subsequent dawn (Day 3) normal | FAIL |
| B4 | Stub throws only on the *first* SURV_KEY write of dawn (report-consume is the second) | Cross dawn with a due `lastReport` | Levy tuple in the dawn write intact after the consume write; report shows once; reload → report gone, needs tuple intact (no field-drop from write #2) | FAIL |

### C. Corrupt needs fields

| ID | Setup (raw store, all else valid `{day:3, emptied:[1], lastReport:null, objIndex:1}`) | Act | Assert | Today |
|---|---|---|---|---|
| C1 | `hunger:"x", thirst:-5, haulFood:2.7, haulWater:1e9, needsDay:"x"` | Load, enter survival | Sanitized: hunger 80 (default, unclamped-corrupt), thirst 0, haulFood 3, haulWater 999, `needsDay` 0; **day/emptied/objIndex intact**; day/emptied in raw unchanged until next legit save | FAIL — fields ignored/dropped |
| C2 | `hunger:150, thirst:12.6, needsDay:3.9` | Load | 100 / 13 / `needsDay` 3 (round-then-clamp per needspersist §2) | FAIL |
| C3 | Post-levy store but `needsDay:"x"` (→0), `day:2` | Reload at dawn-equivalent morning, enter survival | Restore-only start: **no** levy at start; levy runs once at next live dawn into Day 3 (`needsDay` 0≠3) and lands `needsDay:3` — corrupt guard degrades to one late levy, never a same-day double | FAIL — fields absent |
| C4 | Whole store truncated JSON / `version:99` | Load, enter survival, trigger any save | `.bak` byte-equals raw corrupt string; loader performed **zero** `setItem(SURV_KEY)`; defaults 80/80/0/0/`needsDay` 0; corrupt toast once; after first legit save raw is valid v1 with needs defaults | FAIL — no quarantine (`:4299-4314`), next save destroys only copy |
| C5 | Missing all five needs fields (genuine old v1 save) | Load, search once, reload | Defaults 80/80/0/0/0 **and preserved across the `:4382` search save** (raw still carries all five keys post-search) | FAIL — the R1 field-drop in its purest form |

### D. Quit / re-enter / death / pause / timer-finish

| ID | Setup | Act | Assert | Today |
|---|---|---|---|---|
| D1 | Mid-Day-1 after searching food+water (search save fired) | Pause → quit to title → re-enter survival | Quit flush + restore: exact pre-quit meters/haul (not 80, not wiped); `needsDay` 0; day still 1; `emptied` locks kept. Quit-refill exploit closed | FAIL — quit saves nothing (`:5958-5968`), start wipes |
| D2 | Mid-run, no search since dawn | Pause → resume | Zero SURV_KEY writes during pause/resume; meters/haul/`cycle` unchanged | PASS today (no writes) — regression guard |
| D3 | Pre-dawn death (`p<0.75`) | Die, "run day N again" | No levy, no reset: restored pre-death meters/haul; levy still due at upcoming dawn (`needsDay` < day throughout) | FAIL — reset (`:5875,5819-5820`) |
| D4 | Post-dawn death | Die, re-enter | As A6; additionally `lastReport` for today (if raid resolved) not re-consumed into a second levy | FAIL |
| D5 | Timed-mode `finishSurvival` reachable state (probe: call via timed run end) | End timed run in survival context | Day+1 persisted; meters/haul/`needsDay` carried **unchanged** by merge-write; no levy lines; levy fires at next *live* cycle dawn only | FAIL — fields absent; day-only patch `:6076` unchecked |

### E. Multitab same-field race (needspersist R6 / storbanner S-open)

Two pages, same profile/storage. Interleave is driven by stubbing Tab B's
`setItem` to record-and-hold its dawn patch until Tab A lands, then release.

| ID | Setup | Act | Assert | Verdict shape |
|---|---|---|---|---|
| E1 | Both tabs Day 1, f1·w2 each (same store) | Both cross dawn "simultaneously" (B held, A lands, B released) | Final store: **one** levy — 100/100, f0·w1, `needsDay==day==2`, day never regresses; B's stale patch must not resurrect spent food or re-drain. Both tabs converge on reload | FAIL today (fields absent); post-S3 **accepted-risk row**: pass = no double-levy in final store, documented LWW on haul |
| E2 | Tab A dawns to Day 2; Tab B still Day 1 stale | B searches (fires `:4382` with stale `day:1` + pre-levy haul) | Stale patch must not regress `day` 2→1, `needsDay` 2→0, or haulFood 0→1 in raw store (stale-dawn drop / monotonic merge per storbanner S3 pattern) | FAIL — `:4322` blindly overwrites day |
| E3 | Tab A dawns; Tab B (stale) crosses its own dawn later | B's dawn block runs against stored `needsDay==2` | Guard reads **store**, not B's memory: B skips levy; B's in-memory day converges to 2 on next start; no second drain | FAIL (guard absent) |
| E4 | Both tabs resolve same raid night → dawn `lastReport` | A consumes report (`:6460` path) while B's fresh report lands | Consume-by-token: A's null must not erase B's fresher report if days differ; needs tuple untouched either way | FAIL — untokened null `:4328` today |

### F. Probe day-jump interactions

| ID | Setup | Act | Assert | Today |
|---|---|---|---|---|
| F1 | `__rsw.setSurvivalDay(5)` mid-run, store `day:2, needsDay:2` | No restart; play to cycle dawn | Jump itself: **no levy, no store write** (meters/haul/`needsDay` unchanged). Next live dawn: levies once into Day 6 (`needsDay` 2→6) — missed days 3–5 never catch-up-charge | FAIL — fields absent; setter is memory-only `:5250-5252` |
| F2 | `setSurvivalDay(5)`, store `day:2` | Reload (no dawn) then enter survival | Stored-behind branch (`:5907-5908`): day 5 adopted+persisted, nodes refill — but restored meters/haul still come from store (D3 else-branch), `needsDay` still 2; probe jump ≠ dawn | FAIL — else-branch keeps zeroed inventory (`:5875` reset wins) |
| F3 | Store `day:5`, `setSurvivalDay(2)` | Enter survival | Stored-ahead wins (`:5901-5903`): effective day 5, `__rsw.survivalDay` re-synced to 5, `needsDay` untouched; backward jump is a no-op by design | PASS today for day; FAIL for needs fields |
| F4 | Direct assignment `__rsw.survivalDay = 9` (bypassing setter) | Enter survival / cross dawn | Documented hazard row: `raidDayNow()` (`:4721`) sees 9 but module `survivalDay` not synced until `:5895/:6439` sync points — harness must use the setter or store-seed only; assert final store/`__rsw.survivalDay` agree after dawn | Hazard — forbid in harness (see Harness needs) |
| F5 | Store `day:3, needsDay:3` (levy already ran) | `setSurvivalDay(3)` (same-day "jump"), restart survival | No levy: restore-only + guard agree; tuple unchanged | FAIL — fields absent |

### G. Field-drop tripwires (every unrelated saver, raw-store read after each)

| ID | Trigger | Assert (raw store after trigger + subsequent reload) |
|---|---|---|
| G1 | Search/save `:4382` | All five needs fields present, values unchanged except intentional `haulFood/Water` update |
| G2 | Report consume at start `:5944` | Needs tuple byte-stable; only `lastReport` nulled |
| G3 | Dawn report consume `:6460` | Needs tuple from the dawn write (`:6440`-successor) byte-stable |
| G4 | `objIndex` bank `:6891` | Needs tuple stable; `objIndex` clamped 0..3 |
| G5 | Stored-behind save at start `:5908` | Needs tuple stable (merge carries fields); only `day`/`emptied` move |
| G6 | Timer-finish save `:6076` | Needs tuple stable; `needsDay` not advanced |
| G7 | Downgrade: pre-S build opens post-S store (old bundle, same profile) | Documented irreversible drop (needspersist R8): assert only that the old build doesn't corrupt `day`/`emptied`/`lastReport`; needs loss is the known cost — **never A/B old/new on one profile** |

## Top risks

1. **Commit-before-save is today's dawn order** (`:6438` before `:6440`). If S3
   keeps the skeleton and only adds fields, A3/B1 silently double-charge on
   reload after a failed save. The matrix's A3/B1 rows are the gate.
2. **Field-drop (`:4320`)** — loader-without-saver (or vice versa) loses all
   five fields on the very next search save (`:4382`). G-rows exist because
   `__rsw.survivalStore()` sanitized reads hide the raw drop.
3. **Second dawn write** — report consume (`:6460`) means dawn is two writes
   even in S3's design; B4/G3 pin that write #2 can never regress the levy tuple.
4. **Probe jumps masquerading as dawns** — F1/F2: setter writes no store; a
   harness that "teleports" days and then reloads tests the stored-behind
   branch, not the levy. Missed-day catch-up must stay explicitly absent.
5. **Multitab stale dawn/search patches** can regress `day` (`:4322` blind
   overwrite today) and resurrect spent haul — E1–E3 are accepted-risk in S3
   (locking is storbanner scope) but final-store single-levy is still asserted.
6. **Corrupt `needsDay`→0** (C3) converts a guard into one late levy; acceptable
   only because dawns are per-day transitions — asserted, not assumed.

## Harness needs

No store/needs harness exists today (grep `tests/` for `SURV_KEY|hunger|thirst`
= no matches; verification is ad-hoc browser probe). To execute this matrix:

- **Seams to expose (S3 code, not test-only hacks):** the pure `dawnNeeds`
  helper (needspersist D6) as `__rsw.dawnNeeds`, plus a deterministic dawn
  driver — today the only trigger is advancing `__rsw.survival.cycle` past
  `__rsw.dayLengthFor(day)` (`:6434-6436`) and ticking a frame, gated on
  `!buildMode` (`:6430`). Acceptable, but frame-timing must be awaited, not slept.
- **Seeding:** write raw `rsw.survival.v1` JSON before load; real page reload
  for all A/B/C rows (in-page restart reuses cached module state, `survivalDay`
  initialized once `:4705`). In-page quit/death rows (D) use the UI paths.
- **Save stub:** wrap `Storage.prototype.setItem`, filter `SURV_KEY`, count
  writes in the dawn window, throw on the Nth (B3/B4 variant), always restore.
  Assert on the *first* dawn write carrying the full levy tuple — total write
  count is 1 only when no report is due (see risk 3).
- **Dual assertions:** `__rsw.survivalStore()` **and** raw parsed store;
  `__rsw.state.hunger/thirst/health`, `__rsw.survival.loot.inventory()` /
  `serialize()` (`web/scavenge.js:375-381`), `__rsw.survivalDay`,
  `__rsw.lastSaveOk()`, `__rsw.lastRaidReport()`, `__rsw.inventory` (wallet
  must be untouched by the levy). Note `loot.load` zeroes unspecified keys
  (`scavenge.js:382-389`) — partial-inventory restores are a real failure mode
  the raw-store reads catch.
- **Multitab:** two pages in one browser context (shared `localStorage`);
  Tab B's `setItem` held-and-released for deterministic interleave (E1).
- **Probe discipline:** use `__rsw.setSurvivalDay`, never direct
  `__rsw.survivalDay=` assignment (F4); keep `forceRaidNight` off except where
  a report is seeded; phone viewport 390×844 for the visual half of the proof bar.
- **Isolation:** fresh profile/temp origin per row — the store is global to the
  origin and rows must not leak `needsDay` into each other.

## Proof bar

This test design is done when, against an S1–S3 build:

- Every A/B/C/D/F/G row passes; E1–E4 pass in their stated accepted-risk shape
  (final store single-levy, no day regression) with any LWW residue documented
  in the row output, not hidden.
- A1 arithmetic exact: Day-1 k7 seed → 100/100, f0·w1, `needsDay` 2 in **one**
  levy-carrying write; zero-loot spiral and partial-pay cases per needspersist §6/§10.
- B-stub runs: zero commits on failed dawn (memory, loot, raw store all
  unchanged), exactly one levy on retry, `lastSaveOk()` false during the stub.
- C4 quarantine: `.bak` byte-equal, loader writes nothing to `SURV_KEY`.
- Phone (390×844): dawn levy lines readable, bars move at dawn only, numbers
  match `__rsw.survivalStore()`, no console errors.

Skipped: browser execution and any code change (cloud/light brief); multitab
*locking* correctness (storbanner S-scope — E-rows assert the no-double-levy
floor only); k5 Day-1 deficit feel (owner knob, needspersist R5).

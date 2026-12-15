# SWARM3 needspersist — needs-S persistence implementation spec (2026-12-14, HEAD `93fc92e`)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified by grep:
`docs/coverage/SWARM3_20261214_trafcollide.md:3-4` records `git rev-parse --short
= 93fc92e`; this pass re-grepped `hunger|thirst|SURV_KEY|loot` at that tree).
Cloud/light: no browser, **no code edits** — all diffs below are snippets NOT
applied. Adopts unchanged the numbers from `SWARM3_20261214_needs.md` §2
(drain −20/−30, pay 1 food + 1 water, restore +40/+50) and the ordering law from
`SWARM3_20261214_piecefuncs.md:15-22,186-189`: needs-S (persistence + dawn
levy) ships **before any dawn yield or eat verb**, or credit is wiped on reload
or farmable by reload-at-dawn.

## Verdict

**Ship needs-S as additive fields on the existing `rsw.survival.v1` store — no
version bump, no new key.** One `localStorage.setItem` at dawn then atomically
carries `{day, emptied, hunger, thirst, haulFood, haulWater, needsDay}`; that
single write is what makes reload-at-dawn unexploitable and lets future garden/
collector yields join the same transaction. Health/stamina stay unpersisted
(reset 100 per run, today `:5817-5818`); only hunger/thirst + haul food/water
persist in S. Cost is a schema/sanitizer change in load+save, a restore in
`startSurvivalMode`, a persist on the existing haul-delta write, a quit flush,
the dawn transaction, and a HUD low class — four slices (§7), no new files.

## Glossary (6)

| Term | Meaning |
|---|---|
| Dawn levy | Once-per-day-number transaction at cycle dawn: drain −20/−30 → pay 1f+1w (partial OK) → restore +40/+50 |
| Needs fields | Persisted `hunger`, `thirst` (0–100, default 80) on `rsw.survival.v1` |
| Haul food/water | Persisted `haulFood`/`haulWater` counts (the only sink-bearing haul keys in S) |
| `needsDay` | Last day number whose dawn levy was applied; the idempotence guard |
| Restore-only start | `startSurvivalMode` reads needs/haul from store; it never transacts, never resets to 80 |
| Quarantine | Corrupt raw store copied to `rsw.survival.v1.bak`, original untouched by the loader (inventory pattern) |

## 1. Current needs/store audit (HEAD `93fc92e`, file:line)

| Fact | Evidence |
|---|---|
| Hunger/thirst init 80, health/stamina 100 | `web/game.js:111` |
| **Only other writes are the run-start reset** `hunger=thirst=80` | `web/game.js:5819-5820` in `startRun` (health/stamina `:5817-5818`); brief's `:5815` is the `trickLog` line above it at this HEAD |
| **No decrement, no eat/drink anywhere**: grep `hunger\|thirst` over `web/game.js` returns only `:111`, `:5553-5554` (HUD push), `:5819-5820`, `:5933-5934` (HUD push at survival start) | verified this pass |
| Stamina is the only moving need: grind −3/s, idle regen +4/s capped 100 | `web/game.js:6183-6186` |
| Food/water have no sink: `HAUL_TO_BUILD = {wood, scrap→metal, meds→cloth}` transfer-on-search; food/water/fuel/parts stay in haul, score-weight only | `web/game.js:4352,4354-4383`; `web/scavenge.js:376` `haulWeight` |
| Faucet deterministic, fridge-only: `lootFor` fridge→`['food','water']` by index parity, amount `1+(index%3)` → node1 water2, node6 food1 (only food node) | `web/scavenge.js:187-197` |
| `loot.reset()` zeroes all 7 haul keys + un-empties every node | `web/scavenge.js:41,400-407`; called at every survival start `web/game.js:5875` |
| `loot.serialize()` already yields `{v,inventory,empty}`; `load()` zeroes then sets given keys | `web/scavenge.js:377-399` |
| Store: `{version:1, day, emptied, lastReport, objIndex}` on `rsw.survival.v1` | `web/game.js:4258-4264` (additive-field precedent stated `:4261-4263`: `lastReport`, `objIndex` added with **no bump**) |
| Loader silently defaults on any corruption (`{day: raidDayNow(), emptied:[], …}`); **no quarantine — next save overwrites the only copy** | `web/game.js:4299-4314` |
| Saver is merge-write but builds `next` from an explicit field list — unknown/new fields are dropped unless added to both load-return and save-`next` | `web/game.js:4318-4334` (explicit `next` `:4320`; patch branches `:4321-4329`; failure → `noteSaveOutcome(false)` + `return false` `:4334`, most callers ignore the return) |
| Survival start: `cycle=0`, `banked=0`, `loot.reset()`, `lastHaulSeen=null`, then same-day `emptied` re-applied preserving the (just-zeroed) inventory; HUD haul hard-zeroed | `web/game.js:5872-5876,5900-5909,5935` |
| Haul-delta write (per search frame): transfer → wallet save → post-transfer `loot.load` → `saveSurvivalStore({day, emptied})` | `web/game.js:4366-4382` |
| Live cycle dawn today: day++, `saveSurvivalStore({day, emptied:[]})` (`:6440`, return ignored), `loot.load({inventory: preserved, empty:[]})` (`:6442`), raid/report handling; build mode freezes cycle | `web/game.js:6430,6436-6463` |
| Day lengths per survived day, not per second: Day1 240s / Days2–4 210s / Day5+ 120s | `web/game.js:100-105` |
| `finishSurvival` (timer) day++ is unreachable in untimed survival; quit-to-title "never reaches here, so a quit day replays" | `web/game.js:6062-6076` |
| Death = same-day re-enter, wallet −1 save-verified with rollback | `web/game.js:6105-6139,4844-4858` |
| Quit path saves nothing: `quitToTitle` → `stopSurvivalMode` only hides HUD/loot | `web/game.js:6008-6026,5958-5968` |
| Inventory quarantine pattern (batch1 fix): corrupt/version-mismatch → copy raw to `INV_KEY+'.bak'`, keep in-memory starter, **never overwrite the only copy**; `.bak` write itself try/caught (quota → original untouched) | `web/game.js:4225,4244-4257` |
| HUD needs bars: width+number only, **no low class** (only the clock has `sh-low`); defaults 80/80 | `web/survival_hud.js:24,62,115-118,287,371-380,465`; clock low `:353` |
| No test harness covers the store: grep `SURV_KEY\|hunger\|thirst` over `tests/` = no matches; verification is browser-probe via `window.__rsw` (`survivalStore`, day setter) | `web/game.js:5247-5258` |

Net defect (needs lane, confirmed): meters are write-once constants, haul
food/water — the future levy currency — are wiped at every survival start, and
the store loader would silently destroy a corrupt save on the next write.

## 2. Schema decision: additive v1 fields (adopted)

| Option | Verdict |
|---|---|
| **A. Additive fields on `rsw.survival.v1`, version stays 1 (adopted)** | Precedent `lastReport`/`objIndex` (`:4261-4263`). Old saves load with defaults; one dawn `setItem` atomically commits day+needs+haul+`needsDay`. Old builds ignore the fields (downgrade drops them — same as `objIndex`, §6 R8). |
| B. Bump to `rsw.survival.v2` | Rejected: loader gate is `version===1` (`:4304`) — every existing store orphans without a migration branch, for zero benefit. |
| C. New key `rsw.needs.v1` | Rejected: dawn then spans two keys → reload/crash between writes double-charges the levy or double-credits a future yield (piecefuncs R3). Two merge-writers also worsen the multitab same-field race (`SWARM3_20261214_multitab.md:81`). |
| D. Persist full haul (7 keys) | Deferred, not S: wood/scrap/meds transfer to the wallet the same frame they are found (`:4366-4382`) so they never legitimately straddle a quit; fuel/parts have no sink/verb in S and their wipe-on-start is pre-existing. Food/water are the only keys the levy touches — persisting exactly those is the smallest complete fix. Revisit when fuel/parts verbs ship. |

### Fields (all additive, flat — matching `objIndex` style)

```jsonc
{ "version": 1, "day": 3, "emptied": [1,6], "lastReport": null, "objIndex": 2,
  "hunger": 60,          // int 0..100, default 80
  "thirst": 100,         // int 0..100, default 80
  "haulFood": 0,         // int 0..999,  default 0
  "haulWater": 1,        // int 0..999,  default 0
  "needsDay": 3 }        // int >=0, default 0 — last day whose dawn levy ran
```

Sanitizers (field-level, mirroring `sanitizeObjIndex` `:4295-4298` — corrupt
field defaults alone, day/emptied/lastReport intact):

```js
function sanitizeNeed(v) { const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(0, Math.min(100, n)) : 80; }
function sanitizeHaulCount(v) { const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(0, Math.min(999, n)) : 0; }
function sanitizeNeedsDay(v) { const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(0, n) : 0; }
```

Whole-store corruption (JSON parse fail, `version!==1`, or day invalid — the
current `:4304` gate): **quarantine before any default is used**, copying the
inventory pattern verbatim (`:4255-4256`):

```js
let survivalStoreQuarantined = false; // module flag, toasted once at survival start
// in loadSurvivalStore, when raw exists but fails parse/version/day gate:
try { localStorage.setItem(SURV_KEY + '.bak', raw); survivalStoreQuarantined = true; }
catch (e) { /* quota: original still untouched */ }
return { version: 1, day: raidDayNow(), emptied: [], lastReport: null, objIndex: 0,
         hunger: 80, thirst: 80, haulFood: 0, haulWater: 0, needsDay: 0 };
```

Loader must never `setItem(SURV_KEY, …)` (today it doesn't — keep it that way);
the first legitimate save afterwards overwrites the original, with `.bak`
holding the only pre-quarantine copy, exactly as the wallet behaves (`:4256`).
Repeated corrupt loads rewrite `.bak` with the same raw — evidence loss only,
same as inventory (multitab doc `:85`).

## 3. Dawn transaction spec (single-write, save-verified)

Location: the existing cycle-dawn block (`web/game.js:6436-6463`). Order is
load-bearing — **compute → one save → commit in memory** (today's order is
save-`:6440` → apply-`:6442` with the save result ignored; S inverts commit
order so a failed save rolls the whole dawn back):

1. **Read once:** `const stored = loadSurvivalStore()` (already loaded at
   `:6454` for the report — reuse the same read; do not read twice).
2. **Guard:** if `stored.needsDay === newDay`, skip steps 3–5 (idempotence —
   belt over the restore-only invariant in §4). `newDay = survivalDay + 1`.
3. **Drain:** `h = clamp(stored.hunger − 20, 0, 100)`, `t = clamp(stored.thirst − 30, 0, 100)`.
   (Use stored values, not in-memory `state.*` — in S meters only move at dawn,
   so they are equal; stored is the reload-proof source.)
4. **Pay (partial allowed, never all-or-nothing):** read haul from
   `survival.loot.inventory()`; `food≥1 → food−1, h = clamp(h+40,0,100)`;
   `water≥1 → water−1, t = clamp(t+50,0,100)`. Unpaid side stays drained.
5. **Future yields hook (piecefuncs, NOT in S):** garden/collector credit is
   added to `food`/`water` here, *after* the levy, *before* the single save —
   never a second write. This ordering is the piecefuncs condition (`:20-22`).
6. **Empty penalty:** if post-restore `h===0 || t===0`, health −10 floored at
   25 (in-memory only; health is not persisted). Tier for stamina cap (§5).
7. **One atomic write:**
   `saveSurvivalStore({day:newDay, emptied:[], hunger:h, thirst:t, haulFood:food, haulWater:water, needsDay:newDay})`.
   **If it returns `false`** (quota/private mode, `:4334`): roll back —
   `survivalDay` unchanged, `cycle = lenBefore − 1` (retry ~1s later, not per
   frame), meters/haul/nodes untouched (nothing applied yet), toast
   `Dawn not saved — storage unavailable` once per failure streak (module flag
   reset on success; the `noteSaveOutcome(false)` chip already fired inside
   the saver). Mirrors the death-penalty rollback
   (`:4851-4855`) and haul-transfer rollback (`:4373-4377`).
8. **Commit:** `survivalDay = newDay`; `state.hunger/thirst = h/t`;
   `loot.load({inventory:{…loot.inventory(), food, water}, empty:[]})`;
   `lastHaulSeen = null`; existing raid-flag/HUD/report steps unchanged.
9. **Report lines (same strings on both surfaces):**
   paid: `Ate 1 food (hunger 60→100) · Drank 1 water (50→100)`;
   deficit: `No food — hunger 60. Find a fridge.` / `No water — thirst 0. Find a fridge.`
   Appended after raid lines when the dawn intro shows (`:6455-6457`), else
   carried by the dawn toast (`:6462`).

Per-day, not per-second: drain totals are constant across the 240/210/120s
bands (`:100-105`); bands differ only in faucet attainability. Build-mode
pause freezes the cycle (`:6430`), so the levy correctly waits.

### Where the levy does NOT run

- **Never at restore.** `startSurvivalMode` only reads (§4). A reload exactly
  at/after dawn therefore cannot re-drain, re-pay, or (later) re-credit.
- **Never in `finishSurvival`** (timer path `:6066-6076`, unreachable in
  untimed survival): its `day++` patch carries needs fields via merge-write
  untouched; the levy fires at the next *live* cycle dawn via the `needsDay`
  guard.
- **Never catch-up.** Probe day-jumps (`__rsw.survivalDay` setter `:5251`,
  stored-behind branch `:5907-5909`) restore stored meters as-is; real
  quit-before-dawn replays the same day (`:6070`), so no dawn is ever truly
  missed in normal play.

## 4. Quit / re-enter semantics

| Path | Meters | Haul food/water | Day/`needsDay` |
|---|---|---|---|
| Pause → resume (`:5988`) | unchanged (no writes) | unchanged | unchanged |
| Pause → quit-to-title (`:6008`) | **flush** (§8 D5) — same values | **flush** from `loot.inventory()` | unchanged; re-enter replays the day cycle from 0 (`:5872`) but meters/haul are NOT refilled/wiped — quit-refill exploit closed |
| Page reload mid-day | restored from store | restored from store | same-day; `emptied` locks re-applied (`:5906`) |
| Death → "Run day N again" (`:6105`) | restored (dawn-committed values; in S meters don't move intraday) | restored | same day; wallet −1 unchanged; no levy (`needsDay` already == day post-dawn, or < day pre-dawn → levy still due at upcoming dawn) |
| Reload at dawn | restored post-levy values | restored post-levy counts | `needsDay == day` → transaction guard blocks any re-run |
| Timer `finishSurvival` | carried via merge-write | carried | day+1 persisted; levy deferred to next live dawn (§3) |
| Corrupt store | defaults 80/80 after quarantine | defaults 0/0 | `day = raidDayNow()`; HUD toasts once (`Save data damaged — started fresh; copy kept`) |

`startRun`'s hard reset (`:5819-5820`) stays untouched: non-survival runs keep
80/80, and `startSurvivalMode` overwrites from the store *before* the first
`hud.setNeeds` (`:5933`) and `updateHud` (`:5851`) — no stale frame is shown.
Health/stamina reset 100 (`:5817-5818`) is retained on every path, death
included (existing forgiving semantics; starvation −10 is floored at 25 and
never persists).

## 5. HUD low-state + stamina caps

Current `setNeeds` (`web/survival_hud.js:371-380`) writes width + number only.
S adds a threshold class parallel to the clock's `sh-low` (`:353`):

- CSS after `:118`: `.sh-need.sh-low .sh-fill { background:#ff6a4d; }`
  `.sh-need.sh-low .sh-nv { color:#ff9a82; font-weight:800; }`
- `needRows[key]` gains the row element (`:297`); in `setNeeds`:
  `rowEl.classList.toggle('sh-low', n < 30)` (Low tier 1–29; Empty 0 is the
  same class + the `0` numeral + dawn deficit line + stamina cap — one class
  in S, per needs §3.2).
- Manual check surface already exists: `web/survival_hud_test.html:73,175`
  ("Low health and thirst" button).

Stamina caps (needs §2.3, transient — computed, never persisted): at the regen
site (`web/game.js:6185`) `cap = (hunger===0||thirst===0) ? 50 : (hunger<30||thirst<30) ? 80 : 100`;
regen becomes `Math.min(cap, state.stamina + 4*dt)`. No speed/ollie penalties.

## 6. Worked examples (arithmetic verified against §3 + faucet `scavenge.js:187-197`)

**Day 1, k7 clear (food1·water2 searched).** Start 80/80, haul f0·w0, `needsDay=0`.
Searches persist f/w via the extended `:4382` write (§8 D4). Dawn→Day2:
drain 60/50 → pay 1f+1w → **100/100**, haul **f0·w1**, one write
`{day:2, emptied:[], hunger:100, thirst:100, haulFood:0, haulWater:1, needsDay:2}`.
Reload that morning: restore-only → 100/100, f0·w1, no second transaction. ✓

**Day 1, k5 short clear (food0·water2 — node 6/food unreachable).** Dawn→Day2:
drain 60/50 → water-only pay → hunger **60** (no tier effect), thirst **100**,
haul f0·w1. Deficit line names it; next fridge fixes it. Known knife-edge
(§7 R5), consequence is a named deficit only — build wallet untouched.

**Day 5, perfect k10 every day (food1·water2/day; net water +2 searched −1 levy = +1/day):**

| Dawn into | Meters after | Haul after | `needsDay` |
|---|---|---|---|
| Day 2 | 100/100 | f0·w1 | 2 |
| Day 3 | 100/100 | f0·w2 | 3 |
| Day 4 | 100/100 | f0·w3 | 4 |
| Day 5 | 100/100 | f0·w4 | 5 |
| (Day 5 loot f1·w6) Day 6 | 100/100 | f0·w5 | 6 |

Water surplus grows +1/day unbounded (Day 14 ≈ w13) — no S sink; sanitizer cap
999 bounds corruption, not legit stockpiles (§7 R7). Food is exactly balanced:
deficit at anything below perfect clear.

**Zero-loot spiral:** dawns drain H 80→60→40→20→0 (Empty into Day 5),
T 80→50→20→0 (Empty into Day 4, Low warnings from T20/H20 a dawn earlier).
Worst case: stamina cap 50, health floored 25, still skates/searches; one paid
dawn recovers to H40·T50. Never kills, never soft-locks.

## 7. Top risks

- **R1 — Field-drop on first unrelated write (highest implementation risk).**
  The saver builds `next` from an explicit list (`:4320`); adding fields to the
  loader only (or vice versa) silently drops them on the very next search save
  (`:4382` fires per search). Mitigation: D1+D2 land together; proof includes
  search-then-reload (§9).
- **R2 — Reload-at-dawn double levy/credit (piecefuncs R3).** Closed iff (a)
  restore-only start, (b) one atomic dawn write including `needsDay`, (c)
  future yields join that same write (§3 step 5). Any second dawn-adjacent
  `saveSurvivalStore` reopens it.
- **R3 — Dawn save failure currently ignored.** `:6440` discards the return;
  `noteSaveOutcome(false)` (`:4334`) only lights the chip. Without the §3
  rollback, a quota/private-mode dawn applies an unpersisted levy — reload
  replays it (double-pay) or, later, double-credits yields.
- **R4 — Corrupt-store overwrite.** Today's loader defaults + next save
  destroys the only copy (worse than the wallet, which quarantines). Quarantine
  must run inside the loader, before the first save of the session (loader is
  first called at probe init `:5247`, before play).
- **R5 — Day-1 food knife-edge.** Node 6 is the only food node
  (`scavenge.js:191,196`); a cautious k5 first run guarantees a Day-2 food
  deficit. Mitigated by grace (60 = no penalty) + named deficit; owner knob is
  a faucet swap, out of S scope.
- **R6 — Multitab same-field LWW.** Merge-write fresh-read (`:4319`) handles
  disjoint fields; two tabs patching `hunger`/`haulFood` from stale snapshots
  can resurrect spent food (multitab doc `:81` HIGH row). Accepted in S;
  storage-event locking is the multitab spec's scope, not this one's.
- **R7 — Water surplus, no sink.** +1/day perfect-clear (§6), +2/day more once
  production ships. Needs a trade/levy overflow (L) *before* M3 production —
  decide before yields, not after stockpiles exist.
- **R8 — Downgrade irreversibility.** A pre-S build reading a post-S store
  ignores the new fields and its saver drops them (same as `objIndex` today).
  Ship D1–D5 together; do not A/B old/new builds against one profile.

## 8. Diff snippets (NOT applied — anchors at `93fc92e`, re-grep by symbol)

**D1 — Loader: sanitizers + quarantine + defaults** (`web/game.js:4299-4314`):

```js
function loadSurvivalStore() {
  let raw = null;
  try { raw = localStorage.getItem(SURV_KEY); } catch (e) { /* fall through */ }
  if (raw) {
    try {
      const p = JSON.parse(raw);
      if (p && p.version === 1 && Number.isFinite(p.day) && p.day >= 1) {
        const emptied = Array.isArray(p.emptied)
          ? [...new Set(p.emptied.filter(n => Number.isInteger(n) && n >= 0))] : [];
        return { version: 1, day: Math.round(p.day), emptied,
          lastReport: sanitizeSurvivalReport(p.lastReport),
          objIndex: sanitizeObjIndex(p.objIndex),
          hunger: sanitizeNeed(p.hunger), thirst: sanitizeNeed(p.thirst),
          haulFood: sanitizeHaulCount(p.haulFood), haulWater: sanitizeHaulCount(p.haulWater),
          needsDay: sanitizeNeedsDay(p.needsDay) };
      }
    } catch (e) { /* fall through to quarantine */ }
    // Corrupt/unknown-version/day-invalid: quarantine a copy (inventory pattern :4255-4256)
    try { localStorage.setItem(SURV_KEY + '.bak', raw); survivalStoreQuarantined = true; }
    catch (e) { /* quota: original still untouched */ }
  }
  return { version: 1, day: raidDayNow(), emptied: [], lastReport: null, objIndex: 0,
           hunger: 80, thirst: 80, haulFood: 0, haulWater: 0, needsDay: 0 };
}
```

**D2 — Saver: carry + patch the five fields** (`web/game.js:4318-4334`):

```js
const next = { version: 1, day: cur.day, emptied: cur.emptied, lastReport: cur.lastReport,
  objIndex: cur.objIndex, hunger: cur.hunger, thirst: cur.thirst,
  haulFood: cur.haulFood, haulWater: cur.haulWater, needsDay: cur.needsDay };
// …existing day/emptied/lastReport/objIndex branches unchanged, plus:
if ('hunger' in patch) next.hunger = sanitizeNeed(patch.hunger);
if ('thirst' in patch) next.thirst = sanitizeNeed(patch.thirst);
if ('haulFood' in patch) next.haulFood = sanitizeHaulCount(patch.haulFood);
if ('haulWater' in patch) next.haulWater = sanitizeHaulCount(patch.haulWater);
if ('needsDay' in patch) next.needsDay = sanitizeNeedsDay(patch.needsDay);
```

**D3 — Restore at survival start** (`web/game.js:5905-5935`: same-day branch
gains food/water; day-behind branch `:5908` needs no change — merge-write
carries the fields; HUD haul line stops hard-zeroing):

```js
if (storedSurv.day === survivalDay) {
  survival.loot.load({ inventory: { ...survival.loot.inventory(),
      food: storedSurv.haulFood, water: storedSurv.haulWater }, empty: storedSurv.emptied });
} else { // probe/day-behind: nodes refill, but stored food/water still restore
  // (else the D5 quit flush would overwrite them with the post-reset zeros)
  survival.loot.load({ inventory: { food: storedSurv.haulFood, water: storedSurv.haulWater }, empty: [] });
  saveSurvivalStore({ day: survivalDay, emptied: [] }); }
// after day finalization, before hud.setNeeds (:5933):
state.hunger = storedSurv.hunger; state.thirst = storedSurv.thirst;
if (survivalStoreQuarantined) survival.hud.toast('Save data damaged — started fresh; copy kept.', 4);
// :5935: hud.setHaul(survival.loot.inventory());  (was hard-zeroed object)
```

**D4 — Persist food/water on the search write** (`web/game.js:4382`):
post-transfer re-read already exists at `:4380` (`lastHaulSeen`), and
food/water are never transferred, so:

```js
if (hadDelta) saveSurvivalStore({ day: raidDayNow(), emptied: loot.serialize().empty,
  haulFood: lastHaulSeen.food || 0, haulWater: lastHaulSeen.water || 0 });
```

**D5 — Quit flush** (`web/game.js:5958-5968`, top of `stopSurvivalMode`;
guard makes the `startRun→stop` path a no-op since `state.survival` is
already false there, `:5804,5850`, while `quitToTitle` calls it still-true `:6014-6017`):

```js
if (state.survival && survival) saveSurvivalStore({
  hunger: state.hunger, thirst: state.thirst,
  haulFood: survival.loot.inventory().food || 0, haulWater: survival.loot.inventory().water || 0 });
```

**D6 — Dawn transaction** (`web/game.js:6436-6443` replaced; pure helper so the
proof bar can drive it headless without a browser):

```js
function dawnNeeds({ hunger, thirst, food, water }) {
  let h = Math.max(0, hunger - 20), t = Math.max(0, thirst - 30);
  const lines = [];
  if (food >= 1) { food -= 1; const before = h; h = Math.min(100, h + 40);
    lines.push(`Ate 1 food (hunger ${before}→${h})`); }
  else lines.push(`No food — hunger ${h}. Find a fridge.`);
  if (water >= 1) { water -= 1; const before = t; t = Math.min(100, t + 50);
    lines.push(`Drank 1 water (thirst ${before}→${t})`); }
  else lines.push(`No water — thirst ${t}. Find a fridge.`);
  return { hunger: h, thirst: t, food, water, lines, empty: h === 0 || t === 0 };
}
// at cycle dawn:
const newDay = survivalDay + 1;
const stored = loadSurvivalStore();               // single read (also serves :6454)
if (stored.needsDay !== newDay) {
  const inv = survival.loot.inventory();
  const r = dawnNeeds({ hunger: stored.hunger, thirst: stored.thirst, food: inv.food || 0, water: inv.water || 0 });
  // future yields credit r.food/r.water HERE, before the save (piecefuncs order)
  if (!saveSurvivalStore({ day: newDay, emptied: [], hunger: r.hunger, thirst: r.thirst,
        haulFood: r.food, haulWater: r.water, needsDay: newDay })) {
    survival.cycle = lenBefore - 1;                // rollback: retry ~1s later, nothing applied
    if (!dawnSaveWarned) { dawnSaveWarned = true; survival.hud.toast('Dawn not saved — storage unavailable', 4); }
  } else {
    dawnSaveWarned = false;
    survivalDay = newDay; state.hunger = r.hunger; state.thirst = r.thirst;
    if (r.empty) state.health = Math.max(25, state.health - 10);
    survival.loot.load({ inventory: { ...inv, food: r.food, water: r.water }, empty: [] });
    lastHaulSeen = null; /* …existing raid-flag/HUD steps; levy lines join the dawn intro/toast… */
  }
}
```

**D7 — HUD low class + stamina cap** (`web/survival_hud.js:118,297,371-380`;
`web/game.js:6185`): CSS/toggle/cap per §5.

## 9. Slice order

1. **S1 — Schema only (no behavior change).** D1+D2. Defaults (80/80/0/0/0)
   reproduce today exactly on every existing save. Gate: field-drop proof
   (search → `savedSurvivalStore` patch → reload → fields intact).
2. **S2 — Restore + persist-on-search + quit flush.** D3+D4+D5. Meters/haul
   survive quit/reload/death-re-enter; still no drain (bars static but now
   honest across sessions). Gate: quit-mid-day and death-re-enter tables (§4).
3. **S3 — Dawn transaction.** D6 (+ pure `dawnNeeds` helper). Single-write,
   save-verified rollback, `needsDay` guard. **Gate: no dawn yield (garden/
   collector) or eat/drink verb may ship before S3 merges** (piecefuncs
   condition 1) — yields then slot into D6 step 5 with no schema change.
4. **S4 — HUD low class + stamina caps + quarantine toast.** D7 + §2 flag
   toast. Cosmetic/state-display only; safe to land with S3.

Skipped: full-haul persistence (Option D, deferred to first fuel/parts verb),
continuous drain / eat-drink prompts (M, needs §5), multitab locking (R6,
multitab spec), water-overflow sink (R7, L — required *before* production M3).

## 10. Proof bar (acceptance for needs-S)

- **Sanitizer table (headless):** missing fields → 80/80/0/0/`needsDay` 0;
  `hunger:150→100`, `-5→0`, `"x"→80`, `12.6→13`; `haulFood:-1→0`, `2.7→3`,
  `1e9→999`; field-corrupt store keeps day/emptied/lastReport intact.
- **Quarantine:** raw = truncated JSON / `version:99` → `rsw.survival.v1.bak`
  byte-equals raw, loader returns defaults, loader performs no `setItem` on
  `SURV_KEY`; HUD toast fires once at survival start.
- **Dawn sim (`dawnNeeds` driven):** Day-1 k7 → 100/100 f0·w1; k5 → 60/100
  f0·w1; Day-5 perfect table (§6) exact at every dawn; zero-loot 5-dawn spiral
  reaches H0·T0 with health floored 25 and recovers to H40·T50 in one paid dawn;
  partial-pay cases (food-only, water-only) never block the other side.
- **Idempotence/persistence (probe):** reload *at* dawn → identical meters/
  haul/`needsDay`, no second drain; same-day death re-enter → no reset, no
  double levy; quit-to-title mid-day → re-enter restores exact pre-quit values
  (not 80, not wiped); search-then-reload preserves `haulFood/Water` **and**
  all five fields (R1 regression).
- **Save-failure dawn:** stub `localStorage.setItem` to throw for the dawn
  write → day, meters, haul, and node empties unchanged, cycle re-fires,
  "Not saved" chip + toast visible, zero console errors.
- **Phone (390×844):** dawn toast/intro levy lines readable; hunger/thirst bars
  visibly move at dawn and take the low class below 30; numbers match store
  (`__rsw.survivalStore()`); no console errors; ≥50 fps bar unchanged (no
  per-frame allocations added — HUD tick stays 200ms, `web/game.js:5546`).

Skipped: browser/phone verification and any code change (cloud/light brief);
no playtest of the k5 Day-1 deficit feel — owner knob R5, flagged not decided.

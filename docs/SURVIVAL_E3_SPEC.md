# Survival Phase E3 spec — persistence completion, day length, damage/rubble completion

Design only; no code. Inputs: `docs/SURVIVAL_E2_SPEC.md` (T1–T7, §0 variances,
§6 knobs), `docs/SURVIVAL_BALANCE.md` (faucet/sink numbers),
`docs/SURVIVAL_PHASE_E_SPEC.md` (E-D1…E-D6), `docs/SURVIVAL_DESIGN.md`, and the
**current on-disk E1+E2 code**, re-grepped 2026-12-14 (`web/game.js`,
`web/base.js`, `web/daynight.js`, `web/objectives.js`). Line refs are to that
shape; implementer re-greps every symbol (§5, E2 precedent).

## 0. E1+E2 as-found (variances — spec against these)

| # | Reality | vs E2 spec | E3 consequence |
|---|---|---|---|
| W1 | **T1 transfer ✓** (`syncHaulToInventory game.js:4081-4108`, decrement via empties-preserving `loot.load :4097`) and **T2 day-lock ✓** (`rsw.survival.v1 {day,emptied}` `:4035-4062`, persist on any haul delta `:4107`, restore after reset `:5547-5556`) | as spec'd | E3 extends this store; does not rebuild it |
| W2 | **T3 ✗** refunds still full cost (`baseRefundRemoved :4144-4160`, grant line `:4153`) | E2 §1.3 | E3 death/penalty math must not assume hp-scaled refunds; T3 remains owed (listed §5 dependency note) |
| W3 | **T4 ✗** steal still `min(2, largest)` (`stealFromWallet :4527-4541`, amt `:4532`) | E2 §1.4 | Actorized-steal warning (§3) depends on T4 landing first |
| W4 | **T5 ✗** `RAID_S = 3` const (`:4422`), `raidScaled` (`:4436`), `isRaidNight() = force \|\| day>=4` **nightly** (`:4428-4430`), interior shares unscaled (`interior() :4571-4577`), Golden text hardcodes "3 raiders, strength 90" (`:4603`) | E2 §2.1–2.4 | E3 raid-on-death (§1.2) is written cadence-agnostic (uses `isRaidNight()`), but raid-dodge value is highest while nightly-from-4 ships |
| W5 | **T6 ✗** `objectives.js` unchanged: position-only steps `{id,text,hint,x,y,radius}` (`objectives.js:16-36`), `update(dt, player)` no ctx (`:55`, called `game.js:6011`), static Day-1 chain (`game.js:6286-6312`), `reset()` per start (`:5537`), no `setSteps` call anywhere, no day-gating | E2 §5 T6 / Phase E §3.4 | Bike gate (§2) must key off the **store day**, not objectives; day-gated chains stay owed |
| W6 | **T7 ✗** `SURVIVAL_SECONDS = 240` (`:90`), skate forced at start (`:5511`) — but vehicle keys/buttons are **unguarded in survival**: keys 1–7 call `setVeh` directly (`:3757-3766`), `[data-v]` buttons likewise (`:3814-3815`), `setVeh` itself has no survival check (`:3711-3744`). A player can already take the bike (or a car) mid-survival-run on Day 1 | E2 §3 assumed force-lock | §2 spec includes closing this hole; it is a prerequisite, not polish |
| W7 | Death and timer-end are **the same path**: health≤0 (`:5770`) → `finishRun()` (`:5656-5665`) → `finishSurvival()` (`:5688-5716`) → day+1 persisted + emptied cleared (`:5695-5697`). The timer path resolves the raid first (`:5757-5760`); the death path does **not** | E2 §1.1 text assumed death = same-day re-enter, no refill | **Headline conflict (§6.1).** Death today = free day-skip + node refill + raid-dodge (see §1.2) |
| W8 | Dawn report is in-memory only: `lastRaidReport` (`:4421`, set `:4590-4591`), consumed+cleared at next dawn (`:5573-5577`). Reload between raid-resolve and next start loses it (shows "THE QUIET" `:5579-5584`) | Phase E §3.1 `lastReport` in store | §1.1 |
| W9 | Rubble: colliders skip hp≤0 (`:4249`), gate panel/leaf skip destroyed (`:4293`), hp≤0 persists clamped (`base.js:414-417`) ✓ — but `rebuildMeshes` (`base.js:281-314`) still draws destroyed pieces full-height merged | E2 §6/V6 flagged | §4 |
| W10 | Stale result text: `'Day 1 ends'` (`:5705`), `'Run day 1 again'` (`:5729`), win test hardcoded `stops >= 3` (`:5703`) despite `objectives.progress()` existing (`objectives.js:101-104`) | Phase E §3.4 proposed `progress()>=1` | E3a drive-by (§5), not a blocker |

## 1. Persistence completion

### 1.1 `lastReport` in `rsw.survival.v1` (additive, stays v1)

E2 §4 already reserved this: "E3 extends same key additively
(`lastReport` etc.); no bump needed" (`SURVIVAL_E2_SPEC.md:170`). Current shape
is written by `saveSurvivalStore(day, emptied)` (`game.js:4054-4062`) and read
by a **whitelist-rebuilding** loader (`:4039-4053`) — the loader drops unknown
fields today, so the field must be added in both places or it silently
vanishes (exactly the W8 bug pattern).

Spec:

- **Shape:** `{version:1, day, emptied:[…], lastReport: Report|null}` where
  `Report = {day, reason, lines:[str], damaged:[{index,type,label,amount,hp,maxHp,destroyed}], stolen:{res,amount}|null}`.
  This is precisely the object `resolveRaidNight` already builds
  (`:4590`, entries shaped at `:4485`) — plain JSON, no new types.
- **Write:** in `resolveRaidNight`, after `lastRaidReport = report` (`:4591`),
  merge-persist via the store helper (below). Persist whenever `res.ok`
  (including "no base pieces hit", `:4584` — a quiet raid night is still a
  report; today it also only displays if `lines.length` (`:5576`)).
- **Merge-write helper:** replace the 2-arg `saveSurvivalStore(day, emptied)`
  with a patch-style `saveSurvivalStore(patch)` that starts from the current
  in-memory/loaded store and overwrites only keys present in `patch`. Call
  sites to convert: haul-delta persist (`:4107` — must **not** clobber
  `lastReport`), day-mismatch clear (`:5555`), finish increment (`:5697`).
  Same try/catch + `noteSaveOutcome(false)` failure posture as today
  (`:4061`). Loader sanitizes `lastReport` defensively (array-of-strings
  clamp, damaged entries numeric-clamped, else `null`) — corrupt store →
  today's `{day: raidDayNow(), emptied: []}` fallback (`:4052`), never throws.
- **Consume-once at dawn:** in `startSurvivalMode`, replace the
  `lastRaidReport` read (`:5573-5577`) with: take `stored.lastReport`; display
  via existing `hud.intro` (`:5577` call shape) **only if**
  `report.day < survivalDay` (a genuinely past night) or the day advanced
  since it was written; then merge-write `lastReport: null`. If a same-day
  re-enter (death, §1.2) happens before the next dawn, **keep it stored** —
  reloading or re-entering must neither lose nor prematurely show it.
  In-memory `lastRaidReport` (`:4421`) remains as the same-session fast path
  but is no longer authoritative; simplest correct implementation: drop the
  in-memory variable entirely and read the store at dawn (one `localStorage`
  read per dawn is free).
- **Proof:** force raid (`__rsw.runRaidNow :4930`) → reload page → start
  survival → identical dawn report lines; second dawn (no new raid) shows
  "THE QUIET"; quit-to-title loop between resolve and dawn preserves it.

### 1.2 Death semantics — decision point (owner knob E-D2, resolves Phase E §6.4)

Current code (W7) is Option A below. E2 §1.1 assumed Option B. Phase E §3.2
recommended Option C. All three spec'd; one recommendation at the end.

| | **A. Death = timer-end (shipped)** | **B. Death = same-day re-enter** | **C. Death = day+1 with penalty (Phase E §3.2)** |
|---|---|---|---|
| Day counter | +1 (`:5695`) | unchanged | +1 |
| Node refill | yes (`saveSurvivalStore(day+1, [])` `:5697`) | **no** — stored `emptied` re-applied (`:5552-5553`, already landed T2) | yes |
| Raid on raid night if you die before nightfall | **never resolves** — death path `:5770` skips the resolve at `:5757` | still pending; resolves at the re-entered day's nightfall | resolves at death (spec add-on) |
| Wallet | converted gains kept (transfer is live, `:4093`) | kept | kept − penalty |
| Unconverted haul | lost (reset `:5534` next start) | lost | lost (−1 food-equiv. in design terms; code wallet has no food — see below) |
| Spawn next start | entrance (`placePlayer :5506`) | entrance (or site, knob) | site centre (Phase E §3.2) |

**Consequences, quantified from the balance doc:**

- **A reopens both degenerates T2 closed.** (i) *Raid-dodge:* on a raid
  night, die (13 bails × −8 hp, `bail() :5097`) at p≈0.9 → no raid damage,
  ever, if repeated — the base is simply never attacked. With today's
  nightly-from-4 cadence (W4) that is every night from Day 4. (ii) *Death-
  farm:* search k10 (+3w·4c·3m converted live) → die → refill → repeat,
  ~100 s/cycle, unbounded wallet, days advancing without nights survived.
  A's only virtue: no death-spiral (death costs nothing but haul).
- **B closes both.** Day-lock (T2, landed) means re-entering the same day
  yields only un-emptied nodes; the raid is postponed, not dodged (it
  resolves at the re-entered day's timer-0, `:5757`). Death-spiral risk is
  theoretical here: health only drains −8/bail (`:5097`), so dying is
  deliberate or earned by play; a player who cannot survive the day can
  always stand still until timer-0 (nothing else drains health) and advance.
  B's weakness: raw B death cost ≈ unconverted haul only (food/water/fuel/
  parts — no wallet use until E-D6), so death is cheap *positioning*
  (respawn at entrance, fresh 240 s). Mitigations below.
- **C** (day+1, refill, −1 wallet unit, wake at base) keeps A's farm
  arithmetic net-positive: k10 death-cycle nets +10 units −1 penalty = +9
  per cycle vs surviving the day legally. It bounds the farm only via raid
  resolution on death (damage/repair sink ≈5w1m per raid night vs 3-day
  income 9w3c3m at k7, balance §2.4) — i.e. C is "playing days fast", not
  farming. C also inherits A's cadence acceleration: death-days count
  toward raid nights (night 4 arrives after 3 deaths added nothing).

**Recommendation: B+, ship in E3a.** B plus two add-ons that close its
weaknesses without importing A's farm:

1. **Death penalty −1 from the largest wallet stock** (floor 0; only if
   wallet total >0), stolen through the same save-verified path as
   `stealFromWallet` (`:4534-4538`). Largest-stock (not wood, not cloth):
   at k7 the faucet is +3w1c1m/day, so −1 cloth = an entire day's cloth
   (bedroll 4c = 4 k7-days, balance §2.3) — a spiral-flavoured tax — while
   −1 from largest hits the surplus stock (~5% of a kit wallet of 18 units,
   balance §1.3). Repeated deaths are bounded by the day-lock: after the
   nodes are emptied a death-cycle yields 0 and costs 1.
2. **Raid resolves on death if it is a raid night and p ≥ 0.75** (i.e. the
   Dusk telegraph has fired, `raidTelegraphTick :4608`): call
   `resolveRaidNight('death')` before the death handling, persisting the
   report per §1.1. Before Dusk, death merely postpones the raid to the
   re-entered day's nightfall (B semantics) — dying at noon to a raid that
   hasn't been telegraphed shouldn't be punished as a dodge, and can't be
   one (nodes stay locked).

Implementation shape (E3a): split `finishRun()` (`:5656`) into
`finishRun(reason)` with `reason ∈ {timer, death}` at the two call sites
(`:5761`, `:5770`); death branches to a new `finishSurvivalDeath()` that
does **not** advance the day, does **not** clear `emptied`, applies the
penalty, and shows a distinct death banner (today's result text is
stops-based only, `:5703-5708` — death is currently indistinguishable,
W7/Phase E §3.1). Timer path unchanged. Owner knob if rejected: A-with-
raid-resolve-on-death is the minimum acceptable variant (closes dodge,
keeps farm-by-death; not recommended).

## 2. Day length (T7) — 240 s Day 1 → 120 s Day 2+, bike-gated

### 2.1 Recommendation and gate

Adopt E2 §3 verbatim: **Day 1 = 240 s; Day 2+ = 120 s only in the same
change that allows the bike in survival from Day 2; if the bike gate slips,
hold 240 s. Never 120 s skate-only.** The day counter prerequisite E2 cited
("ideally lands with E3's counter", E2 §3) is now met — T2 persisted the day
(W1) — so E3b keys length off `raidDayNow()` (`:4424-4427`), no bridge
dependency remains.

Quantified starvation at 120 s skate-only (balance §1.1/2.3, E2 §3): route
817 m; skate `maxV 8` (`:181`) = 102 s pure riding + 10×1.2 s searches
(`scavenge.js:42`) + detours ≈ 130–150 s for k10 — **misses 120 s**; clears
regress to k6–k7, and cloth is 1/day until node 8 (duffel i=3 → 1 meds;
i=8 → 3 meds): bedroll (4c) = 4 days, water_collector (3c) = 3 days of
cloth faucet vs 1 day at k10's 4c/day. With bike (`maxV 11`, `:183`) k10
≈100 s fits 120 s. Secondary break: Dusk→night repair window halves
60 s→30 s (p 0.75→1.0) — at-site repair must be reachable in 30 s (E2 §3;
build-in-survival-at-site already shipped).

### 2.2 What must land first (sequence within E3b)

1. **Close the vehicle hole (W6):** survival-aware `setVeh` gate — in
   survival allow `skate` always, `bike` iff `raidDayNow() >= 2`, refuse
   everything else (toast "Bikes unlock on Day 2" / "Vehicles locked in
   survival" for cars); disable/hide non-allowed `[data-v]` buttons in
   survival, and guard the key handlers (`:3757-3766`) by routing them
   through the same gate. `startRun`'s force-skate (`:5511`) becomes
   `setVeh(day>=2 && wasBike ? 'bike' : 'skate')` in survival. Note the
   design conflict: bike "day 2" (`SURVIVAL_DESIGN.md:192`, ten-day curve
   `:200`) vs "day-5 unlock" (`:145`). The balance model assumes Day-2
   bike (balance §3 progression); day-5 would strand Days 2–4 at 240 s
   or starve them at 120 s. **Recommend Day 2; owner confirms** (§6).
2. **`dayLengthFor(day)`** = `day <= 1 ? 240 : 120`, stored in a shell var
   (`survivalDayLength`) set when the dawn day is finalized in
   `startSurvivalMode` (`:5542-5556`).
3. **Objectives day-gating is NOT a prerequisite.** `objectives.js` has no
   day concept (W5) and the chain is a static Day-1 tutorial
   (`:6286-6312`); bike unlock keys off the store day directly. A
   "take the bike" objective step is optional polish via T6 later.

### 2.3 Exact `SURVIVAL_SECONDS` consumers to change (re-grepped)

| Site | Use | Change |
|---|---|---|
| `game.js:90` | `const SURVIVAL_SECONDS = 240` (comment intent at `:87-89`: "Later days … return to 2:00") | keep as `DAY1_SECONDS` or replace const with `dayLengthFor()`; delete hardcode |
| `:5474` | `state.time = isSurvival ? SURVIVAL_SECONDS : RUN_SECONDS` in `startRun` | use `dayLengthFor(raidDayNow())` — **ordering trap:** `startRun` sets the clock (`:5474`) *before* `startSurvivalMode` finalizes the day (`:5512`, `:5542-5556`); either compute from `raidDayNow()` here (store/probe-aware, correct) or move the assignment into `startSurvivalMode` after `:5556`. Do not read `survivalDay` var here (stale by one dawn) |
| `:5565` | `hud.setClock(SURVIVAL_SECONDS)` | same var |
| `:5747` | wall-clock recompute `SURVIVAL_SECONDS - elapsed` | same var (must match `:5474` or the clock jumps at first frame) |
| `:6012` | `day01 = 1 - state.time / SURVIVAL_SECONDS` | same var; `daynight.js` itself is progress-only (`setProgress :127-134`, phases `:3`) — **no daynight change**; telegraph crossings (`:6013-6014`) follow automatically, windows halve in seconds (noted §2.1) |

Proof: Day 1 dawn → clock 4:00, bike key refused; probe `survivalDay=2`
→ dawn clock 2:00, bike key accepted, timed k10 ride fits budget
(probe ride or timing assertion per E2 T7); Day 3+ unchanged; telegraphs
fire at p0.5/0.75 of 120 s (60 s/30 s remaining).

## 3. Damage source completion — raider actors?

**Recommendation: stay abstract for E3/beta.** The E1 abstraction already
delivers the full contract Phase E spec'd: allocation priorities
(`resolveRaidNight :4547-4596`), per-piece damage table (`RAID_DMG :4423`),
steal, telegraphs, dawn report. Phase E explicitly scoped actors out
(non-goals) and E2 V1 accepted the round-trip mechanism at raid
granularity. Actorized raiders are an AI/animation/scope project with no
balance need — nothing in the balance doc requires per-hit damage to
change any number. Gate actors on a post-E3 phase owned by whichever
workspace ships them; E3 only records the integration contract so their
work plugs in without redesign:

- **Call contract (already shaped):** `applyDamage(index, amount)`
  (`:4518-4523`) wraps the batched `applyBaseDamage` (`:4463-4514`), which
  aggregates duplicate indices (`:4465-4471`), clamps hp 0..max
  (`:4483`), reverts whole-batch on save failure (D6, `:4489-4506`), and
  rebuilds colliders (`:4507`). **Per-hit direct calls are not viable:**
  each round-trip is 2× `serialize()` (`:4474,4476`) + `load()` (full
  `rebuildMeshes` + colliders) + `save()` — at actor hit rates (design:
  steal/attack every 1.5 s per raider) that is multiple full rebuilds/sec
  on the phone. Actor integration spec: actors **enqueue**
  `{index, amount}` into a shell pending list; the survival frame flushes
  once per tick (≤1×/frame) through the existing aggregation. No
  `base.js` API change needed for actor v1; a module `setPieceHp` (E2 V1
  revisit) becomes necessary only if profiling the flush shows cost —
  trigger defined, not pre-built.
- **Telegraph variants if actors ship:** Golden text (`:4603`, today
  hardcoded "3 raiders, strength 90" — T5-dynamized later) becomes a live
  spawn count; Dusk per-piece hp list (`:4613-4620`) unchanged; Night
  gains per-hit feedback (banner channel exists, `raidSay :4451-4457`)
  and the worst-piece marker ring from Phase E §2.4 (not implemented —
  raid visuals today are banner/toast/objective only, `:4437-4625`).
  All shell-side; no contract change.
- **Breach paths if actors ship:** targeting must reproduce the abstract
  priorities or every balance number moves: closed gate absorbs first
  (`:4552,4557`), breach spills fence→stash (`:4563-4570`), interior
  scaled by defense factor (`:4568`), open gate = no gate damage and
  walk-in (collider skip `:4250` is the same fact from the player side).
  On `destroyed:true` in an applied entry (`:4485`) actors re-evaluate
  targets — the collider rebuild already removed that piece (`:4249`).
- **Steal warning:** actor-per-item steal (design 1 item/1.5 s) bypassing
  `stealFromWallet` would drain the wallet far past the abstract 2/night.
  Actors must steal through that function — and E2 T4's cap formula
  (`min(2, ⌊largest/2⌋, ⌊total/10⌋)`, E2 §1.4) must land first (W3), or
  the cap is per-event meaningless at actor rates.

## 4. Rubble state — minimal read within draw budget

Today destroyed pieces: no collider (`:4249`), no gate panel/leaf
(`:4293`), hp persisted (`base.js:416`) — but merged meshes draw them
full-height (`base.js:288-303` iterates all pieces, hp ignored).

Options, with draw-call math (current budget: ≤5 merged meshes, one per
material in use — `base.js:57-65` palette, `:305-312` grouping,
`getDrawCalls() :671`; piece cap 64, `:50`):

| Option | Draw calls | Verdict |
|---|---|---|
| Per-piece meshes (break the merge) | per piece × materials used (fence 1 … campfire 4, `base.js:70-129` builders): worst 64 pieces ≈ 64–256 draws | **Reject** — breaks the ≤5 budget Phase E made a non-goal; phone cost |
| Shell-side: module skips destroyed, shell draws a sunk box per destroyed piece (gate-visual precedent `:4273-4322`) | intact ≤5 + 1/destroyed piece (≤64 worst, typically raid-scale ≤4) | Viable but unbounded worst-case; needs a draw cap policy |
| **Second merged rubble set: destroyed pieces partitioned in `rebuildMeshes` into their own by-material maps, geometry Y-squashed** | intact ≤5 + rubble ≤5 (only materials present among destroyed) = **≤10 total** | **Recommend** |
| Vertex-color tint on the single merged set | ≤5 (unchanged count) | Weaker read (silhouette unchanged); requires `vertexColors` material change at `:250` — more invasive than squash for a worse result |

**Spec (E3c, [BASE] lane):** in `rebuildMeshes` (`base.js:281-314`), route
pieces with `hp <= 0` into a parallel `rubbleByMat` map; for those parts
apply a local Y-squash (scale 1, **0.3**, 1) to the part geometry —
part origins are at ground level (`pos` baseUp, `base.js:67-69`), so
scaling local Y before the rotation/translation at `:297-302` stubs the
piece to ~30% height (Y-scale commutes with the Y-rotation, order-safe).
Same materials (`:250`), same merge/concat path (`:305-312`), merged into
its own ≤5 meshes named `base-rubble-<mat>`. Update `getDrawCalls()`
(`:671`) to count both sets; new budget **≤10** (owner knob, §6).
Gate posts squash with the rest; the shell panel/leaf are already skipped
for destroyed gates (`game.js:4293`) so no double handling. Low pieces
(bedroll h 0.25, garden 0.35, campfire 0.5 — `base_pieces.json:4-11`)
read as rubble weakly when squashed — accepted for the minimal spec
(they're already ground-hugging; repair targeting is unchanged:
selection is hp-agnostic, `selectAt base.js:494-496`, and
`repairSelectedPiece game.js:4366-4399` restores max hp regardless of
current hp). Damaged-but-alive pieces keep full height (proportional
squash/tint deferred, knob §6). Proof: probe-destroy a fence and a gate
(`__rsw.applyDamage :4928`) → rubble mesh bbox height ≤0.4 m, collider
gone (already true), `getDrawCalls() ≤ 10` with intact+rubble present,
repair (`__rsw.repairSelectedPiece :4926`) → full height + collider back,
reload → still rubble (hp clamp `base.js:416` ✓), 0 console errors at
390×844.

## 5. Phased tasks

Order: **E3a → E3b** (day-length keys off the store day and death-day
semantics change what "day" means at dawn; E2 §3 sequence agrees).
**E3c independent** ([BASE] lane, may parallel E3a). E2's unlanded
T3/T4/T5/T6 (W2–W5) are dependencies to re-check at implementation time,
not silently absorbed: T5 changes raid cadence under E3a's raid-on-death;
T4 gates any future actor steal; T3/T6 are orthogonal.

| # | Task | Site (re-grep) | Proof (headless 390×844) |
|---|---|---|---|
| E3a-1 | Store merge-write + `lastReport` persist/consume (§1.1) | `game.js:4039-4062,4107,4559-4591,5555,5573-5577,5697` | Raid force-resolve → reload → dawn report identical; shown once; same-day re-enter keeps it stored |
| E3a-2 | `finishRun(reason)` split; death = B+ (§1.2): no day advance, no refill, −1 largest-stock penalty (save-verified as `:4535-4538`), raid resolves on death iff raid night ∧ p≥0.75, distinct death banner | `:5656-5716,5757-5770,5695-5708`; apply penalty beside `stealFromWallet :4527` mechanics | Die p0.5 Day 2 → restart Day 2, emptied nodes still empty, wallet −1 largest, day unchanged; die p0.9 raid night → raid damage applied once + report persisted; timer-end unchanged (day+1, refill) |
| E3a-3 | Drive-by stale text (W10): `'Day ' + survivalDay + ' ends'`, again-btn day number, win test via `objectives.progress()` | `:5703-5708,5729` | Day-3 finish screen shows Day 3; chain-complete via progress()=1 |
| E3b-1 | Survival vehicle gate: `setVeh` guard + key/button routing (W6) | `:3711-3744,3757-3766,3814-3815,5511` | Day 1: keys 2–7 refused with toast, HUD unchanged; Day 2: bike accepted, cars refused |
| E3b-2 | `dayLengthFor` + consumer sweep (§2.3 table) | `:90,5474,5565,5747,6012` | Day 1 clock 4:00; probe Day 2 → 2:00, k10 bike clear in budget; telegraphs at 60 s/30 s remaining |
| E3c-1 | Rubble merged set + Y-squash 0.3, `getDrawCalls` ≤10 (§4) | `base.js:57-65,250,281-314,671` | Destroy fence+gate → stub heights, draws ≤10, repair restores, reload persists rubble |
| E3c-2 | Actor contract note only (§3): enqueue-flush documented at `applyDamage` site; **abstract stays** | `game.js:4463-4523` comment block | Multiple probe `applyDamage` same piece aggregates to one load (existing Map `:4465`); no behavior change |

## 6. Conflicts vs E1/E2 specs + owner knobs remaining

**Conflicts (code/spec divergences E3 inherits):**

1. **Death semantics:** E2 §1.1 text (death = same-day, no refill) vs
   shipped code (death = day+1 + refill, W7) vs Phase E §3.2 (day+1 +
   penalty + wake-at-base). Three-way conflict; §1.2 recommends B+ and
   E3a-2 implements the pick. Until E3a lands, the shipped behavior is
   the raid-dodge/farm of §1.2-A.
2. **E2 T3–T7 unlanded** (W2–W6): full refunds, uncapped steal,
   S=3/nightly raids, position-only objectives, 240 s + unguarded
   vehicles. Any E3 proof that implicitly assumes them (cadence, steal
   caps, Day-2 chains) must re-check at implementation time.
3. **E1 §2.6 module `applyDamage` API** vs shipped shell round-trip
   wrapper (`game.js:4463-4523`, E2 V1 accepted). §3 keeps the wrapper
   and defines the en
...[truncated 852 chars]
# Objectives day-gating spec — objective-linked vehicle unlocks (design only)

Scope: add an objective-linked gate **on top of** the shipped T6 day gates.
No code in this spec; every line ref re-grepped 2026-12-14 against the tree
with T6 landed (`web/game.js:3797-3839`). Inputs: `web/objectives.js`,
`web/game.js` integration points, `docs/SURVIVAL_DESIGN.md`,
`docs/SURVIVAL_E3_SPEC.md` §2, `docs/SURVIVAL_BALANCE.md`.

## 1. Current state

### 1.1 Objective chain as coded

| Step | id / trigger (`objectives.js:55-91`) | HUD surface |
|---|---|---|
| 1 sign | `sign` (1536,−2430) r16 (`game.js:6731-6733`) | `setObjective(step.text)` on change (`:6744`) |
| 2 strip | `strip` (2255,−2655) r45 (`:6734-6736`) | hint toast on index change (`:6745-6748`) |
| 3 hall | `hall` (2318,−2568) r24 (`:6737-6739`) | `onComplete` toast (`:6750-6754`) |

- Module is pure/position-only: completes when player enters current step
  radius (`objectives.js:64-82`); `stepIndex()` `:97-99`, `progress()` `:101-104`.
- Shell drives it per frame in survival only (`game.js:6288`); HUD objective
  line falls back to swarm text when chain done (`:5441-5446`).
- **Persistence today: none.** Index is a module closure (`objectives.js:12`),
  `reset()` per survival start (`game.js:5761`, `objectives.js:106-110`);
  the store carries only `{version,day,emptied,lastReport}` (`game.js:4209`).
  Cycle dawn does not reset (no reset at `:6296-6322`) — progress survives
  dawn within a session, dies on restart/death-re-enter/quit.
- Result screens read `stepIndex()`/`progress()` live (`:5943-5945`, `:5981`).

### 1.2 Vehicle unlocks as built (T6, day gates only)

- Table `SURVIVAL_VEH_UNLOCK_DAY` (`game.js:3806-3813`): skate/longboard 1,
  bike/ebike 2, car/police/taxi/atv 5, pickup/farm 7, suv/trail 8.
- Single gate `survivalVehBlock(type)` (`:3814-3819`): null outside survival
  (`:3815`), else refuses while `raidDayNow() < unlock` (`:4617-4620`, store
  day via `rsw.survival.v1` `:4167,4200-4234`). Refusal copy today:
  `"<Name> unlocks on Day <n>."` (`:3818`), dual toast (`:3820-3829`).
- All entry points funnel through it: keys 1–5/numpad (`:3889-3898`), pause
  buttons (`:3947`), `setVeh` guard (`:3841-3842`); button dimming via
  `syncVehButtons()` (`:3832-3839`, refusal text in `title` `:3836`), called
  at start (`:5781`), exit (`:5832`), cycle dawn (`:6310`). Start-of-run
  fallback to skate when locked (`:5730-5732`).

### 1.3 Where an objective-linked gate hooks (owner per edit)

| Hook | Site | Owner |
|---|---|---|
| Gate logic + copy | `survivalVehBlock` body (`game.js:3814-3819`) — reads `survival.objectives.stepIndex()` shell-side via `__rsw.survival` (`:6760`) | **ours (game.js)** |
| Re-dim on step change | `onUpdate`/`onComplete` callbacks (`game.js:6741-6754`) → call `syncVehButtons()` | **ours (game.js)** |
| Save progress | same `onUpdate` index-change site (`:6745`) → `saveSurvivalStore({objIndex})` | **ours (game.js)** |
| Restore at start | after `objectives.reset()` (`game.js:5761`) in `startSurvivalMode` | **ours (game.js)** — replay via existing `update(0,{x,y})` (`objectives.js:55`) over a shell-retained steps copy; no module edit needed |
| Optional cleanup | `objectives.js: restore(n)` API (3 lines) replacing replay | objectives lane (T6b owner), fast-follow only, not required |

`objectives.js` needs **no** edit for this feature: `stepIndex()`/`current()`
already expose everything the gate reads, and `update()` replay restores
index through the public API (shell steps are the constants at `:6730-6740`,
all valid per `objectives.js:24-25`).

## 2. Design

### 2.1 Recommended rule table

Design basis: vehicles are day-gated in `SURVIVAL_DESIGN.md:192` ("bike day 2;
sedan day 5; pickup day 7; SUV day 8. Cars need fuel and roads.") and the
ten-day curve (`:200-208`). No design text ties vehicles to objectives; the
objective link below is an early-unlock reward layer, day path unchanged.

| Type (variants follow category, as built `:3806-3813`) | Day | Objective link (recommended) | Effective unlock |
|---|---|---|---|
| skate, longboard | 1 | none | always |
| **bike, ebike** | **2** | **OR early: chain complete (`stepIndex>=3`)** | Day 2, or earlier on chain completion |
| car, police, taxi, atv | 5 | none (day-only) | Day 5 |
| pickup, farm | 7 | none (day-only) | Day 7 |
| suv, trail | 8 | none (day-only) | Day 8 |

Owner knob per type (one table in game.js, next to `:3806`):
`mode ∈ {day-only, or-complete, and-step(k)}`, default bike=`or-complete`,
others=`day-only`. `and-step(k)` is specified (§3) but **not recommended**
for bike; if the owner picks it, the §5 companion change is mandatory.

### 2.2 Refusal copy (extends T6 patterns, `game.js:3818,3823-3824,3836`)

- Day path pending, chain incomplete (bike, Day 1):
  `Bicycle unlocks on Day 2 — or reach Town Hall today.`
- `and-step` variant, day met but step pending:
  `Bicycle unlocks when you reach the US-72 strip.`
- Cars/everything else: unchanged `"<Name> unlocks on Day <n>."`
- Same string feeds toast (dual channel `:3823-3824`) and button `title`
  (`:3836`) automatically via the existing `survivalVehBlock` return.
- HUD hint: objective line already narrates the chain (`:5444-5446`); add
  nothing. Optional dawn-intro line when bike early-unlocks:
  streak toast at completion site (`:6753` pattern), e.g.
  `Town Hall reached. The bike is yours — survive the swarm.`

### 2.3 Persistence (prerequisite — today in-memory only, §1.1)

- New additive field `objIndex` (int, clamped 0..3) on existing
  `rsw.survival.v1` (version stays 1; precedent: `lastReport` `:4170-4171`).
  Must touch **both** whitelist sites or it silently vanishes (E3 §1.1
  warning): loader return (`:4209`) and merge-write defaults (`:4220-4228`),
  with clamp sanitize beside `sanitizeSurvivalReport` (`:4173`).
- Save: in `onUpdate` index-change branch (`:6745`), including completion
  (final emit carries `index=3`, `objectives.js:68-74` → `game.js:6741`).
- Restore: in `startSurvivalMode` immediately after `reset()` (`:5761`):
  replay `update(0, stepPos)` for steps `0..objIndex-1` from the shell steps
  copy, with a restoring flag muting toasts/`onComplete` (`:6741-6754`) and
  `survival.lastObjective` preset to the restored index (else the hint toast
  at `:6747` re-fires). Ordering note: `startRun`'s gate read (`:5730`) runs
  before restore; invariant "store index == last in-memory index" (saved on
  every change) keeps that read correct.
- Migration: absent/corrupt field → 0 (chain restarts once; `day`/`emptied`/
  `lastReport` untouched). Death (B+, `:5960-5999`) writes nothing → progress
  survives same-day re-enter by construction.

## 3. Anti-softlock analysis

Chain geometry (scene frame): spawn `ENTRANCE` (1500,−2405)
(`entrance.js:19`) → sign (1536,−2430) ≈44 m → strip (2255,−2655) ≈795 m →
hall (2318,−2568) ≈107 m; total ≈946 m. Skate `maxV 8`, accel 3.2
(`game.js:187`) → pure riding ≈118 s, realistically 130–160 s with
accel/stops/searches.

- **Day 1 (240 s, `game.js:90-95`):** chain fits with ≥80 s spare. No lock.
- **Day 2+ (120 s, `:91`):** pure riding alone ≈118 s; E3 §2.1 quantifies
  skate-only k10 at 130–150 s vs the 120 s clock and rules "Never 120 s
  skate-only" (`SURVIVAL_E3_SPEC.md:146-148,150-156`); balance assumes the
  Day-2 bike for k10/cloth (`SURVIVAL_BALANCE.md:10-14,139-140,156`).
  → An `and-step`/`and-complete` bike gate would strand Day 2 at skate in
  120 s cycles. With §2.3 persistence it is a **delay, not a hard lock**
  (banked steps persist; completes Day 3 at latest), but it breaks the
  balance model's Day-2 economy. **Verdict: rejected for bike.**
- **Recommended OR rule softlock verdict: none.** The day condition alone
  always opens the bike on Day 2 regardless of objective state; the chain
  can only accelerate it. Cars stay day-only (§2.1), so no objective state
  can block any vehicle past its design day.
- **Death loop:** B+ death (`game.js:5960-5999`) is same-day, −1 largest
  stock, no day advance; under §2.3 the banked `objIndex` is untouched by
  death, so dying at the strip never un-banks the step (radius check
  `objectives.js:64` already fired). No revive/reset mechanic needed;
  standing to cycle dawn advances the day (`SURVIVAL_E3_SPEC.md:96-98`).
- **Quit-to-title:** progress saved per step (§2.3) → restored on re-enter;
  no faucet attaches to steps, so no farm (contrast balance §4.1 node farm).
- **Free skate / timed skate:** `survivalVehBlock` returns null when
  `!state.survival` (`game.js:3815`) → unaffected by construction.

## 4. Implementation plan (game.js-only, ordered)

| # | Task (site) | Headless proof (390×844) |
|---|---|---|
| G1 | Store `objIndex`: loader (`:4209`), merge-write (`:4220-4228`), clamp (`:4173` beside) | Seed store variants (valid/absent/corrupt/huge) → reload → day/emptied/lastReport intact, `objIndex` clamped 0..3 |
| G2 | Save on step change (`:6745` `onUpdate` branch) | Teleport through sign step → store `objIndex=1`; reload page → restored index 1, current=strip |
| G3 | Restore at start (`:5761` replay + mute flag) | `objIndex=2` → start → current=hall, zero replay toasts; `objIndex=3` → current null, objective line = swarm fallback (`:5444-5446`), `onComplete` muted |
| G4 | Gate extension (`:3814-3819`: bike `or-complete`, copy §2.2; `syncVehButtons()` from `:6741-6754`) | Matrix: Day1+incomplete bike refused (new copy, dim+title); Day1+complete bike **accepted**; Day2+incomplete bike accepted (day path); sedan Day1–4 refused / Day5 accepted; pickup Day6/7, SUV Day7/8 boundary checks |
| G5 | Knob table beside `:3806` (`mode` per type, defaults §2.1) + death/quit regression | Die after strip step (B+) → re-enter same day, `objIndex` preserved, bike state consistent; quit mid-run → reload → progress restored; free skate: all vehicles accepted Day-agnostic |

Optional O1 (objectives lane, not ours): `restore(n)` in `objectives.js`
replacing G3 replay; game.js swaps one call site. No other module change.

## 5. Conflicts vs SURVIVAL_DESIGN text (owner to confirm)

1. Bike day: design stray "day-5 unlock" (`:145`) vs Day 2 (`:192`, curve
   `:200`) — already resolved to Day 2 in code (`game.js:3797-3799`) and in
   E3 §2.2; this spec keeps Day 2. The Day-1 early-unlock (chain complete)
   is new vs design's Day-1 "Learn search and return" (`:199`) — knob
   `mode=day-only` removes it if unwanted.
2. Pickup day: vehicles row Day 7 (`:192`) vs curve Day 8 "Pickup, SUV"
   (`:206`) — code follows `:192` (`game.js:3810`); spec keeps, owner knob.
3. Design gates cars on fuel/roads (`:192-193`); shipped + spec gates are
   day/objective only — fuel gating remains unbuilt design text, not regressed.
4. Design death (`:223-225`: wake at base, lose backpack + a food day) vs
   shipped B+ same-day re-enter (`game.js:5960-5999`) — spec builds on
   shipped semantics; reverting to design death would need §2.3 re-check
   (progress persistence still holds either way).
5. E3 §2.2-3 placed bike gating on store day alone with objective steps as
   "optional polish" — this spec is that polish, day path primary (§3).

Skipped: new objective steps for cars (no design basis; knob reserved),
fuel-gating, and any `objectives.js` edit (replay-restore covers it).
Risk: replay-restore depends on shell steps staying identical to the
module's normalized list — keep the single steps constant as sole source.

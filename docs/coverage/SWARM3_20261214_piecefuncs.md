# SWARM3 20261214 — Base piece function design (inert-piece verbs)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified:
`git rev-parse --short HEAD` = `93fc92e`, boss batch1). Cloud/light: no
code, no browser. Sources: `web/base.js`, `web/game.js` targeted,
`web/scavenge.js:41,187-196`, `data/game/base_pieces.json:4-11`, siblings
`SWARM3_20261214_{baseprog,needs,garden,safehouse,endless,lockup,repairflow}.md`,
`docs/SURVIVAL_DESIGN.md:168-174,254-297`. **Code governs where docs are stale.**

## Verdict

**CONDITIONAL GO — every inert piece gets a verb from an already-specced
sibling system; no new currency, item, or save shape beyond two additive
shell stores.** Six of eight pieces are inert raid sponges today (§1);
fence/gate already function. The verbs below adopt, unchanged: needs dawn
levy (needs §2), garden/collector dawn yields (garden §2), Safehouse gate
at the campfire (safehouse §2), bedroll wake-point (baseprog S3 / safehouse
§2), workbench-gated Mk2 (endless M2), design's 20-slot stash
(`SURVIVAL_DESIGN.md:256`, reinterpreted as 20 reserved wallet units).
Conditions, in load-bearing order: (1) needs-S persistence + dawn levy
ships **before** any dawn yield or eat verb — without it credit is wiped
on reload or farmable by reload-at-dawn; (2) Safehouse placement lock
ships **with or before** production, and the bedroll wake ships **with**
the gate — a gate that unlocks three inert pieces is the Day-1 palette
problem renamed (safehouse Risk 3); (3) the `firstOf` raid targeting
exploit (§4 R1) is accepted in S/M and fixed in L, stated openly.

## Glossary (6)

| Term | Meaning |
|---|---|
| Dawn levy | Once-per-day-number transaction at cycle dawn: drain hunger −20 / thirst −30, pay 1 food + 1 water from haul (partial allowed), restore +40/+50 (needs §2.1) |
| Producing piece | Intact (hp>0) garden/collector at the **active site**, within the cap of **2 producing/type**; over-cap copies are decor named in the dawn report |
| Safehouse gate | One-time **12w·6m** purchase at an intact campfire, per site, unlocking Tier-1 placement (workbench, collector, garden) + bedroll wake-point (safehouse §2) |
| Mk2 upgrade | Per-piece tier-up at an intact workbench + Safehouse: cost `ceil(1.5·C_r) + 2 parts` (haul), hp `ceil(1.8·maxHp)` (endless M2) |
| Wake point | Intact bedroll footprint centre used as the death-respawn position instead of the entrance spawn; death penalty unchanged |
| Reserve | Units held in an intact stash (wallet wood/cloth/metal only), cap **20 total**, exempt from raid steal and the death penalty, frozen while the stash is rubble |

## 1. Current piece audit (HEAD `93fc92e`, targeted)

| Fact | Evidence |
|---|---|
| All 8 pieces: campfire 5w/60hp, bedroll 4c/40, stash 6w/80, fence 4w/80, gate 6w·2m/120, workbench 8w·4m/100, collector 3c·2m/70, garden 4w/50 | `data/game/base_pieces.json:4-11` |
| `web/base.js` builders are pure flat-coloured geometry; module owns no inventory/DOM | `web/base.js:3-5,71-155` — every verb must be shell-side in `game.js` |
| Walk-through (no collider): campfire, bedroll, garden; solid when hp>0: stash, fence, workbench, collector, closed gate | `game.js:4474` (`BASE_WALKTHROUGH`), `:4537-4539` |
| Only mechanical targets today: raid damage `RAID_DMG` gate45/fence30/chip10/stash25/workbench20/collector15/campfire10/garden10/bedroll5 | `game.js:4711`; interior allocation `:4886-4894` |
| Raid hits only the **first** intact piece per type; 2nd+ copies are never damaged | `game.js:4868` (`firstOf`, via safehouse §1.2) |
| Closed intact gate absorbs the whole raid; breach interior factor `max(0, 1−0.25·intactPerim)` — floor **0** | `game.js:4873-4875,4884-4885` |
| Steal (breach + intact stash only): `min(2, ⌊largest/2⌋, ⌊total/10⌋)` from **wallet only** | `game.js:4822-4839,4895` |
| Death: −1 from largest wallet stock; respawn is always the entrance spawn, bedroll has no wake code | `game.js:4844`; spawn via safehouse §1.2 (`:6117,6689-6694`) |
| Needs are static: hunger/thirst init 80, only write is run-start reset to 80; no drain, no eat/drink | `game.js:111,5815-5816` (needs §1) |
| Haul keys `scrap·wood·food·water·meds·fuel·parts`; only wood/scrap/meds convert 1:1 to wallet — food/water/fuel/parts have **no sink** | `scavenge.js:41`; `game.js:4352` (`HAUL_TO_BUILD`) |
| Wallet is wood/cloth/metal only, kit 10w·6c·2m | `game.js:4226` |
| No cook/sleep/craft/farm/collect/store code anywhere; grep `web/game.js`+`web/base.js` for those verbs = 0 functional hits | lockup §1 audit, re-verified this pass |
| Sole interaction surfaces today: build-mode palette + Repair/Gate action row (≥44 px), gate double-tap | `game.js:5050-5056,5095,5120-5125,4141-4142` |
| Repair is flat `ceil(C/2)`, from anywhere in build mode (repairflow lane owns its redesign — this spec does not move it) | `game.js:4650-4654` |

Net: fence/gate function (barrier/toggle). The other six differ today only
in walk-through vs solid and raid-damage share. Repair-from-anywhere stays
as-is; **no verb below requires a proximity/USE prompt system** (none
exists for pieces; `hud.prompt` is a single loot-only slot).

## 2. Per-piece function spec

Uniform UI rule for every verb: **build-mode selected-piece action row**
(the Repair/Gate row precedent, `game.js:5050-5056,5105-5119`) — ≥44 px
buttons, `aria-disabled` + reason toast on refusal, never silent. Passive
verbs surface in the dawn report (raid-report channel, `game.js:4901-4902`
pattern). Palette line-2 tags (lockup `PALETTE_TAGS`) may claim a verb
**only in the slice that ships it** — truth gate, lockup §audit.

| Piece (build) | Player verb | Timing | Running cost | UI surface | Worked number |
|---|---|---|---|---|---|
| **Campfire** 5w, 60hp, walk-thru | **Eat / Drink** on demand; **buy Safehouse** | On demand (tap); purchase once | 1 haul food → hunger +40; 1 haul water → thirst +50 (cap 100); Safehouse 12w·6m once | Action row `Eat · Drink · Safehouse 12w6m` at intact campfire; disabled at 0 stock / meter full / rubble ("repair 3w") | Empty thirst 0 +drink → 50 = OK tier, stamina cap 50→none same day; total campfire path 5w + 12w·6m = **17w·6m** |
| **Bedroll** 4c, 40hp, walk-thru | **Wake here** (auto respawn point) | On death only | 0/day; death penalty −1 largest wallet unchanged | Palette tag `wake point (Safehouse)`; dawn report silent. **No voluntary sleep/time-skip** (would skip the raid night — §4 R5) | Economic value 0 by design; position branch only: intact+Safehouse+active-site → bedroll centre, else entrance |
| **Stash** 6w, 80hp, solid | **Deposit / Withdraw reserve** | On demand (tap) | Transfer only, totals conserved; cap **20 units** total (w+c+m); requires hp>0 | Action row per-resource `+dep −wd` with reserve count `Reserve n/20`; over-cap 2nd stash labeled decor | Pre-bank the whole Safehouse fund: 12w+6m = **18 ≤ 20**, then steal/death draw 0 from it; rubble freezes (repair 3w unfreezes) |
| **Fence** 4w, 80hp | *Unchanged:* raid barrier | Passive (raid night) | Repair only | Tag `raid barrier` (exists) | Mk2 via workbench: 6w, **144hp** |
| **Gate** 6w·2m, 120hp | *Unchanged:* open/close, absorbs closed-gate raid | On demand + passive | 0 | Gate button (exists) | Mk2: 9w·3m+2 parts, **216hp** — survives 2×S7 (105+105=210 ≤ 216, 6hp left) |
| **Workbench** 8w·4m, 100hp, solid (Tier-1) | **Upgrade to Mk2** (its craft verb; gates all Mk2) | On demand (tap), needs intact bench + Safehouse at active site | `ceil(1.5·C_r)` wallet + **2 haul parts**/upgrade — first parts sink | Action row on the *selected target piece*: `Upgrade Mk2 <cost>`; bench itself upgradable (12w·6m, 180hp) | Gate Mk2 ≈ 2–3 k10-days from surplus; parts faucet 3/day covers the 2-parts fee in <1 day |
| **Water collector** 3c·2m, 70hp (Tier-1) | **Produce water** (passive) | Dawn (auto) | 0/day Mk1 | Dawn report line `Collector +2 water`; palette tag after M ships | First dawn covers water upkeep share (+2 vs levy 1 = +1 surplus); cap-2 gross +4/day |
| **Garden plot** 4w, 50hp, walk-thru (Tier-1) | **Produce food** (passive) | Dawn (auto) | 0/day Mk1 | Dawn report line `Garden +2 food`; palette tag after M ships | First dawn covers food upkeep (+1 surplus); k5 short-day food deficit −1 → **+1** with garden |

Shared transaction rules (all rows):

- **Intact gate:** every verb requires the acting piece at hp>0 at the
  **active site** (rubble = verb off, named in report/toast). Sole
  exception: an already-bought Safehouse persists if the campfire later
  dies (safehouse §2 — no aura revocation). Campfire Eat/Drink and the
  Safehouse *purchase* themselves still need the intact campfire.
- **Dawn order (garden §2.1, adopted):** credit production → truncate at
  stockpile caps food/water/fuel **20** (overflow reported lost) → charge
  dawn levy (then fuel levy Day 5+ if that slice ships) → itemized report.
  Day-keyed once, persisted atomically with the day increment.
- **Caps are pre-spend labels:** producing cap 2/type and reserve cap 20
  appear in the palette/action row *before* spending (garden §4-M); an
  over-cap piece is buildable but says `over cap — no yield` / `decor`.
- **First-copy rule (S/M, exploit acknowledged §4 R1):** wake point,
  reserve, and raid damage all resolve on the first intact copy, matching
  `firstOf` (`game.js:4868`). L migrates damage to all producing copies.
- **Persistence:** two additive shell stores only, following precedents —
  `rsw.base.safehouse.v1` `{siteId:true}` (gate-state pattern
  `game.js:4475-4491`) and `rsw.base.stash.v1` `{siteId:{wood,cloth,metal}}`;
  needs meters/haul food+water ride the needs §2.4 fields. No
  `BASE_VERSION` bump; old saves default locked/empty, already-placed
  Tier-1 pieces grandfathered (placeable/repairable, new placement locks).
- **Atomicity:** deposit/withdraw and purchases deduct+save both stores
  or roll both back, toast `not saved — not charged` (D6 precedent,
  `game.js:4664-4680,4405-4412`). Double-tap cannot double-charge
  (exactly-once, button disables on success).

### Worked numbers (the whole loop on one ledger)

Dawn ledger adopts garden §2.5 as the **single baseline** (sibling lines
stating "+1f·+2w" or "+1/+1" use different baselines — garden §4.1;
correct them to this): k10 faucet food1·water2·fuel3, both producers,
1 survivor, Day 5+ with fuel levy 2:

| Line | Food | Water | Fuel |
|---|---|---|---|
| Scavenge faucet | +1 | +2 | +3 |
| Garden + Collector | +2 | +2 | 0 |
| Upkeep + fuel levies | −1 | −1 | −2 |
| **Net/day** | **+2** | **+3** | **+1** |

Without producers: food 0, water +1, fuel +1 — a k5 day (food0) goes to
named food deficit, garden alone flips it to +1 (garden §2.3). Cap-2
gross ceilings: +4 food / +4 water per dawn. Safehouse affordability
(safehouse §3.1, k10 = 4w·4c·2m/day): hoarder Day 3, typical spender
Day 4, gate-first Day 5, k7-only **never** (0 metal/day below node 7 —
palette reason must name the toolbox route, safehouse Risk 1). Campfire
recovery: dawn-4 zero-loot thirst Empty (0) → 1 drink → 50 (OK); hunger
Low (20) → 1 food → 60 (OK) — one faucet day's stock clears both tiers,
no soft-lock (needs §2.5). Stash payback: one-time 6w protects ≤20 units
from ≤2/raid steal + 1/death — deliberately small early (metal-bound
Safehouse fund), grows only if those penalties ever scale.

## 3. Slice order (S/M/L)

**S — foundations + first verbs (ship in this order, one release train):**
1. **Needs-S:** persistence (§2.4) + dawn levy + report lines + low-tier
   bars (needs §5-S). Prerequisite for everything below; ships no piece
   verb by itself.
2. **Safehouse + defense floor:** gate transaction at intact campfire,
   Tier-1 placement lock with named reasons, floor
   `max(0.25, 1−0.25·n)` unconditional (`game.js:4885`) — campfire gains
   its purchase verb; k7-metal telegraph string ships here, not later.
3. **Bedroll wake-point:** `placePlayer` branch to first intact bedroll
   centre when Safehouse owned (baseprog S3). Sequenced **in the same
   release as S2** (deviation from safehouse §5-M, justified: its §2
   bundle already promises wake as a gate unlock; shipping the gate
   alone buys placement of still-inert pieces for one version).
4. **Stash reserve:** store + deposit/withdraw row, cap 20, atomic
   transfer. Self-contained; usable from Day 1 (Tier-0 piece).

**M — production + active verbs:**
5. **Garden/collector dawn yields** complete (garden §4-M): cap-2,
   stockpile 20 truncation lines, report lines, palette tags flip only
   now. Depends on S1 persistence + S2 placement lock.
6. **Campfire Eat/Drink** (needs §5-M): action-row buttons, intact +
   stock + not-full guards. No continuous drain in M.
7. **Workbench Mk2 upgrades** (endless M2): tier field (additive,
   hp precedent `base.js:434-437`), parts debit, bench+Safehouse guard.
   S stays capped at 7 until this exists (endless S3 guardrail).

**L — ceilings and sinks:**
8. Mk2 yields (+3 food/water, cap still 2); raid damage applied to **all**
   producing copies (closes R1); site-water scaling with missing-metrics
   default = flat +2 (garden §4.7); trade/fuel sink draining the
   food/water surplus so caps stop truncating nightly; Compound/Beacon
   tiers at the campfire reusing the S2 transaction; voluntary
   sleep-to-dawn only behind a raid-resolved guard; survivor N>1 gated
   on production coverage (cap-2 gross f4·w4 funds N≤3 upkeep at k10).

## 4. Top risks (exploit loops first)

1. **R1 `firstOf` raid-proof copies (top risk).** 2nd producing/wake/
   reserve copies are never damaged: two gardens = +4 food/day gross
   with only one ever at risk; a duplicate stash can never freeze.
   Accepted S/M (matches shipped raid code), L fix = damage all
   producing copies (garden §4.3). Do not market cap-2 as safe.
2. **R2 Deposit-all negates steal + death penalty.** Empty wallet →
   steal `min(2, ⌊largest/2⌋, …)` = 0, death −1 draws 0. Bounded today
   (cap 20; penalties ≤2 and 1 are rounding errors vs +10 units/day) —
   but if penalties ever scale up, the stash silently breaks them.
   Cap is hard; re-derive before any penalty scaling.
3. **R3 Reload-at-dawn double credit / quit-to-title meter refill.**
   Dawn credit or levy applied without day-keyed atomic persistence is
   either farmable (+2/day per reload) or unfair (levy unpayable after
   haul wipe). This is why S1 precedes every yield/eat verb; proof
   items 2–3 below are gates, not checks-after-the-fact.
4. **R4 Surplus with no sink truncates at cap 20.** Perfect play nets
   water +3/day (table §2): ceiling hits in ≈7 days, then nightly
   silent waste unless truncation is reported (§2 rule) — and a real
   sink only exists in L. Decide the L sink before M ships (garden §4.2).
5. **R5 Sleep-skip cheat by construction.** A voluntary "sleep to dawn"
   on the bedroll would skip the raid night or double-collect dawn
   yield unless raid resolution + day-keying run first. Rejected in
   S/M (§2); L requires the guard named in §3-L8.
6. **R6 Binary hp rule.** A 1-hp garden yields full +2; a 1-hp campfire
   sells Eat/Drink. Accepted in M (repair is cheap, reports name
   damage); hp-scaled yield is L. UI must show hp on the action row
   (Repair label precedent `game.js:5115-5117`).
7. **R7 k7 metal wall (inherited).** Safehouse/store verbs are
   metal-priced; k7 pays 0 metal/day. Without the named reason, the
   wall reads as a bug. S2 ships the string; a faucet swap is its own
   slice, never a ride-along (safehouse Risk 1).
8. **R8 Placebo over-cap spend.** 3rd garden (4w), 2nd stash (6w) do
   nothing beyond sponge damage. Pre-spend palette/action-row labels
   (`over cap — no yield`) are mandatory in the same slice that adds
   the cap, per garden §4-M — discovered usefulness is a support bug.
9. **R9 Wake-point expectation gap.** Bedroll promises rest in the
   design; shipped verb is position-only, penalty intact, no heal.
   Action-row/palette copy must say `Wake point — death penalty still
   applies`; a heal/sleep claim without code is the lockup truth-creep
   failure class.
10. **R10 Faucet-retune sensitivity (inherited).** Every day-gate above
    assumes post-crate-fix k10 (4w·4c·2m, food1·water2·fuel3). Retune
    metal/food first and S2/M5/M7 days shift day-for-day; re-derive,
    don't reuse.

## 5. Proof bar

Headless sims over shipped constants (`lootFor` 0–9, kit, costs,
`raidStrength`, dawn block) + one phone pass. All line anchors re-grep'd
on live HEAD at apply time (this spec is at `93fc92e`).

1. **Dawn ledger:** 3-dawn soak, both producers, k10 → exactly
   f+2·w+3·fu+1/day (f+6·w+9·fu+3/3d) reconciling report lines; no
   producers → levy-only tables (needs §2.5 ×{k5,k7,k10}) unchanged.
2. **Idempotence/persistence:** reload at dawn, same-day death re-enter,
   quit-to-title mid-day → no double credit/levy, meters+haul restored
   not reset; save-failure injection on purchase/deposit rolls both
   stores back, wallet unchanged.
3. **Production branches:** rubble producer credits 0 and is named;
   3 gardens → gross +4 (2 producing), 3rd credits 0 with pre-spend
   label; inactive-site producers credit 0, resume after switch;
   haul at cap 20 → truncation line lists overflow lost, levy still paid.
4. **Campfire:** Empty/Low recovery arithmetic (§2) at the buttons;
   refusals at 0 stock, meter full, rubble campfire — each with reason,
   wallet/haul unchanged; double-tap charges once.
5. **Wake point:** death with Safehouse+intact bedroll → respawn at
   bedroll centre; rubble / absent / pre-Safehouse → entrance; −1
   penalty identical in all branches; site switch to a site without
   Safehouse falls back to entrance.
6. **Stash reserve:** deposit/withdraw round-trip conserves totals per
   resource; 21st unit refused; steal and death draws never touch
   reserve (wallet-only math re-run vs `game.js:4822-4839,4844`);
   breach-to-rubble freezes withdrawals, repair 3w unfreezes, contents
   intact; second stash refuses deposits (decor label).
7. **Safehouse + Mk2:** affordability archetypes A–D (§2/safehouse §3.1)
   reproduced exactly; exactly-once purchase; Mk2 refused pre-Safehouse
   / rubble bench / short parts, tier persists across reload; Mk2 gate
   survives 2×S7 and the S11 test (165<216), Mk1 does not — S uncap
   stays gated on Mk2 existing (endless S3).
8. **Defense invariants unchanged by verbs:** closed-gate damage
   45/60/90/105/105 on nights 4/7/10/13/16; 4-perimeter breach factor
   0.25 > 0 interior damage; verb availability never alters allocation.
9. **Phone (acceptance, not desktop evidence):** real Safari portrait
   ~390×844, ≥44 px action-row/palette targets — Eat/Drink/Upgrade/
   Deposit flows one-handed, refusal reasons readable, dawn report
   lines legible, zero console errors; desktop checks are supporting
   evidence only.
10. **Truth check:** every palette tag/desc string traced to a shipped
    verb in its slice (§2 table); no cook/sleep/craft/farm/store/
    collect claim renders before its slice lands (lockup gate).

Skipped: browser/phone verification and any code change (cloud/light
brief); repair redesign (repairflow lane owns it — this spec adds no
repair verb); continuous needs drain and weather-gated yields (needs-M /
garden-L respectively).
Risk the owner must know: R1 (`firstOf` duplicates) and R4 (surplus
sink) are accepted debt in S/M, not solved — shipping M without an L
date for both repeats the "gate to inert pieces" pattern one tier up.

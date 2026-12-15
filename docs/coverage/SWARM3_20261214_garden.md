# SWARM3 20261214 — Garden + collector production design

Scope: `garden_plot` + `water_collector` dawn production (the baseprog
"6/8 pieces inert" gap). Design only — no code, no browser. Sources via
junction, game code HEAD `80d325f` per brief: `web/base.js`,
`data/game/base_pieces.json`, targeted `web/game.js` (raid/dawn/wallet),
`web/scavenge.js:187-196`, `docs/SURVIVAL_DESIGN.md:168-174,260`,
`docs/SURVIVAL_BALANCE.md` §1.1, and sibling lanes
`SWARM3_20261214_baseprog.md` (M3), `SWARM3_20261214_endless.md` (Option C,
M3), `SWARM3_20261214_needs.md` (S/M). **Code governs where docs are stale.**

## Verdict

**Ready to build as the M slice; not shippable standalone.** Both pieces are
confirmed inert today (visual builders only, no yield code — §1), and the
designed yields already agreed by three sibling lanes — garden **+2 food**,
collector **+2 water** at dawn, intact, active site only — are adopted
unchanged. What this lane adds: the missing caps (2 producing pieces/type,
stockpile ceilings), the per-piece cost/payback ledger, raid/theft rules,
and Day 5/Day 16 worked numbers. One sibling defect must be fixed first:
the three lanes state three different "net" figures for the same dawn
(§4.1) — this doc fixes one three-line ledger (faucet | production |
levies) and all proof bars must use it. Production also **depends on
needs-S shipping first** (haul food/water persistence + the dawn levy,
`SWARM3_20261214_needs.md` §2.4/§5-S): without it, dawn credit is wiped by
reload like every other haul value today.

## Glossary (6)

| Term | Meaning |
|---|---|
| Dawn yield | Food/water credited to haul at the cycle dawn (`game.js:6426-6452`), before levies are charged |
| Producing piece | An intact (hp>0) garden/collector at the **active** site, within the per-type cap; all other pieces are decor |
| Upkeep levy | Dawn charge of 1 food + 1 water × survivors (N=1 shipped) from haul, partial pay allowed (needs §2.1) |
| Fuel levy | Dawn charge of 2 fuel/day from Day 5 (car band) — endless Option C M3; unpaid = car unavailable, bike/skate unaffected |
| Stockpile cap | Haul ceilings food 20 · water 20 · fuel 20 (proposal §2.3); yield above the cap is truncated and reported, never silently banked |
| Payback | Dawn count until a piece's cumulative yield covers its upkeep share — both Mk1 pieces pay back on their **first** dawn (§2.2) |

## 1. Current piece audit [CODE]

| Fact | Evidence |
|---|---|
| Garden: 2×2 m, h 0.35, cost **4 wood**, hp **50** | `data/game/base_pieces.json:11` |
| Collector: 1×1 m, h 1.1, cost **3 cloth · 2 metal**, hp **70** | `data/game/base_pieces.json:10` |
| Both are pure geometry builders — soil/wood box + 9 cloth cones (garden); metal cylinder + cloth cone + 4 wood legs (collector). No yield, harvest, or state code | `web/base.js:133-155` |
| By architecture they *cannot* yield: the module "owns no inventory", failures only via callbacks | `web/base.js:3-5` — credit must be shell-side in `game.js` |
| Garden is walk-through (D3); collector collides | `web/game.js:4472,4535` (`BASE_WALKTHROUGH`); colliders skip hp≤0 `:4536` |
| Raid (breach only): interior shares **garden 10, collector 15** (S=3 base), scaled ×S/3, × defense factor; targeted via `firstOf(type)` — only the **first** of each type is ever damaged | `web/game.js:4709,4886-4892` |
| Closed intact gate absorbs the whole raid; interior (incl. both producers) untouched | `web/game.js:4871-4873` |
| Raid steal touches **wallet wood/cloth/metal only** (≤2, only if a stash is intact) — haul food/water/fuel can never be stolen today | `web/game.js:4822-4836,4893` |
| Repair is flat `ceil(cost/2)`, full restore: garden **2 wood**, collector **2 cloth · 1 metal** | `web/game.js:4648-4651` (pro-rata variant = baseprog S1) |
| Dawn exists and keeps haul, but credits/charges nothing; the raid report is the only dawn readout | `web/game.js:6426-6452` (loot reload `:6431-6432`) |
| No producing/persistence hook: hunger/thirst are init 80 + reset only, never drained; haul food/water wiped at run start | `web/game.js:111,5815-5816`; needs §1 table |
| Scavenge faucet (deterministic): food only at node 6 (k7+), water at node 1, fuel nodes 4+9; k10 = food1·water2·fuel3 | `web/scavenge.js:187-196`; `docs/SURVIVAL_BALANCE.md:26-38` |
| Design intent: garden +2 food/day, rain barrel +2 water/day, upkeep 1+1/survivor; collector "+2 water per rainy day" (weather-gated variant, unbuilt) | `docs/SURVIVAL_DESIGN.md:168-173,260` |
| Hard piece cap 64 applies to all types equally — no per-type producing cap exists | `web/base.js:18,382` |
| Default active site is the placeholder record with **no `metrics`** (no `water_dist_m`) | `web/base.js:615` (sites[0]); `data/game/base_sites.json:4-13` |

Net: 6 of 8 pieces inert (baseprog gap 2) is exact for these two —
their only mechanical surface today is being walk-through/colliding
raid sponges and repair sinks.

## 2. Production model [REC]

### 2.1 Dawn transaction (order matters)

At the existing dawn block (`game.js:6426`), keyed once per day number
(same guard pattern as `raidAutoResolved`, `:4704`), in this order:

1. **Credit** yields for producing pieces (active site, hp>0, first 2 of
   each type): garden +2 food ea., collector +2 water ea. Rubble (hp=0),
   over-cap, and non-active-site pieces credit 0 and are named in the
   report. Damaged-but-alive (hp≥1) credits full — binary rule, flagged §4.4.
2. **Truncate** at stockpile caps (food/water/fuel 20); overflow reported
   as lost, never banked past the cap.
3. **Charge levies**: upkeep 1f+1w (partial pay), then fuel levy 2 fuel
   on Day 5+ (unpaid → deficit line; car locked until a dawn with fuel≥2,
   bike/skate never blocked — owner knob, §4.5).
4. **Report** one itemized line per producer + levy, in the raid report's
   existing style (`:4901-4902`): `Garden +2 food · Collector +2 water ·
   Ate 1 food · Drank 1 water · Vehicle fuel −2`.

Yields are **flat +2/+2 in M** (all three sibling lanes' proof bars assume
it). Weather-conditional ("rainy day", design `:260`) and site-water
scaling (baseprog L2) are L items — the weather system is unbuilt and the
default site has no metrics to scale from (§1 last row).

### 2.2 Per-piece economics

| Piece | Build cost | Repair (flat today) | Operating cost/day (Mk1) | Yield/dawn | Payback |
|---|---|---|---|---|---|
| Garden plot | 4 wood | 2 wood | 0 | +2 food | 1st dawn (covers food upkeep share +1 surplus) |
| Water collector | 3 cloth · 2 metal | 2 cloth · 1 metal | 0 | +2 water | 1st dawn (covers water upkeep share +1 surplus) |

At k10 wallet faucet (4w·4c·2m/day) each build is ≤1 earnings-day; at
kit (10w·6c·2m) the garden is affordable Day 1, but the baseprog M1
Safehouse gate (12w·6m at an intact campfire, ≈Day 4–5) is what delays
both producers to the Day 5 worked table below — ship the gate with
production or the Day-1 food knife-edge (needs §4.1) is trivialized.
Mk1 producers burn **no fuel**: passive catchment/soil. Fuel enters this
system only as the Day 5+ vehicle levy (§2.3) and as an optional L
Mk3 purifier cost (§5-L) — never as a required operating cost, or the
k10 fuel faucet (3/day) minus levy (2/day) leaves nothing to run on.

### 2.3 Why build instead of scavenge

Production never replaces runs — wallet wood/cloth/metal, parts, meds,
and fuel still require the route. What it replaces is **fridge
dependency**: food exists only at node 6 (`scavenge.js:191` pick parity),
so any run shorter than k7 earns zero food and fails the dawn levy;
water sits at node 1, so the collector's value is not volume (the faucet
already gives 2/day) but insurance on zero/short days plus surplus for
future survivor/trade sinks. Per-dawn net (k10, 1 survivor, Day 5+):

| Loadout | Food net | Water net | Fuel net | Short k5 run (food0·water2 faucet) |
|---|---|---|---|---|
| None | 0 (1−1) | +1 (2−1) | +1 (3−2) | food **−1 deficit**, water +1 |
| Garden only | **+2** | +1 | +1 | food **+1** (deficit covered), water +1 |
| Collector only | 0 | **+3** | +1 | food −1 deficit, water +3 |
| Both | **+2** | **+3** | +1 | food +1, water +3 |

### 2.4 Theft / raid interaction

- **Yield theft: none in M.** Credit lands in haul; raid steal is
  wallet-only (`game.js:4822-4836`) and requires an intact stash
  (`:4893`). Producers are *damaged*, not looted — downtime while rubble
  is the loss, which is the correct price signal.
- **Closed gate:** producers untouched (`:4871-4873`); yields uninterrupted.
- **Breach:** only the first of each type takes damage (`:4886-4892`).
  At S7, 0 perimeter (factor 1): garden −23 hp (50→27, produces next dawn,
  dies on the 3rd such night), collector −35 hp (70→35, dies on the 2nd).
  Repair (2w / 2c·1m flat) restores full yield the following dawn. The
  2nd producing piece is currently raid-proof by `firstOf` — known
  exploit, carried as risk §4.3, fixed in L.
- **Rubble blocks:** footprint stays occupied until repaired/removed
  (overlap includes hp≤0, `web/base.js:387-391`), so a destroyed
  producer costs its repair *and* its dawns until fixed.

### 2.5 Worked tables — Day 5 and Day 16

Assumptions: k10 perfect clear daily, 1 survivor, one Mk1 garden + one
Mk1 collector at the active site (built Day 4, after Safehouse), needs-S
levy + Option C fuel levy live. Per-dawn ledger is identical on Day 5
and Day 16 — the difference is raid exposure and accumulated stock, and
that flatness is stated honestly rather than disguised.

**Day 5 dawn** (first production dawn; night-4 raid S3 already resolved):

| Line | Food | Water | Fuel |
|---|---|---|---|
| Scavenge faucet (Day 4 haul) | +1 | +2 | +3 |
| Production (garden + collector) | +2 | +2 | 0 |
| Upkeep levy | −1 | −1 | — |
| Fuel levy (Day 5+ car band) | — | — | −2 |
| **Net** | **+2** | **+3** | **+1** |

Night-4 breach branch (0 perimeter, S3): garden 50→40, collector 70→55
— both still produce at Day 5 dawn. Closed-gate branch: untouched.

**Day 16 dawn** (raid night, S7 capped; night-13 raid already resolved):

| Line | Food | Water | Fuel |
|---|---|---|---|
| Scavenge faucet | +1 | +2 | +3 |
| Production | +2 | +2 | 0 |
| Upkeep + fuel levies | −1 | −1 | −2 |
| **Net** | **+2** | **+3** | **+1** |

3-day totals (either window): faucet f3·w6·fu9 + production f6·w6 −
levies f3·w3·fu6 = **f+6 · w+9 · fu+3**, agreeing with endless M3
(`SWARM3_20261214_endless.md:170-171`). Day-16 breaches: closed gate →
producers untouched, net unchanged; breach 0-perimeter → garden 27 hp /
collector 35 hp after, both produce Day 17; a second consecutive breach
destroys the collector (35−35=0) → Day 18 water production 0 until
repaired (2c·1m). Stockpile caps bind first here: at +2f/+3w per perfect
day, water hits the 20 ceiling ≈7 days after the last reset — after
which collector yield truncates nightly until a sink exists (§4.2).

## 3. Top risks

1. **Sibling arithmetic conflict (fix before building).** Needs M states
   "+1f·+2w net" (`SWARM3_20261214_needs.md:226-228`), endless M3 states
   f+6·w+9 per 3 days with fuel (correct: +2/+3/day incl. faucet),
   baseprog's proof bar states "+1 food·+1 water/day" (production-minus-
   upkeep only, faucet excluded). Three baselines, three answers — any
   two proof bars fail each other. This doc's §2.3/§2.5 ledger is the
   single baseline; sibling lines should be corrected to it.
2. **Surplus with no sink.** Perfect play nets water +3/day; caps turn
   the overflow into nightly waste and food +2/day strands similarly.
   A trade/carry sink (needs L, design prices) must land by L at the
   latest — decide before M ships, not after (needs §4.3).
3. **`firstOf` raid targeting.** The 2nd producing piece is breach-proof;
   cap-2 duplication is pure gain until interior damage hits all capped
   producers (L fix, changes raid spec §2.2 — owner call).
4. **Binary hp rule.** A 1-hp garden yields full +2. Acceptable in M
   (repair is cheap and dawn-report names damage), but it makes
   "repair before dawn" the only maintenance verb; hp-scaled yield is L.
5. **Fuel-levy consequence is unspecified by endless M3.** "Car locked
   until fuel≥2 at a dawn" is this lane's proposal; if the owner wants
   softer (debt carry, speed penalty), §2.1 step 3 changes — but *some*
   consequence must exist or the levy is optional.
6. **Persistence dependency.** Without needs §2.4, dawn credit resets on
   reload/`loot.reset()` — production would be visible only until the
   next quit. Sequencing is not optional.
7. **Missing-metrics default site.** Any future site-scaled yield
   (water ≤25 m → +2, >120 m → 0, baseprog L2) yields 0 at the default
   placeholder site, which has no `metrics` — L must define the
   missing-metrics default as the flat +2, or the first-run collector
   silently does nothing.

## 4. Slices

### S — credit + report (ships only with needs-S)

Shell-side dawn credit (§2.1 steps 1+4) for intact first-of-type pieces
at the active site: garden +2f, collector +2w; palette labels gain the
yield text, and until this ships they must not claim it (needs §3.4).
No caps enforcement beyond first-of-type, no fuel levy — those are M.
Explicit dependency: needs-S persistence + upkeep levy in the same
release, or S is a pure faucet on stranded haul.

### M — caps, levies, raid rules (the §2 model complete)

Producing cap 2/type (3rd+ pieces buildable but labeled "over cap — no
yield" in palette *before* spending, credit 0, named in report);
stockpile caps 20/20/20 with truncation lines; fuel levy 2/day Day 5+
with the §3.5 consequence; Safehouse gate (baseprog M1) required before
either producer can be placed; rubble/over-cap/non-active pieces named
in dawn report. Numbers: gross production ceiling f4·w4/day at cap;
per-dawn net at cap+k10 = f+4·w+5·fu+1 — caps are what keep that
ceiling from trivializing survivor scaling later.

### L — tiers, site scaling, sinks

Mk2 yields (endless M2 costs: garden 6w/90 hp, collector 5c·3m/126 hp →
+3/day each, cap still 2 producing); optional Mk3 collector purifier
(+2 water for 1 fuel/day — only worth building if a trade price values
water above fuel); hp-scaled yield below 50% hp; interior raid damage
applied to **all** producing pieces (closes §4.3 exploit); site-water
scaling per baseprog L2 with missing-metrics default = flat +2 (§4.7);
trade sink draining surplus food/water at design chit prices so caps
stop truncating. Survivor N>1 (design `:169`) gates on production
coverage: at cap, f4·w4 gross funds N≤3 upkeep with k10 faucet.

## 5. Proof bar (dawn-yield scenarios)

Headless dawn sims, ledger = §2.5 (faucet | production | levies):

1. **3-dawn soak, both producers, k10:** each dawn nets exactly
   f+2·w+3·fu+1; haul counts reconcile with report lines.
2. **Short run:** k5 day (faucet f0·w2) + garden → food levy paid,
   night ends f+1; without garden → named food deficit, no credit invented.
3. **Rubble:** collector destroyed → dawn credits +0 water, report
   names it; repair 2c·1m → next dawn +2 restored.
4. **Cap:** 3 gardens → gross +4 food (2 producing), 3rd credits 0 and
   palette/report say "over cap" before/after spend respectively.
5. **Site switch:** producers at inactive site credit 0; after switch,
   new site's producers credit; switching back resumes (archives intact).
6. **Raid nights:** Day-16 closed gate → producers undamaged, dawn
   yields full; breach S7 → garden −23 / collector −35, both produce
   next dawn; second breach → collector destroyed, +0 water until repaired.
7. **Stockpile cap:** haul at food 20 → garden yield truncated, report
   lists overflow lost, upkeep still charged.
8. **Idempotence:** dawn reload / same-day death re-enter → no double
   credit or double levy (day-keyed, persists atomically with day++).
9. **Regression:** no producers → needs-S tables unchanged (levy only);
   sibling proof bars (baseprog M3, endless M3, needs M) re-run against
   the §2.5 ledger — the §4.1 conflicting lines corrected to match.

Skipped: browser/phone verification and any code change (cloud/light
brief). Risk the owner must know: every number assumes the post-crate-fix
k10 faucet (food1·water2·fuel3) and needs-S levy live; if either is
retuned first, §2.3/§2.5 nets shift day-for-day and the cap-2 ceiling
must be re-derived, not reused.

# SWARM3 20261214 — Defense floor + breach-factor tuning spec

Sources via junction, game HEAD `93fc92e` (verified `git rev-parse` +
grep): `web/game.js` raid/repair/telegraph/gate sections,
`web/base.js` grid/footprints, `data/game/base_pieces.json`,
`web/scavenge.js:187-196`, `docs/SURVIVAL_PHASE_E_SPEC.md:62-63`,
siblings `SWARM3_20261214_safehouse.md` (floor ships unconditional, §2/§5-S),
`SWARM3_20261214_baseprog.md` (S1 pro-rata repair, S2 floor),
`SWARM3_20261214_raidflow.md` (telegraph surfaces). Cloud/light only;
no code, no browser. **Diff snippets in §7 are NOT applied. Code governs
where docs are stale.**

## Verdict

**Adopt floor 0.25, unconditional (not a Safehouse perk), shipped in the
same release as baseprog S1 pro-rata repair and the §5 telegraph copy.**
Today any 4 intact gate/fence pieces anywhere — no loop, no adjacency, an
open gate counts — drive breach interior damage to exactly ×0
(`game.js:4884-4885`): the 4-fence exploit. `max(0.25, 1−0.25·n)` makes a
breach always bleed at least one wall-step (S3 enclosed interior total
22 hp vs 0 today; S7 51 hp), while open (n=0, ×1.0) and closed-gate
(gate 45·S/3 + chip, interior 0) outcomes are unchanged. Reject floor
0.50 (3rd wall becomes worthless, breach ≈ open for the k7 player who
cannot buy the metal gate that bypasses the factor entirely) and reject
geometric enclosure for S (no enclosure test exists in code; §4) — 0.10
is an acceptable fallback only if the owner wants the 4th piece to still
pay (Risk 5). S5 rows below are tuning comparators: on the natural
cadence (nights 4/7/10/13/16) S runs 3/4/6/7/7 — S5 only occurs via
`__rsw.forceRaidNight` (`:4726`).

## Glossary (6)

| Term | Meaning |
|---|---|
| Breach factor `f` | Multiplier on interior raid shares in the breach branch only: `f = max(FLOOR, 1−0.25·n)` (`f` per piece in §3; today FLOOR=0) |
| Perimeter credit `n` | Count of intact (hp>0) gate+fence pieces at the active site (`:4884`) — a count, **not** a loop, adjacency, or enclosure test |
| Enclosed (today) | Count proxy only: `n≥4` zeroes the factor today, `n≥3` saturates it at FLOOR 0.25. No geometry is computed (§4) |
| Spill | Fence-breach overflow past 0 hp routed to the stash **unfactored** (`:4882,4887`) — bypasses the floor entirely |
| Pro-rata repair | baseprog S1: `min(ceil(C_r·(1−hp/maxHp)), ceil(C_r/2))`, min 1/resource if damaged — replaces flat half-cost (`:4650-4652`) |
| Metal wall (k7) | Post-crate-fix faucet `k7 = 4w·1c·0m/day` vs `k10 = 4w·4c·2m` (`scavenge.js:190,192`; §5): a ≤7-node player earns 0 metal/day, forever |

## 1. Current defense math audit [CODE]

| Fact | Evidence |
|---|---|
| `RAID_DMG`: gate 45, fence 30, fenceChip 10, stash 25, workbench 20, collector 15, campfire 10, garden 10, bedroll 5 (S=3 bases) | `web/game.js:4711` |
| `S = min(7, 3+⌊(d−4)/2⌋)`; nights `d≥4, (d−4)%3==0`; cap intent: max gate dmg 105 < 120 hp, repaired gate never one-shot | `:4716-4718,4724-4726,4712-4715` |
| Scaling is double-rounded: `round(amt·S/3)`, then breach `round(scaled·f)` | `:4733`, `:4888` |
| **Closed-gate branch pre-empts everything:** any intact gate with `!isGateOpen` anywhere absorbs the raid — gate share + first-fence chip, interior 0, no steal. Floor never applies here | `:4869,4873-4875,4895` |
| Breach branch: **first** intact fence (list order) takes 30-share; overflow past its hp → stash spill | `:4868,4877-4882` |
| `intactPerim` = every intact gate/fence at the active site, hp>0 only — open gates count full credit, 1-hp counts same as pristine, rubble excluded, position/rotation/adjacency ignored | `:4867-4868,4884` |
| `f = max(0, 1−0.25·intactPerim)` — **floor 0 at n≥4**; `add()` silently drops 0s, so the exploit is also invisible in the dawn report | `:4885,4871,4901` |
| Interior: first-of-type shares stash/workbench/collector/campfire/garden/bedroll × f; **2nd+ piece of each type is never damaged**; spill added to first stash on top of its factored share (coalesced by index) | `:4886-4894,4762-4767` |
| Steal only in breach branch, eligible if a stash existed at resolution start (even if destroyed by spill that night): `min(2,⌊largest/2⌋,⌊total/10⌋)` | `:4895,4824-4839` |
| Damage clamps 0..maxHp in one batched, save-verified `applyBaseDamage` round-trip | `:4760-4811` |
| Repair today: flat `ceil(cost/2)` per resource, full restore, any damage level; consumed by palette label, dawn report, probe | `:4650-4652,4661-4668,4903,5114,5240` |
| Piece hp/cost: fence 80hp/4w, gate 120hp/6w·2m; stash 80/6w, workbench 100/8w·4m, collector 70/3c·2m, campfire 60/5w, garden 50/4w, bedroll 40/4c | `data/game/base_pieces.json:4-11` |
| Footprints exist but are unused by the resolver: 2 m grid, quarter-cell (0.5 m) snap, fence/gate 2×0.3 m, rot 0/1 swaps w/d | `web/base.js:11-14,342-358,363` |
| Gate open state is shell-side per site/piece key; open gate has no collider, rubble (hp≤0) never collides | `web/game.js:4478-4497,4538-4539` |
| Telegraphs: Golden p≥0.5 strength line, Dusk p≥0.75 damaged-perimeter/gate line — neither forecasts hp loss or the factor | `:4917-4943` |
| Origin of the flaw: spec wrote "each intact fence/gate … cuts interior shares by 25%, floor 0" — the floor-0 was designed, never tuned | `docs/SURVIVAL_PHASE_E_SPEC.md:62-63` |

## 2. Sensitivity tables [CODE-derived, JS `Math.round`]

Interior = one first-of-type piece of each of stash/workbench/collector/
campfire/garden/bedroll (the max breadth `firstOf` can hit, `:4888-4894`).
Totals exclude the fence breach share, spill, and steal.

### 2.1 Damage by S × perimeter credit (no closed gate; f today → f at FLOOR 0.25)

| Scenario | n | f today | f @0.25 | Interior total S3 | S5* | S7 | Stash S3/S5/S7 |
|---|---|---|---|---|---|---|---|
| Open | 0 | 1.00 | 1.00 | 85 | 142 | 198 | 25 / 42 / 58 |
| Partial | 1 | 0.75 | 0.75 | 65 | 108 | 148 | 19 / 32 / 44 |
| Partial | 2 | 0.50 | 0.50 | 44 | 73 | 101 | 13 / 21 / 29 |
| Partial | 3 | 0.25 | 0.25 | 22 | 35 | 51 | 6 / 11 / 15 |
| "Enclosed" (count) | ≥4 | **0.00** | **0.25** | **0 → 22** | **0 → 35** | **0 → 51** | **0 → 6/11/15** |

Per-piece at FLOOR 0.25, n≥3 (identical for n=3,4,…8): S3 stash6·bench5·
collector4·campfire3·garden3·bedroll1; S5 11·8·6·4·4·2; S7 15·12·9·6·6·3.
Smallest share (bedroll 5 @S3) still rounds to ≥1 hp at 0.25 — the floor
cannot silently re-zero any present interior type.

*S5 unreachable on natural cadence (nights give S 3/4/6/7/7, §Verdict).

Reference rows the floor does **not** touch: closed gate — gate
45/75/105 + first-fence chip 10/17/23 at S3/5/7, interior 0, no steal
(`:4873-4875`); breach fence share 30/50/70 to the first fence
(`:4880`); spill and steal (below).

### 2.2 Floor-value sensitivity (enclosed n≥4 only; open n=0 is f=1 at every floor)

| FLOOR | S3 total (stash) | S5 total (stash) | S7 total (stash) | Marginal pieces that pay | Reading |
|---|---|---|---|---|---|
| 0 (today) | 0 (0) | 0 (0) | 0 (0) | 1–4 | Exploit; invisible (0-entries dropped, `:4871`) |
| 0.10 | 10 (3) | 15 (4) | 20 (6) | 1–4 (3rd: .25→.10) | Technical fix; chips <1 repair step; copy must still warn |
| **0.25 (rec.)** | **22 (6)** | **35 (11)** | **51 (15)** | **1–3** | = one wall-step; simple copy: "at least 25% gets through" |
| 0.50 | 44 (13) | 73 (21) | 101 (29) | 1–2 only | Breach ≈ half-open; punishes exactly the k7 fence path (§5) |

## 3. Interaction with pro-rata repair (baseprog S1) [CODE-derived]

Flat repair (`:4650-4652`) charges `ceil(C/2)` for **any** damage >0, so
under flat repair the floor's cost is binary: at f=0.25 every interior
type present takes >0 hp and bills full half-cost — 12w·4c·3m for all six
types (stash 3w, bench 4w·2m, collector 2c·1m, campfire 3w, garden 2w,
bedroll 2c), identical at S3 and S7, vs fence-only 2w today. Ship the
floor alone and night 4's bill jumps ~7× for a chip the player cannot
prevent — the floor will read as a stealth tax, not a tuning fix.

With pro-rata (`min(ceil(C·dmg/maxHp), ceil(C/2))`, min 1), magnitude
matters and the enclosed breach prices proportionally (all-six interior,
fence breach share excluded):

| Case | Flat total | Pro-rata total | vs k10 faucet 4w·4c·2m/day |
|---|---|---|---|
| S3, f=0.25 | 12w·4c·3m | **4w·2c·2m** (every type 1–2 units) | ≈1 day (metal-bound) |
| S7, f=0.25 | 12w·4c·3m | **5w·2c·2m** (stash 2w, rest 1s) | ≈1 day + 1w |
| S3, open f=1 | 12w·4c·3m | 6w·2c·2m | breach premium over closed gate stays real |
| S7, open f=1 | 12w·4c·3m | 11w·3m·4c (most types at cap) | ≈3 wood-days |
| Closed gate S3/S7 | 5w·1m / 5w·1m | 4w·1m / 5w·1m (gate at cap, chip 1–2w) | cheapest night — intended |

Closed-vs-breach premium under pro-rata+floored breach (S3): closed
4w·1m vs breach ≈6w·2c·2m (interior 4w·2c·2m + fence 2w) + steal ≤2 —
a felt but survivable price for an open/absent gate, where flat repair
made it 14w·4c·3m. **Sequencing is therefore load-bearing: pro-rata
first commit, floor + telegraphs same release (§6).**

## 4. Enclosure: definition and edge cases

**Today there is no enclosure.** The resolver counts pieces (`:4884`);
`base.js` footprints (`:345-357`) are used for placement/collision only.
S recommendation: keep the count, rename player-facing language from
"enclosed" to "walls standing" (§5), and fix only the floor. A geometric
test is L (§6) because placement is quarter-cell freeform
(`base.js:363`) — corner gaps, diagonal touches, and 0.5 m offsets make
"closed loop" a tolerance decision, not a lookup.

| Edge case | Today / S (count + floor 0.25) | Future geometric (L sketch) |
|---|---|---|
| Partial perimeter, scattered pieces | Linear credit 0.25/piece to the floor — a priced choice, keep | No ring ⇒ no credit; binary cliff vs today's gradual curve — needs playtest before replacing count |
| ≥4 pieces anywhere, no loop | Saturates at f=0.25 (intended S behaviour; 4th+ piece = insurance only) | No ring ⇒ f=1 — stricter than the exploit it replaces if ring tolerance is tight |
| True loop of fences around interior | Same as scattered (count only) — loop earns nothing extra in S | f=0.25 **for targets inside the ring** (per-target test on footprint centre, `base.js:345-357` rects, gap ≤0.05 m end/corner contact) |
| Gate open in the loop | Counts full 0.25 credit (`:4884` has no open check) — but if it's the only gate, breach branch runs | Open gate = gap ⇒ ring broken for targets beyond it |
| Gate closed, isolated far corner | **Full absorb** (`:4869,4873`) even with interior wide open — the dominant asymmetry, unchanged by the floor | Ring test must treat a closed gate as one segment only, not global absorb — a resolver rewrite, L only |
| Destroyed piece (hp=0) in loop | Excluded from n; rubble still holds footprint/64-cap until removed (`base.js:382,387-391`) but earns nothing | Gap ⇒ ring broken |
| 1-hp intact piece | Full 0.25 credit tonight (n sampled pre-damage, `:4884` before `:4897` apply) | Segment counts until destroyed — same |
| Interior piece outside the loop, others inside | Same global f for all (no per-target logic exists) | Outside target gets f=1 (or unfloored count credit — decide at L, not S) |
| Duplicate interior pieces | Only `firstOf(type)` (list order) is ever hit (`:4868`); 2nd+ immune at any f | Per-target enclosure would finally differentiate duplicates — L actors work |
| Site polygon edge as a "wall" | Not a segment; pieces must sit inside corners (`base.js:384-385`) | Decide explicitly: boundary-as-segment would make edge placement free credit |

## 5. Telegraph copy — incl. the k7 metal wall

Surfaces: Golden/Dusk `raidSay` + objective hold (`:4919-4943`), palette
repair line (`:5114-5118`, `missingCost` `:4392-4394`), dawn report
(`:4902-4904`). Keep the existing prefix for continuity; all strings
phone-clamp-safe (raidflow: objective is 2-line clamped).

**Golden (branch-aware; replaces the unconditional line `:4922`):**

- Closed intact gate: `Tonight: {S} raiders, strength {30·S}. Gate shut — it takes the hit. Repair or run.`
- Breach, n≥3: `Tonight: {S} raiders, strength {30·S}. No shut gate: at least 25% of interior damage gets through. Shut a gate or repair.`
- Breach, n<3: `Tonight: {S} raiders, strength {30·S}. {n} wall(s) standing: interior ×{100−25n}%. Shut the gate.`

**Dusk add-on** (appended to the `:4934` damaged-list line):
`Even with walls up, ≥25% hits the interior tonight.` — only in breach
branch; never claim "safe" for scattered walls (§4).

**Metal-wall clause** (the k7 edge: faucet pays 0 metal/day below node
index 7/toolbox-scrap, `scavenge.js:190-192`, transfer scrap→metal
`:4352`; gate repair itself needs 1m at cap). Fire when a due repair
costs metal the wallet lacks (`inventory.metal < cost.metal`):

- Palette repair reason: `Repair needs {missingCost} — metal: push past the first 7 nodes (toolbox scrap → metal).`
- Dawn footer (after `:4904` lines): `Metal repairs due — no metal held: toolbox past node 7 pays scrap.`
- Safehouse button (sibling lane, cross-ref only): `Safehouse 12w·6m — you have {w}w·{m}m · metal: search deeper (toolbox, route end)` (`SWARM3_20261214_safehouse.md` Risk 1a).

Note the floor's bite lands hardest here: the k7-viable defence is the
wood-only fence path, and the kit's 2m buys the gate once — after that a
k7-only player cannot rebuy closed-gate absorb, so the 25% bleed is
unavoidable until they deepen runs. The clause must therefore appear at
Golden (decision time), not only at dawn.

## 6. Top risks

1. **Closed-gate-anywhere still dominates.** One shut gate = total absorb
   regardless of geometry (`:4869`); the floor only prices the breach
   branch. Players who learn "shut gate = immune" never engage the floor;
   copy must say "gate shut", never "enclosed/safe" (§4–5).
2. **Floor without pro-rata = stealth tax.** 1–6 hp chips bill full
   half-cost per type (12w·4c·3m all-six, §3). Mitigation is sequencing,
   not copy: pro-rata lands first in the same release.
3. **k7 metal wall compounds.** Fence path is k7-affordable; gate repair,
   workbench/collector repair, and Safehouse (6m) are not (0m/day).
   Without the §5 metal clause + a next-raid countdown (raidflow M),
   the first floored breach night reads as an invisible wall.
4. **`firstOf` + spill + steal bypass the headline number.** Duplicates
   immune; spill to stash is unfactored (fence at 10 hp, S7: spill 60 +
   floored 15 = 75 to stash); steal fires if a stash merely existed at
   resolution. Any forecast/copy quoting "25%" without the spill term
   is wrong for low-hp first fences — forecast must compute spill (§7 M).
5. **Saturation at n=3.** At FLOOR 0.25 the 4th+ perimeter piece earns
   zero breach credit (only branch/collider/replacement-insurance
   value). Palette must show the cap ("Walls standing: 4 · interior
   ×25% (floor)") or players waste 4w/piece discovering it at dawn.
   FLOOR 0.10 is the knob if the owner wants piece #4 to pay.
6. **1-hp credit / pre-damage snapshot.** n is sampled before damage
   (`:4884` vs apply `:4897`): a 1/80 fence credits full 25% tonight and
   spills tomorrow. Golden forecast using n alone overpromises; Dusk
   already lists hp (`:4930-4934`) — forecast (M) must use live hp.

## 7. Slices (diffs NOT applied)

### S — ship together, in this commit order

1. **Pro-rata repair** (baseprog S1; prerequisite for sane floor pricing):
   `repairCostOf(type, hp, maxHp)` optional args preserve the flat-cap
   probe contract (`:5240`); the three live call sites pass piece hp —
   `:4662` (charge), `:4903` (dawn costStr — must use post-damage hp),
   `:5114` (palette). Rubble (hp=0) = today's flat bill exactly.
2. **Floor one-liner** (unconditional; never gate behind Safehouse):
   ```js
   // :4863 comment: "floored at 0 (§2.2.5)" → "floored at 0.25: a breach always bleeds"
   - const factor = Math.max(0, 1 - 0.25 * intactPerim);
   + const factor = Math.max(0.25, 1 - 0.25 * intactPerim);
   ```
3. **Telegraphs**: Golden branch-aware templates (§5) computed from the
   same `closedGate`/`intactPerim` logic — no new state; metal clause in
   palette reason + dawn footer; palette perimeter readout
   (`Walls standing: n · interior ×{max(25,100−25n)}%`) on gate/fence
   selection. Do not release (2) without (1)+(3).

Acceptance: §8 items 1–5, 9.

### M — forecast + countdown (makes the floor decisionable pre-dusk)

Read-only resolver: run today's allocation (closed gate / breach +
spill / `firstOf` / steal / pro-rata costs) against live pieces without
applying, show exact per-piece hp loss + repair total at Golden
(raidflow S4); add "next raid: Day N" to the day line on non-raid days.
No math changes. Acceptance: §8 items 6, 8.

### L — geometry (only with playtest + actors)

Per-target enclosure per §4 sketch (ring of intact fence + closed-gate
segments, gap tolerance on `base.footprint()` rects, target-centre
inside test), replacing or hybridising count credit; raider actors
calling `applyDamage` (`:4815-4819`) make approach-side real. Mk2 walls
(baseprog M2) remain the alternative sink for surplus defense spend.
No L item changes §2 floors for unenclosed targets.

## 8. Proof bar

Headless sims over shipped constants (`RAID_DMG`, `raidStrength`,
piece costs/hp), JS rounding, fixtures for each branch:

1. **Table fidelity**: every cell of §2.1–2.2 reproduced exactly
   (S3/5/7 × n=0/1/2/3/4/8 × Floors 0/.1/.25/.5), incl. per-piece splits.
2. **Exploit regression**: 4 scattered fences + all six interior types,
   no closed gate: S3 interior = 22 (6/5/4/3/3/1), S7 = 51 (15/12/9/6/6/3)
   — never 0; dawn lines exist for every damaged type.
3. **Unchanged branches**: open n=0 = today at all S; closed gate =
   45/75/105 + chip 10/17/23, interior 0, no steal; gate never one-shot
   at cap (105<120); salvage: n=3 ≡ n=4 ≡ n=8 interior (asserted intent).
4. **Bypasses pinned**: first fence 10 hp @S7 breach → stash takes
   spill 60 + factored share; duplicate stash/garden undamaged
   (`firstOf`); steal eligibility predates stash destruction;
   rubble fence excluded from n, 1-hp fence included.
5. **Pro-rata ledger**: 8 types × hp fractions {0,.25,.5,.75,.9,1} —
   equals §3 formula, ≤ rebuild-net, rubble = today; floored chips bill
   S3 4w·2c·2m / S7 5w·2c·2m (all-six); palette, dawn, and probe costs
   all match the actual charge.
6. **Forecast (M)**: read-only allocation == applied allocation on
   seeded fixtures incl. spill case; Golden string branch-correct.
7. **Metal wall**: k7 fixture (metal held 0, gate damaged) → Golden,
   palette, and dawn copy all carry the toolbox/scrap clause; k10
   fixture with metal ≥ cost → clause absent; no string truncates at
   390 px objective clamp.
8. **Persistence**: no save-shape change (hp only) — pre-change saves
   load, raid damage and gate state survive reload; site switch
   recounts n per active site only.
9. **Phone (acceptance, not desktop evidence)**: real Safari portrait
   ~390×844, ≥44 px targets — Golden/Dusk copy readable one-handed
   before the decision window closes, palette readout legible, no
   console errors; fixtures labelled as fixtures.

Skipped: browser/phone run and any code change (cloud/light brief);
geometric enclosure prototyped only as §4 sketch.
Risk the owner must know: FLOOR 0.25 makes the 4th+ wall piece worthless
*as breach credit* (Risk 5) — if that feels wrong in playtest, the knob
is 0.10 (piece #4 pays, #5 capped), not a geometry rewrite.

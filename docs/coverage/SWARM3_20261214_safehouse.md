# SWARM3 20261214 — Safehouse gate design (baseprog M1)

Sources via junction, game HEAD `93fc92e` (`80d325f` + boss batch1: sun
ownership, skate/longboard drag 0.40, fps time-EMA, inventory quarantine,
`clearTransientOverlays`, audio compressor — verified by grep/`git show`;
none touches base/defense, so all line cites below are current-HEAD):
`web/base.js`, `web/game.js` targeted (wallet/palette/repair/raid/death/site),
`web/scavenge.js:187-196`, `data/game/base_pieces.json`,
`docs/SURVIVAL_DESIGN.md:189,254-297`, siblings
`SWARM3_20261214_baseprog.md` (M1), `SWARM3_20261214_endless.md` (Option C M1/M2),
`SWARM3_20261214_garden.md` (sequencing). Cloud/light only; no code, no browser.
**Code governs where docs are stale.**

## Verdict

**Adopt 12w·6m at an intact campfire, per-site, unlocking Tier-1 placement
(workbench, water_collector, garden_plot) + bedroll wake-point; defense floor
is NOT a Safehouse perk (ship it unconditional).** The gate lands Day 3
(perfect hoarder) / Day 4 (typical spender) / Day 5 (gate-first kit path) —
the brief's ~Day 4–5 band for a real player — and is the first build gate in
the game: today all 8 pieces are Day-1 palette items gated only by afford
(`web/game.js:5072-5076,5122`), and the campfire, the design's own upgrade
point (`SURVIVAL_DESIGN.md:296-297`), is mechanically inert (§1). One hard
edge must ship telegraphed, not discovered: post-crate-fix the k7 faucet pays
**0 metal/day** (`web/scavenge.js:190` crate `['wood','wood']`), so a
k7-only player can *never* afford 6 metal — the gate silently requires
reaching node 7 (toolbox scrap 2). Name that in the palette reason (§3,
Risk 1) or take the compensating toolbox swap as an owner knob.

## Glossary (6)

| Term | Meaning |
|---|---|
| Safehouse gate | One-time 12w·6m purchase at an intact campfire that unlocks Tier-1 placement at that site (design Tier 0→1, `SURVIVAL_DESIGN.md:288-290`) |
| Tier-1 pieces | workbench, water_collector, garden_plot — placeable only post-Safehouse; everything else (campfire, bedroll, stash, fence, gate) is Tier 0, Day-1 |
| k7 / k10 faucet | Wallet/day at 7-node / 10-node clears, post-crate-fix: **k7 = 4w·1c·0m, k10 = 4w·4c·2m** (`scavenge.js:187-196`; §3) |
| Defense floor | Minimum breach interior-damage factor; today 0 (`game.js:4885`), proposed 0.25 unconditional — a bugfix, not gate content |
| Grandfathering | Pre-Safehouse Tier-1 pieces already placed stay placed/repairable; only *new* placement locks |
| Intact prerequisite | Campfire with hp>0 at the active site; rubble (hp=0) blocks purchase until repaired (3w) |

## 1. Current campfire / defense audit [CODE]

### 1.1 Campfire today: a raid sponge

| Fact | Evidence |
|---|---|
| Pure visual builder (stone ring, logs, cloth cone, soil disc); no light/flame/cook/upgrade code anywhere | `web/base.js:71-83`; `grep safehouse web/` = 0 hits |
| Cost **5 wood**, hp **60**, 1×1 m | `data/game/base_pieces.json:4` |
| Walk-through (no collider, rubble also skipped) | `web/game.js:4474` (`BASE_WALKTHROUGH`), `:4537-4538` |
| Only mechanically targeted as first-of-type interior raid victim, dmg 10 base | `web/game.js:4711,4888-4892` |
| Design intent unimplemented: "Core; light, cook. Also the upgrade point" / "stand there, hold E, pay the cost" | `SURVIVAL_DESIGN.md:254,296-297` |
| Palette offers all 8 types Day 1; sole gate is `canAfford` | `web/game.js:5072-5076` (tap), `:5122` (`aria-disabled`) |
| Repair flat `ceil(cost/2)` = **3 wood**, full restore, from anywhere (no campfire/workbench proximity) | `web/game.js:4650-4652,4655-4687` |
| Remove refund hp-scaled `⌊cost·hp/maxHp⌋` (rubble 0) | `web/game.js:4419-4428` |

### 1.2 Defense today (the numbers Safehouse must not disturb)

| Fact | Evidence |
|---|---|
| `RAID_DMG`: gate 45, fence 30, fenceChip 10, stash 25, workbench 20, collector 15, campfire 10, garden 10, bedroll 5 | `web/game.js:4711` |
| `S = min(7, 3+⌊(d−4)/2⌋)`; cadence night 4 then every 3rd; dmg `round(amt·S/3)` | `:4716-4718,4724-4726,4733` |
| Closed intact gate absorbs all: gate + first-fence chip, interior untouched, no steal | `:4873-4875` |
| Breach: first fence 30-share (spill past 0 → stash), then interior first-of-type × factor `max(0, 1−0.25·intactPerim)` — **floor 0**: any 4 perimeter pieces anywhere zero all interior damage | `:4877-4894` (`:4884-4885` factor) |
| Steal only on breach with intact stash: `min(2, ⌊largest/2⌋, ⌊total/10⌋)` | `:4822-4839,4895` |
| Only the *first* intact piece per type is ever damaged (2nd+ raid-proof) | `:4868` (`firstOf`) |
| Death: −1 largest wallet stock, same-day re-enter; respawn is always the entrance (`survival.spawn`), bedroll has no wake code | `:4844-4857,6117`; `placePlayer :6689-6694` |
| Caps: 64 pieces hard; rubble keeps footprint/overlap until repaired/removed | `web/base.js:18,382,387-391` |

Net: of 8 pieces, campfire/bedroll/stash/workbench/collector/garden are inert
sponges (baseprog gap 2, re-verified). A Safehouse that unlocks three more
sponges is a gate to nothing unless its unlock bundle includes verbs (§2) —
bedroll wake-point and the garden-lane dawn yields are sequenced with it.

## 2. Safehouse spec [REC]

**Purchase.** One-time **12 wood · 6 metal**, all-or-nothing via the existing
`canAfford` (`game.js:4389-4391`), at an **intact campfire (hp>0) at the
active site**. Total tier investment on the campfire path: campfire 5w +
Safehouse 12w·6m = **17w·6m** (+ bedroll 4c optional). Palette button in build
mode (Repair-button precedent, `game.js:5050-5056`, ≥44 px): always visible,
disabled with reason when unmet — never silently absent. No world-proximity /
hold-E requirement in S/M (repair-from-anywhere precedent `:4655`); proximity
ritual is L (§4).

**Unlocks (the whole bundle, stated once):**
1. **Placement** of Tier-1 pieces (workbench, water_collector, garden_plot)
   at that site. Tap on a locked button toasts the reason and never arms the
   ghost (`:5072-5075` pattern); `basePlaceAt` re-checks shell-side before
   charging (`:4398` pattern, defense-in-depth — a stale ghost can never
   place a locked piece free).
2. **Bedroll wake-point**: death respawns at an intact bedroll's footprint
   centre instead of entrance spawn (`:6689-6694` branch), keeping the −1
   penalty (`:4844`). Rubble/absent bedroll → entrance. This gives Safehouse
   a verb on Day 4–5, before any dawn yield exists.
3. (Later layer, not Safehouse itself) Mk2 upgrades additionally require an
   intact workbench — endless M2. Safehouse is necessary, not sufficient,
   for Mk2.

**Explicit non-unlocks.** No raid-math change; the defense floor
`max(0.25, 1−0.25·n)` (`:4885`) ships **unconditional in S** — making it a
perk would entrench the 4-fence exploit for everyone pre-Day-4. No campfire
aura: once bought, the unlock **persists** even if the campfire is later
destroyed/removed (aura-revocation double-punishes a breach night; repair is
3w and dawn report already names damage). No production by itself: garden/
collector dawn yields are the garden lane's M slice (needs-S dependent) —
Safehouse only gates their *placement*, sequenced before it (§3.3).

**Persistence.** Shell-side `rsw.base.safehouse.v1` = `{siteId: true}`, the
gate-state precedent (`game.js:4475-4491`: key, save/load, per-site map).
Not in `web/base.js` (module owns no inventory, `:3-5`) and no
`BASE_VERSION` bump. Old saves default locked; **grandfathering**: already-
placed Tier-1 pieces stay, and remain repairable/removable — only new
placement locks. Per-site: switching site re-locks with the reason naming
the site (site line precedent `:5103`).

**Transaction + failure states** (D6 pattern, repair `:4664-4680`):

| State | Behaviour |
|---|---|
| No campfire at site | Button disabled: "Build a Campfire first" |
| Campfire rubble (hp=0) | Disabled: "Campfire destroyed — repair 3 wood" (`ceil(5/2)`, `:4652`) |
| Insufficient wallet | Disabled + toast `missingCost` (`:4392-4394`); never partial-deduct |
| Affords, tap | Deduct 12w·6m → `saveInventory()` verified **and** flag save verified; either fails → roll both back, toast "Safehouse not saved — not charged" (repair precedent `:4670-4677`) |
| Already owned | Button reads "Safehouse ✓", disabled; tap charges nothing (exactly-once) |
| Campfire destroyed post-purchase | Unlock persists; Tier-1 placement/repair continue |
| Site switch pre-purchase | Re-locks at new site; reason names that site |
| Reload mid/post purchase | Atomic-or-reverted (above); reload after verified save shows owned |

## 3. Gating numbers vs faucets (post-crate-fix) [CODE-derived]

Faucet re-derived from `lootFor` (`scavenge.js:187-196`, crate `['wood','wood']`
`:190`): nodes 0–9 pay wood1·water2·parts3·meds1·fuel2·wood3·food1·scrap2·
meds3·fuel1 → transfer 1:1 (`game.js:4352`) gives **k7 = 4w·1c·0m** (nodes
0–6), **k10 = 4w·4c·2m**. Kit 10w·6c·2m (`game.js:4226`). Days 2–4 are 210 s
(`:101-105`), so k10 is bike-reachable from Day 2; metal exists at exactly
one node (index 7, scrap 2, `scavenge.js:192`).

### 3.1 Worked affordability (script-verified from the constants above)

| Archetype | Day 1 | Day 2 | Day 3 | Day 4 | Day 5 | **Safehouse** |
|---|---|---|---|---|---|---|
| **A. Campfire path, hoarder** (campfire+bedroll D1, k7 D1, k10 after) | 9w·3c·2m | 13w·7c·4m | 17w·11c·6m | — | — | **Day 3** (leaves 5w·11c·0m; night-4 S3 repair 3w·1m unpayable until D4 earnings — harmless, gate at 75 hp) |
| **B. Typical spender** (A + gate 6w·2m on D2) | 9w·3c·2m | 7w·7c·2m | 11w·11c·4m | 15w·15c·6m | — | **Day 4** (leaves 3w·15c·0m — buys the gate *before* that night's raid repair; see Risk 2) |
| **C. Gate-first kit path** (gate+fence D1 = whole kit; campfire D2) | 4w·7c·0m | 3w·11c·2m | 7w·15c·4m | 11w·19c·6m *(short 1w)* | 15w·23c·8m | **Day 5** |
| **D. k7-only forever** (≤7 nodes/day) | metal 0/day | 0/day | 0/day | 0/day | 0/day | **Never** — kit 2m < 6m, no faucet. Must be telegraphed (Risk 1) |

From zero stock (no kit): 12w·6m = **3 k10-days** (wood ⌈12/4⌉=3, metal
⌈6/2⌉=3) — the 12w·6m pair is deliberately balanced so neither resource
dominates. Day 1 itself is impossible on every path (max 9w·2m after campfire
path spend, before any gate). The original design cost (20 scrap + 10 wood,
`SURVIVAL_DESIGN.md:189`) maps to 10w·20m in wallet units = 10 metal-days —
rejected; 12w·6m is the wallet-unit recalibration (baseprog M1, endless M1).

### 3.2 What the gate delays (sequencing)

- **Garden lane behind Safehouse**: garden (4w) is kit-affordable Day 1, but
  placement locks until ≈Day 4–5, so its first dawn yield lands Day 5–6 —
  after the Day-4 raid, not instead of being ready for it
  (`SWARM3_20261214_garden.md` §2.2/§4-M). Ship the placement lock with or
  before garden production, never after.
- **Workbench** (8w·4m) becomes *placeable* at Safehouse; cumulative metal
  (6m gate + 4m bench) ≈ Day 6–7 at k10 — inside endless Option C's M2
  window (Mk2 behind intact workbench). No number here changes endless M2–M4.
- **Raid calendar untouched**: nights 4/7/10… (`:4726`), S cap 7 (`:4718`).
  Safehouse is a placement/wake gate, not a difficulty lever.

## 4. Top risks

1. **k7 metal wall (the load-bearing risk).** Post-crate-fix, metal/day is
   binary: 0 below node 7, 2 at k8+. A cautious ≤k7 player hits an
   *invisible* ∞ wall — worst outcome is discovering it at the campfire with
   no next step named. Mitigations (pick one, owner knob): (a) palette reason
   shows progress + source: "Safehouse 12w·6m — you have 9w·2m · metal:
   search deeper (toolbox, route end)"; (b) economy doc's compensating
   one-liner toolbox `pick[0]` parts→scrap (`scavenge.js:192`): k7 metal
   0→3/day, k10 2→5/day — Safehouse then ≈Day 3–4 even at k7, but parts
   faucet (no sink today) dies. (a) alone ships in S; (b) is a faucet change
   and must not ride along silently.
2. **Day-4 metal collision.** Archetype B buys Safehouse Day 4 → 0m left,
   night-4 gate repair needs 1m (`ceil(2/2)`, S3 gate −45 → 75 hp). Not a
   soft-lock (gate survives 2 more raids unrepaired; D5 k10 refunds 2m), but
   the dawn report/telegraph (`:4921-4925`) should not present repair as
   urgent the same night the unlock drains metal. Palette reason can note
   "repair tonight needs 1 metal" — or accept and state it (§5 proof).
3. **Gate to inert pieces.** If Safehouse ships before garden production +
   bedroll wake, the unlock buys workbench/collector/garden sponges — the
   Day-1 palette problem renamed. S ships the lock + wake verb; M must land
   production before the gate feels like content (sequencing §3.2).
4. **Per-site re-lock confusion.** Player buys Safehouse at site A, switches
   to site B, Tier-1 buttons refuse with no cause visible. Reason must name
   the site and the campfire there ("No Safehouse at {site} — upgrade at its
   Campfire"); free switching (`cycleSite`) makes this a Day-1-after-purchase
   certainty, not an edge case.
5. **Grandfathering reads as a bug.** Existing Tier-1 placements at an
   un-upgraded site (any save built pre-gate) stay usable while new placement
   refuses — support/player confusion unless the palette says "existing
   pieces stay; new Tier-1 needs Safehouse". One line in the S reason string.
6. **Faucet-retune sensitivity (inherited).** Every day above assumes k10
   metal 2/day. Retune metal first and Safehouse shifts day-for-day (siblings
   warn identically); re-derive §3.1, don't reuse it.

## 5. Slices

### S — gate transaction + palette lock + defense floor (ship first, in order)

1. `rsw.base.safehouse.v1` shell store (gate precedent `:4475-4491`), loaded
   at boot, refreshed on site switch; old saves locked, Tier-1 placement
   refused with reason (§2 strings), existing placements grandfathered.
2. Safehouse palette button + D6-atomic purchase (§2 table); `basePlaceAt`
   shell re-check so a locked type can never charge or place.
3. Defense floor one-liner **unconditional**: `Math.max(0.25, 1−0.25·n)`
   (`:4885`). Independent of Safehouse; ship in the same slice, never gated.

Acceptance: §6 items 1–6, 9.

### M — unlock bundle becomes content

1. Bedroll wake-point post-Safehouse (§2.2; `placePlayer` branch).
2. Garden-lane dawn production behind the placement gate (needs-S
   persistence + levy first — garden doc §4-S/M; Safehouse is its placement
   prerequisite, yields unchanged: +2 food / +2 water).
3. Workbench-intact read exposed for endless M2 (Mk2 prerequisite flag);
   Safehouse itself stays purchase-only.

Acceptance: §6 items 7–8 + garden lane proof bar.

### L — tier ceremony + Compound

Campfire-proximity purchase ritual (stand at intact campfire, hold USE —
the design's `:296` verb, touch ≥44 px); Compound tier (endless L1/L2:
second-site claim cost, Mk2/Mk3, S-uncap behind Mk2 gate, Beacon sink at the
campfire reusing this transaction). None of L changes §3.1 numbers.

## 6. Proof bar

Headless sims over shipped constants (`lootFor` 0–9, kit, costs,
`raidStrength`), three archetypes A–D from §3.1:

1. **Affordability table**: A affords Day 3, B Day 4, C Day 5 (11w·6m
   short-1w Day 4), D never (metal faucet 0 at k7) — wallet after purchase
   exactly as tabled; Day-1 purchase impossible on all paths.
2. **Refusals**: no-campfire / rubble-campfire / insufficient-metal each
   disable with their reason string (Risk 1 wording present); tap on locked
   Tier-1 toasts, ghost never arms, wallet unchanged.
3. **Exactly-once + atomicity**: purchase deducts 12w·6m once; repeat tap
   no-ops; simulated save failure (wallet or flag) rolls back both — reload
   shows either fully owned-and-charged or fully locked-and-unpaid.
4. **Persistence**: reload retains ownership; site switch re-locks at the
   new site and the reason names it; switching back restores.
5. **Grandfathering**: pre-placed Tier-1 piece at a locked site remains,
   repairable (3w-class flat today) and removable (hp-scaled refund);
   *new* placement of that type refuses until purchase.
6. **Defense floor (S companion)**: closed-gate days 4/7/10/13/16 damage
   unchanged (45/60/90/105/105); 4-perimeter breach interior factor = 0.25,
   stash damage > 0 (S7 breach ≈58·0.25 ≈ 15 hp, not 0).
7. **Wake-point (M)**: death with Safehouse + intact bedroll → respawn at
   bedroll centre; rubble/no bedroll/or no Safehouse → entrance spawn;
   −1 penalty unchanged in all branches.
8. **Garden sequencing (M, with garden lane)**: garden/collector placement
   refused pre-Safehouse, allowed post; first dawn yield ≥1 dawn after
   placement; garden lane's §5 ledger unchanged.
9. **Phone (acceptance, not desktop evidence)**: real Safari portrait
   ~390×844, ≥44 px targets — Safehouse button readable with reason text,
   purchase confirm tappable one-handed, no console errors; re-verify
   against a Day-4 fixture save, labelled fixture wherever shown.

Skipped: browser/phone verification and any code change (cloud/light brief).
Risk the owner must know: Risk 1 is a decision, not a detail — ship the
k7-metal telegraph (a) in S, or take the toolbox faucet swap (b) as its own
sliced change; shipping the gate with neither recreates the crate-fix bug
class (a silent early-game wall) one tier up.

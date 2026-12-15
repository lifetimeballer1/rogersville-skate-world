# SWARM3 2026-12-14 — Base piece health / damage model audit

Scope, via junction only, cloud/light: read-only audit of the underlying
damage numbers at HEAD `93fc92e` (verified by `git log`/`rev-parse` this
pass: `93fc92e boss batch1: survival sun ownership…`). No code edited, no
browser/phone run. Companion lane `SWARM3_20261214_repairflow.md` specs the
dawn repair UX and the pro-rata S1 repair cost; this audit owns the damage
model those costs must price. All `file:line` are HEAD `93fc92e`.

## Verdict

**CONDITIONAL PASS as an MVP raid sink, FAIL as a scalable damage model.**
The S=3 table is internally coherent (gate 45 < 120 hp, cap S=7 ⇒ 105 < 120,
so a full gate is never one-shot — `web/game.js:4711–4719`), and every piece
type has a raid share. But four structural degeneracies sit at starter-base
scale: (1) `firstOf`-only targeting makes duplicate pieces raid-immune;
(2) the perimeter defense factor hits exactly 0 at ≥4 intact gate/fence
pieces (`web/game.js:4884–4888`), which the starter base already exceeds, so
interior damage is zero even on a breach; (3) a closed-gate hit that destroys
the gate wastes its overflow (no spill, unlike fence→stash `:4882`); and
(4) S=5 never occurs on a shipped raid night (cadence days 4/7/10/13 ⇒
S = 3/4/6/7, `web/game.js:4716–4727`). Physical Hollow damage is a separate
model that never touches piece hp at all (split detailed below). Tune the
S/M slices before adding piece copies, tiers, or Hollow-vs-piece attacks —
each new feature multiplies these degeneracies.

## Glossary (6)

1. **S** — raid strength, `raidStrength(day) = min(7, 3+⌊(day−4)/2⌋)`
   (`web/game.js:4716–4719`); all shares scale `round(amt·S/3)` (`:4733`).
2. **`firstOf(type)`** — first piece of a type with hp>0 in list order
   (`web/game.js:4867–4868`). The only raid target of that type each raid.
3. **Gate-absorb (closed path)** — if a closed intact gate exists, it takes
   the gate share and the first fence chips; no interior damage, no steal
   (`web/game.js:4869–4875`).
4. **Breach path** — no closed intact gate: first fence takes the breach
   share (overflow spills to stash), interior takes shares × defense
   factor, steal becomes eligible (`web/game.js:4876–4896`).
5. **Rubble** — hp≤0 state: persists clamped `0..maxHp`
   (`web/base.js:434–437`), renders squashed to 30% height
   (`web/base.js:253–254,306–314`), and loses its collider
   (`web/game.js:4538`). Binary only — partial damage looks intact.
6. **Abstract vs physical damage** — raid damage is a dawn calculation in
   `resolveRaidNight` (`web/game.js:4864–4913`); Hollow are live actors that
   collide with pieces but only damage the *player* (`:6828–6833`).

## Per-piece hp / damage table (HEAD `93fc92e`, verified)

Max hp and cost from `data/game/base_pieces.json:4–11`; S=3 base shares from
`RAID_DMG` (`web/game.js:4711`), scaled `round(amt·S/3)` (`:4733`). Flat
repair today = `ceil(C/2)` per resource, damage-blind
(`web/game.js:4650–4654`); pro-rata S1 is specced in the repairflow lane,
not shipped. Hits-to-destroy = from full hp, constant S, defense factor 1
(breach path with an eroded perimeter; starter-base factor is 0 — see
worked examples).

| Piece | Cost | Max hp | Raid share S=3 → S=3/S=5/S=7 | Path / notes | Hits to destroy S3/S5/S7 | Flat repair |
|---|---|---|---|---|---|---|
| campfire | 5w (`base_pieces.json:4`) | 60 | 10 → 10/17/23 | Interior, breach only (`game.js:4892`); walkthrough, never collides (`:4474,4537`) | 6/4/3 | 3w |
| bedroll | 4c (`:5`) | 40 | 5 → 5/8/12 | Interior (`:4894`); walkthrough (`:4474`) | 8/5/4 | 2c |
| stash | 6w (`:6`) | 80 | 25 → 25/42/58 | Interior (`:4889`) **plus** fence overflow spill (`:4887`); its existence gates wallet steal (`:4895,4824–4831`) | 4/2/2 | 3w |
| fence | 4w (`:7`) | 80 | main 30 → 30/50/70; chip 10 → 10/17/23 | Chip on closed path (`:4875`); main on breach (`:4880–4882`); perimeter for defense factor (`:4884`) | main 3/2/2; chip 8/5/4 | 2w |
| gate | 6w·2m (`:8`) | 120 | 45 → 45/75/105 | Closed path only (`:4874`). **On breach path an open/rubble gate takes 0 raid damage** — it is never an allocation target there (`:4876–4894`) | 3/2/2 | 3w·1m |
| workbench | 8w·4m (`:9`) | 100 | 20 → 20/33/47 | Interior (`:4890`) | 5/4/3 | 4w·2m |
| water_collector | 3c·2m (`:10`) | 70 | 15 → 15/25/35 | Interior (`:4891`) | 5/3/2 | 2c·1m |
| garden_plot | 4w (`:11`) | 50 | 10 → 10/17/23 | Interior (`:4893`); walkthrough (`:4474`) | 5/3/3 | 2w |

Cross-cutting mechanics, all verified in `web/game.js`:

- **Allocation is type-keyed, list-ordered, first-intact-only.** `intact =
  p.hp > 0` (`:4867`); `firstOf` returns the first match (`:4868`). A piece
  at 1 hp absorbs exactly as much as a full one, every raid, until destroyed.
  Second copies of any type are never raid targets while the first lives.
- **Clamp and aggregation.** `applyBaseDamage` sums entries per index,
  clamps `0..maxHp`, reports actual `before−after` (`:4760–4782`). Overflow
  past 0 is lost except fence→stash spill, precomputed from pre-damage hp
  (`:4882,4887`). One batched save-verified round-trip, revert-all on
  failure (`:4785–4803`).
- **Defense factor.** `factor = max(0, 1 − 0.25·intactPerimeter)` where
  perimeter = intact gates+fences however damaged/open (`:4884–4885`).
  Interior amount = `round(raidScaled(amt)·factor)` (`:4888`).
- **Gate-absorb is binary.** Any closed *intact* gate
  (`:4869`, open-state via `isGateOpen` `:4492–4497`) selects the closed
  path wholesale: gate share + fence chip, nothing interior, `stealEligible`
  stays false (`:4872–4875,4899`). If that gate is destroyed by the hit,
  the excess over its remaining hp is simply gone — no spill.
- **No decay, no other damage source in the module.** hp is stored but the
  base module never damages it and no decay timer exists
  (`web/base.js` persistence `:412–437`; shell comment `game.js:4642–4649`).
  The per-hit contract `applyDamage(index, amount)` (`:4812–4820`) exists
  for "future raider actors" and has **zero callers** (grep `web/`:
  definition + wrapper only). The raid resolver is the sole damage caller.
- **Rubble consequences are consistent:** squash visual
  (`web/base.js:310–314,333`), no collider (`game.js:4538`), no gate
  panel/leaf (`:4582`), remove-refund 0 (`:4419–4428,4422`), repair from
  rubble at the same flat cost then colliders/panel return on rebuild
  (`:4661–4667,4684`). Walkthrough types (campfire/bedroll/garden,
  `:4474`) never collide at any hp. Gate open-state key survives rubble
  (pruned only when the piece leaves the site, `:4536,4547–4552`).
- **Partial damage is invisible in-world:** meshes split only into intact
  vs `hp≤0` merged sets (`web/base.js:306–333`); 1–99% damage renders
  identical to full. (Repairflow lane owns the marker fix.)
- **No tests reference the model:** grep `tests/` for
  `raidStrength|resolveRaidNight|applyBaseDamage|RAID_DMG` = 0 matches.

## S-curve worked examples vs the starter base

Starter base (reference layout, `docs/SURVIVAL_BALANCE.md:137–138`):
**1 closed gate + 4 fences + stash + workbench + campfire + bedroll**,
all full hp (gate 120/120, fences 80/80, stash 80/80, workbench 100/100,
campfire 60/60, bedroll 40/40). No collector/garden in starter. Scaled
values computed as `Math.round(amt·S/3)` and verified by execution this
pass (node); S=5 rows are the hypothetical the brief asks for — see the
cadence warning under the tables.

### Closed path (gate shut) — fresh starter, one raid each

| S | Gate −dmg → hp left | First fence −chip → hp left | Everything else | Flat repair bill (today) |
|---|---|---|---|---|
| 3 (Day 4, actual) | −45 → 75/120 | −10 → 70/80 | untouched; no steal | 5w·1m (gate 3w1m + fence 2w) |
| 5 (hypothetical) | −75 → 45/120 | −17 → 63/80 | untouched; no steal | 5w·1m (identical) |
| 7 (Day 13+, actual if fresh) | −105 → 15/120 | −23 → 57/80 | untouched; no steal | 5w·1m (identical) |

- Unrepaired repetition, constant S: gate dies on raid 3 at S=3
  (120→75→30→0, actual −30 on the kill), raid 2 at S=5 (−75 vs 45 left,
  30 wasted) and raid 2 at S=7 (−105 vs 15 left, **90 wasted — no spill**).
- Actual shipped escalating sequence (raid nights 4/7/10/13 ⇒ S=3/4/6/7):
  gate 120 →(−45) 75 →(−60) 15 → destroyed on the 3rd raid (actual −15 of
  the −90 allocation). So an unrepaired starter gate survives exactly two
  raid nights, regardless of the S=7 cap.
- Flat repair makes the S-curve costless in upkeep: S=3→S=7 changes only
  *destruction timing*, never the bill, until rubble forces rebuild-vs-
  repair. Repairflow S1 (pro-rata) restores the gradient; its worked
  closed-path totals are 4w·1m (S3/S4/S6) and 5w·1m (S7) — `SWARM3_…_
  repairflow.md:160–165`.

### Breach path (gate open, or gate rubble) — fresh starter, one raid each

Perimeter intact count = 5 (gate + 4 fences) ⇒ defense factor
`max(0, 1−1.25) = 0` (`web/game.js:4885`). Interior shares all round to 0.

| S | First fence −main → hp left | Interior (stash/workbench/campfire/bedroll) | Steal |
|---|---|---|---|
| 3 | −30 → 50/80 | 0 (factor 0, even though stash/workbench present) | eligible (stash exists, `:4895`): `min(2, ⌊largest/2⌋, ⌊total/10⌋)` (`:4830`) |
| 5 (hypothetical) | −50 → 30/80 | 0 | eligible, same cap |
| 7 | −70 → 10/80 | 0 | eligible, same cap |

Spill example (starter, first fence already at 10 hp, S=3 breach):
allocation 30 vs 10 hp ⇒ fence destroyed (actual −10), spill 20 to stash
(`:4882,4887`) ⇒ stash 80→60/80. That same fence's destruction does not
raise the factor *this* raid — intactPerim is counted pre-damage
(`:4884` before `applyBaseDamage` `:4897`).

Eroded-perimeter reference (factor 0.25 ⇒ 3 intact perimeter; amounts
`round(scaled·0.25)`): at S=3 stash −6, workbench −5, collector −4,
campfire/garden −3, bedroll −1; at S=5 −11/−8/−6/−4/−2; at S=7
−15/−12/−9/−6/−3. Factor 0.5 (2 intact) doubles those; factor 1.0 (0
intact) is the table values in the per-piece section. Note the starter
base only reaches factor >0 after losing 2 of its 5 perimeter pieces.

### Cadence warning: S=5 does not occur

`isRaidNight`: day ≥4 and `(day−4)%3==0` ⇒ nights 4,7,10,13,16…
(`web/game.js:4724–4727`). `raidStrength` on those days = **3,4,6,7,7…**
(`:4718`). S=5 exists only for calendar days 8–9, which are never raid
nights (reachable only via the `forceRaidNight` probe, `:4726`, where S
still follows the calendar). Any tuning or telegraph copy that assumes
3→4→5→6→7 per raid will misprice Day 10 (actually S=6: gate −90, not −75).
The dawn telegraph prints `30·S` (`:4922`) — at the real Day-10 raid that
string says "strength 180" for a 90-hp gate hit.

## Hollow physical vs raid abstract damage (the split)

Two disjoint systems share only the hp field and the collider list:

| Aspect | Raid (abstract) | Hollow swarm (physical) |
|---|---|---|
| Trigger | Dawn resolution at cycle p≥0.8 on raid nights (`game.js:6467ff` context; resolver `:4864`) | Live actors from dusk, spawn ring 24–38 m every 4.5 s, cap `min(18, 3+2·day)` (`:6767–6794`) |
| Targets pieces? | Yes — type-keyed table above | **Never.** No `applyBaseDamage`/`applyDamage` call in the swarm (grep-verified); the contract at `:4815` is callerless |
| Effect on pieces | hp reduction, rubble at 0 | Blocking only: Hollow move with the player's `pushOut` (`:6819–6820`, design comment `:6727–6729`); spawn is pushed out of colliders (`:6774`) |
| Effect on player | Steal ≤2 wallet units (`:4824–4839`) | Contact <1.35 m, 1.2 s cd: −10 player hp (`:6828–6833`); player one-hit-kills Hollow in 2.4 m swing (`:6797–6810`, no Hollow hp exists) |
| Gate/fence meaning | Gate state selects the whole allocation branch; fence is a type counter | Geometry: closed gate/fence rects block (`:4539`); open gate, rubble, and walkthrough types (campfire/bedroll/garden) let Hollow through exactly as they let the player through |
| Height/footprint | Ignored — table is by type string | 2D footprint rect only (`:4540–4544`); `h` in `base_pieces.json` (fence 1.1 m, gate 1.2 m) affects neither model |

Consequences worth owning explicitly: (a) a fence can be physically
immortal against Hollow yet abstractly destroyed by dawn chip damage
behind a closed gate; (b) once rubble, a fence stops blocking Hollow
(`:4538`) — physical breach follows abstract destruction, but only at
hp=0 exactly; a 1-hp fence still stops a Hollow forever; (c) Hollow
spawned inside a rubble/walkthrough footprint stay there (no collider to
push out of, `:6774`), while intact colliders repulse spawns. Neither
model is wrong alone; the risk is players reading physical safety
("Hollow can't hurt my fence") as raid safety.

## Top 5 model risks

1. **`firstOf` concentration + duplicate immunity (`game.js:4868`).**
   Only the first intact copy of each type is ever damaged, in list
   (placement/load) order. A second stash/workbench/collector is
   raid-immune until the first is rubble; a sacrificial first-placed fence
   absorbs all chips/main hits while a 1-hp original never degrades.
   Any future "build two stashes" strategy silently breaks the model's
   intent, and there is no test pinning current behaviour.
2. **Perimeter-count cliff at 4 pieces (`game.js:4884–4888`).** Defense
   factor is a count of intact gate+fence, position-, enclosure- and
   hp-blind: 4 fences anywhere (the starter base has 5 perimeter) ⇒
   interior damage exactly 0 on the breach path, and a 1-hp fence counts
   the full 25%. The intended "open gate costs double" price
   (`docs/SURVIVAL_BALANCE.md:122–125`) only materializes after the
   perimeter is already eroded — by then the gate-absorb branch is usually
   what the player relies on instead.
3. **Gate overflow waste + binary branch flip (`game.js:4873–4875`).**
   Closed-gate allocation has no spill (unlike fence→stash `:4882`): the
   killing raid at S=7 wastes up to 90 damage, and the *next* raid flips
   wholesale to the breach branch. One toggle (open/closed) or one rubble
   gate switches the entire allocation table; the open gate itself takes
   0 breach damage forever, so leaving it open is abstractly free for the
   gate and only costs the fence/interior shares.
4. **S-curve indexing mismatch (§ above).** Strength follows calendar day
   (`:4718`), cadence skips S=5 (`:4726`), cap plateaus at 7 from Day 13.
   Tuning intent "S rises one step per raid" is false in shipped numbers:
   Day 10 is S=6 (gate −90, 75% of hp in one hit) and nothing ever exceeds
   S=7. Docs/telegraphs quoting S=5 or max-gate-105-by-Day-12 mislead;
   the cap itself (105 < 120, `:4714–4715`) is the only thing preventing
   one-shot gates and depends on nobody raising the cap alone.
5. **Physical/abstract incoherence + dead contract (`game.js:4815,6727ff`).**
   Hollow cannot damage pieces, pieces' `h`/material never enters either
   model, and the documented per-hit `applyDamage` API has zero callers.
   If a later lane wires Hollow→piece attacks through it naively, piece
   hp suddenly drains at physical contact rates (1.2 s/player-hit cadence
   is the only precedent) against numbers tuned for one dawn hit per
   3 days — an unpriced 100× damage-rate change hiding behind an
   already-built API.

## S / M / L tuning slices (numbers owner-approved, not implemented here)

### S — small (hours, table/constant edits in `resolveRaidNight` only)

- **S1 Fix the S-per-raid-night mapping.** Index strength by raid ordinal
  (nights since Day 4: 1st→S3, 2nd→S4, 3rd→S5, 4th→S6, 5th+→S7 cap) or
  re-tune the calendar formula so raid nights land on the intended steps;
  update the Day-10 telegraph expectation (`:4922`). Keep the cap rule
  explicit: max gate share must stay < gate maxHp (105 < 120).
- **S2 Gate spill.** Mirror fence→stash (`:4882,4887`): closed-gate
  overflow past gate hp spills to the first intact fence (actual amounts
  still clamped/reported by `applyBaseDamage` `:4782`). Removes the
  90-damage waste at S=7 and softens the branch cliff by one raid.
- **S3 Target rotation for chips.** Chip/main fence damage rotates among
  intact fences by raid count (e.g. index = raidOrdinal mod intactFences)
  instead of always `firstOf`. One-line allocation change; keeps totals
  identical, kills the permanent sacrificial-fence ordering exploit for
  the perimeter type (interior types stay firstOf until M2).

### M — medium (days, allocation predicates + repair pricing coordination)

- **M1 Perimeter factor from effective hp, not count.** Replace
  `1−0.25·count` (`:4885`) with a sum over intact perimeter of
  `hp/maxHp` (starter fresh = 1+4 = 5 ⇒ still 0; a 1-hp fence contributes
  ~0.01, not 0.25), floored at 0. Preserves fresh-starter numbers, erodes
  gracefully — requires re-running the worked tables above as the spec.
- **M2 Split interior damage across copies.** Interior shares divide
  among intact pieces of the type (equal split, remainder to firstOf) so
  duplicates share risk instead of granting immunity; steal eligibility
  stays tied to any intact stash (`:4895`).
- **M3 Adopt repairflow S1 pricing as the damage-economy link.**
  `min(ceil(C·missing), ceil(C/2))`, min 1/resource (repairflow spec) —
  this is what makes the S-curve felt as upkeep before rubble. Coordinate
  with that lane; do not ship S1 without re-checking S3 worked totals
  (closed path 4w·1m at S3/S4/S6).
- **M4 Breach damage to the open gate.** Give the gate the fence-main-style
  breach share when open (it currently takes 0, `:4876–4894`), so
  open-vs-closed is a price difference on the gate too, not only downstream.

### L — large (only if raiders become actors)

- **L1 Spatial targeting.** Replace list-order `firstOf` with
  nearest-to-invasion-edge (or nearest-to-player-spawn) perimeter piece;
  gate-absorb only if the gate is part of a contiguous enclosure
  (flood-fill over perimeter footprints) rather than merely closed.
- **L2 Wire or delete the physical contract.** Either Hollow attack
  blocked pieces through `applyDamage` (`:4815`) at a *priced* rate
  (per-hit hp ≪ dawn shares, with its own cd), or remove the dead API and
  document physical immunity as the rule. Do not leave it callerless.
- **L3 Piece tiers.** hp multipliers by placed tier (stored alongside hp,
  `web/base.js:416,436` clamp must scale), re-deriving every hits-to-
  destroy cell above; the S7-cap-vs-gate-hp invariant becomes
  `scaledGate(Smax) < tieredGateHp` per tier.

## Proof bar

This pass was light/cloud: code-read + executed arithmetic only, no
browser/phone. Before any slice above ships, require:

- **Headless table (node/probe, exact):** `raidStrength` on raid nights
  4/7/10/13/16 = intended S sequence (post-S1 fix); `raidScaled` for all
  RAID_DMG rows at S=3/4/5/6/7 = the tables in this doc (e.g. gate
  45/60/75/90/105, chip 10/13/17/20/23).
- **Worked-example replay (probe-seeded starter base):** closed S3 ⇒ gate
  75/120, first fence 70/80, others full, no steal; breach-fresh ⇒ first
  fence 50/80 and interior untouched at factor 0 (pins risk 2 until M1);
  spill case ⇒ fence at 10 hp, S3 breach ⇒ fence rubble, stash 60/80.
- **Duplicate pin:** two stashes seeded ⇒ second stash hp unchanged after
  a breach raid (documents current firstOf rule; must flip when M2 lands).
- **Rubble persistence:** destroy a piece, reload ⇒ hp 0 restored
  (`web/base.js:436`), collider absent, gate panel absent if gate;
  repair ⇒ collider present, walk into it blocked.
- **Physical split pin:** Hollow pressed against a closed fence for 30 s
  ⇒ fence hp unchanged, player inside takes contact damage only when
  Hollow reach <1.35 m; rubble fence ⇒ Hollow pass through.
- **Save-failure rollback unchanged:** forced storage failure during a
  raid ⇒ all hp restored, no partial application (`game.js:4795–4802`).
- **On-device (later, phone Safari portrait):** dawn report numbers match
  the seeded table above at Day 4 (S=3 closed) — real numbers from a real
  save, not probe grants. Desktop/probe passes are supporting evidence,
  never the acceptance (house rule).

*Skipped/not checked (light pass): no phone/browser run, no live raid
reproduced; S=5 rows are computed hypotheticals (unreachable on cadence,
flagged above), and starter-base repair totals assume the repairflow
lane's S1 is adopted as specced. Risk the owner must know: if M1/M2 are
skipped, every future copy/tier feature inherits firstOf immunity and
the factor-0 cliff — the degeneracies are in the allocation predicates,
not the hp numbers, and retuning hp alone will not fix them.*

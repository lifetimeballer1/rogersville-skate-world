# SWARM3 2026-12-14 — Dawn repair flow implementation spec

Scope, cloud/light only: targeted audit of current repair in `web/game.js` +
`web/base.js` + `web/survival_hud.js` at HEAD `93fc92e` (verified by grep/read
this pass; line numbers below are 93fc92e, not the older swarm docs), plus the
input contracts in `SWARM3_20261214_raidflow.md` (repair is palette/build-only,
build mode freezes the cycle) and `SWARM3_20261214_baseprog.md` slice S1
(pro-rata capped formula). No code edited, no browser/phone run.

## Verdict

**CONDITIONAL — spec ready, current flow FAILs the moment of need.** The
existing repair core is sound and save-safe (snapshot → load → save-verify →
charge only after, `game.js:4664–4688`), but it is reachable only inside build
mode (`:5055`), which freezes clock/telegraphs/raid/swarm (`:6430`), requires
selecting one piece at a time, charges a flat `ceil(C/2)` even for a 10 hp
chip (`:4650–4654`), and partial damage is invisible in the world
(`base.js:310–333` only squashes hp≤0 rubble). The dawn report already prints
the flat per-piece cost (`:4902–4904`) 6 s before vanishing (`:6454–6461`) —
the cheapest fix is to turn that report into a live, clock-running repair
panel at the active site using baseprog S1 costs. No new save shape is needed:
damaged state derives live from `base.listPieces()` hp vs catalog max.

## Glossary (6)

1. **Dawn repair prompt** — a dismissible HUD panel (not build mode, clock
   running) shown at cycle dawn / survival restart when the active site has
   damaged pieces; offers repair-all, per-piece subset, and Later.
2. **S1 cost** — pro-rata capped repair: `min(ceil(C_r·missing), ceil(C_r/2))`
   per resource, `missing = 1 − hp/maxHp`, minimum 1 per resource if damaged,
   0 if undamaged (baseprog S1).
3. **Repair-all batch** — one panel tap that repairs every damaged piece the
   wallet can afford under the priority rule, in a single save-verified
   base+wallet transaction.
4. **Partial repair** — repairing a subset of damaged pieces (or a subset of
   the batch when funds fall short). Never partial *hp* on one piece:
   each repaired piece goes to full hp or is untouched.
5. **Damage marker** — shell-side overlay (not the merged `base.js` mesh)
   drawn over each hp<max piece so damage is readable in-world.
6. **Build-freeze** — today's cycle stop while build mode is open
   (`game.js:6430` wraps `:6434–6472`). The dawn flow must not join it.

## Current repair audit (HEAD `93fc92e`, verified)

| Surface | file:line | Finding |
|---|---|---|
| Cost formula | `game.js:4650–4654` | `repairCostOf(type)` = flat `ceil(C/2)` per resource, hp-blind. A 1 hp chip and a rubble resurrection cost identically (gate 3w·1m, fence 2w). Signature takes no hp, so palette (`:5114`) and dawn lines (`:4903`) cannot do pro-rata until it changes. |
| Single repair | `game.js:4655–4688` | `repairSelectedPiece()`: needs a selected piece; undamaged → toast+error (`:4661`); unaffordable → `missingCost` toast (`:4663`); snapshot/load/save-verify, revert+no-charge on save failure (`:4670–4677`); charge after (`:4679`); reselection after `load()` clears it (`:4683`); `rebuildBaseColliders()` (`:4684`). This transaction shape is the batch core to generalize. Known inherited wart: if the later `saveInventory()` fails (`:4680`), hp stays repaired but uncharged (`noteSaveOutcome(false)` only) — batch inherits unless fixed deliberately. |
| Palette entry | `game.js:5048–5056, 5109–5119` | Repair button above the grid (44 px, deliberate), label shows `Repair <cost> · hp x/max` via the same flat formula, `aria-disabled` when undamaged/unaffordable. Only call site for the verb besides probes. |
| Build gate | `game.js:5142–5159, 5175–5186` | Survival build (hence repair) only at the active site (`survivalBuildHere` `:5141`, `playerInActiveSite` `:5137–5140`); button hidden elsewhere. Free skate anywhere; timed never. |
| Clock freeze | `game.js:6429–6432, 6454–6472` | `if (!buildMode)` wraps cycle advance, telegraphs (`:6466`), raid resolution at p≥0.8 (`:6467–6470`), `night.update` and `swarm.update` (`:6471–6472`). While the palette is open the night literally cannot arrive. |
| Dawn report | `game.js:6454–6461` (cycle dawn); `:5942–5947` (restart) | Stored lines shown via `hud.intro` fixed 6 s, store cleared same tick (`:6458–6461`, `:5942–5945`). Lines already carry `-N hp (a/b) [DESTROYED] · repair <flat cost>` (`:4902–4904`) — panel content exists, but only as ephemeral text. |
| Damage write path | `game.js:4760–4811` (`applyBaseDamage`), `:4864–4913` (resolver) | Batched `serialize→mutate hp→load→save-verify→rebuildBaseColliders` (`:4804`); allocation by list order `firstOf` (`:4868`), closed intact gate absorbs (`:4873–4875`). Returns `applied[]` with post hp — panel should recompute from live pieces, not trust this older snapshot. |
| World visibility | `base.js:306–333` | `rubble = !(piece.hp > 0)` (`:310`) squashes only destroyed pieces into a merged set (`:321–333`). 1–99% damage renders identical to intact. Merged-by-material means no per-piece tint without splitting meshes. |
| Colliders | `game.js:4535–4546, 4555` | Tail of `town.buildings/buildingBB`; skips walkthrough types (`:4474,4537`), hp≤0 (`:4538`), open gates (`:4539`). Repair (hp→max) therefore *creates* a collider on the existing `rebuildBaseColliders()` call — correct, but pops in under anyone standing there. |
| Gate visuals/state | `game.js:4581–4582, 4612–4624` | Closed panel/open leaf drawn only for hp>0 gates. Gate open-state keys are keyed by type+cell+rot (`:4480`) and pruned only when the piece leaves the site (`:4536,4547–4552`), so a rubbled closed gate closed-restores on repair — spec must say so in the UI. |
| Prompt channel | `survival_hud.js:398–403`; `game.js:6881, 5938` | `hud.prompt(text|null)` is a single non-interactive slot, currently loot-only (`onPrompt`); cleared at survival start (`:5938`). Proximity repair must arbitrate this slot, it cannot just write it. |
| Wallet helpers | `game.js:4390–4395` | `canAfford` / `missingCost` per-resource checks — preview/insufficient copy reuses them verbatim. |
| Absent | grep `web/` + `tests/` | No `repairAll`/`Repair all`, no damaged-piece listing for UI (only telegraph filter `game.js:4929–4934`), no tests referencing `repairCostOf`/`repairSelectedPiece` (0 matches in `tests/`). Exposed probe only: `__rsw.repairCostOf` (`:5240`). |

## Flow spec

### Entry and lifetime

- **Trigger (derived, no new persisted field):** recompute
  `damaged = base.listPieces().filter(p => p.hp < maxHpOf(p.type))`
  (`maxHpOf` `:4728–4732`) for the *active* site on: cycle dawn
  (`:6436–6463`), survival restart report-due path (`:5942–5948`), after
  `applyBaseDamage`, after any repair, on site switch (`:4952ff`, which
  archives the old site first), and on wallet change. If `damaged.length > 0`
  in survival mode, the panel is *available*; it auto-opens once at dawn
  (after the intro card, or replacing its repair lines — see below) and
  otherwise lives as a ≥44 px badge on the clock panel
  (`Damaged: N · Repair all <agg cost>`) until resolved or dismissed for
  the day. Dismiss (`Later`) hides the panel, never the badge.
- **Not build mode:** opening the panel must not call `enterBuildMode()`
  (`:5142`), add `build-mode` class, zero input, or touch the `:6430` gate.
  Clock, telegraphs, raid timer and swarm keep running behind it; the panel
  root is `pointer-events:none` except its buttons (`pointer-events:auto`),
  so it never blocks movement keys/touch, mirroring the intro/banner pattern
  (`survival_hud.js` root; `game.js:4741–4746`).
- **At-site rule (keeps today's travel cost, kills tele-repair):** the panel
  may be *read* anywhere, but its repair buttons enable only when
  `playerInActiveSite()` (`:5137–5141`), same predicate as build entry
  (`:5145`). Away from site the button reads `Repair at your site` and is
  disabled; the badge stays. *Boss decision if wanted instead:* remote
  dawn repair-all anywhere — flag as exploit (repair a raid you never
  travelled home for; Hollow-safe instant fix at night), do not ship by
  default.
- **Free skate:** no dawn cycle, no damage source — panel never triggers;
  palette repair remains the only path and gets S1 pricing for free.
  Timed runs unchanged.

### Panel content and actions

One-handed, portrait-first, every button ≥44 px (house rule, palette
precedent `:5053`):

```
⚠ 2 pieces damaged at <site>          [Later]
Gate      15/120  DESTROYED? no   3w · 1m   [Repair]
Fence      70/80                   1w     [Repair]
──────────────────────────────
Total (all)          4w · 1m    [Repair all]
You: 9w · 3c · 4m
```

- Rows sorted: rubble perimeter → lowest hp-fraction perimeter
  (gate/fence) → rubble interior → lowest hp-fraction interior. Closed
  rubbled gate row suffix: `(closed)` (state survives rubble, `game.js:4536`).
- **Repair all:** aggregate S1 cost over all damaged rows; one tap commits
  the batch (below). Label always carries the live total, never a stale one.
- **Per-piece Repair:** commits a one-piece batch through the same core —
  the dawn-panel twin of `repairSelectedPiece`, without requiring build
  selection. This is also the proximity-prompt verb (single piece).
- **Later:** dismisses to badge; no charge, no state change. Reopens
  automatically next dawn if still damaged.
- **Result:** toast `Repaired 2 pieces · hp full · −4w −1m` (sound
  `build-repair`, existing kind) or the specific refusal below. Panel
  re-renders from live pieces after every outcome.

### S1 cost function (changes the three existing call sites, nothing else)

```js
function repairCostOf(type, hp) {           // was repairCostOf(type), :4650
  const maxHp = maxHpOf(type);
  const missing = hp === undefined ? 1
    : Math.max(0, Math.min(1, 1 - hp / maxHp));
  if (missing <= 0) return {};
  const out = {};
  for (const [k, v] of Object.entries(baseCostOf(type)))
    out[k] = Math.min(Math.ceil(v * missing), Math.ceil(v / 2)) || 1;
  return out;
}
```

Call-site updates (all must pass post-damage/live hp or preview ≠ charge):
palette label `:5114` → `repairCostOf(sel.type, sel.hp)`; dawn-report lines
`:4903` → `repairCostOf(d.type, d.hp)`; probe `__rsw.repairCostOf` (`:5240`)
keeps working with the new optional arg. Undamaged returns `{}` (today's
flat cost for an undamaged piece is never charged because `:4661` refuses
first — `{}` preserves that and makes aggregation safe).

Worked costs — gate 6w·2m/120 hp, fence 4w/80 hp (`base_pieces.json:7–8`),
formula `min(ceil(C·missing), ceil(C/2))`, floor 1/resource:

| missing | HP left gate/fence | Gate S1 | Gate flat (today) | Fence S1 | Fence flat |
|---|---|---|---|---|---|
| 0.10 | 108 / 72 | 1w·1m | 3w·1m | 1w | 2w |
| 0.25 | 90 / 60 | 2w·1m | 3w·1m | 1w | 2w |
| 0.375 | 75 / 50 | 3w·1m | 3w·1m | 2w | 2w |
| 0.50 | 60 / 40 | 3w·1m | 3w·1m | 2w | 2w |
| 0.75 | 30 / 20 | 3w·1m | 3w·1m | 2w | 2w |
| 0.875 | 15 / 10 | 3w·1m | 3w·1m | 2w | 2w |
| 1.00 (rubble) | 0 / 0 | 3w·1m | 3w·1m | 2w | 2w |

Canonical closed-gate raid nights (gate=`raidScaled(45)` `:4874`, fence chip
`raidScaled(10)` `:4875`, S from `raidStrength`):

| Night | Gate −dmg (hp left) | Gate S1 | Fence −dmg (hp left) | Fence S1 | Total S1 | Total flat today |
|---|---|---|---|---|---|---|
| S3 (Day 4) | −45 (75/120) | 3w·1m | −10 (70/80) | 1w | **4w·1m** | 5w·1m |
| S4 (Day 7) | −60 (60/120) | 3w·1m | −13 (67/80) | 1w | **4w·1m** | 5w·1m |
| S6 (Day 10) | −90 (30/120) | 3w·1m | −20 (60/80) | 1w | **4w·1m** | 5w·1m |
| S7 (Day 13+) | −105 (15/120) | 3w·1m | −23 (57/80) | 2w | **5w·1m** | 5w·1m |

Note the metal floor: any gate damage ≥1 hp costs 1m (ceil(2·missing) ≥ 1
until missing <0.5, and the min-1 rule covers the rest) — metal, not wood,
is the gate-repair gate. The cap `ceil(C/2)` binds gate wood from
missing ≥0.375 and fence wood from missing >0.25, so S1's relief is
concentrated exactly on chips (fence −1w on S3/S4/S6 nights) and never
exceeds today's bill; rubble is unchanged by construction.

### Batch commit (generalizes `repairSelectedPiece`, no new save shape)

`repairPieces(indices)` — extracted core, used by panel, proximity prompt,
and (refactored) the palette button:

1. **Re-derive & validate:** re-read `base.listPieces()`; keep only indices
   whose type+cell+rot still match the preview snapshot and hp<max
   (a `load()` anywhere — raid, site switch — invalidates bare indices;
   selection reselection pattern `:4683` is the warning). Drift → abort,
   re-render panel, toast `Costs changed — review`. Never charge a preview.
2. **Recompute costs** per piece via S1 from live hp; aggregate.
3. **Affordability gate:** if aggregate unaffordable, apply the partial
   rule (below) — the commit itself still refuses any piece it cannot pay
   for in full. Unaffordable *subset* selection happens before commit.
4. **Transaction (today's order):** snapshot `base.serialize()` → write all
   hp=maxHp into one `load()` → if load fails or storage-failure counter
   moved or `!base.save()`: restore snapshot, `rebuildBaseColliders()`,
   toast `Repair not saved — not charged`, charge **0** (pattern
   `:4664–4677`). Only then deduct aggregate from `inventory`, `saveInventory()`,
   `noteSaveOutcome`. One save for the batch, not one per piece — a 6-piece
   repair-all is one round-trip, not six.
5. **Colliders/visuals:** `rebuildBaseColliders()` once (`:4684` pattern):
   repaired rubble regains its footprint collider (`:4538` no longer skips
   it), repaired closed gate regains panel+collider (`:4582,4604–4608`),
   damage markers for repaired pieces disappear in the same rebuild.

### Insufficient funds and partial repair

Preview states, computed per resource with `canAfford`/`missingCost`
(`:4390–4395`), shown as `You: 9w · 3c · 4m` against each total:

- **Affordable-all:** `Repair all — 4w·1m` enabled (at site).
- **Affordable-partial:** greedy subset in row-priority order (rubble
  perimeter first, then lowest hp-fraction): add a piece only if the running
  aggregate stays ≤ wallet in *every* resource. Button becomes
  `Repair affordable (2 of 5) — 3w`; unaffordable rows stay listed, greyed,
  with their missing amount (`needs 1 metal`). The greedy order is the
  *only* auto-selection — no partial-hp payments, no splitting a piece's
  cost across taps.
- **Affordable-none:** all repair buttons disabled with the binding reason
  (`Gate needs 1 metal — haul more scrap`), `Later` remains. Nothing is
  auto-spent later: when the wallet changes (loot sync `:6427`,
  `syncHaulToInventory`), the panel/badge silently re-enables — the player
  still taps. This also covers the S3-death-penalty/steal edge: a raid
  steal (`:4899`) can make dawn repair unaffordable the same night; the
  partial/none states are the intended-read for that, not an error.

### Damaged-piece highlighting (world readability)

- **Shell-side markers, not `base.js` surgery:** merged meshes
  (`base.js:321–333`) cannot tint one piece. Add a `damageVisualGroup`
  beside `gateVisualGroup` (`game.js:4562–4564`), rebuilt inside
  `rebuildBaseColliders()` (`:4555` call site) so markers, colliders and
  gate panels never diverge: for each hp<max piece, a translucent amber
  box over its footprint (red for hp≤0, where the rubble squash already
  shows), sized from `base.footprint()` like gate panels (`:4583–4584`),
  no per-piece materials beyond two shared ones. Cap is the 64-piece base
  cap (`base.js` overlap/cap), so worst case 64 boxes — phone-safe.
- **Proximity prompt (single-piece verb outside build):** when not in
  build mode and no enemy is in swing range, the nearest damaged piece
  within ~2.5 m of the player writes
  `hud.prompt('E / USE · Repair fence 70/80 — 1 wood')` (`survival_hud.js:398–403`
  slot) and an `input.use` edge commits that one piece through
  `repairPieces([idx])` — clock and swarm running. Arbitration order per
  frame, highest first: Hollow swing (`:6795–6810`, 2.4 m) → loot prompt
  (`:6881`) → repair prompt. Leaving range or repairing clears the slot
  (`hud.prompt(null)`, precedent `:5938`). *Boss decision:* instant repair
  at night inside Hollow reach is strong; options are (a) ship instant
  (dawn-first use is daytime), (b) 2 s standing channel at night. Spec
  assumes (a) for the dawn slice; proximity-at-night is the M slice below.

### Night / collider interactions (explicit)

- Panel open at night does **not** pause anything (`:6430` untouched):
  Hollow keep spawning/moving (`:6793–6820`), raid can resolve at p0.8
  (`:6467`) while the panel is up. If it does, `resolveRaidNight`'s
  `applyBaseDamage` → `rebuildBaseColliders` → panel re-render (stale-guard
  step 1) absorbs it: new damage appears, costs recompute, no charge is
  taken against the old preview. The panel must subscribe to that same
  refresh point, not poll blindly.
- A repaired fence/gate immediately collides for the player *and* Hollow
  alike — same `town.buildings` tail, same `pushOut` (`:3802ff`, swarm
  `:6819`, comment `:6727–6729`, spawn `:6774`). Repairing while standing
  inside the footprint: `pushOut` ejects the player next frame (no trap
  code needed — but list it in proof steps; if ejection feels like a pop,
  the acceptable fix is refusing repair of the piece the player stands in,
  mirroring placement's player-in-footprint refusal, not deferring the
  collider). A Hollow standing in a repaired footprint gets the same
  `pushOut` treatment on its next step (`:6819–6820`).
- Walkthrough pieces (campfire/bedroll/garden, `:4474`) never gain
  colliders on repair — markers only. Open energetic case: **rubble gate
  repaired while its stored state is closed** → panel header `Gate
  (closed)`; collider + orange panel return together (`:4539,4582`).
- The build-freeze exploit itself is *not* closed by this spec (raidflow
  M2 owns clock-in-buildmode). Dawn repair merely gives a non-freezing
  alternative so the freeze stops being the only safe verb.

## Top risks

1. **Metal floor makes chips binary.** Any gate scratch = 1m; with k7 metal
   often 0/day (baseprog faucet k7 4w·1c·0m), a Day-4 chip can sit in
   affordable-none for a day despite 1w fence relief. Mitigation is copy +
   partial rule, not a formula tweak — but re-run solvency if metal faucet
   changes.
2. **Stale-preview double-charge race.** Panel rendered pre-raid, tapped
   post-raid (or across a site switch): bare-index commit would heal the
   wrong piece or charge yesterday's price. The type+cell+rot+recompute
   guard (commit step 1) is load-bearing; do not simplify it away.
3. **Two-save atomicity.** Base save verifies before wallet charge
   (`:4670` vs `:4679`); a wallet-save failure leaves repaired-but-free.
   Batch widens the amount at risk in that window. Keep the order (matches
   every other shell transaction) and flag, or fix wallet-first with its
   own rollback as a separate deliberate slice — not silently here.
4. **Remote-repair pressure.** If the boss later wants dawn repair-all from
   anywhere, it deletes the ride-home cost and night exposure that the
   at-site rule preserves; and instant night proximity repair next to
   Hollow (`:6795` swing radius overlaps repair range) needs the channel
   decision before shipping at night, not after.
5. **Prompt-slot contention.** One `hud.prompt` for loot+repair, one `USE`
   for loot/swing/repair (`:6881,6795`): wrong arbitration reads as eating
   inputs on a phone with only the USE button. Order above is spec, test
   it on device with loot crate beside a damaged fence.
6. **Marker perf/legibility debt.** ≤64 shared-material boxes rebuilt only
   on collider rebuilds is cheap, but amber-on-rubble-red must survive
   night lighting and being built from Lambert-at-night; verify visually
   before adding hp text sprites (out of scope here).

## Slices

### S — small (hours)

- **S1 Formula:** `repairCostOf(type, hp)` per above; update palette
  (`:5114`) and dawn lines (`:4903`) call sites. Headless table test
  (proof bar). No UI change — palette label and dawn report get cheaper,
  correct numbers immediately.
- **S2 Damage markers:** `damageVisualGroup` + rebuild hook in
  `rebuildBaseColliders()` (`:4555`); amber hp<max / red hp≤0. No `base.js`
  change.

### M — medium (days)

- **M1 `repairPieces(indices)` core:** extract from `repairSelectedPiece`
  (`:4655–4688`) with stale-guard + single-save batch commit; palette
  button becomes `repairPieces([sel.index])`.
- **M2 Dawn panel + badge:** new HUD element (buttons ≥44 px,
  pointer-events on buttons only), triggers/refresh points and at-site
  enable rule above, affordable-all/partial/none states, `Later`.
  Auto-open once at cycle dawn after the report intro; badge thereafter.
- **M3 Proximity single repair:** nearest-damaged prompt + USE arbitration
  (swing > loot > repair), clock running. Boss decision (a)/(b) on night
  channel applies here.

### L — large (only if repair becomes a pillar)

- **L1 Night channeling + build-freeze resolution** (raidflow M2 options):
  standing repair timer at night and/or clock-keeps-running in build mode
  after p0.75, so dawn repair stops being the safe exception.
- **L2 Persistent repair log:** last-N-nights panel (damage, paid, skipped)
  so an unaffordable dawn is a planable debt, not a vanished intro.
- **L3 Free-skate parity:** opt-in raid toggle reusing telegraph/resolver
  so the same panel works outside survival; remote-repair variant if the
  boss ever rules for it, with its exploit priced in.

## Proof bar

- **S1 table (headless):** all 8 types × hp fractions {1.0, .9, .75, .5,
  .25, 0}: undamaged `{}`, rubble = today's flat exactly, every result
  ≤ `ceil(C/2)` and ≤ rebuild-net `C − ⌊C·hp/maxHp⌋` (rounding ties
  allowed), gate at missing .375 = 3w·1m, fence at .125 = 1w. Palette
  label, dawn lines and `__rsw.repairCostOf(type, hp)` agree per piece.
- **Dawn flow (phone, portrait Safari, real thumb):** seed Day 4, closed
  gate + fence, survive raid → at dawn panel shows gate 75/120·3w1m +
  fence 70/80·1w, total 4w·1m (S=`3` table above). Open panel, wait 20 s:
  clock/scavenge still advance (no build-freeze). Repair-all at site →
  wallet −exactly 4w·1m, both hp full after reload, markers gone, rubble
  variant: destroyed fence regains collider (walk into it: blocked) and
  destructed closed gate shows panel + blocks.
- **Partial/insufficient:** wallet with wood but 0 metal → gate row
  `needs 1 metal`, fence still repairable; `Repair affordable (1 of 2) — 1w`
  charges 1w only, gate untouched. Wallet 0 → all disabled, `Later`, badge
  persists; earn metal, badge re-enables with no re-trigger needed.
- **Stay-in-footprint case:** stand inside a rubble fence footprint on
  repair → player pushed out next frame, not trapped, no console error;
  same for a Hollow spawned inside (pushOut `:6774` path).
- **Prompt arbitration:** crate prompt and damaged-fence prompt adjacent;
  USE loots when nearer crate, repairs when nearer fence, swings when
  Hollow within 2.4 m — in that priority, one-handed.
- **Save-failure rollback (probe):** forced storage failure during batch →
  snapshot restored, wallet unchanged, toast `Repair not saved — not
  charged`, exactly today's single-piece contract (`:4670–4677`) at batch
  scale, no partial piece healed.
- **No-freeze regression:** raid night while panel open across p0.8 →
  resolution still fires on schedule, panel re-renders with fresh damage
  and costs, no double-charge (stale guard), build-mode freeze behaviour
  itself unchanged (raidflow M2/L1, not this spec).

*Skipped/not checked (light pass): no phone/browser run; raid allocation,
faucet and marker-rendering costs are read from code, not reproduced.
Risk the owner must know: every worked number assumes baseprog's current
faucet (crate wood fix + k10 metal 2/day); retune metal income first and
the affordable-none frequency — not the formula — is what moves.*

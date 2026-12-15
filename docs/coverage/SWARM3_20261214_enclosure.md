# SWARM3 20261214 — Enclosure geometry detection design

Sources via junction, game HEAD `93fc92e` (verified `git rev-parse` +
grep of the raid lines below): `web/game.js` raid/gate/collider sections,
`web/base.js` grid/footprint/validation, `data/game/base_pieces.json`,
`data/game/base_sites.json`, sibling
`SWARM3_20261214_defensefloor.md` (count-based floor 0.25 spec, §4
sketch). Cloud/light only; no code, no browser. **Snippets are design
pseudocode, NOT applied. Code governs where docs are stale.**

## Verdict

**Adopt a hybrid flood-fill + ray-coverage enclosure, in shadow mode
first, live only in the breach branch, and only after (or together with)
defensefloor's floor 0.25 + pro-rata repair.** Today defense is a piece
count (`game.js:4884-4885`): 4 intact fence/gates anywhere — scattered,
open-gated, 1-hp — zero the breach factor, while spill to the stash
bypasses the factor entirely. Geometry replaces the *global* count with
a *per-target* factor `f_p`:

- target cell unreachable by an outside flood-fill through non-barrier
  cells ⇒ **enclosed**, `f_p = FLOOR (0.25)`;
- otherwise `f_p = 1 − (1−FLOOR)·c_p`, where `c_p` is the fraction of
  64 rays from the target centre that hit a barrier segment before
  leaving the site (partial-enclosure credit, no binary cliff).

Flood alone is rejected (a 0.5 m gap flips protection 0↔full; corner
tolerance becomes a cliff) and rays alone are rejected (diagonal
corner-cut leaks through point contacts). Migration is three stages
(§5): **S** shadow computation + probe + palette readout with the count
still live; **M** live per-target factors in the breach branch only
(spill factored by the stash's `f_p`, enclosed stash cannot be stolen
from — both explicit balance deltas vs defensefloor §2, §4 Risk 6),
closed-gate absorb branch untouched; **L** remove global absorb, all
pieces (not just `firstOf`) become targets, hp-weighted segments,
raider actors on the same grid. Cost is one 24×32 flood + ≤64 ray casts
per build change, hooked into the existing `rebuildBaseColliders()`
choke point — never per frame (§2.6). No save-shape change at any stage:
the enclosure cache is derived in-memory state.

## Glossary (6)

| Term | Meaning |
|---|---|
| Barrier segment | Rasterised footprint of an intact (`hp>0`) fence, or a gate that is intact **and closed** (`isGateOpen` false). The only cells that block flood/rays. Rubble and open gates are not segments |
| Enclosed (geometry) | Target's centre microcell is not reached by the 4-connected outside flood on the 0.5 m microgrid (§2). Replaces today's count proxy `n≥4` |
| Coverage `c_p` | Per-target partial credit: fraction of 64 evenly spaced rays from the piece centre that intersect a barrier segment before exiting the padded site domain |
| Breach factor `f_p` | Per-target multiplier replacing today's global `f`: enclosed ⇒ `FLOOR`; else `1−(1−FLOOR)·c_p ∈ [FLOOR,1]`. `FLOOR=0.25` (defensefloor S) |
| Microgrid | 0.5 m raster over the site bbox (quarter-cell snap unit, `base.js:363`): current 12×16 m sites ⇒ 24×32 cells (+1-cell ocean padding) |
| Spill | Breach-fence overflow past 0 hp routed to the stash (`game.js:4882,4887`). Today unfactored; M factors it by the stash's `f_p` |

## 1. Current defense counting audit [CODE]

| Fact | Evidence |
|---|---|
| **The count:** `intactPerim` = every intact (`hp>0`) gate/fence at the active site; `factor = max(0, 1−0.25·intactPerim)`. No footprint, adjacency, loop, rotation, or position test anywhere in the resolver | `web/game.js:4864-4885` (`:4867` intact, `:4884-4885` count+factor) |
| **Open gates count full credit:** the `:4884` filter never calls `isGateOpen`; only the absorb-branch search `:4869` checks `!isGateOpen` | `:4884` vs `:4869,4492-4497` |
| **1-hp counts as pristine:** `intact = p.hp>0` (`:4867`); `n` is sampled **before** damage is applied (`:4884` before `applyBaseDamage :4897`), so a piece destroyed tonight credits tonight | `:4867,4884,4897` |
| **Closed-gate-anywhere absorb pre-empts geometry:** first intact closed gate *anywhere* takes the 45-share + first-fence chip, interior 0, no steal — an isolated shut gate in a far corner protects a wide-open base | `:4869,4873-4875,4895` |
| **Breach target is list order, not approach:** first intact fence (`firstOf`, `:4868`) takes the 30-share regardless of where raiders come from or where the stash is | `:4868,4877-4882` |
| **Spill bypasses the factor:** overflow `amt−hp` is added to the stash *unfactored* (`:4887`), then coalesced with the factored stash share by index (`:4762-4768`). Fence at 10 hp, S7: spill 60 lands full even at `f=0.25` (stash total 75 vs floored share 15) | `:4882,4887,4888-4889,4762-4768` |
| **Steal bypasses the factor:** breach branch sets `stealEligible = !!stash` — an "enclosed" (count) stash is still stolen from; eligibility is sampled pre-damage, so a stash destroyed by spill tonight still counts | `:4895,4824-4839` |
| **Duplicates are invisible:** interior damage hits `firstOf(type)` only (`:4888-4894`); 2nd+ stash/bench/etc. are never damaged at any factor | `:4868,4888-4894` |
| **Zero is silent:** `add()` drops `amt≤0` (`:4871`), so at `n≥4` (`f=0`, `:4885`) the dawn report shows nothing — the exploit leaves no trace | `:4871,4885,4900-4906` |
| Telegraphs never forecast the factor: Golden is unconditional text (`:4922`); Dusk lists damaged perimeter hp (`:4929-4934`) but neither computes `n`, `f`, spill, or steal | `:4917-4943` |
| **Geometry already exists, unused by the resolver:** footprints (rot swaps w/d), 2 m grid + 0.5 m quarter snap, site-polygon corner test, strict-overlap placement — all placement/collision only | `web/base.js:11-14,337-365,375-409` |
| Colliders already encode the right blocking semantics geometry needs: hp≤0 ⇒ no collider (`game.js:4538`), open gate ⇒ no collider (`:4539`), rebuilt only on layout/gate change (`:4470-4473`) | `:4470-4473,4520-4556` |
| Gate state is shell-side, keyed ``type\|cell\|rot`` per site, persisted `rsw.base.gates.v1`; `isGateOpen` default closed on missing/corrupt state. Rotating/removing a gate orphans its key (pruned in `rebuildBaseColliders :4547-4553` ⇒ a rotated gate silently defaults **closed**) | `:4476,4480-4497,4547-4553` |
| Remediation already specified (not shipped at HEAD): floor 0.25 + pro-rata repair, with geometry deferred as "L" and the corner-tolerance problem named | `SWARM3_20261214_defensefloor.md:13-29,128-149,242-249`; flat repair today `game.js:4650-4652` |

Net: every flaw in the brief is real and traceable to four lines —
`:4867` (hp>0), `:4884` (open gates, no geometry), `:4885` (floor 0),
`:4887` (spill) — plus the `:4869` absorb that geometry must eventually
displace.

## 2. Geometry algorithm spec

### 2.1 Domain (microgrid)

- Cell size **0.5 m** — the placement snap unit (`base.js:359-365`:
  `snap(v)=round(v*4)/4` cells ⇒ centres on a 0.5 m lattice,
  `cellCentre :337-341`). All current sites are 12×16 m rectangles
  (`data/game/base_sites.json:11,21,32,…` `size_m:[12,16]`), giving
  **24×32 = 768 cells**; pad by 1 cell on every side (26×34 = 884) as
  the outside "ocean" seed ring. If a future site bbox exceeds
  128×128 cells, coarsen cell size to `max(0.5, maxDim/128)` m (seal
  semantics degrade gracefully; §4 Risk 5).
- Site origin = polygon min corner, exactly as `base.js:338-339`.
  Cells whose centre is outside `site.polygon_m` are **ocean**, not
  wall (point-in-polygon semantics `base.js:183-203`, boundary =
  inside). **Decision: the site boundary is not a barrier segment** —
  a fence *on* the boundary line seals because its own rasterised
  cells block the row, not because the border exists (§3, edge pen).

### 2.2 Barrier rasterisation

For each piece with `hp>0` and (`type==='fence'` or
(`type==='gate'` and `!isGateOpen(p)`)):

- footprint rect from `base.footprint(type,cell,rot)`
  (`base.js:342-358`; rot swaps w/d, fence/gate 2×0.3 m,
  `data/game/base_pieces.json:7-8`);
- mark every microcell whose rect overlaps the footprint rect with
  **positive area on both axes** (`>1e-9`, mirroring `rectsOverlap`
  `base.js:366-369`). Overlap-area (not centre-in) is load-bearing:
  a 0.3 m fence centred mid-cell marks 1 row; centred on a boundary
  marks 2 — either way the flood cannot cross. It also seals
  ≤0.5 m perpendicular corner gaps (§3) which centre-in would leak.
- retain per-cell segment index for coverage weight and L-slice
  breach targeting. Non-barrier types (stash, workbench, …) never
  rasterise, even though some have colliders (`game.js:4537-4539`):
  a ring of stashes is not a wall. Walk-through types are irrelevant
  here, not special-cased.

### 2.3 Closure test (flood-fill)

- 4-connected BFS from the padded border ring through every
  non-barrier cell (ocean + in-polygon free cells equally passable).
- **Enclosed cells** = in-polygon free cells never visited. Barrier
  connectivity is implicitly 8-connected (the standard complement
  pairing: 4-connected free space + 8-connected walls — diagonal
  wall contact seals, diagonal free contact does not leak).
- Target test: the target footprint's **centre cell** ∈ enclosed set.
  Safe by construction: placement forbids footprint overlap
  (`base.js:387-391`), so no barrier rect can overlap the target's
  centre cell (touching at an edge gives zero-area overlap, §2.2).

### 2.4 Partial credit (ray coverage)

For each interior target (M: the `firstOf(type)` set — §2.5):

- 64 rays, headings `k·2π/64`, DDA cell traversal from the centre
  cell over the same raster; a ray scores 1 if it enters a barrier
  cell before leaving the padded domain, else 0. `c_p = hits/64`.
- Segments count at full weight while `hp>0` (V1, matching collider
  semantics `game.js:4538`). Hp-weighting is an L decision (§5) —
  pinned as a fixture so the 1-hp behaviour is a choice, not an
  accident.

### 2.5 Factor, spill, steal (M semantics)

```js
const FLOOR = 0.25; // defensefloor S constant; single source for count fallback too
f_p = enclosed(p) ? FLOOR : 1 - (1 - FLOOR) * c_p;        // ∈ [FLOOR, 1]
// breach branch only (closed-gate branch unchanged in M, §5):
interior(type, amt) => add(firstOf(type), Math.round(raidScaled(amt) * f_of(firstOf(type))))
spillToStash = stash ? Math.round(spill * f_of(stash)) : 0  // was: raw spill (:4887)
stealEligible = !!stash && !enclosed(stash)                 // was: !!stash (:4895)
```

The enclosed override exists because grid-DDA rays can corner-cut a
diagonal seal (§2.3) and score `c_p<1` for a truly closed ring; enclosed
must win. Breach-fence and closed-gate/chip shares stay unfactored
(they *are* the breach). Fallback when the cache is unavailable (no
site / not loaded / footprint null): today's count factor with the
floor applied, `max(FLOOR, 1−0.25n)` — **never 0**.

### 2.6 Cost and trigger discipline

| Item | Cost (12×16 m site) |
|---|---|
| Rasterise ≤64 pieces (`base.js:18` cap) | ≤64 rects × ≤8 cells touched ≈ 500 cell writes |
| Flood-fill | 884 cells, 4-neighbour BFS, `Uint8Array` visited+barrier |
| Coverage | ≤6 targets (M `firstOf` set) × 64 rays × ≤~70 cells ≈ 27k steps; L worst case 64 targets ≈ 290k steps |
| Memory | 3 × 884 B arrays + per-target map — negligible |

**Per build change only.** Hook the recompute into
`rebuildBaseColliders()` (`game.js:4520`), the existing single choke
point already called after place (`:4403`), remove (`:4432`), gate
toggle (`:4620`), rotate (`:4639`), repair (`:4684`), damage apply and
both reverts (`:4804,4788,4797`), site switch (`:4961,4980`), build-mode
exit (`:5167`), boot load (`:5281-5282`), and the reset probe
(`:5266`). Guard with a layout signature
(`site.id + serialize() + gateOpenBySite[site.id]`, string-compared):
recompute only when it changed. The raid resolver and telegraphs call
`ensureEnclosure()` (signature check, then read cache) — this makes
freshness independent of any missed hook, at the cost of one
≤64-piece serialise per raid night. **Never** recompute per frame from
`update()` (`base.js:643-646` ghost validation is the pattern to avoid
copying). Estimated well under 1 ms desktop / a few ms phone at this
grid size — an estimate to be measured by the §6 timing bar, not a
measurement.

## 3. Edge cases

| Case | Count today | Geometry spec | Fixture |
|---|---|---|---|
| ≥4 fences scattered in corners, stash centre | `f=0` (floor 0) / 0.25 (defensefloor S) — the exploit | Not enclosed; each corner fence subtends ~16° from centre ⇒ `c≈0.19`, `f≈0.86` | F1 |
| True loop (pinwheel pen, §6 F2) | Same as scattered | Enclosed ⇒ `f=0.25`; S3 stash 6 hp (defensefloor §2.1) | F2 |
| **Intuitive square corners are placement-invalid:** fence ends meeting exactly at a corner overlap a 0.15×0.3 m square (`rectsOverlap base.js:366-369` ⇒ `validate :390` rejects). Legal pens offset one segment 0.5 m at each corner (pinwheel) | n/a (count never cared) | Raster overlap-area (§2.2) seals the resulting ≤0.5 m perpendicular corner notch: perpendicular thickening marks the corner cell, flood stays sealed. Pinwheel centres in F2 are the canonical legal loop | F2 |
| Straight-line gap ≥0.5 m (one full free microcell column in the fence row) | Counts both pieces | Flood leaks ⇒ not enclosed, but coverage stays ≥0.95 ⇒ `f≈0.28` — near-floor, no cliff, no "enclosed" tag | F10 |
| Diagonal-only contact (segment ends touch at a point) | Counts | Seals under 4-free/8-barrier pairing (§2.3). L actors must collision-test against the same raster or they will corner-cut where the resolver says sealed (Risk 1) | F2 corners |
| Gate **closed** in the ring | Absorb branch (anywhere) | Segment fills the gap ⇒ enclosed (M: absorb branch still pre-empts, same numbers) | F3 |
| Gate **open** in the ring | Still counts 0.25 credit (`:4884`) | Segment removed ⇒ not enclosed; from stash 2 m behind a 2 m gate, gap subtends ~37° ⇒ `c≈0.89`, `f≈0.33`. Toggle recomputes via `:4620` hook | F3 |
| Isolated closed gate, far corner, pen gate open | Total absorb, interior 0 | **M retains this** (branch order unchanged) — pinned as known-flaw fixture; L removes global absorb (§5) | F3b |
| 1-hp segments / all-1-hp loop | Full credit tonight | Binary `hp>0` (V1): loop still encloses tonight, crumbles when breached. Explicitly pinned; hp-weighting deferred to L decision | F6 |
| Rubble (`hp=0`) segment in ring | Excluded from `n`, no collider (`:4538`) | Gap: not enclosed, `c≈0.89` for a missing 2 m segment at 2 m ⇒ `f≈0.33`; collider count and enclosure agree by construction | F7 |
| Pen against site edge | Counts pieces anywhere | Boundary is **not** a segment (§2.1): edge fence seals only via its own raster row on the boundary; interior pieces hugging the border with no edge fence do **not** enclose | F8 |
| Target outside the ring, others inside | Same global `f` for all | Per-target: outside target not enclosed (coverage partial only, westward rays hit the pen); inside targets floored/enclosed independently | F9 |
| Duplicate interior pieces | 2nd+ immune (`firstOf :4868`) | M: unchanged (isolate the variable). L: per-piece targets, duplicates differentiated by their own `f_p` | F9 |
| Rotated gate | Key changes ⇒ state orphaned/defaults closed (`:4480,4547-4553`) | Enclosure follows live `isGateOpen`, so a rotated open gate silently becomes a sealing segment — consistent with colliders/visuals, surprising to players (Risk 7). Rotated footprint swaps w/d (`base.js:342-344`) and seals on the new axis | F11 |
| Nested rings; target between rings | Count only | Flood marks everything unreachable enclosed regardless of ring count; no special case needed | — (F2 variant) |
| Non-rectangular / concave future site | n/a | Bbox raster + centre-in-polygon free mask (§2.1); flood handles concavity; ocean padding prevents border artefacts | spec only |
| Slope-rejected placements | n/a | Fixture builders assert `tryPlace` ok per site (`slope base.js:394-400`); use the flat survey site for canonical fixtures (F2 note) | F2 |

## 4. Top risks

1. **Corner tolerance is a tuning knob disguised as rasterisation.**
   Overlap-area marking seals ≤0.5 m perpendicular notches that a
   centre-in raster would leak (§3). Too generous ⇒ sloppy pens read
   enclosed; too strict ⇒ no legal pen exists (square corners are
   placement-invalid). The pinwheel fixtures pin the chosen middle;
   any future cell-size change re-opens this.
2. **Global closed-gate absorb dominates geometry in M.** One shut
   gate anywhere still zeroes interior damage (`:4869,4873`). Players
   will learn "shut any gate = safe" and never engage enclosure.
   Acceptable for M blast-radius reasons only if L (absorb ⇒ gate is a
   segment; absorb only when the gate lies on an enclosed target's
   basin boundary) is committed on the roadmap.
3. **1-hp binary segments.** An all-1-hp loop earns the floor tonight
   (F6). It costs the same wood as a pristine loop, so the exploit
   mutates from "4 scattered fences" to "cheapest legal loop, never
   repaired" — still strictly better than today (8+ connected pieces,
   breach/spill still land), but the owner should decide the L
   hp-weight rule before actors ship.
4. **Coverage assumes attack from all directions.** The abstract raid
   has no approach side (`:4864-4895`), so all-direction rays are the
   honest generalisation — but a single fence 0.5 m from the stash
   subtends a huge angle and over-credits relative to its 2 m of
   screen. If L actors arrive, coverage should become approach-side
   (rays only toward the entry/ocean side) — `c_p` values will shift;
   the flood/enclosed half of the spec is unaffected.
5. **Site growth degrades the raster.** Coarsening past 0.5 m cells
   (§2.6) thickens 0.3 m fences to full cells and widens corner
   sealing; a 0.5 m doorway may rasterise shut. Cap is a smell:
   prefer multiple sites (existing archives `game.js:4508-4516`) over
   giant sites.
6. **M is stronger than defensefloor's floor spec — owner decision.**
   Factored spill (F5: stash 30 hp vs 75 hp under floored count) and
   no-steal-when-enclosed improve defence beyond the §2.1 tables,
   which assumed spill/steal bypass. Dawn-report and telegraph copy
   must quote the *combined* number (share + factored spill) or the
   headline factor misleads (defensefloor Risk 4).
7. **Gate-key fragility leaks into geometry.** Rotate/remove/replace
   resets gate state via orphan pruning (`:4547-4553`); enclosure
   follows the live (possibly unintended) state. Consistent with
   colliders, but a player who rotates their pen gate may find the
   ring sealed/shut when they left it open. Fixture-pinned (F11);
   fix belongs to a gate-identity lane, not this one.

## 5. Slices (design only, nothing applied)

### S — shadow mode (no damage change)

Pure helper beside `rebuildBaseColliders` in `web/game.js` (gate state
is shell-side, `:4478-4497`; `base.js` stays scene-only per its header
`:3-5`): `computeEnclosure(pieces, site, footprintFn, isGateOpenFn)`
returning `{enclosed:Set<idx>, coverage:Map<idx,c>, factor:Map<idx,f>,
basinCells}` over the `firstOf` target set; cached behind the §2.6
signature in `rebuildBaseColliders`; probe
`window.__rsw.enclosure()` mirroring `gateState()` (`:5265`); palette
readout on gate/fence selection ("Ring closed · interior ×25%" /
"Screened ×{round(100·f)}%" / "Open ×100%"). Count factor stays live in
the resolver. No save-shape change; cache rebuilt on boot load
(`:5281-5282`). Acceptance: §6 F1–F4, F10–F12 (shadow values), timing bar.

### M — live breach-branch factors (requires defensefloor S shipped)

Replace the global factor in the breach branch only:
`interior()` uses per-target `f_p` (`:4888`), spill factored by stash
`f_p` (`:4887`), steal gated on `!enclosed(stash)` (`:4895`);
`Math.max(FLOOR,…)` count formula retained as fallback (§2.5);
Golden/Dusk telegraphs (`:4917-4943`) forecast per-target ranges
including the spill term; dawn lines gain an `(enclosed)` tag.
Closed-gate branch (`:4873-4875`) untouched. Rollback is one flag
(`ENCLOSURE_LIVE=false` ⇒ count+floor) — cache is derived, saves are
already compatible both ways. Acceptance: §6 all fixtures + unchanged
closed-gate/open/no-piece numbers vs defensefloor §2.1.

### L — geometry-complete (playtest + actors)

Remove global absorb: a closed gate is a segment; absorb applies only
if the gate segment borders an enclosed basin containing a target.
All pieces become targets (drop `firstOf` exclusivity). Hp-weighted
segments (owner picks: binary vs `hp/maxHp` coverage weight vs
brittle-below-25%). Breach target = segment on the target's basin
boundary nearest the outside flood path (replaces list-order
`firstOf('fence') :4877`). Build-mode gap highlight (leak cells =
visited cells adjacent to barrier clusters on the shortest
target→ocean path). Raider actors collision-tested on the same raster.

## 6. Proof bar (fixture layouts)

Coordinates are metres from the active site's polygon min corner
(x east 0–12, y north 0–16); convert to API cells with
`cell = centre/2 − 0.5` per axis (`base.js:337-341`). Fixture builders
must place via `tryPlace` and assert `ok` (slope `base.js:394-400` is
site-dependent — canonical fixtures run on the flat survey site,
`data/game/base_sites.json:67`, ground range 0.002 m). Coverage
assertions are ranges (±1 ray of 64) around the §2.4 spec; damage uses
shipped `RAID_DMG` scaling (`game.js:4711,4733`), JS `Math.round`.

**F2 canonical pinwheel pen** (placement-valid: no rect overlaps,
collinear neighbours touch exactly — allowed by strict
`rectsOverlap base.js:366-369`). Rectangle centre-lines x 4–8, y 6–10;
stash at (6,8):

| Side | Centres (m) | Rot |
|---|---|---|
| South | (5.5,6), (7.5,6) | 0 |
| East | (8,7.5), (8,9.5) | 1 |
| North | (6.5,10), (4.5,10) | 0 |
| West | (4,8.5), (4,6.5) | 1 |

| # | Layout | Expected (M live unless noted) |
|---|---|---|
| F1 | 4 fences at (1.5,1.5),(10.5,1.5),(1.5,14.5),(10.5,14.5) rot0; stash (6,8) | Not enclosed; `c≈0.19` (assert 0.10–0.30), `f≥0.75`; S3 stash ≥19 hp (vs 0 today, 6 under count-floor) |
| F2 | Pinwheel above; stash (6,8) + one of each interior type inside | Enclosed; `f=0.25` all inside targets; S3 interior 6/5/4/3/3/1 = 22 (defensefloor §2.1), S7 stash 15; no steal |
| F3 | F2 with S-east fence replaced by gate (7.5,6) rot0: closed ⇒ enclosed, `f=0.25`. Toggle open ⇒ not enclosed, `c≈0.89` (0.84–0.95), `f≈0.33` (0.28–0.42), S3 stash ≈8, steal restored | Both states via `setGateOpen :4612-4624` hook |
| F3b | F3 gate open + isolated closed gate (1.5,14.5) | M: absorb branch — gate 45 (S3) + chip, interior 0 (pinned known flaw, Risk 2); L: flips to F3-open numbers |
| F4 | F2 minus the north pair (3-sided pen), stash (6,8) | Not enclosed; `c≈0.67–0.80`, `f≈0.40–0.50` — strictly between open (1.0) and enclosed (0.25), no cliff |
| F5 | F2, first-placed fence hp=10 (via load payload hp, `base.js:436`), forced S7 | Breach 70 ⇒ spill 60; stash total = round(60·0.25)+round(58·0.25) = **30** (today: 75); dawn line exists |
| F6 | F2 with every fence hp=1 | Enclosed, `f=0.25` (V1 binary pin, Risk 3); S3 stash = round(29·0.25)+6 = 13 after first-fence spill |
| F7 | F2 with S-east fence hp=0 | Not enclosed, `c≈0.89`, `f≈0.33`; `__rsw.baseColliders` drops by 1 (`:4538,4554`) in agreement |
| F8 | (a) 3-sided pen whose 4th side is a fence centred on the south boundary row (y≈0.5): enclosed. (b) Same pen with that fence absent, stash hugging border: not enclosed | Boundary-as-segment explicitly false (§2.1) |
| F9 | F2 pen + stash **outside** at (10,8) placed before the inside stash | M: only `firstOf` stash hit (surviving pin); outside stash `f>0.25`, not enclosed, takes more than an enclosed stash at same S. L: both hit at their own `f_p` |
| F10 | F2 variant with one full 0.5 m straight gap mid-south-side (segment centres offset so exactly one microcell column is free in the fence row; builder-verified placement-valid) | Not enclosed; `c≥0.95`, `f≤0.42` — flood says open, coverage says near-floor, both asserted |
| F11 | F3 closed gate rotated 90° to the east side (8,7.5) rot1 replacing E1; then F3-open gate rotated in place | Rotated-closed: still enclosed (footprint swap `base.js:342-344`, recompute via `:4639`). Rotated-open: state resets closed (key orphan `:4480,4547-4553`) — enclosure follows live state; fixture pins the surprise (Risk 7) |
| F12 | Persistence/switch: build F2, archive, switch site (`:4952-4980`), switch back; reload mid-test | Cache empty/`f=1` fallback on the empty site; enclosed restored on return; no new save keys (archives `rsw.base.sites.v1` + gates `rsw.base.gates.v1` shapes unchanged); probe `__rsw.enclosure()` matches resolver factors |

Plus, for every stage: **branch regression** — open/no-pieces and
closed-gate numbers byte-identical to defensefloor §2.1 (M changes
only breach-branch interior/spill/steal); fallback path (`ENCLOSURE_LIVE`
off or cache miss) reproduces count+floor exactly. **Timing bar**
(measure, don't assume): 200 recomputes over F2 + a 64-piece worst
case, report median/p95; targets p95 <2 ms desktop, <5 ms phone-class
CPU — failure means coarsen rays (64→32) before touching the flood.
**Phone acceptance:** real device/browser evidence for the palette
readout and telegraph copy at portrait width; headless fixtures are
supporting evidence only.

Skipped: browser/phone run and any code change (cloud/light brief);
ray/flood prototyped only as this spec + fixture expectations.
Risk the owner must know: Risk 6 — M as specified (factored spill +
no-steal-when-enclosed) is materially kinder than defensefloor's
floored-count tables for low-hp first fences; if that overshoots,
drop the steal gate first (keep factored spill), keeping enclosure
itself.

# SWARM3 lampbug — US-72 substring match bug-fix spec (2026-12-14)

Scope: junction `rogersville-world` only, HEAD `93fc92e` (verified
`git rev-parse --short HEAD` this pass). **Spec only: no code edits, no
browser, all diffs below proposed, not applied.** Counts replayed read-only
this pass from committed `town.json` (510 roads) and `data/world/roads.json`,
replicating `web/game.js:3703-3730` station rule (14 m + 30 m steps, runs
<40 m skipped). Builds on `SWARM3_20261214_propsjson.md` §3 (same −85 finding)
and `SWARM3_20261214_lamps.md` §1.1. Corridor-only lamp scope is a decided
boss input (propsjson S0); this spec makes the exact-match fix the step that
must land before the corridor-only `props.json` lane consumes it.

## Verdict

**FIX NOW, one predicate, two call sites, −85 lamps.** `roadWidth()` matches
any road name containing the substring `'72'` (`game.js:2737`), so
Lauderdale County **572** (residential, 2 records, 2 543 m in `town.json`)
is widened to the 17 m US-72 ribbon and, via the effective `width>=12`
lamp gate (`game.js:3704-3705, 3726-3730`), sprouts **85 phantom street
lamps with no building guard** — the only unguarded placement in that loop.
The same substring at `game.js:3758` adds a phantom frontage-tree row on
Co. 572. Replace both with one exact-match predicate (`isUS72`, §3): token
`72` standalone **and** token `united`|`us`. Result at HEAD: web lamps
564 → **479** (US-72 unchanged, Co. 572 → 0), Co. 572 ribbon 17 m → 6.5 m.
Corridor-only (158 of the 479, `roads.json` scope) is **not** bundled into
this fix — `town.json` carries no `scope` field (`export_web_town.py:97-99`
drops it), so corridor filtering belongs to the `props.json` lane (§5, F2/F3);
the interim 479 all-scope US-72 spine is documented, not a regression.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Substring bug | `name.indexOf('72') >= 0` (`game.js:2737, 3758`) matches `…572` because digits are matched inside a longer number, not as a route number. |
| Exact match | `isUS72(name)`: after lower-casing, dot-stripping and punctuation-to-space tokenisation, tokens contain standalone `72` plus `united` or `us`. `572` is one token ≠ `72`. |
| Phantom lamp | A `streetLight()` box (`game.js:2984-2989`) placed on Co. 572 solely because its widened width passes the `lit` gate; lamps have no `clearOfBuildings` guard (trees do, `:3720`). |
| Effective lit gate | `lit = width>=9` (`:3705`) is unreachable unless `plant = width<12` (`:3704`) is false — lamps only ever spawn at width ≥12. |
| Corridor-only scope | Decided policy: generator emits lamps only for `scope:"corridor"` roads (`build_world_data.py:137-141` backdrop = "no props") → 158 arterial lamps, vs 479 all-scope. Lives in `props.json`, not web yet. |
| Lamp census | Count of placed lamps grouped by road `name` (proof §6) — the regression artefact that must show Co. 572 = 0 before/after. |

## 1. Bug-site inventory (grep `indexOf('72')` / `['"]72['"]` / `72 in`, all trees)

### 1.1 Buggy — web (`web/game.js`, exactly 2 substring sites; no other numeric-needle `indexOf` in the file)

| # | Site | Effect today |
|---|---|---|
| B1 | `roadWidth()` `game.js:2735-2739`, test at `:2737` `if (name.indexOf('72') >= 0) return 17;` | Root cause. Every caller below inherits the phantom 17 m width for Co. 572. |
| B2 | Frontage-tree loop `game.js:3758` `if ((r.name \|\| '').indexOf('72') < 0 …) continue;` | Second, independent substring site. Plants the US-72 broadleaf row (offset hard-coded `17/2+3.5` `:3772`, 34 m steps `:3764`) along Co. 572 too. Guarded by `clearOfBuildings(…,9)` (`:3774`), so placed count ≤75 pre-guard stations (census §2) — unlike lamps, not exact. |

`roadWidth()` callers (blast radius of fixing B1 — all benefit, all must be
smoke-checked §6):

| Caller | Use | Co. 572 before → after |
|---|---|---|
| `:3465-3472` road ribbon | asphalt colour, centre dashes, downtown sidewalks at width ≥9 | 17 m wide-road dressing (dashes, `asphaltWide`) → 6.5 m residential ribbon |
| `:3696, 3704-3730` plant/lit loop | tree vs lamp branch per 30 m station | 85 lamps → 0 lamps; falls into `plant` branch, roadside trees become *possible* (new visual, §4 R3) |
| `:2837-2838` `findDowntown()` | candidates need width ≥9 | Co. 572 exits the downtown-anchor candidate set (anchor should be US-72/Wheeler; proof must log it, R2) |
| `:6706-6707` `placePlayer()` fallback | spawn road needs width ≥9 | Co. 572 exits fallback candidates |
| `:3424-3427` `rGrid` | per-point width stored for ground/road queries | 17 → 6.5 recorded width |
| `:2114` minimap | line width `clamp(width*sc, 0.6, 2.4)` | Slightly thinner line (clamp caps most of the delta) |

Placement site named in the brief: `streetLight()` builder `:2984-2989`
(benign — draws whatever it is given), sole call `:3728-3729` inside the
`lit` branch `:3726-3730` of the loop at `:3695-3731`. The bug is not in
the builder; it is upstream in B1 feeding it width 17 for Co. 572.

### 1.2 Clean — Python / Blender (no bare-`'72'` name match anywhere)

| Site | Form | Verdict |
|---|---|---|
| `scripts/build_world_data.py:113` | `"united states highway 72" in lname` (full phrase) → 17/12 m `measured` | Correct; Co. 572 gets `geo.road_width_for_highway` 6.2 m. Web must converge to this standard (§3). |
| `src/rogersville_world/blender_scene.py:6680, 7245, 9982, 9992, 10030, 10209, 10627, 11515` (+ comments) | `"united states highway 72" in …lower()` full phrase | Correct. |
| `src/rogersville_world/geo.py:379` tier table, `:288,309,311` named substrings | full words, no digits | Correct. |
| `src/rogersville_world/skate_kit.py:186-192` `build_light_pole` | no name matching at all | N/A (placement is by caller). |
| `scripts/export_web_town.py:94-99` | copies `name`/`highway`/`pts` only, drops `scope`/`width_m` | Not a match bug; the reason corridor-only can't be web-filtered yet (§5). |

### 1.3 Excluded false positives

`web/three.module.js:308` hex LUT `'72'` and all `web/examples/**` are
vendored three.js r169 (never edit, AGENTS) — grep noise only.
`web/entrance.js:1,198` hard-codes US-72 *coordinates*, no name match.
Numeric literals elsewhere in `game.js` (0.72 roughness `:363`, `720 ollie`
`:5465`) are not name tests. Grep of `src/` + `scripts/` for
`indexOf('72')` / `'72' in` / `contains(…72`: **zero hits**.

## 2. Before/after counts by road (replayed at HEAD from `town.json`)

Rule replicated: run ≥40 m, stations 14, 44, 74… < length; lamps iff
effective width ≥12. Lamps have no building guard, so counts are exact
(what the browser places), not upper bounds — for lamps only.

| Road name (`town.json`) | Highway / records / length | Width old → new | Lamps old → new | Frontage trees* old → new |
|---|---|---|---|---|
| United States Highway 72 | trunk / 19 / 14 423 m | 17 → 17 | **479 → 479** | 421 → 421 |
| Lauderdale County 572 | residential / 2 / 2 543 m | 17 → **6.5** (`ROAD_W.residential`, `:237`) | **85 → 0** | 75 → 0 |
| All other 489 records | — | unchanged | 0 → 0 | 0 → 0 |
| **Total** | 510 | | **564 → 479 (−85)** | 496 → 421 (pre-guard) |

\* Frontage-tree stations before the `clearOfBuildings(…,9)` guard
(`:3774`); placed trees are a guarded subset, so 75 is the phantom
*exposure*, not a placed count. Lamp delta is exact.

Cross-check vs generator data (`data/world/roads.json`, same replay on
`width_m≥12`): US-72 = 479 (158 corridor + 321 backdrop), Co. 572
`width_m` 6.2 → 0 lamps — the web and generator censuses agree once B1 is
fixed, which is precisely the propsjson spec's 483/162 arithmetic
(479 + 2 vintage + 2 school; corridor-only 158 + 4). Name sweep: of all
digit-bearing names in `town.json` (Co. 26…636, AL-207, …), only
`…Highway 72` and `…County 572` contain substring `72` — the exact-match
change is provably a one-road delta at HEAD.

## 3. Fix spec (proposed diffs — NOT applied)

One shared predicate beside `roadWidth()` (`game.js:2734`), used at both
bug sites. Dot-stripping first is load-bearing: without it `U.S. 72`
tokenises to `u`,`s`,`72` and the `us` test fails.

```js
// US-72 by full route name, never a digit substring: '72' also matches
// Lauderdale County 572 (85 phantom lamps + a 17 m ribbon at HEAD).
// Mirrors the generator's full-phrase test (build_world_data.py:113).
function isUS72(name) {
  const t = (name || '').toLowerCase().replace(/\./g, '')
    .replace(/[^a-z0-9]+/g, ' ').trim().split(/\s+/).filter(Boolean);
  return t.includes('72') && (t.includes('united') || t.includes('us'));
}
function roadWidth(road) {
  if (isUS72(road.name)) return 17;
  return ROAD_W[road.highway] || 6;
}
```

```js
// game.js:3758 (frontage trees) — same predicate, no second copy of the rule:
if (!isUS72(r.name) || r.pts.length < 2) continue;
```

Predicate truth table (acceptance for the implementer's test, §6):

| Name | `isUS72` | Why |
|---|---|---|
| `United States Highway 72` | ✔ | tokens `united…72` |
| `US-72`, `U.S. Highway 72`, `US Highway 72` | ✔ | hyphen/dot normalisation → `us` + `72` |
| `Lauderdale County 572` | ✘ | token is `572`, not `72` |
| `Highway 572`, `County Road 72`, `AL Highway 207`, `` (empty) | ✘ | no standalone `72`+`united`/`us` pair |

Deliberately **not** in this fix: no `scope` filtering, no preset/registry
work (lamps.md S/M lane), no `ROAD_W` changes, no python/Blender edits
(already full-phrase correct). Renaming risk if OSM ever emits a bare
`Route 72`: predicate fails, but `highway:trunk` still yields width 12 →
lamps still spawn (7.5 m offset, 12 m ribbon) — degraded, not dark. See R4.

## 4. Risks

| # | Risk | Mitigation in spec |
|---|---|---|
| R1 | **Anchor/spawn shift**: `findDowntown` (`:2837`) and the `placePlayer` fallback (`:6706`) gate on width ≥9; Co. 572 leaving the candidate set could move spawn if today's anchor sat on a Co. 572 vertex. | Proof logs the anchor road name + spawn coords before/after (§6); expected anchor is US-72/Wheeler frontage, but this is checked, not assumed. |
| R2 | **Co. 572 gains trees**: width 6.5 flips it to the `plant` branch (`:3716-3725`, 30 m stations, p≈0.66 after skip, 11 m guard) — roadside trees appear where lamps were. | Expected and arguably correct for a residential road; proof shoots one Co. 572 stretch (§6) so the swap is a reviewed visual, not a surprise. Backdrop-scope roads getting web trees is pre-existing behaviour for every other `<12 m` road. |
| R3 | **Corridor-only confusion**: reviewer sees 479 ≠ decided 158 and calls the fix incomplete. | Verdict + §5 name it plainly: exact-match fix ≠ scope policy. 321 backdrop US-72 lamps remain until F3 consumes `props.json`; interim divergence documented in the lamps lane already (lamps.md risk 1). |
| R4 | **Future name variants** (`Route 72`, `US Route 72`): `US Route 72` passes (`us` token); bare `Route 72` fails → trunk width 12 fallback keeps lamps but narrows the ribbon. | Accept for HEAD data (only 2 substring-`72` names exist, §2 sweep). If a re-export ever introduces a variant, the census (§6) catches it as US-72 count ≠ 479. |
| R5 | **Grep false-negatives later**: vendored `three.module.js` `'72'` LUT keeps matching naive greps, training reviewers to ignore results. | §1.3 exclusion recorded; proof greps exclude `three.module.js`/`examples/`. |
| R6 | **GLB mode**: procedural lamps hide with `townMeshes` in GLB mode, so the phantom 85 were never visible there — fix is web-procedural only; Blender never had them. | No Blender rebuild needed or wanted for this slice; proof notes GLB unchanged. |

## 5. Slice order

| Slice | Work | Exit evidence |
|---|---|---|
| **F1 exact-match fix (this spec)** | `isUS72` + replace `:2737` and `:3758` (§3). Two hunks, `web/game.js` only, no data regen. | Census §6: 564→479, Co. 572 = 0 lamps/trees-stations; US-72 byte-identical counts. |
| **F2 props.json generator (corridor-only)** | propsjson spec S1: `build_props()` with `width_m≥12` gate (already exact via `roads.json`), `scope` per record, corridor-only emission per boss decision. Depends on F1 only for census parity, not code. | Generator stats: 158 corridor arterial + 4 seen = 162 pre-guard; zero Co. 572 records by construction. |
| **F3 web consumes registry** | propsjson §6.2: delete `lit` branch `:3726-3730`, consume `town.json["lamps"]`. At this point B1's lamp effect is fully superseded (ribbon width still uses `roadWidth`, so F1 remains load-bearing permanently). | Web lamp count == registry count under corridor policy; no procedural fallback. |
| **F4 Blender consumer** | propsjson §6.3 stage. Orthogonal to F1. | Stage counts == registry by type. |

F1 is shippable alone and must not wait for F2–F4.

## 6. Proof bar (all required before "done")

**Census (the regression proof — lamp count per road name):**

1. Replay script (python over `town.json`, replicating `:3703-3730`) run
   before/after F1 prints per-name lamps: `United States Highway 72`
   479→479, `Lauderdale County 572` 85→0, total 564→479, all other names 0.
   Same script asserts the §3 truth table against `isUS72` semantics.
2. In-browser check: build log/console census grouped by `r.name` at the
   `:3728` call matches the replay exactly (lamps are unguarded, so no
   drift is explainable); frontage-tree stations on Co. 572 = 0 (placed
   tree count itself is guard-dependent — report it, don't assert 75).
3. Grep proof: `indexOf('72')` / bare `'72'` name tests = **0** in
   `web/game.js` (excluding vendored `three.module.js`, `examples/`).

**Visual / gameplay:**

4. Co. 572 stretch shot: 6.5 m ribbon, no lamp row, no centre dashes;
   roadside trees (R2) present-or-absent recorded as-reviewed.
5. US-72 spine shot: lamp chain unchanged (479 stations, alternating
   sides), 17 m ribbon + dashes unchanged.
6. Spawn/downtown anchor road name + coords logged before/after (R1);
   identical, or the delta is explained and accepted in the landing note.
7. Minimap shot: Co. 572 line no longer clamped-fat.

**No-regression:** `python -m pytest tests -q` passes (no python touched,
but the suite is the repo gate); game boots with zero console errors and
`roadWidth` returns 17/6.5/11 for US-72/Co.572/primary spot-checks.

> Skipped: browser run, code edits (brief: cloud/light spec lane, diffs
> not applied). All counts are code-replayed from committed `93fc92e`
> data this pass (`town.json` + `roads.json`); frontage-tree *placed*
> counts need the browser guard evaluation in proof item 2. Risk the
> implementer must know: F1 alone leaves 321 backdrop-scope US-72 lamps
> (R3) — corridor-only completion is F2/F3, not this diff.

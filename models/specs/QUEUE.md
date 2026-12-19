# Model spec queue

Owner refs: six sheets in the Drive "Refs" folder (`1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965`) — `base_pieces_sheet.webp`, `vehicles_sheet.webp`, `weapons_sheet.webp`, `hollow_sheet.webp`, `player_sheet.webp`, `night_raid_sheet.webp`. Specs live in `models/specs/<id>.md`. Fix wave branch `specs/model-specs-fix-wave` (off `f8151dd`), one PR: rewrites all 38 specs to the fixed contract template, adds `tools/check_model_spec.py` and `tests/test_model_specs.py`, and one `COORDINATION.md` line. Run `python3 tools/check_model_spec.py` before sending any spec to Blender; all 38 pass.

## Build order (Blender agent)

Base pieces first (unblock the base loop), then vehicles, then weapons, then Hollow, then player.

| # | Spec | Status | Game id wired? | Class / cap (`audit_model.py`) | Notes |
|---|---|---|---|---|---|
| 1 | `base-fence.md` | specified | yes (`base-fence`) | item 3k | replaces old GLB; sheet "3m / 1m grid" traps |
| 2 | `base-gate.md` | specified | yes (`base-gate`) | item 3k | closed leaf only; game hides it when open |
| 3 | `base-workbench.md` | specified | yes (`base-workbench`) | item 3k | top y 0.95, height 1.40 |
| 4 | `base-campfire.md` | specified | yes (`base-campfire`) | item 3k | walkthrough piece; no emission |
| 5 | `base-bedroll.md` | specified | yes (`base-bedroll`) | item 3k | walkthrough piece; no tint variants |
| 6 | `base-stash.md` | specified | yes (`base-stash`) | item 3k | solid; lid closed |
| 7 | `base-garden-plot.md` | specified | yes (`base-garden-plot`) | item 3k | must be 2.00 × 2.00 m (old GLB 2.5 m squeezed by game) |
| 8 | `base-water-collector.md` | specified | yes (`base-water-collector`) | item 3k | height ≤ 1.10 |
| 9 | `base-beacon.md` | specified | yes (`base-beacon`, wired at `89a6f2c`) | item 3k | node contract in `web/base_piece_models.js`; GLB missing |
| 10 | `base-board-rack.md` | specified | yes (`base-board-rack`, wired at `89a6f2c`) | item 3k | node contract in `web/base_piece_models.js`; GLB missing |
| 11 | `base-barricade.md` | specified (3 files: t1/t2/t3) | yes (`base-barricade`, wired at `89a6f2c`) | item 3k each | same geometry/nodes, colours only; tier loader in `web/base_house_site.js`; GLB missing |
| 12 | `bicycle.md` | specified | yes (`bicycle`) | bike 8k | nodes `wheel_F`, `wheel_R`, `crank_L`, `crank_R` (not wheel_FL/FR/RL/RR) |
| 13 | `sedan.md` | specified | yes (`sedan`) | car 12k | 4 wheel nodes + glass + taillight; 8 draws |
| 14 | `pickup.md` | specified | yes (`pickup`) | car 12k | single cab, 5.90 m contract; 8 draws |
| 15 | `weapon-skateboard.md` | specified | **no** — new id | item 3k | throwable melee; distinct from ride `skateboard` |
| 16 | `weapon-crowbar.md` | specified | **no** — new id | item 3k | pry + melee |
| 17 | `weapon-hammer-claw.md` | specified | **no** — new id | item 3k | |
| 18 | `weapon-hatchet.md` | specified | **no** — new id | item 3k | |
| 19 | `weapon-kitchen-knife.md` | specified | **no** — new id | item 3k | |
| 20 | `tool-wrench-adjustable.md` | specified | **no** — new id | item 3k | |
| 21 | `tool-flashlight.md` | specified | **no** — new id | item 3k | lens not emissive |
| 22 | `tool-multi-tool.md` | specified | **no** — new id | item 3k | folded pose only |
| 23 | `tool-duct-tape.md` | specified | **no** — new id | item 3k | |
| 24 | `tool-rope-coiled.md` | specified | **no** — new id | item 3k | |
| 25 | `weapon-bat.md` | specified | **no** — new id | item 3k | from night raid sheet; also on `raider-night` |
| 26 | `weapon-rifle.md` | specified | **no** — new id | item 3k | **owner now allows guns**; supersedes old "no guns" docs |
| 27 | `hollow-swarm.md` | specified | yes (`hollow-swarm`) | rider/enemy 12k | height 1.95 m contract (sheet 1.72/1.58 trap); 19 bones; 17 clips |
| 28 | `rider-a-slate.md` | specified | yes (`rider-a-slate`) | hero rider 16k | sheet look supersedes old Rider A brief; atlas 1024 (sheet says 2048) |
| 29 | `raider-night.md` | specified | yes (`raider-night`) | rider/enemy 12k | Raider A — bat / mask (old "pipe club" brief superseded) |
| 30 | `raider-night-b.md` | specified | **no** — new variant | rider/enemy 12k | Raider B — flashlight / pack |
| 31 | `raider-night-c.md` | specified | **no** — new variant | rider/enemy 12k | Raider C — rifle; gun allowed now |
| 32 | `prop-floodlight.md` | specified | **no** — new prop id | prop 8k | lens not emissive; standalone mast |
| 33 | `prop-sandbag-stack.md` | specified | **no** — new prop id | prop 8k | |
| 34 | `prop-wood-crate.md` | specified | **no** — new prop id | prop 8k | |
| 35 | `prop-steel-drum.md` | specified | **no** — new prop id | prop 8k | |
| 36 | `prop-tarped-crate.md` | specified | **no** — new prop id | prop 8k | |
| 37 | `prop-board-stack.md` | specified | **no** — new prop id | prop 8k | |
| 38 | `prop-planter-box.md` | specified | **no** — new prop id | prop 8k | |
| 39 | `town-hall.md` | specified | unwired — reserved, needs `building_overrides.json` row | building 20k | two-storey civic hall; 20 × 14 × 9 m; portico, steps, sandbags; needs placement row `[20, 14]` |
| 40 | `country-church.md` | specified | yes (`country-church`) | building 20k | First Community Church; 15 × 22 × 12 m; steeple + cross; re-centred footprint |
| 41 | `redrock-fuel.md` | specified | yes (`redrock-fuel`) | building 20k | fuel depot; 24 × 16 × 5.6 m; canopy, 4 pumps, kiosk, pylon, sandbags |
| 42 | `survivor-camp.md` | specified | unwired — new slot, needs placement row | building 20k | survivor compound; 14 × 12 × 6.5 m; walls, gate, watchtower, tents, stall, campfire, stash |
| 43 | `base-house.md` | specified | yes (`base-house`) | building 20k | Lee Street base house; 7.2 × 13.5 × 3.44 m; 15 contract nodes; 2,516 paint tris; Blender lane owns the atlas repaint |
| 44 | `farmhouse.md` | specified | unwired — reserved, needs placement row | building 20k | two-storey farmhouse; 13 × 11 × 8.5 m; porch, chimney, kudzu; needs placement row `[13, 11]` |
| 45 | `lakeside-cabin.md` | specified | yes (`lakeside-cabin`) | building 20k | lakeside cabin; 10 × 8 × 4.5 m; porch, door, 3 windows, firewood, net, reeds |
| 46 | `lake-the-shallows.md` | specified | unwired — reserved, needs placement row | building 20k | camp at the shallows; 18 × 14 × 2.5 m; dock, rowboat, 2 tents, tarp lean-to, fire ring, log benches, fence, reeds, lily pads; placement `[18, 14]`, collide false |
| 47 | `farm-the-orchard.md` | specified | unwired — reserved, needs placement row | building 20k | barn, silo, tool shed, 4 apple trees, tractor, crates; 24 × 18 × 9 m; placement `[24, 18]`, collide false |
| 48 | `storage-units-the-lockers.md` | specified | unwired — reserved, needs placement row | building 20k | one 5-door locker block, chain-link fence + gate, bollards; 18 × 8 × 4.6 m; placement `[18, 8]`, collide true |
| 49 | `library-the-archive.md` | specified | unwired — reserved, needs placement row | building 20k | brick library; 16 × 12 × 7 m; pediment entry, boarded windows, ramp, AC; placement `[16, 12]`, collide true |
| 50 | `sports-complex-the-diamond.md` | specified | unwired — reserved, needs placement row | building 20k | 40 × 40 × 9.2 m pocket diamond module (sheet full 90 ft field is too big for one model); backstop, bleachers, dugouts, fence, scoreboard, 4 light poles; placement `[40, 40]`, collide false |
| 51 | `cemetery-the-stones.md` | specified | unwired — reserved, needs placement row | building 20k | 28 × 22 × 8.6 m; gate, pillars, fence, chapel shed, old oak, 42+ headstones, gravel path, benches; placement `[28, 22]`, collide false |
| 52 | `bridge-broken-span.md` | specified | unwired — new id, needs placement row | building 20k | 24 × 9 × 8.6 m broken highway bridge; 0.9 m skate gap, pier, fallen chunk, twisted guardrail, barricades; placement `[24, 9]`, collide false |
| 53 | `school-gym-the-gym.md` | specified | unwired — new id, needs placement row | building 20k | 9 × 21.2 × 8.55 m brick gym; barrel roof, arched windows, green doors; placement `[9, 21.2]`, collide true |
| 54 | `bank-the-vault.md` | specified | unwired — new id, needs placement row | building 20k | 15.4 × 10 × 5.6 m limestone bank; entry surround, blank plaque, barred windows, drive-through canopy; placement `[15.4, 10]`, collide true |
| 55 | `garden-plot.md` | specified | unwired — new prop id | prop 8k | mature raised-bed plot + watering can; 2.9 × 1.2 × 0.95 m; distinct from `base-garden-plot` |
| 56 | `workbench-crafting.md` | specified | unwired — new prop id | prop 8k | full tool workbench, pegboard, lamp, shelf, skateboard rack; 1.8 × 0.85 × 2.0 m; distinct from `base-workbench`; prop gate overrides sheet 18.4k tris / 2k PBR |
| 57 | `beacon-tower.md` | specified | unwired — new id, needs placement row | building 20k | RG_AQ_PROP_BEACON_01; 4.6 × 4.2 × 8.6 m scaffold tower, mast, dish, Yagi, solar panel, generator; placement `[4.6, 4.2]`, collide true |
| 58 | `fire-station.md` | specified | yes (`fire-station`) | building 20k | old town fire station No. 2 rebuilt to Drive sheet `001 ROGER - FIRE STATION`; 17.2 × 11.2 × 11.6 m; flat roof behind stepped parapet, two bays, pedestrian door, rear-west louvred hose tower with slate pyramid roof, east generator + fuel tank; placement `[16, 12]` |

**58 specs written** (38 wave-1 + 7 wave-2 buildings + 12 wave-3 remaining sheets + fire-station). 22 land on existing game ids (`base-fence, base-gate, base-workbench, base-campfire, base-bedroll, base-stash, base-garden-plot, base-water-collector, base-beacon, base-board-rack, base-barricade, bicycle, sedan, pickup, hollow-swarm, rider-a-slate, raider-night, country-church, redrock-fuel, lakeside-cabin, base-house, fire-station`); 36 need the code lane to add an id/slot or placement row before the game loads them. The game fails soft on unlisted ids, so models can land before wiring.

## Not yet specified (follow-up waves)

- `base-house` — specified in this wave (`models/specs/base-house.md`); the Blender lane is repainting the existing model from `docs/critic-new-assets.md`.
- Chain-link fence + corrugated patch gate from `night_raid_sheet.webp` section 03 — different from the buildable `base-fence`/`base-gate`; needs its own ids (e.g. `prop-chainlink-fence`, `prop-chainlink-gate`).
- Hollow variants B and C (`roger-hollow-variants-ref-sheet.webp` in Drive).
- Other riders (`rider-b-flannel`, etc.) — only the player slot `rider-a-slate` is in this batch.
- Old bicycle prop from `night_raid_sheet.webp` section 10 — `bicycle.glb` is reused as scenery.
- Base floor / wall / door / roof tiers (live tiers 1–5 Lash/Timber/Block/Sheet/Plate in `web/base_tiers.js`; `base_house_site.js` makeshift tiers) — no sheet in this batch.
- Other Drive refs (storefront, key art night raid, sunrise mood boards) — outside the six attached sheets.
- Night raid sections 01, 04, 07, 08, 09 are mood/lighting/layout, not models: no spec.

## Traps that apply to every spec

| Trap | Rule used in all specs |
|---|---|
| Base sheet "All pieces snap to 1m grid", "3m segment", "Same fence height" | Game grid is 2.0 m (`BASE_GRID_M`); footprints come from `data/game/base_pieces.json`; exact w × d. |
| Weapons sheet "origin at grip / center mass" | Origin is ground centre, front -Z; grip point is a number in the spec; no empties. |
| Weapons sheet "certain roughness map" / "2–4% roughness variation" | No extra maps: one matte painted material, roughness 0.95, metallic 0, specular 0.10. Wear is atlas paint. |
| Sheet heights/lengths (hollow 1.72, bike 1.78, sedan 4.62, pickup 5.08) | Game contracts win (hollow 1.95, bike 1.72, sedan 4.90, pickup 5.90). |
| Player sheet "2048 MAPS" | Painted atlas ≤ 1024 px. |
| Old "no guns" docs | Superseded by the owner: `weapon-rifle` and raider C's rifle are allowed. |
| Decals, labels, lettering, plates, logos | Paint only, no readable text, no geometry. |
| Ink numbers | Ink thickness comes from the `STYLE_BLENDER.md` class table, not a flat 0.012 m: item 0.004, base piece 0.008, prop 0.008, bicycle 0.014, vehicle 0.014, rider 0.012, hero 0.012, building 0.030. Roughness 0.95, metallic 0, specular 0.10, base #2A1C14. `Col` steps 1.00 / 0.80,0.75,0.68 / 0.56,0.46,0.38. Every hulled part ≥ 2 × ink + 4 mm painted core; thinner parts are `detail` rows on a carrier. |
| Hull manifest and bounds | Each spec has an explicit `Hull manifest: N hull, M detail parts` line (also in Done when). Header size = part-table AABB = collision box = Done-when bounds; parts touch (gap ≤ 0.020 m), no part hidden inside another part's AABB, no AABB containment. |
| Budgets and draws | Paint tris inside the class gate (item 300–1500, base 600–1500, prop 900–4000, bicycle 2500–4000, vehicle 3000–6000, rider 3000–6000, hero 3500–8000, building 2500–6000); total, draws, materials and GLB size checked by `tools/check_model_spec.py`. Waivers in headers: vehicles 4 materials / 8 draws (wheel nodes + glass + taillight, same as README `police-cruiser`), bicycle 6 draws, characters 4–5 draws (Body + removable gear meshes + ink). |
| GLB budget | Task ceiling < 1.5 MB; `audit_model.py` class caps are stricter (item/base 400 KB, prop/bike 1 MB, vehicle/rider/hero 1.4 MB, building 1.5 MB); tri budget per part in each spec. |
| Buildings | Class `building`: ink 0.030 m, every hulled part ≥ 0.064 m thick (2 × ink + 4 mm core), paint 2,500–6,000 tris, total ≤ 20,000, 3 draws (one paint mesh + ink), 2 materials, one 1024 px atlas, ink coverage ≤ 0.085 m, GLB < 1,536 KB. Footprint from `data/game/building_overrides.json`; origin ground centre with z centred; front -Z. Door/window/hull node names: `base-house` 15 `EXPECTED_GLB_NODE_NAMES`; church/cabin/fuel keep their `*_Door_*` / `*_Win*` / `*_Window_*` names. No lettering or logos. |

## Characters — shared contract

- 19 bones, exact names as the existing GLBs: `hips, spine, chest, neck, head, shoulder.L/R, upper_arm.L/R, lower_arm.L/R, hand.L/R, upper_leg.L/R, lower_leg.L/R, foot.L/R`. `.L` = -X.
- Clips: the 12 required by `MODEL_PACK.riderClips` (`Bail, BikePedal, CarDrive, EmoteWave, Idle, IdleLook, Point, SkateGlide, SkateOllie, SkatePush, Victory, Walk`) plus the 3 legacy alias pairs present in the existing files (`SkateCruise` = `SkateGlide`, `Ollie` = `SkateOllie`, `Fall` = `Bail`) = 17 clip names.
- Node pattern: `<Prefix>_Root` → `<Prefix>_Armature` (skin) → `<Prefix>_Body`, `<Prefix>_Gear_*`, `<Prefix>_ink`. Material names: `mat_<id>` + `ink`.

## Contract checker

- `python3 tools/check_model_spec.py` — stdlib only; parses every `models/specs/*.md` and fails on missing sections, header/part-table/collision/done-when bounds mismatch, ink thickness below the class minimum, hulled parts thinner than 2 × ink + 4 mm, `detail` rows that are thick enough to hull, floating gaps over 0.020 m, parts hidden inside another part's AABB, budgets over the class gate, missing hull manifest, missing done-when, or a draw/material count over the class cap without a `Waiver:` header line.
- `python3 -m pytest tests/test_model_specs.py -q` — runs the checker over all 57 specs, checks every spec is listed in this queue, and has negative tests for each trap.
- Current result: **57/57 specs pass**.

## Wave 3 remaining location and prop specs (this PR)

- Twelve specs from the remaining Drive "Refs" sheets: `lake-the-shallows`, `farm-the-orchard`, `storage-units-the-lockers`, `library-the-archive`, `sports-complex-the-diamond`, `cemetery-the-stones`, `bridge-broken-span`, `school-gym-the-gym`, `bank-the-vault` (class `building`), `garden-plot`, `workbench-crafting` (class `prop`), `beacon-tower` (class `building`). All 12 pass `tools/check_model_spec.py` (57/57 specs pass). The 12 source sheets are committed under `refs/roger-*-ref-sheet.webp`.
- `building` specs: ink 0.030 m, all hull parts ≥ 0.064 m, paint 3,412–5,996 tris, total 6,824–12,992, 2 draws, 2 materials, one 1024 px atlas. `prop` specs: ink 0.008 m, all hull parts ≥ 0.020 m, paint 1,428–1,512 tris, total 2,856–3,024, 2 draws, 2 materials. Every spec has an explicit hull manifest (no `detail` rows), 3 value bands and hatching paint notes, no near-black roofs, and header size = part bounds = collision = done-when.
- Sheet ids are the source of truth; none of the 12 is added to `MODEL_IDS` or `data/game/*.json`. Wiring notes in each header: `lake-the-shallows` `[18, 14]`, `farm-the-orchard` `[24, 18]`, `storage-units-the-lockers` `[18, 8]`, `library-the-archive` `[16, 12]`, `sports-complex-the-diamond` `[40, 40]`, `cemetery-the-stones` `[28, 22]`, `bridge-broken-span` `[24, 9]`, `school-gym-the-gym` `[9, 21.2]`, `bank-the-vault` `[15.4, 10]`, `beacon-tower` `[4.6, 4.2]`; `garden-plot` and `workbench-crafting` are new prop ids distinct from `base-garden-plot` and `base-workbench`.
- Sheet traps recorded: no readable lettering (sports scoreboard/ads, bridge signs, gym tablet, bank plaque/logo, beacon labels, garden/workbench labels are blank paint); `sports-complex-the-diamond` is a 40 × 40 m pocket-diamond module instead of the full 90 ft field; `workbench-crafting` uses the prop gate (2,964 tris, 1024 atlas) instead of the sheet's 18.4k tris / 2k PBR; lamps and beacon lens are non-emissive warm paint; `bridge-broken-span` keeps the 0.9 m gap open and the water slab matte.
- `plans/model-lane-rules.md` is not in this repo or the workspace (same as earlier waves); this PR followed the task rules, `models/STYLE_BLENDER.md` and `docs/critic-new-assets.md`.

## Waivers recorded in spec headers

- `sedan`, `pickup`: 4 materials (`mat_<id>`, glass, taillight, `ink`) and 8 draws (4 animated wheel nodes + paint, glass, taillight, ink) — same exception as README `police-cruiser`; needs the README/AUDIT note (outside this PR's files).
- `bicycle`: 6 draws (`Bicycle_Paint`, `wheel_F`, `wheel_R`, `crank_L`, `crank_R`, `ink`), 2 materials.
- `rider-a-slate`, `hollow-swarm`, `raider-night`, `raider-night-b`, `raider-night-c`: 4–5 draws (Body + removable gear meshes + ink), 2 materials — matches the existing character files' gear-node layout; needs the README/AUDIT note (outside this PR's files).

## How to add a spec to this PR

1. Edit/create `models/specs/<id>.md` using the fixed template: header (`Ref`, `One line`, `Class`, `Ink thickness`, `Size`, `Bounds`, `Collision box`, optional `Waiver`), then `## Size, grid, origin`, `## Parts`, `## Ink`, `## Collision and use`, `## Sheet traps`, `## Done when`.
2. Run `python3 tools/check_model_spec.py` until the spec passes.
3. Add a row to the table above.

## Skills used for these specs

- **create-game-assets** — style guide and palette discipline, per-part tri/atlas budgets, the "done when" QA checklist, trap list (fake transparency, text, decals-as-geometry, wrong atlas sizes), class-table ink thickness and hull/detail rules.
- **level-design** — footprint/grid rules (2 m grid, 0.5 m quarter-cell snap, walkthrough vs solid pieces, exact collision rects matching visible mesh, no invisible larger footprints), placement/use notes per piece and soft-lock checks for gated pieces (`base-gate`, `base-barricade`, `base-board-rack` anchor).
- **pstack-agent-direction** — plan before code, parallel slices with clear reports, adversarial checks (the critic's traps T1–T6 became checker rules), proof by running (`tools/check_model_spec.py` + pytest), plain writing.

## Wave 2 buildings (this PR)

- Seven building specs on the fixed template: `town-hall`, `country-church`, `redrock-fuel`, `survivor-camp`, `base-house`, `farmhouse`, `lakeside-cabin` (class `building`, ink 0.030 m, 2 draws, 2 materials, paint 2,516–5,620 tris, all hull parts ≥ 0.064 m, explicit hull manifest, header = part table = collision = done-when). All 7 pass `tools/check_model_spec.py` (45/45 specs pass).
- `base-house` keeps the existing model contract (15 `EXPECTED_GLB_NODE_NAMES`, 7.2 × 13.5 × 3.44 m, 79 source parts, 74 hull + 5 detail). The spec adds only the critic's two front-window sills and two header blocks (+48 paint tris) to reach the 2,500 paint floor; the Blender lane owns the atlas/roof repaint and no new art numbers are invented.
- `town-hall`, `survivor-camp`, `farmhouse` have no existing GLB and need a placement row in `data/game/building_overrides.json` (and for `survivor-camp` a new slot) in the code lane; `country-church`, `redrock-fuel`, `lakeside-cabin` already have placement rows.
- No lettering or logos on any building (blank sign boards, blank fascia, blank price pylon, blank notice board).

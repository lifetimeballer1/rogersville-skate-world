# Critic review: new base house, 38 model specs and model-lane workflow

> **Re-review update (2026-12-16, base `9048b75`, PR #42):** the base house was repainted and re-scored **6/10 FAIL** (was 4/10 FAIL). See [Re-review: base house repaint](#re-review-base-house-repaint-pr-42-base-9048b75) at the end.
>
> **Pre-flight update (2026-12-16, base `89a6f2c`):** base-pieces batch pre-flight: **4 GO, 6 NO-GO**. All 10 specs pass `tools/check_model_spec.py`; six specs have geometry errors the checker misses and must be fixed before Blender starts. See [Pre-flight: base pieces batch](#pre-flight-base-pieces-batch) at the end.

- **Date:** 2026-12-16
- **Base:** `feat/rogersville-skate-world` at `a5c0d70` (PR #33 base-house GLB and PR #34 model specs are already in base).
- **Branch:** `critic/new-assets-review`. Docs-only: this file and one `COORDINATION.md` entry. No `models/`, `web/`, `index.html`, `data/`, `assets/`, or jesce changes.
- **Verdict:** **ISSUES** (not ready to call the new assets at bar; review itself is complete).
  - Base house: **4/10 FAIL** (pass mark 8/10; lowest area gates the score). The technical package is clean, the art is not Telltale-level.
  - 38 specs: **33 FAIL, 5 RISK, 0 clean** by desk contract check. Several specs cannot pass `audit_model.py` or the forced-hull rule as written. Do not send them to Blender unchanged.
  - Workflow: the bottleneck is repeated per-model live-window setup, manual stage/evidence work and rebase/PR churn, not Blender speed. Ranked changes are in Part 3.
- **Reference gap (blocked for one check):** `house_sheet` and the atmosphere art are not in this repo. I found only `concept_art/_style/STYLE_TARGET_pack.jpg` (backpack sheet). I judged against `concept_art/STYLE_GUIDE.md`, `REVIEW_STANDARD.md`, `REFERENCE_NOTES.md`, the written base-house spec and the in-repo screenshots. Sheet-to-model match is **not verified** until the house sheet is added or linked.

## Skills used

- **`pstack-agent-direction`** — goal-first framing, isolated slice, evidence rules, root-cause traps over symptom patches, plain report.
- **`create-game-assets`** — style target, palette/value discipline, atlas hand-paint craft, evidence gates and provenance.
- **`game-ui-ux`** — 390 x 844 read, HUD occlusion in the in-game shots, safe-area and evidence framing.
- **`game-feel`** — used lightly: readability of held and placed props/weapons, weight/recoil and ink carry at gameplay size; no sound or animation feedback work in this slice.

---

## Part 1: Base house review

### Evidence inspected

- `models/base-house/base-house.glb` parsed: 439,968 bytes, 82 nodes, 2 meshes (`BaseHouse_Paint` 2,468 tris, `BaseHouse_ink` 2,368 tris), 2 materials (`mat_base-house`, `ink`), one embedded 1024 px atlas, 0 animations. Paint bounds x -3.0..4.2, y 0..3.4425, z -5.5..8.0. Hull manifest 74/74, 5 skipped (`front_door_handle`, 4 nails). `KHR_materials_specular` is used; no Draco or meshopt.
- Extracted atlas: 16 flat swatch tiles, sparse scratches and blobs. No broad brush strokes, no hatching, no 3-step painted value blocks inside tiles.
- 30 `models/screenshots/base-house-*.png`: 19 live build-stage/window shots (`build-01`..`build-09`), 11 game captures at 390 x 844 (front, front-detail, carport, wide, woodpile, back, north, dawn, night, in-game front HUD, in-game carport HUD).
- `models/README.md` base-house section, `models/STYLE_BLENDER.md`, `models/AUDIT.md`, `models/specs/QUEUE.md`.
- Tests: `pytest tests -q` -> **64 passed, 1 skipped**; `node tests/js/base_house_glb_swap_test.mjs` PASS; `node tests/js/base_house_barricade_test.mjs` PASS.

### Scores

| Area | Score /10 | Why this score |
|---|---:|---|
| Design and silhouette | 5 | Massing reads as a house with carport, steps, board rack and woodpile. The roof is a heavy dark slab with no eave depth; porch/carport posts are thin sticks; the back elevation does not match the front. At 390 px the house is mostly a pale box under a black slab. |
| Ink lines | 5 | Baked hull is clean and unbroken at the frame edges, and ink colour is warm black. But weight is uniform on every edge, heavy on door/window frames and X boards, and there is no line-weight hierarchy or break-up. Small parts (`front_door_lantern`, `gable_vent`) clog with ink. |
| Palette and value | 6 | Cream, brown, muted green tarp and rust are in-family and not neon. But the roof and carport roof compress to near-black; night renders as a grey box; back wall is brown wood while front/north are cream; accents do not reach the 10% limit visibly. |
| Hand-painted texture craft | 4 | Atlas is 16 flat swatches with sparse scratches. No brush strokes, no hatched shadows, no hard 3-step values. Only `woodpile` logs show real painted material. Roof, carport roof, steps and walls read as flat fills. |
| Material read | 5 | Shape says wood/cream/concrete/metal, paint does not. Roof reads as black plastic; glass is flat blue-grey; carport roof reads as the same black slab as the house roof; concrete steps have no wear or form. |
| In-game readability (390 x 844) | 5 | Footprint, door and X boards are visible in daylight. In the night shot the house loses wall/roof separation. The in-game carport HUD shot hides the house behind the character and HUD. X boards on `front_window_1`/`front_window_2` are too clean and too uniform to read as scavenged material. |
| Technical fit and contract | 8 | 4,836 tris, 2 draws, 2 materials, 1024 atlas, 429 KB GLB, all 15 contract names present, tests pass, hull manifest exact. Deductions: 1024 atlas is thin for a full house, and no 5-view/wireframe/ref-sheet evidence was shipped. |
| **Overall** | **4** | **FAIL.** `REVIEW_STANDARD.md` passes only at 8/10 per area; the texture-craft score gates the model. Mean is 5.4, not the pass metric. |

### What earns praise

- **Woodpile:** best-painted element in the file. Log ends have tone variation and the tarp gives a second muted material. Keep this direction and spread it to the roof and walls.
- **Technical contract:** 2 draws, 2 materials, 4,836 tris and a preserved node list are exactly the discipline the rest of the lane needs. The GLB is cheap for a weak PC.
- **Carport structure:** posts, footings, beams and fascia create a believable depth read; post footings survive the sloped lot.
- **Front X boards and door opening:** the barricade read is clear at 390 px, and node names stay aligned with `web/base_house_site.js`.

### Concrete fixes (exact node or part)

**P0 — must fix before this is called on-style**

| Node / part | Problem | Buildable change |
|---|---|---|
| `mat_base-house` atlas (`base-house-paint.png`) | 16 flat swatches; sparse scratches; no brush strokes, hatching or hard value steps. | Repaint to 2048 px (or 1024 with fewer, larger tiles). For each material paint 3 flat value bands (light/base/dark) with hard brush edges, ink hatching on the dark band, and one warm sepia shadow. Add low red-clay splash (bottom 0.30 m of `house_body` and `foundation_*`), rust streaks under `gutter`/`downpipe*`, damp band at `house_water_table`, and chipped cream at board ends. |
| `house_body` back face UV | Back wall (`base-house-back-390x844.png`) is brown wood; front/north are cream. | Pick one: either map the back face to the cream siding tile with matching corner trim, or make the back a deliberate weathered board-and-batten with cream gable and paint a clear transition under `roof_eave_fascia`. Fix UVs, do not rely on lighting. |
| `roof`, `roof_shingle_rows`, `roof_eave_fascia`, `roof_rake_trim`, `roof_ridge_cap`, `roof_shingle_patch` | Roof reads as a near-black slab; shingles are not readable at 390 px. | Lighten roof paint to mid slate-brown (keep 3 hard value bands). Increase eave/fascia depth 0.12 -> 0.18 m and overhang 0.35 -> 0.45 m so the roof casts a real dark band on the wall. Raise `roof_shingle_rows` relief 0.02 -> 0.04 m. Add 2-3 lifted/broken shingle rows and one tar patch; paint row shadow hatching at the eave. |
| `carport_roof_ribs`, `carport_beam_*`, `carport_fascia_outer` | Carport roof is the same black slab; beams are near-black. | Paint `carport_roof_ribs` with 3 corrugated value steps (light rib crest, mid pan, dark pan edge) and rust bloom along the south edge; lighten beams/fascia to warm grey-brown so they separate from roof and ground. |
| `front_window_1`, `front_window_2` (frames/mullions), `front_window_1_plank_a/b` | Flat rectangle with uniformly thick ink; clean ribbon X boards; no sill or shutters. | Add 0.04 m sill and 0.06 m header blocks to both windows, recess the glass 0.03 m, add one shutter or a short angled board per window. Break the X-board outline with rough/chipped ends, one split board and visible nail heads; paint grain and shadow where boards cross the frame. |
| `front_door`, `front_door_frame_n/s/top`, `front_door_panel_n/s`, `front_door_lantern`, `front_door_lantern_frame` | Door reads as a flat slab; lantern is tiny and clogged by ink. | Paint two recessed door panels, a kick plate with scuffs, and hand grime around `front_door_handle`. Enlarge lantern 1.2x and paint warm bone-yellow glass with a dark frame so it reads as a light source without emission. |

**P1 — meaningful lift**

| Node / part | Problem | Buildable change |
|---|---|---|
| `carport_post_1..4` and footings | Posts are thin sticks next to a heavy roof. | Thicken posts to 0.16-0.18 m, add simple post caps and concrete pier stains; keep pier height 0.34 m on the slope. |
| `steps` | Plain grey slab, no form or wear. | Build two treads plus side stringers (or timber steps), paint nosing highlights and dirt at the bottom tread; align top tread to `front_door_threshold`. |
| `foundation*`, `house_water_table`, `house_corner_trim` | Flat bands; no damp or cracking. | Paint damp gradient-free hard bands (two steps, not airbrush), hairline cracks and splash on `foundation*`; chip corner trim paint. |
| `front_door_glass`, `front_door_glass_mullion_h/v` | Flat blue-grey glass. | Paint a dark sepia interior with one diagonal bone highlight and a faint warm interior shape; keep it matte. |
| `gable_vent_*`, `gutter`, `downpipe*` | Vent clogs; gutter/downpipe read as plain grey. | Paint dark slat gaps on the vent and rust streaks on gutter/downpipe seams. |
| `woodpile`, `woodpile_tarp` | Best part; silhouette is still tidy. | Add 2-3 protruding split logs and one lifted tarp corner with a hard shadow; do not repaint the log ends. |
| `board_rack`, `board_rack_board_1..3` | Thin clean boards, no scrap character. | Give one board a broken end, add nail heads and paint grain/warp; keep within footprint. |

**P2 — evidence and pipeline**

- Retake in-game HUD captures with the house clearly visible in frame: the current carport HUD shot hides the house behind the character and HUD (`base-house-ingame-carport-390x844.png`). Check HUD safe area at 390 x 844.
- Ship the standard evidence pack: 5-view sheet renders (front, back, north, dawn, night), one wireframe/UV/atlas contact sheet, and a side-by-side with the reference house sheet at matching scale.
- Shoot night at game exposure 0.86 and label any lifted-exposure review shot. Current night shot uses exposure 2.2, so it does not show what the player sees.
- Add `house_sheet` and one atmosphere reference to the repo (or link them here) so sheet match can be reviewed.

### Base-house verdict

The model is a clean, cheap, contract-correct **greybox-plus-ink**. It is not yet hand-painted Telltale art. The gap is concentrated in the atlas (4/10) and roof/carport value design (5/10). Repainting the atlas and rebuilding the roof/carport read should move texture craft and material read to 7-8 without touching the node contract. Do not add triangles or new nodes for their own sake; spend the effort on paint and roof form.

---

## Part 2: Spec spot-check (all 38 specs read)

Method: desk audit of every `models/specs/*.md` part table against its own "Done when", header size and collision box; then against `models/STYLE_BLENDER.md`, `models/AUDIT.md`, `models/README.md` and `models/_lib/audit_model.py` (`item` cap 3,000, `prop` 8,000; class targets). I did not build these in Blender. Numbers are arithmetic from the specs.

**Result: 33 FAIL / 5 RISK / 0 clean.** "FAIL" means the spec contradicts itself, violates an audit/style rule, or promises geometry that will look broken in Blender. "RISK" means it can pass but will ship as a boxy low-detail placeholder.

### Systemic traps (fix in the template before any Blender build)

**T1. 0.012 m ink on every class overrides `STYLE_BLENDER.md` and eats thin parts.**
Every spec says "Solidify 0.012 m ... Overrides `STYLE_BLENDER.md` thickness table." The style table is 0.004 m for items/skateboards, 0.008 m for base pieces, 0.014 m for vehicles, 0.030 m for buildings. At 0.012 m, any hulled part thinner than 0.024 m has no painted core. Confirmed in specs:
- `weapon-skateboard` Deck 0.014 m -> all ink. `Grip_Patch` 0.004 m and 0.22 m long -> forced into hull (>0.20 m) and becomes all ink; the hand rule calls it paint only, contradicting the forced-hull rule.
- `base-beacon` `Cloth_Signal` 0.02 m thick, 0.72 m long -> hulled, all ink.
- `base-fence` `Wire_Row_1..3` 0.02 x 0.02 m, 0.78 m long -> hulled, all ink; as written they are three solid bars, not chain-link.
- `base-workbench` `Saw_Blade` 0.02 m thick, 0.42 m long -> hulled, all ink.
- `prop-steel-drum` `Lid` 0.02 m thick, 0.56 m wide -> hulled, all ink.
- `prop-board-stack` `Sheet_A/B` 0.012 m thick -> hulled, all ink.
- `prop-floodlight` `Cable` 0.02 x 0.02 x 1.90 m -> hulled, all ink; also horizontal (see below).
- `weapon-rifle` barrel Ø0.022 m; `tool-rope-coiled` rope Ø0.024 m = 2 x 0.012 m -> zero core; `weapon-hammer-claw` handle Ø0.03 m; `weapon-bat` handle Ø0.028 m; `weapon-crowbar` shaft Ø0.028 m; `weapon-hatchet` handle 0.032 m -> only 4-8 mm core. Other thin parts (lens, knife blade, wrench handle, flashlight switch) are buried or swallowed if hulled.
- Specs also disagree on whether parts <=0.20 m are hulled. `tool-flashlight` says "hull the whole tool as one silhouette"; `weapon-hatchet` and `weapon-hammer-claw` say heads <=0.15 m "stay paint only" (so the head gets no ink outline at all), yet the ink section says "duplicate of the painted mesh."

**Fix:** choose one rule and put it in the template: restore the class table (`item`/board 0.004, base piece 0.008, vehicle 0.014, building 0.030); require every hulled part to have min thickness >= 2 x ink + 4 mm painted core; write an explicit hull manifest (name, size, hulled yes/no, reason) in each spec. Make thin >0.20 m parts thicker or redesign them as painted detail on a thicker carrier. Do not use "paint only" for a major visible head or blade; outline every silhouette chunk.

**T2. Bounds and part tables contradict "Done when" and collision boxes.**
Exact arithmetic failures:
- `weapon-rifle`: parts span z -0.735..+0.515 = **1.25 m** vs header 0.96 m and done-when ±0.48. Barrel Ø0.022 m is thinner than the 0.024 m shell.
- `weapon-bat`: actual z -0.36..+0.371 = **0.731 m** vs 0.78 / ±0.39.
- `weapon-hammer-claw`: handle ends at z -0.06; head back at z -0.105 -> **0.045 m gap** (floating head, R04 fails >0.020). Handle tail +0.22 vs ±0.165; Head_Body/Head_Face top y 0.055/0.0575 vs y max 0.05; total length 0.375 m vs 0.33.
- `weapon-hatchet`: blade x +0.11, poll x -0.055 (0.165 m vs 0.14 / ±0.07); head top y 0.05 vs 0.04.
- `weapon-crowbar`: fork tip z -0.325 vs ±0.30.
- `weapon-skateboard`: truck axle top y 0.047, truck base bottom y 0.0735 -> **0.0265 m gap** (axle/wheels float below deck, R04 fail).
- `tool-flashlight`: lens z -0.078, tail cap z +0.085 = **0.163 m** vs 0.15 / ±0.075. `Tail_Switch` y 0.028..0.040 sits inside `Tail_Cap` (y top 0.042) at z 0.075 and is hidden.
- `tool-multi-tool`: z -0.055..+0.094 = **0.149 m** vs 0.11 / ±0.055; handle width instruction 0.020 vs table 0.018.
- `tool-wrench-adjustable`: `Adjust_Wheel` top y 0.025 vs done-when y 0.00-0.02 and collision height 0.02.
- `tool-rope-coiled`: loose end `Fray_Tip` z -0.135 vs ±0.11 and collision 0.22.
- `tool-duct-tape`: Core bottom y -0.002 vs 0.00; peel tab z -0.091 vs -0.085.
- `tool-kitchen-knife`: rivets y max 0.023 vs 0.02; header blade 0.003 vs table 0.004.
- `base-beacon`: crossarm x -0.70, `Cloth_Signal` x -0.72 vs done-when ±0.50 (footprint 1.00 x 1.00). Pole at z 0.12, base radius 0.16 is inside z ±0.28, but cloth is outside.
- `base-board-rack`: `Foot_L/R` x ±0.52 vs ±0.50.
- `base-barricade`: `Foot_L/R` x ±1.02 vs ±1.00; right strap front z -0.06 is coplanar with `Leaf_TinPatch` front z -0.06 -> z-fight.
- `base-garden-plot`: `Marigold_*` center y 0.30, height 0.14 -> y 0.23..0.37, half buried below soil top y 0.30; trowel floats 15-20 mm above soil.
- `base-water-collector`: `Rope_Tie` at y 0.88, z -0.10, x ±0.21 is fully inside the barrel (top 0.90, radius 0.31) -> invisible.
- `prop-floodlight`: `Cable` size 0.02 x 0.02 x 1.90 at y 1.40 is a **horizontal 1.9 m bar along Z**, not a vertical drop to ground; `Visor` top y 4.017 vs 4.00.
- `prop-sandbag-stack`: `Bag_2_2` reaches x +0.62 and ties ±0.62 vs ±0.60.
- `prop-steel-drum`: `Rim_Top` Ø0.60 and `Hoop_Mid` Ø0.59 -> ±0.30/±0.295 vs done-when ±0.29 and collision 0.58.
- `prop-tarped-crate`: `Rope_Cross_A` y 0.74..0.77 is inside `Tarp_Top` y 0.69..0.79 -> hidden; `Rope_Cross_B` is mostly buried.
- `prop-board-stack`: `Sheet_A/B` z +0.525/+0.542 vs ±0.30; `Loose_Board` z 0.328..0.592 floats 0.02 m and is disconnected from the stack (R04 fail).
- `prop-planter-box`: `Shrub_1` top 0.64, `Shrub_2` top 0.68 vs 0.62 and collision 0.62.
- `rider-a-slate`: parts table arms hang at sides (x ±0.27; y 1.38/1.08/0.86) -> arm span ~0.65 m, not the required 1.75 m T-pose; `Cap_Crown` top 1.83 vs done-when cap <=1.81; bounds z +0.375 vs stated +0.45.
- `hollow-swarm`: `ForeArm` bottom 0.93 vs `Hand` top 0.905 -> **0.025 m gap** (R04 fail); `Shirt_Torso` bottom 1.11 vs `Trousers_Waist` top 1.05 -> **0.06 m gap** (floating torso above legs unless an unlisted tatter bridges it).
- `raider-night`, `raider-night-b`, `raider-night-c`: `Hood_Crown` top 1.90 vs done-when 1.86 in all three.

**Fix:** add a `tools/check_model_spec.py` (or pytest wrapper) that parses each parts table and computes bbox, min gap to connected part, min part thickness vs 2 x ink, bounds vs header/done-when/collision, and flags every mismatch before Blender. Fix the math in the specs, not the checklist.

**T3. Paint-triangle budgets and primitive construction are far below the bar.**
Specs quote "ceilings 6,000 / 20,000" for `item` and `prop` classes, but `audit_model.py` caps are 3,000 / 8,000. More important, the requested paint budgets are placeholder-level:
- Vehicles: `sedan` 700 paint (car target 4,000-9,000), `pickup` 620, `bicycle` 900 (bike target 3,000-6,000). All body panels are boxes; tyres 24 tris; bicycle spokes are 4 boxes.
- Props: 96-224 paint tris (`prop-sandbag-stack` 96, `prop-steel-drum` 124, `prop-board-stack` 108, `prop-wood-crate` 132, `prop-tarped-crate` 144, `prop-planter-box` 176, `prop-floodlight` 224) against a prop target of 1,500-6,000.
- Base pieces: 132-348 paint tris, mostly below the 300 minimum (`base-board-rack` 132, `base-bedroll` 144, `base-stash` 180, `base-beacon` 184, `base-fence` 192, `base-barricade` 216, `base-gate` 252, `base-water-collector` 252, `base-campfire` 256, `base-workbench` 288); all boxes/cylinders/cones.
- Tools/weapons: 64-188 paint tris, below the 300 item minimum, and <= 200 in most cases.
- `prop-wood-crate` promises "open slat sides" but the parts table has a solid `Body_Core` box with painted slats. `prop-sandbag-stack` promises "soft chamfer" on 12-tri boxes. `prop-steel-drum` has 24-tri cylinders and 16-tri lid. `base-workbench`, `base-campfire`, `base-garden-plot` are box/cone assemblies.
- This fails `REVIEW_STANDARD.md` rule 35 (placeholder density) and rule 3 (raw primitives). A spec that caps tris at 80-200 cannot produce a hand-painted hero prop.

**Fix:** set per-model paint floors tied to the class target (e.g. base pieces 600-1,200, props 900-2,000, tools/weapons 350-700, bike 2,500-4,000, car 3,000-5,000) while staying under the audit caps. Replace fake primitives: split crate slats with real gaps, bevel boxes, 24-48 tri wheels, 8-sided minimum for hand-held cylinders, real wheel arches, bent fork/rear triangle on the bicycle. Re-check ink cost so total stays under cap.

**T4. Material and draw contracts conflict with the specs.**
- `sedan` and `pickup` require 4 materials (`paint`, `glass`, `taillight`, `ink`) and 8 draws. `audit_model.py` R09 allows max 2 materials; `STYLE_BLENDER.md` allows max 2 (3 only with a real extra surface) and 3 draws. The README documents an 8-draw exception for `police-cruiser`, not for these two. The game needs `glass` and `taillight` in material names, so 4 materials is real; the audit needs an explicit waiver path and README entry before build, not a surprise verify failure.
- `bicycle` asks 6 draws with 2 materials (separate wheel/crank nodes for game animation). Same exception needed in STYLE/README.
- `rider-a-slate` asks 7 draws (6 paint + ink) vs existing 5 draws; `hollow-swarm` asks 6 draws (5 paint + ink) vs existing 4; `raider-night-b/c` ask 7 by node count, not the stated 8 (`raider-night-b/c` say "6 paint + ink = 7", but the sentence says 8). STYLE allows 3 draws. Fix: pack all character paint into one atlas material and keep only the existing removable gear nodes (Body + 3 gear + ink = 5, or fewer for Hollow).

**Fix:** update `AUDIT.md`/`audit_model.py` to support explicit per-model waivers for game-named materials and animated nodes; list the waiver in the spec and README; do not let a spec silently exceed R09. Use one atlas material for all paint unless the game requires a named material.

**T5. Clipping, hidden parts and fake construction.** Covered in T2 but specifically:
- `sedan` LowerBody width ±0.90, wheels at x ±0.80 width 0.20 -> wheel outer face is flush at ±0.90 and wheel top y 0.66 is inside LowerBody y 0.35..0.77; no wheel arches. `pickup` LowerBody ±0.96, wheels x ±0.83 width 0.26 -> outer face flush at ±0.96, wheel top 0.80 inside LowerBody y 0.40..0.84. They will clip/z-fight and look sunk.
- `weapon-hammer-claw` floating head, `prop-board-stack` floating loose board, `base-garden-plot` buried marigolds and floating trowel, `base-water-collector` hidden rope, `prop-tarped-crate` hidden ropes, `tool-flashlight` hidden switch, `base-barricade` coplanar strap/tin, `weapon-skateboard` floating axle.
- **Fix:** enforce contact/overlap in the checker (gap > 0.020 fails), require visible placement check for every part (a part fully inside another is flagged), and give vehicles real wheel-well geometry (narrow lower body to ±0.70 and add fenders/flares to ±0.90/±0.96, or cut arches).

**T6. Ink outline coverage is unspecified for short items.** With the forced-hull rule, parts <=0.20 m old stay paint only; specs disagree (`tool-flashlight` hulls all, `weapon-hatchet` leaves the head paint-only). At 390 px a hatchet with an outlined handle and unlined head will read as broken art. **Fix:** include the head/blade/lens silhouette in the hull; only sub-2T details (rivets, text decals, wires) skip the hull.

### Per-spec verdict

| # | Spec | Verdict | Main reason(s) |
|---:|---|---|---|
| 1 | `base-fence` | FAIL | Wires are 3 solid 0.02 m bars (all ink); 192 paint tris; box-built. |
| 2 | `base-gate` | RISK | 252 paint; 0.03 m planks/tin leave only 6 mm paint core; box-built. |
| 3 | `base-workbench` | FAIL | `Saw_Blade` 0.02 m thick hulled -> all ink; 288 paint. |
| 4 | `base-campfire` | RISK | 256 paint; box/cone build; pot 20 tris; flame is a cone. |
| 5 | `base-bedroll` | RISK | 144 paint; 12 boxes; no straps/buckle form. |
| 6 | `base-stash` | RISK | 180 paint; all boxes; plain lock/tarp read. |
| 7 | `base-garden-plot` | FAIL | Marigolds half buried below soil; trowel floats 15-20 mm; 348 paint but box/cone. |
| 8 | `base-water-collector` | FAIL | `Rope_Tie` fully hidden inside barrel; 252 paint; 24-tri barrel. |
| 9 | `base-beacon` | FAIL | Crossarm x -0.70 and cloth x -0.72 outside ±0.50; `Cloth_Signal` 0.02 m hulled -> all ink. |
| 10 | `base-board-rack` | FAIL | Feet x ±0.52 outside ±0.50; 132 paint. |
| 11 | `base-barricade` | FAIL | Feet x ±1.02 outside ±1.00; strap coplanar with tin at z -0.06; 216 paint. |
| 12 | `bicycle` | FAIL | 900 paint vs 3,000-6,000 target; box spokes, 24-tri tyres; 6 draws needs exception. |
| 13 | `sedan` | FAIL | 700 paint vs 4,000-9,000; wheels flush/embedded in LowerBody, no arches; 4 materials/8 draws vs R09 max 2. |
| 14 | `pickup` | FAIL | 620 paint; wheels flush/embedded in LowerBody, no arches; 4 materials/8 draws vs R09 max 2. |
| 15 | `weapon-skateboard` | FAIL | Deck 0.014 m hulled -> all ink; `Grip_Patch` 0.22 m / 0.004 m forced-hull contradiction; axle floats 0.0265 m. |
| 16 | `weapon-crowbar` | FAIL | Fork z -0.325 vs ±0.30; shaft Ø0.028 -> 4 mm core; 76 paint. |
| 17 | `weapon-hammer-claw` | FAIL | Head floats 0.045 m (R04); tail +0.22 vs ±0.165; y max 0.0575 vs 0.05; head unlined per hand rule. |
| 18 | `weapon-hatchet` | FAIL | Blade x +0.11 vs ±0.07; head y max 0.05 vs 0.04; head <=0.14 m paint-only -> no ink outline. |
| 19 | `weapon-kitchen-knife` | FAIL | Blade 0.004/0.006 and handle 0.022/0.024 have no core at 0.012 ink; rivets y max 0.023 vs 0.02. |
| 20 | `tool-wrench-adjustable` | FAIL | Handle 0.014/0.016 and head 0.016/0.018 have no core at 0.012 ink; wheel top y 0.025 vs 0.02. |
| 21 | `tool-flashlight` | FAIL | Lens/tail cap span 0.163 vs 0.15 / ±0.075; `Tail_Switch` buried inside tail cap; hull-all vs paint-only conflict. |
| 22 | `tool-multi-tool` | FAIL | z span 0.149 vs 0.11 / ±0.055; handle width 0.020 vs table 0.018. |
| 23 | `tool-duct-tape` | RISK | Core bottom y -0.002; peel tab z -0.091 vs -0.085; 64 paint tris. |
| 24 | `tool-rope-coiled` | FAIL | Rope Ø0.024 = 2 x 0.012 -> zero core; `Fray_Tip` z -0.135 vs ±0.11; 124 paint. |
| 25 | `weapon-bat` | FAIL | Length 0.731 vs 0.78 / ±0.39; handle Ø0.028 -> 4 mm core; 84 paint. |
| 26 | `weapon-rifle` | FAIL | Parts span 1.25 m vs 0.96 / ±0.48; barrel Ø0.022 thinner than 0.024 shell; 188 paint. |
| 27 | `hollow-swarm` | FAIL | Forearm-hand gap 0.025 m and torso-waist gap 0.06 m (R04); 6 draws vs existing 4. |
| 28 | `rider-a-slate` | FAIL | Parts table arms hang at sides (span ~0.65 m, not T-pose 1.75 m); cap top 1.83 vs <=1.81; z +0.375 vs +0.45; 7 draws vs existing 5. |
| 29 | `raider-night` | FAIL | Hood top 1.90 vs 1.86; 7 draws vs existing 5; bat inherits 0.731 m length error. |
| 30 | `raider-night-b` | FAIL | Hood top 1.90 vs 1.86; draws sentence says 8 but node count gives 7; 7 draws vs existing 5. |
| 31 | `raider-night-c` | FAIL | Hood top 1.90 vs 1.86; draw count 7 not 8; rifle inherits 1.25 m length error. |
| 32 | `prop-floodlight` | FAIL | `Cable` is a horizontal 1.9 m bar at y 1.40; visor top 4.017 vs 4.00; 224 paint vs 1,500-6,000 prop target. |
| 33 | `prop-sandbag-stack` | FAIL | `Bag_2_2` x 0.62 and ties ±0.62 vs ±0.60; "soft chamfer" on 12-tri boxes; 96 paint. |
| 34 | `prop-wood-crate` | FAIL | Solid `Body_Core` box contradicts "open slat sides"; 132 paint vs prop target. |
| 35 | `prop-steel-drum` | FAIL | Rim Ø0.60 / hoop Ø0.59 vs ±0.29 and collision 0.58; `Lid` 0.02 m hulled -> all ink; 124 paint. |
| 36 | `prop-tarped-crate` | FAIL | `Rope_Cross_A` hidden inside `Tarp_Top`; `Rope_Cross_B` mostly buried; 144 paint; flat tarp boxes. |
| 37 | `prop-board-stack` | FAIL | Sheets z +0.525/+0.542 vs ±0.30; `Loose_Board` z 0.328..0.592 floats 0.02 m and is disconnected; 108 paint. |
| 38 | `prop-planter-box` | FAIL | Shrub tops 0.64/0.68 vs 0.62; 176 paint; box/cone build. |

### Spec verdict

The spec wave did useful work: ids, refs, traps, node names and sheet-chrome exclusions are mostly clear, and one PR for 38 specs was the right shape. The specs are not build-ready. **Do not start Blender on these 33 FAIL specs.** Fix the template and checker first, then regenerate or patch the parts tables in one spec PR. The highest-risk errors are T1 (ink swallows thin parts), T2 (bounds/floating parts), T3 (placeholder tri budgets) and T4 (material/draw contract).

---

## Part 3: Model workflow speed audit

### What the lane does now (evidence)

- **Spec writer chat:** wrote 38 specs and opened one PR (#34), merged. 24 of the 38 ids/slots are new and not in `web/model_pack.js` yet; only 14 existing ids are wired. Specs land ahead of code wiring.
- **Blender chat:** built the base house live in the open Blender window on `Air12_Lite` through Blender MCP. Seven stages one at a time, then a style pass, then saved/captured. `build_base-house.py` and `base_house_live.py` are per-model scripts outside the repo. Shared tooling (`building_specs.py`, `style_building.py`, `verify_game_glb.py`, `test_building_part_accounting.py`) is outside the repo too. After audit, the live build was **re-run** in the same window only to capture the NW side at the boards and woodpile stages.
- **Evidence load:** one house produced **30 screenshots**: 19 build-stage/window shots and 11 game captures. All 11 game captures were retaken on a new base after rebase (`ae08928`). Night exposure was lifted to 2.2 while the game uses 0.86. Two in-game HUD shots include one where the house is hidden.
- **PR lane:** model base-house PR #33; spec wave PR #34; code lane PR #24/#25 had a `COORDINATION.md` conflict, and QA loops show repeated conflicts on `COORDINATION.md` and `web/game.js`. The queue says "PR per model". If all 38 models open 38 PRs that each edit `COORDINATION.md`, conflict and rebase cost scales with model count.
- **Parallelism:** Blender work is one model per turn in one live window, which is correct for the weak PC and for visual quality. Spec writer, code lane and critic run in separate chats, but the model hand-off waits on code ids and evidence capture waits on the model PR.

### What costs the most time

1. **Per-model bespoke scripting and live-window driving.** Writing `build_<model>.py` + `<model>_live.py` for each base piece, then stepping it in the live window, repeats setup 11 times for base pieces and more for props. The base house already has the reusable pattern (`building_specs.py`, `style_building.py`, `verify_game_glb.py`); it is not generalized to all base pieces/props.
2. **Evidence bloat and retakes.** 19 stage/window shots per model, full rebuild to capture two extra stage angles, and retaking all 11 game captures on rebase. This is slow on a weak PC, creates huge PR diffs, and did not catch the atlas/roof/HUD problems because the shots were not framed to show them.
3. **Spec defects found after Blender starts.** Thin-part swallowing, bounds errors and material/draw mismatches would fail verify/O4 after live build time. A desk checker costs seconds; a live rebuild costs a session.
4. **One PR per model + shared `COORDINATION.md`.** 38 PRs mean 38 rebase/conflict cycles and 38 QA/capture passes. Rebase conflicts on `COORDINATION.md` have already happened.
5. **Sequential code wiring.** 24 new ids/slots wait for the code lane after models land, so models cannot be seen in game until wiring catches up; the base house got its GLB swap hook late (PR #32) and then needed retakes.
6. **Live-window turn latency.** Each "one model per turn" in the live window includes human/agent round trips and viewport updates. Batching tiny props into one turn removes most of that overhead without parallelizing Blender.

### Ranked changes (time saved first; quality kept; Blender stays serial)

1. **One reusable config-driven staged builder + live-window driver for all base pieces and props.** Promote `build_base-house.py`/`base_house_live.py` patterns into one parameterized builder: spec table -> parts -> 4-5 stages -> style -> export. Base pieces build from one config file, not 11 scripts. Capture all planned stage angles in the same live pass, never re-run a build for screenshots. *Saves the most hours per asset and removes copy-paste drift.*
2. **Batch small models in one live session and one PR per family.** Group base pieces (11), tiny props (7), tools/weapons (12), vehicles (3), raiders (4) into family batches. In one Blender session, build 4-8 small items sequentially in separate collections, export each GLB, verify each, and open one family PR. One COORDINATION line per PR. Cuts PR/rebase/QA overhead by roughly 5-8x for the 17 tiny items.
3. **Spec contract checker before Blender.** Add `tools/check_model_spec.py` (pytest wrapper) that parses parts tables and rejects bounds vs done-when, gaps >0.020, min thickness <= 2 x ink, thin parts >0.20 m, class cap/tri floor, material/draw conflicts and hidden/embedded parts. Run it on every spec PR. *Prevents wasted live sessions; payback is immediate on the 33 FAIL specs.*
4. **Cut evidence to a fixed pack.** Ship 5 final captures (front 3/4, back 3/4, side/north, dawn, night at game exposure), one atlas + wireframe contact sheet, one in-game daylight and one in-game night HUD shot with the asset visible. Keep build stages only as an optional single contact strip, not 19 separate PNGs. Retake captures only when the GLB hash changes, not on rebase. Label any lifted-exposure review shot. *Cuts weak-PC capture time and PR size; fixes the missing evidence gaps.*
5. **Run code wiring in parallel with the spec/fix wave, not after models.** One code-lane PR adds all 24 ids/slots, contract node names and model-pack entries while Blender builds the first family. Model PRs then only add GLBs, manifest entries and COORDINATION lines. *Removes the end-of-lane stall and avoids retakes after wiring lands.*
6. **Parallelize non-Blender slices while Blender stays strictly serial.** After a model GLB is pushed to its branch, a capture/QA slice can run browser captures and verify while the Blender session builds the next model. Spec writer works one family ahead. Critic/auditor runs on the PR while Blender continues. Never run two Blender instances, Cycles, or parallel viewport captures on `Air12_Lite`; one live window, viewport/material preview, numeric verify first, captures second. *Saves wall time without overloading the PC.*
7. **Make `COORDINATION.md` append-only per lane or move status to the PR body.** Add one line per PR at the end; no shared top section edits. Or keep per-lane status in the PR description and leave COORDINATION for a single line pointer. *Removes the repeated conflict/rebase cycles seen in PR #24/#25.*
8. **Cache and gate numeric verification.** Run `verify_game_glb.py`, `audit_model.py` and the spec checker on changed models only; store the verify line in the PR body. Skip full re-verify of untouched family members. *Small saving, easy win.*

### What not to change

- Do not parallelize Blender sessions or move to headless/Cycles to "go faster" on the weak PC. The live-window check catches style errors early; keep one window and viewport captures.
- Do not cut the spec details (traps, node names, sheet-chrome exclusions) — they are good. Cut the duplication and add automated checks.
- Do not lower the pass mark or skip the in-game 390 x 844 read.

---

## Needs from the owner

1. **Reference art:** add `house_sheet` and one atmosphere reference to the repo (or link them) so the sheet match can be judged.
2. **Ink rule:** confirm the class table in `STYLE_BLENDER.md` (0.004 items, 0.008 base pieces, 0.014 vehicles, 0.030 buildings) replaces the 0.012 override in the 38 specs, or confirm 0.012 and accept thicker parts everywhere.
3. **Waivers:** approve an explicit audit waiver for game-named materials/animated nodes on `sedan`/`pickup`/`bicycle`/characters (or decide how to keep 2 materials/3 draws).
4. **Back wall:** cream siding like the front, or deliberate weathered wood? Fix the atlas/UV to match.
5. **Workflow:** approve reusable builder, family batching, spec checker and trimmed evidence pack. Confirm whether model workspace tools (`building_specs.py`, `style_building.py`, `verify_game_glb.py`) can move into repo `models/_lib/` for CI and shared use.
6. **Hold confirmed:** items 7+8 (trees, grass, road lamps) stay on hold until the town layout is confirmed done. This review does not touch them.

---

## Re-review: base house repaint (PR #42, base 9048b75)

- **Date:** 2026-12-16
- **Base:** `feat/rogersville-skate-world` at `9048b75` (PR #42 `model/base-house-repaint` merged). Previous review: base `a5c0d70`, **4/10 FAIL**.
- **Branch:** `critic/base-house-repaint-review`. Docs-only: this file only. No `models/`, `web/`, `data/`, `assets/` or tool edits.
- **Verdict:** **FAIL — 6/10** (pass mark 8; the lowest area gates the score). Up +2 from 4/10, not yet at the Telltale target.
- **Skill used:** `create-game-assets` (3D validation, palette/value discipline, gameplay-scale read). The images and GLB were judged directly, not from the builder's report.
- **Evidence:** all 12 `models/screenshots/base-house-repaint-*` images viewed directly: front, back, side, dawn, night 0.86, night front 0.86, north, woodpile, detail, 2 in-game HUD shots, atlas + wireframe. `models/base-house/base-house.glb` parsed directly. No `house_sheet` or atmosphere reference exists in the repo at this base; sheet match is still unverified.

### Gate check (parsed from `models/base-house/base-house.glb`)

| Gate | Measured | Result |
|---|---|---|
| Paint triangles | 2,868 (cap 6,000) | PASS |
| Total triangles | 5,576 (ink 2,708; cap 20,000) | PASS |
| Draws | 2 (mesh nodes 2, 1 primitive each) | PASS (cap 3) |
| GLB size | 490,468 B (478 KB) | PASS (< 1.5 MB) |
| Atlas | 1 embedded 1024 x 1024 PNG; 1 texture | PASS |
| Materials | 2: `mat_base-house`, `ink` | PASS |
| Ink thickness | 0.030 m measured: ink bounds x -3.03..4.23, y 0..3.4725, z -5.53..8.0309 vs paint x -3.0..4.2, y 0..3.4425, z -5.5..8.0 | PASS (0.030 building class) |
| Node names | 108 nodes = root + 105 empties + 2 meshes. All 82 old node names kept; 26 new helper nodes added (sills, headers, caps, nosings, lift shingles, protruding logs). 14/14 contract names present. | PASS (names unchanged; additions only) |
| Format | Plain GLB, no Draco/meshopt; `KHR_materials_specular` only | PASS |
| Size | Paint 7.2 x 13.5 x 3.4425 m; ink height 3.47 m vs 3.2 m spec (+8.5%) | PASS (inside 10%) |

`node tests/js/base_house_glb_swap_test.mjs` PASS. Pytest was not run on this docs-only branch (not installed at this base).

### Scores

| Area | Old | New | Why this score |
|---|---:|---:|---|
| Design and silhouette | 5 | **6** | Posts now read as solid supports with caps and footings; sills, headers, door panels, lantern 1.2x, steps stringers/nosings, protruding logs and broken rack board add secondary shapes. Massing is still a plain gable box; 0.24 m posts look heavy in side view; the roof is still a thin slab. |
| Ink lines | 5 | **6** | Hull is clean, continuous and warm black; painted hatching and interior lines now exist. The 0.030 contour is still uniform on every hulled part; no weight hierarchy between silhouette, window frames and X boards; small details still get busy. |
| Palette and value | 6 | **6** | Cream now matches front, back and north; palette stays muted warm. Day roof is bleached tan that competes with the walls; night roof collapses to black; large brown wall marks make the value field noisy. |
| Hand-painted texture craft | 4 | **6** | Real 9-tile atlas (341 px tiles) with 3 hard value bands, strokes, hatching, rust, cracks and glass highlight. But large brown blobs and repeated dashes read as random stains, not wear logic; shingle tabs are lost at gameplay scale; close-up still looks blocky and smeared in places. |
| Material read | 5 | **6** | Tin, timber, tarp, logs, sepia glass, door panels/kick plate and concrete cracks now read. Roof reads as pale planks/ribbed sheet, not shingles; carport ribs and fascia still read as a dark timber slab; steps remain a plain dark block. |
| In-game readability (390 x 844) | 5 | **6** | Both HUD shots now show the house clearly; daylight front, back and north read; X boards, door and steps read. At Night 0.86 the roof plane is invisible and only ridge/eave trim defines it; the carport merges dark from the side. |
| Technical fit and contract | 8 | **9** | All gate numbers pass: 5,576 tris, 2 draws, 2 materials, 1024 atlas, 478 KB, ink 0.030, all old node names kept. Deductions: sheet match still unverified (no reference in repo) and no orthographic 5-view evidence pack. |
| **Overall** | **4** | **6** | **FAIL.** Lowest area is 6; mean is 6.4. `REVIEW_STANDARD.md` passes only at 8/10 per area. |

### What improved

- **Back wall fixed:** front, back and north all read cream; the old brown back wall is gone.
- **Atlas repaint is real work:** 9 hand-painted tiles replace 16 flat swatches; clapboard rows, wood grain, rust, concrete cracks, glass highlight and tarp marks are painted with hard bands and hatching.
- **P0/P1 construction work landed:** sills and headers on all three windows, recessed glass, door panels and 0.22 m kick plate, larger lantern, posts with caps on footings, steps with stringers and nosings, three protruding logs, tarp flap and broken rack board.
- **Evidence is better:** both in-game HUD shots now show the house; night is shot at the real game exposure 0.86; all shots were retaken only on the final GLB hash; the atlas + wireframe sheet is present.
- **Gate discipline held:** 2 draws, 2 materials, 5,576 tris, 478 KB, exact old node names; the GLB is still cheap for a weak PC.

### The builder's open items

| Open item | Still fail? | Finding and exact fix |
|---|---|---|
| Carport posts 0.24 m (old spec 0.22 m; task asked 0.16-0.18 m) | **No visual fail; spec miss.** | The posts finally read solid, not thin sticks. But 0.24 m is over both the 0.16-0.18 m range and the old 0.22 m spec, and looks heavy beside the beams in the side/HUD shot. **P1:** make `carport_post_1..4` 0.18 m square; resize caps to 0.24 m; keep 0.38 m footings. |
| Roof plane dark at Night 0.86, read only by course lines and bright trim | **Yes, still fails.** | In both night shots the roof plane is near-black; course lines almost vanish and only the pale ridge/eave trim carries the roofline. The builder's own sample (roof 1.3-5.0 sRGB vs wall 43.6-67.4) confirms it. This fails night readability and visible painted surface (rule 48). **P0 fix below.** |
| Carport ribs and fascia use the dark Timber band | **Yes, still fails in side and night views.** | Front/north daylight shows tin between dark ribs, but from the side the carport reads as one dark slab with a dark frame. **P0 fix below.** |

### Ranked P0 / P1 fixes for one Blender pass

**P0 - needed to reach the 8/10 bar**

1. **Roof night visibility + day shingle read** (`Shingle` tile; `roof`, `roof_shingle_rows`, `roof_shingle_lift_1..3`, `roof_shingle_patch`, `roof_ridge_cap`, `roof_eave_fascia`, `roof_rake_trim`). Lift the `Shingle` light/base/dark bands to about sRGB (214,194,170) / (184,166,144) / (150,132,114); map the roof top faces to the light/base rows above the tar strip; make sure those roof faces use the light `Col` step (1.0, 1.0, 1.0). Cut course-line ink width to about one third and use warm dark brown `#43332A`, not near-black. Scale roof UVs about 2x across the slope so the staggered shingle tabs read as shingles, not six long planks/tin ribs. Verify at Night 0.86: roof plane median at least 18-20 sRGB and course lines readable without relying on trim. No emission.
2. **Separate carport roof from timber frame** (`carport_roof_ribs`, `carport_fascia_outer`, `carport_beam_inner`, `carport_beam_outer`, `carport_rafter_e/w`, `carport_ledger`). Map `carport_roof_ribs` top crests to the `MetalTin` light band and rib sides to mid timber; drop the dark Timber band from the ribs. Move `carport_fascia_outer` from dark Timber to mid Timber (`#6A5040` base, `#907060` light); lift beams/rafters one value step and keep only the soffit dark. Result: side view reads a light tin roof over a brown frame, not a dark slab.
3. **Wall wear scale and repetition** (`SidingCream` and `TrimCream` tiles; `house_body`, `house_corner_trim`, `house_water_table`). Shrink the brown blotches about 50% and cut their count about 40%; remove the large rectangular dabs. Add 2-3 px dark nail heads at board ends and thin dry-brush strokes parallel to the clapboards. Put clay/damp only on the bottom 0.35 m of the walls (map bottom wall rows to a dirt row of the tile, or paint clay only in the bottom row). The wall must read as peeling paint and clay splash, not random brown smears.

**P1 - clean-up in the same pass**

4. **Post size** (`carport_post_1..4`, `carport_post_*_cap`): reduce posts from 0.24 to 0.18 m square, caps to 0.24 m square, keep the 0.38 m footings. Re-fit the beam ends; do not change node names.
5. **X boards and trim contrast** (`front_window_1_plank_a/b`): skew one board 4-6 degrees, shorten one end 0.06 m with a jagged split, add two nail heads painted dark; keep the X read at 390 px. Lower the texture ink contrast on `TrimCream` so window/door frames do not read as thick black borders.

**Evidence note:** retake only the final-hash shots after this pass. `house_sheet` and atmosphere art are still missing, so sheet match remains unverified.

### Workflow

**Efficient in shape:** one PR, a 12-shot pack, true 0.86 night exposure and last-hash-only captures are the right lane. The only wasted cost was re-running all 7 build stages and the style pass after the audit for the door kick plate; make the door details visible before the first capture and it is a true one-pass repaint.

### Base-house re-review verdict

**6/10 FAIL.** The repaint fixed the flat swatch atlas, back wall, trims, door detail and evidence pack. The remaining gap is value design at night, on the roof and carport, plus wall wear scale. Fix the three P0 items and re-score; keep the geometry and node contract as they are.

---

## Pre-flight: base pieces batch

- **Date:** 2026-12-16
- **Base:** `feat/rogersville-skate-world` at `89a6f2c` (PR #44 base-fence and PR #45 base-piece drop-in contracts merged; specs unchanged since `2f149d6`).
- **Branch:** `preflight/base-pieces-batch`. Docs-only PR: only this file and one `COORDINATION.md` line differ from base `89a6f2c`. No `models/`, `models/specs/`, `web/`, `data/` or `tools/` edits.
- **Scope:** gate, workbench, garden plot, board rack, campfire, bedroll, stash, water collector, barricade (t1 Makeshift / t2 Mended / t3 Proper), beacon.
- **Status:** **ISSUES** — 4 GO, 6 NO-GO. Every spec passes the checker, ink class and hull manifest; blockers are spec geometry errors the checker cannot see (coplanar faces, buried parts) and stale spec text. Fix the six NO-GO specs before Blender starts.
- **Missing references:** `plans/model-lane-rules.md` and `refs/base_pieces_sheet.webp` are not in the repo or workspace at this base. Checked against `models/STYLE_BLENDER.md`, `models/specs/QUEUE.md`, the 10 specs, `tools/check_model_spec.py`, `data/game/base_pieces.json` and `web/model_pack.js`. Sheet match is **not verified**.
- **Skills:** `create-game-assets` (3D gates, atlas/value discipline, part manifests), `pstack-agent-direction` (plan first, prove by running, PASS/ISSUES/BLOCKED report with evidence).
- **Check run:** `python3 tools/check_model_spec.py` -> **45/45 specs pass** (all 10 batch specs PASS, exit 0). Table sums and AABB checks below were re-checked with a direct parse of each spec. `pytest` is not installed here (`No module named pytest`), so `tests/test_model_specs.py` did not run.

### Gate check (all 10 pass)

| Piece | Verdict | Checker | Ink | Hull manifest | Paint / ink / total tris | Bounds vs game footprint |
|---|---|---|---|---|---|---|
| `base-gate` | **NO-GO** | PASS | 0.008 m base, correct | 25 hull, 0 detail (25 rows) | 840 / 840 / 1,680 | 2.00 × 0.30 × 1.20 m; game 2 × 0.3, h 1.2 |
| `base-workbench` | **NO-GO** | PASS | 0.008 m base, correct | 29 hull, 0 detail (29 rows) | 1,068 / 1,068 / 2,136 | 2.00 × 1.00 × 1.40 m; game 2 × 1, h 0.95 |
| `base-garden-plot` | **NO-GO** | PASS | 0.008 m base, correct | 32 hull, 0 detail (32 rows) | 1,120 / 1,120 / 2,240 | 2.00 × 2.00 × 0.95 m; game 2 × 2, h 0.35 |
| `base-board-rack` | **GO** | PASS | 0.008 m base, correct | 18 hull, 0 detail (18 rows) | 720 / 720 / 1,440 | 1.00 × 1.00 × 1.20 m; game 1 × 1, h 1.2 |
| `base-campfire` | **GO** | PASS | 0.008 m base, correct | 23 hull, 0 detail (23 rows) | 816 / 816 / 1,632 | 1.00 × 0.98 × 0.50 m; game 1 × 1, h 0.5 |
| `base-bedroll` | **NO-GO** | PASS | 0.008 m base, correct | 14 hull, 0 detail (14 rows) | 768 / 768 / 1,536 | 2.00 × 1.00 × 0.45 m; game 2 × 1, h 0.25 |
| `base-stash` | **NO-GO** | PASS | 0.008 m base, correct | 18 hull, 0 detail (18 rows) | 652 / 652 / 1,304 | 1.00 × 1.00 × 0.80 m; game 1 × 1, h 0.8 |
| `base-water-collector` | **NO-GO** | PASS | 0.008 m base, correct | 18 hull, 0 detail (18 rows) | 804 / 804 / 1,608 | 1.00 × 1.00 × 1.10 m; game 1 × 1, h 1.1 |
| `base-barricade` (t1/t2/t3) | **GO** | PASS | 0.008 m base, correct | 20 hull, 0 detail (20 rows) | 732 / 732 / 1,464 per tier | 2.00 × 0.40 × 1.20 m; game 2 × 0.4, h 1.2 |
| `base-beacon` | **GO** | PASS | 0.008 m base, correct | 19 hull, 0 detail (19 rows) | 796 / 796 / 1,592 | 1.00 × 1.00 × 3.00 m; game 1 × 1, h 3 |

- **Ink:** all 10 headers and Ink sections say 0.008 m, matching the `base` class in `STYLE_BLENDER.md` (0.006–0.010 m). Every hulled part is ≥ 0.020 m (2 × 0.008 + 4 mm core); no detail rows.
- **Hull manifests:** all 10 have an explicit `Hull manifest: N hull, 0 detail parts (N rows)` line; names and counts match the part tables (checker-enforced) and all parts are listed. All hull lists are real, not boilerplate.
- **Node contract (new at `89a6f2c`):** `web/base_piece_models.js` rejects any base GLB that lacks its 3 nodes: `<Prefix>_Root`, `<Prefix>_Paint`, `<Prefix>_ink` (e.g. `BaseGate_Root`, `BaseGate_Paint`, `BaseGate_ink`), including all three barricade tier files. All 10 specs use those exact names. A GLB with a missing node is rejected and the old stand-in stays; old pre-spec GLBs for gate/workbench/garden-plot/campfire/bedroll/stash/water-collector fail until overwritten. The check tests names only, not draw count - keep exactly 2 meshes.
- **Tri budgets:** all real table sums, equal to Done-when; paint 652–1,120 (cap 1,500; floor 600), total 1,304–2,240 (cap 3,000), GLB < 400 KB, draws 2, materials 2, one 1024 px atlas. All pass with 380–848 paint tris headroom and 760–1,696 total headroom.
- **Origins/bounds:** all centred in X/Z, min y 0, front -Z; bounds = collision = Done-when; no part outside footprint. Game `h` is lower than mesh height on workbench (0.95 vs 1.40), garden plot (0.35 vs 0.95) and bedroll (0.25 vs 0.45); that only drives the placement ghost box (`web/base.js`), not collision. **Do not squash meshes to game `h`.**

### Per-piece calls and art traps (batch order)

1. **`base-gate` — NO-GO.** Two edits in `base-gate.md` (both re-run through the checker: PASS, bounds unchanged): (a) delete the stale Sheet-traps bullet (`tin 0.054..0.090, brace 0.092..0.132`) and 6 duplicate copies of the correct bullet; keep one bullet with `tin 0.062..0.098, brace 0.110..0.150`; (b) `Padlock_Body` and `Latch_Plate` share both X faces (`x 0.69..0.79`) with different colours over `z -0.095..-0.07`, `y 0.60..0.67` -> coplanar z-fight. Set `Latch_Plate` size X `0.10 -> 0.12` (`x 0.68..0.80`), keep position.
   - **Art traps:** four planks have 0.12 m gaps (rails back them); tin ribs need real geometry on the 0.036 m sheet, rust paint only; 25 parts must join into `BaseGate_Paint` + `BaseGate_ink` (2 draws, 25 part empties like base-fence), not 25 meshes; hinges/padlock are small - keep ink light; closed leaf only; hazard/grain/rust are paint, no text; front -Z.
2. **`base-workbench` — NO-GO.** `Apron_Front/Back` at `z ±0.44` share their outer Z face with the legs at `z ±0.46` over 6 × 12 cm at all four corners, in two colours -> visible z-fight. Set apron `Pos z ±0.44 -> ±0.43`. `Peg_Post_L/R` at `z 0.46`, depth 0.08, share the `z = 0.50` face with `Top`; set post `Size Z 0.08 -> 0.06` (keep `z 0.46` and position). Both fixes re-run through the checker: PASS, bounds unchanged.
   - **Spec text:** line says "pegboard rail top and lantern bail reach 1.40 m"; bail top is 1.33 m, only `Peg_Hook_Rail` reaches 1.40 m. Sheet trap "Tools stay on top" contradicts the pegboard design; fix the wording.
   - **Art traps:** 29 hull parts all hulled (bolts 0.036 m, saw 0.036 m leaves 20 mm core); join into one paint + one ink mesh (2 draws), no per-part materials; lantern is painted amber, no emission; tools stay ≤ 0.20 m with no labels/brands; front -Z, pegboard on +Z; do not squash 1.40 m to game h 0.95.
3. **`base-garden-plot` — NO-GO.** `Frame_Front/Back` (2.0 m) run into the corner posts and share front/back and side faces with them: coplanar 14 × 32 cm and 12 × 32 cm strips on all four corners, two colours -> z-fight. Set `Frame_Front/Back` X size `2.0 -> 1.72` and `Frame_L/R` Z size `1.76 -> 1.72` (positions unchanged; corners keep x/z ±1.00). Runners (1.4 m) run through stakes and each other with coincident top/bottom faces at `y 0.835..0.885`; set `Runner_X_F/B` X size `1.4 -> 1.19` and `Runner_Z_L/R` Z size `1.4 -> 1.19` (butt stakes at ±0.595). Both fixes re-run through the checker: PASS, bounds unchanged.
   - **Art traps:** old GLB is 2.53 × 2.61 m and `fitBaseTemplate` squeezes it; author inside 2 × 2 m, never rely on the squeeze. Game h 0.35 is not the mesh height; do not squash 0.95. Nine rosette plants + two marigolds risk green cone blobs; soil top y 0.30, stakes to 0.95; marigolds/trowel sit on soil; growth colour is paint only; no dirt outside; 32 parts in 2 draws.
4. **`base-board-rack` — GO.** Checker PASS; 18 hull, 0 detail; 720 / 720 / 1,440; bounds 1 × 1 × 1.20. One-line says "two timber posts" / "A-frame" but the table has 4 posts (`FL/FR/BL/BR`): build the table, not a two-post A-frame. Stale wiring note (see shared fixes).
   - **Art traps:** decks stand vertical (`Y 0.98/0.94`, `Z 0.05`) - do not lay them flat; 2 decks + 2 planks only, no fill variants; feet reach x/z ±0.50; top bar 1.0 m; front -Z; hooks dark metal; 18 parts joined into 2 draws; replace the 1.08 m-wide stand-in look.
5. **`base-campfire` — GO.** Checker PASS; 23 hull, 0 detail; 816 / 816 / 1,632; bounds 1 × 0.98 × 0.50.
   - **Art traps:** flame is three stacked 8-sided cones (`y 0.10..0.33`), not one tall cone; no emission, glow sprite, smoke or particles; paint hot amber/bone bands, not plastic orange; logs 8-sided with charred ends; stones beveled, not plain boxes; pot 8-sided tin. Bounds z is ±0.49 (trap text says ±0.50; fix wording). Crossbars overlap 4 × 4 cm at top `y 0.50` (same colour); offset 5 mm or lower `Stand_Bar_Z` to `y 0.475` if z-fight shows (not a blocker). 23 parts in 2 draws; front -Z.
6. **`base-bedroll` — NO-GO.** `Lantern_Base` is fully inside `Foam_Pad` (`y 0.12..0.18` vs pad `0.12..0.22`) -> invisible; `Pack` sinks 0.17 m through mattress/pad and overlaps `Pillow` by 17 × 26 × 13 cm. Exact fix (re-run through the checker: PASS, bounds unchanged, top y still 0.45 from `Pack_Flap`): `Pillow` `0.36 × 0.13 × 0.32` at `-0.68, 0.31, 0`; `Pack` `0.28 × 0.12 × 0.24` at `-0.71, 0.36, 0.29`; `Pack_Flap` `0.30 × 0.04 × 0.26` at `-0.71, 0.43, 0.29`; `Lantern_Base` `0.14 × 0.04 × 0.14` at `-0.78, 0.32, -0.30`; `Lantern_Globe` `0.10 × 0.10 × 0.10` at `-0.78, 0.39, -0.30`. Pack sits on mattress top 0.30, lantern sits on mattress top 0.30, pillow/pack clear by 1 cm.
   - **Art traps:** 14 hull parts, low 2 × 1 × 0.45 cot; do not build a plain box; blanket folds/dirt/stitches paint only; olive blanket, cream pillow, brown pack/flap; lantern globe non-emissive; straps/buckles 0.036 m hulled; game h 0.25 is not mesh height; front -Z, head -X; no tint variants.
7. **`base-stash` — NO-GO.** `Corner_1..4` are flush with `Crate_Lid` outer faces `x ±0.49`, `z ±0.46` over 10 × 8 cm strips at all four corners (`#56606A` vs `#907060`) -> z-fight. Set `Corner_1..4` size `0.1 × 0.12 × 0.1 -> 0.12 × 0.12 × 0.12` (centres unchanged; 1 cm proud of the lid, reaches x ±0.50 inside bounds). `Tarp_Ridge` shares `z ±0.50` with `Tarp_Half` over `y 0.72..0.738` -> z-fight; set `Tarp_Ridge` Z size `1 -> 0.96` (inset 2 cm; `Tarp_Half` keeps ±0.50). Both fixes re-run through the checker: PASS, bounds unchanged.
   - **Art traps:** 18 hull parts; tarp 0.036 m thick (20 mm core) must paint as cloth folds, not planks; half tarp leaves right lid exposed; stencil marks stay blank paint; padlock/hasp on front -Z, padlock reaches z -0.50; corner brackets metal, battens dark brown; no glow; feet under crate; 18 parts in 2 draws.
8. **`base-water-collector` — NO-GO.** `Stand_RR` is fully inside `Filter_Can` (x 0.21..0.31 vs 0.11..0.37; y 0..0.16 vs 0..0.42; z 0.21..0.31 vs 0.11..0.37) -> buried leg. `Filter_Can` and `Filter_Lid` cut into the barrel (can square 0.11..0.37, lid 0.10..0.38, inside barrel radius 0.31). `Tin_Cup` sits 4 cm inside `Cup_Tray` (cup y 0..0.12, tray top 0.04). Exact fix (re-run through the checker: PASS, bounds unchanged): `Tin_Cup` `Pos y 0.06 -> 0.10` (bottom 0.04 on tray); `Filter_Can` `0.20 × 0.40 × 0.20` at `0.39, 0.20, 0.39`; `Filter_Lid` `0.22 × 0.04 × 0.22` at `0.39, 0.42, 0.39`. Clears the barrel (nearest corner radius 0.41 > 0.31), overlaps `Stand_RR` corner by 2 cm², stays inside x/z ±0.50.
   - **Art traps:** 12-sided barrel + two hoops intentionally wrap; funnel must read as open tarp funnel (dark inner mouth, rim Ø 0.78 at 1.10), not a closed cone/umbrella; no transparent water, emission or rope tie; spigot/cup front -Z; filter can is small at rear-right - paint lid/value so it reads; 18 parts in 2 draws.
9. **`base-barricade` (t1/t2/t3) — GO.** Checker PASS; 20 hull, 0 detail; 732 / 732 / 1,464 per tier; 3 files each < 400 KB; bounds 2 × 0.4 × 1.20 match game. Geometry clean; no internal face conflict. Stale wiring note (see shared).
   - **Art traps:** build geometry once; export three GLBs (`base-barricade.glb`, `-t2.glb`, `-t3.glb`) with identical nodes, UVs and faces; only atlas colours differ by tier column (t1 Makeshift / t2 Mended / t3 Proper). Do not model three shapes or rename nodes. All three files must carry `BaseBarricade_Root`, `BaseBarricade_Paint`, `BaseBarricade_ink`. Three 0.52 m boards touch edge-to-edge - paint seams so it does not read as one slab; tin patch `z 0.055..0.085`, brace `0.09..0.14`, straps `0.13..0.17`, bolts `0.105..0.165`; rope lash is a box at centre - paint rope wrap. Manifest variant list is optional for load at `89a6f2c` (direct tier probe) but add it if updating the manifest. No crack/lean meshes; no sheet text; front -Z; 20 parts in 2 draws per file.
10. **`base-beacon` — GO.** Checker PASS; 19 hull, 0 detail; 796 / 796 / 1,592; bounds 1 × 1 × 3.00. Stale wiring note (see shared).
    - **Art traps:** `Cloth_Signal` is 0.024 m thick hulled - 8 mm ink each side leaves an 8 mm core; keep it orange/ochre cloth with painted folds (60-tri banner), not a rigid board, or ink swallows it. Pole 0.10 m, 8-sided, 2.86 m; lashings/bands are boxes around the pole - paint rope/iron so they do not read as blocks; lantern non-emissive; crossarm/cloth stay inside x ±0.50 (old GLB had cloth to -0.72); one 3.00 m model only, no height variants; front -Z; 19 parts in 2 draws.

### Specs that must be fixed before Blender starts

**Blocking geometry fixes (all tested on a temporary copy: checker PASS, bounds unchanged):**

| File | Exact fix |
|---|---|
| `models/specs/base-gate.md` | `Latch_Plate` size X `0.10 -> 0.12`; delete stale Sheet-traps bullet (`tin 0.054..0.090, brace 0.092..0.132`) and duplicate bullets, keep one correct (`tin 0.062..0.098, brace 0.110..0.150`). |
| `models/specs/base-workbench.md` | `Apron_Front/Back` `Pos z ±0.44 -> ±0.43`; `Peg_Post_L/R` `Size Z 0.08 -> 0.06`; fix "lantern bail reach 1.40" text (bail 1.33, rail 1.40) and "Tools stay on top" wording. |
| `models/specs/base-garden-plot.md` | `Frame_Front/Back` X size `2.0 -> 1.72`; `Frame_L/R` Z size `1.76 -> 1.72`; `Runner_X_F/B` X size `1.4 -> 1.19`; `Runner_Z_L/R` Z size `1.4 -> 1.19`. |
| `models/specs/base-bedroll.md` | `Pillow` `0.36 × 0.13 × 0.32` at `-0.68, 0.31, 0`; `Pack` `0.28 × 0.12 × 0.24` at `-0.71, 0.36, 0.29`; `Pack_Flap` `0.30 × 0.04 × 0.26` at `-0.71, 0.43, 0.29`; `Lantern_Base` `0.14 × 0.04 × 0.14` at `-0.78, 0.32, -0.30`; `Lantern_Globe` `0.10 × 0.10 × 0.10` at `-0.78, 0.39, -0.30`. |
| `models/specs/base-stash.md` | `Corner_1..4` size `0.12 × 0.12 × 0.12` (centres unchanged); `Tarp_Ridge` Z size `1 -> 0.96`. |
| `models/specs/base-water-collector.md` | `Tin_Cup` `Pos y 0.06 -> 0.10`; `Filter_Can` `0.20 × 0.40 × 0.20` at `0.39, 0.20, 0.39`; `Filter_Lid` `0.22 × 0.04 × 0.22` at `0.39, 0.42, 0.39`. |

**Shared fixes (apply before the session):**

- **Ink material values - all 10 batch specs.** Every spec says ink `roughness 0.95 ... specular 0.10`; `STYLE_BLENDER.md` ink table says roughness 1.0, metallic 0, specular 0.0, and base-fence was verified at 1.0 / 0. Exact fix: change the `Ink material` line in all 10 specs (`- Ink material ...`) to `base #2A1C14, roughness 1.0, metallic 0, specular 0.0, emission 0, alpha 1` (the painted material line stays roughness 0.95, specular 0.10).
- **Atlas size conflict.** All 10 specs require 1024 px and `tools/check_model_spec.py` hardcodes `ATLAS_PX = 1024`, but `STYLE_BLENDER.md` class table says base pieces **atlas max 512 px**. Settle before atlas painting. Recommended: change the `Small items, loot, base pieces` row in `models/STYLE_BLENDER.md` from `512` to `1024` (matches checker and the rebuilt base-fence). Alternative: change all 10 specs and the checker to 512. Do not start painting until one number is picked.
- **Stale wiring text.** `base-beacon.md`, `base-board-rack.md`, `base-barricade.md` (headers + `Not wired` / `Not in the game yet` trap bullets) and `models/specs/QUEUE.md` rows 9-11 say the ids are not wired. At `89a6f2c` all 11 base types are wired: `MODEL_IDS.base`, `data/game/base_pieces.json`, `web/base_piece_models.js` node contracts (PR #45) and `web/base_house_site.js` tier loader; unlisted GLBs direct-load via `loadDirect` / `loadTierDirect`. Exact fix: say `wired; node contract in web/base_piece_models.js; GLB missing`, change QUEUE rows 9-11 to wired, and update the stale "27 need the code lane" / "24 new ids" counts (tests expect 24 new wired ids).
- **Duplicate `Sheet traps` bullets.** All 10 specs repeat the same bullet up to 8× (gate also has a conflicting stale one). Dedupe to one copy each, as already done in `base-fence.md`. Non-blocking, except the gate stale line above.

### Build order (one live session, one PR)

**GO pieces, in batch order, same live Blender window, one after another:** `base-board-rack` -> `base-campfire` -> `base-barricade` (geometry once; export t1/t2/t3) -> `base-beacon`. If a GO piece is started before an atlas decision, it fails review; apply the shared ink/atlas fixes first.

**NO-GO pieces:** `base-gate`, `base-workbench`, `base-garden-plot`, `base-bedroll`, `base-stash`, `base-water-collector`. Fix their spec tables first, then build in the original order (`gate -> workbench -> garden plot -> board rack -> campfire -> bedroll -> stash -> water collector -> barricade tiers -> beacon`). Do not open a second Blender window. One PR for the whole batch; one `COORDINATION.md` line. Every GLB must carry its 3 contract nodes. Manifest entry is optional for load at `89a6f2c` (direct-load); add it if the PR updates the manifest, with barricade `-t2`/`-t3` variants.

**Not verified:** `plans/model-lane-rules.md` and `refs/base_pieces_sheet.webp` are absent (sheet match unjudged); no Blender run, no new GLBs, no renders, no in-game placement/ghost/manifest check; `pytest` unavailable so `tests/test_model_specs.py` was not run; checker pass does not test coplanar faces, buried parts, tier parity or art quality.

### Pre-flight result: 10/10 GO (base `13b7d6d`)

- Re-checked the 6 NO-GO specs against the fix table: all 6 are now **GO** (`base-gate`, `base-workbench`, `base-garden-plot`, `base-bedroll`, `base-stash`, `base-water-collector`); the 4 earlier GO pieces stay GO. `python3 tools/check_model_spec.py` -> 57/57 pass; table AABB, tri sums, hull manifests and fix values re-parsed (26/26 assertions pass, header = AABB = Done-when, stale gate trap gone).
- Shared fixes verified across all 10 specs: ink roughness 1.0 / specular 0.0, painted 1024 px atlas, `STYLE_BLENDER.md` base row 1024, wired notes in `base-beacon` / `base-board-rack` / `base-barricade` + `QUEUE.md`, and `<Prefix>_Root` / `<Prefix>_Paint` / `<Prefix>_ink` match `web/base_piece_models.js`.

---

## Re-score: base house fix pass

- **Date:** 2026-12-16. **Base:** `feat/rogersville-skate-world` at `4683b57` (PR #49 `model/base-house-fix` merged). Previous: **6/10 FAIL** (PR #42 repaint, base `9048b75`). **Branch:** `rescore/base-house-fix`. Docs-only: this file + one `COORDINATION.md` entry.
- **Verdict:** **FAIL — 7/10** (up +1 from 6/10; pass mark 8, overall = lowest area). All 3 P0 items moved; P0-2 landed only halfway. It is not yet at the Telltale hand-painted bar.
- **Skills:** `create-game-assets` (3D gates, atlas/value discipline, gameplay-scale read), `pstack-agent-direction` (verify the artifact yourself, label claims, rank remaining work).
- **Evidence opened directly:** all 9 `models/screenshots/base-house-fix-*` PNGs, pixel-sampled in Python, compared with the old `base-house-repaint-*` PNGs pulled from git history at the same 390 x 844 size and boxes. `models/base-house/base-house.glb` parsed directly. No `house_sheet` or atmosphere reference exists in the repo at `4683b57`; sheet match and overlay stay **unverified**. Target look judged against `concept_art/REVIEW_STANDARD.md` and `STYLE_GUIDE.md`.

### PR #49 numbers vs the file (independent check)

| Claim | Measured from `models/base-house/base-house.glb` / pixels | Result |
|---|---|---|
| SHA-256 `5c678738…`, 492,236 B (480 KB) | `5c678738cbf17666a08b72c76b2fc29f15d209b6900982994816494ab3f23b73`, 492,236 B | PASS |
| paint 2,888 / ink 2,728 / total 5,616; 2 draws | 2,888 + 2,728 = 5,616 tris; 2 mesh nodes, 1 primitive each; 108 nodes = root + 105 empties + 2 meshes | PASS |
| 2 materials, one 1024 atlas, no Draco/meshopt | `ink` (specular 0, roughness default 1.0) + `mat_base-house` (roughness 0.95, specular 0.2 glTF = 0.10 Blender); 1024 x 1024 PNG; `KHR_materials_specular` only | PASS |
| `Col` steps 2,757 / 1,014 / 1,859 | COLOR_0 counts 2,757 / 1,014 / 1,859 | PASS |
| ink 0.030 m | ink bounds x -3.03..4.23, y 0..3.4725, z -5.53..8.0309 vs paint x -3..4.2, y 0..3.4425, z -5.5..8.0 | PASS |
| posts 0.18 m, caps 0.24 m, footings 0.38 m | mesh verts at y 0.32: 0.18 x 0.18 m; cap 0.24 x 0.24 m at y 1.88..1.95; footing top 0.38 x 0.38 m at y 0.34 | PASS |
| `tests/js/base_house_glb_swap_test.mjs` PASS | ran: PASS (12 colliders, 15 node names) | PASS |
| `verify_game_glb.py`, `audit_model.py`, `pytest tests/test_base_house_gaps.py` | not present in this repo/workspace (`pytest` not installed) | not re-run |

### Pixel evidence (own samples, 390 x 844, no exposure lift)

| View / area | Old (repaint) median sRGB | New (fix) median sRGB | Read |
|---|---:|---:|---|
| Night 0.86 roof plane left | 5.0 (23.8% > 18) | **22.1 (61.9% > 18)** | Was near-black; roof plane, courses and tab joints now read without trim |
| Night 0.86 roof, front-camera strip | 4.0 (16.5% > 18) | **21.2 (58.4% > 18)** | Same; matches the PR's ~20-21 |
| Night 0.86 walls (lit left / right) | 57.5 / 13.3 | 56.8 / **32.8** | Right wall lifted; far edge still ~6 sRGB (side in shade) |
| Side noon carport roof plane (all) | 18.8 (50.4% > 18) | **113.7 (88.8% > 18)** | Light tin crests now dominate; left/fore foreshortened half is still 19.5 |
| Side noon carport fascia/soffit band | 4.5 | **3.1 (13.2% > 18)** | Still a near-black band across the carport edge |
| Front noon roof plane | 125.5 (p10 32.8) | **157.2 (p10 90.0)** | Lighter, bands and lifted row read; roof is now brighter than the wall (124.3) |
| Front noon wall left / lower | 124.2 / 71.7 | 124.3 / **90.5** | Lower wall lifted; wear reads as base clay band + streaks |
| Back noon roof vs wall | - | 161.2 vs 169.6 | Roof and wall almost the same value in the back view |

### Previous P0 / P1 list: status

| Item | Status | Evidence |
|---|---|---|
| **P0-1** Roof night visibility + day shingle read | **Fixed** (residual P1) | Night roof 22.1 sRGB / 62% > 18 vs 5.0 / 24% old; front strip 21.2 vs 4.0; course lines readable at 0.86. Atlas Shingle tile: 20 staggered courses, 12-18 tabs per row, 3 bands, moss, tar strip; lifted row and ridge cap read in noon close-up. Residual: noon roof (157) is brighter than walls (124), and back/side grazing views still read pale long shakes more than shingles. |
| **P0-2** Separate carport roof from timber frame | **Partly fixed** | Roof plane median 113.7 vs 18.8 old, 88.8% > 18; corrugated tin crests/ribs read from right/ingame. But the fascia/soffit band is still near-black (median 3.1 sRGB vs 4.5 old, unchanged), so the side view still shows a thick black carport edge instead of a brown frame. |
| **P0-3** Wall wear scale and repetition | **Fixed** | SidingCream tile: small streaks only, no big rectangular dabs, 2-3 px nail heads at board ends, thin parallel dry-brush strokes, clay/damp confined to the bottom 0.35 m band; TrimCream low-contrast. Renders show a clay base band and light streaks, not random brown smears; lower wall lifted to 90.5. |
| **P1-4** Post size | **Fixed** | Measured in GLB: posts 0.18 x 0.18 m, caps 0.24 x 0.24 m, footings 0.38 x 0.38 m; side view posts read lighter; node names unchanged. |
| **P1-5** X boards and trim contrast | **Fixed** | Noon close-up shows the X board skewed and one end split/shortened with painted nail heads; X still reads at 390 px and in both HUD shots. TrimCream tile is low-contrast, but the uniform 0.030 m hull ink still draws thick frame outlines (see new P0 below). |

### Scores

| Area | Old | New | Why this score |
|---|---:|---:|---|
| Design and silhouette | 6 | **7** | Slimmer 0.18 m posts and caps help; roof is still a thin slab on a plain gable box; no new silhouette-breaking forms. |
| Ink lines | 6 | **7** | Dropped roof/carport ink copies remove the ink shadow that killed the night roof; ink is clean and warm black. But weight is still uniform 0.030 m on all 97 hull parts: measured 3-4 px on the outer silhouette and 3-5 px on window frames, door panels, X boards and steps. No outer-heavy / inner-thin hierarchy (`REVIEW_STANDARD.md` rule 29). |
| Palette and value | 6 | **7** | Night roof and carport plane fixed; wall wear calmer. Day roof is now the lightest large surface (157 front vs wall 124; back 161 vs wall 170) and reads bleached; carport frame band stays black. |
| Hand-painted texture craft | 6 | **7** | Atlas is real hand-painted work: 3-band shingles with staggered tabs/moss/tar, streak-and-nail siding with clay band, rust tin, low-contrast trim. At 390 px the 341 px tiles wash out fine detail (nails/tabs), and the wall repeats one tile per face; close-up still soft. |
| Material read | 6 | **7** | Shingle roof, corrugated tin, rust, sepia glass, door panels, concrete steps, wood grain and X-board nails read. Carport frame/soffit band still reads black at noon side view, so the brown-frame read only half landed. |
| In-game readability (390 x 844) | 6 | **7** | House clear in both HUD shots; X, door, steps read; night roof separates from wall. But there is no in-game night HUD shot (rule 48 asks day + night in game), the noon HUD house is in deep shade (wall 60.8 sRGB, roof 24.8), and the night side wall drops to ~6 sRGB. |
| Technical fit and contract | 8 | **9** | Every PR #49 number above checks out; hash, 5,616 tris, 2 draws, 2 materials, 1024 atlas, 0.030 m ink, 108 nodes, node test PASS. Deductions: sheet match still unverified; no in-game night, close-up or sheet-overlay evidence. |
| **Overall** | **6** | **7** | **FAIL.** Lowest area 7; mean 7.1. Pass needs every area at 8 or higher. |

### Remaining fixes, ranked by impact

1. **P0 - Ink weight hierarchy (rules 29/31).** The 0.030 m hull runs on 97/97 parts, so window mullions, sills, door panels, X boards and steps get the same 3-4 px line as the outer silhouette. Cut interior ink to about half the contour weight (thin hull or skip hull on the small interior details), keeping the full contour on roof, walls, posts and X-board silhouette. This is the single biggest Telltale-bar miss left.
2. **P0 - Carport frame still black in side view.** Keep the fixed tin roof plane; remove the ink hull from `carport_fascia_outer`, `carport_beam_outer` and the soffit edge (or thin it), and lift the lit fascia face one value step so the fascia/soffit band is no longer a median 3 sRGB black band (was 4.5). Target a brown frame band at least ~40-50 sRGB at noon.
3. **P1 - Day roof value separation.** Front roof 157 vs wall 124, back roof 161 vs wall 170. Drop the Shingle light/base bands ~10-15% and/or warm the SidingCream base a step so the roof and wall separate by value in every daylight view, and raise tab-joint contrast so shingles beat "pale boards" at 390 px from the back and side.
4. **P1 - Evidence for PASS (not a model defect).** Add one in-game Night 0.86 HUD shot, one close-up hero render, and the `house_sheet` (or a link) for the sheet overlay. Retake the noon HUD shot with the house lit, not backlit.

### Base-house re-score verdict

**7/10 FAIL.** The fix pass is real work: the night roof now reads (22 sRGB vs 5, 62% vs 24% above 18), the carport roof plane is light tin (114 vs 19 median), wall wear is calmer and reasoned, and posts/X board/trim are fixed. It is still below the 8/10 pass mark: ink weight is uniform and heavy on every part, the carport frame band is still black from the side, and the day roof bleaches into the wall value. **It does not yet meet the Telltale hand-painted bar** - it is a clean, contract-correct stylized asset at 7/10, up from 6/10.

**Not verified:** sheet match / overlay (`house_sheet` and atmosphere art are absent at `4683b57`); in-game night readability (no night HUD shot; only the photo-scene 0.86 shots); close-up render quality (no close-up in the pack); `verify_game_glb.py`, `audit_model.py` and `pytest` (not present/installed in this workspace).

---

## Audit: base pieces batch

- **Date:** 2026-12-16. **Base:** `feat/rogersville-skate-world` at `03c690f` (PR #52 merged; head `31977c6`). **Branch:** `rescore/base-pieces-audit`. Docs-only: this file + one `COORDINATION.md` entry.
- **Verdict:** **FAIL — 6/10** (pass mark 8; overall = lowest area). Nine pieces are clean, readable, contract-correct stylised low-poly props. The batch is **not at the Telltale hand-painted bar**, and `base-water-collector` has a P0 geometry defect.
- **Skills:** `create-game-assets` (3D checks: transforms, bounds, UVs, materials, atlas, QA), `pstack-agent-direction` (verify the artifact yourself; label claims; rank fixes by impact).
- **Evidence opened directly:** all 12 GLBs parsed in Python (`models/base-<id>/<id>.glb` + barricade `-t2`/`-t3`: JSON, accessors, bounds, normals, indices, `COLOR_0`, UVs, embedded PNG atlases); all 85 `models/screenshots/base-*-batch-*.png` (85 distinct files; contact sheets + 2x zoom crops), pixel-sampled in Python; `data/game/base_pieces.json`; all 10 `models/specs/base-*.md`; `models/README.md`; `models/manifest.json`; `web/base_piece_models.js`; `web/model_pack.js`; `web/base.js`. `python3 tools/check_model_spec.py models/specs/base-*.md` → `10/10 specs pass`. No `refs/base_pieces_sheet.webp` exists in this repo → sheet match unverified; target judged against `concept_art/REVIEW_STANDARD.md`, `STYLE_GUIDE.md` and `models/STYLE_BLENDER.md`.

### PR #52 vs the files (independent check)

Night median = own object-pixel mask (non-green, luma 6–200) inside the tight piece crop of the 390 x 844 night-0.86 shot, 0.2126R + 0.7152G + 0.0722B sRGB; approximate.

| Piece | GLB bytes / SHA-256 | Paint + ink tris (total) | Parts hulled | Spec Done-when paint → GLB | Paint W × D × H = spec | Mesh H vs data `h` | Night 0.86 median sRGB (% >18) |
|---|---:|---:|---:|---:|---|---:|---:|
| `base-campfire` | 173,420 / `d7288750e1dd` | 874 + 874 = 1,748 | 23/23 | 816 → 874 (+58) | 1.00 × 0.98 × 0.50 = yes | 0.50 / 0.5 | 27.2 (88.3%) |
| `base-bedroll` | 138,324 / `2a77a41d88b5` | 664 + 664 = 1,328 | 14/14 | 768 → 664 (−104) | 2.00 × 1.00 × 0.45 = yes | 0.45 / 0.25 | 28.0 (79.6%) |
| `base-stash` | 127,208 / `45528e047d02` | 600 + 600 = 1,200 | 18/18 | 652 → 600 (−52) | 1.00 × 1.00 × 0.80 = yes | 0.80 / 0.8 | 19.5 (55.1%) |
| `base-water-collector` | 155,680 / `224807fa2196` | 800 + 800 = 1,600 | 18/18 | 804 → 800 (−4) | 1.00 × 1.00 × 1.10 = yes | 1.10 / 1.1 | 52.0 (76.3%) |
| `base-gate` | 142,868 / `122e40038330` | 728 + 728 = 1,456 | 25/25 | 840 → 728 (−112) | 2.00 × 0.30 × 1.20 = yes | 1.20 / 1.2 | 25.8 (58.3%) |
| `base-workbench` | 191,164 / `ad6d3417e7f7` | 1,000 + 1,000 = 2,000 | 29/29 | 1,068 → 1,000 (−68) | 2.00 × 1.00 × 1.40 = yes | 1.40 / 0.95 | 55.4 (77.1%) |
| `base-garden-plot` | 241,904 / `260d6ba18d2f` | 1,222 + 1,222 = 2,444 | 32/32 | 1,120 → 1,222 (+102) | 2.00 × 2.00 × 0.95 = yes | 0.95 / 0.35 | 60.4 (84.3%) |
| `base-board-rack` | 134,152 / `c18221e50eb9` | 648 + 648 = 1,296 | 18/18 | 720 → 648 (−72) | 1.00 × 1.00 × 1.20 = yes | 1.20 / 1.2 | 59.4 (79.3%) |
| `base-beacon` | 162,072 / `ca6643c4cce2` | 800 + 800 = 1,600 | 19/19 | 796 → 800 (+4) | 1.00 × 1.00 × 3.00 = yes | 3.00 / 3.0 | 74.5 (80.5%) |
| `base-barricade` | 136,780 / `71d5417718be`; t2 137,332 / `b454475a4867`; t3 137,348 / `58cba2d138f2` | 712 + 712 = 1,424 | 20/20 | 732 → 712 (−20) | 2.00 × 0.40 × 1.20 = yes | 1.20 / 1.2 | 45.3 (69.2%) |

- **Technical package (pass):** every PR byte count and SHA-256 prefix matches the files; 2 materials (`ink` + `mat_base-*`), 2 draws, one embedded 1024 x 1024 indexed PNG, 0 animations/cameras/skins, `KHR_materials_specular` only, no Draco/meshopt; root `<Prefix>_Root` at identity/ground centre; all 3 contract nodes per id from `web/base_piece_models.js` present; manifest bytes and barricade t2/t3 variants correct; 85 screenshots, all distinct; 12 files 127–242 KB (< 400 KB); tris inside caps (paint ≤ 1,222 / 1,500, total ≤ 2,444 / 3,000).
- **Geometry and origin (pass):** paint bounds equal the spec header/bounds on all 10 (table); `minY = 0.000`, centre x = z = 0.000, root scale 1 / rotation identity; paint volumes positive, ink volumes negative (inward hull); ink shell extends paint by 0.0074–0.0083 m on all 12 = the 0.008 m base class. Footprint w/d never exceeds `data/game/base_pieces.json` (ink shell adds 0.0074–0.0083 m per side); no wrong-side/front part vs the specs; no buried geometry that shows.
- **Hull manifest (honest):** `hull_parts` names match the specs and the part empties on all 10; hull-part tri sums equal the ink mesh tri count (e.g. campfire 874/874); 0 skips, 0 drops; every ink triangle falls inside an expanded part box and every part has ink geometry (none omitted). All parts are hulled (0 detail), as the specs say.
- **Material and paint (pass with craft notes):** one material/atlas on all sides; paint roughness 0.95, metallic 0, specular 0.2 glTF (0.10 Blender), doubleSided true (same as base-house/base-fence); ink `#2A1C14`, roughness default 1.0, metallic 0, specular 0, doubleSided false. `COLOR_0` has 3 steps on all 12 (sRGB 1.0 / 0.80,0.75,0.68 / 0.56,0.46,0.38; linear 1.0 / 0.60,0.52,0.42 / 0.27,0.18,0.12): front (−Z) faces light/mid (0 dark), back (+Z) mid/dark, top light/mid, sides light/mid/dark. Atlas: 34–59 distinct RGB colours used (not 256), no pure black/white, 0 pixels below luma 16, min luma 36.0–44.3; 3+ luminance bands in every tile and hatch/dry strokes in every tile; no flat-swatch tile.
- **Barricade tier parity (pass):** t1/t2/t3 have identical POSITION, NORMAL, TEXCOORD_0, COLOR_0 and indices (712/712 tris, 20/20 hull, same nodes/translations); only the embedded atlas differs (mean abs diff 18.4 t1–t2, 27.1 t1–t3, 19.2 t2–t3; 45.7% / 59.1% / 44.9% of pixels changed). Material `mat_base-barricade` on all three.
- **Not re-run:** `verify_game_glb.py` (not in repo), `audit_model.py` (in `models/_lib/`, needs Blender 5.2), repo `pytest` (pytest not installed), workspace builder/style files outside the repo.

### P0 — blocks PASS

1. **P0-1 `base-water-collector`: funnel built upside-down; `Funnel_Hoop` floats.** `models/specs/base-water-collector.md:31-32` puts the `Funnel` cone at y 0.86–1.06 (Ø0.74 m base at the bottom, apex at the top) and the Ø0.78 m `Funnel_Hoop` ring at y 1.06–1.10. The GLB matches those rows, so the ring balances on the cone apex and the tarp cone reads as a pointed roof lid. In `base-water-collector-batch-front-390x844.png`, `-side-390x844.png`, `-night-0.86-390x844.png` and `-atlas-wireframe.png` the hoop is a horizontal bar hovering over the cone with background visible under it; the collector does not read as a rain funnel. **Fix:** build the funnel rim-up (wide Ø0.78 m rim at y 1.06–1.10, apex down into the barrel) and seat `Funnel_Hoop` on that rim; update the spec row/trap text and re-export. Also close the 10 mm gap under `Spigot_Handle` (spigot top y 0.34, handle bottom y 0.35).

### P1 — visible or contract fixes

1. **P1-1 Spec triangle counts do not match the GLBs in 10/10 pieces, and README says they do.** Actual paint tris vs spec table / Done-when sum: campfire 874 vs 816, bedroll 664 vs 768, stash 600 vs 652, water collector 800 vs 804, gate 728 vs 840, workbench 1,000 vs 1,068, garden plot 1,222 vs 1,120, board rack 648 vs 720, beacon 800 vs 796, barricade 712 vs 732. Part-level counts differ too (e.g. campfire `Stone_1..8` 40→44, `Ash_Bed` 36→44, `Flame_*` 24→30; gate rails/planks 36→28, `Post_L/R` 64→60; hull part tris equal the new paint counts). The spec table / Done-when lines (`models/specs/base-*.md` Budget lines) and `models/README.md:590` ("part tri sums match the specs exactly") are stale or false. Caps still pass. **Fix:** regenerate the spec tables/Done-when from the builder output (or fix the builder to the spec) and correct the README claim.
2. **P1-2 Three meshes are taller than `data/game/base_pieces.json` and the README items table.** `base-bedroll` 0.45 vs `h` 0.25 (`data/game/base_pieces.json:71`); `base-workbench` 1.40 vs 0.95 (`:120`); `base-garden-plot` 0.95 vs 0.35 (`:159`); `models/README.md:178,182,184` still lists the old heights. Footprints w/d match; the mesh height matches its spec. `web/base.js:1164` sizes the placement ghost from `rec.h`, so the ghost is 0.20–0.60 m shorter than the mesh. **Fix:** update the data `h` (and README) to the real heights, or bring the meshes down to the data height; confirm the ghost/collision read.
3. **P1-3 Hand-painted craft and forms are below the Telltale bar.** Atlases are built from one shared 17-painter tile library, use 34–59 colours, and are 3 flat value bands plus short repeated dashes/ovals/hatch strokes; the same `wood_h`/`wood_v`/`metal` tiles repeat across bedroll, stash, gate, workbench, board rack and beacon. At 390 px the pieces read as clean flat cel-shaded low-poly with a heavy outline, not hand-painted Telltale brushwork; several forms read as raw primitives — bedroll as a low bench/cot, garden plants as spike cones, marigolds as yellow cones, campfire flame as three stacked cones. Evidence: all atlases in `models/screenshots/base-*-batch-atlas-wireframe.png` and the front/back/side/night shots. **Fix:** add material-specific brushwork per asset (wood grain/edge wear, rust runs from seams, cloth folds, canvas tooth, broader value breakup), vary stroke shapes and edge dryness, and reshape the hero forms above.
4. **P1-4 Ink weight is right but uniform — no line-weight hierarchy.** Measured 0.0074–0.0083 m (the 0.008 m base class) on all 12 and the hull manifest is honest, but every one of the 23–32 parts is hulled at the same thickness, including 0.05–0.07 m bolts, hinge pins, buckles, hooks, trowel and pot bail. At 390 px the heavy contour crowds small parts: gate latch/padlock, workbench top bolts/toolbox handle, garden trowel, campfire pot bail. `REVIEW_STANDARD.md` rule 29 asks for a heavier outer contour and thinner interior lines. **Fix:** keep 0.008 m on silhouette parts and move sub-0.07 m fasteners/handles to painted detail (or otherwise thin their lines) and add ink hatching in the texture.
5. **P1-5 Barricade tiers t1/t2/t3 only partly read as three tiers.** t1→t2 reads: rust-red tin patch (`#A6512A` tile, mean 159,78,44) + timber rails become a grey patch (122,125,130) + steel straps/bolts. t2→t3 is weak at 390 px: same grey-blue patch (111,114,120) and same boards; the change is mostly steel rails/caps/straps vs timber. In the backlit noon `front` shots all three panels read nearly identical dark boards. Evidence: `base-barricade-batch-{front,back,t2-front,t2-back,t3-front,t3-back}-390x844.png`, `-ingame-t2-390x844.png`, the three atlases (mean abs diff t2–t3 19.2). **Fix (colours only, geometry must stay identical):** push t2 to mismatched multi-colour scrap panels and t3 to squared clean timber + a large steel sheet/hazard stripe, with stronger value contrast.
6. **P1-6 `base-bedroll` straps float 12 mm over the blanket.** `Blanket_Main` top is y 0.360 (`models/specs/base-bedroll.md:27`); `Strap_A/B` bottom is y 0.372 (`:34-35`); only `Buckle_A/B` (z 0.23–0.33, y 0.36–0.42) touch the blanket, so the 0.9 m straps read as raised bars. Not P0: the buckle bridges at 390 px and it reads as a strap/handle. **Fix:** seat the straps on the blanket (bottom 0.35–0.36) or wrap them over the side.

### P2 — evidence, docs and polish

1. **P2-1 Atlas space and colour label.** UVs use 6/9 tiles on water collector and board rack (UV v max 0.662), 7/9 on campfire and gate, 8/9 on beacon; barricade uses 10/12 tiles plus a fully flat 1024 x 256 bottom band (`#968066`, 262,144 px) = 37.5% of the atlas unused. `models/README.md:573` and the atlas sheets say "256 colours"; the embedded PNGs use 34–59 distinct RGB colours. Repack or enlarge used tiles and fix the wording.
2. **P2-2 Sub-centimetre gaps rely on the 8 mm ink to hide seams.** Water collector `Spigot_Handle` 10 mm above the spigot; gate `Leaf_Tin` 7 mm off the rails, `Leaf_Brace`/straps 12 mm off the tin (`models/specs/base-gate.md` trap text keeps the Z planes apart); garden plants start y 0.31 vs soil top 0.30; beacon `Lantern_Body` top 2.60 vs cap bottom 2.605; workbench tools 2 mm off the pegboard. Close them in geometry so the ink is not the only bridge.
3. **P2-3 Evidence gaps.** Noon `front` shots are backlit: gate front median 19.3 sRGB (23.3% of object pixels < 8) vs back 32.5; barricade 21.8 (10.9% < 8) vs 27.2; workbench 28.6 vs 44.7; board rack 31.3 vs 44.0. The model `Col` mapping is correct (front faces light/mid), so retake noon front/3-4 with sun on the camera side. Add one close-up render per piece and a sheet side-by-side when the sheet exists. In-game shots are `modelPack` template spawns with the HUD, with the player partly in front of campfire, bedroll and barricade; add a real build-mode placement + tier-swap shot. Noon `front` for barricade also shows that its decorated +Z side faces the camera only from the back (spec puts patch/straps at +Z).
4. **P2-4 Verification gaps.** `verify_game_glb.py`, `models/_lib/base_piece_specs.py`, `style_base_piece.py` and the builder are not in the repo; `audit_model.py` was not re-run (needs Blender 5.2); repo `pytest` was not run (pytest not installed); `refs/base_pieces_sheet.webp` is absent; per-part palette cells cannot be checked from GLB extras (mesh extras keep only one `bp_part`/`bp_hex`, e.g. `Ash_Bed`), so palette was judged by atlas and pixels.

### Does it meet the Telltale hand-painted bar?

**No.** The batch is clean, cheap, readable and contract-correct, and it fixes the "flat swatch" failure of the old base house: every tile has 3 hard bands and hatching. But the paint is still mostly flat bands plus repeated procedural strokes, the 17-painter tile set is shared across pieces, forms are simple boxes/cones, and the ink is uniform on every part. At game scale and at night the pieces read as stylised low-poly props with good warm ink outlines, not Telltale brush painting.

| Area | Score /10 | Why |
|---|---:|---|
| Design and silhouette | 6 | Clear silhouettes and full part inventory on 9/10; water collector funnel is built wrong; bedroll bench, plant spikes, cone marigolds/flame read as raw primitives. |
| Ink lines | 6 | Correct 0.008 m warm-black hull, clean, inward, honest manifest; uniform weight on all parts, tiny fasteners crowded, no line hierarchy. |
| Palette and value | 6 | Muted warm palette, 3 `Col` steps, no pure black/white or near-black in atlases; day front shots backlit and dark, some flat dark tiles, t2/t3 too close. |
| Hand-painted texture craft | 6 | 3 value bands + hatching + strokes in every tile, but 34–59 colours, shared painter library, flat bands dominate; not Telltale brushwork. |
| Material read | 6 | Wood, rust/tin, steel, tarp, cloth, stone, soil, leaf, leather and rope read by hue and strokes; flat banding weakens close-up read. |
| In-game readability (390 x 844) | 7 | All pieces visible with the HUD; night 0.86 medians 19.5–74.5 sRGB and campfire/bedroll/stash/gate/beacon all identifiable; gate night dim (21% < 8 sRGB), some player occlusion. |
| Technical fit and contract | 8 | Bytes/SHA, bounds, origin, draws/materials, atlas, ink, hull manifest, tier parity, contract nodes and manifest all pass; spec tri counts and 3 data heights mismatch (P1). |
| Evidence and set consistency | 7 | 85 distinct shots, consistent set look, atlas+wireframe per piece; no sheet overlay/close-up, backlit fronts, template-spawn in-game only. |
| **Overall** | **6** | **FAIL.** Pass mark is 8 per area (`REVIEW_STANDARD.md`); lowest area gates. |

### What I could not verify

- Reference-sheet match and overlay: `refs/base_pieces_sheet.webp` is not in the repo; no side-by-side sheet.
- Played build-mode behaviour: ghost box vs mesh, snapping, rotation/facing in play, collision, tier swap in play, and night HUD during a real build. In-game shots are `modelPack` template spawns in the base house front yard.
- `verify_game_glb.py`, workspace builder/style modules, spec-parsing extras, and `barricade_tier_issues()` (not in the repo); `audit_model.py` (needs Blender 5.2, not available here); repo `pytest` suite (pytest not installed). `tools/check_model_spec.py` and all direct GLB/pixel checks above were run.
- Per-part palette mapping from GLB metadata (only the first part's `bp_col`/`bp_hex` is stored on the mesh nodes); judged visually from atlases and renders.
- Live Pages deploy, phone frame rate and touch, manual mouse/keyboard in Blender.

**6/10 FAIL.** Blockers: `base-water-collector` funnel/hoop P0; spec tri-count and data-height mismatches; uniform ink; weak t2→t3 tier read; hand-painted craft and primitive forms below the Telltale bar.

---

## Re-score: base house fix pass 2

- **Date:** 2026-12-17. **Base:** `feat/rogersville-skate-world` at `4c80ac3` (PR #56 `model/base-house-fix2` merged). Previous: **7/10 FAIL** (PR #49 fix pass, base `4683b57`). **Branch:** `rescore/base-house-fix2`. Docs-only: this file + one `COORDINATION.md` entry. The base pieces rebuild is not reviewed here.
- **Verdict:** **7/10 FAIL** (pass mark 8 per area; lowest area gates). All 4 items from the pass-1 P0/P1 list are closed: P0-1 ink hierarchy fixed, P0-2 carport band fixed, P1-3 ruled sufficient (see below), P1-4 evidence fixed. No P0 item remains in the GLB or the evidence pack. The score does not move because the two areas that were already 7 in pass 1 and were not on that fix list did not change: Design and silhouette (geometry unchanged except the fascia moved 0.13 m flush) and Hand-painted texture craft (tiles re-toned, not repainted). If the owner treats the pass-1 P0/P1 list as the full scope of this pass, this pass meets that scope.
- **Skills:** `create-game-assets` (GLB parse, atlas and ink rules, 390 px readability, evidence QA), `pstack-agent-direction` (check the artifact directly, label claims, rank remaining work).
- **Evidence opened directly:** `models/base-house/base-house.glb` parsed in Python and diffed against the old GLB from `4c80ac3^1`; all 11 `models/screenshots/base-house-fix2-*` PNGs viewed (all distinct SHA-256; the 9 old `base-house-fix-*` files are gone from `models/screenshots/`), pixel-sampled in Python at the 390 x 844 size. `models/README.md:509-543`, `models/specs/base-house.md`, `git diff 4c80ac3^1 4c80ac3` for `COORDINATION.md`, `models/README.md`, `models/manifest.json`. `python3 tools/check_model_spec.py models/specs/base-house.md` -> `PASS base-house / 1/1 specs pass`; `node tests/js/base_house_glb_swap_test.mjs` -> `PASS GLB swap hook: accepted swap keeps 12 colliders and 15 node names; drift rejected`. Target look judged against `concept_art/REVIEW_STANDARD.md` and `STYLE_GUIDE.md`; no `house_sheet` or atmosphere art exists in the repo, so sheet match stays **unverified**.

### PR #56 numbers vs the file (independent check)

| Claim | Measured from `models/base-house/base-house.glb` / pixels | Result |
|---|---|---|
| 492,468 B, SHA-256 `4b74c296…` | 492,468 B, `4b74c2967a88507618eedfa9ef390bbd3504b28e012aab54b771ec44770b8262` | PASS |
| 5,616 tris (2,888 paint + 2,728 ink), 2 draws | 2,888 + 2,728 = 5,616; 108 nodes = root `base-house` + 105 empties + 2 meshes (`BaseHouse_ink`, `BaseHouse_Paint`), 1 primitive each = 2 draws | PASS |
| 3 ink weights (0.030 / 0.016 / 0.010 m) on 15 / 80 / 2 parts | `BaseHouse_ink` extras JSON strings: `ink_groups` heavy 0.030 m / 15, thin 0.016 m / 80, edge 0.010 m / 2; `hull_parts` 97 rows, all names and tri counts match | PASS |
| Weight hierarchy is real in geometry, not only labels | Old-vs-new per-face connected-component extents (1,309 face islands each): 370 unchanged (heavy 0.030), most interior islands shrunk 28 mm in extent (thin 0.016), 12 islands at z 7.84–7.9, x span 6.0 m shrunk 40 mm = `carport_fascia_outer` + `carport_beam_outer` (edge 0.010); ink bounds x max / y max shrink 0.014 m; paint topology and attributes unchanged except fascia moved 0.13 m | PASS |
| `Col` steps 2,845 / 1,030 / 1,755 | COLOR_0 counts 2,845 / 1,030 / 1,755 (pass 1: 2,757 / 1,014 / 1,859) | PASS |
| Hull manifest 97/97, 8 skipped, 0 dropped | Root extras: 105 source parts, 8 `hull_skips` (`board_rack_nail_1..3`, `front_door_handle`, `front_window_1_nail_1..4`), `dropped_parts=[]`; 97 hull rows match the 97 hulled empties | PASS |
| Atlas 1024 px, 2 materials, no Draco/meshopt | 1024 x 1024 mode-P PNG (256 palette, 37,785 B); `ink` (specular 0, metallic 0, roughness 1.0) + `mat_base-house` (roughness 0.95, metallic 0, specular 0.2 glTF = 0.10 Blender, doubleSided); `KHR_materials_specular` only | PASS |
| Carport band 46.4 sRGB (was 3.1) | Own box on the close-up crop `(120,342,300,366)`: median **46.1**, mean 41.2, p10 4.0, p90 78.0, 65.1% > 20; beam line 60.5; tin roof strip 70.6 | PASS |
| Back-noon wall 180.2 vs roof 175.6 | Own boxes (390 x 844): wall median 177.2 (mean 160.7) vs roof 176.2 (mean 156.4) -> wall 1.0 above roof (old: roof 171.6 vs wall 169.7, roof 1.9 above wall). Direction matches; gap is smaller than the README's same-sampler 4.6 | PASS with note |
| Front-noon roof 180.5 vs shaded east wall 111.7 | Own boxes: roof median 166.3 (mean 151.7, p10 95.2, p90 190.5, max 204, 0% > 230); wall median 113.5 (mean 103.5); old roof 165.5 / wall 110.1. No clipping or bleaching | PASS |
| Night 0.86 roof plane 20.1 (50.5% > 20) | README surface mask 20.1 / 18.8 mean / 50.5% (pass 1: 20.1 / 51.4%); own image boxes on the shot: 17.2 wide / 11.8 narrow, 47% / 46% > 20 (old 17.1 / 14.3, 47% / 47%); wall box 5.0 (old 4.0). Roof still reads at 0.86; no regression | PASS |
| `verify_game_glb.py`, `audit_model.py`, `pytest` | not in this repo / needs Blender 5.2 / pytest not installed | not re-run |

### Pixel evidence (own samples, 390 x 844, no exposure lift)

| View / area | Pass 1 median sRGB | Pass 2 median sRGB | Read |
|---|---:|---:|---|
| Side noon carport fascia + beam band | 3.1 | **46.1** (p10 4.0, p90 78.0) | Brown timber band under the tin overhang; no longer near-black or flat |
| Side noon carport roof plane (three boxes) | 101.9 / 107.5 / 98.4 | **114.4 / 138.5 / 114.9** | Light ribbed tin stays; README quotes 59.5 for its own sample, own roof boxes do not regress |
| Front noon roof plane | 165.5 | **166.3** (max 204, 0% > 230) | Sunlit slope, pale but not clipped; unchanged |
| Front noon east wall (shaded box) | 110.1 | **113.5** | Lifted a little; still shaded by the light relation |
| Back noon roof vs wall | 171.6 vs 169.7 (roof +1.9) | **176.2 vs 177.2** (wall +1.0) | Direction flipped: roof now sits under the wall, but by ~1 sRGB only |
| Night 0.86 roof plane | 17.1 wide / 14.3 narrow | **17.2 wide / 11.8 narrow**; 47% > 20 | Holds the night floor; course lines still read |

### Rulings on the two open questions

1. **P1-3 day roof under walls — SUFFICIENT to close as a paint-value defect; no P0/P1 defect remains (residual P2).** The pair to judge is the same-light view: at back-noon the roof now sits under the wall (README same-sampler 175.6 vs 180.2; own boxes 176.2 vs 177.2) and the wall lift is real (east wall box 110.1 -> 113.5; sunlit west wall 172.2 -> 180.2). The front-noon gap (sunlit south roof 166.3 own / 180.5 README vs shaded east wall 113.5 own / 111.7 README) is a lighting relation, not a paint error: any normal painted material has a sunlit roof brighter than a north/east wall in shade. The roof shows no bleaching or clipping (p90 190.5, max 204, 0% above 230), and the night floor holds (20.1 surface mask; own box 17.2 wide vs 17.1 old; no emission). I accept the agent's trade-off: forcing the roof under a shaded wall at noon would need about +40 sRGB on the east wall (light band already at 252/244/229) or a roof drop that breaks the night floor. **Residual P2:** in the one same-light daylight view the roof and wall are effectively tied (~1 sRGB in my boxes; 4.6 in the README), so separation there leans on shingle pattern and hue, not value. A 10–15 sRGB gap would be safer across light presets; close it with a narrower Shingle band or a slightly darker roof base band with a matching night check, not a global drop. Not a blocker.
2. **P0-2 carport band — FIXED.** The side-noon view and the carport close-up now read as a brown timber frame (posts, beam, fascia) under a light tan ribbed tin roof. Own band sample median 46.1 sRGB (was 3.1; README 46.4, target 40–50), beam line 60.5, tin roof strip 70.6, range p10 4.0 to p90 78.0 (has value breakup, not flat), 65% > 20. The `Col` step counts moved (2,757/1,014/1,859 -> 2,845/1,030/1,755) as expected from the fascia/beam faces moving to the light step, and the `ink_groups` edge line is 0.010 m on both parts. **Residual P2:** at 390 px the sunlit band is a thin strip (~8–14 px) under the 0.13 m overhang; the far-left end and the soffit stay dark, so the frame read at game scale still depends on the posts as well as the band.

### Previous P0 / P1 list: status

| Item | Status | Evidence |
|---|---|---|
| **P0-1** Ink weight hierarchy (rules 29/31) | **Fixed** | Three weights in the GLB and in geometry: heavy 0.030 m on 15 silhouette parts (body, foundation, corner trim, water table, roof, shingle rows/patch/lift 1–3, ridge cap, rake trim, eave fascia, carport, roof ribs), thin 0.016 m on 80 interior/small parts (window frames, headers, sills, mullions, glass, door, planks, X boards, steps, posts, caps, footings, inner beams, ledger, rafters, downpipe, vents, chimney, woodpile, board rack, trim), edge 0.010 m on `carport_fascia_outer` + `carport_beam_outer`. Close-ups show the heavy outer contour and thinner frame/plank lines. |
| **P0-2** Carport frame still black in side view | **Fixed** | See ruling 2 above. |
| **P1-3** Day roof value separation | **Closed** (residual P2) | See ruling 1 above. |
| **P1-4** Evidence for PASS | **Fixed** | 11 distinct shots on the new GLB: front/back/side noon, 2 noon close-ups, dawn, night 0.86, night front 0.86, in-game noon HUD (front-lit from the south-west), in-game night 0.86 HUD (progress 0.983, exposure 0.86), atlas + wireframe; the 9 old `base-house-fix-*` files are gone. |

### Remaining defects, ranked by severity

1. **P1 — Design and silhouette still 7 (unchanged by this pass).** Geometry is the same as pass 1 except the fascia moved 0.13 m flush on the beam. The roof is still a thin slab on a plain gable box, the carport roof is a simple ribbed plane, and there are no broken, sagging or asymmetric forms to break the clean box silhouette. This is the main reason the overall score stays 7. **Fix:** a design pass (thicker roof edge with exposed rafter tails or a crooked ridge, one patched/sagging shingle zone, a skewed post or missing board, porch/gable trim), then re-check the 5,616 tri / 2-draw budget and the node contract.
2. **P1 — Hand-painted texture craft still 7 (unchanged by this pass).** Tiles were re-toned, not repainted: the atlas is still 3 flat value bands per tile with sparse dabs and thin strokes; SidingCream repeats one tile per wall face, the roof reads as long pale strips at 390 px, and the new close-ups are clean but soft and low on brush energy. It reads as clean stylised low-poly with ink, not Telltale brushwork. **Fix:** add brush energy and wear to Shingle/SidingCream/TrimCream (edge wear on board ends, shingle tab tonal shifts, drips under sills and beam ends), add a second wall tile or UV offset so faces do not repeat one tile.
3. **P2 — `models/specs/base-house.md` is stale against the shipped GLB.** Line 17 still gives the old baseline (79 source parts, 74 hull + 5 skipped, paint 2,516 / ink 2,416 / total 4,932); lines 53–58, 72 and 80 still say one 0.030 m Solidify on all parts and 23 hull + 5 detail. The shipped GLB and README are 105 source parts, 97 hull + 8 skipped, paint 2,888 + ink 2,728 = 5,616, three ink weights (0.030 / 0.016 / 0.010 m). `tools/check_model_spec.py` still passes because it checks format only. **Fix:** regenerate the spec baseline, ink and hull rows from the builder output.
4. **P2 — Back-noon roof/wall tie.** Roof 176.2 vs wall 177.2 in my boxes (README 175.6 vs 180.2). Separation in the one same-light daylight view leans on shingle pattern and hue; a 10–15 sRGB gap is safer. See ruling 1.
5. **P2 — Carport band at game scale.** Band is ~8–14 px tall on the 390 px side view; far-left end and soffit stay dark. Reads clearly in the close-up; at game scale the posts still carry part of the timber-frame read.
6. **P2/P3 — Evidence provenance.** All 11 shots are promised on GLB hash `4b74c296`, but pixels cannot prove that; the capture logs (`meta-photo.json`, `meta-ingame.json`) are in the workspace outside this repo. No sheet or atmosphere overlay; in-game shots are walk-mode HUD, not a played build-mode placement.

### Scores

| Area | Pass 1 | Pass 2 | Why this score |
|---|---:|---:|---|
| Design and silhouette | 7 | **7** | Same geometry except fascia flush on beam; thin slab roof on a plain gable box; no new silhouette-breaking forms. |
| Ink lines | 7 | **8** | Real hierarchy in the GLB and in geometry: 0.030 m outer contour, 0.016 m interior/small parts, 0.010 m carport band edges; reads in the close-ups; clean warm-black ink; hull manifest honest. |
| Palette and value | 7 | **8** | Night floor holds (roof 20.1 mask; own box 17.2 vs 17.1 old); back-noon roof now under wall; front-noon sunlit roof not clipped (0% > 230); carport band 46 sRGB. Residual: back-noon gap ~1 sRGB in own boxes. |
| Hand-painted texture craft | 7 | **7** | Atlas is real painted work and tiles are re-toned, but still flat 3-band fills, one SidingCream tile per wall face, soft close-up, thin detail at 390 px. |
| Material read | 7 | **8** | Brown timber frame under light ribbed tin now reads in side view and close-up; shingle, tin, rust, sepia glass, door planks, concrete steps, wood grain and X-board nails read. |
| In-game readability (390 x 844) | 7 | **8** | Both HUD shots present and the house reads in each: noon HUD lit from the south-west, night HUD at 0.86 shows roof and walls with the HUD. Residual: no played build-mode shot. |
| Technical fit and contract | 9 | **8** | Artifact passes every check I can run here (bytes, SHA, 5,616 tris, 2 draws, 2 materials, 1024 atlas, 3-weight ink extras + geometry, 97 hull rows, 8 skips, node test, spec checker). Deductions: stale spec doc; sheet match still unverified; verifier/audit not re-run. |
| **Overall** | **7** | **7** | **FAIL.** Lowest area 7; mean 7.7. Pass needs every area at 8 or higher. |

### Does it meet the Telltale hand-painted bar?

**Not yet.** This pass is real, verified work: the ink now has a working weight hierarchy, the carport frame reads as brown timber under light tin, the wall lift closed the same-light roof/wall relation without breaking the night roof, and the evidence pack is complete for a pass. But the two craft areas that were already short of 8 in pass 1 did not change: the form is still a clean gable box with a thin roof slab, and the paint is still flat 3-band tiles with one wall tile per face. The house is a solid, contract-correct stylised asset at **7/10**; it needs a design and brushwork pass to reach 8.

### Base-house fix pass 2 re-score verdict

**7/10 FAIL.** All four pass-1 P0/P1 items are closed (P0-1 ink hierarchy fixed, P0-2 carport band fixed, P1-3 ruled sufficient, P1-4 evidence fixed; no P0 remains). The score stays 7 because Design/silhouette and Hand-painted craft did not move off 7. New P2 findings: stale `models/specs/base-house.md`, marginal back-noon roof/wall tie, thin carport band at 390 px, uncheckable shot provenance.

**Not verified:** sheet match / overlay (`house_sheet` and atmosphere art absent at `4c80ac3`); `verify_game_glb.py`, `audit_model.py` (needs Blender 5.2) and workspace builder/style modules (not in this repo); `pytest tests/test_base_house_gaps.py` (pytest not installed; the spec checker and node swap test were run directly); capture metadata logs; whether the 11 screenshots came from hash `4b74c296`; live Pages deploy, phone touch/frame rate, terrain fit on the lot, collision/anchors in play, manual mouse/keyboard in the Blender window.

## Audit: bank-the-vault ROOF (fix pass 1, head c68cba2)

- **Date:** 2026-12-18. **Model PR:** #146 `model/bank-the-vault`, open, mergeable clean, head `c68cba2b2297cc890707c4a3eda002b63dc6083e` (matches the assigned head). Previous audit: PR #179 (`audit/bank-the-vault-pass1`, head `e3fb1c6`, 4/10 FAIL, full build). **Audit branch:** `audit/bank-the-vault-roof` off `origin/feat/rogersville-skate-world` at `14be1d7`. **Region:** ROOF only — `Roof`, `Chimney_L`, `Chimney_R`. Canopy roof (`Canopy`, `Canopy_Column_1/2`) is a separate part group and is not scored here; doors, walls and ground are not scored here.
- **Skills used:** `create-game-assets` (GLB parse, atlas/UV gates, pixel and luma checks, evidence rules), `pstack-agent-direction` (check the artifact, hard gates first, PASS/ISSUES/BLOCKED, plain decision log, ranked fixes).
- **Verdict:** **4/10 FAIL — file only; ISSUES.** The roof region has clean raised form and gates pass, but the roof paint fails the style bar: `paint_roof` and `paint_chimney` still call `.hatch`, `.wear`, random ellipse blobs and random streak lines, there are zero fastener marks, and the value bands are not clean. Spec node names do not match the spec's node contract. Atlas min luma passes only by 0.21 under the Rec.709 formula and fails under PIL `convert("L")` (38.39).
- **Evidence opened directly:** `models/bank-the-vault/bank-the-vault.glb` parsed in Python: 705,780 B, SHA-256 `6aaa6e6b2d91fe002d3aa40769ba807995034b679748c5da82a89982059b0b3e`, root `bank-the-vault`, 28 nodes, 2 meshes (`Vault_Paint` 3,960 tris, `Vault_ink` 3,960 tris), 2 materials, 1 embedded 1024 PNG identical to `bank-the-vault-paint.png` (SHA-256 `67e11dc2…`, 0 pixel diff; `paint_atlas.py` re-run has 0 pixel diff). Atlas tile crop viewed (Roof 256 px, Chimney_L/R 160 px), per-tile luma and thirds measured, roof/chimney UV mapping and aspect measured from GLB. `models/specs/bank-the-vault.md`, `build/layout.py`, `build/paint_atlas.py`, `build/build.log`, PR #146 body, PR #179 audit section read. `python3 tools/check_model_spec.py models/specs/bank-the-vault.md` -> `PASS bank-the-vault / 1/1 specs pass`.
- **Not opened / not verified:** `bank-the-vault.blend`, `refs/roger-bank-the-vault-ref-sheet.webp`; no render or screenshot exists for this model, so roof read at 390 x 844 and the in-game look are **not verified**. Build scripts other than `paint_atlas.py` not re-run. `verify_game_glb.py` / `audit_model.py` not in this repo.

### Hard gates (measured, not from PR body)

| Gate | Limit | Measured | Result |
|---|---|---|---|
| Paint tris | ≤ 6,000 | 3,960 (`Vault_Paint`) | PASS |
| Total tris | ≤ 20,000 | 3,960 + 3,960 = 7,920 | PASS |
| Draws | ≤ 3 | 2 primitives / 2 meshes / 2 materials | PASS |
| GLB size | < 1.5 MB (1,572,864 B) | 705,780 B | PASS |
| Atlas | one 1024 px | 1024 x 1024 RGB, 25 tiles, embedded = file | PASS |
| Atlas min luma | ≥ 40 | **40.21** (0.2126R+0.7152G+0.0722B; 0 px < 40); **38.39** with PIL `convert("L")` (0.299/0.587/0.114; 6,148 px < 40, all in `Bush_L`/`Bush_R`) | PASS borderline (Rec.709); FAIL under Rec.601 |
| Ink growth | ≤ 45 mm | build log `maxdisp=0.0450` (792 clamped, 74 grounded) | PASS exact limit |
| Spec checker | PASS | `PASS bank-the-vault / 1/1 specs pass` | PASS |

**Gate ruling:** gates pass under the project's documented Rec.709 luma formula, but the margin is 0.21 and the floor clamp in `paint_atlas.py` uses 0.2126 while other tools use PIL `L` (Rec.601). Treat this as a must-fix P1, not a clean pass.

### Five-part ROOF score (2 pts each)

| Part | Score | Verdict | Evidence |
|---|---|---|---|
| Hard gates | 2/2 | PASS | All numeric caps met (luma borderline as above). |
| Spec match | 0/2 | FAIL | Roof rows exact: `Roof` 11 × 0.9 × 8.2 m at (-2, 5.05, 0), 520 tris, bounds x -7.5..3.5, y 4.6..5.5, z -4.1..4.1; `Chimney_L/R` 0.8 × 5.6 × 0.8 m at (-6.6/2.6, 2.8, 2.0), 140 tris each, y 0..5.6; colours match (`#8B939C`/`#56606A`/`#A6512A` roof, `#B4B2A6`/`#8C7A64`/`#43332A` chimneys). **Mismatch:** preserved empties are `Vault_Roof`, `Vault_Chimney_L`, `Vault_Chimney_R` (and all other parts `Vault_<Part>`), while the spec node contract names `Door`, `Back_Door`, `Win_*`, `Canopy*` without the prefix and does not list roof nodes; spec text says sheet ridge 5.2 m while the part table and build put ridge at 5.5 m; PR #146 body still quotes old head numbers (693,432 B, SHA `81336468…`, `maxdisp=0.0750`, 506 clamped, ink roughness 0.95 / specular 0.10 / `Col` on ink) against the actual 705,780 B, `6aaa6e6b…`, `maxdisp=0.0450`, 792 clamped, ink specular 0 / no `COLOR_0`. |
| Style / ink | 0/2 | FAIL | `paint_roof` calls `.hatch` twice (dark top, light bottom), `.wear(light, 4, 1.4)`, 18 random `t.ell` rust blooms plus 10 random rust streak lines; `paint_chimney` calls `.hatch` twice, `.wear(light, 3, 1.3)`, 10 moss `t.ell` blobs and `cracks`. The roof crop shows wavy diagonal hatch strokes and round/streaked rust blobs across the sheet. **No fastener marks anywhere** on `Roof`, `Chimney_L`, `Chimney_R` (no rivets, seam clips or strap bolts). Seams exist: 13 standing-seam lines, ridge cap top/bottom edges and 4 hip diagonals on `Roof`; 9 stone course rows with staggered joints on each chimney. Value bands are not clean 3-band blocks: roof u-thirds 132.5 / 135.1 / 131.7 (flat), chimney u-thirds 147.3 / 144.4 / 147.1 and 149.0 / 145.4 / 148.1 (flat). |
| Paint / atlas | 0/2 | FAIL | Atlas is one 1024 px sheet, all 3 tiles are used by their own parts, embedded PNG = repo PNG, and the roof is not near-black: `Roof` luma min 62 / max 194 / mean 133.1, 0 px < 40; `Chimney_L` min 55 / max 213 / mean 146.3; `Chimney_R` min 55 / max 213 / mean 147.5. Fails craft: dirty hatch/wear/ellipse helpers above, no fasteners, random rust bloom instead of painted chips, flat value structure, and `Roof` UVs stretch 18.6x (0.27–3.20 m per 100 px, median 1.51; `Chimney_L/R` 1.1x) on a 256 px tile spanning 11 m. Painted seam spacing does not line up with the geometry ribs. |
| Raised form / detail | 2/2 | PASS | `Roof` is a real 65-ring hip solid: 520 tris, ridge along x at z 0, 0.7 m ridge cap, 1.6 m hip slopes at both ends, 0.1 m eave overhang, flat eave bottom y 4.6, ridge y 5.5, 15 mm rib relief every 0.172 m on the ridge run. `Chimney_L/R` are real 0.8 × 0.8 × 5.6 m prisms from ground through the roof with 0.025 m course insets every 0.329 m. Deductions (recorded, not scored down): standing seams are paint-only, chimneys have no real cap/crown or flue geometry (cap is a painted band on a flat top). |
| **Total** | **4/10** | **FAIL** | Pass mark is 8/10. |

### Must-fix list (exact, by part name)

1. **`Roof` (`build/paint_atlas.py::paint_roof`) — remove the wavy look.** Delete both `.hatch` calls, `.wear`, all 18 random `t.ell` rust blooms, the 10 random rust streak lines and the random jitter fill. Paint 3 clean hard value bands across the slope from the spec palette `#8B939C` (light `mix` to `#E2E6EA`), `#56606A` base and a dark seam band; keep the 13 crisp standing-seam lines, ridge cap band and hip diagonals. Add fixed small fastener marks: 2 rivet pairs per seam (u fixed at k/13 ± 0.008, v 0.18 and 0.82) and 2 clips at each ridge cap end, 8–10 px squares in the 256 px tile. Replace rust bloom with 3–5 small hard-edged `#A6512A` chips that touch seams, no ellipses. Remove random `jit(col, rng, 5)` noise.
2. **`Roof` UVs (`build/layout.py::assign_uv`, RGB `Roof` tile) — fix 18.6x stretch.** Roof UVs measure 0.27–3.20 m per 100 px (p50 1.51); make the roof tile mapping uniform (target ≤ 2x ratio, like the chimneys at 1.1x) and align the 13 painted seams to the 15 mm geometry ribs, or remove the 15 mm rib rings if seams stay painted.
3. **`Chimney_L` and `Chimney_R` (`paint_chimney`) — remove hatch/wear/blobs.** Delete both `.hatch` calls, `.wear`, the 10 moss `t.ell` blobs and `cracks`. Use 3 clean value bands with clear separation (light `#D8D6CC` / base `#B4B2A6` / dark `#8C7A64`); keep the 9 crisp stone course lines and staggered vertical joints; add 2 small iron strap fastener marks or rivet pairs per face at fixed v 0.30 / 0.62; keep the `#43332A` cap band with a crisp 1.5 px edge. Lift the u-thirds so they are not 147 / 144 / 147.
4. **Atlas-wide (`Bush_L`, `Bush_R` tiles in `paint_atlas.py`) — luma floor headroom.** Raise the darkest bush tones so PIL Rec.601 luma min is ≥ 44 (now 38.39; 6,148 px < 40) and keep Rec.709 min ≥ 44 (now 40.21). Change the clamp in `paint_atlas.py::main` to use the same formula as the checker or add a 4-point margin.
5. **Spec / PR text (`models/specs/bank-the-vault.md`, PR #146 body) — fix mismatches.** Write the node contract as preserved empties `Vault_<Part>` including `Vault_Roof`, `Vault_Chimney_L`, `Vault_Chimney_R` (or rename the nodes to the spec names); reconcile the 5.2 m sheet ridge text with the 5.5 m part table; update PR #146 body to 705,780 B, SHA `6aaa6e6b…`, `maxdisp=0.0450`, 792 clamped, ink roughness 1.0 / specular 0 / no `COLOR_0`.
6. **Evidence (`models/screenshots/bank-the-vault-*`) — before any PASS.** Add front and side renders + 390 x 844 noon/night in-game shots so roof read and ink weight can be checked at iPhone 14 Pro size. No render exists now; this roof is **not verified** in view.

### Plain decision log

- 2026-12-18, hard gates first: parsed GLB and decoded atlas before scoring. Why: hard gate miss = automatic FAIL. Evidence: 3,960 + 3,960 tris, 2 draws, 705,780 B, 1024 atlas, maxdisp 0.0450, Rec.709 luma 40.21. Result: gates pass, luma margin only 0.21 (Rec.601 38.39 fails) -> P1 fix.
- 2026-12-18, region scope: `Roof`, `Chimney_L`, `Chimney_R` scored; `Canopy` roof and columns excluded. Why: separate part group; one region per audit. Result: canopy not scored.
- 2026-12-18, dirty helpers: counted `.hatch`/`.wear`/`t.ell`/cracks in `paint_roof` and `paint_chimney` because they are reachable from `D["Roof"]`/`D["Chimney_L"]`/`D["Chimney_R"]`. Why: dead helpers are minor, reachable ones fail the no-hatch/blobs rule. Result: style 0/2.
- 2026-12-18, node names: actual empties are `Vault_<Part>`; spec node contract uses bare `Door`/`Win_*`/`Canopy*` and does not list roof nodes. Why: spec match must be exact for a passing score. Result: spec 0/2, fix is text or rename.
- 2026-12-18, model PR: #146 is open at head c68cba2 and mergeable clean, so no new model PR was opened. Why: one open PR already covers `model/bank-the-vault` -> docs PR only. Result: PR #146 stays the model PR; this audit is in a docs PR.
- 2026-12-18, score: 2 (gates) + 0 (spec) + 0 (style) + 0 (paint) + 2 (raised form) = **4/10 FAIL**. Why: hard gates alone do not pass the 8/10 bar; roof paint still has the wavy hatch/blob look and no fasteners. Result: ISSUES, fixes above.

## Audit: library-the-archive — doors, walls and ground region re-check (head 6c59926)

- **Date:** 2026-12-18. **Target:** PR #134, branch `model/library-the-archive`, live remote head `6c59926` (checked with `git ls-remote`; runner head matches). **Branch:** `audit/library-the-archive-regions` off `origin/feat/rogersville-skate-world` at `14be1d7`. **Scope:** doors, walls, ground only. Roof is not re-audited (PASS 8 at `2ea3666`). Queue files on the queue branch are not edited.
- **Artifact:** `models/library-the-archive/library-the-archive.glb` 836,996 B, SHA-256 `269d72c79d28a2cc844a6956b6d4734f25dcc53fd43fa75f85d6071f7de2095d` (matches the brief); manifest entry bytes 836,996; atlas `library-the-archive-paint.png` 25,329 B, byte-identical to the PNG embedded in the GLB. The LB4–LB7 code (`2721041`) is what produced the `2ea3666` build: the GLB and atlas PNG have not changed byte since `2ea3666`; the doors/walls/ground build commits `8d4c09f`, `c67187d`, `a6dd216`, `6c59926` only changed `.blend` and `build.log`. The LB5–LB7 code and tiles are present in this head.
- **Skills:** `create-game-assets` (parse the real GLB and atlas, check geometry, UV, luma, ink, evidence rules); pstack-agent-direction way (hard gates first, evidence from the artifact, plain decision log, ranked exact fixes).
- **Evidence opened directly:** live GLB and atlas from `origin/model/library-the-archive`; `build/layout.py`, `build/paint_atlas.py`, `build/build.log`, `models/specs/library-the-archive.md`, `fixpass/library-the-archive/README.txt` and `apply6_doors.py`/`apply7_walls.py`/`apply8_ground.py`; rest of `apply*` not re-read. Own pure-Python GLB/PNG parser: 35 nodes, 2 materials, 2 meshes, 32 paint components matched to all 32 layout rows (max error 0.000001 m), 32 closed paint shells + 32 closed ink shells (0 boundary/non-manifold), per-triangle UV Jacobian anisotropy, per-part AABB overlaps, ink outward growth and inward-fold test, atlas full decode; full atlas viewed and 2× crops of every door, wall and ground tile viewed.
- **Not opened / not verified:** `library-the-archive.blend`; `refs/roger-library-the-archive-ref-sheet.webp`; Blender build not re-run; **no render, screenshot, `docs/qa-log.md` line or verify PR exists for this model** — style, silhouette and 390 px readability are judged from the atlas and geometry only. **Evidence status: BLOCKED for in-engine visual PASS.**

### Hard gates (whole artifact, this head)

| Gate | Cap | Measured | Result |
|---|---|---|---|
| Paint tris | 6,000 | 5,096 | PASS |
| Ink tris / total tris | total 20,000 | 5,096 / **10,192** | PASS |
| Draws / materials | 3 / 2 | 2 / 2 (`Library_Paint`, `Library_ink`) | PASS |
| GLB size | < 1.5 MB (1,536 KB) | 836,996 B (817.4 KB), plain GLB, 0 anim/skins, only `KHR_materials_specular` | PASS |
| Nodes / empties | root + 2 meshes + 32 preserved empties | 35 nodes, all 32 `Library_<Part>` empties present | PASS |
| Bounds / top | x -8..8, y 0..7, z -6..6; ink top clamp 7.030 | paint exact x -8..8, y 0..7, z -6..6; ink x -8.0318..8.0302, y 0..7.030, z -6.030..6.0318 | PASS |
| Atlas min luma / near-black | >= 40, no px < 30 | min **40.20** (Door_Lantern), mean 102.92; 0 px < 30, 0 px < 40, 0 pure black/white; 1024×1024 RGB; all 32 tiles >= 40.2 | PASS (pass-1 near-black 26.2 / 2,148 px < 30 is closed) |
| Ink growth | <= 45 mm | build log `maxdisp=0.0450 clamped=814 grounded=80`; measured bbox growth max **40.3 mm** (Roof y-), doors 35.5 mm (Door_Transom), walls 35.5 mm (Column_L), ground 30.2 mm (Ramp_Slab); 0 beyond 45 mm | PASS at the cap (814 of 2,612 ink verts hit the 45 mm clamp — line weight is not a uniform 30 mm) |
| UV anisotropy | aspect-fit | 5,096 tris: median **1.03**, p95 1.2, max **1.4**, 0 tris > 5x (pass-1 133.5x and 164 tris > 50x are closed) | PASS |
| Part rows / closed shells | 32 rows exact, hull closed | 32/32 rows exact, 32/32 paint shells and 32/32 ink shells closed, 0 non-manifold | PASS |
| Near-black / lettering / transparency | none | no lettering on plaque or panels; no emission/transparent planes; paint roughness 0.95, doubleSided true, `COLOR_0` present; ink #2A1C14 (0.0232, 0.0116, 0.0070), specular 0, cull ON | PASS |

### Decision log (plain)

1. Checked the live remote first: `model/library-the-archive` is `6c59926` (the runner earlier reported `c7f84a5`; the live head is `6c59926`); GLB size/SHA match the brief exactly. PASS on artifact identity.
2. Confirmed from git history and `build.log` that LB4–LB7 code was committed at `2721041` before the `2ea3666` build; GLB and PNG are unchanged since `2ea3666`. So the "GLB unchanged" commits are expected, and the doors/walls/ground fixes are in the artifact.
3. Parsed GLB and atlas from bytes (no numpy/PIL in this workspace; own decoders). Hard gates all pass. UV fixed (max 1.4x). Near-black fixed (min 40.20, 0 px < 30). Ink clamped at 45 mm on 814 verts; outward max 40.3 mm.
4. Viewed full atlas + crops: all door/wall/ground tiles have clean 3 vertical value bands, crisp outlines, small square fasteners, no hatch, blobs, smear or wear marks. No removed helper (`hatch`, `blobs`, `wear`, `ellipses`, `grain`, `cracks`) is called by the LB5–LB7 painters.
5. Found ground geometry defect: LB7 raised the landing to y 0.48..0.68 and moved it to z -5.075..-4.425. Foundation front is z -4.40 and doors/columns bottom is y 0.62. Result: 25 mm gap between landing and foundation, landing rear 0.425 m unsupported with a 0.36 m open slot under it, landing top 60 mm above the door bottoms/column bases, columns and doors sunk 60 mm behind the landing edge.
6. Found ramp-side trap miss: side door front face x 6.98, Ramp_Slab starts x 7.00 (20 mm gap), ramp z -1.7..2.9 covers only 0.8 m of the 1.0 m side door (z 2.1..3.1).
7. Found `paint_ground` bug: the joint grid (7 vertical + 5 horizontal lines) is drawn, then a filled inset rect `(0.075, 0.15, 0.925, 0.917)` overpaints every interior joint. The 16×12 m slab therefore has joints only in the outer border; ~13.6 × 9.2 m is one flat brown field.
8. Checked walls contacts: windows/doors are 0.02 m into Body (intended seat), proud 0.18; bushes clear of Body; AC clear of Body/Foundation; only Foundation×Bush_Front 2 cm graze (0.006 m³). Plaque bottom y 3.75 overlaps Pediment top 3.825 by 0.075 m (0.032 m³) — hidden intersection. Door leaves leave a 5 cm gap at the centre line.
9. Scored each region 5 × 2 pts. Doors 8 PASS (borderline), walls 8 PASS (borderline), ground 5 FAIL. Because ground fails, the building is not yet a region-pass.

---

### Region 1 — Doors (Door_Leaf_L/R, Door_Transom, Door_Lantern, Door_Side, Plaque) — **8/10 PASS (borderline)**

| Part (2 pts) | Score | Finding |
|---|---:|---|
| Hard gates | 2/2 | All artifact gates pass (above). Region ink outward 35.5 mm ≤ 45; seams closed. |
| Spec match | 2/2 | LB5 rows match layout (leaves 0.95×2.5×0.20 at z -4.28, transom 2.0×0.32×0.20, lantern 0.18×0.30×0.20, side 0.20×2.2×1.0, plaque 2.4×0.5×0.18); leaves/transom/lantern/plaque front at z -4.38, 0.18 m proud of Body (-4.20), 0.02 m seated; lantern y 2.15..2.45 on brick wall; doors start y 0.62; blank panels and blank plaque, no lettering. P2: leaves leave a 0.05 m centre gap (x -0.975..-0.025, 0.025..0.975); plaque overlaps Pediment top by 0.075 m; upper 0.04 m of Door_Side stands clear of the 0.02 m ramp gap (see ground). |
| Style / ink | 2/2 | Clean 3 value bands, crisp seam/panel/frame outlines, small square fasteners, brass handle, iron hinges, brass/iron highlights; no hatch, blobs, smear or wear. Closed 0.03 m ink shell, 0 near-black. P2: Door_Transom ink folds inward 11.5 mm; transom is only 0.32 m tall so the painted cream frame loses a third of its face. |
| Paint / atlas | 1/2 | Tiles are clean and readable but flat: 6–17 colours per tile, plain fill panels, no brush edge, no edge wear or dirt run at handle/hinges, tile-wide vertical bands do not follow the door form; the two leaves reuse one painter (mirrored), lantern is 4 flat panes + grid. Reads as clean cel/vector, not hand-painted Telltale craft. |
| Raised form / detail | 1/2 | Real-depth change is only +0.02 m front projection (0.16 → 0.18 m proud) on plain box prisms; panels, hinges and handle are paint only — no recessed/raised panels, no 3D knob/pull, no casing or threshold relief. |

**Verdict: PASS 8/10, borderline — no must-fix for the pass mark.** Fixes if the coder wants a safe margin:
1. Paint: add hand-painted wear and form-aware value (chipped panel edges, dirt at handle/hinges, streak under hinges, 3-band lighting from top-left per panel, 12+ extra tones); give L and R leaves distinct wear.
2. Geometry: add real relief — raised casing/surround, inset or chamfered panels, a separate 3D pull/handle bar and hinge straps; raises detail score without breaking the 6,000 cap (doors use 614 paint tris).
3. Close the 5 cm gap between Door_Leaf_L/R at x=0 (width 0.95 → 0.975 at ±0.5, or centre ±0.475); lift Plaque to y 3.86..4.36 so it sits above Pediment top 3.825 with no 0.075 m intersection (or lower Pediment top to 3.75).
4. Rebuild ink on Door_Transom so the inward fold drops below 5 mm (currently 11.5 mm).

### Region 2 — Walls (Foundation, Body, Column_L/R, Pediment, 8 windows, AC_Unit, Bush_Front/Rear) — **8/10 PASS (borderline)**

| Part (2 pts) | Score | Finding |
|---|---:|---|
| Hard gates | 2/2 | All artifact gates pass. Region ink outward 35.5 mm (Column_L) ≤ 45; shells closed. |
| Spec match | 2/2 | LB6 rows exact: columns 0.32×2.86×0.32 at x ±1.6, y 0.62..3.48; Pediment 3.8×0.35×1.04 at z -4.7; front windows 0.20 deep at z -4.28 (0.18 proud, 0.02 seated), side windows/Door_Side 0.20 deep at x ±6.88; AC 1.2×0.94×0.8 at (-6.6, 0.59, 5.6); Bush_Front 1.6×1.2×1.24 at (-7.2, 0.72, -5.0), Bush_Rear 1.04×1.5×0.8 at (7.4, 0.87, 5.6). Bushes clear of Body (trap met); AC clear of Body/Foundation; windows hulled, no transparent planes; boarded front windows + one boarded side. P2: Foundation×Bush_Front 0.6×0.5×0.02 m graze (0.006 m³). |
| Style / ink | 2/2 | Clean 3 bands, crisp brick/stone courses, boards/X-braces/nails, window muntins and diagonal glints, louver lines + fan grille + rust patch, dentil band + brick shadow on Pediment, fasteners; no hatch/blobs/smear. Ink closed 0.03 m; 0 near-black. P2: Column_L/R ink folds inward 28.2 mm (40 verts), Bush_Front/Rear 18.2 mm (176 verts each) — hidden inside but line weight uneven. |
| Paint / atlas | 1/2 | Flat vector fills, 8–16 colours per tile; brick and stone are uniform courses with no per-brick tone shift, mortar break, damp/dirt band or worn bricks; 4 identical boarded front tiles and 3 identical glass side tiles; Bush tile (5 colours) is 12 sparse diamond polygons on 3 bands — reads as a leaf pattern, not a bush mass. |
| Raised form / detail | 1/2 | Real 0.03 m brick-course / 0.02 m stone-course corrugation and proud windows/columns give true relief, but LB6 "raised" is only 0.02–0.04 m thickening: Pediment is a flat rect prism (23 flat rings), windows/AC/bushes are plain boxes, AC grille and bush leaves are paint only, no sill/header/casing geometry. |

**Verdict: PASS 8/10, borderline — no must-fix for the pass mark.** Fixes if the coder wants a safe margin:
1. Paint: hand-painted material variation (per-brick tone jitter, mortar shadow gaps, damp band/dirt splash at foundation top, worn corners, streaked rust under AC); break the full-tile vertical bands into form-aware light/mid/shadow.
2. Overhaul the Bush tile: overlapping leaf clumps at 3 sizes filling the tile, deep shadow pockets, 3 greens + highlights, no bare background; raise colour count from 5.
3. Add tile variants (or UV offsets) for the 4 boarded front windows and 3 glass side windows so the facade is not one repeated board pattern.
4. Geometry: give Pediment dentil/inset relief, window sills/headers and a 2–3 cm recess/frame, raised AC grille bars/cage, multi-lobe bush volumes; trim, not replace, to keep paint ≤ 6,000 (walls use 3,226 of 5,096 tris).
5. Clear Foundation×Bush_Front 2 cm overlap; rebuild Column_L/R and Bush ink shells so no vertex folds inward more than 5 mm.

### Region 3 — Ground (Ground_Slab, Step_Lower, Step_Upper, Landing, Ramp_Slab, Ramp_Rail, Ramp_Post_1/2) — **5/10 FAIL**

| Part (2 pts) | Score | Finding |
|---|---:|---|
| Hard gates | 2/2 | All artifact gates pass. Region ink outward 30.2 mm (Ramp_Slab) ≤ 45; shells closed; no luma/UV fail. |
| Spec match | 0/2 | Three sheet traps fail. (1) **Landing does not meet Foundation:** Landing z -5.075..-4.425, Foundation front z -4.40 → **0.025 m gap**. (2) **Doors do not start at landing top:** Landing top y **0.68**, door/column bottoms y **0.62** → landing stands 0.06 m above them (columns sunk 0.06 m into landing, 0.006 m³ each; door sill 0.06 m below landing top and landing back edge 0.045 m in front of door face). (3) **Ramp does not touch side door:** Door_Side face x 6.98, Ramp_Slab x 7.00..8.00 → **0.020 m gap**; ramp z -1.7..2.9 covers only 0.8 m of the 1.0 m door (door z 2.1..3.1). Landing geometry: supported on Step_Upper only over z -5.075..-4.85 (0.225 m); the rear **0.425 m hangs over a 0.36 m open void** (landing bottom y 0.48, Ground_Slab top y 0.12), and the 25 mm gap to Foundation opens that void to see through at the threshold. Step stack actual y 0.12..0.30, 0.30..0.48, 0.48..0.68 (LB7 note) vs base spec trap text 0.12/0.28/0.44/0.62 (stale table/trap). Ramp_Slab sits on Ground_Slab top 0.12; Ramp_Rail y 1.41..1.61 on posts y 0.12..1.42 (0.01 m overlap) — rail/ramp support passes. |
| Style / ink | 1/2 | Step/Landing/Ramp_Slab/Ramp_Rail/Post tiles: clean 3 bands, crisp block joints, fasteners, no hatch/blobs/smear. **Ground_Slab tile:** `paint_ground` draws the joint grid (u = k/8, v = k/6) and then overpaints it with the inset fill rect `(0.075, 0.15, 0.925, 0.917)` → zero visible joints in the interior; only border joints survive. So the "crisp slab joints" claim is false for the main slab. |
| Paint / atlas | 1/2 | Ground_Slab (256 px, 13 colours): ~0.85 × 0.77 of the tile is one flat brown-grey rectangle; 12 identical two-rect weed stamps run along the top/bottom border only; no interior joints, stains, patches or tone break; 3 bands stretch across ~5.3 m each on the 16×12 m slab. Ramp_Rail/Post tiles are almost plain green bands. Step/Landing/Ramp_Slab tiles are clean but flat 8–9 colour grids. |
| Raised form / detail | 1/2 | Real stacked treads/landing and a 0.5 m-high ramp with rail on two posts exist, but every part is a plain box prism; no nosing/lip, curb, edge band, rail bracket, handrail profile or slab relief; LB7 "raised" is 0.02–0.04 m thickening only. Ground uses 832 paint tris (headroom to 6,000). |

**Verdict: FAIL 5/10.** Exact must-fix for the coder, in order:
1. **Rebuild Landing as a solid stoop and close the trap contacts** (do this first; it also fixes the doors/walls contact): set Landing to size `(3.8, 0.50, 0.675)` at `(0.0, 0.37, -4.7375)` → x ±1.9, **y 0.12..0.62**, **z -5.075..-4.400**. It now sits on Ground_Slab (y 0.12), butts Foundation front at z -4.40 (0 gap), top y 0.62 is flush with door bottoms and column bases (0 sunk), and the rear has no void. Trim Step_Upper to butt the landing: size `(3.2, 0.18, 0.575)` at `(0.0, 0.39, -5.3625)` → z -5.65..-5.075, top y 0.48; its rear face is hidden inside the landing only if left at 0.8 — trimming removes the 0.130 m³ hidden overlap. Keep Step_Lower `(3.6, 0.18, 1.0)` at `(0, 0.21, -5.5)`; treads are then 0.18 + 0.18 + 0.14 risers. Update the LB7 spec note and the parts table (dims/positions) to match.
2. **Close the ramp to the side door:** set Ramp_Slab size `(1.04, 0.50, 4.8)` at `(7.48, 0.37, 0.70)` → x 6.96..8.00 (0.02 m under the Door_Side face 6.98, top y 0.62 flush with the door bottom), z -1.70..3.10 (covers the full 1.0 m door width). Update Ramp_Rail to length 4.8 at z 0.70 (z -1.7..3.1) so posts at z -1.5 and 2.7 stay inside; check Ramp_Rail/Post face and the 1.41..1.61 height. No new overlap with Body (x ≥ 6.96 > 6.80).
3. **Fix Ground_Slab tile:** in `paint_ground` draw the inset concrete field first, then draw the joint grid across the full tile (or add 2–3 large panels with 1.5–2 cm dark joint lines and lighter joint lips) so every 2–3 m of the 16×12 m slab reads a joint; add per-panel slight tone variation and 2–3 stain/wear patches; move the 12 identical border weed stamps into varied clumps at corners/joints (vary size/rotation/count, 3 greens) instead of a repeating border strip.
4. **Raise real form/detail (optional for 8, useful):** add 1.5–2 cm tread nosings on Step_Lower/Step_Upper/Landing, a 2–3 cm raised edge band or curb on Ground_Slab, rail brackets/plates where Ramp_Rail meets the posts, and a non-rect handrail cap; keep the paint total ≤ 6,000 (832/5,096 used).
5. **Global ink cap caveat:** build log clamps 814 of 2,612 ink verts at 45.0 mm (`grounded=80`). Ink is capped, not uniformly 30 mm; reduce the solidify clamp target toward 0.030–0.035 m and re-check line weight across regions.

### PR #134 region re-check verdict

**FAIL overall — doors 8 PASS, walls 8 PASS, ground 5 FAIL.** Hard gates pass on this head (5,096 paint / 10,192 total / 2 draws / 836,996 B / atlas min luma 40.20, 0 px < 30 / UV max 1.4x / ink max 40.3 mm with clamp at 45 mm / 32 closed parts). Doors and walls pass at exactly 8 (clean 3-band tiles, crisp seams, fasteners, no hatch/blobs/smear, real proud geometry), held back by flat vector paint craft and box-only relief; ground fails on the landing/foundation/door geometry (25 mm gap, 0.425 m unsupported overhang, 0.06 m threshold mismatch), the 20 mm ramp-to-door gap, and the Ground_Slab tile whose interior joints are overpainted. No render or screenshot exists for this GLB, so the visual PASS is **not verified in engine at 390 px** (BLOCKED evidence).
## Audit: pickup — first vehicle template (branch `model/pickup-rebuild`, PR #259, head `27aa143`)

- **Date:** 2026-12-19. **Target:** PR #259, branch `model/pickup-rebuild`, commit `27aa14341dfba9bb9e2291739cd9e905a17ff8a5` (based on `dccb1232`, one docs commit behind base `5c7c4ec`). **Audit branch:** `audit/pickup-template` off `origin/feat/rogersville-skate-world` at `5c7c4ec`. Docs only; PR #259 is not edited or merged.
- **Skills:** `gamedev-craft-visual-readability` (phone-scale day/night read, value band, silhouette and outline at 390 px), `create-game-assets` (GLB/atlas parse, luma and UV checks, Drive ref-sheet comparison), `pstack-agent-direction` (check the artifact first, hard gates before taste, PASS/ISSUES/BLOCKED, ranked exact fixes).
- **Evidence opened directly:** `models/pickup/pickup.glb` (475,020 B, SHA-256 `b1f7edc2a9d3c4aef35024d7a35321f48f7e1425f174a668aaf02023924a2651`) parsed in Python: 7 nodes, 2 meshes, 2 materials, 1 embedded 1024 PNG byte-identical to `models/pickup/pickup-paint.png` (20,311 B); `models/pickup/build/{paint_atlas,layout,build_pickup}.py`, `build.log`, `audit.log`; `models/specs/pickup.md`, `models/README.md` pickup block, `models/manifest.json` (`bytes` 475,020), `COORDINATION.md` line; `renders/pickup/` all 11 PNGs viewed (`pickup_final_{three_quarter,side,front,back,night_front}.png` 512 px, the 4 phone shots 390 x 844, `pickup_final_in_audit_lineup_{day,night}.png` 390 x 436), `in_game_viewer.html`, `shoot_ingame.py`, `in_game_run.log`; `web/game.js` lines 2005-2120 (GLB car hooks); Drive Refs `roger-vehicles-ref-sheet.webp` section 03 Pickup Truck (front, side, rear, 3/4, bed-interior detail) and `roger-pickup-trucks-ref-sheet.webp` (variants 01-06); `docs/set-audit.md` value band (new repaints 77.2 / 106.6 / 162.3, buildings 86.2-137.4, base 96.9-149.9); `tools/check_model_spec.py models/specs/pickup.md` re-run PASS.
- **Not opened / not verified:** `pickup.blend`; the Blender build was not re-run (`audit.log` 11/11 PASS is the worker's log; I recomputed bounds, tris, materials, node names, colour steps, bbox growth, atlas stats and UV coverage from the GLB and they agree); **the real game was not run** — the phone shots come from `renders/pickup/in_game_viewer.html` (in-game Noon/Night light on a flat ground plane, no rider, no streets, no world post), not from `web/game.js`; no sheet shows `pickup` beside the 62 new buildings/props/raiders (the lineup PNG is the 12-vehicle row only); jesce's PC worktree and the uncommitted local `web/game.js` edits were not available.

### Hard gates (measured from the GLB, not the PR text)

| Gate | Limit | Measured | Result |
|---|---|---|---|
| Paint tris | <= 6,000 | 4,056 (`Pickup_Paint`, 5,648 verts) | PASS |
| Total tris | <= 20,000 | 4,056 + 3,984 (`Pickup_ink`, 5,446 verts) = 8,040 (hard cap 12,000, target 9,000) | PASS |
| Draws / materials | <= 3 draws / 2 materials | 2 primitives, 2 meshes, 2 materials (`ink`, `mat_pickup`) | PASS |
| GLB size | < 1.5 MB (1,572,864 B) | 475,020 B; plain GLB, `extensionsUsed` = `KHR_materials_specular` only, 0 external URIs | PASS |
| Atlas | one 1024 px atlas, embedded = repo PNG | 1024 x 1024 RGB, 20,311 B, 84 tiles, used 1018 x 878 px, byte-identical | PASS |
| Atlas min luma | >= 40 Rec.709 and >= 44 saved PNG PIL | PIL `convert("L")` min **48.0** (mean 107.27, max 223); Rec.709 min **48.00** (mean 106.87); 0 px < 44 | PASS |
| Ink growth | <= 45 mm | bbox growth x 14.4 / 14.4, y 0.0 (grounded) / 14.0, z 14.8 / 13.9 mm; `build.log` `maxdisp=0.0350 clamped=16 grounded=24 dropped_inner=2384` | PASS |
| Ink material | `#2A1C14`, rough 1.0, metallic 0, spec 0, single-sided, no `COLOR_0` | baseColorFactor linear (0.023153, 0.011612, 0.006995) = sRGB `#2A1C14`; roughness key absent = 1.0; specular 0; no `doubleSided`; attrs POSITION/NORMAL/TEXCOORD_0 only | PASS |
| Paint material | rough 0.95, metallic 0, spec 0.20 GLB, single-sided, 3-step `Col` | 0.95 / 0 / 0.20; `COLOR_0` 3 unique steps = linear (1,1,1) / (0.604,0.521,0.418) / (0.275,0.178,0.120) = sRGB (1.0,1.0,1.0) / (0.80,0.75,0.68) / (0.56,0.46,0.38); UVs 0/4,056 triangles outside tiles, 0 background sampled | PASS |
| Nodes | 7: root, paint, ink, 4 wheel empties | `Pickup_Root` -> `Pickup_ink`, `Pickup_Paint`, `wheel_FL/FR/RL/RR` at (-0.83, 0.40, -1.78), (0.83, 0.40, -1.78), (-0.83, 0.40, 1.82), (0.83, 0.40, 1.82); front -Z; paint bbox (-1.01, 0, -2.95)..(1.01, 1.90, 2.95) | PASS |
| Spec checker / audit_model | PASS | `PASS pickup / 1/1 specs pass` (re-run); `audit.log` PASS 11/11 (R01-R11) | PASS |
| Near-black / lettering / hatch-blobs-cracks-smear / `_filler` | none | 0 px < 44; no lettering; `paint_atlas.py` has no hatch/wear/cracks/random helpers (`.ell` defined, never called); no filler tile; background fill `#58524A` = 4.8% of atlas, no UV lands on it | PASS |

### Five-part score (2 pts each, pass mark 8)

| Part | Score | Finding |
|---|---:|---|
| Hard gates | 2/2 | Every numeric gate passes, with margin, measured from the GLB. |
| Spec match | 1/2 | The artifact matches its own spec rows: 84 parts, 7 nodes, bounds 2.02 x 5.90 x 1.90 m, 4,056 / 3,984 tris, 2 materials, hash, wheel empties. **Text fails:** Done-when says `draws 2 / max 8; materials 2 / max 4; GLB < 1400 KB` — the deleted old-waiver caps; the owner gate is 3 draws / 2 materials, GLB <= 1.5 MB (STYLE section 5, 2026-12-19). The "Ref comparison" states sheet facts the Drive sheets do not show: "raised vertical steel bars" (sheet 03 grille is 3-4 **horizontal** slats), "timber side rails and stake posts" and "steel tailgate band" (sheet 03 bed is plain steel with a thin worn-brown top lip; posts and band come from no sheet), "faded door panel mark, not readable lettering" (the sheet door graphic reads **ROGERSVILLE HARDWARE & FEED**), and it omits the model's two bumper guards, hood ridge and vents (not on sheet 03). `models/README.md` names `Axle_Mount_FL` as worst tile (49.8); the darkest tile is `Mudflap_*` (min 48.0, mean 60.7). |
| Style / ink | 2/2 | Hull is one merged mesh over the 78 hull parts: `#2A1C14`, roughness 1.0, specular 0, single-sided, 0.014 m (13.9-14.8 mm bbox growth, 35 mm corner clamp), no `COLOR_0`, 24 verts grounded. Outline is unbroken in front, back, side, 3/4, night and phone views; no speckle or z-fighting. Paint is matte (0.95 / 0 / 0.20), 3 exact `Col` steps, warm sepia dark side. No painted hatch, blobs, cracks, smear or lettering. |
| Paint / atlas | 0/2 | **Value is bimodal and outside the new-set band.** 22 cream tiles average **172.4-195.3** (Lower_Body 172.4, Hood 172.1, Tailgate 174.9, Front_Fascia 175.0, Cab_Side 175.8, Hood_Ridge 195.3; p50 193, light wedge 217) and 21 dark tiles average **60.7-75.5** (Mudflap 60.7, Tyre 63.4, Grille 69.7, Axle_Mount 69.7, Side_Trim 69.7, Rear_Valance 69.9, Cowl 70.0, Hood_Vent 75.5); only the rims (132.4), glass (123.1), mirror (88.7) and plate (146.4) sit between. Atlas pixels: 47.7% < 80, 22.4% > 160, 18.8% > 180, only 29.9% in 80-160. The whole-atlas mean 107.3 looks in band only because the two extremes cancel. Against the 62 new repaints (atlas mean min 77.2 / median 106.6 / max 162.3; buildings 86.2-137.4): the pickup has the **brightest panels in the new set** (+35 luma over the brightest building, +64 over the median) and the **darkest rubber/trim** (60.7-63.4 vs the previous darkest new asset 77.2, already T2). Visible result: in `pickup_final_night_front.png` and the night lineup the cab and hood read pale cream-white and it is the brightest vehicle in the row; tyres and mudflaps read as black lumps on the night ground. **Craft:** `T.bands` stamps the same top-left light triangle + bottom-right dark triangle on every tile, so the hood, roof, glass and the 5.4 m body side each carry a painted diagonal slash not tied to the form; every tile also gets a painted dark frame (`t.frame(ink, 3.5-7%)`) on top of the 3D hull; glass `#6E7C84` is darker and bluer than the sheet's dusty grey-green (`#B9C2B8`); the headlight tile paints two blue bars across the lens; the plate tile paints three dark blocks that read as blocked letters; the fender tile paints a uniform rust band over the bottom 20% of every arch; bed floor/rails use saturated brown `#8B6E4E` vs the sheet's pale grey-brown weathered planks; texel density runs 0.12-0.79 m per 100 px (6.3x) and the painted door seam on the 160 px `Lower_Body` tile is ~5 px (4 cm) and not readable in the side render. |
| Raised form / detail | 1/2 | 84 real solids, 8,040 tris, no floating parts, detail budget well used: chamfered bumpers, latches, handles, trim strips, 3 grille bars, 3 raised planks, 6 posts, 4 arch flares, 4 rims with lug spokes, mirrors on arms, mudflaps. **Form does not follow sheet 03:** vertical slab windshield and A-pillars with a flat roof slab whose chamfered rim overhangs like a cap; cab 1.66 m wide against 2.02 m over the fenders and 0.86 m taller than the hood, with a 0.42 m side window (sheet: raked windshield ~25-30 deg, big side glass, belt line well below the bed rail); bed top (rails 1.50, posts 1.55) sits 0.23 m **above** the window bottom (1.27) where sheet 03's bed rail is at belt height; the 6 timber stake posts + 2 timber rails, steel tailgate band, 2 bumper guards, hood ridge and 2 hood vents are not on sheet 03; grille is 4 pale vertical bars against 3-4 horizontal slats; headlights, tail lights and mirrors are octagonal prisms that read as lumps (the 0.14 x 0.14 x 0.08 mirror housing with a 0.16 m arm reads as a detached block from front and rear); tail lights sit on the tailgate face (0.20 wide) instead of wrapping the bed corner. |
| **Total** | **6/10** | **FAIL** (pass mark 8). |

### Template judgment (ref, blend, game hooks)

1. **Drive refs:** both sheets are cited in the spec header and `models/README.md` (the citation rule is met). The build reads as a 1940s-50s long-nose work truck with a timber-stake bed; `roger-vehicles-ref-sheet.webp` section 03 is a 1980s-90s square-body single-cab pickup with a plain steel long bed, horizontal-slat grille, raked windshield, large side glass, flush arches, readable door graphic and plate, and heavy rust chips (hood edge, door bottom, arch lips, tailgate bottom). The model keeps the cream/rust/wood/steel palette family and the cab + bed layout, but the front end, bed, cab shape, glass colour and rust amount do not match. **Ref match: FAIL.** A vehicle template built on these shapes would carry the wrong silhouette into 10 more vehicles.
2. **Blend beside the new repaints:** the ink, matte paint, `Col` steps, material values and outline are exactly the new-repaint recipe; at 390 px in the day lineup the pickup reads as a new asset beside the old sedans/SUVs, and in the night lineup the ink holds. The value is the break: it is lighter than every other new asset (cream tiles 172-176, brightest vehicle in both night rows) and its rubber/trim is darker than the set's current darkest (60.7-63.4). **Blend: partial** (reads new, value out of band). No sheet shows it beside the new buildings/props/raiders.
3. **Game hooks (blocker-level for the template):** the merged base `web/game.js` keys three readable features on GLB names the 2-material template removes. Lines 2011-2019: `m.name.includes('glass')` tints glass to opacity 0.38 with the comment "Opaque glass would hide the seated rider entirely; tint it clear" — the pickup's glass is fused into opaque `mat_pickup`, so **the seated driver is hidden inside an opaque cab**. Lines 2022-2028: `taillight` materials get emissive and feed `brakeLightMats` — the pickup has none, so **no brake-light glow**. Lines 2059-2078: `addGlbWheel` attaches only the named node into a spin group; with the wheel geometry fused into `Pickup_Paint` the nodes are empties, so **wheels neither spin nor steer**, and `warnVehicleNodes` (2112-2120) sees the 4 names and raises no warning. The spec says local `web/game.js` and `web/weapons.js` edits stay uncommitted; none are in PR #259. The boss gate (3 draws / 2 materials, wheels fused) and these three hooks cannot both hold: spinning/steering wheels need >= 4 wheel draws and clear glass needs a separate glass material.

### Must-fix list (exact, in order)

1. **Owner decision — game hooks / draw budget (BLOCKED item).** Pick one: (a) the template drops driver visibility, brake glow and wheel spin on purpose; then a separate web PR must patch `web/game.js` (do not seat the rider visibly in the pickup, skip the `glass`/`taillight` hooks without warnings) and STYLE section 5 must say vehicles have fixed wheels and opaque cabs; (b) vehicles get a written exception for wheels only: 4 wheel child meshes sharing `mat_pickup` (`wheel_FL/FR/RL/RR` with geometry) -> 1 paint body + 4 wheels + 1 ink = 6 draws / 2 materials, glass still opaque (driver hidden); (c) 2-material gate stays strict for paint/ink and a 3rd `glass` material is allowed only for the cabin glazing -> 4 draws / 3 materials, driver visible, wheels fixed. If the current gate must hold, choose (a) and land the web PR in the same milestone. Do not merge #259 as the template before this is settled.
2. **Value (`build/layout.py` palette, `build/paint_atlas.py::PAL`) — bring both ends into the new-set band.** Lower the cream so cream tiles land at mean **124-134** (max <= 165, p50 <= 150): change `CREAM` `#CFC0A0` -> `#9D9278`, `cream_lt` `#E6D8BC` -> `#B0A488`, `cream_dk` `#A59576` -> `#786D57`; keep the rust `#9A5636`. Lift the dark end so the darkest tile mean is **>= 85** (above the set's previous darkest new asset at 77.2, T2): `RUBBER` `#3F3C38` -> `#5E5A52`, `rubber_lt` `#58524A` -> `#7A756C`, `rubber_dk` `#35322F` -> `#4A4640` (Tyre mean 63.4 -> ~89); `TRIM` `#4E4640` -> `#6E665C`, `trim_lt` `#686058` -> `#8A8174`, `trim_dk` `#3C3632` -> `#524B43` (mudflap/trim 60.7-69.9 -> ~92-97); `GRILLE` `#4E4942` -> `#6B655C`; `grille_dk` `#3C3833` -> `#55504A`. Target whole-atlas mean stays 105-115 but with pixels in the middle band: 80-160 share >= 60%, < 80 share <= 20%, > 160 share <= 12%. Re-shoot the night front and night lineup; the body must not be the brightest vehicle there.
3. **Tile template (`build/paint_atlas.py::T.bands`) — drop the universal diagonal and the per-tile ink frame.** Replace the two diagonal polygons with axis-aligned hard bands: light `rect(0, 0, 1, 0.20)`, dark `rect(0, 0.76, 1, 1)`, 2-3 px crisp edges, and a 0.62/0.38 split on tall tiles (cab side, tailgate, fascia). Reduce `t.frame(ink, k)` to k = 0.02 or delete it on panels that already have a 3D hull outline (the hull gives the line; the frame doubles it). Paint the door seam only on the `body`/`cab_side` tiles as one vertical line at u 0.34 (0.04 wide = ~6 px on 160 px = 4.7 cm) plus a body crease line at v 0.42; paint 2-3 separate rust chips per cream tile (hood front edge, door bottom 0.08-0.2 wide, bed arch, tailgate lower edge 0.06 tall) instead of the fender's full-width 20% rust band.
4. **Bed to sheet 03 (`build/layout.py` parts + `paint_atlas.py`).** Delete `Bed_Post_F/M/B_L/R` (6 x 12 tris) and the timber `Bed_Rail_L/R` (2 x 48 tris) from the spec and scene; replace the rails with a plain top lip `Bed_Lip_L/R` 0.05 x 0.04 x 2.86 m at (-0.68 / 0.68, 1.44, 1.28), colour cream `#9D9278` with a wood-worn brown top strip (`#8B6E4E` 0.02 m band). Delete `Tailgate_Band` (12 tris) and its steel band in the `tailgate` tile; keep `Tailgate_Latch` 0.24 x 0.10 x 0.06. Repaint `bed_floor`/`bed_plank` planks pale grey-brown: base `#8A7C66`, light `#A79A82`, dark `#6C604E`, with 5 board joints (keep the existing loop). Net -84 tris.
5. **Front end to sheet 03 (`build/layout.py` + `paint_atlas.py`).** Grille: 3 horizontal slats `Grille_Bar_1/2/3` 0.84 x 0.045 x 0.03 m at (0, 0.72 / 0.80 / 0.88, -2.845), steel `#7E8280`; paint the `grille` tile as 3 dark horizontal slots (`grille_dk`) on the grille base, with a 0.08 x 0.10 steel centre emblem. Delete `Bumper_Guard_L/R` (2 x 20 tris) and `Hood_Ridge` (12 tris), `Hood_Vent_L/R` (2 x 12 tris) unless a variant sheet is cited for them (none shows them on 03). Headlights: repaint the `headlight` tile as a cream lens `#C8BCA2` with one pale reflector band `#D8CFB8` (v 0.30-0.62), no blue stripes; make the bezel a 0.26 x 0.18 x 0.05 rounded box. Turn signals: keep the two ochre lenses 0.16 x 0.08 and add two amber lenses 0.16 x 0.07 x 0.03 in the bumper face at (-0.55 / 0.55, 0.48, -2.955). Net -88 tris.
6. **Cab form to sheet 03 (`build/layout.py` geometry).** Rake the windshield: base stays z -1.74, y 1.25; top at z -1.50, y 1.81 (0.24 m setback over 0.56 m); make `Pillar_A_L/R` slanted wedges on the same line (top z -1.54), `Cab_Roof` 1.60 x 0.08 x 1.26 m at (0, 1.86, -0.96) (z -1.59..-0.33, no front overhang), `Cab_Back` 1.60 wide; raise the side glass `Glass_Side_L/R` to 0.04 x 0.54 x 0.86 at (+-0.835, 1.50, -1.06) (y 1.23..1.77) and `Windshield` to 1.42 x 0.56; thin `Belt_Trim_L/R` to 0.04 x 0.03 x 1.36. Widen `Cab_Side` to x +-0.84 with `Lower_Body` 1.56 m so the cab sits 0.04 m inside the fender line, not 0.18 m.
7. **Rear to sheet 03.** `Tail_Light_L/R`: 0.20 x 0.26 x 0.06 octagons -> 0.10 x 0.24 x 0.06 rectangular prisms at (-0.69 / 0.69, 1.16, 2.72) on the bed rear corners; repaint the `tail_light` tile brick upper 2/3 and ochre lower 1/3 with a 0.03 divider. `Mirror_L/R`: 0.14 x 0.14 x 0.08 octagonal -> 0.16 x 0.12 x 0.05 rectangular prism at (-0.95 / 0.95, 1.44, -1.58), arm 0.20 x 0.04 x 0.04 at (+-0.85, 1.42, -1.60); paint the outward face as a pale glass pane `#9FA8A4`. `License_Plate` tile: remove the 3 dark blocks; keep the 2 px frame and 2 corner bolt dots. `glass` tiles: base `#7C8A88`, light `#A6B1AA`, dark `#5F6E6E` (sheet dusty grey-green).
8. **Docs in PR #259.** `models/specs/pickup.md`: Done-when -> `draws 2 / max 3 (gate 3); materials 2 / max 2; GLB <= 1.5 MB`; fix the Ref comparison to match the sheets (readable door graphic `ROGERSVILLE HARDWARE & FEED`, horizontal-slat grille, plain steel bed with one worn top lip, no tailgate band, no bumper guards, readable plate text dropped per no-lettering rule); restate the part table after items 4-7 (new tris total). `models/README.md`: worst tile -> `Mudflap_*` min 48.0 / mean 60.7, `Tyre_*` mean 63.4; class line to match STYLE row "Cars, taxi, cruiser, SUVs, pickups". Re-run `check_model_spec.py`, `audit_model.py` and `paint_atlas.py`; update manifest `bytes`, hash and the COORDINATION line.

### P3 nits (not scored)

- `Pickup_ink` UVs are collapsed to v = 1.0 (u 0.004-0.306); harmless while `ink` has no texture, but zero them or give them one flat texel so a future material change cannot sample the atlas edge.
- Spec `Class: vehicle` vs STYLE row name and `audit_model` `class=car`; pick one word across spec, scene extras and STYLE.
- Rims `#7E8280` read pale grey; sheet rims are dirty steel with an ochre-rust tint (an `#8A7A64` dust band would read closer).
- Background fill `#58524A` is 4.8% of the atlas and not sampled; fine, keep.
- The lineup PNGs are the 12-vehicle row only (390 x 436); add one set-audit style sheet with `pickup` beside the new buildings, props, raiders and `police-cruiser` for the template review.

### Decision log

- 2026-12-19, gates first: parsed the GLB, atlas and logs before viewing renders. Why: a hard-gate miss is an automatic fail. Result: 11/11 measured gates pass; score decided by spec text, paint value and form.
- 2026-12-19, value: compared per-tile atlas luma to `docs/set-audit.md` (new repaints 77.2 / 106.6 / 162.3). Why: the whole-atlas mean 107.3 hides a bimodal sheet. Result: paint 0/2; exact palette targets in must-fix 2.
- 2026-12-19, refs: opened both Drive sheets and zoomed section 03 front, side, rear, 3/4 and bed detail. Why: the spec's "Ref comparison" is a claim about the sheets. Result: grille, bed, cab shape, glass colour and rust amount do not match; spec text must be corrected.
- 2026-12-19, template: read `web/game.js` GLB car hooks (2005-2120). Why: a template must work in the merged game, not only in a viewer. Result: driver hidden, brake glow off, wheels fixed; owner decision required before merge.
- 2026-12-19, score: 2 (gates) + 1 (spec) + 2 (ink) + 0 (paint) + 1 (form) = **6/10 FAIL**. Result: ISSUES with one BLOCKED decision; PR #259 left open and untouched.
## Re-audit: pickup fix pass (branch `model/pickup-rebuild`, PR #259, head `2144dab`)

- **Date:** 2026-12-19. **Target:** PR #259, branch `model/pickup-rebuild`, commit `2144dab4e7a23bf2c0743b377ae16e6116358b82`, rebased on base `1c573f7401ad5a3244615701e628caf253cb8b61` (PR #260, the first pickup audit, merged). **Audit branch:** `audit/pickup-rescore` off `origin/feat/rogersville-skate-world` at `1c573f7`. Docs only; PR #259 is not edited or merged.
- **Skills:** `gamedev-craft-visual-readability` (day/night phone read, value band, night lineup brightness), `create-game-assets` (GLB and atlas parsed independently, per-tile luma and UV sampling, Drive ref-sheet comparison, blend metadata check), `pstack-agent-direction` (verify the pushed artifact first, re-check every gate and must-fix item, adversarial pass on what changed for the worse, proof by running the repo checks, decision log).
- **Evidence opened directly:** `models/pickup/pickup.glb` (382,356 B, SHA-256 `4d8a6c107a11e3d4dea8959b73e2aa5a013d7810ca9b63fbd98adf8a3189080a`) parsed in Python; `models/pickup/pickup-paint.png` (1024 px, 8,736 B, SHA-256 `87a3a49e…`); `models/pickup/pickup.blend` zstd-decompressed and searched (`audit_vehicle_hook_waiver` x1, `vehicle-hooks-v1` x3, `wheel_FL`/`wheel_RR`, `mat_pickup_glass`/`mat_pickup_taillight`, `Tyre_FL`/`Rim_FL`; 0 `Bed_Post`, `Tailgate_Band`, `Hood_Ridge`, `Bumper_Guard`); `models/pickup/build/{layout,paint_atlas,geometry,precheck_layout,build_pickup,make_spec}.py`, `build.log`, `audit.log`; `models/specs/pickup.md`, `models/README.md` pickup block, `models/STYLE_BLENDER.md` row + waiver, `models/AUDIT.md` R09, `models/_lib/audit_model.py`, `tools/check_model_spec.py`, `models/manifest.json` (`bytes` 382,356), `COORDINATION.md`; all 12 PNGs in `renders/pickup/` viewed plus zoom crops (`pickup_final_{front,back,side,three_quarter,night_front}.png` 512 px, 4 phone shots 390 x 844, `pickup_final_in_audit_lineup_{day,night}.png` 390 x 436, `pickup_final_in_set_lineup_day.png` 390 x 705), `in_game_viewer.html`, `shoot_ingame.py`, `render_shots.py`, `in_game_run.log`; `web/game.js` lines 2011, 2022, 2037-2078, 2106; Drive Refs `roger-vehicles-ref-sheet.webp` section 03 (front, side, rear, 3/4, bed detail) and `roger-pickup-trucks-ref-sheet.webp` (sheet 03 there is a crew cab; the build follows vehicles-ref 03, as the spec says).
- **Re-ran in the PR worktree:** `python models/pickup/build/precheck_layout.py` -> `PRECHECK_OK`; `python tools/check_model_spec.py models/specs/pickup.md` -> `PASS pickup`, full repo `57/57 specs pass`.
- **Not verified:** Blender was not run (no Blender in the sandbox), so `audit.log` 11/11 PASS is the worker's log; it agrees with the GLB on tris (5,956), bytes (382,356), materials, and the decompressed `.blend` carries the waiver flag and the part/material names. **The real game was not run**: the phone shots come from `renders/pickup/in_game_viewer.html` (custom viewer, flat ground, no rider, no world post), not `web/game.js`; the seated driver behind the tinted glass and the brake glow were not rendered. The set lineup PNG cannot be re-rendered here.

### Hard gates (measured from the pushed GLB and atlas)

| Gate | Limit | Measured | Result |
|---|---|---|---|
| Paint tris | <= 6,000 | 3,756 (`Pickup_Paint` 2,128 + `Pickup_Glass` 84 + `Pickup_TailLight` 24 + 4 x 380 wheels) | PASS |
| Total tris | <= 20,000 (vehicle cap 12,000) | 3,756 + 2,200 (`Pickup_ink`, 3,922 verts) = 5,956 | PASS |
| Draws / materials | base gate 3 draws / 2 mats; vehicle hook waiver 8 draws / 4 mats | 8 primitives, 8 mesh nodes, 4 materials (`ink`, `mat_pickup`, `mat_pickup_glass`, `mat_pickup_taillight`); matches STYLE row + waiver paragraph and AUDIT R09 | PASS (waiver) |
| GLB size / plain | < 1.5 MB (1,572,864 B); no Draco/meshopt | 382,356 B; `extensionsUsed` = `KHR_materials_specular` only; 1 scene, 0 cameras/animations/skins; single image embedded, byte-identical to the repo PNG | PASS |
| Atlas | one 1024 px atlas | 1024 x 1024 RGB, 8,736 B, 74 tiles (sizes 48-192 px), used height 878, background `#5E574E` 30.5%; all 74 tiles sampled; 56,340 barycentric UV samples, 0 on background and 0 outside tiles; triangle centroids land on the spec's tile per part (e.g. `Lower_Body` 144 tris) | PASS |
| Atlas min luma | >= 40 Rec.709 and >= 44 saved PNG PIL; no near-black | PIL `convert("L")` min **50**, max 206, mean 109.70; Rec.709 min **49.76**, mean 109.70; 0 px < 44; 0 tiles with p10 < 40 (worst p10 70.4 `Mudflap_*`) | PASS |
| Value band | whole-atlas mean 105-115; 80-160 >= 60%; <80 <= 20%; >160 <= 12%; darkest tile mean >= 85; cream tiles 124-134 | mean **109.70**; 80-160 **80.8%**; <80 **8.3%**; >160 **10.9%**; darkest tile `Mudflap_FL` **87.4**; cream tiles **131.4-133.4** (`Hood` 131.4 .. `Front_Fascia` 133.4) | PASS (thin margins on >160 and darkest tile) |
| Ink growth | <= 45 mm | max bbox growth 14.4 mm (x ±14.4, y high 14.0, z high 13.9; low z 3.9 because the painted amber lens is a detail part); `build.log` `maxdisp=0.0350 clamped=16 grounded=0` | PASS |
| Ink material | `#2A1C14`, rough 1.0, metallic 0, spec 0, single-sided, no `COLOR_0` | linear (0.023153, 0.011612, 0.006995) = sRGB `#2A1C14`; roughness key absent = 1.0; specular 0; no `doubleSided`; attrs POSITION/NORMAL/TEXCOORD_0; UVs all zero | PASS |
| Paint materials | rough 0.95, metallic 0, spec 0.20 GLB, single-sided | all three painted materials 0.95 / 0 / 0.20, same atlas; `COLOR_0` 3 steps on `Pickup_Paint` + 4 wheels = (1,1,1) / (0.6038,0.521,0.4179) / (0.2747,0.1779,0.1195); 2 steps on `Pickup_Glass` and `Pickup_TailLight` (light + dark) | PASS |
| Nodes / hooks | root + 8 meshes; no empty wheel nodes | `Pickup_Root` (only empty) -> `Pickup_Paint` (2,128), `Pickup_ink` (2,200), `Pickup_Glass` (84, `mat_pickup_glass`), `Pickup_TailLight` (24, `mat_pickup_taillight`), `wheel_FL/FR/RL/RR` (380 each, `mat_pickup` only) at (-0.83, 0.40, -1.78), (0.83, 0.40, -1.78), (-0.83, 0.40, 1.82), (0.83, 0.40, 1.82) | PASS |
| Bounds | 2.02 x 5.90 x 1.90 m | painted body x -1.010..1.010, y 0.000..1.900, z -2.950..2.950; ink to x ±1.0244, y 1.914, z -2.9539..2.9639 | PASS |
| Not near-black / lettering / hatch / blobs / cracks / smear / `_filler` | none | min 50; no lettering (plate has a 2 px border + 2 bolt dots only); tiles are flat horizontal bands (row std 0-8.6 vs column std 15-30), no per-tile ink frame (border-minus-inner -54..+10; the -54 is the mirror glass inset), no filler tile; tyre tread bars are structural | PASS |
| Checkers | PASS | `precheck_layout.py` `PRECHECK_OK`; `check_model_spec.py` pickup PASS and 57/57 repo; `audit.log` PASS 11/11 (`R09 ... hook_waiver=vehicle`, `tris=5956`, `glb_bytes=382356`) | PASS |

### Five-part score (2 pts each, pass mark 8)

| Part | Score | Finding |
|---|---:|---|
| Hard gates | 2/2 | Every gate passes, measured from the pushed artifact; the 4 mats / 8 draws sit under the recorded vehicle hook waiver (base gate stays 3 / 2 for every other class). |
| Spec match | 2/2 | Artifact matches its spec rows (74 parts = 63 hull + 3 detail + 8 wheel, 9 nodes, 3,756 / 2,200 tris, bounds, hash, wheel origins). Text fixed: Done-when now `draws 8 / max 8; materials 4 / max 4; GLB < 1536 KB`; Ref comparison now names the readable door graphic and plate, the horizontal-slat grille, the plain bed, and the parts correctly deleted; README worst tile is `Mudflap_*`; `Class: car` matches the checker `car` alias. Two small doc overclaims remain (P3 7). |
| Style / ink | 2/2 | Ink hull is one merged shell over the 63 hull parts: `#2A1C14`, 0.014 m, rough 1.0, specular 0, single-sided, no `COLOR_0`, UVs zeroed, 16 clamps, 0 grounded, 14.4 mm max growth. Outline is unbroken in front, back, side, 3/4, night and both phone shots. Matte paint, 3-step `Col` on paint/wheels, sepia dark. No painted hatch, blobs, cracks, smear or lettering. Under the waiver the wheels carry no ink hull; the painted dark ring reads on the sidewall in the side/3-4/phone views, but the tyres have no ink silhouette head-on (P3 9). |
| Paint / atlas | 2/2 | **Fixed.** Was 0/2. Atlas is now in the new-set band: mean 109.70, 80-160 share 80.8%, <80 8.3%, >160 10.9%, cream tiles 131.4-133.4, darkest tile `Mudflap_FL` 87.4 (vs new repaints 77.2 / 106.6 / 162.3). Tile template rebuilt: flat horizontal hard bands (no diagonal), no per-tile ink frame, door seam + crease, separate chips instead of the full-width fender rust band, pale grey-brown planks, dusty grey-green glass (mean 131.3), clean plate, cream headlight with one pale reflector band, dirty-steel rims with `#8A7A64` dust bands, lifted rubber/trim. Night lineup: pickup cell mean 42.5 against the row max 44.4 (not the brightest); day lineup mid-row. Night front and phone shots keep the body readable. P3 leftovers: glass tile's two bright stripes, door-seam scale/stagger on the stretched `Lower_Body` tile. |
| Raised form / detail | 1/2 | **Largely fixed.** Stakes, timber rails, tailgate band, bumper guards, hood ridge and hood vents are gone (0 matches in the `.blend`); plain bed + lip with wood-worn strip; 3 horizontal grille slats (0.036 m deep, documented); rounded headlight boxes + 2 amber bumper signals; raked windshield/A-pillars (0.24 m), roof 1.60 x 0.08 x 1.26 m, 0.54 m side glass, belt trim, cab sides to ±0.84; small tail light prisms, rectangular mirrors with pale glass, spoked rims, 4 real 380-tri wheel meshes; 5,956 tris. The build now reads as sheet 03's square-body single-cab work pickup. Held at 1/2 for the residual silhouette gaps against sheet 03: the bed rail (lip top 1.48) sits 0.25-0.28 m above the cab belt (1.20-1.23) where the sheet rail is ~0.10 m above the window sill (~1.19 m on a 1.90 m body); side glass 0.54 m tall vs ~0.60-0.65 m on the sheet; roof 1.60 m sits 4 cm inside the 1.68 m cab walls and 0.17 m behind the cab front, so it reads as a lid; 0.10 m open strip between cowl top (1.15) and windshield bottom (1.25); no front plate (the sheet has a blank plate on the bumper centre); door seams stagger (P3 3). |
| **Total** | **9/10** | **PASS** (pass mark 8). |

### Previous must-fix items (from PR #260) — status

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Owner decision: hooks / draw budget | **DONE** | Vehicle hook waiver applied: 4 mats / 8 draws (`ink`, `mat_pickup`, `mat_pickup_glass`, `mat_pickup_taillight`); `Pickup_Glass` and `Pickup_TailLight` are separate meshes; 4 real `wheel_*` meshes at hub origins on `mat_pickup`; only the root is an empty (GLB nodes 5-9, 0 empties). `models/STYLE_BLENDER.md` row + waiver paragraph, `models/AUDIT.md` R09 row, `audit_model.py` R09 requires car class + scene `audit_vehicle_hook_waiver` + exactly ink, one `mat_*`, one glass, one taillight (else max 2); non-hook vehicles stay 2 / 3. `.blend` decompressed: waiver flag present. |
| 2 | Value in the new-set band | **DONE** | See gates: mean 109.70, 80-160 80.8%, <80 8.3%, >160 10.9%, darkest tile 87.4, cream 131.4-133.4; night front and night lineup re-shot; pickup is not the brightest vehicle at night (42.5 vs row max 44.4). |
| 3 | Tile template: horizontal bands, no frames, seam/crease, chips | **DONE (one text overclaim)** | Row std 0-8.6 vs col std 15-30; border-minus-inner +0.8..+10 (no ink frame); seam at u 0.34 + crease at v 0.42 on `body`/`cab_side`; fender chips are 3 separate chips, no rust band. Chips per cream tile: `body` 3, `fender` 3, `cab_side`/`bed_side`/`tailgate`/`front_clip`/`fascia`/`hood` 2, `Cab_Roof`/`Cab_Back`/`Pillar_A_L/R` 0 (README line 250 and the PR body say "2-3 rust chips per cream tile"; P3 7). |
| 4 | Bed to sheet 03 | **DONE** | No stake posts, timber rails or tailgate band in the spec, GLB extras or `.blend`; `Bed_Lip_L/R` 0.05 x 0.04 x 2.86 at (±0.68, 1.44, 1.28) with wood-worn top strip; planks `#8A7C66` / `#A79A82` / `#6C604E` (tile mean 118.2 / 118.4), 5 joints on `Bed_Floor`. |
| 5 | Front to sheet 03 | **DONE** | `Grille_Bar_1/2/3` 0.84 x 0.045 x 0.036 at y 0.72 / 0.80 / 0.88, z -2.845; no `Bumper_Guard`, `Hood_Ridge`, `Hood_Vent`; headlight tile cream `#C8BCA2` + one reflector band (v 0.30-0.62), no blue stripes; `Bumper_Signal_L/R` amber 0.16 x 0.07 x 0.03 at (±0.55, 0.48, -2.935) (detail rows); grille tile 3 dark slots + steel centre emblem. |
| 6 | Cab to sheet 03 | **DONE** | Raked `Windshield` (0.29 deep, z -1.74..-1.45) and `Pillar_A` wedges (0.24 m setback); `Cab_Roof` 1.60 x 0.08 x 1.26 at (0, 1.86, -0.96); `Glass_Side_L/R` 0.04 x 0.54 x 0.86 at (±0.835, 1.50, -1.06); `Belt_Trim` 0.04 x 0.036 x 1.36; cab sides to x ±0.84; `Lower_Body` 1.56 wide. |
| 7 | Rear to sheet 03 | **DONE** | `Tail_Light_L/R` 0.10 x 0.24 x 0.06 prisms at (±0.69, 1.16, 2.72), tile brick top 2/3 + ochre lower 1/3; `Mirror_L/R` 0.16 x 0.12 x 0.05 at (±0.93, 1.44, -1.58) with 0.20 m arms + pale glass face; plate tile border + 2 bolt dots only; glass tiles `#7C8A88` / `#A6B1AA` / `#5F6E6E` (mean 131.3). |
| 8 | Docs in PR #259 | **DONE** | Spec Done-when caps, accurate Ref comparison, class `car` with checker alias and `wheel` status; README pickup block new numbers + worst tile `Mudflap_*`; manifest `bytes` 382,356; COORDINATION updated; checker GLB cap 1536 KB; `precheck_layout.py` `PRECHECK_OK`. |

### Template judgment (ref, blend, game hooks)

1. **Drive refs — PASS (with residuals).** Both sheets are cited in the spec header and README; the spec now says sheet 03 of `roger-vehicles-ref-sheet.webp` is the build target and does not claim a pickup-trucks variant for truck 03. The build reads as sheet 03's 1980s-90s square-body single-cab work pickup: horizontal-slat grille, cream bumper with amber lenses, raked windshield, large dusty grey-green glass, plain bed with worn top lip and pale plank floor, small brick/ochre tail lights, rectangular mirrors, dirty-steel spoked wheels, separate rust chips. Residual gaps against the sheet are proportions and small parts (see form 1/2 and P3 1-6), not the wrong vehicle.
2. **Blend beside the new repaints — PASS.** In `pickup_final_in_set_lineup_day.png` (390 x 705, labelled `N 8dr L110`, matching 8 draws and atlas mean 109.7) the pickup sits beside `police-cruiser`, the new buildings, props and raiders at the same ink weight, matte response and muted warm palette; its body and rubber sit inside the new-set value band (cream 131-133, darkest tile 87.4). In the 12-vehicle day/night lineup it reads as a new asset and is mid-row in brightness at night (cell mean 42.5 vs row max 44.4).
3. **Game hooks — PASS on the code path; not run in the real game.** Base `web/game.js` unchanged (PR touches no web file): line 2011 `m.name.includes('glass')` hits `mat_pickup_glass` only on `Pickup_Glass` (opacity 0.38 tint, driver visible); line 2022 `m.name.includes('taillight')` hits `mat_pickup_taillight` only on `Pickup_TailLight` (emissive + `brakeLightMats`); lines 2037-2078 `addGlbWheel` pulls `wheel_FL/FR/RL/RR` — now real meshes whose geometry is local to the hub (local y/z ±0.40, axle on X) — into the spin/steer groups (`GLB_YAW_TO_RIG = -pi/2` maps rig spin Z to glTF X; `GLB_WHEEL_RADIUS.pickup = 0.40` matches the 0.40 m wheel). `in_game_run.log`: 4 shots, `calls: 9` (8 model draws + ground), 5,958 tris, `hooks.ok: true`, 0 errors. Two caveats recorded: the viewer is a custom file, not the game, and no shot shows the seated rider through the glass (the cab shell is single-sided and empty inside; the driver is visible only if the tinted glass overlays the rider, and the far cab walls are culled from inside). `warnVehicleNodes` (line 2106) still exists in the base game; with real mesh nodes its check is now true, so the PR body line "old `warnVehicleNodes` false pass removed" is not in this PR (local edit only; P3 8).

### What got worse, or costs more (accepted under the vehicle hook waiver)

- Draws 2 -> 8 and materials 2 -> 4 (waiver). Parked and traffic pickups reuse this model, so each parked pickup now draws 8 calls instead of 2 (glass and taillight materials are cloned per car type, wheels are 4 meshes).
- Wheel geometry left the ink hull: ink tris 3,984 -> 2,200 and paint tris 4,056 -> 3,756 (still above the 3,000 floor); tyres have a painted sidewall ring but no ink silhouette head-on.
- Per-tile ink frames were dropped; the hull alone carries the outline (reads clean in all views).

### P3 polish list (non-blocking, for the next vehicle or a small follow-up)

1. **Bed rail height (`models/pickup/build/layout.py`, `Bed_Side_L/R`, `Bed_Lip_L/R`, `Bed_Plank_*`, `Bed_Floor`):** lip top y 1.48 vs cab belt trim 1.20 (window bottom 1.23). On sheet 03 the bed rail sits ~0.10 m above the window sill (~1.19 m scaled to 1.90 m height). Lower the bed side/lip by ~0.10 m (`Bed_Side_*` y 1.18 -> 1.08, `Bed_Lip_*` y 1.44 -> 1.34) and keep the planks 0.06-0.10 m above the floor.
2. **Glass tile stripes (`paint_atlas.py`, glass branch):** the top light band (0-0.16) plus the reflection bar (0.32-0.40) read as two bright scanlines across the 0.54 m side glass and the windshield. Drop the bar or step it to +10 luma over base; keep tile mean ~131.
3. **Door seam scale and stagger (`paint_atlas.py`, `body` and `cab_side` tiles):** the 0.04-tile seam is 5.6 cm wide on the 1.4 m `Cab_Side` (z -1.28) but 21.6 cm wide on the 5.4 m `Lower_Body` (z -0.86), and the two do not line up. Paint the body seam only on the cab-length span, or map the `Lower_Body` side face to a narrower UV slice so both seams land at one z.
4. **Cowl gap (`layout.py`, `Cowl` / `Windshield`):** cowl top y 1.15 vs windshield bottom y 1.25 leaves a 0.10 m strip open to the empty single-sided cab shell at the cab front. Raise `Cowl` to 0.22 m tall (top 1.25) or add a painted 0.10 m cab front lip.
5. **Roof ledge (`layout.py`, `Cab_Roof`, `Cab_Back`, `Cab_Side_*`):** roof 1.60 m wide sits inside cab sides reaching ±0.84 (4 cm ledge) and its front edge (z -1.59) is 0.17 m behind the cab front (z -1.76), so it reads as a lid in side and 3/4. Widen the roof to 1.68 m and extend its front to z -1.56 to meet the windshield top.
6. **Front plate:** sheet 03 FRONT shows a blank plate on the bumper centre; the build has only the rear plate. Add a 0.32 x 0.16 plate on `Bumper_Front` at (0, 0.48, -2.94) using the existing `plate` tile, or state the omission in the spec Ref comparison (line 18).
7. **Doc accuracy:** `models/README.md` line 250 (and the PR body) say "2-3 rust chips per cream tile"; `Cab_Roof`, `Cab_Back`, `Pillar_A_L/R` have 0, `cab_side`/`bed_side`/`tailgate`/`front_clip`/`fascia`/`hood` 2, `body`/`fender` 3. `models/specs/pickup.md` line 153 says 3-step `Col` on "every painted mesh"; `Pickup_Glass` and `Pickup_TailLight` carry 2 steps (light + dark), `Pickup_Paint` and the wheels 3.
8. **PR body vs repo:** "old `warnVehicleNodes` false pass removed" is not in PR #259 (`web/game.js` is untouched; line 2106 still has the function). Drop the claim or land the local edit in a web PR.
9. **Tyre ink ring:** the painted ring sits inside the sidewall (tyre tile v 0.90-0.97); widen it to the outer sidewall edge if a stronger wheel read is wanted. The front-on tyres stay unoutlined under the waiver.
10. **Checker (pre-existing):** `tools/check_model_spec.py` allows 8 draws / 4 materials for any `vehicle`/`car` spec and cannot tell a hook vehicle from a non-hook vehicle; only `audit_model.py` R09 enforces 2 materials unless the scene waiver flag is set. Consider adding a spec header `Waiver:` check to the spec checker.

### Decision log

- 2026-12-19, artifact first: cloned `2144dab` into a temp worktree, parsed the GLB, atlas and decompressed `.blend` before reading renders. Why: the worker's numbers cannot be trusted without re-measurement. Result: every hard gate passes; hash, tris, bytes, node and material claims confirmed; zstd search confirms the waiver flag and deleted parts.
- 2026-12-19, must-fix tick: checked items 1-8 against the previous audit section at `docs/critic-new-assets.md` line 814. Why: a fix pass is judged on the exact list. Result: 8/8 done; one README overclaim (chips per cream tile).
- 2026-12-19, adversarial pass: zoomed the renders and ref sheet, computed per-tile band/frame structure, UV background sampling (56,340 samples, 0 hits), night lineup brightness per vehicle, and compared code paths in base `web/game.js`. Result: no fakery found; residuals are proportions, glass stripes, seam scale, cowl gap, roof ledge, doc lines.
- 2026-12-19, score: 2 (gates) + 2 (spec) + 2 (style/ink) + 2 (paint/atlas) + 1 (form) = **9/10 PASS**. Result: PASS; P3 polish list above; PR #259 can merge as the vehicle template after the owner's review. The real-game run (driver visible, brake glow, wheel spin) is still an open check for jesce.
## Audit: sedan rebuild (branch `model/sedan-rebuild`, head `ea60639`)

- **Date:** 2026-12-19. **Target:** branch `model/sedan-rebuild`, commit `ea606399be495a1249e4bd9992d68ad7da9c0256`, based on `64f7894f48406d8a0bc1aa75b6811d72aee02f81` (PR #259 pickup merge, PR #261 re-audit merge). **Audit branch:** `audit/sedan-rebuild` off `origin/feat/rogersville-skate-world` (`64f7894`); docs only; no merge.
- **Skills:** `gamedev-craft-visual-readability` (play-scale read of the 390x844 phone shots and the 130x109 lineup cells, day/night value band, night cell brightness), `create-game-assets` (GLB, atlas, `.blend` and ref sheet parsed independently; per-tile luma; UV sampling; Drive source check), `pstack-agent-direction` (goal first, plan before audit, evidence for every point, adversarial checks, prove by running, short plain writing).
- **Evidence opened directly:** `models/sedan/sedan.glb` (319,616 B, SHA-256 `ec428e9a1ddde457504f89dcb8e6efd6860f632d5dd25066885c450b1210b973`) parsed in Python; `models/sedan/sedan-paint.png` (1024 px, 8,150 B, SHA-256 `fc5cee17…`) analysed with PIL/NumPy; `models/sedan/sedan.blend` zstd-decompressed and searched; `models/specs/sedan.md`, `models/README.md`, `models/STYLE_BLENDER.md`, `models/AUDIT.md`, `models/manifest.json`, `COORDINATION.md`, `models/sedan/build/{layout,geometry,paint_atlas,build_sedan,precheck_layout,make_spec}.py`, `renders/sedan/*` (12 PNG, viewer, logs, scripts); Drive `roger-vehicles-ref-sheet.webp` (sha `313d8c90…` re-downloaded from Drive file `1dEnGHU_i6ZJpi8rSu8DV3oylhvPncKeC`, bytes match) and crops of section 02 SEDAN; base `web/game.js` (`64f7894`) lines 1985–2118, 2890–2935, 6492, 11610–11616.
- **Re-ran in the target worktree:** `python models/sedan/build/precheck_layout.py` -> `PRECHECK_OK`; `python tools/check_model_spec.py models/specs/sedan.md` -> `PASS sedan`, full repo `57/57 specs pass` (`models/specs/QUEUE.md` is not a spec).
- **Not verified:** Blender was not run (no Blender in the sandbox), so `build/audit.log` 11/11 PASS is the worker's log; it agrees with my GLB parse (tris 5,032, bytes, materials, nodes, bounds) and the decompressed `.blend` carries the waiver flag, part names and no `Pickup` or MCP extras. **The real game was not run** (no browser/game setup here). The sedan phone shots are a standalone three.js viewer, not `web/game.js`. The pickup real-game probe (below) is a claim: no probe script, log or screenshot is committed.
- **Worker numbers checked:** all 12 measured claims match the pushed GLB/atlas (bytes, SHA, 3,232 + 1,800 = 5,032 tris, 8 draws / 4 mats, 9 nodes, wheel origins, no wheel empties, atlas 1024 / 8,150 B / 63 tiles, PIL min 50, Rec 49.76, mean 107.68, 80-160 82.4%, <80 6.8%, >160 10.9%, darkest `Tyre_FL` 90.4, brightest `Headlight_R` 187.8, ink `#2A1C14` 0.014 m, growth 0.0350 m, roughness 0.95, specular 0.2, bounds x ±0.925 / y 0..1.44 / z ±2.45). The numbers are honest; the **model does not match the sheet**.

### Ref source judged

- **Right source:** Drive search `name contains 'sedan'` returns 0 files, so there is no standalone sedan sheet; `roger-vehicles-ref-sheet.webp` section **02 SEDAN** is the only sedan reference and is the correct one. The build cites and uses section 02 only; section 03 Pickup Truck is not used. **Source: PASS.**
- **Section 02 SEDAN as a drawing:** faded sage boxy 4-door with chalked cream wear on hood centre, roof, trunk and lower doors; heavy rust on arches, sills and door bottoms; door cuts full height at A/B/C pillars; door-mounted mirrors at the A-pillar base; body flush with the bumper (front view body ≈ bumper width, W/H ≈ 1.15); tyres seated in real wheel arches; front has amber corner lenses wrapping the headlamps **and** two amber lenses in the bumper face; rear has a centered plate on the trunk panel **between** two wide tail lamps (outer red / inner amber-red / pale inner strip), a small trunk badge above the plate and no red centre strip; sheet length ≈ 4.62 m (game contract 1.85 × 4.90 × 1.44 kept).

### Hard gates (measured from the pushed GLB and atlas)

| Gate | Limit | Measured | Result |
|---|---|---|---|
| Paint tris | <= 6,000 | 3,232 (`Sedan_Paint` 1,728 + `Sedan_Glass` 72 + `Sedan_TailLight` 24 + 4 x 352 wheels) | PASS |
| Total tris | <= 20,000 (vehicle cap 12,000) | 3,232 + 1,800 (`Sedan_ink`, 3,076 verts) = 5,032 | PASS |
| Draws / materials | base 3 draws / 2 mats; vehicle hook waiver 8 draws / 4 mats | 8 primitives, 8 mesh nodes, 4 materials (`ink`, `mat_sedan`, `mat_sedan_glass`, `mat_sedan_taillight`) | PASS (waiver) |
| GLB size / plain | < 1.5 MB (1,572,864 B); no Draco/meshopt | 319,616 B; `extensionsUsed` = `KHR_materials_specular` only, no required extensions; 1 scene, 0 cameras/animations/skins; 1 embedded PNG byte-identical to the repo PNG | PASS |
| Nodes / hooks | root empty + 8 meshes; real wheel meshes, no wheel empties | 9 nodes: `Sedan_Root` empty + `Sedan_Paint`, `Sedan_ink`, `Sedan_Glass`, `Sedan_TailLight`, `wheel_FL/FR/RL/RR` meshes; wheels at (±0.800, 0.330, ±1.350), no rotation/scale, local bbox y/z ±0.330 (hub-centred), material `mat_sedan`; glass `mat_sedan_glass`, tail `mat_sedan_taillight` | PASS |
| Bounds / ground | x ±0.925, y 0..1.44, z ±2.45 | painted body+glass+tail x ±0.925, y 0.210..1.440, z ±2.450; wheels y 0.000..0.660; all y 0..1.440 | PASS |
| Atlas | one 1024 px atlas | 1024 x 1024 RGB, 8,150 B, 63 tiles (176 px x4, 160 x1, 128 x16, 96 x11, 64 x23, 48 x8 — sizes 48–176), used height 794, background `#5E574E` 39.22%; all 63 tiles are used by their own part; UV sampling: 0 background samples and 0 out-of-tile hits (Paint 6,912 samples / 47 tiles; Glass 288 / 6; TailLight 96 / 2; wheels 1,408 each / 2); ink UVs (0,0); 0 `_filler` | PASS |
| Atlas min luma | >= 44 PIL and >= 40 Rec.709; no near-black | PIL `convert("L")` min **50**, max 206, mean 107.29; Rec.709 min **49.76**, mean 107.68; 0 px < 44; no tile p10 < 40 (worst 70.4 `Tyre_*`) | PASS |
| Value band | mean 105–115; 80–160 >= 60%; <80 <= 20%; >160 <= 12%; darkest tile >= 85; body tiles 124–134 | mean **107.68**; 80–160 **82.37%**; <80 **6.78%**; >160 **10.86%** (>180 1.80%); darkest tile `Tyre_FL/FR/RL/RR` **90.4** (next `Rear_Trim` 94.8); sage tiles **129.9–132.3**; brightest `Headlight_L/R` **187.8** | PASS |
| Ink | `#2A1C14`, 0.014 m, growth <= 45 mm, roughness 1.0, spec 0, single-sided, no `COLOR_0` | `ink` baseColorFactor linear (0.023153, 0.011612, 0.006995) = `#2A1C14`, roughness default 1.0, specular 0, metallic 0, single-sided, 1,800 tris, no `COLOR_0`, UV (0,0); shell extends +0.014 outside the painted static hull (x ±0.939 vs ±0.925, y 1.454 vs 1.440, z ±2.464 vs ±2.450); `build.log` `maxdisp=0.0350 clamped=20 grounded=0` | PASS |
| Painted PBR | roughness 0.95, specular 0.2, single-sided | 3 painted mats: roughness 0.950, `KHR_materials_specular` 0.200, metallic 0, baseColorTexture, single-sided; `COLOR_0` 3 steps on Paint and wheels, 2 steps on Glass and TailLight | PASS |
| Clean tiles | no lettering; hard bands; no hatch/blobs/cracks/smear/`_filler` | 63 clean horizontal-band tiles, rust as hard-edged chips, plates blank (2 px border + 2 bolts), grille emblem plain steel, no text; tyres have tread blocks + painted ink ring, rims have slots + dust bands | PASS |
| Blend / docs | single-scene blend; spec/README/manifest/COORDINATION | `sedan.blend` 157,630 B -> single `Sedan` scene, `audit_vehicle_hook_waiver`, `vehicle-hooks-v1`, 63 part names, no `Pickup`, no `blendermcp`, no `__sedan_tmp__`; `manifest.json` sedan bytes 319,616; README + spec + COORDINATION updated | PASS |

### Score (5 parts x 2)

| Part | Score | Evidence |
|---|---|---|
| Gates | **2 / 2** | Every hard gate in the table passes, measured from the pushed artifact. |
| Spec match | **1 / 2** | Right source (sheet 02, no standalone sedan sheet), spec table = layout = GLB (63 parts, names, tris, sizes), budget/hooks/bands right. But the build misses sheet 02: body 1.40 m vs bumper 1.85 m (0.225 m overhang per side; sheet body ≈ bumper width), no wheel arches in the body, rear plate on the bumper (sheet: between the lamps) with a red `Rear_Trim` bar in its place, small lamps, no amber corner/bumper lenses on the front, no chalk/cream wear or upper-body rust band, door seams in the wrong places. |
| Style / ink | **1 / 2** | Ink outline (0.014 m) reads in the Blender renders and at lineup scale; muted warm palette, sage in the new-set band; day lineup cell means pickup 77.8 / sedan 77.7 / suv 75.4, night 39.4 / 40.3 / 37.5 (sedan +0.9 over pickup at night, within cell-footprint noise; day 77.7 vs 77.8). But it does not sit seamlessly beside the pickup: at 130x109 lineup scale and 390x844 phone shots it reads as a toy/jeep-pickup — flat slab body, four bolt-on round arch rings, a 1.85 m bumper bar on a 1.40 m body, a stacked glass box and mirrors on sticks. |
| Paint / atlas | **2 / 2** | All luma, share, darkest-tile, clean-tile, UV and lettering gates pass; 63/63 tiles used by their own parts; no near-black; value band matches the new set. (Thin hand-painted richness and missing chalk/cream wear are scored under spec/style; see must-fix 10.) |
| Form | **0 / 2** | Structural, not residual: no wheel wells (wheels and 0.23 m arch rings sit outside a flat body side), bumper overhang 0.225 m/side, rear reads as an open bed/trunk plate, vertical C-pillar crosses the 41° rear glass, rear plate on the bumper, floating mirrors, door seams cut at z −1.05 / +0.35 instead of the pillars. |
| **Total** | **6 / 10** | **FAIL** (pass mark 8). Do not merge. |

### Must-fix list (exact, in order)

1. **Body vs bumper width (proportion).** `Lower_Body`/`Beltline` are 1.40 m wide (x ±0.70) while `Bumper_Front`/`Bumper_Rear` are 1.85 m (x ±0.925): 0.225 m overhang per side, bumper 32% wider than the body. Sheet 02 front view: body ≈ bumper width (lip ≈ 0.03–0.05 m/side; W/H ≈ 1.15). Widen `Lower_Body`, `Beltline`, `Front_Fascia`, `Rear_Fascia` to **1.76 m (x ±0.88)**; `Hood`/`Trunk` 1.34 -> **1.64 m**; keep `Roof` 1.38–1.44 m; move `Pillar_A/B/C` to outer face x ±0.87 (centre ±0.82), side glass to x ±0.875, `Side_Trim` to x ±0.885, `Windshield` 1.30 -> **1.56 m**, `Glass_Rear` 1.22 -> **1.50 m**; keep the 1.85 m box only at the mirror tips (x ±0.925); bumper overhang becomes 0.045 m/side.
2. **Wheel wells — delete the outboard arch rings.** `Fender_FL/FR/RL/RR` are 0.23 m wide bands at x ±0.68..0.91 (0.21 m outboard of the body side), r_o 0.43 / r_i 0.35, from hub y 0.33 to top y 0.76, on a `Lower_Body` that is solid from z −2.18 to 2.18, y 0.28..0.74 with **no wheel opening**; tyres (r 0.33, x 0.70..0.90) and rims (to x 0.91) sit in front of the flat side. Cut real wheel arches in the body side (opening radius 0.37–0.39 m around each hub at y 0.33, z ±1.35); replace each `Fender_*` with a 0.04–0.05 m lip outside the body side (x 0.88..0.92, r_i 0.35, r_o 0.40, top y <= 0.73); keep hubs at x ±0.80 or ±0.82 so tyres (outer face x ±0.90) sit inside the opening.
3. **Trunk "bed" read.** `Trunk` lid 1.34 x 0.08 x 1.02 at y 0.78 (top 0.82) sits 0.06 m below the cabin `Beltline` top (0.88) as an exposed 0.08 m plate on `Lower_Body` (top 0.74) from z 1.12 to 2.18, with no rear quarter panels; the rear arch rings (top 0.76) run alongside it. Close the deck: add `Rear_Quarter_L/R` (or extend `Beltline` to z 2.18) at x ±0.86..0.88 from y 0.74 to 0.88; raise `Trunk` top to **y 0.86** (1.64 x 0.08 x 1.02 at (0, 0.82, 1.61)); keep the deck z 1.10..2.12 below the rear window.
4. **C-pillar vs rear glass.** `Glass_Rear` rakes from z 1.12 at y 0.88 to z 0.68 at y 1.38 (41° from vertical, x ±0.61); `Pillar_C_L/R` is a vertical post at z 0.92..1.08, y 0.87..1.37 (x ±0.62..0.72) and cuts the rear glass in side view from y 0.925 (glass z 1.08) to y 1.107 (glass z 0.92). Make `Pillar_C_L/R` a raked wedge on the rear-glass line (bottom z 1.12, top z 0.68–0.72, thickness 0.10–0.14, y 0.88..1.38, outer face x ±0.87); make `Glass_Rear` more upright (bottom z 1.10, top z 0.78 -> rake <= 0.32 m over 0.50 m = 33°), 1.50 m wide (x ±0.75) inside the pillars; extend `Roof` rear edge to z 0.72 (length 1.34 at (0, 1.40, 0.05)).
5. **Rear plate and rear trim.** `License_Plate_Rear` (0.30 x 0.15 x 0.04 at 0, 0.42, 2.43) is on the bumper face; `Rear_Trim` (0.70 x 0.10 x 0.04 at y 0.67, z 2.34) paints a brick-red bar centre-rear where sheet 02 has the plate. Move `License_Plate_Rear` to **(0, 0.67, 2.385)**, 0.34 x 0.15 x 0.03, between the lamps; change `Rear_Trim` to a neutral dark strip 0.70 x 0.05 x 0.03 at y 0.76 (trunk-lid trim) or delete it; remove `brick`/`brick_lt` from the `rear_trim` tile.
6. **Tail lamps to sheet 02.** `Tail_Light_L/R` are 0.30 x 0.14 x 0.06 at x ±0.57 (span 0.42..0.72); sheet 02 rear has two wide lamps from near the plate to the body corners (≈ 0.42–0.46 m wide each). Enlarge to **0.42–0.46 x 0.15 x 0.06 at x ±0.60** (outer edge 0.81–0.83) after widening `Rear_Fascia`; repaint the `tail_light` tile red blocks with an inner amber segment (not only a lower ochre 1/3), keep the divider and pale inner strip.
7. **Front amber lenses to sheet 02.** `Turn_Signal_L/R` (0.10 x 0.09 x 0.05 at ±0.715, 0.56, −2.335) sit 0.08 m below the headlamp centre (y 0.64) and are the only amber lenses. Sheet 02 front: amber corner lenses wrap the outer edge of each headlamp at lamp height, plus two amber lenses in the bumper face below the lamps. Move the corner lenses to the headlamp outer corners at y 0.64 (0.07 x 0.15 x 0.05 at x ±0.80 after widening); add 2 bumper lenses 0.14 x 0.07 x 0.03 at x ±0.55, y 0.44, z −2.435 using the `turn` tile (+24 tris; paint 3,232 -> 3,256, within 6,000).
8. **Door seams and handles.** `body` tile seams at u 0.26 / 0.58 land at z −1.05 / +0.35 on `Lower_Body` side faces only and stop at y 0.74 (`belt` tile has no seams); `Pillar_B` is at z 0.03 and handles at z −0.16 / 0.62. Paint 3 full-height seams (sill y 0.28 to window sill y 0.88, 0.04 m wide) on **both** `Lower_Body` and `Beltline` tiles at matching u: z −0.94 (A-pillar), z 0.03 (B-pillar), z 0.92 (C-pillar); move `Door_Handle_FL/FR` to z −0.28 and `Door_Handle_RL/RR` to z 0.66, y 0.72 (below the window sill, just above the side strip), x ±0.895.
9. **Mirrors.** `Mirror_L/R` (0.14 x 0.10 x 0.06 at ±0.855, 0.94, −0.80) leave a 0.085 m gap to the 1.40 m body and sit on a 0.12 m arm; sheet 02 has door-mounted mirrors at the A-pillar base. With the body at x ±0.88, put the housing at (±0.89, 0.93, −0.86), 0.10 x 0.09 x 0.05 (x 0.84..0.94 -> trim to 0.865..0.925), inner face touching the body/A-pillar (gap 0); delete the arm or shorten it to <= 0.04 m; mirror tips hold the 1.85 m width.
10. **Faded / chalked paint to sheet 02.** Every body tile uses the same 3 sage bands (#82947C / #97A78F / #64745E) with 0 (`roof`, pillars) to 4 small rust chips (0.08–0.14 x 0.08–0.10 on `body`) and nothing else; sheet 02 is faded sage with cream chalk patches on the hood centre, roof and trunk, chalked tan/cream lower doors, and rust along arches, sills and door bottoms. Add a cream/tan chalk band on the lower third of the `body` tile, cream chalk patches on `hood`/`roof`/`trunk`, and a hard-edged rust/sill strip along the bottom of the `body` tile (<= 0.10 m high). Keep whole-atlas mean 105–115 (now 107.68), >160 <= 12% (now 10.86%), <80 <= 20% (now 6.78%) and body tile means 124–134 (now 129.9–132.3); re-run `precheck_layout.py` and re-shoot all renders.

### P3 — non-blocking notes

1. **Spec wording:** `models/specs/sedan.md` Ref comparison says "amber turn signals at the lamp corners" and "2 amber turn signals"; sheet 02 has 4 amber lenses (2 corner + 2 bumper). It says "muted-red tail lamps with ochre lower section"; sheet 02 has red blocks with an inner amber segment. Its `Col` line reads as 3 steps on every painted mesh; `Sedan_Glass` and `Sedan_TailLight` carry 2 (light + dark) — copy the folded pickup wording ("3 steps on the body and wheel meshes; glass and tail light panes fall in 2 of the 3 bands").
2. **Set lineup wording:** `models/README.md` says `sedan_final_in_set_lineup_day.png` is "beside new buildings, props, raiders and `pickup`"; the image is the new-set lineup (pickup, police-cruiser, buildings, props, raiders) and contains no sedan (diff vs the base pickup set lineup: 180 px in one label patch). Reword to say it is the value/scale reference sheet; the sedan-vs-pickup check is the audit lineup.
3. **Phone shots are the viewer:** `renders/sedan/in_game_viewer.html` is a standalone three.js viewer (Noon/Night presets, 9 calls / 5,034 tris, hook names checked only; opaque glass, no rider, no brake glow). The sedan real-game check is still open.
4. **Luma headroom:** headlamp tiles are brightest at 187.8 (p90 206.4); >160 share 10.86% is close to the 12% cap — watch it when adding cream chalk (must-fix 10).
5. **Tyres carry no ink hull** (same pickup waiver): dark ring painted at v 0.90–0.97 of the tyre tile; front-on tyres stay unoutlined.
6. **Thin paint richness:** many 64/48 px tiles are the same 3-band template; body tiles have 2–4 chips and nothing else. After the form rebuild, add scuffs, primer scratches and handle shadows within the band.
7. **`Axle_Mount_*`** (0.10 x 0.14 x 0.14 at x ±0.65, y 0.33) are described as "tied into the body"; sheet 02 shows none; harmless dark blocks behind the wheels.
8. **`warnVehicleNodes`** is still in base `web/game.js` line 2106; the earlier "removed false pass" claim remains uncommitted (pre-existing pickup note).
9. **Checker (pre-existing):** `tools/check_model_spec.py` still allows 8 draws / 4 materials for any `vehicle`/`car` spec and cannot enforce 2/3 for non-hook vehicles.
10. **Pickup doc folds verified:** `models/README.md` now lists the chip counts per tile instead of "2-3 rust chips per cream tile"; `models/specs/pickup.md` now says 3 `Col` steps on body and wheel meshes, 2 on glass and tail light panes, and `models/pickup/build/make_spec.py` matches; no pickup geometry, atlas or GLB changed.

### Pickup real-game check — claim vs model and code

- **Claim** (logged only in the new `COORDINATION.md` line on `model/sedan-rebuild`): local Playwright probe on the real `web/game.js`: key 4 selects `rigs.pickup` (glb true, 4 wheel meshes, 2 steer wheels, 1 brake material); `mat_pickup_glass` cleared transparent at 0.38; `mat_pickup_taillight` emissive 0.12 -> 3.5 on brake -> 0.12; seated rider visible with 2 children / 5 meshes; wheel spin 0 -> −1.02 -> −2.80 rad, steer 0 -> 0.115 -> 0.026 rad; 0 model-pack errors/warnings; probe screenshot kept in temp and it showed the title overlay, so the phone visual was not re-shot.
- **Checked against the model and base `64f7894` code:** the pickup GLB is untouched by this branch (382,356 B, 9 nodes, 4 real wheel meshes on `mat_pickup`, `Pickup_Glass`/`mat_pickup_glass`, `Pickup_TailLight`/`mat_pickup_taillight`). Base `web/game.js` (unchanged by PR #259 and this branch) has: line 6492 `if (e.key === '4') setVeh('pickup')`; lines 2011–2018 `m.name.includes('glass')` -> clone `transparent = true; opacity = 0.38; depthWrite = false`; lines 2022–2026 `taillight` -> clone emissive (1, 0.08, 0.03), `emissiveIntensity = 0.12`, push `brakeLightMats`; line 11613 `emissiveIntensity = braking ? 3.5 : 0.12`; lines 2037–2053 `addGlbWheel` spins `rotation.z` on the attached node / steers `rotation.y`, radius `GLB_WHEEL_RADIUS.pickup = 0.40`; lines 2075–2078 FL/FR steer on car/pickup/suv. Every claimed value matches the code path and the pickup GLB.
- **Verdict:** code-consistent; the model supports all four hooks. The run itself is **not reproducible from committed evidence**: no probe script, log or screenshot is in the repo, and the screenshot showed the title overlay, so there is **no visual proof** yet of the pickup in the real play view (seated rider through clear glass, brake glow, wheel spin/steer). Still open for jesce's real-game phone check. The sedan phone shots are the standalone viewer, so the sedan's real-game hooks are unverified too.

### Decision log

- 2026-12-19, artifact first: cloned `ea60639` into a temp worktree, parsed the GLB, atlas and decompressed `.blend` before reading renders. Why: worker numbers cannot be trusted without re-measurement. Result: all 12 numeric claims confirmed; every hard gate passes.
- 2026-12-19, source check: searched Drive for `sedan` (0 files), re-downloaded `roger-vehicles-ref-sheet.webp` (`1dEnG…`, sha `313d8c90…` = local copy), cropped section 02 front/side/rear/3-4/detail. Why: judge the sheet choice and piece-for-piece match. Result: right source; body/bumper, wheel arches, rear layout, front lens layout, paint wear and seam layout do not match.
- 2026-12-19, lineup proof: diffed the sedan audit lineups against base `64f7894` pickup lineups. Result: day/night differ only in the sedan cell (2,705 / 2,679 changed pixels; all other 11 cells identical); the lineup was really re-rendered with the new GLB. Day cell means 77.8 / 77.7 / 75.4, night 39.4 / 40.3 / 37.5 — sedan in band (night +0.9 over pickup, within cell-footprint noise).
- 2026-12-19, adversarial pass: UV-sampled all 7 painted meshes (0 background/out-of-tile hits), checked per-tile luma, tile-to-part mapping, blend contents, mirror/arch/bumper/seam coordinates, and the base game hook lines for the pickup claim. Result: no fakery; defects are in form/spec/style, not in the gates.
- 2026-12-19, score: 2 (gates) + 1 (spec) + 1 (style) + 2 (paint) + 0 (form) = **6/10 FAIL**. Result: FAIL; 10 must-fix items; 10 P3 notes; docs PR opened, no merge.
## Audit: sedan rebuild fix pass (branch `model/sedan-rebuild`, head `01b1c61`)

- **Date:** 2026-12-19. **Target:** branch `model/sedan-rebuild`, commit `01b1c61e897fdfa86e6c944dd7ac4917bb8831ed`, rebased on `1dfacbc1cf41bdf7213d1ddf3c83fb15f82f6863` (PR #262 doc merge). **Audit branch:** `audit/sedan-rebuild-pass2` off `origin/feat/rogersville-skate-world` (`1dfacbc1`); docs only; no merge.
- **Skills:** `gamedev-craft-visual-readability` (390x844 phone shots and 390x436 lineup cells read at 4x, day/night, silhouette and read order), `pstack-agent-direction` (goal first, plan before audit, evidence from the pushed artifact, adversarial geometry checks, prove by running), `create-game-assets` (GLB, atlas, `.blend` and spec parsed independently; Drive ref sheet re-downloaded; per-tile luma; seam/tile checks).
- **Evidence opened directly:** `models/sedan/sedan.glb` (312,876 B, SHA-256 `ba22e9d8751ad07dc992758054d8afd442c99c840c2ebbad5657c16b7a1d96d9`) parsed in Python (nodes, primitives, materials, accessors, per-mesh bounds, vertex clouds); `models/sedan/sedan-paint.png` (1024 px, 8,811 B, SHA-256 `20984602…`) analysed with PIL/NumPy per tile; `models/sedan/sedan.blend` zstd-decompressed (`SCSedan`, `audit_vehicle_hook_waiver`, no `Pickup`, no `blendermcp`); `models/sedan/build/{layout,geometry,paint_atlas,precheck_layout,build_sedan}.py`, `build.log`, `audit.log`; `models/specs/sedan.md`, `models/README.md` (sedan block), `models/manifest.json` (sedan 312,876 B); `renders/sedan/*` (12 PNG, viewer, logs, scripts); `renders/pickup/pickup_real_game_probe.{py,log}` and `pickup_real_game_390x844.png`; Drive `roger-vehicles-ref-sheet.webp` (sha `313d8c90…` = prior copy) crops of section 02 SEDAN (FRONT, SIDE-L, REAR, 3/4-FRONT L); base `web/game.js` line 2106.
- **Re-ran in the target worktree:** `python3 models/sedan/build/precheck_layout.py` -> `PRECHECK_OK` (GLB 312,876 B sha `ba22e9d8…`, materials=4 draws=8 meshes=8 nodes=9, paint=3172 ink=1716 total=4888, hooks ok); `python3 tools/check_model_spec.py models/specs/sedan.md` -> `PASS sedan`; full repo `57/57 specs pass`.
- **Not verified:** Blender was not run (no Blender in the sandbox): `audit.log` 11/11 is the worker's log; my GLB parse matches its numbers (4,888 tris, 4 mats, 312,876 B, bounds, 65 expected parts in the scene extras). The real game was not run here (no browser/game setup); the sedan phone shots are the standalone `renders/sedan/in_game_viewer.html`, not `web/game.js`.
- **Worker numbers checked:** every numeric claim matches the pushed artifact: 312,876 B / SHA `ba22e9d8…`; 3,172 + 1,716 = 4,888 tris; 8 draws / 4 mats; 9 nodes; 65 parts; ink `#2A1C14` 0.014 m, `build.log` `maxdisp=0.0350 clamped=4 grounded=0`; atlas 1024 / 8,811 B / 65 tiles (used height 794); PIL min 50.38, Rec.709 min 49.76, Rec.709 mean 108.32, 80–160 81.64%, <80 7.27%, >160 11.09% (on PIL `L`: 85.50% / 7.27% / 7.23% — both pass), darkest `Tyre_*` 90.5, brightest `Headlight_*` 187.7, sage tiles 129.6–133.2 (Rec.709); 1 embedded PNG byte-identical to the repo PNG.
- **Previous audit's 10 must-fix items — all 10 implemented and measured true:** (1) `Lower_Body`/`Beltline`/fascias 1.76 m (x ±0.88), `Hood`/`Trunk` 1.64 m, bumpers 1.85 m (overhang 0.045 m/side), mirror tips ±0.925; (2) arches cut in `Lower_Body` (r 0.38 at hubs (±1.35, 0.33)), lip flares 0.04 m at x 0.88..0.92, r_i 0.35, r_o 0.40, top y 0.73, tyres x 0.70..0.90 inside the lip; (3) `Rear_Quarter_L/R` x 0.84..0.88, y 0.74..0.88, z 1.10..2.18; Trunk top 0.86; (4) `Pillar_C` raked wedge (bottom z 1.12, top 0.72, thick 0.12), `Glass_Rear` 32.6° (z 1.10 -> 0.78), 1.50 m wide, Roof z −0.62..0.72; (5) plate (0, 0.67, 2.385) 0.34×0.15×0.04, `Rear_Trim` neutral dark (tile max R−G = 9), red brick removed; (6) tail lamps 0.44×0.15×0.06 at ±0.60 (tile 78% red / 28% amber px), corners at y 0.64 x ±0.80, bumper lenses 0.14×0.07×0.03 at ±0.55, y 0.44, z −2.435; (7) 3 full-height seams on body and belt tiles (measured dark columns land at z −0.94 / 0.03 / 0.92 within 1 px = 0.027 m), handles z −0.28 / 0.66 at (±0.895, 0.72); (8) mirrors (±0.895, 0.93, −0.86) 0.06×0.09×0.05 overlapping the body (inner face x 0.865 vs body 0.88) and A-pillar (z −0.885..−0.835), arms deleted; (9) chalk band + 0.092 m rust strip (v 0.80..1.00 of the 0.46 m side) + chalk patches on hood/roof/trunk/quarters; (10) arch caps are annulus quads (no fan across the opening; renders show open lips with the tyre inside), `Lower_Body` signed volume now positive (outward), the 10 negative-volume parts are flipped at build (`build.log`), blend `SCSedan` only.

### Hard gates (measured from the pushed GLB and atlas)

| Gate | Limit | Measured | Result |
|---|---|---|---|
| Paint tris | <= 6,000 | 3,172 (`Sedan_Paint` 1,668 + 4 × 352 wheels + `Sedan_Glass` 72 + `Sedan_TailLight` 24) | PASS |
| Total tris | <= 20,000 (vehicle cap 12,000) | 3,172 + 1,716 (`Sedan_ink`) = 4,888 | PASS |
| Draws / materials | base 3 draws / 2 mats; vehicle hook waiver 8 / 4 | 8 primitives, 8 mesh nodes, 4 mats (`ink`, `mat_sedan`, `mat_sedan_glass`, `mat_sedan_taillight`) | PASS (waiver) |
| GLB size / plain | < 1.5 MB; no Draco/meshopt | 312,876 B; `extensionsUsed` = `KHR_materials_specular` only, no required extensions; 1 scene; 0 cameras/animations/skins; 1 embedded PNG (8,811 B, byte-identical to repo PNG) | PASS |
| Nodes / hooks | root empty + 8 meshes; real wheel meshes, no wheel empties | 9 nodes: `Sedan_Root` empty + `Sedan_Paint`, `Sedan_ink`, `Sedan_Glass`, `Sedan_TailLight`, `wheel_FL/FR/RL/RR` meshes at (±0.800, 0.330, ±1.350), material `mat_sedan`; glass `mat_sedan_glass`, tail `mat_sedan_taillight` | PASS |
| Bounds / ground | x ±0.925, y 0..1.44, z ±2.45 | painted body+glass+tail x ±0.925, y 0.210..1.440, z ±2.450; wheels y 0.000..0.660; ink x ±0.939, y 0.1955..1.454, z ±2.464 | PASS |
| Atlas | one 1024 px atlas | 1024 × 1024 RGB, 8,811 B, 65 tiles (176 px ×4, 160 ×1, 128 ×16, 96 ×11, 64 ×25, 48 ×8 — 65 parts), used height 794, background `#5E574E` 38.41%; 0 tile pixels equal to background; ink UVs (0,0); 0 `_filler` | PASS |
| Atlas min luma | >= 44 PIL and >= 40 Rec.709; no near-black | PIL min **50.38**, Rec.709 min **49.76**; 0 px < 44; no tile mean < 85 | PASS |
| Value band | mean 105–115; 80–160 >= 60%; <80 <= 20%; >160 <= 12%; darkest tile >= 85; sage tiles 124–134 | mean **108.32** (Rec.709); 80–160 **81.64%**; <80 **7.27%**; >160 **11.09%**; darkest tile `Tyre_*` **90.5** (next `Side_Trim` 96.2); sage tiles **129.6–133.2**; brightest `Headlight_*` **187.7** | PASS |
| Ink | `#2A1C14`, 0.014 m, growth <= 45 mm, roughness 1.0, spec 0, single-sided, no `COLOR_0` | `ink` baseColorFactor linear (0.023153, 0.011612, 0.006995) = `#2A1C14`, roughness 1.0, specular 0, metallic 0, single-sided, 1,716 tris, no `COLOR_0`, UV (0,0); shell 0.014 m outside the painted static hull (x ±0.939 vs ±0.925); `maxdisp=0.0350` | PASS |
| Painted PBR | roughness 0.95, specular 0.2, single-sided | 3 painted mats: roughness 0.950, `KHR_materials_specular` 0.200, metallic 0, single-sided; `COLOR_0` 3 steps on Paint and wheels, 3 on Glass, 2 on TailLight | PASS |
| Clean tiles | no lettering; hard bands; no hatch/blobs/cracks/smear/`_filler` | clean horizontal-band tiles, rust as hard-edged chips, blank plates, neutral `Rear_Trim` (max R−G 9), tail tiles red + inner amber, no text; tyres have tread blocks + painted ink ring | PASS |
| Blend / docs | single-scene blend; spec/README/manifest consistent | `sedan.blend` 157,281 B -> `SCSedan` only, `vehicle-hooks-v1`, no `Pickup`/`blendermcp`; `manifest.json` sedan 312,876 B; README + spec updated; `build.log` prose says "63 parts" (stale, actual 65; `audit.log` meshes=66 = 65 + ink) | PASS (1 P3 doc nit) |

### Score (5 parts × 2)

| Part | Score | Evidence |
|---|---|---|
| Gates | **2 / 2** | Every hard gate in the table passes, measured from the pushed artifact. |
| Spec match | **1 / 2** | All 10 prior must-fix items are implemented and measured true; spec = layout = GLB (65 parts, tris, bytes, README, manifest); right source (sheet 02). But the assembly does not yet match sheet 02: the roof is 1.40 m (x ±0.70) over vertical glass/pillar walls at ±0.875 (sheet cabin tapers to a ≈1.37 m roof), the rear deck is open for 0.20 m behind the trunk lid, and the hood sits 0.08 m proud of the fender tops; the spec itself encodes the vertical side glass at x ±0.835..0.875. |
| Style / ink | **2 / 2** | Ink 0.014 m reads at 390x844 and in the 390x436 lineup cells; sage / cream / rust palette matches sheet 02 and sits beside `pickup` in the day and night vehicle lineups (pickup / sedan / suv) with the same ink weight and rust/cream accents, no blend break; chalk and rust wear now present; clean banded tiles, no lettering. |
| Paint / atlas | **2 / 2** | All luma, share, darkest-tile, clean-tile, UV and lettering gates pass; 65/65 tiles used by their own part; 0 background pixels inside tiles; neutral `Rear_Trim`; red + amber tail tiles; 3 door seams land on the pillars within 1 px. |
| Form | **0 / 2** | Major shape breaks remain: roof plate sits 0.14–0.17 m inside the greenhouse rim (visible in front, 3/4, back, night and both 390x844 viewer shots), the rear deck has an open trough z 2.18..2.32 × 1.68 m wide × 0.115 m deep behind the trunk lid (visible from the game's rear chase camera), and the 1.64 m hood is raised 0.08 m over the 1.76 m body top (0.06 m ledge along both hood sides). Side profile, cut arches, raked C-pillar, doors, handles, lamps and plate now read as sheet 02. |
| **Total** | **7 / 10** | **FAIL** (pass mark 8). Do not merge. |

### Must-fix list (exact, in order)

1. **Greenhouse tumblehome — roof plate sits inside the glass rim.** `Roof` is 1.40 × 0.08 × 1.34 at (0, 1.40, 0.05) -> x ±0.70, y 1.36..1.44, z −0.62..0.72; the four side panes are vertical slabs at x ±0.835..0.875 (top y 1.35); `Pillar_A/B/C` outer faces are x ±0.87 with tops at y 1.38; `Windshield` is 1.56 m (±0.78) and `Glass_Rear` 1.50 m (±0.75). Result: a 0.14–0.17 m horizontal ledge per side from x 0.70 to 0.875 at y 1.35–1.38, visible in `front`, `three_quarter`, `back`, `night_front`, `sedan_final_ingame_{day,night}_front_{left,right}_390x844.png` (the roof reads as a tray inside a raised rim). Sheet 02 FRONT/3-4: roof ≈ 0.78 × body width ≈ 1.37 m, and the A-pillars and side glass lean inward from beltline (±0.88) to the roof edge (±0.70). Give the cabin tumblehome: side pane bottom edge x ±0.875 at y 0.88 -> top edge x ±0.70 at y 1.36 (top edge at the roof side face); `Pillar_A` and `Pillar_C` outer face ±0.875 at y 0.88 -> ±0.72 at y 1.38, `Pillar_B` likewise, top caps under the roof edge; `Windshield` bottom ±0.78 -> top ±0.70; `Glass_Rear` bottom ±0.75 -> top ±0.70; keep `Roof` 1.40–1.44 m wide and y 1.36..1.44 so the roof side face meets the pillar/glass top with ledge <= 0.02 m. Also trim the roof front edge from z −0.62 to z −0.52 (windshield top is z −0.48; 0.04 m overhang, not the current 0.14 m visor).
2. **Rear deck open trough + floating plate.** `Trunk` is x ±0.82, y 0.78..0.86, z 1.10..2.12; `Rear_Quarter_L/R` cover only x ±0.84..0.88 to z 2.18; `Rear_Fascia` top is y 0.74 at z 2.18..2.32; tail lamps top out at y 0.745 (z 2.32..2.38); `Rear_Trim` is x ±0.35, y 0.735..0.785, z 2.32..2.36. GLB: 0 paint vertices with y > 0.746 in z 2.18..2.32 (the only paint above y 0.746 in z 2.125..2.315 is `Trunk_Latch` at z 2.11..2.17, x ±0.06). That leaves an open trough z 2.12..2.32 (0.20 m long) × |x| <= 0.84 (1.68 m wide) down to y 0.74, with no face between the trunk-lid rear edge and the tail-lamp panel — the real game's rear chase camera (see `renders/pickup/pickup_real_game_390x844.png`) looks straight into it. Close the deck: extend `Trunk` rear to z 2.32 (top y 0.86, x ±0.82) or add a `Rear_Deck` panel x ±0.82, y 0.74..0.86, z 2.12..2.32 plus `Rear_Quarter` side returns x 0.82..0.88, y 0.74..0.88, z 2.18..2.32, and a rear panel face y 0.745..0.86 at z 2.32 behind the lamps. Mount the plate on that face: `License_Plate_Rear` (0.34 × 0.15 × 0.04) spans z 2.365..2.405, which is 0.045 m behind the fascia face (z 2.32) and meets `Rear_Trim` (z 2.32..2.36, y 0.735..0.785) by only 0.01 m in y and 0.005 m in z; put the plate at z 2.325..2.355 (0.03 thick) touching the fascia/deck face.
3. **Hood sits proud of the fenders.** `Hood` is 1.64 × 0.08 × 1.22 at (0, 0.78, −1.55) -> x ±0.82, y 0.74..0.82, z −2.16..−0.94; `Lower_Body` top is y 0.74 across x ±0.88 (z −2.18..2.18) and `Front_Fascia` top is y 0.74 (y 0.38..0.74, z −2.32..−2.18). Result: a 0.06 m wide × 0.08 m tall fender ledge along both hood sides (z −2.18..−0.94) and an 0.08 m drop from the hood nose to the fascia top, visible in `three_quarter`, `front`, `night_front` and the phone shots (raised hood lid on the body). Sheet 02 FRONT/3-4: hood and fender tops are flush; the hood edge meets the headlamp tops. Add `Front_Fender_L/R` (x 0.82..0.88, y 0.74..0.82, z −2.18..−0.94) or widen `Hood` to x ±0.88 at y 0.74..0.82; raise `Front_Fascia` top from 0.74 to 0.82 (size y 0.43, pos y 0.605) so hood, fender tops and nose are flush; keep the chalk patch on the hood tile.

### P3 — non-blocking notes

1. **Front corner amber gap:** `Turn_Signal_L/R` (0.07 × 0.15 × 0.05 at ±0.80, 0.64, −2.335) span x 0.765..0.835 while `Headlight_L/R` outer edges are at x ±0.68: an 0.085 m sage gap between lamp and corner lens; sheet 02 lenses sit against the headlamp cluster (gap <= 0.02 m).
2. **Glass tile luma:** `Glass_*` tile mean 130.1 (PIL) vs `Lower_Body` 129.0 — the panes are as light as the body; in the opaque standalone viewer the windshield reads light grey-green and the cabin loses its dark window band (in the game/lineup, glass is dark). Darken the `glass` tile base toward `#5F6E6E` (mean ≈ 100–110) while keeping the reflection bar.
3. **Chalk / rust shapes:** chalk patches are nested hard rectangles (hood 0.27–0.73 × 0.22–0.78; roof 0.24–0.76 × 0.26–0.70; trunk 0.30–0.70 × 0.24–0.74) and the rust strip is a full-length bar (v 0.80..1.00, 0.092 m); from the side the sill reads as an orange stripe. Sheet 02 has irregular chalk concentrated on hood/roof/upper doors and rust at the arches/sills/door bottoms. Keep hard edges (gate), vary the patch outlines and break the sill strip at the seams.
4. **Set lineup has no sedan:** `sedan_final_in_set_lineup_day.png` is the 10-cell new-set sheet (pickup, police-cruiser, buildings, props, raiders); `models/README.md` now says so correctly. The sedan-vs-pickup check is `sedan_final_in_audit_lineup_{day,night}.png` (vehicles group), freshly rendered from the GLBs through `renders/set-audit/harness.html` (`shoot_lineups.py`, `lineup_run.log`, 0 errors).
5. **Phone shots are the viewer; no rear render:** `renders/sedan/in_game_viewer.html` is a standalone three.js viewer (opaque glass, no rider, no brake glow); no sedan real-game probe exists yet, and `renders/sedan/render_shots.py` renders front/back/side/three_quarter/night_front only — no rear-3/4 or rear-high shot, which is the view that shows must-fix 2.
6. **`Col` wording:** README and spec say glass and tail-light panes fall in 2 of the 3 bands; GLB `Sedan_Glass` `COLOR_0` has 3 distinct values (0.2747 / 0.6038 / 1.000), `Sedan_TailLight` 2. Fix the wording (or clamp glass to 2 steps).
7. **Stale build log:** `models/sedan/build/build.log` says "clean single-scene blend, 63 parts + ink + root"; the build has 65 parts (`audit.log` meshes=66 = 65 + ink, `build_parts n=65`).
8. **`Axle_Mount_*`** (4 dark blocks at x ±0.65, y 0.33) are still not on sheet 02; harmless behind the wheels.
9. **Tyres carry no ink hull** (vehicle waiver; dark ring painted at v 0.90–0.97 of the tyre tile).
10. **Pre-existing checker notes:** `warnVehicleNodes` is still in base `web/game.js` line 2106; `tools/check_model_spec.py` allows 8 draws / 4 materials for any `vehicle`/`car` spec (cannot enforce 2/3 for non-hook vehicles).
11. **Pickup real-game evidence added** in this branch (see below); no pickup model file changed (382,356 B).

### Pickup real-game check — now proven from committed evidence

- **Committed:** `renders/pickup/pickup_real_game_probe.py` (160 lines: Playwright Chromium SwiftShader, 390x844, clicks `#free-btn`, presses key `4`, drives W/A/S), `renders/pickup/pickup_real_game_probe.log` (509-line JSON), `renders/pickup/pickup_real_game_390x844.png` (390x844 RGB, 214,321 B).
- **Log:** before key 4 `vehType=skate`, `pickupRootVisible=false` (only parked pickups); after key 4 `vehType=pickup`, `rigCat=pickup`, `pickupRootVisible=true`, 4 wheel meshes on `mat_pickup` at `(-0.83, 0.40, -1.78)`, `(0.83, 0.40, -1.78)`, `(-0.83, 0.40, 1.82)`, `(0.83, 0.40, 1.82)` = the pickup GLB node translations; spinZ `0 -> -0.0166 (idle) -> -0.0668 -> -0.2387 -> -0.7762 (brake) -> -0.8002`; steerY FL/FR `-0.132` on left steer, RL/RR `0`; `mat_pickup_glass` transparent `0.38`, `depthWrite=false`; `mat_pickup_taillight` emissive (1, 0.08, 0.03) intensity `0.12 -> 3.5` (braking) `-> 0.12`; 5 rider meshes in the rig (`RiderASlate_Body`, `_Gear_Backpack`, `_Gear_Cap`, `_Gear_Radio`, `_ink`); `titleOpen=false`; `errors=[]`.
- **Screenshot:** real game at 390x844 in play mode — HUD `0 free`, `Pickup 0 mph · 2 fps`, `371 m · Photo spot 9 · 0/40`, minimap, controls, `Free skate: go!` banner; title overlay dismissed; pickup drawn in-game from behind on the road.
- **Code check:** base `web/game.js` line 6492 `if (e.key === '4') setVeh('pickup')`; lines 2011–2018 glass clone `transparent/0.38/depthWrite=false`; lines 2022–2026 + 11613 tail emissive 0.12 / 3.5; lines 1819 + 2051 `GLB_WHEEL_RADIUS.pickup = 0.40`; lines 2075–2078 FL/FR steering. Matches the log.
- **Verdict (one line):** the pickup real-game check is now **proven** for the rig, wheels, glass, brake light and play-mode render; the committed screenshot is from the rear chase camera, so the seated rider through the cleared glass is **not visible** — a front/side retake is needed for visual rider proof.

### Decision log

- 2026-12-19, artifact first: fetched `origin/model/sedan-rebuild` (`01b1c61`, forced update from `ea60639`) and `origin/feat/rogersville-skate-world` (`1dfacbc`), cloned into a temp worktree, parsed the GLB, atlas and decompressed `.blend` before reading renders. Why: claims cannot be trusted without re-measurement. Result: all 10 prior must-fix items confirmed in geometry/atlas/GLB; all worker numbers confirmed.
- 2026-12-19, sheet re-open: re-downloaded `roger-vehicles-ref-sheet.webp` (sha `313d8c90…`), cropped section 02 FRONT / SIDE-L / REAR / 3/4-FRONT L at full resolution. Why: judge the fix against the sheet, not the old build. Result: lamps, plate, seams, chalk/rust and wheel arches now match; cabin taper, hood/fender flush and rear deck edge do not.
- 2026-12-19, adversarial geometry pass: filtered the GLB vertex clouds for the roof/pillar/glass tops, the rear deck strip, the hood shoulder and the plate. Result: `y>1.39 -> |x| <= 0.70` (roof only), 48 paint verts at `y>1.355, |x| 0.77..0.87` (pillar tops outside the roof), 0 paint verts `z 2.18..2.32, y>0.746` (open rear deck), plate z 2.365..2.405 vs fascia 2.32 (0.045 m float). These three are the must-fix items.
- 2026-12-19, play-scale read: viewed front/back/side/three_quarter/night renders, 4x crops of the day and night vehicle lineups (pickup / sedan / suv), and the 390x844 day/night viewer shots. Result: lineups sit together (same ink weight, muted palette, no blend break -> style 2/2); the roof plate inside the raised glass/pillar rim is clearly visible at phone scale (form 0/2).
- 2026-12-19, pickup proof: read `pickup_real_game_probe.py`, the 509-line log and the 390x844 screenshot against the pickup GLB hubs and base `web/game.js` hook lines. Result: real-game mechanics and play-mode render proven; rider through glass not visible from the rear camera -> front/side retake.
- 2026-12-19, score: 2 (gates) + 1 (spec) + 2 (style) + 2 (paint) + 0 (form) = **7/10 FAIL**. Result: FAIL; 3 must-fix items; 11 P3 notes; docs PR opened, no merge.

## Audit: sedan rebuild fix pass 2 (branch `model/sedan-rebuild`, head `5e1a1ba`)

- **Date:** 2026-12-19. **Target:** branch `model/sedan-rebuild`, head `5e1a1bae` (commits `bec9360` rebuild, `45138b9` pass-1 fixes, `5e1a1ba` pass-2 fixes + evidence), rebased on `1f57e86d` (PR #263 doc merge). **Audit branch:** `audit/sedan-rebuild-pass3` off `origin/feat/rogersville-skate-world` (`1f57e86d`); docs only (`docs/critic-new-assets.md`); no model file touched; no push to the base branch; no merge.
- **Skills:** `create-game-assets` (GLB, atlas, `.blend` and spec parsed independently; Drive ref sheet re-downloaded; per-tile luma; chalk/rust tile checks; embedded atlas byte check), `gamedev-craft-visual-readability` (front/back/side/3-4/night, rear 3/4 and rear high phone shots, 390x844 lineups at 2-4x, camera/occlusion read of the cabin), `pstack-agent-direction` (goal first, claim + evidence for every score, adversarial ray/geometry pass, prove by running the real scripts, root cause for the failure).
- **Evidence opened directly:** `models/sedan/sedan.glb` (316,712 B, SHA-256 `7648ca023c836f5cf64a2baeba69bd2239aa0958f1773b9f62f11718dee6370b`) parsed in Python (nodes, primitives, materials, accessors, per-mesh triangles, vertex clouds, backface-culled ray casts); `models/sedan/sedan-paint.png` (1024 px, 10,743 B) with PIL/NumPy per tile; `models/sedan/sedan.blend` (161,109 B, zstd raw 936,002 B: `SCSedan` 1, `SCPickup` 0, `blendermcp` 0, `Sedan_ink`, `Rear_Deck`, `Windshield`, `Rear_Quarter_L`, `Hood_Latch` present); `models/sedan/build/{layout,geometry,paint_atlas,precheck_layout,build_sedan,make_spec}.py`, `build.log`, `audit.log`; `models/specs/sedan.md`, `models/README.md` (sedan + pickup blocks), `models/manifest.json` (sedan 316,712 B; pickup 382,356 B); `renders/sedan/*` (18 files: 5 static renders, 6 phone shots incl. new `rear_left` and `rear_high`, 3 lineups, viewer, logs, scripts); `models/pickup/pickup.glb` (382,356 B, SHA-256 `4d8a6c107a11e3d4dea8959b73e2aa5a013d7810ca9b63fbd98adf8a3189080a`), `models/pickup/build/{layout,precheck_layout,make_spec,paint_atlas}.py`, `models/specs/pickup.md`, `renders/pickup/pickup_rider_front_probe.{py,log}` and `pickup_rider_front_390x844.png`; Drive `roger-vehicles-ref-sheet.webp` (`1dEnG…`, sha `313d8c90c256b71c805f53ff9204eb0210fe4275fa2a3c661d36b0993fe20b64`), section 02 SEDAN crops FRONT / SIDE-L / REAR / 3/4-FRONT L; base `web/game.js` lines 2011-2018 (glass tint), 1831-1838 (`GLB_RIDER_OFFSET`), 2073-2078 (wheels).
- **Re-ran in the target worktree:** `python3 models/sedan/build/precheck_layout.py` -> `PRECHECK_OK` (GLB 316,712 B sha `7648ca02…`, materials=4 draws=8 meshes=8 nodes=9, paint=3,184 ink=1,728 total=4,912, nodes paint=1,680 glass=72 tail=24 wheels=352 each, body bounds x -0.925..0.925 y 0.000..1.440 z -2.450..2.450, ink x -0.939..0.939 y 0.000..1.454 z -2.464..2.463); `python3 tools/check_model_spec.py models/specs/sedan.md` -> `PASS sedan`; full repo `57/57 specs pass`.
- **Not verified:** Blender was not run (no Blender in the sandbox): `audit.log` 11/11 is the worker's log; my GLB parse matches its numbers (4,912 tris, 66 parts, 67 meshes in the blend, 4 materials, 316,712 B, bounds). The real game was not run here for the sedan (the phone shots are the standalone `renders/sedan/in_game_viewer.html`); the pickup rider-front probe was read, not re-run; `web/game.js` glass/rider lines were read.
- **Worker numbers checked — all confirmed:** bytes/sha; 3,184 paint (1,680 Paint + 4×352 wheels + 72 Glass + 24 TailLight) + 1,728 ink = 4,912 tris; 8 draws / 4 mats / 8 meshes / 9 nodes (only `Sedan_Root` empty; `wheel_FL/FR/RL/RR` real meshes at ±0.80, 0.33, ±1.35); 66 parts / 54 hull / 4 detail / 8 wheel rows; ink `#2A1C14`, roughness 1.0, specular 0, single-sided, no `COLOR_0`, 0.014 m, `build.log` `INK src_verts=972 src_tris=1728 -> verts=972 tris=1728 maxdisp=0.0350 clamped=14 grounded=0 dropped_inner=886`, `build.log` now says `66 parts + ink + root`; atlas PIL min 50 (50.38), Rec.709 min 49.76, mean 107.62, 80-160 82.94%, <80 7.01%, >160 10.04%, darkest `Tyre_FL` 90.39, brightest `Headlight_R` 187.78, sage tiles 129.6-133.0, all 6 glass tiles 104.94, 66 tiles, used height 810, embedded PNG byte-identical to repo PNG; `Col` 3 steps on `Sedan_Paint`, `Sedan_Glass`, 4 wheels and 2 on `Sedan_TailLight` (measured 3/3/3/3/3/3 and 2 distinct values); painted mats roughness 0.95, metallic 0, `KHR_materials_specular` 0.2, doubleSided false. Lineups: `sedan_final_in_audit_lineup_{day,night}.png` differ from the pickup audit lineups only in the sedan cell (day 2,893 px / night 2,834 px, bbox x 86..259, y 12..104); the set lineup still has no sedan (`sedan_final_in_set_lineup_day.png` vs pickup copy: 180 px noise).

### The 3 previous must-fix items — all 3 PASS

1. **Greenhouse tumblehome — PASS.** GLB vertex cloud: roof (paint y>1.39, 86 verts) spans x ±0.7000, y 1.3914..1.4400, z -0.5200..0.7200; windshield top (glass y>1.37, z<-0.4) x ±0.7000 at y 1.3800, bottom x ±0.7800 at y 0.8800; rear glass top x ±0.7000 at y 1.3800, bottom x ±0.7500; side panes bottom outer |x| 0.8750 at y 0.88, top outer |x| 0.7000 at y 1.36; 6 pillar outer faces reach |x| 0.7200 at y 1.3800 -> step under the roof edge = **0.020 m** (limit ≤ 0.02 m). Roof front z -0.52 (0.04 m over windshield top -0.48). Front/side/back/3-4 renders and the rear-high phone shot show no roof tray (roof chamfer meets the glass top at |x| 0.70; pillars 0.02 m inside).
2. **Closed rear deck + plate — PASS.** `Rear_Deck` 1.64 × 0.12 × 0.20 at (0, 0.80, 2.22): top y=0.86 verts x ±0.82, z 2.12..2.32; `Rear_Quarter_L/R` z 1.10..2.32; GLB paint verts with y>0.746 in z 2.18..2.32 = **30** (y 0.75..0.88, |x| ≤ 0.88); paint verts in z 2.12..2.32 y>0.746 = 42; rear face plane z=2.32 has 14 paint triangles, 31/36 sampled points covered — the 5 misses are only y 0.87 between the quarter caps (deck top 0.86, quarter top 0.88, air above the deck, no hole); rear face paint verts y 0.42..0.88, |x| ≤ 0.88; `License_Plate_Rear` x ±0.17, y 0.585..0.735, **z 2.3200..2.3600**, 0 gap against the z 2.32 rear face; `Rear_Trim` y 0.75..0.80, z 2.32..2.36; tail lamps x ±0.82, y 0.595..0.745, z 2.32..2.38. Rear-left and rear-high phone shots show a closed deck.
3. **Hood flush with fenders and nose — PASS.** `Hood` x ±0.880, y 0.740..0.820, z -2.160..-0.940; hood top plane y=0.82 sampled 20/20 points (x ±0.84, z -2.14..-1.0); `Front_Fascia` y 0.39..0.82, top plane y=0.82 sampled 15/15 points (z -2.29..-2.21); lower-body sides at y 0.74 are x ±0.88 and the hood side face rises 0.74..0.82 at the same x ±0.88 (0.02 chamfer, no horizontal ledge); the only paint above y 0.821 in the hood/fascia box is `Hood_Latch` (x ±0.06, y 0.84..0.85, z -2.09..-2.03) and the `Cowl` behind the hood (y up to 0.90, z -1.00..-0.86). Front/3-4 renders show the hood/fender/nose flush.

### Remaining P3 claims from the last audit — verified fixed

- Corner amber gap: headlamp x 0.42..0.68, `Turn_Signal_L/R` x 0.695..0.765 -> **0.015 m** gap. Glass tiles mean **104.94** (all 6; was 130.1) vs body tile 132.38. Chalk: irregular polygons in `paint_atlas.py` (body band + hood/roof/trunk/quarters/deck); rust sill = **4** hard-edged runs at u 0.025..0.256, 0.356..0.487, 0.550..0.669, 0.750..0.825 with gaps at the 3 door seams (u 0.284 / 0.507 / 0.711). `Col` wording in spec/README matches the GLB. 66 parts / 54 hull matches layout and `audit.log` (meshes=67: body 66 + ink 1). New rear 3/4 (`rear_left`) and rear high phone shots exist, 390x844, logged in `in_game_run.log`.

### NEW MUST-FIX (blocking): opaque ink hull over all 6 glass panes (same defect as the pickup)

- **Root cause:** `models/sedan/build/layout.py` line 249: `HULL_PARTS = [p[0] for p in PARTS if p[1] not in WHEEL_MESHES and not p[7].get("detail", False)]` includes every `Glass` part: `Windshield`, `Glass_Rear`, `Glass_Side_FL`, `Glass_Side_FR`, `Glass_Side_RL`, `Glass_Side_RR` = **6 hull rows, 6 × 12 = 72 ink tris** of the 1,728 (the spec hull manifest lists all 6). Each 0.04-0.06 m pane gets a closed 0.014 m-expanded ink box; the ink material is single-sided (`doubleSided: false`), so the near face is culled and the **far face points at the camera**. In the GLB the glass is opaque (alpha 1), so static renders hide it; in the game `web/game.js` lines 2011-2018 clone any material whose name contains `glass` to `transparent = true, opacity = 0.38, depthWrite = false` (`mat_sedan_glass` matches), so the clear glass shows the opaque ink plane behind it: **every window is an opaque black slab**.
- **Measured from the committed GLB (backface-culled ray casts, front-facing hits only):**
  - front straight (0, 1.6, -6.0) -> cabin (0, 1.15, 0): glass hit 5.368 m; opaque ink hit 5.440 m = **0.072 m behind the glass front face** (= 0.06 pane + 0.014 ink); the hit triangle spans x -0.718..0.794, y 0.866..1.392, z -0.873..-0.394 = the `Windshield` ink shell (pane box x ±0.78, y 0.88..1.38, z -0.94..-0.42, +0.014).
  - front-left 3/4 (-3.2, 2.0, -6.2) -> driver head (-0.38, 1.15, -0.1): ink 6.267 m vs glass 6.192 (0.075 m).
  - side left (-5.5, 1.6, -0.3) -> driver head: ink 4.811 m vs glass 4.758 (0.053 m = 0.04 + 0.014).
  - rear (0, 1.6, 5.5) -> cabin: ink 4.649 m vs glass 4.577 (0.072 m), hit triangle z 0.758..1.092 = `Glass_Rear` ink shell.
  - Interior grid (60 points, x ±0.45, y 1.00..1.28, z -0.35..0.65): first visible blocker is glass-ink for **60/60** front straight, **60/60** rear, **57/60** side left (3 paint), **45/60** front-left 3/4 (11 paint, 4 other ink); **0 clear from any camera**. The sedan has no interior geometry (spec: no seats/dashboard); a seated rider at `GLB_RIDER_OFFSET.car = [-0.35, 0.02, -0.35]` sits in the cabin volume z -0.90..0.92, y 0.88..1.35, so no interior or seated figure would be visible. The spec/README claim "seated driver visible through tinted glazing" is false.
- **Pickup confirms the same failure in the real game:** `renders/pickup/pickup_rider_front_probe.log` (real `web/game.js`, 390x844, front-left 3/4 camera) shows `Pickup_ink` hits to the rider body at 5.087-5.373 m vs `Pickup_Glass` at 5.103-5.391 m (16 mm apart); the committed `pickup_rider_front_390x844.png` shows solid black windshield and side panes with no rider. The probe's ray test does not cull backfaces; the visible blocker is the far face of the glass ink shell, which my culling test identifies on the sedan.
- **Exact fix (sedan):** drop the 6 glass panes from the hull shell. In `models/sedan/build/layout.py` line 249 change to `HULL_PARTS = [p[0] for p in PARTS if p[1] not in WHEEL_MESHES and p[1] != "Glass" and not p[7].get("detail", False)]`. Parts removed from the hull: `Windshield`, `Glass_Rear`, `Glass_Side_FL`, `Glass_Side_FR`, `Glass_Side_RL`, `Glass_Side_RR` (keep `Tail_Light_L/R`: the opaque lamp mesh hides their hull far face and keeps the lamp ink rim; keep the 4 detail parts). **Resulting counts: hull rows 54 -> 48; ink tris 1,728 -> 1,656 (-72); paint 3,184 unchanged; total 4,912 -> 4,840; 66 rows unchanged.** Update `models/sedan/build/precheck_layout.py` (`EXPECT_HULL_PARTS = 48`, `EXPECT_INK = 1656`), `models/sedan/build/make_spec.py` (asserts 54/1,728 -> 48/1,656), rebuild the ink shell live in Blender (re-read `build.log` `maxdisp/clamped` — the 14 clamped verts were on the glass slabs; expect a lower clamp count), regenerate `models/specs/sedan.md` (Ink paragraph, hull manifest list without the 6 glass names, "66 parts / 54 hull" -> "48 hull", done-when ink 1,656 / total 4,840) and `models/README.md` (54 -> 48, 1,728 -> 1,656, 4,912 -> 4,840, new GLB bytes/SHA), refresh `models/manifest.json`, re-render the shots. Window frame outline stays: roof, pillars, beltline and cowl are still hulled and border every pane; the 6 panes are inset, so no outer silhouette is lost. Then take a real-game front/side 390x844 retake to prove the rider shows through the glass.

### Pickup fix list (already merged, scored 9/10 template — cheap and safe)

- **Measured from the merged `models/pickup/pickup.glb` (382,356 B, SHA-256 `4d8a6c107a11e3d4dea8959b73e2aa5a013d7810ca9b63fbd98adf8a3189080a`):** `Pickup_ink` 2,200 tris over 63 hull rows; the 4 glass rows are in `HULL_PARTS` (`models/pickup/build/layout.py` line 249, same expression as the sedan): `Windshield` 12 + `Glass_Rear` 24 + `Glass_Side_L` 24 + `Glass_Side_R` 24 = **84 ink tris**. From a front-left 3/4 camera, 19/27 cab interior test points are blocked by glass-ink (6 paint, 2 other ink); the rider-front probe screenshot shows black windows and no rider.
- **Exact fix:** in `models/pickup/build/layout.py` line 249 use the same exclusion `p[1] != "Glass"` -> drop `Windshield`, `Glass_Rear`, `Glass_Side_L`, `Glass_Side_R` from the hull. **Counts: hull rows 63 -> 59; ink tris 2,200 -> 2,116 (-84); paint 3,756 unchanged; total 5,956 -> 5,872; 74 rows unchanged.** Update `models/pickup/build/precheck_layout.py` (`EXPECT_HULL_PARTS = 59`, `EXPECT_INK = 2116`), `models/pickup/build/make_spec.py` lines 88-89 (asserts 2,116 / 59; the rest of the spec text is templated from `n_hull`/`ink_tris`), rebuild `pickup.blend` + `pickup.glb` live in Blender (re-read `build.log`/`audit.log`), regenerate `models/specs/pickup.md` and the pickup block in `models/README.md` (63 -> 59, 2,200 -> 2,116, 5,956 -> 5,872; drop the 4 glass names from the hull manifest; new GLB bytes/SHA in manifest/spec/README), re-render `renders/pickup/*` and the pickup audit lineups. No `web/` file and no other model changes.
- **Does removing the 4 glass parts break the ink outline that passed the gates? No.** Gates stay pass on the numbers: ink 2,116 <= cap; paint + ink 5,872 <= 12,000; 4 materials / 8 draws / 9 nodes unchanged; ink `#2A1C14`, 0.014 m, single-sided, no `COLOR_0`, UVs zeroed unchanged; R01-R11 unaffected (R06 total tris drops by 84, R09 unchanged); `precheck_layout.py` passes with the two constants updated. Outline: the 4 glass shells are inset pane slabs; every hull row that carries the pickup silhouette stays hulled (Lower_Body, Front_Clip, Hood, bed sides, Tailgate, Cab_Roof, Cab_Back, Cab_Side_L/R, Pillar_A_L/R, Belt_Trim_L/R, mirrors, bumpers and the rest = 59 hull rows). In the committed `pickup_final_side.png` / `_front.png` the side window carries **no** ink border from the glass hull in a straight-on view (the glass tile itself, mean 131.35, gives the window read; the glass hull's thin 0.014 m rim only shows at oblique edges). The visible change is only that the black pane box is gone and the rider shows through the clear glass. No atlas change is needed; optional: add a 2 px dark frame in the 3 glass tile styles (`models/pickup/build/paint_atlas.py` line 219, keep tile p10 >= 40) if the window edge reads weak at 390 px. Risk: low, 84 of 2,200 ink tris removed, no part moves.

### Hard gates (measured from the pushed GLB and atlas)

| Gate | Limit | Measured | Result |
|---|---|---|---|
| Paint tris | <= 6,000 | 3,184 (`Sedan_Paint` 1,680 + `Sedan_Glass` 72 + `Sedan_TailLight` 24 + 4 × 352 wheels) | PASS |
| Total tris | <= 12,000 (class car) | 3,184 + 1,728 (`Sedan_ink`) = 4,912 | PASS |
| Draws / materials | 8 / 4 under vehicle hook waiver | 8 draws, 4 materials (`ink`, `mat_sedan`, `mat_sedan_glass`, `mat_sedan_taillight`) | PASS |
| Nodes | 9, only root empty | 9; `Sedan_Root` + 8 meshes; `wheel_FL/FR/RL/RR` real meshes at the hub origins | PASS |
| GLB size / plain | <= 1,536 KB, no Draco/meshopt | 316,712 B; only `KHR_materials_specular`; 1 embedded image = repo PNG | PASS |
| Atlas | 1024 px, luma floors, band share | 1024, 10,743 B; PIL min 50.38, Rec min 49.76, mean 107.62, 82.94% / 7.01% / 10.04%; darkest tile 90.39; sage 129.6-133.0 | PASS |
| Ink material | `#2A1C14`, 0.014 m, 1 shell, single-sided | pass; 1,728 tris; expansion 0.0350 m max, 14 clamped, 0 grounded | PASS |
| Spec / audit logs | rules + checker | `check_model_spec.py` PASS, repo 57/57; `audit.log` 11/11 (worker log, not re-run); `precheck_layout.py` PRECHECK_OK | PASS |

### Score

| Part | Score | Note |
|---|---:|---|
| Hard gates | 2/2 | All pass, measured from the pushed GLB and atlas. |
| Spec match | 1/2 | Geometry rows match the GLB, but the spec/README claim "seated driver visible through tinted glazing" is false and the hull manifest lists the 6 glass panes as hull parts (the cause of the opaque windows). |
| Style / ink | 2/2 | Matches Drive section 02 SEDAN (tumblehome, closed deck, flush hood, lamps, seams, chalk/rust); shares the pickup ink weight and muted palette in the audit lineups; ink material clean. The ink-over-glass blocker is scored under form/spec. |
| Paint / atlas | 2/2 | All paint P3 notes fixed; atlas stats, per-tile luma, hard bands, irregular chalk, 4 rust blocks, embedded = repo PNG. |
| Form | 0/2 | New must-fix: all 6 glass panes sit behind an opaque ink shell; 0/60 interior points visible from front, rear and side; in game every window is a black slab and the rider cannot be seen. |
| **Total** | **7/10** | **FAIL** (8 or more is PASS). |

### Decision log

- 2026-12-19, artifact first: fetched `origin/model/sedan-rebuild` (`5e1a1ba`, forced update over `01b1c61`) and `origin/feat/rogersville-skate-world` (`1f57e86d`), created a temp worktree, parsed the GLB, atlas, blend and builders before reading renders. Why: claims cannot be trusted without re-measurement. Result: all worker numbers confirmed; all 3 previous must-fix items measured fixed.
- 2026-12-19, sheet re-open: re-downloaded `roger-vehicles-ref-sheet.webp` (sha `313d8c90…`), cropped section 02 FRONT / SIDE-L / REAR / 3/4-FRONT L at full resolution. Why: judge the fixed shape against the sheet. Result: greenhouse taper, rear deck/plate and hood/fender/nose now match; no new sheet mismatch.
- 2026-12-19, adversarial geometry pass: filtered the GLB vertex clouds for roof/pillar/glass tops, deck/plate/rear face, hood/fascia tops; sampled planes (rear face 31/36, the 5 misses only above the deck top at y 0.87; hood top 20/20; fascia top 15/15); measured rust runs in the Lower_Body tile; diffed lineups against pickup. Result: 3 prior items pass; paint P3 notes fixed.
- 2026-12-19, glass/ink pass: parsed `Sedan_ink` and `Pickup_ink` triangles and ran backface-culled ray casts from front, 3/4, side and rear cameras to 60 interior grid points. Why: the worker's pickup finding may apply to the sedan. Result: every sedan glass pane has a front-facing ink plane 0.053-0.075 m behind its outer face; 0 interior points visible; both models share the root cause `layout.py` line 249 `HULL_PARTS` (all non-wheel, non-detail parts, including `Glass`).
- 2026-12-19, pickup probe read: read `pickup_rider_front_probe.py/.log` and the 390x844 screenshot; read `web/game.js` lines 2011-2018 (glass transparent 0.38 for any `glass` material) and `GLB_RIDER_OFFSET`. Result: real-game screenshot shows black panes and no rider; the hidden-ink rider claim in the README has no committed hidden-ink shot.
- 2026-12-19, score: 2 (gates) + 1 (spec) + 2 (style) + 2 (paint) + 0 (form) = **7/10 FAIL**. Result: FAIL; 1 must-fix (glass panes in the ink hull, exact fix + counts); pickup fix section added; docs PR opened, no merge.

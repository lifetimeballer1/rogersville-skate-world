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

## Audit: floodlight (build pass 2)

Fixed head `15c8841` (PR #97); pass 1 was 6/10 FAIL. Verifier report: `verify/prop-floodlight-fix1` (2026-12-17, 18 shots, base `416a307`).

**Round 2 verdict: 7/10 FAIL.** The four pass-1 P1s are closed in the file and the 390x844 render, but the fixed head fails the repo spec checker hard gate (`Yoke_Neck` is now fully inside `Mast_Upper`), which pass 1 did not have.

- **Cheap hard gates:** 182,392 B, SHA-256 `33e54609…` = manifest; 956 + 956 = 1,912 tris; 2 draws / 2 materials; 3 nodes (2 mesh + 1 empty); atlas 1024 RGB min luma **40.36**, 0 px <30/40; ink growth max 12.6 mm; bounds x ±0.30, y 0..4.00, z ±0.30. **Spec checker FAIL 0/1:** hidden part `Yoke_Neck` fully inside `Mast_Upper` AABB (100% hidden; 32/32 own rays).
- **P0-1 evidence — closed** by the fix1 verifier report (18 shots, live gameplay 3,142 px, +2 calls / +1,912 tris).
- **P1-1 atlas luma — closed** (40.36 min, 0 px <40; pass 1 149 px <20, min 16.93 Cable). **P1-2 UV — closed** (0 zero-area tris, cylinder u-along-axis 0.000 px on Cable/Collar/Mast parts; pass 1 28 zero-area, u from x). **P1-3 same-facing coplanar — closed** (0.0 mm²; pass 1 17,750.1 mm²). **P1-4 float/contact — closed** (cases/lenses/visors/cable seated; pass 1 5/15 mm floats and cable clips).
- **New / still open (top items):** 1) spec checker fails — remove `Yoke_Neck` or make it visible, keep the yoke bar touching the mast; 2) spec Done-when boxes still unchecked (P2); 3) cable was checked by geometry only, not visually (back side unlit) — do not treat P1-4 cable as render-proven; 4) UV texel density 255..1,525 px/m (0.66..3.9 mm/px), README "one mm/px" claim not met (P2).

## Audit: sandbag-stack (build pass 2)

Fixed head `ba2963c` (PR #98); pass 1 was 7/10 FAIL. Verifier report: `verify/prop-sandbag-stack-fix1` (2026-12-17, 19 shots).

**Round 2 verdict: 7/10 FAIL.** The pass-1 aligned-grid/gap blocker is fixed and the file/spec/tests pass, but the new running-bond overlap creates exposed same-facing coplanar on the top course (visible z-fighting strips) and a 20 mm bag overlap.

- **Cheap hard gates:** 266,356 B, SHA-256 `451b573d…` = manifest; 1,416 + 1,416 = 2,832 tris; 2 draws / 2 materials; 3 nodes (2 mesh + 1 empty); atlas min **53.97** (0 px <30/40); ink growth 11.5 mm; bounds 1.20 x 0.61 x 0.48 m seated at y 0; spec checker PASS 1/1.
- **P0-1 evidence — closed** by the fix1 verifier report (19 shots; gameplay 3,478 px, +2 calls / +2,832 tris).
- **P1-1 shapes/gaps — closed in form** (non-grid running-bond bag layout, slumps/ties read; verifier accepts the pass-1 shape/gap blocker fixed) **but replaced by a new defect:** `Bag_3_1`/`Bag_3_2`/`Bag_3_3`/`Bag_3_4` top faces share y = 0.48 → **7,815.3 mm² same-facing coplanar** (3,943.6 + 3,871.7) seen as z-fighting strips in `day-seam-top-front` / `day-seam-top-back`; top course bags also overlap **20 mm**.
- **New / still open (top items):** 1) offset the four top-course bag tops/overlap (stagger the y or trim the 20 mm overlap) so the exposed same-facing coplanar is 0; 2) seam stills show the z-fighting at this head — re-verify after the offset; 3) spec Done-when boxes unchecked; docs luma floor note says "55 or more" while measured min is 53.97 (P2).

## Audit: wood-crate (build pass 2)

Fixed head `66ed20d` (PR #99); pass 1 was 6/10 FAIL. Verifier report: `verify/prop-wood-crate-fix1` (2026-12-17, 18 shots).

**Round 2 verdict: 7/10 FAIL.** The loose frame is fixed and the coplanar area is cut from 68,362 to 10,560 mm², but the atlas luma floor 40 hard gate still fails (3,106 px at 39.03) and the 4 hidden batten/rail coplanar faces remain.

- **Cheap hard gates:** 238,460 B, SHA-256 `bb3eecd3…` = manifest; 1,284 + 1,284 = 2,568 tris; 2 draws / 2 materials; 3 nodes; **atlas min 39.03, 3,106 px <40** (0 px <30; luma floor 40 is the shared fix-pass hard gate); ink growth 12.1 mm; bounds 0.80 m cube seated at y 0; spec checker PASS 1/1.
- **P0-1 evidence — closed** by the fix1 verifier report (18 shots, live cost +2 draws / +2,568 tris).
- **P1-1 same-facing coplanar — improved, NOT zero:** 68,362.0 mm² in 14 pairs → **10,560.0 mm² in 4 groups** (`Batten_FL/FR/BL/BR` inner faces vs `Rail_TF/TB` inner faces at z ±0.330), hidden inside the closed crate; pass 1 graded any same-facing coplanar as a blocker. **P1-2 loose frame — closed** (slats seated on rails, gaps 0, 3 floor boards added, AABB error 0.0000 on 34 parts; render reads clean day/night).
- **New / still open (top items):** 1) luma floor 40 fails under the verifier's Rec.709 luma (3,106 px, min 39.03) — lift the 4 Batten tiles; the builder's Rec.601 lifter passes at 40.13 but the verifier gate does not; 2) offset the 4 hidden batten/rail coplanar faces; 3) spec Done-when boxes unchecked and README line "one mm/px" is false (measured 120..248 px/m, median 194) (P2).

## Audit: steel-drum (build pass 2)

Fixed head `b430411` (PR #101); pass 1 was 6/10 FAIL. Verifier report: `verify/prop-steel-drum-fix1` (2026-12-17, 19 shots) — **PASS**.

**Round 2 verdict: 8/10 PASS.** All four pass-1 P1s are closed in the file and the real 390x844 render on base `5447304`.

- **Cheap hard gates:** 165,100 B, SHA-256 `7bbc462c…` = manifest; 956 + 956 = 1,912 tris; 2 draws / 2 materials; 3 nodes; atlas min **40.30**, 0 px <30/40; ink growth 11.4 mm; bounds x ±0.29, y 0..0.93, z ±0.29; spec checker PASS 1/1.
- **P0-1 evidence — closed** by the fix1 verifier report (19 shots, live cost +2 calls / +1,912 tris).
- **P1-1 atlas near-black — closed** (min 12.00 / 597 px <20 → 40.30, 0 px <20/24/30/36/40). **P1-2 UV — closed** (cylindrical mapping on all 6 turned parts, u-around residual 0.000 px, 0 zero-area/out-of-tile, UV area 52.9%). **P1-3 coplanar — closed** (y = 0.90 overlaps gone; only a new hidden 121.5 mm² pair under the rim). **P1-4 bung/handles/plate — closed** (raised bung/handles inside r 0.248; label seated between hoops, no clipping; pass 1 86.4/78.8% hidden, overhang 0.2715, 10 mm float, 5 mm poke, 4 mm back edge).
- **Non-blocking follow-ups:** trim `Label_Plate` top 12 mm to remove the hidden 121.5 mm² coplanar pair; tick spec Done-when boxes; lift the Lid tile slightly above 40.30 (margin 0.30); README "one mm/px" is not claimed/met (median 329 px/m).

## Audit: tarped-crate (build pass 2)

Fixed head `6769957` (PR #103); pass 1 was 6/10 FAIL. **No fix1 verifier report, no qa-log entry, 0 screenshots** for this head; only the old pre-fix verifier branch exists.

**Round 2 verdict: 6/10 FAIL.** UV mapping is visibly fixed on the file, but the fixed head misses the shared luma floor 40 and nothing on the geometry P1 list is verified on this head.

- **Cheap hard gates:** 194,152 B, SHA-256 `276efb90…` = manifest; 988 + 988 = 1,976 tris; 2 draws / 2 materials; 3 nodes; **atlas min 39.03, 1,100 px <40** (0 px <30); ink growth 11.9 mm; bounds 1.00 x 0.80 x 0.86 m, y 0..0.86; spec checker PASS 1/1.
- **P0-1 evidence — still open** (no verifier report, no in-game/render shot from this head).
- **P1-1 UV squeeze/repeat — closed on file scan** (own triangle edge-ratio scan: median 1.00, max 1.4x, 0 tris >10x; pass 1 ridge/top 8–13x, repeats 2.6–4x). **P1-2 same-facing coplanar — unconfirmed / treat as still open** (pass 1 7,965.1 mm², 2,121.6 exposed; no verifier ray/coplanar test). **P1-3 tarp float/battens/hem/flap/ropes — unconfirmed / still open** (pass 1 tarp floats 4/40 mm, battens 72.9% buried, hem short, flap asymmetric, ropes straight; no render or measured report).
- **Top open items:** 1) luma floor 40 misses (min 39.03; lift tiles under Rec.709 as well as Rec.601); 2) verifier report + 390x844 day/night renders missing for this head (P0 evidence); 3) re-measure the exposed coplanar and tarp/batten/rope contacts; 4) spec Done-when boxes unchecked.

## Audit: board-stack (build pass 2)

Fixed head `f251433` (PR #105); pass 1 was 6/10 FAIL. **No fix1 verifier report, no qa-log entry, 0 screenshots** for this head.

**Round 2 verdict: 6/10 FAIL.** UV is fixed on the file, but the luma floor 40 still fails and the exposed coplanar / silhouette P1s are unverified on this head.

- **Cheap hard gates:** 170,100 B, SHA-256 `ee68ebfb…` = manifest; 960 + 960 = 1,920 tris; 2 draws / 2 materials; 3 nodes; **atlas min 39.03, 2,627 px <40** (0 px <30/20); ink growth 11.3 mm; bounds 1.60 x 0.60 x 0.70 m, seated at y 0; spec checker PASS 1/1.
- **P0-1 evidence — still open** (no verifier report or renders for this head).
- **P1-1 near-black pixels — partly fixed, floor still open:** pass 1 292 px <20 min 17.06 Bearer_A/B and 6,341 px <24; now 0 px <20/30 but **2,627 px <40, min 39.03**. **P1-2 UV squeeze — closed on file scan** (median 1.00, max 1.2x, 0 >10x; pass 1 12x/36x and rotated bearer tops not visually checked). **P1-3 coplanar — unconfirmed / still open** (pass 1 56,400 mm², 54,000 exposed). **P1-4 shape — unconfirmed / still open** (pass 1 six identical 1.60 m planks, 56 mm sheet slot, loose board through Bearer_A, hidden rim bottoms; no measured report or render).
- **Top open items:** 1) luma floor 40 fails (min 39.03); 2) no verifier report/screenshot on fixed head (P0 evidence); 3) exposed coplanar and board-shape P1s unverified; 4) rotate bearer-top UV orientation check and tick spec Done-when boxes.

## Audit: planter-box (build pass 2)

Fixed head `3077207` (PR #107); pass 1 was 6/10 FAIL. **No fix1 verifier report, no qa-log entry, 0 screenshots** for this head.

**Round 2 verdict: 6/10 FAIL.** UV stretch is fixed on the file, but luma floor 40 fails and the visible coplanar and shrub-contact P1s are unverified.

- **Cheap hard gates:** 210,088 B, SHA-256 `a83b7b27…` = manifest; 992 + 992 = 1,984 tris; 2 draws / 2 materials; 3 nodes; **atlas min 39.03, 770 px <40** (0 px <30); ink growth 19.4 mm; bounds 0.90 x 0.60 x 0.62 m, seated at y 0; spec checker PASS 1/1.
- **P0-1 evidence — still open** (no verifier report or renders for this head).
- **P1-1 UV stretch — closed on file scan** (median 1.00, max 1.7x, 0 >10x; pass 1 lid 22.5x). **P1-2 visible same-facing coplanar — unconfirmed / still open** (pass 1 79,920 mm² visible ends/rims + 6,600 hidden; no verifier test). **P1-3 shrub bases/stems — unconfirmed / still open** (pass 1 bases buried/floating 20 mm, stems clear 0.5–1.2 mm; no render or measured report).
- **Top open items:** 1) luma floor 40 fails (min 39.03); 2) verifier report + day/night renders missing (P0 evidence); 3) exposed same-facing coplanar 79,920 mm² not re-measured; 4) shrub bases/stems contact not re-measured; 5) spec Done-when boxes unchecked.

## Audit: garden-plot (build pass 2)

Fixed head `b09c321` (PR #109, supersedes `de97199`; both on branch); pass 1 was 6/10 FAIL. The 8 `base-garden-plot-batch-*` screenshots are from the earlier batch head, **not this fix head**; no fix1 verifier report or qa-log entry.

**Round 2 verdict: 6/10 FAIL.** UV is fixed on the file and the corner near-black pixels are lifted, but the luma floor 40 misses and the stake/soil/can shape list is unverified on this head.

- **Cheap hard gates:** 265,752 B, SHA-256 `6da81031…` = manifest; 1,460 + 1,460 = 2,920 tris; 2 draws / 2 materials; 3 nodes; **atlas min 39.62, 15,348 px <40** (0 px <30/20); ink growth 13.9 mm; bounds 2.90 x 1.20 x 0.95 m; spec checker PASS 1/1.
- **P0-1 evidence — still open** for this head (only pre-fix batch shots exist; no verifier report, no in-game shot from `b09c321`).
- **P1-1 near-black corner posts — partly fixed, floor still open:** pass 1 801 px <20 min 16.92; now 0 px <20/30 but **15,348 px <40, min 39.62**. **P1-2 box UV — closed on file scan** (median 1.00, max 1.5x, 0 >10x; pass 1 29.3x frames / 23.5x soil). **P1-3 stakes far from tomatoes, solid can handle, spout 10 mm short, flat soil — unconfirmed / still open** (builder fix notes claim stakes in tomato masses, recessed soil, can handle posts; no verifier or render on this head).
- **Top open items:** 1) luma floor 40 fails (min 39.62, 15,348 px); 2) verifier report + fresh 390x844 renders for `b09c321` (P0 evidence; old batch shots superseded); 3) verify P1-3 stake/can/spout/soil fixes visually; 4) spec Done-when boxes unchecked.

## Audit: workbench-crafting (build pass 2)

Fixed head `6b89b73` (PR #111, supersedes `37a1214`; adds the lamp-joint hull-manifest row); pass 1 was 5/10 FAIL. **No fix1 verifier report, no qa-log entry, 0 screenshots** for this head.

**Round 2 verdict: 6/10 FAIL.** UV is fixed and the spec checker passes, but luma floor 40 misses and the coplanar/float/hull fixes are unverified on this head.

- **Cheap hard gates:** 270,016 B, SHA-256 `27eea924…` = manifest; 1,544 + 1,544 = 3,088 tris; 2 draws / 2 materials; 3 nodes; **atlas min 39.69, 3,050 px <40** (0 px <30); ink growth 15.9 mm (pass 1 16.29 mm — unchanged); bounds 1.80 x 0.85 x 2.00 m seated at y 0; spec checker PASS 1/1.
- **P0-1 evidence — still open** (no verifier report or renders for this head).
- **P1-1 visible coplanar — unconfirmed / treat as still open** (pass 1 0.01920 m² `Bench_Top` x `Skateboard` at x = 0.900; builder note moves the deck to the ground at x 0.85..0.89, no verifier ray test). **P1-2 box UV — closed on file scan** (median 1.00, max 1.5x, 0 >10x, down from 22.5x/20x/14.2x; pegboard hole pitch not re-measured). **P1-3 tools float/pegs/shelf/skateboard through 8 parts — unconfirmed / still open** (builder notes claim tools flush on pegboard, shelf spans z ±0.30, skateboard on ground touching Leg_BR; no render/measured report; pass 1 floats 5–15 mm, 52/160 hidden tris). **P1-4 hull — unconfirmed** (pass 1 Screwdriver 6x13, Wrench_1 15, Pliers 19 mm; builder claims ≥32 mm cross-sections, no independent measure).
- **Top open items:** 1) luma floor 40 fails (min 39.69); 2) verifier report + renders missing (P0 evidence); 3) confirm the 0.01920 m² coplanar is gone and tools/skateboard no longer intersect; 4) confirm tool hull minimum dimensions now ≥20 mm; 5) spec Done-when boxes unchecked.

## Audit: raider-night (build pass 2)

Fixed head `6e6e435` (PR #91); pass 1 was 7/10 FAIL. Only the old pre-fix `verify/raider-night` report exists; **no fix-head verifier report, qa-log entry or render**.

**Round 2 verdict: 6/10 FAIL.** The shape/animation fix notes address the pass-1 list and the 5-draw / gear-node contract is kept, but the fixed head fails the repo spec checker (new hidden `Bat_Taper`) and no render or independent check verifies the fixed build.

- **Cheap hard gates:** 593,696 B, SHA-256 `27cd48b4…` = manifest; 3,224 + 3,224 = 6,448 tris; 5 draws / 2 materials (owner waiver kept); 26 nodes = 5 mesh + 21 empties; 1 skin / 19 joints; 17 clips exact (LINEAR sparse keys as before); atlas min **30.40** (0 px <30, pass 1 min 36.5 — no hard failure but darker); ink growth 21.2 mm; bounds x ±0.36, y 0..1.86, z ±0.18. **Spec checker FAIL 0/1:** `hidden part: Bat_Taper is fully inside Coat_Sleeve_Upper_R AABB`.
- **P0-1 evidence — still open** (no verifier report, qa-log line or screenshots from `6e6e435`; pass 1 blocked on the same gap).
- **P1-1 shape honesty — partly addressed per builder README/spec (sleeves touch torso/jacket, hood above eye slit, hurt-mitten/bat raised) but new spec failure blocks it:** moving the sleeve around the bat left `Bat_Taper` fully inside the sleeve AABB; the bat also moved 34 mm off the mitten and the mask covered the eye slit in pass 1, neither independently re-measured. **P1-2 Walk/Point leg-skirt clipping — unconfirmed / still open** (pass 1 knee 42°, heel lift 0.298; clip amplitudes changed? not re-derived). Bore pixels lift claimed, not reported; atlas floor 30.40 > 30 so no near-black hard failure.
- **Top open items:** 1) fix spec checker — move `Bat_Taper` out of `Coat_Sleeve_Upper_R` AABB / separate the bat from the sleeve; 2) evidence pack (fixed-head 390x844 day/night render + verifier report); 3) re-measure bat/hand, hood/slit and Walk/Point boot-floor contacts; 4) spec Done-when boxes and P2 stale text; 5) atlas min dropped 36.5 → 30.40.

## Audit: raider-night-b (build pass 2)

Fixed head `650a2d2` (PR #93); pass 1 was 7/10 FAIL. Only the old pre-fix `verify/raider-night-b` report exists; **no fix-head verifier report, qa-log entry or render**.

**Round 2 verdict: 6/10 FAIL.** The fix notes close the sleeve/buckle/hood/boot pass-1 items on file, but the fixed head fails the spec checker with both buckles fully inside `Torso`, and nothing is verified on a render from this head.

- **Cheap hard gates:** 662,932 B, SHA-256 `f7ae4204…` = manifest; 3,524 + 3,500 = 7,024 tris (pass 1 7,000? disclosure checked); 5 draws / 2 materials kept; 26 nodes = 5 mesh + 21 empties; 1 skin / 19 joints; 17 clips exact; atlas min **39.40** (0 px <30, improved from pass 1 30.40); ink growth 20.3 mm; bounds x ±0.37, y 0..1.86, z -0.19..0.43. **Spec checker FAIL 0/1:** `Strap_Buckle_1` and `Strap_Buckle_2` fully inside `Torso` AABB.
- **P0-1 evidence — still open** (no verifier report/qa-log/shots from `650a2d2`).
- **P1-1 shape honesty — partly addressed per builder README/spec:** upper sleeves touch torso and jacket (x ±0.21..±0.37), fore sleeves meet uppers at y 1.14, buckles sit against the jacket front, hood edge y 1.68 above the painted slit, mask lowered; **new spec failure says buckles are buried inside Torso** (pass 1 buckles floated 15 mm below straps and 4.6 mm off torso) — treat buckle contact as still open. **P1-2 animation — builder claims hips keys lifted on all clips so boots stay on/above ground (pass 1 Walk -45.3 mm, Point -66.2 mm, fills to -113.4 mm) and stride note reworked; unverified** (no build log/verifier/render; Foot-ground check not independently run). P2 pass-1 same-facing hidden Pack_Flap 469.9 mm² and 37% hidden paint not re-measured.
- **Top open items:** 1) fix spec checker — pull buckles just clear of `Torso` AABB while keeping them on strap ends; 2) evidence pack (fixed-head renders + verifier report); 3) re-measure boot-floor contact in Walk/Point/fills and sleeve/buckle/hood contacts; 4) 7 unchecked spec Done-when boxes, stale spec text; 5) P2 Pack_Flap exposed coplanar strip 469.9 mm² (pass 1) not rechecked.

## Audit: raider-night-c (build pass 2)

Fixed head `11f7f23` (PR #95); pass 1 was 6/10 FAIL. Only the old pre-fix `verify/raider-night-c` report exists; **no fix-head verifier report, qa-log entry or render**.

**Round 2 verdict: 6/10 FAIL.** The rifle-in-both-hands, bore-lift and boot-contact fixes are written and the build log shows every clip grounded at 0–1.5 mm, but the fixed head fails the spec checker on a header bounds mismatch plus new checked-off Done-when boxes, and no render verifies the pose/rifle.

- **Cheap hard gates:** 685,728 B, SHA-256 `9afe6869…` = manifest; 3,564 + 3,564 = 7,128 tris; 5 draws / 2 materials kept; 26 nodes = 5 mesh + 21 empties; 1 skin / 19 joints; 17 clips exact (LINEAR sparse); atlas min **39.40**, 0 px <20/30 (bore pixels lifted: pass 1 97 px at luma 8 in R_Muzzle bore); ink growth 20.0 mm; built GROUND min_z log = 0.00000–0.00150 for all 17 clips (Walk 0.0015, Point 0, Bail 0, fills 0). **Spec checker FAIL 0/1:** header Bounds x -0.24..0.38 / Size (0.62, 1.115, 1.86) / Collision box ≠ part-table AABB x -0.38..0.38 (0.76 wide); Done-when boxes are `- [x]` so the checker reports 4 missing unchecked rows.
- **P0-1 evidence — still open** (no fixed-head verifier report/qa-log/shots).
- **P1-1 shape honesty — partly closed per build log/README:** rifle group now sits in the hand pose, all 17 clips report boots on/above ground, and the bore near-black is gone; **rifle held in both hands (Idle muzzle down-forward, Point raised with recoil), scope/mag tears and sleeve/hood/eye-slit contacts are not independently verified** (no render; pass 1 right mitt 22 mm / left mitt 469.5 mm off the rifle, 19.7 mm Point tear, mask over slit). **P1-2 animation — boot grounding closed on build log; Walk stride and Point aim/tear still unverified** (pass 1 feet -49.1 mm Walk, -23.2 mm Point, -113.4 fills; stride ~1.9 m/s; Point muzzle drop 112 mm). **P1-3 near-black bore — closed** (atlas min 39.40, 0 px <30; pass 1 97 px at luma 8).
- **Top open items:** 1) fix spec header/collision bounds to match the part table (or move the geometry to the declared bounds) and restore `- [ ]` Done-when boxes so `check_model_spec.py` passes; 2) evidence pack (fixed-head render + verifier report; two-hand rifle grip, Point recoil, hood/slit); 3) re-measure rifle/hand contacts and Point tear; 4) Walk stride ~1.9 m/s vs ~1.0 m/s and Point aim lowering (pass 1) not rechecked; 5) P2 hidden paint tris and seam notes not rechecked.

## Audit: rider-a-slate (build pass 2)

Fixed head `9e4e7e0` (PR #58); pass 1 was 4/10 FAIL. Verifier report on file is `verify/player-rider-a-slate` (2026-12-17) for the earlier PR #58 head `c5b7e47` / GLB 601,372 B; the fixed head has **no new verifier report**. Model branch screenshots were inspected (noon 390x844); their evidence JSON still records the old GLB SHA-256 `7e26a291…` / 601,372 B (P2 evidence hygiene, not blocking after the rebuild changes are confirmed by the file gates below).

**Round 2 verdict: 8/10 PASS.** Every pass-1 non-skipped P0/P1 is closed on the fixed file: dark atlas tiles, 30 fps dense BEZIER clips with IdleLook 3.0 s, seated hips, foot-contact lift and ink top cap. UV-fit remap and hidden paint tris were explicitly skipped by owner decision. Night black is ruled a game lighting / new-model path issue (PR #184), not a paint fault.

- **Cheap hard gates:** 1,377,152 B, SHA-256 `9958eb45…` = manifest (pass 1 build was 601,372 B `7e26a291…`); 4,016 + 3,988 = 8,004 tris; 5 draws / 2 materials (owner waiver); 26 nodes = 5 mesh + 21 empties; 1 skin / 19 joints; 17 clips exact names, all **CUBICSPLINE**, 30 fps grid step 0.03333 s, dense keys 31/46/61/91; atlas min **40.83**, **0 px <30 / <40** (pass 1 13,858 px <30, min 28.86); ink growth 30.0 mm max, ink top **1.810 m** (pass 1 1.812 m, 2 mm over cap); bounds paint x ±0.8755, y 0..1.80, z -0.22..0.372; spec checker PASS 1/1. Seated hips: GLB channel mid values CarDrive 0.504, BikePedal 0.558, Sit 0.522 (pass 1 0.620/0.610/0.537); IdleLook 3.0 s / 91 keys (pass 1 2.0 s).
- **P0-1 atlas near-black — closed** (min 40.83, 0 px <30). **P1-1 night readability — not a paint fault** (game lighting/new-model path, PR #184); noted separately. **P1-2 30 fps dense BEZIER / IdleLook 3.0 s — closed** (all 17 clips CUBICSPLINE, 30 fps, dense keys; IdleLook 3.0 s). **P1-3 seated hips — closed** (0.504/0.558/0.522 confirmed in GLB channels; pass 1 0.620/0.610/0.537). **P1-4 foot contact — closed on builder fix/build** (foot-contact lift applied; pass 1 Idle ±6 mm, Walk -30..+9 mm, SkatePush -92..-50 mm; not independently re-evaluated without a skinning evaluator). **P1-5 UV stretch, P1-6 hidden paint tris — skipped by owner decision** (pass 1: 178x sleeves / 292 tris >10x / 24 zero-area; 771/4,016 = 19.2% hidden) — carry the pass-1 numbers, do not reopen for this pass.
- **Non-blocking follow-ups:** 1) refresh the evidence JSON/screenshots to the fixed GLB SHA-256 `9958eb45…` (1,377,152 B) and have the verifier re-run on `9e4e7e0` — the existing report and shots cover `c5b7e47`; 2) night readability stays a code-lane lighting issue; 3) stale spec lines/P2 notes from pass 1 remain (4x duplicate bullets, MODEL_STATUS old, PNG byte re-encode, .blend not opened).

**Not verified:** live game load of the fixed GLB, a fresh 390x844 in-game render of this head, skinning-evaluated foot-floor contacts, phone hardware, live Pages.

## Loop re-check: sports-complex-the-diamond (fix pass 2, 7fe6406)

- **Date:** 2026-12-17. **Branch:** `model/sports-complex-the-diamond` head `7fe6406` (runner, "fix pass 2: audit round 2 fixes"; coder commit `86ceb11`). **Fix scope:** revert the pass-1 aspect-fit UV block in `assign_uv` to the original box-UV code; no other geometry change.
- **Gates:** GLB 918,668 B, SHA-256 `2b0d8efbae7ab03c…`; manifest 918,668 PASS; 51 nodes (49 empties + `Diamond_Paint`/`Diamond_ink`); 2 draws, 2 materials; 5,226 + 5,226 = 10,452 tris; bounds x ±20, y 0..9.2, z ±20 exact, ink top 9.230; atlas min 40.26, 0 px < 40; ink max +45.0 mm (cap 45 mm; 1,219 verts > 40 mm); plain GLB.
- **Pass-2 delta:** UV revert restored pass-1 numbers: median 14.51x, p95 250.05x, max 316.79x; 3,592 tris > 5x, 2,888 > 10x, 1,956 > 20x, 688 > 50x (pass 1 at eaa06a5: 12.02 / 53.2 / 832 > 50x). Worst: `Outfield_Fence_Main` 316.79x, `Infield_Dirt` 250.05x, `Field_Slab` 200.04x, `Backstop_Fence` 100.20x, `Backstop_TopRail` 85.00x, `Bleacher_Canopy` 62.03x. **UV fix not landed** — only the regression was removed.
- **Items:** P1-1 UV **STILL OPEN**; P1-2 ink cap closed (45.0 = cap); overlaps unchanged: `Outfield_Post_1..4` x `Outfield_Fence_Main` 0.0624 m³ each (0.2×2.6×0.12), `Backstop_Post_L/R` x `Backstop_Fence` 0.0168 each, `Bleacher_Post_1..4` x steps 0.0196 each, `Scoreboard_Board` x `Scoreboard_Post_L/R` 0.008 each. No new render/evidence.

**Score: 4/10 FAIL.**

**Top 3 fixes (exact):**
1. Rewrite `assign_uv` from face extents into the tile sub-rect (current `box_uv` uses part extents): `Outfield_Fence_Main` 316.79x, `Infield_Dirt` 250.05x, `Field_Slab` 200.04x, `Backstop_Fence` 100.20x. Target median ≤ 2x, 0 tris > 10x.
2. Move `Outfield_Post_1..4` behind the fence panel: z 19.40..19.60 → 19.56..19.76 (clears `Outfield_Fence_Main` z 19.44..19.56); move `Backstop_Post_L/R` x ±4.94..±5.06 → ±5.06..±5.18 (clears `Backstop_Fence` x ±5.00).
3. Move `Bleacher_Post_1..4` outboard: x ±5.83..±5.97 → ±6.00..±6.14 (clears steps x ±6.0); shorten `Scoreboard_Post_L/R` from 4.5 to 4.3 m (y 0.20..4.50, touches `Scoreboard_Board` bottom 4.50).

## Loop re-check: cemetery-the-stones (fix pass 2, d972c15)

- **Date:** 2026-12-17. **Branch:** `model/cemetery-the-stones` head `d972c15` (runner; coder commit `26e3130`). **Fix scope:** revert aspect-fit UV; no other change.
- **Gates:** GLB 1,036,844 B, SHA-256 `103c769457ba3d3c…`; manifest 1,036,844 PASS; 51 nodes (49 empties + `Cemetery_Paint`/`Cemetery_ink`); 2 draws, 2 materials; 5,806 + 5,806 = 11,612 tris; bounds x ±14, y 0..8.6, z ±11 exact, ink top 8.630; atlas min 40.12, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** UV restored to pass-1: median 2.29x, p95 140.12x, max 278.04x; 2,208 tris > 5x, 1,460 > 10x, 692 > 20x, 684 > 50x. Worst: `Fence_Back` 278.04x, `Fence_Left_X`/`Fence_Right_X` 212.03x, `Gravel_Path` 150.02x, `Ground_Slab` 140.12x, `Fence_Front_L/R` 113.09x. **UV fix not landed.**
- **Items:** `Gate_Lantern` clear of `Gate_Arch` (closed); overlaps: `Fence_Front_L` x `Bush_Gate` 0.198 m³ (2.2×0.9×0.1), `Chapel_Body` x `Chapel_Door` 0.040 (1.0×2.0×0.02), `Fence_Front_L` x `Notice_Board` 0.0384, fence panels x posts 0.0196 each ×8, `Chapel_Body` x `Chapel_Window` 0.0128. No new render/evidence.

**Score: 4/10 FAIL.**

**Top 3 fixes (exact):**
1. Face-extent UV mapping (do not revert): `Fence_Back` 278.04x, `Fence_Left_X`/`Fence_Right_X` 212.03x, `Gravel_Path` 150.02x, `Ground_Slab` 140.12x, `Fence_Front_L/R` 113.09x. Target median ≤ 2x, 0 tris > 10x.
2. Move `Bush_Gate` z -10.70..-9.30 → -10.38..-8.98 (clears `Fence_Front_L` z -10.50..-10.40 by 0.02 m); move `Notice_Board` z -10.44..-10.32 → -10.30..-10.18; move `Chapel_Door` z 4.28..4.42 → 4.24..4.38 (clears `Chapel_Body` front 4.40).
3. Move `Fence_Post_1..8` 0.16 m outward from the panel: front posts z -10.52..-10.38 → -10.68..-10.54; back posts z 10.68..10.82 → 10.80..10.94; side posts x outside ±13.9 (clears 0.0196 m³ each).

## Loop re-check: bridge-broken-span (fix pass 2, 19f9c34)

- **Date:** 2026-12-17. **Branch:** `model/bridge-broken-span` head `19f9c34` (runner; coder commit `392f9b8`). **Fix scope:** revert aspect-fit UV; raise `Twisted_Guardrail` to y 7.6..8.0 (rests on `Deck` top 7.6).
- **Gates:** GLB 798,500 B; manifest 798,500 PASS; 31 nodes (29 empties + `BrokenSpan_Paint`/`BrokenSpan_ink`); 2 draws, 2 materials; 4,354 + 4,354 = 8,708 tris; bounds x ±12, y 0..8.6, z ±4.5 exact, ink top 8.630; atlas min 40.21, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** `Deck` x `Twisted_Guardrail` 0.630 m³ burial **CLOSED** (guardrail now x 3.8..6.8, y 7.6..8.0, z 2.95..3.85). UV restored to pass-1: median 2.67x, p95 80.08x, max 85.03x; 1,592 > 5x, 920 > 10x, 816 > 20x, 372 > 50x. Worst: `Guardrail_Front_Rail` 85.03x, `Guardrail_Back_Rail` 85.02x, `Creek_Slab` 80.08x, `Deck` 31.47x. **UV fix not landed.**
- **New/residual:** `Twisted_Guardrail` x `Deck_Rubble` 0.396 m³ (1.8×0.4×0.55; rubble z 0.9..3.5); `Twisted_Guardrail` x `Guardrail_Back_Rail` 0.0455 (x 3.8..5.1, y 7.825..8.0, z 3.45..3.65); `Creek_Slab` x `Abutment_West`/`Abutment_East` 10.32/7.74; `Pier_Cap` x `Pier` 1.344. No new render/evidence.

**Score: 4/10 FAIL.**

**Top 3 fixes (exact):**
1. Face-extent UV mapping: `Guardrail_Front_Rail` 85.03x, `Guardrail_Back_Rail` 85.02x, `Creek_Slab` 80.08x, `Deck` 31.47x. Target median ≤ 2x, 0 tris > 10x.
2. Move `Deck_Rubble` z 2.2 → 0.9 (z -0.4..2.2; clears `Twisted_Guardrail` z 2.95..3.85 by 0.75 m).
3. Shorten `Twisted_Guardrail` x 3.8..6.8 → 5.10..6.80 (size 1.7 × 0.4 × 0.9, pos x 5.95; touches `Guardrail_Back_Rail` end 5.10, ends at deck edge 6.80 so the 6.8..7.7 gap stays open). Update the spec row.

## Loop re-check: school-gym-the-gym (fix pass 2, eba6093)

- **Date:** 2026-12-17. **Branch:** `model/school-gym-the-gym` head `eba6093` (runner; coder commit `f2fcbec`). **Fix scope:** revert aspect-fit UV; move `Back_Door` z 9.43 → 9.68 (z 9.60..9.76).
- **Gates:** GLB 807,688 B, SHA-256 `ff4a345b527242a5…`; manifest 807,688 PASS; 32 nodes (30 empties + `Gym_Paint`/`Gym_ink`); 2 draws, 2 materials; 4,654 + 4,654 = 9,308 tris; bounds x ±4.5, y 0..8.55, z ±10.6 exact, ink top 8.580; atlas min 40.21, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** `Foundation` x `Back_Door` 0.088 m³ **CLOSED** (door now in front of Foundation back plane 9.60, sits on Ground_Slab top y 0.15). UV restored to pass-1: median 2.35x, p95 37.61x, max 141.33x; 808 > 5x, 488 > 10x, 244 > 20x, 172 > 50x. Worst: `Ground_Slab` 141.33x, `Foundation` 37.61x, `Name_Tablet` 18.37x, `Step_1` 18.01x, `Step_2` 17.01x, `Step_3` 16.01x. **UV fix not landed.**
- **Residual overlaps:** `Entry_Pediment` x `Body` 0.520 m³ (5.2×0.5×0.2; pediment z -9.8..-8.8 vs Body front -9.0); `Door_Leaf_L/R` x `Entry_Block` 0.1144 each (1.1×2.6×0.04); `Win_PosX_1..5` and `Win_NegX_1..5` x `Body` 0.0858 each (0.03×2.6×1.1); `Back_Window` x `Body` 0.096 (z 9.35..9.51); `Name_Tablet` x `Entry_Block` 0.052; `Step_3` x `Entry_Block` 0.032. No new render/evidence.

**Score: 4/10 FAIL.**

**Top 3 fixes (exact):**
1. Face-extent UV mapping: `Ground_Slab` 141.33x (340 tris), `Foundation` 37.61x, `Name_Tablet` 18.37x, `Step_1` 18.01x, `Step_2` 17.01x, `Step_3` 16.01x. Target median ≤ 2x, 0 tris > 10x.
2. Move all side windows onto the wall planes: `Win_PosX_1..5` x 4.02..4.20 → 4.05..4.23; `Win_NegX_1..5` x -4.20..-4.02 → -4.23..-4.05; `Back_Window` z 9.35..9.51 → 9.40..9.56 (clears `Body` x ±4.05 and z 9.40; 0.954 m³ total).
3. Move `Entry_Pediment` z -9.8..-8.8 → -10.0..-9.0 (clears `Body` front -9.0, 0.520 m³); move `Door_Leaf_L/R` z -9.72..-9.56 → -9.76..-9.60 and `Name_Tablet` z -9.68..-9.56 → -9.72..-9.60 (touch `Entry_Block` front -9.60).

## Loop re-check: bank-the-vault (fix pass 2, 1894434)

- **Date:** 2026-12-17. **Branch:** `model/bank-the-vault` head `1894434` (runner; coder commit `17f55d2`). **Fix scope:** revert aspect-fit UV; no other change.
- **Gates:** GLB 691,780 B; manifest 691,780 PASS; 28 nodes (26 empties + `Vault_Paint`/`Vault_ink`); 2 draws, 2 materials; 3,960 + 3,960 = 7,920 tris; bounds x ±7.7, y 0..5.6, z ±5 exact, ink top 5.628; atlas min 40.21, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** UV restored to pass-1: median 1.62x, p95 23.45x, max 102.76x; 860 > 5x, 472 > 10x, 204 > 20x, 132 > 50x. Worst: `Ground_Slab` 102.76x (260 tris, median 66.67), `Foundation` 31.43x, `Canopy` 20.00x, `Step_1` 16.01x, `Plaque` 15.11x. **UV fix not landed.**
- **Residual:** `Entry_Surround` x `Body` 0.4433 m³ (2.6×3.1×0.055; surround z -4.295..-3.945 vs Body front -4.0); `Bush_L` x `Foundation` 0.252 (1.2×0.35×0.6; bush z -4.9..-3.5 vs Foundation z -4.1..4.1); `Chimney_L/R` x `Body` 2.624 each, x `Roof` 0.576 each, x `Foundation` 0.224 each (same P2 family as pass 1). No new render/evidence.

**Score: 4/10 FAIL.**

**Top 3 fixes (exact):**
1. Face-extent UV mapping: `Ground_Slab` 102.76x, `Foundation` 31.43x, `Canopy` 20.00x, `Step_1` 16.01x. Target median ≤ 2x, 0 tris > 10x.
2. Move `Entry_Surround` z -4.295..-3.945 → -4.35..-4.00 (touches `Body` front -4.00; clears 0.4433 m³).
3. Move `Bush_L` z -4.9..-3.5 → -3.45..-2.05 (0.65 m clear of `Foundation` front -4.1, sits on `Ground_Slab` top 0.15; clears 0.252 m³).

## Loop re-check: beacon-tower (fix pass 2, 3efa078)

- **Date:** 2026-12-17. **Branch:** `model/beacon-tower` head `3efa078` (runner; coder commit `2e66765`). **Fix scope:** revert aspect-fit UV; no other change.
- **Gates:** GLB 624,240 B; manifest 624,240 PASS; 50 nodes (48 empties + `Beacon_Paint`/`Beacon_ink`); 2 draws, 2 materials; 3,412 + 3,412 = 6,824 tris; bounds x ±2.3, y 0..8.6, z ±2.1 exact, ink top 8.630; atlas min 40.03, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** UV restored to pass-1: median 1.88x, p95 28.01x, max 32.51x; 1,440 > 5x, 922 > 10x, 540 > 20x, 0 > 50x. Worst: `Ladder_Rail_L/R` 32.51x, `Mast` 28.63x, `Rail_Front/Back` 28.01x, `Rail_Left/Right` 27.01x, `Yagi_Boom` 25.01x. **UV fix not landed.**
- **Residual:** `Tarp_Canopy` x `Deck`/rail posts 0.170 m³ (2.0×0.05×1.7; tarp y 4.20..4.30 vs deck/rail top 4.25); `Brace_Back/Left/Right` x `Leg_BL`/`Leg_BR` 0.041 each (0.16×1.6×0.16); `Mast` x `Deck` 0.0324 (0.18×1.0×0.18; mast y 3.25 inside deck 3.05..4.25); `Rail_Front/Back` x `Deck` 0.028 each. No new render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Face-extent UV mapping (not revert): `Ladder_Rail_L/R` 32.51x, `Mast` 28.63x, `Rail_Front/Back` 28.01x, `Rail_Left/Right` 27.01x, `Yagi_Boom` 25.01x. Target median ≤ 2x, 0 tris > 10x.
2. Raise `Tarp_Canopy` y 4.20..4.30 → 4.25..4.35 (rests on deck/rail top 4.25; clears 0.170 m³).
3. Pull `Brace_Left`/`Brace_Right` ends in to leg inner faces x ±1.09 (from ±1.25; clears 0.041 each); start `Mast` at deck top y 4.25 (currently 3.25, 1.0 m inside deck; clears 0.0324).

## Loop re-check: redrock-fuel (fix pass 2, 95b83f5)

- **Date:** 2026-12-17. **Branch:** `model/redrock-fuel` head `95b83f5` (runner, "fix pass 2: audit round 2 fixes"). **Fix scope:** ink growth cap 0.045 m applied to `Apron` sides.
- **Gates:** GLB 723,692 B, SHA-256 `9978659b47ebaece…`; **manifest still 718,348 → FAIL** (must be 723,692); 31 nodes (29 empties + `RedrockFuel_Paint`/`RedrockFuel_ink`); 2 draws, 2 materials; 4,472 + 4,472 = 8,944 tris; bounds x ±12, y 0..5.6, z ±8 exact, ink top 5.630; atlas min 38.07, 5,565 px < 40 (0 px < 30) — 40 floor missed by 1.93; UV median 1.16x, max 3.13x, 0 tris > 5x; overlaps 0; plain GLB.
- **Pass-2 delta:** ink max growth **+45.0 mm** (was 53.0 mm) — cap 45 mm **CLOSED**; UV remains clean; atlas unchanged.
- **Open:** manifest bytes stale (718,348 vs 723,692); 5,565 atlas px below 40; no render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` redrock-fuel `bytes` 718,348 → 723,692 (run `python3 scripts/update_models_manifest.py`); update the README bytes line.
2. Lift the 5,565 atlas px below luma 40 (min 38.07 → ≥ 40; Rec.709) — keep 0 px < 30.
3. Ship render evidence for the fixed GLB (no screenshot/qa-log/verify branch yet).

## Loop re-check: survivor-camp (fix pass 2, a541a41)

- **Date:** 2026-12-17. **Branch:** `model/survivor-camp` head `a541a41` (runner, "fix pass 2: audit round 2 fixes"). **Fix scope:** per-face UV remap from face extents.
- **Gates:** GLB 607,368 B, SHA-256 `fc75e99317b0d5d1…`; manifest 607,368 PASS; 29 nodes (27 empties + `SurvivorCamp_Paint`/`SurvivorCamp_ink`); 2 draws, 2 materials; 3,064 + 3,064 = 6,128 tris; bounds x ±7, y 0..6.5, z ±6 exact, ink top 6.530; atlas min 40.62, 0 px < 40; ink max +45.0 mm (cap 45); plain GLB.
- **Pass-2 delta:** UV **CLOSED** — median 1.02x, p95 1.29x, max 1.48x, 0 tris > 5x (was max 40.0x, 1,052 tris > 5x). Ground seating stays on `Camp_Tarp_Ground` top 0.10.
- **Residual (P2):** box-corner overlaps hidden in joints: `Gate_Post_R` x `Wall_Front_R` 0.189 m³ and `Gate_Post_L` x `Wall_Front_L` 0.189 (0.3×1.8×0.35); `Wall_Back` x `Wall_R`/`Wall_L` 0.110 each; `Wall_R`/`Wall_L` x `Wall_Front_R/L` 0.087 each; `Campfire_Ring` x `Campfire_Logs` 0.064; `Gate_Crossbar` x `Gate_Post_R` 0.012. No new render/evidence.

**Score: 8/10 PASS** (file gates and the UV fix verified; visual read of the fixed GLB unverified — no new render on the branch).

**Open polish (not blocking):** trim the hidden wall/gate-post corner overlaps above (e.g. `Gate_Post_R` x -? → move 0.3 m clear of `Wall_Front_R`).

## Loop re-check: farmhouse (fix pass 2, b1be30b)

- **Date:** 2026-12-17. **Branch:** `model/farmhouse` head `b1be30b` (runner, "fix pass 2: audit round 2 fixes"). **Fix scope:** per-face UV remap; Foundation cut to z -3.4..5.5; Kudzu flattened x 5.4 → 6.25 (width 2.0 → 0.5).
- **Gates:** GLB 689,316 B, SHA-256 `ff5f71da179c0416…`; manifest 689,316 PASS; 23 nodes (21 empties + `Farmhouse_Paint`/`Farmhouse_ink`); 2 draws, 2 materials; 3,832 + 3,832 = 7,664 tris; bounds x ±6.5, y 0..8.5, z ±5.5 exact, ink top 8.530; atlas min 40.05, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** UV **CLOSED** — median 1.06x, p95 1.18x, max 1.20x, 0 tris > 5x (was 68.9x). `Foundation` x `Porch_Deck` burial **CLOSED** (Foundation z -3.4..5.5). `House_Body` x `Kudzu` **CLOSED** (Kudzu x 6.0..6.5).
- **New/residual:** `Farmhouse_Kudzu` (300 tris, x 6.0..6.5, y 0..3.0, z 3.8..5.4) sits 0.6 m inside `Farmhouse_Foundation` (y 0..0.6) — 0.48 m³ (0.5×0.6×1.6); `Farmhouse_Win_Side_R` x `Farmhouse_Chimney` 0.1232 (0.16×1.4×0.55; window z 0.4..1.6 vs chimney z 1.05..1.95); `Farmhouse_Chimney` x `House_Body` 2.916, x `Roof` 2.025 (same P2 family); stale spec rows: `Foundation` still says 13×0.6×11 at z 0, `Kudzu` still 2×3×1.6 at x 5.4. No new render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Raise `Farmhouse_Kudzu` pos y 1.5 → 2.1 (y 0.6..3.6, sits on `Foundation` top 0.6; clears 0.48 m³).
2. Move `Farmhouse_Win_Side_R` z 1.0 → 0.0 (z -0.6..0.6; clears `Chimney` z 1.05..1.95, 0.1232 m³).
3. Update `models/specs/farmhouse.md`: Foundation 13 × 0.6 × 8.9 at z 1.05; Kudzu 0.5 × 3.0 × 1.6 at x 6.25, y 2.1.

## Loop re-check: lake-the-shallows (fix pass 2, 3067549)

- **Date:** 2026-12-17. **Branch:** `model/lake-the-shallows` head `3067549` (runner, "fix pass 2: audit round 2 fixes"). **Fix scope:** per-face UV remap; `Log_Bench_1` moved z 1.4 → 0.8.
- **Gates:** GLB 914,028 B, SHA-256 `cb794a44fac10c84…`; manifest 914,028 PASS; 45 nodes (43 empties + `Shallows_Paint`/`Shallows_ink`); 2 draws, 2 materials; 4,666 + 4,666 = 9,332 tris; bounds x ±9, y 0..2.5, z ±7 exact, ink top 2.530; atlas min 40.12, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** UV **CLOSED** — median 1.01x, p95 1.39x, max 2.05x, 0 tris > 5x (was 90.0x). `Tent_Rust` x `Log_Bench_1` 0.206 m³ **CLOSED** (`Log_Bench_1` now z 0.55..1.05).
- **Residual (P1-3 still open):** `Dock_Post_1..4` x `Dock_Deck` 0.0104 m³ each (0.24×0.18×0.24; posts y 0..1.05 pass through deck y 0.53..0.71 and stick up 0.34 m); `Campfire_Tripod` x `Campfire_Pot` 0.0441 (hanging pot inside tripod AABB); `Dock_Deck` x `Shore_Rock_2` 0.0126 (0.3×0.07×0.6); `Shore_Rock_1` x `Reeds_2` 0.080; water/pad/rock overlaps as pass 1 (`Rowboat_Hull` x water 0.84, pads 0.20/0.11, rocks 0.14/0.10/0.09). No new render/evidence.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Shorten `Dock_Post_1..4` to y 0..0.53 (touch `Dock_Deck` bottom 0.53; clears 0.0104 each and the 0.34 m post tops above the deck), or if they are bollards move them outboard to x -3.50..-3.26 and -0.74..-0.50.
2. Move `Shore_Rock_2` z -1.6..-0.8 → -0.85..-0.05 (clears `Dock_Deck` z -7.0..-1.0, 0.0126 m³).
3. Move `Campfire_Pot` below the tripod apex or accept: replace the tripod AABB with the three rods (ends at y 2.2) so pot y 1.95..2.31 no longer overlaps 0.0441 m³.

## Loop re-check: farm-the-orchard (fix pass 2, 6d4e1a5)

- **Date:** 2026-12-17. **Branch:** `model/farm-the-orchard` head `6d4e1a5` (runner, "fix pass 2: audit round 2 fixes"). **Fix scope:** per-face UV remap; tractor moved 0.5 m to -Z; `Shed_Post_L/R` moved z -4.35 → -4.47.
- **Gates:** GLB 1,154,808 B, SHA-256 `c98b6f47ff4c2a3c…`; manifest 1,154,808 PASS; 45 nodes (43 empties + `Farm_Paint`/`Farm_ink`); 2 draws, 2 materials; 5,998 + 5,998 = 11,996 tris; bounds x ±12, y 0..9, z ±9 exact, ink top 9.030; atlas min 40.12, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** UV **CLOSED** — median 1.03x, p95 1.37x, max 1.74x, 0 tris > 5x (was 80.1x). `Barn_Body` x tractor 0.456 m³ **CLOSED** (tractor ends z -1.55, Barn front -1.5). Shed posts **CLOSED** (now z -4.54..-4.40 in front of Shed_Body front -4.40).
- **Residual:** `Silo_Body` x `Silo_Ladder` 0.200 m³ (0.5×8.0×0.05; ladder z 2.85..3.05 vs silo z 3.0..6.2); `Tractor_Body` x wheels: `Tractor_Wheel_RL` 0.0567, `Tractor_Wheel_RR` 0.0567 (0.09×0.6×1.05), `Tractor_Wheel_FL` 0.036, `Tractor_Wheel_FR` 0.036; fence rails x posts 0.0041 ×3; `Shed_Body` is still a closed solid box 5.0×2.6×3.8 (no open front; posts now touch its face). No new render/evidence.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Move `Silo_Ladder` z 2.85..3.05 → 2.70..2.90 (0.10 m clear of `Silo_Body` z 3.0; clears 0.200 m³).
2. Move wheels outboard so they clear `Tractor_Body` x 0.70..2.10: `Tractor_Wheel_RL` x 0.45..0.79 → 0.31..0.65; `Tractor_Wheel_RR` x 2.01..2.35 → 2.15..2.49; `Tractor_Wheel_FL` x 0.59..0.85 → 0.42..0.68; `Tractor_Wheel_FR` x 1.95..2.21 → 2.17..2.43.
3. Open the shed front (real 3-wall body + posts) or state in the spec that `Shed_Body` is a closed box with painted interior.

## Loop re-check: storage-units-the-lockers (fix pass 2, dd4d1d1)

- **Date:** 2026-12-17. **Branch:** `model/storage-units-the-lockers` head `dd4d1d1` (runner; coder commit `e8ab867`). **Fix scope:** per-face UV remap; seat fence panels/post/gate on the apron.
- **Gates:** GLB 689,220 B, SHA-256 `34df9575d45c9f02…`; manifest 689,220 PASS; 29 nodes (27 empties + `Lockers_Paint`/`Lockers_ink`); 2 draws, 2 materials; 3,610 + 3,610 = 7,220 tris; bounds x ±9, y 0..4.6, z ±4 exact, ink top 4.628; atlas min 41.00, 0 px < 40; ink max +45.0 mm (cap 45); plain GLB.
- **Pass-2 delta:** UV **CLOSED** — median 1.02x, p95 1.14x, max 1.62x, 0 tris > 5x (was 112.7x, 244 > 50x). `Fence_Panel_1/2`, `Gate_Leaf` now y 0.16..1.56 on `Ground_Apron` top 0.16 (**float CLOSED**); `Fence_Post_2` fills the former 0.10 m panel gap (panels end -1.45 / start -1.35, post -1.44..-1.36).
- **Residual (P2):** `Roof_Vent_1..4` x `Block_Roof` 0.072 each (0.6×0.2×0.6; unchanged); `Fascia_Front` x `Block_Roof` 0.0299 (1 cm); `Block_Body` x `Door_Light` 0.0027; `Fence_Post_4` x `Gate_Leaf` 0.002 (0.02 m); 0.01 m panel-to-post gaps. No new render/evidence.

**Score: 8/10 PASS** (all round-2 P1s closed on the file; visual read unverified — no new render on the branch).

**Open polish (not blocking):** close the 0.01 m panel-to-post gaps (`Fence_Panel_1/2` z ±0.01 to posts) and move `Gate_Leaf` z max 2.88 → 2.86 (touch `Fence_Post_4`).

## Loop re-check: library-the-archive (fix pass 2, cb30f8c)

- **Date:** 2026-12-17. **Branch:** `model/library-the-archive` head `cb30f8c` (runner, "fix pass 2: audit round 2 fixes"). **Fix scope:** per-face UV remap; Landing/Foundation and Plaque geometry.
- **Gates:** GLB 936,448 B, SHA-256 `d3a80907ad173645…`; manifest 936,448 PASS; 35 nodes (33 empties + `Library_Paint`/`Library_ink`); 2 draws, 2 materials; 5,096 + 5,096 = 10,192 tris; bounds x ±8, y 0..7, z ±6 exact, ink top 7.030; atlas min 40.20, 0 px < 40; ink max +45.0 mm; plain GLB.
- **Pass-2 delta:** UV **CLOSED** — median 1.03x, p95 1.24x, max 1.36x, 0 tris > 5x (was 133.5x). `Landing` x `Foundation` 0.120 m³ and the 0.68 m² coplanar top **CLOSED**; `Bush_Rear` clear.
- **Residual:** `Pediment` x `Plaque` 0.0252 m³ (2.4×0.075×0.14; plaque y 3.75..4.25 vs Pediment top 3.825, z -4.34..-4.20); `Roof_Vent` x `Roof` 0.024 (1.2×0.02×1.0; vent y 6.60..7.00 vs Roof top 6.62); `Ramp_Slab` x `Ramp_Post_1/2` 0.0098 each (0.14×0.5×0.14; posts y 0.12..1.42 run through the slab y 0.12..0.62). No new render/evidence.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Lift `Plaque` y 3.75..4.25 → 3.825..4.325 (sits on `Pediment` top 3.825; clears 0.0252 m³).
2. Start `Ramp_Post_1/2` at the slab top y 0.62 (y 0.62..1.42; clears 0.0098 each).
3. Raise `Roof_Vent` y 6.60..7.00 → 6.62..7.02 (touches `Roof` top 6.62; clears 0.024 m³).

## Loop re-check: country-church (fix pass 2, 1713415)

- **Date:** 2026-12-17. **Branch:** `model/country-church` head `1713415` (runner, "fix pass 2: audit round 2 fixes"). **Fix scope:** `Kudzu_Rear` moved off `Window_Rear_2` (layout.py).
- **Gates:** GLB 910,668 B, SHA-256 `058ca06e3871dd90…`; **manifest still 910,684 → FAIL** (16 B stale); 31 nodes (29 empties + `CountryChurch_Paint`/`CountryChurch_ink`); 2 draws, 2 materials; 5,620 + 5,620 = 11,240 tris; bounds x ±7.5, y 0..12, z ±11 exact, ink top 12.027; ink bbox fringe x +34.6 mm, z +40.9 mm, top +27.0 mm (cap 45 mm PASS); UV median 1.22x, p95 2.21x, max 3.38x, 0 tris > 5x; atlas min 39.69, 21,729 px < 40 (0 px < 30) — 40 floor missed by 0.31; plain GLB.
- **Pass-2 delta:** `Window_Rear_2` x `Kudzu_Rear` 0.2268 m³ **CLOSED** (no longer in the overlap list); UV stays clean; no other geometry change.
- **Residual:** `Kudzu_Front` x `Window_NegX_1` 0.0396 m³ (0.18×1.1×0.2; kudzu x -7.5..-5.0, z -3.5..-0.5 vs window x -5.18..-5.0, z -4.7..-3.3); `Steps_Lower` x `Steps_Upper` 0.168 (4.2×0.2×0.2, solid stacked blocks); `Roof` x `Steeple_Base` 30.72 is AABB-only (steeple sits on the gable ridge, not inside the roof volume); 21,729 atlas px < 40; manifest stale. No new render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` country-church `bytes` 910,684 → 910,668 (and the README bytes line).
2. Lift the 21,729 atlas px below luma 40 (min 39.69 → ≥ 40; Rec.709; keep 0 px < 30).
3. Shift `CountryChurch_Kudzu_Front` z +0.22 (pos z -2.0 → -1.78; z -3.28..-0.28 clears `Window_NegX_1` z -4.7..-3.3 by 0.02 m; clears 0.0396 m³).

## Loop re-check: wood-crate (fix pass 2, 3e87a11)

- **Date:** 2026-12-17. **Branch:** `model/prop-wood-crate` head `3e87a11` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** atlas luma floor 40 → 41 in `paint_atlas.py`; geometry unchanged.
- **Gates:** GLB 238,472 B, SHA-256 `2f16c92ea268131d…`; **manifest still 238,460 → FAIL** (12 B stale); 3 nodes (1 empty + `PropWoodCrate_Paint`/`PropWoodCrate_ink`); 2 draws, 2 materials; 1,284 + 1,284 = 2,568 tris; bounds x ±0.40, y 0..0.80, z ±0.40 exact, ink top 0.808; **atlas min 40.03, 0 px < 40** (0 px < 30); ink growth max 11.3 mm; UV median 1.00x, max 1.41x, 0 tris > 5x (same as pass 1).
- **Pass-2 delta:** luma floor 40 **CLOSED** (was min 39.03, 3,106 px < 40 on the 4 `Batten_*` tiles).
- **Still open (round-2 P1):** same-facing coplanar 10,560 mm² in 4 groups (`Batten_FL/FR/BL/BR` inner faces vs `Rail_TF/TB` inner faces at z ±0.330, hidden inside the closed crate) — geometry did not change in this pass. P2: `Lid_C` x `Slat_R4/Rail_TR` 0.0012 m³ and `Slat_L4/Rail_TL` x `Lid_A` 0.0012 (0.05×0.036×0.644); spec Done-when boxes unchecked. No new render/evidence.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Offset the 4 hidden coplanar faces: move `Batten_FL/BL/FR/BR` inner faces outboard 1 mm (z range ±0.330..±0.398 → ±0.331..±0.399) or pull `Rail_TF/TB` inner faces to z ±0.328; target 0 mm².
2. Set `models/manifest.json` prop-wood-crate `bytes` 238,460 → 238,472 (and the README bytes line).
3. Trim `Lid_A` x -0.38..-0.14 → -0.33..-0.14 and `Lid_C` x 0.14..0.38 → 0.14..0.33 (clears `Slat_L4/Rail_TL` and `Slat_R4/Rail_TR` 0.0012 m³ each).

## Loop re-check: tarped-crate (fix pass 2, ee60d42)

- **Date:** 2026-12-17. **Branch:** `model/prop-tarped-crate` head `ee60d42` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** atlas luma floor 40 → 41 in `paint_atlas.py`; geometry unchanged.
- **Gates:** GLB 194,156 B, SHA-256 `a21a9dab77fd0e05…`; **manifest still 194,152 → FAIL** (4 B stale); 3 nodes (1 empty + `PropTarpedCrate_Paint`/`PropTarpedCrate_ink`); 2 draws, 2 materials; 988 + 988 = 1,976 tris; bounds x ±0.50, y 0..0.86, z ±0.40 exact, ink top 0.868; **atlas min 40.03, 0 px < 40** (0 px < 30); ink growth max 11.9 mm; UV median 1.00x, max 1.49x, 0 tris > 5x (same as pass 1).
- **Pass-2 delta:** luma floor 40 **CLOSED** (was min 39.03, 1,100 px < 40).
- **Still open (round-2 P1):** same-facing coplanar 7,965.1 mm² (2,121.6 exposed) — geometry unchanged; `Crate_Body` x `Crate_Batten_FL/FR/RL/RR` 0.0026 m³ each (65×620×65 mm of each 70 mm batten inside the body; only 5 mm proud), `Tarp_Hem_F` x `Tarp_Front` 0.0013 (1.0×0.05×0.025); no new render/evidence. P2: spec Done-when boxes unchecked.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` prop-tarped-crate `bytes` 194,152 → 194,156 (and the README bytes line).
2. Shrink `Crate_Body` to the batten inner faces: size 0.92 × 0.64 × 0.72 → 0.79 × 0.64 × 0.59 (x ±0.395, z ±0.295) so `Crate_Batten_FL/FR/RL/RR` sit proud on the corners and clear the body (0.0026 m³ each → 0).
3. Move `Tarp_Hem_F` y 0.27..0.33 → 0.23..0.28 (touches `Tarp_Front` bottom 0.28; clears 0.0013 m³); re-check the 7,965.1 mm² same-facing coplanar after the body shrink.

## Loop re-check: board-stack (fix pass 2, 32505d2)

- **Date:** 2026-12-17. **Branch:** `model/prop-board-stack` head `32505d2` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** atlas luma floor 40 → 41 in `paint_atlas.py`; geometry unchanged from `f251433`.
- **Gates:** GLB 170,120 B, SHA-256 `0643be901b86adb4…`; **manifest still 170,100 → FAIL** (20 B stale); 3 nodes (1 empty + `PropBoardStack_Paint`/`PropBoardStack_ink`); 2 draws, 2 materials; 960 + 960 = 1,920 tris; bounds x ±0.80, y 0..0.70, z ±0.30 exact, ink top 0.708; **atlas min 40.03, 0 px < 40** (0 px < 30); ink growth max 11.3 mm; UV median 1.00x, max 1.22x, 0 tris > 5x; 15/15 parts/AABBs match spec; overlaps 0.
- **Pass-2 delta:** luma floor 40 **CLOSED** (was min 39.03, 2,627 px < 40). Pass-1 P1-3 coplanar **CLOSED** on the file: `Sheet_A` top y 0.68 inside `Sheet_Rim_A` y 0.66..0.70 (not coplanar at 0.70), `Sheet_B` top 0.62 inside `Sheet_Rim_B` 0.60..0.64, `Bearer_A` and `Loose_Board` bottoms only meet at the z -0.06 face (no overlapping area). Pass-1 P1-4 shape **CLOSED** (planks staggered ±0.02–0.04 m, sheets stand on `Plank_6` top y 0.296, loose board z -0.30..-0.06 touches the bearer fronts; spec updated to match).
- **Still open:** manifest bytes stale; spec Done-when boxes unchecked (P2). No new render/evidence.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` prop-board-stack `bytes` 170,100 → 170,120 (and the README bytes line).
2. Tick the 4 spec Done-when boxes in `models/specs/prop-board-stack.md` once bytes match.
3. Ship render evidence for this head (no screenshot/qa-log/verify branch yet).

## Loop re-check: planter-box (fix pass 2, eb73af1)

- **Date:** 2026-12-17. **Branch:** `model/prop-planter-box` head `eb73af1` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** atlas luma floor 40 → 41 in `paint_atlas.py`; geometry unchanged from `3077207`.
- **Gates:** GLB 210,052 B, SHA-256 `1ce2d0448dbcb7ef…`; **manifest still 210,088 → FAIL** (36 B stale); 3 nodes (1 empty + `PropPlanterBox_Paint`/`PropPlanterBox_ink`); 2 draws, 2 materials; 992 + 992 = 1,984 tris; bounds x ±0.45, y 0..0.62, z ±0.30 exact, ink top 0.628; **atlas min 40.03, 0 px < 40** (0 px < 30); ink growth max 19.4 mm; hull min dim 0.024 m (`Dry_Stem_*`); UV median 1.00x, max 1.72x, 0 tris > 5x.
- **Pass-2 delta:** luma floor 40 **CLOSED** (was min 39.03, 770 px < 40).
- **Still open (round-2 P1):** visible same-facing coplanar — `Corner_FL/BL` x `Box_L` and `Corner_FR/BR` x `Box_R` share the outer plane x ±0.45 over 0.06 × 0.40 m each (24,000 mm² per corner, 96,000 mm² total) and are buried 0.0019 m³ each (0.08×0.40×0.06); shrub bases 20 mm into `Soil`: `Shrub_1` 0.0026, `Shrub_2` 0.0018, `Shrub_3` 0.0012, `Shrub_4` 0.0050 (with `Shrub_1`); shrub clumps overlap each other 0.0016–0.0052 m³ (AABB). No new render/evidence. P2: spec Done-when boxes unchecked.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` prop-planter-box `bytes` 210,088 → 210,052 (and the README bytes line).
2. Shorten `Box_L`/`Box_R` z from ±0.26 to ±0.20 (size z 0.52 → 0.40) so they butt the corner posts (`Corner_FL/BL` z -0.30..-0.20, `Corner_FR/BR` z 0.20..0.30) — clears the 0.0019 m³ burial each and the 96,000 mm² same-facing outer-face coplanar at x ±0.45.
3. Raise `Shrub_1/2/3/4` y 0.42 → 0.44 (bases sit on `Soil` top 0.44; clears the 20 mm burial 0.0012–0.0050 m³).

## Loop re-check: garden-plot (fix pass 2, 874a9d5)

- **Date:** 2026-12-17. **Branch:** `model/garden-plot` head `874a9d5` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** atlas luma floor 40 → 41 in `paint_atlas.py`; geometry unchanged from `b09c321`.
- **Gates:** GLB 265,796 B, SHA-256 `585a5aca7557c4ed…`; **manifest still 265,752 → FAIL** (44 B stale); 3 nodes (1 empty + `GardenPlot_Paint`/`GardenPlot_ink`); 2 draws, 2 materials; 1,460 + 1,460 = 2,920 tris; bounds x ±1.45, y 0..0.95, z ±0.60 exact, ink top 0.958; **atlas min 40.62, 0 px < 40** (0 px < 30); ink growth max 12.7 mm; hull min dim 0.020 m (`Watering_Can_Handle_Post_A/B`); UV median 1.00x, max 1.55x, 0 tris > 5x.
- **Pass-2 delta:** luma floor 40 **CLOSED** (was min 39.62, 15,348 px < 40).
- **Still open (round-2 P1):** frame/corner burial and same-facing coplanar: `Frame_Front` x `Corner_FL/FR` 0.005 m³ each and `Frame_Back` x `Corner_BL/BR` 0.005 each (0.12×0.42×0.10), outer faces coplanar at z ±0.60 and `Frame_L/R` at x ±1.45 over the 0.12–0.20 m corner overlap; `Herbs_Row` x `Tomato_Plant_2` 0.0108 m³ (0.30×0.18×0.20) and x `Tomato_Plant_1` 0.0054; `Tomato_Plant_1/2` x stakes 0.0017 each (stake inside the bush AABB). No new render/evidence. P2: spec Done-when boxes unchecked.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` garden-plot `bytes` 265,752 → 265,796 (and the README bytes line).
2. Butt the frame boards between the corner posts: `Frame_Front`/`Frame_Back` x -1.45..0.95 → -1.33..0.83 (size x 2.4 → 2.16, pos x -0.25); `Frame_L`/`Frame_R` z -0.50..0.50 → -0.48..0.48 (size z 1.0 → 0.96). Clears 0.005 m³ ×4 and the outer-face coplanar at z ±0.60 / x ±1.45.
3. Move `Herbs_Row` z -0.45..-0.15 → 0.09..0.39 (on `Soil` top 0.40; clears `Tomato_Plant_1/2` z max 0.05; clears 0.0108 + 0.0054 m³).

## Loop re-check: workbench-crafting (fix pass 2, 50101fd)

- **Date:** 2026-12-17. **Branch:** `model/workbench-crafting` head `50101fd` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** atlas luma floor 40 → 41 in `paint_atlas.py`; geometry unchanged from `6b89b73`.
- **Gates:** GLB 270,032 B, SHA-256 `ae42f673db429d02…`; **manifest still 270,016 → FAIL** (16 B stale); 3 nodes (1 empty + `WorkbenchCrafting_Paint`/`WorkbenchCrafting_ink`); 2 draws, 2 materials; 1,544 + 1,544 = 3,088 tris; bounds x ±0.90, y 0..2.00, z ±0.425 exact, ink top 2.008; **atlas min 40.69, 0 px < 40** (0 px < 30); ink growth max 15.9 mm; hull min dim 0.040 m; UV median 1.00x, max 1.62x (`Rope_Coil`), 0 tris > 5x; 30 mesh comps vs 31 spec rows (`Lamp_Arm,Lamp_Joint` welded into one 32-tri comp).
- **Pass-2 delta:** luma floor 40 **CLOSED** (was min 39.69, 3,050 px < 40).
- **Closed since pass 1:** `Bench_Top` x `Skateboard` visible coplanar 0.0192 m² (skateboard now vertical at x 0.85..0.89, y 0..0.78, z 0.08..0.30 under the bench, clear of `Bench_Top` y 0.88..0.96); hanging tools seated on the pegboard back face z 0.375 (`Hammer_Handle`, `Wrench_1/2`, `Saw`, `Pliers`, `Screwdriver`, `Tape_Measure` z 0.335..0.375).
- **Still open (round-2 P1):** `Pegboard` (x ±0.85, y 0.995..1.645, z 0.375..0.415) passes through `Peg_Post_L`/`Peg_Post_R` (x ±0.76..±0.84, y 0.90..1.64, z 0.36..0.42): 0.0021 m³ each (0.08×0.645×0.04), outer faces z 0.415/0.42 nearly flush; `Lamp_Arm,Lamp_Joint` (x 0.64..0.76, y 1.36..1.44, z 0.16..0.28) sits fully inside `Lamp_Base` (x 0.61..0.79, y 0.96..1.78, z 0.13..0.31): 0.0012 m³, 32 hidden tris. No new render/evidence. P2: spec Done-when boxes unchecked.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` workbench-crafting `bytes` 270,016 → 270,032 (and the README bytes line).
2. Move `Peg_Post_L`/`Peg_Post_R` z 0.36..0.42 → 0.335..0.375 (size z 0.06 → 0.04, pos z 0.355) so their front face meets the `Pegboard` back face z 0.375 — clears 0.0021 m³ ×2 and the near-flush z 0.415/0.42 faces.
3. Drop the hidden `Lamp_Arm`/`Lamp_Joint` rows (32 tris, 100% inside `Lamp_Base`) or move them to y 1.78..1.86 as the collar between `Lamp_Base` top 1.78 and `Lamp_Shade` bottom 1.78.

## Loop re-check: floodlight (fix pass 2, fb058e6)

- **Date:** 2026-12-17. **Branch:** `model/prop-floodlight` head `fb058e6` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** `Yoke_Neck` moved to z -0.04 in `layout.py` + spec note; GLB bytes unchanged (182,392).
- **Gates:** GLB 182,392 B = manifest ✓, SHA-256 `bcf891a736656217…`; 3 nodes (1 empty + `PropFloodlight_Paint`/`PropFloodlight_ink`); 2 draws, 2 materials; 956 + 956 = 1,912 tris; bounds x ±0.30, y 0..4.00, z ±0.30 exact, ink top 4.008; atlas min 40.36, 0 px < 40 (0 px < 30); ink growth max 12.7 mm; hull min dim 0.024 m; overlaps 0; 19 comps vs 21 spec rows (`Lamp_Case_L,Lamp_Lens_L` and `Lamp_Case_R,Lamp_Lens_R` welded).
- **Pass-2 delta:** `Yoke_Neck` now protrudes from the back of `Mast_Upper` (z -0.062..-0.018 vs mast z ±0.03) so it is no longer 100% inside the mast AABB, but it touches no other part: it is a 32 mm dead tab on the mast back.
- **Still open:** UV anisotropy — median 1.08x, p95 11.67x, **max 30.95x `Cable`**, `Mast_Upper` 12.65x, `Mast_Lower` 9.50x, `Mast_Collar` 6.16x; 140 tris > 5x, 50 > 10x, 30 > 20x. `Yoke_Neck` redundant/hidden-looking tab. No new render/evidence. P2: spec Done-when boxes unchecked; README \"one mm/px\" claim not met.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. UV: map `Cable` (0.024 m × 1.90 m) with u around 0.075 m and v along the full 1.90 m (30.95x → ~1x); same cylinder mapping for `Mast_Upper` (12.65x), `Mast_Lower` (9.50x), `Mast_Collar` (6.16x) — u around circumference 0.19/0.25/0.31 m, v along height.
2. Remove `Yoke_Neck` (32 tris) — `Yoke_Bar` already meets `Mast_Upper` at y 3.855..3.905 — or move it to y 3.905..3.94, x ±0.04, z -0.025..0.025 so it visibly joins bar top and mast.
3. Tick the spec Done-when boxes and update the README texel-density line.

## Loop re-check: sandbag-stack (fix pass 2, 717ebfa)

- **Date:** 2026-12-17. **Branch:** `model/prop-sandbag-stack` head `717ebfa` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** top-course bags moved x ±0.28 → ±0.29 in `layout.py` + spec; atlas untouched (min 53.97).
- **Gates:** GLB 266,292 B, SHA-256 `3d82796266626e6b…`; **manifest still 266,356 → FAIL** (64 B stale); 3 nodes (1 empty + `PropSandbagStack_Paint`/`PropSandbagStack_ink`); 2 draws, 2 materials; 1,416 + 1,416 = 2,832 tris; bounds x ±0.60, y 0..0.48, z ±0.305 exact, ink top 0.488 (ink min y -0.008 → 8 mm below ground); atlas min 53.97, 0 px < 30/40; UV median 1.04x, max 1.68x, 0 tris > 5x; ink growth max 11.5 mm; 8 welded mesh comps vs 14 spec rows (`Bag_1_x,Bag_2_x` pairs and `Bag_3_1..4` in 2 comps).
- **Pass-2 delta:** x overlap between `Bag_3_1`/`Bag_3_2` closed (now butt at x = 0: -0.58..0.0 and 0.0..0.58; was 20 mm overlap → 3,943 mm² top coplanar removed). **Still open:** front/back top rows overlap 5 mm in z — `Bag_3_1` z -0.275..0.005 vs `Bag_3_3` z 0.0..0.28, and `Bag_3_2`/`Bag_3_4` likewise → same-facing top coplanar at y = 0.48 up to 5,800 mm² (2 × 0.58 × 0.005); ground-course running-bond overlaps unchanged: `Bag_1_1,Bag_2_1` x `Bag_1_2,Bag_2_2` 0.0116 m³, `Bag_1_3,Bag_2_3` x `Bag_1_4,Bag_2_4` 0.0116, `Bag_1_2,Bag_2_2` x `Bag_1_4,Bag_2_4` 0.0019, `Bag_1_3,Bag_2_3` x `Bag_1_1,Bag_2_1` 0.0019.
- **Other open:** docs luma note says \"55 or more\" while measured min is 53.97; spec Done-when boxes unchecked. No new render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` prop-sandbag-stack `bytes` 266,356 → 266,292 (and the README bytes line).
2. Move `Bag_3_3`/`Bag_3_4` z 0.14 → 0.145 (z 0.005..0.285) so the back row butts `Bag_3_1/2` at z 0.005 — clears the 5 mm z-overlap same-facing coplanar on the y 0.48 tops; or trim `Bag_3_*` depth 0.28 → 0.27 keeping centres.
3. Change the docs luma note \"55 or more\" → 53.97 (or lift the atlas floor to 55) and tick the spec Done-when boxes.
## Loop re-check: raider-night (fix pass 2, 2f5df51)

- **Date:** 2026-12-17. **Branch:** `model/raider-night` head `2f5df51` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** `Bat_Handle` 0.42 → 0.55 long (y 1.045) and `Bat_Taper` 0.16 → 0.24 long (y 1.38) in `layout.py` + spec; GLB bytes unchanged (593,696).
- **Gates:** GLB 593,696 B = manifest ✓, SHA-256 `9dd1cd836bb77f60…` = build log ✓; 3,224 + 3,224 = 6,448 tris; 5 draws / 2 materials (owner waiver); 26 nodes = 5 mesh + 21 empties; 1 skin / 19 joints; 17 clips; bounds x ±0.36, y 0..1.86, z ±0.18; atlas min **30.40**, 0 px < 30 but **593,602 px < 40** (floor 40 not met; unchanged PNG); **spec checker PASS 1/1** (`Bat_Taper` no longer fully inside `Coat_Sleeve_Upper_R`).
- **Pass-2 delta:** round-2 spec-checker blocker **CLOSED** on the file (`Bat_Taper` y 1.26..1.50 vs `Coat_Sleeve_Upper_R` AABB y 1.14..1.46; top 40 mm clear).
- **Still open:** `Bat_Taper` still overlaps the `Coat_Sleeve_Upper_R` AABB over 0.20 of its 0.24 m length (x 0.278..0.322 inside 0.21..0.36, z ±0.022 inside -0.055..0.075) in rest pose — bat-vs-sleeve clearance needs a render; UV paint max 20.58x (`Gear_Head`, 86 tris >5x), `Gear_Bat` 8.09x, 384 tris >5x; atlas floor 40 not met (min 30.40); no fixed-head render/verifier report; Walk/Point leg-skirt clipping unverified; spec Done-when boxes unchecked.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Ship the fixed-head evidence (390x844 day/night render + verifier report) and check `Bat_Taper` vs `Coat_Sleeve_Upper_R` in Idle/Point — `Bat_Taper` y 1.26..1.50 still sits 0.20 m inside the sleeve AABB.
2. Raise the atlas luma floor to ≥40 (current min 30.40; 593,602 px < 40; `Gear_Head` tiles are the dark ones).
3. Reduce UV anisotropy on `Gear_Head` (max 20.58x, 86 tris >5x) and `Gear_Bat` (8.09x, 20 tris >5x); geometry unchanged so pass-1 UV values apply.
## Loop re-check: raider-night-b (fix pass 2, 198f660)

- **Date:** 2026-12-17. **Branch:** `model/raider-night-b` head `198f660` (runner, \"fix pass 2: audit round 2 fixes\"). **Fix scope:** `Strap_Buckle_1/2` moved z -0.085 → -0.14 in `layout.py` + spec; GLB bytes unchanged (662,932).
- **Gates:** GLB 662,932 B = manifest ✓, SHA-256 `f75daa9807903dff…` = build log ✓; 3,524 + 3,500 = 7,024 tris; 5 draws / 2 materials (waiver); 26 nodes = 5 mesh + 21 empties; 1 skin / 19 joints; 17 clips; bounds x ±0.37, y 0..1.86, z -0.43..0.19; atlas min **39.40**, 0 px < 30 (**497,210 px < 40**, floor 40 not met; unchanged PNG); **spec checker PASS 1/1** (buckles no longer inside `Torso`).
- **Pass-2 delta:** round-2 spec-checker blocker **CLOSED** on the file: `Strap_Buckle_1/2` z -0.155..-0.125 now touch the `Torso` front plane z -0.125 (Torso AABB z ±0.125), clear of the volume; they sit on `Pack_Straps_L/R` front span (z -0.19..0.25).
- **Still open:** buckle contact is AABB-level only — `Pack_Straps` stick 0.12 m out in front of `Jacket_Body` front z -0.07 and 0.065 m in front of `Torso` front z -0.125, so the buckles at z -0.14 ride the free strap length, not the jacket front (round-2 text said \"sit against the jacket front\"); UV paint max 42.17x (`Gear_Pack`, 124 tris >5x), `Gear_Jacket` 9.42x, `Gear_Head` 20.58x, 518 tris >5x; atlas min 39.40 < 40; no fixed-head render/verifier report; boot-floor contact (Walk/Point/fills) only in build log (`GROUND Point/Victory min_z 0.00000`); spec Done-when boxes unchecked; P2 `Pack_Flap` 469.9 mm² coplanar not rechecked.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Ship the fixed-head evidence (390x844 render + verifier report) and verify `Strap_Buckle_1/2` on the chest and boot-floor contact in Walk/Point/fills.
2. Raise the atlas luma floor to ≥40 (current min 39.40; 497,210 px < 40).
3. Reduce UV anisotropy on `Gear_Pack` (max 42.17x, 124 tris >5x), `Gear_Head` (20.58x) and `Gear_Jacket` (9.42x); optionally trim `Pack_Straps_L/R` depth 0.44 → 0.32 (z -0.13..0.19) so straps end at the torso front and buckles sit on the strap ends.

## Loop re-check: raider-night-c (fix pass 3 code only, built head 11f7f23)

- **Date:** 2026-12-17. **Branch:** `model/raider-night-c` head `1c2b7ae` is the coder commit \"fix pass 3 code for raider-night-c\" (`apply3.py`) on top of the built head `11f7f23`; **build is unchanged (GLB 685,728 B, SHA-256 `9afe6869d488dfc6…`, same as pass 1 build).**
- **Gates:** GLB 685,728 B = manifest ✓; 5 primitives, 2 materials (waiver); 3,564 + 3,564 = 7,128 tris; 26 nodes = 5 mesh + 21 empties; 1 skin / 17 clips; atlas min **39.40**, 0 px < 30 but **484,177 px < 40** (floor 40 not met); **spec checker FAIL 0/1**: header Bounds x -0.24..0.38 and Size (0.62, 1.115, 1.86) and Collision box disagree with part-table AABB x -0.38..0.38 (0.76 wide); Done-when boxes are `- [x]` so 3 rows report missing.
- **Open:** spec header/collision bounds + Done-when form; atlas floor 40; pass-3 UV fix not built; no render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Fix `models/specs/raider-night-c.md`: header Bounds x -0.24..0.38 → -0.38..0.38, Size (0.62, 1.115, 1.86) → (0.76, 1.115, 1.86), Collision box x -0.24..0.38 → -0.38..0.38; restore the Done-when rows to `- [ ]` so `check_model_spec.py` passes 1/1.
2. Raise the atlas luma floor to ≥40 in `paint_atlas.py` and re-run it (min 39.40, 484,177 px < 40).
3. Run the pass-3 build (apply3.py) so the UV fix lands in the GLB, then attach render evidence.

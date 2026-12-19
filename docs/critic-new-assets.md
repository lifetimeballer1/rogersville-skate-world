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
## First audit: workbench-crafting (head 50101fd)

- **Date:** 2026-12-19. **Model PR:** #111 `model/workbench-crafting`, live head `50101fd313fd1bba42af2b56520878dd0967d22b` (commit `workbench-crafting fix pass 2: audit round 2 fixes`; earlier `7c789e9 atlas luma floor 41`, `6b89b73` / `37a1214` fix pass 1, `5d23005` rebuild; confirmed with `git ls-remote`). Note: the requested branch name `model/prop-workbench-crafting` does not exist; the live branch is `model/workbench-crafting`. **Audit branch:** `audit/workbench-crafting-first` off `origin/feat/rogersville-skate-world` at `8e4f51c`. **Asset:** `models/workbench-crafting/workbench-crafting.glb` 270,032 B, SHA-256 `ae42f673db429d024a469056e0e533cf5ee1933054b9d4675b88bf3386a86f57`; atlas `models/workbench-crafting/workbench-crafting-paint.png` 44,557 B (1024 px, 31 tiles); `workbench-crafting.blend` 211,276 B. First judge pass under the two-agent loop for this prop (the last of the 9 props).
- **Skills used:** `create-game-assets` (real GLB/atlas parse, UV-in-tile check, per-tile crop and view, luma/near-black scan, colour-count/pad/filler measurement, geometry/contact check, reference-sheet comparison), `gamedev-craft-visual-readability` (phone-scale read check: value bands, silhouette and line survival at 390 px, grayscale check), `pstack-agent-direction` way (hard gates first, artifact evidence, PASS/ISSUES/BLOCKED, decision log, exact fixes by part name).
- **Ref sheet check (Jesce's rule):** the ref sheet exists and is in the repo: `refs/roger-workbench-crafting-ref-sheet.webp` (Workbench Crafting prop sheet v1.2, Drive Refs; asset PROP_WRK_001, 1,408 × 1,760, 700,238 B, SHA `0284db18…`). Viewed the full sheet and quadrants. Ref shows: 180 cm wide × 85 cm deep timber workbench, top 92 cm, pegboard 65 cm, lamp top 200 cm, vise 18 cm; 4 legs, front apron, lower shelf with green metal toolbox and "PARTS" wooden crate; back pegboard with frame and peg posts; tools on the pegboard (hammer, 2 wrenches, saw, pliers, screwdrivers, tape measure, plus a pencil cup, level, chisels and small parts tray); cast-iron bench vise on the front-left corner of the top; **articulated sage work lamp on the left side** (round base, arm, joint, green shade, warm lens); enamel mug, rolled plans sheet, rope coil, small parts tray; **skateboard leaning on the right side** (deck vertical, trucks and wheels visible, top near the worktop height); **back view shows a hanging apron/bag on the right side** and a small crate on the shelf. Build vs ref: 1.80 × 0.85 × 2.00 m, top y 0.88..0.96, 4 legs, apron recessed 5 mm, shelf y 0.31..0.39, pegboard 1.70 × 0.65 with posts, 7 tools flush on the pegboard, vise at front-left (-0.70, -0.28), mug, plans, rope, toolbox + handle, parts bin, lamp base/arm/joint/shade, skateboard standing on the ground at +X touching Leg_BR. Differences: (1) the **lamp is on the right side** (x 0.70) while the ref shows it on the left; (2) the ref's **hanging apron/bag on the right side** has no part in the build; (3) the ref skateboard is taller (top near the worktop) and leans on the right end, the build deck is 0.78 m tall standing on the ground; (4) the ref has more pegboard tools (pencil cup, level, chisels, small parts tray) than the build's 7 tools + mug/rope/parts bin; (5) the ref "PARTS" lettering is replaced by a blank label (spec: no lettering). All are **spec-table choices** (the spec rows place the lamp at x 0.70, have no apron bag, set the deck at 0.78 m and list the 31 parts), so they are flagged P2 for the spec owner, not scored as build errors.
- **Artifact verified directly:** GLB 270,032 B, SHA-256 `ae42f673…`; 3 nodes (`WorkbenchCrafting_ink`, `WorkbenchCrafting_Paint`, `Workbench_Crafting_Root` with children the two meshes); 2 meshes: ink 1,544 tris `POSITION/NORMAL/TEXCOORD_0` (material 0, no `COLOR_0`), paint 1,544 tris `POSITION/NORMAL/TEXCOORD_0/COLOR_0` (material 1); 2 materials (`ink` metallic 0, `KHR_materials_specular` specularFactor 0, roughness default 1.0; `mat_workbench-crafting` roughness 0.95, metallic 0, double-sided, specular 0.20); 3,088 tris, 2 draws, 1 image (44,557 B, embedded = file, SHA `b86be91f…`); paint POS x ±0.90, y 0..2.00, z ±0.425; ink POS x ±0.9084, y 0..2.008, z ±0.433; scene extras `audit_class=prop`, `audit_size_m=1.80,0.85,2.00`, `audit_expected_parts` lists all 31 parts; build.log `parts ok n=31 tris=1544 steps=[367, 86, 359]`, `PAINT bounds x -0.9000..0.9000 y 0.0000..2.0000 z -0.4250..0.4250`, `INK src_verts=834 src_tris=1544 -> verts=834 tris=1544 maxdisp=0.0159 clamped=0 grounded=41 dropped_inner=812`, `EXPORTED ... 270032 ... sha256=ae42f673...`, `BUILD_DONE`; `tools/check_model_spec.py` -> `PASS workbench-crafting / 1/1 specs pass`; all 31 spec rows match `L.PARTS` on size, pos, tris, colour hex. Paint UVs u 0.00195..0.97070, v 0.00195..0.65680; **all 1,827 UV verts inside a tile rect, all 31 tiles used** (v measured from top, no flip); 2 px pad, min gap 4 px.
- **Atlas:** 1024 × 1024 RGB; **PIL `convert("L")` min 41**, max 223, mean 75.86, **9,886 px < 44** (9,886 px < 44.5); **Rec.709 min 40.69**, 9,886 px < 44; near-black (RGB max < 25) 0 px; no lettering. 31 **square** tiles, 2 px pad, max x 994 / max y 686, tile area 568,320 px (54.2% of canvas); 45.8% flat dark background RGB (50, 44, 38) below y 686; **1,999 px outside the tile rects are not background** (2 px bleed strips at tile edges, e.g. row y 0 RGB (169, 137, 115); 189 of them < 44). Per-tile: Bench_Top 256² (28 colours, min 45 / Rec 44.25, 0 px < 44), Pegboard 256² (19, min 55 / 53.75), Skateboard 256² (32, min 54 / 53.75), Lamp_Shade 192² (20, min 41 / 42.07, **229 px < 44**), Lower_Shelf 192² (26, min 41 / 40.69, **1,646 px < 44**), Parts_Bin 192² (30, min 53 / 51.82), Toolbox 192² (23, min 41 / 42.07, **313 px < 44**), Apron_Front 160² (24, min 41 / 40.69, **488 px < 44**), Vise_Body 160² (17, min 43 / 41.39, **6,246 px < 44**), Plans_Paper 128² (12, min 55 / 53.75), Rope_Coil 128² (10, min 51 / 50.02), Saw 128² (19, min 68 / 63.60), Hammer_Head 96² (15, min 53 / 53.09), Lamp_Base 96² (11, min 47 / 48.28), Leg_BL 96² (24, min 41 / 40.69, **124 px < 44**), Leg_BR 96² (21, min 41 / 40.69, **123 px < 44**), Leg_FL 96² (23, min 41 / 40.69, **140 px < 44**), Leg_FR 96² (22, min 41 / 40.69, **139 px < 44**), Mug 96² (15, min 78 / 73.15), Toolbox_Handle 96² (14, min 54 / 54.30), Vise_Jaw 96² (14, min 54 / 54.30), Hammer_Handle 64² (22, min 50 / 48.61), Lamp_Arm 64² (14, min 47 / 48.28), Lamp_Joint 64² (11, min 47 / 48.28), Peg_Post_L 64² (20, min 41 / 40.69, **125 px < 44**), Peg_Post_R 64² (18, min 41 / 40.69, **124 px < 44**), Pliers 64² (16, min 51 / 51.02), Screwdriver 64² (16, min 76 / 76.02), Tape_Measure 64² (17, min 55 / 53.75), Wrench_1 64² (15, min 54 / 54.30), Wrench_2 64² (15, min 54 / 54.30). 11 tiles are under 44 (9,697 px inside tiles + 189 px in the bleed strips = 9,886 px).
- **Wavy look check (atlas and all 31 tile crops viewed):** wavy on every tile. Bench_Top (28 colours): rust blobs, dark oil blobs, worn-edge blobs, knots, saw cuts, scratches, 3 hatch passes, wear. Pegboard (19): 3 hatch passes, wear, scratches, smear marks, dot grid. Skateboard (32): rust blobs, hatch, wear, scratches, truck/wheel marks. Lamp_Shade (20): hatch, scratches, wear. Lower_Shelf (26): dust blobs, hatch, wear, scratches. Parts_Bin (30): hatch, scratches, wear. Toolbox (23): rust blobs, hatch, wear. Apron_Front (24): 3 hatch passes, wear, scratches. Vise_Body (17): rust blobs, hatch, wear. Plans_Paper (12): hatch, scratches. Rope_Coil (10): hatch, scratches. Saw (19): rust blobs, hatch, wear. Hammer_Head (15): hatch, wear. Lamp_Base (11): hatch, wear. Legs (21–24): hatch, mud blobs, wear, scratches. Mug (15): rust blobs, hatch. Toolbox_Handle (14): hatch, wear. Vise_Jaw (14): hatch, wear. Hammer_Handle (22): hatch, wear. Lamp_Arm (14): hatch, wear. Lamp_Joint (11): hatch, wear. Peg_Post_L/R (18–20): hatch, wear. Pliers (16): hatch, wear. Screwdriver (16): hatch, wear. Tape_Measure (17): hatch, wear. Wrench_1/2 (15): hatch, wear. No tile shows clean 3 value bands with crisp seams and fasteners; every tile has hatch strokes, wear, blobs or smear marks.
- **Precheck / luma assert:** **no precheck script** in `models/workbench-crafting/build/` (`apply_docs.py`, `build.log`, `build_workbench_crafting.py`, `layout.py`, `paint_atlas.py`, `strip_glb_extras.py` only; `models/fixpass/workbench-crafting/` has only `apply2.py`). The luma assert is **weaker than PIL ≥ 44**: `paint_atlas.py` does `lift_luma(IMG, 41)` on Rec.601 luma only and `assert _minl >= 36.0`; the build passed with PIL min 41 and 9,886 px under 44 (Vise_Body 43, Lower_Shelf 41, Apron_Front 41, Toolbox 41, Lamp_Shade 41, Legs 41, Peg_Posts 41). Caps were **not lifted to fit the checker**: spec Done-when `Budget` keeps class caps 4,000 / 8,000 / 2 / 1,024 KB (actuals 1,544 / 3,088 / 2 / 270,032 B pass both old and current caps).
- **Previous fix-list items (fix pass 1/2):** tools flush on the pegboard front face (tool back z 0.375 = pegboard front 0.375); Tape_Measure x 0.635..0.735 clear of Peg_Post_R (x 0.76..0.84); tool cross-sections ≥ 32 mm; shelf spans z -0.30..0.30 on the leg rows; apron recessed 5 mm behind the leg fronts; skateboard deck stands on the ground at x 0.85..0.89, z 0.08..0.30 touching Leg_BR; Plans/Rope separated (plans z -0.315..0.035, rope z 0.05..0.35); Lamp_Joint wraps the arm at y 1.36..1.44; 31 parts / 1,544 tris. All closed.
- **Not verified:** `workbench-crafting.blend`; Blender rebuild not run. No renders and no 390 × 844 shot exist, so the in-game read is **not verified**.

### Hard gates

| Gate | Cap | Measured | Result |
|---|---|---|---|
| Paint tris | ≤ 6,000 | 1,544 | PASS |
| Ink + paint total | ≤ 20,000 | 1,544 + 1,544 = 3,088 | PASS |
| Draws / materials | ≤ 3 / 2 | 2 / 2 | PASS |
| GLB size | < 1.5 MB | 270,032 B | PASS |
| Atlas | one 1024 px | 1,024 × 1,024 RGB, 31 square tiles, embedded = file (44,557 B) | PASS |
| Atlas min luma | ≥ 40, PIL ≥ 44 | Rec.709 **40.69** (passes 40 by 0.69); **PIL min 41** (max 223, mean 75.86), **9,886 px < 44**, 0 px < 40 | **FAIL** — PIL min 41 < 44; 9,886 px below 44 (Vise_Body 6,246 px min 43, Lower_Shelf 1,646 px min 41, Apron_Front 488 px min 41, Toolbox 313 px min 41, Lamp_Shade 229 px min 41, Leg_FL 140, Leg_FR 139, Leg_BL 124, Leg_BR 123, Peg_Post_L 125, Peg_Post_R 124, all min 41; plus 189 px in 2 px bleed strips outside tile rects) |
| Near-black | none | RGB max < 25: 0 px | PASS |
| Lettering | none | no text; blank parts-bin label; blank plans sheet | PASS |
| Ink growth | ≤ 45 mm | `maxdisp=0.0159 m` = 15.9 mm, `clamped=0`, `grounded=41`; GLB ink x ±0.9084, y 2.008, z ±0.433 = 8 mm grow | PASS |

### Five-part score (2 pts each, PASS or FAIL)

| Part | Score | Verdict | Evidence |
|---|---|---|---|
| Hard gates | 0/2 | FAIL | Atlas luma fails: PIL `convert("L")` min is **41** (max 223, mean 75.86) and **9,886 px are below 44**. Worst: Vise_Body 6,246 px min 43 (Rec.709 41.39), Lower_Shelf 1,646 px min 41 (40.69), Apron_Front 488 px min 41, Toolbox 313 px min 41 (42.07), Lamp_Shade 229 px min 41 (42.07), Leg_FL 140, Leg_FR 139, Leg_BL 124, Leg_BR 123, Peg_Post_L 125, Peg_Post_R 124 (all min 41 / 40.69), plus 189 px < 44 in the 2 px bleed strips outside tile rects. Rec.709 min is **40.69**, passing 40 by 0.69 only. `lift_luma(IMG, 41)` runs on Rec.601 with `assert _minl >= 36.0` and no saved-PNG 44 assert. All other caps pass: paint 1,544, ink 1,544, total 3,088, 2 draws, 2 materials, 270,032 B < 1.5 MB, one embedded 1024 atlas, no near-black (0 px RGB max < 25), no lettering, ink 15.9 mm ≤ 45 mm. |
| Spec match | 0/2 | FAIL | **Rows pass:** `check_model_spec.py` PASS 1/1; all 31 spec rows match `L.PARTS` exactly on size, pos, colour hex and tris (Bench_Top 108, Leg_FL/FR/BL/BR 44 each, Apron_Front 44, Lower_Shelf 56, Pegboard 92, Peg_Post_L/R 36 each, Hammer_Head 36, Hammer_Handle 28, Wrench_1 36, Wrench_2 32, Saw 48, Pliers 32, Screwdriver 28, Tape_Measure 24, Vise_Body 60, Vise_Jaw 36, Lamp_Base 32, Lamp_Arm 24, Lamp_Joint 32, Lamp_Shade 80, Mug 32, Plans_Paper 28, Rope_Coil 60, Toolbox 92, Toolbox_Handle 28, Parts_Bin 68, Skateboard 160 = 1,544 = budget = GLB paint = ink); nodes `Workbench_Crafting_Root`/`WorkbenchCrafting_Paint`/`WorkbenchCrafting_ink` exact; bounds x -0.9..0.9, y 0..2, z -0.425..0.425 exact; scene extras list all 31 parts; 31 hull / 0 detail; ref sheet is in the repo at `refs/roger-workbench-crafting-ref-sheet.webp` (verified); cap numbers pass. **Docs stale/wrong:** (1) PR #111 title/body are the original rebuild: body says GLB 271,396 B (actual 270,032 B), SHA `d6f41093…` (actual `ae42f673…`), blend 202,966 B (actual 211,276 B), atlas 50,290 B (actual 44,557 B), 30 parts / 1,512 tris / 30 tiles (actual 31 parts / 1,544 tris / 31 tiles), maxdisp 0.0163 / 816 verts / 40 grounded / 788 dropped (actual 0.0159 / 834 / 41 / 812), "Every tile has 3 value bands + ink hatching on the dark band and broad brush marks", "ref sheet `refs/roger-workbench-crafting-ref-sheet.webp` is not in the repo tree" (false: it is in `refs/`), and "Not verified … no GLB inspection"; it does not mention fix pass 1/2 (tools flush, Tape_Measure clear, shelf span, apron recess, skateboard deck on ground, Lamp_Joint). (2) README is fix pass 1 text: ends "GLB 270,016 bytes, SHA-256 `27eea924…`" (actual 270,032 B / `ae42f673…`); says "painter art squeezed into the face band with end-grain filler, round nail heads, every atlas pixel luma >= 36 (floor lift 40)" (actual PIL min 41, still < 44; filler and round nails present); no fix pass 2 note. (3) manifest entry bytes is 270,016 = fix pass 1, actual 270,032 (off by 16). (4) COORDINATION has only the rebuild line (271,396 B, `d6f41093…`) and the fix pass 1 line (270,016 B, `27eea924…`); **no line for head `50101fd` / 270,032 B / `ae42f673…`**. (5) Spec header cites the ref correctly, but the spec ink text is false (says roughness 0.95, specular 0.10, 3-step `Col` on `ink`; build uses roughness 1.0, specular 0, backface cull, no `COLOR_0`; README notes the deviation, spec not updated); spec Sheet traps says "1,482 paint + 1,482 ink = 2,964 total" while Done-when and the build use 1,544 + 1,544 = 3,088; spec has no Current pass gates line (only old caps 4,000 / 8,000 / 2 / 1,024 KB), no Atlas section and no fix pass notes beyond the Fix pass 1 bullet. (6) No precheck script; no saved-PNG luma assert at 44. |
| Style / ink | 0/2 | FAIL | **Wavy look on all 31 tiles** (atlas and all 31 crops viewed): Bench_Top (28 colours) = rust blobs, dark oil blobs, worn-edge blobs, knots, saw cuts, scratches, 3 hatch passes, wear; Pegboard (19) = 3 hatch passes, wear, scratches, smear marks; Skateboard (32) = rust blobs, hatch, wear, scratches; Lamp_Shade (20) = hatch, scratches, wear; Lower_Shelf (26) = dust blobs, hatch, wear, scratches; Parts_Bin (30) = hatch, scratches, wear; Toolbox (23) = rust blobs, hatch, wear; Apron_Front (24) = 3 hatch passes, wear, scratches; Vise_Body (17) = rust blobs, hatch, wear; Plans_Paper (12) = hatch, scratches; Rope_Coil (10) = hatch, scratches; Saw (19) = rust blobs, hatch, wear; Hammer_Head (15) = hatch, wear; Lamp_Base (11) = hatch, wear; Legs (21–24) = hatch, mud blobs, wear, scratches; Mug (15) = rust blobs, hatch; Toolbox_Handle (14) = hatch, wear; Vise_Jaw (14) = hatch, wear; Hammer_Handle (22) = hatch, wear; Lamp_Arm (14) = hatch, wear; Lamp_Joint (11) = hatch, wear; Peg_Post_L/R (18–20) = hatch, wear; Pliers (16) = hatch, wear; Screwdriver (16) = hatch, wear; Tape_Measure (17) = hatch, wear; Wrench_1/2 (15) = hatch, wear. No tile shows clean 3 value bands with crisp seams/fasteners; every tile has hatch strokes, wear, blobs or smear marks. |
| Paint / atlas | 0/2 | FAIL | Atlas 1024 embedded = file and 31 tiles = 31 parts, but all 31 tiles are **square** and **27 of 31 carry `_filler`** (`_filler` runs on every part with `UV_BAND < 1`): Apron_Front 93% filler (face band ~11 px of 160), Lamp_Arm 92% (~5 px of 64), Peg_Post_L/R 89% (~7 px of 64), Legs 86% (~13 px of 96), Hammer_Handle 85% (~9 px of 64), Wrench_1 82% (~11 px of 64), Screwdriver 81% (~12 px of 64), Toolbox_Handle 80% (~19 px of 96), Wrench_2 75% (~16 px of 64), Skateboard 72% (~72 px of 256), Saw 67% (~43 px of 128), Pliers 64% (~23 px of 64), Lower_Shelf 62% (~72 px of 192), Pegboard 62% (~98 px of 256), Hammer_Head 56% (~42 px of 96), Bench_Top 53% (~121 px of 256), Toolbox 38% (~118 px of 192), Plans_Paper 30% (~90 px of 128), Parts_Bin 27% (~140 px of 192), Vise_Body 21% (~126 px of 160), Tape_Measure 20% (~51 px of 64), Mug 17% (~80 px of 96), Lamp_Shade 12% (~168 px of 192), Vise_Jaw 10% (~86 px of 96); only Lamp_Base, Lamp_Joint and Rope_Coil (UV_BAND 1.0) are full-tile. Atlas has 45.8% flat dark background below y 686 (max x 994, max y 686, coverage 54.2%) and 1,999 px of non-background bleed outside the tile rects (189 px < 44). Luma floor 41 is Rec.601 only and leaves 9,886 px < 44 on 11 tiles + bleed. `paint_atlas.py` still contains `hatch`, `blobs`, `wear`, `_filler` and `lift_luma(IMG, 41)` with `assert _minl >= 36.0`. |
| Raised form / detail | 2/2 | PASS | Real 31-part build: Bench_Top 1.80 × 0.08 × 0.85 m at y 0.88..0.96 (108 tris); 4 oct legs 0.12 × 0.88 × 0.12 at (±0.82, ±0.36), y 0..0.88 (44 each); Apron_Front 1.70 × 0.12 × 0.08 at z -0.415..-0.335, y 0.76..0.88 (5 mm behind leg fronts, 44); Lower_Shelf 1.60 × 0.08 × 0.60 at y 0.31..0.39, z ±0.30, x ±0.80 (overlaps leg rows 4 cm, 56); Pegboard 1.70 × 0.65 × 0.04 at y 0.995..1.645, z 0.375..0.415 (92); Peg_Post_L/R 0.08 × 0.74 × 0.06 at x ±0.80, y 0.90..1.64, z 0.36..0.42 (36 each, meet top 0.88..0.96); 7 tools flush on the pegboard front z 0.375: Hammer_Head 0.16 × 0.07 × 0.05 at (-0.55, 1.45, 0.35) + Hammer_Handle 0.05 × 0.34 × 0.04 at (-0.55, 1.25, 0.355) (overlap 5 mm), Wrench_1 0.06 × 0.34 × 0.04 at (-0.25, 1.32), Wrench_2 0.07 × 0.28 × 0.04 at (-0.08, 1.30), Saw 0.14 × 0.42 × 0.04 at (0.18, 1.34), Pliers 0.08 × 0.22 × 0.04 at (0.42, 1.30), Screwdriver 0.05 × 0.26 × 0.04 at (0.60, 1.30), Tape_Measure 0.10 × 0.08 × 0.05 at (0.685, 1.52, 0.35) clear of Peg_Post_R (x 0.76..0.84); Vise_Body 0.28 × 0.20 × 0.22 at (-0.70, 1.06, -0.28) on top y 0.96 + Vise_Jaw 0.20 × 0.10 × 0.18 at (-0.70, 1.21, -0.28) on body top 1.16; Lamp_Base 0.18 × 0.06 × 0.18 at (0.70, 0.99, 0.22) on top y 0.96, Lamp_Arm 0.06 × 0.76 × 0.06 at (0.70, 1.40, 0.22) y 1.02..1.78, Lamp_Joint 0.12 × 0.08 × 0.12 at (0.70, 1.40, 0.22) y 1.36..1.44 wrapping the arm, Lamp_Shade 0.32 × 0.22 × 0.28 at (0.62, 1.89, 0.22) y 1.78..2.00 on arm top; Mug 0.10 × 0.12 × 0.10 at (-0.32, 1.02, -0.20) on top; Plans_Paper 0.50 × 0.04 × 0.35 at (0.05, 0.98, -0.14) on top; Rope_Coil 0.30 × 0.10 × 0.30 at (0.44, 1.01, 0.20) on top (1.5 cm clear of plans in z, 2 cm clear of lamp base in x); Toolbox 0.65 × 0.32 × 0.40 at (-0.35, 0.55, 0.04) on shelf top 0.39 + Toolbox_Handle 0.30 × 0.06 × 0.06 at (-0.35, 0.74, 0.04) on toolbox top 0.71; Parts_Bin 0.55 × 0.28 × 0.40 at (0.35, 0.53, 0.04) on shelf top 0.39 (10 cm gap to toolbox); Skateboard 0.04 × 0.78 × 0.22 at (0.87, 0.39, 0.19) x 0.85..0.89, y 0..0.78, z 0.08..0.30, on the ground and touching Leg_BR (x 0.76..0.88, z 0.30..0.42). Bounds x ±0.90, y 0..2.00, z ±0.425 = collision box. Ink 15.9 mm, grounded 41. P2: ref shows the lamp on the left, a hanging apron/bag on the right side in the back view, a taller skateboard, and more pegboard tools (pencil cup, level, chisels, small parts tray) — spec-table layout. P3: Peg_Post_L/R y 0.90..1.64 overlap the top (0.88..0.96) by 6 cm; spec-driven. |
| **Total** | **2/10** | **FAIL** | 0 + 0 + 0 + 0 + 2 = 2/10. Pass mark 8/10. Only raised form passes. |

### Exact fix list (by part name)

1. **All 31 tiles — luma floor:** lift on the real PIL `convert("L")` value (floor 45.5) and Rec.709 (floor 45.0), as in the garden-plot, board-stack, planter, sandbag, steel-drum and tarped-crate passes; replace `lift_luma(IMG, 41)` and `assert _minl >= 36.0` with saved-PNG asserts PIL ≥ 44.5 and Rec.709 ≥ 44 plus per-tile asserts. Fix the 11 tiles now under 44: **Vise_Body** (min 43 / Rec 41.39, 6,246 px < 44), **Lower_Shelf** (min 41 / 40.69, 1,646 px), **Apron_Front** (min 41, 488 px), **Toolbox** (min 41 / 42.07, 313 px), **Lamp_Shade** (min 41 / 42.07, 229 px), **Leg_FL** (140 px), **Leg_FR** (139 px), **Leg_BL** (124 px), **Leg_BR** (123 px), **Peg_Post_L** (125 px), **Peg_Post_R** (124 px) (all min 41 / 40.69); also remove the 2 px bleed strips outside the tile rects (189 px < 44). Report PIL min, max and Rec.709 min in README, spec and PR.
2. **Bench_Top:** remove rust blobs, dark oil blobs, worn-edge blobs, knots, saw cuts, scratches, 3 hatch passes and wear. Paint 3 hard bands, 2 crisp plank joint lines, crisp edge lines, 4 square nail heads, at most 1 crisp rust patch and 1 crisp saw cut.
3. **Pegboard:** remove 3 hatch passes, wear, scratches and smear marks. Keep crisp frame lines and a regular grid of small square hole dots; 3 hard bands, 1 crisp frame line, 2 square fasteners.
4. **Skateboard:** remove rust blobs, hatch, wear and scratches. Paint 3 hard bands, crisp deck edge lines, 2 crisp truck bars with 4 flat wheels, 1 crisp grip band; no blobs.
5. **Lamp_Shade:** remove hatch, scratches and wear. Paint 3 hard bands, crisp vertical rib lines, crisp rim line, 1 crisp warm lens band; no hatch.
6. **Lower_Shelf:** remove dust blobs, hatch, wear and scratches. Paint 3 hard bands, 2 crisp joint lines, 2 square fasteners, at most 1 crisp dust band.
7. **Parts_Bin:** remove hatch, scratches and wear. Paint 3 hard bands, 2 crisp plank joint lines, 1 crisp blank label rectangle, 2 square nails.
8. **Toolbox:** remove rust blobs, hatch and wear. Paint 3 hard bands, crisp lid seam line, 2 crisp square latches, at most 1 crisp rust patch.
9. **Apron_Front:** remove 3 hatch passes, wear and scratches. Paint 3 hard bands, 1 crisp joint line, 2 square fasteners.
10. **Vise_Body:** remove rust blobs, hatch and wear. Paint 3 hard bands, crisp jaw/body seam lines, at most 1 crisp rust patch; raise the dark rust base so PIL min ≥ 48.
11. **Plans_Paper:** remove hatch and scratches. Paint 3 hard bands, crisp paper edge lines, 3 crisp straight palette lines, 1 crisp fold line.
12. **Rope_Coil:** remove hatch and scratches. Paint 3 hard bands, crisp flat concentric coil rings, 1 crisp end line.
13. **Saw:** remove rust blobs, hatch and wear. Paint 3 hard bands, crisp blade edge, crisp tooth row, crisp handle shape, at most 1 crisp rust patch.
14. **Hammer_Head, Hammer_Handle, Wrench_1, Wrench_2, Pliers, Screwdriver, Tape_Measure:** remove hatch, wear and scratches; paint 3 bands + crisp edge lines + 1 crisp grip/face band each; square fasteners where present.
15. **Leg_FL, Leg_FR, Leg_BL, Leg_BR, Peg_Post_L, Peg_Post_R:** remove hatch, mud blobs, wear and scratches; paint 3 bands + 1 crisp joint line + 1 crisp base band; raise the dark base so PIL min ≥ 48.
16. **Lamp_Base, Lamp_Arm, Lamp_Joint, Mug, Toolbox_Handle, Vise_Jaw:** remove hatch, wear, rust blobs and scratches; paint 3 bands + crisp edge lines (Mug: 1 crisp rim line; Vise_Jaw: crisp jaw line + screw circle; Lamp_Joint: crisp knob circle).
17. **All 31 tiles — atlas repack:** delete `_filler`; repack as rectangular face-band tiles (width = TILE_PX, height = round(width × UV_BAND); e.g. Apron_Front 160 × 11, Lamp_Arm 64 × 5, Peg_Post_L/R 64 × 7, Legs 96 × 13, Hammer_Handle 64 × 9, Wrench_1 64 × 11, Screwdriver 64 × 12, Toolbox_Handle 96 × 19, Wrench_2 64 × 16, Skateboard 256 × 72, Saw 128 × 43, Pliers 64 × 23, Lower_Shelf 192 × 72, Pegboard 256 × 98, Hammer_Head 96 × 42, Bench_Top 256 × 121, Toolbox 192 × 118, Plans_Paper 128 × 90, Parts_Bin 192 × 140, Vise_Body 160 × 126, Tape_Measure 64 × 51, Mug 96 × 80, Lamp_Shade 192 × 168, Vise_Jaw 96 × 86; use fixed minimum strip heights for very thin bands like the garden-plot stakes) and normalise box UV v by `UV_BAND`; remove the 45.8% empty background below y 686 and the 2 px bleed strips outside tile rects.
18. **Docs/PR truth:** (a) PR #111: rewrite title/body for the next head (270,032 B or newer, SHA `ae42f673…` or newer, blend 211,276 B, 31 parts, 1,544 + 1,544 = 3,088 tris, 31 tiles, fix pass 1/2 notes, real checks, clean atlas claims only after repaint, state no renders; cite the ref sheet `refs/roger-workbench-crafting-ref-sheet.webp`, which is in the repo). (b) README: replace 270,016 B / SHA `27eea924…` with the new bytes/SHA; replace "every atlas pixel luma >= 36 (floor lift 40)" and "end-grain filler" with the measured PIL/Rec.709 min and the clean rectangular repack; add a fix pass 2 note. (c) `manifest.json`: bytes 270,016 → 270,032. (d) COORDINATION: add the missing fix pass 2 line for `50101fd` (270,032 B, `ae42f673…`, 31 parts, 1,544 tris, maxdisp 0.0159, grounded 41). (e) Spec: fix ink material text (roughness 1.0, specular 0, backface cull, no `COLOR_0`, `Col` on paint only); fix Sheet traps "1,482 paint + 1,482 ink = 2,964" to 1,544 + 1,544 = 3,088; add Current pass gates 6,000 / 20,000 / 3 / 1.5 MB beside the checker-matched Budget line; add an Atlas section and fix pass notes.
19. **Ref alignment (spec owner decision):** the ref sheet shows the lamp on the left side, a hanging apron/bag on the right side in the back view, a taller skateboard leaning on the right end, and more pegboard tools (pencil cup, level, chisels, small parts tray). The build follows the spec table (lamp at x 0.70 right, no apron bag, 0.78 m deck, 7 tools + mug/rope/parts bin). Either confirm the spec layout or update the spec rows.
20. **Evidence / precheck:** add `models/workbench-crafting/build/precheck_layout.py` (parts tris/volume/AABB, bounds, contacts, tile pack, saved-PNG luma PIL ≥ 44.5 / Rec.709 ≥ 44) and run it -> `PRECHECK_OK`; add front/back/top renders and a 390 × 844 shot (none exist, so the in-game read is not verified).

### Plain decision log

- 2026-12-19, `git ls-remote`: `model/workbench-crafting` = `50101fd313fd1bba42af2b56520878dd0967d22b` (fix pass 2); requested branch `model/prop-workbench-crafting` does not exist. GLB 270,032 B SHA `ae42f673…`; 3 nodes, 2 meshes, 2 materials, 1,544 + 1,544 = 3,088 tris, 2 draws, one 1024 atlas embedded = file (44,557 B), 31 square tiles, max x 994 / max y 686, 2 px pad, UVs all in tile rects (1,827/1,827, 31 tiles used), scene extras list 31 parts, bounds exact. `check_model_spec.py` PASS 1/1; 31 rows match.
- 2026-12-19, ref check: `refs/roger-workbench-crafting-ref-sheet.webp` is in the repo; viewed full sheet + quadrants (PROP_WRK_001 v1.2: 180 × 85 cm bench, top 92 cm, pegboard 65 cm, lamp top 200 cm, vise 18 cm, lamp on the left, hanging apron/bag on the right in back view, taller skateboard on the right, more pegboard tools). Build follows the spec table (lamp at x 0.70 right, no apron bag, 0.78 m deck, 7 tools); ref divergence flagged P2 for the spec owner, not scored as a build error.
- 2026-12-19, atlas parse: Rec.709 40.69, PIL **41** (max 223, mean 75.86), **9,886 px < 44**, near-black 0, no lettering. 31 square tiles, 2 px pad, 45.8% empty dark background below y 686, 1,999 px bleed outside tile rects (189 px < 44); `_filler` on 27 of 31 tiles (Apron_Front 93%, Lamp_Arm 92%, Peg_Posts 89%, Legs 86%, Hammer_Handle 85%, Wrench_1 82%, Screwdriver 81%, Toolbox_Handle 80%, Wrench_2 75%, Skateboard 72%, Saw 67%, Pliers 64%, Lower_Shelf 62%, Pegboard 62%, Hammer_Head 56%, Bench_Top 53%, Toolbox 38%, Plans_Paper 30%, Parts_Bin 27%, Vise_Body 21%, Tape_Measure 20%, Mug 17%, Lamp_Shade 12%, Vise_Jaw 10%). Result: hard 0/2, paint 0/2.
- 2026-12-19, viewed atlas + 31 tile crops, read `paint_atlas.py`: hatch/blobs/wear/rust bloom/scratches/knots/saw cuts/smear marks on every tile; `lift_luma(IMG, 41)` with `assert _minl >= 36.0`. Result: style 0/2.
- 2026-12-19, checked docs: PR #111 body old rebuild (271,396 B, SHA d6f41093, 30 parts, 1,512 tris, 30 tiles, hatching claim, "ref not in repo tree"); README 270,016 B / SHA 27eea924 / luma >= 36 / filler / round nails; manifest 270,016 vs actual 270,032; COORDINATION rebuild + fix pass 1 lines only, no line for `50101fd`; spec ink text false, Sheet traps says 1,482 + 1,482 = 2,964 vs actual 1,544 + 1,544 = 3,088, old caps, no Current pass gates / Atlas / fix notes; no precheck; no renders. Result: spec 0/2.
- 2026-12-19, checked layout: 31 real parts, top y 0.88..0.96, legs y 0..0.88, apron recessed 5 mm, shelf y 0.31..0.39 on leg rows, pegboard y 0.995..1.645 on posts, 7 tools flush at z 0.375, Tape_Measure clear of Peg_Post_R, vise on top at front-left, lamp base/arm/joint/shade y 0.96..2.00, mug/plans/rope on top, toolbox + handle and parts bin on shelf, skateboard on ground at +X touching Leg_BR; bounds/collision exact; ink 15.9 mm / grounded 41. P2: ref lamp side, apron bag, skateboard height, extra tools; P3: peg posts overlap top 6 cm. Result: raised 2/2. Total 0 + 0 + 0 + 0 + 2 = **2/10 FAIL**.

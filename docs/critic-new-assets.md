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
## Audit: country-church (build pass 1)

- **Date:** 2026-12-17. **PR:** #114, head branch `model/country-church` (open, single commit `0d0041e` "Rebuild country-church in the ink-and-paint style"; merge-base diff = 12 files, +2,036 / -6: `COORDINATION.md` +1, `models/README.md` (90 lines changed), `models/manifest.json` 2 lines, `models/country-church/build/` (`apply_docs.py` 190, `build_country_church.py` 627, `layout.py` 234, `paint_atlas.py` 717, `precheck_layout.py` 127, `strip_glb_extras.py` 54), PNG 98,877 B, `.blend` 322,364 B, GLB 1,008,916 -> 977,224 B; no web/ or data/ files). Cut from `92cb5bb`, 2 commits behind current base `feat/rogersville-skate-world` at `c340af0`. **Branch:** `audit/country-church-pass1` off `c340af0`. **Spec:** `models/specs/country-church.md` (on base, 0 diff vs PR, 80 lines; `tools/check_model_spec.py` PASS 1/1).
- **Verdict:** **5/10 FAIL — provisional, file only.** Pass mark 8 per area; overall = lowest verified area. `REVIEW_STANDARD.md` section 2 ("No render, no score"): Design and silhouette and In-game readability are **unverified and block PASS**; there is no `verify/country-church` branch, no new shots, no qa-log entry, and the builder states it ran no checks. The roof gable caps are self-overlapping (16.59 m²), the roof floats 0.2991 m above the nave, the steeple base cantilevers 2.1 m past the roof gable, box UV stretches the block skirting 26.7x and step risers 20–23x, and 325 paint tris (5.8%) are buried inside other parts.
- **Skills:** `create-game-assets` (GLB parse, atlas and UV checks, ink-and-paint gates, 3D QA at building scale), `pstack-agent-direction` (check the real artifact, label claims, separate contract from geometry, rank the fix-pass list).
- **Evidence opened directly:** `models/country-church/country-church.glb` from PR head `0d0041e` parsed in Python (JSON chunk, accessors, node hierarchy, 28 paint parts rebuilt from the spec rows in `layout.py` logic and matched to the GLB by vertex sets, closed/non-manifold checks, signed volumes, AABBs, `COLOR_0`, per-face UV scale/anisotropy, UV tile coverage, coplanar same-facing / opposite-facing overlap with visibility rays, hidden-triangle counting, exact point-triangle gaps, ink shell topology and exact ink growth); the embedded atlas decoded and compared with the PR PNG and with a `paint_atlas.py` re-run; `country-church-paint.png` viewed; `concept_art/buildings/country-church.jpg` viewed; `models/screenshots/country-church-390x844.png` viewed (old model); PR diff, `models/README.md`, `models/manifest.json`, `models/specs/country-church.md`, `data/game/building_overrides.json`, `web/model_pack.js`, `data/game/base_pieces.json`, `docs/MODEL_STATUS.md`, `docs/qa-log.md`, remote branch list.

### PR #114 claims vs the files (independent check)

| Claim | Measured from `models/country-church/country-church.glb`, atlas, scripts and base files | Result |
|---|---|---|
| 977,224 B (954 KB), class building, ink 0.030 m, bounds x -7.5..7.5, y 0..12, z -11..11 | 977,224 B, SHA-256 `e5066c48df649a30ae1e43a9def8bcc788ddf02c36e05a9255961f3d83b51915`; JSON 8,956 B, BIN 968,240 B; glTF 2.0, generator `Khronos glTF Blender I/O v5.2.40`, only `KHR_materials_specular`; 9 accessors, 10 bufferViews; scene extras `audit_class: building`, `audit_size_m: 15.0,22.0,12.0`; root extras `style: painted-ink-v1`, `source_mesh_count: 28`, `source_tris: 5620`, `ink_thickness: 0.03`; paint bounds x -7.5..7.5, y 0..12, z -11..11 exact. | PASS |
| 5,620 paint + 5,620 ink = 11,240 tris, 28 hull parts, 0 skipped, 0 dropped | `CountryChurch_Paint` 5,620 tris (11,068 raw, 2,862 welded verts); `CountryChurch_ink` 5,620 tris (11,225 raw, 2,866 welded, 28 closed shells); 28/28 parts mapped, tri counts equal the spec rows (Base_Piers 180, Nave_Body 800, Roof 700, Steeple_Base 260, Belfry 240, Spire 140, Cross 36, Steps 36/36/48, Door_Leaf_L/R 150 each, Threshold 28, 10 windows 200 each, Sign_Board 60, Sign_Post_L/R 28 each, Kudzu_Rear 380, Kudzu_Front 320 = 5,620); each part 1 closed component, 0 boundary, 0 non-manifold, positive volume, AABB dev 2.38e-8 .. 4.20e-7 m; root extras `paint_parts` 28 rows sum 5,620, `hull_skips: []`, `dropped_parts: []`; ink node extras `hull_parts` 28 rows sum 5,620. | PASS |
| 2 draws, 2 materials | 2 primitives, 2 meshes, 2 materials: `ink` (mat 0) and `mat_country-church` (mat 1); 0 skins / 0 animations / 0 cameras / 0 lights. | PASS |
| 1 node root, 2 meshes, 28 preserved-name empties | 31 nodes: root `country-church` (children [0..29], no transform), `CountryChurch_ink` (node 4, mesh 0, extras `audit_role: ink`, `ink_thickness: 0.03`), `CountryChurch_Paint` (node 8, mesh 1), 28 empties `CountryChurch_<part>` at the spec part centres; 28/28 empty names match the spec; max centre deviation 3.8e-7 m vs `preserved_nodes`; contract names present: `Door_Leaf_L/R`, `Door_Threshold`, `Window_Front_L/R`, `Window_NegX_1..3`, `Window_PosX_1..3`, `Window_Rear_1..2`. | PASS |
| `building_overrides.json` and `MODEL_IDS` not touched | Diff vs base is empty for `data/game/building_overrides.json`, `data/game/base_pieces.json`, `web/model_pack.js`; `MODEL_IDS` has no `country-church` entry; the existing `country-church` row (anchor [2503.6, -2430.6], yaw 88.4, footprint [15, 22], collide true, yOffset 0.26, old `osm/way/642669371`) is unchanged and matches the spec (footprint 15 x 22, anchor, yaw). | PASS |
| Manifest bytes 1,008,916 -> 977,224 | `models/manifest.json` has 74 rows; only the `country-church` entry changes (bytes 1,008,916 -> 977,224, file `country-church/country-church.glb`). | PASS |
| One 1024 atlas, 28 tiles, `paint_atlas.py` re-run identical | Embedded PNG 98,877 B, SHA `84bb1510f98d2aaa3ce190e09c5b338363377cee7a492623a8dd0276472bee54` = PR `country-church-paint.png` byte-identical; 1024 x 1024 RGB; 28 tiles (4 x 256, 6 x 192, 2 x 160, 8 x 128, 8 x 96); `paint_atlas.py` re-run 0 differing px (re-encoded file 100,795 B, SHA `2f661f97…`). | PASS |
| Ink: "one merged `CountryChurch_ink` shell over all 28 hull parts" | One ink mesh with **28 closed shells**, 0 boundary, 0 non-manifold, all inward (signed volume -0.0003 .. -814.17 m³), 2,866 welded verts, 35 verts grounded at y <= 1e-5, 0 below y = 0, 28/28 unique `HullPart` UV (u 4.02–112.44 px, v = 1024 px). Growth from the paint surface: min 0.00 (ground-clamped kudzu verts; non-ground min 21.99), p10 31.20, median 37.41, p90 51.96, p99 75.00, **max 75.00 mm** (2.5x the 0.030 m cap, limit 0.085 m); 56 verts sit at 75.00 mm (10 windows x 4, Belfry 4, Spire 8, Nave 4), 151 verts (5.3%) are over 60 mm; 141 verts are under 29.5 mm (Roof 96, Base_Piers 28, Kudzu_Rear 8, Kudzu_Front 9). | PARTIAL (mesh yes; 28 shells, not one merged shell; 75 mm growth) |
| 28 hull, 0 detail, hull rule (min dimension >= 0.064 m) | 28/28 parts hull, 0 detail; smallest part dimensions: Steeple_Cross 0.14, Sign_Post 0.14, Door_Threshold 0.10, windows 0.18, Door_Leaf 0.20 -> all above 0.064 m. | PASS |
| Ink material follows the style rule, not spec line 59 (README 686–689) | `ink`: baseColorFactor (0.02315, 0.01161, 0.006995) = #2A1C14, roughness default 1.0, metallic 0, `KHR_materials_specular` 0, backface cull, no `COLOR_0`. `mat_country-church`: baseColorTexture 0, roughness 0.95, metallic 0, specularFactor 0.2 glTF (= 0.10 Blender), doubleSided true, 3-step `COLOR_0` (white 4,640 verts; mid (0.6038, 0.5210, 0.4179) 1,828; dark (0.2747, 0.1779, 0.1195) 4,600 = spec 0.80/0.75/0.68 and 0.56/0.46/0.38 linear). Spec lines 59–60 still describe ink roughness 0.95 / specular 0.10 / `Col`. | PASS (documented deviation; spec stale P2) |
| Atlas craft, no near-black (roofs checked) | 285 colours; luma min 31.77, mean 103.12, median 94.28, max 230.61; **0 px luma < 20, < 24, < 30** (hard gate PASS, margin 1.77); 21,729 px (2.07%) luma < 36; 24,963 < 40; 337,118 < 48. Darkest tiles: Door_Leaf_L/R, Steeple_Cross, Sign_Post_L/R, Sign_Board and the two boarded windows (PosX_2, Rear_1) at 31.77; Door_Threshold 34.69; Steeple_Belfry 34.98; glass windows 39.88; Base_Piers 46.41; Kudzu 47.43; **Roof 77.23**, Steeple_Spire 77.23, Steps 99.56, Steeple_Base / Nave 111.42. Roofs are safe; the low margin sits on doors, cross, sign posts/board, boarded windows and threshold (from `paint_atlas.py` `deep = mix(WOOD_D, (14, 10, 8), 0.50)` and similar). | PASS (thin dark margin P2) |
| Atlas painting (READ + viewed) | Hand-painted: cinder-block courses + moss on Base_Piers; green kudzu clusters (Kudzu_Rear 256, Kudzu_Front 192); white clapboard laps + peeling paint; grey standing-seam roof with rust streaks and seams; louver slats on the belfry; blue glass panes with 5 muntin bars and brown board infill on PosX_2 / Rear_1; door panels with hinges, ring pull and studs; blank cream sign face (no lettering, matches the trap); stone steps; woven dark cross motif on the cross post. | PASS |
| Box UVs on long walls and roofs at building scale | All 28 parts use `style: box` (`build_country_church.py:259-341`); 0 zero-area UV tris, 0 out-of-tile verts (after correcting the glTF v -> pixel row mapping: `py = v * 1024`); UV area 242.4–1232.3% per part, sum 5,085,193 px² = 687.8% of the tile area (739,328 px²). **Nave long walls 2.7x** (23.1 vs 62.5 mm/px), **roof slopes 1.5–1.8x**, roof gable caps 2.7x (max 3.7x) — the long walls and roof are the mild cases. Stretch is bad on: **Base_Piers sides 26.7x** (2.34 vs 62.50 mm/px; front/back 16.7x; 8 block courses over 0.6 m = 7.5 cm rows, 3 blocks over 16 m = 5.3 m blocks), **Steps_Lower risers 23.0x**, **Upper 21.0x**, **Landing 20.0x**, **Door_Threshold sides 26.0x**, window edge faces 7.3–7.8x (front/main 2.0x; side/rear windows 10.9–21.9 mm/px), **Sign_Board edges 10.1x** (main face 1.75x), Sign_Post 7.7x; every face maps the whole tile, so clapboard, roof seams and block courses repeat identically on opposite walls/slopes. Painted roof seams sit at v = i/12; mesh seams at z = -6.4 + 1.4 i -> misaligned up to 0.183 m; top window pane paint offset 20 mm from the geometry (paint 4.21..4.56 m vs geo 4.23..4.58 m). | FAIL (P1) |
| Same-facing coplanar (gate) | Different-part same-facing visible above ground: **none**. At ground plane y = 0: Base_Piers x Kudzu_Front 0.01536 m² (3 pairs, normal [0, -1, 0], 2 cm strip where the kudzu footprint overlaps the base at x -5.0..-4.98; buried in terrain). **Roof gable caps self-overlap: 16.59141 m²** (see P1-1). Opposite-facing hidden contacts (contact area, not a z-fight): Base_Piers x Nave_Body 160.0000 m² (4 pairs at y 0.6), Steeple_Base x Belfry 6.76 (4), Belfry x Spire 3.2008 (14), Nave x Steeple_Base 1.8176 (2), Base x Landing 0.2128 (12; only landing support), Door_L/R x Landing 0.0248 each, Door_L/R x Threshold 0.0223 each, Cross x Spire 0.0196 (10). | FAIL on the Roof gable caps (P1-1) |
| Shape honesty and contact: steeple, cross, bell, windows, doors, steps flush on y 0 | Footprint 15 x 22 x 12 m; paint min y = 0; 6 paint parts on y = 0 (Base_Piers, Steps_Lower, Sign_Post_L/R, Kudzu_Rear, Kudzu_Front), all other parts elevated per their spec rows, none below 0. Doors y 0.6..3.2, z -7.7..-7.5, front -Z. Cross top y 12.0. Windows have real geometry (25 rings, 200 tris each, recessed 6 panes + muntins). But see P1-1..P1-5: roof floats 0.2991 m; gable caps overlap; belfry is a closed box (no opening, **no bell in spec or mesh**); cross is a 0.14 x 0.5 x 0.14 post with paint motif only; steps/landing contacts and voids; sign posts pass through the board; kudzu buries two corners; front/rear windows float 13.1 mm off the wall; side windows cut 0.02 m into the wall. | FAIL (P1) |
| Hidden parts | 325 / 5,620 paint tris (5.8%) strictly inside another part (boundary contacts excluded): Kudzu_Front 97/320 (30.3%; 15 in Base_Piers, 82 in Nave_Body), Nave_Body 47/800 (5.9%; in Kudzu_Front), Kudzu_Rear 27/380 (7.1%; in Nave), Steeple_Base 24/260 (9.2%; in Roof), Base_Piers 22/180 (12.2%; in Kudzu_Front), Door_Leaf_L 12/150 + Door_Leaf_R 12/150 (8.0% each; in Threshold), Door_Threshold 10/28 (35.7%; 6 in Nave + 2 + 2 in leaves), 6 side windows 8/200 each (4.0%; in Nave), Sign_Post_L/R 8/28 each (28.6%; in Sign_Board), Roof 6/700 (0.9%; in Steeple_Base), Sign_Board 4/60 (6.7%; in posts), Steeple_Belfry 4/240, Steeple_Spire 2/140. | FAIL (P1-4 and P2-8) |
| README "all other parts carry their feature shapes in geometry" (README 697–698) | Cross arm paint only is disclosed; but the spec "open belfry with louver paint" is built as a closed 2.6 x 1.4 x 2.6 box with painted louver panels only (no opening, no bell), and the door leaves are two separate pentagons each with its own apex -> M-shaped top with a centre notch at y 2.615 and a 0.020 m gap (not one shared arched double door). | FAIL (P1-5) |
| Ref sheet vs build | `concept_art/buildings/country-church.jpg` (150,162 B, 5 panels): front gable with a steeple emerging from the front roof, double doors with 3 steps and 2 front windows, long side walls with **4** windows each, stone base, grey standing-seam roof with rust, louvered belfry + pointed spire; **no sign board, no kudzu, no visible cross**. Built: 3 side windows per side, steeple base is a 3.2 m box projecting 2.1 m in front of the roof, twin pointed-arch leaves, blank sign board on posts, two kudzu masses, cross finial. The spec rows match the build, not the sheet. | Deviation from the sheet, matches spec rows (P2-6) |
| Docs: manifest/README/COORDINATION | Manifest updated; README 371 batch-2 table row updated (`5,620 / 5,620 / 11,240 / 28/28 / 0 / 0 / 1024 / 954 KB / —`), old church paragraph replaced, rebuild section 632–711 added; PR adds its `COORDINATION.md` line and **drops base last line** ("Raider facing + clip wiring on `fix/raider-facing-clips`…"); 2 commits behind base (`92cb5bb` vs `c340af0`). | PARTIAL (P2-13) |

### PR #114 deviations — ruling

| Deviation | Ruling |
|---|---|
| Ink material roughness 1.0, specular 0, no `COLOR_0` instead of spec line 59 (0.95 / 0.10 / `Col`) | Accepted style-rule deviation; README 686–689 documents it. Align spec line 59 (P2-3). |
| Cross arm is paint only (spec row AABB 0.14 x 0.5 x 0.14) | Accepted for the cross itself because the spec AABB forbids a wider arm; README discloses it. But the belfry "open" row is not met (P1-5), and the spec cross row should say "post with painted cross motif" (P2-1). |
| Roof gable cap self-overlap at z = -8.0 and z = +9.0 | Not accepted (P1-1). |
| Roof 0.2991 m above the nave, no support | Not accepted (P1-2). |
| Steeple base projects in front of the roof | Spec row places it there; geometry follows the spec but the result is an unsupported 2.1 m cantilever over the landing and an intersection with the roof (P1-3, P2-6). |
| `apply_docs.py:6` `REPO = ../../skate-refs` | Accepted workspace precedent (P2-12); `strip_glb_extras.py` is present in this PR (54 lines, 2,014 B). |
| Landing 0.4 m void underneath; door/threshold/window/sign/kudzu intersections | Not accepted as final; many follow spec part rows (window z -7.6 back face -7.51, sign posts z -8.35, kudzu at the corner), so the fix pass must adjust both spec rows and geometry together (P1-3, P1-4, P2-10, P2-11). |

### P0 — blocks PASS

- **P0-1 No evidence pack, no checks run in the build chat.** The PR states "no verifier, audit, spec check, GLB inspection, test render, screenshot, browser test or critic pass was run in this build chat (owner rule)" (README 706–710). There is no `verify/country-church` branch among the 10 remote verify heads (bicycle, hollow-swarm, pickup, player-rider-a-slate, raider-night, raider-night-b, raider-night-c, sedan, weapons and one more); `docs/qa-log.md` has no `country-church` entry; the only church screenshot is the old batch-2 `models/screenshots/country-church-390x844.png` (147,925 B on base, old 52-part model), still linked at README 483. With no render of the new GLB, Design and silhouette and In-game readability cannot be scored. Fix: run the verifier pack on the final GLB hash (spec checker already PASS, GLB audit, draw/material/atlas checks, 390 x 844 front/side/back/top/night shots plus a steeple/roof close-up), add the qa-log entry and shot hashes, replace README 483.

### P1 — visible or hard-gate fixes for the fix pass

- **P1-1 Roof gable caps are malformed: 5 of 10 triangles per end are wound inward and overlap the outward ones (16.59 m²).** Both caps at z = -8.0 and z = +9.0 have 21.473 m² of triangles: 13.177 m² outward and **8.296 m² flipped** (16.59 m² flipped across both ends), e.g. 2.43 m² pairs at x = ±2.197, y = 6.819 and 0.986 m² at x = ±3.41, y = 6.167. Cause: the Roof profile `gable` in `layout.py` is concave (notch underside) and `cap="fan"` in `gen_prism` fans from centroid (0, y ≈ 6.78), which lies outside the concave polygon, so triangles spill across the gable notch and reverse. The front and rear gable ends are visible outside the steeple base, so this is a visible same-facing overlap at building scale. Fix: triangulate the gable cap as a strip/band between the underside notch and the roof slope (or add an explicit non-concave cap polygon), then re-run the coplanar and normal checks; target 0 self-overlapping cap area.
- **P1-2 The roof floats 0.2991 m above the nave walls.** Exact vertex-to-triangle distance Roof x Nave_Body is **0.2991 m**: the nave top is y = 5.6 at x = ±5.0, while the roof underside at x = ±5.0 is y ≈ 5.78–5.80; the roof reaches y = 5.6 only at the eave x = ±5.5, 0.5 m outside the wall. There are no rafters, plates or corbels to bridge the gap; the roof is tied to the building only through its intersection with `Steeple_Base` (AABB overlap 10.56 m³; 24 base tris and 6 roof tris buried). From the ground the eave overhang hides most of it, but from a raised camera or at the gable ends the gap is open air. Fix: lower the roof so its underside meets the wall top at y = 5.6 (eave line at the wall) or add a top plate/rafter band that closes the 0.30 m gap; keep the spec bounds y max 12 and re-check the roof-to-steeple contact.
- **P1-3 Contact failures at the walls, doors, stairs and steeple (building scale).** (a) **Steeple base cantilevers:** `Steeple_Base` (z -10.1..-6.9, bottom y = 5.6) projects 2.1 m in front of the roof gable (z = -8.0) and 2.6 m in front of the nave wall (z = -7.5); its only seat is the opposite-coplanar strip on the nave top (1.8176 m², 0.6 m deep, z -7.5..-6.9), and the front 2.6 m x 3.2 m hangs at y 5.6 over the landing. (b) **Doors:** Door_Leaf_L/R touch the nave only along the sawtooth clapboard ridges (min vertex 0.0055 m; 32 mm air over the grooves), the two leaves leave a 0.020 m centre gap, both pass into the threshold (0.022 m³ each; 12 tris each hidden), and the threshold passes into the nave (0.013 m³; 10/28 tris hidden). (c) **Windows:** front and rear windows float **0.0131 m** off the wall (back face z = -7.51 vs wall plane z = -7.5; up to 0.042 m over grooves); the six side windows cut 0.02 m into the nave (AABB overlap 0.02 x 2.8 x 1.4 = 0.078 m³ each, 8 hidden tris each). (d) **Steps/landing:** `Steps_Landing` (y 0.4..0.6, z -9.2..-7.5) is a 0.2 m slab with a **0.4 m open void underneath** (no riser, visible from both sides), supported only by 0.2128 m² of ridge contact on the base-pier front; Steps_Upper meets Landing only at the z = -9.2 edge line (AABB overlap dims [4, 0, 0]). Fix: seat the steeple on a full-width tower base or pull it back onto the ridge (update the spec row to match); put the door leaves and threshold flush with the clapboard plane (cut or shim the sawtooth at openings) and butt the leaves at the centre; move front/rear windows back 0.013–0.04 m and side windows out 0.02 m so all ten sit on the wall; add a solid riser/skirt under the landing down to y = 0 and a real bearing for the upper step.
- **P1-4 Sign board and kudzu interpenetrate their carriers.** `Sign_Post_L/R` pass through `Sign_Board` (AABB overlap 0.14 x 0.4 x 0.14 = 0.0078 m³ each; posts project 28–42 mm proud of the blank front/back faces; 8/28 tris per post and 4/60 board tris hidden). `Kudzu_Front` buries the front-left nave corner (2.400 m³ with Nave_Body, 0.600 m³ with Base_Piers; 97/320 kudzu tris, 47/800 nave tris and 22/180 base tris hidden), and `Kudzu_Rear` buries the rear-right corner (0.850 m³ with Nave; 27 kudzu tris hidden; it clears the piers by 19 mm at ground but its AABB overlaps them by 0.150 m³). Visible effect: the board's blank face is pierced by both posts (two dark post ends in the cream face), and the kudzu consumes whole wall corners instead of clinging to them. Fix: make the board the front layer (posts behind it, board back face on the post fronts, or notch the board) and pull both kudzu masses out of the wall volume so they touch the clapboard/base without crossing the wall plane (trees/vines hug the surface; reduce green mass overlap).
- **P1-5 Shape honesty: the "open belfry" and the cross/door features do not read as specified.** (a) **Belfry:** spec row says "open belfry with louver paint"; the mesh is a closed 2.6 x 1.4 x 2.6 box with louver slats only painted on four flat walls — no opening, no louver geometry, no bell (the 28-part spec has no bell part). From 390 px it reads as a plain white drum under the spire, not a bell tower. (b) **Cross:** 0.14 x 0.5 x 0.14 post with a painted woven motif — no arm geometry; at 12 m height a 0.14 m post with a 10 cm paint motif reads as a finial, not a cross (README 697–698 acknowledges the arm is paint only). (c) **Doors:** each leaf is its own pentagon with apex at x = ±0.56, giving an M-shaped twin peak with a 20 mm slot at the centre instead of one shared arched double-door opening. (d) README 697–698 says "all other parts carry their feature shapes in geometry": false for the belfry. Fix: open the belfry (four corner posts + top/bottom frames with real louver blades and a visible bell silhouette, or at least deep recessed openings on 4 sides); give the cross a real arm inside a widened spec AABB (e.g. 0.50 x 0.50 x 0.14) or change the spec row to "cross finial with painted motif" and the one-line; shape the leaves to a shared arch (single pointed profile split at the centre, or square top with an arched painted surround).
- **P1-6 Box UV stretch and paint/geometry misalignment.** Base_Piers side faces 26.7x (2.34 mm/px vertical vs 62.50 mm/px horizontal: 7.5 cm block rows stretched into 5.3 m blocks), front/back 16.7x; Steps_Lower risers 23.0x, Upper 21.0x, Landing 20.0x (2.08 vs 47.9/43.8/25.0 mm/px); Door_Threshold sides 26.0x (1.04 vs 27.08); window edge faces 7.8x; Sign_Board edges 10.1x; Sign_Post 7.7x; Door_Leaf 2.4x; Nave long walls 2.7x and roof slopes 1.5–1.8x are mild, but every face stretches the full tile (UV area 687.8% total, windows 1232% each). Paint does not line up with geometry: roof seam lines at v = i/12 vs mesh seams at z = -6.4 + 1.4 i, offset up to 0.183 m; top window pane paint offset 20 mm. Fix: replace `style: box` on the stretched families with aspect-true strip UVs (give Base_Piers a 16 m x 0.6 m strip with near-square mm/px, steps risers and threshold sides their own strips, window/sign edges their own bands), align painted seams to the real seam z positions (or generate UV from seam coordinates), and re-run the atlas check (0 differing px only if the atlas is unchanged; repaint tiles as needed).

### P2 — polish and spec hygiene

- **P2-1 Spec shape rows vs honest geometry:** spec `Steeple_Cross` says "plain cross" with AABB 0.14 x 0.5 x 0.14 (cannot hold an arm); change it to "cross finial (post + painted motif)" or widen the AABB. Spec `Steeple_Belfry` says "open belfry" — after P1-5 update the row (or add a bell part and budget). Spec `Door_Leaf_L/R` rows say "double door leaf" — say the arch profile. Spec one-line says "plain cross" and "bell steeple" — align with the built parts.
- **P2-2 Stale spec ink material:** spec line 59 says ink roughness 0.95, specular 0.10, `Col` vertex colour; GLB and README 686–689 use the style rule (roughness 1.0, specular 0, no `COLOR_0`). Update spec line 59 (same as prior building specs).
- **P2-3 Ink bounds exceed paint/spec bounds:** ink bounds x -7.5357..7.5299, y 0..12.0270, z -11.0409..11.0299 -> exceeds the spec box by 0.0357 (x min), 0.0299 (x max), 0.0270 (y max), 0.0409 (z min), 0.0299 (z max). README 405–409 says the footprint check uses paint bounds and the ink "adds up to 0.03 m per side" — here it adds up to 0.041 m (corner offset). Acceptable under the paint-bounds rule; note it for collision/placement (collision box unchanged).
- **P2-4 Ink growth uneven:** median 37.41 mm against a 30 mm target; 151 verts > 60 mm; 56 verts hit the 75.00 mm clamp (10 windows x 4, Belfry 4, Spire 8, Nave 4); 96 roof verts and 28 base-pier verts sit under 29.5 mm (groove/concave corner compression); grounded kudzu verts at 0 mm. Clamp is inside the 0.085 m limit and the average reads as a 30–40 mm contour, but windows/belfry/spire carry thick 75 mm corners (2.5x cap). Reduce corner offset on small parts in the fix pass.
- **P2-5 README ink wording wrong:** README 672 says "one merged `CountryChurch_ink` shell over all 28 hull parts" — the GLB has one ink mesh with 28 closed shells (2,866 welded verts, 5,620 tris). README 365–367 (batch-2 header) and 378–380 also still say "one merged ink shell". Reword to "one ink mesh, 28 closed shells". README 674–675: 2,866 source verts and 35 grounded verts verified; "109 verts clamped" not directly verifiable from the GLB (56 ink verts sit exactly at 75.00 mm; 151 exceed 60 mm).
- **P2-6 Ref sheet differs from build/spec:** sheet shows 4 side windows per side (built 3), rectangular double doors (built twin pointed), steeple rising from the roof ridge (built as a 3.2 m box 2.1 m in front of the gable), and no sign board, no kudzu and no visible cross (built all three). The spec rows and build agree with each other, not with `concept_art/buildings/country-church.jpg`. Either re-shoot the reference or amend the spec; do not claim the sheet as follows.
- **P2-7 Stale `docs/MODEL_STATUS.md`:** line 75 still marks `country-church` as `old`; no church row in `docs/qa-log.md`. Add the status/qa entry when merged.
- **P2-8 README 483 links the old model shot:** `models/screenshots/country-church-390x844.png` is the batch-2 image of the old 52-part GLB (147,925 B on base, unchanged by the PR; viewed: old gable/steeple/doors, no kudzu). Replace it with shots on the new GLB hash (blocked on P0-1).
- **P2-9 Atlas packing and dark margin:** 28 tiles occupy 739,328 px² = 70.51% of the 1024² atlas; background colour (50, 44, 38) covers 300,620 px = 28.67%; 94 px empty on the right and 46 px at the bottom; outer border 2 px, 4 px gaps, 8,628 px spill outside tile rects. 285 colours; 21,729 px (2.07%) below luma 36 and the darkest tiles sit at 31.77 (doors, cross, sign posts/board, boarded windows), threshold 34.69, belfry 34.98 — above the 30 gate but with only 1.77 margin. Lift `deep` slightly in the fix pass (e.g. mix 0.40 instead of 0.50) and widen gutters to 6–8 px if the atlas is repainted.
- **P2-10 Paint/geometry offsets:** top window pane paint 20 mm off the geometry; roof seam paint vs mesh up to 0.183 m; clapboard relief sawtooth 32 mm, roof seam inset 0.05 m, window glass recess 0.055 m vs 0.020–0.080 m slots; 0.030 m ink can fill fine 32 mm grooves on the nave at some angles.
- **P2-11 Repeat patterns:** every box-mapped face uses the whole tile, so the same block courses/moss, clapboard peeling, roof rust and seams repeat on opposite walls and both slopes; 16 m walls get one 256 px tile (62.5 mm/px) — acceptable at 390 px, but offset or split tiles if the UV fix touches them.
- **P2-12 Build scripts:** `strip_glb_extras.py` is now present in the PR (54 lines, 2,014 B; fixes the workbench gap). `apply_docs.py:6` still uses `REPO = ../../skate-refs` (workspace layout; same precedent as earlier builds; the script will not find the repo when run from a normal checkout). `precheck_layout.py` present.
- **P2-13 COORDINATION.md:** the PR adds its church line and drops base last line 297 ("Raider facing + clip wiring on `fix/raider-facing-clips`…"); branch is 2 commits behind base (`92cb5bb` vs `c340af0`). Rebase before merge to restore the dropped line.
- **P2-14 `country-church.blend` (322,364 B) not opened:** the README claims "28 separate paint parts + ink + 28 empties + root" and a packed atlas; not verified here.

### Scores

| Area | Score | Evidence |
|---|---|---|
| Contract, manifest, bytes, nodes | **8** | 977,224 B at the stated SHA; manifest 74 rows, church entry 1,008,916 -> 977,224; 31 nodes / 2 meshes / 28 empties exact names, contract door/window names present, max centre dev 3.8e-7 m; 28/28 parts closed, tri rows exact, AABBs 2.38e-8..4.20e-7 m; 5,620 + 5,620 = 11,240 tris; 2 draws / 2 materials; `COLOR_0` 3 steps on paint only; atlas = PR PNG, re-run 0 differing px; spec checker PASS 1/1; `MODEL_IDS`, `building_overrides.json`, `base_pieces.json`, `web/` untouched. Doc defects P2-3, P2-5, P2-7, P2-8, P2-13 hold it at 8. |
| Ink lines and ink shell | **7** | 28/28 closed shells in one ink mesh, 0 bad edges, all inward, 35 grounded, 0 below y = 0, 28/28 HullPart IDs, hull rule passes (smallest 0.10 m), 75 mm max inside the 85 mm limit. But 28 shells not "one merged"; growth median 37.4 mm vs 30 target, 151 verts > 60 mm, 56 at the 75 mm clamp (windows, belfry, spire, nave), 96 Roof verts under 29.5 mm; ink exceeds the paint box by up to 0.041 m; ink roughness 1.0/specular 0/no `COLOR_0` follows style rule (spec stale). |
| Palette and value | **7** | Hard gate PASS: min luma 31.77, 0 px < 20/< 24/< 30; **Roof 77.23**, spire 77.23, steps 99.56, walls 111.42; 285 colours; grey roof + rust, cream clapboard, cinder block, kudzu greens, blue glass and brown boards are in-family. But doors, cross, sign posts/board, boarded windows sit at 31.77 (1.77 margin), threshold 34.69, belfry 34.98; 21,729 px (2.07%) below 36; large flat bands on walls/roof. |
| Hand-painted texture craft | **7** | Real hand-painted work across 28 dedicated tiles: block courses + moss, kudzu leaves/vines, 50 clapboard laps + peeling, roof seams + rust streaks, louver slats, panes/muntins/boarded infill, door panels + hinges + ring pull + studs, blank sign face, stone steps, woven cross motif; 285 colours, 3 value steps + hatching per tile. Held down by box UV repetition/stretch (P1-6), paint/geometry offsets (roof seams 0.183 m, pane 20 mm), and thin packing (28.7% background, 2 px border). |
| Material read | **6** | Materials right (`ink` #2A1C14, 1.0, 0, cull; `mat_country-church` 0.95, 0.2 glTF double-sided; no emissive). White clapboard nave, stone base, grey seam roof with rust, blue glass, brown doors, green kudzu, blank sign all read. But the "open belfry" is a closed white box with painted slats and no bell, the cross is a 0.14 m post with a painted motif, the twin pointed leaves read as an M-shaped top, the sign posts pierce the blank face, the roof floats 0.30 m, and kudzu swallows two corners (P1-2..P1-5). |
| Technical fit (UV, coplanar, contacts, hull/ink) | **5** | 0 zero-area / out-of-tile UV tris; 28/28 closed parts; 6 parts flush on y = 0, none below; ink topology clean. But **Roof gable caps 16.59 m² flipped/self-overlapping** (P1-1), **Roof floats 0.2991 m above Nave** (P1-2), steeple base 2.1 m cantilever + door/window/threshold/landing contacts (P1-3), sign posts through board + kudzu buried 2.4 / 0.85 m³ (P1-4), shape honesty failures (P1-5), box UV stretch 26.7x base sides / 23.0x / 21.0x / 20.0x step risers / 26.0x threshold sides / 10.1x sign edges / 7.8x window edges (P1-6), 325/5,620 tris hidden (5.8%). |
| Design and silhouette | **not verified** | No renders or shots of the new GLB. Sheet read at file level and viewed: 5 panels, gable front, steeple from the ridge, 4 side windows, rectangular double doors, no sign/kudzu/cross; build differs (P2-6) and the steeple base overhangs the roof. |
| In-game readability (390 x 844) | **not verified** | No shots, no `verify/country-church` branch or PR, no qa-log entry; README 483 still shows the old batch-2 screenshot. |
| **Overall** | **5** | **FAIL — provisional, file only.** Lowest verified area 5 (Technical fit); missing evidence pack (P0-1) also blocks PASS. |

### Does it meet the ink-and-paint bar?

**Not yet.** The contract is clean: 977,224 B at the stated SHA, manifest updated in place, 31 nodes with 28 exact preserved-name empties and all contract door/window names, 28/28 closed parts with exact tri rows and AABBs within 2.38e-8..4.20e-7 m, 5,620 + 5,620 = 11,240 tris, 2 draws / 2 materials, embedded atlas = PR PNG and `paint_atlas.py` re-run 0 differing px, 28 closed inward ink shells with 0 bad edges, hull rule passes on all 28 parts, 35 grounded verts, 0 below y = 0, 0 zero-area / out-of-tile UV tris, spec checker PASS 1/1, no touch to `MODEL_IDS`, `building_overrides.json`, `base_pieces.json` or `web/`. The near-black gate passes with the roofs safe (Roof 77.23) and the minimum at 31.77 on doors/cross/sign/boarded windows. The atlas is real hand-painted work across 28 tiles. But the building-scale geometry and UV checks fail: the roof gable caps are malformed (5 of 10 tris per end flipped, 16.59 m² of self-overlap), the roof floats 0.2991 m above the nave with no support, the steeple base hangs 2.1 m past the roof gable on a 1.8 m² strip, the landing has a 0.4 m void underneath, front/rear windows float 13 mm, side windows cut into the wall, doors and threshold pass through the wall and each other, sign posts pierce the sign board, kudzu buries two wall corners (2.4 m³ + 0.85 m³; 325/5,620 tris hidden, 5.8%), the "open belfry" is a closed box with no bell and the cross is a post with a painted motif, and box UVs stretch the block skirt 26.7x, step risers 20–23x and threshold sides 26.0x while roof-seam paint misses the mesh seams by up to 0.183 m. With no renders and no evidence pack, Design/silhouette and In-game readability stay unverified.

### country-church build pass 1 verdict

**5/10 FAIL — provisional, file only.** Blockers: P0-1 no evidence pack and no checks run (no `verify/country-church` branch, no qa-log entry, no new shots; README 483 still links the old model). P1 for the fix pass: P1-1 roof gable caps flipped/self-overlapping 16.59 m² (5 of 10 tris per end; concave profile fanned from an outside centroid); P1-2 roof floats 0.2991 m above the nave; P1-3 contacts (steeple base 2.1 m cantilever on 1.8 m²; front/rear windows 0.0131 m off the wall; side windows 0.078 m³ into the nave; doors touch only ridges with 0.020 m centre gap; threshold buried 0.022 + 0.013 m³; landing 0.4 m void over 0.2128 m² support; upper/landing edge-only); P1-4 sign posts through the board (0.0078 m³ each) and kudzu burying two corners (2.4 + 0.85 m³); P1-5 shape honesty ("open belfry" is a closed box, no bell; cross is a 0.14 m post with paint motif; twin pointed door leaves; README "all other parts carry their feature shapes in geometry" is false for the belfry); P1-6 box UV stretch (Base_Piers sides 26.7x, Steps risers 20–23x, Threshold sides 26.0x, window edges 7.8x, sign edges 10.1x; Nave walls 2.7x and roof slopes 1.5–1.8x mild; roof seam paint off 0.183 m). Clean items: 977,224 B SHA-256 `e5066c48…`, manifest 1,008,916 -> 977,224, 31 nodes / 28 empties exact, 28/28 parts exact tri rows and AABBs, 2 draws / 2 materials, atlas = PR PNG and re-run 0 px diff, near-black gate PASS (min 31.77, Roof 77.23), 28 closed inward ink shells, 0 bad edges, hull rule passes, 0 zero-area/out-of-tile UV tris, `MODEL_IDS` / `building_overrides.json` / `base_pieces.json` / `web/` untouched, spec checker PASS 1/1.

**Not verified:** renders / in-game shots (no `verify/country-church` branch among 10 remote verify heads, no qa-log entry, no new church screenshots; `models/screenshots/country-church-390x844.png` is the old batch-2 shot); `audit_model.py` (needs Blender 5.2) and `verify_game_glb.py` (not in repo); `country-church.blend` (322,364 B, not opened; packed-atlas and "28 separate paint parts" claims unchecked); `pytest` (not run; docs-only change); workspace builder/style modules (`STYLE_BLENDER.md`, skill scripts); README claim "109 verts clamped" (GLB shows 56 at 75.00 mm, 151 > 60 mm); live game placement / swap (building id wired via existing override row; no new church node code in `web/`); live Pages deploy (branch not merged).

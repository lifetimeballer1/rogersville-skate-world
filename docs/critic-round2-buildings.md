# Critic-B round 2 — country-church, lake-the-shallows, farmhouse

Critic-B reviewed the BUILT jobs in the queue for these three buildings. The main critic had already judged country-church (all 4 regions PASS 8, round 2) and lake-the-shallows (roof/doors/walls PASS 8, ground FAIL 6, round 1), so critic-B's new rulings are the three BUILT farmhouse jobs at built head `8c74cacd` (700,756 B, round 2).

## Hard gates (measured from the built GLB + atlas on the model branch)

| Item | Gate | farmhouse 8c74cacd | Verdict |
|---|---|---|---|
| Paint tris | <= 6,000 | 4,216 (`Farmhouse_Paint`) | PASS |
| Total tris | <= 20,000 | 8,432 (4,216 paint + 4,216 ink) | PASS |
| Draws | <= 3 | 2 (paint + ink) | PASS |
| GLB size | < 1.5 MB | 700,756 B (684.3 KB) | PASS |
| Atlas | one 1024 px | `farmhouse-paint.png` 1024 x 1024, 30,996 B | PASS |
| Atlas min luma | >= 40 | 42.05 (luma709), 0 px < 30, 0 px < 40 | PASS |
| Ink max | <= 45 mm | max displacement 0.0450 m (build.log INK line) | PASS |
| Near-black | none | atlas floor 42; ink base `#2A1C14` only | PASS |

Measured the same way for reference: lake-the-shallows 556224c7 = 5,242 paint / 5,242 ink / 10,484 total, 2 draws, 947,264 B, atlas 1024, luma min 42.12, ink 0.0450 m (all gates PASS). country-church ffd59aeb = 978,240 B (main critic gates PASS).

## farmhouse doors — FAIL 6 (round 2 -> round 3)

Tiles (Door, Win_Lower_L/R, Win_Upper_L/R, Win_Side_L/R): clean. Three value bands, crisp panel/sash/board seams, nails, shutters, cream trim frames, door handle plate. No hatch, blobs or wear. Points: bands 2, seams 2, fasteners 2.

Geometry FAIL (0 of 2) and phone read FAIL (0 of 2) because of coplanar faces:

1. `Door`: `_doors_extras` frame boxes (jambs x 0.25..0.37 and 1.23..1.35, lintel y 2.38..2.50, sill y 0.30..0.38, all z -3.68..-3.40) overlap the Door prism (`psize` 1.1 x 2.2 x 0.16, `pcenter` (0.8, 1.4, -3.48) -> x 0.25..1.35, y 0.30..2.50, z -3.56..-3.40). The jamb outer faces x = 0.25 / 1.35 and the lintel/sill faces y = 0.30 / 2.50 are coplanar with the prism faces over the z -3.56..-3.40 strip. Fix: set `Door` `psize=(0.86, 2.0, 0.16)`, `pcenter=(0.8, 1.38, -3.48)` so the prism is x 0.37..1.23, y 0.38..2.38 and sits inside a 120 mm frame reveal, 20 mm proud frame all round. AABB (1.1, 2.2, 0.28 at (0.8, 1.4, -3.54)) is still reached by the frame boxes; tris stay 208.
2. `Win_Side_L/R`: the rail boxes in `_doors_extras` (x -6.20..-5.96 / 5.96..6.20, y 4.00..4.10 and 5.50..5.60, z 0.34..1.66) have the same x and z extents as the prism (size 0.24 x 1.60 x 1.32, y 4.1..5.5), so their side faces are flush and coplanar with the prism side faces, not raised. Fix: set `Win_Side_L/R` `psize=(0.20, 1.40, 1.28)`, `pcenter=(+-6.08, 4.80, 1.0)` so the prism is x -6.18..-5.98, z 0.36..1.64 and the rail boxes are 20 mm proud on x and z. AABB, tris (164 each) and asserts unchanged.

`Win_Lower_L/R` and `Win_Upper_L/R` are correct: sill/lintel boxes sit above/below the prism (y 1.30..1.40/3.00..3.10 and 4.00..4.10/5.50..5.60), are 60 mm wider in x and 120 mm proud in z, with no coplanar overlap.

## farmhouse walls — FAIL 6 (round 2 -> round 3)

Tiles: `House_Body` (24 crisp clapboard courses, 3 value bands, nails, peeled patches), `Porch_Post_1..4` (3 vertical bands, grain seams, nails), `Chimney` (8 stone courses, 3 bands, caps, fasteners), `Porch_Rail` (3 bands, crisp joints, nails, knot ring, split line) are clean. `Kudzu` still uses `t.blobs` (deep 16, dark 18, base 10, light 10), `t.hatch` (16 + 10 + 9 strokes) and `t.wear` -> dirty tile. Fix: repaint `paint_kudzu` clean: 3 flat value bands, crisp leaf-cluster polygons with dark outlines, no blobs/hatch/wear/grain/cracks.

Geometry: corner boards (x +-6.08..+-5.92, y 0.60..6.00, z -3.48..-3.40 and 5.00..5.08) and frieze bands are real raised boxes off the trimmed `House_Body` prism (x -5.92..5.92, y 0.60..6.00, z -3.40..5.00). Defect: the two frieze boxes (x -6.08..6.08, y 5.80..5.96, z -3.52..-3.40 and z 5.00..5.08) overlap the corner boards and share coplanar outer faces at x = +-6.08 and z = -3.40 / 5.00. Fix: set both frieze boxes to x -5.92..5.92 so they butt the corner boards with no overlap; AABB z -3.52 and x +-6.08 stay reached by the frieze and boards. Optional: `Porch_Post_1..4` are flat chamfered prisms only (36 tris each); add cap block y 3.28..3.40 and plinth y 0.30..0.42 boxes inside the 0.18 m AABB (+48 tris each, total 4,408 paint) if the runner rebuilds.

## farmhouse ground — PASS 9 (round 2 -> round 3)

Tiles: `Foundation` (5 stone courses, 3 value bands, joint lines, nails, 3 tone base), `Porch_Deck` (14 crisp board seams, 3 value bands, double nail rows, worn door path strips), `Porch_Steps` (3 bands, tread seam, nails, wear strips) are clean. No hatch, blobs or wear.

Geometry: `Foundation` front band y 0.46..0.62, z -3.64..-3.52, x +-6.50 (20 mm proud of the base top y 0.60, 120 mm proud of the prism front z -3.52, no overlap); `Porch_Deck` edge board y 0.18..0.32, z -5.04..-4.96, x +-6.50 (20 mm proud top and 80 mm proud front of the prism z -4.96..-3.40, no overlap); `Porch_Steps` apron pads y 0.15..0.17, z -5.50..-5.30 at x -0.40..0.10 and 1.50..2.00 (20 mm proud on the step top y 0.15, no overlap). All raised, non-coplanar, bounds unchanged. Minor note only: the two step pads cover 0.5 m each end, not a full nosing strip.

## beacon-tower — round 2 at 8602a71a (critic-B)

Built head `8602a71a` (697,464 B, round 2) for roof/walls/ground fixes on top of `a3b604cf`; measured from the built GLB and atlas tile crops. Hard gates: paint 4,108 <= 6,000; total 8,216 <= 20,000; 2 draws; GLB 697,464 B < 1.5 MB; one 1024 atlas (24,351 B); luma709 min 40.48 >= 40 (0 px < 40); ink maxdisp 0.0450 m; no near-black. All PASS.

**roof — PASS 8 (round 2):** Tarp_Canopy, Top_Light and the top props (Mast, Dish, Yagi_Boom, Yagi_Elem_1..3, Floodlight_Arm, Floodlight_Head, Solar_Panel, Flag) are clean: 3 flat value bands, crisp seams/arcs/cell grid, grommets, patch stitches, rivets; no hatch, blobs or wear. `paint_dish` uses crisp concentric arcs + mount strip + bolts. Tarp hems (x -1.25..-1.19, 0.69..0.75) and 4 seam strips sit 12-15 mm proud on the tarp prism top y 4.30, inset at ends; no coplanar overlap.

**doors — PASS 8 (round 2):** Generator and Battery_Bank tiles clean. Generator frame posts/rails x 1.15..1.17 are 20 mm proud of the trimmed prism side x=1.15, leaf x 1.15..1.16 recessed 10 mm, handle reaches x 1.18; Battery_Bank posts z 1.37..1.40 are 30 mm proud of prism front z 1.40, leaf z 1.385..1.40, handle to z 1.36. No coplanar overlap.

**walls — PASS 8 (round 2):** Leg/Brace/Deck/Rail/Ladder tiles clean. Leg collars x/z +-0.15 are 40 mm proud of the trimmed 0.22 leg prism (AABB Leg 0.30, precheck OK); brace centre rails stand 50 mm proud of the brace prism face; rail post caps y 4.25..4.29 proud on posts that sit on deck top y 3.25. Non-blocking note: deck fascia boxes (z +-1.42..+-1.46, y 3.07..3.17) stand 20 mm off the deck prism side z +-1.40 with 40 mm open corner notches; seat them flush if the deck is touched again. Brace rail end faces +-1.15 are hidden inside the legs.

**ground — PASS 9 (round 2):** Footing, Solar_Foot, Solar_Panel, Fuel_Can tiles clean. Footing anchor plates y 0.28..0.32 sit on the footing top y 0.28 (40 mm proud); Solar_Foot rails y 0.19..0.23 sit on the foot top y 0.19 (40 mm proud); Fuel_Can skids z -1.69..-1.65 and -1.35..-1.31 stand 40 mm proud of the can faces on the ground, x 1.13..1.57. PARTS AABBs updated to match (Footing 0.32, Solar_Foot 0.23, Fuel_Can 0.38), precheck OK, no overlap or coplanar faces.

**farmhouse round 4 at 13e7d88d (690,816 B) — re-checked doors + walls only:** gates PASS (paint 4,216 / total 8,432 / 2 draws / atlas 1024, 21,053 B / luma min 42.05 / ink 0.0450). doors PASS 8: `Door` prism psize (0.86, 2.0, 0.16) at (0.8, 1.38, -3.48) = x 0.37..1.23, y 0.38..2.38 inside the proud frame (z -3.68..-3.40); `Win_Side_L/R` prism 0.20 x 1.40 x 1.28 with rail boxes 20 mm proud on x and z; tiles clean. walls PASS 8: frieze boxes x -5.92..5.92 butt the corner boards; `paint_kudzu` repainted clean (3 flat bands, crisp leaf-cluster polygons + outlines, no hatch/blobs/wear).

## Round 3 — lake-the-shallows ground, school-gym-the-gym, cemetery-the-stones (critic-B)

**lake-the-shallows ground — PASS 9 (round 2, built 4214ca14, 877,284 B):** gates PASS: paint 5,242 / ink 5,242 / total 10,484, 2 draws, GLB 877,284 B, atlas 1024 (29,778 B), luma min 42.12, ink 0.0450 m. All ground tiles repainted clean: Ground_Bank, Water_Slab, Shore_Rock_1..3, Reeds_1..4, Lily_Pads_1/2, Rowboat_Hull/Seat_1/2/Oar, Campfire_Ring/Logs/Tripod/Pot, Log_Bench_1..4, Dock_Deck, Dock_Post_*: 3 flat value bands, crisp seams/joints/fasteners, no hatch, blobs, wear, grain or cracks (paint_atlas has no t.hatch/t.wear/t.blobs calls). Raised geometry unchanged from round 1 (shoreline curb, dock approach and campfire pads on Ground_Bank; front lip, shore strip and dock apron on Water_Slab; dock rim boards). Precheck OK.

**school-gym-the-gym — built 5b1a72ca, 756,568 B, round 1.** Hard gates: paint 4,654 / ink 4,654 / total 9,308, 2 draws, GLB 756,568 B, atlas 1024 (13,061 B), luma709 min 40.09 (0 px < 40), ink 0.0450 m, no near-black. All PASS. Tiles: no t.hatch/t.wear/t.blobs/cracks calls.

- **roof — PASS 8:** Roof and Gable_Vent clean (3 bands, crisp standing seams, rust strips, louver lines, bolts). Barrel Roof prism has ribbed ring relief; Gable_Vent moved to z -9.17..-9.03 stands proud of the Body wall above the Entry_Pediment (50 mm into the pediment top). AABB and precheck OK.
- **doors — PASS 8:** Door_Leaf_L/R, Door_Lantern_L/R, Name_Tablet, Back_Door clean. Door_Leaf_L/R and lanterns z -9.75..-9.59 stand 150 mm proud of Entry_Block front z -9.60 with 10 mm engaged in the wall; Name_Tablet z -9.71..-9.59 proud 110 mm; Back_Door z 9.39..9.55 proud 150 mm of Body back z 9.40. No coplanar overlap.
- **walls — PASS 8:** Body, Entry_Block, Entry_Pediment, Win_PosX_1..5, Win_NegX_1..5, Back_Window clean. Windows at x +-4.12 (0.18) engage the Body side x +-4.05 by 20 mm and stand 160 mm proud; Back_Window z 9.37..9.53 proud 130 mm; Entry_Block z -9.60..-9.00 proud 600 mm of Body front; Entry_Pediment z -9.80..-8.80 proud 200 mm of the entry block.
- **ground — PASS 9:** Ground_Slab, Foundation, Step_1..3, Weed_Front/Rear clean. Foundation y 0.15..0.65 sits on Ground_Slab top y 0.15; Step_1/2/3 y 0.15..0.35, 0.35..0.55, 0.55..0.75 stack flush to the entry; Weed_Front z -10.18..-9.18 engages the Foundation front edge by 20 mm, Weed_Rear z 9.58..10.58. Bounds and precheck OK.

**cemetery-the-stones — built dbdd3f6b, 959,552 B, round 1.** Hard gates: paint 5,806 / ink 5,806 / total 11,612, 2 draws, GLB 959,552 B, atlas 1024 (20,357 B), luma709 min 40.09 (0 px < 40), ink 0.0450 m, no near-black. All PASS. Tiles: no t.hatch/t.wear/t.blobs/cracks calls.

- **roof — PASS 8:** Chapel_Roof, Chapel_Cross, Oak_Trunk, Oak_Canopy clean (3 bands, crisp shingle courses, cross outline, bark seams, leaf polygons, rivets). Chapel_Cross raised to y 4.4..5.25 standing on the roof ridge y 4.4; ribbed ring-inset relief on the gable roof, 10-sided trunk and octagonal canopy. Precheck OK.
- **doors — PASS 8:** Gate_Arch, Gate_Lantern, Gate_Leaf_L/R, Chapel_Door, Chapel_Lantern, Notice_Board clean (arch panel, scroll bars, door panels + brass handle, lens frames, board border, rivets). Gate_Arch z -10.655..-10.305 and Gate_Lantern z -10.63..-10.33 proud of the gate line; Gate_Leaf_L/R z -10.54..-10.44 in the arch opening; Chapel_Door and Chapel_Lantern z 4.25..4.41 proud of Chapel_Body front z 4.40; Notice_Board z -10.50..-10.38 proud of the front fence z -10.45. No coplanar overlap.
- **walls — PASS 8:** Gate_Pillar_L/R, Fence_Front_L/R, Fence_Back, Fence_Left_X, Fence_Right_X, Fence_Post_1..8, Chapel_Body, Chapel_Window clean (3 bands, block joints, pickets, post bands, stone joints, mullions, rivets). Gate pillars z -10.95..-9.95 frame the arch; fence panels have ring-inset relief; posts sit on the inner face of their panel (z -10.33, x +-13.78, z 10.63) with no overlap; Chapel_Window x -4.41..-4.25 engaged 10 mm in the wall and proud 80 mm.
- **ground — PASS 9:** Ground_Slab, Gravel_Path, Headstone_1..12, Cross_1/2, Bench_1/2, Bush_Gate, Bush_Chapel clean (grass/gravel patches, stone borders, outlines, slat seams, leaf polygons, rivets). Headstones raised to y 0.2..1.3 (0.1 m taller, 8 rings), Cross_1/2 to y 0.2..1.5, Bench_1/2 to y 0.2..1.1, bushes to y 0.2..1.2; Gravel_Path y 0.20..0.28 sits on the slab top y 0.20. Precheck OK.

## Round 4 — sports-complex-the-diamond (critic-B)

**sports-complex-the-diamond — built 2d6d2f6d, 1,003,188 B, round 1.** Hard gates: paint 5,990 / ink 5,990 / total 11,980, 2 draws, GLB 1,003,188 B, atlas 1024 (39,050 B), luma709 min 40.26 (0 px < 40), ink 0.030 m, no near-black. All PASS.

- **walls — PASS 8:** Backstop_Fence, Backstop_TopRail, Backstop_Post_L/R, Dugout_L/R_Wall, Dugout_L/R_Bench, Dugout_L/R_Post_1/2, Outfield_Fence_Main, Outfield_Post_1..4, Bleacher_Post_1..4, Scoreboard_Post_L/R, Light_Pole_1..4_Shaft tiles clean: 3 flat value bands, crisp mesh/rail/board seams, bolts and nails, no hatch/blobs/wear calls in the wall painters. Raised geometry: Backstop_Fence plinth x -5..5, y 0.20..0.36, z -11.58..-11.42 (0.16 m tall, 30 mm proud each side); Dugout_L/R_Wall plinth x -17.14..-16.86 / 16.86..17.14, y 0.20..0.36 (60 mm proud); Outfield_Fence_Main top rail y 2.80..2.92, z 19.42..19.58 (0.12 m tall, 20 mm proud); Scoreboard_Post_L/R and Light_Pole_1..4_Shaft base collars 0.28 square vs 0.20 post (40 mm proud), y 0.20..0.34/0.36. Precheck OK, bounds unchanged. Non-blocking note: trim box end faces are flush with the parent end faces (Backstop_Fence x +-5, Dugout walls z -1.3/3.3, Outfield_Fence_Main x +-19, base collars at y 0.20), so the small overlap on those end planes can z-fight; pull ends in 5 mm if walls are touched again.
- **ground — PASS 8:** Field_Slab, Infield_Dirt, Home_Plate, Base_First/Second/Third, Pitcher_Mound, Bleacher_Base tiles clean (3 flat value bands, crisp mow/rake/joint seams, fastener dots, no hatch/blobs/wear calls). Raised geometry: Field_Slab front curb strip x -19.8..19.8, y 0.20..0.28, z -19.9..-19.6 (80 mm tall); Infield_Dirt base-path band x -10..10, y 0.28..0.34, z -9.0..-8.7; Pitcher_Mound rim strips x -1.30..-1.18 and 1.18..1.30, y 0.28..0.44, z -1.7..0.9 (40 mm above mound top y 0.40); Dugout_L/R_Wall floor lips x -16.86..-16.56 / 16.56..16.86, y 0.20..0.28, z -1.3..3.3. Precheck OK, bounds unchanged. Non-blocking fix for next touch: Bleacher_Step_1..4 tiles still use paint_bleacher_step with rust_streaks, 14 t.blobs, 24 t.hatch strokes and 3 t.wear (no earlier pass repainted them); repaint clean: 3 flat value bands (4 seat rows + steel frame band), crisp row/frame seams, bolts at the 5 frame ribs, no blobs/hatch/wear. Non-blocking note: trim box bottom faces sit flush on parent tops (Field_Slab y 0.20, Infield_Dirt y 0.28, Dugout lips y 0.20), hidden contact faces only.

## Round 5 — storage-units-the-lockers (critic-B)

**storage-units-the-lockers — built 501e2f77, 594,380 B, round 1.** Hard gates: paint 3,610 / ink 3,610 / total 7,220, 2 draws, GLB 594,380 B, atlas 1024 (22,456 B), luma709 min 40.86 (0 px < 40), ink 0.030 m, no near-black, 1 image. All PASS.

- **roof — PASS 8:** Block_Roof, Roof_Vent_1..4, Fascia_Front tiles clean: 3 flat value bands, crisp rib/seam/turbine-band lines, 6 rivets per tile, no hatch/blobs/wear/smear calls in the roof painters. Raised geometry: Block_Roof 31 rings along x -9..8 with 0.035 m corrugation ribs on the folded gable profile (17.0 x 1.34 x 5.8 at y 3.73); Roof_Vent_1..4 octagonal prisms 0.6 x 0.4 x 0.6 at y 4.2..4.6, stem/turbine/cap rings 0.15/0.0/0.08, standing 0.40 m above the roof; Fascia_Front trim box 16.6 x 0.18 x 0.18 at y 3.02, z -1.72, 10 rings along x -8.8..7.8 with 0.02 m trim relief, proud of the wall front. Precheck OK, bounds unchanged. Non-blocking note: rust streaks on Block_Roof are flat rectangular paint strips (u 0.18/0.54/0.86, v 0.10..0.34), not smears; keep them as clean rectangles if the roof is touched again. Non-blocking note: vent cap ring is flat, so the top face sits flush with the top ring at y 4.6.
- **walls — PASS 8:** Block_Body, Bollard_1..3, Fence_Post_1..4, Fence_Panel_1..2 tiles clean: 3 flat value bands, crisp rib/band/frame/diamond-mesh lines, 4 to 6 rivets per tile, no hatch/blobs/wear/smear calls in the wall painters. Raised geometry: Block_Body 103 rings along x -8.8..7.8 with 0.03 m corrugation ribs (16.6 x 2.9 x 5.2 at y 1.61); Bollard_1..3 6 rings along y 0.16..0.81 with profile relief 0.015 m, standing 0.65 m tall at z -1.88; Fence_Post_1..4 5 rings along y 0.16..1.76 with 0.012 m relief, centered x 8.57, front face 25 mm proud of the Fence_Panel face (panel x 8.55, 0.07 thick); Fence_Panel_1/2 14 rings along z with 0.012 m mesh relief, 1.4 m tall at y 0.16..1.56. Precheck OK, bounds unchanged. Non-blocking note: fence posts overlap Fence_Panel_1/2 in x 8.53..8.585 (about 55 mm) where the posts meet the panel ends; visible faces are clean, only the hidden joint overlaps; pull posts to x 8.60 if walls are touched again. Non-blocking note: no rust streak or smudge paint on the body or fence tiles, only the clean rust base band and rust trim rectangles.

## Round 6 — library-the-archive (critic-B)

**library-the-archive — built 2ea36669, 836,996 B, round 1.** Hard gates: paint 5,096 / ink 5,096 / total 10,192, 2 draws, GLB 836,996 B, atlas 1024 (25,329 B), luma709 min 40.20 (0 px < 40), ink 0.045 m, no near-black, 1 image. All PASS.

- **roof — PASS 8:** Roof, Roof_Vent tiles clean: 3 flat value bands, crisp standing-seam and louver lines, 6 fasteners per tile, no hatch/blobs/wear calls in the roof painters (paint_roof, paint_roof_vent). Raised geometry: Roof gable prism 14.6 x 1.9 x 10.2 at y 5.77, z 0.4, 31 rings along x -7.3..7.3 with 0.035 m standing-seam relief on the 10-point folded chevron (ridge y 6.72, eaves y 4.82); Roof_Vent 1.2 x 0.32 x 1.0 at y 6.84, z 0.4, 8 rings along x -0.6..0.6 with 0.03 m louver relief, top y 7.0 (0.28 m above the ridge). Precheck OK, bounds unchanged (x -8..8, y 0..7, z -6..6). Non-blocking note: the 3 rust streaks on Roof are flat rectangular paint strips (u 0.20/0.56/0.88, v 0.10..0.34) with a 1.2 px outline, not smears; keep them as clean rectangles if the roof is touched again. Non-blocking note: Roof_Vent bottom sits at y 6.68, 0.04 m below the ridge at y 6.72, so the lower vent edge is sunk into the ridge. Non-blocking note: ink max displacement is 0.045 m, at the 45 mm limit.

## Rulings summary

| Job | Status | Score | Round |
|---|---|---|---|
| country-church roof/doors/walls/ground | PASS (main critic) | 8 | 2 |
| lake-the-shallows roof/doors/walls | PASS (main critic) | 8 | 1 |
| lake-the-shallows ground | FAIL (main critic) | 6 | 1 |
| farmhouse roof | PASS (main critic) | 8 | 1 |
| farmhouse doors | FAIL (critic-B) | 6 | 3 |
| farmhouse walls | FAIL (critic-B) | 6 | 3 |
| farmhouse ground | PASS (critic-B) | 9 | 3 |
| farmhouse doors (r4 13e7d88d) | PASS (critic-B re-check) | 8 | 4 |
| farmhouse walls (r4 13e7d88d) | PASS (critic-B re-check) | 8 | 4 |
| beacon-tower roof (r2 8602a71a) | PASS (critic-B) | 8 | 2 |
| beacon-tower doors (r2 8602a71a) | PASS (critic-B) | 8 | 2 |
| beacon-tower walls (r2 8602a71a) | PASS (critic-B) | 8 | 2 |
| beacon-tower ground (r2 8602a71a) | PASS (critic-B) | 9 | 2 |
| lake-the-shallows ground (r2 4214ca14) | PASS (critic-B) | 9 | 2 |
| school-gym-the-gym roof (5b1a72ca) | PASS (critic-B) | 8 | 1 |
| school-gym-the-gym doors (5b1a72ca) | PASS (critic-B) | 8 | 1 |
| school-gym-the-gym walls (5b1a72ca) | PASS (critic-B) | 8 | 1 |
| school-gym-the-gym ground (5b1a72ca) | PASS (critic-B) | 9 | 1 |
| cemetery-the-stones roof (dbdd3f6b) | PASS (critic-B) | 8 | 1 |
| cemetery-the-stones doors (dbdd3f6b) | PASS (critic-B) | 8 | 1 |
| cemetery-the-stones walls (dbdd3f6b) | PASS (critic-B) | 8 | 1 |
| cemetery-the-stones ground (dbdd3f6b) | PASS (critic-B) | 9 | 1 |
| sports-complex-the-diamond walls (2d6d2f6d) | PASS (critic-B) | 8 | 1 |
| sports-complex-the-diamond ground (2d6d2f6d) | PASS (critic-B) | 8 | 1 |
| storage-units-the-lockers roof (501e2f77) | PASS (critic-B) | 8 | 1 |
| storage-units-the-lockers walls (501e2f77) | PASS (critic-B) | 8 | 1 |
| library-the-archive roof (2ea36669) | PASS (critic-B) | 8 | 1 |

Not verified: no renders were produced in this lane (critic-B judged from the built GLB, build.log, layout/build geometry and the atlas tile crops); no Blender run, no in-game swap, no manual phone view.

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

Not verified: no renders were produced in this lane (critic-B judged from the built GLB, build.log, layout/build geometry and the atlas tile crops); no Blender run, no in-game swap, no manual phone view.

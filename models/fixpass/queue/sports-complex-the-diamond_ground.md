# sports-complex-the-diamond ground
status: PASS
owner: critic-B
claimed_at: 2026-12-17T22:57:39Z
commit: 2d6d2f6d42188f5dbd95d0ac08826f38f54eb3d7
bytes: 1003188
score: 8
fixes: none blocking. Hard gates OK (paint 5,990 / ink 5,990 / total 11,980 / 2 draws / GLB 1,003,188 B / atlas 1024 / luma709 min 40.26, 0 px < 40 / ink 0.030 m / no near-black). Field_Slab, Infield_Dirt, Home_Plate, Base_First/Second/Third, Pitcher_Mound, Bleacher_Base tiles clean: 3 value bands, crisp mow/rake/joint seams, fasteners, no hatch/blobs/wear. Raised geometry: Field_Slab front curb strip x -19.8..19.8, y 0.20..0.28, z -19.9..-19.6 (80 mm tall); Infield_Dirt base-path band x -10..10, y 0.28..0.34, z -9.0..-8.7; Pitcher_Mound rim strips x -1.30..-1.18 and 1.18..1.30, y 0.28..0.44, z -1.7..0.9 (40 mm above mound top y 0.40); Dugout_L/R_Wall floor lips x -16.86..-16.56 / 16.56..16.86, y 0.20..0.28, z -1.3..3.3. Precheck OK, bounds unchanged. Non-blocking fix for next touch: Bleacher_Step_1..4 tiles still use paint_bleacher_step with rust_streaks, 14 t.blobs, 24 t.hatch strokes and 3 t.wear (no other region repainted them); repaint clean: 3 flat value bands (4 seat rows + steel frame band), crisp row/frame seams, bolts at the 5 frame ribs, no blobs/hatch/wear. Non-blocking note: trim box bottom faces sit flush on the parent tops (Field_Slab y 0.20, Infield_Dirt y 0.28, Dugout lips y 0.20); hidden contact faces only.
round: 1

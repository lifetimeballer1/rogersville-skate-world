# sports-complex-the-diamond walls
status: PASS
owner: critic-B
claimed_at: 2026-12-17T22:50:26Z
commit: 2d6d2f6d42188f5dbd95d0ac08826f38f54eb3d7
bytes: 1003188
score: 8
fixes: none blocking. Hard gates OK (paint 5,990 / ink 5,990 / total 11,980 / 2 draws / GLB 1,003,188 B / atlas 1024 / luma709 min 40.26, 0 px < 40 / ink 0.030 m / no near-black). Backstop_Fence, Backstop_TopRail, Backstop_Post_L/R, Dugout_L/R_Wall, Dugout_L/R_Bench, Dugout_L/R_Post_1/2, Outfield_Fence_Main, Outfield_Post_1..4, Bleacher_Post_1..4, Scoreboard_Post_L/R, Light_Pole_1..4_Shaft tiles clean: 3 value bands, crisp mesh/rail/board seams, bolts and nails, no hatch/blobs/wear. Raised trim geometry: Backstop_Fence plinth x -5..5, y 0.20..0.36, z -11.58..-11.42 (0.16 m tall, 30 mm proud each side); Dugout_L/R_Wall plinth x -17.14..-16.86 / 16.86..17.14, y 0.20..0.36 (60 mm proud); Outfield_Fence_Main top rail y 2.80..2.92, z 19.42..19.58 (0.12 m tall, 20 mm proud); Scoreboard_Post_L/R and Light_Pole_1..4_Shaft base collars 0.28 square vs 0.20 post (40 mm proud), y 0.20..0.34/0.36. Precheck OK, bounds unchanged. Non-blocking note: trim box end faces are flush with the parent end faces (Backstop_Fence x +-5, Dugout walls z -1.3/3.3, Outfield_Fence_Main x +-19, base collars at y 0.20) so the small overlap on those end planes can z-fight; pull ends in 5 mm if walls are touched again.
round: 1

# library-the-archive roof
status: PASS
owner: critic-B
claimed_at: 2026-12-18T14:07:20Z
commit: 2ea36669789d19e14d9aae1570e9508fe9b3d2e1
bytes: 836996
score: 8
fixes: none blocking. Hard gates OK (paint 5,096 / ink 5,096 / total 10,192 / 2 draws / GLB 836,996 B / atlas 1024 px, 25,329 B / luma709 min 40.20, 0 px < 40 / ink 0.045 m / no near-black / 1 image). Roof, Roof_Vent tiles clean: 3 flat value bands, crisp standing-seam and louver lines, 6 fasteners per tile, no hatch/blobs/wear calls in the roof painters. Raised geometry: Roof gable prism 14.6 x 1.9 x 10.2 at y 5.77, z 0.4, 31 rings along x -7.3..7.3 with 0.035 m standing-seam relief on the 10-point folded chevron (ridge y 6.72, eaves y 4.82); Roof_Vent 1.2 x 0.32 x 1.0 at y 6.84, z 0.4, 8 rings along x -0.6..0.6 with 0.03 m louver relief, top y 7.0 (0.28 m above the ridge). Precheck OK, bounds unchanged (x -8..8, y 0..7, z -6..6). Non-blocking note: the 3 rust streaks on Roof are flat rectangular paint strips (u 0.20/0.56/0.88, v 0.10..0.34) with a 1.2 px outline, not smears; keep them as clean rectangles if the roof is touched again. Non-blocking note: Roof_Vent bottom sits at y 6.68, 0.04 m below the ridge at y 6.72, so the lower vent edge is sunk into the ridge. Non-blocking note: ink max displacement is 0.045 m, at the 45 mm limit.
round: 1

# farmhouse walls
status: FAIL
owner: critic-B
claimed_at: 2026-12-17T21:51:00Z
commit: 8c74cacdbb29aa5d3a886e1cffba3b7c6b78c16f
bytes: 700756
score: 6
fixes: Hard gates OK (paint 4216, total 8432, 2 draws, GLB 700756 B, atlas 1024, luma min 42.05, ink maxdisp 0.0450). Tiles: House_Body, Porch_Post_1..4, Porch_Rail, Chimney clean (3 bands, crisp clapboard/slat seams, nails) but Kudzu tile still has blobs, hatch strokes and wear smears -> repaint paint_kudzu clean (3 flat value bands, crisp leaf-cluster polygons and outlines, no blobs/hatch/wear/grain/cracks). Geometry: corner boards and frieze bands are real raised boxes, but the frieze boxes (x -6.08..6.08, y 5.80..5.96, z -3.52..-3.40 and z 5.00..5.08) overlap the corner boards (x -6.08..-5.92 / 5.92..6.08) and share coplanar outer faces at x +-6.08 and z -3.40/5.00 -> set both frieze boxes to x -5.92..5.92 so they butt the corner boards with no overlap. Porch_Post_1..4 have no cap/plinth boxes (flat prisms only) -> optional cap y 3.28..3.40 and plinth y 0.30..0.42 boxes inside the 0.18 m AABB.
round: 3

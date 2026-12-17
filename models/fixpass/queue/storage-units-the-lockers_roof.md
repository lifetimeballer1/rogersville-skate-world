# storage-units-the-lockers roof
status: PASS
owner: critic-B
claimed_at: 2026-12-17T23:32:07Z
commit: 501e2f772e26c232b0b7dd63d8257c4db084989b
bytes: 594380
score: 8
fixes: none blocking. Hard gates OK (paint 3,610 / ink 3,610 / total 7,220 / 2 draws / GLB 594,380 B / atlas 1024 px, 22,456 B / luma709 min 40.86, 0 px < 40 / ink 0.030 m / no near-black / 1 image). Block_Roof, Roof_Vent_1..4, Fascia_Front tiles clean: 3 flat value bands, crisp rib/seam/turbine-band lines, 6 rivets per tile, no hatch/blobs/wear/smear calls in the roof painters. Raised geometry: Block_Roof 31 rings along x -9..8 with 0.035 m corrugation ribs on the folded gable profile (17.0 x 1.34 x 5.8 at y 3.73); Roof_Vent_1..4 octagonal prisms 0.6 x 0.4 x 0.6 at y 4.2..4.6, stem/turbine/cap rings 0.15/0.0/0.08, standing 0.40 m above the roof; Fascia_Front trim box 16.6 x 0.18 x 0.18 at y 3.02, z -1.72, 10 rings along x -8.8..7.8 with 0.02 m trim relief, proud of the wall front. Precheck OK, bounds unchanged (x -9..9, y 0..4.6, z -4..4). Non-blocking note: rust streaks on Block_Roof are flat rectangular paint strips (u 0.18/0.54/0.86, v 0.10..0.34), not smears; keep them as clean rectangles if the roof is touched again. Non-blocking note: vent cap ring is flat (cap flat profile), so the top face sits flush with the top ring at y 4.6; no z-fight seen in the built layout checks.
round: 1

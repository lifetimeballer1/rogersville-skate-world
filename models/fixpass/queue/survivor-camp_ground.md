# survivor-camp ground
status: BLOCKED
owner: critic
claimed_at: 2026-12-17T21:55:33Z
commit: 0b1fed51134861c4f21e8ba18c7aa13f05e72c60
bytes: 681576
score: 6
fixes: BLOCKED (3 fails): round-3 fix not in built code: c0b45a8 only added apply14_ground_r3.py; built paint_atlas.py still has hatch/blobs/wear in paint_tower_platform (3 blobs/3 hatch/1 wear), paint_fire_ring (4/3/1), paint_fire_logs (3/3/1), paint_stash (5/3/1). Geometry fixed (pad top 0.12 > ground 0.10). To unblock: edit paint_atlas.py directly to remove t.hatch/t.blobs/t.wear from those 4 painters (keep 3 value bands, seams, fasteners), rebuild.
round: 3

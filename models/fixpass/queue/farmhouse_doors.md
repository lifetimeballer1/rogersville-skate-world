# farmhouse doors
status: FAIL
owner: critic
claimed_at: 2026-12-17T21:28:12Z
commit: ad43cd5c
bytes: 704692
score: 6
fixes: 1. paint_atlas.py has duplicate _shutter: delete old definition at line 614 (keep clean line 587) - it adds 3 blobs + 1 hatch to every shutter. 2. House_Body 12.16x5.7x8.76 at z 0.70 has front face z -3.68; front Door and 4 front windows (z -3.56..-3.40) are 0.12 m behind the wall face (hidden): set House_Body to (11.84, 5.7, 8.40) at z 0.80 (x +-5.92, z -3.40..5.00) so fronts stand 0.16 m proud and frames 0.28 m proud; clears spec hidden-window errors.
round: 2

# farmhouse doors
status: FAIL
owner: critic
claimed_at: 2026-12-17T21:20:37Z
commit: d84a625a41d3368b371ef13b4400f28ab75b6eba
bytes: 704700
score: 6
fixes: paint_atlas.py defines _shutter twice: delete the old duplicate at line 614 (keep clean line 587); it adds 3 blobs + 1 hatch to every shutter. Spec check FAIL: move _doors_extras door frame boxes to Door and window sill/lintel boxes to each window part instead of House_Body (body AABB then z -3.40..5.00; windows z -3.56..-3.40 no longer inside). Frames/sills/lintels otherwise real and clean.
round: 2

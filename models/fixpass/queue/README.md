# Model polish queue

One file per job: <id>_<region>.md. Regions: roof, doors, walls, ground.
Fields: status (TODO, WRITTEN, BUILT, PASS, FAIL, BLOCKED), owner, claimed_at, commit, bytes, score, fixes, round.
Claim: set owner and claimed_at (date -u), commit, git pull --rebase, push.
One writer per building: coder = town-hall then sports-complex-the-diamond; writer-B = country-church; writer-C = survivor-camp.
Runner builds one job at a time on the PC in the open Blender window, in building order.
Critic checks BUILT jobs, one region only, hard gates first (paint <= 6,000 tris, total <= 20,000, draws <= 3, GLB < 1.5 MB, atlas min luma 40, ink <= 45 mm, no near-black). Any gate miss is FAIL.

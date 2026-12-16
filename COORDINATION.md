# Coordination
Base: feat/rogersville-skate-world (head 4746073 at slice start)
Merged: PR #3 sink/stuck, PR #4 HUD, PR #6 invisible walls
Open: PR #5 ground authority (Muse, web/game.js regions: import/ground/cars/signs/campLight/grid; tools/layout_audit.py)
Model agent current: base house model, assets/, lot (2196,-2446) — do not touch
Muse current: branch collision-slide-first-loot — collider slide-along + stuck escape + low-speed steering + first loot within 50m
Files this slice: web/game.js (import, turnRate, collision block, loot call), web/loot_director.js, web/collision_slide.js, web/collision_slide_test.html, COORDINATION.md
House lot (2196,-2446): model agent only until house PR merges
Shared-file lock: Muse has web/game.js for this slice; PR #5 game.js edits are in different regions — rebase whichever merges second

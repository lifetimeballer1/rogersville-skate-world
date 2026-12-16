# Coordination
Base: feat/rogersville-skate-world (head d39c794; PR #15 merged, which carried the rebased PR #5 ground authority; PR #7, #12, #15 merged)
Merged: PR #3 sink/stuck, PR #4 HUD, PR #6 invisible walls, PR #7 collider slide/first loot, PR #12 layout audit, PR #15 ground authority
Open: see the GitHub PR list; model agent has PR #19 (`model/batch-3-buildings`) open and the other agent slices are separate PRs
Model agent current: batch 3 PR #19; base house model, assets/, lot (2196,-2446) next after this batch — do not touch
Muse current: hazard/map/sound/layout slices in own branches; rebase on d39c794
House lot (2196,-2446): model agent only until house PR merges

## Model agent batch 3 (current PR)
- Branch: `model/batch-3-buildings`, rebased onto `feat/rogersville-skate-world` at `d39c794`.
- PR: opened from `model/batch-3-buildings`; do not merge, owner merges.
- Files touched: `COORDINATION.md`, `models/README.md`, `models/manifest.json`,
  `models/high-school/high-school.glb`, `models/apartment-block/apartment-block.glb`,
  `models/commercial-storefront/commercial-storefront.glb`,
  `models/pinewood-outlet/pinewood-outlet.glb`, `models/self-storage/self-storage.glb`,
  `models/police-cruiser/police-cruiser.glb`,
  `models/sunshine-car-wash/skip-list.md` (deleted in the maintenance commit),
  and `models/screenshots/*.png` (batch 1-2 retakes plus batch 3 noon, dawn and night).
- Not touched: `web/`, `tools/`, `index.html`, `data/game/building_overrides.json`, town placement data,
  `layout-ground-authority`.
- Shared model tooling lives outside this repo in the model workspace (`models/_lib/`):
  `building_specs.py`, `vehicle_specs.py`, `style_building.py`, `style_vehicle.py`,
  `verify_game_glb.py`, `test_building_part_accounting.py`.
- Batch 3 verifier: all six GLBs PASS (`verify_game_glb.py`); styled-vehicle checks added for
  `police-cruiser`; negative part-accounting test passes. The style/verifier tooling lives in the
  model workspace `models/_lib/` (outside this repo).
- Muse follow-up: `data/game/building_overrides.json` still has self-storage footprint `[56, 30]`
  while the visible rows are 41.3 x 21.1 m; model agent did not edit town placement data.
- Self-storage: all 30 door node names kept. No self-storage door-opening/blocking code exists in the
  repo at this base, so the game closes 0 of 30. The source paints 9 doors differently
  (`A_02`, `A_05`, `A_07`, `A_09`, `A_12`, `B_01`, `B_04`, `B_08`, `B_11`), but that is paint only.
- `police-cruiser`: 8 draws (paint, ink, glass, taillight, four wheel meshes) because the game needs
  four spinning wheel nodes and separate glass/taillight materials; differs from the static-building
  3-draw gate and needs owner/audit acceptance.
- Not verified: live Pages deploy (branch not merged), phone ride spawn-to-base on batch 3,
  collision/invisible walls, sinking/floating under the player, touch-target sizes. Night captures use
  the Night sky/lighting preset with exposure lifted to 2.2 for review (game Night exposure is 0.86).

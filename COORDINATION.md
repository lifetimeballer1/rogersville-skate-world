# Coordination
Base: feat/rogersville-skate-world (head 097440f; PR #15, #14, #16, #17 and #19 merged)
Merged: PR #3 sink/stuck, PR #4 HUD, PR #6 invisible walls, PR #7 collider slide/first loot, PR #12 layout audit, PR #14 building classification, PR #15 ground authority, PR #16 QA loops 2-4, PR #17 hazard/needs/clock, PR #19 models batch 3
Open: model follow-up PR from `model/batch-3-audit-fixes`; other agent slices are separate PRs
Model agent current: batch 3 audit-fix PR; base house model, assets/, lot (2196,-2446) next after this batch — do not touch
Muse current: hazard/map/sound/layout slices in own branches; rebase on 097440f
House lot (2196,-2446): model agent only until house PR merges

## Model agent batch 3
- Main branch: `model/batch-3-buildings`; PR #19 was merged by the owner at `5c147b1` (head `d06c97e`).
- Follow-up branch: `model/batch-3-audit-fixes`, off `feat/rogersville-skate-world` at `097440f`.
- Follow-up PR: carries the post-audit README/COORDINATION corrections, reframed batch 3 captures,
  high-school close-up and palette-compressed screenshots. Do not merge; owner merges.
- Follow-up files touched: `COORDINATION.md`, `models/README.md`, `models/screenshots/*.png`
  (all 31 captures palette-compressed; `high-school-close-390x844.png` added; commercial, pinewood
  and high-school reframed).
- Main PR files touched (already in base): `COORDINATION.md`, `models/README.md`, `models/manifest.json`,
  the six batch 3 GLBs, `models/sunshine-car-wash/skip-list.md` (deleted), and `models/screenshots/*.png`.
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
- Not verified: live Pages deploy was not checked, phone ride spawn-to-base on batch 3,
  collision/invisible walls, sinking/floating under the player, touch-target sizes. Night captures use
  the Night sky/lighting preset with exposure lifted to 2.2 for review (game Night exposure is 0.86).

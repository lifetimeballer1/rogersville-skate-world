# Review - workbench-crafting (harsh critic)

Standard: `concept_art/REVIEW_STANDARD.md`. Date: 2026-12-18.
Evidence: `renders/workbench-crafting/` wb_before_* (front / left / back / 3-4 /
top, closeup, phone); audit from `_lib/audit_model.py`, spec from
`tools/check_model_spec.py`.

## Hard gates

- audit 11/11 PASS (2 draws, 2 materials, prop cap, GLB < 1 MB, ground 0)
- spec check PASS

## Critic

| Rule | Score | Note |
|---|---|---|
| 2 Far-read | 9 | reads as a workbench with storage |
| 3 Shape hierarchy | 9 | bench > boxes > latches/nails |
| 5 No floaters/holes | 9 | audit clean |
| 7 Colours | 9 | warm wood, olive box, muted tools |
| 12 Gear is 3D | 9 | legs, apron, toolbox, ammo box are shapes |
| 20 Hand-painted surface | 9 | banded boards, painted metal |
| 21 Painted value shapes | 9 | 3 bands per part |
| 22 Painted ink detail | 8 | one small defect: rust spots read as random blobs |
| 23 Matte | 9 | roughness 0.95, metallic 0 |
| 26 Wear logic | 9 | rust on the metal boxes, worn edges |
| 27 Close-up | 9 | crisp seams, labels |
| 28 Ink outline | 9 | continuous |
| 34 Triangle cap | 9 | inside prop target |
| 36 Economy | 10 | 2 materials, 2 draws |
| 37 Texture | 9 | one 1024 atlas |
| 40 In-game | not run | - |
| 41 Scale | 9 | per spec |
| 43 Pivot/ground | 9 | on ground, centred |
| 48 In-game readability | not run | - |
| 49 No overlap | 9 | no visible coplanar overlap |
| 51 Set consistency | 9 | prop family |

Lowest assessed = 8 (22). **PASS at 9/10 likeness** by the local read.
Next detail pass (if wanted): turn the rust spots into crisp edge stains.

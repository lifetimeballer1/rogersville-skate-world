# base-barricade

- **Ref:** `base_pieces_sheet.webp` 11 Barricade — Tiers. **Id:** `base-barricade` — **new piece, not wired yet**: no `barricade` entry in `data/game/base_pieces.json` or `MODEL_IDS.base`; the tier names Makeshift / Mended / Proper match `web/mend_building.js` (`MEND_PIECES.barricade`, edge piece on one 2 m tile edge) and `web/base_house_site.js` (`BARRICADE_TIER_NAMES`). **Files (one per tier, same geometry/nodes, material colours only):** `models/base-barricade/base-barricade.glb` (tier 1 Makeshift), `base-barricade-t2.glb` (tier 2 Mended), `base-barricade-t3.glb` (tier 3 Proper). Variant naming matches the house kit and `scripts/update_models_manifest.py` (`-t2`, `-t3`).
- **One line:** 2 m barricade panel in three material tiers: Makeshift scrap boards, Mended patchwork + straps, Proper squared timber + steel sheet.

## Size, grid, origin

- W × D × H: 2.00 × 0.40 × 1.20 m for all tiers (same footprint, same node names, same tri count; only atlas colours change).
- 2 m grid: one tile edge × 0.4 m deep (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseBarricade_Root`.

## Parts (painted mesh `BaseBarricade_Paint`, atlas `mat_base-barricade`; identical for t1/t2/t3)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour t1 Makeshift | Colour t2 Mended | Colour t3 Proper | Tris |
|---|---|---|---|---|---|---|---|
| Post_L | box | 0.14 × 1.20 × 0.14 | -0.90, 0.60, 0 | #6A5040 | #6A5040 | #6A5040 | 12 |
| Post_R | box | 0.14 × 1.20 × 0.14 | 0.90, 0.60, 0 | #6A5040 | #6A5040 | #6A5040 | 12 |
| Foot_L | box | 0.24 × 0.10 × 0.40 | -0.90, 0.05, 0 | #43332A | #43332A | #43332A | 12 |
| Foot_R | box | 0.24 × 0.10 × 0.40 | 0.90, 0.05, 0 | #43332A | #43332A | #43332A | 12 |
| Leaf_Board_A | box | 0.50 × 0.82 × 0.05 | -0.52, 0.62, 0 | #B98854 | #907060 | #907060 | 12 |
| Leaf_Board_B | box | 0.50 × 0.82 × 0.05 | 0, 0.62, 0 | #6A5040 | #B98854 | #907060 | 12 |
| Leaf_Board_C | box | 0.50 × 0.82 × 0.05 | 0.52, 0.62, 0 | #B98854 | #907060 | #907060 | 12 |
| Leaf_Rail_Top | box | 1.64 × 0.12 × 0.05 | 0, 0.98, 0.06 | #6A5040 | #6A5040 | #7E8890 | 12 |
| Leaf_Rail_Bottom | box | 1.64 × 0.12 × 0.05 | 0, 0.30, 0.06 | #6A5040 | #6A5040 | #7E8890 | 12 |
| Leaf_TinPatch | box | 0.62 × 0.52 × 0.03 | 0.30, 0.62, -0.045 | #A6512A | #7E8890 | #6F7A84 | 12 |
| Leaf_Brace | box | 1.55 × 0.10 × 0.05 | 0, 0.62, -0.02, rot Z 34° | #6A5040 | #6A5040 | #6A5040 | 12 |
| Leaf_Strap_L | box | 0.08 × 0.86 × 0.04 | -0.36, 0.62, -0.08 | #6A5040 | #56606A | #56606A | 12 |
| Leaf_Strap_R | box | 0.08 × 0.86 × 0.04 | 0.36, 0.62, -0.08 | #6A5040 | #56606A | #56606A | 12 |
| Bolt_1..4 | box ×4 | 0.06 × 0.06 × 0.06 | ±0.36, 0.98 / 0.26, -0.10 | #6A5040 | #8B939C | #8B939C | 48 |
| Rope_Lash | box | 0.18 × 0.08 × 0.18 | 0, 0.98, 0.0 | #6B4630 | — (paint #56606A) | — (paint #8B939C) | 12 |
| Grain_And_Rust | paint only | — | board faces | #6A5040 / #A6512A | #A6512A | #56606A | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 200 per file (ceiling 6,000). Ink tris ≤ paint. Total ≤ 400 per file (ceiling 20,000; `item` cap 3,000). Draws: 2 per file (paint + ink). GLB < 1.5 MB per file (aim < 400 KB).

## Ink (all parts)

- One shell `BaseBarricade_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-barricade`: one 1024 px sRGB atlas per tier file, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: all parts here exceed 0.20 m except bolts, feet and lashings; hull everything over 0.20 m. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- Game collision rect once wired: `w 2.0 × d 0.4 m` centred on origin, same for all tiers. Mesh stays inside it (posts/feet reach x ±0.97, z ±0.20). `solid: true`: blocks the player and enemies.
- Player use: defense piece on a 2 m tile edge; upgrade in place (Makeshift → Mended → Proper) swaps `-t2`/`-t3` files with no geometry or footprint change.

## Sheet traps

- **Not wired:** `barricade` is not yet a `base_pieces.json` piece or a `MODEL_IDS.base` entry; `web/mend_building.js` is not wired into the live game. Build the files now; code lane adds the slot.
- "Upgrade in place. Same footprint, material language changes." — enforce identical geometry, node names and tri count across t1/t2/t3; only atlas colours differ, like `base-floor`/`base-wall` tiers in `models/README.md`.
- "Damage states: add cracks / lean, not new mesh." — cracks and lean are paint only; no extra damage meshes.
- "All pieces snap to 1m grid" — game grid is 2.0 m; edge piece on one 2 m tile edge.
- Concept labels ("DEFENSE / WALL", "TIER 1 — MAKESHIFT", "FRONT", "SIDE", "TOP") are sheet chrome, not mesh text.

## Done when

- [ ] Three files exist: `base-barricade.glb`, `base-barricade-t2.glb`, `base-barricade-t3.glb`; same nodes, bounds x ±1.00, z ±0.20, y 0.00–1.20; root `BaseBarricade_Root`.
- [ ] Paint tris ≤ 200 per file; ink ≤ paint; 2 draws per file; atlas ≤ 1024; each GLB plain < 1.5 MB; `audit_model.py` passes on each.
- [ ] Each `BaseBarricade_ink` 0.012 m, flipped, rim off, material checks pass; coverage ≤ 0.085 m.
- [ ] Tier colours differ as tabled; geometry and tri counts identical across tiers; no readable text.

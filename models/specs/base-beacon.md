# base-beacon

- **Ref:** `base_pieces_sheet.webp` 09 Beacon. **Id:** `base-beacon` — **new slot, not wired yet**: no entry in `data/game/base_pieces.json` and no `MODEL_IDS.base.beacon` in `web/model_pack.js`. Convention: piece type `beacon`, file `models/base-beacon/base-beacon.glb`. **File:** `models/base-beacon/base-beacon.glb`.
- **One line:** 3 m signal beacon: stone-footed timber pole, crossarm with rust-orange signal cloth, hanging lantern.

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 3.00 m. Pole Ø0.10 m on a Ø0.56 m stone ring; crossarm reaches x -0.75, cloth hangs to y 1.80, lantern at x +0.37 (all inside 1.00 × 1.00 m).
- 2 m grid: recommended piece footprint `w: 1, d: 1` when wired; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (+Y up; Blender front +Y). Root node `BaseBeacon_Root`.

## Parts (painted mesh `BaseBeacon_Paint`, atlas `mat_base-beacon`)

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris |
|---|---|---|---|---|---|
| Stone_1..5 | box ×5 on Ø0.46 ring | 0.16 × 0.14 × 0.16 each | ring radius 0.23, y 0.07, 72° apart | #9A9A90 / #6E6E66 | 60 |
| Pole | cylinder Ø0.10 × 3.00 | 0.10 × 3.00 × 0.10 | 0, 1.50, 0 | #6A5040 | 16 |
| Crossarm | box | 0.70 × 0.08 × 0.08 | -0.35, 2.55, 0 | #907060 | 12 |
| Cloth_Signal | box | 0.34 × 0.72 × 0.02 | -0.55, 2.17, 0 | #B85A3A with #E8A43A patch paint | 12 |
| Lantern_Arm | box | 0.36 × 0.06 × 0.06 | 0.20, 2.78, 0 | #43332A | 12 |
| Lantern_Hook | box | 0.02 × 0.10 × 0.02 | 0.37, 2.72, 0 | #56606A | 12 |
| Lantern_Cap | box | 0.18 × 0.05 × 0.18 | 0.37, 2.64, 0 | #56606A | 12 |
| Lantern_Body | box | 0.14 × 0.22 × 0.14 | 0.37, 2.50, 0 | #E8A43A | 12 |
| Lantern_Base | box | 0.16 × 0.04 × 0.16 | 0.37, 2.37, 0 | #56606A | 12 |
| Lashing_Top | box | 0.16 × 0.07 × 0.16 | 0, 2.55, 0 | #6B4630 | 12 |
| Lashing_Low | box | 0.14 × 0.06 × 0.14 | 0, 1.25, 0 | #6B4630 | 12 |
| Cloth_Patch | paint only | — | on Cloth_Signal | #E8A43A / #A6512A | 0 |

**Budget:** atlas ≤ 1024 px. Paint tris ≤ 220 (ceiling 6,000). Ink tris ≤ paint. Total ≤ 440 (ceiling 20,000; `item` cap 3,000). Draws: 2 (paint + ink). GLB < 1.5 MB (aim < 400 KB).

## Ink (all parts)

- One shell `BaseBeacon_ink`: duplicate of painted mesh, Solidify 0.012 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Material `ink`: #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1.
- Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) d ≥ 0.20; mid (0.80, 0.75, 0.68) -0.25 ≤ d < 0.20; dark (0.56, 0.46, 0.38) d < -0.25; d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-beacon`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.
- Hand rule: parts over 0.20 m are hulled (pole, crossarm, cloth); only ≤ 0.20 m parts (lantern pieces, lashings, stones) stay paint only. Coverage ≤ 0.085 m. Overrides `STYLE_BLENDER.md` thickness table.

## Collision and use

- When wired: collision rect `w 1.0 × d 1.0 m` centred on origin (data footprint); mesh stays inside it. The pole is thin, so a smaller post collider (0.14 × 0.14 m) plus the 1 × 1 build rect is the intended shape if the code lane adds a custom collider.
- Player use: landmark/light piece (Beacon objective chain in `web/risk_map.js` is logic side, not this mesh). "Adjustable height" is game logic: the mesh is fixed at 3.00 m.

## Sheet traps

- **Not in the game yet:** `beacon` is not a piece type in `data/game/base_pieces.json`, not in `MODEL_IDS.base`, and not in `web/base.js` BUILDERS. The model can land before the code lane wires it; the game ignores unlisted files.
- "Adjustable height" is not three mesh variants; build one 3.00 m model.
- "Signal light" is a painted lantern, no emissive material; game light is optional.
- "All pieces snap to 1m grid" — game grid is 2.0 m; recommended footprint is 1 × 1 m inside a 2 m tile.
- Concept labels ("LANDMARK / LIGHT", "FRONT") are sheet chrome, not mesh text.

## Done when

- [ ] Bounds x ±0.50, z ±0.50, y 0.00–3.00; root `BaseBeacon_Root`.
- [ ] Paint tris ≤ 220; ink ≤ paint; 2 draws; atlas ≤ 1024; GLB plain < 1.5 MB; `audit_model.py` passes.
- [ ] `BaseBeacon_ink` 0.012 m, flipped, rim off, material checks pass; parts > 0.20 m hulled; coverage ≤ 0.085 m.
- [ ] No emissive material; cloth hangs freely inside the footprint.

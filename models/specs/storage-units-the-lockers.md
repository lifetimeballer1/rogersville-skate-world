# storage-units-the-lockers

- **Ref:** `refs/roger-storage-units-the-lockers-ref-sheet.webp` (The Lockers storage sheet, Drive Refs); old planned id `self-storage` in `concept_art/MODEL_LIST.md`. **Id:** `storage-units-the-lockers` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/storage-units-the-lockers/storage-units-the-lockers.glb`.
- **One line:** The Lockers self-storage block: single-storey cream corrugated building with five sage roll-up shutter doors, side door and wall light, brown weathered gable roof with four turbine vents, chain-link fence with gate and padlock, three rust bollards on a gravel-and-weeds apron.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 18 × 8 × 4.6 m
- **Bounds (x, y, z):** x -9..9, y 0..4.6, z -4..4 m
- **Collision box:** x -9..9, y 0..4.6, z -4..4 m

## Size, grid, origin

- W × D × H: 18 × 8 × 4.6 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet has no dimension labels for the locker block; this spec builds one 18 × 8 m five-bay block at 4.6 m to the vent tops (eaves 3.06 m, ridge 4.4 m).
- Block body 16.6 × 5.2 m (x -8.8..7.8, z -1.6..3.6); each roll-up door 2.4 × 2.4 m; chain-link fence 1.4 m high with 1.6 m posts on the +X side; gravel apron 18 × 8 m.
- Origin: ground centre of the block footprint, front -Z (+Y up; Blender front +Y). Root node `storage-units-the-lockers`. Roll-up doors face -Z; fence and gate run along the +X side.
- **Mesh nodes (2 draws):** `Lockers_Paint`, `Lockers_ink`. No game code reads locker nodes yet; keep these names.
- Game placement: not wired. Existing slot `self-storage` (Cypress Mini Storage, footprint `[56, 30]`, two long rows) is separate; `storage-units-the-lockers` needs its own `building_overrides.json` row (footprint `[18, 8]`, clear `[18, 8]`, pad 1, old null, collide true) for a single five-bay block.

## Parts (painted mesh `Lockers_Paint`, one atlas `mat_storage-units-the-lockers`, 1024 px; hull rule in Ink)

### Lockers_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Ground_Apron | gravel and weeds base slab | 18 × 0.16 × 8 | 0, 0.08, 0 | #B4B2A6 gravel + #6E7048 weeds | 340 | hull |
| Block_Body | cream corrugated metal storage block | 16.6 × 2.9 × 5.2 | -0.5, 1.61, 1 | #D6C3A3 + #A8946F ribs + #A6512A rust at base | 820 | hull |
| Block_Roof | brown weathered gable roof prism | 17 × 1.34 × 5.8 | -0.5, 3.73, 1 | #8C7A64 + #6A5040 + #A6512A rust + #C97A3F light | 620 | hull |
| Door_Rollup_1 | sage roll-up shutter door | 2.4 × 2.4 × 0.12 | -6.6, 1.36, -1.66 | #6E7048 + #4E5434 slats + #A6512A rust edge | 150 | hull |
| Door_Rollup_2 | sage roll-up shutter door | 2.4 × 2.4 × 0.12 | -3.9, 1.36, -1.66 | #6E7048 + #4E5434 slats + #A6512A rust edge | 150 | hull |
| Door_Rollup_3 | sage roll-up shutter door | 2.4 × 2.4 × 0.12 | -1.2, 1.36, -1.66 | #6E7048 + #4E5434 slats | 150 | hull |
| Door_Rollup_4 | sage roll-up shutter door | 2.4 × 2.4 × 0.12 | 1.5, 1.36, -1.66 | #6E7048 + #4E5434 slats | 150 | hull |
| Door_Rollup_5 | sage roll-up shutter door | 2.4 × 2.4 × 0.12 | 4.2, 1.36, -1.66 | #6E7048 + #4E5434 slats + #A6512A rust edge | 150 | hull |
| Door_Side | sage metal side door | 1 × 2.2 × 0.12 | 6.6, 1.26, -1.66 | #6E7048 + #4E5434 + #D6C3A3 handle paint | 120 | hull |
| Roof_Vent_1 | roof turbine vent, 8-sided | 0.6 × 0.4 × 0.6 | -5.4, 4.4, 1 | #8B939C + #56606A | 44 | hull |
| Roof_Vent_2 | roof turbine vent, 8-sided | 0.6 × 0.4 × 0.6 | -2.4, 4.4, 1 | #8B939C + #56606A | 44 | hull |
| Roof_Vent_3 | roof turbine vent, 8-sided | 0.6 × 0.4 × 0.6 | 0.6, 4.4, 1 | #8B939C + #56606A | 44 | hull |
| Roof_Vent_4 | roof turbine vent, 8-sided | 0.6 × 0.4 × 0.6 | 3.6, 4.4, 1 | #8B939C + #56606A | 44 | hull |
| Fascia_Front | sage front eave fascia | 16.6 × 0.18 × 0.18 | -0.5, 2.98, -1.72 | #6E7048 + #4E5434 | 80 | hull |
| Bollard_1 | rust-orange steel bollard | 0.16 × 0.65 × 0.16 | -7.8, 0.485, -1.85 | #A6512A + #6E3320 | 44 | hull |
| Bollard_2 | rust-orange steel bollard | 0.16 × 0.65 × 0.16 | -1.2, 0.485, -1.85 | #A6512A + #6E3320 | 44 | hull |
| Bollard_3 | rust-orange steel bollard | 0.16 × 0.65 × 0.16 | 5.5, 0.485, -1.85 | #A6512A + #6E3320 | 44 | hull |
| Door_Light | wall light above side door | 0.24 × 0.28 × 0.2 | 6.6, 2.56, -1.66 | #D6C3A3 warm lens paint + #56606A frame | 40 | hull |
| Fence_Post_1 | chain-link fence post | 0.08 × 1.6 × 0.08 | 8.55, 0.96, -3.6 | #56606A + #8B939C | 36 | hull |
| Fence_Post_2 | chain-link fence post | 0.08 × 1.6 × 0.08 | 8.55, 0.96, -1.4 | #56606A + #8B939C | 36 | hull |
| Fence_Post_3 | chain-link fence post | 0.08 × 1.6 × 0.08 | 8.55, 0.96, 0.8 | #56606A + #8B939C | 36 | hull |
| Fence_Post_4 | chain-link fence post | 0.08 × 1.6 × 0.08 | 8.55, 0.96, 2.9 | #56606A + #8B939C | 36 | hull |
| Fence_Panel_1 | chain-link mesh panel, painted diamond pattern | 0.07 × 1.4 × 2.1 | 8.55, 0.96, -2.5 | #8B939C + #56606A diamond paint | 110 | hull |
| Fence_Panel_2 | chain-link mesh panel, painted diamond pattern | 0.07 × 1.4 × 2.1 | 8.55, 0.96, -0.3 | #8B939C + #56606A diamond paint | 110 | hull |
| Gate_Leaf | chain-link gate leaf, painted diamond pattern | 0.07 × 1.4 × 2.02 | 8.55, 0.96, 1.87 | #8B939C + #56606A diamond paint + #A6512A rust | 140 | hull |
| Gate_Padlock | steel padlock | 0.12 × 0.16 × 0.08 | 8.46, 1, 0.9 | #56606A + #C9AA56 brass paint | 28 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Lockers_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 26 hull, 0 detail parts (26 rows). Hull: Ground_Apron, Block_Body, Block_Roof, Door_Rollup_1, Door_Rollup_2, Door_Rollup_3, Door_Rollup_4, Door_Rollup_5, Door_Side, Roof_Vent_1, Roof_Vent_2, Roof_Vent_3, Roof_Vent_4, Fascia_Front, Bollard_1, Bollard_2, Bollard_3, Door_Light, Fence_Post_1, Fence_Post_2, Fence_Post_3, Fence_Post_4, Fence_Panel_1, Fence_Panel_2, Gate_Leaf, Gate_Padlock. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_storage-units-the-lockers`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 4.630 m.

## Collision and use

- Collision box: x -9..9, y 0..4.6, z -4..4 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 18.0 × 8.0 m from the placement row (`collide: true`); mesh stays inside it.
- Player use: storage unit block; roll-up doors and side door face -Z, chain-link yard and gate on +X; solid cover and loot location (loot is game-side).

## Sheet traps

- Sheet shows one block of five roll-up doors plus a side door, and the old concept note said 'two long rows, ~40 m each': this spec is one 5-bay block (18 × 8 m), not the 56 × 30 m two-row site. Existing `self-storage` row stays unchanged.
- No lettering, unit numbers, padlock markings or 'THE LOCKERS' sign; any door number is a blank painted plate (paint only).
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (fence panel and gate 0.07 m, fence posts 0.08 m, padlock 0.08 m, roof fascia 0.18 m, doors 0.12 m).
- Chain-link is a solid hulled panel with a painted diamond pattern (0.07 m thick), not transparent cards or wire tubes; gate leaf meets its posts (2 cm tolerance) and the padlock sits on the gate edge.
- Five roll-up doors, side door, light and bollards touch the body/apron; vents straddle the roof ridge (y 4.2..4.6) and are not hidden inside the roof box; no floating fascia.
- Roof is mid brown weathered metal (#8C7A64 / #6A5040 with light and rust paint), not a near-black slab; no emission on the door light.

## Done when

- [ ] Bounds: x -9..9, y 0..4.6, z -4..4 m
- [ ] Collision box matches Bounds: x -9..9, y 0..4.6, z -4..4 m
- [ ] Budget: paint tris 3610 / cap 6000; ink tris 3610; total 7220 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 26 hull, 0 detail parts (see Ink)

<!-- fixpass1-storage-units-the-lockers-spec -->

## roof fix round 1 (LK4)

- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Fascia_Front raised to y 2.93..3.11. Counts unchanged: paint 3610, ink 3610, total 7220.

<!-- LK4-spec -->

## doors fix round 1 (LK5)

- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: roll-up doors and side door moved 0.02 m proud; door light moved 0.02 m proud; gate leaf and padlock moved 0.02 m proud. Counts unchanged: paint 3610, ink 3610, total 7220.

<!-- LK5-spec -->

## walls fix round 1 (LK6)

- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: bollards moved 0.03 m forward; fence posts moved 0.02 m proud of the panels. Counts unchanged: paint 3610, ink 3610, total 7220.

<!-- LK6-spec -->

## ground fix round 1 (LK7)

- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: Ground_Apron raised to y 0..0.18 (0.02 m thicker top). Counts unchanged: paint 3610, ink 3610, total 7220.

<!-- LK7-spec -->

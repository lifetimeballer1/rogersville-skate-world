# country-church

- **Ref:** Drive master sheet `roger-church-variants-ref-sheet.webp` (id `13Q4UxzGfYb4XaaIVlwf9QgYNfpXwDknW`, 2288 × 1088, 883,794 B, sha256 `1ddeaf95dd8a1c9e17e6e332dc5131153bb2c242a85ed9f713597fd9ab74048e`) — LEFT variant (white clapboard country church with steeple/gable roof); middle red-brick and right flat-roof variants are alternatives, not this building. Interior sheet `roger-church-interior-ref-sheet.webp` (id `1d_0Qppsytf_MERAVppcQ7kA2yNqNGJdk`, 1408 × 1760) used only for what is visible from outside through the openings (pointed-arch stained-glass windows with cross motif, boarded window with planks); no interior built. `roger-church-first-light-chapel-ref-sheet.webp` (id `1Le82yo7V77Qw9fLh3a-NebHBmKcd6YfD`) is a different building and was not used. **Id:** `country-church` (placement row unchanged: anchor (2503.6, -2430.6), yaw 88.4, footprint [15, 22], clear [66, 70], pad 1.0, `collide: true`, `yOffset: 0.26` in `data/game/building_overrides.json`). **File:** `models/country-church/country-church.glb`.
- **One line:** White clapboard country church from the Drive master sheet: 10.0 × 16.0 m nave on a stone plinth, eave 5.60 m, grey standing-seam metal gable roof at the sheet pitch (ridge 10.75 at x 0, gable rise 5.15 / wall 5.60 = 0.92, eaves 5.60 at x ±5.6, z -8..9), square louvered belfry steeple on the ridge at z -5.8 (base 1.90 × 1.70 × 1.90, belfry 1.60 × 1.95 × 1.60 with one pointed-arch louver per face, flared skirt 2.15 m, sheet-ratio octagonal spire 1.28 m base × 3.49 m tall = 0.80 × belfry width and 1.79 × belfry height, cross top 17.26 m), 11 pointed-arch windows 1.10 × 2.90 m (front 2, +X sheet side 4 with the front-most boarded, -X side 3, rear 2 with Window_Rear_1 boarded; stained glass with cross motif from the interior sheet, white sills), blue-grey double door 1.96 × 2.40 m in white trim with 2×3 glazed panes per leaf and brass handles on a 3-riser stone stair 3.0 m wide (top 0.45, z -9.30..-7.50), white gable louver 0.62 × 0.75, roofed wooden notice board 1.90 × 1.15 m with one blank sheet on 2 posts at the -X end of the front wall (x -5.00, clear of every window), 2 kudzu masses at opposite corners (front +X, rear -X).
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 15.0 × 21.0 × 17.26 m
- **Bounds (x, y, z):** x -7.50..7.50, y 0.00..17.26, z -10.50..10.50 m
- **Collision box:** x -7.50..7.50, y 0.00..17.26, z -10.50..10.50 m

## Reference sheet (read view by view)

Master sheet `roger-church-variants-ref-sheet.webp` (2288 × 1088), left variant, read view by view. Every must-have feature with count, size and sheet position:

| Sheet panel | Sheet fact / size | Use in the model |
|---|---|---|
| Left variant 3/4 top view | white clapboard nave, grey metal gable roof with standing seams, steeple on the ridge near the front gable; +X (viewer-left) long wall shows 4 pointed-arch windows, the front-most BOARDED with 5 rough planks, the other 3 stained glass; kudzu at both front corners | nave x -5..5, z -7.5..8.5, wall top 5.60; Roof_L/R 17.0 m long, z -8..9; steeple at z -5.8; Window_PosX_1 boarded (z -5.0), Window_PosX_2/3/4 stained glass |
| Left variant front elevation | front gable with double door in the centre, 2 pointed-arch windows flanking the door, 3-riser stone stair, white corner boards and rake trim, attic louver near the apex; front elevation pixels: wall 98 px = 5.60 m, gable rise 90 px (ratio 0.92), belfry 34 px (1.94 m), spire 61 px (3.49 m, ratio 1.79 × belfry), spire base 36 px (0.80 × belfry width 45 px), cross 15 px, cross top 301 px above ground | Door_Leaf_L/R 0.98 × 2.40 m at x ±0.49, y 0.45-2.85; Window_Front_L/R at x ±3.20; Step_Lower/Upper/Landing 3.0 m wide; Door_Surround_L/R/Head; Gable_Louver_F 0.62 × 0.75 at (0, 9.25) 0.85 m below apex 10.47 |
| Left variant steeple detail | square white clapboard base on the ridge, belfry with a pointed-arch louvered opening on each visible face, flared square skirt/cornice, tall octagonal grey metal spire, cross finial | Steeple_Base 1.90 × 1.70 × 1.90 y 9.30-11.00; Steeple_Belfry 1.60 × 1.95 × 1.60 y 11.00-12.95; Steeple_Skirt 2.15 × 0.22 × 2.15 y 12.95-13.17; Steeple_Spire 1.28 base, 3.49 tall, y 13.17-16.66; Steeple_Cross_V/H, top 17.26 |
| Detail strip (boarded window, door, notice board) | boarded pointed-arch window (5 horizontal rough planks); blue-grey door leaves with 2×3 glazed upper panes, lower wood panel, 2 brass handles; wooden notice board with small pitched roof and one blank sheet on 2 posts | window_tile winboard 5 planks; door_front_tile mirrors town-hall pattern in BLUE ramp with 2×3 panes; Sign_Board 1.90 × 1.15 + Sign_Roof_F/B + Sign_Post_A/B; one blank PAPER sheet |
| Interior sheet (windows only) | pointed-arch stained-glass windows, diamond lattice with amber/red panels and a central cross motif; one bay boarded with crossed planks; pale walls | exterior face of each window tile carries the pointed-arch stained-glass lattice + cross motif (seen through the opening from outside); no interior, no pews, no floor plan built |
| Palette swatches | cream/white clapboard, cream trim, dusty blue-grey door, faded red/amber accents, sage kudzu, grey stone, grey metal roof with rust; | CLAP (214,206,184)/(180,172,152)/(136,130,114); TRIM (198,190,168)/(164,156,138)/(122,116,102); ROOF (160,163,158)/(124,129,126)/(92,97,96), ink (88,72,58); BLUE (150,172,184)/(116,140,156)/(84,106,122); KUDZU (150,162,118)/(114,127,88)/(78,91,62); STONE (182,176,162)/(150,145,134)/(114,110,102); WOOD (176,138,102)/(142,108,78)/(106,80,56) |

Sheet-silent walls: the master sheet shows no -X side and no rear elevation; per the conflict rule the old model's openings are kept there (-X side 3 windows, rear 2 windows) and the +X sheet side takes the sheet count of 4.

## Size, grid, origin

- W × D × H: 15.00 × 21.00 × 17.26 m (header = part-table bounds = collision box = Done-when bounds; footprint 15 × 21 m stays inside the placement footprint [15, 22]; the footprint is untouched. **Height ruling (owner, fix pass 1):** the sheet front elevation is master for this building; the old 12.00 m top is dropped. Sheet pitch 0.92 puts the ridge at 10.75 m; the sheet spire (61 px vs belfry 34 px, on wall 98 px = 5.60 m) puts the cross at 17.26 m. G11's height window must be re-derived from the sheet, as was done for the fire station; the spire and pitch are not shrunk to hit the old 12 m).
- Bounds x -7.50..7.50 (kudzu front +7.50, kudzu rear -7.50), y 0.00..17.26 (Steeple_Cross_V top), z -10.50..10.50 (Sign_Roof_F front eave -10.50, Kudzu_Rear back +10.50). Bbox centre is (0, 8.63, 0): origin is the ground centre, tol 0.002 m.
- Footprint: nave walls x -5.0..5.0, z -7.5..8.5; roof x ±5.6, z -8.0..9.0, ridge y 10.75 at x 0, eaves y 5.60 (gable rise 5.15, pitch 0.92); gable apex 10.47; steeple base z -5.8; front stair z -9.30..-7.50; front wall face z -7.5; back wall face z +8.5.
- Front facade faces -Z (+Y up; Blender front +Y). Root node `country-church`. **Axis note:** the building axis is at x 0, so `_L`/`_R` pairs mirror about x 0 (R01: Roof_L/R, Eave_Fascia_L/R, Gable_Trim_FL/FR/BL/BR, Wall_L/R, Foundation_L/R, Door_Leaf_L/R, Door_Surround_L/R, Window_Front_L/R). Sheet-left is +X. Sign posts are `_A`/`_B` (not a symmetric pair).
- **Mesh nodes (2 draws):** `CountryChurch_Paint`, `CountryChurch_ink`. Node contract: root `country-church`, paint mesh `CountryChurch_Paint`, ink mesh `CountryChurch_ink`; preserved source names `CountryChurch_<Part>` for all 64 parts. The game loads `models/country-church/country-church.glb` through `data/game/building_overrides.json` (no per-part node names read).

## Parts (painted mesh `CountryChurch_Paint`, one atlas `mat_country-church`, 1024 px; hull rule in Ink)
### CountryChurch_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| `Roof_L` | extrude | 5.600 × 5.410 × 17.000 | -2.800, 8.045, 0.500 | #8C9396 | 132 | hull |
| `Roof_R` | extrude | 5.600 × 5.410 × 17.000 | 2.800, 8.045, 0.500 | #8C9396 | 132 | hull |
| `Ridge_Cap` | prism | 0.340 × 0.140 × 17.000 | 0.000, 10.820, 0.500 | #8C9396 | 72 | hull |
| `Gable_F` | extrude | 10.000 × 4.870 × 0.300 | 0.000, 8.035, -7.350 | #E4DAC3 | 8 | hull |
| `Gable_B` | extrude | 10.000 × 4.870 × 0.300 | 0.000, 8.035, 8.350 | #E4DAC3 | 8 | hull |
| `Eave_Fascia_L` | prism | 0.160 × 0.240 × 17.000 | -5.600, 5.500, 0.500 | #D6CBAF | 72 | hull |
| `Eave_Fascia_R` | prism | 0.160 × 0.240 × 17.000 | 5.600, 5.500, 0.500 | #D6CBAF | 72 | hull |
| `Gable_Trim_FL` | extrude | 5.700 × 5.480 × 0.200 | -2.850, 8.110, -8.040 | #D6CBAF | 68 | hull |
| `Gable_Trim_FR` | extrude | 5.700 × 5.480 × 0.200 | 2.850, 8.110, -8.040 | #D6CBAF | 68 | hull |
| `Gable_Trim_BL` | extrude | 5.700 × 5.480 × 0.200 | -2.850, 8.110, 9.040 | #D6CBAF | 68 | hull |
| `Gable_Trim_BR` | extrude | 5.700 × 5.480 × 0.200 | 2.850, 8.110, 9.040 | #D6CBAF | 68 | hull |
| `Steeple_Base` | prism | 1.900 × 1.700 × 1.900 | 0.000, 10.150, -5.800 | #E4DAC3 | 72 | hull |
| `Steeple_Belfry` | prism | 1.600 × 1.950 × 1.600 | 0.000, 11.975, -5.800 | #E4DAC3 | 40 | hull |
| `Steeple_Skirt` | prism | 2.150 × 0.220 × 2.150 | 0.000, 13.060, -5.800 | #D6CBAF | 12 | hull |
| `Steeple_Spire` | prism | 1.280 × 3.490 × 1.280 | 0.000, 14.915, -5.800 | #8C9396 | 32 | hull |
| `Steeple_Cross_V` | prism | 0.120 × 0.600 × 0.120 | 0.000, 16.960, -5.800 | #8A8D89 | 12 | hull |
| `Steeple_Cross_H` | prism | 0.500 × 0.120 × 0.120 | 0.000, 17.050, -5.800 | #8A8D89 | 12 | hull |
| `Gable_Louver_F` | prism | 0.620 × 0.750 × 0.140 | 0.000, 9.250, -7.570 | #D6CBAF | 12 | hull |
| `Step_Landing` | prism | 3.000 × 0.450 × 0.700 | 0.000, 0.225, -7.850 | #CFC7B8 | 56 | hull |
| `Step_Upper` | prism | 3.000 × 0.300 × 0.550 | 0.000, 0.150, -8.475 | #CFC7B8 | 40 | hull |
| `Step_Lower` | prism | 3.000 × 0.150 × 0.550 | 0.000, 0.075, -9.025 | #CFC7B8 | 40 | hull |
| `Door_Threshold` | prism | 2.400 × 0.100 × 0.400 | 0.000, 0.500, -7.620 | #CFC7B8 | 12 | hull |
| `Door_Leaf_R` | prism | 0.980 × 2.400 × 0.140 | 0.490, 1.650, -7.570 | #7C97A8 | 72 | hull |
| `Door_Leaf_L` | prism | 0.980 × 2.400 × 0.140 | -0.490, 1.650, -7.570 | #7C97A8 | 72 | hull |
| `Door_Surround_L` | prism | 0.220 × 2.550 × 0.200 | -1.110, 1.725, -7.580 | #D6CBAF | 40 | hull |
| `Door_Surround_R` | prism | 0.220 × 2.550 × 0.200 | 1.110, 1.725, -7.580 | #D6CBAF | 40 | hull |
| `Door_Surround_Head` | prism | 2.440 × 0.250 × 0.240 | 0.000, 3.125, -7.590 | #D6CBAF | 24 | hull |
| `Window_Front_L` | extrude | 1.100 × 2.900 × 0.150 | -3.200, 3.000, -7.565 | #5E7A82 | 46 | hull |
| `Sill_Window_Front_L` | prism | 1.360 × 0.140 × 0.220 | -3.200, 1.480, -7.580 | #CFC7B8 | 12 | hull |
| `Window_Front_R` | extrude | 1.100 × 2.900 × 0.150 | 3.200, 3.000, -7.565 | #5E7A82 | 46 | hull |
| `Sill_Window_Front_R` | prism | 1.360 × 0.140 × 0.220 | 3.200, 1.480, -7.580 | #CFC7B8 | 12 | hull |
| `Window_PosX_1` | extrude | 0.280 × 2.900 × 1.100 | 5.000, 3.000, -5.000 | #5E7A82 | 46 | hull |
| `Sill_Window_PosX_1` | prism | 0.220 × 0.140 × 1.360 | 5.080, 1.480, -5.000 | #CFC7B8 | 12 | hull |
| `Window_PosX_2` | extrude | 0.280 × 2.900 × 1.100 | 5.000, 3.000, -1.200 | #5E7A82 | 46 | hull |
| `Sill_Window_PosX_2` | prism | 0.220 × 0.140 × 1.360 | 5.080, 1.480, -1.200 | #CFC7B8 | 12 | hull |
| `Window_PosX_3` | extrude | 0.280 × 2.900 × 1.100 | 5.000, 3.000, 2.600 | #5E7A82 | 46 | hull |
| `Sill_Window_PosX_3` | prism | 0.220 × 0.140 × 1.360 | 5.080, 1.480, 2.600 | #CFC7B8 | 12 | hull |
| `Window_PosX_4` | extrude | 0.280 × 2.900 × 1.100 | 5.000, 3.000, 6.400 | #5E7A82 | 46 | hull |
| `Sill_Window_PosX_4` | prism | 0.220 × 0.140 × 1.360 | 5.080, 1.480, 6.400 | #CFC7B8 | 12 | hull |
| `Window_NegX_1` | extrude | 0.280 × 2.900 × 1.100 | -5.000, 3.000, -4.000 | #5E7A82 | 46 | hull |
| `Sill_Window_NegX_1` | prism | 0.220 × 0.140 × 1.360 | -5.080, 1.480, -4.000 | #CFC7B8 | 12 | hull |
| `Window_NegX_2` | extrude | 0.280 × 2.900 × 1.100 | -5.000, 3.000, 0.500 | #5E7A82 | 46 | hull |
| `Sill_Window_NegX_2` | prism | 0.220 × 0.140 × 1.360 | -5.080, 1.480, 0.500 | #CFC7B8 | 12 | hull |
| `Window_NegX_3` | extrude | 0.280 × 2.900 × 1.100 | -5.000, 3.000, 5.000 | #5E7A82 | 46 | hull |
| `Sill_Window_NegX_3` | prism | 0.220 × 0.140 × 1.360 | -5.080, 1.480, 5.000 | #CFC7B8 | 12 | hull |
| `Window_Rear_1` | extrude | 1.100 × 2.900 × 0.150 | -2.400, 3.000, 8.565 | #5E7A82 | 46 | hull |
| `Sill_Window_Rear_1` | prism | 1.360 × 0.140 × 0.220 | -2.400, 1.480, 8.580 | #CFC7B8 | 12 | hull |
| `Window_Rear_2` | extrude | 1.100 × 2.900 × 0.150 | 1.000, 3.000, 8.565 | #5E7A82 | 46 | hull |
| `Sill_Window_Rear_2` | prism | 1.360 × 0.140 × 0.220 | 1.000, 1.480, 8.580 | #CFC7B8 | 12 | hull |
| `Wall_Front` | prism | 10.000 × 5.600 × 0.300 | 0.000, 2.800, -7.350 | #E4DAC3 | 456 | hull |
| `Wall_Back` | prism | 10.000 × 5.600 × 0.300 | 0.000, 2.800, 8.350 | #E4DAC3 | 456 | hull |
| `Wall_L` | prism | 0.300 × 5.600 × 15.400 | -4.850, 2.800, 0.500 | #E4DAC3 | 456 | hull |
| `Wall_R` | prism | 0.300 × 5.600 × 15.400 | 4.850, 2.800, 0.500 | #E4DAC3 | 456 | hull |
| `Foundation_F` | prism | 10.280 × 0.550 × 0.280 | 0.000, 0.275, -7.500 | #CFC7B8 | 56 | hull |
| `Foundation_B` | prism | 10.280 × 0.550 × 0.280 | 0.000, 0.275, 8.500 | #CFC7B8 | 56 | hull |
| `Foundation_L` | prism | 0.280 × 0.550 × 16.000 | -5.000, 0.275, 0.500 | #CFC7B8 | 56 | hull |
| `Foundation_R` | prism | 0.280 × 0.550 × 16.000 | 5.000, 0.275, 0.500 | #CFC7B8 | 56 | hull |
| `Sign_Post_A` | prism | 0.140 × 1.950 × 0.140 | -4.250, 0.975, -9.030 | #A47E58 | 40 | hull |
| `Sign_Post_B` | prism | 0.140 × 1.950 × 0.140 | -5.750, 0.975, -9.030 | #A47E58 | 40 | hull |
| `Sign_Board` | prism | 1.900 × 1.150 × 0.120 | -5.000, 1.420, -8.960 | #A47E58 | 20 | hull |
| `Sign_Roof_F` | extrude | 2.400 × 0.380 × 1.440 | -5.000, 2.110, -9.780 | #8C9396 | 20 | hull |
| `Sign_Roof_B` | extrude | 2.400 × 0.380 × 1.620 | -5.000, 2.110, -8.250 | #8C9396 | 20 | hull |
| `Kudzu_Front` | prism | 2.600 × 3.200 × 2.800 | 6.200, 1.600, -6.900 | #7E8E64 | 192 | hull |
| `Kudzu_Rear` | prism | 2.600 × 3.000 × 2.300 | -6.200, 1.500, 9.350 | #7E8E64 | 192 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `CountryChurch_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m). Ink growth cap 0.045 m (measured 0.0450, 647 clamped, 83 grounded, 2390 inner faces dropped), ink top clamped at 17.290 m.
- **Hull manifest:** 64 hull, 0 detail parts (64 rows). Hull: Roof_L, Roof_R, Ridge_Cap, Gable_F, Gable_B, Eave_Fascia_L, Eave_Fascia_R, Gable_Trim_FL, Gable_Trim_FR, Gable_Trim_BL, Gable_Trim_BR, Steeple_Base, Steeple_Belfry, Steeple_Skirt, Steeple_Spire, Steeple_Cross_V, Steeple_Cross_H, Gable_Louver_F, Step_Landing, Step_Upper, Step_Lower, Door_Threshold, Door_Leaf_R, Door_Leaf_L, Door_Surround_L, Door_Surround_R, Door_Surround_Head, Window_Front_L, Sill_Window_Front_L, Window_Front_R, Sill_Window_Front_R, Window_PosX_1, Sill_Window_PosX_1, Window_PosX_2, Sill_Window_PosX_2, Window_PosX_3, Sill_Window_PosX_3, Window_PosX_4, Sill_Window_PosX_4, Window_NegX_1, Sill_Window_NegX_1, Window_NegX_2, Sill_Window_NegX_2, Window_NegX_3, Sill_Window_NegX_3, Window_Rear_1, Sill_Window_Rear_1, Window_Rear_2, Sill_Window_Rear_2, Wall_Front, Wall_Back, Wall_L, Wall_R, Foundation_F, Foundation_B, Foundation_L, Foundation_R, Sign_Post_A, Sign_Post_B, Sign_Board, Sign_Roof_F, Sign_Roof_B, Kudzu_Front, Kudzu_Rear. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m; thinnest parts are the cross bars 0.12 m, notice roof 0.12 m, door/window/trim boards 0.12-0.14 m, sign posts 0.14 m, sills 0.22 m, roof slabs 0.26 m, steps 0.15-0.45 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps, d = dot(face normal, normalize(0.4, 0.5, 0.75)): white clapboard and white trim parts (styles clapboard, gable, belfry, trim, smalllouver: Wall_Front/Back/L/R, Gable_F/B, Steeple_Base, Steeple_Belfry, Steeple_Skirt, Eave_Fascia_L/R, Gable_Trim_*, Door_Surround_*, Sill_*, Gable_Louver_F) use neutral grey steps light (1.00, 1.00, 1.00) / mid (0.80, 0.80, 0.78) / dark (0.62, 0.64, 0.66) so all four sides read the same warm white clapboard (no brown hue shift); the remaining parts use the warm steps light (1.00, 1.00, 1.00) / mid (0.80, 0.75, 0.68) / dark (0.56, 0.46, 0.38).
- Painted material `mat_country-church`: one 1024 px sRGB hand-painted atlas `models/country-church/country-church-paint.png` (25831 B, sha256 `16c4299c5526ef6c927901f3357f36185cfa616c6bace98bd3786bcf5fbee56b`, PIL L min 50 / max 200 / mean 104.46), 64 tiles sized to the main face aspect (one per part; roof slopes 320 × 144, walls 232 × 128 / 280 × 106, gables 232 × 114, belfry 60 × 74, spire 40 × 110, windows 40 × 104, door leaves 50 × 122, notice board 110 × 66, kudzu 128 × 128 px); every face is mapped with one uniform texel scale in u and v over its projection side (measured on the layout: UV anisotropy median 1.020, min 1.000, max 1.505, max on faces ≥ 0.5 m² 1.396); every tile is built from 3 flat value steps plus clean ordered parallel hatch on the dark step only, with flat accent colours for functional details (stained glass panes, brass handles, blank notice sheet); no dots, leaf blobs, scratches or streaks; palette from the master sheet; no lettering anywhere; roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas gate: PIL L min ≥ 44 (measured 50), atlas mean 104.46 (hard 95-115), all 64 tiles ≥ 3 colours; roof tiles all min ≥ 60 (measured min 69; hatch ink (88,72,58)): Roof_L/R 117.3, Steeple_Spire 121.1, Sign_Roof_F/B 117.7, Ridge_Cap 117.0, main roof area-weighted mean 117.3 (G9 mean ≥ 95), darkest tile mean 105, brightest tile mean 153. GLB 707600 B = 691.0 KB, sha256 `8c6ec4eabbcd648da8ccf0de256345da5d684b27edce35d6e108ad0ac38f90c8`.

## Collision and use

- Collision box: x -7.50..7.50, y 0.00..17.26, z -10.50..10.50 m — matches Bounds and part-table AABB.
- Game collision: existing override footprint [15, 22], clear [66, 70], pad 1.0, collide true, yOffset 0.26; mesh stays inside the placement footprint and does not move from its placed spot. `data/game/building_overrides.json` and the placement data were not edited; no props, trees or buildings were moved or cleared.
- Player use: Rogersville country church landmark (white clapboard steeple church); the steeple, pointed-arch windows, blue-grey double door, 3-riser stair and notice board are the visible front; body is solid.

## Sheet traps

- No text on any surface; notice board paper sheet is blank; doors and walls are blank.
- Master sheet is the left variant only; red-brick and flat-roof variants are NOT built. Interior sheet used only for the stained-glass pattern and boarded-window look seen from outside; no full interior, pews, altar, vestry or floor plan is built.
- Window count: front 2 (plain), +X sheet side 4 (Window_PosX_1 front-most BOARDED with 5 planks; PosX_2/3/4 stained glass), -X side 3 (old-model openings kept because the sheet is silent), rear 2 (Window_Rear_1 BOARDED with 3 diagonal planks, Rear_2 stained glass) = 11 windows, 2 boarded.
- Steeple sits on the ridge near the front gable at z -5.8; belfry 1.95 m, octagonal spire 1.28 m base × 3.49 m tall (0.80 × belfry width, 1.79 × belfry height), cross top 17.26 m; one pointed-arch louver per belfry face (painted on the belfry tile).
- Roof is grey-blue standing-seam metal at the sheet pitch 0.92 (ridge 10.75): roof tiles stay in #5C6160..#A0A39E, hatch ink (88,72,58) L ≥ 60, darkest roof min 69, main roof mean 117.3.
- Notice board stands at the -X end of the front wall (x -5.00, board x -5.95..-4.05, roof x -6.20..-3.80, posts x -4.25 / -5.75, z -9.03); its roof right edge -3.80 stays 0.05 m clear of the nearest window (Window_Front_L x -3.75..-2.65), so no window is behind it. Its roof back slope meets the front wall face at z -7.44 (0.06 m embedded) so it is part of the connected body (audit R04); its roof front eave reaches z -10.50 and sets the front bound. Kudzu masses sit on the +X front corner and -X rear corner and touch the walls; they set bounds x ±7.50 and back z +10.50.
- Every part passes the AABB hidden-part rule of `tools/check_model_spec.py`, the convex-solid hidden test of `precheck_layout.py` and the connected-body rule of `audit_live.py`.

## Old node name mapping (G14)

Old model `models/country-church/country-church.glb` (pre-rebuild, 28 `CountryChurch_*` nodes plus root; old bounds 15 × 22 × 12 m). Every old node maps to the new node that carries its role.

| Old node | New node / mesh | Note |
|---|---|---|
| `CountryChurch_Base_Piers` | `CountryChurch_Foundation_F / Foundation_B / Foundation_L / Foundation_R` | cinder-block piers replaced by 4 proud stone plinth strips 0.55 m high |
| `CountryChurch_Nave_Body` | `CountryChurch_Wall_Front / Wall_Back / Wall_L / Wall_R + Gable_F / Gable_B` | white clapboard walls 5.60 m to eave, gable triangles to 10.47 m (sheet pitch 0.92) |
| `CountryChurch_Roof` | `CountryChurch_Roof_L / Roof_R + Ridge_Cap + Eave_Fascia_L/R + Gable_Trim_FL/FR/BL/BR` | grey standing-seam metal gable roof, ridge 10.75, eaves 5.60 (sheet gable rise / wall = 0.92) |
| `CountryChurch_Steeple_Base` | `CountryChurch_Steeple_Base` | 1.90 x 1.70 x 1.90 white clapboard base on the ridge at z -5.8, y 9.30-11.00 |
| `CountryChurch_Steeple_Belfry` | `CountryChurch_Steeple_Belfry + Steeple_Skirt` | 1.60 x 1.95 x 1.60 belfry (sheet 34 px = 1.94 m) with pointed-arch louver per face + 2.15 flared skirt y 12.95-13.17 |
| `CountryChurch_Steeple_Spire` | `CountryChurch_Steeple_Spire` | sheet-ratio octagonal tapered grey metal spire, base 1.28 (0.80 x belfry width), 3.49 tall (1.79 x belfry), y 13.17-16.66 |
| `CountryChurch_Steeple_Cross` | `CountryChurch_Steeple_Cross_V + Steeple_Cross_H` | cross finial, top 17.26 m (steeple 6.51 m above ridge; sheet 113 px = 6.46 m) |
| `CountryChurch_Steps_Lower` | `CountryChurch_Step_Lower` | stone lower step 3.0 w, top 0.15, z -9.30..-8.75 |
| `CountryChurch_Steps_Upper` | `CountryChurch_Step_Upper` | stone upper step 3.0 w, top 0.30, z -8.75..-8.20 |
| `CountryChurch_Steps_Landing` | `CountryChurch_Step_Landing` | stone landing 3.0 w, top 0.45, z -8.20..-7.50 |
| `CountryChurch_Door_Leaf_L` | `CountryChurch_Door_Leaf_L + Door_Surround_L` | blue-grey leaf 0.98 x 2.40 m, 2x3 glazed panes, white pilaster |
| `CountryChurch_Door_Leaf_R` | `CountryChurch_Door_Leaf_R + Door_Surround_R + Door_Surround_Head` | blue-grey leaf, white pilaster and head trim |
| `CountryChurch_Door_Threshold` | `CountryChurch_Door_Threshold` | stone threshold 2.40 x 0.10 x 0.40, top 0.55 |
| `CountryChurch_Window_Front_L` | `CountryChurch_Window_Front_L + Sill_Window_Front_L` | pointed-arch stained-glass window + proud white sill |
| `CountryChurch_Window_Front_R` | `CountryChurch_Window_Front_R + Sill_Window_Front_R` | pointed-arch stained-glass window + proud white sill |
| `CountryChurch_Window_NegX_1` | `CountryChurch_Window_NegX_1 + Sill_Window_NegX_1` | pointed-arch stained glass on the -X wall (z -4.0) |
| `CountryChurch_Window_NegX_2` | `CountryChurch_Window_NegX_2 + Sill_Window_NegX_2` | pointed-arch stained glass on the -X wall (z 0.5) |
| `CountryChurch_Window_NegX_3` | `CountryChurch_Window_NegX_3 + Sill_Window_NegX_3` | pointed-arch stained glass on the -X wall (z 5.0) |
| `CountryChurch_Window_PosX_1` | `CountryChurch_Window_PosX_1 + Sill_Window_PosX_1` | pointed-arch window on the +X sheet side, z -5.0, BOARDED (front-most) |
| `CountryChurch_Window_PosX_2` | `CountryChurch_Window_PosX_2 + Sill_Window_PosX_2` | pointed-arch stained glass on the +X sheet side, z -1.2 (was boarded in old model; sheet shows plain) |
| `CountryChurch_Window_PosX_3` | `CountryChurch_Window_PosX_3 + Sill_Window_PosX_3` | pointed-arch stained glass on the +X sheet side, z 2.6 |
| `CountryChurch_Window_PosX_4` | `CountryChurch_Window_PosX_4 + Sill_Window_PosX_4` | NEW fourth pointed-arch window on the +X sheet side, z 6.4 (sheet 3/4 view shows 4) |
| `CountryChurch_Window_Rear_1` | `CountryChurch_Window_Rear_1 + Sill_Window_Rear_1` | pointed-arch window at x -2.40, BOARDED (3 diagonal planks) |
| `CountryChurch_Window_Rear_2` | `CountryChurch_Window_Rear_2 + Sill_Window_Rear_2` | pointed-arch stained glass at x 1.00 |
| `CountryChurch_Sign_Board` | `CountryChurch_Sign_Board + Sign_Roof_F + Sign_Roof_B` | roofed notice board 1.90 x 1.15 with one blank sheet + grey metal gable roof, x -6.20..-3.80, front wall face z -7.44 (roof back), roof front eave z -10.50; clear of every window |
| `CountryChurch_Sign_Post_L` | `CountryChurch_Sign_Post_A` | post renamed _A (asymmetric pair, R01) at x -4.25, z -9.03 (at the -X end of the front wall) |
| `CountryChurch_Sign_Post_R` | `CountryChurch_Sign_Post_B` | post renamed _B at x -5.75, z -9.03 |
| `CountryChurch_Kudzu_Front` | `CountryChurch_Kudzu_Front` | octagonal kudzu mass at the +X front corner, 2.60 x 3.20 x 2.80 |
| `CountryChurch_Kudzu_Rear` | `CountryChurch_Kudzu_Rear` | octagonal kudzu mass at the -X rear corner, 2.60 x 3.00 x 2.30 |

## Done when

- [ ] Bounds: x -7.50..7.50, y 0.00..17.26, z -10.50..10.50 m
- [ ] Collision box matches Bounds: x -7.50..7.50, y 0.00..17.26, z -10.50..10.50 m
- [ ] Budget: paint tris 4566 / cap 6000; ink tris 4566; total 9132 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 64 hull, 0 detail parts (64 rows)

(Paint tris 4566 is inside the 2-band 3,000-5,500 range; GLB 707600 B = 691.0 KB, measured by `precheck_layout.py`.)

## Region order (roof → doors → walls → ground)

1. Roof first (stage 1): Roof_L/R grey standing-seam slopes at the sheet pitch 0.92 (17.0 m long, 0.26 m thick, ridge 10.75 at x 0, eaves 5.60 at x ±5.6, z -8..9), Ridge_Cap, white clapboard gables Gable_F/B (base 5.60, apex 10.47), Eave_Fascia_L/R, raking bargeboards Gable_Trim_FL/FR/BL/BR, steeple Steeple_Base 1.90 × 1.70 × 1.90 at z -5.8 (y 9.30-11.00), Steeple_Belfry 1.60 × 1.95 × 1.60 (pointed-arch louver per face, y 11.00-12.95), Steeple_Skirt 2.15 × 0.22 × 2.15 (y 12.95-13.17), Steeple_Spire 1.28 base × 3.49 tall octagonal (y 13.17-16.66), Steeple_Cross_V/H to 17.26, Gable_Louver_F at (0, 9.25) — 18 parts, 960 tris. Checked against sheet 3/4 top, front elevation and steeple detail.
2. Doors, windows, stair next (stage 2): Step_Landing (top 0.45, z -8.20..-7.50), Step_Upper (top 0.30, z -8.75..-8.20), Step_Lower (top 0.15, z -9.30..-8.75), 3.0 m wide; Door_Threshold; blue-grey Door_Leaf_L/R 0.98 × 2.40 m at y 0.45-2.85 (2×3 glazed panes, lower wood panel, brass handles); white Door_Surround_L/R/Head; 11 pointed-arch windows Window_Front_L/R, Window_PosX_1..4 (PosX_1 boarded), Window_NegX_1..3, Window_Rear_1 (boarded), Window_Rear_2 with 11 white sills Sill_Window_* — 31 parts, 1034 tris. Checked against sheet front elevation, 3/4 top and detail strip.
3. Walls (stage 3): Wall_Front / Wall_Back 10.0 × 5.60 × 0.30 m with 28 clapboard laps, Wall_L / Wall_R 15.40 m deep × 5.60 × 0.30 m (x ±4.7..±5.0, z -7.2..8.2) — 4 parts, 1824 tris. Checked against sheet 3/4 top and front elevation.
4. Ground last (stage 4): stone plinth strips Foundation_F/B/L/R 0.55 m high 0.14 m proud, notice board Sign_Post_A/B 0.14 × 1.95 m at x -4.25 / -5.75, Sign_Board 1.90 × 1.15 m with one blank sheet at x -5.00 (clear of every window), grey metal Sign_Roof_F/B (back slope meets the front wall at z -7.44), kudzu masses Kudzu_Front (2.60 × 3.20 × 2.80) and Kudzu_Rear (2.60 × 3.00 × 2.30) — 11 parts, 748 tris. Checked against sheet 3/4 top and detail strip.

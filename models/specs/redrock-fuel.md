# redrock-fuel

- **Ref:** Drive master sheet `roger-fuel-station-redrock-ref-sheet.webp` (id `1EwgqRch0mRpKuC1lzgG75i2TrfsGqJsJ`, 1408 × 1760, 808,128 B, md5 `f0324e0a5c2ed9bc1f787a5e31a18426`, sha256 `6f27ba15fac47400b9d2f031c289068ccbd51ac197cc85db1229dad12c6ed0c4`) in Drive Refs folder `1pbUri2_u2Q5wxWEZjxGklvCPQb1ky965`. One master sheet; the other two sheets in the folder are prop sheets, not built here. **Id:** `redrock-fuel` (placement row unchanged: anchor (2476.8, -2668.4), yaw 258.4, footprint [24, 16], clear [43, 24], pad 1.0, `collide: true`, `yOffset: -0.03` in `data/game/building_overrides.json`). **File:** `models/redrock-fuel/redrock-fuel.glb`.
- **One line:** Redrock fuel station rebuilt to the closed ledger RF-01..RF-45 (owner rulings Q1-Q16, 20 Dec 2026): 24.0 × 16.0 m concrete apron (top +0.064 m, see Sheet traps), flat standing-seam grey canopy 18.0 × 9.0 m top 5.20 m with 0.40 m red/cream fascia (y 4.80-5.20), 4 soffit LED trim fixtures at (±4.5, z -6.2/-2.2), brown mountain crest 2.60 × 0.60 m y 5.20-5.80, 2 square columns 0.35 m at x ±5.2, z -7.10 on 0.55 × 0.55 × 0.30 plinths; cream clapboard store 12.0 × 6.70 m (back wall recessed to z 7.70) with 0.80 m red brick wainscot on all four sides and a mono-pitch standing-seam store roof, front eave 3.10 m (z 1.0) rising to high edge 4.60 m at the back wall z 7.70; brick-red entry step 1.60 × 0.60 × 0.15 m (x -0.80..+0.80, z +0.40..+1.00, top 0.15) under a glazed double door (2 leaves 0.90 × 2.20 m, x ±0.45, y 0.15-2.35, mid-rail 0.95, two 0.30 m pull handles, head top 2.60); 2 front display windows 1.90 × 1.80 m (sill 0.80, head 2.60, centres x ±2.9, proud 0.08); 1 east window 2.20 × 1.70 m (sill 0.90, centre z 3.20); 2 west small high windows 0.70 × 0.80 m (sill 1.90, centres z 2.8/5.8); 1 back window 1.20 × 1.60 m (sill 1.90, head 3.50, centre x +3.2); 3 black gooseneck lanterns (front x +5.2 and -1.6, y 2.77; back x +4.2, y 3.36); back gutter 12.0 m + 2 downspouts dia 0.09 m at x ±5.85; 2 pump islands 1.00 × 2.40 × 0.15 m at x ±7.0, z -4.2 with 2 pumps 0.60 × 1.40 × 1.40 m (base 0.15, top 1.55) each with 2 black hoses + nozzles; 4 safety-yellow bollards dia 0.15 × 0.90 m at x ±7.0, z -5.3/-3.1; pylon 1.80 × 7.80 m at x +10.84, z -6.60 (brand 2.60 y 5.20-7.80, price 2.00 y 3.20-5.20, OPEN 1.15 y 2.05-3.20, pole 0.16 m y 0-7.70, base plate 0.45 × 0.45 × 0.07); no dumpster, no fence, no interior geometry. Lettering and emblems are left to the owner paint lane; this lane paints no text.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 24.0 × 16.0 × 7.8 m
- **Bounds (x, y, z):** x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m
- **Collision box:** x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m

## Reference sheet (read view by view)

Built from the closed ledger `docs/audits/redrock-fuel-ledger.md` (RF-01..RF-45, owner rulings Q1-Q16, 20 Dec 2026) and the audit `docs/audits/redrock-fuel-audit.md` Section 7 (M01-M27). Model coordinates: +X = sheet-left = west, east = -X, front = -Z; ground y 0.

| Ledger | Feature | As-built |
|---|---|---|
| RF-01/45 | Apron | 24.00 × 16.00 m, x -12..+12, z -8..+8, y 0..+0.064 (ISSUES: apron top +0.064, thickness 0.064 m; minimum hull thickness is 2×0.030+0.004 = 0.064 m) |
| RF-02 | Bounds / origin | W 24.00 × D 16.00 × H 7.80, origin (0, 0), min y 0.000 |
| RF-03/04/06 | Canopy | roof deck 17.80 × 8.80 inside 18.00 × 9.00 × 0.40 fascia frame (y 4.80-5.20), soffit 17.80 × 8.80 y 4.72-4.80, top 5.20 |
| RF-05 | Roof crest | mountain emblem 2.60 × 0.60 × 0.30, centre x 0, y 5.20-5.80, z -7.90..-7.60 |
| RF-07 | Soffit LEDs | 4 trim fixtures dia 0.30 × 0.08 at (±4.5, z -6.2/-2.2), y 4.64-4.72, unlit |
| RF-08/09 | Columns + plinths | 2 columns 0.35 × 4.50 × 0.35 at x ±5.2, z -7.10, y 0.30-4.80; 2 plinths 0.55 × 0.30 × 0.55 on ground |
| RF-10/11 | Store body + shed roof | body x -6..+6, z +1.00..+7.70 (6.70 deep, -4.3 % vs 7.0), y 0..4.47; roof 12.50 × 1.67 × 6.95 (z 0.75..7.70), eave 3.10 at z 1.0, high edge 4.60 at z 7.70 (flush with back wall), rise 1.50 |
| RF-12/13 | Storefront + double door | storefront x -3.85..+3.85 (7.70 m), head 2.60, flush (proud 0.00); 2 leaves 0.90 × 2.20 at x ±0.45 y 0.15-2.35, mid-rails 0.95, 2 handles 0.30, door head 1.86 × 0.25 × 0.08 top 2.60 |
| RF-14 | Front display windows | 2 × 1.90 × 1.80 at x ±2.90, y 0.80-2.60, proud 0.08 |
| RF-16 | Entry step | 1.60 × 0.60 × 0.15, x -0.80..+0.80, z +0.40..+1.00, top 0.15, on ground |
| RF-17/18 | Wainscot + clapboard | red brick wainscot 0.80 m high, proud 0.08, 5 runs (front stops at door x ±0.90); cream clapboard on all 4 sides |
| RF-19 | East window | 1 × 2.20 × 1.70 on x -6.00 plane, sill 0.90, head 2.60, centre z 3.20 |
| RF-20 | West windows | 2 × 0.70 × 0.80 on x +6.00 plane, sill 1.90, centres z 2.80/5.80 |
| RF-21 | Back window | 1 × 1.20 × 1.60 at x +3.20, sill 1.90, head 3.50, casing sill strip 1.36 wide |
| RF-22 | Lanterns | 3: F1 x +5.20 y 2.77, F2 x -1.60 y 2.77 (front z 0.70); B x +4.20 y 3.36 (back z 7.84); shades dia 0.30 |
| RF-23 | Gutter + downspouts | gutter 12.00 × 0.14 × 0.20 at y 4.38-4.52, z 7.70-7.90; 2 downspouts dia 0.09 at x ±5.85, z 7.90, y 0-4.44, with shoes |
| RF-25/26/27 | Islands, pumps, hoses | 2 islands 1.00 × 0.15 × 2.40 at (±7.0, z -4.2); 2 pumps 0.60 × 1.40 × 1.40 (y 0.15-1.55) at (±7.0, z -4.2); 2 hoses + 2 nozzles per pump |
| RF-28 | Bollards | 4 yellow bollards dia 0.15 × 0.90 at (±7.0, z -5.3/-3.1), on ground |
| RF-29..33 | Pylon | x +10.84, z -6.60, base 0.45 × 0.07 × 0.45; pole 0.16 × 7.70 × 0.16; brand 1.80 × 2.60 (y 5.20-7.80), price 1.80 × 2.00 (y 3.20-5.20), OPEN 1.80 × 1.15 (y 2.05-3.20); top 7.80 |
| RF-34/35/36/40/41 | Not built | no dumpster, fence, pickup, terrain/road/shoulder/trees, interior mesh, utility pole |
| RF-37..39 | Old model | all 28 old node names kept as empties (RedrockFuel_<Old>); no old geometry survives; old-only FillCaps/Sandbags dropped (Q11) |
| RF-24/42/43 | Art / G7 / G10 | clean 3-band paint, flat art with no hatch on glass tiles; lettering + emblems left to owner paint lane (Q9 allow-list); no text painted in this lane |
| RF-44 | Docs / manifest | models/manifest.json bytes 667352 = GLB bytes; README row `canopy 5.2, store front 3.1 / back 4.6, pylon 7.8`; GLB sha256 `a3a7c00d08a7e530bf8e420b1ca83ee0b487a57c92cbd0cc2b46614c109f5f71` |

## Old node name mapping (28 old names kept as empties)

All 28 old `RedrockFuel_<old>` names are present in the GLB as empty nodes (0 old mesh nodes); the 17 names whose parts were dropped or split sit at the mapped old part position, the other 11 point at the surviving part:

| Old node | Empty position (x, y, z) | Note |
|---|---|---|
| `RedrockFuel_Canopy_Cap` | 0.00, 5.16, -3.50 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Column_01` | -5.20, 2.55, -1.30 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Column_10` | 0.00, 2.55, -7.10 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Column_11` | 0.00, 2.55, -7.10 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Column_21` | 5.20, 2.55, -1.30 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_FillCaps` | 0.00, 0.29, 6.80 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Kiosk_Body` | 0.00, 1.80, 4.35 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Kiosk_DoorHead` | 0.00, 2.48, 0.96 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Kiosk_DoorLeaf` | 0.00, 1.25, 0.96 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Kiosk_DoorThreshold` | 0.00, 0.07, 0.70 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Kiosk_Roof` | 0.00, 3.80, 4.35 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Kiosk_SideWin` | -6.04, 1.75, 3.20 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Kiosk_WinGlass` | -2.90, 1.70, 0.96 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Pump_01` | -7.00, 0.85, -4.20 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Pump_11` | 7.00, 0.85, -4.20 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Sandbags_A` | -8.00, 0.47, -6.50 | mapped/dropped name kept as empty (Q11/Q16) |
| `RedrockFuel_Sandbags_B` | 2.00, 0.47, -7.40 | mapped/dropped name kept as empty (Q11/Q16) |

## Size, grid, origin

- W × D × H: 24.00 × 16.00 × 7.80 m (header = part-table bounds = collision box). Footprint 24 × 16 m equals the placement footprint [24, 16]; the 2 m highway shoulder on the sheet is not built (Q1).
- Bounds x -12.00..12.00 (apron), y 0.00..7.80 (Pylon_Sign top), z -8.00..8.00 (apron). Bbox centre (0, 3.90, 0); origin ground centre, tol 0.002 m.
- Height ruling (Q2, ledger RF-03/10/11/29): canopy top 5.20 (window 4.68-5.72); store front eave 3.10 at z 1.0 (window 2.79-3.41); store back high edge 4.60 at z 7.70 (window 4.14-5.06); pylon top 7.80 overall model top (window 7.02-8.58); fascia 0.40 and soffit 4.80 derived.
- Plan grid (+X = sheet-left = west, east = -X, front = -Z): canopy x ±9.0, z -8.0..+1.0; store x ±6.0, z +1.0..+7.70; columns x ±5.2, z -7.10; step x ±0.80, z +0.40..+1.00 (step plane z +0.40, Lp = -0.40); islands x ±7.0, z -5.40..-3.00; pumps x ±7.0, z -4.90..-3.50; bollards x ±7.0, z -5.3/-3.1; pylon x 9.94..11.74, z -6.71..-6.49.
- **Mesh nodes (2 draws):** `RedrockFuel_Paint`, `RedrockFuel_ink`. Root node `redrock-fuel`. Both mesh nodes 4282 tris; materials 2 (`mat_redrock-fuel`, `ink`); 1 atlas image 1024 px; specular factor 0.20 (KHR_materials_specular), roughness 0.95, metallic 0.

## Parts (painted mesh `RedrockFuel_Paint`, one atlas `mat_redrock-fuel`, 1024 px; hull rule in Ink)
### RedrockFuel_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| `Canopy_Roof` | prism | 17.800 × 0.080 × 8.800 | 0.000, 5.160, -3.500 | #5A5E5A | 164 | hull |
| `Canopy_Fascia` | prism | 18.000 × 0.400 × 0.100 | 0.000, 5.000, -7.950 | #E8DCC3 | 68 | hull |
| `Canopy_Fascia_Back` | prism | 18.000 × 0.400 × 0.100 | 0.000, 5.000, 0.950 | #E8DCC3 | 68 | hull |
| `Canopy_Fascia_Left` | prism | 0.100 × 0.400 × 8.800 | 8.950, 5.000, -3.500 | #E8DCC3 | 68 | hull |
| `Canopy_Fascia_Right` | prism | 0.100 × 0.400 × 8.800 | -8.950, 5.000, -3.500 | #E8DCC3 | 68 | hull |
| `Canopy` | prism | 17.800 × 0.080 × 8.800 | 0.000, 4.760, -3.500 | #8C9399 | 68 | hull |
| `Canopy_Light_0` | prism | 0.300 × 0.080 × 0.300 | -4.500, 4.680, -6.200 | #E8DCC3 | 32 | hull |
| `Canopy_Light_1` | prism | 0.300 × 0.080 × 0.300 | 4.500, 4.680, -6.200 | #E8DCC3 | 32 | hull |
| `Canopy_Light_2` | prism | 0.300 × 0.080 × 0.300 | -4.500, 4.680, -2.200 | #E8DCC3 | 32 | hull |
| `Canopy_Light_3` | prism | 0.300 × 0.080 × 0.300 | 4.500, 4.680, -2.200 | #E8DCC3 | 32 | hull |
| `Canopy_Emblem` | extrude | 2.600 × 0.600 × 0.300 | 0.000, 5.500, -7.750 | #B85C38 | 66 | hull |
| `Store_Roof` | extrude | 12.500 × 1.626 × 6.950 | 0.000, 3.787, 4.225 | #5A5E5A | 228 | hull |
| `Store_Gutter` | prism | 12.000 × 0.140 × 0.200 | 0.000, 4.450, 7.800 | #8C9399 | 68 | hull |
| `Store_Door_Threshold` | prism | 1.600 × 0.150 × 0.600 | 0.000, 0.075, 0.700 | #C9C2B4 | 36 | hull |
| `Store_Door_L` | prism | 0.900 × 2.200 × 0.080 | -0.450, 1.250, 0.960 | #3E4240 | 104 | hull |
| `Store_Door_R` | prism | 0.900 × 2.200 × 0.080 | 0.450, 1.250, 0.960 | #3E4240 | 104 | hull |
| `Store_Door_Head` | prism | 1.860 × 0.250 × 0.080 | 0.000, 2.475, 0.960 | #3E4240 | 36 | hull |
| `Store_Door_MidRail_L` | prism | 0.840 × 0.080 × 0.080 | -0.450, 0.950, 0.920 | #3E4240 | 20 | hull |
| `Store_Door_MidRail_R` | prism | 0.840 × 0.080 × 0.080 | 0.450, 0.950, 0.920 | #3E4240 | 20 | hull |
| `Store_Door_Handle_L` | prism | 0.070 × 0.300 × 0.100 | -0.120, 1.200, 0.890 | #8C9399 | 20 | hull |
| `Store_Door_Handle_R` | prism | 0.070 × 0.300 × 0.100 | 0.120, 1.200, 0.890 | #8C9399 | 20 | hull |
| `Store_Window_L` | prism | 1.900 × 1.800 × 0.080 | -2.900, 1.700, 0.960 | #3E4A50 | 88 | hull |
| `Store_Window_R` | prism | 1.900 × 1.800 × 0.080 | 2.900, 1.700, 0.960 | #3E4A50 | 88 | hull |
| `Store_Window_E` | prism | 0.080 × 1.700 × 2.200 | -6.040, 1.750, 3.200 | #3E4A50 | 72 | hull |
| `Store_Window_W1` | prism | 0.080 × 0.800 × 0.700 | 6.040, 2.300, 2.800 | #3E4A50 | 56 | hull |
| `Store_Window_W2` | prism | 0.080 × 0.800 × 0.700 | 6.040, 2.300, 5.800 | #3E4A50 | 56 | hull |
| `Store_Window_B` | prism | 1.200 × 1.600 × 0.080 | 3.200, 2.700, 7.740 | #3E4A50 | 72 | hull |
| `Store_Lamp_F1` | prism | 0.300 × 0.220 × 0.300 | 5.200, 2.770, 0.700 | #E8DCC3 | 80 | hull |
| `Store_Lamp_F1_Drop` | prism | 0.080 × 0.120 × 0.080 | 5.200, 2.940, 0.700 | #3E4240 | 12 | hull |
| `Store_Lamp_F1_Arm` | prism | 0.080 × 0.080 × 0.300 | 5.200, 3.020, 0.850 | #3E4240 | 12 | hull |
| `Store_Lamp_F2` | prism | 0.300 × 0.220 × 0.300 | -1.600, 2.770, 0.700 | #E8DCC3 | 80 | hull |
| `Store_Lamp_F2_Drop` | prism | 0.080 × 0.120 × 0.080 | -1.600, 2.940, 0.700 | #3E4240 | 12 | hull |
| `Store_Lamp_F2_Arm` | prism | 0.080 × 0.080 × 0.300 | -1.600, 3.020, 0.850 | #3E4240 | 12 | hull |
| `Store_Lamp_B` | prism | 0.300 × 0.220 × 0.300 | 4.200, 3.360, 7.840 | #E8DCC3 | 80 | hull |
| `Store_Lamp_B_Drop` | prism | 0.080 × 0.120 × 0.080 | 4.200, 3.540, 7.880 | #3E4240 | 12 | hull |
| `Store_Lamp_B_Arm` | prism | 0.080 × 0.080 × 0.300 | 4.200, 3.620, 7.850 | #3E4240 | 12 | hull |
| `Store_Window_B_Sill` | prism | 1.360 × 0.080 × 0.140 | 3.200, 1.860, 7.760 | #E8DCC3 | 36 | hull |
| `Store_Body` | extrude | 12.000 × 4.530 × 6.700 | 0.000, 2.265, 4.350 | #E8DCC3 | 228 | hull |
| `Wainscot_F_L` | prism | 5.100 × 0.800 × 0.080 | -3.450, 0.400, 0.960 | #B0603F | 68 | hull |
| `Wainscot_F_R` | prism | 5.100 × 0.800 × 0.080 | 3.450, 0.400, 0.960 | #B0603F | 68 | hull |
| `Wainscot_E` | prism | 0.080 × 0.800 × 6.700 | -6.040, 0.400, 4.350 | #B0603F | 36 | hull |
| `Wainscot_W` | prism | 0.080 × 0.800 × 6.700 | 6.040, 0.400, 4.350 | #B0603F | 36 | hull |
| `Wainscot_B` | prism | 12.160 × 0.800 × 0.080 | 0.000, 0.400, 7.740 | #B0603F | 100 | hull |
| `Column_00` | prism | 0.350 × 4.500 × 0.350 | -5.200, 2.550, -7.100 | #E8DCC3 | 104 | hull |
| `Column_20` | prism | 0.350 × 4.500 × 0.350 | 5.200, 2.550, -7.100 | #E8DCC3 | 104 | hull |
| `Column_Plinth_0` | prism | 0.550 × 0.300 × 0.550 | -5.200, 0.150, -7.100 | #B85C38 | 40 | hull |
| `Column_Plinth_1` | prism | 0.550 × 0.300 × 0.550 | 5.200, 0.150, -7.100 | #B85C38 | 40 | hull |
| `Island_0` | prism | 1.000 × 0.150 × 2.400 | -7.000, 0.075, -4.200 | #C9C2B4 | 68 | hull |
| `Island_1` | prism | 1.000 × 0.150 × 2.400 | 7.000, 0.075, -4.200 | #C9C2B4 | 68 | hull |
| `Pump_00` | prism | 0.600 × 1.400 × 1.400 | -7.000, 0.850, -4.200 | #E8DCC3 | 64 | hull |
| `Pump_10` | prism | 0.600 × 1.400 × 1.400 | 7.000, 0.850, -4.200 | #E8DCC3 | 64 | hull |
| `Pump_Hose_00_A` | prism | 0.070 × 0.440 × 0.070 | -7.335, 1.260, -4.450 | #3E4240 | 32 | hull |
| `Pump_Nozzle_00_A` | prism | 0.100 × 0.200 × 0.140 | -7.350, 0.960, -4.450 | #3E4240 | 12 | hull |
| `Pump_Hose_00_B` | prism | 0.070 × 0.440 × 0.070 | -6.665, 1.260, -4.450 | #3E4240 | 32 | hull |
| `Pump_Nozzle_00_B` | prism | 0.100 × 0.200 × 0.140 | -6.650, 0.960, -4.450 | #3E4240 | 12 | hull |
| `Pump_Hose_10_A` | prism | 0.070 × 0.440 × 0.070 | 6.665, 1.260, -4.450 | #3E4240 | 32 | hull |
| `Pump_Nozzle_10_A` | prism | 0.100 × 0.200 × 0.140 | 6.650, 0.960, -4.450 | #3E4240 | 12 | hull |
| `Pump_Hose_10_B` | prism | 0.070 × 0.440 × 0.070 | 7.335, 1.260, -4.450 | #3E4240 | 32 | hull |
| `Pump_Nozzle_10_B` | prism | 0.100 × 0.200 × 0.140 | 7.350, 0.960, -4.450 | #3E4240 | 12 | hull |
| `Bollard_0` | prism | 0.150 × 0.900 × 0.150 | -7.000, 0.450, -5.300 | #E2C050 | 48 | hull |
| `Bollard_1` | prism | 0.150 × 0.900 × 0.150 | -7.000, 0.450, -3.100 | #E2C050 | 48 | hull |
| `Bollard_2` | prism | 0.150 × 0.900 × 0.150 | 7.000, 0.450, -5.300 | #E2C050 | 48 | hull |
| `Bollard_3` | prism | 0.150 × 0.900 × 0.150 | 7.000, 0.450, -3.100 | #E2C050 | 48 | hull |
| `Pylon_Base` | prism | 0.450 × 0.070 × 0.450 | 10.840, 0.035, -6.600 | #8C9399 | 20 | hull |
| `Pylon_Pole` | prism | 0.160 × 7.700 × 0.160 | 10.840, 3.850, -6.600 | #8C9399 | 72 | hull |
| `Pylon_Sign` | prism | 1.800 × 2.600 × 0.220 | 10.840, 6.500, -6.600 | #E8DCC3 | 68 | hull |
| `Pylon_Sign_Mid` | prism | 1.800 × 2.000 × 0.180 | 10.840, 4.200, -6.600 | #3E4240 | 68 | hull |
| `Pylon_Sign_Low` | prism | 1.800 × 1.150 × 0.160 | 10.840, 2.625, -6.600 | #E8DCC3 | 68 | hull |
| `Downspout_0` | prism | 0.090 × 4.440 × 0.090 | -5.850, 2.220, 7.900 | #8C9399 | 144 | hull |
| `Downspout_1` | prism | 0.090 × 4.440 × 0.090 | 5.850, 2.220, 7.900 | #8C9399 | 144 | hull |
| `Downspout_Shoe_0` | prism | 0.160 × 0.160 × 0.160 | -5.850, 0.080, 7.900 | #8C9399 | 20 | hull |
| `Downspout_Shoe_1` | prism | 0.160 × 0.160 × 0.160 | 5.850, 0.080, 7.900 | #8C9399 | 20 | hull |
| `Apron` | prism | 24.000 × 0.064 × 16.000 | 0.000, 0.032, 0.000 | #C9C2B4 | 68 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `RedrockFuel_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness 0.030 m (building). Ink growth cap 0.0350 m: build log `INK src_verts=2287 src_tris=4282 -> verts=2287 tris=4282 maxdisp=0.0350 clamped=1992 grounded=253 dropped_inner=2336`.
- **Hull manifest:** 73 hull, 0 detail parts (73 rows). Hull: Canopy_Roof, Canopy_Fascia, Canopy_Fascia_Back, Canopy_Fascia_Left, Canopy_Fascia_Right, Canopy, Canopy_Light_0, Canopy_Light_1, Canopy_Light_2, Canopy_Light_3, Canopy_Emblem, Store_Roof, Store_Gutter, Store_Door_Threshold, Store_Door_L, Store_Door_R, Store_Door_Head, Store_Door_MidRail_L, Store_Door_MidRail_R, Store_Door_Handle_L, Store_Door_Handle_R, Store_Window_L, Store_Window_R, Store_Window_E, Store_Window_W1, Store_Window_W2, Store_Window_B, Store_Lamp_F1, Store_Lamp_F1_Drop, Store_Lamp_F1_Arm, Store_Lamp_F2, Store_Lamp_F2_Drop, Store_Lamp_F2_Arm, Store_Lamp_B, Store_Lamp_B_Drop, Store_Lamp_B_Arm, Store_Window_B_Sill, Store_Body, Wainscot_F_L, Wainscot_F_R, Wainscot_E, Wainscot_W, Wainscot_B, Column_00, Column_20, Column_Plinth_0, Column_Plinth_1, Island_0, Island_1, Pump_00, Pump_10, Pump_Hose_00_A, Pump_Nozzle_00_A, Pump_Hose_00_B, Pump_Nozzle_00_B, Pump_Hose_10_A, Pump_Nozzle_10_A, Pump_Hose_10_B, Pump_Nozzle_10_B, Bollard_0, Bollard_1, Bollard_2, Bollard_3, Pylon_Base, Pylon_Pole, Pylon_Sign, Pylon_Sign_Mid, Pylon_Sign_Low, Downspout_0, Downspout_1, Downspout_Shoe_0, Downspout_Shoe_1, Apron. Detail: none.
- Hull rule: every hull row has min dimension >= 0.064 m (2 × 0.030 + 0.004); thinnest parts are the apron 0.064 m, pylon base 0.07 m, window/door plates 0.08 m, fascia 0.10 m, canopy light trim 0.08 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON. Paint vertex colour `Col` is neutral white (1.0, 1.0, 1.0) on every face (P1-2: the old baked directional steps put the east/back faces on linear 0.27/0.18/0.12 and double-darkened the shaded east wall); the game sun/hemisphere lights shade the model and the 3 value bands live in the atlas tiles.
- Painted material `mat_redrock-fuel`: one 1024 px sRGB hand-painted atlas `models/redrock-fuel/redrock-fuel-paint.png` (16971 B, sha256 `f4ba3e59286d4e92409c752e8ef38170c0ec79a2836fb2558f7dc653327a3bbe`, PIL L min 59 / max 255 / mean 108.32, every tile >= 3 non-ink fill tones >= 8 L apart (ink excluded; tightened RF-18/RF-42, per-tile FILLTONES report in rf_ledger_check.log; Store_Body fill bands L 255/247/236), clean finish G7/Q13), 73 tiles sized to the main face aspect; UV anisotropy median 1.000, min 1.000, max 1.704, max on faces >= 0.5 m² 1.001 (precheck); roughness 0.95, metallic 0, specular 0.20, doubleSided true, atlas multiplied by neutral white paint `Col` (1.0, 1.0, 1.0), no other maps. Atlas gate: PIL L min >= 44 (measured 59), mean 95-115 (measured 108.32), roof tiles min >= 60 mean >= 95 (G9): Canopy_Roof min 105 mean 149.4 (111x55 px); Store_Roof min 105 mean 148.0 (112x64 px). Darkest tile mean 124.1 (`Pump_Hose_00_A`), brightest tile mean 247.2 (`Store_Body`). GLB embedded image bytes equal the committed PNG (precheck `GLB_IMAGE_EMBEDDED IDENTICAL=True`). GLB 667352 B (651.7 KB), sha256 `a3a7c00d08a7e530bf8e420b1ca83ee0b487a57c92cbd0cc2b46614c109f5f71`; blend 203457 B.
- Glass tiles (RF-15) are flat 3-tone interior art, no hatch: door leaves, 2 front windows, east window, 2 west windows, back window hold 5-9 L levels each, top-8 share >= 0.98.

## Collision and use

- Collision box: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m (one axis-aligned box; placement row `redrock-fuel` unchanged, `collide: true`, `yOffset: -0.03`).
- Use: roadside gas station landmark on the highway pad; canopy over the pump islands, store, pylon and bollards stand on the apron.
- Stage order (build): 1 roof 13 parts 994 tris; 2 doors/windows/lanterns 24 parts 1140 tris; 3 walls/store/columns/islands/pumps/bollards/pylon/gutter/downspouts 35 parts 2080 tris; 4 ground apron 1 part 68 tris. Paint 4282 tris; ink 4282 tris; total 8564.

## Sheet traps

- Root cause of the failed first build (PR #337 audit 2/10): the build followed the old 6-column / 4-pump / offset-store model and guessed heights (front 4.6 / back 3.1 reversed, 0.90 m plinth), not the ledger rows. This rebuild follows RF-01..RF-45 and is proved by `models/redrock-fuel/build/check_rf_ledger.py` (reads the GLB; strict rows: 39 PASS / 4 FAIL / 2 NOT-APPLICABLE-CHECKER; the 4 FAILs are owner-accepted P3 deviations RF-01, RF-10, RF-30, RF-45) and `precheck_layout.py`.
- Apron (owner ruling P3): RF-01 asks for a slab top at y 0 and RF-45 asks min y 0. A flat slab with top 0 and bottom 0 has no thickness and fails the 0.064 m hull minimum. The apron is built y 0..+0.064 (top +0.064); every grounded part starts at y 0 and no part sits below 0. Owner ruling 20 Dec 2026: apron top +0.064 ACCEPT (P3 note).
- Store depth (owner ruling P3): back wall is at z 7.70 (store 6.70 m deep), so the back wall, back window, back lantern, gutter and downspouts (z 7.69..8.00) stay inside the 8.0 m paint depth and the 24 × 16 bounds; the store roof ends flush at z 7.70. Owner ruling 20 Dec 2026: store back wall z 7.70 ACCEPT (P3 note).
- Front display windows: ledger RF-14 gives 1.90 w × 2.00 h with sill 0.80 and head 2.60, which is a self-conflict (2.60 - 0.80 = 1.80 h). Owner ruling 20 Dec 2026: display windows 1.80 h ACCEPT; the strict checker tests the ruled value 1.80 and says so in the RF-14 row.
- Front lanterns: RF-22 lists x -5.2 and +1.6 in ledger sign, but with +X = sheet-left the two front lanterns sit at x +5.2 (left of the left window) and x -1.6 (right of the door), matching the audit-printed targets and the back window at x +3.2 / back lantern at x +4.2. Symmetric ± names: west is +X, east is -X (Store_Window_E is on x -6, Store_Window_W1/W2 on x +6).
- Pylon: at x +10.84 (front-left, west), z -6.60; base plate 0.07 m thick (hull minimum 0.064 m; ledger target 0.05). Owner ruling 20 Dec 2026: pylon base 0.07 ACCEPT (P3 note).
- Lettering, wordmark and emblems: text is deferred to the owner paint lane (owner ruling 20 Dec 2026, P3 note). This build paints no letters or digits. Q9 emblem allow-list: the mountain emblem is painted only on the pylon brand board (`Pylon_Sign`) and the pump header (`pump_tile`); the pylon OPEN board tile (`signopen_tile`, `Pylon_Sign_Low`) is blank cream with a thin rust border — no emblem, no dark band (RF-33). Canopy crest is geometry (`Canopy_Emblem`), fascia is blank.
- Old-only FillCaps, Sandbags_A/B, Canopy_Cap and the 4 extra columns (01/10/11/21) and 2 extra pumps (01/11) are kept as empties only (Q11/Q16).

## Done when

- [ ] Bounds: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m
- [ ] Collision box matches Bounds: x -12.00..12.00, y 0.00..7.80, z -8.00..8.00 m
- [ ] Budget: paint tris 4282 / cap 6000; ink tris 4282; total 8564 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 73 hull, 0 detail parts (73 rows)
- [ ] `python3 tools/check_model_spec.py models/specs/redrock-fuel.md` PASS; `python3 models/redrock-fuel/build/precheck_layout.py` PRECHECK_OK; `python3 models/redrock-fuel/build/check_rf_ledger.py` 45/45 PASS; `models/redrock-fuel/build/audit_live.py` 11/11 PASS.

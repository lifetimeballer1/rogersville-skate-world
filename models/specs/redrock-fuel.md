# redrock-fuel

- **Ref:** `concept_art/buildings/redrock-fuel.jpg` (Redrock Fuel / The fuel depot); `concept_art/models.json` `redrock-fuel`; `docs/SURVIVAL_DESIGN.md` POI 8; `data/game/building_overrides.json` `redrock-fuel`. **Id:** `redrock-fuel` (wired, footprint 24 × 16 m). **File:** `models/redrock-fuel/redrock-fuel.glb` (replaces the old GLB).
- **One line:** Roadside gas station: tall flat canopy with brick-red blank fascia, two pump islands with four old pumps, a small fire-damaged kiosk with charred roof edge, tank fill caps, a blank price pylon, sandbags and weeds in the apron.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 24 × 16 × 5.6 m
- **Bounds (x, y, z):** x -12..12, y 0..5.6, z -8..8 m
- **Collision box:** x -12..12, y 0..5.6, z -8..8 m

## Size, grid, origin

- W × D × H: 24 × 16 × 5.6 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 24.0 × 16.0 m (`building_overrides.json` footprint `[24, 16]`); height 5.6 m to the canopy cap top (canopy underside 4.75 m, fascia top 5.50 m, cap top 5.60 m, kiosk roof 3.5 m, pylon sign top 4.8 m).
- Origin: ground centre of the apron, front -Z (+Y up; Blender front +Y). Root node `redrock-fuel`. Kiosk on the +X side with its door and front window facing -Z; pump islands under the canopy; pylon at the front-left corner.
- **Mesh nodes (2 draws):** `RedrockFuel_Paint`, `RedrockFuel_ink`. Node contract: root `redrock-fuel`, paint mesh `RedrockFuel_Paint`, ink mesh `RedrockFuel_ink`; door nodes `RedrockFuel_Kiosk_DoorLeaf`, `RedrockFuel_Kiosk_DoorThreshold`, `RedrockFuel_Kiosk_DoorHead`; window nodes `RedrockFuel_Kiosk_WinGlass`, `RedrockFuel_Kiosk_SideWin`; pump nodes `RedrockFuel_Pump_00`, `_01`, `_10`, `_11`; columns `RedrockFuel_Column_00..21`. No game code reads redrock door/window nodes yet; keep these names.
- Existing GLB baseline: paint bounds 22.95 × 5.63 × 17.56 m; this spec sets the footprint to 24.0 × 16.0 m, height 5.6 m, paint 4,556 tris (all hull).

## Parts (painted mesh `RedrockFuel_Paint`, one atlas `mat_redrock-fuel`, 1024 px; hull rule in Ink)
### RedrockFuel_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| RedrockFuel_Apron | concrete apron slab with 5 raised expansion joint strips | 24 × 0.24 × 16 | 0, 0.12, 0 | #B4B2A6 + #7A756C cracks + #56606A oil | 220 | hull |
| RedrockFuel_Canopy | flat canopy soffit deck (under the fascia) | 18 × 0.1 × 11 | 0, 4.8, 0 | #7E8890 | 220 | hull |
| RedrockFuel_Canopy_Fascia | brick-red blank fascia with raised front/rear drip lips | 18.4 × 0.65 × 11.64 | 0, 5.175, 0 | #984436 3 bands + #6A2E25 + #B8664F | 324 | hull |
| RedrockFuel_Canopy_Cap | canopy cap slab with raised front/rear edge trim | 18.2 × 0.1 × 11.44 | 0, 5.55, 0 | #6A6E72 3 bands | 104 | hull |
| RedrockFuel_Column_00 | pump column with base and top collars | 0.38 × 4.55 × 0.38 | -7.5, 2.475, -4.5 | #8B939C + rust paint | 114 | hull |
| RedrockFuel_Column_01 | pump column with base and top collars | 0.38 × 4.55 × 0.38 | -7.5, 2.475, 4.5 | #8B939C + rust paint | 114 | hull |
| RedrockFuel_Column_10 | pump column with base and top collars | 0.38 × 4.55 × 0.38 | 0, 2.475, -4.5 | #8B939C + rust paint | 114 | hull |
| RedrockFuel_Column_11 | pump column with base and top collars | 0.38 × 4.55 × 0.38 | 0, 2.475, 4.5 | #8B939C + rust paint | 114 | hull |
| RedrockFuel_Column_20 | pump column with base and top collars | 0.38 × 4.55 × 0.38 | 7.5, 2.475, -4.5 | #8B939C + rust paint | 114 | hull |
| RedrockFuel_Column_21 | pump column with base and top collars | 0.38 × 4.55 × 0.38 | 7.5, 2.475, 4.5 | #8B939C + rust paint | 114 | hull |
| RedrockFuel_Island_0 | concrete pump island with 2 raised end kerbs | 0.8 × 0.30 × 3 | -4.2, 0.35, 0 | #B4B2A6 + #E8A43A hazard paint | 144 | hull |
| RedrockFuel_Island_1 | concrete pump island with 2 raised end kerbs | 0.8 × 0.30 × 3 | 4.2, 0.35, 0 | #B4B2A6 + #E8A43A hazard paint | 144 | hull |
| RedrockFuel_Pump_00 | old fuel pump with raised top cap, blank dial | 0.74 × 1.98 × 0.54 | -4.2, 1.43, -0.8 | #56606A + #B8664F rust + #D6C3A3 blank dial | 272 | hull |
| RedrockFuel_Pump_01 | old fuel pump with raised top cap, blank dial | 0.74 × 1.98 × 0.54 | -4.2, 1.43, 0.8 | #56606A + #B8664F rust + #D6C3A3 blank dial | 272 | hull |
| RedrockFuel_Pump_10 | old fuel pump with raised top cap, blank dial | 0.74 × 1.98 × 0.54 | 4.2, 1.43, -0.8 | #56606A + #B8664F rust + #D6C3A3 blank dial | 272 | hull |
| RedrockFuel_Pump_11 | old fuel pump with raised top cap, blank dial | 0.74 × 1.98 × 0.54 | 4.2, 1.43, 0.8 | #56606A + #B8664F rust + #D6C3A3 blank dial | 272 | hull |
| RedrockFuel_Kiosk_Body | fire-damaged kiosk box with 4 raised corner boards | 5.12 × 2.8 × 4.12 | 9, 1.6, 0 | #8C7A64 + #2E2E2C scorch + #984436 | 568 | hull |
| RedrockFuel_Kiosk_Roof | solid convex gable roof + raised ridge cap and eave fascia boards | 5.6 × 0.62 × 4.84 | 9, 3.31, 0 | #8B939C 3 bands + #2E2E2C char + #A6512A rust | 296 | hull |
| RedrockFuel_Kiosk_DoorLeaf | door leaf, scorched, with raised handle and 2 hinge plates | 0.9 × 2 × 0.17 | 10, 1.3, -2.085 | #6A5040 + #2E2E2C edge | 176 | hull |
| RedrockFuel_Kiosk_DoorThreshold | worn threshold with 2 raised side nosings | 1.1 × 0.13 × 0.24 | 10, 0.265, -2.12 | #907060 | 48 | hull |
| RedrockFuel_Kiosk_DoorHead | door head trim with 2 raised end brackets | 1.2 × 0.14 × 0.23 | 10, 2.37, -2.115 | #6A5040 | 54 | hull |
| RedrockFuel_Kiosk_WinGlass | window, glass + frame, with raised sill and lintel | 1.7 × 1.3 × 0.17 | 8, 1.8, -2.085 | #3B4A5A glass + #D6C3A3 frame | 184 | hull |
| RedrockFuel_Kiosk_SideWin | side window, glass + frame, with raised sill and lintel | 0.17 × 1.3 × 1.3 | 6.415, 1.8, -0.6 | #3B4A5A glass + #D6C3A3 frame | 174 | hull |
| RedrockFuel_Pylon_Pole | pylon pole with raised base collar | 0.38 × 3 × 0.38 | -11, 1.7, -7 | #6A5040 | 60 | hull |
| RedrockFuel_Pylon_Sign | blank price pylon sign with 4 raised corner caps | 1.64 × 1.6 × 0.24 | -11, 4, -7 | #984436 + #D6C3A3 faded panel | 188 | hull |
| RedrockFuel_Sandbags_A | stacked sandbags with 2 raised tie straps | 3 × 0.54 × 0.6 | -8, 0.47, -6.5 | #B59E78 + #7C6A4E | 184 | hull |
| RedrockFuel_Sandbags_B | stacked sandbags with 2 raised tie straps | 2.4 × 0.54 × 0.6 | 2, 0.47, -7.4 | #B59E78 + #7C6A4E | 184 | hull |
| RedrockFuel_FillCaps | steel fill-cap pad with 2 raised end lips (4 round tank caps painted on top) | 2.8 × 0.18 × 1 | 0, 0.29, 6.8 | #56606A + #A6512A rust | 124 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `RedrockFuel_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 28 hull, 0 detail parts (28 rows). Hull: RedrockFuel_Apron, RedrockFuel_Canopy, RedrockFuel_Canopy_Fascia, RedrockFuel_Canopy_Cap, RedrockFuel_Column_00, RedrockFuel_Column_01, RedrockFuel_Column_10, RedrockFuel_Column_11, RedrockFuel_Column_20, RedrockFuel_Column_21, RedrockFuel_Island_0, RedrockFuel_Island_1, RedrockFuel_Pump_00, RedrockFuel_Pump_01, RedrockFuel_Pump_10, RedrockFuel_Pump_11, RedrockFuel_Kiosk_Body, RedrockFuel_Kiosk_Roof, RedrockFuel_Kiosk_DoorLeaf, RedrockFuel_Kiosk_DoorThreshold, RedrockFuel_Kiosk_DoorHead, RedrockFuel_Kiosk_WinGlass, RedrockFuel_Kiosk_SideWin, RedrockFuel_Pylon_Pole, RedrockFuel_Pylon_Sign, RedrockFuel_Sandbags_A, RedrockFuel_Sandbags_B, RedrockFuel_FillCaps. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_redrock-fuel`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, no other maps. Ink coverage max 0.030 m (limit 0.085 m).

## Collision and use

- Collision box: x -12..12, y 0..5.6, z -8..8 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 24.0 × 16.0 m from `building_overrides.json` (`collide: true`); mesh stays inside it.
- Player use: Redrock Fuel POI (fuel depot, trader at Redrock Fuel); apron is the open bay under the canopy, kiosk on +X, pylon front-left, sandbags guard the -Z edge.

## Sheet traps

- No logo, price digits, brand text or pump labels anywhere: fascia, pylon, pump dials and sign panels are blank paint.
- Weeds in cracks, scorch marks, rust streaks and oil stains are paint, not geometry.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (fill caps 0.12 m, door head 0.14 m, threshold 0.10 m, poles 0.3 m).
- Canopy underside is 4.75 m; all 6 columns reach it (y 0.2..4.75) and stand on the apron (y 0.2), so nothing floats. Kiosk roof top is 3.5 m and the canopy cap top is 5.6 m.

## Fix pass 1 notes

- `Kiosk_Roof` is a solid convex 10-point gable with a flat soffit at y 3.0 on the kiosk wall top; gable caps are convex fans (no flipped/overlapping cap tris).
- `Pylon_Pole` stops at y 3.2 under the sign (sign y 3.2..4.8); no overlap, no same-facing coplanar top.
- `Canopy` is the 0.10 m soffit deck (y 4.75..4.85) under `Canopy_Fascia` (y 4.85..5.50); `Canopy_Cap` sits on the fascia top (y 5.50..5.60); no nested solids.
- Islands are flat blocks (bottom y 0.20 on the apron, top y 0.44 under the pumps; hazard stripes painted on the sides); pumps sit on the island tops.
- Kiosk walls are flat at z ±2 / x 6.5/11.5; door leaf, head, threshold, front window and side window sit on the wall planes outside the body (no embedded openings).
- Shape honesty: `FillCaps` is one steel pad with 4 painted caps; side-window mullions are painted; no ice box part in spec or mesh.
- Faces whose box mapping would stretch more than 3x use an isotropic sub-rect of their tile; atlas luma floor 40 hard gate (`lift_luma`); ink material follows the shared style rule (roughness 1.0, specular 0, no `COLOR_0`).

## Done when

- [ ] Bounds: x -12..12, y 0..5.6, z -8..8 m
- [ ] Collision box matches Bounds: x -12..12, y 0..5.6, z -8..8 m
- [ ] Budget: paint tris 5168 / cap 6000; ink tris 5168; total 10336 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 28 hull, 0 detail parts (see Ink)

## Roof pass (pass 4)

- Canopy_Fascia gets raised front/rear drip lips (324 tris); Canopy_Cap gets raised front/rear edge trim (104 tris); Kiosk_Roof gets a raised ridge cap and eave fascia boards (296 tris). Canopy, fascia, cap and roof tiles use 3 clean value bands, crisp seams and fastener marks.

<!-- ROOF-PASS-4 -->

<!-- DOORS-PASS-5-redrock-fuel -->

<!-- WALLS-PASS-6-redrock-fuel -->

<!-- GROUND-PASS-7-redrock-fuel -->

<!-- ROOF-PASS-8-redrock-fuel -->

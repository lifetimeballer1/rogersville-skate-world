# base-water-collector

- **Ref:** `base_pieces_sheet.webp` 08 Water Collector. **Id:** `base-water-collector` (game type `water_collector`, `MODEL_IDS.base.water_collector`). **File:** `models/base-water-collector/base-water-collector.glb` (replaces the old GLB).
- **One line:** 1 m rain collector: blue-grey barrel on a low stand, rim-up tarp funnel, pipe spigot, tin cup and small filter can.
- **Class:** base
- **Ink thickness:** 0.008 m
- **Size (W × D × H):** 1.00 × 1.00 × 1.10 m
- **Bounds (x, y, z):** x -0.50..0.50, y 0.00..1.10, z -0.50..0.50 m
- **Collision box:** x -0.50..0.50, y 0.00..1.10, z -0.50..0.50 m

## Size, grid, origin

- W × D × H: 1.00 × 1.00 × 1.10 m (header = part-table bounds = collision box = Done-when bounds).
- 2 m grid: `data/game/base_pieces.json` footprint `w: 1, d: 1`; sits centred inside one 2 m tile (1 × 1 tile, 0.5 m quarter-cell snap). Sheet "1 m grid" does not apply.
- Origin: ground centre, front -Z (spigot/cup side faces -Z; +Y up; Blender front +Y). Root node `BaseWaterCollector_Root`.
- Visible mesh fills 1.00 × 1.00 × 1.10 m: stand cross rails reach x ±0.50, cup tray reaches z -0.50 and rear foot rail z +0.50. `Funnel` is rim-up: its wide Ø0.78 m open rim is at the top (y 1.06–1.10) and its narrow Ø0.14 m throat is at the bottom (y 0.86), inside the barrel top (y 0.90). `Funnel_Hoop` is seated on that rim edge (same Ø0.78 m radius, y 1.06–1.10). Funnel rim top is 1.10 m (≤ 1.10 m cap; existing GLB is 1.187 m).

## Parts (painted meshes `BaseWaterCollector_Paint`, one atlas `mat_base-water-collector`, 1024 px; hull rule in Ink)

### BaseWaterCollector_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Stand_FL | stand leg, chamfered | 0.1 × 0.16 × 0.1 | -0.26, 0.08, -0.26 | #6A5040 | 36 | hull |
| Stand_FR | stand leg, chamfered | 0.1 × 0.16 × 0.1 | 0.26, 0.08, -0.26 | #6A5040 | 36 | hull |
| Stand_RL | stand leg, chamfered | 0.1 × 0.16 × 0.1 | -0.26, 0.08, 0.26 | #6A5040 | 36 | hull |
| Stand_RR | stand leg, chamfered | 0.1 × 0.16 × 0.1 | 0.26, 0.08, 0.26 | #6A5040 | 36 | hull |
| Barrel | barrel, 12-sided | 0.62 × 0.86 × 0.62 | 0, 0.47, 0 | #6F7E86 + rust #A6512A paint | 88 | hull |
| Hoop_Lower | steel hoop, 12-sided ring | 0.66 × 0.05 × 0.66 | 0, 0.26, 0 | #56606A | 48 | hull |
| Hoop_Upper | steel hoop, 12-sided ring | 0.66 × 0.05 × 0.66 | 0, 0.68, 0 | #56606A | 48 | hull |
| Funnel | tarp funnel cone, 12-sided, rim-up; open Ø0.78 rim at y 1.06–1.10, throat Ø0.14 at y 0.86 | 0.78 × 0.24 × 0.78 | 0, 0.98, 0 | #B59E78 | 60 | hull |
| Funnel_Hoop | steel rim ring seated on funnel rim, 12-sided | 0.78 × 0.04 × 0.78 | 0, 1.08, 0 | #8B939C | 48 | hull |
| Spigot | pipe spigot | 0.06 × 0.08 × 0.22 | 0, 0.3, -0.38 | #8B939C | 36 | hull |
| Spigot_Handle | valve handle seated on spigot top | 0.04 × 0.04 × 0.07 | 0, 0.36, -0.44 | #56606A | 20 | hull |
| Tin_Cup | tin cup, 8-sided | 0.1 × 0.12 × 0.1 | 0, 0.10, -0.42 | #8B939C | 44 | hull |
| Cup_Tray | drip tray | 0.56 × 0.04 × 0.24 | 0, 0.02, -0.38 | #6A5040 | 36 | hull |
| Stand_Cross_F | stand cross rail | 1 × 0.06 × 0.1 | 0, 0.03, -0.26 | #6A5040 | 48 | hull |
| Stand_Cross_B | stand cross rail | 1 × 0.06 × 0.1 | 0, 0.03, 0.26 | #6A5040 | 48 | hull |
| Rear_Foot_Rail | stand foot rail | 0.56 × 0.04 × 0.24 | 0, 0.02, 0.38 | #6A5040 | 48 | hull |
| Filter_Can | filter can, 8-sided | 0.20 × 0.40 × 0.20 | 0.39, 0.20, 0.39 | #708089 | 60 | hull |
| Filter_Lid | filter lid | 0.22 × 0.04 × 0.22 | 0.39, 0.42, 0.39 | #56606A | 28 | hull |

## Ink (all hulled parts, class thickness 0.008 m)

- **Ink mesh:** `BaseWaterCollector_ink`
- Solidify 0.008 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (base = 0.008 m).
- **Hull manifest:** 18 hull, 0 detail parts (18 rows). Hull: Stand_FL, Stand_FR, Stand_RL, Stand_RR, Barrel, Hoop_Lower, Hoop_Upper, Funnel, Funnel_Hoop, Spigot, Spigot_Handle, Tin_Cup, Cup_Tray, Stand_Cross_F, Stand_Cross_B, Rear_Foot_Rail, Filter_Can, Filter_Lid. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.020 m (2 × 0.008 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0.0, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_base-water-collector`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.

## Collision and use

- Collision box: x -0.50..0.50, y 0.00..1.10, z -0.50..0.50 m — matches Bounds and part-table AABB.
- Game collision rect: `w 1.0 × d 1.0 m`, centred on the piece origin, axis-aligned; built from `data/game/base_pieces.json` (`water_collector`), not from the mesh. Mesh stays inside it.
- Player use: rain collector for the base; solid. The rim-up funnel catches rain and drains through its throat into the barrel. Water/drip is paint colour only (no transparent liquid mesh, no emission); collect interaction is game-side.

## Sheet traps

- "Needs sky exposure" is a game placement rule, not a mesh feature.
- "All pieces snap to 1m grid" — game grid is 2.0 m.
- Concept labels ("SURVIVAL / WATER", "SIDE") are sheet chrome, not mesh text.
- Rust streaks, moss, drip line and water in the cup are paint only; no transparent liquid mesh or emission.
- No rope tie: the old `Rope_Tie` sat fully inside the barrel and is removed; every remaining part is visible and outside another part's bounding box.
- Funnel is rim-up, not a roof lid: the Ø0.78 m open rim is the top (y 1.06–1.10) and the narrow Ø0.14 m throat is the bottom (y 0.86), entering the barrel top (y 0.90). Do not widen the bottom or point the top.
- `Funnel_Hoop` is seated on the funnel rim edge at the same Ø0.78 m radius (y 1.06–1.10); it must not float above the rim, and no background shows under it.
- `Spigot_Handle` sits on the spigot top: spigot top is y 0.34 and handle bottom is y 0.34 (handle y 0.34–0.38); no gap under the handle.

## Done when

- [ ] Bounds: x -0.50..0.50, y 0.00..1.10, z -0.50..0.50 m
- [ ] Collision box matches Bounds: x -0.50..0.50, y 0.00..1.10, z -0.50..0.50 m
- [ ] Budget: paint tris 804 / cap 1500; ink tris 804; total 1608 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Funnel rim-up: Ø0.78 m open rim at y 1.06–1.10, Ø0.14 m throat at y 0.86 enters barrel top (y 0.90); no wide-bottom cone, no pointed lid
- [ ] Funnel_Hoop seated on the rim edge (Ø0.78 m, y 1.06–1.10); no gap under the hoop and no background visible under it
- [ ] Spigot_Handle touches the spigot top: handle y 0.34–0.38 on spigot top y 0.34
- [ ] Hull manifest: 18 hull, 0 detail parts (see Ink)

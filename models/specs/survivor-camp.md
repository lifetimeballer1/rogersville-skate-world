# survivor-camp

- **Ref:** `docs/SURVIVAL_DESIGN.md` base tiers (Camp → Safehouse → Compound → Settlement), POI/economy (chit minted by the survivor camp); `docs/SURVIVAL_DESIGN.md` piece list (fence, gate, watchtower, survivor tent, trader stall, campfire, stash). **Id:** `survivor-camp` (new slot; needs a `building_overrides.json` row before it can swap). **File:** `models/survivor-camp/survivor-camp.glb`.
- **One line:** Fortified survivor camp compound: scrap perimeter wall, gate, corner watchtower, two ridge tents, trader stall, campfire and stash crate on a dirt tarp.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 14 × 12 × 6.5 m
- **Bounds (x, y, z):** x -7..7, y 0..6.5, z -6..6 m
- **Collision box:** x -7..7, y 0..6.5, z -6..6 m

## Size, grid, origin

- W × D × H: 14 × 12 × 6.5 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 14.0 × 12.0 m; height 6.5 m to the watchtower roof top (perimeter wall 1.8 m, gate posts 2.2 m, watchtower platform 4.35 m, tower cabin 5.75 m).
- Origin: ground centre of the compound, front -Z (+Y up; Blender front +Y). Root node `survivor-camp`. Gate and watchtower front face -Z; the gate gap is 2.8 m wide at the centre of the front wall.
- **Mesh nodes (2 draws):** `SurvivorCamp_Paint`, `SurvivorCamp_ink`. Node contract: root `survivor-camp`, paint mesh `SurvivorCamp_Paint`, ink mesh `SurvivorCamp_ink`; gate nodes `Gate_Leaf`, `Gate_Post_L`, `Gate_Post_R`, `Gate_Crossbar`; landmark nodes `Tower_Platform`, `Tower_Cabin`, `Tower_Roof`, `Tent_A`, `Tent_B`, `Trader_Counter`, `Trader_Canopy`, `Campfire_Ring`, `Stash_Crate`. No game code reads these nodes yet; the code lane adds a placement row (footprint `[14, 12]`, `collide: true`) first.
- Piece scale follows `data/game/base_pieces.json` (fence 2 × 0.3 × 1.1 m, gate 2 × 0.3 × 1.2 m, stash 1 × 1 × 0.8 m): wall height 1.8 m, gate 2.8 m wide, stash crate 1.0 × 0.8 × 0.8 m.

## Parts (painted mesh `SurvivorCamp_Paint`, one atlas `mat_survivor-camp`, 1024 px; hull rule in Ink)
### SurvivorCamp_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Camp_Tarp_Ground | packed dirt pad, edge curbs, raised tarp field / apron (top y 0.12) | 14 × 0.12 × 12 | 0, 0.06, 0 | #8C7A64 + #6A5A4A | 192 | hull |
| Wall_Back | scrap panel wall, corner boards, cap/base rails, trim strips | 14 × 1.8 × 0.35 | 0, 1.0, 5.8 | #7E8890 + #6A5040 | 212 | hull |
| Wall_L | scrap panel wall, corner boards, cap/base rails, trim strips | 0.35 × 1.8 × 11.6 | -6.8, 1.0, 0 | #7E8890 + #6A5040 | 232 | hull |
| Wall_R | scrap panel wall, corner boards, cap/base rails, trim strips | 0.35 × 1.8 × 11.6 | 6.8, 1.0, 0 | #7E8890 + #6A5040 | 232 | hull |
| Wall_Front_L | scrap panel wall, corner boards, cap/base rails, trim strip | 5.4 × 1.8 × 0.35 | -4.2, 1.0, -5.8 | #7E8890 + #6A5040 | 150 | hull |
| Wall_Front_R | scrap panel wall, corner boards, cap/base rails, trim strip | 5.4 × 1.8 × 0.35 | 4.2, 1.0, -5.8 | #7E8890 + #6A5040 | 150 | hull |
| Gate_Post_L | gate post | 0.4 × 2.2 × 0.4 | -1.6, 1.2, -5.8 | #6A5040 + #E8A43A hazard paint | 48 | hull |
| Gate_Post_R | gate post | 0.4 × 2.2 × 0.4 | 1.6, 1.2, -5.8 | #6A5040 + #E8A43A hazard paint | 48 | hull |
| Gate_Crossbar | timber crossbar | 3.2 × 0.2 × 0.3 | 0, 2.2, -5.8 | #6A5040 | 36 | hull |
| Gate_Leaf | recessed plank gate door, raised frame stiles/rails, latch plate | 2.8 × 1.7 × 0.14 | 0, 0.95, -5.8 | #6A5040 + #7E8890 + #A6512A | 240 | hull |
| Tower_Post_1 | watchtower leg | 0.2 × 4 × 0.2 | 4, 2.1, 3.2 | #6A5040 | 36 | hull |
| Tower_Post_2 | watchtower leg | 0.2 × 4 × 0.2 | 5.6, 2.1, 3.2 | #6A5040 | 36 | hull |
| Tower_Post_3 | watchtower leg | 0.2 × 4 × 0.2 | 4, 2.1, 4.8 | #6A5040 | 36 | hull |
| Tower_Post_4 | watchtower leg | 0.2 × 4 × 0.2 | 5.6, 2.1, 4.8 | #6A5040 | 36 | hull |
| Tower_Platform | watchtower platform | 2.8 × 0.25 × 2.8 | 4.8, 4.225, 4 | #907060 + #6A5040 | 140 | hull |
| Tower_Cabin | lookout cabin, corner boards, window casing + recessed pane, door casing + recessed leaf | 2.2 × 1.4 × 2.2 | 4.8, 5.05, 4 | #6A5040 + #B59E78 tarp | 428 | hull |
| Tower_Roof | pitched tin roof, 12 mm seams, ridge cap, gutter/fascia lips | 2.92 × 0.78 × 2.8 | 4.8, 6.11, 4 | #8B939C + clean bands | 276 | hull |
| Tent_A | A-frame ridge tent, ridge cap, 4 seam strips per slope | 2.6 × 1.8 × 3.2 | -4, 1.0, 2 | #6E7048 + #4E5434 + #8C8F63 | 408 | hull |
| Tent_B | A-frame ridge tent, ridge cap, 4 seam strips per slope | 2.4 × 1.6 × 2.8 | -3.8, 0.9, -2.4 | #B59E78 + #7C6A4E + #D6C3A3 | 368 | hull |
| Trader_Counter | timber stall counter | 2.6 × 0.9 × 1 | 0, 0.55, 1 | #907060 + #6A5040 | 160 | hull |
| Trader_Canopy | ribbed sheet canopy, fascia lips, ridge batten | 3 × 0.15 × 1.4 | 0, 2.15, 1 | #B59E78 + #6E7048 patch | 176 | hull |
| Trader_Post_L | stall post | 0.12 × 1.975 × 0.12 | -1.3, 1.088, 0.4 | #6A5040 | 24 | hull |
| Trader_Post_R | stall post | 0.12 × 1.975 × 0.12 | 1.3, 1.088, 0.4 | #6A5040 | 24 | hull |
| Campfire_Ring | stone fire ring, no flame | 1.2 × 0.4 × 1.2 | -0.8, 0.3, -2 | #7A756C + #56606A | 120 | hull |
| Campfire_Logs | charred logs and ash | 0.8 × 0.3 × 0.8 | -0.8, 0.55, -2 | #43332A + #2E2E2C | 90 | hull |
| Stash_Crate | scrap stash crate, lid closed | 1 × 0.8 × 0.8 | 2.4, 0.5, -4.4 | #6A5040 + #56606A brackets + #6E7048 tarp | 90 | hull |

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `SurvivorCamp_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 26 hull, 0 detail parts (26 rows). Hull: Camp_Tarp_Ground, Wall_Back, Wall_L, Wall_R, Wall_Front_L, Wall_Front_R, Gate_Post_L, Gate_Post_R, Gate_Crossbar, Gate_Leaf, Tower_Post_1, Tower_Post_2, Tower_Post_3, Tower_Post_4, Tower_Platform, Tower_Cabin, Tower_Roof, Tent_A, Tent_B, Trader_Counter, Trader_Canopy, Trader_Post_L, Trader_Post_R, Campfire_Ring, Campfire_Logs, Stash_Crate. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_survivor-camp`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 6.530 m.

## Collision and use

- Collision box: x -7..7, y 0..6.5, z -6..6 m — matches Bounds and part-table AABB.
- Game collision: footprint rect 14.0 × 12.0 m (new placement row `[14, 12]`, `collide: true`); mesh stays inside it. Gate opening is visual; make the gate leaf solid or openable in the placement wiring.
- Player use: survivor camp compound (chit and trader fiction); gate faces -Z, watchtower at the rear-right corner (+X, +Z), tents on the -X side, trader stall at the centre, campfire just inside the gate.

## Sheet traps

- No flames, no smoke geometry: campfire is ring + charred logs only (no emission).
- Tents are hulled A-frame masses, not cloth cards; tarps, patches, hazard paint and rust are paint only.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (stall posts 0.12 m, tarp pad 0.10 m, gate leaf 0.14 m, wall 0.35 m).
- Watchtower legs stand on the tarp pad (y 0.1), reach the platform at y 4.10, and the cabin/roof stack to 6.5 m, so nothing floats.

## Done when

- [ ] Bounds: x -7..7, y 0..6.5, z -6..6 m
- [ ] Collision box matches Bounds: x -7..7, y 0..6.5, z -6..6 m
- [ ] Budget: paint tris 3988 / cap 6000; ink tris 3988; total 7976 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 26 hull, 0 detail parts (see Ink)

<!-- fixpass1-survivor-camp-spec -->

<!-- ROOF-PASS-5-survivor-camp -->

<!-- DOORS-PASS-6-survivor-camp -->

<!-- WALLS-PASS-7-survivor-camp -->

<!-- GROUND-PASS-8-survivor-camp -->

<!-- ROOF-PASS-9-survivor-camp -->

<!-- DOORS-PASS-10-survivor-camp -->

<!-- WALLS-PASS-11-survivor-camp -->

<!-- GROUND-PASS-12-survivor-camp -->

<!-- WALLS-PASS-13-survivor-camp -->

<!-- GROUND-PASS-14-survivor-camp -->

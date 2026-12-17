# beacon-tower

- **Ref:** `refs/roger-beacon-tower-ref-sheet.webp` (Beacon Tower env sheet, Drive Refs; asset RG_AQ_PROP_BEACON_01, total 8.6 m, platform 3.2 m, base 2.8 m, footprint top 2.4 m, sheet ~8.2k tris). **Id:** `beacon-tower` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/beacon-tower/beacon-tower.glb`.
- **One line:** Beacon Tower: four-legged timber scaffold watchtower on concrete pad footings, X-braced panels, timber deck at 3.2 m with rail, ladder, mast rising to a top beacon lamp at 8.6 m, microwave dish, Yagi antenna, patched tarp sunshade, floodlight on a bracket, tilted solar panel on a ground foot, portable generator with jerry can, battery bank and a faded warning flag.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 4.6 × 4.2 × 8.6 m
- **Bounds (x, y, z):** x -2.3..2.3, y 0..8.6, z -2.1..2.1 m
- **Collision box:** x -2.3..2.3, y 0..8.6, z -2.1..2.1 m

## Size, grid, origin

- W × D × H: 4.6 × 4.2 × 8.6 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet dimensions: total 8.6 m, platform 3.2 m, base 2.8 m, tower footprint at the top 2.4 m. Header 4.6 × 4.2 × 8.6 m includes outriggers: solar panel and foot to x -2.3, floodlight head to x +2.3, generator at z -2.1, battery bank at z +2.1.
- Tower legs at (±1.2, ±1.2) on 0.6 m footings; deck 2.8 × 2.8 m at y 3.05..3.25; rails and post tops at 4.25 m; mast y 3.25..8.4; top light y 8.4..8.6; ladder on the -Z face at x ±0.38, z -1.37.
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `beacon-tower`. Ladder, generator and floodlight are on -Z; battery bank on +Z; solar panel on -X; floodlight head sticks out at +X.
- **Mesh nodes (2 draws):** `Beacon_Paint`, `Beacon_ink`. Node contract: root `beacon-tower`, paint mesh `Beacon_Paint`, ink mesh `Beacon_ink`; notable nodes `Deck`, `Mast`, `Top_Light`, `Dish`, `Yagi_Boom`, `Tarp_Canopy`, `Floodlight_Head`, `Solar_Panel`, `Generator`, `Battery_Bank`, `Ladder_Rail_L`, `Ladder_Rail_R`. No game code reads beacon nodes yet; keep these names.
- Game placement: not wired. The sheet id `beacon-tower` (alias `RG_AQ_PROP_BEACON_01`) is a tower landmark with ground equipment; the code lane adds a `building_overrides.json` row for `beacon-tower` (footprint `[4.6, 4.2]`, clear `[2.8, 2.8]` at deck level if a separate deck collider is added, pad 0, old null, collide true). Keep out of `MODEL_IDS`.

## Parts (painted mesh `Beacon_Paint`, one atlas `mat_beacon-tower`, 1024 px; hull rule in Ink)

### Beacon_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Footing_FL | concrete pad footing with 4 raised anchor plates | 0.6 × 0.32 × 0.6 | -1.1, 0.16, -1.1 | #B4B2A6 + #8C7A64 + #6E7048 moss | 98 | hull |
| Footing_FR | concrete pad footing with 4 raised anchor plates | 0.6 × 0.32 × 0.6 | 1.1, 0.16, -1.1 | #B4B2A6 + #8C7A64 + #6E7048 moss | 98 | hull |
| Footing_BL | concrete pad footing with 4 raised anchor plates | 0.6 × 0.32 × 0.6 | -1.1, 0.16, 1.1 | #B4B2A6 + #8C7A64 + #6E7048 moss | 98 | hull |
| Footing_BR | concrete pad footing with 4 raised anchor plates | 0.6 × 0.32 × 0.6 | 1.1, 0.16, 1.1 | #B4B2A6 + #8C7A64 + #6E7048 moss | 98 | hull |
| Leg_FL | timber scaffold leg with raised base and cap collars | 0.30 × 2.8 × 0.30 | -1.2, 1.65, -1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |
| Leg_FR | timber scaffold leg with raised base and cap collars | 0.30 × 2.8 × 0.30 | 1.2, 1.65, -1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |
| Leg_BL | timber scaffold leg with raised base and cap collars | 0.30 × 2.8 × 0.30 | -1.2, 1.65, 1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |
| Leg_BR | timber scaffold leg with raised base and cap collars | 0.30 × 2.8 × 0.30 | 1.2, 1.65, 1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |
| Brace_Front | X-braced front scaffold panel with raised centre rail | 2.3 × 1.6 × 0.15 | 0, 1.6, -1.225 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |
| Brace_Back | X-braced back scaffold panel with raised centre rail | 2.3 × 1.6 × 0.15 | 0, 1.6, 1.225 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |
| Brace_Left | X-braced side scaffold panel with raised centre rail | 0.15 × 1.6 × 2.3 | -1.225, 1.6, 0 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |
| Brace_Right | X-braced side scaffold panel with raised centre rail | 0.15 × 1.6 × 2.3 | 1.225, 1.6, 0 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |
| Deck | timber platform deck at 3.2 m with raised perimeter fascia | 2.92 × 0.2 × 2.92 | 0, 3.15, 0 | #8C7A64 + #6A5040 plank seams + #B59E78 worn + #5A7830 moss paint | 328 | hull |
| Rail_Post_FL | deck rail post with raised cap | 0.12 × 1.04 × 0.12 | -1.35, 3.77, -1.35 | #6A5040 + #43332A | 60 | hull |
| Rail_Post_FR | deck rail post with raised cap | 0.12 × 1.04 × 0.12 | 1.35, 3.77, -1.35 | #6A5040 + #43332A | 60 | hull |
| Rail_Post_BL | deck rail post with raised cap | 0.12 × 1.04 × 0.12 | -1.35, 3.77, 1.35 | #6A5040 + #43332A | 60 | hull |
| Rail_Post_BR | deck rail post with raised cap | 0.12 × 1.04 × 0.12 | 1.35, 3.77, 1.35 | #6A5040 + #43332A | 60 | hull |
| Rail_Front | front deck rail | 2.8 × 0.1 × 0.1 | 0, 4.15, -1.35 | #6A5040 + #907060 worn | 60 | hull |
| Rail_Back | back deck rail | 2.8 × 0.1 × 0.1 | 0, 4.15, 1.35 | #6A5040 + #907060 worn | 60 | hull |
| Rail_Left | left deck rail | 0.1 × 0.1 × 2.7 | -1.35, 4.15, 0 | #6A5040 + #907060 worn | 60 | hull |
| Rail_Right | right deck rail | 0.1 × 0.1 × 2.7 | 1.35, 4.15, 0 | #6A5040 + #907060 worn | 60 | hull |
| Ladder_Rail_L | ladder side rail | 0.1 × 3.25 × 0.1 | -0.38, 1.625, -1.37 | #907060 + #6A5040 | 44 | hull |
| Ladder_Rail_R | ladder side rail | 0.1 × 3.25 × 0.1 | 0.38, 1.625, -1.37 | #907060 + #6A5040 | 44 | hull |
| Ladder_Rung_1 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 0.45, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Ladder_Rung_2 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 0.8, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Ladder_Rung_3 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 1.15, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Ladder_Rung_4 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 1.5, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Ladder_Rung_5 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 1.85, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Ladder_Rung_6 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 2.2, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Ladder_Rung_7 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 2.55, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Ladder_Rung_8 | ladder rung | 0.66 × 0.08 × 0.08 | 0, 2.9, -1.44 | #8C7A64 + #6A5040 | 40 | hull |
| Mast | mast pole from deck to 8.4 m | 0.18 × 5.15 × 0.18 | 0, 5.825, 0 | #6B4630 + #56606A bands + #A6512A rust bloom | 100 | hull |
| Top_Light | beacon top lamp housing with amber lens paint | 0.18 × 0.2 × 0.18 | 0, 8.5, 0 | #C9AA56 amber lens paint + #43332A cap | 60 | hull |
| Dish | microwave dish | 0.6 × 0.7 × 0.3 | 0.35, 6.3, 0 | #B4B2A6 + #8C7A64 + #56606A mount | 130 | hull |
| Yagi_Boom | antenna boom | 2 × 0.08 × 0.08 | 0, 7.95, 0 | #8B939C + #56606A | 48 | hull |
| Yagi_Elem_1 | antenna element | 0.08 × 0.6 × 0.08 | -0.7, 8.25, 0 | #8B939C + #56606A | 40 | hull |
| Yagi_Elem_2 | antenna element | 0.08 × 0.6 × 0.08 | 0.35, 8.25, 0 | #8B939C + #56606A | 40 | hull |
| Yagi_Elem_3 | antenna element | 0.08 × 0.6 × 0.08 | 0.7, 8.25, 0 | #8B939C + #56606A | 40 | hull |
| Tarp_Canopy | patched tarp sunshade on deck rail with raised hems and seams | 2 × 0.115 × 1.8 | -0.25, 4.2575, 0.6 | #6E7048 + #A8946F patches + #56606A grommets | 252 | hull |
| Floodlight_Arm | floodlight bracket arm | 0.6 × 0.12 × 0.12 | 1.6, 4.15, -0.4 | #56606A + #A6512A rust | 48 | hull |
| Floodlight_Head | floodlight housing with warm lens paint | 0.6 × 0.5 × 0.6 | 2, 4.1, -0.4 | #56606A + #8B939C + #D6C3A3 / #E8A43A warm lens paint | 140 | hull |
| Solar_Panel | tilted solar panel on steel frame | 1 × 1.6 × 2.2 | -1.8, 0.95, 0.2 | #3B4A5A cells + #8B939C frame + #56606A grid lines | 180 | hull |
| Solar_Foot | solar panel ground foot with 2 raised mount rails | 1 × 0.23 × 1 | -1.8, 0.115, 0.2 | #B4B2A6 + #8C7A64 | 80 | hull |
| Generator | portable generator with recessed service door in raised frame | 1.13 × 0.8 × 0.6 | 0.615, 0.4, -1.8 | #C97A3F + #A6512A + #56606A grille + #43332A cap | 272 | hull |
| Fuel_Can | jerry fuel can on 2 base skid rails | 0.44 × 0.55 × 0.38 | 1.35, 0.275, -1.5 | #A6512A + #6E3320 + #43332A spout cap | 114 | hull |
| Battery_Bank | battery bank case with recessed cabinet door in raised frame and cables paint | 0.9 × 0.6 × 0.74 | 0.75, 0.3, 1.73 | #56606A + #43332A + #C9AA56 warning strip paint + #A6512A cables paint | 192 | hull |
| Flag | faded warning flag on mast | 0.9 × 0.5 × 0.08 | 0.54, 7.5, 0 | #A6512A + #C9AA56 faded stripes + #8C7A64 worn | 60 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `Beacon_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 47 hull, 0 detail parts (47 rows). Hull: Footing_FL, Footing_FR, Footing_BL, Footing_BR, Leg_FL, Leg_FR, Leg_BL, Leg_BR, Brace_Front, Brace_Back, Brace_Left, Brace_Right, Deck, Rail_Post_FL, Rail_Post_FR, Rail_Post_BL, Rail_Post_BR, Rail_Front, Rail_Back, Rail_Left, Rail_Right, Ladder_Rail_L, Ladder_Rail_R, Ladder_Rung_1, Ladder_Rung_2, Ladder_Rung_3, Ladder_Rung_4, Ladder_Rung_5, Ladder_Rung_6, Ladder_Rung_7, Ladder_Rung_8, Mast, Top_Light, Dish, Yagi_Boom, Yagi_Elem_1, Yagi_Elem_2, Yagi_Elem_3, Tarp_Canopy, Floodlight_Arm, Floodlight_Head, Solar_Panel, Solar_Foot, Generator, Fuel_Can, Battery_Bank, Flag. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_beacon-tower`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 8.630 m; UVs aspect-fit per face.

## Collision and use

- Collision box: x -2.3..2.3, y 0..8.6, z -2.1..2.1 m — matches Bounds and part-table AABB.
- Game collision: one 4.6 × 4.2 m footprint rect from the placement row plus game-side climb/trigger volume at the deck (y 3.05..3.25) and ladder if the player can ascend; mesh stays inside 4.6 × 4.2 × 8.6 m.
- Player use: radio/beacon tower landmark and light POI; climbable ladder on -Z, generator and fuel can on -Z, solar and battery on ±X/+Z, beacon lamp at 8.6 m.

## Sheet traps

- No readable lettering: generator labels, battery warning text, fuel can markings and flag warnings are blank paint stripes; no numbers, no call-sign lettering, no logos ('RG_AQ_PROP_BEACON_01' is a sheet asset code, never in the atlas).
- Sheet 'Light beacon: beacon lamp can pulse ON/OFF (emissive)' and 'floodlight can toggle' are game-side labels: no emissive materials; top light and floodlight lens are warm amber paint only.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (rungs 0.08 m, antenna boom/elements 0.08 m, flag 0.08 m, braces 0.10 m, rails 0.10 m, posts 0.10 m, legs 0.22 m, deck 0.2 m, tarp 0.115 m).
- Sheet shows a separate loose battery, fuel can and tool kit on the ground callouts; this spec includes the battery bank, generator and jerry can placed beside the tower inside the footprint, with no loose tool kit.
- Every part is carried: footings y 0..0.25 on ground; legs y 0.25..3.05 between footing and deck; braces overlap legs; deck y 3.05..3.25 on leg tops; posts y 3.25..4.25 on deck; rails overlap posts; ladder rails run y 0..3.25 and overlap deck edge, rungs touch rails; mast y 3.25..8.4 on deck through the tarp; top light y 8.4..8.6 on mast; dish, Yagi boom, flag touch mast, elements touch boom; tarp y 4.20..4.315 overlaps back rail/post tops; floodlight arm touches right rail and head overlaps arm; solar panel bottom y 0.15 sits on solar foot y 0..0.15 and touches a tower leg; generator, fuel can and battery bank sit on ground y 0.
- No near-black roofs or panels: deck is warm timber (#8C7A64), mast #6B4630, generator #C97A3F, solar cells #3B4A5A slate blue with steel frame; banding, hatching, moss, rust streaks and bolt lines are painted, not extra geometry.

## Done when

- [ ] Bounds: x -2.3..2.3, y 0..8.6, z -2.1..2.1 m
- [ ] Collision box matches Bounds: x -2.3..2.3, y 0..8.6, z -2.1..2.1 m
- [ ] Budget: paint tris 4108 / cap 6000; ink tris 4108; total 8216 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 47 hull, 0 detail parts (see Ink)

<!-- fixpass1-beacon-tower-spec -->

<!-- ROOF-PASS-5-beacon-tower -->

<!-- DOORS-PASS-6-beacon-tower -->

<!-- WALLS-PASS-7-beacon-tower -->

<!-- GROUND-PASS-8-beacon-tower -->

<!-- ROOF-PASS-9-beacon-tower -->

<!-- WALLS-PASS-10-beacon-tower -->

<!-- GROUND-PASS-11-beacon-tower -->

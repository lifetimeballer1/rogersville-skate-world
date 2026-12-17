# bridge-broken-span

- **Ref:** `refs/roger-bridge-broken-span-ref-sheet.webp` (The Broken Span env sheet, Drive Refs; remaining span ~24 m, road width 7.3 m, gap 0.9 m, deck-to-water ~7 m); old planned id `broken-span-bridge` in `concept_art/MODEL_LIST.md`. **Id:** `bridge-broken-span` — not wired: needs a placement row in `data/game/building_overrides.json` (see below). **File:** `models/bridge-broken-span/bridge-broken-span.glb`.
- **One line:** The Broken Span: 24 m collapsed two-lane highway bridge over a creek — asphalt deck with a 0.9 m skate gap and jagged broken end, east approach stub, concrete pier and abutments, fallen deck chunk and rubble in the creek, rusted guardrails with a twisted hanging section, striped quarantine and bridge-out barricades with blank signs, kudzu clumps.
- **Class:** building
- **Ink thickness:** 0.03 m
- **Size (W × D × H):** 24 × 9 × 8.6 m
- **Bounds (x, y, z):** x -12..12, y 0..8.6, z -4.5..4.5 m
- **Collision box:** x -12..12, y 0..8.6, z -4.5..4.5 m

## Size, grid, origin

- W × D × H: 24 × 9 × 8.6 m (header = part-table bounds = collision box = Done-when bounds).
- Sheet contract: remaining span ~24 m, road width 7.3 m, deck thickness 0.6 m, deck-to-water ~7 m, collapse gap 0.9 m. Header 24 × 9 m includes guardrails and barricades; height 8.6 m is the barricade top (deck top 7.6 m, guardrail top 8.3 m).
- Deck runs x -12..6.8 (y 7.0..7.6, z -3.65..3.65); open gap x 6.8..7.7 (0.9 m) with no geometry; east stub x 7.7..12; pier at x 2.0; abutments at x -12..-8 and x 9..12; fallen chunk in the creek at x 7.4..12, y 0.2..0.8.
- Origin: ground centre of the 24 × 9 m footprint, front -Z (+Y up; Blender front +Y). Root node `bridge-broken-span`. Approach and west abutment at -X; broken gap and fallen chunk at +X; creek slab top y 0.30.
- **Mesh nodes (2 draws):** `BrokenSpan_Paint`, `BrokenSpan_ink`. Node contract: root `bridge-broken-span`, paint mesh `BrokenSpan_Paint`, ink mesh `BrokenSpan_ink`; notable nodes `Deck`, `East_Stub`, `Pier`, `Abutment_West`, `Abutment_East`, `Guardrail_Front_Rail`, `Guardrail_Back_Rail`, `Twisted_Guardrail`, `Barricade_Approach`, `Barricade_Collapse`, `Fallen_Chunk`. No game code reads these nodes yet; keep these names.
- Game placement: not wired. Old planned slot `broken-span-bridge` (reserved, needs row) is a different id; the code lane adds a `building_overrides.json` row for `bridge-broken-span` (footprint `[24, 9]`, clear `[0, 0]`, pad 0, old null, collide false because the creek and the 0.9 m gap are traversal features; deck, guardrails and barricades need per-part colliders game-side). Keep out of `MODEL_IDS`.

## Parts (painted mesh `BrokenSpan_Paint`, one atlas `mat_bridge-broken-span`, 1024 px; hull rule in Ink)

### BrokenSpan_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Creek_Slab | shallow creek water and mud slab, matte painted | 24 × 0.3 × 9 | 0, 0.15, 0 | #4F7C82 + #3B4A5A current paint + #6A5040 mud banks + #5A7830 moss | 420 | hull |
| Deck | asphalt bridge deck with jagged broken end paint | 18.8 × 0.6 × 7.3 | -2.6, 7.3, 0 | #7A756C asphalt + #56606A cracks + #C9AA56 faded centre line + #A6512A exposed rebar paint | 560 | hull |
| East_Stub | east approach deck stub | 4.3 × 0.6 × 7.3 | 9.85, 7.3, 0 | #7A756C + #56606A cracks + #C9AA56 faded line | 180 | hull |
| Fallen_Chunk | fallen deck chunk in creek, rebar paint | 4.6 × 0.6 × 5.4 | 6.7, 0.5, 1 | #7A756C + #B4B2A6 broken concrete + #A6512A rebar + #5A7830 moss | 280 | hull |
| Rubble_A | broken concrete rubble in creek | 1.8 × 0.9 × 1.6 | 8.4, 0.65, -2.2 | #B4B2A6 + #8C7A64 + #A6512A rebar | 120 | hull |
| Rubble_B | broken concrete rubble in creek | 1.2 × 0.7 × 1.2 | 7.6, 0.55, -3 | #B4B2A6 + #8C7A64 | 90 | hull |
| Pier | concrete creek pier | 1.4 × 7 × 2.4 | 2, 3.5, 0 | #B4B2A6 + #6E7048 moss + #56606A water stain | 220 | hull |
| Pier_Cap | concrete pier cap | 2.6 × 0.4 × 4.8 | 2, 6.8, 0 | #B4B2A6 + #8C7A64 | 100 | hull |
| Abutment_West | concrete west abutment | 4 × 7 × 8.6 | -10, 3.5, 0 | #B4B2A6 + #8C7A64 + #56606A cracks + #5A7830 moss | 340 | hull |
| Abutment_East | concrete east abutment | 3 × 7 × 8.6 | 10.5, 3.5, 0 | #B4B2A6 + #8C7A64 + #5A7830 moss | 280 | hull |
| Guardrail_Front_Rail | rusted steel guardrail | 17 × 0.35 × 0.2 | -3.4, 8, -3.55 | #A6512A + #6E3320 + #8B939C worn steel | 180 | hull |
| Guardrail_Front_Post_1 | guardrail post | 0.16 × 0.7 × 0.16 | -11, 7.95, -3.58 | #56606A + #A6512A rust | 40 | hull |
| Guardrail_Front_Post_2 | guardrail post | 0.16 × 0.7 × 0.16 | -7, 7.95, -3.58 | #56606A + #A6512A rust | 40 | hull |
| Guardrail_Front_Post_3 | guardrail post | 0.16 × 0.7 × 0.16 | -3, 7.95, -3.58 | #56606A + #A6512A rust | 40 | hull |
| Guardrail_Front_Post_4 | guardrail post | 0.16 × 0.7 × 0.16 | 1, 7.95, -3.58 | #56606A + #A6512A rust | 40 | hull |
| Guardrail_Front_Post_5 | guardrail post | 0.16 × 0.7 × 0.16 | 5, 7.95, -3.58 | #56606A + #A6512A rust | 40 | hull |
| Guardrail_Back_Rail | rusted steel guardrail | 17 × 0.35 × 0.2 | -3.4, 8, 3.55 | #A6512A + #6E3320 + #8B939C worn steel | 160 | hull |
| Guardrail_Back_Post_1 | guardrail post | 0.16 × 0.7 × 0.16 | -11, 7.95, 3.58 | #56606A + #A6512A rust | 36 | hull |
| Guardrail_Back_Post_2 | guardrail post | 0.16 × 0.7 × 0.16 | -7, 7.95, 3.58 | #56606A + #A6512A rust | 36 | hull |
| Guardrail_Back_Post_3 | guardrail post | 0.16 × 0.7 × 0.16 | -3, 7.95, 3.58 | #56606A + #A6512A rust | 36 | hull |
| Guardrail_Back_Post_4 | guardrail post | 0.16 × 0.7 × 0.16 | 1, 7.95, 3.58 | #56606A + #A6512A rust | 36 | hull |
| Twisted_Guardrail | bent guardrail hanging at collapse edge | 3 × 0.4 × 0.9 | 5.3, 7.1, 3.4 | #A6512A + #6E3320 + #56606A | 150 | hull |
| Barricade_Approach | quarantine sawhorse barricade, blank stripes paint | 0.5 × 1 × 5.6 | -8.8, 8.1, -0.4 | #A6512A + #D6C3A3 stripes + #C9AA56 + #43332A legs | 180 | hull |
| Barricade_Collapse | bridge-out sawhorse barricade, blank sign panel | 0.5 × 1 × 4.2 | 5.9, 8.1, -0.4 | #A6512A + #D6C3A3 stripes + #C9AA56 + #43332A blank sign | 160 | hull |
| Kudzu_Bank_L | creek bank kudzu mass | 2.4 × 1.2 × 2 | -5, 0.9, -3.5 | #5A7830 + #384820 + #7C9648 | 170 | hull |
| Kudzu_Bank_R | creek bank kudzu mass | 2 × 1 × 1.6 | 3.2, 0.8, 3.6 | #5A7830 + #384820 + #7C9648 | 140 | hull |
| Kudzu_Deck | kudzu mass on deck corner | 1.6 × 0.9 × 1.4 | -10.9, 8.05, -2.9 | #5A7830 + #384820 + #7C9648 | 150 | hull |
| Deck_Rubble | broken concrete and rebar at collapse edge | 1.8 × 0.4 × 2.6 | 5.8, 7.8, 2.2 | #B4B2A6 + #8C7A64 + #A6512A rebar | 130 | hull |

## Ink (all hulled parts, class thickness 0.03 m)

- **Ink mesh:** `BrokenSpan_ink`
- Solidify 0.03 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.03 m).
- **Hull manifest:** 28 hull, 0 detail parts (28 rows). Hull: Creek_Slab, Deck, East_Stub, Fallen_Chunk, Rubble_A, Rubble_B, Pier, Pier_Cap, Abutment_West, Abutment_East, Guardrail_Front_Rail, Guardrail_Front_Post_1, Guardrail_Front_Post_2, Guardrail_Front_Post_3, Guardrail_Front_Post_4, Guardrail_Front_Post_5, Guardrail_Back_Rail, Guardrail_Back_Post_1, Guardrail_Back_Post_2, Guardrail_Back_Post_3, Guardrail_Back_Post_4, Twisted_Guardrail, Barricade_Approach, Barricade_Collapse, Kudzu_Bank_L, Kudzu_Bank_R, Kudzu_Deck, Deck_Rubble. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.03 m ink + 0.004 m painted core). `detail` rows are only sub-threshold small parts (max dimension ≤ 0.20 m) left as painted detail on their carrier.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_bridge-broken-span`: one 1024 px sRGB hand-painted atlas (2–3 flat value steps, hard brush edges, ink hatching on the dark step), roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Ink growth cap 0.045 m, ink top clamped at 8.630 m; UVs aspect-fit per face.

## Collision and use

- Collision box: x -12..12, y 0..8.6, z -4.5..4.5 m — matches Bounds and part-table AABB.
- Game collision: deck and gap need custom colliders game-side (placement row `collide: false`); the 0.9 m gap between x 6.8 and 7.7 stays open for the skate-width jump. Mesh stays inside 24.0 × 9.0 × 8.6 m.
- Player use: broken highway bridge hero landmark; player approaches from the west (-X) past the quarantine barricade; the fallen deck chunk and rubble sit in the creek below.

## Sheet traps

- No readable lettering: 'BRIDGE OUT', 'KEEP OUT', 'NO ENTRY', 'QUARANTINE', arrow and sign text are blank faded panel paint with orange/cream stripes; no geometry or atlas text, no logos.
- The 0.9 m collapse gap (x 6.8..7.7) is real open air between the deck edge and the east stub — no hull, debris, rebar or guardrail may bridge it; both ends must read as jagged broken concrete.
- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (guardrail rail 0.2/0.35 m, barricade 0.5 m, rebar rubble 0.4 m, fence-like guardrail posts 0.16 m, deck 0.6 m, pier cap 0.4 m).
- Creek water is one solid matte painted slab (no transparency, no emission); the fallen deck chunk sits on it at y 0.2..0.8, and rubble chunks sit at y 0.2..1.1 — not floating.
- Abutments, pier, pier cap and deck connect: pier y 0..7.0 and cap y 6.6..7.0 under deck y 7.0..7.6; abutments y 0..7.0 touch the deck/stub bottoms; guardrail posts sit on deck top y 7.6 and rails overlap post tops; barricades sit on deck top y 7.6; kudzu sits on the creek slab or deck top.
- Deck-to-water is 7.0 m (deck bottom y 7.0 over water surface y 0.3); guardrails and deck are mid-value steel/asphalt (#7A756C, #A6512A, #8B939C), not near-black.

## Done when

- [ ] Bounds: x -12..12, y 0..8.6, z -4.5..4.5 m
- [ ] Collision box matches Bounds: x -12..12, y 0..8.6, z -4.5..4.5 m
- [ ] Budget: paint tris 4354 / cap 6000; ink tris 4354; total 8708 / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 28 hull, 0 detail parts (see Ink)

<!-- fixpass1-bridge-broken-span-spec -->

## roof fix round 1 (BR4)

- roof tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: guardrail posts raised to y 7.6..8.4 (0.1 m taller). Counts unchanged: paint 4354, ink 4354, total 8708.

<!-- BR4-spec -->

## doors fix round 1 (BR5)

- doors tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: fallen chunk raised to y 0.2..0.9; rubble A/B and deck rubble 0.1 m taller from the same base. Counts unchanged: paint 4354, ink 4354, total 8708.

<!-- BR5-spec -->

## walls fix round 1 (BR6)

- walls tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: deck raised to y 7.0..7.65 (0.05 m thicker top). Counts unchanged: paint 4354, ink 4354, total 8708.

<!-- BR6-spec -->

## ground fix round 1 (BR7)

- ground tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: kudzu banks raised 0.1 m taller from the creek top y 0.3. Counts unchanged: paint 4354, ink 4354, total 8708.

<!-- BR7-spec -->

"""Generate models/specs/fire-station.md from layout.py + sheet facts."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

OUT = os.path.join(REPO, "models", "specs", "fire-station.md")


def fmt(v):
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def row(p):
    name, grp, size, pos, col, tris, kind, prm = p
    return "| %s_%s | %s | %s × %s × %s | %s, %s, %s | %s | %d | hull |" % (
        L.PREFIX, name, prm.get("desc", ""), fmt(size[0]), fmt(size[1]), fmt(size[2]),
        fmt(pos[0]), fmt(pos[1]), fmt(pos[2]), col, tris)


rows_md = "\n".join(row(p) for p in L.PARTS)
paint = sum(p[5] for p in L.PARTS)
ink = sum(p[5] for p in L.PARTS if p[0] in L.HULL_PARTS)
total = paint + ink
hull_list = ", ".join(L.PREFIX + "_" + n for n in L.HULL_PARTS)

text = """# fire-station

- **Ref:** Drive `roger-fire-station-ref-sheet.webp` (id `1D54sNciS1NDKbHiwgL3c37lF2VNlxebd`, sheet `001 ROGER - FIRE STATION`); repo `concept_art/buildings/fire-station.jpg` (older 5-view art). The Drive sheet wins where they disagree. **Id:** `fire-station` (placed in the frozen layout at anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], `collide: true`, `yOffset: 0.37` in `data/game/building_overrides.json`). **File:** `models/fire-station/fire-station.glb`.
- **One line:** Old town fire station No. 2 from the Drive sheet: weathered red brick two-bay station on a concrete plinth, flat roof behind a stepped parapet, cream sectional bay door 1 and raised roll-up bay door 2 with the dusty red truck inside, cream "FIRE STATION No. 2" sign board and round red/brass fire seal, grey-green pedestrian door with brass wall lamp, alarm box and electric box, rear-west hose tower with louvred belfry, gallery railing and slate pyramid roof, east side service doors, grey diesel generator and horizontal fuel tank with surface rust, stone quoins and cornice.
- **Class:** building
- **Ink thickness:** 0.030 m
- **Size (W × D × H):** 17.2 × 11.2 × 11.6 m
- **Bounds (x, y, z):** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- **Collision box:** x -8.6..8.6, y 0..11.6, z -5.6..5.6 m

## Reference sheet (read view by view)

Sheet `001 ROGER - FIRE STATION` (1792 × 1344 webp). Sizes taken from the sheet and used here:

| Sheet panel | Sheet fact / size | Use in the model |
|---|---|---|
| 01 Front elevation (south) | width ≈ 18.4 m; ≈ 7.2 m to parapet; ≈ 11.6 m to tower top | parapet top y 7.05 (raised centre 7.20), tower apex y 11.60; width scaled to the footprint rule (below) |
| 01 Bays | two rectangular apparatus bays, bay 1 closed cream sectional door (5 columns × 5 rows, broken dark glazing row 3, painted "1" twice), bay 2 open with raised cream roll-up door and dusty red truck inside; each bay ≈ 5.0 × 4.2 m on the sheet | bay openings 5.5 × 4.3 m at x -6.30..-0.80 and 0.20..5.70, y 0.55..4.85; roll door raised to y 3.30; truck silhouette inside |
| 01 Sign and emblem | cream sign board ≈ 8.5 × 0.85 m reading "FIRE STATION" + red "No. 2"; square cream plaque above with round red/brass seal | Sign_Board 8.80 × 0.92 m at y 4.98..5.90; Emblem_Board 3.50 × 1.18 m at y 5.92..7.10 |
| 01 Right bay pier | pedestrian door (grey-green, half window, brass handle), wall lamp above, red alarm box left of door, grey electric box right of door, upper window above | Pedestrian_Door 1.10 × 2.20 m, Lamp_Front at y 3.42..3.64, Alarm_Box, Electric_Box, Win_Front_Up 0.90 × 1.20 m |
| 02 Three-quarter (SW corner) | red brick, cream stone quoins at corners, louvred hose tower at the rear corner with gallery railing and slate pyramid roof; tower reads from the street | tower at rear-west corner x -8.6..-5.6, z 2.6..5.6, shaft to y 8.60, belfry 8.90..10.20, gallery deck 10.20..10.38, rails/posts to 10.75, pyramid roof 10.75..11.60; 4 quoin strips on the front corners |
| 03 Side elevation (east) + training yard | length ≈ 16.1 m; service door + lamp near front, small vent high, two tall ground windows, grey diesel generator box, horizontal diesel tank on two saddles with surface rust, side door to bunk gear hall near rear; chain-link training yard beyond | east wall depth 9.8 m; Side_Door_E1, Lamp_E, Generator 1.05 × 1.36 × 1.70 m, Tank 1.10 × 1.05 × 2.60 m on Saddle_1/2 + Tank_Cap, Win_E1/E2 above the tank, Side_Door_E2; training yard is not part of the building (see Sheet traps) |
| 06 Palette | brick red, bay-door cream, truck red faded, concrete grey, brass | atlas hexes: #9E4A3A brick, #E2D6B8 / #D9CCAE cream, #A64B3E truck, #98968E concrete, #C29A46 brass; slate #6C7379, door #87927F, steel #8A8D89 |

Drive sheet vs repo concept art (`concept_art/buildings/fire-station.jpg`): the repo art shows a gabled/sloped roof, chimney, arched bay openings and a tall left tower. The Drive sheet shows a flat roof behind a stepped parapet, rectangular sectional and roll-up bay doors, the cream "FIRE STATION No. 2" board with round seal, a rear-west louvred hose tower with gallery and slate pyramid roof, and the east-side generator and fuel tank. The Drive sheet wins on all of these and the model follows it.

Footprint conflict: the sheet plan is 18.4 × 16.1 m, but the building must not move in the frozen layout and must stay within 10% of the old model (17.186 × 11.14 m) and the README ground footprint (16 × 12 m). The footprint rule wins: the model is 17.2 × 11.2 m (old 17.186 × 11.14: +0.08% / +0.54%; README 16 × 12: +7.5% / -6.7%). The sheet's 0.935 width scale is applied to the front layout; the 9.8 m body depth keeps the sheet's side-wall sequence (door, generator, tank, windows, door) in order with tighter spacing. Heights 7.2 m parapet and 11.6 m tower top are taken from the sheet unscaled.

## Size, grid, origin

- W × D × H: 17.2 × 11.2 × 11.6 m (header = part-table bounds = collision box = Done-when bounds).
- Footprint 17.2 × 11.2 m (bounds x ±8.6, z ±5.6): body walls 15.0 × 9.8 m at x ±7.5, z ±4.9; footprint is reached by the cornice/parapet rim and rear-west tower (x -8.6, z +5.6), the east generator/tank/steps (x +8.6) and the concrete plinth front edge (z -5.6). Roof deck y 6.55..6.75, parapet 6.80..7.05, raised centre parapet to 7.20, tower apex 11.60.
- Origin: ground centre of the footprint, front -Z (+Y up; Blender front +Y). Root node `fire-station`. Front facade faces -Z; east side +X; rear-west hose tower at -X +Z.
- **Mesh nodes (2 draws):** `FireStation_Paint`, `FireStation_ink`. Node contract: root `fire-station`, paint mesh `FireStation_Paint`, ink mesh `FireStation_ink`; preserved source names `FireStation_<Part>` for all 76 parts. The game loads `models/fire-station/fire-station.glb` through `data/game/building_overrides.json` (no per-part node names read).
- Placement unchanged: anchor (2347.6, -2595), yaw 33.9 deg, footprint [16, 12], collide true, yOffset 0.37. Model origin at ground centre (y 0) as before (old model bounds x -8.581..8.605, y 0..8.96, z -5.57..5.57).

## Parts (painted mesh `FireStation_Paint`, one atlas `mat_fire-station`, 1024 px; hull rule in Ink)
### FireStation_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
@@ROWS@@

## Ink (all hulled parts, class thickness 0.030 m)

- **Ink mesh:** `FireStation_ink`
- Solidify 0.030 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON. Class ink thickness from `models/STYLE_BLENDER.md` (building = 0.030 m).
- **Hull manifest:** 76 hull, 0 detail parts (76 rows). Hull: @@HULL@@. Detail: none.
- Hull rule: every `hull` row has min dimension ≥ 0.064 m (2 × 0.030 m ink + 0.004 m painted core); thin parts at the limit: lamp arms 0.09 m, rails 0.10 m, downspouts 0.12 m, boxes/doors/sign/emblem 0.12-0.16 m, steps 0.30 m.
- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).
- Painted material `mat_fire-station`: one 1024 px sRGB hand-painted atlas `models/fire-station/fire-station-paint.png`, 76 tiles (one per part, rectangular where the part is long: Sign_Board 512 × 96, Bay2_RollDoor 160 × 56, piers 48 × 112, doors 80 × 112); every tile has 3 hard value bands, hatching on the dark step, edge wear, chips and rust; palette from sheet 06; lettering only from the sheet's own sign art ("FIRE STATION No. 2", bay digits "1" and "2"); roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps. Atlas PIL L min ≥ 44, mean 86-130, no near-black roofs (roof tile mean ≥ 80). Ink growth cap 0.045 m, ink top clamped at 11.630 m.

## Collision and use

- Collision box: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m — matches Bounds and part-table AABB.
- Game collision: existing override footprint [16, 12], clear [76, 40], pad 1.0, collide true, `yOffset` 0.37; mesh stays inside the 17.2 × 11.2 m envelope and does not move from its placed spot.
- Player use: old town fire station landmark, T1 building, visible from the street with the hose tower reading as a route marker; front bays face the street on -Z, east side (generator, fuel tank, service doors) is the public side, training yard is not modelled.

## Sheet traps

- Drive sheet beats repo concept art: flat roof with stepped parapet (not gable/chimney), rectangular bay openings (not arched), hose tower at rear-west corner with gallery + slate pyramid roof (not a chunky left front tower), training yard and fence excluded.
- Footprint rule beats sheet plan: 18.4 × 16.1 m sheet plan would break the 10% footprint rule; model stays 17.2 × 11.2 m, unchanged placement.
- No baked apron or training yard: the sheet's front concrete apron with yellow lines and the chain-link training yard with low walls/props are ground dressing, not building geometry. The only ground parts are the concrete plinth/threshold slab within the footprint, the two east door steps, the generator pad and the tank saddles (same allowance as other rebuilt buildings' stoops/steps). No yellow line paint, no fence, no flag (sheet note: "no flag, rope frayed").
- Lettering only from the sheet's own sign art: "FIRE STATION" + red "No. 2" on the sign board and "1" / "2" on the bay doors; the emblem is a red/brass seal with no text.
- Ink at 0.030 m: every hull part is at least 0.064 m thick; thin trim is hulled at 0.09-0.16 m, not detail.
- Tower is not floating: shaft runs from ground y 0 to 8.60 through the roof; band, belfry, deck, rails/posts and pyramid roof stack in 0.02 m contact; no hidden parts (interior bay 2 room is built from separate wall/ceiling boxes, not one enclosing box).
- Interior bay 2 is a real opening with its own floor (plinth top), walls, back wall, ceiling and a dusty truck silhouette; bay 1 is closed; bay 2 roll door is raised to y 3.30 with the truck visible below.
- Near-black is banned: slate roofs stay at slate grey #545B61..#878E94, interior bay tile around #5C4E44..#93806E, ink is only the hull shell #2A1C14.

## Done when

- [ ] Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Collision box matches Bounds: x -8.6..8.6, y 0..11.6, z -5.6..5.6 m
- [ ] Budget: paint tris @@PAINT@@ / cap 6000; ink tris @@INK@@; total @@TOTAL@@ / cap 20000; draws 2 / max 3; materials 2 / max 2; atlas 1024 px; GLB < 1536 KB
- [ ] Hull manifest: 76 hull, 0 detail parts (76 rows)

## Region order (roof → doors → walls → ground)

1. Roof first: roof deck, cornices, parapets, raised centre parapet and cap, hose tower (shaft, band, belfry, gallery deck/rails/posts, slate pyramid roof) — 24 parts, 724 tris. Checked against sheet 01/02.
2. Doors next: bay 1 sectional door, bay 2 roll-up door, bay 2 interior and truck, pedestrian door, upper window, lamp, alarm box, electric box, header fixtures, sign board, emblem board, east side doors, lamps, windows, downspouts — 29 parts, 716 tris. Checked against sheet 01/03.
3. Walls: front piers and headers, east/west/rear walls, corner quoin strips — 14 parts, 1040 tris. Checked against sheet 01/02/03.
4. Ground last: concrete plinth and threshold slab, east door steps, generator pad and generator, tank saddles, fuel tank and cap — 9 parts, 264 tris. Checked against sheet 01/03.
"""
text = (text.replace("@@ROWS@@", rows_md).replace("@@HULL@@", hull_list)
        .replace("@@PAINT@@", str(paint)).replace("@@INK@@", str(ink)).replace("@@TOTAL@@", str(total)))

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(text)
print("WROTE", OUT, len(text), "chars; paint", paint, "ink", ink, "total", total)

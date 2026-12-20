# Building audit bar (new bar)

Status: docs only. Branch `audit/building-bar`, based on `feat/rogersville-skate-world` at `1144c16`.
Applies from: 19 Dec 2026. First audit under this bar: the **fire-station rebuild**.
Every building audit after the fire station uses this doc without changes. If a rule must change, change this doc in its own docs PR first.

## 0. Rulings that bind this doc

Owner (Jesce), 19 Dec 2026:

1. **The bar goes up hard.** A model that got an 8/10 before would only get a 5/10 now. An old 8 is not a pass. Score each part on the new standard. Write the must-fix list the way a 5/10 would read. Do not soften a score because a model scored well last week. No inflation.
2. **Cars are parked.** Taxi and sedan re-audits are dropped from the queue. PR #283 (trail-suv) stays open and unmerged. Its docs-only must-fix waits for the runner. Do not merge it.
3. **The fire-station rebuild is the next audit job.** The runner builds it from `roger-fire-station-ref-sheet.webp` (Drive, 1792x1344, 918,490 B). It is the first building of the old set. Its audit sets the standard for every building after it.

## 1. How a building audit runs

Do the steps in this order. Do not skip a step. Do not score before the gates are checked.

1. **Read the sheet.** Build the feature ledger (Section 3). Every feature gets an ID, a count, a size and a position.
2. **Run the hard gates** (Section 4) on the files: GLB, atlas PNG, manifest, `check_model_spec.py`, `tools/verify_rebuild.py`, `audit_model.py`, probe log.
3. **Collect the phone evidence** (Section 5): renders at 390x844 and the in-game probe. A claim without evidence cannot score 2.
4. **Walk the regions in fixed order:** roof, doors, walls, ground (Section 6). Check each region against the sheet.
5. **Score the five parts** (Section 2). Any hard-gate fail makes the gates part 0 and the verdict FAIL, whatever the total.
6. **Write the report** in the template (Section 7) with the must-fix list, the decision log, the skills used and what was not run.

## 2. Part scores at the new bar

Five parts. Two points each. Total out of 10.

| Part | What it covers |
|---|---|
| gates | Hard gates G1-G15 (Section 4) and the evidence set E1-E5 (Section 5). |
| spec | Sheet-to-model ledger (Section 3): count, size, place of every must-have feature. Conflict rules. Old node names kept. |
| style | Form language and finish: brick field, stone trim, stepped parapet, flat roof, square tower, clean 3-band paint, clean ordered hatch on the dark band only. No dirty helpers. |
| paint | Atlas craft: one 1024 atlas, value bands, hatch rule, PIL L min and mean, near-black roof rule, palette, sign art, glass rows 1:1, no baked light. |
| form | What a player sees at 390x844 in day and night: silhouette, landmark read, open bay 2, four finished sides, roof top, line-up with rebuilt buildings. |

### 2.1 Scale

- **2 = new bar.** Every 2-condition for that part is met, with evidence in the report.
- **1 = old 8/10.** This is what passed last week. It is **below** the new pass mark. It means: the part works, but gaps remain.
- **0 = fail.** A hard fail or a missing must-have.

**Anchor: old 8/10 = new 5/10 (all five parts at 1).** Old 10/10 maps to at most 8/10 unless every 2-condition in this doc is evidenced.

### 2.2 Verdict

- **PASS** = 9-10 out of 10 and **zero** must-fix items. A 9 has exactly one part at 1, and its gaps are P3 only.
- **FAIL** = 8 or lower, or any must-fix item (P1 or P2), or any hard gate at 0.
- No partial pass. No "pass with must-fix". A must-fix item is a fail.
- A part cannot score 2 if a 2-condition was not measured. "Not measured" reads as not met.

### 2.3 gates

| Score | Condition |
|---|---|
| 2 | All 15 gates measured from files, every value in the 2-band (Section 4), evidence set complete (E1-E5), no waiver needed. |
| 1 | All gates inside the contract but at the edge: draws 3 with a written waiver, or GLB 1.2-1.5 MB, or ink growth 0.036-0.045 m, or one waiver on record, or the evidence set is complete but thin (one shot taken from the wrong spot). Gaps are P3. |
| 0 | Any gate fails: materials not 2 (no waiver), draws 4+, paint > 6,000, total > 20,000, GLB >= 1.5 MB, atlas not one 1024, PIL L min < 44, mean outside 95-115, near-black roof, lettering beyond sign art, footprint out of window, baked ground pad, a side unfinished, node names missing, non-plain GLB, missing evidence. |

### 2.4 spec

| Score | Condition |
|---|---|
| 2 | Every must-have ledger row (FS-01 to FS-48, Section 3.5) is present at the **right count**, **right size** (+-0.15 m or +-10 %, larger) and **right place** (+-3 % of wall length or +-0.15 m, larger). Every sheet conflict is resolved by Section 3.3 and listed in the decision log. Every skip > 0.20 m has a waiver. Old mesh names are kept as empties. `buildingOverrides.report()` shows the row with no warning for the id. Zero P1 and zero P2 items in this part. |
| 1 | All must-have rows present at the right count and place. At most three rows off size or place, each inside 2x tolerance (P3). Or 1-2 optional rows missing (FS-21 rope). Or a row is "painted only" where the sheet shows flat art. |
| 0 | Any must-have row missing, wrong count, or off place by more than 2x tolerance. A conflict resolved against Section 3.3. A prop built into the building that breaks the footprint window. A claim with no evidence. |

### 2.5 style

| Score | Condition |
|---|---|
| 2 | Sheet form language: brick field with clean joints, stone plinth, stone lintels and sills, stone copings, stepped front parapet, flat roof (no gable, no chimney), square tower with open railed gallery, drum and pyramidal roof. Three flat value bands on every material tile. Clean ordered ink hatch lines on the dark band only. Neutral ink seams. Zero dirty helpers on any tile: no wavy hatch, blobs, wear, ellipses, grain, cracks, streaks. UV anisotropy median <= 1.2, max <= 2.0 (library-the-archive precedent: median 1.03, max 1.4). |
| 1 | Form language right, 3 bands and clean hatch in place, but UV anisotropy median <= 1.5 or max <= 3.0 (P3), or 1-2 tiles below the 3-tone rule (P3). |
| 0 | Any dirty helper on a main tile. Flat-colour faces. Gable roof or chimney kept. Anisotropy max > 3.0. |

### 2.6 paint

| Score | Condition |
|---|---|
| 2 | One 1024x1024 sRGB atlas, identical to the embedded PNG. Three value bands light/mid/dark on every material tile. Hatch only on the dark band. Flat-art tiles (sign band, shield, glass, numerals) need 3 tones and are exempt from hatch. Atlas PIL L: min >= 44 (0 px under 44) **and** mean 100.0-110.0. Near-black roof rule passed at the 2-band (G9). Palette reads as the sheet: brick red, bay-door cream, faded truck red, concrete grey, brass. Sign art "FIRE STATION No. 2" with "No. 2" in red. Shield emblem is a red Maltese cross with a round centre. Numerals "1" and "2" faded. Glass rows 1:1. No baked light, shadow or AO in the atlas. |
| 1 | Min >= 44 and mean 95.0-99.9 or 110.1-115.0, or the roof rule at the 1-band (G9), or palette drift on one tile (P3). |
| 0 | Min < 44. Mean outside 95-115. Near-black roof. A band missing. Lettering beyond sign art. Painted lighting. Atlas differs from the embedded PNG. |

### 2.7 form

| Score | Condition |
|---|---|
| 2 | At 390x844, day and night, from the street: the building reads as a fire station at one glance. The 3/4 view matches sheet 02: stepped parapet, shield block, sign band, two wide bays (each about 1/3 of the front), pedestrian door, tower above the roof. Bay 2 reads open: dark recess with the faded red truck silhouette and hose rack. All four sides finished (atlas + QA day renders; E2 side shots show only the reachable, lit sides and frozen obstructions - see G13). Roof planes visible in E3 read clean; hidden roof planes and the roof top read in the QA roof render. The 3/4 matches sheet 02 (QA 3/4 when frozen dressing blocks E4). In the line-up beside the named rebuilt buildings (Section 5.3) the tone and scale sit together. No floating part, no hole, no z-fight. |
| 1 | Reads as a fire station by day. One of: night loses the tower read or the roof read (not a G9 fail), the 3/4 lacks the landmark read, one side reads plain (P3). |
| 0 | Does not read as a fire station at phone size. Silhouette wrong (gable kept, tower missing or too low). Bay 2 closed. A side unfinished. Night unreadable. |

## 3. Sheet-to-model checks

### 3.1 Method

1. Open the sheet at full size. For each drawn feature record: panel (01 front, 02 3/4, 03 east side, 04 plan, 05 props, 06 palette), pixel box, and the panel scale.
2. Scale each axis with the panel's **own** dimension line. Record px/m for x and for y. Do not assume a square pixel scale (see 3.4).
3. Convert to metres and to a fraction of the wall: x % of wall length, height % of wall height or metres above ground.
4. Open the GLB. For each ledger row, measure the node or part bounding box in metres (x, y, z extents and centre), or the atlas tile for flat art.
5. Write both numbers in the ledger row: sheet value and model value. Write the delta.
6. Mark the row: OK, P3, or must-fix (with the rule from 3.2).

### 3.2 Tolerances and definitions

| Term | Rule |
|---|---|
| Count | Exact. +1 or -1 is **wrong count**. A mirror pair counts as 2 (e.g. 2 bay-head lamps, not 1). |
| Size | Tolerance +-0.15 m or +-10 %, whichever is larger. Outside = **wrong size** (P2). Outside 2x tolerance = **fail** (P1). Building width/depth: +-3 %. |
| Place | Tolerance +-3 % of the wall length or +-0.15 m, whichever is larger. Outside = **wrong place** (P2). Outside 2x tolerance = **fail** (P1). |
| Height | +-0.15 m above the apron. Capped by the gate windows: main parapet 6.48-7.92 m, tower top 10.44-12.76 m (sheet height lines +-10 %). |
| Missing | Not in the GLB and not in the atlas. A 3D feature shown only in paint (lamp, downspout, lintel, step) is **missing**; paint-only is allowed for flat art only (sign, shield, numerals, hatch). |
| Painted only | Flat art present in the atlas, no geometry needed. Allowed: sign band, shield, numerals, hatch, stains. Not allowed for: lamps, boxes, steps, lintels, pipes, doors, windows. |
| Wrong shape | Form differs from the sheet: gable instead of flat parapet, closed bay 2, round or wrong tower, wrong door panel count. P1. |
| Skip | Detail <= 0.20 m may be skipped with a waiver (contract skip rule). List every skip in the ledger. |
| Optional | Marked "optional" in the ledger (FS-21 rope). Missing = P3, not a must-fix. |

### 3.3 Conflict rules

Apply in this order. Record every resolution in the decision log.

1. **Gate window wins.** Footprint windows (Section 4, G11) beat the sheet, the README table and the old model. Height windows are the sheet's own height lines +-10 %; a README height row is updated to the sheet in the rebuild PR and is not a gate source.
2. **Sheet vs sheet:** hero elevation 01 > views 02 and 03 > note text. The 01 front elevation is the hero view.
3. **Sheet is silent** (no rear elevation, no roof plan): keep the old model's openings (count and place) on that wall, and finish the wall to this doc's style. Record it.
4. **Old model is not the reference.** Old-only features (gable, chimney, gable vent, narrow 3.44 m bays) are dropped. Old mesh names are kept as empties at their bbox centres (contract).
5. **Size source:** person-scale things take absolute metres (doors 2.1-2.2 m tall, window 1.0 x 1.7 m, steps, lamps, boxes). Wall-filling things take fractions of the wall (bays, sign band, shield, wall sections, parapet steps, tower footprint). Never shrink a person door below 2.1 m to fit the sheet scale.
6. **Props and interior are not built** (3.6). The wall behind a prop must be finished.
7. **Lettering:** only the sheet's own sign art on the building (G10). Sheet annotation text is never painted on the model.

### 3.4 Sheet scale for `roger-fire-station-ref-sheet.webp`

The sheet is a drawn concept sheet, not an orthographic drawing. The panels do not share one scale.

| Panel | Dimension line | Pixels | px/m |
|---|---|---|---|
| 01 front elevation | 18.4 m wide | x 335-963 | 34.1 |
| 03 east side elevation | 16.1 m wide | x 45-500 | 28.3 |
| 01/02 vertical | 7.2 m to parapet; 11.6 m to tower top | y 242-590; y 85-645 | about 48 |
| 01/02/03 vertical vs horizontal | - | - | compressed 1.1-1.7x |

Rule: take widths from the width line, heights from the height line. Never take a height from a width scale. Record px/m in the ledger.

### 3.5 Fire-station feature ledger

Sheet estimates in metres (+-0.15 m unless marked). Model target applies Section 3.3. `W` = front wall length (18.4 m on sheet; 15.47-17.60 m on the model). x is measured from the left (SW) corner of the front, in **sheet metres on the 18.4 m sheet**; the % in brackets is x / 18.4. To test the model, apply the same fraction of the model's front wall (Section 3.3 rule 5): s = (x / 18.4) x W_model, measured from the model's left (SW) corner. On this model W = 17.2 m, so s = x x 0.935 and, with the model's left corner at x = +8.6 and the front facing -Z, model x = 8.6 - s. Do not subtract sheet metres from 8.6 directly; that puts wall-filling features up to 0.7 m too far right. Heights are above the apron.

#### Front elevation (south), sheet 01 + 02

| ID | Feature | Count | Size (sheet est.) | Position | Must | Missing / wrong size / wrong place test |
|---|---|---|---|---|---|---|
| FS-01 | Front wall, brick, flat parapet | 1 | 18.4 m wide = 100 % W; parapet 7.2 m (model 6.48-7.92) | full front | must | Front face not one plane, or width outside G11 window. |
| FS-02 | Bay 1 opening + closed sectional door | 1 | opening 6.0 x 4.2 m (32.6 % W x 58 % H); door 5 cols x 5 rows; panes row 3 only (5 dark panes, broken); numeral "1" x2 (row 2 and row 4, middle col) | x 0.0-6.0 (0-33 %, corner pier <= 0.5 m); opening top 4.25 m; sill at apron | must | Door closed is right. Grid not 5 x 5, panes not in row 3, or one numeral missing = wrong shape. Left edge > 1.0 m from the corner, or door outside 5.4-6.2 m (scaled) = wrong place / wrong size. Bay sill raised > 0.15 m off the apron = wrong place. |
| FS-03 | Bay 2 opening + raised sectional door | 1 | opening 6.2 x 4.2 m (33.7 % W); door raised: lower edge 2.9 m above apron (rows 1-2 visible: panes row 1, numeral "2" row 2); dark recess 6.2 x 2.8 m min with faded red truck silhouette + hose rack | x 7.4-13.6 (40-74 %); top 4.25 m | must | Door closed or flush with bay 1 = wrong shape (P1). Lower edge off > 0.2 m = wrong size. No dark recess or no truck read = missing. |
| FS-04 | Pier between bays, brick | 1 | 1.5 m (8 % W) | x 6.0-7.4 (33-40 %) | must | Pier < 1.0 m or > 2.0 m (on 17 m build, scaled) = wrong size. |
| FS-05 | Right wall section (door, window, boxes) | 1 | 4.8 m (26 % W) | x 13.6-18.4 (74-100 %) | must | Section narrower than 4.0 m (scaled) = wrong size. |
| FS-06 | Bay head lintels, stone/cream | 2 | 0.30 h x (opening + 0.4) w | over each bay head, 4.25-4.55 m | must | Missing lintel or flat paint only (no depth) = missing. |
| FS-07 | Bay head lamps, hooded | 2 | 0.25 dia | 1 per head, centred, at 4.25-4.5 m | must | Count != 2 = wrong count. Paint-only = missing. |
| FS-08 | Sign band "FIRE STATION No. 2" | 1 | 10.85 x 0.90 m (59 % W) | x 1.3-12.2 (7-66 %), 4.95-5.85 m | must | Wrong text ("No.2" colour, spacing, order), band off > 0.3 m or < 9.5 m wide (scaled), or missing = wrong size/shape. Text other than sheet wording = G10 fail. |
| FS-09 | Shield panel (cream panel, red Maltese cross, round centre) | 1 | 4.1 x 1.6 m (22 % W) | x 4.5-8.7 (24.5-47.3 %), y 5.88-7.49 m on centre block | must | Missing, or emblem not a Maltese cross with round centre, or letters added = wrong shape / G10. |
| FS-10 | Stepped parapet: SW corner pier | 1 | 2.9-3.0 m wide (17 % W), top 7.25 m | x 0-3.1 (0-17 %) | must | Flat parapet (no step) = wrong shape. |
| FS-11 | Stepped parapet: centre raised block | 1 | 6.2-6.3 m wide, top 7.9 m (0.6-0.7 above main); stone coping | x 3.0-9.2 (16.3-50.0 %) | must | Block missing or not above main parapet = wrong shape. Model max Y > tower top or parapet top outside 6.48-7.92 m = G11 fail. |
| FS-12 | Stepped parapet: right step + SE corner pier | 2 | step 0.9 m wide top 7.6 m; SE pier 1.4 m wide top 7.35 m | step x 13.5-14.4 (73-78.5 %); pier x 17.0-18.4 (92.5-100 %) | must | SE pier missing or lower than adjacent wall = wrong shape (P2). |
| FS-13 | Pedestrian door, double leaf, green-grey, glazed upper half, original hardware | 1 | 1.85 x 2.2 m (two 0.9 leaves); stone lintel 0.25 h | x 15.3-17.15 (83.2-93.2 %); sill +0.3 m | must | Single leaf, no glazing, wrong colour, or no handles = wrong shape. Off > 0.2 m = wrong place. |
| FS-14 | Pedestrian door steps, concrete | 2 | 1.2 w x 0.30 d x 0.15 h each | at door threshold | must | Missing steps (door floats) = missing. |
| FS-15 | Upper window, dark glazing, stone lintel + sill | 1 | 1.5 x 1.85 m incl. lintel and sill (glass 1.2 x 1.25) | x 15.0-16.5 (81.5-89.7 %), 4.45-6.30 m | must | Missing or off > 0.2 m = wrong place. |
| FS-16 | Gooseneck wall lamp + conduit + junction box | 1 | shade 0.4 dia; conduit 0.05 | centre x 15.8 (86 %), 3.4 m; box at x 14.7, 2.4 m | must | Missing, or paint-only = missing. |
| FS-17 | Red fire-alarm box (round gong) | 1 | 0.9 x 0.7 m | x 14.3-15.2 (78-83 %), 0.9-1.6 m | must | Missing, wrong colour (not red), or off > 0.2 m = wrong place. |
| FS-18 | Black mailbox/box | 1 | 0.55 x 0.45 m | x 17.3-18.0 (94-98 %), 1.0-1.45 m | must | Missing = P2. |
| FS-19 | Apron painted lines, weeds | - | - | front apron, outside footprint | not built | No ground pad (G12). Lines inside the footprint only if any. |

#### Roof and tower, sheet 02 + notes

| ID | Feature | Count | Size (sheet est.) | Position | Must | Missing / wrong size / wrong place test |
|---|---|---|---|---|---|---|
| FS-20 | Flat roof, no gable, no chimney, no flag | 1 | roof top inside parapet; no flag | full top | must | Gable, chimney, gable vent or flag present = wrong shape (P1). Near-black roof = G9 fail. |
| FS-21 | Frayed rope, hanging from roof edge | 1 | dia about 0.04 m, drop 1.0-1.5 m | front or west edge near the corner | optional | Missing = P3. |
| FS-22 | Hose tower shaft, square, brick | 1 | 2.6 x 2.6 m footprint (14 % W); shaft to 79 % of tower top | rear-left (NW) corner | must | Tower not square, footprint < 2.0 or > 3.2 m, or not at NW corner = wrong shape/place. Tower top outside 10.44-12.76 m = G11 fail. |
| FS-23 | Tower louver vents, louvered slats | 2 | 0.8-0.9 w x 0.9-1.1 h; 6 slats each | south face + west face, just under the gallery band, y 8.2-9.2 m (70-79 % of tower top) | must | Count != 2, slats painted as a flat rectangle, or vents at wrong face = wrong count / shape. |
| FS-24 | Tower gallery: open railed platform | 1 | floor slab/coping 0.25 h; pipe railing 1.0 h, 4 posts per side + top rail + mid rail | floor at 78-79 % of tower top (9.1 m); railing top = floor + 1.0 m (about 88 %) | must | Closed box or no railing = wrong shape. |
| FS-25 | Tower drum/tank | 1 | cylinder dia 1.7 x 1.6 h, hoops | centre of gallery | must | Missing = P2. |
| FS-26 | Tower roof: pyramidal/hip metal roof, overhang, finial | 1 | eaves 2.8 x 2.8 m; fascia 0.35; finial rod + ball | eaves at 90 % of tower top, apex = tower top | must | Flat cap instead of pyramid, no overhang, no finial = wrong shape. Apex outside 10.44-12.76 m = G11 fail. |
| FS-27 | Tower shaft small openings (west face) | 2 | vent 0.4 x 0.5 m at about 4.2 m; hatch 0.6 x 0.8 m dark at 2.6-3.4 m | west face | must | Both missing = P2. |
| FS-28 | Tower stone bands | 2 | 0.25 h, 0.10 proud | at about 6.2 m and under gallery (8.3 m sheet) | must | Missing = P3. |

#### East side elevation (sheet 03), x from the SE (left) corner

| ID | Feature | Count | Size (sheet est.) | Position | Must | Missing / wrong size / wrong place test |
|---|---|---|---|---|---|---|
| FS-29 | Downspout 1 + hopper head + shoe | 1 | hopper 0.4 w; pipe 0.09 dia | SE corner, x 0.1 m | must | Missing hoop or pipe, or paint-only = missing. |
| FS-30 | Wall lamp 1 (gooseneck), above door 1 | 1 | shade 0.35 | 1.5 m from SE corner, 2.6 m | must | Missing = P2. |
| FS-31 | Door 1, "to bunk gear hall": green-grey, glazed upper half, stone lintel | 1 | 1.0 x 2.1 m | 1.0-2.1 m (6-13 %) | must | Missing, wrong colour, no glazing = wrong shape. |
| FS-32 | Door 1 concrete steps | 2 | 1.2 w x 0.3 d x 0.15 h | at sill | must | Missing = missing. |
| FS-33 | Louver vent high on wall | 1 | 0.5 x 0.6 m | about 2.7 m (17 %), 4.6-5.2 m | must | Missing = P2. |
| FS-34 | Tall sash window 1, stone lintel + sill | 1 | 1.0 x 1.7 m | 6.3-7.3 m (39-45 %), sill 1.4 m | must | Count = 2 total on east; missing or wrong type = wrong shape. |
| FS-35 | Tall sash window 2, stone lintel + sill | 1 | 1.0 x 1.7 m | 9.0-10.0 m (56-62 %), sill 1.4 m | must | As FS-34. |
| FS-36 | Door 2, plain grey, stone lintel + steps | 1 | 1.0 x 2.1 m; 2 steps | 12.6-13.6 m (78-85 %); lamp above at 2.6 m | must | Missing door 2 (old model had 1 east door only) = P1. |
| FS-37 | Downspout 2 + hopper + shoe | 1 | as FS-29 | NE corner, x 16.0 m | must | Missing = P2. |
| FS-38 | Generator (diesel, silent) on pad | 1 | 1.8 x 1.3 x 0.9 m | against wall, about 3.2-5.0 m | optional | Not required (scene prop). Allowed as fixed kit only if it stays inside the footprint rect (G11) and the wall behind is finished. If it would push W or D out of the window, leave it out. |
| FS-39 | Fuel tank (diesel, capped, rust) on 2 saddles | 1 | 2.6 long x 1.0 dia | against wall, about 6.0-8.6 m | optional | As FS-38. The 2 windows above must be right whether or not the tank is built. |
| FS-40 | Training yard: chain-link fence, scaffold tower, low walls, props, pole, hydrant | - | fence about 2.0-2.2 m; scaffold about 6 m | east of the building | not built | Separate level asset. Hydrant and pole are scene props. |

#### West side and back (sheet 02; back from old model by 3.3 rule 3)

| ID | Feature | Count | Size (sheet est.) | Position | Must | Missing / wrong size / wrong place test |
|---|---|---|---|---|---|---|
| FS-41 | West tall sash windows, stone lintel + sill | 2 | 1.0 x 1.7 m | front half of west wall: about 3.5-4.5 and 6.5-7.5 m from SW corner (+-0.3 m, view is foreshortened) | must | Count != 2 or wrong window type = wrong count/shape. |
| FS-42 | West small high window | 1 | 0.55 x 0.65 m | about 3 m from tower, 4.2-4.85 m | must | Missing = P2. |
| FS-43 | West rear door, dark/plain, stone lintel | 1 | 1.0 x 2.1 m | next to tower, about 10.5-11.5 m from SW corner | must | Missing = P2. Old model had no west door. |
| FS-44 | Back (north) wall openings: 1 door + 2 windows | 3 | door 1.0 x 2.1 m; windows 0.74 x 0.84 m (old model) | old model places: door x -4.10 to -3.10; windows x 2.93-3.67 and -0.97 to -0.23 | must | Sheet is silent. Keep old count and place (3.3 rule 3). Back wall bare or unfinished = G13 fail. |
| FS-45 | Stone plinth (base course) | 1 run | 0.5 h, 0.10 proud | all four sides except bay openings | must | Missing on any side = P2. |
| FS-46 | Stone copings on all parapets | 1 run | 0.25 h x 0.35 d | all parapet tops incl. tower gallery slab | must | Missing = P2. |
| FS-47 | Corner quoins / staining (paint) | 4 corners | subtle tone shift | corners | P3 | Allowed in atlas only. No blobs or streaks. |
| FS-48 | Ground contact: base at y 0, steps on the ground, no apron/road/weeds baked | 1 | - | full footprint | must | Any geometry outside the footprint rect = G12 fail. Floating part (gap > 0.02 m) = fail. |

#### Counts to check at a glance

2 bay doors (1 closed, 1 raised) - 5 person doors (front double, east 2, west 1, back 1) - 8 windows (front upper 1, east tall 2, west tall 2, west small 1, back 2) - 1 wall louver - 2 bay-head lamps + 3 gooseneck lamps - 2 downspouts with hoppers - 1 alarm box - 1 mailbox - 1 sign band - 1 Maltese-cross emblem - 3 numerals ("1" x2, "2" x1) - 1 tower (2 top louvers, 2 small openings, gallery, drum, roof, finial) - stone plinth and copings on all sides.

### 3.6 Sheet elements that are not in the building model

| Sheet element | Where | Why not built |
|---|---|---|
| Generator | East wall | Scene prop, optional kit (FS-38). Allowed only inside the footprint rect; the old model has none. |
| Fuel tank on saddles | East wall | Scene prop, optional kit (FS-39). Same rule. |
| Hydrant, utility pole, skateboard, helmet, turnout coat, boots, hose, axe, extinguisher | 02, 05 | Prop studies / scene props. |
| Training yard fence, scaffold tower, low walls | 03 | Separate level asset. |
| Truck | 01, 04 | Interior. Read from the street as a painted silhouette in the bay 2 recess (FS-03). |
| Interior cutaway: bays, hose rack, lockers, pole drop, office, kitchen, bunk room | 04 | Interior shell only. Only the bay 2 recess is modelled, with the hose rack read. |
| Concrete apron, painted lines, weeds | 01, 02, 03 | Ground belongs to the level. No baked ground pad (G12). |
| Sheet notes, titles, dimensions, callouts | all | Annotation. Never lettering on the model (G10). |

### 3.7 Fire-station sheet traps (record each resolution in the decision log)

| ID | Trap | Resolution |
|---|---|---|
| T1 | Sheet is 18.4 x 16.1 m with 7.2 m parapet and 11.6 m tower. README says 16 x 12 m, height 5.5 m, tower 9.0 m. Old model is 17.186 x 11.14 x 8.96 m. Panels are not to uniform scale. | Footprint windows win: W 15.47-17.60, D 10.80-12.25. Heights are the sheet's own height lines +-10 %: parapet 6.48-7.92 m, tower top 10.44-12.76 m (the old README row 5.5/9.0 was not a sheet number). Keep sheet fractions and person-scale sizes. Record px/m per panel (3.4). |
| T2 | View 01 shows bay 2 raised and open with the truck inside. View 02 shows both bays closed. | 01 wins: bay 2 raised (FS-03). |
| T3 | View 01 bay 1: 5 cols x 5 rows, panes in row 3, numeral "1" twice. Note text and view 02: 4x4, one pane row, one numeral. | 01 wins: 5 x 5, panes row 3, "1" twice; bay 2 shows rows 1-2 with "2". |
| T4 | Old model has a gable roof (ridge 6.55 m), chimney and gable vent. Sheet has a flat roof, stepped parapet, no chimney, no gable vent. | Sheet wins. Old names (Roof_L, Roof_R, Roof_Ridge, Chimney_*, Vent_*, ...) stay as empties. |
| T5 | Old model has 1 east door and 2 east windows. Sheet east has 2 doors, 2 windows, 1 louver, 2 downspouts. Sheet west has 2 tall + 1 small window + 1 rear door (old had 2 west windows). | Sheet wins. |
| T6 | Sheet bays are 6.0-6.2 m wide (about 1/3 W each). Old bays are 3.44 m. | Sheet fractions win: bay 1 32.6 % W, bay 2 33.7 % W (scaled to built W). |
| T7 | Old tower is a closed shaft 2.2 x 2.2 m to 8.20 m + cap + low roof (8.96 m). Sheet tower has an open railed gallery, drum and pyramidal roof at 11.6 m. | Sheet form wins. Tower top window 10.44-12.76 m (sheet 11.6 m +-10 %); scale tower features as % of tower top (FS-22 to FS-28). |
| T8 | No rear elevation on the sheet. | Keep old back door + 2 back windows. Finish the wall (FS-44, G13). |
| T9 | No roof plan on the sheet. | Flat roof top, mid-tone per G9, copings, tower. No flag ("flat roof, no flag"). |
| T10 | Scale props (skateboard, rope, hydrant) and notes on the sheet. | Not lettering. Props not built; rope optional (FS-21). |

### 3.8 Old fire-station baseline (for the delta table)

`models/fire-station/fire-station.glb`: 349,856 B, SHA-256 `81ac2e093ec7e22c...`, 156 nodes (155 meshes + root), 10 materials (`FireStation_*`), 155 draws, 4,964 tris, no textures, flat colours. Bounds x -8.581..8.605 (W 17.186), y 0..8.96, z +-5.57 (D 11.14), centre x 0.012, z 0.000. Key boxes: bay curtains 3.44 w x 2.98 h (x +-2.08..5.52); pedestrian (back) door 1.00 x 2.10; side door 1.02 x 2.10 at z -2.71..-1.69; east windows 0.06 x 1.14 x 0.86; back windows 0.74 x 0.84; roof ridge 6.55; tower shaft 2.20 x 2.20 to 8.20, roof top 8.96; chimney 0.62 x 0.62 to 7.31; downspouts front (x -7.01..-6.88) and back (x 7.08..7.21); plaque shield x +-0.46, y 4.27..5.24; gable vent x +-0.53, y 5.32..6.12.
Placement row (`data/game/building_overrides.json`): `{"id":"fire-station","name":"Fire station","anchor":[2347.6,-2595.0],"yaw":33.9,"footprint":[16,12],"clear":[76,40],"pad":1.0,"old":"osm/way/642668780","collide":true,"yOffset":0.37}`. README table: footprint 16 x 12, height 5.5, hose tower 9.0, anchor (2347.6, -2595), yaw 33.9 deg. Manifest: `models/manifest.json` line 227. No `models/specs/fire-station.md` exists yet.

## 4. Hard gates (building class)

Any value outside the window = gates part 0 and verdict FAIL. No averaging. The 2-band is the new bar. The 1-band is the contract edge.

| # | Gate | 2-band (new bar) | 0 = fail when | How measured |
|---|---|---|---|---|
| G1 | Materials | exactly 2 (one `<Prefix>_Paint`, one merged `<Prefix>_ink`) | 3+ without a written waiver | `check_model_spec.py`, GLB JSON, probe log |
| G2 | Draws | 2 (paint mesh + ink mesh) | 4+, or 3 without a written waiver | GLB primitive count |
| G3 | Ink | colour `#2A1C14` (42,28,20), Solidify 0.030 m inward, growth <= 0.035 m, 0 hull violations, coverage <= 0.085 m, backface culling on, no `COLOR_0`, roughness 1.0, metallic 0, specular 0 | growth > 0.045 m (hard cap), wrong colour, culling off, `COLOR_0` present, hull fail | ink mesh measure, hull manifest, probe log |
| G4 | Paint tris | 3,000-5,500 (floor 2,500, cap 6,000) | < 2,500 or > 6,000 | `check_model_spec.py` / GLB count |
| G5 | Total tris | <= 16,000 (cap 20,000) | > 20,000 | GLB count. Note: `audit_model.py` still uses an old 15,000 hard cap; if it trips, cite this gate and fix the tool in the same PR. |
| G6 | GLB size | < 1.2 MB (1,228,800 B) | >= 1.5 MB (1,572,864 B / 1,536 KB), or non-plain GLB (Draco/meshopt) | file size, GLB header |
| G7 | Atlas | one 1024x1024 sRGB PNG, identical to the embedded image; 3 flat value bands (light/mid/dark) on every material tile; clean ordered ink hatch on the dark band only; flat-art tiles 3 tones, no hatch; zero dirty helpers | not one 1024 atlas, dirty helper on a main tile (wavy hatch, blobs, wear, ellipses, grain, cracks, streaks), broad tile with < 3 tones. 1-2 tiles below 3 tones = P3; 3+ tiles = P2 and the part cannot score 2. "Broad tile" = a wall, roof, door or ground field tile (>= 96 px side or a full field); a 48 px step/pad tile with < 3 tones is a P2 gap, not a gate fail | atlas PNG inspect + compare against embedded |
| G8 | Atlas PIL L | min >= 44 (0 px under 44) **and** mean 100.0-110.0 | min < 44 (any px), or mean outside 95.0-115.0 | Python PIL `convert('L')` histogram on the atlas PNG. Rec.709 mean and min recorded, not gated. |
| G9 | Near-black roof | roof tile PIL L min >= 60, mean >= 95; Night preset no-lift roof-plane median >= 22 with >= 55 % of roof pixels > 18 | roof tile min < 50 or mean < 85, or night median < 20, or < 50 % above 18 | atlas roof tile histogram + pixel mask of the visible roof plane in the E3 night roof shot (log the mask rect). Roof tile min >= 60 needs a hatch ink at L >= 60 on the roof tile; global INK hatch (L 50) on the other tiles caps those at 50, inside G8 (min >= 44). Precedent: bank Roof tile 62/194/133.1; fixed plane night median 22.1, 61.9 % > 18; old base-house failed at 5.0, 23.8 % > 18. |
| G10 | Lettering | only the original sign art: "FIRE STATION No. 2", numerals "1" and "2", shield emblem without added letters | any other letter or digit on any side or on the roof | atlas + E1-E3 shots + QA views |
| G11 | Footprint and bounds | W 15.47-17.60 m, D 10.80-12.25 m (old model +-10 % and README footprint +-10 %); heights from the sheet's own height lines +-10 %: main parapet top 6.48-7.92 m (sheet 7.2 m; raised steps may rise to the model max Y, which stays <= tower top); tower top 10.44-12.76 m (sheet 11.6 m); origin centre x/z +-0.002, min y 0 +-0.002. A README height row is not a gate source: the rebuild PR updates it to the sheet, and the audit checks it against the measured model. | outside any window or off origin | paint bounds, GLB accessor min/max |
| G12 | No baked ground pads | no terrain, road, sidewalk, apron or grass outside the footprint rect; weeds/tufts only on the building or inside the rect; skips <= 0.20 m; hull part min dim >= 0.064 m; gap <= 0.020 m | any ground geometry outside the rect (paint bounds) | paint bounds, hull manifest, gap check |
| G13 | Four sides finished | every side has brick, stone plinth, stone coping and ink; no bare, empty or placeholder face | any side bare or unfinished | atlas + QA day side renders finish all four sides; E2 shots record the reachable/lit sides and any frozen obstruction. Fixed page presets leave the north/back face unlit at Noon and Night (west unlit at Noon, east at Night); a dark shadow-side shot is a page-lighting note, not a G13 fail. |
| G14 | Node names and manifest | all 155 old mesh names kept as empties at bbox centres (or a documented mapping); `models/manifest.json` entry has the new bytes (the manifest stores id/file/bytes only; SHA is checked by the probe log and the README row); `buildingOverrides.report()` lists the row with no warning | a name missing, manifest stale, or a warning for the id | manifest, probe log |
| G15 | Sheet ledger | every must-have row FS-01..FS-48 at count/size/place (Section 3.2); every conflict resolved by 3.3 and logged | any must-have row missing, wrong count, or off by > 2x tolerance | ledger table (Section 3.5) with sheet and model values |

### 4.1 Atlas PIL L reference (measured on repo atlases)

Buildings that set the bar (pass the min 44 floor and sit in 100-110): bank-the-vault 107.14, town-hall 107.10, library-the-archive 105.55, storage-units-the-lockers 101.55, country-church 104.46.
Below the bar and not setting it: redrock 93.34, school-gym 89.97, sports-complex 95.72, survivor-camp 86.25 (these fail the 44 floor). Base-house reskin 144 = outlier, excluded.

### 4.2 Hatching rule (pinned)

Clean ordered ink hatch lines on the dark value band only. Allowed on roof, wall, door and ground material tiles. Not allowed anywhere: random or wavy hatch, blobs, wear patches, ellipses, grain, cracks, streaks. The bank-the-vault roof audit failed those and passed clean 3-band + crisp marks. The library, storage and gym fix rounds removed them. Flat-feature tiles (sign art, glass, plates) are exempt from hatch but need 3 tones.

## 5. Phone evidence (390x844)

All renders are 390x844 portrait PNG. Put them in `renders/<id>/` with these names. Day = Noon preset (exposure 0.94). Night = Night preset, no lift (the game preset from `web/visual_grade.js`: exposure 0.97 on base 2be9b1f; 0.86 on older bases). Use the real `/index.html` for probe shots. Renders from a standalone viewer must use the same lights and presets as the game.

**Evidence ruling (20 Dec 2026, option 2):** the probe may **not** hide, cull, or exclude world-dressing props for a shot. Every probe shot shows what a player sees at a real lot point, including frozen trees, poles, signs, terrain and lot edges. The camera arms below are reachable at the portrait 390x844 field of view (hFOV 34.7 deg; 2 tan 17.35 deg = 0.625; `K = 1.60`) and state what each shot proves and cannot prove. If frozen dressing blocks the target, keep the camera on the arm and show the obstruction; the log names the blocking axis and distance. Model finish, hidden roof planes and the sheet 3/4 form then come from QA day renders and the atlas under G13/G7/G9. No shot is asked for that cannot exist.

### 5.1 Exact camera arms for every building (building class)

Resolve every camera from that building's placement row (`anchor`, `yaw` in `data/game/building_overrides.json`) and measured paint bounds and wall planes. Log every parameter and every resolved position in `probe_<id>.log`. No fixed world coordinates apply across buildings.

Terms (probe world = `rootWorldThree` frame: X east, Y up, Z = -map north):
- `C` = placement anchor on the ground (`rootWorldThree`), `g` = its ground Y.
- `f` = horizontal unit vector from the building to the street/front (probe `frontThree`). `l` = horizontal unit vector to the viewer's left when facing the front from outside = `f x up`; `r = -l` (viewer's right). Town hall: `C = (2318, -12.302, 2554)`, `f = (-1,0,0)`, `l = (0,0,-1)`, `r = (0,0,1)`.
- `e = 1.60 m` eye height; `K = 1.60`.
- `W` = overall width along the front face including roof eaves/cornice; `D` = overall depth including portico/steps/stoop; `Ww` = front/back wall width; `Dw` = side wall length front to back; `he` = eave/wall-top height; `H` = overall top/apex height above ground.
- `Lf` = distance from `C` along `f` to the front roof eave plane; `Lp` = distance from `C` along `f` to the frontmost step/porch plane; `Lw` = distance from `C` along `f` to the front wall plane; `Lb` = distance from `C` along `-f` to the back wall plane.
- Wall-centre offset `c_w = (Lw - Lb) / 2` along `f`; wall centre `Wc = C + f*c_w`; side wall planes at `Wc + l * (Ww/2)` and `Wc + r * (Ww/2)`.
- Distances are horizontal. Angle down is positive down; negative is up.

| Shot / files | Position (probe world) | Look | Eye / camera height | Horizontal distance | Angle down | Must show | May not show / cannot prove | Gate satisfied |
|---|---|---|---|---|---|---|---|---|
| **E1 street** `<id>_{day,night}_street_390x844.png` | `C + f*(Lf + K*W)`, y=`g+e` | `C` at `g+H/2` | eye 1.60 m | `Lf+K*W` from anchor; `K*W = 1.60W` off front eave | `-atan((H/2-e)/(Lf+K*W))` (up) | full front width edge-to-edge; entry, windows, sign/clock, columns; HUD; night base line | hidden dressing; side or roof proof | **E1**; G10 front; form street read; ground check 5 |
| **E1-close** `<id>_{day,night}_front_close_390x844.png` | `C + f*(Lp + 2.50)`, y=`g+e` | `C + f*Lw` at `g+he/2` | eye 1.60 m | `Lp+2.50` from anchor; **2.50 m off frontmost step/porch**; `Lp+2.50-Lw` to wall | `-atan((he/2-e)/(Lp+2.50-Lw))` (up) | entry door, surround, transom, hardware, threshold, wall detail | full front width; roof; hidden dressing | **E1 extra**; TH door/detail |
| **E2 left** `<id>_{day,night}_left_390x844.png` | `Wc + l*(Ww/2 + K*Dw)`, y=`g+e` | `Wc + l*(Ww/2)` at `g+he/2` | eye 1.60 m | `K*Dw = 1.60Dw` off left wall; `sqrt(c_w^2+(Ww/2+K*Dw)^2)` from anchor | `-atan((he/2-e)/(K*Dw))` (up) | full wall length `Dw` from the reachable lot point, or the frozen obstruction in frame named in log | hidden dressing; QA/ortho as probe; silent crop of wall | **E2**; G13 obstruction/lit-side record |
| **E2 right** `<id>_{day,night}_right_390x844.png` | `Wc + r*(Ww/2 + K*Dw)`, y=`g+e` | `Wc + r*(Ww/2)` at `g+he/2` | eye 1.60 m | same as left, right wall | same as left | same as left on right wall | same as left | **E2**; G13 |
| **E2 back** `<id>_{day,night}_back_390x844.png` | `C - f*(Lb + K*W)`, y=`g+e` | `C - f*Lb` at `g+he/2` | eye 1.60 m | `K*W = 1.60W` off back wall; `Lb+K*W` from anchor | `-atan((he/2-e)/(K*W))` (up) | full back wall and roof width from reachable yard point, or frozen obstruction in frame named in log | hidden dressing; silent crop; back-wall finish when unlit or blocked | **E2**; G13 |
| **E3 roof** `<id>_{day,night}_roof_390x844.png` | rear-right: `C - f*(1.90W/1.414) + r*(1.90W/1.414)`, y=`g+H+2.60`; rear-left mirror uses `l` | `C` at `g+0.75H` | camera 11.4 m for town hall (`H+2.60`), not eye height | `R3 = 1.90W` from anchor on a 45 deg rear corner diagonal | `atan((H+2.60-0.75H)/(1.90W))` (down) | full roof span, roof planes facing that rear corner, ridge, all attachments on visible planes, eave/wall joint; enough visible roof for G9 night mask | hidden dressing; front/far slope or far-side attachments; claiming all roof surfaces | **E3**; G9 night visible plane; roof clean (visible planes) |
| **E4 3/4** `<id>_{day,night}_34_390x844.png` | `C + f*R4*cos30 + l*R4*sin30`, y=`g+e`, `R4 = 1.60*(W*cos30 + D*sin30)` | `C` at `g+H/2` | eye 1.60 m | `R4` from anchor; front-left (SW) 30 deg off front axis | `-atan((H/2-e)/R4)` (up) | SW corner approach at eye level: front, left side, roof mass/portico/gable as the frozen lot allows; if a tree blocks, frame shows it and log says so | hidden dressing; claiming blocked front/side silhouette; QA as probe | **E4**; form 3/4 (QA 3/4 if blocked) |
| **E5 line-up** `<id>_{day,night}_lineup_390x844.png` | lineup scene camera; one camera and one distance for every named building; log pos/look/height/distance/angle/fov | lineup scene look | as logged | same for all named buildings; one 390x844 frame | as logged | one camera and one distance for every named building; every named building fully in frame and unobstructed; no building's box overlapping another building's box; the audit target itself >= 120 px wide; every box logged with camera position, look, height, distance, angle, fov, presets and weather, day and night; lights match the game sky (day about [-40, 78, -85]; night about [42, 60, 78], sky 0x0c1826) | hiding, omitting or cropping a named building; closer substitute; clipping or overlapping box | **E5**; scale/tone line-up; gate text in Section 5.3 |
| **E6 probe** `probe_<id>.py`, `probe_<id>.log` | not a shot; log resolved `C, f, l, W, D, Ww, Dw, he, H, Lf, Lp, Lw, Lb` and each shot's pos/look/eye/height/distance/angle/preset | - | - | - | - | every field in Section 5.4; obstruction entries for blocked arms | hiding/excluding props; missing camera or obstruction fields | **E6** |

### 5.2 Worked exact camera set: town-hall (C = (2318, -12.302, 2554), yaw 90)

Parameters measured on PR #325 head `654e6513`: `f=(-1,0,0)`, `l=(0,0,-1)`, `W=20.10`, `D=14.40`, `Ww=19.20`, `Dw=9.70`, `he=5.60`, `H=8.80`, `Lf=3.85`, `Lp=7.20`, `Lw=3.15`, `Lb=6.55`; roof pitch 30.3 deg front / 30.5 deg back. This reproduces the accepted E1 camera (2281.99 ~ 2282.00), the 2.5 m extra (2308.30) and the 205 x 102 px line-up.

| Shot | Position | Look | Eye / camera height | Horizontal distance | Angle down |
|---|---|---|---|---|---|
| E1 street | (2281.99, -10.702, 2554.00) | (2318.00, -7.902, 2554.00) | eye 1.60 m | 36.01 m from anchor; 32.16 m off front eave; frame 20.10 m | -4.45 deg (4.45 up) |
| E1-close | (2308.30, -10.702, 2554.00) | (2314.85, -9.502, 2554.00) | eye 1.60 m | 9.70 m from anchor; 2.50 m off frontmost stair/porch; 6.55 m to wall | -10.38 deg (10.38 up) |
| E2 left | (2319.70, -10.702, 2528.88) | (2319.70, -9.502, 2544.40) | eye 1.60 m | 15.52 m off wall; 25.18 m from anchor; frame 9.70 m | -4.42 deg (4.42 up) |
| E2 right | (2319.70, -10.702, 2579.12) | (2319.70, -9.502, 2563.60) | eye 1.60 m | 15.52 m off wall; 25.18 m from anchor; frame 9.70 m | -4.42 deg (4.42 up) |
| E2 back | (2356.71, -10.702, 2554.00) | (2324.55, -9.502, 2554.00) | eye 1.60 m | 32.16 m off wall; 38.71 m from anchor; frame 20.10 m | -2.14 deg (2.14 up) |
| E3 roof | (2345.00, -0.902, 2581.00); mirror (2345.00, -0.902, 2527.00) | (2318.00, -5.702, 2554.00) | camera 11.40 m above ground | 38.19 m from anchor; frame 23.86 m; roof projection 21.67 m | +7.16 deg (down) |
| E4 3/4 | (2283.90, -10.702, 2534.31) | (2318.00, -7.902, 2554.00) | eye 1.60 m | 39.37 m from anchor; frame 24.60 m; box projection 24.61 m | -4.07 deg (4.07 up) |

**E5 line-up (town hall):** the line-up uses the line-up scene (`renders/town-hall/lineup.html`), not the world cameras above. Under the owner ruling in Section 5.3, the 120 x 100 px size gate applies to the town hall only; the three companions must sit at one camera and one distance with every named building fully in frame and unobstructed, no building's box overlapping another building's box, and every box logged with camera position, look, height, distance, angle, fov, presets and weather, day and night. Lights match the game sky: day about `[-40, 78, -85]`; night about `[42, 60, 78]`, sky `0x0c1826`.

### 5.3 Line-up (E5)

`<id>_lineup_day_390x844.png` and `<id>_lineup_night_390x844.png`: the building beside the rebuilt buildings named for that audit, at the same camera distance, in one frame. Name every building id and record each atlas mean. Default pair: `storage-units-the-lockers` (plain box, tone match, atlas 101.55) and `library-the-archive` (civic, height match, atlas 105.55); the town-hall ledger names three companions (`fire-station`, `library-the-archive`, `storage-units-the-lockers`), so all four buildings must show there.

**Owner ruling (20 Dec 2026) — E5 line-up gate (standing clause):** the 390x844 120 x 100 px size gate applies to the audit target's own evidence shots only. It never applies to the other named buildings in the line-up, because in one frame the numbers contradict each other: the town hall at 20.16 m wide needs 32.3 m or more of camera distance to fit inside 390 px, storage at 4.63 m tall needs 28.9 m or closer to reach 100 px tall, and four buildings at 120 px wide would need 480 px of frame that does not exist. The line-up exists to compare scale, tone and palette, so its gate is: one camera and one distance for every named building; every named building fully in frame and unobstructed; no building's box overlapping another building's box; the audit target itself at least 120 px wide; and every box logged with the camera position, look, height, distance, angle, fov, presets and weather, day and night. The line-up lights must match the game's sky: day about `[-40, 78, -85]`, night about `[42, 60, 78]` with sky `0x0c1826`. A clipped or overlapping building is a real fail under this clause; a small companion building is not. A 3/4 elevated line-up may be added, not substituted.

### 5.4 In-game probe (E6)

Files: `renders/<id>/probe_<id>.py` and `renders/<id>/probe_<id>.log`.

Setup: real `/index.html`, viewport 390x844. Building in place in the frozen layout: placement read from `data/game/building_overrides.json` with **no edits** to anchor, yaw, footprint, clear, pad or old. The probe may not hide, cull, or exclude world-dressing props; use the Section 5.1 arms.

The log must record:

- `buildingOverrides.report()`: active entry for the id (name, anchor, yaw, footprint, clear, pad, old, collide, modelSize), the inactive list, warnings (must show **none** for the id), removedBy (map cut stats), colliders, modelsInScene.
- `window.__rsw.modelSources['building.<id>'] === 'new:<id>'`.
- Fetched GLB URL, byte count and SHA-256 equal the local GLB and the manifest bytes.
- `errors: []` (console and page errors).
- HUD visible in the probe shots.
- Resolved camera parameters (`C, f, l, W, D, Ww, Dw, he, H, Lf, Lp, Lw, Lb, R4, R3`) and, for every shot, position, look, eye/camera height, horizontal distance, angle down, and time preset.
- Obstruction log per shot: every frozen prop that blocks a target, with its name/axis and distance; say which target is blocked and which proof moves to QA day renders/atlas.
- Probe shots at 390x844 saved from the real game: E1 street day/night + E1-close day/night, E2 left/right/back day/night, E3 roof day/night, E4 3/4 day/night, E5 line-up day/night.
- Old model gone from every shot: no old meshes in scene; old names only as empties.

Failure rule: a missing shot, wrong-size or wrong-preset shot, missing probe field, hidden/excluded world dressing, or a shot that does not show the required target or its named frozen obstruction makes the gates part 0. A shot that was not rendered is an unverified claim and cannot score 2. A filename mismatch that still resolves to the right shot (underscore instead of hyphen in `probe_town_hall.*` / `town_hall_*`) is **P2**, not a gates 0 failure.

## 6. Region order for buildings

Check the regions in this order. One region at a time. Do not move on until the region is clean or its must-fix items are written with numbers. Each region is checked against the sheet, not against the old model.

Per region: 5 checks x 2 pts = 10. A region fails if any check is 0. Fix order is the same as the region order.

### 6.1 Roof (first)

Checks: (1) flat roof, no gable/chimney/vent/flag; (2) stepped parapet + copings match FS-10..FS-12; (3) tower shaft, 2 louvers, gallery + railing, drum, pyramidal roof, finial match FS-22..FS-28 and the tower top window; (4) roof tile and night roof-plane pass G9 at 2-band; (5) roof shot reads clean: no hole, no z-fight, no floating coping, rope optional.

### 6.2 Doors

Checks: (1) bay 1 closed door: 5 x 5 rows, panes row 3, "1" twice, 1 hooded lamp centred on the head; (2) bay 2 raised door: lower edge, 2 rows, "2", dark recess, truck silhouette + hose rack read; (3) front pedestrian double door: glazing, hardware, lintel, 2 steps; (4) east door 1 (green, glazed) and door 2 (grey), west rear door, back door (old place), all with lintels and steps; (5) lamps, alarm box, mailbox, conduit present as geometry; door counts match 3.5.

### 6.3 Walls

Checks: (1) brick field, clean joints, 3 value bands, clean ordered hatch on dark band only, zero dirty helpers; (2) stone plinth, lintels, sills, quoins/staining per FS-45..FS-47; (3) sign band, shield, upper window, tall sash windows (east 2, west 2), west small window, east louver at count/size/place; (4) downspouts x2 with hoppers; ink growth <= 0.035 m, seams neutral; (5) lettering rule G10 and UV anisotropy median <= 1.2 (style); all four sides finished.

### 6.4 Ground (last)

Checks: (1) base sits at y 0, no floating part (gap <= 0.020 m); (2) no baked ground pad, apron, road, weeds outside the footprint rect; (3) steps/thresholds inside the footprint and on the ground; (4) footprint and origin pass G11; (5) night street shot: base line reads, no ink blob or black band at the ground.

### 6.5 Re-check rule

After a fix, re-run only the fixed region and the shots that show it (E1-E3 arms from Section 5.1 + probe). Do not re-run the whole set. The region loop runs roof, doors, walls, ground, then stops.

## 7. Audit output template

Use this order. Short sentences. Numbers, not adjectives.

1. **Goal and scope** - what was audited, PR, files, sheet, branch.
2. **Verdict** - PASS or FAIL, score out of 10, count of must-fix (P1/P2/P3).
3. **Score table** - gates, spec, style, paint, form with 0/1/2 and the one-line reason.
4. **Hard gates table** - G1-G15: measured value, band, pass/fail.
5. **Evidence table** - E1-E6: file, exists, size, preset, probe field results, resolved camera values, obstruction log.
6. **Sheet ledger** - FS-01..FS-48: sheet value, model value, delta, OK / P3 / must-fix.
7. **Region tables** - roof, doors, walls, ground: 5 checks each with 0/1/2 and measured values.
8. **Must-fix list** - P1 then P2, one line each. Put P3 last.
9. **Run / read / not run** - commands run with result; files read; what was not run and why.
10. **Skills** - list the skills used.
11. **Decision log** - every conflict resolution (T1-T10), every waiver, every skip.

### 7.1 Must-fix voice (written the way a 5/10 reads)

Each line: `[region] [feature] [what is wrong] - sheet ref - measured vs required`.

- No hedging. No "consider", "maybe", "could". State the number and the fix.
- P1 = hard gate fail, missing must-have, wrong count, wrong shape, off place > 2x tolerance.
- P2 = wrong size or wrong place inside 2x tolerance, missing minor geometry.
- P3 = polish, optional rows, waivers on record.

Examples at the new bar:

- "doors - bay 2: door is closed and flush with bay 1 - FS-03 - recess 0 m vs 2.8 m high, truck not visible. Raise the leaf to 2.9 m, open the recess, paint the truck silhouette and hose rack on the inner back wall."
- "roof - tower: closed cap at 8.96 m, no gallery - FS-24, FS-26 - railing 0 m vs 1.0 m, drum absent. Build the open gallery (4 posts per side, top rail + mid rail), drum dia 1.7 x 1.6 m, pyramidal roof with finial, top inside 10.44-12.76 m."
- "walls - atlas: mean PIL L 96.2 vs 100.0-110.0; roof tile min 41 vs >= 60. Lift the mid band and the roof tile; keep 0 px under 44."
- "doors - east side: one door, two windows - FS-36 - door 2 absent at 12.6-13.6 m. Add door 2 (1.0 x 2.1 m, grey, lintel, 2 steps, lamp at 2.6 m)."

## 8. Queue notes (19 Dec 2026)

- Cars are parked. Taxi and sedan re-audits are dropped. PR #283 (trail-suv) stays open and unmerged; its docs-only must-fix waits for the runner. Do not merge it.
- Next audit: the fire-station rebuild PR. Its audit is the first one scored under this doc. If the first audit finds a rule that cannot work, fix this doc in a separate docs PR and say why.

### 8.1 Rulings from the fire-station re-audit (19 Dec 2026)

- Sheet measurements from `roger-fire-station-ref-sheet.webp` (1792x1344): front ruler x 335-963 = 18.4 m (34.1 px/m), vertical 48.3 px/m from ground y 590 (panel 01) and y 645 (panel 02). FS-08, FS-09, FS-10, FS-11, FS-12, FS-15, FS-23 and FS-24 above are corrected to those pixels (old estimates: sign 0.70 h, shield 1.05 h at 6.0-7.05, centre block 4.6 m at 24-49 %, SW pier 2.4 m, SE pier 1.0 m, upper window 1.2x0.95 at 4.6-5.55, tower louvers 0.9x1.4 at 66-78 %).
- G7: a material tile below 3 tones is P3 for 1-2 tiles, P2 for 3+ tiles; a G7 fail only on a broad field tile.
- G9: roof tile min >= 60 needs hatch on the roof tile at L >= 60; INK hatch at L 50 on other tiles is inside G8.
- G13/E2: page presets are fixed (Noon sunPos [-105, 82, 44], Night [78, 60, -42] in `web/visual_grade.js`). The north (back) face is unlit at Noon and Night; the west face is unlit at Noon and the east face at Night. Finish is read from the atlas + QA day side renders; a black shadow-side 390x844 shot is a page-lighting note, not a model fail.
- G14: `models/manifest.json` stores id, file and bytes only; SHA is checked by the probe log and the README row.
- `verify_game_glb.py` is not in the repo; use `tools/verify_rebuild.py` and the probe log.
- Front-elevation frame (re-audit 2, 19 Dec 2026): ledger x values are sheet metres on 18.4 m and map to the model by fraction (`s = x / 18.4 x 17.2`, `model x = 8.6 - s`), not by raw subtraction from 8.6. Rows FS-10, FS-11 and FS-12 were re-stated in sheet metres above; their old values (0-2.96, 3.0-9.3, 12.6-13.5, 15.9-17.2) were 17.2 m model metres. Wall-filling targets at this model width: centre block s 2.80-8.60, shield s 4.21-8.13, upper window s 14.02-15.42, pedestrian door s 14.30-16.03.
- Downspout E1 (open question, re-audit 2): accepted when the pipe sits on the east wall face, clears the frozen front pier by >= 0.05 m, has its centre <= 0.15 m from the east wall's free corner on the free-wall side, and carries hopper, pipe and shoe in geometry. The runner's pipe at z -4.49..-4.37 clears the front pier (back face z -4.55) by 0.06 m and sits 0.12 m from the free corner; accepted, no item.
- Line-up shot E5 (open question, re-audit 2): the 390x844 day/night line-up must show the fire station at >= 100 px tall (>= 12 % of 844) and >= 120 px wide, with all three named buildings fully in frame and unobstructed at the same camera distance. A closer 3/4 elevated line-up may be added, not substituted. The 22 px building in the current line-up does not meet E5.

### 8.2 Evidence-gate ruling (20 Dec 2026)

- **Chosen rule: option 2, per-class camera arms; no hiding or exclusion of world-dressing props.** Hiding frozen dressing shows a frame no player sees and does not fix the width/FOV conflicts; reachable arms plus exact proof limits keep the bar honest and still prove the player view.
- **Repealed arms:** E1 `2-3 m off front wall`; E2 `3-4 m off side/back`; E3 `10-12 m high, about 45 deg down, all roof surfaces`; old E4. Use Section 5.1 and the town-hall worked values in Section 5.2.
- **What each arm proves:** E1 street proves the full front edge-to-edge from `1.60W` off the front eave; E1-close proves entry detail from `2.50 m` off the frontmost step/porch; E2 proves one wall across its full wall length from `1.60` wall lengths off, square to the wall; E3 proves the roof planes facing the chosen rear corner from `1.90W` radius and `H+2.60 m` height; E4 proves the eye-level SW approach from `R4 = 1.60(W cos30 + D sin30)`; E5 proves scale/tone in the line-up; E6 proves the real-game log. E1/E2/E4 use eye 1.60 m; E3 uses camera height `H+2.60 m`, not eye height.
- **What an arm cannot prove:** no side, roof plane or 3/4 silhouette that frozen dressing or the ridge hides. If dressing blocks the target, keep the camera on the arm and show the obstruction; log its name/axis/distance. The obstruction is not a model fail. Finish, hidden roof planes and blocked 3/4 form come from QA day side/roof/3/4 renders with game lights/presets plus the atlas under G13/G7/G9.
- **E5 line-up gate (owner ruling, 20 Dec 2026; supersedes the old per-building 120 x 100 rule):** the 120 x 100 px size gate applies to the audit target only, not to the companion buildings. The full standing clause is in Section 5.3: one camera and one distance for every named building; every named building fully in frame and unobstructed; no building's box overlapping another building's box; the audit target itself >= 120 px wide; every box logged with camera position, look, height, distance, angle, fov, presets and weather, day and night; lights match the game sky (day about `[-40, 78, -85]`; night about `[42, 60, 78]`, sky `0x0c1826`). A clipped or overlapping building is a real fail; a small companion building is not.
- **E6 filenames:** underscore names `probe_town_hall.*` / `town_hall_*` are **P2**, not gates 0, when they resolve to the correct files (content PASS).
- **Ledger closed:** (a) TH-15 ridge cap 0.44 m vs sheet 0.25 m is **P2, not P1** (+0.19 m; inside 2x size tolerance); (b) E6 underscore filenames are **P2**; (c) TH-03 pediment target is **3.60 m** (base 5.20, apex 8.80). Audit doc and ledger use 3.60; old 3.50 is corrected.

### 8.3 Height ruling: country-church (20 Dec 2026)

- **Master sheet:** `roger-church-variants-ref-sheet.webp` (Drive id `13Q4UxzGfYb4XaaIVlwf9QgYNfpXwDknW`, 2288 x 1088, 883,794 B, sha256 `1ddeaf95dd8a1c9e17e6e332dc5131153bb2c242a85ed9f713597fd9ab74048e`), **LEFT white clapboard panel only**. The middle brick and right flat-roof variants are alternatives; `roger-church-first-light-chapel-ref-sheet.webp` is a different building and is never mixed in.
- **Sheet elevation pixels (front, LEFT panel):** ground y 766, eave y 668 (wall 98 px = 5.60 m; 17.5 px/m), gable apex y 578 (rise 90 px; 90 / 98 = 0.92 -> ridge 10.75 m), belfry y 575-541 (34 px = 1.94 m), spire base y 541 to apex y 480 (61 px = 3.49 m; 61 / 34 = 1.79 x belfry height), spire base 36 px vs belfry width 45 px (0.80), cross top y 467 (299 px above ground = 17.09 m; 301 px = 17.20 m; read error 1-2 px). Steeple above ridge = 6.40-6.46 m.
- **G11 height window (sheet height lines +-10 %):** eave/wall top **5.04-6.16 m** (sheet 5.60); ridge **9.68-11.83 m** (sheet 10.75); belfry top **11.57-14.14 m** (sheet 12.86); cross/steeple top **15.43-18.86 m** (sheet 17.14; 15.48-18.92 if 17.20). The old 12.00 m top is dropped.
- **G11 footprint window (unchanged):** W **13.5-16.5 m** (old 15 m +-10 %), D **19.8-24.2 m** (placement `[15, 22]` / old 22 m +-10 %); the placement row stays untouched. Model: footprint 15.000 x 21.000 m, origin centred x/z, min y 0; eave 5.60, ridge 10.75, belfry 11.00-12.95, cross top 17.26 (steeple above ridge 6.51 vs sheet 6.40-6.46) - all inside the windows.
- **Sheet ledger corrections for country-church:** CC-07 spire is the sheet ratio 1.28 m base x 3.49 m tall (0.80 x belfry width, 1.79 x belfry height); CC-08 cross top is 17.26 m; CC-16 notice board sits at the -X end of the front wall (boards x -5.95..-4.05, roof x -6.20..-3.80), 0.05 m clear of `Window_Front_L`, no window behind. First re-audit FAIL 4/10 (PR #334) is superseded by the fix-pass-1 PASS 9/10 audit.

## 9. Skills and sources

Skills used to write this doc: `create-game-assets` (asset contract, QA and licence record, atlas and style rules), `gamedev-craft-visual-readability` (day and night read, tone, value bands, colour meaning, phone-scale review), `gamedev-craft-audit` (hard-gate table, 5-part scoring, region tables, release-readiness gap list), and the pstack way (`pstack-agent-direction`: plan before code, proof by running, root-cause fixes, plain writing, decision log).

Repo sources: `models/README.md` building contract (lines 1376-1400), batch style (1403-1560), building slot table (1680+); `models/STYLE_BLENDER.md` building class (ink 0.030); `tools/check_model_spec.py` building class (ink 0.030, paint 2,500-6,000, total 20,000, GLB 1,536 KB, draws 3, mats 2, z-centred); `models/_lib/audit_model.py` (building 15,000 tris, 2.5 MB, materials <= 2, size +-10 %); `web/building_overrides.js` (`report()`, `modelSources`); `docs/critic-new-assets.md` precedents: bank-the-vault roof (lines 671-722), library-the-archive regions (723-813), base-house night tone (25-92), trail-suv fix pass (2183-2245). Reference sheet: `roger-fire-station-ref-sheet.webp` (Drive id `1D54sNciS1NDKbHiwgL3c37lF2VNlxebd`, 1792x1344).

# CRITIC ROUND 21 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` (Blender) vs `sv_<spot>_yaw<N>` (SV), same yaw.
Pass = every yaw ≥7 for that spot. Downtown ref is `sv_dtsouth_*`: framing
clearly differs (SV=residential dtsouth street, render=downtown street), so
downtown is scored on internal coherence and marked ref-mismatch.

## 1. Scores

| spot | yaw | score | reason |
|---|---:|---:|---|
| us72w | 0 | 4 | SV: highway, guardrail, grass strip, low continuous treeline, brown sign at left edge. Render: correct order but trees 2-3x too close/tall, canopy fills sky, dome shrubs in a row. |
| us72w | 90 | 5 | SV: highway vanishing between wooded sides, guardrail right. Render: same corridor direction, but giant-trunk tree avenue left, empty over-wide road, green strip right. |
| us72w | 180 | 2 | SV: grass median, foreground guardrail, continuous treeline, red car right. Render: sparse toy trees, grey concrete wall/trench and green slabs crossing the road. |
| us72w | 270 | 3 | SV: highway, wooded bank left, bridge/sign right. Render: road direction right, but bare grey wall left replaces grass/guardrail, trees only on right. |
| us72e | 0 | 4 | SV: intersection, cemetery left, brick church with white steeple right. Render: intersection/cemetery dots vaguely placed, but church is only a long brick wall + detached blank white slab steeple; pink tree cropped at left edge. |
| us72e | 90 | 3 | SV: church at far left, road ahead, open mown field + large oak right. Render: huge pole cropped in right foreground, tree planted at pavement edge, long pink-brick block left, no field oak. |
| us72e | 180 | 3 | SV: narrow double-yellow road, poles left, houses/trees in yards. Render: over-wide empty road flanked by symmetrical long white warehouse-like buildings, no poles/trees. |
| us72e | 270 | 2 | SV: grass field + leafy trees left, curbed road right. Render: overlapping grey slabs fill foreground, tiny white houses distant left, cemetery dots at right edge, road cut off. |
| jimmysims | 0 | 4 | SV: dense woods wall + underbrush on gravel shoulder across road. Render: spaced giant bare trunks on flat lawn, canopy cropped at top, no underbrush. |
| jimmysims | 90 | 5 | SV: narrow road tunnelled in woods both sides. Render: road corridor recognizable, but park-like giant trunks, mown lawn shoulders instead of leaf-litter banks. |
| jimmysims | 180 | 3 | SV: dense forest on a leaf-litter bank. Render: open park lawn with sparse lollipop trees and a grey angular ditch strip across the foreground. |
| jimmysims | 270 | 4 | SV: road curving through woods. Render: curve and tree lines roughly right, but sparse park trees, white trunk, winding grey ditch left. |
| mcleanmid | 0 | 3 | SV: dense woods + underbrush on gravel shoulder. Render: a few oversized trunks on lawn, one white unpainted trunk, no forest wall. |
| mcleanmid | 90 | 5 | SV: shaded road corridor in continuous woods. Render: corridor/double-yellow recognizable, but oversized trunks, lawn shoulders, canopy cropped. |
| mcleanmid | 180 | 2 | SV: continuous dense woods across the road. Render: sparse giant trunks on lawn with a grey water/horizon band visible beyond the field. |
| mcleanmid | 270 | 4 | SV: road corridor in woods both sides. Render: avenue roughly right, but lawn shoulders, oversized trunks, white ground/horizon leak at left edge. |
| leemid | 0 | 3 | SV: grass slope, woods right, pole, red-flowering shrub right. Render: giant trees/cone shrubs across view, tiny white houses visible at right where SV is solid woods. |
| leemid | 90 | 4 | SV: road ahead, pink crepe-myrtle left, driveway left, trees right. Render: road ahead but giant-trunk avenue, white houses, no flowering shrub/driveway read. |
| leemid | 180 | 2 | SV: house hidden in shade trees on a banked yard. Render: empty lawn dominated by a prominent red-brown barn/garage centre-frame; wrong object. |
| leemid | 270 | 3 | SV: road ahead, poles both sides, leafy trees left, tall pine centre. Render: cropped pole + grey box huge at left, sparse toy trees, distant white houses, no pine. |
| tl688 | 0 | 4 | SV: open grass field, beige house centre-distance under leafy pines/oaks. Render: house roughly placed (white, blue windows) but spiky toy pines in a row and grey utility boxes + oversized mailbox fill the foreground. |
| tl688 | 90 | 3 | SV: road to junction, mailbox/pole left, large oaks right, fields. Render: junction vaguely right, but tiny trees, red barn distant right, dark slab intruding bottom-left. |
| tl688 | 180 | 2 | SV: grass foreground, poles left, treeline centre-right. Render: empty flat field, black floating rails crossing mid-frame, tiny distant houses/trees. |
| tl688 | 270 | 3 | SV: road ahead, curved driveway left under a big leafy oak, pole right. Render: road/drive curve roughly right, but a leafless dead tree stands centre-left and the drive is a wide flat grey slab. |
| downtown | 0 | 3 | ref-mismatch. Coherence: over-wide road with huge yellow rectangular dashes, grey/blue warehouse slabs both sides, no downtown frontage. |
| downtown | 90 | 1 | ref-mismatch. Coherence: camera against a building — blank grey block + huge blue windows fill frame, road is a strip at bottom. |
| downtown | 180 | 3 | ref-mismatch. Coherence: straight road between grey/blue slabs, huge dash markings, one small tree in sidewalk. |
| downtown | 270 | 2 | ref-mismatch. Coherence: camera too close — grey gabled roofs/walls fill frame, no street context. |

## 2a. DEFECTS — present but wrong (severity first, 16)

1. downtown_yaw90: camera at/inside building face; blue-window wall and blank grey block fill the frame.
2. us72w_yaw180: grey concrete wall/trench plus flat green slabs cut across the highway median where SV shows grass + guardrail.
3. us72e_yaw90: utility pole cropped huge in right foreground (camera collision distance); a tree stands in the pavement edge centre-right.
4. tl688_yaw0: two grey utility boxes and an oversized mailbox/driveway slab dominate the bottom foreground where SV shows open grass.
5. downtown_yaw270: grey gabled roofs/walls fill the whole frame; camera far too close to buildings.
6. us72w_yaw270: continuous grey wall on the left replaces SV grass bank + guardrail.
7. leemid_yaw180: prominent red-brown barn/garage centre-frame on bare lawn; SV shows a house concealed in shade trees.
8. tl688_yaw270: leafless dead tree centre-left where SV has a big leafy oak over the curved driveway.
9. mcleanmid_yaw180: grey water/horizon band visible beyond the field — ground-edge leak where SV is solid woods.
10. mcleanmid_yaw270: white ground/horizon leak strip at left edge of frame.
11. us72e_yaw0: church reduced to a long brick wall with a detached blank white-slab steeple behind a pole; pink tree cropped at left edge.
12. tl688_yaw180: black rails/fence lines float across the field with no supporting posts/context.
13. jimmysims_yaw180: angular grey ditch strip bends across the foreground lawn; SV is a continuous wooded bank.
14. downtown_yaw0/yaw180: road centre dashes are huge yellow rectangles, far larger than any SV marking scale.
15. mcleanmid_yaw0, jimmysims_yaw270: white unpainted tree trunks among brown trunks (malformed/incomplete material).
16. us72e_yaw270: overlapping grey intersection slabs fill the foreground; road geometry reads as stacked plates.

## 2b. GAPS — missing density/detail

1. Tree understory/brush/leaf-litter banks absent at jimmysims, mcleanmid, leemid: flat mown lawn substitutes for SV forest floor everywhere.
2. Tree proportions: trunks oversized and bare, canopies cropped or lollipop/cone blobs; SV has continuous multi-layer canopy at road edge (all wooded spots).
3. Houses are generic white/grey long blocks with blue window grids (us72e_yaw180, leemid_yaw90/270, tl688_yaw0); SV houses are smaller, varied (beige/brick), with porches and roofs.
4. Utility poles/wires missing or misplaced: none at us72e_yaw180/jimmysims; SV shows pole lines at us72e, leemid, tl688.
5. Guardrails weak/absent on US-72 (us72w all yaws); SV shows continuous metal guardrail both sides.
6. Church/cemetery detail at us72e_yaw0: gravestones are white dots, shrubs/trees missing, church roof/windows absent.
7. Driveways/mailboxes mis-scaled or absent: tl688_yaw270 drive too wide/flat; leemid_yaw90 driveway not readable.
8. Road shoulders: concrete walks/slabs where SV county roads have grass/dirt shoulders (us72e, jimmysims_yaw270).
9. Downtown frontage detail entirely absent in render (storefronts, signs, sidewalk furniture); ref-mismatch means SV comparison is not valid there.
10. Ground texture flat uniform green vs SV mottled lawn, mowing stripes, gravel and leaf litter (all spots).

## 3. AF work orders (every view <7)

AF-030 | us72w_yaw0 | SV treeline is low/continuous ~40m back with grass strip + guardrail; render trees huge/close, dome shrubs in row, sky blocked | RESCALE | treeline trees set back + smaller, guardrail | forest stage
AF-031 | us72w_yaw90 | SV highway narrows to vanishing point, guardrail right, woods both sides; render road over-wide, giant trunks left, no guardrail | RESCALE | road width + tree scale, add guardrail | us72w corridor
AF-032 | us72w_yaw180 | SV grass median + foreground guardrail + treeline; render grey wall/trench/green slabs crossing road, sparse toy trees | REDESIGN | remove wall/slabs, restore median+guardrail+treeline | us72w median
AF-033 | us72w_yaw270 | SV wooded grass bank left, bridge/sign right; render bare grey wall left, trees only right | REDESIGN | replace wall with bank+guardrail+trees | us72w left shoulder
AF-034 | us72e_yaw0 | SV brick church (pitched roof, windows, white steeple attached) right, cemetery left; render brick wall only + detached white slab steeple, pink tree cropped left | REDESIGN | church building+attached steeple, remove pink crop | us72e church
AF-035 | us72e_yaw90 | SV open field + large oak right, church far left; render pole huge cropped right, tree in pavement, long pink-brick block left | REPOSE | move pole/tree out of camera/road edge, restore field oak | us72e_yaw90 foreground
AF-036 | us72e_yaw180 | SV narrow double-yellow road, poles left, small houses in tree yards; render wide road + symmetrical white warehouse blocks, no poles/trees | REDESIGN | houses scaled/coloured per SV, add poles+yard trees | us72e_yaw180 houses
AF-037 | us72e_yaw270 | SV grass field + leafy trees left, curbed road right; render grey slabs foreground, tiny houses distant, road cut off | REDESIGN | rebuild intersection geometry, restore field/trees left | us72e intersection
AF-038 | jimmysims_yaw0 | SV dense woods wall + underbrush on gravel shoulder; render spaced giant trunks on lawn, no underbrush | NEW | understory/brush wall + leaf-litter shoulder | jimmysims forest edge
AF-039 | jimmysims_yaw90 | SV road tunnelled in woods, shaded banks; render park avenue, oversized trunks, lawn shoulders | RESCALE | trunk/canopy scale down, banks+understory in | jimmysims trees
AF-040 | jimmysims_yaw180 | SV continuous forest on bank; render park lawn, sparse trees, grey angular ditch across foreground | REDESIGN | remove ditch strip, dense forest bank | jimmysims_yaw180
AF-041 | jimmysims_yaw270 | SV wooded curve, leaf-litter banks; render sparse park trees, white trunk, grey winding ditch left | RESCALE | tree density/scale, fix white trunk + ditch | jimmysims_yaw270
AF-042 | mcleanmid_yaw0 | SV dense woods + underbrush; render few oversized trunks on lawn, one white trunk | NEW | understory wall, paint/replace white trunk | mcleanmid forest edge
AF-043 | mcleanmid_yaw90 | SV shaded wooded corridor; render oversized trunks, lawn shoulders, cropped canopy | RESCALE | tree scale/density, shaded banks | mcleanmid trees
AF-044 | mcleanmid_yaw180 | SV solid woods; render sparse trunks + grey water/horizon band beyond field | REDESIGN | close ground edge, dense treeline | mcleanmid_yaw180 backdrop
AF-045 | mcleanmid_yaw270 | SV wooded corridor both sides; render lawn shoulders, white horizon leak left | RESCALE | fix ground leak, tree scale/density | mcleanmid_yaw270
AF-046 | leemid_yaw0 | SV grass slope + woods right + red-flowering shrub; render giant trees/cone shrubs, white houses bleeding at right | RESCALE | set trees back, hide/move houses, add flowering shrub | leemid_yaw0
AF-047 | leemid_yaw90 | SV pink crepe-myrtle + driveway left, trees right; render giant-trunk avenue, white houses, no shrub/driveway | RESCALE | tree scale, add crepe-myrtle + driveway | leemid_yaw90 left
AF-048 | leemid_yaw180 | SV house hidden in shade trees on banked yard; render red-brown barn centre on empty lawn | REDESIGN | remove/replace barn, house-in-trees yard | leemid_yaw180 building
AF-049 | leemid_yaw270 | SV poles both sides, leafy trees left, tall pine centre; render cropped pole+grey box left huge, sparse toys, white houses | REPOSE | move pole/box out of foreground, add pine+trees | leemid_yaw270 foreground
AF-050 | tl688_yaw0 | SV beige house under leafy trees, open grass; render white/blue-window house, spiky pine row, grey boxes + huge mailbox foreground | RESCALE | shrink foreground boxes/mailbox, leafy trees, beige house | tl688_yaw0 foreground
AF-051 | tl688_yaw90 | SV junction, mailbox/pole left, large oaks right; render tiny trees, red barn distant, dark slab bottom-left | NEW | large oaks + pole/mailbox at SV positions | tl688 junction
AF-052 | tl688_yaw180 | SV grass, poles left, treeline centre-right; render empty field, floating black rails, tiny distant objects | REDESIGN | remove rails, poles+treeline at SV positions | tl688_yaw180
AF-053 | tl688_yaw270 | SV curved drive under big leafy oak, pole right; render leafless dead tree centre, wide flat grey drive slab | REDESIGN | replace dead tree with leafy oak, narrow drive | tl688_yaw270 tree/drive
AF-054 | downtown_yaw0 | ref-mismatch; coherence: huge yellow dash rectangles, warehouse slabs both sides, no frontage | REDESIGN | downtown street wall/frontage, correct marking scale | downtown stage
AF-055 | downtown_yaw90 | ref-mismatch; coherence: camera against blue-window/grey blank wall filling frame | REPOSE | pull camera back to street eye-level framing | downtown_yaw90 camera
AF-056 | downtown_yaw180 | ref-mismatch; coherence: grey/blue slabs, huge dashes, bare sidewalk tree | REDESIGN | frontage + markings correction | downtown stage
AF-057 | downtown_yaw270 | ref-mismatch; coherence: grey gabled roofs fill frame, no street context | REPOSE | pull camera back/down to street framing | downtown_yaw270 camera

## 4. Verdict

| spot | verdict | note |
|---|---|---|
| us72w | FAIL | best 5 (yaw90); wall/trench defect yaw180/270 |
| us72e | FAIL | best 4 (yaw0); church/pole/intersection defects |
| jimmysims | FAIL | best 5 (yaw90); forest density/understory missing |
| mcleanmid | FAIL | best 5 (yaw90); ground-leak + sparse woods |
| leemid | FAIL | best 4 (yaw90); wrong barn yaw180 |
| tl688 | FAIL | best 4 (yaw0); foreground boxes, dead tree, floating rails |
| downtown | FAIL (ref-mismatch) | scored on coherence only; camera-in-building yaw90/270 |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7. Dominant failures are tree scale/density on flat lawn replacing SV forest, plus camera-collision/foreground geometry defects (poles, boxes, walls, roofs).

Skipped: no re-render or code/data changes (critic only); downtown SV comparison invalid by ref-mismatch, scored on coherence per brief. Risk: scores rely on the provided thumbs; sub-threshold detail (signs, small houses) may be under-read at contact-sheet size, spot-checked at full size for us72e_yaw0, tl688_yaw0, downtown_yaw90.

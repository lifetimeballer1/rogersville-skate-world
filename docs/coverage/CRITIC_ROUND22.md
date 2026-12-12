# CRITIC ROUND 22 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>`, all 28 opened pair-wise.
Pass = every yaw ≥7. Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV =
residential dtsouth street, render = downtown street) — scored on coherence only.

## 1. Scores (R21 in parentheses)

| spot | yaw | score | R21 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 5 | 4 | Guardrail + brown sign now match SV order, but toy tree row, dome shrubs and a white trunk remain; SV treeline is low/continuous. |
| us72w | 90 | 5 | 5 | Highway vanishing point + median strip right roughly right; road still over-wide flat slate, no right guardrail, giant-trunk avenue left. |
| us72w | 180 | 2 | 2 | Grey wall right, white horizon/road void centre, sparse floating trees; SV is grass median, foreground guardrail, solid treeline. |
| us72w | 270 | 2 | 3 | Grey wall left persists, white hole in road centre, bare hill left; SV has wooded bank, bridge left, guardrails. |
| us72e | 0 | 5 | 4 | Church better (brick, brown roof, cross, shrubs) but steeple is detached white slab behind pole, pink tree cropped left, cemetery = white blocks, no SV treeline backdrop. |
| us72e | 90 | 3 | 3 | Pole defect migrated: huge cropped tree trunk + dark box + glass slab foreground right; SV field oak is mid-distance, church is left foreground. |
| us72e | 180 | 4 | 3 | Poles/wires + trees now present, double-yellow right; houses still long grey warehouse blocks, concrete walks both sides vs SV grass shoulders. |
| us72e | 270 | 2 | 2 | Huge cropped pole left foreground, grey intersection slabs, pink blob right edge; SV is leafy trees/field left, curbed road right. |
| jimmysims | 0 | 4 | 4 | Dome shrubs added but as isolated mounds on flat lawn; spaced lollipop trees, sky gaps, no gravel bank/underbrush wall. |
| jimmysims | 90 | 4 | 5 | Corridor reads, but right side is open field + blue winding ditch, dome-shrub hedges line road; SV is shaded woods tunnel both sides. |
| jimmysims | 180 | 2 | 3 | Angular grey ditch still crosses foreground (wider), white streaks on lawn, sparse trees; SV is solid forest on leaf-litter bank. |
| jimmysims | 270 | 4 | 4 | Curve + tree lines roughly right, but park avenue, dome rows, winding grey ditch left; SV is wooded curve with leaf-litter banks. |
| mcleanmid | 0 | 4 | 3 | White trunk gone, trees denser; still spaced trunks + dome mounds on lawn, sky gaps, no forest wall/leaf litter. |
| mcleanmid | 90 | 5 | 5 | Strong corridor + double-yellow, but symmetrical dome-shrub rows, lawn shoulders, canopy never closes; SV is shaded tunnel. |
| mcleanmid | 180 | 2 | 2 | Grey water/horizon band still centre-frame behind trees + winding blue ditch; SV is solid woods. Backdrop fix failed. |
| mcleanmid | 270 | 4 | 4 | White horizon leak fixed; corridor ok but dome rows, lawn shoulders, open sky vs SV continuous woods. |
| leemid | 0 | 3 | 3 | Giant cropped trunks top-frame, dome shrubs, white houses bleed right where SV is solid woods + pole + red-flowering shrub. |
| leemid | 90 | 3 | 4 | Giant-trunk avenue, white house left foreground; no pink crepe-myrtle, driveway, or poles that dominate SV left. |
| leemid | 180 | 2 | 2 | Red-brown barn/house still centre-frame on empty lawn with dome shrub foreground; SV house is hidden in shade trees on banked yard. |
| leemid | 270 | 3 | 3 | Cropped pole/box fixed, but giant geometric shrub blob cropped left, white warehouse houses left, no tall pine centre. |
| tl688 | 0 | 3 | 4 | Grey foreground boxes taller/persistent, oversized mailbox, fallen white cylinder, brick slabs; spiky pine row behind white house. SV is open grass, beige house under leafy trees. |
| tl688 | 90 | 3 | 3 | Junction/pole vaguely right, but cropped trunk left, dark red barn right (absent in SV), no large oaks right, slab bottom-left. |
| tl688 | 180 | 2 | 2 | Post-supported fence now crosses field where SV has none; no poles left, no treeline centre-right, tiny distant houses. |
| tl688 | 270 | 3 | 3 | Dead tree replaced by oversized lollipop tree left; curved drive shape right but wide grey slab, fence + red barn wrong objects. |
| downtown | 0 | 3 | 3 | ref-mismatch. Dashes now small (fixed), but over-wide empty road between blue/grey warehouse slabs; no frontage/props. |
| downtown | 90 | 1 | 1 | ref-mismatch. Camera still against blank grey/blue-window wall filling frame; road is a bottom strip. |
| downtown | 180 | 3 | 3 | ref-mismatch. Small dash fixed, one sidewalk tree; still bare slabs both sides, over-wide road, no props. |
| downtown | 270 | 2 | 2 | ref-mismatch. Grey gabled roofs/walls still fill frame; no street context. |

## 2a. DEFECTS — present but wrong (severity first, 17)

1. downtown_yaw90: camera at building face; blank grey wall + huge blue windows fill frame (unchanged).
2. downtown_yaw270: grey gabled roofs/walls fill whole frame; camera too close (unchanged).
3. us72w_yaw180: white void/horizon leak centre + grey wall right + flat green slabs; SV grass median + guardrail.
4. us72w_yaw270: white hole in road centre + continuous grey wall left replacing SV grass bank/guardrail/bridge.
5. mcleanmid_yaw180: grey water/horizon band centre-frame behind sparse trees (R21 backdrop defect unfixed) + winding blue ditch.
6. jimmysims_yaw180: angular grey ditch across foreground lawn + white streaks; SV continuous wooded bank.
7. us72e_yaw270: utility pole cropped huge left foreground (new migration of yaw90 defect) + grey intersection slabs.
8. us72e_yaw90: tree trunk cropped huge right foreground + dark box + reflective glass slab along bottom (camera collision).
9. tl688_yaw0: two tall grey utility boxes centre foreground, oversized mailbox right, fallen white cylinder bottom, brick wall slabs left/right of house.
10. leemid_yaw0: grey box + mailbox-like fixture centre foreground at road edge; giant trunks cropped at top frame.
11. leemid_yaw270: giant faceted green shrub blob cropped at left foreground edge.
12. leemid_yaw180: red-brown barn/house centre-frame on bare lawn; SV house concealed in shade trees (wrong object persists).
13. tl688_yaw180/yaw270 + tl688_yaw90: post-and-rail fence lines where SV has no fence; red barn right at yaw90/270 where SV has oaks/house.
14. us72w_yaw0: white unpainted tree trunk centre-left among brown trunks (persists).
15. us72e_yaw0: pink tree cropped at left edge (persists); church steeple is detached blank white slab behind pole (SV: attached white steeple).
16. jimmysims_yaw270 / jimmysims_yaw90: winding grey/blue ditch strips left/right of road where SV has leaf-litter banks.
17. us72e_yaw180: black mailbox box oversized at left foreground; long grey warehouse blocks flank road (SV: small varied houses).

## 2b. GAPS — missing density/detail

1. Understory/brush/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid: flat lawn + isolated dome mounds substitute for SV forest floor in every wooded view.
2. Canopy closure/shade absent: open sky gaps everywhere; SV roads are tunnelled in continuous canopy (all wooded spots, yaw90/270 especially).
3. Houses generic long grey/white blocks with blue window grids (us72e_yaw180, leemid_yaw90/180/270, tl688_yaw0/180); SV houses smaller, beige/brick, porches, varied roofs.
4. Poles/wires missing at leemid (SV pole lines yaw0/90/270), jimmysims, mcleanmid; present but misplaced at us72e/tl688.
5. Guardrails weak/absent us72w_yaw90 right and yaw270 left foreground; bridge at us72w_yaw270 absent.
6. Church/cemetery detail: gravestones are white blocks, no dense SV treeline backdrop behind cemetery, church windows/roofline minimal.
7. Flowering/hero trees absent: pink/red crepe-myrtle (leemid_yaw0/90, us72e_yaw0), tall pine centre (leemid_yaw270), large oaks (tl688_yaw90, us72e_yaw90 right field).
8. Driveways: leemid_yaw90 driveway unreadable; tl688_yaw0 drive is wide dark slab; tl688_yaw270 drive too wide/flat grey.
9. Downtown frontage/props entirely absent in all 4 yaws: no storefronts, signs, mailboxes, hydrants, poles, sidewalk trees (except one at yaw180), markings beyond centre dashes. Ref-mismatch noted.
10. Ground/road texture flat: uniform green lawn and slate-blue asphalt vs SV mottled lawn, gravel, leaf litter, warm grey asphalt with cracks (all spots).
11. Tree form: trunks still oversized/bare/forking giants in foregrounds, canopies lollipop/cone/dome blobs; SV multi-layer irregular canopy at road edge.

## 3. AF work orders (all 28 views <7; cheapest action first)

AF-058 | downtown_yaw90 | camera against blank grey/blue wall filling frame; SV-comparable street framing absent (wall ~100% frame width) | REPOSE | pull camera back to across-street eye-level framing
AF-059 | downtown_yaw270 | grey gabled roofs/walls fill frame, no street visible | REPOSE | pull camera back/down to street-centre framing
AF-060 | us72e_yaw90 | cropped giant trunk + dark box + glass slab fill right/bottom foreground; SV oak is ~15m right mid-field | REPOSE | move tree/box/slab out of camera radius, restore field oak at SV spot
AF-061 | us72e_yaw270 | pole cropped huge left foreground + grey intersection slabs, road cut off; SV left is open field + leafy trees, curbed road right | REPOSE | move pole out of camera radius, rebuild intersection slabs to SV curb/road geometry
AF-062 | leemid_yaw270 | giant faceted shrub blob cropped left foreground; SV left is leafy trees + grass | REPOSE | remove/move blob out of foreground
AF-063 | tl688_yaw0 | two grey boxes + oversized mailbox + fallen cylinder dominate foreground; SV foreground is open grass | RESCALE | shrink boxes/mailbox to SV size (~0.5m box, standard mailbox), remove cylinder/brick slabs
AF-064 | leemid_yaw0 | giant cropped trunks + dome shrubs; SV trees set back on grass slope right, pole centre | RESCALE | set foreground trees back ≥10m, shrink canopy, add pole + red shrub right
AF-065 | us72w_yaw0 | toy tree row + dome shrubs close to guardrail; SV treeline low/continuous ~40m back | RESCALE | set treeline back/smaller, remove dome row + white trunk, keep guardrail/sign
AF-066 | us72w_yaw90 | road over-wide, giant trunks left, no right guardrail; SV guardrail right foreground-to-vanishing | RESCALE | narrow perceived road, add right guardrail, shrink left trees
AF-067 | jimmysims_yaw90 | dome-shrub hedges + open right field/ditch; SV woods tunnel both sides | RESCALE | remove dome rows, close right tree line, hide ditch
AF-068 | mcleanmid_yaw90 | symmetrical dome rows + lawn shoulders; SV shaded corridor, canopy closes overhead | RESCALE | remove dome rows, irregular canopy closure + shaded banks
AF-069 | mcleanmid_yaw270 | dome rows + lawn shoulders, open sky; SV continuous woods both sides | RESCALE | remove dome rows, densify irregular canopy to road edge
AF-070 | leemid_yaw90 | giant-trunk avenue + white house left foreground; SV pink crepe-myrtle + driveway left, big oak right | RESCALE | shrink/set back trees, move white house, add crepe-myrtle + driveway left
AF-071 | us72w_yaw180 | grey wall + white void + green slabs across median; SV grass median + foreground guardrail ~40% frame bottom | REDESIGN | remove wall/slabs/void, restore grass median + guardrail + treeline
AF-072 | us72w_yaw270 | grey wall left + white road hole; SV wooded bank + bridge left, guardrail foreground | REDESIGN | replace wall/hole with grass bank, bridge, guardrail, wooded left
AF-073 | us72e_yaw0 | church steeple detached white slab behind pole, pink tree cropped left, no treeline backdrop | REDESIGN | attach steeple to brick church (brown roof exists), move pink tree fully in-frame, dense backdrop trees
AF-074 | us72e_yaw180 | long grey warehouse houses + concrete walks both sides; SV small beige/brick houses, grass shoulders, poles left | REDESIGN | replace houses per SV colour/size/roofs, remove walks, yard trees
AF-075 | leemid_yaw180 | red-brown barn centre on empty lawn; SV house hidden in shade trees on banked yard | REDESIGN | remove/replace barn with SV house concealed by shade trees + bank
AF-076 | tl688_yaw180 | fence across field, no poles/treeline; SV poles left foreground, treeline centre-right | REDESIGN | remove fence, add pole pair left + treeline at SV positions
AF-077 | tl688_yaw270 | oversized lollipop tree left, wide grey drive, fence + red barn; SV big oak over curved drive, pole right | REDESIGN | oak at SV scale/position over drive, narrow drive, remove fence/barn
AF-078 | downtown_yaw0 | ref-mismatch coherence: warehouse slabs both sides, empty over-wide road, no props | REDESIGN | downtown frontage wall (storefronts/signs), keep small dashes, add poles/trees/mailboxes/hydrants
AF-079 | downtown_yaw180 | ref-mismatch coherence: grey/blue slabs, empty road, single tree only prop | REDESIGN | same frontage + prop pass as AF-078 opposite side
AF-080 | jimmysims_yaw180 | grey angular ditch + white streaks foreground, sparse trees; SV solid forest bank | REDESIGN | remove ditch/streaks, dense forest bank across frame
AF-081 | mcleanmid_yaw180 | grey water/horizon band centre + winding ditch; SV solid woods | REDESIGN | close ground edge/backdrop with dense treeline, remove ditch/band
AF-082 | jimmysims_yaw0 | spaced lollipop trees on lawn, dome mounds; SV dense woods wall + underbrush on gravel shoulder | NEW | understory brush wall + leaf-litter/gravel shoulder, densify canopy
AF-083 | mcleanmid_yaw0 | spaced trunks + dome mounds on lawn; SV dense woods + underbrush on leaf-litter shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-082 kit)
AF-084 | tl688_yaw90 | tiny trees, red barn right, no oaks/pole-mailbox left; SV large oaks right, mailbox/pole left foreground | NEW | large oaks right at SV positions, pole + mailbox left, remove barn/slab
AF-085 | jimmysims_yaw270 | park avenue + winding grey ditch left; SV wooded curve, leaf-litter banks both sides | NEW | understory/bank kit both sides, remove ditch strip, close canopy over curve

(28 AFs AF-058–AF-085, one per view <7; all 28 views covered.)

## 4. Verdict + R21 theme deltas

| spot | verdict | R22 scores | note |
|---|---|---|---|
| us72w | FAIL | 5/5/2/2 | guardrail/sign gains (yaw0) offset by wall/void yaw180/270 |
| us72e | FAIL | 5/3/4/2 | church + yaw180 poles better; foreground collisions migrate |
| jimmysims | FAIL | 4/4/2/4 | dome shrubs added, ditch defects persist/widen |
| mcleanmid | FAIL | 4/5/2/4 | yaw270 leak fixed; yaw180 backdrop leak unchanged |
| leemid | FAIL | 3/3/2/3 | pole/box fixed yaw270, barn + white houses persist |
| tl688 | FAIL | 3/3/2/3 | dead tree/floating rails fixed in form, foreground boxes worse |
| downtown | FAIL (ref-mismatch) | 3/1/3/2 | dashes fixed; camera-in-wall and bare slabs unchanged |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 5). Delta vs R21: 4 views up, 19 flat, 5 down (us72w270, jimmysims90/180, leemid90, tl6880).

R21 defect themes — better/worse:
- Tree scale/density/understory: WORSE/net-same. Density added as formal dome-shrub rows/mounds on lawns, not understory; foreground trunks still cropped giants; canopy still open. White trunks fixed except us72w_yaw0.
- Foreground poles/boxes/dashes: dashes BETTER (downtown small); poles/boxes WORSE — defects migrated (us72e90 tree/box/slab, us72e270 pole, tl6880 boxes taller, leemid270 shrub blob).
- US72W median strip: WORSE. Strip slabs present but grey walls + white road/horizon voids at yaw180/270 are equal/worse than R21.
- US72E church/houses/intersection: church BETTER (roof/cross/shrubs, steeple still slab); houses SAME (grey warehouses persist); intersection SAME/WORSE (slabs + cropped pole).
- McLean backdrop: SAME. yaw270 leak fixed, yaw180 grey band + ditch unchanged.
- Lee shade trees: WORSE. Trees bigger in foregrounds, white houses still bleed, flowering shrub/pine still absent, barn persists.
- Downtown props: markings BETTER, props SAME/failed — no mailboxes/hydrants/poles/driveways visible in any yaw; frontage still warehouse slabs; yaw90/270 cameras still in buildings.

Skipped: no re-render/code changes (critic only). Risk: downtown scored on coherence per ref-mismatch; small SV detail (signs, gravestones) read at provided resolution.

# CRITIC ROUND 23 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>`, all 28 opened pair-wise.
Pass = every yaw ≥7. Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV =
residential dtsouth street, render = downtown street) — scored on coherence only, said so.

## 1. Scores (R22 in parentheses)

| spot | yaw | score | R22 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 5 | Guardrail/sign order right, but giant faceted bush blobs right foreground + flat green forest-block slab top-right; SV low continuous treeline. |
| us72w | 90 | 4 | 5 | Highway vanishing point right, but exposed green wall slab spans left background, spaced toy trees, no right guardrail; SV guardrail foreground-to-vanishing. |
| us72w | 180 | 3 | 2 | White void gone and median grass strip reads, but raised grey slab/wall centre-right and no foreground guardrail; SV grass median + bottom-frame guardrail. |
| us72w | 270 | 3 | 2 | Sign/guardrail right and hill trees added, but white patch still across road centre-distance, grey wall left, no bridge; SV wooded bank + bridge left. |
| us72e | 0 | 4 | 5 | Intersection/cemetery/church present, but steeple is a separate tall white tower left of a right-cropped church, pink faceted blob left; SV small spire on roof, treeline backdrop. |
| us72e | 90 | 4 | 3 | Pano keep-out worked: giant trunk/box/glass gone, road+field massing right; but church cropped to left edge and SV field oak right is absent. |
| us72e | 180 | 4 | 4 | Corridor/double-yellow/stop-sign read and walks gone, but cropped giant canopies top corners and long grey warehouse house right persist. |
| us72e | 270 | 2 | 2 | Huge pole fixed, replaced by a huge light-grey pavement slab diagonal centre-left (~35% frame); SV is leafy trees + mown field left, curbed road right. |
| jimmysims | 0 | 3 | 4 | Spaced lollipop/toy-pine trees on bare lawn with sky gaps and cropped corner canopies; SV is a solid forest wall to a gravel/leaf shoulder. |
| jimmysims | 90 | 4 | 4 | Road curve/corridor reads, dome hedge reduced, but open parkland lawns and winding grey ditch right; SV is a shaded woods tunnel both sides. |
| jimmysims | 180 | 2 | 2 | Angular grey trench V still crosses foreground, white streak strips on lawn, spaced trees; SV is solid forest on a leaf-litter bank. |
| jimmysims | 270 | 3 | 4 | Curve reads, but winding grey-blue ditch left foreground, blob-cluster skyline right, cropped canopy top-right; SV wooded curve, leaf-litter banks. |
| mcleanmid | 0 | 4 | 4 | Tree clusters denser, but spaced trunks/dome blobs on flat lawn, cropped canopies, sky gaps; SV dense woods to leaf-litter shoulder. |
| mcleanmid | 90 | 4 | 5 | Strong corridor + double-yellow, dome rows gone, but giant faceted bush blob right verge and cropped canopy top-right; SV canopy closes overhead. |
| mcleanmid | 180 | 2 | 2 | Backdrop raised in claim only: white horizon strip still at centre ground line, giant shrub blobs left foreground, winding ditch loop midground; SV solid woods. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, trees both sides, but open parkland lawns/grey shoulder, no shade tunnel; SV continuous woods both sides. |
| leemid | 0 | 3 | 3 | Pink blob cropped right edge, giant lollipop cropped top-centre, white houses bleed right on lawn; SV pole centre, woods wall, red-flowering shrub right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but pink blob cropped left at long white house, toy pine at road edge, no poles/wires/driveway shade; SV crepe-myrtle + driveway left, poles centre. |
| leemid | 180 | 2 | 2 | Barn gone (white house now), but house sits exposed centre-left on bare lawn; SV brick house hidden in shade trees on a banked, ivy yard. |
| leemid | 270 | 3 | 3 | Pole + grey utility box now present left (matches SV), shrub blob gone, but toy pines, white horizon houses, open lawn; SV dense trees + tall pine centre-right. |
| tl688 | 0 | 4 | 3 | Foreground boxes/mailbox/cylinder gone and beige house with red shutters reads centre; but six spike toy pines behind it, wide dark drive slab, extra horizon houses. |
| tl688 | 90 | 3 | 3 | Junction + distant centre pole vaguely right, but grey slab bottom-left foreground, tiny trees, white long houses right; SV pole+mailbox left foreground, large oaks right. |
| tl688 | 180 | 2 | 2 | Fence wrong-object gone, but empty field: SV pole pair left foreground (~25% frame) and treeline centre-right both absent, only tiny distant trees/houses. |
| tl688 | 270 | 3 | 3 | Curved drive shape left and road corridor right read, but giant lollipop trees left/right, red barn right, dark ditch lines; SV oak over curve, pole right, no barn. |
| downtown | 0 | 4 | 3 | Ref-mismatch/coherence: camera out of buildings, street vanishing centre, poles/wires present, Co91 window frontage right; but giant cropped trees right, slab set back on lawn, empty over-wide road. |
| downtown | 90 | 3 | 1 | Ref-mismatch/coherence: camera-in-wall fixed (from 1), buildings now frame a lawn gap over a road strip; but warehouse slabs set back, no frontage/props, foreground road empty ~45%. |
| downtown | 180 | 3 | 3 | Ref-mismatch/coherence: street vanishing + poles/wires read, but giant tiered pine cropped right foreground and blue slabs at edges, no storefronts/props. |
| downtown | 270 | 3 | 2 | Ref-mismatch/coherence: roof-filled frame fixed to road strip + sidewalk + lawn, but blue gabled building still crowds left edge and no street vanishing/frontage. |

## 2a. DEFECTS — present but wrong (severity first, 16)

1. us72w_yaw90 (+yaw0 top-right): flat green forest-block wall slab exposed behind spaced trees, spanning ~40% of yaw90 frame width as a hard rectangle; yaw0 adds giant faceted bush blobs on the guardrail right foreground. SV: low continuous treeline, no slab edge.
2. us72e_yaw270: huge light-grey pavement slab diagonal across centre-left foreground (~35% of frame) over the field corner. SV: mown grass field + curb curve filling left/bottom.
3. us72w_yaw270: white patch still across the road at centre-distance + long grey wall along the left carriageway. SV: grass bank, bridge, and guardrails left; no white hole, no wall.
4. mcleanmid_yaw180: giant faceted shrub blobs left foreground (largest ~15% of frame) + winding blue-grey ditch loop across midground + thin white horizon strip still visible at the centre ground line.
5. jimmysims_yaw180: angular grey trench in a V across the foreground + two white streak strips on the lawn midground. SV: continuous leaf-litter bank, no trench/streaks.
6. us72w_yaw180: raised grey slab/wall centre-right across the opposite carriageway/median. SV: plain grass median, far guardrail line, solid trees.
7. leemid_yaw0: pink faceted blob cropped at the right edge + giant lollipop cropped top-centre + white houses on open lawn right. SV: pole centre, woods wall to the ground, red-flowering shrub at right edge.
8. leemid_yaw90: pink blob cropped at the left edge against a long white house + tiered toy pine standing at the road edge centre-left. SV: pink crepe-myrtle left, gravel driveway, pole line centre-distance.
9. us72e_yaw0: tall white steeple tower detached (visible gap) left of the brick church, ~2× eave height, while the church itself is cropped by the right frame edge. SV: small white spire attached behind the brown roof.
10. mcleanmid_yaw90: giant faceted bush blob on the right verge foreground + canopy cropped at top-right corner. SV: shaded understory to the road edge, no blob.
11. jimmysims_yaw90/yaw270: winding grey/blue ditch strips persist — right foreground at yaw90, left foreground at yaw270 — plus blob-cluster skyline and a cropped canopy top-right at yaw270. SV: leaf-litter/gravel banks, no ditch ribbons.
12. tl688_yaw90: grey slab corner in the bottom-left foreground (persists) under a wide flat junction. SV: grass verge, pole + mailbox left foreground.
13. tl688_yaw270: red barn right midground (absent in SV) + dark ditch lines along both road edges + giant lollipop trees cropped left/right. SV: leafy oaks, pole right foreground, curved drive under a mid-distance oak.
14. Wrong houses exposed/long: leemid_yaw180 large white house centre-left (~25% frame width) bare on lawn where SV's brick house is hidden in shade; us72e_yaw180 long low grey warehouse house right (~35% width) where SV has small brick/beige houses under trees.
15. tl688_yaw0: row of six thin spike toy pines behind the house + wide dark drive slab running from camera to the house + extra white houses on both horizons. SV: leafy pines/oaks behind/left of the beige house, open lawn.
16. downtown_yaw180/yaw0: giant tiered pine (yaw180) and giant lollipop trees (yaw0) cropped at top-right foreground over the wires. Coherence defect even under ref-mismatch.

## 2b. GAPS — missing density/detail

1. Understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid in every wooded cross-view: flat mown lawn + isolated blobs substitute for SV's forest floor reaching the shoulder (gravel bottom-frame at jimmysims_yaw0, mcleanmid_yaw0).
2. Canopy closure/shade absent: open sky and sunlit parkland everywhere; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90).
3. Poles/wires missing or misplaced: SV pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90, pole pair left foreground tl688_yaw180, pole right foreground tl688_yaw270/yaw90 — all absent in render; us72e_yaw0 pole is right-foreground instead of SV centre-distance.
4. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame guardrail absent, us72w_yaw270 left foreground guardrail and the bridge itself absent.
5. Hero/field trees in wrong form or absent: SV field oak right us72e_yaw90 (~20% frame canopy), large oaks right tl688_yaw90, tall pine centre-right leemid_yaw270, properly-formed pink/red crepe-myrtle leemid_yaw0/90 — renders offer faceted blobs/spike pines or nothing.
6. Church/cemetery backdrop: us72e_yaw0 centre treeline behind the cemetery absent (sky gap), gravestones remain white blocks vs SV's small grey stones under trees at left.
7. House detail (porches, brick/beige variety, roof pitch, driveways): small varied houses SV us72e_yaw180 vs grey blocks; leemid_yaw90 driveway unreadable; tl688_yaw180 houses tiny/distant with no SV treeline context.
8. Downtown frontage/props: poles/wires now present (yaw0/180, credit), but no storefronts at the sidewalk, signs, mailboxes, hydrants or parked context in any yaw; buildings sit as slabs on lawns behind an empty road occupying ~45% of yaw90/270 foregrounds.
9. Ground/road texture flat: uniform green lawn and slate-blue asphalt in all 28 vs SV mottled lawn, warm grey cracked asphalt, leaf litter and dappled shade.

## 3. AF work orders (all 28 views <7; cheapest action first)

AF-086 | us72w_yaw0 | giant faceted bush blobs on guardrail right foreground; SV treeline is low/continuous set back | REPOSE | move bushes out of pano radius / set ≥15m behind guardrail
AF-087 | mcleanmid_yaw90 | giant faceted blob right verge + cropped canopy top-right; SV shaded understory to road edge | REPOSE | move blob/cropping tree out of pano radius
AF-088 | leemid_yaw0 | pink blob cropped right edge + giant lollipop cropped top-centre; SV pole centre, shrub right in-frame | REPOSE | set foreground trees back ≥10m, move pink shrub fully in-frame right
AF-089 | leemid_yaw90 | pink blob cropped left edge + toy pine at road edge; SV crepe-myrtle left, driveway below it | REPOSE | move blob fully in-frame left, remove road-edge pine
AF-090 | downtown_yaw180 | tiered toy pine cropped top-right foreground over wires; coherence only (ref-mismatch) | REPOSE | move pine out of pano radius, smaller street tree set back at sidewalk
AF-091 | us72w_yaw90 | exposed flat green forest-block slab left (~40% width) behind spaced trees; SV continuous low treeline | RESCALE | densify front treeline to road edge, set backing block back/hide slab edge
AF-092 | us72e_yaw180 | canopies cropped top corners + long grey warehouse house right; SV small brick/beige houses under trees | RESCALE | shrink/set back giant trees, clamp house length to SV proportion
AF-093 | jimmysims_yaw90 | open lawns both sides + dome bush centre-left; SV woods tunnel to road edge | RESCALE | close irregular tree lines to both road edges, remove dome bush
AF-094 | mcleanmid_yaw270 | parkland lawns + grey shoulder strip, open sky; SV shaded corridor, canopy overhead | RESCALE | densify canopy to road edge both sides, shaded banks (no dome rows)
AF-095 | leemid_yaw270 | toy pines + white horizon houses left, open lawn; SV tall pine centre-right, dense trees | RESCALE | replace toy pines with SV tall pine at centre-right, hide/set back white houses
AF-096 | tl688_yaw0 | six spike toy pines behind house + wide dark drive slab; SV leafy pines/oaks, open lawn | RESCALE | leafy trees at SV scale/positions behind-left of house, narrow drive to SV width
AF-097 | us72w_yaw180 | grey slab/wall centre-right across median, no foreground guardrail; SV grass median + bottom-frame guardrail | REDESIGN | remove slab, restore grass median + foreground guardrail at SV position
AF-098 | us72w_yaw270 | white road patch centre + grey wall left, bridge absent; SV wooded bank + bridge + guardrails | REDESIGN | remove patch/wall, build bridge + grass bank + left guardrail foreground
AF-099 | us72e_yaw0 | detached tall white steeple tower + church cropped right edge; SV small spire attached on brown roof | REDESIGN | attach spire to church roof, reframe church fully in-frame right, backdrop treeline
AF-100 | us72e_yaw270 | huge grey pavement slab diagonal centre-left ~35% frame; SV grass field + curb curve | REDESIGN | remove slab geometry, restore field grade + curb curve to SV line
AF-101 | jimmysims_yaw180 | grey trench V foreground + white streak strips; SV solid forest bank | REDESIGN | remove trench/streaks, dense forest bank with leaf-litter shoulder across frame
AF-102 | jimmysims_yaw270 | winding grey-blue ditch left foreground + blob skyline right; SV leaf-litter banks both sides | REDESIGN | remove ditch ribbon, bank/understory kit both sides, close canopy over curve
AF-103 | mcleanmid_yaw180 | giant blobs left foreground + ditch loop + white horizon strip centre; SV solid woods | REDESIGN | remove blobs/ditch, close ground edge with dense treeline + understory, no horizon leak
AF-104 | leemid_yaw180 | white house exposed centre-left on bare lawn; SV brick house hidden in shade trees on bank | REDESIGN | recolor brick-red/brown per SV, conceal with dense shade trees, banked ivy yard
AF-105 | tl688_yaw270 | red barn right + ditch lines both edges + giant lollipops; SV oak over curved drive, pole right | REDESIGN | remove barn/ditch lines, oak at SV scale over drive, add right foreground pole
AF-106 | downtown_yaw0 | coherence (ref-mismatch): Co91 slab set back on lawn right, giant trees cropped top, empty road | REDESIGN | storefront frontage at sidewalk line, street trees set back, keep poles/wires
AF-107 | downtown_yaw90 | coherence: warehouse slabs on lawn either side, empty road ~45% foreground, no frontage | REDESIGN | frontage wall at sidewalk (storefronts/signs), narrow perceived road foreground
AF-108 | downtown_yaw270 | coherence: blue gabled building crowds left edge, road is a bottom strip, no vanishing street | REDESIGN | pull building/frontage to sidewalk line opposite, restore street vanishing framing
AF-109 | us72e_yaw90 | SV church left foreground + field oak right (~20% canopy) both absent; open lawns only | NEW | church at SV left-foreground position + large field oak right mid-field
AF-110 | jimmysims_yaw0 | spaced trees on lawn, sky gaps; SV forest wall + underbrush on gravel shoulder | NEW | understory brush wall + gravel/leaf shoulder, densify canopy to ground
AF-111 | mcleanmid_yaw0 | spaced trunks/dome blobs on lawn; SV dense woods + underbrush on leaf-litter shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-110 kit)
AF-112 | tl688_yaw90 | no large oaks right, no pole/mailbox left foreground; SV oaks ~35% frame right | NEW | large oaks right at SV positions, pole + mailbox left foreground
AF-113 | tl688_yaw180 | no poles/treeline; SV pole pair left foreground, treeline centre-right filling frame | NEW | pole pair left at SV positions + treeline centre-right at SV height/density

(28 AFs AF-086–AF-113, one per view <7; all 28 views covered.)

## 4. Verdict + R22 theme deltas

| spot | verdict | R23 scores | R22 | note |
|---|---|---|---|---|
| us72w | FAIL | 4/4/3/3 | 5/5/2/2 | Void/median partly fixed (180/270 +1); exposed forest-block slab + foreground blobs cost yaw0/90 (−1 each) |
| us72e | FAIL | 4/4/4/2 | 5/3/4/2 | Keep-outs fix yaw90 (+1) and yaw270 pole; yaw270 slab + detached steeple tower cost yaw0 (−1) |
| jimmysims | FAIL | 3/4/2/3 | 4/4/2/4 | Dome hedges reduced, but scatter is sparser on lawns; ditch ribbons persist (yaw0/270 −1) |
| mcleanmid | FAIL | 4/4/2/4 | 4/5/2/4 | Dome rows gone; new faceted blob foreground costs yaw90 (−1); yaw180 backdrop/ditch unchanged |
| leemid | FAIL | 3/3/2/3 | 3/3/2/3 | Barn gone, pole/box yaw270 now SV-like, white siding applied — but houses exposed/bleeding, pink blobs cropped; net flat |
| tl688 | FAIL | 4/3/2/3 | 3/3/2/3 | Foreground boxes/mailbox/cylinder gone at yaw0 (+1) and house reads; spike pines + absent oaks/poles cap the rest |
| downtown | FAIL (ref-mismatch) | 4/3/3/3 | 3/1/3/2 | Cameras out of walls/roofs and building-on-pano removed: biggest gainer (+4 total); frontage still slabs on lawns, props absent |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Delta vs R22: 7 views up, 15 flat, 6 down; total 90 vs 88.

R22 fix themes — better/worse:
- Tree scale/density/understory: WORSE. Rows/dome hedges are gone (credit at mcleanmid/leemid corridors), but scatter/clusters sit spaced on bare lawns with sky gaps, giant cropped lollipops and faceted bush blobs in foregrounds, toy spike pines everywhere, and still zero understory/leaf-litter/gravel shoulders in any wooded view.
- Foreground poles/boxes: BETTER (pano keep-outs worked). us72e_yaw90 trunk/box/glass, us72e_yaw270 pole, tl688_yaw0 boxes/mailbox/cylinder, leemid_yaw270 shrub blob and downtown camera-in-wall all cleared. Defects migrated instead: us72e_yaw270 grey slab (~35% frame), mcleanmid_yaw90/180 faceted blobs, leemid_yaw0/90 pink cropped blobs, us72w forest-block slab.
- US72W median/voids: BETTER-partial. us72w_yaw180 white horizon void closed and grass median strip reads; sign/guardrail present yaw0/270. Worse/still: grey wall/slab yaw180 centre-right and yaw270 left, white patch in road yaw270 persists, bridge parapets are guardrails in name only — no bridge geometry, no foreground guardrail yaw180/90.
- Church/houses: WORSE-net. Steeple "attached" reads as a separate tall white tower beside a right-cropped church (us72e_yaw0). US72E houses still long grey blocks yaw180 despite clamping; Lee white siding applied but houses now expose/bleed on lawns (yaw0/90/180) where SV conceals them. One gain: tl688_yaw0 house (beige, red shutters) reads at SV position.
- McLean backdrop/ditch: SAME. Raised backdrop did not close yaw180: white horizon strip, looping ditch and now giant foreground blobs remain; yaw90 ditch gone but blob foreground added.
- Lee barn: BETTER object, SAME score. Red-brown barn removed (white house at yaw180), shade trees exist only as spaced lollipops — house still exposed centre-frame on empty lawn vs SV concealment.
- Downtown camera/frontage: CAMERA BETTER, FRONTAGE SAME. Building-on-pano removal is the round's one clear win (yaw90 1→3, yaw270/0 +1): cameras now sit in the street with poles/wires and Co91 frontage buildings visible. But frontage remains warehouse slabs set back on lawns with no storefronts at the sidewalk and no signs/mailboxes/hydrants — coherence only, still FAIL under ref-mismatch.

Skipped: no re-render/code changes (critic only). Risk: downtown scored on coherence per ref-mismatch; small SV detail (gravestones, signs) read at provided resolution.

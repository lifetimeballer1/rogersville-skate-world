# CRITIC ROUND 24 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>`, all 28 opened pair-wise
(7 spot montages + full-res checks us72e_yaw0, tl688_yaw0, downtown_yaw270).
Pass = every yaw ≥7. Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV =
residential dtsouth street, render = downtown street) — scored on coherence only, said so.

## 1. Scores (R23 in parentheses)

| spot | yaw | score | R23 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Road/guardrail order right and blobs smaller, but spaced lollipops on open lawn + exposed green forest-slab top-right; SV low continuous treeline wall. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median read, but parkland scatter both sides and slab edge left; SV forest walls, guardrail right foreground-to-vanishing. |
| us72w | 180 | 2 | 3 | Stepped grey slab bands across median/opposite carriageway + white horizon void left-centre return; SV grass median + bottom-frame guardrail + woods wall. |
| us72w | 270 | 3 | 3 | Highway + right guardrail/sign read, but white patch still across road centre-distance, grey wall left, bridge absent; SV wooded bank + bridge + guardrails. |
| us72e | 0 | 4 | 4 | Intersection/cemetery/pole/church cluster recognizable, but steeple still a detached white tower (visible gap) left of right-cropped church, pink blob in cemetery; SV small spire on roof. |
| us72e | 90 | 4 | 4 | Road/field massing + distant pole right, but church cropped to a sliver at left edge and SV field oak right absent; foreground road strip empty. |
| us72e | 180 | 4 | 4 | Side-road corridor/double-yellow/houses both sides read, but giant cropped lollipops top corners + long plain white house right; SV small houses under full trees, poles left foreground. |
| us72e | 270 | 3 | 2 | Diagonal grey slab GONE (R23 fix works): grass field + road right + curb line restored; capped by absent SV shade trees left — empty flat lawn. |
| jimmysims | 0 | 3 | 3 | Spaced lollipop/toy-pine parkland on mown hill with sky gaps; SV solid forest wall + underbrush to a pale gravel/leaf shoulder. |
| jimmysims | 90 | 4 | 4 | Road corridor/double-yellow reads, but open lawns + continuous grey ditch ribbon right foreground; SV shaded woods tunnel, leaf banks, no ribbon. |
| jimmysims | 180 | 2 | 2 | More trees than R23 but still spaced on lawn behind angular grey trench V foreground; SV solid forest on leaf-litter bank, no trench. |
| jimmysims | 270 | 3 | 3 | Road curve reads, but winding grey ditch band left foreground + spaced blobs, skyline gaps; SV wooded curve tunnel both sides. |
| mcleanmid | 0 | 4 | 4 | Tree clusters across frame, but spaced trunks on flat lawn + grey strip mid-frame; SV dense woods wall to leaf/gravel shoulder. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow both sides, but open parkland lawns, no canopy closure/shade; SV woods tunnel overhead. |
| mcleanmid | 180 | 2 | 2 | South fill densified (more trees) but foreground is giant tiered pine cones (~20% frame) on lawn + looping ditch; SV deciduous woods wall + understory. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, trees both sides; but grey ditch strip right + parkland lawns, no shade tunnel; SV continuous woods. |
| leemid | 0 | 3 | 3 | Lawn + tree line present, but giant lollipop cropped top-centre, pink sliver cropped right edge, white houses bleed through on lawn; SV pole centre, woods wall to ground, flowering shrub in-frame right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but long white house exposed left (SV: none there), pink sliver cropped left edge, grey ditch right; SV crepe-myrtle + gravel driveway left, pole line centre. |
| leemid | 180 | 2 | 2 | White house still exposed centre-left on bare lawn, spaced lollipops; SV brick house hidden behind one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Road + left pole/box present, but toy pines/lollipops on open lawn, white horizon houses; SV tall pine centre-right + dense trees both sides. |
| tl688 | 0 | 3 | 4 | Beige house w/ red shutters at SV position reads, but a brown pole shaft runs full-height dead-centre (~1 m from camera, no base/crossarm in frame) + wide dark drive slab + spike pines behind roof; SV pole left-distance, leafy trees behind house. |
| tl688 | 90 | 3 | 3 | Junction + distant centre pole vaguely right, but vast empty grass left foreground, tiny trees, white long buildings centre; SV pole+mailbox left foreground, large oaks right (~35% frame). |
| tl688 | 180 | 2 | 2 | Empty field: tiny distant house/trees on horizon only; SV pole pair left foreground (~25% frame) + treeline centre-right filling frame — both still absent. |
| tl688 | 270 | 3 | 3 | Curved drive left + road right read, but giant lollipop cropped left and overscale double brown poles+mailbox merged right foreground; SV oak over drive centre, single pole right-distance. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): street vanishing centre, sidewalk + window frontage right, poles/wires present; but frontage set back, giant trees cropped top-right, over-wide empty road. |
| downtown | 90 | 3 | 3 | Coherence: road strip + buildings frame a lawn gap, but warehouse slabs sit on a grass mound either side, no storefronts at sidewalk, foreground road ~40% empty. |
| downtown | 180 | 3 | 3 | Coherence: street vanishing + poles/wires read, but overscale tiered pine centre-right foreground and grey slabs at edges, no frontage/props. |
| downtown | 270 | 2 | 3 | Coherence: concrete aprons expanded — blue warehouse cropped left edge, apron fills bottom ~40%, street/frontage gone; SV/residential coherence is driveway+grass, here a slab void. |

## 2a. DEFECTS — present but wrong (severity first, 14)

1. tl688_yaw0: brown pole shaft full-height dead-centre (~1 m from camera; no base, crossarm or wires visible) bisecting the hero house + wide dark-grey drive slab from camera to house + spike toy pines directly behind roof. SV: pole left-distance with wires/shadows, leafy pine/oak canopy behind beige house, narrow drive.
2. us72w_yaw180: stepped grey slab bands stacked across median and opposite carriageway (centre-right) + white horizon void reopened left-centre at ground line. SV: plain grass median, far guardrail, solid woods wall, no slabs/void.
3. us72w_yaw0/yaw90: exposed flat green forest-block slab edges — hard rectangle top-right (yaw0) and left background (yaw90) behind spaced trees. SV: low continuous treeline, no slab edge anywhere.
4. us72w_yaw270: white patch still across the road at centre-distance + long raised grey wall along left carriageway. SV: grass bank, bridge, guardrails both sides; no white hole, no wall.
5. us72e_yaw0: white steeple tower still DETACHED (visible sky gap) left of the brick church, ~2× eave height, church cropped by right frame edge; pink faceted blob (~8% frame) standing in the cemetery left. SV: small white spire attached behind brown roof, church fully in-frame right, pink tree smaller under canopy edge.
6. jimmysims_yaw180: angular grey trench in a V across the foreground (~30% frame width). SV: continuous leaf-litter bank meeting the shoulder.
7. Continuous grey ditch ribbons now read as paved paths on lawn: jimmysims_yaw90 right foreground strip to vanishing point, jimmysims_yaw270 left band, mcleanmid_yaw270 right strip, leemid_yaw90 right strip. SV: gravel/leaf banks, no grey ribbons.
8. mcleanmid_yaw180: giant tiered pine-cone trees left foreground (largest ~20% of frame height) — wrong species/form in SV's deciduous woods; small faceted blob centre-right on lawn.
9. leemid_yaw0/yaw90: pink blobs cropped at frame edges (right yaw0, left yaw90) + giant lollipop cropped top-centre (yaw0) + long white house exposed left (yaw90). SV: crepe-myrtle fully in-frame, houses concealed by trees/driveway shade.
10. leemid_yaw180: large plain white house exposed centre-left (~25% frame width) bare on lawn. SV: brick house hidden in shade of one big tree on a banked, ivy-covered yard.
11. us72e_yaw180: canopies cropped at both top corners + long low white warehouse-house right (~35% width). SV: small brick/beige houses under full leafy canopies, pole pair left foreground.
12. tl688_yaw270: overscale merged double brown poles + mailbox occupying right foreground (~15% frame) + giant lollipop cropped top-left. SV: single pole right-distance, oak canopy centre over curved drive.
13. downtown_yaw270: blue-grey warehouse cropped by left edge + concrete apron filling bottom ~40% of frame (apron fix made it worse). Coherence defect under ref-mismatch.
14. us72e_yaw90: church cropped to a ~2%-width sliver at the extreme left edge. SV: church left foreground, ~20% frame width with sign and shrubs.

## 2b. GAPS — missing density/detail

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in EVERY wooded cross-view: spaced trunks on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder. The ×1.8 near band does not read at the ground line in any yaw.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame guardrail absent, us72w_yaw270 left guardrail + bridge geometry absent.
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90/270, pole pair left foreground tl688_yaw180, pole+mailbox left foreground tl688_yaw90. (tl688_yaw0/270 poles now present but as defects #1/#12.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270, large oaks right tl688_yaw90, treeline centre-right tl688_yaw180, tall pine centre-right leemid_yaw270, big shade tree leemid_yaw180 — renders offer lawn, lollipops or toy pines.
6. Cemetery backdrop: us72e_yaw0 centre treeline behind stones absent (sky gap); gravestones are white blocks vs SV's small grey stones under trees.
7. House detail/variety: porches, brick/beige mix, roof pitch, driveways missing everywhere (us72e_yaw180, leemid_yaw90 driveway unreadable, tl688_yaw180 houses tiny/distant with no context).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, signs, mailboxes or hydrants in any yaw; buildings are slabs on lawns/mounds behind empty road/apron foregrounds.
9. Ground/road texture flat: uniform green lawn + slate-blue asphalt in all 28 vs SV mottled lawn, warm grey cracked asphalt, leaf litter, dappled shade.

## 3. AF work orders (all 28 views <7; cheapest action first)

AF-114 | us72w_yaw0 | exposed green forest-slab rectangle top-right + spaced lollipops on lawn; SV low continuous treeline | RESCALE | densify front treeline to ground line, set backing block back so no slab edge shows
AF-115 | us72w_yaw90 | slab edge left background + no right guardrail; SV forest walls + guardrail foreground-to-vanishing | RESCALE | close treeline both sides to road edge, add right guardrail at SV line off pano radius
AF-116 | us72w_yaw180 | stepped grey slabs across median + white horizon void left; SV grass median + bottom guardrail + woods | REDESIGN | remove slab bands, restore flat grass median, close horizon with treeline, foreground guardrail
AF-117 | us72w_yaw270 | white road patch centre-distance + grey wall left, no bridge; SV wooded bank + bridge + guardrails | REDESIGN | remove patch/wall, build bridge + grass bank + left guardrail foreground
AF-118 | us72e_yaw0 | detached white steeple tower w/ gap + church cropped right + pink blob in cemetery; SV small spire on roof, church in-frame | REDESIGN | attach spire to nave roof, shift church fully in-frame, treeline behind cemetery, shrink pink tree under canopy
AF-119 | us72e_yaw90 | church sliver at left edge + SV field oak right absent; open lawns | REPOSE | move church into SV left-foreground position (keep out of pano radius), add large field oak right at SV scale
AF-120 | us72e_yaw180 | cropped giant canopies top corners + long white warehouse house right; SV small houses under trees, poles left | RESCALE | shrink/set back corner trees ≥10 m, clamp house to SV length, brick/beige recolor, pole pair left foreground
AF-121 | us72e_yaw270 | slab fixed ✓ but SV shade trees left (~35% frame canopy) absent — empty flat field | NEW | large shade trees left foreground at SV positions/scale, curb curve to SV line
AF-122 | jimmysims_yaw0 | spaced parkland trees on lawn, sky gaps; SV forest wall + underbrush on gravel shoulder | NEW | understory brush wall to ground + gravel/leaf shoulder, densify canopy across frame
AF-123 | jimmysims_yaw90 | open lawns + continuous grey ditch ribbon right; SV woods tunnel to road edge | RESCALE | close tree lines to both road edges, replace ditch ribbon with leaf/gravel bank (grass-skirt material, no grey strip)
AF-124 | jimmysims_yaw180 | grey trench V foreground + spaced trees on lawn; SV solid forest bank | REDESIGN | remove trench/streaks, dense forest bank + understory + leaf shoulder across frame
AF-125 | jimmysims_yaw270 | grey ditch band left foreground + skyline gaps; SV wooded curve tunnel | REDESIGN | remove ditch ribbon, leaf banks both sides, close canopy over curve
AF-126 | mcleanmid_yaw0 | spaced trunks on lawn + grey strip; SV dense woods to leaf-litter shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-122 kit), densify to ground line
AF-127 | mcleanmid_yaw90 | parkland lawns both sides, open sky; SV canopy tunnel overhead | RESCALE | densify canopy to road edge both sides with shaded banks, no dome/spaced rows
AF-128 | mcleanmid_yaw180 | giant tiered pine cones foreground (wrong species) + ditch loop; SV deciduous woods wall | REDESIGN | replace pine cones with deciduous canopy at SV scale/setback, remove ditch loop, understory wall to ground
AF-129 | mcleanmid_yaw270 | grey ditch strip right + parkland lawns; SV shaded corridor both sides | RESCALE | ditch strip → grass/leaf bank, densify canopy to road edges
AF-130 | leemid_yaw0 | pink blob cropped right edge + lollipop cropped top-centre + houses bleed through; SV pole centre, woods wall, shrub in-frame | REPOSE | set foreground trees back ≥10 m, pink shrub fully in-frame right, pole centre-distance, densify woods wall to ground
AF-131 | leemid_yaw90 | pink sliver cropped left at exposed long white house + grey ditch right; SV crepe-myrtle + dirt driveway left, poles centre | REPOSE | pink tree fully in-frame left at SV size, conceal/shrink house, add gravel driveway + pole line, ditch → grass bank
AF-132 | leemid_yaw180 | white house exposed centre-left on bare lawn; SV brick house hidden by big shade tree on bank | REDESIGN | recolor brick brown-red per SV, one large shade tree over house at SV position, banked ivy yard
AF-133 | leemid_yaw270 | toy pines + white horizon houses, open lawn; SV tall pine centre-right + dense trees | RESCALE | tall pine centre-right at SV height, densify both-side trees to road edge, set back horizon houses
AF-134 | tl688_yaw0 | pole shaft dead-centre full-height + wide dark drive slab + spike pines behind roof; SV pole left-distance, leafy trees, narrow drive | REPOSE | move pole to SV left-distance position (out of pano centre), narrow drive to SV width, leafy pine/oak behind-left of house (cypress swap not visible — replace spikes)
AF-135 | tl688_yaw90 | empty grass left foreground, tiny trees, no pole/mailbox/oaks; SV pole+mailbox left, oaks right ~35% | NEW | pole + mailbox left foreground at SV positions, large oaks right at SV scale
AF-136 | tl688_yaw180 | no poles, no treeline; SV pole pair left foreground + treeline centre-right | NEW | pole pair left at SV positions + treeline centre-right at SV height/density
AF-137 | tl688_yaw270 | double overscale poles+mailbox merged right + giant lollipop cropped left; SV single pole right-distance, oak centre | REPOSE | single pole at SV distance right, oak at SV scale over curved drive centre, shrink/set back left tree
AF-138 | downtown_yaw0 | coherence (ref-mismatch): frontage slabs set back on lawn right, giant cropped trees, empty over-wide road | REDESIGN | storefront frontage at sidewalk line, street trees set back/smaller, keep poles/wires
AF-139 | downtown_yaw90 | coherence: warehouse slabs on grass mound both sides, no frontage, road ~40% foreground | REDESIGN | frontage wall at sidewalk (storefronts/signs), level the mound, narrow perceived road foreground
AF-140 | downtown_yaw180 | coherence: overscale tiered pine centre-right foreground over wires, slabs at edges | REPOSE | move pine out of pano radius, smaller street tree set back at sidewalk, frontage at sidewalk line
AF-141 | downtown_yaw270 | coherence: cropped warehouse left + concrete apron bottom ~40%, no street/frontage | REDESIGN | cap apron to building footprint (grass/street to sidewalk line), pull warehouse off left edge, restore street vanishing framing

(28 AFs AF-114–AF-141, one per view <7; all 28 views covered.)

## 4. Verdict + R23 theme deltas

| spot | verdict | R24 scores | R23 | note |
|---|---|---|---|---|
| us72w | FAIL | 4/4/2/3 | 4/4/3/3 | yaw180 void/slabs regress (−1); slab edges + white patch persist |
| us72e | FAIL | 4/4/4/3 | 4/4/4/2 | yaw270 slab capped ✓ (+1); church still detached, trees still absent |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | Fill denser at yaw180, closure/understory still zero — flat |
| mcleanmid | FAIL | 4/4/2/4 | 4/4/2/4 | South fill densified but as wrong-species pine cones — flat |
| leemid | FAIL | 3/3/2/3 | 3/3/2/3 | Pink blobs smaller but still cropped; white houses still exposed — flat |
| tl688 | FAIL | 3/3/2/3 | 4/3/2/3 | Centre pole at yaw0 (−1) outweighs pole adds at yaw270 |
| downtown | FAIL (ref-mismatch) | 4/3/3/2 | 4/3/3/3 | Aprons expanded at yaw270 (−1); frontage still slabs on lawns |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Delta vs R23: 1 view up, 24 flat, 3 down; total 88 vs 90.

R23 fix themes — improved/worsened:
- Forest closure/understory: SAME (density counts up in fills, closure not). Near-band ×1.8 and taller far rows do not read at the ground line: every wooded cross-view (us72w_yaw0, jimmysims_yaw0/180, mcleanmid_yaw0/180, leemid_yaw0) is still spaced trunks on mown lawn with sky between them and zero understory/leaf-litter. Taller far rows only raise the skyline; slab edges now show above them at us72w.
- Bush blobs: IMPROVED. Giant foreground faceted blobs at us72w_yaw0 and mcleanmid_yaw90 are gone/smaller and set back. Remaining: pink blobs still cropped at frame edges (leemid_yaw0 right, leemid_yaw90 left, us72e_yaw0 cemetery).
- Ditch strips (rural skirt grass): WORSENED. Grass-skirt material did not hide them — continuous grey ribbons now run unbroken along jimmysims_yaw90/270, mcleanmid_yaw270, leemid_yaw90 and read as paved paths on the lawn. SV has gravel/leaf banks, never a grey strip.
- US72W slab/median/voids: WORSENED. yaw180 regressed: stepped grey slab bands across the median/opposite carriageway and the white horizon void (closed in R23) is back left-centre. yaw270 white road patch + grey left wall persist; no bridge, no foreground guardrail at yaw180/90. LotUS72 pad cap is not visible in any us72w yaw.
- Church: SAME. Full-res us72e_yaw0: nave shrink did not attach the spire — white tower still stands detached with a visible sky gap left of a right-cropped brick nave, ~2× eave height. Identical defect to R23 #9.
- us72e270 slab: IMPROVED (the round's one clean win). The diagonal light-grey pavement slab (~35% of R23 frame) is capped/gone; grass field + curbed road right now read. Score 2→3, held down only by the still-absent SV shade trees left.
- tl688 poles/treeline (+cypress swap): WORSENED. Poles were added in the wrong places/scales: dead-centre full-height shaft at yaw0 (new worst defect), merged overscale double pole at yaw270. Treeline at yaw180 still absent (tiny horizon trees only), oaks at yaw90 still absent, and the cypress swap is invisible — the same spike toy pines stand behind the yaw0 house roof.
- Downtown frontage (aprons): WORSENED. Aprons expanded instead of frontage: yaw270 is now ~40% bare concrete apron with the warehouse cropped at the left edge; yaw90 slabs still sit on a grass mound set back from the sidewalk. Only yaw0 frontage-at-sidewalk reads. Coherence only under ref-mismatch.

Skipped: no re-render/code changes (critic only). Risk: downtown scored on coherence per ref-mismatch; montages downscaled to 640 px/frame with full-res spot-checks on the three load-bearing claims (church gap, tl688 pole, downtown apron).

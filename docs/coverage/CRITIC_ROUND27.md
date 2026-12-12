# CRITIC ROUND 27 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame. Anchors: 9-10 near-photo arrangement; 7-8 right
objects/proportions/colours, recognizably same place despite stylization;
5-6 rough massing; 3-4 generic/wrong-scale; 1-2 wrong scene.
Pass = every yaw ≥7. Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV =
residential dtsouth street, render = downtown street) — coherence only,
said so on every downtown row below.

R6 claims checked against the pixels: (1) terrain texture pinned to
grass_ground, ditch faces not blue-grey; (2) Jimmy leaf-path material
brown, white streaks gone; (3) US72W creek fill+ribbon closed to the
carriageway, white void gone. Verdict: **none landed visually** in any
load-bearing view — see §4 audit. Scores are unchanged from R26 on every
view, which corroborates the pixel evidence.

## 1. Scores

| spot | yaw | score | R26 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Guardrail + brown sign-left + road order right, but spaced lollipops on bare lawn hill and flat green slab rectangle top-right; SV low continuous treeline wall behind guardrail. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median + pole line read, but green slab edge top-left background, white horizon patch far-right, no right guardrail foreground; SV forest walls + guardrail to vanishing point. |
| us72w | 180 | 2 | 2 | Stepped grey slab bands across median/opposite carriageway centre-right + white horizon void left-centre; SV grass median foreground, huge bottom-frame guardrail, woods wall. |
| us72w | 270 | 3 | 3 | White trapezoid patch still across road centre-distance + long grey wall left carriageway, no bridge/bank ribbon; SV wooded bank, bridge centre-left, guardrails both sides, sign right. |
| us72e | 0 | 4 | 4 | Cemetery left + side road centre + pole right arrangements right, but tall white corner-tower steeple, church cropped by right edge, pink dome blob in cemetery, oversize white cube stones; SV small ridge spire, church in-frame, small grey stones under trees. |
| us72e | 90 | 4 | 4 | Road/field massing + poles right read, but church is a sliver at left edge, SV field oak right absent, white slab bar floating bottom-centre foreground; SV church ~20% width left with sign/shrubs. |
| us72e | 180 | 4 | 4 | Side-road double-yellow + houses both sides read, but canopies cropped at top corners, long plain white house right (~35% width), no pole pair left foreground; SV small brick/beige houses under full trees, poles left. |
| us72e | 270 | 3 | 3 | Road right + flat field read, but SV shade trees left (~35% frame canopy) absent — bare lawn, distant grey house row, white cube stones along right road edge; SV mature oaks over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Spaced lollipops/toy pines on pale lawn with sky gaps + wide dark-grey band mid-frame; SV solid forest wall + underbrush to pale gravel/leaf shoulder, no band. |
| jimmysims | 90 | 4 | 4 | Road corridor + double-yellow reads, trees both sides set back, but open parkland lawns, white patches left of road, winding blue-grey ditch ribbon right to vanishing point; SV shaded woods tunnel, leaf banks to road edge. |
| jimmysims | 180 | 2 | 2 | Angular blue-grey trench across ~90% of foreground width + two thin white litter streaks on lawn + dark band bottom edge; SV solid forest on brown leaf-litter bank, no trench, no white strips. |
| jimmysims | 270 | 3 | 3 | Road curve right reads, but blue-grey ditch ribbon left foreground + patchy dark/green shoulder slabs centre-left, sky gaps; SV wooded curve tunnel with leaf banks both sides. |
| mcleanmid | 0 | 3 | 3 | Spaced trunks/toy pines on flat lawn with sky between canopies + wide dark-grey band across lower third; SV dense woods wall to leaf/gravel shoulder, road only at bottom edge. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, trees both sides set back; open sunlit parkland, dark-grey side strips, large blue shadow blob on road right-centre, no canopy closure; SV woods tunnel overhead with dappled shade. |
| mcleanmid | 180 | 2 | 2 | Giant spiked tiered pine-cones left foreground (largest ~35% frame height, wrong species) + blue-grey ditch loop ribbon mid-ground + white slab line bottom edge; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, tree rows both sides; wide dark-grey shoulder strips both sides, parkland lawns, no shade; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Giant lollipops cropped top, pink blob cropped at bottom-right corner, white blue-window houses bleeding through trees right, dark-grey band mid-frame, no centre pole; SV pole centre, woods wall to mown grass, pink crepe fully in-frame right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but long white house exposed left, pink sliver cropped at its left edge, white slab patch left of road, dark strip right, no poles/wires; SV pink crepe-myrtle + gravel driveway left foreground, pole line centre. |
| leemid | 180 | 2 | 2 | Foreground ~35% dark-grey band, large plain white house exposed centre-left on bare lawn between lollipops; SV brick house hidden behind one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Road right + pole/box left present (no wires), but toy pines, white horizon houses left/centre, wide dark-grey left shoulder, open lawns; SV tall pine centre-right, dense trees, poles+wires both sides. |
| tl688 | 0 | 4 | 4 | Beige house + red shutters at SV centre position + open field read, but house too large/close, wide dark-grey drive slab right foreground to the house, spike toy pines behind roof, no big tree left; SV smaller house, leafy canopy behind, pale gravel drive horizontal right. |
| tl688 | 90 | 3 | 3 | Junction + pole centre-distance vaguely right, but vast empty grass left foreground, tiny trees, grey slab corner bottom-left, white warehouse right; SV pole+mailbox left foreground, large oaks right (~35% frame). |
| tl688 | 180 | 2 | 2 | Empty field: tiny distant house/trees on horizon, thin road curve left; SV pole pair left foreground with wires/shadows + treeline centre-right filling frame — both absent. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left read, but overscale poles right foreground (one huge cropped at top + two merged with mailbox at right edge) and giant cropped lollipop left-centre; SV single pole right-distance, broad oak over curved drive centre. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): street vanishing centre, sidewalks, long tan window frontage right, wires left; but frontage set back on lawn behind sidewalk, giant double-lollipop tree right foreground cropped top, road foreground ~40% empty. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): road strip foreground + two large slabs either side read as a street edge, but warehouse blocks sit on a grass mound set back from sidewalk, no storefronts at the line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalks + wires read, but overscale tiered pine right foreground (~40% frame height) over wires, blue-grey slabs at both edges set back on lawn, no frontage. |
| downtown | 270 | 3 | 3 | Coherence (ref-mismatch): thin sidewalk strip (no apron void) ✓, but blue-grey warehouse cropped by left edge, low tan building centre + white houses right set back on empty lawn, no frontage at sidewalk. |

## 2a. DEFECTS — present but wrong (severity first, 16)

1. us72w_yaw180: stepped grey slab bands stacked across the median and opposite carriageway (centre-right) + bright white horizon void at the ground line left-centre. SV: plain grass median, far guardrail, solid woods wall, no slabs, no void.
2. us72w_yaw270: white trapezoid patch still across the road at centre-distance + long raised grey wall along the left carriageway; no bridge, no creek-bank ribbon or fill reaching the carriageway edge despite the R6 claim. SV: grass bank, bridge parapet, guardrails both sides.
3. jimmysims_yaw180: angular blue-grey trench ribbon in a V across the foreground (~90% frame width) — the R6 "terrain pinned to grass_ground" fix is not in this render — plus two thin white litter streaks on the lawn (R6 brown leaf-path material not visible) and a flat dark band along the bottom edge. SV: continuous brown leaf-litter bank, no trench, no white strips.
4. Blue-grey ditch ribbons still read as paved/glass channels: jimmysims_yaw90 right winding ribbon to the vanishing point, jimmysims_yaw270 left foreground ribbon, mcleanmid_yaw180 pale blue-grey loop across the mid-ground. SV at all three: gravel/leaf-litter banks, never a blue-grey strip. The R6 terrain pin did not change these faces.
5. Wide flat dark-grey bands read as asphalt aprons where SV has grass/leaf/gravel: mcleanmid_yaw0 lower third, leemid_yaw0 mid-frame, leemid_yaw180 foreground ~35%, jimmysims_yaw0 mid-frame, jimmysims_yaw180 bottom edge, plus dark shoulder strips mcleanmid_yaw90/270, leemid_yaw90/270, jimmysims_yaw270, tl688_yaw270 roadside strips. No upright brown litter ribbon is discernible anywhere — the R6 Jimmy leaf-path fix does not read in any Jimmy view.
6. us72w_yaw0/yaw90: exposed flat green forest-block slab edges — hard rectangle top-right (yaw0) and top-left background (yaw90) behind spaced trees, plus a white horizon patch far-right at yaw90. SV: low continuous treeline, no slab edge anywhere.
7. us72e_yaw0: steeple is a tall white tower (~2× eave height) abutting the nave corner instead of SV's small spire on the roof ridge; brick church still cropped by the right frame edge (~10% visible); pink faceted dome blob stands in the cemetery; gravestones are oversize white cubes vs SV small grey stones under trees.
8. us72e_yaw90: white slab bar floating bottom-centre foreground (~12% frame width) + church reduced to a brick sliver at the left edge. SV: church ~20% of frame width left foreground with sign and shrubs, no slab.
9. mcleanmid_yaw180: giant spiked tiered pine-cones left foreground (largest ~35% of frame height) — wrong species/form in SV's deciduous woods — with a white slab line along the bottom frame edge.
10. leemid_yaw0/yaw90: pink blobs still cropped at frame edges (bottom-right corner yaw0, left edge at the exposed house yaw90) + giant lollipops cropped at top (yaw0). SV: crepe-myrtle fully in-frame, pink-green with red flowers, ~15-20% of frame.
11. leemid_yaw180: large plain white house exposed centre-left (~25% frame width) bare on flat lawn. SV: brick (brown-red) house hidden in the shade of one big tree on a banked, ivy-covered yard — wrong colour, wrong exposure, wrong tree.
12. leemid_yaw90: white slab patch left of the road at the house + long white house exposed left with blue windows. SV: gravel driveway and grass verge there, no slab, crepe-myrtle foreground.
13. us72e_yaw180: canopies cropped at top corners + long low white warehouse-house right (~35% width) with blue windows. SV: small brick/beige houses of varied pitch under full leafy canopies, pole pair left foreground.
14. tl688_yaw0: wide dark-grey drive slab fills right foreground camera-to-house (hard-edged perspective slab) + spike tiered toy pines directly behind the roof. SV: narrow pale gravel drive running horizontally right, leafy pine/oak canopy behind the beige house.
15. tl688_yaw270: overscale poles occupy the right foreground — one frameless pole cropped at top centre-right plus two merged poles with a black mailbox box at the right edge (~15% frame combined) — and a giant heart-shaped lollipop cropped left-of-centre. SV: single pole at right-distance with wires, broad oak canopy centre over the curved drive.
16. Downtown, coherence only (ref-mismatch): warehouse cropped by the left edge at yaw270, slabs set back on lawn/mound with no frontage at the sidewalk line at yaw90/180/270, overscale tiered pine over the wires at yaw180, giant cropped double-lollipop at yaw0. Internal coherence defect, not scored against dtsouth content.

## 2b. GAPS — missing density/detail (9)

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in EVERY wooded cross-view: spaced trunks (incl. toy tiered pines) on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder. No ground-line closure in any yaw.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90/270). No dappled shade on asphalt anywhere.
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame and far guardrails absent, us72w_yaw270 bridge + left guardrail absent (right guardrail present only in distance).
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90, wires on the leemid_yaw270 left pole, pole pair left foreground tl688_yaw180, pole+mailbox left foreground tl688_yaw90, pole pair left foreground us72e_yaw180. (tl688_yaw270 poles present but as defect #15.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270, large oaks right tl688_yaw90, treeline centre-right tl688_yaw180, tall pine centre-right leemid_yaw270, big shade tree leemid_yaw180, big leafy tree left + tall pines tl688_yaw0 — renders offer bare lawn, lollipops or toy pines.
6. Cemetery backdrop: us72e_yaw0 centre treeline behind the stones absent (sky gap); stones white/oversize vs SV small grey stones under canopy shade.
7. House detail/variety: porches, brick/beige mix, roof pitch, chimneys, driveways missing or generic everywhere (us72e_yaw180 long white house, leemid_yaw180 white-not-brick, leemid_yaw90 unreadable driveway, tl688_yaw180 houses tiny on horizon with no context).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, signs, awnings, mailboxes or hydrants in any yaw; buildings are window-strip slabs set back on lawns/mounds behind empty road foregrounds.
9. Ground/road texture flat: uniform green lawn + slate-blue asphalt with dark dash flecks in all 28 vs SV mottled/warm lawn, warm grey cracked asphalt, leaf litter, gravel shoulders. Litter carpets still read as flat dark bands or white streaks (defects #3/#5), not upright brown leaf litter.

## 3. AF work orders (28 views <7; AF-198–AF-225, spot order)

AF-198 | us72w_yaw0 | exposed green forest-slab rectangle top-right + spaced lollipops on lawn; SV low continuous treeline wall, guardrail + grass verge | RESCALE | densify front treeline to ground line, push backing block back/off-frame so no slab edge shows
AF-199 | us72w_yaw90 | slab edge top-left + white horizon patch far-right + no right guardrail; SV forest walls both sides + guardrail foreground-to-vanishing | RESCALE | close treeline to road edge both sides, hide slab edge/patch, add right guardrail at SV line
AF-200 | us72w_yaw180 | stepped grey slabs across median/opposite carriageway + white horizon void left; SV grass median, bottom guardrail, woods wall | REDESIGN | remove slab bands, restore flat grass median, close horizon with treeline, foreground guardrail
AF-201 | us72w_yaw270 | white road patch centre-distance + grey wall left, no bridge/bank ribbon visible; SV wooded bank + bridge + guardrails both sides | REDESIGN | remove patch/wall, build bridge + grass creek bank filling to carriageway edge + left guardrail (R6 fill not visible)
AF-202 | us72e_yaw0 | white corner-tower steeple ~2× eave height + church cropped right + pink dome in cemetery + white cube stones, no treeline behind cemetery; SV small spire on ridge, church in-frame, small grey stones under trees | REDESIGN | shrink spire onto nave ridge, shift church fully in-frame, treeline behind cemetery, shrink pink tree, grey smaller stones
AF-203 | us72e_yaw90 | church sliver at left edge + SV field oak right absent + white slab bar bottom-centre; SV church left foreground ~20% width with sign/shrubs | REPOSE | move church to SV left-foreground position, add large field oak right at SV scale, delete foreground slab
AF-204 | us72e_yaw180 | cropped giant canopies top corners + long white house right ~35% width, blue windows, no pole pair left; SV small brick/beige houses under trees, poles left | RESCALE | shrink/set back corner trees, clamp house to SV length and recolor brick/beige, pole pair left foreground
AF-205 | us72e_yaw270 | SV shade trees left (~35% canopy) absent, empty flat field + grey house row + white stones on right road edge; SV mature oaks over mown field to curb | NEW | large shade trees left foreground at SV positions/scale, curb curve to SV line, recolor/shrink house row, remove road-edge stones
AF-206 | jimmysims_yaw0 | spaced parkland trees, sky gaps, wide dark-grey band; SV forest wall + underbrush to pale gravel/leaf shoulder | NEW | understory brush wall to ground + pale gravel/leaf shoulder, densify canopy, band → grass/leaf (R6 skirt/band not visible)
AF-207 | jimmysims_yaw90 | open lawns + blue-grey ditch ribbon right + white road patches left + dark shoulder slabs; SV woods tunnel to road edge, leaf banks | RESCALE | close tree lines to both road edges, ditch ribbon → flat grass/leaf bank, remove white patches, slabs → leaf banks
AF-208 | jimmysims_yaw180 | blue-grey trench V foreground + white litter streaks + spaced trees on lawn; SV solid forest bank on brown leaf carpet | REDESIGN | remove trench and white streaks, dense forest bank + understory + upright brown leaf-litter shoulder across frame (R6 fixes not visible)
AF-209 | jimmysims_yaw270 | blue-grey ditch left foreground + patchy dark shoulder slabs + sky gaps; SV wooded curve tunnel, leaf banks both sides | REDESIGN | remove ditch ribbon/patchy slabs, leaf banks both sides, close canopy over curve
AF-210 | mcleanmid_yaw0 | spaced trunks on lawn, sky gaps, wide dark-grey band lower third; SV dense woods to leaf/gravel shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-206 kit), densify to ground line, band → brown litter/grass
AF-211 | mcleanmid_yaw90 | parkland lawns both sides, open sky, dark-grey side strips, blue shadow blob on road; SV canopy tunnel overhead | RESCALE | densify canopy to road edge both sides, strips → grass/leaf banks, remove blob artifact
AF-212 | mcleanmid_yaw180 | giant tiered pine cones foreground (wrong species) + blue-grey ditch loop + white bottom slab line; SV deciduous woods wall | REDESIGN | replace pine cones with deciduous canopy at SV scale/setback, remove ditch loop and slab line, understory wall to ground
AF-213 | mcleanmid_yaw270 | wide dark-grey shoulder strips both sides + parkland lawns; SV shaded corridor both sides | RESCALE | strips → grass/leaf banks, densify canopy to road edges
AF-214 | leemid_yaw0 | pink blob cropped bottom-right + lollipop cropped top-centre + white houses through trees, no pole centre; SV pole centre, woods wall, pink crepe in-frame right | REPOSE | set foreground trees back, pink shrub fully in-frame right at SV size, pole centre-distance, densify woods, conceal houses
AF-215 | leemid_yaw90 | pink sliver cropped left at long white house + white slab patch, no poles; SV crepe-myrtle + gravel driveway left, pole line centre | REPOSE | pink tree fully in-frame left, delete white slab, conceal/shrink house, gravel driveway + poles/wires, dark strip → grass bank
AF-216 | leemid_yaw180 | white house exposed centre-left on bare lawn + dark-grey foreground band ~35%; SV brick house hidden by big shade tree on ivy bank | REDESIGN | recolor brick brown-red, one large shade tree over house at SV position, band → banked ivy lawn
AF-217 | leemid_yaw270 | toy pines + white horizon houses + wide grey left shoulder, pole present but wire-less; SV tall pine centre-right, dense trees, wires | RESCALE | tall pine centre-right at SV height, densify both-side trees to edge, shoulder → grass/leaf, set back houses, add wires
AF-218 | tl688_yaw0 | wide dark drive slab right foreground + spike pines behind roof + empty lawn left; SV narrow pale gravel drive, leafy canopy behind beige house, big tree left | REDESIGN | narrow drive to SV width in pale gravel, leafy pine/oak behind house, big leafy tree left (keep centre pole out)
AF-219 | tl688_yaw90 | empty grass left foreground, tiny trees, grey slab corner bottom-left, no pole/mailbox left, no oaks right; SV pole+mailbox left foreground, oaks right ~35% | NEW | pole + mailbox left foreground at SV positions/scale, large oaks right, delete slab corner
AF-220 | tl688_yaw180 | no poles, no treeline, tiny horizon house; SV pole pair left foreground + treeline centre-right | NEW | pole pair left at SV positions + treeline centre-right at SV height/density
AF-221 | tl688_yaw270 | overscale poles (one cropped top + two merged with mailbox) right foreground + giant heart lollipop left-centre; SV single pole right-distance, oak centre over curved drive | REPOSE | single pole at SV distance right with wires, oak at SV scale over drive centre, shrink/set back left tree, mailbox to SV size
AF-222 | downtown_yaw0 | coherence (ref-mismatch): frontage set back on lawn right, giant cropped double-lollipop right, road ~40% empty foreground | REDESIGN | storefront frontage at sidewalk line right, smaller set-back street tree, keep wires/pole line
AF-223 | downtown_yaw90 | coherence (ref-mismatch): warehouse slabs on grass mound both sides set back, no frontage, road strip foreground | REDESIGN | frontage walls at sidewalk with storefronts/signs, level mound to sidewalk grade
AF-224 | downtown_yaw180 | coherence (ref-mismatch): overscale tiered pine right foreground over wires, slabs set back at edges | REPOSE | move pine out of pano radius, smaller street tree at sidewalk, frontage at sidewalk line
AF-225 | downtown_yaw270 | coherence (ref-mismatch): warehouse cropped left edge, buildings set back on open lawn, no frontage (thin sidewalk ✓ keep) | REDESIGN | pull warehouse fully in-frame, extend frontage to sidewalk line across lawn gap

## 4. Verdict + delta vs R26

| spot | verdict | R27 scores | R26 | note |
|---|---|---|---|---|
| us72w | FAIL | 4/4/2/3 | 4/4/2/3 | Creek fill/bank ribbon not visible; white patch + slabs + horizon void persist — flat |
| us72e | FAIL | 4/4/4/3 | 4/4/4/3 | Church/stones/pink blob/slab defects persist — flat |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | Blue-grey trench/ribbons + white streaks persist — flat |
| mcleanmid | FAIL | 3/4/2/4 | 3/4/2/4 | Dark bands + pine cones + ditch loop persist — flat |
| leemid | FAIL | 3/3/2/3 | 3/3/2/3 | Pink crops + exposed white houses + dark bands persist — flat |
| tl688 | FAIL | 4/3/2/3 | 4/3/2/3 | Drive slab + overscale poles persist — flat |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/3 | 4/3/3/3 | Setback slabs/no frontage persist — flat |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Total 89/280 vs R26 89.
Delta vs R26: 0 up, 0 down, 28 flat.
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89 → R27 89.
Seven rounds oscillating ~89 with no net progress; best view still 4.

R6 material-fix audit (visual only):
- Terrain texture pinned to grass_ground, ditch faces not blue-grey: NOT
  LANDED. Blue-grey channel faces still at jimmysims_yaw90 (right ribbon
  to vanishing point), yaw180 (full-width trench V), yaw270 (left ribbon),
  mcleanmid_yaw180 (mid-ground loop). Elsewhere the skirt still reads as
  flat dark-grey bands (defect #5), not grass-green. No view improved.
- Jimmy leaf-path material brown, white streaks gone: NOT LANDED. Two
  white diagonal streaks still on the jimmysims_yaw180 lawn, white patches
  still left of the road at yaw90, and no upright brown litter ribbon is
  discernible in any Jimmy view — shoulders remain flat dark-grey slabs.
  Score impact: none (jimmysims unchanged 3/4/2/3).
- US72W creek fill+ribbon closed to carriageway, white void gone: NOT
  LANDED. yaw270 still shows the white trapezoid patch across the road
  and the raised grey left wall with no bridge or bank ribbon; yaw180
  still shows stepped slabs + white horizon void. Score impact: none
  (us72w unchanged 4/4/2/3).

Skipped: no re-render/code changes (critic only, per brief). Risk: downtown
scored on coherence per ref-mismatch — its scores say nothing about the
dtsouth SV content, and no downtown view can pass against that ref.

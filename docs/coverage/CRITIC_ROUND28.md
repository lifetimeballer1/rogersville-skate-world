# CRITIC ROUND 28 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame, scored independently (not copied from R27). Anchors:
9-10 near-photo arrangement; 7-8 right objects/proportions/colours,
recognizably same place despite stylization; 5-6 rough massing;
3-4 generic/wrong-scale; 1-2 wrong scene. Pass = every yaw ≥7.
Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV = residential dtsouth
street, render = downtown street) — coherence only, said so per row.

Post-R27 changes claimed (specular-zero materials, OSM-polygon water /
no full-rect plane, swale floor clamp, finer terrain UV grain, house
caps 480 / metal_barn 195→5, downtown props/poles/trees/aprons, rural
tail planting) checked against pixels in §4: brown shoulder bands are
the only visible recolour (grey→brown); everything else is invisible
at scoring resolution or absent. One score moved (us72e_yaw90 4→3).

## 1. Scores

| spot | yaw | score | R27 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Guardrail + brown sign-left + road order right, but spaced lollipops/toy pine on bare lawn hill and hard green slab rectangle top-right; SV low continuous treeline wall behind guardrail. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median + pole/wire line read, but green slab edge top-left background, no right guardrail foreground, spaced lollipops; SV forest walls both sides + guardrail to vanishing point. |
| us72w | 180 | 2 | 2 | Stepped grey slab bands across median/opposite carriageway centre-right + white horizon void left-centre + pale mint bands foreground; SV grass median foreground, huge bottom-frame guardrail, woods wall. |
| us72w | 270 | 3 | 3 | White trapezoid patch still across road centre-distance + long grey wall left carriageway, no bridge/bank; SV wooded bank, bridge centre-left, guardrails both sides, sign right. |
| us72e | 0 | 4 | 4 | Cemetery left + side road centre + pole/house right arrangements right, but church cropped by right edge with white corner tower, pink dome blob in cemetery, oversize white cube stones, no treeline behind cemetery; SV small ridge spire, church in-frame, small grey stones under trees. |
| us72e | 90 | 3 | 4 | Road/poles read, but hero objects both missing: church is a sliver at left edge, SV field oak right absent, white slab bar bottom-centre foreground; SV church ~20% width left with sign/shrubs, big oak right. |
| us72e | 180 | 4 | 4 | Side-road double-yellow + houses both sides read, but long plain white warehouse-house right (~35% width), blue houses left, toy pine centre-right, no pole pair left foreground; SV small brick/beige houses under full trees, poles left. |
| us72e | 270 | 3 | 3 | Road right + flat field read, but SV shade trees left (~35% frame canopy) absent — bare lawn, distant grey house row, white cube stones lining right road edge; SV mature oaks over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Spaced lollipops/toy pines on pale lawn with sky gaps + wide flat brown band mid-frame; SV solid forest wall + underbrush to pale gravel/leaf shoulder, no band. |
| jimmysims | 90 | 4 | 4 | Road corridor + double-yellow reads, but open parkland lawns, white patches left of road, winding blue-grey ditch ribbon right to vanishing point, flat brown shoulder slabs; SV shaded woods tunnel, leaf banks to road edge. |
| jimmysims | 180 | 2 | 2 | Angular blue-grey trench across ~90% of foreground width + two thin white litter streaks on lawn + flat brown band bottom edge; SV solid forest on brown leaf-litter bank, no trench, no white strips. |
| jimmysims | 270 | 3 | 3 | Road curve right reads, but blue-grey ditch ribbon left foreground + huge patchy flat brown slabs centre-left, sky gaps; SV wooded curve tunnel with leaf banks both sides. |
| mcleanmid | 0 | 3 | 3 | Spaced trunks/toy pines on flat lawn with sky between canopies + wide flat brown band across lower third; SV dense woods wall to leaf/gravel shoulder, road only at bottom edge. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, trees both sides set back; open sunlit parkland, flat brown side strips, large blue shadow blob on road right-centre, toy pines, no canopy closure; SV woods tunnel overhead with dappled shade. |
| mcleanmid | 180 | 2 | 2 | Giant spiked tiered pine-cones left foreground (largest ~40% frame height, wrong species) + blue-grey ditch loop ribbon mid-ground + white slab bar bottom edge; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, tree rows both sides; wide flat brown shoulder strips both sides, parkland lawns, toy pines, no shade; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Giant lollipops cropped top, pink blob cropped at bottom-right corner, white blue-window houses bleeding through trees right, flat brown band mid-frame, no centre pole; SV pole centre, woods wall to mown grass, pink crepe fully in-frame right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but long white house exposed left, pink sliver cropped at its left edge, white slab patch left of road, flat brown strip right, no poles/wires; SV pink crepe-myrtle + gravel driveway left foreground, pole line centre. |
| leemid | 180 | 2 | 2 | Foreground ~35% flat brown band, large plain white house exposed centre on bare lawn between spaced lollipops; SV brick house hidden behind one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Road right + pole/box left present (no wires), but toy pines, white horizon houses left/centre, wide flat brown left shoulder, open lawns; SV tall pine centre-right, dense trees, poles+wires both sides. |
| tl688 | 0 | 4 | 4 | Beige house + red shutters at SV centre position + open field read, but house too large/close, wide dark-grey drive slab right foreground to the house, spike toy pines behind roof, no big tree left; SV smaller house, leafy canopy behind, pale gravel drive horizontal right. |
| tl688 | 90 | 3 | 3 | Junction + centre-distance pole vaguely right, but vast empty grass left foreground, tiny trees, grey slab corner bottom-left, white warehouse right; SV pole+mailbox left foreground, large oaks right (~35% frame). |
| tl688 | 180 | 2 | 2 | Empty field: tiny distant house/trees on horizon, thin road curve left; SV pole pair left foreground with wires/shadows + treeline centre-right filling frame — both absent. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left read, but overscale bare poles right foreground (one cropped at top + two merged with mailbox at right edge) and giant heart-shaped lollipop left-centre; SV single pole right-distance, broad oak over curved drive centre. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): street vanishing centre, sidewalks, tan window frontage right, wires left; but frontage set back on grass strip behind sidewalk, giant double-lollipop tree right foreground cropped top, road foreground ~40% empty. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): road strip foreground + two large slabs either side read as a street edge, but warehouse blocks sit on a grass mound set back from sidewalk, no storefronts at the line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalks + wires read, but overscale tiered pine right foreground (~45% frame height) over wires, blue-grey slabs at both edges set back on lawn, no frontage. |
| downtown | 270 | 3 | 3 | Coherence (ref-mismatch): thin sidewalk strip (no apron void) ✓, but blue-grey warehouse cropped by left edge, low tan building centre + white houses right set back on empty lawn, no frontage at sidewalk. |

## 2a. DEFECTS — present but wrong (severity first, 16)

1. us72w_yaw180: stepped grey slab bands stacked across the median and opposite carriageway (centre-right) + bright white horizon void at the ground line left-centre + pale mint slab bands across the foreground. SV: plain grass median, far guardrail, solid woods wall, no slabs, no void.
2. us72w_yaw270: white trapezoid patch still across the road at centre-distance + long raised grey wall along the left carriageway; no bridge, no creek-bank ribbon or fill reaching the carriageway edge. SV: grass bank, bridge parapet, guardrails both sides.
3. jimmysims_yaw180: angular blue-grey trench ribbon in a V across the foreground (~90% frame width) + two thin white litter streaks on the lawn + flat brown band along the bottom edge + toy tiered pines centre. SV: continuous brown leaf-litter bank, no trench, no white strips.
4. Blue-grey ditch ribbons still read as paved/glass channels: jimmysims_yaw90 right winding ribbon to the vanishing point, jimmysims_yaw270 left foreground ribbon, mcleanmid_yaw180 pale blue-grey loop across the mid-ground. SV at all three: gravel/leaf-litter banks, never a blue-grey strip. OSM-polygon water change is not visible in any of the 28.
5. Wide flat brown bands/strips read as dirt/asphalt aprons where SV has grass/leaf/gravel (recoloured grey→brown since R27, form unchanged): mcleanmid_yaw0 lower third, leemid_yaw0 mid-frame, leemid_yaw180 foreground ~35%, jimmysims_yaw0 mid-frame, jimmysims_yaw180 bottom edge, huge patchy slabs jimmysims_yaw270 left, plus shoulder strips jimmysims_yaw90, mcleanmid_yaw90/270, leemid_yaw90/270, tl688_yaw270. Swale clamp did not remove them; no upright leaf-litter reads anywhere.
6. us72w_yaw0/yaw90: exposed flat green forest-block slab edges — hard rectangle top-right (yaw0) and top-left background (yaw90) behind spaced trees. SV: low continuous treeline, no slab edge anywhere.
7. us72e_yaw0/yaw270: gravestones are oversize white cubes vs SV small grey stones under trees — yaw0 filling the cemetery left, yaw270 lining the right road edge like bollards. Pink faceted dome blob stands in the yaw0 cemetery.
8. us72e_yaw0: brick church still cropped by the right frame edge with a white corner tower abutting it instead of SV's small spire on the roof ridge, church fully in-frame right.
9. us72e_yaw90: white slab bar bottom-centre foreground (~12% frame width) + church reduced to a brick sliver at the left edge. SV: church ~20% of frame width left foreground with sign and shrubs, no slab.
10. mcleanmid_yaw180: giant spiked tiered pine-cones left foreground (largest ~40% of frame height) — wrong species/form in SV's deciduous woods — with a white slab bar along the bottom frame edge.
11. leemid_yaw0/yaw90: pink blobs still cropped at frame edges (bottom-right corner yaw0, left edge behind the exposed house at yaw90) + giant lollipops cropped at top (yaw0). SV: crepe-myrtle fully in-frame, pink-green with red flowers, ~15-20% of frame.
12. leemid_yaw180: large plain white house exposed centre (~25% frame width) bare on flat lawn. SV: brick (brown-red) house hidden in the shade of one big tree on a banked, ivy-covered yard — wrong colour, wrong exposure, wrong tree.
13. leemid_yaw90: white slab patch left of the road at the house + long white house exposed left with blue windows. SV: gravel driveway and grass verge there, no slab, crepe-myrtle foreground.
14. us72e_yaw180: long low white warehouse-house right (~35% width) with blue windows + blue house row left + toy tiered pine centre-right in the corridor. SV: small brick/beige houses of varied pitch under full leafy canopies, pole pair left foreground.
15. tl688_yaw0: wide dark-grey drive slab fills right foreground camera-to-house (hard-edged perspective slab) + spike tiered toy pines directly behind the roof. SV: narrow pale gravel drive running horizontally right, leafy pine/oak canopy behind the beige house. tl688_yaw90 grey slab corner bottom-left is the same family.
16. tl688_yaw270: overscale bare poles occupy the right foreground — one cropped at top centre-right plus two merged with a black mailbox box at the right edge (~15% frame combined), no wires — and a giant heart-shaped lollipop cropped left-of-centre. SV: single pole at right-distance with wires, broad oak canopy centre over the curved drive. Downtown coherence (ref-mismatch): giant cropped double-lollipop yaw0, tiered pine over wires yaw180, warehouse cropped left yaw270, slabs set back on lawn/mound with no frontage at the sidewalk yaw90/180/270 — internal defects, not scored against dtsouth content.

## 2b. GAPS — missing density/detail (9)

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in EVERY wooded cross-view: spaced trunks (incl. toy tiered pines) on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder. No ground-line closure in any yaw.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90/270). No dappled shade on asphalt anywhere (mcleanmid_yaw90 blue shadow blob is an artefact, not shade).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame and far guardrails absent, us72w_yaw270 bridge + left guardrail absent (right guardrail present only in distance).
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90, wires on the leemid_yaw270 left pole, pole pair left foreground tl688_yaw180, pole+mailbox left foreground tl688_yaw90 (centre-distance pole present, wrong place), pole pair left foreground us72e_yaw180. (tl688_yaw270 poles present but as defect #16.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270, large oaks right tl688_yaw90, treeline centre-right tl688_yaw180, tall pine centre-right leemid_yaw270, big shade tree leemid_yaw180, big leafy tree left + tall pines tl688_yaw0 — renders offer bare lawn, lollipops or toy pines.
6. Cemetery backdrop: us72e_yaw0 centre treeline behind the stones absent (sky gap to horizon); stones white/oversize vs SV small grey stones under canopy shade (defect #7).
7. House detail/variety: porches, brick/beige mix, roof pitch, chimneys, driveways missing or generic everywhere (us72e_yaw180 long white house, leemid_yaw180 white-not-brick, leemid_yaw90 unreadable driveway, tl688_yaw180 houses tiny on horizon with no context, blue-window white rows at leemid_yaw0/270, tl688_yaw0 horizon).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, signs, awnings, mailboxes or hydrants visible in any yaw despite the props claim; buildings are dark-window slabs set back on lawns/mounds behind grass strips and empty road foregrounds.
9. Ground/road texture flat: uniform green lawn (finer UV grain shows only as faint speckle, e.g. us72e_yaw270, tl688_yaw0) + slate-blue asphalt with dark dash flecks in all 28 vs SV mottled/warm lawn, warm grey cracked asphalt, leaf litter, gravel shoulders. Litter carpets still read as flat brown bands or white streaks (defects #3/#5), not upright brown leaf litter.

## 3. AF work orders (28 views <7; AF-226–AF-253, spot order)

AF-226 | us72w_yaw0 | exposed green forest-slab rectangle top-right + spaced lollipops/toy pine on lawn; SV low continuous treeline wall, guardrail + grass verge | REDESIGN | densify front treeline to ground line, push backing block back/off-frame so no slab edge shows
AF-227 | us72w_yaw90 | slab edge top-left background + no right guardrail, spaced lollipops; SV forest walls both sides + guardrail foreground-to-vanishing | RESCALE | close treeline to road edge both sides, hide slab edge, add right guardrail at SV line
AF-228 | us72w_yaw180 | stepped grey slabs across median/opposite carriageway + white horizon void left + mint foreground bands; SV grass median, bottom guardrail, woods wall | REDESIGN | remove slab/mint bands, restore flat grass median, close horizon with treeline, foreground guardrail
AF-229 | us72w_yaw270 | white road patch centre-distance + grey wall left, no bridge/bank ribbon visible; SV wooded bank + bridge + guardrails both sides | REDESIGN | remove patch/wall, build bridge + grass creek bank filling to carriageway edge + left guardrail
AF-230 | us72e_yaw0 | church cropped right edge + white corner tower + pink dome in cemetery + white cube stones, no treeline behind cemetery; SV small spire on ridge, church in-frame, small grey stones under trees | REDESIGN | small spire on nave ridge, shift church fully in-frame, treeline behind cemetery, shrink pink tree, grey smaller stones
AF-231 | us72e_yaw90 | church sliver at left edge + SV field oak right absent + white slab bar bottom-centre; SV church left foreground ~20% width with sign/shrubs | REPOSE | move church to SV left-foreground position, add large field oak right at SV scale, delete foreground slab
AF-232 | us72e_yaw180 | long white warehouse-house right ~35% width, blue houses left, toy pine centre-right, no pole pair left; SV small brick/beige houses under trees, poles left | RESCALE | clamp house to SV length, recolor brick/beige, replace toy pine with broadleaf, pole pair left foreground
AF-233 | us72e_yaw270 | SV shade trees left (~35% canopy) absent, empty flat field + grey house row + white stones on right road edge; SV mature oaks over mown field to curb | NEW | large shade trees left foreground at SV positions/scale, curb curve to SV line, recolor/shrink house row, remove road-edge stones
AF-234 | jimmysims_yaw0 | spaced parkland trees, sky gaps, wide flat brown band; SV forest wall + underbrush to pale gravel/leaf shoulder | NEW | understory brush wall to ground + pale gravel/leaf shoulder, densify canopy, band → grass/leaf bank with upright litter edge
AF-235 | jimmysims_yaw90 | open lawns + blue-grey ditch ribbon right + white road patches left + flat brown shoulder slabs; SV woods tunnel to road edge, leaf banks | RESCALE | close tree lines to both road edges, ditch ribbon → flat grass/leaf bank, remove white patches, slabs → leaf banks
AF-236 | jimmysims_yaw180 | blue-grey trench V foreground + white litter streaks + toy pines on lawn + brown bottom band; SV solid forest bank on brown leaf carpet | REDESIGN | remove trench and white streaks, dense forest bank + understory + upright brown leaf-litter shoulder across frame, remove toy pines
AF-237 | jimmysims_yaw270 | blue-grey ditch left foreground + huge patchy brown slabs + sky gaps; SV wooded curve tunnel, leaf banks both sides | REDESIGN | remove ditch ribbon/patchy slabs, leaf banks both sides, close canopy over curve
AF-238 | mcleanmid_yaw0 | spaced trunks/toy pines on lawn, sky gaps, wide flat brown band lower third; SV dense woods to leaf/gravel shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-234 kit), densify to ground line, band → brown litter/grass
AF-239 | mcleanmid_yaw90 | parkland lawns both sides, open sky, flat brown side strips, blue shadow blob on road, toy pines; SV canopy tunnel overhead | RESCALE | densify canopy to road edge both sides, strips → grass/leaf banks, remove blob artifact, replace toy pines
AF-240 | mcleanmid_yaw180 | giant tiered pine cones foreground (wrong species) + blue-grey ditch loop + white bottom slab bar; SV deciduous woods wall | REDESIGN | replace pine cones with deciduous canopy at SV scale/setback, remove ditch loop and slab bar, understory wall to ground
AF-241 | mcleanmid_yaw270 | wide flat brown shoulder strips both sides + parkland lawns + toy pines; SV shaded corridor both sides | RESCALE | strips → grass/leaf banks, densify canopy to road edges, replace toy pines
AF-242 | leemid_yaw0 | pink blob cropped bottom-right + lollipops cropped top-centre + white houses through trees, flat brown band, no pole centre; SV pole centre, woods wall, pink crepe in-frame right | REPOSE | set foreground trees back, pink shrub fully in-frame right at SV size, pole centre-distance, densify woods, conceal houses, band → grass bank
AF-243 | leemid_yaw90 | pink sliver cropped left at long white house + white slab patch, no poles, flat brown strip right; SV crepe-myrtle + gravel driveway left, pole line centre | REPOSE | pink tree fully in-frame left, delete white slab, conceal/shrink house, gravel driveway + poles/wires, strip → grass bank
AF-244 | leemid_yaw180 | white house exposed centre on bare lawn + flat brown foreground band ~35%; SV brick house hidden by big shade tree on ivy bank | REDESIGN | recolor brick brown-red, one large shade tree over house at SV position, band → banked ivy lawn
AF-245 | leemid_yaw270 | toy pines + white horizon houses + wide flat brown left shoulder, pole present but wire-less; SV tall pine centre-right, dense trees, wires | RESCALE | tall pine centre-right at SV height, densify both-side trees to edge, shoulder → grass/leaf, set back houses, add wires
AF-246 | tl688_yaw0 | wide dark drive slab right foreground + spike pines behind roof + empty lawn left, horizon white houses; SV narrow pale gravel drive, leafy canopy behind beige house, big tree left | REDESIGN | narrow drive to SV width in pale gravel, leafy pine/oak behind house, big leafy tree left (keep centre pole out)
AF-247 | tl688_yaw90 | empty grass left foreground, tiny trees, grey slab corner bottom-left, no pole/mailbox left foreground, no oaks right, white warehouse right; SV pole+mailbox left foreground, oaks right ~35% | NEW | pole + mailbox left foreground at SV positions/scale, large oaks right, delete slab corner, remove/replace warehouse
AF-248 | tl688_yaw180 | no poles, no treeline, tiny horizon house, toy pine left; SV pole pair left foreground + treeline centre-right | NEW | pole pair left at SV positions + treeline centre-right at SV height/density
AF-249 | tl688_yaw270 | overscale bare poles (one cropped top + two merged with mailbox) right foreground, no wires + giant heart lollipop left-centre; SV single pole right-distance, oak centre over curved drive | REPOSE | single pole at SV distance right with wires, oak at SV scale over drive centre, shrink/set back left tree, mailbox to SV size
AF-250 | downtown_yaw0 | coherence (ref-mismatch): frontage set back on grass strip right, giant cropped double-lollipop right, road ~40% empty foreground, no props/signs | REDESIGN | storefront frontage at sidewalk line right, smaller set-back street tree, add signs/props at line, keep wires/pole line
AF-251 | downtown_yaw90 | coherence (ref-mismatch): warehouse slabs on grass mound both sides set back, no frontage, road strip foreground | REDESIGN | frontage walls at sidewalk with storefronts/signs, level mound to sidewalk grade, props at line
AF-252 | downtown_yaw180 | coherence (ref-mismatch): overscale tiered pine right foreground (~45% height) over wires, slabs set back at edges | REPOSE | move pine out of pano radius, smaller street tree at sidewalk, frontage at sidewalk line
AF-253 | downtown_yaw270 | coherence (ref-mismatch): warehouse cropped left edge, buildings set back on open lawn, no frontage (thin sidewalk ✓ keep) | REDESIGN | pull warehouse fully in-frame, extend frontage to sidewalk line across lawn gap, props at line

## 4. Verdict + delta vs R27

| spot | verdict | R28 scores | R27 | dominant visual gap (one phrase) |
|---|---|---|---|---|
| us72w | FAIL | 4/4/2/3 | 4/4/2/3 | slabbed median/bridge corridor, no forest wall |
| us72e | FAIL | 4/3/4/3 | 4/4/4/3 | cropped church + bare field, hero objects missing |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | blue-grey trench/ditch instead of leaf-bank forest wall |
| mcleanmid | FAIL | 3/4/2/4 | 3/4/2/4 | spaced lollipop parkland + brown bands, no woods tunnel |
| leemid | FAIL | 3/3/2/3 | 3/3/2/3 | exposed white houses + cropped pink crepe on bare lawn |
| tl688 | FAIL | 4/3/2/3 | 4/3/2/3 | empty lawns, missing pole/tree anchors, overscale poles |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/3 | 4/3/3/3 | window-slab buildings set back on lawn, no storefront line |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Total 88/280 vs R27 89.
Delta vs R27: 0 up, 1 down (us72e_yaw90), 27 flat.
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89 → R27 89 → R28 88.
Eight rounds oscillating ~88-90 with no net progress; best view still 4.

Post-R27 change audit (visual only):
- Specular-zero materials: NOT VISIBLE as a score change. Surfaces read
  the same flat slate/green; no view improved. Roofs/asphalt unchanged.
- OSM-polygon water (no full-rect plane): NOT VISIBLE. No water body
  appears in any of the 28; the blue-grey ditch/trench ribbons (defects
  #3/#4) still read as paved channels. Score impact: none.
- Swale floor clamp: NOT LANDED visually. Flat brown bands/strips
  persist in 10+ views (defect #5); recolour grey→brown is the only
  change and it still reads as a flat apron slab, not a swale bank.
- Finer terrain UV grain: faint lawn speckle only (us72e_yaw270,
  tl688_yaw0); no view's ground reads textured vs SV at full frame.
- House caps (480 capped, metal_barn 195→5): no prominent metal-barn
  slabs in the 28 now, but the long white warehouse-house
  (us72e_yaw180), white warehouse (tl688_yaw90) and downtown slabs
  persist — caps did not fix the hero-house views. Score impact: none.
- Downtown props/poles/trees/aprons: poles/wires present at yaw0/180,
  but no signs/props/hydrants/mailboxes visible in any yaw, trees are
  overscale lollipop/tiered pine, aprons remain grass gaps between
  sidewalk and set-back slabs. Score impact: none.
- Rural tail planting: tree rows present in corridors
  (mcleanmid_yaw270, jimmysims_yaw90) but still spaced lollipops/toy
  pines with sky gaps and flat brown shoulders. Score impact: none.

Fixable bugs vs style ceiling — honest verdict: the plateau is mostly
fixable defects, not yet the style ceiling. Defects #1-16 (slabs across
carriageways, white patches/voids, ditch ribbons, cropped church/
poles/trees/pink crepe, overscale foreground poles/pines, wrong-length
white houses, set-back downtown slabs) are placement/geometry/material
bugs; removing them would lift several corridor views (mcleanmid_270,
jimmysims_90, us72w_90, tl688_0) toward 5-6 immediately because their
road massing is already right. The ceiling binds after that: current
lollipop/toy-pine archetypes, flat lawn/asphalt, no understory or
canopy/shade cannot reach 7-8 in SV's forest-wall and woods-tunnel
views (jimmysims/mcleanmid/leemid cross-views cap ~5-6) no matter how
well placed, until tree/understory/ground archetypes change. Downtown
corners could pass on coherence only with frontage at the sidewalk;
against the dtsouth ref they can never pass (ref-mismatch stands).

Skipped: no re-render/code changes (critic only, per brief). Risk:
downtown scored on coherence per ref-mismatch — its scores say nothing
about the dtsouth SV content, and no downtown view can pass against
that ref; all other spots scored against matched SV panos.

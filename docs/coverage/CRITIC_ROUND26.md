# CRITIC ROUND 26 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame. Anchors: 9-10 near-photo arrangement; 7-8 right
objects/proportions/colours, recognizably same place despite stylization;
5-6 rough massing; 3-4 generic/wrong-scale; 1-2 wrong scene.
Pass = every yaw ≥7. Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV =
residential dtsouth street, render = downtown street) — coherence only,
said so on every downtown row below.

R5 claims checked against the pixels: skirt/ditch flat grass-green, litter
ribbons upright brown, US72W creek bank ribbon + fill to carriageway edge.
Verdicts in §4: none of the three landed visually in any load-bearing view.

## 1. Scores

| spot | yaw | score | R25 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Guardrail + sign-left + road order right, but spaced lollipops on lawn and exposed flat green slab rectangle top-right; SV low continuous treeline wall. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median read, green slab edge left background, no right guardrail foreground; SV forest walls + guardrail to vanishing point. |
| us72w | 180 | 2 | 2 | Stepped grey slab bands across median/opposite carriageway + white horizon void left-centre; SV plain grass median, bottom-frame guardrail, woods wall. |
| us72w | 270 | 3 | 3 | White patch still across road centre-distance + long grey wall left, no bridge/bank ribbon readable; SV wooded bank, bridge, guardrails both sides. |
| us72e | 0 | 4 | 4 | Cemetery left + church right + side road centre arrangements right, but tall white corner-tower steeple, church cropped by right edge, pink dome blob, oversize white cube stones; SV small roof spire, grey stones under trees. |
| us72e | 90 | 4 | 4 | Road/field massing + pole right read, but church is a sliver at left edge, SV field oak right absent, white slab floating bottom-centre foreground; SV church ~20% width left with sign/shrubs. |
| us72e | 180 | 4 | 4 | Side-road double-yellow + houses both sides read, but canopies cropped top corners, long plain white house right (~35% width), no pole pair left; SV small brick/beige houses under full trees, poles left foreground. |
| us72e | 270 | 3 | 3 | Road right + grass field read, but SV shade trees left (~35% frame canopy) absent — bare lawn, distant grey house row, white cube stones at right edge; SV mature trees over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Spaced lollipops/toy pines on pale lawn with sky gaps + wide dark-grey band mid-frame; SV solid forest wall + underbrush to pale gravel/leaf-litter shoulder, no band. |
| jimmysims | 90 | 4 | 4 | Road corridor + double-yellow reads, trees both sides, but open parkland lawns, white patches on road left, winding blue-grey ditch ribbon right to vanishing point; SV shaded woods tunnel, leaf banks. |
| jimmysims | 180 | 2 | 2 | Angular blue-grey trench V across ~90% of foreground + thin white litter streaks on lawn; SV solid forest on brown leaf-litter bank, no trench, no white strips. |
| jimmysims | 270 | 3 | 3 | Road curve right reads, but blue-grey ditch ribbon left foreground + patchy dark/green shoulder slabs centre-left, sky gaps; SV wooded curve tunnel with leaf banks both sides. |
| mcleanmid | 0 | 3 | 4 | Spaced trunks/toy pines on flat lawn with sky between canopies + wide dark-grey band across lower third; SV dense woods wall to leaf/gravel shoulder, road only at bottom edge. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, trees both sides set back; open sunlit parkland, dark-grey side strips, no canopy closure; SV woods tunnel overhead with dappled shade. |
| mcleanmid | 180 | 2 | 2 | Giant tiered pine-cones left foreground (~25% frame height, wrong species) + blue-grey ditch loop mid-ground + white slab line bottom edge; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, tree rows both sides; wide dark-grey shoulder strips both sides, parkland lawns, no shade; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Giant lollipops cropped top, pink blob cropped right edge, white blue-window houses bleeding through trees right, dark-grey band mid-frame; SV pole centre, woods wall to mown grass, pink crepe fully in-frame right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but long white house exposed left, pink sliver cropped at its edge, white slab patch left of road, dark strip right; SV pink crepe-myrtle + gravel driveway left foreground, pole line centre. |
| leemid | 180 | 2 | 2 | Foreground ~40% dark-grey band, large plain white house exposed centre on bare lawn between lollipops; SV brick house hidden behind one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Road right + pole/box left present, but toy pines right, white horizon houses left, wide dark-grey left shoulder, open lawns; SV tall pine centre-right, dense trees, poles+wires both sides. |
| tl688 | 0 | 4 | 4 | Beige house + red shutters at SV centre position + open field read, but house too large/close, wide dark-grey drive slab right foreground, spike toy pines behind roof, no big tree left; SV smaller house, tall leafy pines behind, pale gravel drive horizontal right. |
| tl688 | 90 | 3 | 3 | Junction + poles centre-distance vaguely right, but vast empty grass left foreground, tiny trees, grey slab corner bottom-left, white buildings right; SV pole+mailbox left foreground, large oaks right (~35% frame). |
| tl688 | 180 | 2 | 2 | Empty field: tiny distant house/trees on horizon, thin road curve left; SV pole pair left foreground with wires/shadows + treeline centre-right filling frame — both absent. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left read, but overscale frameless brown poles + mailbox right foreground (~15% frame) and giant cropped lollipop left; SV single pole right-distance, broad oak over curved drive centre. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): street vanishing centre, sidewalks, long tan window frontage right, wires left; but frontage set back on lawn, giant tree right foreground cropped, road foreground ~45% empty. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): road strip foreground + two large slabs either side read as a street edge, but warehouse blocks sit on a grass mound set back from sidewalk, no storefronts at the line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalks + wires read, but overscale tiered pine centre-right foreground over wires, blue-grey slabs at both edges set back on lawn, no frontage. |
| downtown | 270 | 3 | 3 | Coherence (ref-mismatch): thin sidewalk strip (no apron void) ✓, but blue-grey warehouse cropped by left edge, low tan building centre + white houses right set back on empty lawn, no frontage at sidewalk. |

## 2a. DEFECTS — present but wrong (severity first, 15)

1. us72w_yaw180: stepped grey slab bands stacked across median and opposite carriageway (centre-right) + white horizon void at ground line left-centre. SV: plain grass median, far guardrail, solid woods wall, no slabs, no void.
2. us72w_yaw270: white patch still across the road at centre-distance + long raised grey wall along the left carriageway; no bridge, no readable creek-bank ribbon or fill to the carriageway edge despite the R5 claim. SV: grass bank, bridge parapet, guardrails both sides.
3. jimmysims_yaw180: angular blue-grey trench in a V across the foreground (~90% frame width) — the R5 "skirt/ditch flat grass-green" fix is not in this render — plus thin white litter streaks on the lawn. SV: continuous brown leaf-litter bank meeting the shoulder, no trench, no white strips.
4. Blue-grey ditch ribbons still read as paved/glass channels: jimmysims_yaw90 right winding ribbon to the vanishing point, jimmysims_yaw270 left foreground ribbon, mcleanmid_yaw180 mid-ground loop. SV at all three: gravel/leaf-litter banks, never a blue-grey strip.
5. Wide flat dark-grey bands read as asphalt aprons where SV has grass/leaf/gravel: mcleanmid_yaw0 lower third, leemid_yaw0 mid-frame, leemid_yaw180 foreground ~40%, jimmysims_yaw0 mid-frame, plus dark shoulder strips mcleanmid_yaw90/270, leemid_yaw90/270, jimmysims_yaw270. No upright brown litter ribbon is visible anywhere; these bands are flat and grey-brown-black.
6. us72w_yaw0/yaw90: exposed flat green forest-block slab edges — hard rectangle top-right (yaw0) and left background (yaw90) behind spaced trees. SV: low continuous treeline, no slab edge anywhere.
7. us72e_yaw0: steeple is a tall white tower (~2× eave height) abutting the nave corner instead of SV's small spire on the roof ridge; brick church still cropped by the right frame edge; pink faceted dome blob stands in the cemetery; gravestones are oversize white cubes vs SV small grey stones under trees.
8. mcleanmid_yaw180: giant tiered pine-cone trees left foreground (largest ~25% of frame height) — wrong species/form in SV's deciduous woods — with a white slab line along the bottom frame edge.
9. leemid_yaw0/yaw90: pink blobs still cropped at frame edges (right yaw0, left yaw90 at the exposed house) + giant lollipop cropped at top-centre (yaw0). SV: crepe-myrtle fully in-frame, pink-green, ~15% of frame.
10. leemid_yaw180: large plain white house exposed centre (~25% frame width) bare on flat lawn. SV: brick (brown-red) house hidden in the shade of one big tree on a banked, ivy-covered yard — wrong colour, wrong exposure, wrong tree.
11. leemid_yaw90: white slab patch floating left of the road at the house + long white house exposed left. SV: gravel driveway and grass verge there, no slab, no house frontage.
12. us72e_yaw180: canopies cropped at top corners + long low white warehouse-house right (~35% width) with blue windows. SV: small brick/beige houses of varied pitch under full leafy canopies, pole pair left foreground.
13. tl688_yaw0: wide dark-grey drive slab fills right foreground camera-to-house (~20% frame width, hard-edged) + spike tiered toy pines directly behind the roof. SV: narrow pale gravel drive running horizontally right, leafy pine/oak canopy behind the beige house.
14. tl688_yaw270: overscale merged double brown poles (frameless, no wires) + mailbox occupy the right foreground (~15% frame) + giant lollipop cropped left-of-centre. SV: single pole at right-distance with wires, broad oak canopy centre over the curved drive.
15. Downtown, coherence only (ref-mismatch): warehouse cropped by the left edge at yaw270, slabs set back on lawn/mound with no frontage at the sidewalk line at yaw90/180/270, overscale tiered pine over the wires at yaw180. Internal coherence defect, not scored against dtsouth content.

## 2b. GAPS — missing density/detail (9)

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in EVERY wooded cross-view: spaced trunks (incl. toy tiered pines) on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder. No ground-line closure in any yaw.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90/270). No dappled shade on asphalt anywhere.
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame and far guardrails absent, us72w_yaw270 bridge + left guardrail absent.
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90/270, pole pair left foreground tl688_yaw180, pole+mailbox left foreground tl688_yaw90. (tl688_yaw270 poles present but as defect #14; tl688_yaw0 centre pole correctly absent.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270, large oaks right tl688_yaw90, treeline centre-right tl688_yaw180, tall pine centre-right leemid_yaw270, big shade tree leemid_yaw180, big leafy tree left + tall pines tl688_yaw0 — renders offer bare lawn, lollipops or toy pines.
6. Cemetery backdrop: us72e_yaw0 centre treeline behind the stones absent (sky gap); stones white/oversize vs SV small grey stones under canopy shade.
7. House detail/variety: porches, brick/beige mix, roof pitch, chimneys, driveways missing or generic everywhere (us72e_yaw180 long white house, leemid_yaw180 white-not-brick, leemid_yaw90 unreadable driveway, tl688_yaw180 houses tiny on horizon with no context).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, signs, awnings, mailboxes or hydrants in any yaw; buildings are window-strip slabs set back on lawns/mounds behind empty road foregrounds.
9. Ground/road texture flat: uniform green lawn + slate-blue asphalt with dark dash flecks in all 28 vs SV mottled/warm lawn, warm grey cracked asphalt, leaf litter, gravel shoulders. Litter carpets still read as flat dark bands or white streaks (defects #3/#5), not upright brown leaf litter.

## 3. AF work orders (28 views <7; AF-170–AF-197, cheapest first)

AF-170 | us72w_yaw0 | exposed green forest-slab rectangle top-right + spaced lollipops on lawn; SV low continuous treeline wall, guardrail + grass verge | RESCALE | densify front treeline to ground line, push backing block back/off-frame so no slab edge shows
AF-171 | us72w_yaw90 | slab edge left background + no right guardrail; SV forest walls both sides + guardrail foreground-to-vanishing | RESCALE | close treeline to road edge both sides, hide slab edge, add right guardrail at SV line
AF-172 | us72w_yaw180 | stepped grey slabs across median/opposite carriageway + white horizon void left; SV grass median, bottom guardrail, woods wall | REDESIGN | remove slab bands, restore flat grass median, close horizon with treeline, foreground guardrail
AF-173 | us72w_yaw270 | white road patch centre-distance + grey wall left, no bridge/bank ribbon visible; SV wooded bank + bridge + guardrails | REDESIGN | remove patch/wall, build bridge + grass creek bank filling to carriageway edge + left guardrail (R5 fill not visible)
AF-174 | us72e_yaw0 | white corner-tower steeple ~2× eave height + church cropped right + pink dome in cemetery + white cube stones; SV small spire on ridge, church in-frame, small grey stones under trees | REDESIGN | shrink spire onto nave ridge, shift church fully in-frame, treeline behind cemetery, shrink pink tree, grey smaller stones
AF-175 | us72e_yaw90 | church sliver at left edge + SV field oak right absent + white slab bottom-centre; SV church left foreground ~20% width with sign/shrubs | REPOSE | move church to SV left-foreground position, add large field oak right at SV scale, delete foreground slab
AF-176 | us72e_yaw180 | cropped giant canopies top corners + long white house right ~35% width, blue windows; SV small brick/beige houses under trees, poles left | RESCALE | shrink/set back corner trees, clamp house to SV length and recolor brick/beige, pole pair left foreground
AF-177 | us72e_yaw270 | SV shade trees left (~35% canopy) absent, empty flat field + grey house row; SV mature oaks over mown field to curb | NEW | large shade trees left foreground at SV positions/scale, curb curve to SV line, recolor/shrink house row
AF-178 | jimmysims_yaw0 | spaced parkland trees, sky gaps, wide dark-grey band; SV forest wall + underbrush to pale gravel/leaf shoulder | NEW | understory brush wall to ground + pale gravel/leaf shoulder, densify canopy, band → grass/leaf (R5 skirt not visible)
AF-179 | jimmysims_yaw90 | open lawns + blue-grey ditch ribbon right + white road patches left; SV woods tunnel to road edge, leaf banks | RESCALE | close tree lines to both road edges, ditch ribbon → flat grass/leaf bank, remove white patches
AF-180 | jimmysims_yaw180 | blue-grey trench V foreground + white litter streaks + spaced trees on lawn; SV solid forest bank on brown leaf carpet | REDESIGN | remove trench and white streaks, dense forest bank + understory + upright brown leaf-litter shoulder across frame
AF-181 | jimmysims_yaw270 | blue-grey ditch left foreground + patchy dark shoulder slabs + sky gaps; SV wooded curve tunnel, leaf banks both sides | REDESIGN | remove ditch ribbon/patchy slabs, leaf banks both sides, close canopy over curve
AF-182 | mcleanmid_yaw0 | spaced trunks on lawn, sky gaps, wide dark-grey band lower third; SV dense woods to leaf/gravel shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-178 kit), densify to ground line, band → brown litter/grass
AF-183 | mcleanmid_yaw90 | parkland lawns both sides, open sky, dark-grey side strips; SV canopy tunnel overhead | RESCALE | densify canopy to road edge both sides, strips → grass/leaf banks
AF-184 | mcleanmid_yaw180 | giant tiered pine cones foreground (wrong species) + blue-grey ditch loop + white bottom slab line; SV deciduous woods wall | REDESIGN | replace pine cones with deciduous canopy at SV scale/setback, remove ditch loop and slab line, understory wall to ground
AF-185 | mcleanmid_yaw270 | wide dark-grey shoulder strips both sides + parkland lawns; SV shaded corridor both sides | RESCALE | strips → grass/leaf banks, densify canopy to road edges
AF-186 | leemid_yaw0 | pink blob cropped right + lollipop cropped top-centre + white houses through trees; SV pole centre, woods wall, pink crepe in-frame right | REPOSE | set foreground trees back, pink shrub fully in-frame right at SV size, pole centre-distance, densify woods, conceal houses
AF-187 | leemid_yaw90 | pink sliver cropped left at long white house + white slab patch; SV crepe-myrtle + gravel driveway left, pole line centre | REPOSE | pink tree fully in-frame left, delete white slab, conceal/shrink house, gravel driveway + poles, dark strip → grass bank
AF-188 | leemid_yaw180 | white house exposed centre on bare lawn + dark-grey foreground band ~40%; SV brick house hidden by big shade tree on ivy bank | REDESIGN | recolor brick brown-red, one large shade tree over house at SV position, band → banked ivy lawn
AF-189 | leemid_yaw270 | toy pines right + white horizon houses + wide grey left shoulder; SV tall pine centre-right, dense trees, wires | RESCALE | tall pine centre-right at SV height, densify both-side trees to edge, shoulder → grass/leaf, set back houses, add wires
AF-190 | tl688_yaw0 | wide dark drive slab right foreground + spike pines behind roof + empty lawn left; SV narrow pale gravel drive, leafy canopy behind beige house, big tree left | REDESIGN | narrow drive to SV width in pale gravel, leafy pine/oak behind house, big leafy tree left (keep centre pole out)
AF-191 | tl688_yaw90 | empty grass left foreground, tiny trees, grey slab corner bottom-left; SV pole+mailbox left foreground, oaks right ~35% | NEW | pole + mailbox left foreground at SV positions/scale, large oaks right, delete slab corner
AF-192 | tl688_yaw180 | no poles, no treeline, tiny horizon house; SV pole pair left foreground + treeline centre-right | NEW | pole pair left at SV positions + treeline centre-right at SV height/density
AF-193 | tl688_yaw270 | overscale double poles+mailbox merged right foreground + giant lollipop left; SV single pole right-distance, oak centre over curved drive | REPOSE | single pole at SV distance right with wires, oak at SV scale over drive centre, shrink/set back left tree, mailbox to SV size
AF-194 | downtown_yaw0 | coherence (ref-mismatch): frontage set back on lawn right, giant cropped tree right, road ~45% empty foreground | REDESIGN | storefront frontage at sidewalk line right, smaller set-back street tree, keep wires/pole line
AF-195 | downtown_yaw90 | coherence (ref-mismatch): warehouse slabs on grass mound both sides set back, no frontage, road strip foreground | REDESIGN | frontage walls at sidewalk with storefronts/signs, level mound to sidewalk grade
AF-196 | downtown_yaw180 | coherence (ref-mismatch): overscale tiered pine centre-right foreground over wires, slabs set back at edges | REPOSE | move pine out of pano radius, smaller street tree at sidewalk, frontage at sidewalk line
AF-197 | downtown_yaw270 | coherence (ref-mismatch): warehouse cropped left edge, buildings set back on open lawn, no frontage (thin sidewalk ✓ keep) | REDESIGN | pull warehouse fully in-frame, extend frontage to sidewalk line across lawn gap

## 4. Verdict + delta vs R25

| spot | verdict | R26 scores | R25 | note |
|---|---|---|---|---|
| us72w | FAIL | 4/4/2/3 | 4/4/2/3 | Creek fill/bank ribbon not visible; white patch + slabs + horizon void persist — flat |
| us72e | FAIL | 4/4/4/3 | 4/4/4/3 | Church/stones/pink blob defects persist — flat |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | Blue-grey trench/ribbons + white streaks persist — flat |
| mcleanmid | FAIL | 3/4/2/4 | 4/4/2/4 | yaw0 wide dark band + sky-gap lawn scored down −1; rest flat |
| leemid | FAIL | 3/3/2/3 | 3/3/2/3 | Pink crops + exposed white houses + dark bands persist — flat |
| tl688 | FAIL | 4/3/2/3 | 4/3/2/3 | Drive slab + overscale poles persist — flat |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/3 | 4/3/3/3 | Setback slabs/no frontage persist — flat |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Total 89/280 vs R25 90.
Delta vs R25: 0 up, 1 down (mcleanmid_yaw0 4→3), 27 flat.
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89.
Six rounds oscillating ~89 with no net progress; best view still 4.

R5 material-fix audit (visual only):
- Skirt/ditch flat grass-green: NOT LANDED. Blue-grey channel/trench still
  at jimmysims_yaw90 (right ribbon), yaw180 (full-width V), yaw270 (left
  ribbon), mcleanmid_yaw180 (loop). Elsewhere the skirt reads as flat
  dark-grey bands, not grass-green (defect #5).
- Litter ribbons upright brown, no white streaks: NOT LANDED. White streaks
  still visible on the jimmysims_yaw180 lawn; no upright brown litter ribbon
  is discernible in any view — the dark bands are flat aprons lying on the
  lawn/road edge. No view improved on this axis.
- US72W creek bank ribbon + fill to carriageway edge: NOT VISIBLE. yaw270
  still shows the white patch across the road and the grey left wall with no
  bridge or bank ribbon; yaw180 still shows stepped slabs + white horizon
  void. Score impact: none (us72w unchanged 4/4/2/3).

Skipped: no re-render/code changes (critic only, per brief). Risk: downtown
scored on coherence per ref-mismatch — its scores say nothing about the
dtsouth SV content, and no downtown view can pass against that ref.

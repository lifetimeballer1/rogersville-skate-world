# CRITIC ROUND 29 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame, scored independently. Anchors: 9-10 near-photo;
7-8 right objects/proportions/colours, recognizably same place; 5-6 rough
massing; 3-4 generic/wrong-scale; 1-2 wrong scene. Pass = every yaw ≥7.
Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV = residential dtsouth
street, render = downtown street) — coherence only, said so per row.

R28-fix audit (pixels, §4): median slabs, church crop, giant mclean
pines, leemid white house, tl688 yaw180 poles and downtown yaw270 apron
visibly improved (+1 each). Sloped shoulders, creek ribbon, forest
feathering, pine exclusion, crepe reposition and tl688 treeline did not
land as claimed. Total 94/280 vs R28 88: 6 up, 22 flat, 0 down.

## 1. Scores

| spot | yaw | score | R28 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Guardrail + brown sign-left + road order right, but green slab rectangle still top-right + spaced lollipops/toy pine on bare lawn hill; SV low continuous treeline wall behind guardrail. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median + pole/wire line read, but long green slab wall left background, no right guardrail, spaced lollipops; SV forest walls both sides + guardrail foreground-to-vanishing. |
| us72w | 180 | 3 | 2 | Median now flat grass (stepped slabs gone) ✓, but raised grey deck slab still centre-right opposite carriageway + white horizon void left-centre, no foreground guardrail; SV grass median, huge bottom-frame guardrail, woods wall. |
| us72w | 270 | 3 | 3 | White trapezoid patch still across road centre-distance + long grey wall left carriageway, tiny brown mound only, no bridge/bank ribbon; SV wooded bank, bridge centre-left, guardrails both sides, sign right. |
| us72e | 0 | 5 | 4 | Church now fully in-frame right with small white steeple on ridge ✓ + cemetery/side-road/pole arrangement right, but oversize white cube stones, pink heart-blob foreground centre-left, no treeline behind cemetery; SV small grey stones under trees, church in-frame. |
| us72e | 90 | 3 | 3 | Road/poles read, but SV church left foreground + field oak right both absent, white T-slab bar bottom-centre foreground; SV church ~20% width left with sign/shrubs, big oak right, treeline centre. |
| us72e | 180 | 4 | 4 | Side-road double-yellow + houses both sides read, but long plain white warehouse-house right, toy tiered pines centre-right, giant cropped lollipops both foreground corners, no pole pair left; SV small brick/beige houses under full trees, poles left. |
| us72e | 270 | 3 | 3 | Road right + flat field read, but SV shade trees left (~35% canopy) absent — bare lawn, distant grey house row, white cube stones lining right road edge, lone lollipop right; SV mature oaks over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Spaced lollipops/toy pines on lawn hill with sky gaps + wide flat brown band mid-frame + white road-edge sliver left; SV solid forest wall + understory to pale gravel/leaf shoulder, no band. |
| jimmysims | 90 | 4 | 4 | Road corridor + double-yellow reads, but open parkland lawns, white road patches left, winding blue-grey ditch ribbon right to vanishing point, flat brown shoulder slabs both sides; SV shaded woods tunnel, leaf banks to road edge. |
| jimmysims | 180 | 2 | 2 | Angular blue-grey trench V across ~90% foreground width + thin white streaks on lawn + flat brown band bottom edge + toy pines centre; SV solid forest on brown leaf-litter bank, no trench, no white strips. |
| jimmysims | 270 | 3 | 3 | Road curve right reads, but blue-grey ditch ribbon left foreground + huge patchy flat brown slabs centre-left, sky gaps, toy pines; SV wooded curve tunnel with leaf banks both sides. |
| mcleanmid | 0 | 3 | 3 | Spaced trunks/lollipops + small toy pines on lawn with sky between canopies + wide flat brown band lower third; SV dense woods wall to leaf/gravel shoulder, road only at bottom edge. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, trees both sides set back; open sunlit parkland, flat brown side strips, large blue shadow blob on road right-centre, toy pines, no canopy closure; SV woods tunnel overhead with dappled shade. |
| mcleanmid | 180 | 3 | 2 | Giant spiked pine-cones gone ✓ but replaced by overscale cropped lollipops left foreground (~40% height) + blue-grey ditch loop mid-ground + white slab bars bottom foreground; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, tree rows both sides; wide flat brown strips both sides, parkland lawns, toy tiered pines left/right, no shade; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Pink blob now in-frame right but reads as pale faceted boulder on lawn before grey houses (not crepe tree), giant lollipops cropped top centre, white houses through trees right, flat brown band, no centre pole; SV pole centre, woods wall to mown grass, pink crepe in-frame right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but SV pink crepe left foreground absent entirely, long grey house exposed left, white slab patch left of road, flat brown strips, no poles/wires; SV crepe-myrtle + gravel driveway left, pole line centre. |
| leemid | 180 | 3 | 2 | Brick (brown-red) house now correct colour ✓, but fully exposed centre on flat lawn between spaced lollipops + foreground ~35% flat dark-brown band; SV brick house hidden behind one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Road right + pole/utility-box left present ✓ (no wires), but toy tiered pine right foreground, white horizon houses left/centre, wide flat brown left shoulder foreground, open lawns; SV tall pine centre-right, dense trees, poles+wires both sides. |
| tl688 | 0 | 4 | 4 | Beige house + red shutters at SV centre position + bare left pole now present, but house still large/close, wide dark-grey drive slab right foreground to house, spike toy pine behind roof, no big tree left / canopy behind house; SV smaller house, leafy canopy behind, pale gravel drive horizontal right. |
| tl688 | 90 | 3 | 3 | Junction + centre-distance pole vaguely right, but vast empty grass left foreground, tiny trees, grey slab corner bottom-left, white warehouse right, no pole/mailbox left foreground, no oaks right; SV pole+mailbox left foreground, large oaks right (~35% frame). |
| tl688 | 180 | 3 | 2 | Pole pair + straight wires now left/centre ✓, but treeline centre-right still absent — empty field, tiny spaced trees/houses on horizon, toy pine left-centre; SV pole pair left foreground + treeline centre-right filling frame. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left read, but overscale merged poles + black mailbox at right edge foreground (no wires) and giant heart-shaped lollipop left-centre; SV single pole right-distance, broad oak over curved drive centre. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): street vanishing centre, sidewalks, tan window frontage right behind grey apron strip, wires left; but giant double-lollipop right foreground cropped top, toy pine at sidewalk centre-left, road foreground ~40% empty, left side open lawn no frontage. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): road strip foreground + slabs either side read as street edge + partial grey aprons, but buildings sit on grass mound centre (~50% width gap) set back from sidewalk, no storefronts at the line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalks + wires read, but overscale tiered pine right foreground (~45% frame height) over wires still, slabs set back at both edges on lawn, no frontage. |
| downtown | 270 | 4 | 3 | Coherence (ref-mismatch): full-depth asphalt apron now centre from sidewalk to tan building ✓ (thin sidewalk kept), but white/green building left + tan centre still set back behind apron, cropped dark sliver at left edge, open lawn right, no signs/props at line. |

## 2a. DEFECTS — present but wrong (severity first, 17)

1. us72w_yaw180: raised grey deck slab still stacked on the opposite carriageway centre-right + bright white horizon void at the ground line left-centre (sky gap between spaced trees). Median itself is now flat grass — partial fix only. SV: plain grass median, far guardrail, solid woods wall, no slab, no void, huge foreground guardrail.
2. us72w_yaw270: white trapezoid patch still across the road at centre-distance + long raised grey wall along the left carriageway; only a tiny brown mound centre-left — no creek-bank ribbon reaching the carriageway, no bridge. SV: grass bank, bridge parapet, guardrails both sides.
3. jimmysims_yaw180: angular blue-grey trench ribbon in a V across ~90% of foreground width + two thin white streaks on the lawn + flat brown band along bottom edge + toy tiered pines centre. SV: continuous brown leaf-litter bank, no trench, no white strips. Sloped-shoulder claim not visible here.
4. Blue-grey ditch ribbons still read as paved/glass channels: jimmysims_yaw90 right winding ribbon to vanishing point, jimmysims_yaw270 left foreground ribbon, mcleanmid_yaw180 pale blue-grey loop across mid-ground. SV at all three: gravel/leaf-litter banks, never a blue-grey strip.
5. Wide flat brown bands/strips read as dirt aprons where SV has grass/leaf/gravel (form unchanged since R28): mcleanmid_yaw0 lower third, leemid_yaw0 mid-frame, leemid_yaw180 foreground ~35%, leemid_yaw270 left foreground, jimmysims_yaw0 mid-frame, jimmysims_yaw180 bottom edge, huge patchy slabs jimmysims_yaw270 centre-left, plus shoulder strips jimmysims_yaw90, mcleanmid_yaw90/270, leemid_yaw90, mcleanmid_yaw180. No upright leaf-litter or grassed slope reads anywhere.
6. us72w_yaw0/yaw90: exposed flat green forest-block slab edges persist — hard rectangle top-right (yaw0) and long slab wall across left background (yaw90) behind spaced trees. Forest feathering claim not landed. SV: low continuous treeline, no slab edge anywhere.
7. us72e_yaw0/yaw270: gravestones still oversize white cubes vs SV small grey stones under trees — yaw0 filling cemetery left, yaw270 lining the right road edge like bollards. Pale-pink faceted heart blob now sits in the yaw0 cemetery foreground centre-left (crepe reposition landed as a blob on the lawn, not a tree).
8. us72e_yaw90: white T-slab bar bottom-centre foreground (~15% frame width) + church entirely absent at left (was a sliver in R28) + SV field oak right absent. SV: church ~20% of frame width left foreground with sign and shrubs, big oak right, no slab.
9. us72e_yaw180: long low white warehouse-house right with blue windows + toy tiered pines centre-right in corridor + giant lollipops cropped at both top corners. SV: small brick/beige houses of varied pitch under full leafy canopies, pole pair left foreground.
10. mcleanmid_yaw180: spiked pine-cones replaced by overscale cropped lollipops left foreground (largest ~40% of frame height, tops out of frame) + white slab bars along bottom foreground road edge. Species fixed, scale/position defect remains. SV: deciduous woods wall at road edge.
11. mcleanmid_yaw90: large blue-grey shadow blob still smeared across road centre-right (artefact, not canopy shade) + flat brown side strips + toy pines both sides. SV: dappled canopy shade over whole carriageway.
12. leemid_yaw0: pink crepe now in-frame right but as a pale pink faceted boulder sitting on the lawn in front of grey houses — wrong form, no trunk/canopy/flower texture — plus giant lollipops cropped at top centre. SV: crepe-myrtle fully in-frame right at frame edge, pink-green with red flowers, ~15-20% of frame.
13. leemid_yaw90: pink crepe absent entirely (reposition missed this yaw) + white slab patch left of road at exposed long grey house. SV: gravel driveway, grass verge and crepe-myrtle foreground left, no slab.
14. leemid_yaw180: brick house colour fixed, but house still fully exposed centre (~25% width) on flat lawn between spaced lollipops. SV: brick house hidden in shade of one big tree on banked, ivy-covered yard — exposure/tree defect remains (see gap #5).
15. tl688_yaw0/yaw90: wide dark-grey drive slab still fills right foreground camera-to-house at yaw0 (hard-edged perspective slab) with spike toy pine directly behind roof right-centre; yaw90 grey slab corner bottom-left foreground is the same family, plus white warehouse right. SV: narrow pale gravel drive running horizontally right, leafy canopy behind beige house.
16. tl688_yaw270: overscale poles merged with black mailbox box at right edge foreground (two verticals + box ~12% frame combined, no wires) + giant heart-shaped lollipop left-centre foreground. SV: single pole at right-distance with wires, broad oak canopy centre over curved drive. (tl688_yaw180 poles/wires now present — gap narrowed to treeline only.)
17. Downtown coherence (ref-mismatch): giant cropped double-lollipop right foreground yaw0, overscale tiered pine right foreground (~45% height) over wires yaw180, grass mound gap centre yaw90, cropped dark sliver left edge yaw270; buildings set back behind aprons/lawn with no storefronts, signs or props at the sidewalk line in any yaw. Internal defects, not scored against dtsouth content. Apron fix landed only at yaw270 centre (and partially yaw0 right / yaw90 sides).

## 2b. GAPS — missing density/detail (9)

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in EVERY wooded cross-view: spaced trunks (incl. toy tiered pines — pine exclusion still failed in 10+ views, incl. downtown_yaw180 foreground) on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder. No ground-line closure in any yaw.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90/270). No dappled shade on asphalt anywhere (mcleanmid_yaw90 blue blob is defect #11, not shade).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame and far guardrails absent, us72w_yaw270 bridge + left guardrail absent (right guardrail present only in distance).
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90, wires on leemid_yaw270 left pole, pole+mailbox left foreground tl688_yaw90 (centre-distance pole present, wrong place), pole pair left foreground us72e_yaw180. (tl688_yaw180 pole pair + wires now present ✓; tl688_yaw0 bare pole present but wire-less and wrong side vs SV diagonal wires.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270, large oaks right tl688_yaw90, treeline centre-right tl688_yaw180 (still tiny horizon trees), tall pine centre-right leemid_yaw270 (toy tiered pine right foreground instead), big shade tree over house leemid_yaw180, big leafy tree left + tall pines behind house tl688_yaw0.
6. Cemetery backdrop: us72e_yaw0 centre treeline behind the stones absent (sky gap to horizon); stones white/oversize vs SV small grey stones under canopy shade (defect #7).
7. House detail/variety: porches, brick/beige mix, roof pitch, chimneys, driveways missing or generic everywhere (us72e_yaw180 long white house, leemid_yaw180 brick colour ✓ but no porch/ivy/bank, leemid_yaw90 unreadable driveway, tl688_yaw180 houses tiny on horizon, grey/blue-window rows at leemid_yaw0/270, us72e_yaw270).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, signs, awnings, mailboxes or hydrants visible in any yaw; buildings are dark-window slabs set back behind aprons/lawns — yaw270 apron now full-depth ✓ but frontage still not at the line.
9. Ground/road texture flat: uniform green lawn + slate-blue asphalt with dark dash flecks in all 28 vs SV mottled/warm lawn, warm grey cracked asphalt, leaf litter, gravel shoulders. Litter still reads as flat brown bands or white streaks (defects #3/#5), not upright brown leaf litter.

## 3. AF work orders (28 views <7; AF-254–AF-281, spot order)

AF-254 | us72w_yaw0 | exposed green forest-slab rectangle top-right + spaced lollipops/toy pine on lawn; SV low continuous treeline wall, guardrail + grass verge | REDESIGN | densify front treeline to ground line, push backing block back/off-frame so no slab edge shows
AF-255 | us72w_yaw90 | slab wall left background + no right guardrail, spaced lollipops; SV forest walls both sides + guardrail foreground-to-vanishing | RESCALE | close treeline to road edge both sides, hide slab edge, add right guardrail at SV line
AF-256 | us72w_yaw180 | raised grey deck slab centre-right + white horizon void left, no foreground guardrail; SV grass median ✓, bottom guardrail, woods wall | REDESIGN | seat/remove deck slab per-deck, close horizon void with treeline, foreground guardrail at SV line
AF-257 | us72w_yaw270 | white road patch centre-distance + grey wall left, no bridge/bank ribbon (tiny mound only); SV wooded bank + bridge + guardrails both sides | REDESIGN | remove patch/wall, build bridge + grass creek bank filling to carriageway edge + left guardrail
AF-258 | us72e_yaw0 | white cube stones + pink heart-blob foreground, no treeline behind cemetery; SV small grey stones under trees, church in-frame ✓ small steeple ✓ | REDESIGN | grey smaller stones under canopy, replace pink blob with crepe tree at SV position, treeline behind cemetery (keep church)
AF-259 | us72e_yaw90 | church absent left + SV field oak right absent + white T-slab bottom-centre; SV church left foreground ~20% width with sign/shrubs | REPOSE | move church to SV left-foreground position, add large field oak right at SV scale, delete foreground slab
AF-260 | us72e_yaw180 | long white warehouse-house right, toy pines centre-right, giant cropped lollipops corners, no pole pair left; SV small brick/beige houses under trees, poles left | RESCALE | clamp house to SV length, recolor brick/beige, replace toy pines with broadleaf, pole pair left foreground, set foreground trees back
AF-261 | us72e_yaw270 | SV shade trees left (~35% canopy) absent, empty flat field + grey house row + white stones on right road edge; SV mature oaks over mown field to curb | NEW | large shade trees left foreground at SV positions/scale, curb curve to SV line, recolor/shrink house row, remove road-edge stones
AF-262 | jimmysims_yaw0 | spaced parkland trees, sky gaps, wide flat brown band + white road sliver; SV forest wall + underbrush to pale gravel/leaf shoulder | NEW | understory brush wall to ground + pale gravel/leaf shoulder, densify canopy, band → grass/leaf bank, remove white sliver
AF-263 | jimmysims_yaw90 | open lawns + blue-grey ditch ribbon right + white road patches left + flat brown shoulder slabs; SV woods tunnel to road edge, leaf banks | RESCALE | close tree lines to both road edges, ditch ribbon → flat grass/leaf bank, remove white patches, slabs → leaf banks
AF-264 | jimmysims_yaw180 | blue-grey trench V foreground + white streaks + toy pines on lawn + brown bottom band; SV solid forest bank on brown leaf carpet | REDESIGN | remove trench (sloped grass shoulder) and white streaks, dense forest bank + understory + upright brown leaf-litter shoulder, remove toy pines
AF-265 | jimmysims_yaw270 | blue-grey ditch left foreground + huge patchy brown slabs + sky gaps + toy pines; SV wooded curve tunnel, leaf banks both sides | REDESIGN | remove ditch ribbon/patchy slabs, leaf banks both sides, close canopy over curve, remove toy pines
AF-266 | mcleanmid_yaw0 | spaced trunks/toy pines on lawn, sky gaps, wide flat brown band lower third; SV dense woods to leaf/gravel shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-262 kit), densify to ground line, band → brown litter/grass
AF-267 | mcleanmid_yaw90 | parkland lawns both sides, open sky, flat brown side strips, blue shadow blob on road, toy pines; SV canopy tunnel overhead | RESCALE | densify canopy to road edge both sides, strips → grass/leaf banks, remove blob artefact, replace toy pines
AF-268 | mcleanmid_yaw180 | overscale cropped lollipops left foreground + blue-grey ditch loop + white slab bars bottom; SV deciduous woods wall | REPOSE | set foreground trees back to SV setback/scale, remove ditch loop (grassed swale) and slab bars, understory wall to ground
AF-269 | mcleanmid_yaw270 | wide flat brown shoulder strips both sides + parkland lawns + toy pines; SV shaded corridor both sides | RESCALE | strips → grass/leaf banks, densify canopy to road edges, replace toy pines
AF-270 | leemid_yaw0 | pink boulder on lawn right (not crepe tree) + lollipops cropped top-centre + white/grey houses right, flat brown band, no pole centre; SV pole centre, woods wall, pink crepe in-frame right | REDESIGN | build crepe tree (trunk+canopy+red flower) fully in-frame right at SV size, set foreground trees back, pole centre-distance, densify woods, band → grass bank
AF-271 | leemid_yaw90 | pink crepe absent left, long grey house exposed + white slab patch, no poles, flat brown strips; SV crepe-myrtle + gravel driveway left, pole line centre | REPOSE | pink tree fully in-frame left foreground, delete white slab, conceal/shrink house, gravel driveway + poles/wires, strips → grass banks
AF-272 | leemid_yaw180 | brick house ✓ colour but exposed centre on flat lawn + dark-brown foreground band ~35%; SV brick house hidden by big shade tree on ivy bank | REPOSE | one large shade tree over house at SV position hiding facade, band → banked ivy lawn, add porch/ivy detail
AF-273 | leemid_yaw270 | toy tiered pine right foreground + white horizon houses + wide brown left shoulder, pole present but wire-less; SV tall pine centre-right, dense trees, wires | RESCALE | tall pine centre-right at SV height/position (not tiered toy at right edge), densify both-side trees to edge, shoulder → grass/leaf, set back houses, add wires
AF-274 | tl688_yaw0 | wide dark drive slab right foreground + spike toy pine behind roof + bare wire-less pole left, no big tree left/canopy behind house; SV narrow pale gravel drive, leafy canopy behind beige house, wires diagonal | REDESIGN | narrow drive to SV width in pale gravel horizontal at right, leafy pine/oak behind house, big leafy tree left, wires on pole line
AF-275 | tl688_yaw90 | empty grass left foreground, tiny trees, grey slab corner bottom-left, no pole/mailbox left foreground, no oaks right, white warehouse right; SV pole+mailbox left foreground, oaks right ~35% | NEW | pole + mailbox left foreground at SV positions/scale, large oaks right, delete slab corner, remove/replace warehouse
AF-276 | tl688_yaw180 | pole pair + wires ✓ left, but no treeline centre-right, tiny horizon houses, toy pine left; SV treeline centre-right filling frame | NEW | treeline centre-right at SV height/density behind field, remove/replace toy pine, houses to SV scale (keep poles)
AF-277 | tl688_yaw270 | overscale merged poles+mailbox right foreground, no wires + giant heart lollipop left-centre; SV single pole right-distance, oak centre over curved drive | REPOSE | single pole at SV distance right with wires, oak at SV scale over drive centre, shrink/set back left tree, mailbox to SV size
AF-278 | downtown_yaw0 | coherence (ref-mismatch): frontage behind apron right, giant cropped double-lollipop right, toy pine at sidewalk, road ~40% foreground empty, left open lawn; SV n/a | REDESIGN | storefront frontage at sidewalk line right, smaller set-back street tree, remove toy pine, extend frontage left, signs/props at line
AF-279 | downtown_yaw90 | coherence (ref-mismatch): slabs on grass mound centre gap set back both sides, partial aprons, no frontage at sidewalk | REDESIGN | frontage walls at sidewalk with storefronts/signs, level mound to sidewalk grade (full-depth aprons both sides), props at line
AF-280 | downtown_yaw180 | coherence (ref-mismatch): overscale tiered pine right foreground ~45% height over wires, slabs set back at edges | REPOSE | move pine out of pano radius (exclusion failed here), smaller street tree at sidewalk, frontage at sidewalk line
AF-281 | downtown_yaw270 | coherence (ref-mismatch): full-depth apron centre ✓ but buildings set back behind it, cropped sliver left edge, open lawn right, no signs/props | REDESIGN | pull frontage to sidewalk line across apron, pull left building fully in-frame, extend frontage right across lawn gap, props at line

## 4. Verdict + delta vs R28

| spot | verdict | R29 scores | R28 | dominant visual gap (one phrase) |
|---|---|---|---|---|
| us72w | FAIL | 4/4/3/3 | 4/4/2/3 | forest-slab edges + white road patch, no bridge/forest wall |
| us72e | FAIL | 5/3/4/3 | 4/3/4/3 | church fixed yaw0, but missing hero church/oak + bare field |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | blue-grey trench/ditch + brown bands instead of leaf-bank forest wall |
| mcleanmid | FAIL | 3/4/3/4 | 3/4/2/4 | spaced lollipop parkland + brown bands, no woods tunnel |
| leemid | FAIL | 3/3/3/3 | 3/3/2/3 | pink blob/absent crepe + exposed houses on bare lawn |
| tl688 | FAIL | 4/3/3/3 | 4/3/2/3 | dark drive slab + empty lawns, treeline/oaks still missing |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/4 | 4/3/3/3 | window-slab buildings set back behind aprons, no storefront line |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 5). Total 94/280 vs R28 88.
Delta vs R28: 6 up (us72w_yaw180, us72e_yaw0, mcleanmid_yaw180, leemid_yaw180, tl688_yaw180, downtown_yaw270), 22 flat, 0 down.
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89 → R27 89 → R28 88 → R29 94.
First break from the ~88-90 oscillation (+6, six views +1 each, none down);
still no view ≥7 and jimmysims gained nothing.

R28-fix audit (visual only):
- Median seated per-deck: PARTIAL. us72w_yaw180 median is now flat grass
  (stepped mint slabs gone, +1) but a raised grey deck slab remains
  centre-right and the white horizon void persists left-centre.
- Sloped grass shoulders (no trench channel): NOT LANDED. Blue-grey
  trench/ditch ribbons persist at jimmysims_yaw90/180/270 and
  mcleanmid_yaw180; wide flat brown bands persist in 10+ views.
- Creek bank ribbon north twin: NOT VISIBLE. us72w_yaw270 shows only a
  tiny brown mound centre-left; white trapezoid patch + grey wall
  unchanged, no bridge. Score impact: none.
- Forest edge feathering (no slab rectangle): NOT LANDED. Green slab
  rectangle/wall still exposed at us72w_yaw0 top-right and yaw90 left.
- Pine exclusion near panos: PARTIAL/FAILED. Giant spiked cones at
  mcleanmid_yaw180 are gone (+1, replaced by overscale lollipops), but
  toy tiered/spike pines persist in 10+ views incl. leemid_yaw270 right
  foreground, tl688_yaw0 behind roof, downtown_yaw180 ~45% height.
- Crepe repositions in-frame: FAILED as trees. leemid_yaw0 pink is now
  in-frame but a faceted boulder on the lawn (still 3); leemid_yaw90
  pink absent; us72e_yaw0 pink heart-blob prominent in cemetery.
- Church shrunk + centred steeple: LANDED at yaw0 only (+1). Brick
  church fully in-frame right, small white steeple on/near ridge, no
  white corner tower. us72e_yaw90 church still absent left.
- tl688 south poles + treeline: PARTIAL (+1 at yaw180). Pole pair +
  wires now at tl688_yaw180 left; treeline centre-right still absent
  (tiny horizon trees). tl688_yaw270 poles still merged overscale at
  right edge with mailbox, no wires.
- Lee brick house + shade trees: PARTIAL (+1 at yaw180). House is now
  brown-red brick at SV centre position, but fully exposed on flat
  lawn — SV house is hidden behind one big shade tree on an ivy bank;
  foreground brown band ~35% unchanged.
- Downtown full-depth asphalt aprons: PARTIAL (+1 at yaw270). Centre
  apron now runs full-depth sidewalk-to-building at yaw270, partial
  strips at yaw0 right / yaw90 sides; yaw90 centre grass mound and
  yaw180 edge setbacks remain. No storefronts at the sidewalk line.

Fixable bugs vs style ceiling — honest verdict: R29 proves the recent
+6 came entirely from fixable placement defects (church crop, median
slabs, pine cones, white→brick house, missing poles, apron gap), so the
remaining defect list is still mostly fixable bugs, not yet ceiling:
slab rectangles, white patches/voids/slabs, ditch/trench ribbons, brown
apron bands, cropped/merged poles and trees, pink boulders, dark drive
slab and set-back downtown slabs are all placement/geometry/material
fixes that would lift the corridor views (us72w_90, mcleanmid_270,
jimmysims_90, tl688_0, us72e_0) toward 5-6. The ceiling binds after
that, and sooner in the woods: with current lollipop/toy-pine
archetypes, bare trunks on flat lawn, no understory wall, no canopy
closure or dappled shade, no level of placement gets the forest-wall /
woods-tunnel views (jimmysims, mcleanmid, leemid cross-views, us72w
cross-views) to 7-8 against SV — those cap ~5-6 until tree, understory
and ground/leaf-litter archetypes change. us72e_yaw0 (best 5) and the
downtown coherence views are the only ones that could plausibly reach
7 on coherence/arrangement alone; against the dtsouth ref downtown can
never pass (ref-mismatch stands).

Skipped: no re-render/code changes (critic only, per brief). Risk:
downtown scored on coherence per ref-mismatch — its scores say nothing
about the dtsouth SV content; all other spots scored against matched SV panos.

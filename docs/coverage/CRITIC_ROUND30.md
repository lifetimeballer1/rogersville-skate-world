# CRITIC ROUND 30 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame, scored independently. Anchors: 9-10 near-photo;
7-8 right objects/proportions/colours, recognizably same place; 5-6 rough
massing; 3-4 generic/wrong-scale; 1-2 wrong scene. Pass = every yaw ≥7.
Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV = residential dtsouth
street, render = downtown street) — coherence only, said so per row.

R7-fix audit (§4): litter bands are gone (now flat dark patches, defect
transformed), forest-slab rectangles are gone at us72w, gravestones are
smaller, us72e houses are brick_tan, and the tl688 drive is pale. Sloped
ditches, median seating, creek ribbons, pine exclusion, crepe form,
church bearing, pole moves, Lee shade tree and downtown signs did not
land as claimed; church at us72e_yaw0 regressed. Total 93/280 vs R29 94:
0 up, 27 flat, 1 down.

## 1. Scores

| spot | yaw | score | R29 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Slab rectangle gone ✓, guardrail + brown sign-left + road order right, but spaced tall lollipops on bare lawn hill, winding grey creek strip on hill; SV low continuous treeline wall behind guardrail. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median + pole/wire line read, slab wall gone ✓, but no right guardrail, spaced lollipops in open sky; SV forest walls both sides + guardrail foreground-to-vanishing. |
| us72w | 180 | 3 | 3 | Raised grey deck slabs still centre-right (black slit gap) + white horizon void left-centre + flat green void bottom ~40%, no guardrail; SV grass median, huge bottom-frame guardrail, woods wall. |
| us72w | 270 | 3 | 3 | White road patch gone ✓, but left carriageway still raised grey deck, no bridge parapet at crest centre, creek = tiny brown patch on hill, no left foreground guardrail; SV wooded bank, bridge centre-left, guardrails both sides, sign right. |
| us72e | 0 | 4 | 5 | **REGRESSION:** church bearing compromise shrinks church to small distant red barn right edge with white cupola blob (R29: full in-frame right); stones now small ✓ but white, crepe = flat disc with pink balls centre-left, no treeline behind cemetery; SV large brick church right foreground, small grey stones under trees. |
| us72e | 90 | 3 | 3 | Road/poles read, but church absent left (red sliver at edge only), SV field oak right absent, white T-slab bar bottom-centre foreground still; SV church ~20% width left with sign/shrubs, big oak right. |
| us72e | 180 | 4 | 4 | Houses now brick_tan both sides at right length ✓, road reads, but toy tiered pines still centre corridor, giant lollipops cropped at both top corners, no pole pair left foreground; SV small brick/beige houses under full trees, poles left. |
| us72e | 270 | 3 | 3 | Road right + flat field read, but SV shade trees left (~35% canopy) absent — bare lawn, tiny horizon house row, lone lollipop right; SV mature oaks over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Litter band gone → dark oval patches on lawn ✓/✗, but spaced lollipops with sky gaps on flat lawn; SV solid forest wall + understory to pale gravel/leaf shoulder. |
| jimmysims | 90 | 4 | 4 | Road corridor + double-yellow reads, litter patches small ✓, but open parkland, white patch left of road, blue-grey ditch ribbon right to vanishing point; SV shaded woods tunnel, leaf banks to road edge. |
| jimmysims | 180 | 2 | 2 | Blue-grey trench ribbon flatter but still angular V across ~90% foreground + white streaks on lawn + mega brown patch bottom-left + spaced lollipops; SV solid forest on brown leaf-litter bank, no trench. |
| jimmysims | 270 | 3 | 3 | Road curve right reads, litter patches both sides ✓/✗, but blue-grey ditch ribbon winding left foreground still, spaced trees, open sky; SV wooded curve tunnel with leaf banks both sides. |
| mcleanmid | 0 | 3 | 3 | Brown band gone → green strip + one dark patch ✓/✗, but spaced lollipops/toy shapes on lawn with sky gaps; SV dense woods wall to leaf/gravel shoulder, road only at bottom edge. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, trees closer both sides; open sky/no canopy closure, litter-patch ovals, large blue shadow blob still smeared across road centre; SV woods tunnel overhead with dappled shade. |
| mcleanmid | 180 | 3 | 3 | Overscale cropped lollipops left foreground (~40% height) still + blue-grey ditch loop mid-ground + white slab bars bottom foreground + toy tiered pine centre-right distance; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, tree rows both sides, toy pines gone ✓, but parkland lawns, litter-patch ovals right, no shade/canopy closure; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Crepe now right edge but as flat green disc with 2 pink balls (mushroom table, not tree), giant lollipops cropped top centre, white/grey houses through trees right, litter ovals, no pole centre; SV pole centre, woods wall, pink crepe in-frame right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but pink crepe absent left (pink speck at left edge only), long grey house exposed left + white slab patch left of road still, no poles/wires; SV crepe-myrtle + gravel driveway left, pole line centre. |
| leemid | 180 | 3 | 3 | Brick house correct colour/position ✓, but fully exposed centre on flat lawn between foreground giant trees (facade not hidden), no bank/ivy, huge black litter polygons foreground bottom ~25%; SV brick house hidden behind one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Pole + utility box left foreground present ✓, toy tiered pine right gone ✓, but no wires, huge black litter patch bottom-left, white horizon houses, spaced lollipops, no tall pine centre-right; SV tall pine centre-right, dense trees, poles+wires both sides. |
| tl688 | 0 | 4 | 4 | Beige house + red shutters centre ✓, drive now pale ✓ but still wide raised concrete ramp diagonal camera-to-house right foreground, toy tiered pine cluster directly behind roof centre still, bare wire-less pole left; SV smaller house, pale gravel drive horizontal right, leafy canopy behind, diagonal wires. |
| tl688 | 90 | 3 | 3 | Junction reads, pole now centre-distance, but SV pole+mailbox left foreground still absent, oaks right (~35%) absent, grey slab corner bottom-left still, white warehouse right; SV pole+mailbox left foreground, large oaks right. |
| tl688 | 180 | 3 | 3 | Pole pair + straight wires left ✓, but treeline centre-right still absent — empty field, tiny spaced trees/houses on horizon, toy tiered pine left-centre still; SV pole pair left foreground + treeline centre-right filling frame. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left read, mailbox on post right ✓, but overscale merged double poles right edge foreground (no wires), giant twin-blob lollipop left-centre foreground, dark ditch strips along road edges; SV single pole right-distance with wires, broad oak over curved drive centre. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): building right now on full-depth apron at sidewalk ✓ with red trim stripe (awning band, no sign), wires left; but giant double-lollipop right foreground cropped top + toy tiered pine at sidewalk centre-right, road foreground ~40% empty, left open lawn no frontage. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): road strip foreground + buildings left edge / centre-right read as street edges, but centre ~50% is grass mound gap, buildings set back behind lawn/apron pieces, no storefronts at sidewalk line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalk + wires read, toy pine gone ✓, but giant double-lollipop right foreground over wires still (~40% height, cropped), buildings set back at both edges, cropped storage units right edge. |
| downtown | 270 | 4 | 4 | Coherence (ref-mismatch): full-depth asphalt apron centre-left to green-roof building ✓ retained, but buildings still set back behind apron, cropped blue sliver left edge, open lawn right half, no readable signs/awnings/props at line. |

## 2a. DEFECTS — present but wrong (severity first, 16)

1. us72w_yaw180: raised grey deck slabs still stacked centre-right with a black slit gap between decks + left deck edge foreground + bright white horizon void trapezoid at the ground line left-centre + bottom ~40% flat green void with no guardrail. Per-deck seating claim not visible. SV: plain grass median, far guardrail, solid woods wall, huge foreground guardrail.
2. jimmysims_yaw180: angular blue-grey ribbon across ~90% of foreground width (shallower than R29's trench V, still a paved-looking channel) + two thin white streaks on the lawn centre + mega flat brown patch bottom-left. SV: continuous brown leaf-litter bank, no ribbon, no white streaks.
3. us72w_yaw270: left opposite carriageway still a raised grey deck/wall; no bridge parapet anywhere (road crests centre-distance bare); creek ribbon claim = one tiny brown patch on the hill centre-left. SV: wooded bank, bridge centre-left, guardrails both sides with huge left-foreground rail.
4. Blue-grey ditch ribbons still read as paved channels: jimmysims_yaw90 right winding ribbon to vanishing point, jimmysims_yaw270 left foreground winding ribbon, mcleanmid_yaw180 pale loop across mid-ground. SV at all three: gravel/leaf-litter banks, never a blue-grey strip. Ditch-shallowing claim: form unchanged here.
5. Litter PATCHES (R7 fix) read as flat dark decals on lawn, not leaf litter: huge black polygons leemid_yaw180 foreground bottom (~25% of frame) and leemid_yaw270 bottom-left, mega brown patch jimmysims_yaw180 bottom-left, oval patches jimmysims_yaw0/270, mcleanmid_yaw0/90/270, leemid_yaw0. Bands are gone — the replacement reads as burnt/camo spots scattered on mown grass, incl. far from tree bases. SV: upright brown litter concentrated under canopy/at shoulder.
6. us72e_yaw0 church REGRESSION: 41.7° bearing compromise puts the church as a small distant red barn at the right edge with a white cupola blob on the roof (~8% width), vs SV large brick church occupying the right foreground (~20% width) with tall white steeple. R29 had it fully in-frame at near-SV scale (+1 then); R30 reverses that.
7. us72e_yaw0 crepe: flat green disc canopy on a V trunk with discrete pink balls, centre-left foreground in the cemetery — a mushroom table, not a crepe-myrtle. Same disc+pink-balls form at leemid_yaw0 right edge (cropped). SV: full pink-green flowering tree with trunk/canopy structure.
8. us72e_yaw90: white T-slab bar bottom-centre foreground (~15% frame width) still + church entirely absent at left (edge sliver only) + SV field oak right absent.
9. mcleanmid_yaw180: overscale cropped lollipops left foreground (largest ~40% of frame height, tops out of frame) + white slab bars along bottom foreground road edge + toy tiered pine centre-right in the distance. 60 m pine exclusion failed here.
10. mcleanmid_yaw90: large blue-grey shadow blob still smeared across road centre (artefact, not canopy shade) + litter-patch ovals both sides.
11. leemid_yaw90: pink crepe absent entirely (pink speck at left frame edge only) + large white slab patch left of road at the exposed long grey house. SV: gravel driveway, grass verge, crepe-myrtle foreground left, no slab.
12. leemid_yaw180: brick house fully exposed centre (~25% width) on flat lawn; claimed big shade tree is foreground cropped giants at left whose canopies are out of frame — facade remains fully visible, no bank, no ivy. SV: house hidden in shade of one big tree on banked ivy yard.
13. tl688_yaw0: pale drive is still a wide raised concrete ramp running diagonally camera-to-house filling the right foreground (~40% of frame height at bottom right) vs SV narrow pale gravel drive running horizontally right at mid-frame; toy tiered pine cluster (3 spikes) directly behind the roof centre still.
14. tl688_yaw270: overscale merged double poles + mailbox at right edge foreground (combined ~15% of frame width, no wires) + giant twin-blob lollipop left-centre foreground (~35% height) + new dark ditch strips hugging both road edges in the foreground. SV: single pole at right-distance with wires, broad oak centre over curved drive.
15. us72e_yaw180: giant lollipops cropped at both top corners + toy tiered pines (stacked green cones) still prominent in the centre corridor at vanishing point, despite brick_tan houses ✓ both sides. No pole pair at left foreground.
16. Downtown coherence (ref-mismatch): giant cropped double-lollipop right foreground at yaw0 (~50% height, trunk masking the building) and yaw180 (~40%, over wires); toy tiered pine at sidewalk yaw0 centre-right still; yaw90 centre grass-mound gap between set-back buildings; yaw270 cropped blue sliver at left edge. Awnings = red trim stripe only; no readable signs or storefronts at the sidewalk line in any yaw. Internal defects, not scored against dtsouth content.

## 2b. GAPS — missing density/detail (9)

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in EVERY wooded cross-view: spaced lollipop trunks on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder. Pine exclusion within 60 m of panos still failed in us72e_yaw0 (horizon), us72e_yaw180 (corridor centre), mcleanmid_yaw180, tl688_yaw0 (behind roof), tl688_yaw180, downtown_yaw0.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90/270). No dappled shade on asphalt anywhere (mcleanmid_yaw90 blue blob is defect #10, not shade).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame and far guardrails absent, us72w_yaw270 bridge + left foreground guardrail absent (right guardrail present only in distance, thin white). us72w_yaw0 guardrail present but reads as thin white strip vs SV metal rail at road edge.
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90, wires on leemid_yaw270 left pole and tl688_yaw0 left pole, pole+mailbox left foreground tl688_yaw90 (pole now centre-distance at junction, still wrong place, no mailbox), pole pair left foreground us72e_yaw180. (tl688_yaw180 pole pair + wires present ✓ retained.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270, large oaks right tl688_yaw90, treeline centre-right tl688_yaw180 (still tiny horizon trees), tall pine centre-right leemid_yaw270 (lollipops instead), big shade tree over house leemid_yaw180 (defect #12), big leafy tree left + tall pines behind house tl688_yaw0.
6. Cemetery backdrop: us72e_yaw0 centre treeline behind the stones absent (sky gap to horizon between spaced lollipops); stones now small ✓ but still white, no canopy shade over them (defect #6/#7 companions).
7. House detail/variety: porches, brick/beige mix, roof pitch, chimneys, driveways missing or generic everywhere (us72e_yaw180 brick_tan ✓ colour/length now landed, but no porch/shade; leemid_yaw180 brick ✓ but no porch/ivy/bank; leemid_yaw90 unreadable driveway under white slab; tl688_yaw180 houses tiny on horizon; grey/blue-window rows at leemid_yaw0/270, us72e_yaw270).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, readable signs, awnings (trim stripe only), mailboxes or hydrants visible in any yaw; buildings are dark-window slabs set back behind aprons/lawns — yaw0 right apron ✓ and yaw270 centre apron ✓ retained, but frontage still not at the line and giant foreground trees mask it.
9. Ground/road texture flat: uniform green lawn + slate-blue asphalt with dark dash flecks in all 28 vs SV mottled/warm lawn, warm grey cracked asphalt, leaf litter, gravel shoulders. Litter patches (defect #5) and crepe form (defect #7) are the visible symptoms; no upright litter or gravel shoulder reads anywhere.

## 3. AF work orders (28 views <7; AF-282–AF-309, spot order)

AF-282 | us72w_yaw0 | spaced tall lollipops on lawn hill + grey creek strip on hill; SV low continuous treeline wall, guardrail + grass verge | REDESIGN | densify front treeline to ground line behind guardrail, remove/hide creek strip on hill face, keep guardrail/sign positions
AF-283 | us72w_yaw90 | no right guardrail, spaced lollipops in open sky; SV forest walls both sides + guardrail foreground-to-vanishing | RESCALE | close treeline to road edge both sides, add right guardrail at SV line from foreground to vanishing
AF-284 | us72w_yaw180 | raised grey deck slabs + black slit centre-right, white horizon void left, no foreground guardrail | REDESIGN | seat/remove both deck slabs flush with carriageways (no slit), close horizon void with treeline to ground line, foreground guardrail at SV line bottom-frame
AF-285 | us72w_yaw270 | raised grey deck left carriageway, no bridge parapet, creek = tiny brown patch, no left guardrail | REDESIGN | seat left deck, build bridge parapet + grass creek bank filling to carriageway edge at SV centre position, left guardrail foreground-to-bridge
AF-286 | us72e_yaw0 | church REGRESSED to small distant barn + cupola blob right edge, crepe = disc+pink balls, no treeline behind cemetery | REPOSE | restore church to R29 in-frame right-foreground scale/position with tall steeple (undo 41.7° compromise at this pano), rebuild crepe as trunk+canopy+flower tree, treeline behind cemetery, grey stones under canopy (keep small stone size)
AF-287 | us72e_yaw90 | church absent left, SV field oak right absent, white T-slab bottom-centre | REPOSE | move church to SV left-foreground position at SV scale with sign/shrubs, add large field oak right, delete foreground T-slab
AF-288 | us72e_yaw180 | toy tiered pines centre corridor + giant cropped lollipops corners, no pole pair left (brick_tan houses ✓ keep) | RESCALE | replace corridor toy pines with broadleaf at SV setbacks, set foreground corner trees back/out of frame tops, pole pair left foreground at SV positions
AF-289 | us72e_yaw270 | SV shade trees left (~35% canopy) absent, bare field + horizon house row + lone lollipop right | NEW | large shade trees left foreground at SV positions/scale over mown field to curb, cluster houses to SV sizes/positions, remove lone right lollipop or move into tree line
AF-290 | jimmysims_yaw0 | spaced lollipops, sky gaps, dark oval litter decals on lawn, no pale gravel shoulder; SV forest wall + understory to pale gravel/leaf shoulder | NEW | understory brush wall to ground + pale gravel/leaf shoulder at SV line, densify canopy, litter patches → concentrated litter under trees/at shoulder only
AF-291 | jimmysims_yaw90 | open parkland + blue-grey ditch ribbon right + white patch left of road; SV woods tunnel to road edge, leaf banks | RESCALE | close tree lines to both road edges, ditch ribbon → flat grass/leaf bank, remove white patch, litter patches → shoulder litter
AF-292 | jimmysims_yaw180 | blue-grey ribbon V across foreground + white streaks + mega brown patch bottom + spaced lollipops on lawn | REDESIGN | remove ribbon entirely (grassed/leaf bank to shoulder), delete white streaks and foreground mega-patch, dense forest bank + understory + upright litter shoulder, no lawn between road and trees
AF-293 | jimmysims_yaw270 | blue-grey ditch left foreground + litter ovals + spaced trees/open sky; SV wooded curve tunnel, leaf banks both sides | REDESIGN | remove ditch ribbon, leaf banks both sides from road edge, close canopy over curve, litter patches → concentrated shoulder litter
AF-294 | mcleanmid_yaw0 | spaced lollipops on lawn, sky gaps, dark patch lower right; SV dense woods to leaf/gravel shoulder | NEW | understory wall + leaf/gravel shoulder (reuse AF-290 kit), densify to ground line, remove isolated lawn patch
AF-295 | mcleanmid_yaw90 | open sky/no canopy closure, blue shadow blob on road centre, litter ovals; SV canopy tunnel overhead, dappled shade | RESCALE | densify canopy to road edge both sides over carriageway, remove blob artefact (real canopy shade only), litter ovals → shoulder litter
AF-296 | mcleanmid_yaw180 | overscale cropped lollipops left foreground + ditch loop + white slab bars bottom + toy pine centre-right | REPOSE | set foreground trees back to SV setback/scale, remove ditch loop (grassed swale) and slab bars, understory wall to ground, exclude/replace toy pine within 60 m
AF-297 | mcleanmid_yaw270 | parkland lawns both sides, litter ovals right, no shade (toy pines gone ✓ keep) | RESCALE | densify canopy to both road edges, lawns → understory/leaf banks at edges, litter ovals → concentrated shoulder litter
AF-298 | leemid_yaw0 | crepe = disc+pink balls right edge cropped, lollipops cropped top-centre, no pole centre, litter ovals | REDESIGN | build crepe tree (trunk+canopy+red flower) fully in-frame right at SV size, set foreground trees back, pole centre-distance with wires, densify woods wall, litter → shoulder/under-tree only
AF-299 | leemid_yaw90 | pink crepe absent left (edge speck), white slab patch + exposed grey house left, no poles/wires | REPOSE | pink crepe tree fully in-frame left foreground at SV position, delete white slab, conceal/shrink grey house, gravel driveway + pole line with wires, grass banks both sides
AF-300 | leemid_yaw180 | brick house exposed centre (shade tree does not cover facade), no bank/ivy, huge black litter polygons foreground | REPOSE | one large shade tree positioned over/in front of house at SV position hiding facade, banked ivy yard (remove foreground litter polygons → ivy/grass bank), porch/ivy detail
AF-301 | leemid_yaw270 | huge black litter patch bottom-left, white horizon houses, no wires on left pole, no tall pine centre-right (pole/box ✓, toy pine gone ✓ keep) | RESCALE | remove foreground mega-patch (grass/leaf shoulder), tall pine centre-right at SV height/position, densify both-side trees to edge, set back/shrink horizon houses, add wires to left pole line
AF-302 | tl688_yaw0 | wide raised pale concrete drive ramp diagonal to house, toy pine cluster behind roof, wire-less pole left, house too large/close | REDESIGN | narrow drive to SV width in pale gravel running horizontally right at SV line (flush, no ramp edge), remove toy pines behind roof (leafy canopy/pines at SV scale), shrink/set house to SV size/position, big tree left, wires on pole line
AF-303 | tl688_yaw90 | no pole/mailbox left foreground, no oaks right, grey slab corner bottom-left, white warehouse right | NEW | pole + mailbox left foreground at SV positions/scale with wires, large oaks right canopy cluster, delete slab corner, remove/replace warehouse with SV-scale house
AF-304 | tl688_yaw180 | pole pair + wires ✓ left, but no treeline centre-right, tiny horizon houses/trees, toy pine left-centre | NEW | treeline centre-right at SV height/density behind field to ground line, remove/replace toy pine, houses to SV scale (keep poles/wires)
AF-305 | tl688_yaw270 | merged overscale double poles + mailbox right foreground no wires, giant twin-blob lollipop left-centre, dark ditch strips at road edges | REPOSE | single pole at SV distance right with wires, mailbox to SV size at SV position, broad oak at SV scale over drive centre replacing twin-blob, remove ditch strips (grass verge to road edge)
AF-306 | downtown_yaw0 | coherence (ref-mismatch): giant double-lollipop right foreground masking building, toy pine at sidewalk, trim-stripe awning/no sign, left open lawn | REDESIGN | smaller set-back street tree right (move giant lollipop out of pano radius), remove sidewalk toy pine, readable awning + sign + storefront at sidewalk line right, extend frontage left across lawn, props at line
AF-307 | downtown_yaw90 | coherence (ref-mismatch): centre grass-mound gap ~50%, buildings set back both sides, no frontage at line | REDESIGN | frontage walls at sidewalk both sides with storefronts/signs/awnings, level mound to sidewalk grade (full-depth aprons both sides, no lawn gap), props at line
AF-308 | downtown_yaw180 | coherence (ref-mismatch): giant double-lollipop right foreground over wires, buildings set back at edges, cropped storage units right | REPOSE | move giant lollipop out of pano radius, smaller street tree at sidewalk, pull frontage to sidewalk line across full width, pull right-edge units in-frame or remove crop
AF-309 | downtown_yaw270 | coherence (ref-mismatch): full-depth apron ✓ but buildings set back behind it, cropped blue sliver left edge, open lawn right, no readable signs/props | REDESIGN | pull frontage to sidewalk line across apron with awnings/signs, pull left building fully in-frame, extend frontage right across lawn gap, props at line

## 4. Verdict + delta vs R29

| spot | verdict | R30 scores | R29 | dominant visual gap (one phrase) |
|---|---|---|---|---|
| us72w | FAIL | 4/4/3/3 | 4/4/3/3 | deck slabs + white void + no bridge/guardrails, spaced lollipops |
| us72e | FAIL | 4/3/4/3 | 5/3/4/3 | church regressed yaw0, hero church/oak still absent elsewhere |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | blue-grey ribbon + decal litter instead of leaf-bank forest wall |
| mcleanmid | FAIL | 3/4/3/4 | 3/4/3/4 | spaced lollipop parkland + blue blob, no woods tunnel |
| leemid | FAIL | 3/3/3/3 | 3/3/3/3 | disc-crepe/absent crepe + exposed houses + black litter polygons |
| tl688 | FAIL | 4/3/3/3 | 4/3/3/3 | concrete-ramp drive + toy pines behind roof, treeline/oaks missing |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/4 | 4/3/3/4 | window-slab buildings set back behind aprons, giant foreground trees, no signs |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Total 93/280 vs R29 94.
Delta vs R29: 0 up, 27 flat, 1 down (us72e_yaw0 5→4, church bearing regression).
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89 →
R27 89 → R28 88 → R29 94 → R30 93.
The R29 break (+6) is given back in part; R30 is a plateau round — every
claimed fix either transformed a defect into a new form (bands→decals,
trench→flat ribbon, dark drive→pale ramp) or did not land (decks, creek,
pines, crepe, poles, shade tree, signs), and one landed fix (church
bearing) regressed its view.

R7-fix audit (visual only):
- Shallower ditch profile (no trench V): PARTIAL at jimmysims_yaw180 only
  (ribbon now flat on the ground, still blue-grey across ~90% of frame);
  jimmysims_yaw90/270 and mcleanmid_yaw180 ribbons unchanged. No score change.
- Litter PATCHES instead of continuous bands: LANDED as form, FAILED as
  read. Bands gone everywhere, but patches are flat dark ovals/polygons
  scattered on mown lawn (oversize/black at leemid_yaw180/270 foreground),
  not concentrated leaf litter under trees/at shoulders. No score change.
- Median seated per-deck + creek ribbons in both trenches: NOT LANDED.
  us72w_yaw180 decks still raised with black slit; us72w_yaw270 shows one
  tiny brown patch, no ribbon reaching the carriageway, no bridge;
  us72w_yaw0 creek strip visible on the hill reads as a grey path.
- Canopy-patch box skipped near pano: LANDED at us72w_yaw0/yaw90 (green
  slab rectangles/walls gone) — but the replacement is open lawn hill with
  spaced lollipops, so no score change.
- pine_2/dark_cypress excluded within 60 m of panos: FAILED. Toy tiered
  pines persist at us72e_yaw180 corridor centre, mcleanmid_yaw180
  centre-right, tl688_yaw0 directly behind roof (cluster of 3),
  tl688_yaw180 left-centre, us72e_yaw0 horizon, downtown_yaw0 sidewalk.
  (Gone at leemid_yaw270 and downtown_yaw180 — credited in those rows, flat.)
- Real crepe-myrtle trees: FAILED as trees. us72e_yaw0 and leemid_yaw0 are
  flat disc canopies with pink balls; leemid_yaw90 pink is absent (edge speck).
- Church bearing compromise (41.7°): REGRESSION. us72e_yaw0 church is now a
  small distant barn with cupola blob at the right edge (was full in-frame
  right in R29, −1); us72e_yaw90 church still absent.
- Grey smaller gravestones + cemetery trees: PARTIAL. Stones at us72e_yaw0
  are now small specks ✓ (scale landed) but still white, with no canopy
  shade and no treeline behind the cemetery.
- tl688 narrow pale drive + pole moves: PARTIAL. Drive is pale now, but
  still a wide raised ramp on the wrong (diagonal camera-to-house) line;
  pole at yaw90 moved only to centre-distance (SV: left foreground with
  mailbox), yaw270 poles still merged overscale at right edge, yaw0 pole
  still wire-less.
- Lee brick house + big shade tree + ivy: PARTIAL/NOT LANDED. Brick ✓
  retained; shade tree does not hide the facade (foreground giants, canopy
  out of frame); no bank, no ivy; foreground litter polygons added.
- Downtown full-depth asphalt aprons + awnings/signs: PARTIAL. Aprons at
  yaw0 right and yaw270 centre retained ✓; awnings are a red trim stripe
  with no readable signs/storefronts; giant foreground lollipops mask the
  frontage at yaw0/yaw180.
- us72e house brick_tan 12×9: LANDED at yaw180 (tan houses both sides at
  plausible length ✓) — score held at 4 by giant corner lollipops, corridor
  toy pines and missing pole pair.

Fixable bugs vs style ceiling — honest verdict: R30 is mostly fixable bugs
not yet fixed, not ceiling: raised deck slabs/slit, white void/T-slab/
slab bars, blue-grey ditch ribbons, decal litter patches, disc-crepes,
toy-pine placements, church bearing/scale, pale-ramp drive orientation,
merged overscale poles, exposed Lee house, and set-back sign-less downtown
frontage are all placement/geometry/material fixes that would lift the
corridor and hero-object views (us72w_0/90, us72e_0/180, tl688_0, downtown_0/270,
mcleanmid_270) toward 5-6 — several were already proven in R29 (+1 each) and
R30 shows three of them (church, stones, brick_tan) can regress when moved.
The ceiling binds after that, and sooner in the woods: with current
lollipop/toy-pine archetypes, bare trunks on flat lawn, no understory wall,
no canopy closure or dappled shade, and flat lawn/asphalt textures, no
placement pass gets the forest-wall / woods-tunnel views (jimmysims,
mcleanmid, leemid cross-views, us72w cross-views) to 7-8 against SV — those
cap ~5-6 until tree, understory and ground/leaf-litter archetypes change.
No view is within reach of 7 today (best 4); against the dtsouth ref downtown
can never pass (ref-mismatch stands).

Skipped: no re-render/code changes (critic only, per brief). Risk:
downtown scored on coherence per ref-mismatch — its scores say nothing
about the dtsouth SV content; all other spots scored against matched SV panos.

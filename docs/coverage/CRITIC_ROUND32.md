# CRITIC ROUND 32 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame, scored independently. Anchors: 9-10 near-photo;
7-8 right objects/proportions/colours, recognizably same place; 5-6 rough
massing; 3-4 generic/wrong-scale; 1-2 wrong scene. Pass = every yaw ≥7.
Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV = residential dtsouth
street, render = downtown street) — coherence only, said so per row.

Archetype audit: tree form visibly changed (single lollipop ball →
2-4 flat-shaded polyhedron chunks per crown), porches/posts now appear
on three houses, grass mottling and asphalt flecks are visible up close.
No view crossed an anchor band: total 94/280, identical to R31
(28 flat, 0 up, 0 down). Placement/density, not crown shape alone,
is what the scores are measuring.

## 1. Scores

| spot | yaw | score | R31 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Guardrail + road order right, multi-blob crowns now clustered, but spaced gem-blob trees on bare lawn hill, grey creek path on hill, blank sign left; SV low continuous treeline wall behind steel guardrail. |
| us72w | 90 | 4 | 4 | Highway vanishing + median + pole/wire line read, but toy tiered pine centre-distance, spaced blobs in open sky, olive median wedge intruding bottom; SV forest walls both sides + guardrail foreground-to-vanishing. |
| us72w | 180 | 3 | 3 | Raised deck slabs centre with dark slit + white horizon void left-centre + flat green void bottom ~40%, no guardrails, tiered pines right hill; SV grass median, huge bottom guardrail, woods wall. |
| us72w | 270 | 3 | 3 | Left carriageway still raised grey deck/wall, no bridge parapet at crest, blank sign right edge, spaced blobs on hills; SV bridge centre-left, wooded bank, guardrails both sides. |
| us72e | 0 | 4 | 4 | Cemetery + junction + brick church right + pole right present, hashed shrubs at church, but steeple still a white cupola/dome peeking behind ridge, crepe = flat green disc with twig sticks centre-left, no treeline behind stones; SV tall-steeple church right foreground, pink crepe left. |
| us72e | 90 | 3 | 3 | Road/poles/houses horizon read, but church absent left (far house only), SV field oak right absent, white T-bar bottom-centre foreground still; SV church + sign left foreground, big oak right. |
| us72e | 180 | 4 | 4 | Tan houses both sides + stop-sign back left read, beige siding texture faint on right house, but toy tiered pine still centre corridor, giant cropped blob trees top corners, no pole pair left foreground; SV houses under full trees, poles left. |
| us72e | 270 | 3 | 3 | Field left + road right read, grass mottling visible, but SV shade trees left absent, bare lawn, no curb/gutter, tiny horizon house row, lone blob trees at edges; SV mature oaks over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Denser multi-blob rows read, but spaced trunks on lawn with sky gaps under crowns, dark litter discs on slope right, no understory, green strip not pale gravel shoulder; SV solid forest wall + understory to pale shoulder. |
| jimmysims | 90 | 4 | 4 | Road corridor + double-yellow reads, tree rows closer, but open-sky parkland, grey stream ribbon right, litter discs left, white patch at road edge; SV shaded woods tunnel to the road edge. |
| jimmysims | 180 | 2 | 2 | Raised angular blue-grey ribbon channel across foreground bottom with side wall + white streaks among trees + spaced blob lawn; SV solid forest on brown leaf-litter bank, no ribbon. |
| jimmysims | 270 | 3 | 3 | Road curve reads, but winding grey ribbon left foreground, litter discs right field, spaced blobs/open sky, broken yellow marks on asphalt; SV wooded curve tunnel, leaf/sand banks both sides. |
| mcleanmid | 0 | 3 | 3 | Multi-blob crowns denser, but parkland lawn with sky gaps under crowns, litter discs at every trunk base, solid olive strip foreground, small tiered conifer right distance; SV dense woods wall to leaf/gravel shoulder. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, tree rows both sides, but open sky/no canopy closure, rectangular blue shadow blob still on road right-centre, litter discs; SV woods tunnel overhead, dappled shade. |
| mcleanmid | 180 | 3 | 3 | Overscale cropped blob trees left foreground + winding grey path loop mid-ground + white slab bars bottom foreground + toy tiered pines right and left distance; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, denser blob rows both sides, but parkland lawns, large litter discs right foreground, no canopy closure/shade; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Crepe right = flat green disc on splayed trunks, cropped, no pink; cropped blob trees top, tiered pines left/centre distance, litter discs left lawn, blue siding–hashed houses through gaps right, no centre pole; SV pole centre, woods wall, pink crepe right. |
| leemid | 90 | 3 | 3 | Grey house left now shows a token porch canopy on posts ✓, but large white slab pad still in front of it, pink crepe absent left foreground, no poles/wires or junction drive, big oak right absent; SV pink crepe left, gravel drive, pole line centre, big oak right. |
| leemid | 180 | 4 | 4 | Brick house centre now shows white porch posts + hashed grey gable ✓, field right reads, but facade still fully exposed (shade trees are cropped giants at left, not over the house), no bank/ivy, dark olive strip bottom; SV brick house hidden under one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Pole + utility box left foreground ✓, road right reads, but no wires, no tall pine centre (SV hero pine), spaced blobs, white horizon houses left, litter discs right; SV tall pine centre, poles + wires both sides. |
| tl688 | 0 | 4 | 4 | White house + red shutters centre + shrubs + centre porch recess read, field reads, but drive is still a wide raised pale concrete ramp diagonal right foreground, dark roof vs SV light, wire-less pole left, tall pines behind house replaced by one blob tree over roof, big tree left absent; SV narrow gravel drive right, tall pine canopy behind house. |
| tl688 | 90 | 3 | 3 | Junction ribbons + centre-distance pole read, but SV pole + mailbox left foreground absent, oaks right absent (small distant blobs only), white slab wedge bottom-left still, long white warehouse right; SV pole+mailbox left, large oaks right, stop sign. |
| tl688 | 180 | 3 | 3 | Pole pair + wires left ✓ retained, but treeline centre-right still absent — open field, tiny horizon houses, toy tiered pine left-centre and small conifers centre-right; SV pole pair left + treeline centre-right filling frame. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left + mailbox right read, but merged overscale double poles right foreground (no wires), giant 3-polyhedron tree cropped left-centre foreground, dark ditch wedges hugging both road edges; SV single pole right-distance with wires, broad oak over curved drive. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): building right on apron with red trim + wires left read, but giant multi-blob tree right foreground cropped over sidewalk, tiered pine centre-right behind houses, left open lawn, road foreground ~40% empty, elongated blob trees left distance. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): window-slab buildings at both edges + sidewalk read, hashed beige house left-centre, but centre ~50% still a grass-mound gap, frontage set back behind lawn both sides, small tiered pine centre distance, no storefronts at the line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalks + green-roof houses read, but giant cropped multi-blob tree right foreground over wires, elongated blob tree left-of-centre, buildings set back at both edges, cropped dark unit right edge. |
| downtown | 270 | 4 | 4 | Coherence (ref-mismatch): green-roof building left (chimney token on roof) + storage row centre on wide apron read, but frontage set back behind apron, open lawn right half, cropped dark unit left edge, no readable signs/awnings at the line. |

## 2a. DEFECTS — present but wrong (severity first, 16)

1. us72w_yaw180: raised grey deck slabs still stacked centre-right with dark slit + bright white horizon void at ground line left-centre + bottom ~40% flat olive void, no guardrails. SV: plain grass median, far guardrail, solid woods wall, huge foreground guardrail.
2. jimmysims_yaw180: raised angular blue-grey ribbon channel with visible side wall across foreground bottom + thin white streaks among mid-ground trees + spaced blob trees on lawn. SV: continuous brown leaf-litter bank under solid forest wall, no ribbon, no streaks.
3. us72w_yaw270: left opposite carriageway still raised grey deck/wall to crest; no bridge parapet (bare road crest centre-distance); blank brown sign right edge. SV: wooded bank, bridge centre-left, guardrails both sides.
4. Blue-grey ditch/stream ribbons still read as paved channels: jimmysims_yaw90 right winding ribbon, jimmysims_yaw270 left winding ribbon, mcleanmid_yaw180 pale loop across mid-ground, us72w_yaw0 grey creek path on hill right. SV at all four: gravel/leaf-litter banks or grass, never a blue-grey strip.
5. New multi-blob crowns read as faceted gemstone clusters on straight poles, not oaks: uniform dark-green flat polyhedra (2-4 disconnected chunks, 1-2 branch stubs) — giant cropped examples us72w_yaw0 right foreground, tl688_yaw270 left (3 huge polyhedra on one trunk), mcleanmid_yaw180 left, leemid_yaw180 left, downtown_yaw0/180 right. Single-ball lollipop is gone; irregular oak canopy is not there either.
6. Litter discs still wrong: flat dark-brown ovals scattered on mown grass — jimmysims_yaw0 slope/right, yaw90 left, yaw270 right; mcleanmid_yaw0 at trunk bases, yaw90 both sides, yaw270 large right foreground; leemid_yaw0 left lawn. SV: upright brown litter concentrated at shoulder/under canopy only.
7. Toy tiered pines still inside pano views despite procedural-pine replacement claim: us72w_yaw90 centre-distance stacked tiers, us72e_yaw180 corridor centre, mcleanmid_yaw180 right + left distance, tl688_yaw180 left-centre (+small centre-right), leemid_yaw0 left/centre distance, downtown_yaw90 centre distance, mcleanmid_yaw0 small right. The irregular pine template is not what renders at these spots.
8. Crepe-myrtle flowers still absent: us72e_yaw0 centre-left and leemid_yaw0 right edge are flat green discs on splayed trunks (us72e adds bare twig sticks above the disc) with zero pink/red in the canopy surface; leemid_yaw90 crepe absent entirely. SV: pink crepe fills left foreground (yaw90 ~20% of frame) / right edge (yaw0).
9. us72e church: yaw0 brick building right with round window + shrub row ✓ but steeple is a white cupola/dome peeking just above the ridge at the right edge — SV tall thin white spire rises well above roof in right foreground. yaw90 church absent at left (distant house only, no sign/shrubs) + white T-bar slab bottom-centre foreground still.
10. White slab pads/bars still: leemid_yaw90 large pad in front of grey house left, tl688_yaw90 wedge bottom-left, mcleanmid_yaw180 bars along bottom foreground road edge, us72e_yaw90 T-bar, jimmysims_yaw90 white patch at road edge. SV at all five: grass verge / gravel driveway, no slab.
11. tl688_yaw0 drive: still a wide raised pale-concrete ramp with side walls running diagonally camera-to-house across right foreground — not flush 1.8 m gravel on SV's horizontal rightward line. Roof dark slate vs SV light grey; pole left wire-less.
12. tl688_yaw270: merged overscale double poles + mailbox at right edge foreground (no wires) + dark ditch wedges hugging both road edges (plus giant tree, defect #5). SV: single pole right-distance with wires, grass verges.
13. mcleanmid_yaw90: rectangular blue-grey shadow blob still on asphalt right-centre (artefact rectangle, not canopy shade) + litter discs (defect #6).
14. leemid exposed houses: yaw180 brick house centre fully exposed on flat lawn — porch posts now visible ✓ but claimed shade tree is the cropped foreground giants at left, facade fully visible, no bank, no ivy, solid dark-olive terrain strip bottom foreground. yaw90 grey house still exposed over slab (defect #10) though porch canopy landed. SV yaw180: house hidden in shade of one big tree on banked ivy yard.
15. Solid olive verge strips: flat untextured green bands across bottom foreground — us72w_yaw180/270, mcleanmid_yaw0, leemid_yaw180/270, tl688_yaw180, jimmysims_yaw90 right. The 2048 grass texture does not reach these strips; they read as geometry, not ground.
16. Downtown coherence (ref-mismatch): giant multi-blob trees right foreground yaw0/yaw180 (defect #5), tiered pine yaw90 centre, yaw90 centre grass-mound gap between set-back window-slab buildings, yaw270 frontage set back behind wide apron + open lawn right, cropped edge units yaw180 right / yaw270 left. Awnings = red trim stripe only; no readable signs or storefronts at the sidewalk line in any yaw.

## 2b. GAPS — missing density/detail (9)

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in every wooded view: spaced blob-trunk parkland with sky visible between/under crowns substitutes for SV's wall of woods reaching the shoulder (us72w_yaw0/90 low treeline wall; jimmysims/mcleanmid/leemid woods walls). The claimed understory-clump template is not visible at any trunk base in any view — bases sit on bare mown lawn. Correct tall pines simultaneously missing where SV shows them: tl688_yaw0 behind house, leemid_yaw270 centre.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90). No dappled shade on asphalt anywhere (mcleanmid_yaw90 blob is defect #13, not shade).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent; us72w_yaw180 bottom-frame + far guardrails absent; us72w_yaw270 bridge + left foreground guardrail absent. us72w_yaw0 guardrail present but thin white fence vs SV metal rail at road edge.
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90 (none at all) and leemid_yaw270, wires on tl688_yaw0 left pole, pole+mailbox left foreground tl688_yaw90, pole pair left foreground us72e_yaw180. (tl688_yaw180 pole pair + wires ✓, leemid_yaw270 pole/box ✓ retained.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270 (~35% canopy), large oaks right tl688_yaw90, treeline centre-right tl688_yaw180 (still tiny horizon trees), tall pine centre leemid_yaw270, big shade tree over house leemid_yaw180 (defect #14), big leafy tree left + tall pines behind house tl688_yaw0, cemetery treeline backdrop us72e_yaw0.
6. Cemetery read: us72e_yaw0 stones are white specks with sky gaps behind — no treeline wall, no canopy shade over stones, no cemetery sign (SV sign left of pink crepe).
7. House detail/variety — partial landing only: porch posts/canopy now visible on leemid_yaw90 grey house, leemid_yaw180 brick house and tl688_yaw0 centre recess ✓; hashed siding faintly visible on blue houses (leemid_yaw0 right, leemid_yaw180 gable) at close range; chimneys token/tiny (downtown_yaw270 roof, one us72e_yaw180 house). Still missing everywhere: carports/garage wings, driveways (except wrong ramp/slabs), varied roof colours (uniform dark slate), porch depth/railings. Curb/gutter absent us72e_yaw270 (SV curb curve bottom frame).
8. Downtown frontage/props (coherence): no storefronts at sidewalk line, readable signs, awnings (trim stripe only), mailboxes or hydrants in any yaw; buildings are dark-window slabs set back behind aprons/lawns (yaw0 right apron, yaw270 apron retained as aprons, frontage still not at line).
9. Ground/road texture — partial: 2048 grass mottling is visible in mid-ground lawns (us72e_yaw270, tl688_yaw0, us72w_yaw0) ✓ and asphalt shows grit flecks up close (us72e_yaw0, downtown foregrounds) ✓, but asphalt still reads blue-slate with repeated dark dash flecks/streaks vs SV warm-grey cracked pavement (cracks not readable), foreground olive strips stay flat (defect #15), and no gravel shoulder reads anywhere at jimmysims/mcleanmid/leemid.

## 3. AF work orders (28 views <7; AF-338–AF-365, spot order)

AF-338 | us72w_yaw0 | spaced gem-blob trees on bare lawn hill, grey creek path on hill, blank sign, thin white guardrail | REDESIGN | oak template → irregular merged canopy (displaced/subdivided blobs, varied greens, branch arms to ground-line density), densify front treeline to ground line behind a metal-rail guardrail, remove creek path on hill face, sign text on brown board, understory clumps at bases
AF-339 | us72w_yaw90 | toy tiered pine centre, spaced blobs/open sky, olive median wedge foreground, no right guardrail | RESCALE | purge tiered-pine archetype from corridor (irregular pine/broadleaf at SV setbacks), close treeline to both road edges, right guardrail foreground-to-vanishing, median wedge → grass-textured median at grade
AF-340 | us72w_yaw180 | raised deck slabs + slit, white horizon void, flat olive void bottom, no guardrails, tiered pines right | REDESIGN | seat both decks flush (no slit/side walls), close horizon void with treeline to ground line, foreground bottom-frame guardrail at SV line + textured grass median, purge tiered pines from hill
AF-341 | us72w_yaw270 | raised deck left carriageway, no bridge parapet, blank sign, no left guardrail | REDESIGN | seat left deck, build bridge parapet at SV centre-left over grassed creek bank to carriageway edge, left guardrail foreground-to-bridge, sign text, densify both hillsides
AF-342 | us72e_yaw0 | cupola-peek steeple right edge, crepe = flowerless disc + twigs centre-left, no treeline behind cemetery, white-speck stones | REPOSE | church to SV right-foreground scale, tall thin steeple fully above ridge at SV height, crepe rebuilt with pink flower clusters in canopy surface at SV spot, treeline wall behind cemetery, grey stones under canopy shade, cemetery sign
AF-343 | us72e_yaw90 | church absent left, field oak right absent, white T-bar bottom-centre | REPOSE | church to SV left-foreground at SV scale with sign/shrubs, large field oak right at SV position/scale (irregular oak template), delete foreground T-bar slab, grass verge to road edge
AF-344 | us72e_yaw180 | toy tiered pine centre corridor, cropped giant blobs top corners, no pole pair left (siding texture ✓ keep, expand) | RESCALE | purge tiered pine here, set corner trees back/out of frame tops, pole pair left foreground at SV positions with wires, porches/chimneys on tan houses
AF-345 | us72e_yaw270 | SV shade trees left absent, bare field, no curb/gutter, tiny horizon houses | NEW | large shade trees left foreground at SV positions/scale over mown field, curb + gutter curve at SV bottom-frame line, houses to SV sizes/positions with porches
AF-346 | jimmysims_yaw0 | spaced blob trunks, sky gaps, litter discs on slope, green strip not gravel shoulder | NEW | understory clump wall to ground + pale gravel/leaf shoulder at SV line, densify canopy with irregular oak/pine mix, litter discs → concentrated litter under trees/at shoulder only
AF-347 | jimmysims_yaw90 | parkland + grey stream ribbon right + litter discs + white road-edge patch; SV woods tunnel | RESCALE | close tree lines to both road edges with canopy over carriageway, stream ribbon → flat grass/leaf bank, remove white patch, litter discs → shoulder litter, understory at edges
AF-348 | jimmysims_yaw180 | raised ribbon channel + side wall across foreground, white streaks, spaced blobs on lawn | REDESIGN | remove ribbon entirely (grassed/leaf bank to shoulder, no side wall), delete white streaks, dense forest bank + understory wall + upright litter shoulder, no lawn between road and trees
AF-349 | jimmysims_yaw270 | grey ribbon left foreground, litter discs, spaced blobs/open sky, broken yellow marks | REDESIGN | remove ribbon, leaf/sand banks both sides from road edge, close canopy over curve, continuous double-yellow, litter discs → concentrated shoulder litter
AF-350 | mcleanmid_yaw0 | spaced blobs on lawn, sky gaps, litter discs at bases, olive strip foreground, small tiered conifer | NEW | understory clump wall + leaf/gravel shoulder (reuse AF-346 kit), densify irregular canopy to ground line, purge small tiered conifer, grass-texture the foreground strip
AF-351 | mcleanmid_yaw90 | open sky/no canopy closure, blue rectangle shadow blob on road, litter discs | RESCALE | densify canopy to both road edges over carriageway (real dappled shade only), delete shadow-blob artefact, litter discs → shoulder litter
AF-352 | mcleanmid_yaw180 | cropped giant blobs left, grey path loop, white slab bars bottom, tiered pines left/right distance | REPOSE | set foreground trees back to SV setback/scale with irregular oak template, remove path loop (grassed swale) and slab bars, understory wall to ground, purge tiered pines within 60 m
AF-353 | mcleanmid_yaw270 | parkland lawns, large litter discs right foreground, no shade | RESCALE | densify canopy to both road edges, lawns → understory/leaf banks at edges, litter discs → concentrated shoulder litter
AF-354 | leemid_yaw0 | crepe = flowerless cropped disc right, cropped blobs top, tiered pines distance, litter discs, no centre pole | REDESIGN | crepe with pink flowers fully in-frame right at SV size, set foreground trees back, centre pole with wires, densify woods wall, purge tiered pines, litter → shoulder/under-tree only
AF-355 | leemid_yaw90 | pink crepe absent left, white slab pad + exposed grey house left (porch ✓ keep), no poles/wires, no junction drive, oak right absent | REPOSE | pink crepe fully in-frame left foreground at SV position, delete slab pad (gravel driveway instead), pole line with wires centre-distance, junction drive at SV line, large oak right at SV scale
AF-356 | leemid_yaw180 | brick house fully exposed centre (porch posts ✓ keep), cropped giant trees left not covering facade, no bank/ivy, olive strip bottom | REPOSE | one large irregular shade tree over/in front of house at SV position hiding facade, banked ivy yard, grass-texture bottom strip to road line
AF-357 | leemid_yaw270 | no wires, no tall pine centre, white horizon houses, spaced blobs, litter discs right (pole/box ✓ keep) | RESCALE | correct tall irregular pine centre at SV height/position, wires on both pole lines, densify both-side trees to edge, set back/shrink horizon houses, litter discs → shoulder litter
AF-358 | tl688_yaw0 | wide raised pale ramp drive diagonal, dark roof, wire-less pole left, blob tree over roof not tall pines, no big tree left (porch/shrubs ✓ keep) | REDESIGN | drive to 1.8 m flush pale gravel on SV horizontal rightward line (no ramp/side walls), light-grey roof, wires on pole line, tall irregular pines behind house at SV scale, big leafy tree left, red outbuilding left distance | (re-issue: identical orders AF-330/R31 and earlier did not land)
AF-359 | tl688_yaw90 | no pole/mailbox left foreground, no oaks right, white slab wedge bottom-left, white warehouse right | NEW | pole + mailbox left foreground at SV positions/scale with wires, large irregular oaks right canopy cluster, stop sign at junction, delete slab wedge, replace warehouse with SV-scale house
AF-360 | tl688_yaw180 | pole pair + wires ✓ left, but no treeline centre-right, tiny horizon houses, toy tiered pine left-centre | NEW | treeline centre-right at SV height/density behind field to ground line (irregular oak/pine), purge tiered pines here, houses to SV scale with porches/chimneys (keep poles/wires)
AF-361 | tl688_yaw270 | merged overscale double poles + mailbox right foreground no wires, giant cropped 3-polyhedron tree left, dark ditch wedges at edges | REPOSE | single pole at SV distance right with wires, mailbox to SV size/position, broad irregular oak at SV scale over drive centre replacing giant cropped tree, remove ditch wedges (grass verge to road edge)
AF-362 | downtown_yaw0 | coherence (ref-mismatch): giant multi-blob tree right foreground, tiered pine centre-right, trim-stripe awning/no sign, left open lawn | REDESIGN | smaller set-back irregular street tree right (giant out of pano radius), purge tiered pine at sidewalk, readable awning + sign + storefront at sidewalk line right, extend frontage left across lawn, props at line
AF-363 | downtown_yaw90 | coherence (ref-mismatch): centre grass-mound gap ~50%, buildings set back both sides, tiered pine centre distance, no frontage at line | REDESIGN | frontage walls at sidewalk both sides with storefronts/signs/awnings, level mound to sidewalk grade (full-depth aprons both sides, no lawn gap), purge tiered pine, props at line
AF-364 | downtown_yaw180 | coherence (ref-mismatch): giant multi-blob tree right foreground over wires, buildings set back at edges, cropped unit right edge | REPOSE | giant tree out of pano radius, smaller irregular street tree at sidewalk, pull frontage to sidewalk line across full width, pull right-edge units in-frame or remove crop, signs/awnings at line
AF-365 | downtown_yaw270 | coherence (ref-mismatch): wide apron ✓ but frontage set back behind it, open lawn right, cropped unit left edge, no signs/awnings/props at line | REDESIGN | pull frontage to sidewalk line across apron with awnings/signs, extend frontage right across lawn gap, remove left crop, props at line |

## 4. Verdict + delta vs R31

| spot | verdict | R32 scores | R31 | dominant visual gap (one phrase) |
|---|---|---|---|---|
| us72w | FAIL | 4/4/3/3 | 4/4/3/3 | raised decks + white void, no bridge/guardrails, spaced gem-blob trees |
| us72e | FAIL | 4/3/4/3 | 4/3/4/3 | cupola-peek steeple, flowerless disc-crepe, hero church/oak absent at yaw90 |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | raised ribbon channel + litter discs instead of leaf-bank forest wall |
| mcleanmid | FAIL | 3/4/3/4 | 3/4/3/4 | spaced blob parkland + path/blob, no woods tunnel or understory |
| leemid | FAIL | 3/3/4/3 | 3/3/3/3 | flowerless/absent crepe + exposed houses over slabs (porches token-landed) |
| tl688 | FAIL | 4/3/3/3 | 4/3/3/3 | concrete-ramp drive (re-issued again), treeline/oaks/poles missing |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/4 | 4/3/3/4 | window-slab buildings set back behind aprons, giant foreground blob trees, no signs |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Total 94/280 vs R31 94.
Delta vs R31: 0 up, 28 flat, 0 down.
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89 →
R27 89 → R28 88 → R29 94 → R30 93 → R31 94 → R32 94.

Archetype verdict: the overhaul changed crown *construction* but not
crown *read*. Oaks: multi-blob clusters are visible in every foreground
tree — no more single-ball lollipops — but at pano distance the chunks
read as flat-shaded gemstones on poles (uniform dark green, disconnected
facets, negligible branch structure, straight trunks), spaced parkland-style
with sky under the crowns. Pines: FAILED in these views — stacked toy
tiers still render at us72w_yaw90, us72e_yaw180, mcleanmid_yaw180,
tl688_yaw180, leemid_yaw0 and downtown_yaw90, and the correct tall
irregular pines SV shows (tl688_yaw0, leemid_yaw270) are still absent.
Understory clumps: NOT VISIBLE anywhere — trunk bases sit on bare mown
lawn in all 28 views. Houses: porches landed token-fashion (posts +
flat canopy on leemid_yaw90/yaw180, centre recess tl688_yaw0), hashed
siding is faintly visible on blue houses up close, chimneys are token
bumps; roof colour, massing variety, garages/carports did not change.
Ground: 2048 grass mottling visible mid-ground ✓, asphalt grit flecks
visible in near foreground ✓ but still blue-slate, streaky/dashed, no
readable cracks; untextured olive verge strips remain in ~10 views.

New dominant gap: density/placement system, not crown shape — spaced
single trees on bare lawn where SV has continuous woods-to-shoulder
with understory, canopy closure and leaf/gravel banks, compounded by
the unchanged geometry defects (decks, ribbons, slabs, ramp drive).
Until placement fills the ground line and understory exists at trunk
bases, further crown-blob reshaping alone will not move scores.

Fixable bugs vs style ceiling — honest verdict, per spot:
- us72w: fixable placement/geometry (deck seating/slit, white void,
  bridge parapet + creek bank, guardrail lines, sign text, creek-path
  and tiered-pine purge) plausibly lifts yaw0/90/270 toward 5-6.
  Ceiling: treeline density/understory caps cross-views; gem-blob
  crowns cannot reach SV's continuous forest wall at 7-8.
- us72e: fixable bugs dominate (steeple height/position, crepe flower
  material, T-bar slab, pole pair, hero oak/shade placement, curb) —
  clearest path to 6-7. Ceiling: crown/trunk realism + surface detail.
- jimmysims: fixable (ribbon removal, white streaks/patch, litter
  discs) but ceiling binds soonest — caps ~5 without understory wall
  and canopy closure; tunnel views need placement density, not moves.
- mcleanmid: fixable (slab bars, blue blob, path loop, tiered-pine
  purge, litter discs); ceiling same as jimmysims — corridors cap
  ~5-6 until canopy closure + dappled shade exist.
- leemid: fixable bugs dominate (crepe flowers/placement, slab pad,
  pole lines + wires, tall pine, shade-tree-over-house, horizon house
  scale); porches now token-present. Ceiling: woods-wall density.
- tl688: most fixable spot — drive geometry/line, roof colour,
  pole/mailbox scale + wires, ditch wedges, treeline and house scale
  could lift yaw0 toward 6-7 (massing already reads). Ceiling:
  pine/oak canopy realism behind the house.
- downtown: coherence bugs fixable (frontage to sidewalk line,
  signs/awnings/storefronts, giant-tree setbacks, tiered-pine purge,
  mound levelling) lifting coherence scores; ceiling: window-slab
  detail caps coherence ~6 — and vs the dtsouth SV ref it can never
  pass (ref-mismatch stands).
No view is within reach of 7 today (best 4, 19 views at 3-4, one at 2).

Skipped: no re-render/code changes (critic only, per brief). Risk:
downtown scored on coherence per ref-mismatch — its scores say nothing
about the dtsouth SV content; all other spots scored against matched SV panos.

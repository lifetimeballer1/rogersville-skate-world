# CRITIC ROUND 31 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame, scored independently. Anchors: 9-10 near-photo;
7-8 right objects/proportions/colours, recognizably same place; 5-6 rough
massing; 3-4 generic/wrong-scale; 1-2 wrong scene. Pass = every yaw ≥7.
Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV = residential dtsouth
street, render = downtown street) — coherence only, said so per row.

R8-fix audit: church partially recovered (larger/in-frame than R30, steeple
still a cupola peek), litter mega-polygons gone (discs remain), but crepe
flowers, pine exclusion, bridge/median seating, and the tl688 1.8 m gravel
drive did not land (drive is still a wide pale concrete ramp). Total 94/280
vs R30 93: 1 up, 27 flat, 0 down.

## 1. Scores

| spot | yaw | score | R30 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Guardrail + blank brown sign left + road order right, but spaced lollipops on bare lawn hill + grey creek path on hill; SV low continuous treeline wall behind steel guardrail. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median + pole/wire line read, but right guardrail absent, spaced lollipops in open sky; SV forest walls both sides + guardrail foreground-to-vanishing. |
| us72w | 180 | 3 | 3 | Raised deck slabs with dark slit centre-right + white horizon void left-centre + flat green void bottom ~35%, no guardrails; SV grass median, huge bottom-frame guardrail, woods wall. |
| us72w | 270 | 3 | 3 | Left carriageway still raised grey deck/wall, no bridge parapet at crest, blank sign right; SV bridge centre-left, wooded bank, guardrails both sides. |
| us72e | 0 | 4 | 4 | Cemetery + centre junction + brick church right + pole right all present (church larger than R30), but steeple only a white cupola peeking behind the ridge, crepe = flat disc with no pink centre-left, no treeline behind stones; SV tall-steeple church right foreground, pink crepe left. |
| us72e | 90 | 3 | 3 | Road/poles read, but church only a white sliver at left edge, SV field oak right absent (dark cropped tree blob top-right corner), white T-bar bottom-centre foreground; SV church + sign left, big oak right. |
| us72e | 180 | 4 | 4 | Tan/brick houses both sides + stop-sign back left read, but toy tiered pines still in centre corridor, giant cropped lollipops at top corners, no pole pair left foreground; SV houses under full trees, poles left. |
| us72e | 270 | 3 | 3 | Field left + road right read, but SV shade trees left absent — bare lawn, no curb/gutter, tiny horizon house row, lone lollipop right; SV mature oaks over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Road edge bottom + spaced lollipops on lawn with sky gaps + brown litter discs on the slope; SV solid forest wall + understory to pale gravel/leaf shoulder. |
| jimmysims | 90 | 4 | 4 | Road corridor + double-yellow reads, but open-sky parkland, white patch left of road, grey stream ribbon right; SV shaded woods tunnel to the road edge. |
| jimmysims | 180 | 2 | 2 | Angular blue-grey ribbon channel across ~90% of foreground + white streaks on lawn + park-spaced lollipops; SV solid forest on brown leaf-litter bank, no ribbon. |
| jimmysims | 270 | 3 | 3 | Road curve reads, but winding grey ribbon left foreground + litter discs + spaced trees/open sky; SV wooded curve tunnel with leaf/sand banks both sides. |
| mcleanmid | 0 | 3 | 3 | Spaced lollipops/toy shapes on lawn, sky gaps, litter discs at bases, solid green strip foreground; SV dense woods wall to leaf/gravel shoulder, road only at bottom edge. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, but open sky/no canopy closure, blue angular shadow blob smeared on road centre, litter discs; SV woods tunnel overhead, dappled shade. |
| mcleanmid | 180 | 3 | 3 | Overscale cropped lollipops left foreground + winding grey path mid-ground + white slab bars bottom foreground + tiered pines right distance; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, tree rows both sides, but parkland lawns, litter discs right, no canopy closure/shade; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Crepe right edge = flat green disc on splayed trunks, no pink flowers; lollipops cropped top-centre, white/grey houses through gaps, litter discs, no centre pole; SV pole centre, woods wall, pink crepe right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but pink crepe absent left, white slab pad + exposed grey house left, no poles/wires or junction drive; SV pink crepe + gravel driveway left, pole line centre, big oak right. |
| leemid | 180 | 4 | 3 | **+1:** R30 mega black litter polygons gone ✓, brick house centre + field right read, but house fully exposed (foreground shade trees cropped left, facade visible), no bank/ivy, dark green strip bottom foreground; SV brick house hidden under one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Pole + utility box left foreground ✓, road right reads, but no wires, no tall pine centre (SV hero pine), spaced lollipops, white horizon houses, litter discs right; SV tall pine centre, poles + wires both sides. |
| tl688 | 0 | 4 | 4 | White house + red shutters centre + field read, but drive is a wide raised pale concrete ramp diagonal in the right foreground (not 1.8 m gravel, not horizontal), dark roof vs SV light, wire-less pole left, tall pines behind house absent; SV narrow gravel drive running right, tall pine canopy behind house. |
| tl688 | 90 | 3 | 3 | Junction ribbons + centre-distance pole read, but SV pole + mailbox left foreground absent, oaks right absent, white slab wedge bottom-left, long white warehouse right; SV pole+mailbox left, large oaks right, stop sign. |
| tl688 | 180 | 3 | 3 | Pole pair + straight wires left ✓, but treeline centre-right still absent — open field, tiny horizon houses/trees, toy tiered pine left-centre; SV pole pair left + treeline centre-right filling frame. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left + mailbox right read, but merged overscale double poles right foreground (no wires), giant cropped tree left-centre, dark ditch wedges hugging both road edges; SV single pole right-distance with wires, broad oak over curved drive. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): building right on apron with red trim + wires left read, but giant double-lollipop right foreground cropped over the building, toy tiered pine centre-right, left open lawn, road foreground ~40% empty. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): buildings at both edges + sidewalk strip read, but centre ~50% is a grass-mound gap, frontage set back behind lawn both sides, no storefronts at the line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalks + green-roof houses read, but giant cropped tree right foreground over wires, buildings set back at both edges, cropped dark units at right edge. |
| downtown | 270 | 4 | 4 | Coherence (ref-mismatch): green-roof building left + storage row centre on wide apron read, but frontage set back behind apron, open lawn right half, no readable signs/awnings at the line. |

## 2a. DEFECTS — present but wrong (severity first, 17)

1. us72w_yaw180: raised grey deck slabs still stacked centre-right with a dark slit between decks + bright white horizon void trapezoid at the ground line left-centre + bottom ~35% flat green void, no guardrail. Per-deck seating/fascia claim not visible. SV: plain grass median, far guardrail, solid woods wall, huge foreground guardrail.
2. jimmysims_yaw180: angular blue-grey ribbon channel across ~90% of foreground width + two thin white streaks on the lawn centre + spaced lollipops on open lawn. SV: continuous brown leaf-litter bank under a solid forest wall, no ribbon, no streaks.
3. us72w_yaw270: left opposite carriageway still a raised grey deck/wall running to the crest; no bridge parapet anywhere (bare road crest centre-distance); blank brown sign right. SV: wooded bank, bridge centre-left, guardrails both sides.
4. Blue-grey ditch/stream ribbons still read as paved channels: jimmysims_yaw90 right winding ribbon, jimmysims_yaw270 left winding ribbon, mcleanmid_yaw180 pale loop across mid-ground, us72w_yaw0 grey creek path on the hill right. SV at all four: gravel/leaf-litter banks or grass, never a blue-grey strip.
5. Litter discs (shrunk ✓, still wrong): flat dark-brown ovals scattered mid-lawn — jimmysims_yaw0 slope (4+ patches), jimmysims_yaw90/270, mcleanmid_yaw0 bases/90/270 right field, leemid_yaw0 slope. Mega polygons are gone (credit leemid_yaw180/270, jimmysims_yaw180) but discs still sit on mown grass away from shoulders, not concentrated leaf litter under trees. SV: upright brown litter at the shoulder/under canopy.
6. Toy tiered pines still inside pano views despite the all-helpers 60 m exclusion claim: us72e_yaw180 corridor centre (cluster at vanishing point), mcleanmid_yaw180 right distance, tl688_yaw180 left-centre, downtown_yaw0 centre-right at the sidewalk, small tiered conifers mcleanmid_yaw0/us72w_yaw180. Exclusion failed again — or a second conifer archetype leaks everywhere.
7. us72e_yaw0 church: partially recovered (full brick building in-frame right, larger than R30's barn) but still set back/cropped at the right edge and the steeple is a small white cupola peeking behind the ridge — vs SV tall thin white steeple rising well above the roof, church occupying the right foreground. Ridge-steeple claim not visible at SV height.
8. Crepe-myrtle rebuild failed on flowers: us72e_yaw0 centre-left and leemid_yaw0 right edge are flat green discs on splayed trunks with no pink/red flower colour in the canopy surface; leemid_yaw90 pink is absent entirely (SV: pink crepe fills the left foreground ~20% of frame). Splayed/flattened form landed; the tree still reads as a mushroom table.
9. us72e_yaw90: white T-bar bottom-centre foreground still + church absent at left (white building sliver at edge only, no sign/shrubs) + dark cropped tree blob intruding top-right corner. SV: church ~20% width left foreground with sign, big field oak right.
10. mcleanmid_yaw180: white slab bars along the bottom foreground road edge + overscale cropped lollipops left foreground + winding path (defect #4) + tiered pines (defect #6).
11. leemid_yaw90: large white slab pad left of the road in front of the exposed long grey house, still. SV: gravel driveway, grass verge, crepe-myrtle foreground left, no slab.
12. tl688_yaw90: white slab wedge bottom-left foreground still + flat ribbon-deck junction; SV: grass verge, mailbox + pole left foreground, gravel junction.
13. mcleanmid_yaw90: large blue-grey angular shadow blob still smeared across the road centre (artefact shape, not canopy shade) + litter discs both sides.
14. leemid_yaw180: brick house fully exposed centre (~25% width) on flat lawn — claimed shade tree is the cropped foreground giants at left, facade remains fully visible, no bank, no ivy; solid dark-green terrain strip across the bottom foreground. SV: house hidden in shade of one big tree on a banked ivy yard.
15. tl688_yaw0 drive: still a wide raised pale-concrete ramp with side walls running diagonally camera-to-house across the right foreground — not a narrowed 1.8 m pale gravel drive, not on SV's horizontal rightward line. House roof dark grey vs SV light grey; pole left wire-less.
16. tl688_yaw270: merged overscale double poles + mailbox at right edge foreground (no wires) + giant twin-blob tree cropped left-centre foreground + dark ditch wedges hugging both road edges. SV: single pole right-distance with wires, broad oak centre over curved drive, grass verges.
17. Downtown coherence (ref-mismatch): giant cropped double-lollipop right foreground yaw0 (over the building) and yaw180 (over wires); toy tiered pine at sidewalk yaw0; yaw90 centre grass-mound gap between set-back window-slab buildings; yaw270 frontage set back behind wide apron, open lawn right; cropped edge slivers yaw180 right / yaw270 left. Awnings = red trim stripe only; no readable signs or storefronts at the sidewalk line in any yaw.

## 2b. GAPS — missing density/detail (9)

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid and us72w in every wooded view: spaced lollipop trunks on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder (us72w_yaw0/90 low treeline wall; jimmysims/mcleanmid/leemid woods walls). Pine exclusion failing is defect #6; the missing correct tall pines are here: tl688_yaw0 canopy behind house, leemid_yaw270 tall pine centre.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90). No dappled shade on asphalt anywhere (mcleanmid_yaw90 blob is defect #13, not shade).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent; us72w_yaw180 bottom-frame + far guardrails absent; us72w_yaw270 bridge + left foreground guardrail absent (right guardrail thin/distant only). us72w_yaw0 guardrail present but reads as a thin white fence vs SV metal rail at the road edge.
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90 (none at all), wires on leemid_yaw270 poles and tl688_yaw0 left pole, pole-right leemid_yaw270, pole+mailbox left foreground tl688_yaw90, pole pair left foreground us72e_yaw180. (tl688_yaw180 pole pair + wires ✓ retained.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270 (~35% canopy), large oaks right tl688_yaw90, treeline centre-right tl688_yaw180 (still tiny horizon trees), tall pine centre leemid_yaw270, big shade tree over house leemid_yaw180 (defect #14), big leafy tree left + tall pines behind house tl688_yaw0, cemetery treeline backdrop us72e_yaw0.
6. Cemetery read: us72e_yaw0 stones now small ✓ but still white specks with sky gaps behind — no treeline wall or canopy shade over the stones, no cemetery sign (SV sign left of the pink crepe).
7. House detail/variety: porches, carports/garage wings, brick/beige mix, chimneys, driveways missing or generic everywhere (us72e_yaw180 tan houses ✓ colour only; leemid_yaw180 brick ✓ but no porch/ivy/bank; leemid_yaw90 grey house exposed over slab; tl688 houses tiny on horizon yaw180; grey/blue-window rows leemid_yaw0/270, us72e_yaw270). Curb/gutter absent us72e_yaw270 (SV: curb curve bottom frame).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, readable signs, awnings (trim stripe only), mailboxes or hydrants in any yaw; buildings are dark-window slabs set back behind aprons/lawns (yaw0 right apron ✓ and yaw270 apron ✓ retained as aprons, frontage still not at the line).
9. Ground/road texture flat: uniform green lawn + slate-blue asphalt with dark dash flecks in all 28 vs SV mottled/warm lawn, warm grey cracked asphalt, leaf litter, gravel shoulders. No gravel shoulder reads anywhere; litter discs (defect #5) and disc-crepes (defect #8) are the visible symptoms.

## 3. AF work orders (28 views <7; AF-310–AF-337, spot order)

AF-310 | us72w_yaw0 | spaced lollipops on lawn hill + grey creek path on hill + blank sign; SV low continuous treeline wall, steel guardrail + grass verge | REDESIGN | densify front treeline to the ground line behind the guardrail, remove/hide the creek path on the hill face, sign text on the brown board, metal-rail read on the guardrail
AF-311 | us72w_yaw90 | no right guardrail, spaced lollipops in open sky; SV forest walls both sides + guardrail foreground-to-vanishing | RESCALE | close treeline to road edge both sides, add right guardrail at the SV line from foreground to vanishing point
AF-312 | us72w_yaw180 | raised deck slabs + dark slit centre-right, white horizon void left, flat green void bottom, no guardrails | REDESIGN | seat both decks flush with carriageways (no slit, no side walls), close the horizon void with treeline to the ground line, fill bottom void with foreground guardrail at the SV line + grass median texture
AF-313 | us72w_yaw270 | raised grey deck left carriageway, no bridge parapet, blank sign, no left guardrail | REDESIGN | seat the left deck, build bridge parapet at the SV centre-left position over a grassed creek bank reaching the carriageway edge, left guardrail foreground-to-bridge, sign text
AF-314 | us72e_yaw0 | church set back right with cupola-peek steeple, crepe = flowerless disc centre-left, no treeline behind cemetery, white stones | REPOSE | move church to SV right-foreground scale/position, tall thin steeple fully above the ridge at SV height, rebuild crepe with pink flower clusters in the canopy surface at the SV left-of-junction spot, treeline wall behind the cemetery, grey stones under canopy shade
AF-315 | us72e_yaw90 | church absent left (edge sliver), SV field oak right absent, white T-bar bottom-centre, cropped tree blob top-right | REPOSE | church to SV left-foreground position at SV scale with sign/shrubs, large field oak right at SV position/scale, delete the foreground T-bar, set the corner tree back out of frame
AF-316 | us72e_yaw180 | toy tiered pines centre corridor, giant cropped lollipops at top corners, no pole pair left (tan houses ✓ keep) | RESCALE | enforce tiered-pine exclusion in this corridor (broadleaf at SV setbacks), set foreground corner trees back/out of frame tops, pole pair left foreground at SV positions with wires
AF-317 | us72e_yaw270 | SV shade trees left absent, bare field, no curb/gutter, tiny horizon houses | NEW | large shade trees left foreground at SV positions/scale over mown field, curb + gutter curve at the SV bottom-frame line, houses to SV sizes/positions, remove lone right lollipop or fold into tree line
AF-318 | jimmysims_yaw0 | spaced lollipops, sky gaps, litter discs on slope, no pale gravel shoulder; SV forest wall + understory to pale shoulder | NEW | understory brush wall to the ground + pale gravel/leaf shoulder at the SV line, densify canopy, litter discs → concentrated litter under trees/at shoulder only
AF-319 | jimmysims_yaw90 | open parkland + grey stream ribbon right + white patch left of road; SV woods tunnel to road edge | RESCALE | close tree lines to both road edges, stream ribbon → flat grass/leaf bank, remove white patch, litter discs → shoulder litter
AF-320 | jimmysims_yaw180 | blue-grey ribbon channel across foreground + white streaks + spaced lollipops on lawn | REDESIGN | remove the ribbon entirely (grassed/leaf bank to the shoulder), delete white streaks, dense forest bank + understory + upright litter shoulder, no lawn between road and trees
AF-321 | jimmysims_yaw270 | grey ribbon left foreground + litter discs + spaced trees/open sky; SV wooded curve tunnel | REDESIGN | remove the ribbon, leaf/sand banks both sides from the road edge, close canopy over the curve, litter discs → concentrated shoulder litter
AF-322 | mcleanmid_yaw0 | spaced lollipops/toy shapes on lawn, sky gaps, litter discs, green strip foreground; SV dense woods to leaf/gravel shoulder | NEW | understory wall + leaf/gravel shoulder (reuse AF-318 kit), densify to the ground line
AF-323 | mcleanmid_yaw90 | open sky/no canopy closure, blue shadow blob on road centre, litter discs; SV canopy tunnel, dappled shade | RESCALE | densify canopy to both road edges over the carriageway, remove the blob artefact (real canopy shade only), litter discs → shoulder litter
AF-324 | mcleanmid_yaw180 | cropped lollipops left foreground + grey path loop mid-ground + white slab bars bottom + tiered pines right | REPOSE | set foreground trees back to SV setback/scale, remove the path loop (grassed swale) and slab bars, understory wall to ground, enforce tiered-pine exclusion within 60 m
AF-325 | mcleanmid_yaw270 | parkland lawns both sides, litter discs right, no shade | RESCALE | densify canopy to both road edges, lawns → understory/leaf banks at edges, litter discs → concentrated shoulder litter
AF-326 | leemid_yaw0 | crepe = flowerless disc right edge cropped, cropped lollipops top-centre, no pole centre, litter discs, houses through gaps | REDESIGN | crepe tree with pink flowers in canopy fully in-frame right at SV size, set foreground trees back, centre pole with wires, densify woods wall, litter → shoulder/under-tree only
AF-327 | leemid_yaw90 | pink crepe absent left, white slab pad + exposed grey house left, no poles/wires, no junction drive | REPOSE | pink crepe fully in-frame left foreground at SV position, delete slab pad (gravel driveway instead), conceal/shrink grey house, pole line with wires centre-distance, grass banks both sides
AF-328 | leemid_yaw180 | brick house fully exposed centre (shade tree does not cover facade), no bank/ivy, dark terrain strip bottom (litter polygons gone ✓ keep) | REPOSE | one large shade tree over/in front of the house at the SV position hiding the facade, banked ivy yard, porch/ivy detail, grass the bottom strip to the road line
AF-329 | leemid_yaw270 | no wires, no tall pine centre, white horizon houses, spaced lollipops, litter discs right (pole/box ✓ keep) | RESCALE | correct tall pine (not lollipop, not tiered toy) centre at SV height/position, wires on both pole lines, densify both-side trees to the edge, set back/shrink horizon houses, litter discs → shoulder litter
AF-330 | tl688_yaw0 | wide raised pale concrete drive ramp diagonal to house, dark roof, wire-less pole left, no tall pines/big tree left | REDESIGN | drive to 1.8 m flush pale gravel on the SV horizontal rightward line (no ramp, no side walls), light-grey roof, wires on the pole line, tall pines behind house at SV scale, big leafy tree left, red outbuilding left distance | (R8 claim re-issue: previous identical order did not land)
AF-331 | tl688_yaw90 | no pole/mailbox left foreground, no oaks right, white slab wedge bottom-left, white warehouse right | NEW | pole + mailbox left foreground at SV positions/scale with wires, large oaks right canopy cluster, stop sign at junction, delete slab wedge, replace warehouse with SV-scale house
AF-332 | tl688_yaw180 | pole pair + wires ✓ left, but no treeline centre-right, tiny horizon houses/trees, toy tiered pine left-centre | NEW | treeline centre-right at SV height/density behind the field to the ground line, enforce tiered-pine exclusion here, houses to SV scale (keep poles/wires)
AF-333 | tl688_yaw270 | merged overscale double poles + mailbox right foreground no wires, giant cropped tree left, dark ditch wedges at road edges | REPOSE | single pole at SV distance right with wires, mailbox to SV size/position, broad oak at SV scale over the drive centre replacing the giant cropped tree, remove ditch wedges (grass verge to road edge)
AF-334 | downtown_yaw0 | coherence (ref-mismatch): giant double-lollipop right foreground masking building, toy tiered pine at sidewalk, trim-stripe awning/no sign, left open lawn | REDESIGN | smaller set-back street tree right (giant lollipop out of pano radius), enforce tiered-pine exclusion at sidewalk, readable awning + sign + storefront at the sidewalk line right, extend frontage left across lawn, props at line
AF-335 | downtown_yaw90 | coherence (ref-mismatch): centre grass-mound gap ~50%, buildings set back both sides, no frontage at line | REDESIGN | frontage walls at sidewalk both sides with storefronts/signs/awnings, level mound to sidewalk grade (full-depth aprons both sides, no lawn gap), props at line
AF-336 | downtown_yaw180 | coherence (ref-mismatch): giant double-lollipop right foreground over wires, buildings set back at edges, cropped units right edge | REPOSE | giant lollipop out of pano radius, smaller street tree at sidewalk, pull frontage to the sidewalk line across full width, pull right-edge units in-frame or remove the crop
AF-337 | downtown_yaw270 | coherence (ref-mismatch): wide apron ✓ but frontage set back behind it, open lawn right, no signs/awnings/props at line | REDESIGN | pull frontage to the sidewalk line across the apron with awnings/signs, extend frontage right across the lawn gap, props at line |

## 4. Verdict + delta vs R30

| spot | verdict | R31 scores | R30 | dominant visual gap (one phrase) |
|---|---|---|---|---|
| us72w | FAIL | 4/4/3/3 | 4/4/3/3 | raised decks + white void, no bridge/guardrails, spaced lollipops |
| us72e | FAIL | 4/3/4/3 | 4/3/4/3 | steeple still a cupola peek, flowerless disc-crepe, hero church/oak absent at yaw90 |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | blue-grey ribbon channel + litter discs instead of leaf-bank forest wall |
| mcleanmid | FAIL | 3/4/3/4 | 3/4/3/4 | spaced lollipop parkland + blue blob/path, no woods tunnel |
| leemid | FAIL | 3/3/4/3 | 3/3/3/3 | flowerless/absent crepe + exposed houses; litter polygons gone at yaw180 (+1) |
| tl688 | FAIL | 4/3/3/3 | 4/3/3/3 | concrete-ramp drive (1.8 m claim failed), treeline/oaks/poles missing |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/4 | 4/3/3/4 | window-slab buildings set back behind aprons, giant foreground trees, no signs |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Total 94/280 vs R30 93.
Delta vs R30: 1 up (leemid_yaw180 3→4, mega litter polygons removed), 27 flat, 0 down.
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89 →
R27 89 → R28 88 → R29 94 → R30 93 → R31 94.
R31 is a plateau round: of the six R8 claims, one landed cleanly (litter
mega-polygons removed, +1), two landed partially (litter discs shrunk;
church enlarged but steeple still hidden), and three did not visibly land
(crepe flowers absent everywhere; tiered pines still inside pano views;
bridge fascia/median seating unchanged with decks still raised; tl688 drive
still a wide raised concrete ramp). No view moved by more than the one
litter fix.

R8-fix audit (visual only):
- Church reverted 11×20 at R29 position with ridge steeple: PARTIAL.
  us72e_yaw0 church is full in-frame right again (larger than R30's distant
  barn ✓) but set back/cropped and the steeple is a white cupola peeking
  behind the ridge, not SV's tall thin spire. No score change (4).
- Crepe-myrtle rebuilt (splayed trunks, flattened canopy, flowers in canopy
  surface): FAILED on flowers. Splayed/flattened form is visible
  (us72e_yaw0, leemid_yaw0) but no pink/red flower colour appears in any
  canopy; leemid_yaw90 crepe is absent. No score change.
- pine_2/dark_cypress excluded within 60 m of panos in ALL helpers incl.
  imported PineTree copies: FAILED. Toy tiered pines persist at
  us72e_yaw180 corridor centre, mcleanmid_yaw180 right, tl688_yaw180
  left-centre, downtown_yaw0 sidewalk, plus small tiered conifers at
  mcleanmid_yaw0/us72w_yaw180. Correct tall pines are simultaneously
  missing where SV shows them (tl688_yaw0, leemid_yaw270) — exclusion
  removed the right trees without removing the toy ones. No score change.
- Litter patches shrunk + 15 m pano keep-out: PARTIAL/LANDED in part.
  Mega black polygons gone everywhere ✓ (leemid_yaw180 +1; leemid_yaw270,
  jimmysims_yaw180 cleaner). Remaining discs are smaller but still flat
  dark ovals scattered mid-lawn (jimmysims_yaw0 slope, mcleanmid_yaw270
  right field, leemid_yaw0) — keep-out did not clear the lawns. +1 total.
- Bridge fascia 0.97→0.35 m + median flattened per-deck: NOT LANDED
  visually. us72w_yaw180 decks still raised with a dark slit and side
  walls; us72w_yaw270 left deck still a raised wall, no bridge parapet at
  the crest. No score change.
- tl688 B-drive narrowed to 1.8 m pale gravel: FAILED. tl688_yaw0 drive is
  still a wide raised pale-concrete ramp with side walls on the diagonal
  camera-to-house line (~3-4 m visual width), not flush 1.8 m gravel on
  SV's horizontal line. No score change.

Fixable bugs vs style ceiling — honest verdict, per spot:
- us72w: mostly fixable placement/geometry bugs (deck seating/slit, white
  horizon void, bridge parapet + creek bank, guardrail lines, sign text,
  creek-path removal) — those fixes plausibly lift yaw0/90/270 toward 5-6.
  Ceiling: treeline density/understory/grass texture caps the cross-views;
  spaced lollipops cannot reach SV's continuous forest wall at 7-8.
- us72e: fixable bugs dominate (steeple height/position, crepe flower
  material + spot, tiered-pine leak, T-bar slab, pole pair, hero oak/shade
  tree placement, curb at yaw270) — the junction/cemetery/church massing
  is all present, so this spot has the clearest path to 6-7. Ceiling:
  crown/trunk realism and stone/house surface detail cap it below 8.
- jimmysims: fixable (ribbon channel removal, white streaks/patch, litter
  discs) but ceiling binds soonest here — with no understory wall, no
  canopy closure and flat lawn-as-ground, this spot caps ~5 even after
  cleanup; the tunnel views need new tree/understory archetypes, not moves.
- mcleanmid: fixable (slab bars, blue blob, path loop, tiered-pine leak,
  litter discs); ceiling same as jimmysims — corridor views cap ~5-6 until
  canopy closure + dappled shade exist, cross-view (yaw0/180) caps ~4-5.
- leemid: fixable bugs dominate (crepe flowers/placement, slab pad, pole
  lines + wires, tall pine species/placement, shade-tree-over-house
  positioning, horizon house scale); ceiling: woods-wall density and road
  shade texture cap the cross-views at ~5-6.
- tl688: the most fixable spot — drive geometry/material/line, roof
  colour, pole/mailbox scale + wires, ditch wedges, treeline placement and
  house scale are all placement/material fixes that could lift yaw0 toward
  6-7 (house + field + drive massing already reads). Ceiling: pine/oak
  canopy realism behind the house.
- downtown: coherence bugs are fixable (frontage to the sidewalk line,
  signs/awnings/storefront detail, giant-tree setbacks, tiered-pine
  removal, mound levelling at yaw90) and could lift coherence scores;
  ceiling: window-slab building detail caps coherence ~6 until storefront
  archetypes change — and against the dtsouth SV ref it can never pass
  (ref-mismatch stands).
No view is within reach of 7 today (best 4, 19 views at 3-4, one at 2).

Skipped: no re-render/code changes (critic only, per brief). Risk:
downtown scored on coherence per ref-mismatch — its scores say nothing
about the dtsouth SV content; all other spots scored against matched SV panos.

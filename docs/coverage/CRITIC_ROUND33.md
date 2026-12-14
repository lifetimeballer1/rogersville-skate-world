# CRITIC ROUND 33 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>` opened pair-wise, all 28
views, full frame, scored independently. Anchors: 9-10 near-photo;
7-8 right objects/proportions/colours, recognizably same place; 5-6 rough
massing; 3-4 generic/wrong-scale; 1-2 wrong scene. Pass = every yaw ≥7.
Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV = residential dtsouth
street, render = downtown street) — coherence only, said so per row.

Density round judged: near-band crowns now overlap across frame tops and
corridor rows run denser to vanishing points, and the us72w_yaw90 centre
tiered pine is gone. No view crossed an anchor band: total 94/280,
identical to R32 (28 flat, 0 up, 0 down). Crowns closed at the top;
the ground line did not — trunks still stand spaced on mown lawn with
sky visible through them, no understory at bases, no shade on asphalt.
Several R7/R8 fixes did not land in these views (steeple, crepe flowers,
tl688 drive, ditch ribbons, slabs — defects below, re-issued).

## 1. Scores

| spot | yaw | score | R32 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Guardrail line + treeline position right and crowns now overlap top, but white fence not metal rail, faceted gem-blob trees spaced on bare lawn hill with sky through trunks, brown sign absent left; SV low continuous treeline wall behind steel guardrail. |
| us72w | 90 | 4 | 4 | Highway vanishing + pole/wire line read, centre tiered pine gone ✓, but open-sky parkland rows, olive median wedge bottom-right foreground, no right guardrail; SV forest walls both sides + guardrail foreground-to-vanishing. |
| us72w | 180 | 3 | 3 | Raised stepped deck slabs centre with slit + white horizon void left-centre + bottom ~55% flat olive void, no guardrails, spaced trees on hills, pole/wire span SV does not show; SV grass median, huge bottom guardrail, woods wall. |
| us72w | 270 | 3 | 3 | Left carriageway still raised grey deck/wall, bottom-left olive void ~35%, no bridge parapet at crest, white fence right not guardrail, sign absent, tiered conifer silhouettes left distance; SV bridge centre-left, wooded banks, guardrails both sides. |
| us72e | 0 | 4 | 4 | Cemetery + junction + brick church right + pole right present, but steeple still small white cupola dome peeking above ridge, crepe centre-left = flat green disc + twig sticks, no pink, no treeline wall behind stones; SV tall thin spire right foreground, pink crepe left. |
| us72e | 90 | 3 | 3 | Road vanishing + poles read, but church absent left (distant house only), field oak right absent, white T-bar slab still bottom-centre foreground, bare flat lawns, no curb; SV church + sign left foreground, big oak right, curb curve right. |
| us72e | 180 | 4 | 4 | Tan houses both sides + stop-sign back left + pole line read, but stacked tiered pine still centre-right distance, houses fully exposed on lawn (no porches/carports/drives), faceted blob trees frame edges; SV houses under mature trees, pole pair left foreground. |
| us72e | 270 | 3 | 3 | Field left + road right read, but SV shade trees left absent (2 small blobs at edge), bare lawn, no curb/gutter curve, flat olive strip bottom, tiny horizon houses; SV mature oaks over mown field to curb. |
| jimmysims | 0 | 3 | 3 | Crowns now overlap across top ✓, but straight trunks spaced on mown lawn slope with bright sky/horizon band through them, dark litter discs on lawn, white road-edge slab bottom-left, road sliver only; SV solid forest wall + understory to pale gravel bank. |
| jimmysims | 90 | 4 | 4 | Corridor + double-yellow reads, rows denser both sides, but open sky/no canopy closure, parkland lawns under crowns, grey winding path right edge, blue shadow patch on road, white patch left edge, litter discs; SV shaded woods tunnel to road edges. |
| jimmysims | 180 | 2 | 2 | Raised blue-grey ribbon channel with side wall in V across foreground bottom + white streaks among trees + spaced blob rows on lawn with sky band; SV solid forest on brown leaf-litter bank, no ribbon, no streaks. |
| jimmysims | 270 | 3 | 3 | Road curve reads, but winding grey ribbon left foreground, olive strip by road, spaced blobs/open sky, broken yellow dashes on asphalt, litter discs right; SV wooded curve tunnel, leaf/sand banks both sides, continuous double-yellow. |
| mcleanmid | 0 | 3 | 3 | Crowns overlap top ✓, but trunks spaced on lawn with white horizon sky band through them, dark discs at every base, solid olive strip foreground, road sliver only; SV dense woods wall to leaf/gravel shoulder. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, rows denser to vanishing, sapling blobs right edge token, but open sky/no canopy closure, parkland lawns, blue rectangle shadow patches on road right, litter discs; SV woods tunnel overhead, dappled shade. |
| mcleanmid | 180 | 3 | 3 | Overscale cropped blob trees left/top foreground, grey path loop still winding across mid-ground lawn, white slab bars bottom foreground, flat umbrella pine left distance, litter discs, olive strip; SV deciduous woods wall + understory to ground. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, denser rows both sides, but cropped blob top-right, parkland lawns, large dark litter discs right foreground, no canopy closure/shade; SV continuous woods to road edge. |
| leemid | 0 | 3 | 3 | Crepe right still flat green disc on splayed pale trunks, cropped, no pink; cropped giant blobs top/left/right, parkland lawn with sky through trunks, blue houses through gaps right, litter discs left, no centre pole; SV pole centre, woods wall, pink crepe right. |
| leemid | 90 | 3 | 3 | Grey house left shows porch canopy on posts ✓, corridor denser, but large white slab pad still in front of house, pink crepe absent left foreground, no poles/wires or junction drive, big oak right absent, blue shadow blob on road; SV pink crepe left, gravel drive, pole line centre, big oak right. |
| leemid | 180 | 4 | 4 | Brick house centre + field right read, but facade fully exposed on flat lawn — claimed shade trees are cropped giants left/top not over house, no bank/ivy, olive strip bottom; SV brick house hidden under one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Utility box left foreground ✓, road right reads, denser rows, but pole cropped at left edge with no wires, no tall pine centre (SV hero pine), white horizon house left, parkland lawns, litter discs right; SV tall pine centre, poles + wires both sides. |
| tl688 | 0 | 4 | 4 | White house + red shutters centre + shrubs + centre porch recess read, field reads, but drive still wide raised pale-concrete ramp with side walls diagonal right foreground, dark roof vs SV light, wire-less pole left, tall pines behind house replaced by one blob tree over roof, big tree left + red outbuilding absent; SV narrow flush gravel drive, tall pine canopy behind house. |
| tl688 | 90 | 3 | 3 | Junction ribbons + centre-distance pole read, but SV pole + mailbox left foreground absent, large oaks right absent (small distant blobs only), white slab wedge bottom-left still, long white warehouse right, no stop sign; SV pole+mailbox left, large oaks right. |
| tl688 | 180 | 3 | 3 | Pole pair + wires left ✓ retained, but treeline centre-right still absent — open field, tiny horizon houses, stacked tiered pine left-centre still + small conifers centre-right, olive strip bottom; SV pole pair left + treeline centre-right filling frame. |
| tl688 | 270 | 3 | 3 | Road centre + curved side road left + mailbox right read, but merged overscale double poles right foreground (no wires), giant 3-polyhedron tree cropped left-centre, dark ditch wedges hugging both road edges; SV single pole right-distance with wires, broad oak over curved drive. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): building right on apron, red trim + wires left read, but giant multi-blob tree right foreground over sidewalk, elongated vertical blob trees left distance, left open lawn, road foreground ~45% empty blue asphalt, no sign/storefront at line. |
| downtown | 90 | 3 | 3 | Coherence (ref-mismatch): window-slab buildings at both edges + sidewalk read, but centre ~45% still grass-mound/lawn gap, frontage set back behind lawn both sides, tiny tiered pine centre horizon, no storefronts at the line. |
| downtown | 180 | 3 | 3 | Coherence (ref-mismatch): street vanishing + sidewalks + green-roof houses read, but giant cropped multi-blob tree right foreground over wires, buildings set back at both edges, cropped dark unit right edge, tiny tiered pine centre distance. |
| downtown | 270 | 4 | 4 | Coherence (ref-mismatch): green-roof building left + window row centre on very wide apron ✓ read, but frontage set back behind apron, open lawn right half, cropped dark unit left edge, no readable signs/awnings/storefronts at the line. |

## 2a. DEFECTS — present but wrong (severity first, 14)

1. jimmysims_yaw180 (score 2): raised blue-grey ribbon channel with visible side wall in a V across the foreground bottom + two thin white streaks among mid-ground trees + spaced blob rows on lawn with horizon sky band. SV: continuous brown leaf-litter bank under solid forest wall, no ribbon, no streaks. Density did not touch this geometry.
2. us72w_yaw180/270: raised grey deck slabs still stepped across centre (yaw180, with slit + bright white horizon void at ground line left-centre + bottom ~55% flat olive void, no guardrails) and left carriageway raised deck/wall to a bare crest (yaw270, no bridge parapet, blank/absent sign, white fence not guardrail). SV: flush carriageways, grass median, bridge centre-left (yaw270), guardrails foreground-to-vanishing.
3. Paved ditch/stream ribbons still read as roads, not shallow grassed ditches: jimmysims_yaw270 winding grey ribbon left foreground, jimmysims_yaw90 grey path right edge, mcleanmid_yaw180 pale loop across mid-ground lawn, tl688_yaw270 dark ditch wedge triangles hugging both road edges. SV at all four: grassed/leaf/gravel banks, never a blue-grey strip or dark wedge.
4. tl688_yaw0 drive (R8 fix re-issued, again): still a wide raised pale-concrete ramp with side walls running diagonally camera-to-house across right foreground — not flush ~1.8 m gravel on SV's rightward line. Roof dark slate vs SV light grey; pole left wire-less.
5. Crepe-myrtle flowers still absent in all three crepe views: us72e_yaw0 centre-left and leemid_yaw0 right edge are flat green discs on splayed pale trunks (us72e adds bare twig sticks above the disc) with zero pink in the canopy surface; leemid_yaw90 crepe absent entirely. SV: pink crepe fills left foreground (yaw90 ~25% of frame) / right foreground (yaw0).
6. us72e church: yaw0 brick building right with round window + shrub row ✓ but steeple is still a small white cupola/dome peeking just above the ridge — SV tall thin white spire rises well above roof in right foreground. yaw90 church absent at left foreground (distant house only, no sign/shrubs) + white T-bar slab still bottom-centre foreground.
7. Tiered/umbrella pines still render inside pano views despite the <35 m oak swap: us72w_yaw270 small stacked conifers left distance on hill, us72e_yaw180 stacked pine centre-right corridor, mcleanmid_yaw180 flat umbrella pine left distance, tl688_yaw180 stacked pine left-centre (+small centre-right), downtown_yaw90 tiny tiered pine centre horizon, downtown_yaw180 tiny tiered pine centre distance. (us72w_yaw90 centre tier is gone ✓.)
8. Faceted gem-blob crowns on straight poles, giant cropped in foreground: uniform dark-green flat polyhedra (2-4 chunks, 1-2 branch stubs) — us72w_yaw0 top corners, jimmysims_yaw180 rows, mcleanmid_yaw180 left/top, leemid_yaw0 top/right, leemid_yaw180 left/top, tl688_yaw270 left (3 huge polyhedra on one trunk), downtown_yaw0/180 right. Denser placement makes the toy read larger, not more oak-like.
9. Ground-line voids: bright sky/horizon band visible through spaced trunks across the middle of jimmysims_yaw0, mcleanmid_yaw0 and leemid_yaw0 (white strip behind every trunk row), white horizon void us72w_yaw180 left-centre, plus flat untextured olive strips across bottom foreground in us72w_yaw90/180/270, mcleanmid_yaw0/180, leemid_yaw180, tl688_yaw180, us72e_yaw270, jimmysims_yaw270. SV at all: ground/vegetation fills to the shoulder, no sky at ground line, textured grass median/verges.
10. Litter discs + blue shadow rectangles still wrong: flat dark ovals scattered on mown lawn/at trunk bases (jimmysims_yaw0/90/270, mcleanmid_yaw0/90/270, leemid_yaw0/270) and rectangular blue-grey shadow patches on asphalt (mcleanmid_yaw90 right, jimmysims_yaw90 centre, leemid_yaw90 bottom-centre). SV: upright brown litter concentrated at shoulder/under canopy; road shade is dappled leaf pattern, never rectangles/discs on lawn.
11. White slab pads/bars still: leemid_yaw90 large pad in front of grey house, tl688_yaw90 wedge bottom-left corner, mcleanmid_yaw180 bars along bottom foreground, us72e_yaw90 T-bar bottom-centre, jimmysims_yaw0 white sliver bottom-left + yaw90 white patch at road edge. SV at all: grass verge / gravel driveway, no slab.
12. Wrong-scale/wire-less poles where present: tl688_yaw270 merged overscale double poles + mailbox at right-edge foreground with no wires; tl688_yaw0 pole left with no wires; leemid_yaw270 pole cropped at left edge, wires absent (utility box ✓). SV: single poles at distance with wire spans (tl688_yaw270 right-distance, leemid_yaw270 both sides).
13. leemid exposed houses: yaw180 brick house centre facade fully visible on flat lawn (porch posts token ✓) — the shade trees are the cropped giants at left/top, not over the house; no bank, no ivy. yaw90 grey house still exposed over slab (defect #11) though porch canopy landed ✓. SV yaw180: house hidden in shade of one big tree on banked ivy yard.
14. Downtown coherence (ref-mismatch): giant multi-blob trees right foreground yaw0/yaw180 (defect #8), elongated vertical blob trees left distance yaw0, tiered pines yaw90/yaw180 centre (defect #7), yaw90 centre grass-mound gap between set-back window-slab buildings, yaw0/yaw270 frontage set back behind wide aprons + open lawn (yaw270 right half), cropped edge units yaw180 right / yaw270 left. Awnings = red trim stripe only; no readable signs or storefronts at the sidewalk line in any yaw.

## 2b. GAPS — missing density/detail (9)

1. Forest closure to the ground line absent at jimmysims, mcleanmid, leemid, us72w in every wooded view: denser crowns substitute for SV's wall of woods reaching the shoulder (us72w_yaw0 low treeline wall; jimmysims/mcleanmid/leemid woods walls). No understory clumps are visible at trunk bases in any view — bases sit on bare mown lawn (isolated sapling blobs at mcleanmid_yaw90/leemid_yaw90 right edge are not a continuous edge line). No pale gravel/leaf-litter shoulder reads anywhere. This is now the single biggest gap class (see verdict).
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90). No dappled shade on asphalt anywhere (blue rectangles are defect #10, not shade).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent; us72w_yaw180 bottom-frame + far guardrails absent; us72w_yaw270 bridge + both guardrails absent. us72w_yaw0/270 show thin white fence, not SV metal rail at road edge.
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90 (none at all) and leemid_yaw270 wires, pole+mailbox left foreground tl688_yaw90, pole pair left foreground us72e_yaw180 (pole line is centre-distance in render). (tl688_yaw180 pole pair + wires ✓, us72e_yaw0 pole + wires ✓ retained.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270 (~40% canopy), large oaks right tl688_yaw90, treeline centre-right tl688_yaw180 (still tiny horizon trees), tall pine centre leemid_yaw270, big shade tree over house leemid_yaw180 (defect #13), big leafy tree left + tall pines behind house tl688_yaw0, cemetery treeline backdrop us72e_yaw0. The <35 m pine→oak swap removed near pines but placed oak blobs where SV shows tall pine canopy (tl688_yaw0, leemid_yaw270).
6. Cemetery read: us72e_yaw0 stones are white/grey specks in rows on open lawn with sky gaps behind — no treeline wall, no canopy shade over stones, no cemetery sign (SV brown sign left of pink crepe). Gravestone instances exist; the cemetery-as-place does not read.
7. House detail/variety — partial only: porch canopy/posts visible on leemid_yaw90 grey house and centre recess tl688_yaw0 ✓, hashed siding faint on leemid_yaw180 gable / us72e_yaw180 tan houses at close range. Still missing everywhere: carports/garage wings, driveways (except wrong ramp/slabs, defect #4/#11), varied roof colours (uniform dark slate), porch depth/railings. Curb/gutter absent us72e_yaw270 + yaw90 (SV curb curve bottom/right frame).
8. Downtown frontage/props (coherence): no storefronts at sidewalk line, readable signs, awnings (trim stripe only), mailboxes or hydrants in any yaw; buildings are dark-window slabs set back behind aprons/lawns (yaw0 right apron, yaw270 wide apron present ✓ as apron, frontage still not at line).
9. Ground/road texture — partial: grass mottling visible in mid-ground lawns ✓ and asphalt shows grit flecks up close ✓, but asphalt still reads blue-slate with repeated dark dash flecks/streaks vs SV warm-grey cracked pavement (cracks not readable in any view), foreground olive strips stay flat (defect #9), broken/fragmented double-yellow segments (jimmysims_yaw270, leemid_yaw270 distance).

## 3. AF work orders (28 views <7; AF-366–AF-393, spot order)

AF-366 | us72w_yaw0 | white fence not metal rail, spaced gem-blobs on lawn hill, sky through trunks, sign absent | REDESIGN | metal-rail guardrail with posts + terminal at SV line, treeline wall closed to ground line behind rail (irregular merged canopy + understory at bases), brown sign with text at SV left-edge position
AF-367 | us72w_yaw90 | open-sky parkland rows, olive median wedge foreground, no right guardrail (tiered pine gone ✓) | RESCALE | close treelines to both road edges with canopy over carriageway, right guardrail foreground-to-vanishing at SV line, median wedge → grass-textured median flush at grade
AF-368 | us72w_yaw180 | raised stepped decks + slit, white horizon void, ~55% olive void bottom, no guardrails | REDESIGN | seat both decks flush with no slit/side walls, close horizon void with treeline to ground line, foreground bottom-frame guardrail at SV line + textured grass median, remove spurious pole/wire span if SV-absent
AF-369 | us72w_yaw270 | raised left deck/wall, no bridge parapet, olive void bottom-left, white fence, sign absent, tiered conifers left | REDESIGN | seat left deck, build bridge parapet at SV centre-left over grassed creek bank, metal guardrails both sides foreground-to-bridge, sign text at SV right-edge position, purge tiered conifers, densify both hillsides to ground line
AF-370 | us72e_yaw0 | cupola-peek steeple, crepe = flowerless disc + twigs, specks stones, no treeline behind cemetery (R7 re-issue) | REPOSE | church to SV right-foreground scale with tall thin steeple fully above ridge at SV height, crepe rebuilt with pink flower clusters in canopy surface at SV spot, treeline wall behind cemetery to ground line, stones under canopy shade, cemetery sign
AF-371 | us72e_yaw90 | church absent left, field oak right absent, white T-bar foreground, no curb | REPOSE | church to SV left-foreground at SV scale with sign/shrubs, large field oak right at SV position/scale (irregular oak), delete T-bar slab (grass verge), curb+gutter curve at SV right-foreground line
AF-372 | us72e_yaw180 | tiered pine centre-right, houses exposed on lawn, no foreground pole pair left (siding ✓ keep) | RESCALE | purge tiered pine here (irregular broadleaf at SV setback), pole pair left foreground at SV positions with wires, porches/carports/drives on tan houses, keep/expand siding texture
AF-373 | us72e_yaw270 | SV shade trees left absent, bare field, no curb/gutter, olive strip bottom, tiny horizon houses | NEW | large shade trees left foreground at SV positions/scale over mown field, curb + gutter curve at SV bottom-frame line, houses to SV sizes/positions with porches, grass-texture bottom strip
AF-374 | jimmysims_yaw0 | crown overlap ✓ but spaced trunks, sky band through trunks, lawn slope, litter discs, white road-edge sliver, no gravel bank | NEW | understory clump wall to ground + pale gravel/leaf bank at SV line (full bottom third), fill ground-line gaps between trunks (no sky at horizon), litter discs → concentrated shoulder litter only, delete road-edge sliver
AF-375 | jimmysims_yaw90 | parkland lawns, grey path right, blue shadow patch, white edge patch, litter discs, open sky; SV tunnel | RESCALE | close tree lines to both road edges with canopy over carriageway, path → flat grass/leaf bank, delete shadow patch + white patch, litter discs → shoulder litter, understory at edges
AF-376 | jimmysims_yaw180 | raised ribbon channel + side wall foreground, white streaks, spaced blobs, sky band | REDESIGN | remove ribbon entirely (grassed/leaf bank to shoulder, no side wall), delete white streaks, dense forest bank + understory wall to ground line + upright litter shoulder, no lawn between road and trees
AF-377 | jimmysims_yaw270 | grey ribbon left, olive strip, litter discs, broken yellow marks, open sky | REDESIGN | remove ribbon, leaf/sand banks both sides from road edge, close canopy over curve, continuous double-yellow, litter discs → concentrated shoulder litter
AF-378 | mcleanmid_yaw0 | horizon sky band through spaced trunks, litter discs at bases, olive strip foreground | NEW | understory clump wall to ground + leaf/gravel shoulder (reuse AF-374 kit), densify trunks to close horizon sky band, grass-texture foreground strip to road line
AF-379 | mcleanmid_yaw90 | open sky/no canopy closure, blue rectangle shadows on road, litter discs, parkland lawns (sapling edge token ✓ keep) | RESCALE | densify canopy to both road edges over carriageway (real dappled shade only), delete shadow-blob artefacts, litter discs → shoulder litter, understory wall at edges
AF-380 | mcleanmid_yaw180 | cropped giant blobs foreground, grey path loop, white slab bars bottom, umbrella pine left, litter discs | REPOSE | set foreground trees back to SV setback/scale, remove path loop (grassed swale) and slab bars, purge umbrella/tiered pine within 60 m, understory wall to ground line
AF-381 | mcleanmid_yaw270 | parkland lawns, large litter discs right, cropped blob top-right, no shade | RESCALE | densify canopy to both road edges over carriageway, lawns → understory/leaf banks at edges, litter discs → concentrated shoulder litter, set corner tree back
AF-382 | leemid_yaw0 | crepe = flowerless cropped disc right, cropped giants top, sky through trunks, litter discs, no centre pole (R7 re-issue) | REDESIGN | crepe with pink flowers fully in-frame right at SV size, set foreground trees back, centre pole with wires at SV position, densify woods wall to ground line, litter → shoulder/under-tree only
AF-383 | leemid_yaw90 | pink crepe absent left, white slab pad, no poles/wires/junction drive, oak right absent, blue shadow blob (porch ✓ keep) | REPOSE | pink crepe fully in-frame left foreground at SV position, delete slab pad (gravel driveway at SV line), pole line with wires centre-distance, junction drive at SV line, large oak right at SV scale, delete shadow blob
AF-384 | leemid_yaw180 | brick house fully exposed centre, shade trees cropped giants left not covering facade, no bank/ivy, olive strip (porch posts ✓ keep) | REPOSE | one large irregular shade tree over/in front of house at SV position hiding facade, banked ivy yard, grass-texture bottom strip to road line
AF-385 | leemid_yaw270 | no wires, no tall pine centre, white horizon houses, parkland, litter discs (utility box ✓ keep) | RESCALE | correct tall irregular pine centre at SV height/position, wires on both pole lines, densify both-side trees to ground line, set back/shrink horizon houses, litter discs → shoulder litter
AF-386 | tl688_yaw0 | wide raised pale ramp drive diagonal, dark roof, wire-less pole, blob over roof not tall pines, big tree left + red outbuilding absent (porch/shrubs ✓ keep) | REDESIGN | drive to ~1.8 m flush pale gravel on SV horizontal rightward line (no ramp/side walls), light-grey roof, wires on pole line, tall irregular pines behind house at SV scale, big leafy tree left, red outbuilding(s) left distance | (re-issue: AF-358/R32 and earlier identical orders did not land)
AF-387 | tl688_yaw90 | no pole/mailbox left foreground, no oaks right, white slab wedge bottom-left, white warehouse right, no stop sign | NEW | pole + mailbox left foreground at SV positions/scale with wires, large irregular oaks right canopy cluster, stop sign at junction, delete slab wedge, replace warehouse with SV-scale house
AF-388 | tl688_yaw180 | pole pair + wires ✓ left, but no treeline centre-right, tiny horizon houses, tiered pine left-centre (R8 re-issue) | NEW | treeline centre-right at SV height/density behind field to ground line (irregular oak/pine), purge tiered pines here, houses to SV scale with porches/chimneys (keep poles/wires)
AF-389 | tl688_yaw270 | merged overscale double poles + mailbox right foreground no wires, giant cropped tree left, dark ditch wedges at edges (curved road ✓ keep) | REPOSE | single pole at SV distance right with wires, mailbox to SV size/position, broad irregular oak at SV scale over drive centre replacing giant cropped tree, remove ditch wedges (grass verge to road edge)
AF-390 | downtown_yaw0 | coherence (ref-mismatch): giant blob tree right foreground, elongated blob trees left, wide apron/frontage set back, trim-stripe awning, no sign | REDESIGN | smaller set-back irregular street tree right (giant out of pano radius), replace elongated trees with SV-form street trees, pull storefront + readable awning/sign to sidewalk line right, extend frontage left across lawn, props at line
AF-391 | downtown_yaw90 | coherence (ref-mismatch): centre grass-mound gap ~45%, buildings set back both sides, tiered pine centre horizon, no frontage at line | REDESIGN | frontage walls at sidewalk both sides with storefronts/signs/awnings, level mound to sidewalk grade (full-depth aprons both sides, no lawn gap), purge tiered pine, props at line
AF-392 | downtown_yaw180 | coherence (ref-mismatch): giant blob tree right foreground over wires, buildings set back edges, cropped unit right edge, tiny tiered pine centre | REPOSE | giant tree out of pano radius, smaller irregular street tree at sidewalk, pull frontage to sidewalk line across full width, pull right-edge units in-frame or remove crop, purge tiered pine, signs/awnings at line
AF-393 | downtown_yaw270 | coherence (ref-mismatch): wide apron ✓ but frontage set back behind it, open lawn right, cropped unit left edge, no signs/awnings/props at line | REDESIGN | pull frontage to sidewalk line across apron with awnings/signs, extend frontage right across lawn gap, remove left crop, props at line |

## 4. Verdict + delta vs R32

| spot | verdict | R33 scores | R32 | dominant visual gap (one phrase) |
|---|---|---|---|---|
| us72w | FAIL | 4/4/3/3 | 4/4/3/3 | raised decks + ground-line voids, no bridge/guardrails, spaced gem-blob parkland |
| us72e | FAIL | 4/3/4/3 | 4/3/4/3 | cupola-peek steeple, flowerless disc-crepe, hero church/oak absent at yaw90 |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | raised ribbon channel + sky-through-trunks instead of leaf-bank forest wall |
| mcleanmid | FAIL | 3/4/3/4 | 3/4/3/4 | spaced blob parkland + path loop/slabs, no woods tunnel or understory |
| leemid | FAIL | 3/3/4/3 | 3/3/4/3 | flowerless/absent crepe + exposed houses over slabs, no pole lines |
| tl688 | FAIL | 4/3/3/3 | 4/3/3/3 | concrete-ramp drive (re-issued again), treeline/oaks/poles missing |
| downtown | FAIL (ref-mismatch, coherence only) | 4/3/3/4 | 4/3/3/4 | window-slab buildings set back behind aprons, giant foreground blob trees, no signs |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Total 94/280 vs R32 94.
Delta vs R32: 0 up, 28 flat, 0 down.
Trend (totals /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90 → R26 89 →
R27 89 → R28 88 → R29 94 → R30 93 → R31 94 → R32 94 → R33 94.

Honest verdict — did density/closure move the woods views? No, not
across any anchor band. Within-band gains are real but shallow: crowns
now overlap across frame tops in jimmysims_yaw0/mcleanmid_yaw0/leemid_yaw0,
corridor rows run denser to the vanishing point (mcleanmid/leemid yaw90/270),
the us72w_yaw90 centre tiered pine is gone, and sapling blobs at two road
edges token an understory line. But SV's defining woods read is not crown
overlap — it is vegetation filling frame bottom-to-top: understory wall at
the ground line, leaf/gravel bank at the shoulder, canopy closing overhead
with dappled shade. In every woods view the render still shows straight
trunks spaced on mown lawn, a bright sky/horizon band through the trunks,
litter discs on grass, and open sky over the road. Placement density was
added in the canopy layer only; the ground-line layer was not filled.
R7/R8 fixes likewise did not land where checked: ditch ribbons remain
paved channels/wedges, the us72e steeple remains a cupola peek (and the
church is absent at yaw90), crepe remains flowerless or absent, tl688
keeps its raised concrete ramp drive, white slabs persist in five views,
and tiered pines still render at distance in six views while the tall
pines SV actually shows (tl688_yaw0, leemid_yaw270) remain absent.

Single biggest remaining gap class: ground-line closure — understory
wall + leaf/gravel shoulder bank + canopy shade reaching the road edge
in the woods views (jimmysims, mcleanmid, leemid, us72w cross-views).
Until trunk bases sit in continuous understory on litter/gravel banks
with no sky at the ground line, further crown density or blob reshaping
will not move these scores; the unchanged geometry defects (ribbons,
decks, ramp drive, slabs) additionally cap jimmysims_yaw180 at 2 and
us72w_yaw180/270 and tl688_yaw0 at 3-4 regardless of trees.

Skipped: no re-render/code changes (critic only, per brief). Risk:
downtown scored on coherence per ref-mismatch — its scores say nothing
about the dtsouth SV content; all other spots scored against matched SV panos.

# CRITIC ROUND 25 — Rogersville procedural vs Street View (harsh)

Method: `bl2_<spot>_yaw<N>` vs `sv_<spot>_yaw<N>`, all 28 opened pair-wise
(7 spot sheets, bl2 left / SV right per yaw + full-res `bl2_us72e_yaw0`,
`bl2_tl688_yaw0`, `bl2_us72w_yaw180`, `bl2_us72w_yaw270`,
`bl2_downtown_yaw270`, `bl2_jimmysims_yaw180`).
Pass = every yaw ≥7. Downtown ref is `sv_dtsouth_*` (ref-mismatch: SV =
residential dtsouth street, render = downtown street) — scored on coherence
only, say so everywhere downtown is scored.

## 1. Scores (R24 in parentheses)

| spot | yaw | score | R24 | 1-line reason |
|---|---:|---:|---:|---|
| us72w | 0 | 4 | 4 | Road/guardrail order right, but spaced lollipops on lawn + exposed green forest-slab rectangle top-right; SV low continuous treeline wall. |
| us72w | 90 | 4 | 4 | Divided-highway vanishing + median read, slab edge still left background, no right guardrail; SV forest walls + guardrail foreground-to-vanishing. |
| us72w | 180 | 2 | 2 | Full-res: stepped grey slab bands across median/opposite carriageway + white horizon void left-centre unchanged; SV grass median + bottom-frame guardrail + woods wall. |
| us72w | 270 | 3 | 3 | Full-res: white patch still across road centre-distance + grey wall left, bridge absent (left slope denser small trees only); SV wooded bank + bridge + guardrails. |
| us72e | 0 | 4 | 4 | Full-res: steeple sky-gap closed ✓ but now a tall white tower abutting nave corner, church still cropped by right edge, pink dome blob in cemetery; SV small spire on roof, church fully in-frame. |
| us72e | 90 | 4 | 4 | Road/field massing + distant pole right, but church still a sliver at left edge and SV field oak right absent; foreground strip empty. |
| us72e | 180 | 4 | 4 | Side-road corridor/double-yellow/houses both sides read, but cropped giant canopies top corners + long plain white house right, no left pole pair; SV small houses under full trees, poles left foreground. |
| us72e | 270 | 3 | 3 | Grass field + road right + curb line read, but SV shade trees left (~35% frame canopy) still absent — two small lollipops at left edge on empty flat lawn, exposed house row centre. |
| jimmysims | 0 | 3 | 3 | Spaced lollipops/toy pines on mown hill with sky gaps + grey shoulder band across mid-frame; SV solid forest wall + underbrush to pale gravel/leaf shoulder. |
| jimmysims | 90 | 4 | 4 | Road corridor/double-yellow reads, trees both sides, but open lawns + winding grey ditch ribbon right to vanishing point; SV shaded woods tunnel, leaf banks, no ribbon. |
| jimmysims | 180 | 2 | 2 | Full-res: angular grey trench still V-foreground across frame + white litter-carpet streaks reading as paper ribbons on lawn; SV solid forest on leaf-litter bank, no trench. |
| jimmysims | 270 | 3 | 3 | Road curve reads, but winding grey ditch band left foreground + patchy grey/green shoulder slabs centre, skyline gaps; SV wooded curve tunnel both sides. |
| mcleanmid | 0 | 4 | 4 | Tree clusters across frame, but spaced trunks on flat lawn + wide grey band mid-frame (~20% frame height); SV dense woods wall to leaf/gravel shoulder. |
| mcleanmid | 90 | 4 | 4 | Strong corridor + double-yellow, trees both sides set back; open parkland lawns, grey side strips, no canopy closure/shade; SV woods tunnel overhead. |
| mcleanmid | 180 | 2 | 2 | Giant tiered pine cones left foreground (~25% frame height, wrong species) + grey ditch-loop patches mid-ground on lawn; SV deciduous woods wall + understory. |
| mcleanmid | 270 | 4 | 4 | Corridor + double-yellow strong, trees both sides; but wide grey shoulder strips both sides + parkland lawns, no shade tunnel; SV continuous woods. |
| leemid | 0 | 3 | 3 | Giant lollipop still cropped top-centre, pink sliver still cropped right edge, white houses bleed through on lawn, grey shoulder band; SV pole centre, woods wall to ground, flowering shrub fully in-frame right. |
| leemid | 90 | 3 | 3 | Road corridor reads, but long white house exposed left (SV: none there), pink sliver cropped at its edge, grey ditch strip right; SV crepe-myrtle + gravel driveway left, pole line centre. |
| leemid | 180 | 2 | 2 | Large plain white house exposed centre-left on bare lawn with spaced lollipops; SV brick house hidden behind one big shade tree on banked ivy yard. |
| leemid | 270 | 3 | 3 | Road + left pole/box present, but toy pines right, white horizon houses, open lawns + wide grey left shoulder; SV tall pine centre-right + dense trees both sides. |
| tl688 | 0 | 4 | 3 | Centre pole GONE ✓ — beige house w/ red shutters now unobstructed at SV position; capped by wide dark drive slab right foreground + spike tiered pines directly behind roof + empty lawn left where SV has big leafy tree/tall pines. |
| tl688 | 90 | 3 | 3 | Junction + distant centre pole vaguely right, but vast empty grass left foreground, tiny trees, white long buildings centre, grey slab corner bottom-left; SV pole+mailbox left foreground, large oaks right (~35% frame). |
| tl688 | 180 | 2 | 2 | Empty field: tiny distant house/trees on horizon only, road curve left; SV pole pair left foreground (~25% frame) + treeline centre-right filling frame — both still absent. |
| tl688 | 270 | 3 | 3 | Curved drive left + road right read, giant lollipop left-of-centre (SV oak position, toy form) + overscale merged double brown poles/mailbox right foreground unchanged; SV oak over drive centre, single pole right-distance. |
| downtown | 0 | 4 | 4 | Coherence (ref-mismatch): street vanishing centre, sidewalk + window frontage right, poles/wires present; frontage set back on lawn, giant tree right foreground, over-wide empty road. |
| downtown | 90 | 3 | 3 | Coherence: road strip + buildings either side, but warehouse slabs sit on a grass mound set back from sidewalk, no storefronts at the line, foreground road ~35% empty. |
| downtown | 180 | 3 | 3 | Coherence: street vanishing + poles/wires read, but overscale tiered pine centre-right foreground over wires, slabs at edges set back, no frontage/props. |
| downtown | 270 | 3 | 2 | Coherence: concrete apron void GONE ✓ (thin sidewalk strip now), but warehouse still cropped by left edge and low buildings set back on open lawn with no frontage at sidewalk. |

## 2a. DEFECTS — present but wrong (severity first, 14)

1. us72w_yaw180: stepped grey slab bands stacked across median and opposite carriageway (centre-right) + white horizon void at ground line left-centre — full-res, unchanged from R24. SV: plain grass median, far guardrail, solid woods wall, no slabs/void.
2. us72w_yaw270: white patch still across the road at centre-distance + long raised grey wall along left carriageway + no bridge. SV: grass bank, bridge, guardrails both sides; no white hole, no wall.
3. us72w_yaw0/yaw90: exposed flat green forest-block slab edges — hard rectangle top-right (yaw0) and left background (yaw90) behind spaced trees. SV: low continuous treeline, no slab edge anywhere.
4. jimmysims_yaw180: angular blue-grey trench in a V across the foreground (~90% frame width at bottom) + white litter-carpet streaks on the lawn reading as flat paper ribbons. SV: continuous leaf-litter bank meeting the shoulder, brown leaf carpet, no trench, no white strips.
5. Grey ditch ribbons / shoulder bands still read as paved paths (gentler/wider grading did not change the read): jimmysims_yaw90 right winding ribbon to vanishing point, jimmysims_yaw270 left band + patchy shoulder slabs, mcleanmid_yaw0 wide grey band mid-frame, mcleanmid_yaw270 strips both sides, leemid_yaw0/yaw90 bands. SV: gravel/leaf banks, no grey strips.
6. us72e_yaw0: steeple joined but wrong — tall white tower (~2× eave height) abutting the nave corner instead of a small spire on the roof; brick church still cropped by the right frame edge; pink faceted dome blob standing in the cemetery left. SV: small white spire behind brown roof, church fully in-frame right, pink tree smaller under canopy edge.
7. mcleanmid_yaw180: giant tiered pine-cone trees left foreground (largest ~25% of frame height) — wrong species/form in SV's deciduous woods; grey ditch-loop patches across the lawn behind them.
8. leemid_yaw0/yaw90: pink blobs still cropped at frame edges (right yaw0, left yaw90 at the exposed house) + giant lollipop cropped top-centre (yaw0). SV: crepe-myrtle fully in-frame right (yaw0) / left foreground (yaw90), pink-green and ~15% frame.
9. leemid_yaw180: large plain white house exposed centre-left (~25% frame width) bare on flat lawn. SV: brick house hidden in shade of one big tree on a banked, ivy-covered yard.
10. us72e_yaw180: canopies cropped at top corners + long low white warehouse-house right (~35% width). SV: small brick/beige houses under full leafy canopies, pole pair left foreground.
11. tl688_yaw0: centre pole fixed ✓, but wide dark-grey drive slab still fills right foreground (~20% frame width, camera-to-house, hard-edged) + spike tiered toy pines directly behind the roof centre-right. SV: narrow pale gravel drive, leafy pine/oak canopy behind the beige house, big leafy tree left.
12. tl688_yaw270: overscale merged double brown poles + mailbox occupying right foreground (~15% frame) + giant lollipop left-of-centre. SV: single pole right-distance, broad oak canopy centre over curved drive.
13. us72e_yaw90: church cropped to a ~2%-width sliver at the extreme left edge. SV: church left foreground, ~20% frame width with sign and shrubs.
14. downtown_yaw270 (coherence, ref-mismatch): blue-grey warehouse still cropped by left frame edge, remaining buildings set back on open lawn with no frontage at the sidewalk line. Apron void fixed; siting defect remains.

## 2b. GAPS — missing density/detail

1. Forest closure/understory/leaf-litter/gravel banks absent at jimmysims, mcleanmid, leemid, us72w in EVERY wooded cross-view: spaced trunks (now incl. small tiered pines) on flat mown lawn with sky visible between/behind them substitute for SV's wall of woods reaching the shoulder. No ground-line closure in any yaw.
2. Canopy closure/shade absent: open sky and sunlit parkland in all road corridors; SV roads tunnel under continuous canopy (jimmysims_yaw90/270, mcleanmid_yaw90/270, leemid_yaw90/270).
3. Guardrails/bridge: us72w_yaw90 right guardrail (SV foreground-to-vanishing) absent, us72w_yaw180 bottom-frame guardrail absent, us72w_yaw270 left guardrail + bridge geometry absent.
4. Poles/wires missing where SV has them: pole centre leemid_yaw0, pole line + diagonal wires leemid_yaw90/270, pole pair left foreground tl688_yaw180, pole+mailbox left foreground tl688_yaw90. (tl688_yaw0 pole correctly gone from centre; yaw270 poles present but as defect #12.)
5. Hero/field trees absent or wrong form: SV field oak right us72e_yaw90, shade trees left us72e_yaw270, large oaks right tl688_yaw90, treeline centre-right tl688_yaw180, tall pine centre-right leemid_yaw270, big shade tree leemid_yaw180, big leafy tree left tl688_yaw0 — renders offer lawn, lollipops or toy pines.
6. Cemetery backdrop: us72e_yaw0 centre treeline behind stones absent (sky/light gap); gravestones are white blocks vs SV's small grey stones under trees.
7. House detail/variety: porches, brick/beige mix, roof pitch, driveways missing everywhere (us72e_yaw180 long white house, leemid_yaw180 white-not-brick, leemid_yaw90 driveway unreadable, tl688_yaw180 houses tiny/distant with no context).
8. Downtown frontage/props (coherence): no storefronts at the sidewalk line, signs, mailboxes or hydrants in any yaw; buildings are slabs set back on lawns/mounds behind empty road foregrounds (yaw90/180/270).
9. Ground/road texture flat: uniform green lawn + slate-blue asphalt in all 28 vs SV mottled lawn, warm grey cracked asphalt, leaf litter, dappled shade. Litter carpets read as white ribbons (defect #4), not leaf litter.

## 3. AF work orders (all 28 views <7; cheapest action first)

AF-142 | us72w_yaw0 | exposed green forest-slab rectangle top-right + spaced lollipops on lawn; SV low continuous treeline wall | RESCALE | densify front treeline to ground line, set backing block back so no slab edge shows
AF-143 | us72w_yaw90 | slab edge left background + no right guardrail; SV forest walls + guardrail foreground-to-vanishing | RESCALE | close treeline both sides to road edge, add right guardrail at SV line off pano radius
AF-144 | us72w_yaw180 | stepped grey slabs across median/opposite carriageway + white horizon void left; SV grass median + bottom guardrail + woods wall | REDESIGN | remove slab bands, restore flat grass median, close horizon with treeline, foreground guardrail
AF-145 | us72w_yaw270 | white road patch centre-distance + grey wall left, no bridge; SV wooded bank + bridge + guardrails | REDESIGN | remove patch/wall, build bridge + grass bank + left guardrail foreground (creek fill did not close the void)
AF-146 | us72e_yaw0 | white tower-form steeple abutting nave corner + church cropped right + pink dome in cemetery; SV small spire on roof, church in-frame | REDESIGN | shrink spire onto nave roof ridge (not corner tower), shift church fully in-frame, treeline behind cemetery, shrink pink tree under canopy
AF-147 | us72e_yaw90 | church sliver at left edge + SV field oak right absent; open lawns | REPOSE | move church into SV left-foreground position (keep out of pano radius), add large field oak right at SV scale
AF-148 | us72e_yaw180 | cropped giant canopies top corners + long white warehouse house right; SV small houses under trees, poles left | RESCALE | shrink/set back corner trees ≥10 m, clamp house to SV length, brick/beige recolor, pole pair left foreground
AF-149 | us72e_yaw270 | SV shade trees left (~35% frame canopy) absent — empty flat field + exposed house row | NEW | large shade trees left foreground at SV positions/scale over houses, curb curve to SV line
AF-150 | jimmysims_yaw0 | spaced parkland trees on lawn, sky gaps, grey shoulder band; SV forest wall + underbrush on pale gravel shoulder | NEW | understory brush wall to ground + pale gravel/leaf shoulder, densify canopy across frame, remove grey band
AF-151 | jimmysims_yaw90 | open lawns + continuous grey ditch ribbon right; SV woods tunnel to road edge | RESCALE | close tree lines to both road edges, replace ditch ribbon with leaf/gravel bank (no grey strip)
AF-152 | jimmysims_yaw180 | grey trench V foreground + white litter streaks + spaced trees on lawn; SV solid forest bank on brown leaf carpet | REDESIGN | remove trench and white streaks, dense forest bank + understory + brown leaf-litter shoulder across frame
AF-153 | jimmysims_yaw270 | grey ditch band left foreground + patchy shoulder slabs + skyline gaps; SV wooded curve tunnel | REDESIGN | remove ditch ribbon/patchy slabs, leaf banks both sides, close canopy over curve
AF-154 | mcleanmid_yaw0 | spaced trunks on lawn + wide grey band mid-frame; SV dense woods to leaf-litter shoulder | NEW | understory wall + leaf-litter shoulder (reuse AF-150 kit), densify to ground line, remove grey band
AF-155 | mcleanmid_yaw90 | parkland lawns both sides, open sky, grey side strips; SV canopy tunnel overhead | RESCALE | densify canopy to road edge both sides with shaded banks, no grey strips
AF-156 | mcleanmid_yaw180 | giant tiered pine cones foreground (wrong species) + ditch-loop patches; SV deciduous woods wall | REDESIGN | replace pine cones with deciduous canopy at SV scale/setback, remove ditch loop, understory wall to ground
AF-157 | mcleanmid_yaw270 | wide grey shoulder strips both sides + parkland lawns; SV shaded corridor both sides | RESCALE | grey strips → grass/leaf banks, densify canopy to road edges
AF-158 | leemid_yaw0 | pink blob cropped right edge + lollipop cropped top-centre + houses bleed through; SV pole centre, woods wall, shrub in-frame | REPOSE | set foreground trees back ≥10 m, pink shrub fully in-frame right, pole centre-distance, densify woods wall to ground
AF-159 | leemid_yaw90 | pink sliver cropped left at exposed long white house + grey ditch right; SV crepe-myrtle + dirt driveway left, poles centre | REPOSE | pink tree fully in-frame left at SV size, conceal/shrink house, add gravel driveway + pole line, ditch → grass bank
AF-160 | leemid_yaw180 | white house exposed centre-left on bare lawn; SV brick house hidden by big shade tree on bank | REDESIGN | recolor brick brown-red per SV, one large shade tree over house at SV position, banked ivy yard
AF-161 | leemid_yaw270 | toy pines + white horizon houses, wide grey left shoulder, open lawn; SV tall pine centre-right + dense trees | RESCALE | tall pine centre-right at SV height, densify both-side trees to road edge, set back horizon houses, grey shoulder → grass/leaf
AF-162 | tl688_yaw0 | wide dark drive slab right foreground (~20% width) + spike pines behind roof + empty lawn left; SV narrow pale drive, leafy canopy behind house, big tree left (centre pole fixed ✓ — keep it out) | REDESIGN | narrow drive to SV width in pale gravel, replace spike pines with leafy pine/oak behind-left of house, add big leafy tree left at SV size
AF-163 | tl688_yaw90 | empty grass left foreground, tiny trees, no pole/mailbox/oaks; SV pole+mailbox left, oaks right ~35% | NEW | pole + mailbox left foreground at SV positions, large oaks right at SV scale
AF-164 | tl688_yaw180 | no poles, no treeline; SV pole pair left foreground + treeline centre-right | NEW | pole pair left at SV positions + treeline centre-right at SV height/density
AF-165 | tl688_yaw270 | double overscale poles+mailbox merged right + giant lollipop left-of-centre; SV single pole right-distance, oak centre | REPOSE | single pole at SV distance right, oak at SV scale over curved drive centre, shrink/set back left tree
AF-166 | downtown_yaw0 | coherence (ref-mismatch): frontage slabs set back on lawn right, giant tree right foreground, empty over-wide road | REDESIGN | storefront frontage at sidewalk line, street tree set back/smaller, keep poles/wires
AF-167 | downtown_yaw90 | coherence: warehouse slabs on grass mound both sides set back, no frontage, road ~35% foreground | REDESIGN | frontage wall at sidewalk (storefronts/signs), level the mound, narrow perceived road foreground
AF-168 | downtown_yaw180 | coherence: overscale tiered pine centre-right foreground over wires, slabs set back at edges | REPOSE | move pine out of pano radius, smaller street tree set back at sidewalk, frontage at sidewalk line
AF-169 | downtown_yaw270 | coherence: warehouse cropped left edge + buildings set back on open lawn, no frontage (apron capped ✓) | REDESIGN | pull warehouse off left edge, extend frontage to sidewalk line across lawn gap, keep capped apron

(28 AFs AF-142–AF-169, one per view <7; all 28 views covered.)

## 4. Verdict + R24 theme deltas

| spot | verdict | R25 scores | R24 | note |
|---|---|---|---|---|
| us72w | FAIL | 4/4/2/3 | 4/4/2/3 | Creek fill did not close white patch/void or slabs — flat |
| us72e | FAIL | 4/4/4/3 | 4/4/4/3 | Steeple joined (form still wrong, church still cropped) — flat |
| jimmysims | FAIL | 3/4/2/3 | 3/4/2/3 | Trench + ribbons + white litter streaks persist — flat |
| mcleanmid | FAIL | 4/4/2/4 | 4/4/2/4 | Pine cones + grey bands persist — flat |
| leemid | FAIL | 3/3/2/3 | 3/3/2/3 | Pink crops + exposed white houses persist — flat |
| tl688 | FAIL | 4/3/2/3 | 3/3/2/3 | Centre pole removed at yaw0 (+1); drive slab/spikes remain |
| downtown | FAIL (ref-mismatch) | 4/3/3/3 | 4/3/3/2 | Apron capped at yaw270 (+1 coherence); frontage still set back |

Overall: FAIL — 0/7 spots pass, 0/28 views ≥7 (best 4). Delta vs R24: 2 views up, 26 flat, 0 down; total 90 vs 88.
Trend (totals, /280): R21 89 → R22 88 → R23 90 → R24 88 → R25 90. Oscillation around ~89, no net progress in five rounds.

R24 fix themes — improved/worsened:
- Ditch channel look (gentler/wider rural grading): SAME. Edges are softer but the channel still reads as paved grey ribbon/trench: jimmysims_yaw180 full-width grey V (full-res), jimmysims_yaw90 right ribbon to vanishing point, yaw270 left band, mcleanmid_yaw0 wide grey band, yaw270 both-side strips, leemid bands. SV has gravel/leaf banks, never a grey channel. No score moved.
- Understory form (small-tree replacing dome bushes): SAME, species substituted. Small tiered pines now intersperse the woods (jimmysims_yaw180, mcleanmid_yaw180) but still spaced trunks on mown lawn with sky gaps and no wall to the ground line; dome bushes remain as pink blobs (us72e_yaw0 cemetery, leemid_yaw0 right edge, leemid_yaw90 left edge) and tl688_yaw0 house-front domes. Litter carpets: WORSENED — white diagonal streaks on the jimmysims_yaw180 lawn read as paper ribbons, not brown leaf litter.
- tl688 pole moved off-centre: IMPROVED. The dead-centre full-height shaft at yaw0 is gone; house unobstructed (+1, 3→4). Residual: wide dark drive slab + spike pines behind roof at yaw0; overscale double poles at yaw270 unchanged; poles still missing at yaw90/180.
- US72W void (creek-bank fill): SAME. White patch across the road at yaw270 and white horizon void + stepped grey slabs at yaw180 are unchanged at full res; left slope at yaw270 is denser with small trees but the void is not filled and the bridge/guardrails are still absent. No score moved.
- Church steeple joined to nave: IMPROVED (partial). Sky gap closed — tower now abuts the nave. Still wrong form (tall white corner tower, ~2× eave height, vs SV small spire on the roof ridge), church still cropped by the right frame edge, pink cemetery blob remains. No score moved (4).
- Downtown apron capped at 4 m: IMPROVED. The ~40% concrete void at yaw270 is gone; a thin sidewalk strip now separates road from grass (+1 coherence, 2→3). Residual: warehouse cropped at left edge, all buildings set back on lawn with no frontage at the sidewalk line (coherence only under ref-mismatch).

Skipped: no re-render/code changes (critic only). Risk: downtown scored on coherence per ref-mismatch; sheets at 800 px/frame with full-res spot-checks on the load-bearing claims (church join, tl688 pole, us72w voids, downtown apron, jimmysims trench).

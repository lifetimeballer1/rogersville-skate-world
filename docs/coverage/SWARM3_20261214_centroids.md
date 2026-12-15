# SWARM3 — Building Centroid Computation Audit (subject-bearing lane)

Date: 2026-12-14 · Aspect: how the test point behind the proposed
`subject_ref` bearing assert (`SWARM3_20261214_subjbearing.md`) is computed
from `data/world/buildings.json` polygons — vertex-mean vs area centroid,
pair-bisector math, and frame conversions. Audit only (CLOUD/LIGHT: no
code/data edits, no exporter runs). Junction HEAD `726782d` (verified).
All numbers recomputed 2026-12-14 by execution from repo records (scratch
scripts outside the repo, not shipped): eye `geo.scene_to_utm(x,y)`, all
centroid variants below, `θ=atan2(dx,dy)` mod 360 in UTM.

## Verdict: SPEC'S AREA CENTROID REPRODUCES — BUT NO SHIPPED CODE COMPUTES IT; BUILDER CENTRE DIVERGES AT #8 BEYOND TOLERANCE

- The subjbearing spec assumes the **shoelace area centroid**
  (`subjbearing.md:17,51`, helper `:130-138`; `reaim.md:42,50`). Recomputed
  from records it reproduces the spec table exactly (§Sensitivity):
  #10 θ117.17°, #8 θ36.84°, #2 bisector 213.90°, #3 post-move bisector
  244.66°. The spec's yaws were derived with area centroid — internally
  consistent.
- **Every shipped centroid helper in the repo is vertex-mean**, in two
  flavours (deduped / closing-duplicate-included, §Method audit). An
  implementer who reuses `record_xy` or `verify_rebuild.centroid` instead
  of writing the spec's shoelace helper silently shifts bearings:
  +4.0° at #10, −2.4°/member at #3, and −8.8° at #9 post-move for the
  dup-including flavour (offset −8.97° vs the 10° limit — passes by 1°).
- The centre the Blender builder actually draws is a **third** point:
  vertex-mean seed recentred on the rotated-bbox midpoint
  (`blender_scene.py:2116-2120`). At #10 it sits +5.40° off the area
  centroid (still passes); at **#8 it sits −10.65° off — the built box
  centre bearing (26.2°) fails the ≤10° assert at post-reaim yaw 37
  (offset −10.8°)** even though the polygon area centroid passes at −0.2°.
  The assert certifies the polygon, not the rendered massing, at #8.
- Pairs: circular-mean bisector is correct and wrap-safe; arithmetic mean
  is numerically identical at #2/#3 today (spans 25.7°/17.1° post, no wrap)
  but wrong in general. Bearing-to-midpoint is a *different* definition
  (+3.5° vs +1.7° at #3 post) — the spec must keep naming circular mean.
- Frames: both-points-in-UTM via `geo.scene_to_utm` is numerically clean
  (round-trip <0.001 mm at all 10 stations; lat/lon-vs-scene eye paths
  agree ≤0.26 m). The hazard is mixing: raw scene eye → UTM centroid
  costs +26.5° at #10 and −143° at #9 today (5.2 m target distance).
  Both-sides-in-scene is *not* a safe shortcut either as a rule — it
  happens to land within 0.21° at these stations (§Frames).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Area centroid | Shoelace centre of mass of the filled polygon: `C = Σ(xᵢ+xᵢ₊₁)(xᵢyᵢ₊₁−xᵢ₊₁yᵢ)/6A`. Invariant to vertex density along edges. The subjbearing spec's test point. |
| Vertex-mean | Arithmetic mean of ring vertices. Depends on how densely corners/edges are sampled and (in dup-including flavours) double-counts the closing vertex. Every shipped helper uses this. |
| Rotated-bbox centre | Builder's placed-box centre: vertex-mean seed shifted to the midpoint of the polygon's bounding box in its longest-edge frame (`blender_scene.py:2116-2120`). Neither pure method above. |
| Closing duplicate | `geom[0] == geom[-1]` on closed rings (all 8 subject rings are closed). Dedup-before-mean vs not is a distinct, measurable variant (§Sensitivity, `vmdup`). |
| Circular-mean bisector | `atan2(Σsinθᵢ, Σcosθᵢ)` over member bearings — the pair test point. Equal weight per member bearing; wrap-safe; distinct from bearing-to-midpoint-of-centroids. |
| Frame mixing | Computing one leg of a bearing in the legacy scene frame and the other in project UTM (EPSG:26916 xy). Forbidden by AGENTS.md; `geo.scene_to_utm`/`utm_to_scene` are the only crossings. |

## Centroid-method audit (who computes what, file:line)

`data/world/buildings.json` geom = closed `[x,y]` ring in project-UTM
metres (EPSG:26916 xy relative to project origin, `geo.py:113-127`).
All 8 `subject_ref` footprints present once (per subjbearing lane):
#2 `648214474`+`648214478`, #3 `648214464`+`648214463`, #4 `648214467`,
#8 `642669329`, #9 `642668745`, #10 `454893077`.

| Consumer | Method | File:line |
|---|---|---|
| **Subjbearing spec (proposed test)** | **Area (shoelace)**, dedup first; vertex-mean only if `|2A|<1e-9` | `docs/coverage/SWARM3_20261214_subjbearing.md:130-138` (formula also `reaim.md:50`, `stationdata.md:11`) |
| Blender builder (placed box centre) | Vertex-mean seed → **rotated-bbox midpoint recentre** :2116-2120; seed at :2100-2101 (deduped at :2099) | `src/rogersville_world/blender_scene.py:2097-2121` |
| World loader `record_xy` | Vertex-mean, **closing dup included** (no dedup) | `src/rogersville_world/world_data.py:174-178` |
| Generator corridor/terrain gate | Vertex-mean, dup included (gate only, not stored) | `scripts/build_world_data.py:178-179` |
| Map-completeness audit | Vertex-mean over `scene_poly` (UTM→scene per point, dup included) | `scripts/audit_map_completeness.py:118-119,156-157` |
| Rebuild verifier | Vertex-mean, dup included (`centroid()` :99-100, used :226,236); its `_footprint_box_params` replica dedups (:140-145) | `tools/verify_rebuild.py:99-100,140-160` |
| Web exporter buildings | Vertex-mean for corridor test — but ring deduped first (:129-130) | `scripts/export_web_town.py:129-134` |
| Web scavenge planner | Vertex-mean over whatever poly passed (:92-96); web polys arrive deduped via exporter | `web/scavenge.js:92-96,123` |
| Geo tier classification | Vertex-mean of *road polyline* points (not polygons) | `src/rogersville_world/geo.py:290,321-322` |
| Coverage audits (2 m rule) | Vertex-mean explicitly named as the audit's convention ("vertex-mean centre within…") | `docs/PULL_OVERLAP_AUDIT.md:46`; cf. `docs/coverage/MODEL_LOOP_BRIEF.md:533`, `docs/REBUILD3_FIXLIST.md:53` ("audit-centroid vs builder box-centre divergence") |

Findings:

1. **Area centroid exists only in docs.** `git grep` for a shipped
   shoelace-centroid implementation: zero hits in `src/`, `scripts/`,
   `tools/` (GLB hull *area* exists, `polygon_area` via extractor, but no
   centroid). The spec's numbers therefore cannot be reproduced by
   calling any existing helper — the implementing slice must add the
   shoelace helper verbatim, and review must reject `record_xy`-based
   shortcuts (they are the tempting import: `world_data.py:178`).
2. **Vertex-mean is sampling-dependent; area is not.** Adding a vertex
   mid-edge moves the vertex-mean, leaves the area centroid unchanged.
   Rectangles are the exception: for a 4-vertex rectangle both coincide
   exactly — true of #2 `648214474`, #3 `648214464`, #9 `642668745`
   (shift 0.00 m recomputed). Irregular rings diverge (§Sensitivity).
3. **Closing-dup handling is a real fork, not trivia.** Six of eight
   subject rings have >4 deduped vertices; including the dup weights
   vertex 0 extra. Worst case #9 post-move: dup-included vertex-mean
   bearing is −8.77° from the area bearing at 28.5 m (≈4.4 m tangential
   shift for a 4-vertex ring — one vertex counted twice of four).
   The spec helper dedups (`subjbearing.md:131`); `record_xy` (:178),
   `verify_rebuild.centroid` (:100) and the completeness audit (:156)
   do not. The builder dedups (:2099) — the outlier is correct there.
4. **Degenerate fallback threshold is scale-blind.** Spec: `|a|<1e-9`
   on the doubled signed area `a` (m²). A genuine sliver ring
   (e.g. 0.1×0.1 m, `|a|=0.02`) divides fine in float64 at project-UTM
   magnitudes (~10³ m coordinates; products ~10⁶, cancellation to
   ~10⁴ — relative error ~1e-12, harmless). Bow-tie/self-intersecting
   rings would produce a meaningless area centroid with no guard;
   OSM footprints here are simple rings (verified: 8/8 subjects,
   single ring, 4–16 deduped vertices). Acceptable, but the fallback
   should assert `len(pts)>=3` after dedup rather than divide-by-mean
   on an empty ring.
5. **#8 is a composite, and method choice is load-bearing there only
   via the builder/bbox variants:** 16 deduped vertices, 5656 m²,
   ~183×51 m. Vertex-mean is 11.42 m from the area centroid but almost
   purely radial from the #8 eye (Δθ +0.26° — luck of geometry);
   axis-bbox centre Δθ −10.22° and rotated-bbox centre Δθ −10.65°
   both fail the post-reaim assert. See §Top risks R1.

## Per-station bearing sensitivity (recomputed from records)

Post-reaim column uses reaim eyes/yaws (#3 eye 54.7,−638.6 yaw 243;
#9 eye-B 2263.4,−2647.8 yaw 198; #8 yaw 37; #10 yaw 117; #2/#4 unchanged).
Δθ = variant bearing − area-centroid bearing, signed smallest angle.
Offsets are vs yaw; the assert limit is |offset| ≤ 10°.

| # | d (area) | Endpoints (dedup n, area m²) | Shift vm↔area | Δθ vm | Δθ vm-dup | Δθ axis-bbox | Δθ rot-bbox (builder) | Offset post: area / vm / vmdup |
|---|---|---|---|---|---|---|---|---|
| 2 | 36.2 / 37.3 m | 4-pt rect 217 m² / 10-pt 177 m² | 0.00 m / 2.70 m | 0.00° / +1.30° | −1.24° / +1.88° | 0.00° / −0.88° | 0.00° / +0.12° | bisector −0.10° / +0.55° / +0.22° |
| 3 | post 50.3 / 78.0 m | 4-pt rect 169 m² / 8-pt 205 m² | 0.00 m / 3.45 m | 0.00° / −2.37° | −2.11° / −1.93° | 0.00° / −0.25° | 0.00° / −0.48° | bisector +1.66° / +0.48° / −0.35° |
| 4 | 30.5 m | 12-pt 174 m² | 3.20 m | −0.56° | +0.27° | +0.48° | −0.27° | +0.31° / −0.25° / +0.58° |
| 8 | 97.3 m | 16-pt composite 5656 m² | 11.42 m (radial) | +0.26° | −0.92° | **−10.22°** | **−10.65°** | −0.16° / +0.10° / −1.07° |
| 9 | post 28.5 m | 4-pt rect 353 m² | 0.00 m (dedup) | +0.01° | **−8.77°** | +0.01° | +0.01° | −0.19° / −0.19° / **−8.97°** |
| 10 | 29.7 m | 8-pt 567 m² | 2.24 m | **+4.00°** | +2.95° | +5.44° | +5.40° | +0.17° / +4.17° / +3.12° |

Reading:

- **No station flips pass/fail between area and (deduped) vertex-mean**
  at post-reaim yaws — the spec's verdicts survive either pure method.
  But #10's margin collapses from 9.83° headroom to 5.83° under
  vertex-mean, and the yaw a vertex-mean-derived reaim would record is
  121°, not 117°: the two methods disagree about where "centred" is by
  4° at the closest large subject. At 29.7 m, 1 m tangential ≈ 1.9°;
  the 2.24 m method shift is therefore 4.0°.
- **The dup-including flavour is the dangerous one**, exactly where a
  lazy implementer lands (`record_xy`, `verify_rebuild.centroid`):
  #9 post offset −8.97° (1.03° from failing, on a rectangle where
  deduped methods agree to 0.01°). Today at #9's old eye (5.2 m) the
  same variant swings θ by +42.4° — close-range bearings amplify any
  centroid error as `Δθ ≈ shift_tangential / d` (radians).
- **Builder (rotated-bbox) centre**: agrees with area within 0.5° at
  #2/#3/#4/#9, +5.40° at #10 (offset +5.57°, pass), and **−10.65° at #8
  (offset −10.8°, fail)**. So at #8 the assert and the rendered box
  disagree by more than the tolerance: a capture judged "the strip
  frontage is centred" against the built massing can coexist with a
  green polygon-centroid assert, and vice-versa. This is the same
  known divergence class as `REBUILD3_FIXLIST.md:53` ("audit-centroid
  vs builder box-centre divergence on irregular polygons"), now
  quantified for the station subject.
- Tolerance headroom in metres (tangential shift that consumes the
  remaining 10°−|offset|, post-reaim, area method): #2 ≈6.3 m,
  #3 ≈7.3 m (bisector, at nearer member), #4 ≈5.2 m, #8 ≈16.7 m,
  #9 ≈4.9 m, #10 ≈5.1 m. Footprint rebuilds from OSM move centroids by
  ≪1 m typically; the method forks above (2–11 m) are larger than any
  plausible rebuild drift — method choice, not data churn, is the risk.

### Pair bisector math (#2, #3)

| Definition | #2 today (yaw 214) | #3 today (yaw 216) | #3 post (yaw 243) |
|---|---|---|---|
| Circular mean of member bearings (**spec**) | 213.90° (−0.10°) | 217.50° (+1.50°) | 244.66° (+1.66°) |
| Arithmetic mean of bearings | 213.90° (identical) | 217.50° (identical) | 244.66° (identical) |
| Bearing to midpoint of the two centroids | 213.70° (−0.30°) | 220.71° (+4.71°) | 246.52° (+3.52°) |
| Circular mean, vertex-mean members | 214.55° (+0.55°) | 216.13° (+0.13°) | 243.48° (+0.48°) |
| Member bearings (area) | 226.76° / 201.04° (span 25.7°) | 199.53° / 235.48° (span 35.9°) | 236.14° / 253.19° (span 17.1°) |

- Circular = arithmetic here only because no member pair straddles the
  0°/360° wrap and spans are <36°. The spec's sin/cos form
  (`subjbearing.md:176-178`) is the correct general form; a synthetic
  pair at 350°/10° gives circular 0° vs arithmetic 180°. Keep it.
- Circular mean weights *bearings* equally; midpoint-bearing weights
  by geometry (member distances 39/56 m today at #3 → Δ3.2° between
  definitions). Spec intent — "joint subject centred as seen" — matches
  circular mean. The implementing test must not "simplify" to the
  midpoint point; at #3 today that alone moves the offset +1.5°→+4.7°.
- Unguarded edge: if member bearings were ~180° apart the resultant
  vector vanishes and `atan2(0,0)` silently returns 0. Spans here are
  17–36°, so this is latent only; a one-line resultant-length guard
  (`hypot(Σsin,Σcos) < 1e-9 → fail naming the pair`) closes it without
  new policy.
- Per-member asserts remain wrong (spec R3 stands): members sit at
  ±13° (#2) and −6.9°/+10.2° (#3 post) — outside ±10° individually
  while the bisector is centred. Centroid-method choice moves members
  by up to 2.4° (#3 `648214463`) but never rescues a per-member test.

## Frame conversions & precision at station distances

Frames (AGENTS.md invariant; `geo.py:26-45,113-153`): `data/world/` is
project-UTM metres (EPSG:26916 xy about origin lat/lon 34.848307,
−87.319506); stations store legacy scene-frame x/y (equirectangular,
`latlon_to_meters`) plus lat/lon. `scene_to_utm` = exact inverse of the
scene projection (`legacy_meters_to_latlon`, :135-141) then forward
Transverse Mercator series `utm_project` (:124-127, series :57-78).

Recomputed at all 10 stations:

| Check | Result |
|---|---|
| `utm_to_scene(scene_to_utm(x,y))` round-trip | 0.000 mm (printed) at every station — Newton inverse converges to its 1e-7 m break (`geo.py:100`) |
| Scene→UTM eye shift (frame divergence at station) | 2.24 m (#5) … 16.0 m (#9); downtown cluster #8/#9/#10: 15.3–16.0 m; Turner Lindsey #2–#4: 2.8–3.2 m |
| Stored lat/lon → scene metres vs stored x/y | ≤0.264 m (#8), ≤0.04 m at #2/#3/#4/#9/#10 — i.e. the lat/lon path and the x/y path place the eye within 0.26 m; at subject distances ≥28.5 m that is ≤0.5° (#8: 0.16° at 97 m) |
| Both-sides-in-scene bearing vs correct UTM bearing | −0.11° … −0.21° at all 8 subjects (equirect anisotropy is locally small) |
| **Mixed frame** (raw scene eye → UTM centroid) | **+26.5° at #10, −143.2° at #9 (today's 5.2 m geometry), −0.4°…+2.3° elsewhere** |

Precision verdict:

- The conversion chain itself is not a precision risk at station
  distances: series truncation and inverse tolerance are sub-mm to
  sub-cm, three orders below the 10° tolerance's metre-scale headroom
  (§Sensitivity). `tests/test_world_data.py:104-115` already pins the
  round-trip (0.02 m) and shift band (1–9 m on Turner Lindsey; downtown
  stations exceed that band at ~15–16 m — the existing test point is
  #1-adjacent, shift 6.39 m, so it does not surface this).
- The risk is categorical, not numerical: mixing frames in one bearing
  is a 15–16 m eye error downtown, which at 30 m subject distance is
  ~26° and at 5 m is a sign flip. Spec snippet correctly routes the
  eye through `geo.scene_to_utm` and nothing else
  (`subjbearing.md:162`); no lat/lon bearing path should be added
  (second truth, plus the 0.26 m stored-lat/lon slack at #8).
- Both-sides-scene agreeing within 0.21° is a coincidence of small
  local anisotropy, **not** a licence: the scene frame diverges from
  UTM by up to 76 m at the 5-mile fringe (`geo.py:36-37`), and a
  scene-side centroid would also inherit the builder's frame (the
  Blender world is still scene-frame) — i.e. it would silently test
  the builder's placement frame rather than the data frame. Keep the
  spec's single-conversion rule.

## Top risks

- **R1 — Test point ≠ built centre at #8 (load-bearing).** Area-centroid
  bearing 36.84° vs rotated-bbox builder centre 26.20°: offset −10.8°
  at yaw 37 *fails* the assert the polygon passes. axis-bbox centre
  (−10.22°) fails too. Any future change that recentres the builder
  (or a capture review that judges the built box) will fight this
  assert. Decision needed at implementation: either accept "assert =
  polygon centre, builder divergence documented" (current spec stance)
  or make #8's test point the builder centre under an explicit
  per-station amendment (subjbearing R2 mechanism). Do not discover
  this via a red test after the fallback-yaw discussion.
- **R2 — Helper substitution.** The obvious reuse candidates
  (`world_data.record_xy:178`, `verify_rebuild.centroid:100`,
  audit `:156`) are all dup-including vertex-mean. Substitution moves
  #10 by +4.0° (yaw record would need to be 121°, contradicting reaim's
  117°) and brings #9 post to −9.0° (1° from failing). The test must
  carry its own shoelace helper; review should grep the landed test for
  `record_xy`/`sum(p[0]` imports.
- **R3 — Closing-duplicate convention drift.** If a future buildings.json
  rebuild drops the closing vertex (or the exporter dedups differently),
  dup-including helpers change answers with no data change. The area
  method is immune (dedup + edge wrap). Another reason the assert must
  not be vertex-mean.
- **R4 — #10 method fork vs capture.** Area 117.2° / vertex-mean 121.2° /
  builder 122.6° / bbox 122.6°: captures at yaw 117 will show the built
  hall ~5.6° right of centre — inside portrait half-frame (19.5°) but
  visibly off-centre if judged against the box. Proxy-vs-feature
  UNKNOWNs (entrance facade) already dominate this station; centroid
  method is not the deciding factor, but the 5° systematic should be
  named in the capture review so it is not misread as a yaw error.
- **R5 — Bisector definition creep.** "Centre of the pair" invites the
  midpoint-point simplification (Δ up to 3.2° at #3 today) or
  per-member asserts (fail legit pairs). Pin the circular-mean formula
  in the test with the wrap witness in §Proof bar.
- **R6 — Frame mixing via lat/lon convenience.** Station lat/lon is
  tempting for a "true bearing" path; it introduces a second eye
  position (≤0.26 m adrift) and, if fed to `utm_project` while geometry
  stays UTM, is actually consistent — but mixed with raw x/y it is the
  §Frames fault class. Single sanctioned path: `geo.scene_to_utm(s.x,
  s.y)`.

## Spec recommendation

Keep the subjbearing spec's centroid definition unchanged — **shoelace
area centroid, deduped ring, vertex-mean fallback only for a degenerate
ring** — with three small hardening amendments for the implementing
slice:

1. **Own the helper in the test** (no `record_xy` import); assert
   `len(deduped) >= 3` before the area loop so the degenerate fallback
   can never divide by an empty mean.
2. **Guard the pair resultant**: fail loudly if
   `hypot(Σsinθ, Σcosθ) < 1e-9` (opposed members) instead of letting
   `atan2(0,0)=0` pass/fail silently.
3. **Record the #8 divergence in the test comment/failure diagnostic**:
   print the rotated-bbox builder-centre bearing alongside the area
   bearing at #8 (diagnostic only, like closest-edge today), so the
   R1 fork is visible in every failure message rather than discovered
   during capture review. No tolerance change, no per-station mode
   field — uniformity is retained; the divergence is documented, and
   the R2 amendment path (subjbearing) remains the only way to move
   #8's test point.

Explicitly reject: vertex-mean test point (sampling-dependent, dup
trap, contradicts reaim's derived yaws), axis/rotated-bbox test point
(untestable from records alone without replicating builder longest-edge
logic — and at #8 it would re-aim the station at the west end, the
closest-edge failure the spec already rejected), and any scene-frame
or lat/lon bearing path.

## Proof bar

1. **Reproduction:** the landed shoelace helper over current records
   reproduces §Sensitivity exactly (area column): #2 bisector −0.10°,
   #3 today +1.50° / post +1.66°, #4 +0.31°, #8 −0.16° @37, #9 post
   −0.19° @198, #10 +0.17° @117. Any drift beyond ±0.05° rounding =
   method or frame bug, stop.
2. **Method mutants (scratch copies, never committed):**
   (a) swap helper to dup-including vertex-mean → #10 offset becomes
   +3.12°, #9 post −8.97° (named in output) — proves the test reads the
   shoelace path, not a reused helper;
   (b) swap helper to deduped vertex-mean → #10 +4.17°, #3 post-midpoint
   variant +3.52° if midpoint-bisector is substituted for circular mean;
   (c) builder-centre diagnostic at #8 prints 26.2° / offset −10.8°
   while the assert (area) passes at yaw 37 — proves R1 is documented,
   not hidden.
3. **Wrap witness:** synthetic pair bearings 350°/10° through the landed
   bisector → 0° (circular), and a scratch arithmetic-mean swap → 180°
   caught by review diff. Proves the sin/cos form is load-bearing, not
   decorative.
4. **Frame witness:** scratch-variant feeding the raw scene eye →
   #10 bearing 143.7° (offset error +26.5°) and #9-today 214.5°;
   landed test uses `geo.scene_to_utm` only (`git grep scene_to_utm
   tests/test_world_data.py` shows the eye line; no `latlon_to_meters`
   in the bearing test).
5. **Round-trip pin:** existing `test_scene_frame_and_utm_frame_are_
   convertible_both_ways` (`tests/test_world_data.py:104-115`) still
   green; optionally extended with a downtown station (#10 shift
   ≈15.5 m) so the band assertion covers the large-shift cluster.
6. **No visual claim added:** captures still decide proxies and the #8
   fork (subjbearing §Proof bar 6 unchanged); this audit adds zero
   visual proof and claims none.

Skipped (CLOUD/LIGHT): no code/data edits, no exporter or Blender runs,
no browser/phone verification — all values recomputed from repo records
by execution at HEAD `726782d`. Not checked: every `blender_scene.py`
call site's frame (builder runs in scene frame; rotated-bbox bearings
here were computed frame-invariantly in UTM from the same formula —
a scene-frame builder centre could differ by the ≤0.21° both-sides
scene effect), and non-subject footprints' method sensitivity beyond
the 8 subject rings.

# SWARM3 — Shoelace Area-Centroid Helper Implementation Spec

Date: 2026-12-14 · Aspect: the helper contract behind the `subject_ref`
bearing assert — deduped shoelace area centroid, degenerate fallback, pair
circular-mean guard, `scene_to_utm` frame use, placement, and the #8
builder-centre diagnostic. Design only: diff snippets below are **NOT
applied** (CLOUD/LIGHT: no code/data edits, no runs; arithmetic here is
re-derivation from the cited lanes' published values, not a new execution).
Inputs: `docs/coverage/SWARM3_20261214_centroids.md` (method audit +
sensitivity at HEAD `726782d`),
`SWARM3_20261214_subjbearing.md` (assert spec, helper draft `:130-138`),
`SWARM3_20261214_reaim.md` (eyes/yaws, §2–§3 workings),
`src/rogersville_world/{geo,world_data,blender_scene}.py`,
`tools/verify_rebuild.py`, `tests/test_world_data.py`.

## Verdict: LAND A TEST-LOCAL `_area_centroid` — REJECT every shipped helper as a substitute

- The spec numbers (#10 θ117.2°, #8 θ36.8°, #2 bisector 213.9°) are
  reproduced **exactly and only** by the deduped shoelace area centroid
  (centroids lane §Sensitivity, recomputed at `726782d`). No shipped code
  computes it: repo-wide grep for `shoelace|_centroid|def centroid|record_xy`
  hits only docs, `tools/verify_rebuild.py:99` (vertex-mean), and
  `world_data.record_xy`. The builder's placed centre is a third point
  (rotated-bbox recentre, `blender_scene.py:2116-2120`).
- **Keep the helper test-local in `tests/test_world_data.py`** beside the
  bearing test (subjbearing slice), reusing `_json`/`WORLD`/`geo` already
  there. Do not promote to `world_data.py` or `geo.py` now: single consumer,
  and both homes invite the exact substitution errors this spec exists to
  prevent (see §Where it lives). Promotion criterion is stated there.
- Contract hardening over the subjbearing draft `:130-138` is three lines:
  consecutive-duplicate collapse (fallback-safe, shoelace-neutral),
  `len(deduped) >= 3` assert before the loop, and a resultant guard on the
  pair circular mean. Everything else — formula, `|a| < 1e-9` fallback,
  denominator `3*a` — stays byte-for-byte the reproduced form.
- #8 gets a **uniform diagnostic-only builder-centre bearing** in the
  failure message for every station (no #8 special case, no second assert):
  area θ36.8° passes at yaw 37 while the rotated-bbox builder centre θ26.2°
  would fail at −10.8°. The assert stays the polygon; the divergence is
  printed, never gated (centroids R1).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Area centroid | Shoelace centre of mass of the filled ring, `C = Σ(xᵢ+xᵢ₊₁)·crᵢ / 3a`, `crᵢ = xᵢyᵢ₊₁−xᵢ₊₁yᵢ`, `a = Σcrᵢ` (so `6A = 3a`). Invariant to vertex density along edges and to winding (sign cancels). The assert's test point for singles. |
| Deduped ring | Input ring after (a) dropping a trailing closing duplicate (`pts[0] == pts[-1]`, exact float equality, as `blender_scene.py:2099`) and (b) collapsing consecutive duplicates. Shoelace sums are unchanged by (b); the degenerate fallback mean is protected by it. |
| Vertex-mean (×2 flavours) | Arithmetic mean of ring vertices. Deduped flavour depends on sampling density; closing-dup-included flavour additionally double-weights vertex 0. Every shipped helper is one of these — neither is the spec (§Audit). |
| Builder box centre | What the Blender builder draws: deduped vertex-mean seed recentred on the rotated-bbox midpoint in the longest-edge frame (`blender_scene.py:2099-2120`, replica `tools/verify_rebuild.py:140-160`). Diagnostic only here. |
| Circular-mean bisector | `atan2(Σsinθᵢ, Σcosθᵢ)` mod 360 over member bearings (bearing vectors are `(sinθ, cosθ)` in east/north). Equal weight per member; wrap-safe. Resultant `hypot(Σsin, Σcos)` near 0 ⇒ undefined — guarded. |
| Scene→UTM eye | The one sanctioned frame crossing: station scene `x/y` → project-UTM via `geo.scene_to_utm` (`geo.py:144-147`). Geometry (`buildings.json geom`) is already project-UTM; the helper itself must never convert. |

## Helper audit (who computes what, file:line — spot re-read at `726782d`)

| Consumer | Method | File:line |
|---|---|---|
| **This spec / subjbearing draft** | **Area (shoelace), dedup closing dup; vertex-mean fallback if `|a|<1e-9`** | `docs/coverage/SWARM3_20261214_subjbearing.md:130-138` (NOT shipped code) |
| Blender builder `_footprint_box_params` | Dedup `:2099` → vertex-mean seed `:2100-2101` → longest-edge frame → **rotated-bbox midpoint recentre `:2116-2120`**; returns placed-box centre, dims, angle `:2121` | `src/rogersville_world/blender_scene.py:2097-2121` |
| Loader `record_xy` | Point accessor, not a polygon centre: stored `xy` `:170-171`, else lat/lon→UTM `:172-173`, else **geom vertex-mean, closing dup included** `:174-178` | `src/rogersville_world/world_data.py:168-179` |
| Rebuild verifier | `centroid()` vertex-mean dup-included `:99-100`; separate `_footprint_box_params` replica dedups + recentres `:140-160` | `tools/verify_rebuild.py:99-100,140-160` |
| Generator gates | Same vertex-mean expression repeated at `:178`, `:456`, `:598` (corridor/terrain gates, dup as-stored) | `scripts/build_world_data.py:178,456,598` |
| Web exporter / scavenge | Vertex-mean; exporter dedups ring first | `scripts/export_web_town.py:129-134` / `web/scavenge.js:92-96` (centroids lane :70-72) |
| Geo tier classification | Vertex-mean of *road polyline* points — not polygons | `src/rogersville_world/geo.py:290,321-322` (centroids lane :73) |
| Tests today | No centroid helper; photo test range-only `:91-101`, frame round-trip `:104-115`; imports `json, Path, pytest, geo` `:1-6`, `_json` `:13`, `WORLD` `:10` | `tests/test_world_data.py:1-115` |

Audit conclusions carried into the contract:

1. **Substitution is the failure mode, not arithmetic.** `record_xy` is the
   tempting import and is doubly wrong: dup-including vertex-mean *and* a
   precedence accessor (an `xy`/latlon field would silently win over `geom`).
   At #10 deduped vertex-mean shifts θ by +4.00° (yaws derived at 117° would
   need 121°); dup-including vertex-mean at #9 post-move lands at −8.97°,
   1.0° from failing, on a rectangle where both deduped methods agree to
   0.01° (centroids §Sensitivity). Rectangles are the exception that hides
   the bug: 4-vertex rects (#2 `648214474`, #3 `648214464`, #9) have
   vm == area exactly.
2. **Dedup convention is load-bearing and already builder-correct.**
   All 8 subject rings are closed (`geom[0] == geom[-1]`, 4–16 deduped
   vertices, `buildings.json` crs EPSG:26916). Builder dedups
   (`blender_scene.py:2099`); `record_xy`/`verify_rebuild.centroid` do not.
   The helper must dedup *before* both the shoelace loop and the fallback.
3. **Fallback threshold is scale-blind but harmless here.** `|a| < 1e-9` on
   doubled signed area (m²): subjects are 177–5656 m², float64 cancellation
   at ~10³ m coordinates leaves ~1e-12 relative error (centroids finding 4).
   Keep the literal threshold (reproduced form); add only the `len >= 3`
   assert so the fallback can never divide by an empty mean. Bow-tie rings
   are unguarded by design — no subject is self-intersecting; do not invent
   a validity pass for one consumer.

## Spec — helper contracts (proposal, NOT applied)

Snippet placement: `tests/test_world_data.py`, directly above the new
bearing test, beside the photo/frame tests (`:91-115`); add `import math`
at module top (file currently imports `json, Path, pytest, geo` `:1-6`).

```python
def _area_centroid(pts):
    """Shoelace area centroid of a UTM ring [x, y]. Pure: no frame conversion."""
    pts = [(float(p[0]), float(p[1])) for p in pts]
    pts = pts[:-1] if len(pts) > 1 and pts[0] == pts[-1] else pts  # closing dup
    ring = []
    for p in pts:  # consecutive dups: shoelace-neutral, protects fallback mean
        if not ring or p != ring[-1]:
            ring.append(p)
    assert len(ring) >= 3, f"degenerate footprint ring: {pts!r}"
    a = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        cr = x1 * y2 - x2 * y1
        a += cr; cx += (x1 + x2) * cr; cy += (y1 + y2) * cr
    if abs(a) < 1e-9:  # degenerate ring: deduped vertex mean, never crash
        return (sum(p[0] for p in ring) / len(ring),
                sum(p[1] for p in ring) / len(ring))
    return (cx / (3 * a), cy / (3 * a))  # 6A with A = a / 2; winding cancels

def _circular_mean_bearing(thetas):
    s = sum(math.sin(math.radians(t)) for t in thetas)
    c = sum(math.cos(math.radians(t)) for t in thetas)
    assert math.hypot(s, c) >= 1e-9, (
        f"opposed member bearings {thetas!r}: circular mean undefined")
    return math.degrees(math.atan2(s, c)) % 360.0

def _bearing(eye, pt):  # atan2(dx, dy): dx east, dy north
    return math.degrees(math.atan2(pt[0] - eye[0], pt[1] - eye[1])) % 360.0

def _builder_box_centre(pts):  # DIAGNOSTIC ONLY — replica, never asserted
    """Rotated-bbox builder centre (blender_scene.py:2099-2120 replica).
    Stale-by-design if the builder's recentre changes; result feeds the
    failure-message diagnostic string only, never theta/offset/assert."""
    uniq = pts[:-1] if len(pts) > 2 and pts[0] == pts[-1] else pts
    cx = sum(p[0] for p in uniq) / len(uniq)
    cy = sum(p[1] for p in uniq) / len(uniq)
    best_len, best_ang = -1.0, 0.0
    for a_, b_ in zip(uniq, uniq[1:] + uniq[:1]):
        dx, dy = b_[0] - a_[0], b_[1] - a_[1]
        if dx * dx + dy * dy > best_len:
            best_len, best_ang = dx * dx + dy * dy, math.atan2(dy, dx)
    ca, sa = math.cos(-best_ang), math.sin(-best_ang)
    lxs = [(p[0] - cx) * ca - (p[1] - cy) * sa for p in uniq]
    lys = [(p[0] - cx) * sa + (p[1] - cy) * ca for p in uniq]
    midx, midy = (min(lxs) + max(lxs)) / 2, (min(lys) + max(lys)) / 2
    ca2, sa2 = math.cos(best_ang), math.sin(best_ang)
    return (cx + midx * ca2 - midy * sa2, cy + midx * sa2 + midy * ca2)
```

In the bearing test (subjbearing `:144-185` form, unchanged except the
bisector call and diagnostic):

- `eye = geo.scene_to_utm(s["x"], s["y"])` — once per station, the **only**
  conversion. Centroid input is `buildings[ref]["geom"]` as stored
  (project-UTM, `geo.py:113-127`); never convert geom, never read station
  lat/lon for a bearing (≤0.26 m second truth, centroids §Frames).
- Singles: `theta = _bearing(eye, _area_centroid(pts))`.
  Pairs: `theta = _circular_mean_bearing(member_thetas)` — member thetas
  from individual `_area_centroid`s; **never** bearing-to-midpoint, never
  arithmetic mean, never per-member asserts.
- Diagnostic string per ref (failure message only, uniform all stations):
  `f"{ref} theta={θ:.1f} d={d:.1f}m builder_theta={_bearing(eye, _builder_box_centre(pts)):.1f} (diagnostic, not asserted)"`.
  Review grep must confirm the builder result reaches `diag` and nothing else.

### Worked #10 (single, `osm/way/454893077`, Town Hall)

Stored ring: 9 points incl. closing dup → deduped 8, area 567 m²
(centroids table). Area centroid **(2315.11, −2567.72)** UTM (reaim `:78`).
Eye: scene (2294.6, −2539.8) → `geo.scene_to_utm` → **(2288.72, −2554.17)**
(reaim `:71`; `geo.py:144-147` = inverse scene projection `:135-141` then
`utm_project` `:124-127`) — a 15.5 m frame shift, which is why this line
must go through `geo` and nothing else.

```
dx = 2315.11 − 2288.72 = 26.39      dy = −2567.72 + 2554.17 = −13.55
d  = √(26.39² + 13.55²) = 29.67 m ≈ 29.7 m
θ  = atan2(26.39, −13.55) = 117.17° → 117.2°
offset vs post-reaim yaw 117° = +0.2°  PASS (≤10°)   vs today yaw 270° = −152.8° FAIL
```

Method mutants at the same eye (centroids §Sensitivity) prove the helper's
identity, not just its answer: deduped vertex-mean is 2.24 m away,
Δθ **+4.00°** → θ121.2°, offset +4.2° (still passes, headroom 9.8°→5.8° —
a vertex-mean reaim would record yaw 121°, contradicting reaim's 117°);
dup-including vertex-mean Δθ +2.95° → offset +3.12°; rotated-bbox builder
centre Δθ +5.40° → θ122.6°, offset +5.6°; raw-scene-eye frame mix →
θ143.7°, **+26.5° wrong** (reaim `:56-60`). At 29.7 m, 1 m tangential ≈
1.9°, so the 2.24 m method fork is the full 4.0°.

### Worked #2 (pair, `648214474` + `648214478`)

Area members (centroids table): `648214474` 4-pt rect 217 m², θ=226.76°,
d=36.2 m (vm shift 0.00 m — rectangle, methods coincide);
`648214478` 10-pt 177 m², θ=201.04°, d=37.3 m (vm shift 2.70 m, Δθ_vm
+1.30°). Circular mean, in the helper's own terms:

```
Σsinθ = sin(226.76°) + sin(201.04°) ≈ −0.729 − 0.358 = −1.087
Σcosθ = cos(226.76°) + cos(201.04°) ≈ −0.684 − 0.934 = −1.618
resultant = hypot(−1.087, −1.618) ≈ 1.95  (≫ 1e-9 guard: defined)
θ_bisector = atan2(−1.087, −1.618) mod 360 = 213.90° → 213.9°
offset vs yaw 214° = −0.10°  PASS (bisector only)
```

Arithmetic mean `(226.76 + 201.04)/2 = 213.90°` — identical **here only**
because the 25.7° span does not straddle 0°/360°; a 350°/10° pair gives
circular 0° vs arithmetic 180°, which is why the sin/cos form is pinned.
Bearing-to-midpoint-of-centroids is 213.70° (−0.30°) — a different
definition that happens to land 0.2° away here but 3.5° away at #3 post
(246.5° vs circular 244.7°); never substitute it. Members sit at +12.8° /
−13.0° vs yaw: a per-member ≤10° assert fails this legitimate pair.
Vertex-mean members give bisector 214.55° (+0.55°) — passes, but is the
wrong number by the same substitution class as #10.

### #8 anchor for the diagnostic (not a worked assert target)

`642669329` (16-pt composite, 5656 m², ~183×51 m): area centroid
(2133.06, −2534.08), eye UTM (2074.74, −2611.91), dx=58.32, dy=77.83,
d=97.26 m, θ=**36.84° → 36.8°**, offset −0.2° @ yaw 37 PASS (reaim
`:118-122`). Mutants: deduped vertex-mean Δθ +0.26° (11.42 m shift, almost
purely radial — luck, not method agreement); axis-bbox Δθ −10.22°;
**rotated-bbox builder centre Δθ −10.65° → θ26.2°, offset −10.8° — would
FAIL the assert the polygon passes.** That 26.2°/−10.8° pair is the exact
diagnostic output the uniform `builder_theta=` field must print at #8.
(Closest-edge θ7.2° is a *different* diagnostic — west-end near corner,
subjbearing centre/edge table; do not conflate the three points.)

## Where it lives: test-local, promotion deferred

- **Chosen: private helpers in `tests/test_world_data.py`** (`_area_centroid`,
  `_circular_mean_bearing`, `_builder_box_centre`), next to the bearing
  test landing in the subjbearing slice. One consumer today; zero risk to
  shipped semantics; the diff is greppable for the forbidden substitutions
  (`record_xy`, `latlon_to_meters`, hand-copied UTM eyes) in the new block.
- **Rejected: `world_data.py`.** Its `record_xy` (`:168-179`) is a
  precedence point-accessor used across the corpus; adding an area centroid
  there invites “fixing” `record_xy` to call it — which silently moves every
  gate/consumer that depends on today's vertex-mean and breaks the
  `xy`/latlon precedence contract other lanes rely on.
- **Rejected: `geo.py`.** Frame-conversion module (`scene_to_utm` `:144`,
  `utm_to_scene` `:150`); a polygon-area function there invites scene-frame
  callers and frames the helper as a conversion utility. It converts nothing.
- **Rejected: `blender_scene.py`.** Scene-frame builder; its centre is the
  rotated-bbox point the diagnostic exists to *distinguish* from the assert.
- **Promotion criterion (only trigger):** a second independent consumer
  needs the area centroid (e.g. a future span test). Then move it to
  `world_data.py` as a newly named `polygon_area_centroid(geom)` — never by
  changing `record_xy` — and repoint the test import in the same slice.
  Until then, duplication with the builder replica is intentional and
  labelled stale-by-design.

## Top risks

- **R1 — Helper substitution (load-bearing).** `record_xy` /
  `verify_rebuild.centroid` / audit vertex-means are the path of least
  resistance. Consequences are quantified: #10 +4.0° (yaw record would need
  121°), #9 post −9.0° dup-including (1° from failing), #3 member −2.4°.
  Review must grep the landed block: no `record_xy` call, no bare
  `sum(p[0] …) / len` outside the labelled fallback.
- **R2 — #8 polygon ≠ built box.** Area passes (−0.2°), builder centre
  fails (−10.8°) at yaw 37. Accept for now as documented divergence
  (diagnostic prints it); the only sanctioned fix is the subjbearing R2
  per-station amendment after a 390×844 capture decides — never tolerance
  widening, edge-point switching, or exempting #8.
- **R3 — Bisector definition creep.** Arithmetic mean (wrap-unsafe),
  midpoint-point bearing (Δ up to 3.5° at #3), or per-member asserts
  (fail #2 at ±13°) each look simpler in review and each is wrong. The
  sin/cos form plus resultant guard is the spec; the 350°/10° witness
  (§Proof bar) is what keeps it from being “simplified”.
- **R4 — Degenerate / fallback misuse.** Fallback is vertex-mean by design
  for a zero-area ring, so a future collinear/sliver footprint silently
  re-enters the vertex-mean class. Subjects are simple rings ≥177 m²;
  the `len >= 3` assert covers the empty-ring crash, not validity.
  Bow-tie rings produce a meaningless area centroid with no guard —
  accepted, named here, not papered over with a validity pass.
- **R5 — Frame mixing through the helper’s neighbours.** Helper is pure
  UTM-in/UTM-out; the hazard is caller-side: raw scene eye (+26.5° at
  #10, −143° at #9 today), station lat/lon as a “true bearing” path
  (≤0.26 m second truth), or converting geom to scene “to match the
  builder” (tests the builder frame, not the data frame; both-sides-scene
  agreeing within 0.21° locally is anisotropy luck, fringe divergence
  reaches 76 m, `geo.py:36-37` per centroids lane). One sanctioned line:
  `geo.scene_to_utm(s["x"], s["y"])`.
- **R6 — Diagnostic replica drift.** `_builder_box_centre` duplicates
  `blender_scene.py:2099-2120` logic (mirrored today in
  `verify_rebuild.py:140-160`). If the builder recentre changes, the
  diagnostic goes stale — acceptable only because it never gates. Its
  docstring must say so; review must confirm it feeds `diag` only.
  Proxy≠feature (entrance/pumps/signage UNKNOWNs) stands behind all of
  this: centred polygon ⇒ building centred, never `shoot` satisfied.

## Slice order

1. **Prerequisites unchanged** (subjbearing §Slice order): slug slice →
   reaim data slice (#8 yaw 37, #10 yaw 117, #3/#9 eyes) → stationdata
   slice (`subject_ref` ids, exporter guard, regen). The bearing test
   lands *with* step 3; pre-reaim it is red at #8/#9/#10 by design.
2. **This slice (test-only, one commit with the bearing test):** add
   `import math`; add `_area_centroid`, `_circular_mean_bearing`,
   `_bearing`, diagnostic-only `_builder_box_centre` above the new
   `test_station_yaw_faces_subject_ref` in `tests/test_world_data.py`
   (beside `:91-115`); no `src/`, `scripts/`, `web/`, `data/` edits.
   Expected green on all 6 post-reaim stations (≤±1.7°).
3. **Scratch proof** (§Proof bar mutants/witnesses on copies, never
   committed), then `python -m pytest tests -q`.
4. **Captures 390×844** decide proxies and the #8 fork; a #8 fallback
   goes through the subjbearing R2 amendment *before* its yaw lands.
5. **Later, only on a second consumer:** promotion per §Where it lives.
   Span/clearance checks stay separate slices; `stamp_radius_m` untouched.

## Proof bar

1. **Reproduction (exact, ±0.05° rounding):** landed helper over current
   records — #10 θ117.17° (offset +0.17° @117), #8 θ36.84° (−0.16° @37),
   #2 bisector 213.90° (−0.10° @214), #3 post bisector 244.66° (+1.66°
   @243), #4 +0.31°, #9 post −0.19° @198 (centroids §Sensitivity).
   Any drift = method or frame bug, stop.
2. **Helper unit witnesses (same test file, one small test):**
   closed square `(0,0),(2,0),(2,2),(0,2),(0,0)` → `(1,1)`;
   same square with a mid-edge vertex inserted → still `(1,1)`
   (vertex-mean would give `(1, 0.8)` — this is the distinguisher);
   reversed winding → `(1,1)`; collinear `(0,0),(1,0),(2,0)` →
   fallback `(1,0)`; 2-point ring → `AssertionError` naming the ring.
3. **Wrap + guard witnesses:** `_circular_mean_bearing([350, 10]) == 0°`
   (arithmetic swap → 180°, caught); `[0, 180]` → assertion naming the
   opposed pair (resultant < 1e-9), never a silent `atan2(0,0)=0`.
4. **Method mutants (scratch copies, never committed):**
   (a) deduped vertex-mean swap → #10 offset +4.17°;
   (b) dup-including vertex-mean swap → #10 +3.12°, #9 post −8.97°;
   (c) midpoint-bisector swap → #3 post +3.52° (vs circular +1.66°);
   (d) raw scene eye → #10 θ143.7° (+26.5° error);
   (e) #8 diagnostic extraction → `builder_theta=26.2`, offset −10.8°,
   while the area assert passes at yaw 37. Each mutant must be caught
   by name in the output — a mutant that passes silently voids the bar.
5. **Hygiene greps on the landed block:** `geo.scene_to_utm` present on
   the eye line; no `record_xy`, no `latlon_to_meters`, no hand-copied
   UTM eye coordinates in the new code; `_builder_box_centre` result
   appears only inside the diagnostic string construction.
   Existing frame test `tests/test_world_data.py:104-115` stays green.
6. **Suite + no visual claim:** `python -m pytest tests -q` green after
   slices 1–2; regen diffs limited to the authorised data fields;
   `web/game.js` untouched. Captures still decide every proxy and the
   #8 fork — this spec adds zero visual proof and claims none.

Skipped (CLOUD/LIGHT): no code/data edits, no runs, no browser/phone
verification; numbers are cross-lane reproduced values at HEAD
`726782d` plus in-head re-derivation of the #10/#2/#8 arithmetic above.
Not checked: builder-centre bearings computed in the scene frame
(≤0.21° both-sides-scene effect per centroids lane), non-subject
footprints’ method sensitivity, and whether a future `buildings.json`
rebuild can drop the closing duplicate (area method is immune by
construction; dup-including shipped helpers are not — R1).
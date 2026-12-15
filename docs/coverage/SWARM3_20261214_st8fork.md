# SWARM3 — Station #8 Polygon-vs-Built-Box Divergence Capture Protocol

Date: 2026-12-14 · Aspect: the capture-decided fork at station #8
(`osm/way/642669329`, US-72 strip) — shoelace polygon centroid θ36.8°
passes the proposed bearing assert at yaw 37°, while the Blender
builder's rotated-bbox box centre θ26.2° fails it there (−10.8°).
Design only (CLOUD/LIGHT: no code/data/browser edits; numbers below
recomputed by execution from repo records at junction HEAD `726782d`,
verified `git rev-parse --short HEAD`). Heavy lane (boss) executes
the captures later; this doc fixes what to shoot, what counts as
pass per fork, and how the fork is signed off.

Inputs: `docs/coverage/SWARM3_20261214_shoelace.md` (R2 :254-258,
#8 anchor :209-220), `SWARM3_20261214_centroids.md` (R1 :235-244,
sensitivity :127,146-154), `SWARM3_20261214_subjbearing.md` (assert
spec, #8 fork R2 :240-246), `SWARM3_20261214_reaim.md` (§3 #8
:110-143, §6 proof bar :317-319), `SWARM3_20261214_stationbase.md`
(baseline capture :58), `src/rogersville_world/blender_scene.py`,
`tools/verify_rebuild.py`, `web/game.js`, `scripts/export_web_town.py`.

## Verdict: CAPTURE-DECIDED THREE-WAY FORK — NO YAW SIGNABLE FROM RECORDS

- The fork is real and larger than tolerance: area centroid and
  builder box centre are **18.13 m apart**, bearings **36.84° vs
  26.20° (Δ −10.64°)** from the #8 eye. At yaw 37° the polygon passes
  (−0.16°) and the built centre fails (−10.80°); at yaw 26° the
  reverse (+10.84° / +0.20°). No yaw satisfies both targets within
  ±10° — the assert and the shipped massing cannot both be centred.
- Resolution is empirical, not arithmetic: **three 390×844 captures
  at the kept eye, yaw 37° / 26° / 7°**, boss-scored against the
  checklist in §Capture protocol. Records cannot decide because
  signage positions are UNKNOWN (reaim :133-136) and the shipped
  surface (Blender GLB box vs polygon fallback) changes which
  centre is even on screen (§Divergence audit row 4, R1).
- Default preference, overridable only by capture evidence:
  **Fork A (yaw 37°, uniform polygon assert, zero amendment)** if
  its capture shows a legible north front. Fork B (26°, builder-
  centre amendment) only if 37° fails visually and 26° passes.
  Fork C (7°, closest-edge amendment) only if both fail and 7°
  passes. If none pass: geometry/eye slice (Fork D) — never
  tolerance widening, never nulling #8 (§Decision matrix).
- Test implication is part of the decision, not an afterthought:
  each fork names its assert target *before* its yaw lands
  (subjbearing R2 :289-290). Landing yaw 26° or 7° under the
  uniform polygon assert leaves the suite red by design.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Area centroid | Shoelace centre of mass of the filled `642669329` ring (deduped, 5656 m²). The uniform assert's test point (subjbearing :130-138, shoelace :96-112). |
| Builder box centre | Centre of the single rotated box the Blender builder places: deduped vertex-mean seed recentred on the rotated-bbox midpoint (`blender_scene.py:2099-2120`). θ26.2° here. |
| Closest-edge point | Nearest point on the ring to the eye (2082.96,−2546.56), θ7.17°. Source of fallback yaw 7°; diagnostic, not an assert target today. |
| Fork | A (yaw, assert-target) pair the boss can sign off: A=(37°, area), B=(26°, builder), C=(7°, edge), D=(geometry fix, no ship). |
| Assert target | The point whose bearing the landed test compares to yaw. Changing it for #8 alone is a per-station spec amendment, recorded with capture evidence. |
| Shipped surface | What the player actually sees at #8: Blender GLB massing when `loadBlenderMap` succeeds, procedural `town.json` polygon otherwise (`web/game.js:2340-2343`). Every capture must log which surface rendered. |

## Divergence audit (file:line, spot-checked at `726782d`)

| # | Surface | Finding |
|---|---|---|
| 1 | Data polygon | `data/world/buildings.json` record `osm/way/642669329` (retail, `measured`, unnamed): 17 pts incl. closing dup → 16 deduped, 5656.0 m² (recomputed), axis bbox 183.11 × 51.22 m. Shape = main east block + long tapering west arm (south edge (2206.73,−2556.85)→(2154.18,−2556.51)→(2023.62,−2539.09)): area mass sits east, bbox extremes sit at the arm tip — the geometric root of the fork. |
| 2 | Shoelace spec (not shipped) | Area-centroid helper exists only as spec text (`SWARM3_20261214_subjbearing.md:130-138`; hardened form shoelace :96-112). Executed grep: no `subject_ref`/`_area_centroid` in `tests/` today; the photo test is range-only (`tests/test_world_data.py:91-101` per subjbearing :62). |
| 3 | Blender builder | `_footprint_box_params` (`src/rogersville_world/blender_scene.py:2097-2121`): dedup :2099 → vertex-mean seed :2100-2101 → longest-edge frame :2105-2110 → rotated-bbox midpoint recentre :2116-2120. For #8 it is fed scene-frame lat/lon pts (`_us72_frontage_records` :6687, `EXTRA_IDS` :6676) and stored as `cx,cy,sx,sy,ang` (:6703-6704); the US-72 hero loop builds **one** box from it (:6820, :6825). UTM replica (this lane): centre (2118.00,−2523.99), rotated dims ≈183.5 × 55.5 m, longest edge 131.7 m. |
| 4 | Shipped web surface | `loadBlenderMap` loads the Blender GLB and hides procedural town meshes; on error the procedural town (true `town.json` polygons, `scripts/export_web_town.py:104-114`) stays as fallback (`web/game.js:2340-2343`). So the on-phone fork-A/B behaviour depends on GLB success — capturable, must be logged. Collision rects (`web/game.js:6994-6996`, merge rule :2231-2235) are not visual evidence: this lane's executed bbox-overlap query over `web/blender_buildings.json` found **0 rects** overlapping the #8 scene bbox (x 2029–2213, y −2543…−2491) — identity of the drawn mesh must come from the capture session log, not the rect file (R1). |
| 5 | Station today | `data/photo_spots.json:14`: #8 eye scene (2081.0,−2598.0), yaw **108**, `shoot` = "the north strip fronts, signage, lots, poles, treelines". Baseline 390×844 capture at 108°: tree canopy centre-right, no legible north front (stationbase :58; centroid −71.2° off-yaw, outside the 39.0° portrait frame, reaim :44). |
| 6 | Verifier replica | `tools/verify_rebuild.py:99-100` is dup-including vertex-mean (not shoelace); `:140-160` replicates the builder box params. The builder-centre diagnostic in the test must replica the latter, labelled stale-by-design (shoelace :278-282). |

### The three centres (recomputed this lane, eye UTM (2074.74,−2611.91) via `geo.scene_to_utm(2081.0,−2598.0)`)

| Target | UTM (m) | θ | d (m) | @37° | @26° | @7° | @108° (today) |
|---|---|---|---|---|---|---|---|
| Area centroid | (2133.06,−2534.08) | **36.84°** | 97.26 | **−0.16° ✓** | +10.84° ✗ | +29.84° ✗ | −71.16° |
| Builder box centre | (2118.00,−2523.99) | **26.20°** | 97.99 | **−10.80° ✗** | **+0.20° ✓** | +19.20° ✗ | −81.80° |
| Closest-edge point | (2082.96,−2546.56) | 7.17° | 65.87 | −29.83° ✗ | −18.83° ✗ | **+0.17° ✓** | −100.83° |
| Deduped vertex-mean (decoy) | (2140.29,−2525.24) | 37.10° | 108.67 | +0.10° | +11.10° | +30.10° | — |
| Axis-bbox centre (decoy) | (2115.18,−2531.24) | 26.62° | 90.24 | −10.38° | +0.62° | +19.62° | — |

Portrait HFOV at 390×844 is 39.0°, half-frame 19.5° (reaim :44), so
frame windows are yaw 37°→[17.5°,56.5°], 26°→[6.5°,45.5°],
7°→[−12.5°,26.5°]. Vertex bearings: 12.9, 13.1, 22.8, 23.3, 38.4,
41.2, 42.1, 44.1, 51.3, 52.2, 52.6, 54.7, 55.1, 67.3, 324.9, 332.9 —
whole-footprint span >54° fits **no** fork (reaim R2 :245-250);
pass criteria below are therefore centre/feature-based, never
whole-composite fit. Note the decoys: vertex-mean agrees with area
here only by radial luck (+0.26°, 11.42 m mostly radial, centroids
:110-113) and axis-bbox tracks the builder — neither may be
substituted for its named target (shoelace R1 :248-253). Frame
note: builder runs in scene frame; both-sides-scene bearing is
26.07° vs UTM 26.20° (this lane) — the fork Δ is frame-stable,
but the capture probe (shipped surface) is the final truth.

## Capture protocol (heavy lane executes; design fixed here)

**Fixed across all captures:** eye kept at record (scene
2081.0,−2598.0, height 1.65 m — reaim rejected the centreline-foot
eye move, +1.5° only, :141-143); 390×844 portrait; same session/
light where possible; zero console errors; `#cmp-info` readable.
Baseline C0 = existing `station08.png` @108° (stationbase :58) —
recapture only if the GLB changed since that lane.

| Shot | Yaw | Question it answers |
|---|---|---|
| `st8_yaw37.png` | **37°** (Fork A) | Does the polygon assert's yaw show a legible north front on the shipped surface? (Reaim §6 bar 3 :317-319.) |
| `st8_yaw26.png` | **26°** (Fork B, built-centre yaw, round of 26.20°) | Does centring the built box read better — frontage, signs, mass centred — than 37°? |
| `st8_yaw7.png` | **7°** (Fork C fallback, edge-point yaw) | If both centres fail, does the west-end near corner frame a legible front? |

Variant mechanics (heavy lane's choice, one constraint): apply yaw
in a scratch copy or in-page override only — **never commit a
variant yaw**; discard variants after capture. Per shot, log:
filename, target yaw, probe-verified camera bearing (±0.5° of
target, stationbase method :47-49), eye, GLB-loaded evidence
(surface identity, R1), console error count, and boss checklist:

- **V1 Legible front:** a north strip storefront/parapet/sign
  recognisable as such (not a sliver, blank lot, or sky). Signage
  *positions* are UNKNOWN from records — legibility is capture-only.
- **V2 Centred feature:** frontage mass crosses frame centre; the
  fork's target feature sits within the central band (target
  bearing within ±10° of yaw ⇒ x ≈ 25–75% of width).
- **V3 No centre occluder:** tree canopy/pole does not fill the
  centre third (the 108° baseline failure, stationbase :58).
- **V4 Margin:** the centred frontage element is not clipped at
  either frame edge (≥10% width margin for the *feature*; the
  183 m composite clipping is expected and not a fail).
- **V5 Context:** US-72 strip reads (road/lot/poles), matching
  `shoot` words at `data/photo_spots.json:14`.

A fork **passes** iff V1–V5 all hold **and** boss score ≥8/10
(repo evidence bar, AGENTS.md "Render evidence, not counts").
A capture without surface-identity logging is invalid for the
A/B distinction and must be retaken (R1).

## Decision matrix

| Fork | Ship yaw | Assert target | Pass requires (capture) | Cost / amendment |
|---|---|---|---|---|
| **A (default)** | 37° | Shoelace area centroid, uniform all stations | `st8_yaw37` passes V1–V5 ≥8/10 on the GLB surface. Builder centre 10.8° off-centre is accepted as documented divergence (diagnostic prints `builder_theta=26.2`, shoelace :35-39) — the 183 m box overfills the frame, so centre-offset may be visually invisible; boss judges, not the assert. | None. Lands with the uniform bearing test (subjbearing :144-185 + shoelace helpers). |
| **B** | 26° | Builder box centre **for #8 only** | `st8_yaw37` fails V1/V2/V3 **and** `st8_yaw26` passes all. Polygon θ then prints as diagnostic (+10.84°). | Per-station amendment (subjbearing R2 mechanism :241-246): test carries the frozen builder replica (`verify_rebuild.py:140-160` form) for #8; replica-drift risk accepted and labelled (R4). Amendment lands *before/with* the yaw. |
| **C** | 7° | Closest-edge point **for #8 only** | Both 37° and 26° fail, `st8_yaw7` passes all. Builder centre (+19.2°) sits at the frame edge — boss must confirm the west-end front, not a side wall, is what reads. | Edge-point amendment for #8 only (uniform edge switching breaks #10, subjbearing :27-33). New closest-edge helper in test. |
| **D** | — (no ship) | — | All three fail (e.g. occlusion dominates at every yaw, or no legible front at 97 m). | Geometry/eye slice under separate approval: segment the composite, recentre builder on area centroid, or eye move (reaim candidates :141-143 re-opened by evidence). **Do not ship any of 37/26/7.** |
| ~~E~~ | 108° keep | — | — | **Rejected already:** baseline capture shows no north front (stationbase :58); south-front rewrite rejected on bearings (reaim :138-141). Not re-opened by this protocol. |

**Tie-break rule:** if 37° and 26° both pass V1–V5, **Fork A
wins** (zero amendment; uniformity is a feature — subjbearing
:21-26). If 37° passes on the polygon fallback but fails/not
present on GLB, the GLB result governs (fallback is not shipped
when the map loads, `web/game.js:2340-2343`).

**Boss sign-off rule:** boss picks the fork letter from the three
logged captures + scores, recorded (commit message / spec
amendment note) with filenames **before** the landing slice.
Critic scores are advisory; boss is arbiter (AGENTS.md workflow).
No fork may be signed off from bearings alone — that is the exact
failure this protocol exists to prevent (centroids R1 :235-244).

**Forbidden responses under every fork** (subjbearing R2
:244-246, shoelace R2 :254-258): widening tolerance (builder
fails by only 0.8° at 37° — tolerance-shopping to 11° is the
tempting wrong fix); null-allowlisting #8; switching all stations
to edge/builder/vertex-mean targets; vertex-mean substitution via
`record_xy` (`world_data.py:168-179`).

## Landing slice per fork (after sign-off, separate approval)

1. Data: `yaw` (+ `face` text re-derived for the chosen yaw by the
   token rule, never copied — 37°→"north-east…" per reaim :136-137;
   26°/7° face words are the token lane's to derive at landing).
   Regen `web/photo_spots.js` via exporter; never hand-edit.
2. Test: uniform bearing test (A) or amended #8 target (B/C) in
   the same slice — amendment text cites the capture filenames
   and boss fork letter. Diagnostic string prints all three
   bearings (`theta=`, `builder_theta=`, closest-edge) for #8;
   only the fork's target gates.
3. Verify: `python -m pytest tests -q` green; regen diff limited
   to #8 fields + test block; `web/game.js` untouched.

## Top risks

- **R1 — Surface identity flips the fork.** GLB box and polygon
  fallback centre differently by construction; a capture that
  doesn't log which rendered can "pass" Fork A on geometry the
  player never sees. The 0-overlapping-rects anomaly in
  `web/blender_buildings.json` (audit row 4) means mesh identity
  cannot be inferred from the rect file — log it in-session.
- **R2 — Proxy ≠ feature.** Signage/frontage-unit positions on
  the 183 m composite are UNKNOWN (reaim :133-136); a centred
  centroid can still miss the named sign. V1/V4 judge the
  *feature*, and a pass claims "legible north front", never a
  specific tenant sign.
- **R3 — Tolerance shopping at the margin.** Builder-at-37°
  misses by 0.8°; the cheapest-looking fix (±11°) silently
  redefines "centred" for every station. Forbidden above; review
  must diff `BEARING_TOL_DEG` explicitly.
- **R4 — Builder replica drift (Fork B only).** The test replica
  (`verify_rebuild.py:140-160`) goes stale if
  `blender_scene.py:2116-2120` changes, and the builder's input is
  scene-frame lat/lon pts (:6687), not `buildings.json` geom —
  UTM replica θ26.20° vs scene 26.07° is small, but GLB placement
  (signage offsets, frontage dressing in the hero loop) can move
  the *visual* centre more. Fork B therefore requires the
  capture, not the replica, as evidence.
- **R5 — Occlusion masquerading as yaw error.** Trees behind the
  north strip (`blender_scene.py:7521,7561`) may block 37°/26°
  alike; if V3 fails everywhere, that is Fork D evidence
  (geometry slice), not a licence to keep rotating yaw.
- **R6 — Whole-footprint expectations.** Span >54° vs 39.0°
  portrait: demanding whole-composite fit fails every fork
  (reaim R2 :245-250). Reviewers must not reintroduce it via V4 —
  V4 margins apply to the centred feature only.

## Proof bar

1. **Numbers (this doc, executed):** the §three-centres table
   reproduces from records at `726782d` — area θ36.84°/d97.26,
   builder θ26.20°/d97.99, edge θ7.17°/d65.87, Δ(area→builder)
   −10.64°, offsets as tabled (±0.05° rounding). Any drift =
   frame/method bug; stop. (Matches shoelace :211-218 anchor.)
2. **Captures (heavy lane):** `st8_yaw37/26/7.png` at 390×844,
   probe bearing ±0.5° of target, eye = record, surface identity
   logged, 0 console errors, boss V1–V5 + score ≥8/10 recorded
   per passing fork. Baseline `station08.png` @108° retained as
   control (recapture only if GLB changed).
3. **Decision record:** fork letter + filenames + scores written
   before the landing slice; tie-break applied as written (37°
   wins ties). No sign-off from bearings alone.
4. **Landed test:** green under the chosen target only; mutants
   caught by name — polygon-assert at yaw 26° for #8 must fail
   (+10.84°) unless Fork B amendment is in the same slice;
   `builder_theta=26.2` diagnostic present in failure output
   (shoelace proof bar 4e :326-328).
5. **Hygiene:** tolerance unchanged (`≤10°`), #8 not null-
   allowlisted, no `record_xy`/vertex-mean in the bearing path;
   regen diff = #8 fields only.

Skipped (CLOUD/LIGHT): no browser/phone captures, no code/data
edits, no Blender/web runs — protocol design only; all bearings
recomputed from repo records by execution at HEAD `726782d`.
Not checked: whether the shipped GLB on disk still matches
`blender_scene.py` at this HEAD (capture-session surface log
covers it), the 0-rects anomaly's cause in the extractor, and
signage/frontage-unit positions (capture-decided, R2).

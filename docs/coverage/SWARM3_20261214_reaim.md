# SWARM3 — Station re-aim data spec (#10 / #8 / #3 / #9)

Date: 2026-12-14 · Aspect: corrected yaw/eye for photo stations #10, #8, #3 and a
relocation for #9, derived arithmetically from repo records only. Proposal only:
no data, code or geometry edits in this slice (CLOUD/LIGHT).
Inputs: `data/photo_spots.json`, `data/world/buildings.json`,
`data/world/roads.json` (all UTM project metres, EPSG:26916-relative),
`src/rogersville_world/geo.py`, prior lane
`SWARM3_20261214_stations.md` (faults stated there are re-derived below, not
copied). Junction HEAD `93fc92e` (verified `git rev-parse`).

## 0. Verdict: APPLY AS DATA-ONLY SLICE, SUBJECT TO 390×844 CAPTURES

- **#10:** yaw 270°→**117°**, eye unchanged. Town Hall is *behind* the current
  yaw (152.8° off); at 117° its footprint centroid is centred.
- **#8:** yaw 108°→**37°**, eye unchanged. Nearest north-side strip footprint
  centroid bears 36.8° (−71.2° off current yaw). Pre-derived fallback yaw 7°
  (bearing to its closest edge point) if capture at 37° shows no legible front.
- **#3:** yaw-only cannot fix it — the two nearest houses span 56.7° of vertex
  bearings vs a 39.0° portrait frame. Recommended: derived eye move 30 m along
  the Turner Lindsey centreline + yaw **243°** (combined span 34.2°). Fallback
  if houses read too small / drive-oak lost: keep eye, yaw 216°→218°.
- **#9:** relocate onto the US-72 centreline at the foot of the perpendicular
  from the forecourt canopy-proxy centroid (scene 2263.4,−2647.8), yaw **198°**.
  Centreline distance 33.3 m→0 m, so a centreline pass stamps (25 m disc);
  footprint-edge clearance 0.85 m→24.3 m. Three further derived candidates and
  one rejected candidate are tabled in §3.
- Nothing below invents a coordinate: every proposed x/y is either an unchanged
  record, a recorded road vertex, or a perpendicular foot / arc-length point on
  a recorded road segment, with the segment and interpolation shown. Subjects
  with no record (Town Hall entrance door, fuel pumps/pylon, shared drive, big
  oak, strip signage) are flagged **UNKNOWN** — captures, not records, decide
  those, and each such case carries a pre-derived fallback.

## 1. Glossary (6)

| Term | Meaning here |
|---|---|
| Station / eye | One `data/photo_spots.json` record. Compare parks the camera at its scene-frame x/y, eye height 1.65 m (`eye_height_m`, `web/photo_spots.js:115`; imported `web/game.js:19`), heading `player.h = yaw·π/180` (`web/game.js:2811`), FOV 75° vertical (`:2814`). No per-station pitch/FOV/height field exists, so "corrected eye" below means x/y only. |
| Frames | Stations store **scene-frame** x/y (legacy equirect). `buildings.json`/`roads.json` store **UTM project** metres. Convert eyes with `geo.scene_to_utm` (`geo.py:144-147`) before any bearing; never mix frames (see §2 warning). |
| Bearing | Compass bearing θ = `atan2(dx, dy)` in degrees mod 360, dx/dy = target−eye in UTM (east/north). Offset = signed smallest difference to yaw; portrait half-frame is 19.5° (§2), so \|offset\| > 19.5° = out of frame at 390×844. |
| Subject proxy | Building-footprint polygon centroid (shoelace formula, §2) used where the named subject has no record (entrance, signage). A proxy centres the *building*, not the named feature — flagged per station. |
| Stamp disc | `PHOTO_TOUR_RADIUS = 25` m (`web/game.js:1285`): play-mode credit is position-only, no facing check (`:1313`). A station ≤25 m from the driven line stamps even if its subject is behind the compare yaw — which is exactly #10 today. |
| Portrait HFOV | At 390×844 with VFOV 75°: HFOV = 2·atan(tan(37.5°)·390/844) = **39.0°**, half-frame 19.5°. All span checks below use this; landscape fits quoted in the prior lane do not rescue phone portrait. |

## 2. Method (all bearings recomputed 2026-12-14)

```
eye_UTM   = geo.scene_to_utm(station.x, station.y)
centroid  = shoelace: C = Σ(xᵢ+xᵢ₊₁)(xᵢyᵢ₊₁−xᵢ₊₁yᵢ) / 6A ,  A = ½Σ(xᵢyᵢ₊₁−xᵢ₊₁yᵢ)
bearing   = atan2(dx, dy)·180/π mod 360        dx = x_t−x_eye , dy = y_t−y_eye
foot(t)   = a + t(b−a),  t = clamp(((p−a)·(b−a))/|b−a|², 0, 1)   (perpendicular foot)
scene/latlon back-conversion: geo.utm_to_scene(q), geo.utm_unproject(q)
```

**Frame-mixing warning (why this matters at #10).** Eye scene (2294.6,−2539.8)
converts to UTM (2288.72,−2554.17) — a 15.5 m shift. Bearing from the *raw*
scene eye to the UTM Town Hall centroid (2315.11,−2567.72) is
atan2(20.51,−27.92)=143.7°, wrong by 26.5° vs the correct 117.2°. Any hand
re-aim that mixes frames reintroduces the fault class. The §5 tests convert
through `geo` exactly as above.

Cross-checks that pass today and must keep passing: GPS xy≈lat/lon ≤0.26 m at
#3/#8/#9/#10 in scene frame (recomputed: 0.019 / 0.263 / 0.006 / 0.004 m);
no station inside a footprint; yaw↔`face` compass words agree ≤18° (§5 check).

## 3. Per-station correction table

### #10 — Downtown Wheeler St at Town Hall: yaw 270°→117°, eye KEEP

Eye (kept): scene (2294.6,−2539.8), UTM (2288.72,−2554.17). On Wheeler St
centreline (seg24 of `osm/way/7783606`, foot (2288.73,−2554.17), dist 0.02 m,
half-width 4.75 m). Town Hall edge distance 11.25 m; nearest retail
`osm/way/642669449` edge 9.78 m (centroid bearing 71.9°, vertices ≤96.1° —
outside the proposed frame [97.5°,136.5°] but its corner may touch the left
edge; capture check).

Workings — Town Hall `osm/way/454893077`, centroid (2315.11,−2567.72):

```
dx = 2315.11−2288.72 = 26.39     dy = −2567.72+2554.17 = −13.55
dist = √(26.39²+13.55²) = 29.67 m
θ = atan2(26.39, −13.55) = 117.2°     offset vs yaw 270° = −152.8° (behind)
```

| Target point (record-derived) | Bearing | Offset vs proposed 117° | In portrait frame [97.5,136.5]? |
|---|---|---|---|
| Footprint centroid (2315.11,−2567.72) | 117.2° | +0.2° | centred |
| West-facade mid (2299.95,−2562.31) | 125.9° | +8.7° | yes |
| South-edge mid (2319.51,−2583.73) | 133.8° | +16.6° | edge-in |
| North-edge mid (2311.38,−2555.75) | 94.0° | −23.0° | **no** |
| Footprint vertices (8) | 92.6°…142.3° | span 49.7° | whole footprint cannot fit 39.0° |

- **Entrance facade: UNKNOWN.** No door/opening record exists in
  `buildings.json` (footprint + `unknown: roof shape and colours…` only).
  If the entrance is on the west facade, 117° frames it (+8.7°); south facade
  is marginal; north facade is out. Capture decides (§6) — records cannot.
- Proposed record change: `yaw: 270→117`,
  `face: "west along Wheeler" → "south-east at Town Hall and the Wheeler strip"`
  (117° is 18° from SE-centre 135°, inside the ≤22.5° compass-word tolerance),
  `shoot` → drop the west storefront claim now behind the camera:
  `"Town Hall entrance and frontage, lamps, flags, sidewalks"`.
- Pre-derived fallback eye (only if capture fails *and* whole-hall framing is
  required): Wheeler centreline vertex v29, UTM (2289.06,−2532.53) → scene
  (2294.9,−2518.2), lat/lon (34.8255329,−87.2943860): bearing to centroid
  143.5°, vertex span 38.7° ≤39.0°. Not recommended as primary: it abandons
  the current verified eye for a subject (`shoot`) that names the entrance,
  not the whole footprint.

### #8 — US-72 strip, 16060 AL-2: yaw 108°→37°, eye KEEP

Eye (kept): scene (2081.0,−2598.0), UTM (2074.74,−2611.91). US-72
(`osm/way/7778439`, width 17.0 m) seg46 foot (2077.02,−2604.95), centreline
dist 7.32 m ≤ half-width 8.5 m (south edge lane, stamps from centreline).

Workings — north side = centroid north of its nearest US-72 segment foot.
Nearest north footprint by edge distance: `osm/way/642669329` (retail,
unnamed), centroid (2133.06,−2534.08):

```
dx = 58.32   dy = 77.83   dist = 97.26 m   θ = atan2(58.32, 77.83) = 36.8°
offset vs yaw 108° = −71.2°  →  out of portrait frame [88.5°,127.5°] today
next north by edge: osm/way/646104363 edge 100.8 m, θ=317.3° (no NE frame contains both)
nearest south footprint: osm/way/642668741 edge 34.1 m, centroid θ=206.3° (behind-left)
```

| Target | Bearing | Offset vs proposed 37° | Note |
|---|---|---|---|
| `642669329` centroid (2133.06,−2534.08) | 36.8° | −0.2° | primary proxy for "north strip fronts" |
| `642669329` closest edge pt (2082.96,−2546.56) | 7.2° | −29.8° | pre-derived fallback yaw = 7° |
| `642669329` vertices | 12.9°…67.3° (+324.9°,332.9° W lobe) | span >54° | whole composite footprint cannot fit |

Caveats (honest): `642669329` is one long composite footprint
(x 2023.62…2206.73, ≈183 m) — its centroid is an arithmetic centre of a
frontage row, not a surveyed frontage point; signage positions are **UNKNOWN**
(no sign records per building). Proposed change: `yaw: 108→37`,
`face: "east along the strip" → "north-east at the north strip fronts"`
(37° is 8° from NE-centre 45°), `shoot` unchanged. Rejected alternative —
keep 108° and rewrite `shoot` to south fronts: nearest south centroids bear
206.3°/161.6°/255.7°, i.e. behind/outside any east frame; weaker than the
north re-aim. Rejected eye move: centreline foot eye scene (2083.3,−2591.1)
gives θ=38.3° to the same centroid (+1.5° only) — not worth moving a
stamp-valid, on-carriageway eye.

### #3 — Turner Lindsey 1295 at Coleman Drive: eye move −30 m arc + yaw 243° (recommended)

Eye today: scene (26.1,−629.6), UTM (24.11,−631.51), TL centreline dist
1.26 m (half-width 3.1 m). Nearest footprint centroids (all `kind:yes`,
`name:None` — which pair is "the white and grey houses" is **UNKNOWN** from
records; the shared concrete drive and big oak have no records either):

| Building | Centroid (UTM) | dx, dy from eye | dist | Bearing | Offset vs yaw 216° | Vertex bearings |
|---|---|---|---|---|---|---|
| `osm/way/648214464` | (10.93,−668.65) | −13.18, −37.14 | 39.41 m | 199.5° | −16.5° (edge-in) | 188.9°…212.7° |
| `osm/way/648214463` | (−21.92,−663.17) | −46.03, −31.66 | 55.87 m | 235.5° | +19.5° (on edge) | 225.4°…245.6° |
| `osm/way/648214477` | (−14.56,−686.56) | −38.67, −55.05 | 67.28 m | 215.1° | −0.9° | 206.2°…223.9° |

Combined vertex span of the nearest pair: 188.9°…245.6° = **56.7° > 39.0°** —
no yaw at this eye fits both houses whole in portrait (any yaw leaves ≥17.7°
outside). Angular bisector of the pair centroids is (199.5+235.5)/2 = 217.5°.

Derived eye move (along the recorded TL centreline, `osm/way/7774667`):
nearest foot on seg239 a=(27.16,−633.65)→b=(22.44,−632.36) at t=0.717,
foot (23.77,−632.72), cumulative arc 1145.2 m. Moving −30 m of arc
(east-south-east, decreasing arc) lands on seg233 at t=0.58:
UTM (52.71,−640.63) → **scene (54.7,−638.6), lat/lon (34.8425316,−87.3189072)**
(straight-line move from today's UTM eye: 30.0 m; centreline dist 0 by
construction). From there: `648214464` θ=236.2°, d=50.3 m, vertices
225.5°…246.3°; `648214463` θ=253.2°, d=78.0 m, vertices 246.4°…259.7°;
combined span 225.5°…259.7° = **34.2° ≤ 39.0°**. Proposed yaw = span centre
(225.5+259.7)/2 = 242.6° → **243°**, frame [223.5°,262.5°] (vertex margins
≈2°/3°; centroid margins 32%/24% of width). `face` 216° text "south-west…"
→ "west-south-west at the 1295 houses and shared drive" (243° is 4.5° from
WSW-centre 247.5°).

Rejected/smaller options, pre-derived: −20 m arc eye (UTM (43.07,−637.99),
scene (45.1,−636.0)): centroid bearings 226.3°/248.8° (sep 22.5°) but vertex
span 214.6°…256.3° = 41.7° still >39.0° — acceptable only if whole-house fit
is waived. **Fallback if capture shows houses too small/too far or the
drive/oak lost:** keep today's eye, yaw 216°→**218°** (bisector 217.5°),
`face` unchanged ("south-west…", 7° from centre). Risk flagged: Coleman
junction proximity to the moved eye was not derived here — capture must
confirm the junction/drive context still reads; the station *name* may need
boss approval to keep.

### #9 — US-72 fuel forecourt: relocate to US-72 centreline, yaw 198°

Today: scene (2255.0,−2680.0), UTM (2248.67,−2694.66). US-72 seg6
a=(2259.68,−2663.18)→b=(2255.03,−2661.68): foot (2258.90,−2662.93), t=0.167,
dist **33.34 m** (half-width 8.5 m; stamp disc 25 m → centreline pass misses
by 8.3 m). Eye is **0.85 m** from footprint `osm/way/642668745` (kind `roof`,
quad x 2226.65…2270.27, y −2698.69…−2680.31; centroid (2248.46,−2689.50)).
That footprint is used below as the **canopy proxy** — it is a roof-shaped
quad north of the `Shell` store building (`642668746`, centroid
(2243.87,−2716.75)); whether the built canopy/pumps/pylon match it is
**UNKNOWN** (no pump/canopy records; hero geometry is hand-placed — §4 R3).
From today's eye the canopy-proxy centroid bears
atan2(−0.20, +5.16) = **357.8°** — behind yaw 180° by 177.8°. What yaw 180°
actually frames today is the Shell building (θ=192.3°) and forecourt south.

Candidates (all on/near the centreline segment above; stamp reach = dist to
centreline line-drive ≤25 m):

| # | Derivation | UTM → scene, lat/lon | θ→canopy centroid | dist→canopy C / edge | Centreline dist | Stamp? |
|---|---|---|---|---|---|---|
| **B ★** | foot of canopy-proxy centroid on seg6, t=0.531 | (2257.21,−2662.38) → (2263.4,−2647.8), (34.8243612,−87.2947302) | 197.9° (= seg bearing 287.9°−90°) | 28.5 m / 24.31 m | 0 m | ✓ pass = 0 m |
| A | foot of today's eye on seg6, t=0.167 | (2258.90,−2662.93) → (2265.1,−2648.3), (34.8243563,−87.2947117) | 201.4° | 28.5 m / 24.19 m | 0 m | ✓ |
| C | B + 8.5 m south offset, perp (−0.307,−0.952)·8.5 (carriageway south edge) | (2254.60,−2670.47) → (2260.9,−2655.9), (34.8242881,−87.2947584) | 197.9° | 20.0 m / 15.83 m | 8.5 m | ✓ pass = 8.5 m |
| V6 | recorded seg6 vertex a (no interpolation) | (2259.68,−2663.18) → (2265.9,−2648.6), (34.8243540,−87.2947031) | 203.1° | 28.6 m / — | 0 m | ✓ |
| ✗ | B + 20 m offset | (2251.07,−2681.42) → (2257.4,−2666.8) | 197.9° | 8.5 m / 4.36 m | 20 m | ✓ but canopy edge 4.4 m — near-clip/blind, **rejected** |

Recommended **B, yaw 198°**, `face: "south into the forecourt" →
"south-south-west across US-72 at the fuel canopy"` (198° is 4.5° from
SSW-centre 202.5°), `shoot` unchanged. Honest limits: canopy-proxy vertex
bearings from B span 155.2°…237.9° (82.7°) — the whole 44 m canopy cannot fit
portrait from 28.5 m; the *centre* (pumps, positions **UNKNOWN**) is what
centres. Shell centroid from B: θ=193.8°, d=56.0 m (in frame, behind canopy).
Parked sedan hard-coded at scene (2252,−2682) (`web/game.js`, UTM
(2245.66,−2696.66)) bears 198.6° at 36.2 m from B — dead centre-frame beyond
the canopy; capture must check it does not mask the pumps (no record-derived
fix; moving the sedan is a code/geometry slice, out of scope).

### Correction summary (the data-JSON diff this spec authorises)

| # | x, y (scene) | lat, lon | yaw | face text |
|---|---|---|---|---|
| 3 ★ | 26.1,−629.6 → **54.7,−638.6** | → **34.8425316,−87.3189072** | 216→**243** | "west-south-west at the 1295 houses and shared drive" |
| 3 fallback | keep eye | keep | →218 | unchanged |
| 8 | keep (2081.0,−2598.0) | keep | 108→**37** (fallback 7) | "north-east at the north strip fronts" |
| 9 ★ B | 2255.0,−2680.0 → **2263.4,−2647.8** | → **34.8243612,−87.2947302** | 180→**198** | "south-south-west across US-72 at the fuel canopy" |
| 10 | keep (2294.6,−2539.8) | keep | 270→**117** | "south-east at Town Hall and the Wheeler strip" |

Eye height stays 1.65 m at all stations (global field; per-station height
would be a code slice). #10/#8 eye x/y/lat/lon are untouched — their faults
are yaw-only, and their GPS/on-road/clearance checks already pass (§5).

## 4. Top risks

- **R1 — Named features have no records (entrance, pumps, signage, drive,
  oak).** Every re-aim above centres a footprint centroid/edge proxy. If the
  Town Hall entrance is on its north facade (θ=94.0°, out of the 117° frame),
  #10 still fails its first `shoot` item; if pumps sit under the canopy's east
  end, #9's centred canopy misses them. Mitigation is the §6 capture bar plus
  the pre-derived fallbacks — not more arithmetic.
- **R2 — Portrait span > HFOV is structural, not a yaw bug.** Whole subjects
  exceed 39.0° at #10 (49.7°), #8 (composite >54°) and #9 canopy (82.7° from
  B). Centring the named feature is the correct data-only move; demanding
  whole-footprint fit would force eye moves of 40–80 m that change station
  identity (candidates tabled, rejected as primary). Proofs in §6 are written
  against centres/features, not whole footprints, for exactly this reason.
- **R3 — Built geometry ≠ records.** Hero sets (forecourt, strip fronts, TL
  houses) are hand-placed scene constants; footprints here are OSM/UTM.
  Rebuild drift or a 1–2 m hero offset can shift bearings/occlusions with no
  record change (prior lane R4). #9's 0.85 m clearance today is the extreme
  case; post-move B clearance (24.3 m to the proxy footprint) removes the
  near-clip class, but pump/sedan occlusion remains capture-only.
- **R4 — Frame mixing on re-entry.** Scene↔UTM shift is 15.5 m at downtown
  (#10), 8.0 m at #8, 2.7 m at #3 — a future hand edit that copies a UTM
  building coordinate next to a scene station coordinate reintroduces a
  ~26° bearing error at #10 and a ~15 m GPS error. §5 codifies the conversion.
- **R5 — Stamp honesty ≠ framing.** The 25 m disc has no facing check: today
  #10 stamps with its subject behind the camera. Post-fix stamp behaviour is
  unchanged and correct (all four stations ≤8.5 m from their road centreline);
  do not "fix" stamp credit in this data slice — framing is verified by
  capture, credit by drive-by (§6).

## 5. Validation test spec (codified station checks beyond ranges)

Spec only — implementation is a later code slice (§6 step 4). Existing
range checks stay (`tests/test_world_data.py:91-101`: count, yaw∈[0,359],
lat/lon box, eye∈[1.0,2.0], non-empty text). Add, in the same file, using
`geo` conversions and record-derived subject ids (ids hardcoded, angles
recomputed — never hardcode expected degrees):

| Check | Rule (tolerance rationale) | Today | Post-fix |
|---|---|---|---|
| `test_photo_spots_xy_matches_gps` | ≤1.0 m in scene frame (`latlon_to_meters`) and after `scene_to_utm` vs `utm_project`. 1.0 m ≫ observed ≤0.26 m, ≪ historical 94 m error (`0f6b000`) | PASS all | PASS |
| `test_photo_spots_on_carriageway` | scene→UTM eye to nearest `roads.json` segment ≤ `width_m/2 + 2.0` m | **FAIL #9** (33.34 > 10.5) | PASS (B: 0 m) |
| `test_photo_spots_clear_of_footprints` | edge dist ≥2.0 m to every `buildings.json` footprint; station not inside any polygon | **FAIL #9** (0.85 m) | PASS (B: 24.31 m) |
| `test_photo_spots_stamp_reachable` | eye to nearest centreline ≤25 m (mirror `PHOTO_TOUR_RADIUS`, `game.js:1285`) | **FAIL #9** (33.34) | PASS all four (0 / 7.32 / 0 / 0.02 m) |
| `test_station_yaw_faces_subject` | recompute bearing eye→subject centroid from ids `{#10: 454893077, #8: 642669329, #9: 642668745}` (+ #3 pair bisector `648214464`/`648214463`); assert \|offset\| ≤10° | **FAIL #10** (152.8°) **#8** (71.2°) **#9** (177.8°) | PASS (≤0.2° / ≤5° by construction) |
| `test_station_yaw_matches_face_word` | parse first compass word of `face` (N, NE, E, SE, S, SSW, SW, WSW, … 16-wind map), centre-degree diff ≤22.5° | PASS all (≤18°) | PASS (new texts: 18°/8°/4.5°/4.5°) |
| `test_station_span_is_portrait_possible` (soft/allowlist) | subject vertex-bearing span ≤39.0°+2° tolerance, *except* allowlisted centre-only subjects {#10 footprint, #8 composite, #9 canopy} where only the centre check above is hard | FAIL-hard at #3 (56.7°) | PASS at #3 post-move (34.2°); allowlist entries documented with spans 49.7°/>54°/82.7° |
| `test_photo_spots_js_in_sync` | parse `web/photo_spots.js` `PHOTO_SPOTS` and assert equality with `data/photo_spots.json` stations (fields + values) | PASS today | guards hand-edits to either file |

Expected red today: carriageway, clearance, stamp and subject checks fail at
exactly #9/#10/#8 as tabled — a test that passes pre-fix would be vacuous.

## 6. Slice order and proof bar

**Slice order (data JSON → regen → captures → tests):**

1. **Data** — edit only the fields in the §3 summary table in
   `data/photo_spots.json` (#3 eye+yaw+face, #8 yaw+face, #9 B
   x/y/lat/lon/yaw+face, #10 yaw+face+shoot). No other station touched.
2. **Regen** — `python scripts/export_web_town.py` regenerates
   `web/photo_spots.js` from the JSON (do not hand-edit the JS;
   `photo_spots.js:1-2`). Diff must be station-fields-only in the JS and
   limited to the JSON fields above; run `python -m pytest tests -q`
   (existing suites must stay green).
3. **Captures at 390×844** (proof bar below) — decide the pre-derived
   fallbacks with *no new invention*: #8 yaw 37°→7° if no legible front;
   #3 moved-eye→fallback yaw 218° at old eye if houses/drive read wrong;
   #10 whole-hall v29 eye only if entrance is confirmed but illegible at 117°.
   A fallback loops back to step 1 with the already-derived numbers.
4. **Code (separate approval)** — implement the §5 tests. No `game.js`,
   geometry, `.blend` or GLB change is part of this spec at any step.

**Proof bar — 390×844 portrait captures at the corrected stations**
(phone Safari; desktop supporting only; zero console errors, HUD clean):

1. Advance through all 10 compare stations at 390×844; `#cmp-info` readable
   at #3/#8/#9/#10 with the new yaw/`face` text.
2. **#10:** Town Hall entrance/frontage visibly in frame, centroid-bearing
   subject within ±10° of frame centre, ≥10% width margin on the centred
   feature; no near-clip wall (nearest edge 9.78 m, already safe).
3. **#8:** at yaw 37°, a recognisable north strip frontage/signage in frame
   (not blank lot/sky); if not, exercise fallback yaw 7° and re-capture —
   record which yaw the *built* fronts support.
4. **#3:** both houses fully inside portrait width, each centroid ≥10% width
   from either edge (predicted 32%/24% at yaw 243°); shared drive/oak
   identified in frame or fallback triggered and recorded.
5. **#9:** canopy centre in frame at yaw 198°, pumps visible (not masked by
   the centre-frame sedan at 198.6°), no near-clip frame (proxy edge 24.3 m).
6. **Stamp honesty:** drive (not teleport) each centreline past #3/#8/#9/#10:
   all stamp (post-fix #9 from the centreline itself, 0 m ≤25 m). Record #9
   baseline pre-fix miss (33.34 m >25 m) as evidence if baseline captured.
7. **Diff hygiene:** JSON↔JS diff confirms data-only; existing
   `test_world_data.py` green; §5 red/green expectations match §5 table
   when step 4 lands.

Skipped (CLOUD/LIGHT): no browser/device run, no code/data edits — all
numbers above are computed from repo records with workings shown; every
feature without a record (entrance door, pumps/pylon, signage, drive, oak,
house colours) is marked UNKNOWN and assigned to the §6 capture bar rather
than asserted. Risk: `web/game.js` line numbers drift — re-grep
`PHOTO_TOUR_RADIUS`, `compareSpot` before acting on §5/§6.

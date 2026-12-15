# SWARM3 — subject_ref Bearing Assert Implementation Spec

Date: 2026-12-14 · Aspect: python test asserting `yaw` faces the
`subject_ref` footprint (≤10°), **separate** from the `face_word` token
test. Design only — diff snippets below are **NOT applied** (CLOUD/LIGHT:
no code/data/browser edits).
Inputs: `data/photo_spots.json`, `data/world/buildings.json`,
`src/rogersville_world/geo.py`, `tests/test_world_data.py`, prior lanes
`SWARM3_20261214_stationdata.md` (ids/nulls), `SWARM3_20261214_faceword.md`
(token law), `SWARM3_20261214_reaim.md` (§3 yaws/eyes, §5 test table).
Junction HEAD verified: brief said `93fc92e`; actual HEAD is `726782d`
(`93fc92e` is 3 commits back). `git diff 93fc92e..HEAD` over
`photo_spots.json` / `buildings.json` / `test_world_data.py` is **empty**
(only `web/game.js` changed) — every number below is identical at both
commits. All bearings recomputed 2026-12-14 by execution from records
(scratch script, not shipped): eye `geo.scene_to_utm(x,y)` (`geo.py:144`),
shoelace polygon centroid of `records[].geom`, `θ=atan2(dx,dy)` mod 360.

## Verdict: CENTROID/BISECTOR, ≤10°, OWN ASSERT — REJECT closest-edge & per-member pair tests

- One rule for all 6 non-null stations: test point = footprint
  **centroid** (single) or **circular-mean bisector of member centroids**
  (pairs #2/#3). Assert `|wrap180(θ − yaw)| ≤ 10°`. Uniformity is the
  point: no per-station mode field, no test-side id/angle tables — ids
  come from the station record, angles recomputed, tolerance only
  hardcoded number.
- **Closest-edge point is rejected as the assert target everywhere**
  (it is retained as a failure-message diagnostic only). Decisive
  evidence: at #10 post-reaim yaw 117 centroid passes (+0.2°) while the
  closest-edge point (NW corner) fails (−18.8°); at #8 centroid passes
  at yaw 37 (−0.2°) while closest-edge fails (−29.8°), and vice-versa at
  fallback yaw 7°. Edge point tracks the *nearest corner*, not the
  building/feature centre — centring it off-centres the subject.
- **Pair members are never asserted individually.** #2 members sit at
  +12.8°/−13.0° and #3 post-move at −6.9°/+10.2° vs yaw; only the
  bisector is centred. A per-member ≤10° test would fail both pairs
  legitimately (stationdata R6).
- **Separate from `face_word` by construction:** this test never
  references the token, token centres, or `face` prose. Token test
  (faceword lane: `face_word == derived_token(yaw)`, ≤11.75°) proves
  yaw was *recorded* honestly; this test proves yaw *faces the subject*.
  No token↔subject assert (only transitively implied, ≤21.75°, weaker).
- Red-by-design today at #8/#9/#10; green only after the reaim data
  slice + stationdata slice land. A green pre-reaim run would be vacuous.

## Glossary (6)

| Term | Meaning here |
|---|---|
| `subject_ref` | Station field (stationdata lane): footprint id string, 2-id list (joint subject), or `null`. 6 stations carry ids (#2,#3 pairs; #4,#8,#9,#10 singles), 4 null. Ids only — no coordinates copied. |
| Test point | The point whose bearing is asserted: single footprint shoelace centroid, or circular mean of member centroid bearings for a pair. Always a *building* centre — where the named feature (entrance, pumps, signage, shed) has no record it is a **proxy**, centred ≠ feature framed. |
| Bearing / offset | `θ=atan2(dx,dy)` from UTM eye to test point (dx east, dy north); signed offset `wrap180(θ−yaw) ∈ (−180,180]`. Assert `|offset| ≤ 10°`. |
| Closest-edge point | Nearest point on the footprint polygon to the eye (perpendicular foot per edge). Diagnostic + clearance/fallback derivation only; **not** an assert target (§Per-station choice). |
| Null allowlist | Test-side `{slug: reason}` dict for `subject_ref:null` stations. Equality-checked against the derived null set every run — shrinks only on record/capture evidence, never grows silently. |
| Separate assert | Independence from `face_word`: token mutation fails only the token test; a same-sector yaw rotation fails only this test (witnesses in §Proof bar). |

## Current station/subject audit (evidence @726782d = @93fc92e for these files)

| Surface | Finding |
|---|---|
| `data/photo_spots.json:7-16` | 10 stations, exactly 9 keys `{n,name,x,y,lat,lon,yaw,face,shoot}`; schema 1. `git grep subject_ref -- data src tests web scripts`: **zero hits** — no field, no consumer, no test today. |
| `tests/test_world_data.py:91-101` | Range-only photo test (count, unique `n`, yaw∈[0,359], lat/lon box, non-empty `face`/`shoot`, eye height). No subject/bearing/token semantics. Helpers available: `_json()` (`:13`), `WORLD=DATA/"world"` (`:10`), `geo` imported (`:6`); frame-conversion test at `:104-115` already exercises `geo.scene_to_utm`. |
| Buildings source file | **`data/world/buildings.json`** (not root `town.json`, not web exports): `{crs:"EPSG:26916", records[2557]}`. All 8 stationdata ids verified present **exactly once** (2557 records, 2557 unique ids, no dupes): `648214474,648214478` (#2), `648214464,648214463` (#3), `648214467` (#4), `642669329` (#8), `642668745` (#9, kind `roof`), `454893077` (#10, "Rogersville Town Hall", conf `measured`). `geom` = closed `[x,y]` ring in project-UTM metres. |
| Frames | Stations store scene-frame x/y; buildings store project-UTM. Eye **must** go through `geo.scene_to_utm`. Frame-mix witness (reaim §2, re-verified): raw scene eye→Town Hall centroid gives θ143.7°, i.e. **26.5° wrong** vs correct 117.2° — this exact bug class is why the snippet calls `geo` and nothing else. |
| `web/game.js` | Reads `spot.yaw` only for heading (`:2828`, `:6622`); stamp is position-only 25 m disc (`:1285,:1313`). `subject_ref`/`face_word` unread — the test is records-only, zero behaviour change. |
| Null stations (nearest evidence) | #1 nearest centroid 71 m at θ125.0° (+125.0° vs yaw 0); #5 nearest 201 m at θ77.8° (+159.8° vs 278, behind); #6 nearest 60 m behind (θ262.1°), nearest east-ish `648214469` 67 m θ133.1° (**+43.1°**, out of portrait); #7 nearest 30 m behind-left (θ28.3°), southern houses +50.8°/+38.0° out. None is a plausible in-frame subject → null is honest, nearest-building fill would manufacture one. |

## Per-station expected bearings (computed from records)

Post-reaim column = reaim §3 targets (#3 moved eye scene 54.7,−638.6
yaw 243; #8 yaw 37; #9 eye B scene 2263.4,−2647.8 yaw 198; #10 yaw 117).
Offsets signed `θ−yaw`. These are **evidence values for review, not
constants to hardcode in the test** (reaim §5: recompute, never hardcode
degrees).

| # | ids (kind) | Eye → centroid dist | θ centroid (today yaw → offset) | θ post-reaim (→ offset) | θ closest-edge post (→ offset) | Assert verdict |
|---|---|---|---|---|---|---|
| 2 | `648214474`+`648214478` (yes/yes) | 36.2 / 37.3 m | members 226.8° (+12.8) / 201.0° (−13.0); **bisector 213.9° (−0.1)** @214 | same (unchanged) | edge-bisector 206.5° (−7.5) | PASS today & post (bisector only) |
| 3 | `648214464`+`648214463` (yes/yes) | today 39.4/55.9 m; post 50.3/78.0 m | members 199.5° (−16.5) / 235.5° (+19.5); **bisector 217.5° (+1.5)** @216 | members 236.1° (−6.9) / 253.2° (+10.2); **bisector 244.7° (+1.7)** @243 | edge-bisector 245.3° (+2.3) | PASS (bisector) today & post — see R3 vacuity note |
| 4 | `648214467` (yes) | 30.5 m | **200.3° (+0.3)** @200 | same | 203.7° (+3.7) | PASS |
| 8 | `642669329` (retail, 183×51 m composite) | 97.3 m | **36.8° (−71.2)** @108 | **36.8° (−0.2)** @37 | 7.2° (−29.8) @37; +0.2 @fallback 7 | FAIL today → PASS post (primary); fallback needs spec amendment (R2) |
| 9 | `642668745` (roof = canopy proxy) | today 5.2 m; post-B 28.5 m | **357.8° (+177.8)** @180 (eye 0.85 m from edge) | **197.8° (−0.2)** @198 | 194.0° (−4.0) | FAIL today → PASS post |
| 10 | `454893077` (Town Hall, measured) | 29.7 m | **117.2° (−152.8)** @270 | **117.2° (+0.2)** @117 | 98.2° (−18.8) | FAIL today → PASS post |

Null (allowlist, no bearing asserted): #1 `turner-lindsey-south-end`,
#5 `turner-lindsey-mid-south-bend`, #6 `turner-lindsey-east-cluster`,
#7 `turner-lindsey-north-settlement` (slugs per stationdata lane; the
test keys the allowlist by slug, landing after the slug slice — see
§Slice order).

### Centroid vs closest-edge choice, per station

Uniform answer — **centroid/bisector for the assert at all 6**; the
per-station delta (`θ_centroid − θ_edge`, post-reaim) is why no
exception is safe:

| # | Δ C−E (post) | Why centroid is the test point |
|---|---|---|
| 2 | bisector Δ −7.4° (213.9 vs 206.5) | Edge-bisector also "passes" but points between near corners, not house+garage centres; centroid bisector is the joint-subject centre `shoot` names. |
| 3 | Δ −0.6° (244.7 vs 245.3) | Immaterial post-move — uniformity costs nothing here; today Δ +5.5° and vertex span 56.7° (separate span check, R3). |
| 4 | Δ −3.4° (200.3 vs 203.7) | Both pass; centroid is the shed-proxy centre, edge point is its nearest wall. |
| 8 | **Δ +29.6°** (36.8 vs 7.2) | Load-bearing fork. Centroid = arithmetic centre of the 183 m composite row (primary reaim); edge point = west-end near corner, source of fallback yaw 7°. Picking edge silently re-aims the station at the row end. |
| 9 | Δ +3.8° (197.8 vs 194.0) | Both pass post-B; centroid proxies the under-canopy pump centre (UNKNOWN position), edge point is the canopy's near corner. |
| 10 | **Δ +19.0°** (117.2 vs 98.2) | Load-bearing. Edge point is the NW corner (11.2 m away); centroid centres the hall. Entrance facade remains UNKNOWN (west mid +8.7° if west-facing — capture decides, records cannot). |

Closest-edge retains exactly two legitimate jobs, both outside this
assert: (a) the reaim clearance check (eye ≥2 m from every footprint —
#9 today fails at 0.85 m), and (b) a labelled diagnostic inside this
test's failure message, so a #8-fallback review sees both bearings at
once without the test offering two ways to pass.

## Assert implementation spec (proposal — NOT applied)

New test in `tests/test_world_data.py` beside the existing photo test
(`:91-101`), reusing `_json`, `WORLD`, `geo`. Reads ids from
`data/photo_spots.json`, geometry from `data/world/buildings.json`.
Hardcoded in test: only tolerance (10°) and the null allowlist
(slug→reason). Everything else recomputed so a rebuilt footprint moves
θ and fails loudly rather than passing against a stale constant.

```python
BEARING_TOL_DEG = 10.0
NULL_SUBJECT_ALLOWLIST = {  # slug -> UNKNOWN reason (stationdata lane)
    "turner-lindsey-south-end": "church/first houses: no in-frame footprint record",
    "turner-lindsey-mid-south-bend": "shoot is ditch/poles/canopy; nearest footprint 201 m behind",
    "turner-lindsey-east-cluster": "nearest east-ish footprint +43.1 deg out; 323 house unverified",
    "turner-lindsey-north-settlement": "subject is terminus/junction; southern houses out of frame",
}

def _centroid(pts):
    pts = pts[:-1] if len(pts) > 1 and pts[0] == pts[-1] else pts  # drop closing dup
    a = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        cr = x1 * y2 - x2 * y1
        a += cr; cx += (x1 + x2) * cr; cy += (y1 + y2) * cr
    if abs(a) < 1e-9:  # degenerate ring: vertex mean, never crash the suite
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return (cx / (3 * a), cy / (3 * a))  # 6A with A = a/2

def _wrap180(d): return (d + 180.0) % 360.0 - 180.0

def _bearing(eye, pt): return math.degrees(math.atan2(pt[0] - eye[0], pt[1] - eye[1])) % 360.0

def test_station_yaw_faces_subject_ref():
    stations = _json(DATA / "photo_spots.json")["stations"]
    records = _json(WORLD / "buildings.json")["records"]
    ids_all = [r["id"] for r in records]
    assert len(ids_all) == len(set(ids_all)), "buildings.json duplicate record ids"
    buildings = {r["id"]: r for r in records}

    nulls = {s["slug"] for s in stations if s["subject_ref"] is None}
    assert nulls == set(NULL_SUBJECT_ALLOWLIST), (
        f"null-subject slugs {sorted(nulls)} != allowlist {sorted(NULL_SUBJECT_ALLOWLIST)}; "
        "add/remove with a stated UNKNOWN reason - never null silently")
    assert all(r.strip() for r in NULL_SUBJECT_ALLOWLIST.values()), "allowlist reasons required"

    for s in stations:
        if s["subject_ref"] is None:
            continue  # allowlisted above; bearing skipped ONLY here
        refs = [s["subject_ref"]] if isinstance(s["subject_ref"], str) else list(s["subject_ref"])
        assert refs and len(refs) == len(set(refs)), f"#{s['n']} {s['slug']}: bad subject_ref {refs!r}"
        eye = geo.scene_to_utm(s["x"], s["y"])  # scene frame -> UTM; never mix raw frames
        thetas, diag = [], []
        for ref in refs:
            assert ref in buildings, (
                f"#{s['n']} {s['slug']}: subject_ref {ref!r} not in data/world/buildings.json "
                f"({len(buildings)} records) - footprint dropped/merged? do not repoint silently")
            pts = [tuple(p[:2]) for p in buildings[ref]["geom"]]
            c = _centroid(pts)
            thetas.append(_bearing(eye, c))
            diag.append(f"{ref} theta={thetas[-1]:.1f} "
                        f"d={math.hypot(c[0]-eye[0], c[1]-eye[1]):.1f}m")
        if len(thetas) == 1:
            theta = thetas[0]
        else:  # pair bisector: circular mean (wrap-safe), NOT arithmetic
            theta = math.degrees(math.atan2(
                sum(math.sin(math.radians(t)) for t in thetas),
                sum(math.cos(math.radians(t)) for t in thetas))) % 360.0
        offset = _wrap180(theta - s["yaw"])
        assert abs(offset) <= BEARING_TOL_DEG, (
            f"#{s['n']} {s['slug']}: yaw={s['yaw']} vs subject_ref bearing theta={theta:.1f} "
            f"offset={offset:+.1f}deg exceeds {BEARING_TOL_DEG}deg "
            f"[eye UTM {eye[0]:.1f},{eye[1]:.1f}; {'; '.join(diag)}; "
            f"closest-edge bearings are diagnostic only, never the assert]")
```

Notes for the implementer:

- `s["subject_ref"]` / `s["slug"]` KeyErrors pre-slice are acceptable
  loud failures (the test lands *with* its data slices, §Slice order),
  but a friendlier guard is fine provided it names the missing key/station.
- Needs `import math` at module top. No new files, no exporter change
  for the test itself (exporter shape guard is the stationdata lane's).
- Do not add: token input, per-member asserts, expected-degree table,
  distance assert (clearance is reaim's separate edge-distance check),
  or a mode field (`centroid|edge`) in the data.

### Failure messages (exact shapes, values from today's records)

| Trigger | Message proves test read the record, e.g. |
|---|---|
| Bearing fail (#10 today) | `#10 downtown-wheeler-town-hall: yaw=270 vs subject_ref bearing theta=117.2 offset=-152.8deg exceeds 10.0deg [eye UTM 2288.7,-2554.2; osm/way/454893077 theta=117.2 d=29.7m; …]` |
| Id dropped from rebuild | `#10 …: subject_ref 'osm/way/454893077' not in data/world/buildings.json (2557 records) - footprint dropped/merged? do not repoint silently` |
| Un-allowlisted null | `null-subject slugs […] != allowlist […]` showing the symmetric difference (set-equality assert fires before any bearing skip). |
| Pair bisector fail (mutant) | member thetas + distances both listed, `theta=` = bisector — reviewer sees *which* member drifting caused it without the test asserting on members. |

## Reaim interplay

- **#10 (load-bearing example):** yaw 270→117 centres the Town Hall
  centroid (θ117.2, offset +0.2°). Simultaneously the faceword lane
  derives token `ESE` (centre 112.5°, diff 4.5°) — **not** stationdata's
  example `SE` (18.0°, fails the token test). All three truths coexist
  without contradiction: bearing PASS (+0.2°), token PASS (ESE),
  prose `face:"south-east…"` display-only and unparsed. This station
  alone justifies keeping the asserts separate: merging them (token↔
  subject or prose parsing) reintroduces the SE/ESE dispute.
- **#8:** primary yaw 37 → centroid PASS; capture fallback yaw 7 →
  centroid FAIL (+29.8°) while closest-edge θ7.2 is centred. The
  failure message must surface the edge bearing as diagnostic so the
  reviewer activates the fallback *spec amendment* (R2) consciously.
- **#3:** post-move eye + yaw 243 → bisector PASS (+1.7°); fallback
  (old eye, yaw 218) → bisector 217.5° offset −0.5° also PASS. Bearing
  cannot choose between them — the span/capture evidence does (today's
  vertex span 56.7° > 39.0° portrait; post-move 34.2°).
- **#9:** eye-B move is what makes the assert meaningful (today's eye
  sits 0.85 m from the proxy edge, θ357.8° is a near-degenerate bearing
  from inside the footprint's doorstep).
- Any reaim commit changing `yaw`/eye without touching `subject_ref`
  re-runs this test red if it stops facing the proxy — intended.

## Top risks

- **R1 — Proxy ≠ named feature (the standing limit).** 5 of 6 assert a
  footprint proxy, not the `shoot` feature: #10 entrance (west facade
  +8.7° in / north −23.0° out — UNKNOWN door), #9 pumps/pylon under/near
  the canopy quad, #8 signage along a 183 m row, #4 shed mapping, #2/#3
  house-vs-garage / white-vs-grey identity, shared drive + oak. Green
  bearing ⇒ building centred, never `shoot` satisfied. Captures remain
  the proof; this test's claim must never be quoted wider.
- **R2 — #8 centroid/edge fork.** If the 390×844 capture at yaw 37
  shows no legible front and fallback yaw 7 is exercised, this test
  goes red (+29.8°) *by design*. Correct response: explicit spec
  amendment recording capture evidence + new test point for #8 (or a
  segmented footprint id if one ever exists). Forbidden responses:
  loosening tolerance to ±30°, switching all stations to closest-edge
  (breaks #10), or exempting #8 via the null allowlist.
- **R3 — Pair-bisector vacuity.** Bisector passes today at #3 (+1.5°)
  while the pair's vertex span (56.7°) cannot fit portrait, and passes
  at #2 with members ±13° out. The bearing assert alone would call both
  "facing" — true for centres, false for whole-subject framing. The
  companion span check (reaim §5, soft-allowlisted for #8/#9/#10
  centre-only subjects) is a separate slice; do not silently widen this
  assert to cover it (per-member ≤10° fails legit pairs, R6/stationdata).
- **R4 — 10° tolerance vs 19.5° portrait half-frame.** A pass at +10°
  with a large footprint still clips (#10 span 49.7°, #9 canopy 82.7°,
  #8 >54°). This assert certifies *centring of the test point*, nothing
  about whole-footprint fit or ≥10% margins — those stay capture/span.
- **R5 — Id stability.** OSM ids survive only as long as
  `buildings.json` rebuilds keep them; a merge/drop must fail resolve
  loudly (designed). Reviewers must resist "fixing" red by nearest-id
  repointing — that manufactures a subject (cf. null-station evidence).
  Centroid drift from polygon rebuilds is absorbed only while θ shift
  <10°−offset (≈9.8° headroom post-reaim; at 30 m, ~5 m centroid shift).
- **R6 — Frame mixing.** One raw scene→UTM slip costs 26.5° at #10 and
  ~15 m downtown (reaim §2/R4). Snippet goes through `geo.scene_to_utm`
  only; no lat/lon bearing path (equirect distortion + a second truth).
  Review must reject any hand-copied UTM eye coordinates in the test.
- **R7 — Null creep / stale allowlist.** Set-equality (derived nulls ==
  allowlist keys) blocks both directions: newly-nulled #4 goes red;
  resolved #1 with a stale entry goes red. Reasons are asserted
  non-empty but their truth is review — a reason is not evidence.

## Slice order

1. **Slug data slice** (stationdata S1): `slug` lands so the allowlist
   can key by slug. (If scheduling forces the bearing test first, key
   temporarily by `n` ∈ {1,5,6,7} with identical reasons and convert in
   the slug commit — never key by mutable `name`/`face`.)
2. **Reaim data slice** (reaim §6 steps 1–3): #3 eye+yaw, #8 yaw 37,
   #9 eye-B+yaw 198, #10 yaw 117; regen `web/photo_spots.js`. Captures
   settle #8 fallback + #3 fallback before step 3 locks yaws.
3. **Stationdata data slice**: `subject_ref` (6 ids/pairs, 4 nulls) +
   `face_word` (faceword lane, #10=`ESE`) in the same commit; exporter
   shape guard; regen. Diff = +20 lines + guard, nothing else.
4. **This bearing test** (snippet above) lands with step 3. Expected:
   green on all 6 post-reaim; on scratch copies, red at exactly
   #8/#9/#10 pre-reaim values / mutated ids (witnesses below).
5. **Captures 390×844** (reaim §6 proof bar, unchanged): decide proxies
   and #8/#3 fallbacks. A #8 fallback triggers the R2 amendment *before*
   its yaw change lands, never after a red test is waved through.
6. **Later, separately:** span check (reaim §5 row 7) and clearance
   check as their own tests; `stamp_radius_m` untouched by all of this.

## Proof bar

1. **Table reproduction:** running the snippet's helpers over current
   records reproduces §Per-station table exactly (today: PASS #2 −0.1°,
   #3 +1.5°, #4 +0.3°; FAIL #8 −71.2°, #9 +177.8°, #10 −152.8°; post-
   reaim all 6 within ±1.7°). Any drift = frame or centroid bug, stop.
2. **Separation witnesses (scratch copies, never committed):**
   (a) #4 yaw 200→211: token still `SSW` (diff 8.5° ≤11.75°, token test
   PASS) but bearing offset −10.7° FAILS naming the slug.
   (b) #10 post-reaim `face_word: ESE→SE`: bearing still PASS (+0.2°),
   token test FAILS (18.0° > 11.75°). Together they prove neither test
   secretly reads the other's field.
3. **Mutation proof:** point #10 `subject_ref` at retail `642669449`
   (θ≈71.9°, offset ≈−45° at yaw 117) → fails naming slug+id; point one
   id at a nonexistent way → resolve failure with the no-repoint text;
   restore → green. Proves ids/angles come from records, not test tables.
4. **Allowlist proof:** scratch-null #4 → set-equality failure; scratch-
   resolve #1 to its nearest footprint → stale-allowlist failure (and,
   with entry removed, bearing failure at +125.0°). Restore → green.
5. **Suite + hygiene:** `python -m pytest tests -q` green after slices
   2+3+4; regen diffs limited to the authorised fields; `game.js`
   untouched (`subject_ref` still unread there); `web/photo_spots.js`
   never hand-edited.
6. **No visual claim:** 390×844 capture bar (reaim §6) unchanged and
   still decides every proxy UNKNOWN in R1/R2. This spec adds zero
   visual proof and claims none.

Skipped (CLOUD/LIGHT): no browser/device run, no code/data edits, no
exporter run, no Blender — all bearings recomputed from repo records by
execution; snippet is a proposal for the implementing slice. Risks
carried forward: `game.js` line numbers have already drifted once
(`spot.yaw` now `:2828`) — re-grep before citing; slug list is
stationdata-lane ratified, not yet in records; if slug slice slips,
slice 1's `n`-keyed temporary is the only sanctioned deviation.

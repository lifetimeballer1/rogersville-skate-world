# SWARM3 — Photo Station Record Enrichment Spec (slug + subject_ref + face_word)

Date: 2026-12-14 · Aspect: added JSON fields so validation runs from records
only. Proposal only: no data/code edits in this slice (CLOUD/LIGHT).
Inputs: `data/photo_spots.json`, `data/world/buildings.json`,
`scripts/export_web_town.py`, `web/game.js`, `tests/test_world_data.py`,
prior lanes `SWARM3_20261214_reaim.md` (§5 tests need subject ids),
`SWARM3_20261214_slugfix.md` / `SWARM3_20261214_slugs.md` (slug list here is
boss-ratified, verbatim), `SWARM3_20261214_exportsync.md` (passthrough).
Junction HEAD `93fc92e`. All bearings below recomputed 2026-12-14 from
records (`geo.scene_to_utm` eye → shoelace footprint centroid,
`θ=atan2(dx,dy)`; scratch audit script, not shipped).

## Verdict: ADD 3 FIELDS, DEFER stamp_radius_m

- Add per station, inside the station dict (exporter passthrough, zero
  exporter logic change): **`slug`**, **`face_word`**, **`subject_ref`**.
  That is the whole enrichment. No new top-level keys (silently dropped by
  the exporter — `export_web_town.py:182-183`), no schema bump beyond the
  slugfix lane's planned `schema:1→2` (see Slice order).
- **`stamp_radius_m`: do NOT ship in v2.** Today the radius is a game.js
  constant (`PHOTO_TOUR_RADIUS=25`, `:1285`, used `:1313`); a station field
  would pass through to JS and be silently ignored — a dead field that
  looks authoritative. Reserve the name; add it only in the same commit
  that makes `game.js` read `s.stamp_radius_m ?? PHOTO_TOUR_RADIUS`, with
  the reaim §5 stamp-reach test updated to mirror per-station radius.
  Until then the v2 key whitelist (below) rejects it.
- `subject_ref` is a footprint **proxy** wherever the named feature has no
  record (Town Hall entrance, fuel pumps/pylon, strip signage, S1 shed,
  shared drive/oak, church). Proxies centre the building, not the feature
  (reaim glossary). Where no plausible footprint exists in frame,
  `subject_ref: null` + allowlist — never invent an id.
- Validation then needs **no hardcoded id table**: the reaim §5
  `test_station_yaw_faces_subject` spec hardcodes
  `{#10:454893077, #8:642669329, #9:642668745, #3 pair}` in the test;
  enrichment moves those ids into the records, and the test reads them.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Slug | Ratified permanent kebab station identity in each station dict; future stamp key (slugfix lane). Frozen once shipped. |
| `subject_ref` | Station field: `string` (one `buildings.json` record id, e.g. `osm/way/454893077`), `string[]` (pair, bisector is the test point), or `null` (UNKNOWN, allowlisted). Ids only — no coordinates copied. |
| `face_word` | Station field: structured 16-wind token (`N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW`) for the `face` prose direction; machine-checkable yaw anchor. |
| Proxy | Footprint centroid used where the named feature (entrance, pumps, signage…) has no record. Bearing-to-proxy passing proves the building is centred, not that `shoot` is satisfied — captures decide (reaim §6). |
| Null-subject allowlist | Test-side set of slugs allowed `subject_ref:null`, each with a stated UNKNOWN reason. Shrinks only on record/capture evidence. |
| Stamp radius (deferred) | Per-station override of the 25 m disc. Reserved name only; shipping the field before its `game.js` consumer is a silent no-op trap. |

## Current schema audit (evidence @93fc92e)

| Surface | Finding |
|---|---|
| Source `data/photo_spots.json:2,5-17` | Top level `{schema:1, built, note, eye_height_m:1.65, stations[10], drive_videos[4]}`. Each station exactly 9 keys: `{n,name,x,y,lat,lon,yaw,face,shoot}` (`:7-16`). No `slug`, no subject id, no structured face token, no radius — grep `slug\|subject_ref\|face_word\|stamp_radius` in `data/`: zero hits. |
| Generated `web/photo_spots.js:1-3` | Banner + `PHOTO_SPOTS` array mirrors the 9-key stations verbatim (semantic equality verified by exportsync lane). |
| Exporter `scripts/export_web_town.py:177,182-183` | `PHOTO_SPOTS = json.dumps(spots["stations"], indent=2)` — **any station-level key ships verbatim**; only `stations` + `eye_height_m` are read, every other top-level key silently dropped. No validation in this block (slugfix audit). |
| Consumer `web/game.js` | Imports `PHOTO_SPOTS, EYE_HEIGHT_M` (`:19`). Reads `n,x,y,yaw,face,name` only: stamp loop position-only by `s.n` (`:1311-1315`, radius const `:1285/:1313`), compare parks `spot.yaw` (`:2811`) and prints `n·name·yaw·face` + stamped state (`:2818-2821`), landmark hardcodes `s.n===8` (`:2086`). `shoot` is **never read by game.js** (grep `\.shoot`: zero) — display/doc only. New keys are inert: no behaviour change, no crash risk. |
| Existing test `tests/test_world_data.py:91-101` | Range-only: ≥10 stations, unique `n`, yaw∈[0,359], lat/lon town box, non-empty `face`/`shoot`, eye∈[1.0,2.0]. No contiguity, no JS-sync, no subject/face semantics (slugfix `:65-68`). |
| Reaim §5 need | `test_station_yaw_faces_subject` as spec'd hardcodes subject ids and a prose compass-word parser for `face` — brittle and duplicated outside the records. Enrichment removes both hacks. |

Recomputed nearest/best-in-frame footprints (today's yaws; method above) —
the factual basis for the `subject_ref` choices in §Examples. "Best" is
bounded to plausible subjects (<~120 m); unbounded in-frame matches are
kilometre-distant buildings and are not subjects:

| # | yaw today | Evidence |
|---|---|---|
| 1 | 0° N | Nearest footprints 70–86 m, bearings 67°/106°/125° — none in the north portrait frame; church has no named building record. → null. |
| 2 | 214° SW | Pair `648214474` (d36.2 m, θ226.8°) + `648214478` (d37.3 m, θ201.0°); bisector 213.9° vs yaw 214°. Which is 1205 house vs garage: UNKNOWN. |
| 3 | 216° SW | Pair `648214464` (θ199.5°) + `648214463` (θ235.5°) per reaim; no yaw at today's eye fits both (span 56.7° > 39.0° portrait). Post-reaim eye/yaw 243°: θ236.2°/253.2°, span 34.2°. |
| 4 | 200° SSW | `648214467` d30.5 m, θ200.3° (offset +0.3°) — centred proxy; "S1 shed" mapping UNKNOWN. |
| 5 | 278° W | Nearest footprint 200.7 m at θ77.8° (behind); shoot is ditch/poles/canopy — no building subject. → null. |
| 6 | 90° E | Nearest behind (`648214473` θ262.1°); nearest east-ish `648214469` θ133.1° (+43.1°, outside); "323 house" UNVERIFIED (slug lane). → null. |
| 7 | 180° S | Southern houses `650376877` θ230.8° (+50.8°), `650376724` θ218.0° (+38.0°) — outside south portrait frame; subject is terminus/junction (road features). → null. |
| 8 | 108° E | Reaim proxy `642669329` centroid θ36.8° (−71.2° today); post-reaim yaw 37° centres it. Composite ≈183 m footprint; signage UNKNOWN. |
| 9 | 180° S | Canopy-proxy `642668745` (kind `roof`) θ357.8° today (behind); post-move eye B yaw 198° → θ197.9°. Pumps/pylon UNKNOWN. |
| 10 | 270° W | Town Hall `osm/way/454893077` ("Rogersville Town Hall", conf `measured`) θ117.2° (−152.8° today); post-reaim yaw 117° centres it. Entrance door UNKNOWN. |

## Enriched schema spec (v2, station-level only)

New keys go **inside each station dict**, placed after `n` in this order so
generated diffs read cleanly: `n, slug, name, x, y, lat, lon, yaw,
face_word, face, shoot, subject_ref`. Everything else unchanged.

| Field | Type / rule | Notes |
|---|---|---|
| `slug` | string, required; `^[a-z0-9]+(-[a-z0-9]+)*$`, ≤64, unique | Ratified list (boss-side, = slugfix `:96-100`). Frozen at `n` 1–10 until slugfix S3; never renamed after ship. |
| `face_word` | string, required; one of the 16 winds | Machine truth for direction. Test: wrap-diff(yaw, centre(face_word)) ≤22.5°. Prose `face` is display-only (game.js `:2819,2824`) and is **not** parsed — see R3. |
| `subject_ref` | string \| string[] \| null, required key | Each id must exist exactly once in `data/world/buildings.json` `records[].id`. List = joint subject; test point is the bearing bisector (mean of member centroid bearings, circular mean for wrap safety). `null` only for allowlisted slugs. No coordinates in the record — ids only, recomputed at test time. |
| `stamp_radius_m` | **absent in v2** | Reserved. Whitelist test rejects it until its game.js consumer lands (then: number ∈ [5,60], stamp test mirrors per-station radius, omitted = 25). |

Validation, split by owner (no duplication):

- **Exporter** (`export_web_town.py` photo block, validation-only per
  slugfix §2): extend the slug guard — `face_word` ∈ 16-wind set;
  `subject_ref` present and (`null` \| non-empty string \| non-empty
  list of non-empty strings). Shape only; the exporter does not load
  `buildings.json`. Hoist load+validation above the `town.json` write as
  slugfix specifies, so a bad source writes nothing.
- **Pytest** (`tests/test_world_data.py`, the §5 additions): station key
  whitelist exactly `{n,slug,name,x,y,lat,lon,yaw,face_word,face,shoot,
  subject_ref}`; slug regex/unique/frozen-list; `face_word` enum +
  yaw↔centre ≤22.5° (replaces reaim's prose parser);
  `subject_ref` ids resolve in `buildings.json`; bearing test reads
  `subject_ref` from the record (single centroid, or pair bisector) and
  asserts \|offset\| ≤10° — **skipped only for allowlisted null slugs**,
  whose allowlist reasons are asserted present; `stamp_radius_m` absent.
  Reaim's GPS/carriageway/clearance/stamp/js-sync checks unchanged.
- **Schema number**: slugfix S1 already bumps top-level `schema:1→2`;
  enrichment rides v2 (no second bump). Shape truth lives in the test
  whitelist, not the number — bump again only when `stamp_radius_m`
  (or a breaking field change) lands.

### Example records (all 10, target state = enriched + reaimed)

`x/y/lat/lon/yaw/face` are today's values except #3/#8/#9/#10 post-reaim
(reaim §3 summary table). `shoot` unchanged except #10 per reaim
(`"Town Hall entrance and frontage, lamps, flags, sidewalks"`); omitted
below to avoid copy-drift — it carries from the current record.
`stamp_radius_m` absent on all 10 (deferred, above).

```json
[
 {"n":1,"slug":"turner-lindsey-south-end","name":"Turner Lindsey south end (Turner Lane)","x":1109.9,"y":-899.2,"lat":34.840175,"lon":-87.307357,"yaw":0,"face_word":"N","face":"north up Turner Lindsey","subject_ref":null},
 {"n":2,"slug":"turner-lindsey-1205-frontage","name":"Turner Lindsey 1205 frontage","x":163.5,"y":-670.9,"lat":34.8422395,"lon":-87.3177159,"yaw":214,"face_word":"SW","face":"south-west at the 1205 house and garage","subject_ref":["osm/way/648214474","osm/way/648214478"]},
 {"n":3,"slug":"turner-lindsey-1295-coleman-drive","name":"Turner Lindsey 1295 at Coleman Drive","x":54.7,"y":-638.6,"lat":34.8425316,"lon":-87.3189072,"yaw":243,"face_word":"WSW","face":"west-south-west at the 1295 houses and shared drive","subject_ref":["osm/way/648214464","osm/way/648214463"]},
 {"n":4,"slug":"turner-lindsey-s1-west-yard","name":"Turner Lindsey S1 west yard","x":121.2,"y":-658.1,"lat":34.8423553,"lon":-87.3181793,"yaw":200,"face_word":"SSW","face":"south-south-west at S1","subject_ref":"osm/way/648214467"},
 {"n":5,"slug":"turner-lindsey-mid-south-bend","name":"Turner Lindsey mid-south bend","x":-235.8,"y":-581.6,"lat":34.843047,"lon":-87.322087,"yaw":278,"face_word":"W","face":"west into the bend","subject_ref":null},
 {"n":6,"slug":"turner-lindsey-east-cluster","name":"Turner Lindsey east cluster","x":276.0,"y":-708.0,"lat":34.841903,"lon":-87.316485,"yaw":90,"face_word":"E","face":"east at the four wooded lots","subject_ref":null},
 {"n":7,"slug":"turner-lindsey-north-settlement","name":"Turner Lindsey north settlement","x":-49.5,"y":1586.1,"lat":34.862651,"lon":-87.320048,"yaw":180,"face_word":"S","face":"south toward town","subject_ref":null},
 {"n":8,"slug":"us72-strip-16060","name":"US-72 strip, 16060 AL-2","x":2081.0,"y":-2598.0,"lat":34.824811,"lon":-87.296730,"yaw":37,"face_word":"NE","face":"north-east at the north strip fronts","subject_ref":"osm/way/642669329"},
 {"n":9,"slug":"us72-fuel-forecourt","name":"US-72 strip, fuel station forecourt","x":2263.4,"y":-2647.8,"lat":34.8243612,"lon":-87.2947302,"yaw":198,"face_word":"SSW","face":"south-south-west across US-72 at the fuel canopy","subject_ref":"osm/way/642668745"},
 {"n":10,"slug":"downtown-wheeler-town-hall","name":"Downtown Wheeler Street at Town Hall","x":2294.6,"y":-2539.8,"lat":34.8253378,"lon":-87.2943891,"yaw":117,"face_word":"SE","face":"south-east at Town Hall and the Wheeler strip","subject_ref":"osm/way/454893077"}
]
```

Per-station honesty flags (the JSON carries ids only; this table is the
record of what they do **not** prove):

| # | subject_ref basis | UNKNOWN (capture decides) |
|---|---|---|
| 1 | null — no in-frame footprint | Church identity/record; first houses |
| 2 | pair, bisector θ213.9° vs yaw 214° | Which member is 1205 house vs garage |
| 3 | pair, post-move θ236.2°/253.2° | Which pair is "white and grey houses"; shared drive, big oak |
| 4 | single proxy θ200.3° | S1 shed/fence/garden mapping |
| 5 | null — road furniture shoot | Ditch/poles/canopy (no building records) |
| 6 | null — nearest east-ish +43.1° out | 323 house, U-drive verification |
| 7 | null — southern houses out of frame | Terminus/junction framing |
| 8 | single proxy θ36.8° post-reaim | Signage positions; composite-footprint centre |
| 9 | single canopy-proxy (kind roof) θ197.9° post-move | Pumps, pylon, fascia; sedan occlusion |
| 10 | single named Town Hall θ117.2° post-reaim | Entrance facade/door (west +8.7° if west) |

## Top risks

- **R1 — Proxy ≠ named feature.** Six of ten stations centre a footprint
  proxy, not the `shoot` feature. A green bearing test can coexist with a
  failed frame (entrance on #10's north face, pumps at #9's canopy end).
  Mitigation: reaim §6 capture bar is unchanged and remains the proof;
  `subject_ref` only makes the *test* honest about what it centred.
- **R2 — Null-subject creep (4/10 today).** #1/#5/#6/#7 have no plausible
  in-frame footprint; filling `subject_ref` with the nearest building
  (e.g. #6's θ133° house) would manufacture a subject and instantly fail
  or, worse, tempt a yaw change to fit it. Allowlist reasons must be
  explicit, and removal requires a record or a capture, not proximity.
- **R3 — Three direction representations.** `yaw` (number), `face_word`
  (token) and `face` (prose) can diverge; the test binds yaw↔token only.
  Prose drift is display-only harm (banner/toast text, `game.js:2819,2824`)
  — accepted deliberately; parsing prose was the brittle alternative.
- **R4 — Id stability vs slug permanence.** Slugs are frozen forever;
  `subject_ref` OSM ids are only as stable as `buildings.json` rebuilds.
  A dropped/merged footprint must fail the resolve test **loudly** (that
  is the design) — never silently re-point to a "nearby" id. Do not
  conflate the two lifetimes in review.
- **R5 — Inert-field illusion.** Same class as deferred
  `stamp_radius_m`: any future station key ships to JS whether or not
  game.js reads it. The whitelist test is the only guard; new keys need
  a named consumer or an explicit data-only justification in review.
- **R6 — Pair semantics.** List `subject_ref` (#2/#3) asserts *both*
  members are the joint subject; the bisector test passes even if the
  pair identity is wrong (R1 captures decide). Single-centroid tests
  must not be applied per-member — #3 today fails that deliberately.

## Slice order (vs slugfix / reaim)

1. **Slugfix S1** (slugfix lane): add `slug` only, `schema:1→2`, exporter
   slug guard, regen. Diff = exactly +10 slug lines. Inert, shippable.
2. **Reaim data slice** (reaim §6 steps 1–3): #3 eye+yaw+face, #8 yaw+face,
   #9 B eye+yaw+face, #10 yaw+face+shoot; regen; 390×844 captures settle
   fallbacks. No new fields. (Bearing tests are still future-spec here.)
3. **Stationdata data slice (this spec)**: add `face_word` +
   `subject_ref` with the post-reaim values in §Examples; exporter shape
   guard for both keys in the same commit; regen. Diff = +20 lines
   (2/station) plus exporter guard. `face_word` deliberately lands
   *after* reaim so token/yaw/subject agree by construction — landing
   it in S1 would force reaim to update it and risk divergence (R3).
4. **Validation tests**: whitelist, slug frozen-list, face_word enum +
   yaw↔centre, subject resolve + bearing-from-record, null allowlist,
   js-sync (full-dict semantic equality catches any dropped new key).
   Lands only after step 3 — pre-reaim it must fail at #8/#9/#10 by
   design (reaim §5), and a green pre-reaim run would be vacuous.
5. **Later, separately approved**: slugfix S3 store migration;
   `stamp_radius_m` + its game.js consumer together, if ever wanted.

Compressed alternative (1+3 together, tests deferred to step 4) saves
one regen cycle but spends it back in R3 churn; sequential is greener.

## Proof bar

1. **Regen hygiene:** S1 diff = +10 `slug` lines only; stationdata diff =
   +20 lines (`face_word`+`subject_ref`) + exporter guard only; no other
   station field changes outside the reaim table. `web/photo_spots.js`
   never hand-edited (`:1-2`).
2. **Records-only tests green** (`pytest tests/test_world_data.py -q`
   photo subset): whitelist, slug, face_word/yaw, subject resolve +
   bearing ≤10° for the 6 non-null stations, allowlist exactly
   {#1,#5,#6,#7}, js-sync semantic equality including new keys.
3. **Mutation proof (scratch copy, not committed):** point one
   `subject_ref` at a wrong footprint and one `face_word` at the opposite
   wind → both tests fail naming the slug; restore → green. Proves the
   tests read records, not test-side tables.
4. **Reaim captures unchanged:** 390×844 bar (reaim §6) still decides
   #3/#8/#9/#10 fallbacks and every UNKNOWN in the honesty table.
   Enrichment adds zero visual proof and claims none.
5. **No behaviour change:** game.js untouched; stamp loop, compare
   banner and landmark behave byte-identically (new keys inert).

Skipped (CLOUD/LIGHT): no browser/device run, no data/code edits, no
exporter run — all ids/bearings recomputed from repo records with
workings shown; every feature without a record is flagged UNKNOWN above
rather than asserted. Risk: `web/game.js` line numbers drift — re-grep
`PHOTO_TOUR_RADIUS`, `compareSpot`, `s.n===8` before acting on §Slice.

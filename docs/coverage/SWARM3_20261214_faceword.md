# SWARM3 — face_word 16-Wind Validation Spec

Date: 2026-12-14 · Aspect: `face_word` token per station (stationdata lane:
`face_word` + `subject_ref` footprint ids, `stamp_radius_m` deferred inert).
Proposal only: no data/code edits in this slice (CLOUD/LIGHT).
Inputs: `data/photo_spots.json`, `web/photo_spots.js`, `web/game.js`,
`scripts/export_web_town.py`, `tests/test_world_data.py`, prior lanes
`SWARM3_20261214_stationdata.md` (schema/subject ids),
`SWARM3_20261214_reaim.md` (yaw corrections, §5 bearing test).
Junction HEAD `93fc92e` (verified). All tokens/diffs below recomputed
2026-12-14 from the current records by execution (scratch snippet, not shipped).

## Verdict: ADD face_word AS A DERIVED TOKEN — CORRECT #10 TO ESE, DEFER stamp_radius_m

- `face_word` is **derived from `yaw` alone**, never paraphrased from the
  `face` prose: `token = WINDS[floor(((yaw mod 360) + 11.25) / 22.5) mod 16]`.
  It is a machine-checkable quantisation of `yaw`, nothing more.
- **Correction to stationdata §Examples:** post-reaim #10 `yaw 117 →
  face_word "SE"` is **wrong under a strict 16-wind test** — SE centre is
  135°, diff 18.0° > 11.25°. The derived token at 117° is **`ESE`**
  (centre 112.5°, diff 4.5°). Stationdata's/name's ≤22.5° tolerance
  (stationdata spec table; reaim §5 `test_station_yaw_matches_face_word`)
  is an 8-wind half-sector misapplied to 16 winds: at 117° both `ESE`
  (4.5°) and `SE` (18°) pass ≤22.5°, so the token stops identifying the
  direction. This spec replaces that tolerance (see §Derivation/test).
  The other three post-reaim tokens in stationdata check out: #3 243°
  `WSW` (4.5°), #8 37° `NE` (8.0°), #9 198° `SSW` (4.5°).
- `subject_ref` ships in the same data slice (stationdata ids, verified
  present in `buildings.json` records — see §Audit), but its bearing test
  is **separate** from the token test: the token proves `yaw` was recorded
  honestly; only the bearing test proves `yaw` faces the subject.
- **`stamp_radius_m`: absent, whitelist-rejected.** It would passthrough
  the exporter to JS and be silently ignored (`game.js` reads the
  `PHOTO_TOUR_RADIUS = 25` constant only — §Audit). Ship it only with its
  `game.js` consumer, in a separately approved slice.

## Glossary (6)

| Term | Meaning here |
|---|---|
| `face_word` / token | Station field: one of the 16 winds `N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW`, **derived from `yaw`** by the formula above. Machine truth for recorded direction; no `game.js` consumer (inert, data-only by design). |
| Centre | The token's nominal bearing: `index × 22.5°` (N=0°, ESE=112.5°, SE=135°…). |
| Sector / boundary | Token `k` owns `[centre−11.25°, centre+11.25°)` (mod 360): lower-inclusive, upper-exclusive, so an exact-boundary yaw ties to the clockwise-next wind. Boundaries sit at 11.25°+22.5°·k — never on an integer yaw, so today the convention is documentation for future float yaws only. |
| Record slack | `RECORD_SLACK_DEG = 0.5°` — the maximum rounding error of the integer `yaw` values in the records (a stored `214` may be a rounded 213.5–214.5). Validation threshold = 11.25° + 0.5° = **11.75°**. Slack is for integer recording, not for paraphrase latitude. |
| `subject_ref` | Station field from the stationdata lane: footprint id string, pair list (bisector is the test point), or `null` (allowlisted UNKNOWN: #1/#5/#6/#7). Ids only, recomputed from `buildings.json` at test time. |
| Stamp radius (deferred) | Per-station override of the 25 m stamp disc. Reserved name; absent in v2 and rejected by the whitelist until `game.js` reads it. |

## Current fields audit (evidence @93fc92e, recomputed)

| Surface | Finding |
|---|---|
| Source `data/photo_spots.json:7-16` | 10 stations, exactly 9 keys each: `{n,name,x,y,lat,lon,yaw,face,shoot}`. Grep over `data/`, `web/photo_spots.js`, `web/game.js`: `face_word`, `subject_ref`, `stamp_radius` — **zero hits everywhere**. |
| `yaw` | The only machine-read direction: `player.h = spot.yaw * π/180` (`game.js:2811`, Compare park). Integer degrees, 0–270 today. |
| `face` (prose) | Display-only: banner + toast (`game.js:2819,2824`; `spot.face` ×2). Hyphenated prose, not tokens (`"south-west…"`, `"south-south-west…"`, `"east along the strip"`). Never parsed by any code today. |
| `shoot` | **Never read by `game.js`** (`.shoot` grep: 0 hits in `web/` outside vendored three.js). Doc-only intent text; the sole check is non-empty (`tests/test_world_data.py:99`). It names subjects (church, pumps, Town Hall entrance…) that have no ids — the gap `subject_ref` fills, as a footprint proxy where no feature record exists. |
| Existing test `test_world_data.py:91-101` | Range-only: ≥10 stations, unique `n`, `yaw∈[0,359]`, town lat/lon box, non-empty `face`/`shoot`, eye height. No token, no subject, no JS-sync semantics. |
| Exporter `export_web_town.py:177-186` | `PHOTO_SPOTS = json.dumps(spots["stations"], indent=2)` — **every station-level key ships verbatim** to `web/photo_spots.js`; only `stations` + top-level `eye_height_m` are read, all other top-level keys silently dropped. No validation in this block today. A new station key therefore needs no exporter logic change to passthrough — and none to leak: `stamp_radius_m` would ship inert (`game.js:1285,1313` use the 25 m constant; stamp loop reads `s.n/s.x/s.y` only). |
| `subject_ref` ids (stationdata set) | All 8 ids verified present exactly as records in `data/world/buildings.json` at HEAD: `648214474, 648214478` (#2 pair), `648214464, 648214463` (#3 pair), `648214467` (#4), `642669329` (#8), `642668745` (#9), `454893077` (#10). |

Prose-vs-token note (why prose must not be parsed): today's `face` words
agree with the derived 16-wind token on 9/10 stations, but #8 reads
`"east along the strip"` (8-wind centre 90°, yaw 108°, diff 18°) while its
derived token is `ESE` (112.5°, diff 4.5°). Prose is coarse human language;
the token is exact quantisation. They may legitimately differ — the test
binds token↔`yaw` only and never parses prose (stationdata R3, kept).

## Token table — all 10 stations from CURRENT yaws (computed)

`diff` = wrap-distance from `yaw` to the derived token's centre;
`margin` = 11.25° − diff (distance left before the yaw crosses into the
neighbouring sector). All 10 pass the strict test today (max diff 11.0°).

| # | yaw today | derived `face_word` | centre | diff | margin | `face` prose (first words) |
|---|---|---|---|---|---|---|
| 1 | 0° | `N` | 0° | 0.0° | 11.25° | "north up Turner Lindsey" |
| 2 | 214° | `SW` | 225° | **11.0°** | **0.25°** | "south-west at the 1205 house…" |
| 3 | 216° | `SW` | 225° | 9.0° | 2.25° | "south-west at the 1295 houses…" |
| 4 | 200° | `SSW` | 202.5° | 2.5° | 8.75° | "south-south-west at S1" |
| 5 | 278° | `W` | 270° | 8.0° | 3.25° | "west into the bend" |
| 6 | 90° | `E` | 90° | 0.0° | 11.25° | "east at the four wooded lots" |
| 7 | 180° | `S` | 180° | 0.0° | 11.25° | "south toward town" |
| 8 | 108° | `ESE` | 112.5° | 4.5° | 6.75° | "east along the strip" ⚠ prose ≠ token |
| 9 | 180° | `S` | 180° | 0.0° | 11.25° | "south into the forecourt" |
| 10 | 270° | `W` | 270° | 0.0° | 11.25° | "west along Wheeler" |

Boundary fragility, flagged not fixed: **#2 at 214° sits 0.25° inside the
`SW` sector** (SSW/SW boundary at 213.75°). A future −1° yaw tweak flips
its token to `SSW` while the prose still reads fine — the equality assert
below catches that flip, which is the point. #3 (2.25° margin) and #5
(3.25° to the WNW boundary at 281.25°) are the next-nearest.

## Derivation + validation test design

One test (in `tests/test_world_data.py` photo subset), three asserts —
token truth, subject truth, passthrough truth. No hardcoded per-station
tables: everything reads from the records.

```python
WINDS = ["N","NNE","NE","ENE","E","ESE","SE","SSE",
         "S","SSW","SW","WSW","W","WNW","NW","NNW"]
RECORD_SLACK_DEG = 0.5   # integer-yaw rounding; threshold 11.75°

def derived_token(yaw):  # sector [centre-11.25, centre+11.25)
    return WINDS[int(((yaw % 360) + 11.25) // 22.5) % 16]

def wrap_diff(a, b):
    return abs((a - b + 180) % 360 - 180)
```

1. **Token vs yaw (the face_word test).** For every station:
   `face_word == derived_token(yaw)` **and**
   `wrap_diff(yaw, centre(face_word)) ≤ 11.25 + RECORD_SLACK_DEG`.
   Both asserts, deliberately: the numeric bound alone is non-injective
   inside the slack band — at yaw 214°, `SSW` (diff 11.5°) also passes
   ≤11.75°, yet `SW` (11.0°) is the derived token. Equality is the
   identifier; the tolerance documents the sector geometry and gives a
   readable failure message. Expected-fail witness: #10 post-reaim with
   stationdata's `SE` → diff 18.0° > 11.75° → FAIL naming the station;
   `ESE` → pass. (This replaces reaim §5's ≤22.5° prose-parser test and
   stationdata's ≤22.5° token bound.)
2. **Subject bearing (from `subject_ref`, stationdata/reaim §5).**
   Resolve each id in `buildings.json`; bearing eye→centroid
   (`geo.scene_to_utm` eye; `θ=atan2(dx,dy)`; pair = circular-mean
   bisector); assert `wrap_diff(yaw, θ) ≤ 10°` for the 6 non-null
   stations (#2/#3 pair bisectors, #4/#8/#9/#10 singles). Skipped **only**
   for allowlisted null slugs {#1,#5,#6,#7} with stated UNKNOWN reasons.
   By design this is red pre-reaim at #8/#9/#10 (and pair-member-wise at
   #3) and green only after the reaim data slice — landing it early
   expecting green would be vacuous. Note the/token interplay: token
   pass + bearing pass bounds token-centre↔subject-bearing only
   transitively (≤11.75°+10°); do **not** add a token↔subject assert —
   it would either be redundant or a third, weaker truth.
3. **Exporter passthrough (JS-sync).** Parse `web/photo_spots.js`
   `PHOTO_SPOTS` and assert semantic equality with
   `data/photo_spots.json` `stations` (full dicts, new keys included).
   This proves `face_word`/`subject_ref` survive
   `export_web_town.py:182` verbatim and catches any dropped/mangled key.
   Layering: JS-sync proves passthrough; the **whitelist** assert
   (station keys exactly `{n,slug,name,x,y,lat,lon,yaw,face_word,face,
   shoot,subject_ref}` — slug per its own lane) is what rejects
   `stamp_radius_m`. An exporter-side shape guard (`face_word ∈ WINDS`,
   `subject_ref` present and correctly typed, hoisted above all writes)
   is the optional hardening slice from stationdata — passthrough does
   not depend on it.

## Reaim interplay

Token is a pure function of `yaw`, so a reaim commit that changes `yaw`
without `face_word` goes immediately — and correctly — red until the
token is re-derived in the same commit. Post-reaim tokens (reaim §3
proposals, computed the same way):

| # | reaim yaw | derived token | diff | stationdata example | verdict |
|---|---|---|---|---|---|
| 3 | 243° (eye move) | `WSW` | 4.5° | `WSW` | ✓ agree |
| 3 | 218° (fallback, old eye) | `SW` | 7.0° | — | fallback token if exercised |
| 8 | 37° | `NE` | 8.0° | `NE` | ✓ agree |
| 8 | 7° (fallback) | `N` | 7.0° | — | fallback token if exercised |
| 9 | 198° (eye B) | `SSW` | 4.5° | `SSW` | ✓ agree |
| 10 | 117° | **`ESE`** | 4.5° | `SE` (18.0°) | ✗ **correct to ESE** |

Unchanged stations keep today's tokens (§Token table). Reaim's proposed
`face` prose for #10 ("south-east at Town Hall…") may stay as-is: prose
is display-only coarse language (§Audit), the banner also prints the
numeric `yaw`, and `face_word` has no UI consumer to contradict. What
must not happen is "aligning" the token to the prose — that is exactly
the failure the strict test exists to catch.

## Top risks

- **R1 — Boundary fragility.** #2 `SW` survives by 0.25° today. Any
  well-meant 1° yaw nudge flips the token; the equality assert turns
  that into a loud, named failure instead of silent drift. Accepted —
  it is the test working, not flakiness (yaws are integers; no ties).
- **R2 — Slack-band ambiguity.** With +0.5° slack, two adjacent tokens
  can both satisfy the numeric bound near a boundary (#2: `SW` 11.0° and
  `SSW` 11.5° both ≤11.75°). Mitigated by making equality-to-derived the
  primary assert; the tolerance alone must never be the test.
- **R3 — Prose/token divergence accepted.** #8 today (`east` prose vs
  `ESE` token) and #10 post-reaim (`south-east` prose vs `ESE` token)
  look inconsistent to a reader. Accepted deliberately: parsing prose
  was the brittle alternative (reaim §5's first-compass-word parser),
  and the token has no display consumer. Reviewers must not "fix" the
  token to match prose.
- **R4 — Three representations, one binding.** `yaw`/`face_word`/`face`
  can still diverge prose-wise; only yaw↔token is tested. Harm is
  display-only (banner/toast text). Reaim commits must update
  `yaw`+`face_word` atomically; the test enforces it.
- **R5 — Token ≠ subject truth.** A green token test says the recorded
  direction is honestly quantised; it says nothing about whether `yaw`
  faces the `shoot` subject. That remains the bearing test (assert 2,
  red pre-reaim by design) and ultimately the reaim 390×844 captures.
  Proxy subjects (stationdata R1) keep all three honest about limits.
- **R6 — Inert passthrough is double-edged.** Every station key ships
  to JS unread (`face_word`, `subject_ref` today; `stamp_radius_m` if it
  ever lands early). JS-sync + whitelist are the only guards; a new key
  needs a named consumer or an explicit data-only justification (this
  spec is `face_word`'s).

## Slice order

1. **Slug lane** (if not yet landed): `slug` only + `schema:1→2` +
   exporter slug guard + regen (stationdata slice 1). Independent.
2. **Reaim data slice** (reaim §6 steps 1–3): #3 eye+yaw+`face`, #8
   yaw+`face`, #9 eye B+yaw+`face`, #10 yaw+`face`+`shoot`; regen;
   captures settle fallbacks. No new fields.
3. **Faceword data slice (this spec + stationdata):** add `face_word`
   with the **post-reaim** tokens from §Reaim interplay (#10 = `ESE`,
   correcting stationdata's example) + `subject_ref` ids; exporter
   shape guard for both keys in the same commit; regen. Diff = +20
   lines (2/station) + guard. Landing after reaim means tokens agree
   with yaw/subject by construction.
   *Compressed alternative:* land `face_word` pre-reaim using §Token
   table verbatim (current yaws), and let the reaim commit flip
   #3 `SW→WSW`, #8 `ESE→NE`, #9 `S→SSW`, #10 `W→ESE` atomically with
   `yaw`. Mechanically safe (derivation is yaw-pure); costs one extra
   token churn on exactly those 4 stations.
4. **Validation tests:** token equality + ≤11.75° bound, subject
   resolve + bearing ≤10° (6 non-null), null allowlist exactly
   {#1,#5,#6,#7}, key whitelist (`stamp_radius_m` absent), JS-sync
   passthrough. Lands with/after step 3 — green pre-reaim on the
   bearing assert would be vacuous.
5. **Later, separately approved:** `stamp_radius_m` + its `game.js`
   consumer (`s.stamp_radius_m ?? PHOTO_TOUR_RADIUS`) together, with
   the stamp test mirroring per-station radius.

## Proof bar

1. **Regen hygiene:** faceword diff = +10 `face_word` lines (plus the
   stationdata `subject_ref` lines in the same slice); no other station
   field changes outside the reaim table; `web/photo_spots.js` never
   hand-edited (generated header `:1-2`).
2. **Token table reproduced by test:** the derivation function in the
   test reproduces §Token table for all 10 current records, including
   the #2 boundary case (`SW` at 214°, not `SSW`) and #8 (`ESE` at
   108°, prose `east` notwithstanding).
3. **Strictness mutation (scratch copy, not committed):** set #10
   post-reaim `face_word` to `SE` → token test fails naming the station
   (18.0° > 11.75°) where the old ≤22.5° spec passed it; set any token
   to the opposite wind → fails; restore → green. Proves the test binds
   records, not a test-side table, and that the #10 correction is load-
   bearing.
4. **Subject bearing:** ≤10° for the 6 non-null stations post-reaim
   (pair bisectors for #2/#3), allowlist exactly {#1,#5,#6,#7};
   `subject_ref` ids all resolve in `buildings.json`.
5. **Passthrough:** JS-sync semantic equality incl. new keys; scratch-
   dropping `face_word` from the generated JS makes it fail; scratch-
   adding `stamp_radius_m` to a source record makes the whitelist fail
   (even though passthrough alone would carry it).
6. **No behaviour change:** `game.js` untouched; grep shows
   `face_word`/`subject_ref`/`stamp_radius` still unread there; stamp
   loop, Compare banner, landmark identical. Enrichment adds zero
   visual proof and claims none — reaim captures remain the proof for
   subject framing.

Skipped (CLOUD/LIGHT): no browser/device run, no data/code edits, no
exporter run — every yaw/token/id above recomputed from repo records
by execution at HEAD `93fc92e`; every value without a record (null
subjects, feature-level framing) flagged UNKNOWN in the stationdata
lane rather than asserted. Risk: `game.js`/`export_web_town.py` line
numbers drift — re-grep `spot.yaw`, `spot.face`, `PHOTO_TOUR_RADIUS`,
`PHOTO_SPOTS =` before acting on §Slice order.

# SWARM2 2026-12-14 — Level S-slice specs (minimap POI · photo stations · downtown-edge site)

Cloud/light pass. Sources read (junction `rogersville-world` only):
`docs/coverage/SWARM_20261214_level.md`,
`docs/REBUILD4_QA_CHECKLIST.md` §2 (lines 59–84),
`data/game/base_sites.json`, `data/photo_spots.json`, `web/photo_spots.js`,
`web/game.js` (minimap 2054–2174, photo tour 1285–1324, grind spawn
3497–3501, `SURVIVAL_STEPS` 6844–6854, `initSurvival` 6858–6900),
`web/base.js` (boot 605–628, API 648–699), `web/scavenge.js`,
`web/objectives.js`, `scripts/export_web_town.py` (177–182). No Blender,
browser, code or game-data edits. **No coordinates invented**: every coord
below is copied from a record cited inline; anything not in a record read
is marked `unknown`.

Maps to the prior swarm's slices as SWARM S3 → §1, S2 → §2, S1 → §3.
Nothing here promotes a site or adds a station — each slice lists the
boss/legal-evidence gate that still has to pass (§3 checklist, §2 checklist).

---

## §1 (SWARM S3) — Minimap POI layer

### Current state (verified)

`drawMinimap()` (`web/game.js:2090–2167`): 150×150 px canvas, fixed
±350 m window (`half=350`, `sc=S/700`), player-centred, north-up
(`X`/`Y` closures 2094–2095). Draw order today: background → roads
(2103–2118) → grind dots cyan r2 (2120–2126) → traffic cars orange r2.5
(2127–2133) → landmark dots+labels (2134–2154, declutter: skip if a label
was placed within 34×11 px, 9 px font) → player arrow (2155–2162) → "N".
Landmarks are only 4 (`minimapLandmarks()` 2069–2088): Town Hall
(2317.7,−2553.1), Church (2503.8,−2428.7) — downtown centroids, **not**
the east-church QA eye — Turner Lindsey `r.pts[0]`, US-72 strip = photo
station 8. Redraw throttled at 0.1 s / 5 m move (`tickMinimap` 2169–2174).
No POI other than grind exists on the map today.

### Data fields to consume (all already exist — no new files)

| Layer | Source accessor | Fields used | Notes |
|---|---|---|---|
| Base sites | `base.listSites()` (`base.js:660`, copy incl. `polygon_m`); fallback `allBaseSites()` (`game.js:4948`) | `id`, `name`, `centre_m[0..1]`, `conf`, `metrics.loot_250m`, `metrics.road_name` | Placeholder record has **no `metrics`** (`base_sites.json:4–13`) → tier by absence, never as loot-0 "quiet" |
| Home (current) site | `base.getSite()` (`base.js:654`) | `id` | Identity match against `listSites()` entry |
| Photo spots | `PHOTO_SPOTS` import (`game.js:19`, generated `web/photo_spots.js`) | `n`, `x`, `y`; visited = `photoLife.visited.includes(n)` (`game.js:1314`) | Stamp is play-mode/non-survival/non-compare only (1309); drawing is read-only so all modes may show state |
| Loot nodes | `planRouteNodes()` returns `{x,y}` only (`scavenge.js:135,145`); `createScavenge` internal list `{x,y,kind,index,empty}` (204–210), empty exposed only via `serialize().empty` indices (377–381) | `x`, `y`, `empty` | **Gap:** `initSurvival` keeps `nodes` local and does not store it on `survival` (`game.js:6862,6896–6897`); scavenge `list` is closure-private. Slice needs: retain the planned array on the survival object **and** one small accessor (e.g. `nodes()` on the scavenge API) — do not call `serialize()` per redraw (it copies inventory, 375/379) |
| Current objective | `survival.objectives.current()` (`objectives.js:93–95`) → `{id,text,hint,x,y,radius}` or `null`; steps defined `SURVIVAL_STEPS` (`game.js:6844–6854`) | `x`, `y`, `radius`, `id` | Draw **current step only**, not the whole chain |
| Grind (existing) | `grindSpots` `{x,y,ang,dx,dy,len,lift}` (`game.js:2425,3497–3501`) | `x`, `y` | Unchanged |

### Spec

- **Window/culling unchanged**: ±350 m, same `X()`/`Y()`; cull with the
  existing dot bounds (−3…S+3, 2123) for markers, landmark bounds
  (−6…S+6, 2142) for labels. No zoom, no full-map toggle (that is SWARM L1).
- **Draw order** (static POIs under dynamic/labels/player):
  1. background, 2. roads (existing), 3. loot nodes (survival only),
  4. photo spots, 5. base sites, 6. grind dots (existing), 7. traffic
  cars (existing), 8. landmark + POI labels (shared declutter pool),
  9. player arrow (existing), 10. "N" (existing).
- **Markers** (sizes kept in the existing 2–2.5 px dot family):
  - Loot: small diamond/dot; empty (`empty:true`) dimmed vs unsearched.
    Gate on `state.survival` (survival HUD context) — implementer to
    confirm the flag name at edit time (`game.js:5510` uses `state.survival`).
  - Photo: unvisited = hollow ring, visited = filled dot (state from
    `photoLife.visited`, not `photoRunVisited` — lifetime stamp is the
    completion condition, 1316).
  - Base site: square marker tiered by `metrics.loot_250m`:
    ≥50 rich / 1–49 modest / 0 quiet / **metrics absent = unknown tier**
    (placeholder only). Current site (`getSite().id` match) gets the
    filled/home treatment; others hollow.
  - Objective: ring of radius `radius·sc` px (clamped so r45/r24 steps
    stay legible at 150 px) around current step centre. Survival-only.
- **Labels**: reuse the existing `placed[]` 34×11 px declutter (2145–2146)
  as one shared pool so POI labels cannot clash with the 4 landmark
  labels. Priority order for the pool: current objective (short label
  from `id`/`text` — exact string is implementer's choice, keep ≤ landmark
  lengths) → home base site → nearest unvisited photo spot in-window →
  existing 4 landmarks. All other POIs are dots only (SWARM S3: "labels
  only for the booted base site + nearest POI").
- **Lifecycle**: read `listSites()` once when base data is ready
  (`base.ready`, `base.js:605`) and cache like `landmarkLabels` (2068);
  guard empty/not-loaded (retry-next-draw pattern already used at 2071).
  Loot/objective layers read live each redraw (counts ≤10 + 3 steps —
  negligible next to the roads loop).
- **Out of scope**: zoom/full-extent minimap, POIs for skate clusters
  beyond existing grind dots, any POI on outside-terrain/backdrop roads
  (SWARM L2 boundary).

### Acceptance (from SWARM proof bar, coords as recorded)

Minimap captures at Town Hall step (2318,−2568), photo #7 (−49.5,1586.1),
east-church eye (3097.1,−2921.5): correct dots in ±350 m window, ≤1 label
clash per declutter rule, home-site dot+label at spawn after §3 promotion,
**and** a ground view at each capture point (dots alone are not proof).

---

## §2 (SWARM S2) — Two photo stations, east / SE, on proven QA roads

Schema (existing, `data/photo_spots.json:4–6`): each station =
`{n,name,x,y,lat,lon,yaw,face,shoot}` in legacy scene metres;
file-level `eye_height_m: 1.65`. `web/photo_spots.js` is generated by
`scripts/export_web_town.py` (177–182: dumps `stations[]` verbatim) —
**never hand-edit the JS**; add records to the JSON and regenerate.

### Candidate #11 — US-72 east church vista

| Field | Value | Source |
|---|---|---|
| Eye `x,y` | 3097.1, −2921.5 | QA views `church_us72e_yaw0` **and** `us72_vista` share this eye (`REBUILD4_QA_CHECKLIST.md:72–73`) |
| `eye_h` (QA) | 1.65 m — already station standard, no re-aim of height needed | checklist:72–73 |
| Lens (QA) | 18 | checklist:72–73 |
| Yaw options | **0** (target 3097.1,−2801.5, PASS "church + strip vista") or **71** (target 3397.1,−2881.5, PASS "US-72 east vista") | checklist:72–73 |
| Road name | US-72 — derived only from the QA view names (`church_us72e`, `us72_vista`); road `id`/centreline record at this eye: **unknown** (not read in this pass) | — |
| `lat,lon` | **unknown** — must be derived with project geo helpers (AGENTS: convert only via `geo.scene_to_utm`/`utm_to_scene`/`latlon_to_meters`; never mix frames, never hand-fill) | `photo_spots.json:4` requires lat/lon |
| `face`/`shoot` (draft, from PASS observables only) | yaw 0 → face "north" (QA convention yaw 0=N, checklist:62), shoot "church + strip vista"; yaw 71 → shoot "US-72 east vista". No other landmark/business names asserted | checklist:66–73 |

Boss decision needed: yaw 0 vs 71 (same eye). Recommendation: yaw 0 —
its PASS observable names the church, which is the station's subject;
yaw 71 is the road-vista alternate.

### Candidate #12 — SE tail

| Field | Value | Source |
|---|---|---|
| Eye `x,y` | 4308, −3291 | `se_tail` QA view (`REBUILD4_QA_CHECKLIST.md:70`) |
| Target (QA) | 4346, −3241 (yaw 37, from eye toward target) | checklist:70 |
| `eye_h` (QA) | 1.65 m — already station standard | checklist:70 |
| Lens (QA) | 18 | checklist:70 |
| Road name / `road_id` | **unknown** — no road record at this eye was read; SWARM calls it a road point but the evidence read here proves a camera eye, not centreline membership | — |
| `lat,lon` | **unknown** — derive via geo helpers as #11 | — |
| `face`/`shoot` (draft) | face from yaw 37 (NE quadrant per checklist:62 convention), shoot "SE Tier2 cluster" (PASS observable, checklist:70). No street/business names asserted | — |

Backup only (not a candidate without rework): `qa4_veg_east19`
(eye 4169,−3254, `REBUILD4_QA_CHECKLIST.md:80`) — `eye_h` **9 m**, target
is a vegetation window (4211,−3199), not a named vista. Copying it as a
station at 9 m or without re-aiming at 1.65 m fails the station standard.

### Validation checklist (per candidate, AGENTS photo rules)

AGENTS rules applied: Compare parks at a **photo spot, never at a pano**;
compare parks at exactly the station metres/yaw so a photo shot there
overlays frame-for-frame (`photo_spots.json:4`; `game.js:2804` indexes
`PHOTO_SPOTS`); confidence vocabulary `measured/seen/estimated/unknown` —
never call an estimate verified, never invent a value; a view passes only
when a render matches **allowed evidence** (own photos/video,
`reference/photos/` gitignored-local, or NAIP) **and the local scores it**
(critic advisory, user arbiter; below 8/10 fix what the user names); no
Google/Bing/Esri imagery shipped (Street View reference-only, never
committed/shipped).

- [ ] Eye confirmed **on a public road** (station definition,
      `photo_spots.json:4`): road record/`road_id` identified at the eye
      coord — currently `unknown` for both candidates; SE road name in
      particular must come from `data/world/` roads data, not this doc.
- [ ] Frame at 1.65 m eye / station yaw contains the named target
      (church+strip vista resp. SE cluster at the QA target coord) in a
      fresh render — QA PASS observable reproduced, not assumed.
- [ ] Compare-mode park at the station does not clip a building
      (camera-clamp behaviour, checklist §3 Camera).
- [ ] Local evidence shot exists at the same metres/yaw in
      `reference/photos/` (own photo/video) or render matches NAIP;
      **local's score ≥8 recorded** — this doc is not that score.
- [ ] `lat,lon` derived via geo helpers and recorded; frames not mixed.
- [ ] Stamp reachable by own motion in play mode (stamps never fire from
      compare/survival, `game.js:1309`) — station is on a rideable road,
      not only reachable by teleport.
- [ ] Record added to `data/photo_spots.json` `stations[]` only;
      `web/photo_spots.js` regenerated via `export_web_town.py`, not
      hand-edited; `n` = 11/12 does not collide with existing 1–10.
- [ ] Minimap (§1) shows the new spot hollow→filled on visit at the
      east-church capture point.

---

## §3 (SWARM S1) — Downtown-edge site promotion candidates

### Why (verified)

Boot picks `sites[0]` (`base.js:615`), which is
`us72-strip-placeholder` (`centre_m` 2180,−2650, `conf:"estimated"`, no
`metrics`, note "placeholder, needs visual approval"). The best-surveyed
record sits at index 1. Promotion mechanism (spec only, JSON-only per
SWARM S1): reorder `sites[]` so the chosen site is `sites[0]`, or point
boot selection at a named `id` — per-site archives stay keyed by site id
(SWARM S1; `selectSite` archive flow `base.js:656–671`). **Before editing**:
confirm no other consumer assumes `sites[0]` is the placeholder — this
light pass only grepped `base.js` boot; a repo-wide `sites[0]` check is
owed at implementation time.

### Candidates (from `data/game/base_sites.json`, verbatim metrics)

| | A `survey-downtown-edge` | B `survey-us72-strip-east` | C `us72-strip-placeholder` (incumbent) |
|---|---|---|---|
| Centre | 2306, −2572 | 2232, −2482 | 2180, −2650 |
| `conf` | `survey-estimated` | `survey-estimated` | `estimated` |
| Ground range | 0.152 m | 0.42 m (steeper) | **unknown** (no metrics) |
| Road | Wheeler Street `osm/way/7783606`, 5.5 m | Lee Street `osm/way/7785033`, 6.1 m | **unknown** |
| Loot 100/250 m | 11 / 58 | 6 / 61 (richest surveyed) | **unknown** |
| Water | 49.9 m, Neeley Branch | 166.4 m, Neeley Branch | **unknown** |
| Buildings 30 m / enclosed | 1 / 0.2 (only enclosed >0) | 0 / 0.0 | **unknown** |
| Record note | "Best all-round: flat, Wheeler St access, rich loot, creek 50m" | "Lee St/US-72 junction area north of the strip; highest loot count surveyed" | "placeholder, needs visual approval" |

Excluded for downtown-edge default: `survey-wheeler-lake-shore`
(1714.7,−2242.9) — loot 34/250 m and water 9 m but road distance 101.8 m
(paper-trail trade-off recorded in its own note); other surveyed sites
are off the downtown cluster (SWARM gap 2/5).

Recommendation (decision deferred to boss): **A first** on metrics
(flattest + road + water + enclosure in one record); B only if the boss
weights richest loot (61) over slope (0.42 m) and water distance (166 m);
C demoted/flagged either way — it has no metrics to defend the boot slot.
**Metrics alone do not promote any candidate** (all three notes carry
"needs visual approval"; SWARM proof bar).

### Boss visual-approval checklist (named existing QA views first)

Existing views are context, **none is a plot-centre view of A/B/C** in the
records read — that gap is the point of the NEW view below.

- [ ] `downtown_949` (eye 2264.8,−3012.9 → target 2288.7,−3015.2, yaw ~95,
      1.65 m; PASS "pulled face + sign legible", checklist:68): boss
      confirms downtown masses/signage read current. Note: eye is ~440 m
      south of A's centre (coords above) — proves district, not plot A.
- [ ] Photo #10 Wheeler St at Town Hall (2294.6,−2539.8, yaw 270,
      `photo_spots.json:16`): nearest existing station to A (~34 m by
      record coords); boss confirms Wheeler frontage/Town Hall frame
      matches A metrics (road 5.5 m, water/enclosure claims checked
      against the frame, not assumed into it).
- [ ] Photo #8 (2081,−2598, yaw 108) and #9 (2255,−2680, yaw 180),
      `photo_spots.json:14–15`: strip context for B/C; boss confirms no
      building/road conflict at B (Lee/US-72 junction) and C (strip
      placeholder plot) sightlines.
- [ ] Hall objective arrival (2318,−2568 r24, `game.js:6851–6853`;
      ~12.6 m from A's centre per `docs/SURVIVAL_PACING_AUDIT.md:109`):
      boss confirms first-run arrival reads A as the obvious hold-up.
- [ ] **NEW view required** (SWARM proof bar): `base_boot_downtown_edge` —
      eye on Wheeler St ~30 m from (2306,−2572) toward plot centre.
      Exact eye coord: **unknown** (SWARM gives offset, not a point;
      set it from the Wheeler Street road record at shoot time — do not
      invent). Pass: flat plot legible, no building/road conflict,
      matches survey metrics; minimap (§1) shows site dot + home label
      at spawn. Equivalent NEW plot views for B/C if boss prefers them:
      eye coords **unknown**, same rule.
- [ ] Boss scores the NEW view ≥8 against allowed evidence (own
      photo/NAIP; checklist §2 rules) and clears "needs visual approval"
      personally. Until then `conf` stays `survey-estimated` — do not
      upgrade confidence in JSON on metrics alone.
- [ ] After approval only: reorder `sites[]` (A or B first, C flagged),
      verify boot (`base.getSite().id`), minimap home label, and that
      per-site archives/loads still key by `id`.

---

## Sequencing & open unknowns

1. §3 boss plot view → promotion decision (unblocks §1 home label).
2. §1 minimap POI layer (data-only; needs the small loot accessor above).
3. §2 stations #11/#12: road-record + lat/lon derivation and boss yaw
   choice (eye coords already proven by QA views), then JSON + regen.

Open unknowns (owned, not invented): #11/#12 `lat,lon` and `road_id`;
#12 road name; #11 yaw 0-vs-71; NEW plot-view eye coords for A/B/C; any
other `sites[0]` consumer; scavenge loot accessor shape at edit time.

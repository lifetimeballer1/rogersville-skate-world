# SWARM3 — Photo station composition quality audit

Date: 2026-12-14 · Aspect: the 10 station records themselves (position / yaw / FOV vs
subject framing, on-road validity, heading↔text, xy≈GPS, rebuild #5 geometry, stamp radius).
Scope: read-only audit via the rogersville-world junction. No browser, no code edits;
distances/bearings computed from `data/photo_spots.json` + `data/world/roads.json` +
`buildings.json` (UTM, EPSG:26916) with `src/rogersville_world/geo.py`.
Flow UX (photo mode, compare controls, stamp toasts) is the photomode lane's
(`SWARM3_20261214_photomode.md`); this lane covers station *content* only.
Tree: junction HEAD `93fc92e`. Rebuild #5 artifacts: `town.json` 2026-12-14 16:43,
`rogersville_skate_world_chunked.glb` 20:49 — both *after* `data/photo_spots.json` (08:35).

## 0. Verdict: NEEDS RE-AIM (data only) — coordinates PASS, framing FAILS at 2 stations, UNVERIFIED at 3

- **xy≈GPS is excellent.** Re-projecting every lat/lon through both frames
  (`geo.latlon_to_meters` scene frame and `geo.utm_project` after `scene_to_utm`)
  lands ≤0.26 m from the stored x/y at all 10 stations (worst #8, 0.26 m; nine ≤0.12 m).
- **On-road is mostly true but means centreline, not shoulder.** Eight stations sit
  0–1.5 m from a road centreline (i.e. in a travelled lane); #8 is 7.3 m off the
  US-72 centreline (edge lane, half-width 8.5 m); #9 is 33.3 m off — in the fuel
  forecourt, contradicting the file's own "a point on a public road" (`data/photo_spots.json:4`).
- **Framing is not verified anywhere, and geometry proves two mismatches.** Compare locks
  FOV 75° vertical and pitch −0.86° for every station (`web/game.js:2814,6576-6577`).
  At the phone test aspect 390×844 portrait that is HFOV ≈39° (half-frame 19.4°).
  Station #10's named first subject (Town Hall) sits 150° off its yaw — behind the
  camera. Station #8 faces east "along the strip" while its shoot text names the
  *north* strip fronts (~90° left, out of frame). Station #3's house centre is at
  −18.8° from yaw, i.e. on the portrait frame edge.
- **The "validated" claim is one manual commit, not a test.** Commit `0f6b000`
  ("all 10 validated… spot9 lon corrected 94m") fixed stations by hand; the only
  automated check (`tests/test_world_data.py:91-101`) asserts count, yaw∈[0,359],
  a lat/lon bounding box, eye∈[1.0,2.0] and non-empty text. xy≈GPS, on-road,
  heading↔subject and occlusion are checked by nothing, so rebuild #5/#6 geometry
  drift can silently break a station (see R4).

## 1. Glossary (6)

| Term | Meaning here |
|---|---|
| Station | One record in `data/photo_spots.json` → `web/photo_spots.js`: scene-frame x/y, lat/lon, compass yaw, `face`/`shoot` text. Compare parks the eye at x/y + 1.65 m (`web/game.js:6576`). |
| Eye lock | Compare fixes eye height (1.65 m), yaw (station), pitch (−0.15 m over 10 m ≈ −0.86°) and FOV 75° vertical (`web/game.js:2814,6571-6577`). No per-station pitch/FOV field exists. |
| Centreline offset | Distance from station (scene→UTM) to the nearest `data/world/roads.json` segment; compared against half the road `width_m` to judge on-carriageway. |
| Stamp disc | `PHOTO_TOUR_RADIUS = 25` m (`web/game.js:1285`): position-only credit in play mode, no facing check (`:1309-1334`). |
| Frame-for-frame claim | `data/photo_spots.json:4` / `docs/PHOTO_LIST.md:9-10`: a photo at the station "overlays the render frame for frame". True only if capture FOV matches; at 390×844 portrait game HFOV≈39° vs a phone portrait photo HFOV≈53° — centred subjects align, edge subjects don't. |
| Subject bearing | Compass bearing from station to the building/subject named in `shoot` (nearest-building centre used as proxy where the subject is a frontage building; flagged as proxy). |

## 2. Per-station table

Road/edge/bearing figures computed 2026-12-14 (UTM). "Bld edge" = nearest building
footprint edge distance; no station is inside a footprint (point-in-polygon checked).

| # | GPS err | On-road (centreline dist / half-w) | Yaw vs `face` (compass) / vs road axis | Subject framing | Stamp disc | Verdict |
|---|---|---|---|---|---|---|
| 1 Turner Lane S end | 0.01 m | 0.01 m / 3.6 m — centreline | 0° "north" ✓; 3° off road axis (along-road vista) | Vista (church/houses north); nearest bld edge 59 m, irrelevant | Centreline pass stamps | PASS (vista; church bearing unverified) |
| 2 TL 1205 frontage | 0.04 m | 1.34 m / 3.1 m — in-lane | 214° "south-west" ✓ (11° off SW); 74° across road | House centre +11.5° off yaw, edge 26.6 m — inside portrait half-frame, near edge | Stamps on TL pass; disc overlaps #4 (44.2 m apart) | PASS |
| 3 TL 1295/Coleman | 0.02 m | 1.26 m / 3.1 m — in-lane | 216° "south-west" ✓; 69° across road | House centre −18.8° off yaw ≈ portrait edge (19.4° half) — half-clipped in portrait, fine landscape | Stamps on TL pass | EDGE RISK |
| 4 TL S1 west yard | 0.00 m | 0.02 m / 3.1 m — centreline | 200° "south-south-west" ✓ exact; 90° across road | Nearest bld +0.6° off yaw, edge 22.7 m — centred | Stamps on TL pass; shared lens with #2 | PASS (best station) |
| 5 TL mid-south bend | 0.02 m | 1.52 m / 3.1 m — in-lane | 278° "west" ✓ (8° off W); 0° off road axis (along-road) | Vista into bend; no building within 181 m — ditch/canopy frame, subject is the road | Stamps on TL pass | PASS (vista) |
| 6 TL east cluster | 0.12 m | 0.30 m / 3.1 m — centreline | 90° "east" ✓; 18° off road axis | "323 house/U-drive east" uncorroborated: nearest bld is 48 m *behind* (west). Woods wall east plausible | Stamps on TL pass | UNVERIFIED |
| 7 TL north terminus | 0.03 m | 0.03 m / 3.6 m — on County 92 centreline at junction | 180° "south" ✓; across Co.92, along TL south | Facing south, but nearest bld (edge 17 m) bears north/behind (−151°); "last houses" may be behind camera | Stamps at junction pass | UNVERIFIED |
| 8 US-72 16060 | 0.26 m | 7.32 m / 8.5 m — edge lane of trunk highway | 108° "east" ✓-ish (18° off E); 0° off road axis | Shoot names *north* strip fronts; north is ~90° left of yaw — out of portrait frame. Nearest bld centre bears 205° (south side) | Centreline pass stamps (7.3<25); disc extends past road edge into lots | FACE↔SHOOT MISMATCH |
| 9 US-72 fuel forecourt | 0.01 m | **33.3 m / 8.5 m — 24.8 m beyond carriageway edge, in forecourt** | 180° "south" ✓; 72° off road axis | Eye **0.85 m from building footprint edge** (osm/way/642668745; centre 6.4 m NE, behind). Canopy-south unverified; parked sedan at (2252,−2682) (`web/game.js:1552`) is 3.6 m SW of eye | **Centreline pass does NOT stamp (33.3>25)**; only edge-lane/forecourt detour does | HIGH RISK |
| 10 Wheeler/Town Hall | 0.00 m | 0.02 m / 4.75 m — centreline | 270° "west" ✓ compass, but road segment bears 1° — yaw is *across* Wheeler, not "along" it | **Town Hall centre (2317.7,−2553.1, `web/game.js:2077`) bears ~120° = 150° off yaw, behind camera.** First shoot item cannot be in frame at any aspect | Centreline pass stamps | FAIL (subject behind) |

Cross-checks that pass everywhere: yaw↔`face` compass words agree within ≤18° at all
10 stations; no station inside a building footprint; GPS errors ≤0.26 m in both frames.

## 3. Top 5 composition / validity risks

### R1 — Fixed eye lock vs named subjects: two proven mismatches, one edge case
Compare has exactly one framing: eye 1.65 m, station yaw, pitch −0.86°, FOV 75°
vertical (`web/game.js:2814,6571-6577`). At 390×844 portrait HFOV≈39°, so any subject
>19.4° off yaw is out of frame; pitch/FOV cannot be tuned per station because the data
has no such fields (`web/photo_spots.js:3-114`).
Evidence: #10 Town Hall bearing ≈120° vs yaw 270° (150° off — behind);
#8 "north strip fronts" (~0–45°) vs yaw 108° (≥63° off); #3 house centre −18.8°
vs half-frame 19.4° (centre on the edge). The frame-for-frame overlay claim
(`data/photo_spots.json:4`, `docs/PHOTO_LIST.md:9-10`) therefore fails at phone
aspect for edge subjects even where yaw/text agree.
Fix class: data-only re-aim (S/M below) — #10 yaw→Town Hall entrance bearing,
#8 yaw→north-east fronts or text→south fronts, #3 yaw 216°→~197° (house centre).

### R2 — Station #9 is off-road, wall-adjacent, and stamp-unreachable from the highway
#9 sits 33.3 m from the US-72 centreline (24.8 m past the carriageway edge), breaching
the file's "point on a public road" note (`data/photo_spots.json:4`) and the shoot-from-
the-road rule (`docs/PHOTO_LIST.md:3`). Its eye is 0.85 m from a building footprint edge
(osm/way/642668745) — inside the near-clip/blind-wall risk zone if rebuild #5/#6 hero
forecourt geometry shifts even 1 m (hero sets are hand-placed scene constants, not
derived from the OSM record). A parked sedan hard-coded at (2252,−2682)
(`web/game.js:1552`) stands 3.6 m south-west of the eye, inside the south frame.
Stamp geometry compounds it: 33.3 m > 25 m disc, so driving US-72 centreline past
the station never stamps — the one station you cannot earn by passing.
Fix class: data-only move to the forecourt drive aisle (≤20 m from centreline,
≥5 m clear of footprint) — re-aim slice M2.

### R3 — Validation is a manual commit, not a regression test
The only automated station test (`tests/test_world_data.py:91-101`) checks count ≥10,
unique `n`, yaw∈[0,359], lat∈[34.79,34.90], lon∈[−87.36,−87.26], eye∈[1.0,2.0],
non-empty `face`/`shoot`. It does not check xy≈GPS (either frame), centreline offset,
footprint clearance, yaw↔face agreement, or subject bearing. History shows why that
matters: commit `0f6b000` records fixing "spot9 lon corrected 94m, spot4 on-road out
of footprint, spot10 on Wheeler" by hand — a 94 m GPS error shipped until a human
noticed. Current errors (≤0.26 m) are good but unguarded; the next hand edit can
reintroduce a 94 m class error and CI will still pass.

### R4 — Rebuild #5 geometry post-dates the stations; nothing re-checks occlusion
Stations froze 2026-12-12 (`"built": "2026-12-12"`, file mtime 12-14 08:35);
rebuild #4 carried palette/vegetation/dressing and #5 re-exported terrain+town the
same afternoon/evening (checkpoints 2026-12-14 15:26 / 21:25). Roads/buildings are
OSM-static, so positions held — but dressing is placed by station-phase arithmetic
(pole/fence/tree lines land by phase, no junction/occlusion guard — see
`SWARM3_20261214_sightlines.md` R4), and hero TL/US-72 sets are hand-entered
constants. A single rebuild-#5 tree or pole crossing a fixed yaw occludes the
station's subject with no test or capture diff to notice. #2/#3/#4 (26.6/32.9/22.7 m
to their buildings, subjects in side yards) and #9 (0.85 m wall clearance) are the
most exposed sightlines.

### R5 — Stamp discs are decoupled from framed subjects (station-content angle)
The 25 m disc (`web/game.js:1285,1313`) credits position only — no facing check — so
#10 stamps while its subject is behind the compare yaw, and #8 stamps from the
centreline while its named fronts are out of frame. Pairwise: #2–#4 are 44.2 m apart
(< 2×25 m), so one midpoint position stamps both (one per frame, `:1334`) and a single
TL pass banks #2, #3 (143.5 m on, 1.26 m off centreline) and #4 — three of ten tour
credits from one 143 m stretch, while #9 (R2) cannot be earned from its highway at
all. Tour credit currently measures road miles driven, not stations framed.

## 4. Slices (proposed, not implemented — data-only unless marked L)

### S — yaw/text re-aim in `data/photo_spots.json` + regen `web/photo_spots.js`
1. **#10:** yaw 270°→~120°, `face` "south-east at the Town Hall entrance and Wheeler
   storefronts" (entrance bearing from station). Accept loss of the west vista —
   the strip west of Town Hall is already covered by #8/#9.
2. **#8:** either yaw 108°→~30° "north-east at the north strip fronts", or keep yaw
   and rewrite `shoot` to the south fronts actually in frame. Pick by which frontage
   the strip build actually dressed (capture decides, §5).
3. **#3:** yaw 216°→~197° so the 1295 house centre is mid-frame at portrait;
   `face` "south at the 1295 houses and shared drive".
Acceptance: regenerated `photo_spots.js` diff is yaw/text-only; §5 captures show
named subject inside frame with ≥10% width margin at 390×844.

### M — station moves (still `data/photo_spots.json` only)
4. **#9 relocate** to the forecourt drive aisle: ≤20 m from US-72 centreline (stamp
   reachable from edge lane), ≥5 m from any footprint, yaw kept south at canopy.
5. **#6/#7 verify-then-aim:** from rebuild-#5 captures, set yaw to the actual
   323-house/U-drive bearing (#6) and decide #7's primary subject (terminus houses
   north vs road south) — one of yaw or `face`/`shoot` text must change, they
   currently point apart.
6. **Codify R3 as a test** (`tests/test_world_data.py`): xy≈GPS ≤1 m in scene frame
   via `geo.latlon_to_meters`; centreline offset ≤ half-width+2 m except allowlisted
   #9 forecourt (≤20 m); footprint edge clearance ≥2 m; yaw↔compass-word agreement
   ≤22.5°. Fails today's #9/#10 (expected) and passes after S/M4.

### L — only if S+M land (needs `game.js` reader, out of data-only scope)
7. Per-station `pitch_deg`/`fov` fields consumed in compare (replaces the one-size
   eye lock) + a headless station-capture regression: render each station at
   390×844 after every rebuild, diff subjects. This is the durable R4 guard;
   until then §5 manual captures are the only occlusion check.

## 5. Proof bar — station captures at 390×844 (phone Safari / device is acceptance)

Baseline first (current stations), then after S/M. Previews on desktop are
supporting evidence only. Zero console errors throughout; HUD error line clean.

1. **Viewport:** 390×844 portrait, title → Photo spots, advance through all 10
   (compare bar per photomode lane). Screenshot each station; `#cmp-info` fully
   readable, station number/name/yaw/`face` legible.
2. **Per-station pass:** the first named subject in `shoot` is visibly inside the
   frame with ≥10% of width margin on both sides; no black/near-clip frame
   (wall/mesh within ~1 m of eye — #9 baseline expected to fail this);
   no dressing element (pole/tree/car) covering the subject centre.
3. **Stamp honesty:** drive (not teleport) the road centreline past each station:
   #1–#8, #10 stamp; #9 baseline does not (33.3 m > 25 m — record as R2 evidence),
   post-M4 it stamps from the edge lane. Riding through #2↔#4 midpoint stamps both
   — record, don't fix here (R5 is a design knob).
4. **After re-aim:** #10 capture shows Town Hall entrance in frame; #8 shows the
   fronts its (possibly rewritten) `shoot` names; #3 house fully inside portrait
   width. `data/photo_spots.json` ↔ `web/photo_spots.js` diff confirms data-only.
5. **Regression:** new M6 test green; existing `tests/test_world_data.py` green;
   `scripts/export_web_town.py` regen is byte-stable apart from station fields.

Skipped (CLOUD/LIGHT): no browser/device run — all bearings/distances above are
computed from repo data, not captured frames; subject identifications marked
"proxy/unverified" (#1 church, #6 323 house, #7 last houses, #9 canopy) need §5
captures to close. Risk: line numbers in `web/game.js` drift fast; re-grep the
cited symbols (`PHOTO_TOUR_RADIUS`, `compareSpot`, `updateCamera`) before acting.

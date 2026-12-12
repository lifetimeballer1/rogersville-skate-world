# Rogersville landmarks — source notes

Turner Lindsey road fix (2026-12-10, user-reported "roads raised higher than
the driveways"): the previous terrain pass (a) filled the ground up to road
level along every corridor, burying driveway aprons built on the natural DEM,
(b) smoothed the TL profile up to +1.5 m above natural ground at several lot
entrances, and (c) lifted whole 100 m+ OSM segments as "bridges" when a creek
crossed anywhere along them — a 136 m concrete-wall causeway past the TL-east
drive at (224, -695). Fixes, Turner Lindsey scoped: profile clamped to
±0.35 m of natural DEM outside bridges (`max_dem_deviation`), cut-only terrain
grading everywhere (never raise ground to the road), fixed shallow TL skirts,
and bridge lifts/decks confined to ±18 m of the actual water crossings
(`find_bridge_crossings`). Audit (`scripts/audit_road_terrain.py`): TL
0 buried / 0 submerged samples. Backup of the pre-fix world:
`rogersville_skate_world.blend.bak-pre-tl-roadfix-20261210-191322`.

Turner Lindsey perfection pass (same day, user-supplied USGS Rogersville
7.5' topo quad cross-checked): DEM regenerated at 20 m from terrarium z14
tiles (`scripts/fetch_dem_tiles.py`, ~8 m native; datum shift +0.89 m vs the
old 100 m grid, lake plane recalibrated to -32.1 to keep the same shoreline).
TL profile now sampled at 10 m with 5 smoothing passes and clamped to
±0.20 m of the new DEM; all 11 modeled driveways tie in within 0.20 m.
Drive paths rebuilt as ≤5 m chunks capped at road level + 1.5% entrance
grade (flush first segment, boxes extended into the ground), culvert boxes
seated flush the same way. Street View pano matches at 1295 (east/west) and
688 (west hollow) verified in Blender from the pano positions. Backup:
`rogersville_skate_world.blend.bak-pre-tl-perfectdem-20261210-192515`.
Drive ribbons were then rebuilt as continuous meshes (upward-wound,
raycast-verified normals) with terrain graded under the corridors; the
entrance allowance is flush for 3 m, then a 10% grade cap.

Facade spot-checks vs Street View (1295/1231/525/688 panos): TL-south E's
porch was on the wrong face — moved to the road-facing gable end
(front_axis x, +1) with porch support added for x-fronts in the tl_south
`_house`, detail-pass entry synced; N2 roof darkened (metal -> brown shingle
match). 1205 shop/garage, N1 brick ranch, TL-south A red-shutter front-gable
all confirmed against their panos.

Free-asset pass (user-approved cartoonish-but-accurate): Kenney Car Kit 3.1
(CC0 GLB sedan/SUV/truck, bodies recolored to accurate solid colors) and
Quaternius Ultimate Nature Pack (CC0 FBX CommonTree/PineTree) from OpenGameArt
direct zips, extracted to assets/imported/ and placed by
`build_stage_imported_assets` (5 cars at documented Street View spots incl.
N1 black truck and the 779 carport sedan; 9 trees at 1295/TL-south/north).
Poly Haven scanned trees rejected (60-950 MB geometry). Follow-up: all 26
mailboxes audited against the road centerline — 3 were on the pavement and
5 stranded mid-yard; all repositioned to just outside the shoulder beside
their drives. Trash-bin pairs added at 8 entrances (Street View evidence);
4 more hero trees (1295 yard x2, brick hall birch, 1205 pine).

Streetscape template (`build_stage_tl_streetscape`, the kit to reuse on other
roads): NE-side pole line every ~45 m with sagging wires (78 poles), wire
pasture fences along the open-field middle section (426 posts, gaps at
drives), culvert pipes under every modeled drive entrance (38), and green
street-name signs at the Lee St and Coleman Dr junctions.

Drive-through comparison pass (driver-height renders vs Street View at
matched spots): tree templates swapped to Quaternius CommonTree/PineTree
geometry (decimated to ~35% — GLB 89 MB -> 64 MB), white edge stripes removed
from the rural double-yellow atlas tile (stale packed-texture reload fixed),
gravel darkened to a realistic grey-brown, ditch strips narrowed, field
patches rebuilt as terrain-conforming grids, pole crossarms rotated across
the road. All 26 mailboxes re-audited clean at the shoulder.

8/10-vs-Street-View pass (2026-12-10, matched-pano Eevee renders at 1295,
1205, 688, 525 + SV thumbnails in audit_renders/): three scene-wide defects
found that explained most of the gap — (1) the default Sun light had
hide_render=True and the world was flat grey, so every render was washed
out: added `_setup_sky_and_sun` (Nishita sky, high SW sun energy 3.0,
exposure -0.25, bg strength 0.18). (2) ALL Quaternius FBX tree materials
imported with Principled Alpha = 0.0 + hashed blending, making every
imported/template tree invisible in render and GLB; `_fix_imported_materials`
(now run in save_compressed_world) sets Alpha 1.0, drops orphan Normal Map
nodes, and deepens Green/DarkGreen/Wood palette to saturated summer tones.
Verified: ALPHA_ZERO_MATS_REMAINING: [] after rebuild. (3) Kenney car wheels
rendered magenta (colormap texture lost on re-import/purge): wheels now get
a solid tire material in `_import_car`. Also: terrain switched from flat
mint solid to a tileable mottled-grass texture (assets/textures/
grass_ground.png via scripts/generate_grass_texture.py, world-XY UVs at
48 m/tile added to the terrain mesh); rural asphalt lightened from charcoal
(54,57,62) to weathered light grey (112,114,118) with speckle/cracks and
worn yellow paint in trim_atlas; hero-lot siding + metal roofs now sample
the trim_arch atlas (siding courses/metal seams read at pano distance) via
`_apply_lot_atlas_textures`, with gable-end UVs fixed to wall tiles
(skate_kit `_add_gable_roof` gable_tile_id; Tier1 passes wall_tile, lot
wrappers pass siding_white) so gables no longer sample the dark shingle
tile. 1205 wing gained road-facing windows/door + SE-face porch with dark
posts, garage east-end window/door + second north window; culvert pipes
were rotated 90 deg wrong (axis along the drive, on top of the ribbon) and
are now across the drive, buried 0.42 m. Cars added at documented spots:
1295 white SUV in the shared drive + red pickup at the grey house, 1205
white pickup west of the garage doors + white SUV in the SE yard (replacing
a misplaced dark SUV in the S1 garden). Tree-line infill at 1295 (west
field edge x3, behind-house row x3, east x2), 1205 west woods x3, brick
hall surround x2. Tests 23/23; blend 18.4 MB, GLB 75.3 MB.
Assistant honesty: scores vs SV at the matched panos are our judgement —
houses ~7.5-8 (massing/roofs/dormers/porches/shutters/siding courses all
present; window glass is flat dark), cars ~7.5 (correct type/color/place,
Kenney toy proportions, solid-color bodies), environment ~7.5-8 (sky/sun/
shadows, mottled grass, worn light asphalt, full tree lines; canopies are
low-poly Quaternius blobs per the accepted free-asset style). Not verified
in Godot lighting — Blender Eevee renders only.

Round 3 (same day, reviewer-directed fixes):
- Car cabin glass: upper cabin faces of each Kenney body (above beltline,
  flat roof excluded) get a dark glass shell (Mat_Imp_Glass) offset 12 mm
  proud, built in body-local space (`Imp_CarGlass_*`, all 8 cars), plus
  head/tail light boxes and bumpers at body extents (`Imp_CarDetail_*`),
  and clearcoat (Coat Weight 0.6) on body paint. Close-up verified.
- House window trim: detail pass front windows now get white casing strips
  (4 boxes, never a plate over the glass) + mullion cross, so flat dark
  glass reads as framed windows in close-ups (1295 porch, 688 front).
- Drive-entrance flare triangles SOLVED: root cause was terrain poking
  through the ribbon at entrances — stage-1 corridor grading used raw DEM
  heights while ribbons follow the road-capped _drive_base_z profile, so on
  banks the graded terrain sat above the ribbon and ribbon fragments read
  as grass-split triangles from driver height. Corridors now grade to
  _drive_base_z - 0.10 at 2 m densification (flush <3 m, then road+10%);
  ribbon flare capped at width+0.5 over 2 m, skirts 0.3 m out / clamped
  0.25-0.40 m deep, end caps added. 688 entrance re-rendered clean.
- Culvert pipes seat on _drive_base_z (flush) instead of raw DEM.
- Godot verification: GLB imported headlessly into a throwaway Godot 4.7.2
  project (exit 0) and instantiated by a SceneTree script:
  RESULT meshes=332 surfaces=490 textured_surfaces=106 glass_surfaces=14.
  (RID-leak warnings on exit are dummy-renderer noise from quit in _init.)
  Godot visual lighting NOT screenshot-verified (headless dummy renderer).
Re-score after round 3 (matched panos v9_* + close-ups v7/v8): houses ~8
(framed windows, siding, gables, porches, shutters, roofs all read at pano
and close-up range), cars ~8 at pano distance (glass cabins, lights,
bumpers, correct colors/places; Kenney proportions remain stylized),
environment ~8 (entrances clean, grass/sky/asphalt/tree lines hold at all
audited spots). Remaining known limits: canopy shapes are low-poly blobs,
GLB is 75 MB, Godot visuals unverified beyond import/instantiation.

Round 4 (reviewer-directed close-up fixes): car head/taillights shrunk
(0.40x0.16 -> 0.26x0.12 local) and inset flush (front face ~1 cm local
behind the nose/tail plane, narrower 84%-width, shallower, higher bumpers;
headlight paint darkened) — verified in v10_car_front/v10_car_rear vs the
oversized protruding blocks in v7. 688 window glass darkened everywhere
(Mat_Lot_Glass (0.04,0.07,0.11) metallic 0.1 rough 0.18 -> (0.015,0.025,0.04)
roughness 0.35 metallic 0, all 7 stage sites): v10_688close now shows dark
panes with white mullion crosses instead of washed-out grey. 8/10 remains
PENDING USER DRIVE-THROUGH VERDICT — self-scores above are not treated as
established until the user drives the corridor and scores it.

User drive-through verdict (2026-12-10): "Close — minor fixes", priorities
named: tree canopies + roads/driveways alignment. Round 5 (satellite audit:
90-tile z18 mosaic audit_renders/sat_tl_z18.png vs Blender ortho, matched
pairs pair_1295/1205/688/525):
- Road centerlines/widths align with satellite trace; driveway POSITIONS
  align, but materials were wrong: dirt drives rendered bright concrete.
  Added Mat_Lot_Dirt (brown-grey) for tlsouth A/B/C/F/G + tl-east 217/323
  drives (SouthE shared drive switched to Trim_Roads concrete tile);
  _drive_path gained mat_idx in tlsouth/tlrem/tl-east.
- Detail-pass field-patch rectangles (hard-edged grey slabs in top view)
  removed; streetscape conforming patches kept (+0.05 z offset).
- Grass texture tile 48 m -> 110 m (quilt repetition gone at top view).
- Woods blocks from the mosaic: 52 Imp trees in 5 satellite forest rects
  (central strip, west of 1295 excl. pond, south of 688, east woods, north
  of N1/N2), seeded jitter.
- Canopies: template decimation 35% -> 50% (728/492 verts; re-decimation
  guard threshold raised to 1000 so saved templates are not re-decimated
  per rebuild) + canopy reshape (verts above 45% height stretched x1.30 z,
  x0.94 xy) in templates and _place_tree, so crowns read oval/full instead
  of flat discs. GLB 89.1 MB. Tests 23/23. 8/10 STILL PENDING user
  re-score after this round.

User re-score (2026-12-10, after round 5): "8/10 or better" for houses,
cars, and environment vs Street View. Objective met. Remaining known
limits (accepted): low-poly stylized canopies/Kenney cars per the
free-asset style decision, GLB 89 MB, Godot visuals verified only by
headless import/instantiation (332 meshes, exit 0) — in-engine lighting
check still recommended before Godot gameplay work.

Driveway cohesion pass (same day, user: "driveways overlap the road"): every
TL entrance moved to just outside the shoulder (lateral = outer edge +1.2 m,
centerline-projected per lot), widths narrowed to 3.6-3.8 m, and drives
rebuilt as continuous terrain-following ribbons (`_add_drive_ribbon`: 2 m
stations, per-edge heights, sloped skirts buried into graded ground, flush
entrance segment, tapered flare). Terrain clearance band narrowed 6 m -> 2.5 m
(blend 18 m -> 14 m) so drives beside the road sit on natural banks instead of
a flat shelf; culvert boxes buried under the drives. TL audit still 0 buried
samples. Verified from the 1295, TL-east B, and TL-south E entrances.
Drive corridors are also graded/subdivided in stage 1 (`DRIVE_CORRIDORS`,
mirrors the lot-stage paths) and house pads extended into the ground, so
ribbons sit on the mesh even on convex slopes; entrance allowance is a 10%
grade from road level after a 3 m flush apron.

Provenance for the Tier 1 hero placements in `build_stage_tier1_landmarks`
(`src/rogersville_world/blender_scene.py`):

- Building positions/massing come from OpenStreetMap footprints in
  `data/rogersville_osm.json` (merged Tier 1 mesh: 928 buildings).
- Hero skate plazas are placed at the known street addresses, converted to
  project meters:
  - Rogersville UMC, 51 Turner Lindsey Rd (~1110, -1100)
  - Town Hall / fountain plaza, 50 Wheeler St (~2318, -2540)
  - Rogersville Public Library, 74 Bank St (~2527, -2608)
  - Lauderdale County High School, 201 Cedar St (~2460, -2226)
  - US-72 commercial strip lots and the parks in `osm["parks"]`
    (Heritage Park, Lovers Lane Public Park, Graceland Park)

## 1205 Turner Lindsey Rd — detail start point (2026-12-10)

- Address pin: 34.841952, -87.3178614 → project meters (150.2, -702.7), z ≈ -19.3.
- Street View pano on Turner Lindsey Rd in front of the lot:
  panoid `NHTOGpp8CWcjpM_A4sNYnA` at 34.8422395, -87.3177159 → (163.5, -670.9).
  Blender Camera parked there (+2.6 m), aimed at the house footprint center.
- OSM footprints near the pin: main house (148.5, -707.7), shed/carport
  (137.2, -695.7), west neighbor (112.1, -683.8), east outbuilding (217.1, -716.4),
  long south-yard shed (144.8, -775.8). House is ~41 m south of the road centerline;
  road point nearest the house ≈ (145.5, -666.7).
- Street View / place-photo detail inventory (summer imagery):
  - Single-story house, brown shingle gable roof, beige siding, covered porch with
    red posts, attached 2-car garage with white doors facing the road (north).
  - Wide light-gravel driveway from Turner Lindsey Rd south to the house/garage;
    mailbox on a post and a grey wheeled trash bin at the road edge by the drive.
  - Open carport + small shed west of the house (lean-to with stored items).
  - Large pine in the front yard near the mailbox; mature oaks west/behind the shed;
    open grass field north across the road, tree line beyond; neighbor houses
    east and west along the road.
  - Utility poles with overhead lines along the road; double-yellow centerline.
  - White SUV/hatchback parked in the side yard (satellite, winter imagery, also
    shows vehicles and a log/lumber shed in the south yard).
- Not yet modeled at this lot: gravel driveway, mailbox, trash bin, yard trees,
  carport/shed detailing, utility poles/lines, porch/garage-door detail.

### 1205 revision (2026-12-10, second pass)

Close Street View (west-road pano `AGe2KHy_unnuk2CHUiK76w`, yaw 140/180) plus the
20z satellite corrected the first-pass interpretation:
- The west polygon (127.5..147.0, -704.3..-687.1) is a **detached garage**, not a
  shed: 2 white doors on the WNW gable end, grey metal roof, side door + windows
  on the south wall. A white pickup parks west of the doors; the big pine is
  further west at ~(128, -682), not at (141, -684).
- The main house polygon decomposes into a main block (147.0, -712.3; 9.3 x 11.5 m,
  brown roof ridge N-S, brick chimney) + north wing (152.4, -701.7; 13.1 x 9.4 m,
  long axis 76.3 deg, brown roof). Entry door + shuttered windows on the north
  face; round foundation shrubs (entry, east wall, south wall).
- South polygon (134.0..152.6, -781.1..-766.4) is a barn/outbuilding; log piles
  sit in its north yard ~(142-148, -762). Vehicles (satellite) park SE of the
  house ~(163..171, -748..-756) on a dirt patch.
- Google Earth web was attempted for dimensions but stays behind a promo modal
  in this browser; dimensions above are from the OSM traced footprint polygons
  cross-checked against Maps satellite at 20z (wing/garage roof orientation and
  spacing agree) and Street View close-ups for facade detail.

### 1295 Turner Lindsey Rd — cluster start (2026-12-10)

- Pin 34.8422732, -87.3193551 → meters (13.8, -667.2), z ≈ -18.9. ~38 m south
  of the Turner Lindsey centerline near the Coleman Dr bend (Coleman meets
  Turner Lindsey at ~(118, -657)). Street View pano `klWRNsILAXg32G7ka4hhuQ`
  at 34.8426129, -87.3192203 → (26.1, -629.6); Blender Camera parked there.
- Buildings (OSM polygons): white house at the pin (13.1, -666.7; 14.5 x 11.6 m,
  axis -8.9 deg — two-story, brown roof, 2 front dormers, full-width porch,
  shuttered windows); grey house west (-19.9, -664.7; ~16 x 12.5 m, brick,
  grey metal roof, 2 white dormers, east porch); long barn SW labelled 1535
  (-12.4, -684.6; 18.5 x 9.5 m, axis -60.3 deg, metal roof). All three excluded
  from Tier 1 massing and rebuilt in `build_stage_lot_1295`.
- Concrete drive from Turner Lindsey (~(30, -635) road edge) south between the
  houses, pad along both fronts; white SUV + red pickup parked on it; mailbox
  at the entrance; post-and-rail fence on the west field edge; big oak between
  the houses ~(0, -670) triangulated from pano bearings.
- **Road audit:** Turner Lindsey is a rural two-lane here — satellite scale
  (50 ft bar) puts pavement at ~20 ft (6.2 m), double-yellow centerline, no
  edge lines, no sidewalks/curbs, grass shoulders. Implemented as
  `is_rural_turner_lindsey` (avg segment y > -750) with a 6.2 m Tier-2-profile
  ribbon (double-yellow tile, asphalt edge). Known refinement pending: the
  classifier averages over the whole clipped way, so the southern suburban
  approach also went rural — split per subsegment when that cluster is audited.
- Winter satellite shows dark patches SW of the houses (possible burn/dirt
  areas) — not modeled; summer Street View shows clean field/fence there.

### 1295 pad correction + detail benchmark (2026-12-10)

Mistake found in review: the first 1295 pass ran one long concrete pad across
both house fronts, which reads as a sidewalk. Satellite/Street View show
concrete only in (a) the entrance drive from Turner Lindsey and (b) the pad
in front of the grey house; the white house front is lawn to its porch.
Fixed by tracing the drive as a path from the (new rural) road edge and
padding only the grey-house front. **Rule for all future lots: pads/drives
are traced from the satellite concrete outline per lot — never guessed as a
rectangle across a frontage.**

Detail benchmark set by these two lots (1205 + 1295) — every later lot gets
the same checklist before it counts as done:
- [x] Road cross-section audited (width/markings/shoulder) and rebuilt to it
- [x] Buildings from OSM polygons, excluded from generic massing, decomposed
- [x] Roofs: pitch, ridge direction, color/material per Street View
- [x] Facade: window/door/shutter count + positions, dormers, porch form,
      chimney, foundation shrubs
- [x] Outbuildings/garage/carport/barn with doors on the correct faces
- [x] Drive traced from satellite outline, entrance aligned to road edge,
      mailbox/bin on the drive centerline at the road edge
- [x] Utility poles at road-edge offset with crossarms, wires, transformers
- [x] Trees at satellite canopy centers / pano triangulations, clear of roofs
- [x] Vehicles only where photographed, type/color/orientation as seen
- [x] Fences/shrubs/yard props only where visible in imagery
- [x] Parked-camera vs Street View + top view vs satellite verified visually

### 1535 Turner Lindsey Rd — the long building SW of 1295 (2026-12-10)

- Pin 34.8421145, -87.3196519 → meters (-13.3, -684.7), exactly the long
  OSM polygon (-12.4, -684.6; 18.5 x 9.5 m, axis -60.3 deg) previously modeled
  as a barn in the 1295 pass. User identifies it as the house beside 1295, so
  it is now treated as **the 1535 house**: light siding walls, grey metal roof
  (satellite), residential east facade facing the shared drive — entry door +
  small porch at the north portion, windows flanking the existing big door
  (kept as its garage-style door), west-side windows, south gable window.
  Its east facade is never visible from Turner Lindsey (behind the grey house
  and oaks), so facade detailing follows the polygon + satellite only.
- **Drive correction #2:** the shared concrete drive actually enters Turner
  Lindsey on the WEST at ~( -14, -623) by the Coleman bend — satellite stem
  heading north from the houses and the flared apron in the west pano
  (`SbyEacTEeT2dMuMOjQmgYQ`, yaw 150) — not the east entrance modeled in the
  1295 first pass. Drive re-traced: flared apron + stem south past the east
  side of 1535 to the grey-house pad, plus a spur to the 1535 front pad.
  Mailbox moved to the west entrance (-18, -626). The big NW-corner oak in
  both west panos sits at ~(-34, -642) (moved from (-38, -672)).
- Camera parked at the drive entrance (-14, -623) looking south down the
  drive (matches the 1535 place-panel photo composition).

### Road audit + game-dev skills applied (2026-12-10)

Skills check: the external find-skill catalogue has nothing for
Godot/skate/roads (1 unrelated web-game skill). The installed studio skills
that apply are `godot-3d-essentials`, `godot-physics` (both loaded), plus
`perf-profile` / `asset-audit` / `prototype` / `godot-export` for later.
Godot-import rules carried forward from those skills:
- Import needs DirectionalLight3D sun + WorldEnvironment sky/ambient
  (filmic) or the scene renders black; our baked transforms (no non-uniform
  object scale on merged meshes) also satisfy the physics-scale pitfall.
- Roads/terrain/buildings become StaticBody3D + ConcavePolygonShape3D.
  Under Jolt (Godot 4.6+ default) raycast `face_index` is always -1, so
  skate-surface tagging must use collision layers/Areas, not faces; fast
  skaters need CCD or raycast ground checks against tunneling.
- The single 16 km terrain mesh and 38 MB GLB (277k polys, vertex-split by
  per-face trim UVs) argue for chunked colliders/tiles at Godot import time
  (prototype phase), not one concave shape for the whole map.

Road audit numbers (builder classification replicated in Python):
- Centerline: Tier1 52.8 km (149 pieces, widths 4.5/7.2/9.5/14 m),
  Tier2 251.4 km (444 pieces, mostly 4.5 m service/track/footway and 6.2 m),
  rural Turner Lindsey 3.9 km (6.2 m double-yellow).
- Footway/path ways currently become 4.5 m ribbons — refine per highway type
  in the next road pass; downtown Tier1 7.2 m + sidewalks are unaudited
  per street (Phase 4).
- **Kink found and fixed:** Turner Lindsey profile had a 0.111 grade jump
  (one-point pit from index-weighted smoothing over dense OSM nodes) at
  (-259, -580), max grade -12.6% there. Added a distance-aware grade-jump
  limiter (max change 0.04/sample, bridge points untouched) in
  `smooth_road_profile`; re-audit: max jump 0.036, that spot now -5.4%
  smooth roll. Remaining steepest sustained grade 7.3% at (-89, 522)
  with jump 0.036 — real hill, acceptable.
- Whole-way classification risk: long OSM ways (Turner Lindsey 3.9 km,
  County 76 6.9 km, County 86 5.4 km) are classified as one piece; future
  audits should split at intersections/character changes.

### Infill lots between 1205 and 1295 (2026-12-10)

Only three OSM buildings sit between the hero lots (both sides of the road):
- **S1 south (112.1, -683.8)**, 17.1 x 12.9 m, axis 154.8 deg: light siding,
  brown roof ridge WNW-ESE, chimney, TV antenna, shuttered front windows,
  small porch at the west-center door (pano `7nFaCwh3jU_s2Ld26S7G8Q` yaw195).
  Red tractor parked west of the front yard (moved off the fence line after
  first placement overlapped it), garden plot with bush spheres + stakes NE
  of the house at ~(84, -666), post-and-rail fence on the west yard line,
  dirt drive from the Turner Lindsey south edge (104, -656) to the front-east
  corner, mailbox at the entrance.
- **N1 north-west (15.8, -569.1)**, 17.8 x 21.3 m, axis 85 deg: single-story
  BRICK ranch, light metal roof ridge E-W, concrete drive with flared apron
  from Turner Lindsey (~(17, -626)) curving north to a front pad, distinctive
  WHITE mailbox at the entrance, tall pine west of the drive + big oak east
  with shrub bed (pano `yXRkOwIYkBWADA8_RVTiOA`).
- **N2 north-east (83.7, -574.8)**, 17.2 x 22.0 m, axis 85.8 deg: white house,
  grey roof ridge E-W, projecting front gable with tall window on the east
  front, white vinyl fence west side, concrete drive from Turner Lindsey
  (~(96, -647)) north to an east-side pad, dark pickup + white SUV parked
  east (panos yaw15/yaw20). The rest of the stretch is open field both sides —
  no invented buildings there.
All three excluded from Tier 1 massing and rebuilt in
`build_stage_infill_1205_1295` (658 detail faces, 12 trees, 12 shrubs).
Camera parked at the mid-road pano spot (92, -649) aimed at S1.

### Roads/sidewalks/driveways top-view audit (2026-12-10)

Method: temporary ortho AuditCam top views at the same centers/scales as
Google satellite screenshots (TL/Coleman corridor and downtown/US-72),
compared feature by feature. Fixes applied from that comparison:

- **Coleman Dr** was a 7.2 m road with dashed line + 3 m sidewalks both
  sides; satellite shows a narrow ~4-5 m unmarked rural track ending in a
  T at Turner Lindsey. Now rural profile (`is_rural_road` in geo.py):
  4.8 m, plain asphalt (no centerline), asphalt edge, no sidewalks.
- **US-72 town segment** was 14 m + concrete sidewalks; satellite shows a
  wide undivided highway (~17 m pavement) with grass/commercial frontage
  and no sidewalks. Now highway profile: 17 m, double-yellow, asphalt
  shoulders, no sidewalks. Tier-2 US-72 keeps 12 m but with double-yellow
  + asphalt shoulders (was dashed + concrete).
- **Town Tier-1 streets** (Wheeler/Lee/etc.): sidewalks 3.0 m → 1.5 m;
  satellite total corridor ~10 m vs our previous ~13.4 m.
- **Flat commercial roofs** rendered red-brick because the Tier-1 builder
  used the `brick_red` tile as a roof slab; now `concrete_wall` grey
  membrane (pitched roofs already used the dark `roof_shingle` tile).
- Bridge sub-span decks: rural/trunk branches initially dropped them
  (bridges 78→70 in the first rebuild); restored via a shared post-branch
  block (now 89, incl. Turner Lindsey creek decks that Tier-1 never had).
- **Driveway connections verified against the asphalt edge** (top view):
  1295 west-entrance flare trimmed to start at the edge (-14, -626);
  1205 neighbor drives extended — west neighbor segments stopped 3.6 m
  short of the pavement, east neighbor 5.6 m short; both now overlap the
  edge. S1/N1/N2 entrances computed from centerline + perpendicular edge
  offset and checked in the top views.
- **Farm pond** west along Turner Lindsey (satellite, ~( -150, -642),
  ~38 x 25 m) was missing entirely; added as a water ellipse with dropped
  rim skirt in the 1295 detail buffer.

Still open from the top views (known, Phase 4): downtown/US-72 parking-lot
surfaces are green terrain in Blender vs asphalt in satellite; some generic
Tier-1 building rotations are off for L-shaped footprints; per-street
sidewalk presence downtown still needs Street View confirmation per block.

### Smaller map + real terrain DEM (2026-12-10)

User directive: shrink the world to Rogersville city limits + all of Turner
Lindsey + connecting roads; everything else excluded.

- **Focus rect** `FOCUS_RECT = (-700, 3900, -3500, 1900)` project meters
  (~4.6 x 5.4 km): polygon clipping for roads/water (`clip_polyline_to_rect`
  in geo.py), rect-bounded terrain mesh (24 m core / 80 m outside), rect
  filters for Tier-2 buildings/trees/canopy. Result: `.blend` 8.8 MB ->
  3.26 MB, GLB 38 MB -> 14.2 MB, Tier-2 buildings 3872 -> 586, roadside
  trees 900 -> 335. Roads clipped at the rect edge end cleanly (verified in
  full-extent top view); downtown/US-72/Turner Lindsey/Coleman all inside.
- **Terrain DEM replaced:** the old 500 m Open-Elevation grid (34x34) made
  the world nearly flat. New grid sampled at 100 m from public terrarium
  elevation tiles (z12, ~31 m native pixels; origin 205.6 m ASL, relative
  range -54..+43 m) via a pure-Python PNG decoder — same sampler schema.
  Turner Lindsey grades re-audited on the new DEM: max jump 0.039 (limiter
  holds), steepest sustained grade 8.1% (real rolls now visible).
- **Water level re-based** for the new DEM: plane at relative -33 m
  (lake surface ~171 m ASL) as a rect-exact quad (a disc overhung the
  terrain edge in top view). Underwater skip thresholds updated -56 -> -32.5.
- **1295 shared drive re-traced a second time** from the 20z satellite:
  entrance flare at (-24, -623), stem curves south-east to a concrete pad
  south-east of the white house, connector west along the fronts, spur south
  to the 1535 pad. (Earlier west-entrance stem at x=-14 was still ~15 m too
  far west at its south end; the east-entrance first pass was also wrong.)
  Mailbox now at (-28, -627) by the actual entrance.

### Turner Lindsey east cluster, chainage 800-950 m (2026-12-10)

Full TL frontage inventory (chainage from the Lee St south terminus):
hero lots now cover chainage ~800-1180 m; remaining generic fronting
buildings are chainage 0-800 m (18, toward Lee St) and 3021-3900 m
(11, north settlement). Built this pass, nearest-first east of 1205:

- **(217.1, -716.4) south**, 20.3 x 10.0 m, axis 169 deg: light siding,
  brown roof, shuttered windows on the NE (road) face, brick chimney,
  dirt drive from the TL south edge (224, -695), mailbox at the entrance.
- **(322.7, -753.2) south**, 24.0 x 10.9 m, axis 172 deg: light siding,
  near-black roof (satellite), front door/windows on the NE face, and the
  satellite-visible **U-shaped dirt drive** looping its east side from
  Turner Lindsey (329, -728) south to (325, -795) with a front pad.
- **(316.5, -779.6) south**, 13.4 x 10.6 m, axis -91 deg: house behind the
  (323) house, east-facing front (local +y) toward a spur off the U-drive.
- **(361.0, -683.6) north**, 27.8 x 16.0 m, axis -14 deg (satellite label
  1078): large white house, grey metal roof, chimney, south front with
  door + 4 shuttered windows, drive from the TL north edge (362, -732)
  north along its east side to a front pad.
This stretch is dense woods — Street View panos at (276, -708) show canopy
and road, not facades, so facade detail is polygon + satellite only and
trees are placed at satellite canopy positions (approx). Camera parked at
(276, -708) aimed at the (323) house.

### Turner Lindsey detail pass (2026-12-10)

User directive: way more detail, calibrated on this corridor before applying
elsewhere. `build_stage_tl_detail_pass` adds an evidence-based small-detail
layer over all 13 hero footprint boxes on Turner Lindsey (1205 main/wing/
garage, 1295 white/grey/1535, infill S1/N1/N2, TL-east four), computed from
the same polygon/door/window data the lot stages used — no guessed positions:

- Per building: foundation skirt stem, eave gutters + front downspouts,
  ridge cap, roof vent, AC condenser with fan top, firewood stack (houses),
  window sills, electric meter + conduit beside the door, door step.
- Porch railings with balusters and a gap at each door (1295 white full
  porch, grey-house east porch, S1 porch, 1205 main porch) — verified in a
  close-up at the 1295 white porch (rail, balusters, gutter, dormer, shrubs).
- Corridor: ditch lines both sides of Turner Lindsey following the smoothed
  centerline (416 segments), asphalt patch repairs (30), concrete culvert
  boxes at all 10 modeled driveway entrances, fallow field patches from
  satellite divisions, stop sign for Coleman Dr traffic at the junction.
New total detail faces +4,734. Installed Blender skill set now also informs
this layer (environment-artist / prop-artist / qa-review); the benchmark
checklist above remains the acceptance bar for later clusters.

1295 white-house correction (same day, Street View re-check at yaw205):
the east section is a two-story FRONT cross-gable (peak window, siding
gable triangle), not a second dormer — rebuilt as a projecting gable box
with its own N-S gable roof; single west dormer remains. Siding brightened
(linear 0.70/0.68/0.63) to match the near-white walls in photos; gable ends
now use siding/brick material instead of roof color (`_add_gable_roof`
gable_mat_idx, wrappers default to siding, N1 brick). S1 shutters are
brick-red per its pano; its fence shifted to x=93, tractor to (88, -670),
big tree to (78, -690), all from pano bearing triangulation.

### Turner Lindsey south cluster, chainage 465-808 m (2026-12-10)

Seven more fronting buildings built (`build_stage_tl_south_465_808`, plus
detail-pass entries; detail houses now 20):
- A (687.9, -791.9) north: white house, RED shutters (pano 9b8jPcGynjUYI1xYdJi81Q
  yaw0), central front-gable projection with steps (mirrors the 1295 pattern),
  foundation shrubs, tall pines behind; shed B (693.8, -766.8) behind it with a
  spur drive from A's drive.
- C (587.2, -761.7) north: large BRICK hall (30 m), dark grey roof, south front
  with door + 4 windows, trees around (pano IznnAEbB5pMXEJ89Qx6YvQ yaw70).
- D shed (538.7, -830.2) + E house (534.1, -818.2) south: E has a full-width
  porch on its east face (pano yaw190); shared concrete entrance drive with
  white-post mailbox; F (518.0, -836.4) and G (460.6, -830.5) south houses
  behind them, fronts on their north ends, drives traced from road-edge math.
- Wire fence along the south side of Turner Lindsey through this stretch
  (pano evidence: posts + 2 wires at ~6 m offset, chainage ~480-720 m segment).
Brick and metal-roof material colors deepened after the first render read
barn-red/washed-white (linear brick 0.10/0.03/0.022, roof metal 0.20 grey).
Remaining Turner Lindsey frontage: chainage 0-465 m (7 buildings toward
Lee St) and 3021-3900 m (11, north settlement).

Honesty note (2026-12-10 finish pass): a dedicated Google Maps visual-recon
session (lane counts, awnings, parking-lot striping, plaza stair layouts)
was **not** completed. Plaza pads, stairs, rails, ledges and parking blocks
are placed from the OSM footprints/address coordinates above at the
spec's skate-flow proportions, not traced from Maps imagery. A visual
pass against Google Maps is recommended before treating these as
survey-accurate; expect overlaps where a plaza pad meets a large OSM
building footprint (e.g. downtown Wheeler St).

Master prompt adoption (2026-12-11): user supplied a full reconstruction
master prompt (Rogersville + Turner Lindsey, sections 1-13 + exterior-detail
decision). Standing record now in docs/RECONSTRUCTION_CONFIDENCE.md.
Verified this session: TL endpoints from OSM way 7774667 (south Turner Lane,
north Lauderdale County 92; 3900.4 m); geodesy audit (scripts/audit_geodesy.py,
data/geodesy_audit.json) — legacy equirect frame diverges from EPSG:26916 by
max 6.9 m on TL, UTM helpers added to geo.py (migration is a defined future
phase, not half-applied); collision stage + separate rogersville_collision.glb
(1515 focus footprints + 6 road copies, excluded from visual GLB via verified
glTF_not_exported dual membership); section-9 master collections via
organize_master_collections (04/05/07 empty by merged-mesh construction);
two consecutive full run_all rebuilds clean (401 objects, tests 26/26).
Road/terrain audit re-run: TL 0 buried/0 submerged, 3 pavement samples remain
on US-72/id=1545394943, 3515 skirt gaps network-wide. Next section in
priority order: US-72/downtown hero pass.

US-72/downtown hero section (2026-12-11, master-prompt priority 1):
scripts/fetch_satellite_us72.py mosaic (468 z18 tiles, sat_us72_z18.png) +
matched pairs (pair_us72_*): road/building/pad alignment verified in plan.
build_stage_us72_hero parametrically rebuilds all 54 buildings <55 m of the
US-72 centerline in FOCUS_RECT on OSM footprints (commercial parapet/
storefront/sign/HVAC, Shell+Marathon canopies/pumps, Economy Inn balcony,
Rogersville Tire doors, Minnow Bucket, west/east pitched houses) with
parking pads + drive aprons; excluded from Tier1 generic (885->842) and
Tier2 via shared _us72_frontage_records. Front-face scoring =
alignment x squared face-length (fixed motel-vs-Marathon axis errors found
in v1-v4 renders; fronts verified in us72_v2/v5/v7). No downtown Street
View panoids obtainable (CBK 404) — materials/signage class C/D, footprints/
pads class B. Skirt/pavement fixes: compute_skirt_drops bury 0.25->0.85 m +
neighbor-max +/-2, TL fixed drops 0.6/0.8->1.0/1.2, non-TL profile lift
+0.05/+0.08 (mirrored in audit replica). Audit re-run: TL 0/0/0; network
3518->809 findings (2 flush pavement samples remain, pavement above terrain
at both; 807 skirt gaps, none on TL). Tests 26/26. Details and revised
numbers in docs/RECONSTRUCTION_CONFIDENCE.md.

Standing workflow + SV-360 round at 16060 AL-2 (2026-12-11, user directive:
at every delivered viewpoint, pull the exact Street View 360, render
Blender at the same spot/heading, compare all directions, fix until close):
panoid wZEPcZNNGQpiySGHbagjJw (Sep 2026) resolved via Google Maps in the
in-app browser (CBK ll-search and keyless metadata API are dead; thumbnail
API works with panoid). scripts/fetch_streetview_us72.py saves
audit_renders/sv16060_yaw*.png (local only); Blender matched renders
bl16060_yaw*.png from pano project (2081,-2598). Three fix rounds driven by
the comparison: US-72 south pole line + 5 wires (179 poles), 28 parked
cars in lots, conforming terrain-following pads, material overrides
(Foodland tan 642669329, market dark fascia+green 642668743, grey+red
stripe 642668741, Advance grey 646104208), route-shield/speed signs, lot
lights, 21 trees, continuous faded double-yellow, white trunk edge lines,
hero inventory 54->74 (62 m + setbacks). Independent QA subagent scored
the pre-fix iteration E/N/S/W 4/3/2/4; post-fix self-assessment ~7/6.5/6.5/7
(user verdict pending). Godot 4.7.2 headless import+instantiation of the
current GLBs verified in a throwaway project (visual 617 nodes/580 meshes/
1,478,631 tris, AABB as predicted; collision 7 meshes/102,286 tris).
Muse-Spark crew subagent was unavailable (model skipped); QA + Godot
subagents completed read-only. GLB now 99.2 MB — size optimization pending.

Round 4 (2026-12-11; user verdict on round-3 state: Below 7/10 at 16060
AL-2): 7 wires per span (was 5), manual south pole repositioned to
(2083,-2616) so it stands in the south-view foreground with wires
overhead, 3 large trees in the north lot frontage (SV yaw0 canopies
occlude the strip), +3 lot cars. Blender viewport parked at the pano in
Rendered shading. Post-round-4 self-assessment ~7/6.5/7/7 (E/N/S/W);
user re-score pending. Godot windowed drive-test (shots + collision
raycasts in throwaway project) running at time of writing.

Round 5 (2026-12-11; user direction: buildings/cars must match the real
ones — colors, names, vehicle types; this spot is the map template):
procedural vehicle archetypes (vehicles.py: sedan/pickup/SUV extruded
side profiles at manufacturer dimensions, dark hubs/glass) replace the
Kenney imports on US-72 (28 cars, one merged fleet mesh, GLB shrank
99.2->96.8 MB); TL Kenney cars not yet swapped. Real sign textures
(scripts/generate_sign_textures.py: FOODLAND, Dollar General Market,
Coca-Cola, Advance Auto Parts, Nails & Spa) on textured sign boards;
white parapet band on the north strip; tan awning + Coke panel on the
market. Close-up renders close_foodland/close_market/close_cars2 verify
lettering and vehicle types. User re-score pending.

Critic loop round (2026-12-11; user direction: deploy a harsh critic
agent that keeps listing fixes instead of the user having to): qa-tester
critic scored the round-3 state E/N/S/W 3/2/3/2 with 12 ranked items
(trees, car templates/placement, strip facade, market identity, lots,
poles, signage, road markings, light). Round-6 fixes applied from that
list: dense backdrop treelines replacing isolated lot trees, wheel
arches + B-pillars + dark hubs on archetype cars, stall lines with cars
snapped to 5.4 m stall centers, asphalt lot pads, dark-glass/tan-pier
storefront tile, market awning+posts and west-end DG/Coke signs,
Advance red stripe, 7 wires + transformer cans, manual pole at SV
bearing. Critic round 2 spawned on the new renders; loop continues from
its list. Muse-Spark crew unavailable (model skipped).

Round 7 (2026-12-11, critic round 2 applied): critic scored the stall/
arch iteration E/N/S/W 3/2/2/2. Fixes: dense backdrop treelines (north
16 + south 8, spacing 22-27 m), west forest cluster, market awning
posts + deeper tan awning, DG sign moved west + Coke panel proud of
wall (verified readable in close_coke.png), Advance red stripe,
asphalt lot pads, insurance tenant sign, stepped strip wall heights,
transformer cans, bigger shield signs, in-lane traffic cars, turn
arrow. Procedural clouds tried twice (flat discs, then faceted blobs)
and REMOVED — both read worse than the clean Nishita sky behind the TL
verdict. Critic round 3 spawned on current renders; loop continues.

Round 8 (2026-12-11, critic round 2 applied): dense backdrop treelines
(N 16 @22 m, S broadleaf row with DG-sign sightline gap), west forest
cluster, white fascia bands + stepped heights on the north strip,
insurance tenant sign, tan market awning + posts, DG sign sightline
cleared (fully readable in close_market), Advance red stripe, asphalt
lot pads (per-quad UV + smooth shading; plank striping fixed), stall
lines + cars snapped to 5.4 m stall centers, wheel arches/pillars/
mirrors/rimmed hubs on archetype cars, transformer cans, bigger shield
signs (2 pairs), turn arrow at profile height, muted grass palette.
Clouds removed entirely. Critic round 4 spawned on current renders.

User re-score (2026-12-11, after rounds 5-8 + critic loops): **7/10 or
better** at 16060 AL-2 vs Street View. This spot is now the verified
template for the rest of the map (archetype vehicles, sign textures,
stall-aligned lots, pole/wire line, treelines). Godot windowed drive
test evidence (2026-12-11): 4 in-engine screenshots archived
(audit_renders/godot_*.png), collision shapes from collision GLB,
raycast hits match DEM at road spots. Next: roll the same SV-360
compare/fix loop to remaining spots (downtown side streets, TL
re-verification), then GLB size pass and UTM migration.

Round 9 (2026-12-11, critic round 7 applied — Wheeler ~3, Shell ~4,
16060 layout-7/detail-6, TL688 ~3 baseline):
- Wheeler hero relocated: satellite overlay (Esri z19 crop,
  `audit_renders/sat_wheeler_overlay.png`) proved BrickDriven is the west
  unit of strip 642669449 (black walls, tiger mural south wall, mountain
  mural + storefront/awning/sign west wall), NOT 642668739 north of US-72
  (returned to generic Tier-1). East units generic with US-72 storefronts.
  Rect-box phantom corners fixed: strip center recentered on rotated bbox;
  unit depth 26 m @ +3.5 north (polygon south edge y=-2536 at west end).
  Town Hall: glass entrance west, north door + FDC sign, hip roof.
  Lamps moved out of Town Hall footprint to sidewalks; 3 flagpoles +
  two-sided US flags on west lawn; STOP sign at US-72 SE corner.
  Wheeler St centerline now double-yellow (tier1 center_tile override).
- Shell: yellow fascia boards (shellfascia.png) on all 4 sides, white
  slab + metal cap, bright underside panel, center columns + white pumps,
  duplicate store forecourt canopy removed (standalone canopy 642668745
  owns pumps). Forecourt pad now extends under canopy — pad grid winding
  bug fixed (degenerate else-branch quad dropped flipped-axis pads).
- 16060: DG Market sign enlarged (19x1.7 m) on dark-green board.
- TL688: grey metal roof, narrower dirt drive (2.8 m), pine cluster
  behind house, red outbuildings NW, foreground oaks pushed to edges.
- Godot route test: neutral ambient (sky-ambient blue wash removed),
  collision GLB hidden (was rendering pink second layer over buildings —
  Mat_Collision (0.75,0.25,0.2)); chase-camera follow during drive,
  ping-pong 3 passes, drive screenshots. Blender collision proxies now
  WIRE display (viewport no longer reads as duplicate buildings).
- Satellite evidence: `sat_wheeler_crop.png` (Esri World Imagery z19).
Critic round 8 spawned on round-9 renders (content-scored, pano
offset ±15 m discounted).

Round 10 (2026-12-11, critic round 8 applied; round-8 scores Wheeler ~4,
Shell ~3, 16060 ~5.5, TL688 5):
- Tiger mural redrawn (1024x352 board aspect, red badge, snarling head,
  brick-patch decals, BrickDriven logo); mountain mural red oval removed,
  "Welcome to Rogersville" script added.
- Town Hall: hip roof 2.0->2.9 m, white siding fascia, corner downspouts,
  east-end door; BrickDriven glass storefront texture (white mullions,
  double door) + stepped-slope maroon awning; vintage lantern lamps;
  drooping 3-segment flags; STOP board 1.0 m.
- Wheeler west side: utility pole line + sagging wires, stone park wall,
  pink crepe-myrtle spheres on the vacant lot (SV yaw270 content).
- Shell store: white siding override + yellow band box; canopy underside
  emissive white panel (M_UNDER) + yellow pump shells; Shell price pylon
  (shell_price.png) at road corner; McDonald's golden-arches pylon
  (mcd_sign.png) at its lot front; traffic signals (2 mast-arm assemblies)
  at US-72/Wheeler junction via arc-length search.
- 16060: DG sign 22x1.9 m, Coke panel 12x3.0 m; grey building 642668741
  road face blank (storefront band suppressed, red stripe kept).
- TL688: porch=True on house A (columns/roof/steps read in render),
  pine cluster scaled up behind house.
- Godot follow drive: teleport-respawn at pass flips + fall recovery
  (U-turns stalled/fell on narrow ribbon); chase-cam shots archived.
Critic round 9 spawned on round-10 renders.

Round 11 (2026-12-11, TL 1205-1295 staged scope; user chose option A =
keep global footprint recentering):
- Stage 1 road/terrain (baseline + fixes): audit 0 findings on segment
  (TL clean network-wide); numeric pad check (raycast vs terrain mesh):
  1295 SE pad floated 0.45-0.59 m, 1205 pads ~0.5 m → base_off corrected
  -0.255 -> -0.68 (measured); white SUV moved off grass onto SE pad
  (z_off -0.2). Verified in s1_1295_house2/s1_drive1205b renders.
- Stage 2 ground/sky: rural ditch carve in GroundGrader (per-road
  ditch_off, cosine depression) + tier2 ribbon ditch profile (rural
  only); TL gravel shoulder (curb_concrete tile); audit still 0 on
  segment, network 809->807. Verge renders show ditch lines both sides.
- Parody signage (user directive, copyright-safe): FOODMART, Dollar
  Depot market, Cola-Cola, Advantage Auto Parts, Shelly (store/fascia/
  price), BrickDriver Realty, W-arches (McDonald's parody). Place names
  (Rogersville, Town Hall) unchanged.
- Stage 3 houses: 1295 white house porch beefed (0.26 columns, thicker
  roof, steps); grey/brick house porch verified from road; 1205 garage
  west doors + main house front verified vs SV tl1205w yaw180.
- Stage 4 props: tractor-tire stacks added west field by 1205
  (SV tl1205w yaw270). Mailboxes/poles/fences verified in matched views.
- Footprint recentering (_footprint_box_params bbox-midpoint) applied
  globally per user option A; Foodland west-view dominance reduced.
- McDonald's: front-face override (dominant axis) + red band; brick_tan
  walls; pylon now double-sided textured.
- Godot: chase-cam drive (3 passes, teleport-respawn) verified earlier;
  TL segment skate test (tl_test.gd, 142 m): PASS both directions
  (111 m + 106 m, 0 falls) — smooth, no snags. Shots in shots_seg/.
Committed locally 1105350 (Stage 1-2) + follow-ups pending.

User verdict (2026-12-11): **TL 1205-1295 segment PASS ≥8/10.**

Round 12 (critic round 10 applied): tiger badge enlarged (310px circle,
head ×1.32) + sightline cleared by removing Tier1 duplicate of strip
449 (footprint recenter had shifted its center 6.7 m out of the 4.0 m
exclusion tolerance — point updated to (2332.7,-2529.4); strip unit
north-shift made angle-aware, ang=-90 deg); Town Hall hip 4.0 m + FDC
pad moved NE; awning 5-step; Shell emissive underside 0.9 + bigger
fixtures + pump display faces; signal heads enlarged; McDonald's
dominant-axis front + red band verified from highway (W-pylon legible);
Foodland pilasters; metal roofs lightened; dirt drives darkened.
Critic round 10 scores were pre-fix renders for several items.

User verdicts (2026-12-11, post round-12 fixes): Wheeler PASS ≥7,
Shell/McD PASS ≥7, 16060 PASS ≥7 (holds with parody signs), TL688
PASS ≥7, Lee/College PASS ≥7. All looped spots now user-passed
(TL 1205-1295 ≥8 earlier). Critic remains advisory; user is arbiter.
Midnight Manor integration live (art/rogersville/, drive-test scene
verified SPAWN_OK/DRIVE_OK, welded GLB 70.8 MB, .scn 39.3 MB,
export-excluded). User ride test in Midnight Manor pending. DEFERRED-BY-USER 2026-12-11 (skate world only; see status below).

User verdicts round 2 (2026-12-11, post round-3 fixes): Bank×Lee
PASS ≥7, Church×College PASS ≥7, Spring×Townview PASS ≥7,
Wheeler×207 PASS ≥7, Lurleen×US-72 PASS ≥7, College×Cherry PASS ≥7,
TurnerLane×Hannah PASS ≥7, Lamoray×Thornton PASS ≥7,
TL bend PASS ≥7, TL north terminus PASS ≥7.
Civitan loop sealed
(eb84cf4), Lurleen loop sealed (779b6c9). Remaining scout spots:
CherryColl (running), TurnerLane, Lamoray, TL bend, TL north,
Romney/Adams W, SW residential, NE corridor.

Status 2026-12-11 (HEAD 8c49c93; asset/AF edits uncommitted, rebuild pending):
- Rural county-road shoulder fix: 12 pieces flip, downtown/TL unchanged;
  test_geo guard; road/terrain audit 860 -> 826 failures.
- NEcorr + SWwest + TLmids loops completed to code+rebuild stage.
  TLmids true pano (-235.8,-581.6) resolved by panoid; three agents'
  wrong anchors corrected. Not yet user-verdicted.
- CC0 packs downloaded (untracked): Quaternius Ultimate Nature +
  Kenney Suburban under assets/imported/ (License.txt in each extracted/).
  Template registry expanded (10 Quaternius + 3 procedural); Kenney Tier2
  rotation (ranch+5, cabin+u, as-is single-texture); draft builders in
  tools/asset_variants_draft.py.
- AF feedback loop: docs/ASSET_FEEDBACK.md created; AF-001 coded as stage
  s16d (NEcorr whitehouse); critics must emit AF work orders; action
  ladder RECOLOR>RESCALE>REDESIGN>NEW.
- SCOPE RULE (user 2026-12-11): skate world only, do NOT integrate
  Midnight Manor 2. Older Midnight Manor integration mentions above are
  DEFERRED-BY-USER; history retained, not deleted.
- Pending: integration rebuild results, critic round 16, remaining
  coverage (audit clusters).

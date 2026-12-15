# MODEL LOOP BRIEF — buildings to IRL likeness ≥8/10 (owner rule 2026-12-14)

Boss brief for the models lane. Loop: pick worst building spot → cheapest fix
→ render proof → critic scores → repeat until building sub-score ≥8/10.
Fix order: RECOLOR > RESCALE/REPOSE > REDESIGN > NEW.

## Scoring
Critic scores a BUILDING sub-score per view (massing, proportions, roof,
porch/carport, windows/doors, colours/materials vs the IRL reference) —
target ≥8. Overall view score (vegetation, terrain, ribbons) is tracked
separately; buildings are this lane's gate. Anchors: 9-10 near-photo;
7-8 right objects/proportions/colours, recognizably same place;
5-6 rough massing; 3-4 generic/wrong-scale. Current state (R34):
building views mostly 3-4 — this is redesign-distance, expect iterations.

References: Street View may be viewed LOCALLY as modelling reference only
(owner veto 2026-12-13, AGENTS.md) — never commit/ship Google imagery.
Local `sv_*` audit thumbs are gitignored. Also NAIP + OSM footprints.

## Queue (from CRITIC_ROUND34 AF items, building items only, cheapest first)
1. RECOLOR — varied/light roofs (uniform dark slate everywhere; tl688_yaw0
   roof dark vs SV light grey, AF-414); crepe-myrtle pink blossom clusters
   in canopy surface (AF-398/410/411 — currently flowerless green discs);
   downtown sign boards + awnings as real coloured boxes at the line
   (AF-418..421, currently trim stripe only).
2. RESCALE/REPOSE — church: tall thin spire fully above ridge at SV scale,
   church to SV left-foreground position/scale at us72e_yaw90 (AF-398/399);
   houses to SV sizes/positions with porches/carports/drives (AF-400/401),
   shrink horizon houses (AF-413), warehouse→SV-scale house (AF-415);
   tl688 drive → flush ~1.8 m pale gravel, no ramp/side walls (AF-414,
   re-issued repeatedly — find why it never landed);
   shade tree over brick house facade position (AF-412, placement only).
3. REDESIGN — downtown frontage pulled to sidewalk line with storefront
   ground floors (windows/doors/awnings/signs), no set-back lawn gap
   (AF-418..421); carport/garage wings + porch depth/railings on houses.

## Method / constraints
- Patch ONLY `src/rogersville_world/blender_scene.py` (builders). No full
  world rebuild in-lane (boss slot); prove with standalone mini-scene
  renders in temp (960×600 EEVEE), camera pairs matching the critic yaws.
- Keep node/material counts sane (merged Tier1 mesh); roofs/porches from
  existing helper patterns (archetype overhaul: hashed siding, porches,
  chimneys already in builders — extend, don't fork).
- Validate: py_compile; pytest baseline unchanged (51 passed, 1 known
  failure `bank_sign.png`). Log each iteration's scores in this file.
- Boss integrates: full rebuild + chunk/pack + commit/push at checkpoints.

## Iteration log
- 2026-12-14 slice 1 (cheap batch, 3 rounds, mini-scene proves in
  temp/opencode/models/r{0..3}_*.png, 960x600 EEVEE; SV refs critic21 sheets):
  - RECOLOR roofs: root cause found — lot metal-roof faces carried
    roof_shingle UVs, so the atlas-driven Mat_Lot_RoofMetal sampled the dark
    shingle tile (tl688 light-grey SV roof rendered slate-dark). Lot _gable +
    porch slabs now pick roof_metal/roof_shingle UVs by material (6 gable
    sites); lot _house hashes 30% of brown roofs to light metal; Tier1
    houses hash roof_metal by building id (30%). tl688 sub-score 4 -> 8.
  - RECOLOR crepe: _add_crepe_tree flowers 6x r0.17 hidden inside canopy ->
    14x r0.24 sprinkled proud of the upper surface (top-to-flank heights).
    Applies at every helper site (Downtown_CV, LeeMid). us72e crepe aspect
    ~3 -> 6; blossom pills on the rim still slightly toy-like at close range.
  - RESCALE church: US72 steeple tower ridge+1.8/pyramid 1.7 -> ridge+3.0/
    pyramid 3.8 half-base 1.0/cross 1.45 (tall thin, fully above ridge);
    Tier1 generic church cone depth 2.6 -> 4.4. Church spots 4 -> 7.
    AF-399 nave centre/position NOT moved (synced Tier1/Downtown_CV/US72
    shift untouched) — left for critic checkpoint with in-world render.
  - NEW-small downtown: storefront sign + hanging boards now hashed colours
    (red/teal/mustard/navy, +3 materials) instead of black trim stripe;
    awnings thickened 0.07 -> 0.12, outer step extended, valance drop added.
    Downtown sign/awning aspect 4 -> 7 (frontage pull-to-line is slice 2+).
  - Validate: py_compile OK; pytest 51 passed / 1 known bank_sign failure
    (unchanged). No full rebuild (boss slot).
- 2026-12-14 slice 2 (boss checkpoint 08:45 scores vs slice-1 self-scores:
  church 5 not 7, crepe 4 not ~6, tl688 roof 8 confirmed, tl688 building 6,
  downtown signs 5 not 7). Proves: temp/opencode/models/s2r{0,1,2}_*.png
  (r0 before, r1/r2 iterations; final r2 re-rendered at lens 18 to match the
  world audit cameras).
  - CREPE form rebuilt (boss checkpoint #1): canopy is now 4 offset lobes at
    varied heights/radii (was one flattened disc, scale z 0.55); 32 blossom
    clusters (r 0.17-0.34 varied, two shades deep/light pink alternating)
    proud on upper AND flank surfaces of every lobe. Per tree: objects
    21 -> 40 (trunks 4 + canopy 4 + flowers 32), +1 global material
    (Mat_CrepeFlowerLight, get-or-create). Self ~6 (boss slice-1: 4).
  - CHURCH position (AF-399): shift synced at all 3 sites (Tier1 nave,
    Downtown_CV overlay, US72Tails panels/steeple): formula constants
    (+8,+12) -> (0,-16) => nave centre bearing ~46deg/63m from us72e pano
    (was 37deg/89m, absent at yaw90). Lens-18 prove: present cropped at
    left edge yaw90 (spire in frame) and right edge yaw0 (spire fringe);
    SV spire sits just inside the yaw0 right edge — residual ~5deg FOV/
    crop uncertainty, boss in-world yaw centres will arbitrate.
  - CHURCH BRICK SCALE: attempted static-UV repeat x4 in slice — REVERTED.
    Scaling quad UVs beyond the tile rect samples neighbouring atlas tiles
    (patchwork bands proven in s2r1 yaw90). Slice-3 knob: a dedicated
    Mat_ChurchBrick image material (trim_arch texture + Mapping scale 4
    with tile-crop offset into brick_red rect, extension REPEAT) assigned
    to nave wall faces (builder mat param) + US72Tails brick panels.
  - TL688 DRIVE (AF-414): root cause = ribbon floated 0.26 m over graded
    terrain (top_off 0.16 over _drive_base_z) with 0.25-0.40 m skirt walls
    both sides = raised ramp. _add_drive_ribbon gained flush_all (top_off
    0.03, skirt band 0.04-0.14); tl_south _drive_path passes it through;
    A-house drive now width 1.8 flush_all (was 1.6 raised). Prove (real
    ribbon on sampled DEM grid): side walls gone, pale gravel hugs grade.
  - DOWNTOWN signs (boss 5 -> ~7 self): boards thickened 0.16 -> 0.30,
    seated on the awning line (centre z = base+3.55, bottom overlapping
    awning top; was floating at wall_h-0.75), palette deepened, cream
    inset panel proud of the board face (+1 box/face, M_BC_WHITE reused),
    hanging signs enlarged (1.2x0.85 on 1.3 m brackets), awning outer
    step 0.85 wide, valance 0.40. Pull-frontage-to-sidewalk DEFERRED to
    slice 3: buildings sit at OSM footprint faces ~17-18 m off centreline
    with aprons already bridging to the sidewalk; moving Tier1 masses is
    a placement redesign (collision/perf), not a loop-local offset.
  - Validate: py_compile OK; pytest 52 passed (bank_sign fixed upstream
    during slice; no new failures).
- 2026-12-14 slice 3 (boss scores carried: church 6, crepe 5, drive 6,
  downtown 6, roof 8; checkpoints 08:45/09:23 folded in). Proves:
  temp/opencode/models/s3r{0,1,2}_*.png (r0=slice-2 baseline incl. DT-only
  rerun with rotated sign boxes; r2 final lens-18 matched).
  - CHURCH BRICK landed: `Mat_ChurchBrickRed` via new `_make_tiled_material`
    (per-fragment fract tile-wrap in shader, scale 4 — Mapping-node and
    static-UV variants both patchworked, proven r1). Scoped ONLY to nave
    wall-segment faces (`wall_mat_idx` on _add_oriented_building_open,
    Tier1 church 642670833) + the 3 US72Tails brick panel _tp_box calls
    (M_TP_CHBRICK). All other faces keep mat_idx 1 / existing mats — no
    neighbour-tile bleed (r2 renders: small brick courses, clean walls).
  - CHURCH position micro-tweak while touching sites: constants
    (0,-16) -> (-3,-14.5), nave centre bearing ~43deg/62m. r2 lens-18:
    spire inside yaw0 right edge, building fringe-in at yaw90 left edge.
  - CREPE distance read: outer-lobe clusters enlarged (r 0.30-0.50 vs
    0.17-0.34 top/inner), light shade deepened (0.90,0.48,0.58)->
    (0.80,0.30,0.42), site pinks deepened (0.72,0.22,0.34)->(0.62,0.14,0.28)
    at Downtown_CV + LeeMid. Object count unchanged (40/tree: 4 trunks +
    4 lobes + 32 flowers; sizes only). Prove framings now SV-matched:
    leemid crepe left-foreground ~35% of frame at 8m (boss 09:23 note),
    us72e close at yaw0. Pink reads on lobes in both; close-range clusters
    still slightly pill-like (boss to re-score).
  - TL688 DRIVE gravel: dedicated Mat_Lot_GravelPale on the flush 1.8 m
    ribbon; tint deepened twice (0.72 -> 0.38 -> 0.30 linear) — r2 prove
    still washed near-white under prove sun, final 0.30 tint is a
    code-only last tweak pending boss render (direction certain, hue
    unverified in-frame). Flush profile unchanged.
  - FRONTAGE prototype (3 buildings, quantified): gaps past Co91 sidewalk
    outer edge (6.25 m): 642668949 face 18.3m/gap 12.0, 642669183 17.7/11.5,
    642669181 14.0/7.8 (others in loop: 642669189 24.4, 642669182 50.1).
    `_sf_skin_ids` prototype in the storefront loop: 0.3 m facade skin at
    the sidewalk line (height max(wall_h,4.2)), masses unmoved, existing
    sign/awning/hanging treatment offset onto the skin (_soff per branch).
    r1/r2 prove (front + side): front reads at the line with seated sign;
    risks — void behind skin visible from side/oblique, skin parapet
    stands above lower mass roofs, open skin ends need returns, skin at
    sidewalk vs game doorway collision (footprint-based) mismatch, and
    642668949's Tier1 shell is rescaled 14.5x10 while overlay uses the
    original footprint (pre-existing mismatch the skin inherits).
    Recommendation slice 4: extend skin returns to the mass face (close
    the side gap), cap skin height to mass eave, then roll to the two
    remaining loop buildings (189/182 deep-lot cases need apron redesign,
    not skins); real fix remains massing pull-to-line in placement.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 4 (boss anchors: church 7, crepe 6, drive 6, downtown 5,
  roof 8; checkpoints 08:45+09:23 folded in). Proves s3r{0,1,2} (r2 final;
  downtown front camera re-aimed in r2 but still oblique — r1 close front
  is the glazed-skin evidence).
  - FRONTAGE: skin now carries the storefront — glazing boxes proud of the
    SKIN face (offset fix: was buried 0.01 m inside the skin), door inset
    at centre bay, returns from skin ends to the mass face, skin capped at
    eave height (_sf_wall_h, was max(...,4.2) parapet). Front read (r1
    close): glazed bays + door + seated sign/awning on the skin at the
    sidewalk line ✓. Side read: void slot still visible between skin back
    and mass from oblique-east (returns close only the ends) — freestanding
    wall risk remains, quantified for slice 5 mass-move below.
  - CREPE: clusters rounder (z-scale 0.55->0.85), both shades deepened
    (deep (0.62,0.14,0.28)->(0.55,0.10,0.24); light (0.80,0.30,0.42)->
    (0.74,0.24,0.36)), surface fraction 0.35-0.95 so flank/road-facing
    surfaces carry blossom too. Still 40 objects/tree. Leemid prove now
    SV-matched (left-foreground ~35% frame, both shades read); us72e close
    likewise. Close-range clusters still slightly pill-like.
  - DRIVE: Mat_Lot_GravelPale settled (0.16,0.145,0.115) linear — r2 prove
    renders warm grey-tan gravel, no longer white runway (previous 0.30
    washed out under prove sun; final value now RENDERED, not code-only).
  - CHURCH prove reframed: shift constants (0,-16)->(-11,-16) at all 3
    synced sites (nave centre bearing ~38deg/61m). Lens-18 r2: full nave +
    spire inside yaw0 right edge ✓; yaw90 fringe-in at left edge (spire
    out, east portion in) — accepted compromise, boss arbitrates in-world.
  - BRICK (slice 3) re-verified in r2: fract-wrap shader tiling clean at
    scale 4, scoped to nave segment faces + 3 US72 panel calls only.
  - MASS-MOVE scope (slice 5 candidate, if boss rejects glazed skin):
    translate Tier1 masses toward Co91 by measured gaps — 642668949
    12.0m, 642669183 11.5m, 642669181 7.8m, 642669189 24.4m, 642669182
    50.1m (face-to-centreline minus 6.25m sidewalk edge). Aprons shrink
    by the same amounts (949/183 parking depth ~11-12m -> ~0; 189's
    24m lot halves; 182's 50m lot stays deep). Collision rects derive
    from OSM footprints at rebuild extraction, so masses must move in
    data (buildings.json rects) or builder collision offsets must follow
    — visual-only move desyncs collision. Also 642668949's Tier1 shell
    is rescaled 14.5x10 vs overlay original footprint (pre-existing).
    Cheaper middle path: deepen skin to a solid facade block (skin back
    to mass face = full-depth extension, no void, no mass move).
- 2026-12-14 slice 5 (boss anchors: church 7, crepe 6, drive 7, downtown 5,
  roof 8). Proves: temp/opencode/models/s5r1_*.png (r1 = solid block; one
  in-round fix for skin base height).
  - FRONTAGE solid block (main): skin deepened from 0.3 m shell to a solid
    block filling skin-to-mass (depth _soff+0.35, embedded 0.10 into the
    mass face; front plane _sfront=_soff+0.25), eave-capped, ends flush
    (former returns now internal, removed). Glazing proud of the BLOCK
    front (_sfront+0.07 — slice-4 windows were buried 0.10 inside the
    block with the old offsets, fixed), door inset at _sfront+0.05, sign/
    inset/awning/valance/hanging all re-based on _sfront. Skin base now
    sampled at the skin line (sampler-0.15) — mass-base _sfz floated the
    skin ~1 m over the road-side grade (949: centre -17.9 vs skin -19.0).
    Square-on street prove (s5r1_downtown_949): glazed bays + door + seated
    sign/awning read as a storefront at the line; side prove: block end
    flush to mass, no void slot. Remaining weaknesses: glazing is one flat
    dark band (no mullions), sign board top (z 4.05) pokes above the
    eave-capped skin (3.5) against the mass roof — reads as rooftop sign.
    VERDICT: glazed solid skin passes the front read; mass-move only if
    boss wants real depth behind the facade (scope in slice-4 log).
  - COLLISION ISLAND (extractor-faithful): extractor components are
    shared-index union-find PER MESH (DEDUP_EPS applies only to hull
    points — there is no proximity welding). Skin boxes live in the
    downtown details mesh, masses in Tier1 — separate islands by
    construction in the rebuilt GLB too. Prove merged-buffer weld check
    (eps 0.05 grid + union-find): same_component=False for all 3 (block
    back verts sit inside the mass volume, >0.05 m from mass verts).
    Functional seal instead: solid block plan hulls 412.7 / 91.5 / 128.4
    m2 (949/183/181) all pass AREA_MIN 12 alone, combined hulls overlap
    the mass hulls (block embedded 0.10 into the mass face, spans the
    full depth to the skin line) — collision rects tile the gap, no
    walk-through-glass. Boss to re-verify rects on rebuilt GLB.
  - CREPE: half the clusters now biased to the road-facing hemisphere
    (face_dir per site: us72e pano dir at Downtown_CV, leemid pano dir at
    LeeMid; other half full-circle golden angle). Still 40 objects/tree.
    Prove: SV-matched leemid left-foreground + us72e close (s5r1).
  - CHURCH: shift constants (-3,-14.5) -> (-11,-16) all 3 sites (nave
    centre bearing ~38deg/61m). Lens-18 prove: full nave + spire inside
    yaw0 right frame; yaw90 fringe-in left. Brick fract tiling unchanged
    (scoped nave/panels only, re-verified s3r2/s5r1).
  - DRIVE: final tint (0.16,0.145,0.115) rendered in s5r1_tl688 — warm
    grey-tan gravel, no white runway. (Slice-4's code-only 0.30 superseded.)
  - Validate: py_compile OK; pytest 52 passed.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 6 (boss anchors: church 7, crepe 6, drive 7, downtown 5,
  roof 8; skin approach ABANDONED per boss direction). Proves:
  temp/opencode/models/s6r{1,2}_*.png (r1 full set, r2 DT-only bay-gap fix).
  - FRONTAGE mass pull landed: `_sidewalk_pull` (shared helper) offsets
    each pulled mass in Tier1 AND the downtown overlay centre by
    (face_dist_to_Co91 - 6.55) along its road-face normal — applied
    949: 11.7m, 183: 11.2m, 181: 7.5m (189/182 same code path, 24.1/49.8m
    by formula). Skin code paths DELETED (shell + solid block + returns +
    _soff/_sfront offsets; door inset retained on the pulled mass face for
    pulled ids). Aprons shrink automatically (loop recomputes gap from
    the pulled face: ~0.3m residual strip). Square-on eye-level proves
    (s6r2_downtown_949/183): pulled facades at the sidewalk line read as
    storefronts — separated glazing bays (width _flen*0.26 after r2 fix,
    brick piers between), door tab centre bay, seated sign+inset+awning.
    Remaining: glazing is one flat dark tone per bay (no frames/mullion
    variation), sign board top (z 4.05) sits above the 1-storey eave line
    against the roof slab. Side prove: plain flank, no slot/gap (mass is
    simply there). VERDICT: pulled-mass frontage reads; no further skin
    iteration needed. Self ~6-7 (boss re-scores).
  - ISLAND: extractor = per-mesh shared-index components (no welding);
    masses pulled in Tier1 mesh carry collision at extraction (boss
    verified). Prove merged weld check: mass hulls 401.7/292.2/499.8 m2,
    front distance to Co91 6.21/6.38/6.36 m (sidewalk line 6.55 target,
    hull-corner effect); mass+overlay weld=False as expected (separate
    boxes touching at the face plane, no shared verts within eps 0.05) —
    overlay elements are their own islands >12 m2 where sized so.
  - CREPE: blossom redistributed over the full lobe surface (surface
    fraction -0.35..1.0 incl. lower flank) with half the clusters biased
    to the road-facing hemisphere (face_dir per site, ±~86deg arc).
    Still 40 objects/tree. Prove from road-side cameras (leemid/us72e):
    pink now on front faces as well as tops; close clusters still
    slightly pill-like.
  - Church/drive/roof: unchanged (7/7/8 hold; drive tint already landed
    in slice 5 at (0.16,0.145,0.115), rendered in s3r2).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 7 (boss anchors: church 7, crepe 6, drive 7, downtown 6,
  roof 8). Proves: temp/opencode/models/s7r{1,2}_*.png (r2 = DT-only
  camera fix for 189/182).
  - BIG PULLS verified: 642669189 pulled 24.1m and 642669182 pulled 49.8m
    (same _sidewalk_pull path; prove front dist to Co91 after pull
    5.93m / 5.54m vs 6.55 target — hull-corner effect on the curved
    centreline, faces at/inside the sidewalk outer edge). s7r2 fronts:
    both grounded, sign/awning/glazing readable at the line, apron
    ~0.3m residual as designed. 189 square-on is physically blocked by
    the opposite 183 mass (camera would sit inside it) — r2 uses the
    closest road-side oblique; 182 oblique-oblique likewise. No floating
    or buried storefronts on either big pull.
  - FRONTAGE detail (949/183): cream mullions between glazing bays +
    sill strip under the band (frame contrast); sign board lowered
    (centre z _sfz+3.35, height 0.8, inset 0.45) so its top no longer
    floats above the 1-storey eave line against the roof slab. Glazing
    bays already separated in slice 6 (width _flen*0.26).
  - TREE ROAD-GUARD: new `_road_edge_dist(osm,x,y)` (centreline distance
    minus per-class half-width via classify_road_tier +
    road_width_for_highway, cached per osm). Enforced >=8m from
    carriageway edge in: imported-assets _place_tree (counter
    imp_trees_road_guard), wheeler-hero _us72_tree (trees_road_guard),
    all 6 lot-stage tree_jobs loops, US72Tails _ut_ok and LeeMid
    _lm_ok/_lm_bush_ok. EXEMPT: downtown_props street tree_jobs —
    deliberate SV-positioned sidewalk trees by design (~2-5m from edge);
    guard targets scatter/lot/imported placements landing on pavement.
    Offline count (explicit coords, pre-guard): 10 offenders <8m —
    imported 4 (SouthA1 at -1.7m ON pavement, SouthA2 6.3, Lot1295E 6.6,
    Lot1295FrontE 3.6), lot jobs 6 (infill 2, tl_south 3, tl_remaining 1);
    us72 strip list all >60m centreline (0). Terrain _place tables are
    SV-positioned >=35m centreline (guard is a no-op there by design).
    Prove: GUARD prints in s7r1 log (SouthA1 -1.75 ... good_far 16.24);
    no pavement trees in the downtown/wheeler prove framings.
  - CREPE polish: clusters fully round (z-scale 1.0, segments 10x8),
    within the unchanged 40/tree cap.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 8 (boss anchors: roof 8, church 7, drive 7, crepe 6,
  frontage 6). Proves: temp/opencode/models/s7r{1,2}_*.png (prove3 script,
  prefix s7r; r2 = DT-only with deepened centre bay + 183 re-aim).
  - SIGN TEXTURES landed on downtown boards (front face only, `_sf_textured_board`
    mirroring _bc_textured_box UVs, rotated like _box_rot2; UV repeat keeps
    each repeat at the sign's native aspect so text stays readable on the
    long 949 board). Mapping (explicit table — these OSM records carry no
    business linkage; nearest business records 200m+ away, only 10/32 have
    coords): 642668949->auto_parts.png, 642669183->fuel_store.png,
    642669181->grocery_market.png, 642669189->discount_store.png,
    642669182->nails_salon.png. Unmapped loop buildings keep coloured
    boards + cream inset (inset skipped when textured). Materials: +5
    image mats (Mat_Sign_*, shared datablocks by name) on the downtown
    details mesh; board geometry/seat unchanged (z+3.35, h0.8).
    Prove readability: "RIDGELINE AUTO" repeated along the 949 board,
    "PINEWOOD" on 189, "LAKESIDE NAILS" oblique — text legible at prove
    distance in s7r1/s7r2 downtown renders.
  - GLAZING variation: two glass tones (outer bays dark, centre door bay
    lighter + narrower/shorter: width x0.85, height 2.2 vs 2.6) via new
    Mat_Downtown_GlassA/B (+2 mats). Centre tone deepened after r1
    (0.24,0.32,0.38 read pale/blank -> 0.16,0.22,0.28 in r2).
  - Island/collision unchanged from slice 6 (pulled Tier1 masses carry
    collision at extraction; sign/glazing boxes are own islands).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 9 (boss anchors: roof 8, church 7, drive 7, crepe 6,
  frontage 6) + anti-blocky addendum. Proves s7r{1,2} (slice-9 set) —
  log written retrospectively in slice 10.
  - FRONTAGE: glazing extended full-height (cz _sfz+1.45 h2.7 outer,
    centre door bay 1.3/2.4), mullions retained, door raised (cz+1.25
    h2.5); sign textures wired per building table (see slice-8 entry
    mapping carried in code `_sf_sign_by_id`) with hash-pool fallback
    for unmapped loop buildings (slice-8/9). Boss scored frontage 6 on
    s3 finals (sign text readable; flat navy glazing + blank boards
    capped it) — slice-9 edits aimed at both caps.
  - CHURCH: framed windows both side walls (Tier1 north face boxes;
    US72 south-face white frames behind existing glass); cemetery +
    church signboards already textured in stage (cemetery_sign at
    (3053,-2901), church_sign at (3188,-2901.5)) — verified, no change.
  - ANTI-BLOCKY: `_add_chamfer_box` (vertical corner cuts, 32 tris vs 12)
    wired into _add_oriented_building(chamfer=) for pulled Tier1 masses
    + retail hook, lot1205/1295 main bodies via `_box_rot_chamfer`;
    open-shell church/shop get corner trim strips instead (chamfer
    would slit segmented thin walls). Oak _tblob subdiv 1->2 + smooth
    normals (pine _tcone untouched).
  - CREPE A/B (6-lobe slice-9 vs 4-lobe slice-7): 6 lobes kept (leemid
    framing fuller, no wash observed); 40 objects/tree unchanged.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 10 PLAN CHANGE (owner override): generic CC0 archetype
  kit replaces per-building sculpting; slice-9 polish stopped (its edits
  remain as the procedural fallback path). Assets in assets/archetypes/
  (SOURCES.md per-file licence+URL). Proves: temp/opencode/models/
  kit_{house,store,barn,oak}.png (r2 with scale caps fixed).
  - ADOPTED houses: Kenney City Kit (Suburban) building-type-a/b/c
    (1174/1748/1196 tris, CC0) — prove at lot1205 main wing beats the
    procedural box+gabled+siding read (formed windows/doors/roof planes).
    Wired into Tier1 else-branch (hash by id), EXCLUDING pulled downtown
    ids (overlay alignment); ARCHETYPE_HOUSES=True.
  - ADOPTED oak: Quaternius Simple Nature Tree2 (518 tris, CC0) — prove
    at leemid roadside: full smooth lobed canopy beats proc oak parts
    (~2.5k tris/template) at 1/5 the tris. Wired into
    _upgrade_tree_templates (oak kinds only; proc fallback retained).
  - REJECTED store: Kenney City Kit (Commercial) building-a/b scaled to
    a 14.7x15.5m retail footprint become 21m towers (unit-scale models,
    height follows footprint scale) — wrong class for strip retail.
    ARCHETYPE_STORES=False; pulled procedural masses + textured boards
    stay (boss frontage 6-7 path).
  - REJECTED barn: Quaternius Medieval Stable (6246->3000 tris decimated,
    blue timber roof) loses to the procedural brick barn in prove.
    ARCHETYPE_BARN=False (code path kept).
  - REJECTED church: no CC0 church silhouette exists in scouted packs
    (Kenney city/castle kits, Quaternius buildings/medieval/downtown
    packs, Poly Haven catalog — no church/chapel/steeple assets; PH is
    photogrammetry scans in any case). Procedural church (boss 7) stays;
    category slot is None in ARCHETYPE_FILES for a future find.
  - Integration: `_load_archetype_mesh` (join+bake+normalize+decimate
    <=3000 tris, cached) + `_place_archetype` (scale caps [0.5,20] per
    axis — Kenney unit-scale needs 10-17x — and <=35% axis-stretch cap;
    False -> procedural fallback). Anti-blocky: decimation in import
    prep; Kenney flat-shaded colormap fits atlas look; oak smooth-shaded.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 11 (boss anchors: roof 8, church 7, drive 7, crepe 6,
  frontage 7, kit houses 6). Proves: temp/opencode/models/kit_house.png
  (palette), s7r1_leemid_crepe.png (6-lobe A/B vs s9_leemid_4lobe.png).
  - HOUSE ROOF REMAP landed in import prep: colour-keyed face remap of
    the Kenney colormap green (g>r+0.12 and g>b+0.05 at face-centre UV)
    to per-variant roof tones — type-a dark slate (0.16,0.15,0.14),
    type-b light grey (0.62,0.60,0.56), type-c brown (0.30,0.19,0.12);
    remapped 296/1174, 363/1748, 228/1196 faces. Palette prove vs SV
    white-house/light-roof read now matches (kit_house.png).
  - HOUSE KIT extended to tl-lot _house helpers (tl_east, tl_south,
    tl_remaining): archetype-first with porch+shrubs retained on the
    archetype face (body/gable/door/windows skipped when placed),
    variant by coord hash, same caps + new max_h=9.0 height cap
    (Kenney houses balloon to 12-18m on big footprints — rejected to
    procedural). Offline count over 34 _house calls: 8 placed,
    25 rejected (aspect/height), 1 exempt (tl688 hero A-house at
    687.9,-791.9 — its front-gable addition keys off the procedural
    body). lot1205/lot1295 hero houses stay procedural (extensive
    detail passes keyed to their masses; kit wins plain-vs-plain at
    lot1205 wing in slice-10 prove but not against detailed masses).
  - OAK ROLLOUT verified: _upgrade_tree_templates swaps template mesh
    data for gothic_oak/common_2/common_3 only; every placement copying
    those templates inherits Tree2 (518 tris vs ~2.5k proc). Still
    procedural by design: pine whorls (pine_2/dark_cypress), bush/brush
    proc templates, FBX birch/willow/dead, crepe helper trees.
  - CREPE A/B: 6-lobe (slice-9) vs 4-lobe (slice-7) at leemid SV
    framing — 6-lobe fuller with pink on front lobes; KEPT 6-lobe.
    Still 40 objects/tree.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slices 12+13 (boss anchors: roof 8, oak 8, church 7, drive 7,
  frontage 7, crepe 6; slice-13 Tier2 pull outranked slice-12 items).
  Proves: temp/opencode/models/s7r1_*.png (final set) + crepe6_leemid.png /
  crepe6_us72e.png (labelled crepe arms).
  - SLICE-13 Tier2 pull (top priority): 181/182/183/189 are Tier2-classified
    (verified offline) — they never reached the Tier1 pull. Mirrored
    `_sidewalk_pull` in build_stage_tier2_instances (offsets 181:7.5,
    183:11.2, 189:24.1, 182:49.8m by the same face math) AND exempted
    pulled ids from the ranch cap (15x11) in Tier2 placement — the cap
    would have inset Tier2 mass faces up to 5.3m behind the pulled
    overlay faces. Audit of all PULL_TO_SIDEWALK_IDS sites: Tier1 (949
    only, others tier2-classified), downtown overlay (pulled, all 5),
    Tier2 (now pulled, 4) — no other stage places these footprints.
    Alignment proves (Tier2-style masses in prove): square-on 183 and
    oblique 189 show overlay glazing/sign/awning flush on the mass face
    at the line, side view shows no slot/ghost mass behind. Island:
    mass hulls 401.7/292.2/499.8/590.9/182.1 m2 (949/183/181/189/182),
    front dist to Co91 6.21/6.38/6.36/5.93/5.54m; weld mass-vs-overlay
    False as expected (separate Tier1/Tier2 vs downtown-detail meshes;
    extractor per-mesh components carry the pulled masses).
  - CHURCH windows: taller framed panels both side walls (Tier1 north +
    US72 south, incl. centre bay ly=0 aligned approx with interior
    stained-glass panels at ly=0 z1.5 h2.6; glass h2.6/frame h2.8).
    Yaw0 prove: framed windows read as insets on brick (white frames,
    dark glass), not stick-ons. Cemetery frontage sign verified
    existing: textured cemetery_sign board at (3053,-2901) + church_sign
    board at (3188,-2901.5) both already in stage; prove close-up reads
    "CITY CEMETERY" (s7r1_cemetery_sign.png).
  - SIGN textures downtown-wide: loop radius widened 60->85m (adds
    642668947/948, 642669144, 642670030 by the quantified census;
    hash-pool fallback was already wired). All loop buildings now get
    textured boards; pool mats created once (+6 datablocks vs slice-8,
    shared Mat_Sign_*). Glazing full-height (cz+1.45 h2.7 outer, centre
    door bay 1.3/2.4) + door raised (cz+1.25 h2.5): blank masonry band
    below glazing essentially gone on pulled fronts.
  - CREPE front faces: clusters now placed ON the lobe ellipsoid surface
    (spherical parametrization, elevation -30..80deg) instead of
    frac-of-height points buried inside the lobe — road-side proves
    (crepe6_leemid.png, crepe6_us72e.png) show pink across front faces,
    not only tops. Still 40 objects/tree.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 14 (freeze landing; dressing deferred to slice 15 per
  boss; boss's 4-line road-guard var fix at lot_1295/infill/tl_east/
  imported sites verified intact — all 11 guard sites now reference
  defined unpack vars, confirmed by stage-by-stage audit):
  - KIT EXTENSION landed: the slice-11 roof remap extracted to a shared
    `_remap_kenney_roofs(mesh, code)` helper, now also applied in the
    Tier2 Kenney pool loader (assets/imported building-type-*.glb ->
    ranch_house pool) before buffer conversion — Tier2 Kenney houses
    were still green-roofed. Loader calls the same helper (no behaviour
    change there). Coverage counts (Blender-side replication of the
    actual stage filters, counts14.py): Tier1 else-branch 395 of 800
    eligible placed as kit houses (rest procedural fallback by caps);
    Tier2 ranch_house placements 650, of which 543 resolve to Kenney
    pool entries (pool of 6: 1 procedural ranch + 5 Kenney picks);
    farmhouse pool has no Kenney picks (0 placements hit that key in
    the count). tl-lot _house sites: 8 placed / 25 rejected / 1 exempt
    (slice-11 offline count, unchanged). Oak swap verified global via
    template datablock (gothic_oak/common_2/common_3), placements
    inherit unchanged counts.
  - DRESSING PASS deferred to slice 15 per boss freeze (spec stands;
    build_stage_dressing NOT implemented this slice — no stage edits
    there, grading hook not added).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 15 (dressing pass per DRESSING_PASS_SPEC + owner
  post-apocalyptic aging addendum; rides rebuild #3, no rebuild run).
  Proves: temp/opencode/models/s15_{downtown,lot1205,tail,leemid}_
  {before,after}.png (3 rounds; r3 final) + s15age_{houses,
  store_intact,store_boarded}.png.
  - DRESSING stage landed: build_stage_dressing + shared
    _dressing_driveways prep + stage-1 grading hook (same 10m authored
    skip) + registration in run_all after streetscape (s11b, before
    collision). Placed: 914 driveways (Phase A 102, Phase B 812;
    derived 910, tagged 4) + 4 fences; skipped: service-way tagged 11,
    authored<10m 18, crossing-third-footprint 23, pulled-host 4,
    too-short-after-trim 8. Tris 64,580 actual = estimate (cap 150k,
    0 budget skips) vs spec ~79.5k estimate. Derived: road end trimmed
    to pavement edge (roads.json width/2-0.3), building end +0.5m into
    footprint, path ordered road->building for ribbon flush logic.
    Pulled-host skip added: dressing pts are pre-pull OSM edges, ribbons
    to pulled faces would run into storefronts. Visual only:
    Dressing_Details in landmarks collection, opaque atlas mats
    (Mat_Lot_Gravel idx + trim_arch wood_deck), no point props.
    Grading covers stage-1 terrain scope only; 81 corridor records sit
    outside TERRAIN_RECT (other terrain stages grade their own roads) —
    known limit, ribbons there still sample the DEM directly.
  - AGING houses: _weather_archetype_house in import prep — grey-blue
    wall faces remapped to 1 of 3 faded tints by code hash (alongside
    roof tones), plank boxes baked over colour-detected glazing
    (probe: 14-19 blue faces/house -> 7/10/8 window clusters).
    Hash subset ~30% via _place_archetype weather_seed: Tier1 124 of
    395 placed kit houses; tl-lot _house sites pass the coord-hash seed.
    Tri delta per weathered house: a +168, b +240, c +204 tris (planks
    14/20/17); +2 materials (Mat_ArchWallW_<a|b|c>, Mat_Arch_Plank
    shared). Prove: clean vs weathered house_a pair — planks read on
    every visible window, tint subtle-warm.
  - AGING storefronts: pulled ids 642669189 + 642669182 get boarded
    side bays (3 planks x 2 bays, Mat_Downtown_PlankWood), centre door
    bay + textured sign kept; other 3 pulled stay intact. Prove:
    square-on replicated fronts boarded vs intact (stage code is the
    same plank sizes/positions in both overlay branches).
  - FOUNDATION SHRUBS: dressing.json contains 0 shrub records (types
    are driveway/fence only), so the dressing stage places none — no
    scatter invented beyond sources per spec. Pre-existing tl-lot
    _house shrubs_at foundation shrubs at kit houses are unchanged.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 16 MAP HOLES (audit vs rebuild#2 GLB re-run to
  temp audit16.json; fixes ride rebuild #3). Proves:
  temp/opencode/models/s16_{se,north,ne}_{before,after}.png.
  Method for coverage-after: light centroid sim (stage filters
  replicated in prove16.py; fixes are pure widenings so audit-covered
  records cannot regress; roads: audit samples vs TERRAIN-clipped ways).
  - BUILDINGS inside TERRAIN_RECT: 1,251/1,451 (86.2%) -> ~1,373
    (94.6%) centroid-covered; 191 more get geometry with box centre
    >2m off the vertex-mean centroid (irregular polygons). Root causes
    of the 200 inside-extent misses (sim first-skip order):
    tier2_admission 191 (line 3302: FOCUS_RECT + <62m tail-ways gate;
    clusters SE x>3900/y<=-2600: 111, north y>1900: 65, NE: 15),
    pano_guard 3 (downtown pano R23, kept deliberate), design-offset
    false-miss 3 (pulled Tier2 masses 182/189, AF-034 church nave),
    tier1 centroid false-miss 3 (geometry exists, frac>0).
    FIX: Tier2 admission widened to inside TERRAIN_RECT (line ~3302).
    Tri delta: +182,029 tris for the 193 audit-missing Tier2
    placements (177 ranch, 14 lakeside, 2 barn; ranch pools
    30-1,612 tris/entry) — ~180k attributable to the fix.
  - CORRIDOR ROADS: 203/271 (74.9%) -> ~245/271 (90.4%). Causes of
    68 misses: outside-FOCUS/inside-TERRAIN 49 + partial-FOCUS
    samples 7 (regional *_roads stages are markings-over-stage1 only;
    none builds base ribbons outside FOCUS — verified per stage),
    outside-TERRAIN entirely 12 (residual, stays unmodelled).
    FIX: stage-1 road + water clip rects FOCUS_RECT -> TERRAIN_RECT
    (+ extend_polyline_ends rect). Extra ribbon length 57,188m;
    tri est +~78k (audit road tris/length 105,948/77,085m = 1.37/m;
    tier2-only sections likely cheaper). NOTE: stage-1 now grades
    those corridors + audit_road_terrain.py still mirrors the old
    FOCUS clip (outside patch scope, boss follow-up).
  - 142 outside-extent buildings + 26 residual corridor roads stay
    unmodelled by design. Downtown pulled masses/signs untouched.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 17 AGING ROLLOUT to procedural fallbacks (rides
  rebuild #4; placement counts identical by construction — aging hooks
  sit after every place/reject decision). Proves:
  temp/opencode/models/s17_{pair,tllot,tail}.png (3 rounds).
  Shared helpers: _aged_house_mats (appends slice-15 Mat_ArchWallW_a/b/c
  + Mat_Arch_Plank datablocks by name — ZERO new materials),
  _clone_mesh_buffer, _remap_tile_faces (UV-rect remap).
  - TIER1 fallback (else branch): faded subset id%10<7 + siding tiles
    (144 of 405 fallbacks; brick_tan exempt) via temp-buffer UV remap to
    faded tones; boarded subset id%10<3 (122): 3 planks x 3 front-face
    windows (+108 tris/house), front = road-nearer long face. Kit
    placed count unchanged: 395 (slice-14/16 sim).
  - TL-LOT _house fallbacks (3 stages): tint seed%10<7 (20 of 26
    fallbacks incl. exempt tl688), boarded seed%10<3 (9): planks over
    front windows per front_axis (+108 tris/house). Kit 8 / fallback
    25+1 exempt unchanged (slice-11 count).
  - TIER2 procedural ranch subset (pool idx 0; Kenney split untouched):
    sub-variants by id (tone (id//10)%3 if id%10<7: 183 of 230 proc
    placements; boarded (id//3)%10<3: 87, +72 tris/house = 6 planks on
    front -y spots). Ranch placements 1,401 unchanged (slice-16 scope).
  - Tri growth est: Tier1 +13.2k, tl +1.0k, Tier2 +6.3k (boarded only;
    tints are material remaps, 0 tris).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 18 REBUILD3 FIXLIST builder batches F1-F5 reconciled
  vs slice-16 (fixlist written vs rebuild-#2 GLB; F0/F6 extractor lane
  skipped). Proves: temp/opencode/models/s18_{east,north,lee}_{before,
  after}.png + s18_f4_{646104110,647456491,647450262}.png (prove18.py,
  pre-16 vs current gates through the real builders; rides rebuild #4).
  Sim method (sim_fixlist2.py, audit universes: buildings.json 1,594 /
  roads.json corridor 271; audit metric = centroid within 2 m of hull,
  approximated by oriented footprint box; roads = audit samples vs
  TERRAIN/FOCUS-clipped stage-1 centrelines): buildings inside-extent
  1,252/1,451 (86.3%) -> 1,443/1,451 (99.4%), misses 199 -> 8 (4 pano
  kept + 4 design-offset pulled/nave, geometry present; slice-16's
  94.6% used centre-to-centre distance, not hull distance); corridor
  roads 204/271 -> 245/271 (90.4%, matches slice-16), residual 26 all
  samples outside TERRAIN_RECT.
  - F1 east tail / F2 north: ALREADY FIXED by slice-16 — Tier2 admission
    is TERRAIN_RECT-only (:3388; _is_tail_b :3385 now feeds only the
    tail counter). No distinct remaining gate. East C1 window prove:
    0 -> 10 placements (+11,123 tris) + 7 road pieces (+4,050 tris);
    north (3168,2131): 1 -> 4 (+3,494 tris net) + 1 road piece (+2,960).
  - F5 corridor roads: ALREADY FIXED by slice-16 stage-1 clips (:1633
    water, :1645 roads, :1706/1710 extend-ends -> TERRAIN_RECT; slice-16
    tri est +78k / +57,188 m ribbon). Lee St east piece 7785030 covered
    (prove lee cluster). Co92 near-miss 1540085624 is a bridge-tagged
    2-pt way: deck lands in Bridges_Network (:1957-62) — geometry
    exists, audit Roads-name filter misses it; rename declined
    (exact-name consumers in bake/script tools outside patch scope).
  - F3 pano holes: intentionally skipped (R23 keep-out deliberate;
    4 records sim-side: 642669184/185, 646455951, 727843895).
  - F4 singles: verified no-ops by render — masses exist inside the
    footprints; audit misses from the 14.5x10 rescale (:3059) vs
    irregular-polygon centroids (833 nave by design AF-034).
  - Only code change: stale LeeMid docstring corrected (east tails DO
    get stage-1 ribbons since slice-16). Tri delta +0.
  - Observed, NOT in fixlist scope, untouched: Tier2 trees/canopy
    FOCUS gates (:3505/:3594), dressing driveways (:986), separate
    collision-GLB stage FOCUS gate (:18597; web uses extractor rects).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 slice 19 VEGETATION FOCUS GATES widened (slice-18 flags;
  rides rebuild #4). Proves: temp/opencode/models/s19_{east,north}_
  {before,after}.png (prove19.py, real templates, replicated loop;
  east=C1 (4211,-3199) 0->3 trees in 120 m, north=densest gained cell
  (1979,4342) 0->2). Sims: sim19.py/sim19b.py (exact gate replication).
  Template tris measured: gothic_oak 518, dark_cypress 248 (never
  survives verge loop — always swapped to oak), dead_tree 1,180.
  - TREES (:3505 FOCUS+30 -> TERRAIN plain, slice-16 pattern): uncapped
    810 -> 989 (+179 net; gained 180 = 132 east + 48 north, lost 1
    off-terrain south placement at (2575,-3533)). Cap 900 -> 1000
    (:3579/:3581): at 900 the widening displaced 87 existing
    placements (incl 43 Co92 tail trees); at 1000 pure widening.
    Tri delta +130,456 (gained 122 oak*518 + 58 dead*1,180 = +131,636;
    lost 1 dead -1,180). Slice-7 >=8m road-edge guards live in lot
    stages (:3941 etc) — untouched; tier2 loop guards unchanged.
  - CANOPY (:3594 FOCUS -> TERRAIN): sim delta 0 — 10/12 woods sit
    south of the extent (y -6.6k..-9.7k), 1 in-focus slab-skipped
    (808828446 pano viewshed), 1 placed. Widened for consistency.
    Hillside loop (:3626) left alone: authored hy -3900/-4800/-5600
    are outside TERRAIN too — dead under both rects.
  - DRESSING dedup (:983 _svc_focus -> _svc_stage1, TERRAIN): gate
    only filters TAGGED records whose service way stage-1 already
    ribbons (derived records unaffected; 963 derived already place
    east/north/west). Newly skipped: 3 tagged (886977481/482 north,
    895116722 at y1932) — stage-1 ribbons cover since slice-16;
    tri delta -720 est (3 driveway ribbons removed). 1 tagged
    survivor outside TERRAIN unchanged (936351240).
  - COLLISION stage (:18598 FOCUS gate): left — separate
    rogersville_collision.glb, zero references in web/ (shipped
    collision = extractor rects from visual GLB).
  - Downtown props/detail stages keep their FOCUS/rect scopes
    (deliberate density scope, not coverage gates).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 palette-fix (docs/PALETTE_DIAGNOSIS.md implemented, doc order;
  rides rebuild #4 — no rebuild in-lane). Proves: temp palette_fix_prove.py
  (old/new modes, fresh processes) -> pf_949.png, pf_183_pale.png,
  pf_183_kenney_before.png, pf_se_old.png, pf_se_new.png (960x600).
  - 949 (:3013): tile fixed brick_tan (was id-hash siding_white) AND option
    (b) full-footprint shell (_ssx9,_ssy9 = sx,sy — mirrors the Tier2 pulled
    rule), NOT the overlay special-case (a). Prove: footprint 39.6x9.8,
    overlay flen 32.5 — old sign overhang 6.6 m/end past the 14.5 shell,
    new shell half-len 19.8 vs sign half 13.8 (6.0 m margin); pf_949 tan
    brick full-length behind sign/glass/awning. Shell tris 114 -> 114
    (delta 0; same topology, larger area; +interior 702 both ways).
  - Pulled Tier2 ids 181/182/183/189 (:3427): forced pool[0] procedural
    ranch_house via the existing forced-ranch exemption (was id%6 ->
    kenney_n/g/a/a grey-blue masses). Overlay fronts untouched. Tri delta
    per pulled instance: kenney_a 1174 polys -> ranch 30 tris.
  - Kenney green roofs (Tier2 GLB path): mechanism 2 CONFIRMED — all six
    codes share one `colormap` datablock; the old bake-after-code-n
    desaturated it so codes g/a/m/h/u remapped 0 (old-mode prove), while
    deferred bake (remap ALL codes, then bake once) restores pristine
    counts n281 g334 a296 m235 h80 u236 (== slice-11 OBJ counts).
    Any-corner test also landed in _remap_kenney_roofs: delta 0 on this
    data (centre texel already on-swatch) — kept as belt-and-braces.
    Green roofish faces remaining (post-bake loose test): old 354 total
    (g120 a76 m72 h20 u66) -> new 0 all codes; pf_se_new roofs
    dark/pale/brown (Mat_ArchRoof_*), pf_se_old mint. Material delta:
    +0 (same per-code roof datablocks, more faces assigned); tri delta 0.
  - Residual (not in boss items): 949 roof stays pitched roof_shingle
    (prove used flat roof_metal); QA-sky parity (doc fix 5) untouched.
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 PULL GUARD (docs/PULL_OVERLAP_AUDIT.md R1; rides rebuild #5).
  Proves: temp/opencode/pullguard_{before,after}_{square,oblique}.png +
  pullguard_after_solo_square.png (960x600 EEVEE, prove_pull_guard.py;
  centres from the real builder helpers).
  - GUARD landed (audit R1, NOT the R2 hard table — it fit cleanly):
    `_pulled_offsets` (pure, osm-only) caps each pulled mass at the largest
    pull fraction whose OBB clears every drawn neighbour by >=0.3 m
    (coarse scan + binary refine on true polygon clearance), priority to
    deepest pull. Neighbours = TERRAIN_RECT footprints NOT pano-skipped
    (Tier1/Tier2 drawn superset; audit R3 — storage/garage polys excluded).
    `_sidewalk_pull(..., bid, osm, lat0, lon0)` returns the capped offset;
    wired at all 3 sites (Tier1 :2904, Tier2 :3402, overlay :10138) so mass
    and overlay stay in sync. Raw pull unchanged when bid/osm omitted.
  - Offsets (builder math, before -> after): 949 11.743 -> 11.743,
    181 7.487 -> 7.487, 182 49.776 -> 49.776 (full pull kept, priority),
    189 24.137 -> 24.137 (all byte-identical); 183 11.199 -> 6.895
    (first contact 7.28 m - 0.3 m clearance; final 182-183 clearance
    exactly 0.300 m). 183 face retreats ~10.5 m from Co91 centreline.
  - Renders: oblique pair — before shows tan 183 slab merged INTO blue 182
    slab (T-junction interpenetration), after shows slabs separate with a
    slot. Solo square-on (182 omitted — due-east axis is blocked by 182's
    slab in situ in both modes; 183's east face fronts 182 across the slot)
    shows glazing bays + sign proud of the capped face; in rebuild #4 those
    boxes sat inside 182's volume. Tri delta 0 (pure centre shifts).
  - Collision: capped-183 mass hull (280 m2 >> AREA_MIN 12) intersects the
    extractor's uncapped replica seed box by 86% (92% with +2 m pad) — the
    frontage union seeds it from GLB geometry at rebuild #5, no extractor
    change in this patch (note: swallow-guard clips to that replica box;
    extractor lane may mirror the cap there).
  - Residual (audit-excluded dressing): overlay awning steps out 1.88 m
    proud of 183's face, so its tip still crosses 182's west face at the
    capped position (glazing/sign at <=+0.30 m clear). Boss decision if
    awning must clear too (would cap 183 at ~5.1 m pull).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 AWNING TIP CLAMP (follow-up to PULL GUARD above; boss decision:
  mass stays, dressing clamps; rides rebuild #5). Proves:
  temp/opencode/pullguard_{before,after}_slot.png (+_slot_crop) +
  pullguard_after_solo_square.png (960x600 EEVEE; masses pinned at R1
  offsets in both modes, dressing raw vs clamped via real
  bs._dressing_avail).
  - CLAMP landed: overlay dressing for PULL_TO_SIDEWALK_IDS limited by
    `_dressing_avail` (17 ray samples across the face vs drawn neighbours at
    R1 final positions via shared `_drawn_boxes`/`_pulled_offsets`, minus
    0.3 m clearance). `_doff(off, w)` centre-clamps every element in both
    face branches (glazing/planks/mullions/sill/door/sign/inset/awning
    steps/valance/bracket/hanging; extents 0.10-1.90 m), thickness kept,
    <=2 cm extent-proportional stagger preserves square-on front layering
    (sign over awning bands over glazing). Apron depth clamped to avail
    too, face-anchored when clamped. Non-pulled buildings identity.
  - Avail per id: 183 = 0.001 m (flush-fit; face gap is the R1 0.3 m), all
    others >= 12.1 m (unclamped, byte-identical). 183 raw awning clearance
    -1.0 (crossing 182) -> clamped min +0.371 m across all 9 elements
    (awning tips +0.378/+0.379). Apron: 183 gap 4.61 m -> 0 (no strip in
    slot); others ~0.3 m already suppressed, unchanged.
  - Mass offsets unchanged vs R1 (11.743/7.487/49.776/24.137/6.895).
    Tri delta 0 (centre shifts only; prove 78 faces both modes).
  - Renders: slot-mouth pair — before shows red awning bar crossing the
    slot into 182's west face; after shows flush bands on 183's face, slot
    empty. Solo square-on after: sign (top, front layer) / awning bands /
    glazing read as before. Due-east in situ stays blocked by 182 (R1 note).
  - Validate: py_compile OK; pytest 52 passed.
- 2026-12-14 BACKDROP PINE/CYPRESS anti-blocky (template-only; rides #5;
  code landed, heavy proves QUEUED for boss serialization — owner PC
  overloaded, Blender stood down). Before evidence on disk:
  temp/opencode/pine_before_qa949.png (qa_rebuild4 downtown_949 cam:
  separated flat whorl discs, trunk gaps).
  - TEMPLATE edits (blender_scene.py): Mat_Tree_Pine darkened/cooled
    (0.035,0.085,0.04) -> (0.026,0.062,0.030), oak-family; `_tcone` 9->14
    segments, top ratio 0.30->0.16, radial+rim-z jitter, smooth normals
    (pine-only helper, no other callers); `_proc_pine_parts` 6 flat discs
    depth 0.30/spacing 0.44 -> 8 overlapping whorls depth 0.62/spacing
    0.36, two-tone pine/leaf_dark tiers, 2-segment tapered trunk (8 sides),
    spike depth 0.50. Template names/seeds/heights unchanged (top 4.02 m
    <= 4.07 m; width similar) — placements scale by name from fixed base
    dims, geometry feeds no placement decision, so counts identical by
    construction (dark_cypress/pine_2 stage swaps untouched).
  - Tris: est ~524/tree (9 cones x 52 + 2 trunk cones x 28) vs 248 before,
    under the ~800 cap — MEASURED readout queued (prove script prints
    loop-triangles per template).
  - RESULT (boss heavy slot, single prove run): measured tris 524/tree
    both templates (was 248, slice-19 measurement; cap ~800 met), dims
    z=4.07 m preserved (cypress 2.37x2.35, pine_2 2.88x2.82). After renders
    temp/opencode/pine_after_{qa949,roadside}.png vs pine_before_qa949.png
    (qa_rebuild4 downtown_949 cam): continuous tapered two-tone tiered
    cones, no trunk gaps/disc read; roadside close-up shows smooth whorl
    bands. Before-roadside pair skipped (single-run budget; qa949 pair is
    the discriminating same-camera evidence).
  - Counts: unchanged by construction — template names/seeds/heights same,
    placements scale from fixed base dims, dark_cypress/pine_2 swaps by
    name untouched; no placement code edited.
  - Validate: py_compile OK; pytest 52 passed.

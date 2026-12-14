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

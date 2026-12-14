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

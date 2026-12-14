# CRITIC CHECKPOINT 2026-12-14 10:54 CT (boss critique, cap rule)

Method: 3 lanes running (MODELS slice 11, frontage-collision fix, traffic
avoidance) → boss critiqued directly, incl. code-diff review. HEAD
`c96cbdf` == origin at start. Rebuild publish still HELD on collision lane.

## Lane verdicts

### MODELS slice 11 — IN PROGRESS (no finals to score yet)
Newest renders are slice-10 kit proves (already boss-scored: oak 8,
houses 6). Slice 11 scope: Kenney roof colour remap + house-kit lot
rollout. Trend carried: roof 8 · church 7 · drive 7 · frontage 7 ·
crepe 6 · kit houses 6 · kit oak 8. Boss re-scores at slice landing.

### Frontage collision fix — ON TRACK (root-cause fix in diff)
Extractor now unions per-material fragments per pulled building: zone
components near each footprint (65 m pad) clustered by bbox touch,
largest footprint-touching cluster → one hull, fragments inside dropped.
Verifier's predicted centre now replicates blender_scene._sidewalk_pull
(face-normal math) instead of the centroid-direction estimate — the
09:56 probe's "no rect within 15m" was partly that estimate's fault.
Boss caveats to verify at landing: union hull must not over-cover
(apron/sidewalk blockage — point-cover + old-centre-uncovered checks),
and all-5 frontage PASS on the regenerated rects before publish.

### Traffic avoidance — code PASS, gap logs owed
game.js diff reviewed: forward-corridor projection in smoothed-heading
frame, vehType dims (len/w per selected ride), gap-based braking profile
(sqrt(2·a·slack), vehicles 1.2 m gap @3.2 m/s², skate/bike 2.0 m @2.2),
no brake-checks from behind, brake-only (centreline graph has no lanes —
stated honestly in code). Replaces the flat 6 m stop that overshot.
Pending lane evidence: min-gap logs per scenario + near-miss regression.

## Buildings trend (boss, unchanged this round)
Roof 8 · Church 7 · Drive 7 · Frontage 7 · Crepe 6 · Kit houses 6 ·
Kit oak 8. No aspect moved this checkpoint (no new finals).

## Queue state
Landed since 10:24: MODELS s8 (`e171e5d`), kit adoption (`c96cbdf`),
merge hybrid + ship decision (`241551b`), Golden (`9e58288`).
Publish gate: collision lane PASS → commit rects + GLB + ground →
live verify. Then reload rotations: set-dressing blender pass (needs
MODELS free), rebuild #2 with slices 7–11 + tree guard. Interiors +
animation polish PARKED. Storyboard updated with this checkpoint.

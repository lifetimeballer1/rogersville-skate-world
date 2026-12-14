# CRITIC CHECKPOINT 2026-12-14 10:24 CT (boss critique, cap rule)

Method: 3 lanes running (MODELS slice 8, frontage-collision fix, merge
clip-fix) → boss critiqued directly. HEAD `45df750` == origin at start.
Rebuild artifacts from the slice-6 build sit uncommitted in-tree
(packed GLB 29.6 MB unmerged, fresh ground bake, extracted rects) —
publish HELD on the collision lane below.

## Lane verdicts

### MODELS slice 8 — JUST LAUNCHED, no renders yet
Trend carried (boss): roof 8 · church 7 · drive 7 · crepe 6 · frontage 6.
Slice 8 scope: sign textures on downtown boards + glazing variation.
Tree-guard note from slice 7 stands: downtown sidewalk trees exempt by
design (SV-positioned) — boss override only if owner asks.
No feedback this round (prompt already carries boss anchors).

### Frontage collision fix — IN PROGRESS (publish gate)
No tool diffs or artifacts yet; diagnosis phase. Recapping the blocker
for the record: point-cover probe found only 642668949's pulled centre
inside any rect; 183/181/189/182 pulled centres inside none, while
fragment rects cluster ~11–17 m east of predicted centres (181/182 pass
the verifier's nearest-centroid front-distance check but cover no centre).
Open hypotheses the lane must separate: (a) extractor fragments buildings
into overlay/mass islands and the union hull isn't emitted; (b) verifier's
predicted centre (centroid-direction shift) doesn't match the builder's
face-normal pull; (c) builder pull misdirected for some ids. Publish stays
held until all-5 PASS + point-cover clean + no stale rects at old centres.

### Merge clip-fix — IN PROGRESS (temp prototyping)
No repo diffs yet; temp diag/prototype activity fresh (mergefix dir).
Boss whole-map diagnosis stands: tool copies whole mega-prims per cell
(VEC3 9.28M→20.99M elems, buffer 301→683 MB, pack 62–85 MB vs 29.6 MB
unmerged). Fix must clip triangles per cell; ship verdict needs packed
≤~40 MB + calls proof at 750 m. Unmerged pack remains the safe ship path.

## Rebuild state
Built from slice-6 state: plain GLB 169.7 MB ✓, ground bake (road delta
median 0.006 m, 100% coverage) ✓, packed unmerged 29.6 MB ✓, extract
1,552/1,594 matched ✓, verify 11 PASS / 3 frontage FAIL. Intermediates
(chunked/pruned/merged plains, 300–688 MB) now gitignored by this commit.

## Buildings trend (boss, unchanged this round)
Roof 8 · Church 7 · Drive 7 · Crepe 6 · Frontage 6. Slice 8 targets the
two 6s (sign legibility, glazing variation; crepe close-pill residual).

## Queue state
Landed since 09:56: MODELS s7 (`45df750`), base module (`898af2b`),
spawn fix (`1487de0` in same push batch), runbook+verifier (`8ffb3e0`).
Next rotations when lanes land: Golden-hour ToD balance (game.js),
set-dressing blender pass (after MODELS + rebuild), then rebuild #2
with slices 7–8 + clipped merge if proven. Interiors entry + animation
polish PARKED (owner). Storyboard updated with this checkpoint.

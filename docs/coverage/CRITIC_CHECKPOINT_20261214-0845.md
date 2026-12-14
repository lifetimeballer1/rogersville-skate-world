# CRITIC CHECKPOINT 2026-12-14 08:45 CT (boss critique, cap rule)

Method: 3 sub-agents running at checkpoint time (MODELS slice 2, wiring,
photo-spot table) so boss critiqued directly per cap — no 4th agent spawned.
Server restarted twice during this checkpoint; all lanes survived (MODELS
slice-2 render `s2r0_church_yaw0.png` 08:44; wiring/spot WIP intact on disk).
HEAD `a534da0` == origin at start. Street View: not used this pass — MODELS
renders judged as isolated builder proves vs R34 anchors (local-reference
rule unchanged, nothing shipped).

## Lane verdicts

### MODELS — CONCERNS (loop continues, below 8/10 gate)
Slice 1 committed `a534da0` (spires, crepe blossom, roof UV fix + hashed
light roofs, sign/awning boards). Boss independently viewed r3 proves;
self-scores were generous. Mini-scene isolation caveat applies (no road/
treeline context), so scores are building-aspect only:

| aspect | self | boss | note |
|---|---:|---:|---|
| church (spire/massing) | 7 | **5** | tall spire now clears ridge ✓, but plain brick box, **brick texture repeat far too large**, no side windows in prove frame |
| crepe myrtle | ~6 | **4** | blossom clusters sit only on TOP of a flat disc canopy — reads as pink bumps on a pancake, flanks bare |
| tl688 roof | 8 | **8** | light metal roof lands ✓ (only gate passed) |
| tl688 building | 8 | **6** | plain white box in this angle; wide pale drive apron still present (slice-2 item) |
| downtown signs | 7 | **5** | board thin/washed pink, floats detached above awning; awning reads, board doesn't |

Trend vs R34 (overall views 2-4): building aspects moved up within-band;
no 8/10 gate crossed except roof tone. Feedback sent to MODELS session:
(1) crepe canopy VOLUME + flank blossom, not top-only dots (slice 2 already
scoped "flank heights" — boss adds: fix the disc form itself, multi-lobe);
(2) church brick repeat scale (add to slice 3 if not cheap in slice 2);
(3) downtown board contrast/thickness + seat on awning line.

### Wiring (D/E riders + variants + longboard/ebike/atv) — ON TRACK
Uncommitted diff reviewed (game.js +138/−, index.html +12 buttons).
Rig-category design clean: `player.type` stays the trick category,
`player.vehType` the selected file; variants copy base offsets/radii via
`rigCat` fallback; D/E added with key map {6,7,8,9,0} replacing the old
hardcoded ternary; peds guard fixed (only B/C feed pedTemplates).
Nits sent: police/taxi params are NOT verbatim sedan (maxV 22/accel 5.2 —
brief said copy base; harmless but fix or justify); ATV chase cam 9.8 is
car-distance for a 2.1m vehicle. Caveat: review covered diff part-way;
lane's own headless screenshots (D/E swap, 4 new types driving) still owed
— boss re-verifies on landing before commit.

### Photo-spot table (all 10) — ON TRACK, pending captures
Uncommitted diff in data/photo_spots.json + web/photo_spots.js only (scope
clean). Boss arithmetic cross-checks pass: spot 9 lon −87.29379→−87.2948225
= the reviewer's ~94m xy↔latlon split, yaw 90→180 now faces south as text
says; spot 10 x 2318→2294.6 = 23m move onto Wheeler, yaw 270 west ✓;
spot 4 moved 25.7m with xy↔latlon change consistent (+25.8m lat) ✓;
yaw fixes 2 (0→214 SW), 3 (0→216 SW), 5 (90→278 W), 8 (0→108 ESE) now
agree with face text. Remaining proof: lane's headless captures at
2/4/9/10 framed on named features — boss verifies screenshots pre-commit.

## Skills (owner request mid-checkpoint)
16 pstack skills from cursor/plugins installed to user skills
(`~/.config/opencode/skills/`): swarm, architect, blast-radius,
benchmark-checklist, figure-it-out, interrogate, show-me-your-work, arena,
correct, principle-attack-the-premise, principle-fix-root-causes,
principle-prove-it-works, principle-sequence-verifiable-units,
principle-guard-the-context-window, principle-explain-the-number,
principle-boundary-discipline. All carry `disable-model-invocation: true`
(Cursor slash-command style) — invoke manually by name when wanted;
prove-it-works / guard-the-context-window match existing boss rules.

## Queue after current lanes (cap 3, rotate on landing)
Interiors entry PARKED (owner). Next per EXTERNAL_REVIEW_QUEUE.md:
emote wiring in game.js (after wiring lane) · run-timer real-elapsed fix ·
spin/air 180 tune · compare restore-position + bind C · tree road-guard
(blender_scene, after MODELS) · spawn-downtown check · sign PNG generation ·
set-dressing yards · perf merge/instance (big). MODELS loop never idles
until building aspects ≥8 boss-scored or owner stops it.

# CRITIC CHECKPOINT 2026-12-14 09:56 CT (boss critique, cap rule)

Method: 3 lanes running (MODELS slice 5, core-loop, dressing data) → boss
critiqued directly. HEAD `3982435` == origin at start. Storyboard updated
with this checkpoint (`/storyboard.html`).

## Lane verdicts

### MODELS slice 5 — CONCERNS (frontage approach failing its proves)
Boss viewed s5r1 finals (street/isolation caveat as before):
- Church **7** holds (full nave + spire in frame, small brick courses).
- Crepe **6** holds (pink on lobe tops only in leemid framing; front faces bare — distribution fix did not land as intended).
- Drive **7** holds. Roof **8** holds.
- Frontage **4** (was 5): s5r1_downtown_949 square-on still does not read
  as a storefront — one dark glazing band, sign board thin/cropped at top,
  monolithic grey slab floating over the lawn strip. Side render: solid
  block reads correctly from the side (void closed ✓) but the front —
  the only face the street sees — fails. Three slices of skin iterations
  have not produced a readable storefront.
Direction change sent: abandon skin for the 5 quantified buildings;
pull the MASSES to the sidewalk line in the builder (existing storefront
treatment on the mass face then sits at the line; aprons shrink by the
same offsets 7.8–50.1 m). Boss verified extractor derives rects from GLB
components (tools/extract_blender_buildings.py:9-16), so moved masses
carry collision with them — the slice-4 "OSM footprint" objection does
not apply. Crepe: spherical cluster distribution (front hemisphere
proven from road-side camera). Slice 6 ships in the rebuild regardless;
loop continues after for any aspect still <8.

### Core-loop correctness — code PASS, proofs owed
Boss-reviewed game.js diff: timer consumes real elapsed capped 0.5 s/frame
(pause-safe via play-only branch) ✓; compare saves pose on first entry,
leaveCompare restores pose+rig root, startRun order swapped to
restore-then-respawn, KeyC bound + hint updated ✓; spin 2.2→2.9 rad/s
(~211° flat max) with labels by actual yaw (≥165°/330°/660°), scoring
rounded value unchanged ✓. No defects found. Lane's probe logs
(clock-vs-wall, compare coords, yaw-delta) are the remaining evidence —
boss verifies screenshots at landing before commit.

### Dressing data — IN PROGRESS
`build_dressing` + geometry helpers added to build_world_data.py (+301
lines, one function + helpers, scope contained); test regen in temp
(`world_test2`), no `dressing.json` in data/world yet. Pending lane's
source inventory counts, validation (touch road+building, outside
footprints), and coverage summary. No scope creep visible at def level.

## Buildings trend (boss scores)
Roof 8 · Church 7 · Drive 7 · Crepe 6 · Frontage 4. Trend: everything
except frontage converged ≥6 with two gates passed; frontage is the
remaining beta blocker and gets the massing approach in slice 6.

## Queue state
Landed since 09:23: MODELS s4 (`2e41fc4`), storyboard (`3982435`).
In flight: MODELS s6 (next), core-loop proofs, dressing data.
Boss rebuild after slice 6 (blender_scene quiet): MODELS s1–s6 +
interiors geometry + signs + merge step, then extractor-rect verify
(skin-line buildings) + ground re-bake + publish. Then rotations:
tree road-guard, spawn check, set-dressing blender pass.

# Atmosphere S2 — watercolor cloud sky (evidence, P2 pass)

Branch `feat/atmosphere-s2-clouds`, PR #383 (base `feat/atmosphere-s1-variants`).
The two sheet files are not in the repo or on disk (chat attachments only); the
sheets are not copied into `refs/` by boss decision. This README is the
comparison record.

## How the shots were taken

390x844 headless Chromium (SwiftShader), photo mode on, forced with
`__rsw.atmosphere.force({ variant, weather: 'clear', rain: 0, holdQuality: true })`.

Spot: the S1 road spot (26.1, -629.6). Measured settled chase-camera view
azimuth at this spot: heading 90 -> az 24 (the S1 road view; frame shows az
~5..43), heading 235 -> az 39/40, heading 15 -> az 47. Pitches follow the S1
shots: 0.0 for clearDawn/mistyMorning/gathering/storm, -0.10 goldenDusk,
-0.12 moonlitNight.

Cloud layouts sit in the road view: bank at az 3..45 (`ROAD_BANK_AZ`), right
side az 49..150 open for clearDawn and gathering. `ROAD_VIEW_AZ = 24`.

## Files

| File | What it shows |
|---|---|
| `clearDawn_390x844.png` | 01 Clear Dawn, Q2, az 24: 5 quads (4 cumulus humilis + 1 cirrus), 5 birds, cover 0.25 |
| `mistyMorning_390x844.png` | 02 Misty Morning, Q2, az 24: 14 quads — a stepped ceiling in three overlapping distance tiers (540-560 / 650-660 / 740-750 m) plus alto sheets, ragged lower edges fading into the horizon haze, cover 0.45 |
| `gathering_390x844.png` | 03 Gathering Rain Clouds, Q2, az 24: 2 clouds (1 hero congestus tower with broad crown + straight sides + hazed base, 1 lower altostratus band at az 36) + virga card under the tower (3 quads), cover 0.75 |
| `storm_390x844.png` | 04 Storm, Q2, az 24: 14 quads, 5 nimbus in one closed bank with a hazed base + 5 low wide strato bands stepping the ceiling down to the fog, cover 0.972 |
| `goldenDusk_390x844.png` | 05 Golden Dusk, Q2, heading 235 / az 40: 5 quads (cirrus + alto), 5 birds, cover 0.30 |
| `moonlitNight_390x844.png` | 06 Moonlit Night, Q2, heading 235 / az 40: 6 quads (stratocumulus patches + alto + wash), cover 0.35 |
| `gathering_heading15_390x844.png` | 03 from heading 15 / az 47: the side altostratus band from the other side (the hero tower at az 21 sits left of this frame; the tree gap at heading 15 is az 28..37) |
| `storm_heading15_390x844.png` | 04 from heading 15 / az 47: the nimbus wall from the other side |
| `q0_phone_clearDawn_3clouds_390x844.png` | Q0 phone tier: 3 humilis quads, 0 birds, cover 0.25 |
| `q0_phone_storm_3clouds_390x844.png` | Q0 phone tier: 3 nimbus quads (closed wall), 0 birds, cover 0.972 |
| `side_by_side_<variant>.png` | Per variant: the weather sheet panel text card next to the S2 Q2 capture (see note below) |
| `cloud_atlas_1024.png` | The 1024x1024 atlas, 4x2 cells: stratocumulus, cumulus humilis, cumulus congestus, cumulus nimbus / altostratus, cirrus, virga, wash |
| `s2_q2_report.json`, `s2_q0_report.json` | Per-variant `__rsw.atmosphere.clouds()` probes, draw calls, frame times, error counts |
| `drawcalls/*.json` | Q2 before (S1 84e823ee) and after (S2 P2); Q0 frame-by-frame probes of both builds and the pool-off run |

Side-by-side note: the sheet bitmap is a chat attachment only and is not on
disk or in `refs/`, so the left panel of each `side_by_side_*.png` is a text
transcription of the sheet panel (caption + clock + panel brief), not the sheet
bitmap. The right panel is the capture named in the card.

## Atlas (1024x1024, no image files)

4x2 cells of 256x512 px. Every cell paints only inside its art box (240x496,
8 px clear bleed on all sides). UV rects handed to the pool are grown by the
8 px bleed ring. Painted in `web/cloud_sky.js` (`paintCloudAtlas`),
deterministic PRNG.

### Drawing method (P2, same order for every cloud cell)

1. **Silhouette first.** One closed outline filled once: flat/gently stepped
   base, side curves, and cauliflower lobes only on the top edge
   (`heapOutline`), or a full-width wall with an uneven torn top edge
   (`wallOutline`). No ellipses, no stacked circles, no second fill.
2. **Value bands inside the silhouette.** One vertical gradient top to bottom
   (cream lit top -> warm sand mid -> wet slate/steel/ink underbelly), then
   broad low-alpha horizontal washes that melt the bands together (clamped to
   the silhouette width at that height so they never leak outside a tower's
   waist).
3. **Brush texture.** 300-800 short semi-transparent strokes (alpha 0.05-0.17)
   along the form, rejected if they leave the outline.
4. **Wet rim.** A 2-3.4 px gradient stroke, alpha fading to nothing at its
   ends, on the underside and lower shadow side only. No ink outline on any
   cloud: every stroke is translucent (test enforces alpha < 0.7).
5. **Hatching.** Fine, sparse 1-1.6 px lines in the underbelly only (50-70 per
   heap cell, 34 for altostratus).

### Per cell

| Cell | Painted band (px of 496) | Quad aspect | What is painted |
|---|---|---|---|
| stratocumulus | 112 | 2.14 | Low flat heap, 6 irregular crown bumps, cream top, slate base |
| cumulusHumilis | 150 | 1.60 | Low puffy heap, 5 crown bumps, flat base |
| cumulusCongestus | 400 | 0.60 | One tall tower: base 156 wide, waist 100, shoulder 132, 4-lobe lit crown; sides curve inward from base through waist to shoulder (no side lobes); base tapered into haze (bottom 17% of the band wiped to transparent so the base dissolves instead of a hard flat cut) |
| cumulusNimbus | 150 | 1.60 | Dark wall full width (228 of 240), 7 uneven torn teeth (depth 38, deep tears and shallow nicks), pale wet strip along the torn top, near-black flat rain base |
| altostratus | 90 | 2.67 | Wide grey ceiling band, lobe-free, soft tapered ends, darker soft underside |
| cirrus | 90 | 2.67 | 5 thin pulled streaks, each a gold/cream/steel sliver plus a cool under-sliver, 8 fine strokes along it |
| virga | 440 | 0.55 | Small 4-bump cloud hem (164 wide) with 30 scattered grey strands of uneven drop and sway, denser at the hem, stronger veil and core lines |
| wash | 496 | — | Kept: one soft radial fillRect, no strokes |

The painted band is the fix for the stretched look: each sprite samples only
its cell's band (grown by the 8 px bleed) through `quadUv`, and every layout
quad has `w/h = 240 / band.h`, so the shape keeps its painted proportions on
screen (test enforces the aspect on every layout slot). The atlas view shows
each cloud at its true painted shape.

## Pool and counts

One instanced quad pool (15 quads max: 14 cloud slots + 1 virga) with one
material and one 1024 texture = one draw call. Birds are one `Points` draw (5
flecks, clearDawn + goldenDusk, Q1/Q2 only). Cloud quads keep `depthWrite: false`.

| Tier | Cap | clearDawn | mistyMorning | gathering | storm | goldenDusk | moonlitNight |
|---|---|---|---|---|---|---|---|
| Q2 | 14 | 5 (+5 birds) | 14 | 2 (+virga) | 14 (5 nimbus) | 5 (+5 birds) | 6 |
| Q1 | 8 | 5 (+5 birds) | 8 | 2 (+virga) | 8 (5 nimbus) | 5 (+5 birds) | 6 |
| Q0 | 3 | 3 | 3 | 2 | 3 (3 nimbus) | 3 | 3 |

At cover 1.0 every variant caps out at its tier: Q2 14, Q1 8, Q0 3. Storm
count / nimbus by cover (Q2): 0 -> 0/0, 0.25 -> 4/3, 0.5 -> 7/5, 0.75 -> 12/5,
1.0 -> 14/5. `clouds().atlas` reports 1024.

## Draw calls and the Q0 +2 question

| Case | Before (S1 84e823ee) | After (S2 P2) |
|---|---|---|
| Q2 clearDawn (road spot) | 339 calls | 337 calls |
| Q2 storm (road spot) | 338 calls | 335 calls |
| Q0 storm, frame by frame (7 frames) | 187 every frame | 190 every frame |
| Q0 storm, pool hidden at frame 4 | — | 186,186,186 then 185 every frame |

Q0 probe (`drawcalls/q0_probe_*.json`, same frame rendered repeatedly at Q0
on the storm variant):
- **S2, pool on:** 190, 190, 190, 190, 190, 190, 190. Constant: the Q0 draw
  count is not frame-dependent on either build.
- **S2, pool hidden:** 186, 186, 186, 185, 185, 186, 186 (pool forced off at
  frame 4; `poolOff` marks frames where it was off). The pool is exactly
  **1 draw call** with 3 instances, one mesh, one material.
- **S1 (84e823ee):** 187 every frame, no pool object.
- Visible-object diff S1 vs S2 at the road spot: the cloud pool (+1 mesh); the
  rest of the +/- is scene streaming between the two boots — loot-crate meshes
  32 -> 37, loot-toolbox 30 -> 27, and a few static batches swapped by hash
  (same count of batches). Nothing else was added.

Answer: the cloud pool is 1 draw (3 instances), and no other object was added
by S2. The earlier "+2 at Q0" is not a cloud object and not frame-dependent:
the same build gives a constant count every frame, and the difference between
S1 and S2 boots is +/-1-3 draws of loot-crate/static-batch culling variance,
plus the 1 pool draw. Frame times are SwiftShader CPU rendering on this VM and
are not phone fill-rate numbers.

## Variant comparison against the weather sheet

| # | What the sheet shows | What the S2 P2 capture shows | What still differs (one line) |
|---|---|---|---|
| 01 Clear Dawn | Low dawn sun off-frame left, thin scattered warm altocumulus and a few small puffy humilis over the road | 4 pale humilis heaps (cream tops, slate bases, crown scallops) + 1 gold cirrus streak, 5 bird flecks; sun ahead | Heaps read as soft loaves at 390 px; no warm sun rim; the bank sits left and centre, not right as in the sheet panel. |
| 02 Misty Morning | Flat grey stratus blanket merging into valley fog, no puffy shapes | Stepped grey ceiling: near, mid and far strato tiers overlapping 15 deg down to 3 deg, alto sheets woven in, ragged lower edges fading into the horizon haze | Reads as a receding overcast ceiling; the low mist under it is S3 (cards), not clouds. |
| 03 Gathering Rain Clouds | One tall bright congestus tower bank west with virga hanging to the horizon and blue gaps to the right | One tall congestus tower with straight sides through a gentle waist, a broad 3-lobe crown cap and its base tapered into the haze; one lower altostratus band to its right (az 36); the virga hem and grey curtain hang under the tower; blue-grey gap right of the band | The tower is grey-white, not bright cream; the heading-15 frame shows the side band, not the tower. |
| 04 Storm | Full dark nimbus wall over the whole sky with a heavy rain shaft and lightning | One closed dark nimbus wall with a ragged torn top and pale wet strip; its rain base dissolves into the haze and five low wide strato bands step the ceiling down across the lane to the horizon fog | No painted rain shaft or lightning (rain is S1 lines; lightning out of scope for S2 clouds). |
| 05 Golden Dusk | Warm orange sky, full sun disc on the horizon centre-right, lit rust-gold cirrus streaks across the upper sky | Warm sky, one lit gold-cream cirrus patch top-left, a soft altostratus slab; the tree hides most of the sky at this heading | Cirrus is gold but only one patch is in frame and no full sun disc is in frame from this heading. |
| 06 Moonlit Night | Pale lit stratocumulus patches around a high moon in a slate-navy sky | A lit stratocumulus row of low heaps with visible crown scallops, plus stars; the moon is not in frame (az 225, el 38, above the chase frame) | Patches sit toward the moon, not around a visible moon. |

## Pass bar (P2)

- No visible circle stacks in any cell: **pass** — the atlas cells are single
  silhouettes (`cloud_atlas_1024.png`); the road shots show heaps, towers,
  wall, band, streaks and curtain, no stacked circles.
- Storm top edge ragged: **pass** — uneven torn teeth along the whole wall in
  `storm_390x844.png` and `storm_heading15_390x844.png`.
- Congestus reads as one tower at 390x844: **pass** — waist, shoulder and
  single lit crown, in `gathering_390x844.png` and
  `gathering_heading15_390x844.png`.

No cell reads as circles. Weakest points for a later pass: the heap crown
bumps are small at 390 px (humilis/strato look like loaves), and the
congestus crown bumps look knobbly.

## P2b gathering layout fix (after P2 acceptance)

- `LAYOUT_GATHERING` now shows one hero congestus tower (az 21, y 190) at the
  variant cover 0.75, one altostratus band lower and to its side (az 36,
  y 228, w 250), and the virga card under the tower (az 21). The other alto,
  humilis, nimbus and wash slots moved to cover 0.78..0.97, so cover 0.75
  renders 2 clouds (+virga) instead of 3 towers + 3 fillers.
- Base seat: the tower base is **tapered into the haze** (`fadeBase: 0.17`
  in the congestus cell: the bottom 17% of the band is wiped to transparent
  with a destination-out gradient), so the base dissolves with no hard flat
  cut in open sky. It is not dropped behind the tree line: the road gap stays
  open to the horizon, so a drop behind trees would hide most of the tower.
- Storm, misty, dawn, golden and night layouts are unchanged.

## Errors

`__rsw.visualError` null, console errors 0, page errors 0 for both Q2 and Q0
captures and all draw-call probes.

## S3 fix pass (head `ca4902e1`)

- **Sky ceiling is no longer a plank.** The stratocumulus and altostratus cells
  now erase their lower edge with a ragged column wipe (`destination-out`, 34
  columns of uneven depth) instead of a flat base; the nimbus rain base gets a
  ragged 16 % wipe. Misty Morning is rebuilt as a stepped ceiling in three
  overlapping distance tiers (near 540-560 m, mid 650-660 m, far 740-750 m)
  with three alto sheets woven between; every tier's bottom dissolves before
  the next tier's solid body starts, down to the horizon haze. Storm adds five
  low wide strato bands (dist 735-745 m, y 112-122 m) under the nimbus base,
  across the lane and to both sides; at cover 0.5 the first 7 slots are still
  the 5 nimbus + 2 lead low bands. No variant shows a straight horizontal cut
  across open sky.
- **Gathering tower is no longer a curtain.** The congestus sides are a
  single smooth width curve (linear base-to-shoulder taper with one gentle
  waist pinch, no S-wave); the crown is 3 broad low lobes (height ~0.5 rx,
  smooth power 0.82) instead of 4 narrow fingers; the base keeps its 17 %
  taper into the haze. Matched against sheet panel 03: "One tall bright
  congestus tower bank west with virga hanging to the horizon and blue gaps
  to the right" — one tower, virga under it, open right side; the "bright"
  part is still only grey-white (the variant's cloud tint).
- Re-took `gathering_390x844.png`, `gathering_heading15_390x844.png` and
  `cloud_atlas_1024.png` at the same road spot (390x844, Q2 forced).

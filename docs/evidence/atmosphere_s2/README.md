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

## Final return pass (S2, last return): congestus cell rebuilt by hand + ceiling streaks removed

Head before this pass: `5644d57c`. This pass supersedes the "ragged column wipe"
in the section above (that wipe was the cause of the vertical ceiling streaks).

### Must-fix 1 — gathering congestus cell rebuilt by hand (`paintCongestus`)

**Why the body came out translucent (root cause).**
- The old cell was a generic heap: its fill was fine, but every brush stroke,
  wash and rim was drawn *unclipped*, so strokes spilled outside the
  silhouette (hairy edges, thin threads) and steep strokes (tilt up to ~54 deg)
  crossed the body as near-vertical light/dark threads, which the eye reads as
  see-through cloth.
- Low fill contrast: a flat steel/slate band ran across the whole lower body
  while the top stayed white, so the middle read as a grey "band showing
  through".
- The virga hem quad overlapped the tower base as a dark horizontal band
  through the lower third.
**What changed so it cannot happen again.**
- `paintCongestus` (new, hand-built): ONE closed silhouette; ONE opaque fill
  (`bandFill`, every stop alpha 1, cream top -> cool base); every overlay
  (shade gradient, cream-left light, warm/cool strokes, right rim, hatch) is
  drawn inside `g.save(); clipToPoly(g, shape); ... g.restore();` — a stroke can
  no longer leave the shape or thin the body.
- `clipToPoly` is also applied to `paintHeap`, the altostratus strokes/washes/
  rim/hatch and the heap rim path; `brushTexture` tilt is clamped to +-0.6 rad.
- Colours: bright cream on the lit left and top (`lit` gradient over the left
  55 %, cream/sand strokes on the left 45 %, cream top band), grey-blue on the
  shaded right (`shade` gradient to rgba(104,126,146,0.74) at the right edge,
  cool mid/steel strokes on the right, right-flank rim).
- Virga: the `VIRGA` card (its own atlas cell, `virga`) is placed under the
  tower (az 21, y 56, dist 595, w 60, h 108) and the tower base keeps the 17 %
  taper into haze; nothing dark crosses the body.

**Why the sides came out straight (root cause).**
- The old heap tower used a tiny width change (78 -> 58 -> 66 px over 346 px of
  height, a 2.4 % per-10-px taper) with a nearly flat profile, and a crown only
  ~22 px tall sitting on a 78-px shoulder: the outline was two almost vertical
  lines with a low flat cap. Its edge texture was smooth value noise of +-1 px
  on a 19-px wavelength, which a 0.5-px collinearity tolerance still fits.
**What changed so it cannot happen again.**
- Shape plan (`CONGESTUS_SPEC`, exported): base half-width `baseW 60`, waist
  `waistW 45` with a smooth `pinch 25 * sin(pi t)` curve to `crownW 84` at the
  shoulder (`t^0.72` growth), rounded shoulder corners (quarter ellipse 8 x 14
  px), three crown lobes inset 4.5 px from their slots with a shallow U floor
  (not a knife slit), crown top `crownTop 10`, and a 17 % base taper
  (`fadeBase 0.17`).
- `sideEdge`/crown/corner/hem run a **triangle-wave crimp displaced along the
  outward normal** (1.9-3 px, 10-24 px waves) — sampled at 220 points per flank
  and 48 per lobe — and the finished outline is resampled every 2.6 px with an
  alternating +-1.9 px normal crimp (`triEdge`, `paintCongestus`). A sine was
  not used for the crimp: a sine's inflection point is locally straight (a
  10-px chord can sit within 0.5 px of it); a triangle wave turns every ~5 px.
- The floating second shape is gone: the extra quad was the gathering
  layout's slot 1 (altostratus) at t = -0.5, visible at cover 0.75. All
  non-hero gathering slots now sit at t >= 0.80 (tower at -0.5, az 21), so
  cover 0.75 draws exactly one cloud (1 cloud draw, Q0/Q1 = 1).

**Proof (run: `edge_check.mjs`, output `alpha_check.json`; atlas regenerated from
the shipped `web/cloud_sky.js`).** Alpha-edge check = marching-squares
alpha=128 outline (linear interpolation of the AA alpha, sub-pixel), longest
chord with all outline points within tol of it:
- single shape: 1 component (area 38294 px, >= 30 px), no second shape.
- crown 169 px vs narrowest shaft 95 px: **1.78 x** (rule >= 1.4).
- body opaque: 33548 pixels >= 4 px inside the silhouette above the taper,
  **0 holes, min alpha 255** (alpha 1).
- straight silhouette runs above the 17 % taper: **max 5.5 px at tol 0.5**
  (rule <= 8 px; 1.1 % of the 496-px cell height); 8.2 px at tol 1.0
  (1.7 %). Full outline incl. the designed base fade: 20.6 px at tol 0.5,
  all of it inside the taper zone (y 388..393).
- 3x crop of the tower: `gathering_tower_crop3x.png`; shot:
  `gathering_heading21_390x844.png` (390x844, heading 21, Q2 forced,
  clouds drawn = 1). At 390 px: one tall bright tower, three-lobe crown wider
  than the stem, cream left/top, grey-blue right flank, opaque body, hazy base
  with virga hanging under it, open sky to the right.

### Must-fix 2 — Misty Morning ceiling: no vertical streaks

**Root causes (two).**
1. `eraseBottom`'s ragged wipe filled 34 independent per-column
   `fillRect` gradients -> a visible alpha seam between adjacent columns (a
   vertical stripe in the underside).
2. `heapOutline`'s `rim` array jumped from the left base back up to the left
   shoulder (`...left.slice(0, 3)`), and `wetRim` stroked that jump as a thin
   straight vertical line through every stratocumulus / cumulusHumilis cell —
   visible as a hairline "rain shaft" hanging from each ceiling sheet (found
   in the 3x crop; `dbg_rim.mjs` showed an 87-121 px jump in the rim path).
**Fixes.**
- `eraseBottom` ragged branch: smooth bottom fade (one linear gradient) + 22
  2D-value-noise radial bites (value noise + rng jitter, clamped inside the
  cell bleed and below the taper top) + 60 small fluffy scallop blobs along
  the top of the wipe. No per-column fill; no clamped flat-ended blobs.
- `heapOutline` rim is now one continuous polyline (right shoulder -> right
  base -> base -> left base -> left shoulder); `wallOutline` rim likewise.
  Verified: zero gaps > 20 px in any rim.
**Proof.**
- atlas cells (alpha): longest vertical column stripe (adjacent columns with
  an alpha step > 12 that keeps the same alpha row to row, 26..234 px inside
  the sheet) = **1 px** for stratocumulus and **1 px** for altostratus.
- 390x844 frame, sky region x 10..234, y 25..270: longest vertical line of
  constant brightness on both sides of a luma step > 5 = **9 px** (old
  column-wipe shot: 8 px in the same metric, but with the old wipe the
  row-to-row alpha seam was 26 px in the cell and the rim hairlines were
  plainly visible; the new 3x crop `misty_ceiling_crop3x.png` shows soft
  blobby undersides with no vertical line).
- 3x crop: `misty_ceiling_crop3x.png` (x 20..220, y 40..240, 3x).
- Also saved: `q0_phone_mistyMorning_390x844.png`,
  `q0_phone_misty_ceiling_crop3x.png`, `q0_phone_storm_3clouds_390x844.png`.

### Pool / draw calls (unchanged)

One instanced cloud pool, one atlas material, one draw call for clouds; mist
is still one pool / one draw. `s2final_q2_report.json`: gathering `clouds: 1`,
calls 329 (Q2), `s2final_q0_report.json` calls 186 (Q0, 3-cloud cap), console
errors 0, page errors 0, `visualError` null. Frame time (SwiftShader only):
Q2 median 800 ms / Q0 median 310 ms — not a phone measurement.

### Tests

`node --check web/cloud_sky.js` ok. On this branch (S2) the suite:
ambient_air 4251, mobile_crash_budget 50, atmosphere_clouds 29524,
atmosphere_variants 15499, vfx_fog_sky 43, visual_grade 55, night_ramp 68,
weather_teeth 36132, day_cycle 104 checks — all pass. (`atmosphere_mist_test`
exists only on the S3 branch, not here.) `atmosphere_clouds_test.mjs` was
updated for the new gathering layout (1 cloud at cover 0.75, side alto at
0.86), `CONGESTUS_SPEC.crownW/waistW >= 1.4`, cream / grey-blue gradient
stops, single opaque fill + clipped rects.

### Still weak (own review at 390 px)

- The right-side grey-blue shading is real in the cell but reads subtle at
  390 px; the tower is mostly cream-white with a cool right edge.
- The crown still reads as three rounded bumps on a fairly level cap rather
  than billowing cauliflower; the tower is a clean club/column shape.
- In Q0 (3-cloud cap) Misty Morning, the ragged underside of the strato
  sheet is deeper and hangs as soft grey tongues; it is the accepted ceiling
  look, not a column wipe, but it is more visible than in Q2 where more sheets
  overlap.

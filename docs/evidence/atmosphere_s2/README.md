# Atmosphere S2 — watercolor cloud sky (evidence, P1 pass)

Branch `feat/atmosphere-s2-clouds`, PR #383 (base `feat/atmosphere-s1-variants`).
The two sheet files are not in the repo or on disk (chat attachments only); the
sheets are not copied into `refs/` by boss decision. This README is the
comparison record.

## How the shots were taken

390x844 headless Chromium (SwiftShader), photo mode on, forced with
`__rsw.atmosphere.force({ variant, weather: 'clear', rain: 0, holdQuality: true })`.

Spot: the S1 road spot (26.1, -629.6). Measured settled chase-camera view
azimuth at this spot: heading 90 -> az 24 (the S1 road view; frame shows az
~5..43), heading 235 -> az 39, heading 15 -> az 47. Pitches follow the S1
shots: 0.0 for clearDawn/mistyMorning/gathering/storm, -0.10 goldenDusk,
-0.12 moonlitNight.

Cloud layouts sit in the road view: bank at az 3..45 (`ROAD_BANK_AZ`), right
side az 49..150 open for clearDawn and gathering. Golden and moonlit centre
their slots on the road view too. `ROAD_VIEW_AZ = 24`.

## Files

| File | What it shows |
|---|---|
| `clearDawn_390x844.png` | 01 Clear Dawn, Q2, heading 90 / view az 24: 5 quads (4 cumulus humilis + 1 cirrus), 5 birds, cover 0.25 |
| `mistyMorning_390x844.png` | 02 Misty Morning, Q2, az 24: 14 quads (stratocumulus blanket + alto + washes), cover 0.45 |
| `gathering_390x844.png` | 03 Gathering Rain Clouds, Q2, az 24: 6 clouds (3 congestus towers + alto) + virga card (7 quads), cover 0.75 |
| `storm_390x844.png` | 04 Storm, Q2, az 24: 14 quads, 5 nimbus in one closed bank, cover 0.972 |
| `goldenDusk_390x844.png` | 05 Golden Dusk, Q2, heading 235 / az 40: 5 quads (cirrus + alto), 5 birds, cover 0.30 |
| `moonlitNight_390x844.png` | 06 Moonlit Night, Q2, heading 235 / az 40: 6 quads (stratocumulus patches + alto + wash), cover 0.35 |
| `gathering_heading15_390x844.png` | 03 from the second heading (15, az 47): the congestus towers from the other side |
| `storm_heading15_390x844.png` | 04 from the second heading (15, az 47): the nimbus wall from the other side |
| `q0_phone_clearDawn_3clouds_390x844.png` | Q0 phone tier: 3 humilis quads with flat bases, 0 birds, alpha cap 0.55, az 24 |
| `q0_phone_storm_3clouds_390x844.png` | Q0 phone tier: 3 nimbus quads (closed wall), 0 birds, alpha cap 0.55, az 24 |
| `cloud_atlas_512.png` | The 512x512 atlas, 4x2 cells: stratocumulus, cumulus humilis, cumulus congestus, cumulus nimbus / altostratus, cirrus, virga, wash |
| `s2_q2_report.json`, `s2_q0_report.json` | Per-variant `__rsw.atmosphere.clouds()` probes, draw calls, frame times, error counts |
| `drawcalls/*.json` | Before (S1 commit 84e823ee) and after (S2) draw calls and frame times on the road spot |

## Atlas (512x512, no image files)

4x2 cells of 128x256 px. Every cell paints only inside its art box (112x240,
8 px clear bleed on all sides); the UV rect handed to the pool is grown by the
8 px bleed ring. Painted in `web/cloud_sky.js` (`paintCloudAtlas`),
deterministic PRNG.

P1 painter changes:
- `cumulusCongestus`: one tall tower — wide shadowed belly, bulging lit crown
  (cream top), wet slate right side and lower third, firm flat base
  (`flatBase`, low wide dark slab with soft rim).
- `cumulusNimbus`: dark wall — full-width slate/ink slab with a torn top, pale
  wet top edge, near-black flat rain-dark base.
- Storm layout: the 5 nimbus slots (az 355, 8, 20, 32, 44; w 300-310, dist
  540-550) overlap edge to edge across the road view (az 339..60). Bank bottom
  at el ~15 deg, so light stays only near the horizon.

## Pool and counts

One instanced quad pool (15 quads max: 14 cloud slots + 1 virga) with one
material and the atlas = one draw call. Birds are one `Points` draw (5 flecks,
clearDawn + goldenDusk, Q1/Q2 only). Cloud quads keep `depthWrite: false`.

| Tier | Cap | clearDawn | mistyMorning | gathering | storm | goldenDusk | moonlitNight |
|---|---|---|---|---|---|---|---|
| Q2 | 14 | 5 (+5 birds) | 14 | 6 (+virga) | 14 (5 nimbus) | 5 (+5 birds) | 6 |
| Q1 | 8 | 5 (+5 birds) | 8 | 6 (+virga) | 8 (5 nimbus) | 5 (+5 birds) | 6 |
| Q0 | 3 | 3 | 3 | 3 | 3 (3 nimbus) | 3 | 3 |

At cover 1.0 every variant caps out at its tier: Q2 14, Q1 8, Q0 3. Storm
count / nimbus by cover (Q2): 0 -> 0/0, 0.25 -> 4/3, 0.5 -> 7/5, 0.75 -> 12/5,
1.0 -> 14/5.

## Draw calls and frame time (road spot, same settings)

| Case | Before (S1 84e823ee) | After (S2 P1) | Delta |
|---|---|---|---|
| Q2 clearDawn | 339 calls, 1383.3 ms | 334 calls, 1783.3 ms | -5 calls |
| Q2 storm | 338 calls, 1483.3 ms | 332 calls, 1849.8 ms | -6 calls |
| Q0 clearDawn | 186 calls, 849.9 ms | 188 calls, 550.1 ms | +2 calls |
| Q0 storm | 186 calls, 833.3 ms | 188 calls, 700.0 ms | +2 calls |

Before: 8 cloud sprites at Q2, none at Q0. After: one pool draw (plus one birds
draw on clearDawn/goldenDusk at Q1/Q2). At Q0 the pool is one draw (probe: one
Mesh, 3 instances, birds and glows hidden); the measured +2 includes one
frame-dependent draw. Frame times are SwiftShader CPU rendering on this VM and
drift between runs (at the grass spot the same fixed Q2 storm measured
850 -> 1067 ms in one session), so they are not phone fill-rate numbers.

## Variant comparison against the weather sheet

| # | What the sheet shows | What the S2 capture shows | What still differs (one line) |
|---|---|---|---|
| 01 Clear Dawn | Low dawn sun off-frame left, thin scattered warm altocumulus and a few small puffy humilis over the road | 3-4 pale humilis with flat bases, a cirrus streak and 5 bird flecks in the top of the frame; sun ahead | Clouds are pale and small against the bright sky, with no warm sun rim on their edges, and the bank sits left and centre, not right as in the sheet panel. |
| 02 Misty Morning | Flat grey stratus blanket merging into valley fog, no puffy shapes | A flat grey stratocumulus blanket and alto sheets across the top of the frame | It reads as a thin band of separate flat sheets, not a full overcast ceiling down to the fog. |
| 03 Gathering Rain Clouds | One tall bright congestus tower bank west with virga hanging to the horizon and blue gaps to the right | Two tall grey-white congestus towers with flat dark bases and bulging crowns; the virga card is faint between them | The towers still read as stacked rounded lobes, not one crisp tower silhouette with a lit cream crown and slate flank, and the virga is too faint. |
| 04 Storm | Full dark nimbus wall over the whole sky with a heavy rain shaft and lightning | One closed dark nimbus bank across the whole sky band, light only in a strip at the horizon; rain is the S1 rain lines | The wall silhouette is still a row of rounded dark lobes, not a ragged continuous cloud base, and there is no lightning or painted rain shaft. |
| 05 Golden Dusk | Warm orange sky, full sun disc on the horizon centre-right, lit rust-gold cirrus streaks across the upper sky | Warm pink-orange sky, a bright glow at the left edge, warm-grey cirrus streaks in the top-left corner | The cirrus is not lit rust or gold, the streaks sit in one corner, and no full sun disc is in frame from this heading. |
| 06 Moonlit Night | Pale lit stratocumulus patches around a high moon in a slate-navy sky | One pale lit stratocumulus patch and stars in the top-left of the road view; the moon is not in frame (az 225, el 38, above the chase frame) | The patches are placed in the road view toward the moon, not around a visible moon, and they read as flat layered sheets. |

## Shapes that still do not match

- `cumulusCongestus`: still reads as a column of rounded lobes rather than one
  tower silhouette (see `gathering_390x844.png`, `gathering_heading15_390x844.png`).
- `cumulusNimbus`: the closed dark bank works, but the top edge is still rounded
  lobes rather than a ragged cloud base (see `storm_390x844.png`).
- Golden Dusk cirrus: grey-warm, not lit gold; sun disc out of frame.
- Moonlit patches: flat layered sheets, and the moon is out of frame.

Stop here for P1.

## Errors

`__rsw.visualError` null, console errors 0, page errors 0 for both Q2 and Q0
captures and both before/after runs.

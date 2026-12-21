# Atmosphere S2 — watercolor cloud sky (evidence)

Branch `feat/atmosphere-s2-clouds` off `feat/atmosphere-s1-variants` (PR #382).
All shots are 390x844 headless Chromium (SwiftShader), forced via
`__rsw.atmosphere.force({ variant, weather: 'clear', rain: 0, holdQuality: true })`.
Spot: open grass at (-90, -629.6), photo mode on. View azimuth is the measured
settled chase-camera direction: heading 30 -> az 187 (west view; cloud bank left,
right side open), heading 105 -> az 164 (golden dusk, sun side), heading 150 ->
az 222 (moon side). Pitch 0.15. The sky band at this spot is the top ~150 px.

## Files

| File | What it shows |
|---|---|
| `clearDawn_390x844.png` | 01 Clear Dawn: Q2, 5 quads (4 cumulus humilis + 1 cirrus), 5 birds, cover 0.25, az 187 |
| `mistyMorning_390x844.png` | 02 Misty Morning: Q2, 14 quads (stratocumulus blanket + alto + washes), cover 0.45, az 187 |
| `gathering_390x844.png` | 03 Gathering Rain Clouds: Q2, 6 clouds + virga card (7 quads), cover 0.75, az 187 |
| `storm_390x844.png` | 04 Storm: Q2, 14 quads, 5 nimbus, cover 0.972, az 187 |
| `goldenDusk_390x844.png` | 05 Golden Dusk: Q2, 5 quads (2 cirrus + alto), 5 birds, cover 0.30, az 164 |
| `moonlitNight_390x844.png` | 06 Moonlit Night: Q2, 6 quads (stratocumulus patches + alto + wash), cover 0.35, az 222 |
| `q0_phone_storm_3clouds_390x844.png` | Q0 phone tier: 3 quads (nimbus cap), 0 birds, alpha cap 0.55, cover 0.972 |
| `cloud_atlas_512.png` | The 512x512 atlas, 4x2 cells: stratocumulus, cumulus humilis, cumulus congestus, cumulus nimbus / altostratus, cirrus, virga, wash |
| `s2_q2_report.json`, `s2_q0_report.json` | Per-variant `__rsw.atmosphere.clouds()` probes, draw calls, frame times, error counts |
| `drawcalls/*.json` | Before (S1 commit 84e823ee) and after (S2) draw calls and frame times on the same spot |

## Atlas

512x512 canvas, 4x2 cells of 128x256 px. Every cell paints only inside its art
box (112x240, 8 px clear bleed on all sides); the UV rect handed to the pool is
grown by the 8 px bleed ring. No image files: painted in `web/cloud_sky.js`
(`paintCloudAtlas`), deterministic PRNG.

## Pool and counts

One `InstancedBufferGeometry` (15 quads max: 14 cloud slots + 1 virga) with one
`ShaderMaterial` and the atlas as `uAtlas` = one draw call. Birds are one
`Points` draw (5 flecks, clearDawn + goldenDusk, Q1/Q2 only).

| Tier | Cap | clearDawn | mistyMorning | gathering | storm | goldenDusk | moonlitNight |
|---|---|---|---|---|---|---|---|
| Q2 | 14 | 5 (+5 birds) | 14 | 6 (+virga) | 14 (5 nimbus) | 5 (+5 birds) | 6 |
| Q1 | 8 | 5 (+5 birds) | 8 | 6 (+virga) | 8 (5 nimbus) | 5 (+5 birds) | 6 |
| Q0 | 3 | 3 | 3 | 3 | 3 (3 nimbus) | 3 | 3 |

(`tests/js/atmosphere_clouds_test.mjs` checks every count per tier. At cover
1.0 every variant caps out at its tier: Q2 14 quads, Q1 8, Q0 3; storm at 1.0
is 14 quads with 5 nimbus.)

## Draw calls and frame time (same spot, same settings)

| Case | Before (S1 84e823ee) | After (S2) | Delta |
|---|---|---|---|
| Q2 clearDawn | 127 calls, 966.6 ms | 121 calls, 1183.2 ms | -6 calls |
| Q2 storm | 126 calls, 1233.3 ms | 119 calls, 1183.3 ms | -7 calls |
| Q0 clearDawn | 50 calls, 300.1 ms | 51 calls, 383.3 ms | +1 call |
| Q0 storm | 50 calls, 283.3 ms | 51 calls, 316.7 ms | +1 call |
| Q0 clearDawn (repeat) | 50 calls, 383.3 ms | 52 calls, 416.6 ms | +2 calls |
| Q0 storm (repeat) | 50 calls, 383.3 ms | 52 calls, 433.4 ms | +2 calls |

Before had 8 identical cloud sprites (Q2) and none at Q0; after has one instanced
pool draw (plus one birds draw on clearDawn/goldenDusk at Q1/Q2). Q0 shows
+1..+2 calls between runs (pool + a frame-dependent draw). Frame times are
SwiftShader CPU rasterisation on this VM and drift upward inside one session
(the same Q2 storm measured 850 -> 1067 ms in one session), so the Q0 delta is
not a reliable fill-rate number. Q0 stayed at 3 sprites (bar: 3-cloud Q0 shot);
the alpha cap there is 0.55.

## Side by side with the weather sheet

The sheets (`weather_sheet.webp`, `night_raid_sheet.webp`) are not in the repo
(chat attachments only), so this comparison is from looking at the attached
sheet image.

| Variant | Sheet | S2 capture | What still differs |
|---|---|---|---|
| 01 Clear Dawn | Thin scattered altocumulus, small warm-lit humilis, pale cream sky over the west road | One pale cumulus mass + cirrus streak top-left, 5 birds | Clouds are far smaller and paler than the sheet's mid-sky band; sky only reads in the top ~150 px (tree line + chase framing); no warm sun rim on the cloud edges; birds are 1-2 px flecks at 390 px |
| 02 Misty Morning | Flat grey stratus blanket merging into valley fog, no puffy shapes | Soft grey stratocumulus band across the top-left | Reads as a thin band, not a full overcast ceiling; fog lift over the fields is still S3; no mist-to-cloud merge |
| 03 Gathering | Tall cumulus congestus tower bank with virga hanging to the horizon, blue gaps right | 3 congestus piles top-left + virga card (mostly below the tree line at this spot) | Congestus reads as stacked rounded puffs, not one tall tower; virga is hidden by the tree line from this spot; no dark slate base under the bank |
| 04 Storm | Full dark nimbus wall filling the whole sky, heavy rain shaft | Dark nimbus band top 0..90 px, 5 nimbus quads | Only a strip of sky is visible; nimbus silhouette is a row of rounded dark puffs, not a continuous wall; rain shaft is S1 rain, not painted; no lightning |
| 05 Golden Dusk | Warm orange sky, full sun disc on the horizon, lit cirrus streaks across the upper sky | Warm pink/orange sky, cirrus streaks top-left, no disc in frame at az 164 | Sun disc sits at az 157 el ~17 and is below the tree line here; cirrus is cream/grey, not lit rust/gold; no broad alto streaks |
| 06 Moonlit Night | Pale lit patches around a high moon, slate-navy sky | Pale lit strato patches + stars, moon itself out of frame (az 225 el 38; chase frame tops out ~25 deg at this pitch) | The moon is above the chase frame; patches are re-tuned to el 18-24 so they show, so "around the moon" is only true in azimuth here |

## Errors

`__rsw.visualError` null, console errors 0, page errors 0 for both Q2 and Q0
captures and both before/after runs.

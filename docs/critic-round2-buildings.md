# Critic round 2: 16 buildings (targeted delta re-check)

- **Date:** 2026-12-17
- **Branch:** `critic/round2-buildings` (docs-only: this file + one `COORDINATION.md` line per batch of 4). No `models/`, `web/`, `data/`, `assets/` or tool edits. Never merged.
- **Base:** `feat/rogersville-skate-world` at `5447304` (live remote; branches fetched for this check include all 16 `model/*` heads and `audit/*-pass1` branches).
- **Scope:** the 16 buildings only. Pass-1 sections were read from `docs/critic-new-assets.md` on `audit/<id>-pass1`. This is a delta re-check, not a new audit: hard gates on the fixed head, every pass-1 P0/P1 marked closed or still open, new breakage, and a ranked top-3-to-5 fix list per building. Pass-1 numbers are quoted where the fix did not touch the item.
- **Skills used:** `create-game-assets` (GLB/atlas/UV/ink gates, palette/value discipline, gameplay-scale read) and `pstack-agent-direction` (check the real artifact, label claims, separate contract from geometry, rank the next pass, PASS/ISSUES/BLOCKED short report).
- **Method and limits:** each live `model/<id>` head was fetched and its GLB parsed directly in Python (JSON/BIN chunks, node hierarchy, accessors, embedded PNG decoded for per-pixel luma, ink-vs-paint bounds, connected paint components matched to the spec part table by tri count and centre, per-triangle UV anisotropy, gable-cap winding and area, AABB overlap scan). The committed atlas PNG was viewed for town-hall and redrock-fuel. **No branch ships a new render or screenshot of its fixed GLB** (the only screenshots in the branches are the old batch-2 shots), so in-game/design reads stay unverified and no new render could be reviewed. No Blender, `audit_model.py` or `verify_game_glb.py` run here.
- **Head check:** live remote heads were checked with `git ls-remote`. For country-church, redrock-fuel and lakeside-cabin the runner-reported commit (`4535ef1`, none, none) is behind the live branch head: the live heads are the fix-pass-2 commits `a5715b9`, `43145bc`, `9453438`. This re-check uses the live heads. All other live heads match the runner list (`bridge-broken-span` live head `feaa3bf`; no commit was reported).
- **Common to all 16:** P0-1 (no evidence pack / no render of the fixed GLB) is **still open** on every branch — no new screenshots, no qa-log entry, no verify branch. Every branch still ships 2 draws, 2 materials, plain GLB with only `KHR_materials_specular`, 0 animations/skins, and updates `models/manifest.json` bytes to match the new GLB.

---

## Batch 1

### 1. country-church — PR #114 — **6/10 FAIL** (provisional)

- **Live head:** `model/country-church` `a5715b9` ("Fix pass 2"), runner-reported `4535ef1` is the pre-fix merge.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | 977,224 B / `e5066c48…` | 910,684 B / `0b07f307f2c8a8c5…`; manifest 910,684 | PASS |
| Tris | 5,620 + 5,620 = 11,240 | 5,620 + 5,620 = 11,240 | PASS |
| Draws / materials | 2 / 2 | 2 / 2 (`ink`, `mat_country-church`) | PASS |
| Nodes | 31 (29 empties + 2 mesh) | 31 (29 empties + 2 mesh) | PASS |
| Atlas luma | min 31.77; 0 px < 30 | min 39.69, mean 103.3; 0 px < 30 (21,729 px < 40) | PASS (40 floor missed by 0.31) |
| Ink max growth | 0.030 m shell | +30.0 mm x/z, +27.0 mm top, 0 bottom | PASS (cap 45 mm) |
| Bounds / top | x ±7.5, y 0..12, z ±11 | exact; ink top 12.027 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack / no checks | **STILL OPEN** | No new screenshot, qa-log entry or verify branch; `models/screenshots/country-church-390x844.png` is the old batch-2 model. Design/silhouette and in-game readability remain unverified. |
| P1-1 Roof gable caps flipped / self-overlapping (16.59 m²) | **CLOSED** | Convex 10-gon gable; 10 tris per cap, all same winding, 16.500 m² each, 0 flipped tris. |
| P1-2 Roof floats 0.2991 m above nave | **CLOSED** | Roof min y over the nave footprint = 5.600 = nave top 5.6 (flat soffit y 5.6). |
| P1-3 Contacts (steeple cantilever 2.1 m, windows, doors, threshold, landing void) | **CLOSED** | Steeple base moved to z -8.0..-4.8 (on the ridge, 0 m past the roof gable); front/rear/side windows touch wall planes (front z -7.68..-7.50, rear 8.50..8.68, side ±5.00..±5.18); doors z -7.70..-7.50; threshold y 0.60..0.68 on landing top 0.60; steps are solid blocks to ground (Lower 0..0.2, Upper 0..0.4, Landing 0..0.6; no 0.4 m void). |
| P1-4 Sign posts through board; kudzu buries corners | **CLOSED** | Board z -8.42..-8.28, posts z -8.28..-8.14 (touch at -8.28, no overlap); kudzu moved outside wall planes (front x -7.5..-5.0, rear z 8.5..11.0, touch at wall). |
| P1-5 Shape honesty (closed "open belfry", post cross) | **CLOSED by spec honesty** | Spec rows now read "closed louvered belfry tower (painted slats, no bell)" and "cross finial (post + painted motif)"; geometry unchanged (240 / 36 tris). Visual weakness remains: no bell, closed drum. |
| P1-6 Box UV stretch (skirting 26.7x, risers 20–23x, threshold 26x) | **CLOSED** | Face UV aspect-fit; per-part UV anisotropy max 3.4x (median 1.1x). |

- **New / residual:** Window_Rear_2 x Kudzu_Rear now overlap (AABB 0.227 m³: kudzu covers the right 0.6 m × 2.1 m of the rear window at z 8.5..8.68; smaller Window_NegX_1 x Kudzu_Front 0.040 m³). Paint mesh welds into 26 connected components vs 28 spec rows (Nave_Body 800 + Base_Piers 180 = 980 tris in one component; Door_Leaf_L + R = 300 tris in one component; total tri rows still 5,620). Atlas min 39.69 vs the 40 floor.
- **Ranked for next fix pass:** 1) P0 evidence pack (renders + 390x844 HUD + qa-log) — blocks PASS; 2) move Kudzu_Rear clear of Window_Rear_2 (and Kudzu_Front off Window_NegX_1); 3) raise the 21.7k dark atlas px to luma ≥ 40; 4) optional belfry opening/bell if the bar requires shape honesty in geometry.

### 2. redrock-fuel — PR #120 — **5/10 FAIL** (provisional)

- **Live head:** `model/redrock-fuel` `43145bc` ("Fix pass 2"). Runner listed no commit.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | 784,432 B | 718,348 B / `1c2e5ab091946a05…`; manifest 718,348 | PASS |
| Tris | 4,472 + 4,472 = 8,944 | 4,472 + 4,472 = 8,944 | PASS |
| Draws / materials / nodes | 2 / 2 / 31 | 2 / 2 / 31 (28 empties + 2 mesh) | PASS |
| Atlas luma | min 30.07; 0 px < 30 | min 38.07, mean 91.4; 0 px < 30 (5,565 px < 40) | PASS (40 floor missed by 1.93) |
| Ink max growth | 75.0 mm max (156 verts at cap); bbox +53 mm | **53.0 mm** x/z (Apron ±12.053 / ±8.053 vs paint ±12 / ±8); top +30.1; bottom 0 | **FAIL** (cap 45 mm not applied; no ink-clamp change in the fix commit) |
| Bounds / top | x ±12, y 0..5.6, z ±8 | exact; ink top 5.630 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | Branch still has no redrock screenshot at all, no qa-log, no verify branch. |
| P1-1 Kiosk_Roof caps malformed (1.40775 m² overlap) | **CLOSED** | Convex 10-gon gable; 10 tris per cap, same winding, 1.400 m² each. |
| P1-2 Pylon pole through sign | **CLOSED** | Pole y 0.20..3.20 stops under sign y 3.20..4.80; touch at 3.20, no overlap (was 0.096 m³ inside). |
| P1-3 Contacts (roof float 0.065 m, pumps 0.036 m, islands 4%) | **CLOSED** | Kiosk_Roof min y over body footprint = 3.000 = body top 3.0; Canopy 4.75..4.85 / Fascia 4.85..5.50 / Cap 5.50..5.60 stacked; columns 0.20..4.75 touch apron 0.20 and canopy 4.75; flat islands 0.20..0.44 on apron, pumps 0.44..2.34 on islands. |
| P1-4 Hidden/interpenetrating tris (563 / 4,472 = 12.6%) | **CLOSED** | AABB overlap scan of all 28 parts: no overlaps > 0.001 m³; canopy stacked not nested; kiosk door/window on the wall planes (z -2.14..-2.00, side win x 6.36..6.50 touching wall 6.5). |
| P1-5 Shape honesty (painted fill caps, painted mullions, no ice box) | **CLOSED by spec honesty** | Spec row now "steel fill-cap pad (4 round tank caps painted on top)"; no ice box in spec parts. |
| P1-6 Box UV stretch (fascia 26.29x, pole 15.6x, columns 15.4x) | **CLOSED** | Face UV aspect-fit; per-part UV anisotropy max 3.1x (median 1.1x). |

- **New / residual:** ink growth still exceeds the 45 mm fix cap by 8 mm on x and z (53.0 mm; same 53 mm bbox fringe pass 1 reported, the 75 mm vertex clamp was reduced to 53 mm by geometry changes, not by the clamp). Atlas min 38.07 vs 40 floor.
- **Ranked for next fix pass:** 1) apply the ink growth cap 0.045 m to `redrock-fuel` (Apron sides) and re-check max growth; 2) P0 evidence pack; 3) lift 5.6k atlas px to ≥ 40.

### 3. lakeside-cabin — PR #123 — **6/10 FAIL** (provisional)

- **Live head:** `model/lakeside-cabin` `9453438` ("Fix pass 2"). Runner listed no commit.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | 804,636 B | 630,328 B / `feef00e2cb617890…`; manifest 630,328 | PASS |
| Tris | 4,470 paint; ink clamp 53–75 mm | 4,470 paint + 4,446 ink = 8,916 (Door_Knob 24 tris paint-only detail) | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 25 (23 empties + 2 mesh) | PASS |
| Atlas luma | no near-black fail in pass 1 | min 39.69, mean 90.4; 0 px < 30 (24,552 px < 40) | PASS (40 floor missed by 0.31) |
| Ink max growth | 53–75 mm clamp on blocky parts | +34.7 mm max (x +32.8, z +34.7, top +25.5, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±5, y 0..4.5, z ±4 | exact; ink top 4.525 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | Only the old batch-2 lakeside screenshot (red roof, old model); no qa-log, no verify branch. |
| P1-1 Wall UV collapse (1.3–2.2 px strip on Cabin_Body / Foundation) | **CLOSED** | Vertical wall triangles y ≤ 2.9 sample u 0.002..0.896, v 0.002..0.986 (full tile); per-part UV max 2.5x. |
| P1-2 Main_Roof floats 0.2365 m | **CLOSED** | Convex roof; min y over body footprint = 2.900 = body top 2.9. |
| P1-3 Porch stack / side props not flush (3.7–8.8 mm gaps) | **CLOSED** | Flat rings; posts y 0.24..2.24 on deck top 0.24, beam 2.24..2.42, roof 2.42..2.58; threshold 0.24..0.34; step 0..0.16. |
| P1-4 Chimney straddles roof slope (2.1 cm in / 3.8 cm gap) | **CLOSED** | Bottom cut to slope: x 1.52 → y 3.692, x 1.68 → y 3.628 = roof plane (y = 4.3 - 0.4x); 0 gap. |
| P1-5 FishingNet floats (0.8 m from wall) | **CLOSED** | Net now x 3.00..3.20 against the x = 3 wall, y 0.90..2.30, z 1.50..2.90 over RainBarrel (3.0..3.8, 0..1.0, 1.8..2.6). |
| P1-6 Roof caps malformed fan | **CLOSED** | 10 tris per cap, same winding, 4.900 m² each; 0 flipped tris. |
| P1-7 Ink clamped/heavy | **CLOSED** | Max growth +34.7 mm. |
| P1-8 Box UV stretch (porch roof 39.2x, beam 33.4x) | **CLOSED** | Face UV aspect-fit; per-part UV max 2.8x (median 1.0x). |
| P1-9 Hidden tris (562 / 4,470 = 12.6%) | **CLOSED** | Openings now on wall planes (Win_Front z -1.34..-1.20, Win_Side x 3.00..3.14, Door z -1.34..-1.20) — no penetration into the wall volume. |

- **New / residual:** none found beyond the evidence P0 and the 39.69 atlas floor (0 px < 30 passes). Foundation/Cabin_Body/Porch_Deck weld into one 1,120-tri paint component; expected from touching faces.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) lift 24.5k atlas px to ≥ 40.

### 4. town-hall — PR #126 — **6/10 FAIL** (provisional)

- **Live head:** `model/town-hall` `64479c7` ("Fix pass 1"), matches the runner.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | 598,748 B / `c6174eb8…` | 520,596 B / `92c22747a8f1e475…`; manifest 520,596 | PASS |
| Tris | 3,356 + 3,356 = 6,712 | 3,356 + 3,356 = 6,712 | PASS |
| Draws / materials / nodes | 2 / 2 / 32 | 2 / 2 / 32 (30 empties + 2 mesh) | PASS |
| Atlas luma | **min 24.34; 9,234 px < 30** | min 38.28, mean 107.0; **0 px < 30** (12,986 px < 40) | PASS (P0-2 closed; 40 floor missed by 1.72) |
| Ink max growth | 75.0 mm cap (50 verts); 53 mm fringe | +30.0 mm max (x/z +30.0, top +30.0, bottom 0) | PASS |
| Bounds / top | x ±10, y 0..9, z ±7 | exact; ink top 9.030 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log or verify branch. |
| P0-2 Near-black hard gate (min 24.34, 9,234 px < 30 on door tiles) | **CLOSED** | Atlas min 38.28, 0 px < 30; atlas viewed: door panels now mid-brown, no near-black. |
| P1-1 Portico columns float both ends (arch underside) | **CLOSED** | Columns y 0.60..3.40; floor top 0.60; Portico_Roof convex with flat soffit y 3.40 — roof verts over each column at y 3.4 (3.4–3.6 slope above); touch both ends. |
| P1-2 Stair/floor/door stack gaps, steps under floor, 4 cm door slit | **CLOSED** | Solid blocks: Steps_Lower 0..0.2 (z -7.0..-6.65), Upper 0..0.4 (z -6.65..-6.30), Portico_Floor 0..0.6 (z -6.3..-5.8); doors y 0.70..3.40, z -6.0..-5.8 butting at x = 0 (each 1.28 wide, no slit); threshold y 0.60..0.70, z -6.22..-5.8 on floor top 0.60. |
| P1-3 Sandbags on two line rings (99% footprint > 5 mm) | **CLOSED** | Sandbags_L/R y 0.00..0.50, flat bottoms on ground. |
| P1-4 Belt through all 8 windows | **CLOSED** | Belt moved to y 1.20..1.44 (below all windows y 3.4..5.8); spec 19.8 × 0.24 × 11.8 vs Body 19.6 × 7 × 11.6 → 0.1 m proud, not buried. |
| P1-5 Pediment caps malformed fan | **CLOSED** | Convex gable; 10 tris per cap, same winding, 1.400 m² each; 0 flipped tris. |
| P1-6 Notice_Board / Rear_Stoop contacts, no posts | **CLOSED** | Notice_Board flat base y 8.20..9.00 sealed on Roof_Flat top 8.2 (full footprint; still a slab with no posts and spec now says so); Rear_Stoop z 5.8..7.0 touches Body back face z=5.8, y 0..0.4. |
| P1-7 Box UV stretch (belt 82.5x, walls, cornice, roof ribs) | **CLOSED** | Face UV aspect-fit; per-part UV max 3.0x (median 1.1x). |
| P1-8 Ink growth 75 mm cap / 53 mm fringe / pinch | **CLOSED** | Max ink growth +30.0 mm. |
| P1-9 Buried tris 184 / 3,356 (belt 96.6% hidden, portico) | **CLOSED** | Belt proud of Body; windows/doors/threshold on wall planes (z -5.96..-5.80 touching body front -5.8; side ±9.80..±9.96 touching ±9.8); portico floor/roof outside body (z ≤ -5.8). |

- **New / residual:** none found beyond evidence P0 and the 38.28 atlas floor (0 px < 30 passes).
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) lift 13k atlas px to ≥ 40; 3) optional posts/flaps for the notice board and roof check.

---

## Batch 2

### 5. survivor-camp — PR #127 — **5/10 FAIL** (provisional)

- **Live head:** `model/survivor-camp` `c62a942` ("fix pass 1"), matches the runner. Fix scope (`models/fixpass/survivor-camp/`): atlas luma floor 40, ground seating +0.10 m on the pad top, ink growth cap 0.045 m + top clamp 6.530 m.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 592,088 B / `76d785fd7d36868b…`; manifest 592,088 | PASS |
| Tris | — | 3,064 + 3,064 = 6,128 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 29 (27 empties + 2 mesh) | PASS |
| Atlas luma | **min 27.93; 1,529 px < 30** (`Campfire_Logs`) | min 40.62, mean 85.5; **0 px < 30, 0 px < 40** | PASS (P0-2 closed) |
| Ink max growth | 75.0 mm cap (38 verts at cap, 109 > 70); 135 verts inward to -45.6 mm | +31.8 mm max (x/z +31.8, top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±7, y 0..6.5, z ±6 | exact; ink top 6.530 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch on the branch. |
| P0-2 Near-black atlas (min 27.93, 1,529 px < 30) | **CLOSED** | Min 40.62; 0 px < 30, 0 px < 40. |
| P1-1 UV anisotropy up to 40x (1,052 tris > 5x, 712 > 10x, 406 > 20x, p95 33.2) | **STILL OPEN** | Unchanged: Wall_Back 40.0x, Wall_L/R 33.2x, Gate_Leaf 20.5x, Tower_Post 20.3x, Trader_Canopy 20.0x, Trader_Post 16.5x, Gate_Crossbar 16.0x, Wall_Front 15.4x. The fix did not touch UVs. |
| P1-2 Ink cap/inward load (38 verts at 75 mm, min -45.6 mm) | **CLOSED for cap** | Max growth 31.8 mm, top clamp 6.530; inward fold not re-derived (fix only clamps growth). |
| Ground seating (fix claim) | **PASS** | Walls, gate, tents, counter, posts, campfire, crate and tower posts all start at y 0.10 on Camp_Tarp_Ground top 0.10 (pad y 0..0.10). |

- **New / residual:** none found beyond the open UV item and evidence P0.
- **Ranked for next fix pass:** 1) P0 evidence pack (renders + 390x844 HUD + qa-log); 2) UV aspect-fit on walls, gate, tower posts and trader posts (max 40x → ≤ 3x); 3) check inward ink fold on the clamp after UV work.

### 6. farmhouse — PR #128 — **4/10 FAIL** (provisional)

- **Live head:** `model/farmhouse` `351baf3` ("fix pass 1"), matches the runner. Fix scope: atlas luma floor 40, door/front windows flush on wall z -3.4, side windows flush on x ±6.0, ink growth cap 0.045 m + top clamp 8.530 m.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 681,312 B / `ed00a2c971f1db33…`; manifest 681,312 | PASS |
| Tris | 3,832 paint | 3,832 + 3,832 = 7,664 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 23 (21 empties + 2 mesh) | PASS |
| Atlas luma | **min 28.55; 7,383 px < 30** (both boarded lower windows) | min 40.05, mean 83.4; **0 px < 30, 0 px < 40** | PASS (P0-2 closed) |
| Ink max growth | 75.0 mm cap (50 verts at cap, 73 > 70); 96 verts inward to -45.3 mm | +31.8 mm max (x/z +31.8, top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±6.5, y 0..8.5, z ±5.5 | exact; ink top 8.530 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P0-2 Near-black atlas (min 28.55, 7,383 px < 30) | **CLOSED** | Min 40.05; 0 px < 40. |
| P1-1 UV anisotropy (1,369 tris > 5x, 632 > 10x, 136 > 20x, 60 > 50x, max 68.9) | **STILL OPEN** | Unchanged: Porch_Rail 68.9x (60 tris), Porch_Roof 65.0x (260 tris), Porch_Deck 43.4x (160 tris), Porch_Post 17.4x, Steps 16.7x, Door 14.1x, windows 9.3–10.6x, Chimney 9.5x. |
| P1-2 Interpenetration / hidden tris 1,011 / 3,832 (26.4%) | **PARTLY FIXED, STILL OPEN** | Door (z -3.56..-3.40) and front windows moved flush on the wall plane z -3.4; side windows flush on x ±6.0..±6.16 — those no longer sink into the wall. But Kudzu (x 4.4..6.4, y 0..3.0, z 3.8..5.4) still overlaps House_Body (x ±6.0, z -3.4..5.0) by 1.6 × 1.2 × 2.4 m (≈4.6 m³), and Porch_Deck (y 0..0.3, z -4.9..-3.4) still sits inside Foundation (y 0..0.6, z -5.5..5.5) — pass-1 counted 152/160 Porch_Deck tris and 117 Kudzu tris hidden there. |
| P1-3 Ink cap/pinch (50 verts at 75 mm, min -45.3 mm) | **CLOSED for cap** | Max growth 31.8 mm; inward fold not re-derived. |

- **New / residual:** none new; the UV panel (porch rail/roof/deck) and the kudzu/deck burial are the same items from pass 1.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) Porch_Rail / Porch_Roof / Porch_Deck / posts UV aspect-fit (max 68.9x → ≤ 3x); 3) pull Kudzu out of the House_Body corner and either cut the Foundation under the deck or lift the deck on piers so it is not a solid buried slab; 4) check ink inward fold.

### 7. lake-the-shallows — PR #130 — **4/10 FAIL** (provisional)

- **Live head:** `model/lake-the-shallows` `713a8e4` ("fix pass 1"), matches the runner. Fix scope: atlas luma floor 40, ink growth cap 0.045 m + top clamp 2.530 m; ground parts already seated, **no part moves**.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 877,788 B / `4892ac2464a0cff1…`; manifest 877,788 | PASS |
| Tris | — | 4,666 + 4,666 = 9,332 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 45 (43 empties + 2 mesh) | PASS |
| Atlas luma | **min 21.99; 7,677 px < 30** (3 tiles) | min 40.12, mean 87.7; **0 px < 30, 0 px < 40** | PASS (P0-2 closed) |
| Ink max growth | 75.0 mm cap (2 verts); 351 verts inward to -47.8 mm | +30.1 mm max (top +30.0, z +30.1, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±9, y 0..2.5, z ±7 | exact; ink top 2.530 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P0-2 Near-black atlas (min 21.99, 7,677 px < 30 on 3 tiles) | **CLOSED** | Min 40.12; 0 px < 40. |
| P1-1 UV anisotropy (1,181 tris > 5x, 962 > 10x, 728 > 20x, 364 > 50x, max 90.0) | **STILL OPEN** | Unchanged: Ground_Slab 90.0x, Dock_Deck 33.5x, Tarp_Canopy 25.2x, Lily_Pads_1 20.0x, Rowboat_Hull 10.1x. No UV work in the fix. |
| P1-2 Log_Bench_1 collides with Tent_Rust (30/64 + 4 tris hidden) | **STILL OPEN** | Parts did not move: AABB overlap 0.206 m³ (1.4 × 0.42 × 0.35) between Tent_Rust and Log_Bench_1. |
| P1-3 Dock/platform contact overlaps (minor; Dock_Post_1..4 in Dock_Deck 8 tris each, lantern in post) | **STILL OPEN** | Unmoved: Dock_Deck x each of 4 Dock_Posts 0.010 m³, Dock_Deck x Shore_Rock_2 0.013 m³, Campfire_Tripod x Campfire_Pot 0.044 m³. |
| P1-4 Ink pinch (351 verts inward to -47.8 mm on terrain/water/boat) | **CLOSED for cap** | Max growth 30.1 mm; inward fold from terrain unchanged (not re-derived). |

- **New / residual:** none new.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) UV tile/split the ground slab, dock deck, tarp and pads (max 90x → ≤ 3x); 3) move Log_Bench_1 clear of Tent_Rust (0.206 m³ overlap, 30/64 bench tris hidden); 4) seat Dock_Lantern off Dock_Post_1 and clean the minor post/pot overlaps.

### 8. farm-the-orchard — PR #132 — **3/10 FAIL** (provisional)

- **Live head:** `model/farm-the-orchard` `ec82a3d` ("fix pass 1"), matches the runner. Fix scope: atlas luma floor 40, same-path guard, ink growth cap 0.045 m + top clamp 9.030 m; ground parts already seated, **no part moves**.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 1,129,848 B / `938a923e044fcb1e…`; manifest 1,129,848 | PASS (< 1.5 MB) |
| Tris | — | 5,998 + 5,998 = 11,996 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 45 (43 empties + 2 mesh) | PASS |
| Atlas luma | **min 23.93; 19,450 px < 30** (14 tiles) | min 40.12, mean 94.7; **0 px < 30, 0 px < 40** | PASS (P0-2 closed) |
| Ink max growth | 75.0 mm cap (2 verts); 459 verts inward to -38.9 mm | +30.0 mm max (top +30.0, x/z +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±12, y 0..9, z ±9 | exact; ink top 9.030 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P0-2 Near-black atlas (min 23.93, 19,450 px < 30 on 14 tiles) | **CLOSED** | Min 40.12; 0 px < 40. |
| P1-1 Tractor collides with Barn_Body and clips | **STILL OPEN** | Parts did not move: Barn_Body x Tractor_Body 0.288 m³ (0.8 × 0.9 × 0.4), Barn_Body x Tractor_Wheel_RL 0.168 m³ (0.34 × 1.1 × 0.45), Tractor_Body x each wheel 0.036–0.057 m³. Pass-1 counted 40 + 17 hidden tris. |
| P1-2 Shed reads as a solid box; both shed posts buried | **STILL OPEN** | Shed_Body is still a solid 5 × 2.6 × 3.8 m box (x 5.5..10.5, y 0.3..2.9, z -4.4..-0.6, 340 tris, painted interior, no open front); Shed_Post_L/R each overlap Shed_Body 0.044 m³ (0.14 × 2.6 × 0.12) and are buried. |
| P1-3 Ink pinch on slabs (459 inward to -38.9 mm) | **CLOSED for cap** | Max growth 30.0 mm; inward fold on slabs unchanged (not re-derived). |
| P1-4 UV anisotropy (1,172 tris > 5x, 700 > 10x, 502 > 20x, 204 > 50x, max 80.1) | **STILL OPEN** | Unchanged: Ground_Slab 80.1x, Fence_Rail 43.8x, Silo_Ladder 40.1x, Tilled_Row 33.7x, Shed_Post 18.6x. No UV work in the fix. |

- **New / residual:** none new.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) move the tractor clear of Barn_Body (0.456 m³ combined overlap) and open the shed front (real posts, not buried in a solid box); 3) UV aspect-fit Ground_Slab, fence rails, silo ladder and tilled rows (max 80x → ≤ 3x); 4) check ink inward fold on the slabs.

---

## Batch 3

### 9. storage-units-the-lockers — PR #133 — **4/10 FAIL** (provisional)

- **Live head:** `model/storage-units-the-lockers` `b881225` ("fix pass 1"), matches the runner. Fix scope: atlas luma floor 40, same-path guard, ink growth cap 0.045 m + top clamp 4.630 m; **no part moves** ("ground parts already sit on the apron top y 0.16").
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 684,300 B / `53ae890978d6ca51…`; manifest 684,300 | PASS |
| Tris | 3,610 paint | 3,610 + 3,610 = 7,220 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 29 (27 empties + 2 mesh) | PASS |
| Atlas luma | passes (min ~40.9) | min 41.00, mean 94.3; 0 px < 30, 0 px < 40 | PASS |
| Ink max growth | 75.0 mm cap | +30.1 mm max (z +30.1, x +30.0, top +28.2, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±9, y 0..4.6, z ±4 | exact; ink top 4.628 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P1-1 Fence panels and gate float 10 cm above the apron; panels do not meet posts | **STILL OPEN** | Parts did not move: Fence_Panel_1/2, Gate_Leaf all y 0.26..1.66 vs apron top 0.16 (0.10 m float); 0.10 m gap between panel 1 (z -3.55..-1.45) and panel 2 (z -1.35..0.75); 0.01 m panel-to-post gaps and a 0.02 m gate-to-post gap; Fence_Post_1..4 y 0.16..1.76 on the apron. |
| P1-2 UV anisotropy 112.7x (244 tris > 50x) | **STILL OPEN** | Unchanged (no UV edit): 1,542 tris > 5x, 1,126 > 10x, 937 > 20x, 244 > 50x, median 3.25, p95 92.2, max 112.7 — Ground_Apron 112.7x, Fascia_Front 92.2x, Fence_Panel 30.1x, Gate_Leaf 29.0x, Door_Rollup 20.3x, Fence_Post 20.0x. |

- **New / residual:** none new; Roof_Vent_1..4 sit 2 cm into Block_Roof (0.072 m³ each) and Fascia_Front touches Block_Roof (0.030 m³) — same as pass 1, minor.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) seat the fence panels, gate and posts on the apron top and close the 0.10 m panel gap and 1–2 cm post gaps; 3) UV aspect-fit Ground_Apron, Fascia_Front, fence/gate panels and roll-up doors (112.7x → ≤ 3x); 4) check the inward ink fold after the geometry moves.

### 10. library-the-archive — PR #134 — **4/10 FAIL** (provisional)

- **Live head:** `model/library-the-archive` `c7f84a5` ("fix pass 1"), matches the runner. Fix scope: atlas luma floor 40, same-path guard, ink growth cap 0.045 m + top clamp 7.030 m; Bush_Rear, AC_Unit, Pediment, door leaves/transom/lantern and Ramp parts moved out of Body/Foundation.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 926,900 B / `13e5ed447b5ae342…`; manifest 926,900 | PASS |
| Tris | 5,096 paint | 5,096 + 5,096 = 10,192 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 35 (33 empties + 2 mesh) | PASS |
| Atlas luma | **min 26.20; 2,148 px < 30** (`Door_Lantern`) | min 40.20, mean 101.8; **0 px < 30, 0 px < 40** | PASS (P0-2 closed) |
| Ink max growth | 75.0 mm cap (7 verts); 625 verts inward to -62.9 mm | +31.8 mm max (x/z +31.8, top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±8, y 0..7, z ±6 | exact; ink top 7.030 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P0-2 Near-black atlas (min 26.20, 2,148 px < 30) | **CLOSED** | Min 40.20; 0 px < 40. |
| P1-1 Bush_Rear inside the brick Body (45/180 tris) | **CLOSED** | Bush_Rear moved to x 6.90..7.90, z 5.20..6.00 — clear of Body (x ±6.80, z -4.20..5.00); sits on slab top 0.12. |
| P1-2 UV anisotropy 133.5x (164 tris > 50x) | **STILL OPEN** | Unchanged (no UV edit): 1,880 tris > 5x, 1,056 > 10x, 420 > 20x, 164 > 50x, median 3.05, p95 28.0, max 133.5 — Ground_Slab 133.5x, Ramp_Rail 32.9x, Foundation 28.0x, Step_Lower 22.5x, Landing 21.1x, doors 15.9x, windows 11–13x. |
| P1-3 Ink pinch (7 verts at 75 mm, 625 inward to -62.9 mm) | **CLOSED for cap** | Max growth 31.8 mm; inward fold not re-derived. |
| P1-4 Hidden/interpenetration 368/5,096 (7.2%) | **LARGELY CLOSED, residual open** | Moved parts are clear: Pediment z -5.20..-4.20 flush on the front wall -4.20; AC_Unit z 5.20..6.00 clear of Body z 5.00; Ramp_Slab x 7.00..8.00 flush on Foundation x 7.00; doors z -4.36..-4.20, transom and lantern flush. Residual: Landing overlaps Foundation 0.120 m³ (3.8 × 0.18 × 0.18 — landing z -4.88..-4.22 sits with its rear 0.18 m inside Foundation z -4.40..5.20, y 0.44..0.62 inside Foundation top 0.62 → coplanar top faces at y 0.62 over 0.68 m²); Pediment x Plaque 0.025 m³ (plaque bottom 0.08 buried); Roof x Roof_Vent 0.024 m³. |

- **New / residual:** the landing/foundation coplanar top overlap (0.68 m²) and the plaque buried 8 cm in the pediment are new measurements of the moved stack; the UV panel is unchanged from pass 1.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) UV aspect-fit Ground_Slab, Ramp_Rail, Foundation, steps and landing (133.5x → ≤ 3x); 3) pull the Landing forward to z ≤ -4.40 or drop its top below y 0.62 so it does not share the foundation top face, and lift the Plaque off the Pediment; 4) check the inward ink fold.

### 11. sports-complex-the-diamond — PR #136 — **3/10 FAIL** (provisional)

- **Live head:** `model/sports-complex-the-diamond` `eaa06a5` ("fix pass 1"), matches the runner. Fix scope: UV aspect-fit per face in `assign_uv`, ink growth cap 0.045 m + top clamp 9.230 m, same-path guard, atlas luma floor 40 guard.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 929,748 B / `15ca327780e4ffe1…`; manifest 929,748 | PASS |
| Tris | 5,226 paint | 5,226 + 5,226 = 10,452 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 51 (49 empties + 2 mesh) | PASS |
| Atlas luma | passes | min 40.26, mean 95.3; 0 px < 30, 0 px < 40 | PASS |
| Ink max growth | 75.0 mm cap (32 verts); 566 verts inward to -42.9 mm | +30.0 mm max (x/z/top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±20, y 0..9.2, z ±20 | exact; ink top 9.230 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P1-1 Catastrophic UV anisotropy (median 14.5x, max 316.8x, 688 tris > 50x) | **STILL OPEN** | The fix changed UVs but did not fix them: 3,439/5,226 tris > 5x (65.8% vs 68.7% in pass 1), 2,720 > 10x, 1,784 > 20x, **832 > 50x (worse than 688)**, median 12.02x, p95 53.2x, max 53.2x (was 316.8x). Worst: Scoreboard_Board 53.2x, Outfield_Fence_Main 52.0x, Field_Slab 39.0x, Backstop_Fence 32.1x, Dugout_L_Roof 24.2x. Cause: the new `_su/_sv` scaling multiplies box-UV ranges (taken from the part extents) by face width/max, so anisotropy becomes part-extent/face-extent instead of cancelling; use face-extent UVs with a tile sub-rect instead. |
| P1-2 Ink cap/pinch (32 verts at 75 mm, 566 inward to -42.9 mm) | **CLOSED for cap** | Max growth 30.0 mm; inward fold not re-derived. |

- **New / residual:** fence/post overlaps 0.017–0.062 m³ (Outfield_Post_1..4 each 0.062 m³ inside Outfield_Fence_Main; Backstop_Post_L/R 0.017 m³ each) — same family as pass-1 overlap notes.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) rewrite the UV mapping from face extents (Scoreboard_Board, Outfield_Fence_Main, Field_Slab, Backstop_Fence, Dugout roofs) — target median ≤ 2x, 0 tris > 10x; 3) seat fence posts outside the fence panel volume; 4) check the inward ink fold.

### 12. cemetery-the-stones — PR #138 — **3/10 FAIL** (provisional)

- **Live head:** `model/cemetery-the-stones` `67d81fd`, matches the runner. Fix scope: UV aspect-fit per face in `assign_uv`, Gate_Lantern moved to x -2.4 clear of Gate_Arch, ink growth cap 0.045 m + top clamp 8.630 m, same-path guard, atlas luma floor 40.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 1,052,044 B / `1245508bbbefc423…`; manifest 1,052,044 | PASS |
| Tris | 5,806 paint | 5,806 + 5,806 = 11,612 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 51 (49 empties + 2 mesh) | PASS |
| Atlas luma | min 33.69 | min 40.12, mean 93.9; 0 px < 30, 0 px < 40 | PASS |
| Ink max growth | 75.0 mm cap (20 verts); 617 verts inward to -56.2 mm | +30.0 mm max (x +27.0, z/top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±14, y 0..8.6, z ±11 | exact; ink top 8.630 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P1-1 UV anisotropy 278x / 684 tris > 50x | **STILL OPEN** | The fix changed UVs but made most faces worse: 3,978/5,806 tris > 5x (68.5% vs 38.0% in pass 1), 3,574 > 10x (vs 1,460), 2,152 > 20x (vs 692), **888 > 50x (vs 684)**, median 13.49x (vs 2.29), p95 57.0x (vs 140.1), max 132.7x (vs 278). Worst: Chapel_Door 132.7x, Ground_Slab 57.0x, Chapel_Body 54.4x, Gate_Pillar_L/R 25.2x. Same `_su/_sv` part-extent/face-extent bug as sports-complex. |
| P1-2 Gate_Lantern swallowed by Gate_Arch (38/60 tris) | **CLOSED** | Gate_Lantern moved to x -2.55..-2.25 on the left pillar top, clear of Gate_Arch (x -2.20..2.20); no overlap. |
| P1-3 Ink cap/pinch (20 verts at 75 mm, 617 inward to -56.2 mm) | **CLOSED for cap** | Max growth 30.0 mm; inward fold not re-derived. |

- **New / residual:** Fence_Front_L x Bush_Gate 0.198 m³ (2.2 × 0.9 × 0.1 — bush through the fence); fence panels x posts 0.020 m³ each; Chapel_Body x Chapel_Door 0.040 m³ (door 0.02 buried in the wall); Chapel_Body x Chapel_Window 0.013 m³.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) rewrite the UV mapping from face extents (Chapel_Door, Ground_Slab, Chapel_Body, gate pillars) — target median ≤ 2x, 0 tris > 10x; 3) move Bush_Gate out of Fence_Front_L and seat fence panels on the posts without overlap; 4) check the inward ink fold.

---

## Batch 4

### 13. bridge-broken-span — PR #141 — **3/10 FAIL** (provisional)

- **Live head:** `model/bridge-broken-span` `feaa3bf` (runner listed no commit). Fix scope: atlas luma floor 40, Twisted_Guardrail moved west off the gap, Fallen_Chunk moved west clear of Abutment_East, UV aspect-fit per face (plus an axis-x ring shift in the prism generator), ink growth cap 0.045 m + top clamp 8.630 m, same-path guard.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 804,300 B / `5330b749e8d4b8f8…`; manifest 804,300 | PASS |
| Tris | 4,354 paint | 4,354 + 4,354 = 8,708 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 31 (29 empties + 2 mesh) | PASS |
| Atlas luma | min 40.05? (passes) | min 40.21, mean 102.0; 0 px < 30, 0 px < 40 | PASS |
| Ink max growth | 75.0 mm cap (16 clamped, 6 at cap); 266 verts inward to -49.1 mm | +30.3 mm max (x +30.3, top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±12, y 0..8.6, z ±4.5 | exact; ink top 8.630 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P1-1 Twisted_Guardrail bridges the 0.9 m collapse gap | **CLOSED** | Moved west to x 3.80..6.80 (was 4.4..7.4+): ends at the deck edge x 6.80; gap x 6.8..7.7 is open air again. Side effect: the guardrail now sinks 0.3 m into Deck (overlap 0.630 m³, y 6.9..7.3 vs deck 7.0..7.6). |
| P1-2 Fallen_Chunk buried in Abutment_East | **CLOSED** | Moved to x 4.40..9.00; Abutment_East x 9.00..12.00 — overlap dimension x = 0.00 (touching plane only). Still sits 0.1 m into Creek_Slab top (trap-allowed, 2.484 m³). |
| P1-3 UV anisotropy 85x (1,592 tris > 5x, 920 > 10x, 816 > 20x, 372 > 50x, median 2.67, p95 80.1) | **STILL OPEN — REGRESSED** | New UV aspect-fit made most faces worse: 3,824 tris > 5x, 3,648 > 10x, 2,872 > 20x, **968 > 50x**, median 22.18x, p95 69.3x, max 69.3x. Worst: Deck 69.3x, Creek_Slab 52.1x, Abutment_West 42.7x, Fallen_Chunk 35.5x. Same `_su/_sv` part-extent/face-extent bug as batch 3. |

- **New / residual:** Twisted_Guardrail x Deck 0.630 m³ (0.3 m sunk into the deck at the collapse edge); Fallen_Chunk x Rubble_A 0.270 m³; Creek_Slab overlaps Abutment_West/East (10.32 / 7.74 m³) and Pier (1.008 m³) as in pass 1 (slab under abutments).
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) revert the broken UV helper and map from face extents (Deck, Creek_Slab, Abutments, Fallen_Chunk; target median ≤ 2x, 0 tris > 10x); 3) lift Twisted_Guardrail so it rests on the deck edge without 0.3 m burial; 4) check the inward ink fold.

### 14. school-gym-the-gym — PR #142 — **3/10 FAIL** (provisional)

- **Live head:** `model/school-gym-the-gym` `8dd5a81`, matches the runner. Fix scope: atlas luma floor 40, weeds moved clear of Foundation, Back_Door extended down to the apron (y 0.15), UV aspect-fit per face (plus an axis-z ring shift in the prism generator), ink growth cap 0.045 m + top clamp 8.580 m, same-path guard.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 814,648 B / `985e285dc4962151…`; manifest 814,648 | PASS |
| Tris | 4,654 paint | 4,654 + 4,654 = 9,308 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 32 (30 empties + 2 mesh) | PASS |
| Atlas luma | passes | min 40.21, mean 102.7; 0 px < 30, 0 px < 40 | PASS |
| Ink max growth | 75.0 mm cap (196 verts at cap, 573 inward to -66.8 mm) | +30.1 mm max (z +30.1, top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±4.5, y 0..8.55, z ±10.6 | exact; ink top 8.580 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P1-1 Weeds buried in Foundation | **CLOSED** | Weed_Front moved to z -10.2..-9.2 (touches Foundation front z -9.2, sits on Ground_Slab top 0.15); Weed_Rear to z 9.6..10.6 (touches Foundation back z 9.6). Zero overlap with Foundation. |
| P1-2 Back_Door hangs 0.55 m above the apron, no back step | **CLOSED for the gap; new residual** | Back_Door extended to y 0.15..2.90 (was 0.70..2.90) → reaches Ground_Slab top 0.15. But its lower 0.50 m is now buried in Foundation (overlap 0.088 m³, 1.1 × 0.5 × 0.16; Foundation z runs to 9.6 under the door) — door bottom is inside the foundation wall, not in front of it. |
| P1-3 Ink cap/pinch (196 verts at 75 mm, 573 inward to -66.8 mm) | **CLOSED for cap** | Max growth 30.1 mm; inward fold not re-derived. |
| P1-4 UV anisotropy 141.3x on the apron (808 tris > 5x, 172 > 50x, median 2.35, p95 37.6) | **STILL OPEN — BADLY REGRESSED** | New UV aspect-fit: 4,368 tris > 5x, 3,614 > 10x, 3,030 > 20x, **2,632 > 50x (vs 172)**, median 65.41x (vs 2.35), p95 227.6x, max **240.7x** (vs 141.3). Worst: Entry_Block 240.7x, Back_Door 165.5x, Win_PosX_2/4 154.8x. |

- **New / residual:** Body x Entry_Pediment 0.520 m³ (5.2 × 0.5 × 0.2 — pediment overlaps the body face); Body x each side window 0.086 m³ (0.03 × 2.6 × 1.1 — windows inset 3 cm); Foundation x Back_Door 0.088 m³ (new door burial above).
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) revert the broken UV helper and map from face extents (Entry_Block, doors, windows, apron — target median ≤ 2x, 0 tris > 10x); 3) put Back_Door in front of the foundation plane (z ≥ 9.6) instead of burying its lower 0.5 m; 4) lift Entry_Pediment and windows to the wall plane and check the inward ink fold.

### 15. bank-the-vault — PR #146 — **4/10 FAIL** (provisional)

- **Live head:** `model/bank-the-vault` `3ee2a8d`, matches the runner. Fix scope: atlas luma floor 40, UV aspect-fit per face, ink growth cap 0.045 m + top clamp 5.630 m, same-path guard, docs + manifest.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 699,460 B / `93fb199a722b0686…`; manifest 699,460 | PASS |
| Tris | 3,960 paint | 3,960 + 3,960 = 7,920 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 28 (26 empties + 2 mesh) | PASS |
| Atlas luma | passes | min 40.21, mean 106.8; 0 px < 30, 0 px < 40 | PASS |
| Ink max growth | 75.0 mm cap (208/2,030 verts at cap, 226 > 70); 284 inward to -48.5 mm | +30.8 mm max (x +30.8, top +27.9, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±7.7, y 0..5.6, z ±5 | exact; ink top 5.628 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P1-1 Ink cap load (208 verts at 75 mm cap) | **CLOSED for cap** | Max growth 30.8 mm (was 10.2% of verts at the 75 mm cap); inward fold not re-derived (pass-1: 284 verts inward to -48.5 mm, fix only clamps growth). |
| P1-2 UV anisotropy 102.8x on the ground slab (860 > 5x, 132 > 50x, median 1.62, p95 23.4) | **STILL OPEN — BADLY REGRESSED** | New UV aspect-fit: 3,530 tris > 5x, 3,022 > 10x, 2,532 > 20x, **1,740 > 50x (vs 132)**, median 40.03x (vs 1.62), p95 144.3x, max **210.9x** (vs 102.8). Worst: Entry_Surround 210.9x, Door 144.3x, Back_Door 132.4x, Body 98.0x. |

- **New / residual:** Body x Chimney_L/R 2.624 m³ each (0.8 × 4.1 × 0.8) and Foundation x Chimney 0.224 m³ each — same chimney-through-body/roof family pass 1 listed as intended P2; Foundation x Bush_L 0.252 m³; Ground_Slab x Chimney 0.096 m³ each.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) revert the broken UV helper and map from face extents (Entry_Surround, doors, Body, ground slab — target median ≤ 2x, 0 tris > 10x); 3) check the inward ink fold after the UV fix; 4) clear Bush_L off the foundation corner if it reads.

### 16. beacon-tower — PR #147 — **4/10 FAIL** (provisional)

- **Live head:** `model/beacon-tower` `20fbdc8`, matches the runner. Fix scope: atlas luma floor 40, Yagi_Elem_2 moved clear of Mast/Top_Light, Generator shortened/moved clear of the ladder (plus Fuel_Can), UV aspect-fit per face, ink growth cap 0.045 m + top clamp 8.630 m, same-path guard.
- **Hard gates**

| Gate | Pass-1 | Fixed head | Result |
|---|---|---|---|
| Bytes / SHA | — | 638,880 B / `04e42710c6ee235b…`; manifest 638,880 | PASS |
| Tris | 3,412 paint | 3,412 + 3,412 = 6,824 | PASS |
| Draws / materials / nodes | 2 / 2 | 2 / 2 / 50 (48 empties + 2 mesh) | PASS |
| Atlas luma | passes (min ~40) | min 40.03, mean 89.3; 0 px < 30, 0 px < 40 | PASS |
| Ink max growth | 75.0 mm cap (25 verts at cap, 168 inward to -74.2 mm) | +31.1 mm max (x +31.1, top +30.0, bottom 0) | PASS (cap 45 mm) |
| Bounds / top | x ±2.3, y 0..8.6, z ±2.1 | exact; ink top 8.630 | PASS |

- **Pass-1 items**

| Item | Status | Evidence |
|---|---|---|
| P0-1 No evidence pack | **STILL OPEN** | No new screenshot, qa-log entry or verify branch. |
| P1-1 Yagi_Elem_2 buried in Mast and Top_Light (all 40 tris) | **CLOSED** | Moved to x 0.31..0.39 (was x ±0.04 on the mast axis): Mast x ±0.09, Top_Light x ±0.09 — clear (0.22 m gap); y 7.95..8.55 unchanged. |
| P1-2 Generator blocks the ladder (rung 1 in generator, lower right rail buried) | **CLOSED** | Generator now x 0.05..1.15, y 0..0.8, z -2.10..-1.50 (was z -2.10..-1.30); ladder rail z -1.42..-1.32, rung 1 z -1.48..-1.40 — clear (0.08 / 0.02 m gaps). Fuel_Can (x 1.15..1.55, z -1.65..-1.35) is away from the ladder. |
| P1-3 Ink pinch/cap (25 verts at 75 mm, 168 inward to -74.2 mm) | **CLOSED for cap** | Max growth 31.1 mm; inward fold not re-derived. |

- **New / residual — UV REGRESSED:** pass 1 called the UV profile "mild but present: max 32.5x" (1,440 tris > 5x, 922 > 10x, 540 > 20x, **0 > 50x**, median 1.88, p95 28.0; worst Ladder_Rail 32.5x, Mast 28.6x). The new UV aspect-fit gives 1,864 tris > 5x, 816 > 10x, 464 > 20x, **272 > 50x**, median 5.01x, **p95 433.8x, max 434.0x** (worst: 472-tri Deck + Rail_Posts component 434.0x, 210-tri legs/braces 30.7x, Solar_Panel 18.3x, Tarp_Canopy 17.5x). Overlaps: Tarp_Canopy x 210-tri frame 0.170 m³, Leg_BL/BR x that frame 0.041 m³ each.
- **Ranked for next fix pass:** 1) P0 evidence pack; 2) revert the broken UV helper and map from face extents (Deck + rail posts first; target 0 tris > 10x, median ≤ 2x); 3) check the inward ink fold; 4) clear the tarp/frame overlap if it reads.

---

## Round-2 summary (live heads checked 2026-12-17)

| # | Building | PR | Pass-1 | Round 2 | Top open item |
|---:|---|---|---:|---:|---|
| 1 | country-church | #114 | 5 FAIL | **6 FAIL** | P0-1 evidence pack (all 6 P1 closed; Kudzu_Rear x Window_Rear_2 0.227 m³ new) |
| 2 | redrock-fuel | #120 | 5 FAIL | **5 FAIL** | Ink growth 53.0 mm > 45 mm cap; P0-1 evidence (all 6 P1 closed) |
| 3 | lakeside-cabin | #123 | 4 FAIL | **6 FAIL** | P0-1 evidence pack (all 9 P1 closed) |
| 4 | town-hall | #126 | 3 FAIL | **6 FAIL** | P0-1 evidence pack (P0-2 and all 9 P1 closed) |
| 5 | survivor-camp | #127 | 5 FAIL | **5 FAIL** | P1-1 UV 40x unchanged; P0-1 evidence |
| 6 | farmhouse | #128 | 5 FAIL | **4 FAIL** | P1-1 UV 68.9x + kudzu/deck burial; P0-1 evidence |
| 7 | lake-the-shallows | #130 | 4 FAIL | **4 FAIL** | P1-1 UV 90x + Log_Bench_1 x Tent_Rust 0.206 m³; P0-1 evidence |
| 8 | farm-the-orchard | #132 | 3 FAIL | **3 FAIL** | Tractor x Barn 0.456 m³, buried shed posts, UV 80.1x; P0-1 evidence |
| 9 | storage-units-the-lockers | #133 | 4 FAIL | **4 FAIL** | Fence/gate 0.10 m float, UV 112.7x; P0-1 evidence |
| 10 | library-the-archive | #134 | 4 FAIL | **4 FAIL** | UV 133.5x + landing/foundation 0.120 m³ overlap; P0-1 evidence |
| 11 | sports-complex-the-diamond | #136 | 3 FAIL | **3 FAIL** | UV still broken: median 12.0x, 832 tris > 50x (was 688); P0-1 evidence |
| 12 | cemetery-the-stones | #138 | 3 FAIL | **3 FAIL** | UV regressed: median 13.5x, 888 tris > 50x; P0-1 evidence |
| 13 | bridge-broken-span | #141 | 3 FAIL | **3 FAIL** | UV regressed: median 22.2x, 968 tris > 50x; guardrail 0.3 m into deck; P0-1 |
| 14 | school-gym-the-gym | #142 | 3 FAIL | **3 FAIL** | UV regressed: median 65.4x, max 240.7x, 2,632 tris > 50x; Back_Door 0.5 m in Foundation; P0-1 |
| 15 | bank-the-vault | #146 | 4 FAIL | **4 FAIL** | UV regressed: median 40.0x, max 210.9x, 1,740 tris > 50x; P0-1 evidence |
| 16 | beacon-tower | #147 | 4 FAIL | **4 FAIL** | UV regressed from 32.5x max to p95 433.8x / max 434x; P0-1 evidence |

**Cross-cutting finding:** the "UV aspect-fit per face" quick fix (present in sports-complex, cemetery, bridge, school-gym, bank and beacon-tower) scales the box-UV ranges (which come from the **part** extents) by face width/max, so the UV density ratio becomes part-extent / face-extent instead of cancelling. It lowers the single worst face on sports-complex and cemetery but makes most faces worse (median 2.3→13.5x on cemetery, 2.35→65.4x on school-gym, 1.62→40.0x on bank, 1.88→5.0x with p95 434x on beacon). Revert it and map UVs from the face extents into the tile sub-rect before the next UV pass.

**Evidence:** no branch added a render or screenshot of its fixed GLB; every score above is provisional on the file and the evidence P0-1 stays open for all 16.

## Loop re-check: sports-complex-the-diamond (fix pass 3, 594ea69)

- **Date:** 2026-12-17. **Branch:** `model/sports-complex-the-diamond` head `594ea69` (runner, \"fix pass 3: per-face UV fit, clear post overlaps\"). **Fix scope:** per-face UV fit in `build_sports_complex_the_diamond.py`; `Bleacher_Post_1..4` x ±5.9 → ±6.07; `Outfield_Post_1..4` z 19.5 → 19.66.
- **Gates:** GLB 939,248 B = manifest ✓, SHA-256 `7a908a1c71e371a5…`; plain GLB; 51 nodes (2 mesh + 49 empties); 2 draws, 2 materials; 5,226 + 5,226 = 10,452 tris; bounds x ±20, y 0..9.2, z ±20 exact; ink fringe 30 mm (cap 45 mm ✓); atlas min 40.26, 0 px < 40; spec checker PASS 1/1.
- **Pass-3 delta:** **UV CLOSED** — per-face fit gives median 1.00x, p95 1.19x, max 1.31x (`Backstop_TopRail`, `Light_Pole_*_Head` 1.26x), 0 zero-area tris, 0 tris > 20x (pass 2: median 14.51x, max 316.79x, 688 > 50x). Post overlaps closed in the GLB: `Outfield_Post_1..4` now z 19.56..19.76, touching `Outfield_Fence_Main` z 19.44..19.56; `Bleacher_Post_1..4` now x ±6.00..±6.14, touching the steps at x ±6.00.
- **Still open:** spec part table NOT updated for the moved posts (`Outfield_Post_1..4` row still z 19.5, `Bleacher_Post_1..4` still x ±5.9) — spec checker passes but disagrees with the GLB; remaining buried posts: `Backstop_Post_L/R` x ±4.94..±5.06 inside `Backstop_Fence` x ±5.00 → 0.0168 m³ each (0.06×2.8×0.10), `Backstop_TopRail` (x ±5.1, y 3.00..3.12) cuts post tops 0.0017 each; `Scoreboard_Post_L/R` (y 0.20..4.70) cut `Scoreboard_Board` bottom y 4.50 → 0.008 m³ each. No new render/evidence.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Update the spec rows to the built file: `Outfield_Post_1..4` z 19.5 → 19.66, `Bleacher_Post_1..4` x ±5.9 → ±6.07 (keep header bounds unchanged); re-run the spec checker and tick Done-when boxes.
2. Move `Backstop_Post_L/R` x ±5.00 → ±5.12 (x ±5.06..±5.18) so they touch `Backstop_Fence` at x ±5.00, and raise `Backstop_TopRail` y 3.06 → 3.26 (y 3.20..3.32) so it rests on the post tops — clears 0.0168 ×2 + 0.0017 ×2 m³.
3. Shorten `Scoreboard_Post_L/R` from 4.5 to 4.3 m centred y 2.35 (y 0.20..4.50, top meets `Scoreboard_Board` bottom 4.50) — clears 0.008 m³ ×2.

## Loop re-check: cemetery-the-stones (fix pass 3, b410a62)

- **Date:** 2026-12-17. **Branch:** `model/cemetery-the-stones` head `b410a62` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** face-extent UV fit; `Fence_Post_1..4` z -10.45 → -10.33, `Fence_Post_5/6` x ±13.9 → ±13.78, `Fence_Post_7/8` z 10.75 → 10.63, `Bush_Gate` z -10.0 → -9.7.
- **Gates:** GLB 1,062,404 B = manifest ✓, SHA-256 `3ebc42a6738c78b4…`; plain GLB; 51 nodes (2 mesh + 49 empties); 2 draws, 2 materials; 5,806 + 5,806 = 11,612 tris; bounds x ±14, y 0..8.6, z ±11 exact; ink fringe max 30 mm (cap 45 mm ✓); atlas min 40.12, 0 px < 40; spec checker PASS 1/1.
- **Pass-3 delta:** **UV CLOSED** — median 1.02x, p95 1.26x, max 1.39x (`Headstone_5/8/12`), 0 zero-area tris, 0 tris > 20x (pass 2: median 2.29x, max 278.04x, 684 > 50x). Fence panel × post and `Fence_Front_L` × `Bush_Gate` 0.198 m³ overlaps **closed in the GLB** (posts now touch the panels at z -10.40 / x ±13.85 / z 10.60; bush z -10.40..-9.00 touches the fence front).
- **Still open:** spec part table NOT updated for the moved parts (`Fence_Post_1..4` row z -10.45, `Fence_Post_5/6` x ±13.9, `Fence_Post_7/8` z 10.75, `Bush_Gate` z -10.0) — spec checker passes but disagrees with the GLB; buried parts remain: `Chapel_Body` x `Chapel_Door` 0.04 m³ (1.0×2.0×0.02; door z 4.28..4.42 vs body front 4.40), `Fence_Front_L` x `Notice_Board` 0.0384 (1.2×0.8×0.04; board z -10.44..-10.32 vs panel z -10.50..-10.40), `Chapel_Body` x `Chapel_Window` 0.0128 (0.02×0.8×0.8; window x -4.42..-4.26 vs body side -4.40). No new render/evidence.

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Update the spec rows to the built file: `Fence_Post_1..4` z -10.45 → -10.33, `Fence_Post_5/6` x ±13.9 → ±13.78, `Fence_Post_7/8` z 10.75 → 10.63, `Bush_Gate` z -10.0 → -9.7; tick Done-when boxes.
2. Move `Chapel_Door` z 4.35 → 4.31 (z 4.24..4.38, clear of `Chapel_Body` front 4.40), `Chapel_Window` x -4.34 → -4.32 (x -4.40..-4.24, touches body side -4.40), `Notice_Board` z -10.38 → -10.30 (z -10.36..-10.24, clear of `Fence_Front_L` front -10.40) — clears 0.04 + 0.0384 + 0.0128 m³.
3. Ship render evidence for this head (still no verifier report or screenshots).

## Loop re-check: bridge-broken-span (fix pass 3, eb40aa1)

- **Date:** 2026-12-17. **Branch:** `model/bridge-broken-span` head `eb40aa1` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** per-face UV fit in `build_bridge_broken_span.py` (`apply3.py`); no geometry change.
- **Gates:** GLB 807,380 B = manifest ✓, SHA-256 `387b2ebe3719a2b9…`; plain GLB; 31 nodes (2 mesh + 29 empties); 2 draws, 2 materials; 4,354 + 4,354 = 8,708 tris; bounds x ±12, y 0..8.6, z ±4.5 exact; ink fringe max 30.5 mm (cap 45 mm ✓); atlas min 40.21, 0 px < 40; spec checker PASS 1/1.
- **Pass-3 delta:** **UV CLOSED** — median 1.01x, p95 1.11x, max 1.14x (`Kudzu_Bank_R`), 0 zero-area tris, 0 tris > 20x (pass 2: median 2.67x, max 85.03x, 372 > 50x). `Deck` x `Twisted_Guardrail` stays closed.
- **Still open:** spec row `Twisted_Guardrail` is stale (y 7.1, size 3×0.4×0.9) vs built y 7.6..8.0, x 3.8..6.8, z 2.95..3.85 (pass 2 raise never updated the spec table — spec checker passes on old rows); overlaps unchanged from pass 2: `Twisted_Guardrail` x `Deck_Rubble` 0.396 m³ (1.8×0.4×0.55), x `Guardrail_Back_Rail` 0.0455 (1.3×0.175×0.2), `Pier` x `Pier_Cap` 1.344 (1.4×0.4×2.4), `Creek_Slab` x `Abutment_West` 10.32 and x `Abutment_East` 7.74 (4.0/3.0×0.3×8.6), x `Fallen_Chunk` 2.484, x `Pier` 1.008, x `Rubble_A/B` 0.288/0.144, `Rubble_A` x `Abutment_East` 0.432, x `Rubble_B` 0.294, `Fallen_Chunk` x `Rubble_A` 0.270, `Barricade_Collapse` x `Deck_Rubble` 0.16. No new render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Update the stale spec row: `Twisted_Guardrail` pos y 7.1 → 7.8 (y 7.6..8.0; keep size 3×0.4×0.9, x 3.8..6.8, z 2.95..3.85) and tick Done-when boxes.
2. Clear the two `Twisted_Guardrail` overlaps: shorten `Deck_Rubble` z 2.6 → 2.0 centred z 1.9 (z 0.9..2.9, clears Twisted z 2.95..3.85 → 0.396 m³), and shorten `Guardrail_Back_Rail` 17 → 15.7 m centred x -4.05 (x -11.9..3.8, butts Twisted at x 3.8 → 0.0455 m³).
3. Shorten `Pier` 7 → 6.6 m centred y 3.3 (y 0..6.6, top meets `Pier_Cap` bottom 6.6 → clears 1.344 m³); trim `Creek_Slab` x ±12 → ±8 (size x 24 → 16) so it butts `Abutment_West` x -8 and `Abutment_East` x 8 (clears 10.32 + 7.74 m³).

## Loop re-check: school-gym-the-gym (fix pass 3, 22663da)

- **Date:** 2026-12-17. **Branch:** `model/school-gym-the-gym` head `22663da` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** per-face UV fit in `build_school_gym_the_gym.py` (`apply3.py`); no geometry change.
- **Gates:** GLB 819,208 B = manifest ✓, SHA-256 `2e116c768c254cc0…`; plain GLB; 32 nodes (2 mesh + 30 empties); 2 draws, 2 materials; 4,654 + 4,654 = 9,308 tris; bounds x ±4.5, y 0..8.55, z ±10.6 exact; ink fringe max 30.1 mm (cap 45 mm ✓); atlas min 40.21, 0 px < 40; spec checker PASS 1/1.
- **Pass-3 delta:** **UV CLOSED** — median 1.05x, p95 1.15x, max 1.34x (`Roof`), 0 zero-area tris, 0 tris > 20x (pass 2: median 2.35x, max 141.33x, 172 > 50x).
- **Still open:** spec row `Back_Door` is stale (z 9.43) vs built z 9.60..9.76 (pass 2 moved it without updating the spec table); geometry unchanged so pass-2 overlaps remain: `Entry_Pediment` x `Body` 0.520 m³ (5.2×0.5×0.2; pediment z -9.8..-8.8 vs Body front -9.0), `Door_Leaf_L/R` x `Entry_Block` 0.1144 each (1.1×2.6×0.04), `Win_PosX_1..5` and `Win_NegX_1..5` x `Body` 0.0858 each ×10 (0.03×2.6×1.1; windows x 4.02..4.20 vs Body x ±4.05 — pass-2 fix did not land), `Back_Window` x `Body` 0.096 (z 9.35..9.51 vs Body back 9.40), `Name_Tablet` x `Entry_Block` 0.052, `Step_3` x `Entry_Block` 0.032. No new render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Update the stale spec row `Back_Door` z 9.43 → 9.68 (built z 9.60..9.76, x 1.65..2.75, y 0.15..2.90) and tick the Done-when boxes.
2. Seat the windows on the wall planes: move `Win_PosX_1..5` x 4.11 → 4.14 (x 4.05..4.23), `Win_NegX_1..5` x -4.11 → -4.14, `Back_Window` z 9.43 → 9.48 (z 9.40..9.56) — clears 0.0858 ×10 + 0.096 m³.
3. Move `Entry_Pediment` z -9.3 → -9.5 (z -10.0..-9.0, touches `Body` front -9.0), `Door_Leaf_L/R` z -9.64 → -9.68 (z -9.76..-9.60, touches `Entry_Block` front -9.60), `Name_Tablet` z -9.62 → -9.66 (z -9.72..-9.60) — clears 0.52 + 0.1144 ×2 + 0.052 m³.

## Loop re-check: bank-the-vault (fix pass 3, dc64d91)

- **Date:** 2026-12-17. **Branch:** `model/bank-the-vault` head `dc64d91` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** per-face UV fit in `build_bank_the_vault.py` (`apply3.py`); no geometry change.
- **Gates:** GLB 705,780 B = manifest ✓, SHA-256 `6aaa6e6b2d91fe00…`; plain GLB; 28 nodes (2 mesh + 26 empties); 2 draws, 2 materials; 3,960 + 3,960 = 7,920 tris; bounds x ±7.7, y 0..5.6, z ±5 exact; ink fringe max 30.8 mm (cap 45 mm ✓); atlas min 40.21, 0 px < 40; spec checker PASS 1/1; all 25 comps match spec rows.
- **Pass-3 delta:** **UV CLOSED** — median 1.04x, p95 1.19x, max 1.80x (`Roof`), 0 zero-area tris, 0 tris > 20x (pass 2: median 1.62x, max 102.76x, 132 > 50x).
- **Still open (geometry unchanged):** `Chimney_L`/`Chimney_R` (x -7.0..-6.2 / 2.2..3.0, y 0..5.6, z 1.6..2.4) run from the ground through `Ground_Slab` 0.096, `Foundation` 0.224, `Body` 2.624 each and `Roof` 0.576 each; `Entry_Surround` x `Body` 0.4433 m³ (2.6×3.1×0.055; surround z -4.295..-3.945 vs Body front -4.00), `Entry_Surround` x `Door` 0.2275 (1.4×2.5×0.065; door z -4.39..-4.23); `Bush_L` x `Foundation` 0.252 and x `Body` 0.21 (bush z -4.9..-3.5 vs wall planes z -4.1/-4.0). No new render/evidence.

**Score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. Shorten `Chimney_L`/`Chimney_R` from 5.6 to 1.0 m centred y 5.1 (y 4.6..5.6, rising from roof level) — clears 2.624 + 0.224 + 0.096 m³ each (`Roof` x chimney 0.576 each stays as the roof penetration).
2. Seat the entry: move `Entry_Surround` z -4.12 → -4.175 (z -4.35..-4.00, touches `Body` front -4.00), move `Door` z -4.31 → -4.43 (z -4.51..-4.35, touches surround front) — clears 0.4433 + 0.2275 m³.
3. Shrink `Bush_L` depth 1.4 → 0.8 m at z -4.6 (z -5.00..-4.20, inside bounds z ±5.0) — clears `Foundation` 0.252 + `Body` 0.21 m³; tick the spec Done-when boxes.

## Loop re-check: beacon-tower (fix pass 3, e1819be)

- **Date:** 2026-12-17. **Branch:** `model/beacon-tower` head `e1819be` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** per-face UV fit in `build_beacon_tower.py` (`apply3.py`); no geometry change.
- **Gates:** GLB 647,680 B = manifest ✓, SHA-256 `984577a63bfba34c…`; plain GLB; 50 nodes (2 mesh + 48 empties); 2 draws, 2 materials; 3,412 + 3,412 = 6,824 tris; bounds x ±2.3, y 0..8.6, z ±2.1 exact; ink fringe max 40.8 mm (x -, cap 45 mm ✓); atlas min 40.03, 0 px < 40; spec checker PASS 1/1.
- **Pass-3 delta:** **UV CLOSED** — median 1.00x, p95 1.30x, max 1.45x (`Floodlight_Head`), 0 zero-area tris, 0 tris > 20x (pass 2: median 1.88x, max 32.51x, 540 > 20x).
- **Still open (geometry unchanged):** 34 part overlaps from the spec rows, all small; top: the 4 X-brace panels run through the corner legs — `Brace_Front/Back/Left/Right` x `Leg_FL/FR/BL/BR` 0.0096 m³ each ×8 (e.g. 0.06×1.6×0.10 at z 1.15..1.25 vs leg z 1.09..1.31), `Mast` x `Dish` 0.00504 (0.04×0.7×0.18), `Footing_BL` x `Solar_Panel` 0.005, `Mast` x `Tarp_Canopy` 0.00324 (tarp spans across the mast), `Leg_BL` x `Solar_Panel` 0.00315; 22 more below 0.003. No new render/evidence. (Pass-2 quoted `Tarp_Canopy` x `Deck` 0.170 from a welded-component scan — the spec rows show rails top 4.20 = tarp bottom 4.20, touch only.)

**Score: 7/10 FAIL.**

**Top 3 fixes (exact):**
1. Trim the brace panels to butt the corner legs: `Brace_Front`/`Brace_Back` size x 2.3 → 2.16 (x ±1.08, clears legs x ±1.09), `Brace_Left`/`Brace_Right` size z 2.3 → 2.16 — clears 0.0096 m³ ×8.
2. Shrink `Solar_Panel` width 1.0 → 0.88 m at x -1.84 (x -2.28..-1.40, inside bounds -2.3) — clears `Leg_BL` 0.00315 and `Footing_BL` 0.005 m³.
3. Move `Dish` x 0.35 → 0.41 (x 0.11..0.71, clears `Mast` x ±0.09) — clears 0.00504 m³; tick the spec Done-when boxes and plate evidence.

## Loop re-check: redrock-fuel (fix pass 3, 131b7f3)

- **Date:** 2026-12-17. **Branch:** `model/redrock-fuel` head `131b7f3` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** ink growth cap multiplier 1.5 → 1.4 × `INK_T` (45 → 42 mm) on `Apron` sides in `build_redrock_fuel.py`.
- **Gates:** GLB 723,756 B, SHA-256 `b661d3d4a8f7bfbb…`; **manifest still 718,348 → FAIL** (needs 723,756); plain GLB; 31 nodes (2 mesh + 29 empties); 2 draws, 2 materials; 4,472 + 4,472 = 8,944 tris; bounds x ±12, y 0..5.6, z ±8 exact; ink fringe max 30.1 mm (cap 45 mm ✓); **spec checker FAIL 0/1** — 4 Done-when rows written `- [x]` instead of `- [ ]`; overlaps 0.
- **Pass-3 delta:** ink cap tightened to 42 mm (closed, was 45 mm at pass 2). UV stays clean: median 1.10x, p95 2.71x, max 2.80x (`RedrockFuel_FillCaps`, `Pump_0*` 2.71x), 0 tris > 5x.
- **Still open:** manifest bytes stale; spec checker fail (checked Done-when boxes); atlas min **38.07**, 5,565 px < 40 (0 px < 30) — atlas unchanged since pass 2; no render/evidence.

**Score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. Set `models/manifest.json` redrock-fuel `bytes` 718,348 → 723,756 (and the README bytes line).
2. Restore the 4 spec Done-when rows in `models/specs/redrock-fuel.md` lines 87–90 to `- [ ]` so `check_model_spec.py` passes 1/1.
3. Raise the atlas luma floor to ≥40 in `paint_atlas.py` and re-run it (current min 38.07; 5,565 px < 40) — the pass-2/3 builds did not touch the atlas.

## Loop re-check: survivor-camp (fix pass 3, 8a15e49)

- **Date:** 2026-12-17. **Branch:** `model/survivor-camp` head `8a15e49` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** UV fit only (`apply3.py`); **GLB blob `48b6146601` is byte-identical to pass 2 (`a541a41`, 607,368 B) — the UV fix did NOT take effect in the build.**
- **Gates (unchanged):** pass-2 PASS state holds: UV closed (max 1.48x), 0 zero-area tris, 0 tris > 5x; atlas min and bounds pass; overlaps 0; plain GLB.
- **Open:** none — same file as the pass-2 8/10 PASS; still no render/evidence for this head.

**Score: 8/10 PASS (unchanged build, same bytes as pass 2).**

## Loop re-check: farmhouse (fix pass 3, 8f4ea4d)

- **Date:** 2026-12-17. **Branch:** `model/farmhouse` head `8f4ea4d` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** UV fit only (`apply3.py`); **GLB blob `df2c124bd6` is byte-identical to pass 2 (`b1be30b`, 689,316 B) — the UV fix did NOT take effect in the build.**
- **Gates (unchanged):** pass-2 state holds — UV closed (max 1.20x), atlas min pass, bounds pass; same file as pass 2.
- **Still open (unchanged):** `Kudzu` x `Foundation` 0.48 m³, `Win_Side_R` x `Chimney` 0.1232 m³; no render/evidence.

**Score: 6/10 FAIL (unchanged build, same bytes as pass 2).**

**Top 3 fixes (from pass 2):**
1. Pull `Kudzu` clear of `Foundation` (0.48 m³) — move it to the wall face/ground strip beside the slab.
2. Move `Win_Side_R` off `Chimney` (0.1232 m³) onto the side wall plane clear of the chimney column.
3. Root-cause why `apply3.py` did not change the exported GLB (same bytes) before the next pass.

## Loop re-check: lake-the-shallows (fix pass 3, a3975f9)

- **Date:** 2026-12-17. **Branch:** `model/lake-the-shallows` head `a3975f9` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** UV fit only (`apply3.py`); **GLB blob `ddbbf3cfef` is byte-identical to pass 2 (`3067549`, 914,028 B) — the UV fix did NOT take effect in the build.**
- **Gates (unchanged):** pass-2 state holds — UV closed (max 2.05x; no low-UV leak), atlas min pass, bounds pass; same file as pass 2.
- **Still open (unchanged):** dock posts x `Dock_Deck` 0.0104 m³ each (tops 20 mm into the deck), `Shore_Rock_2` x `Dock_Deck` 0.0126, tripod x pot 0.0441; no render/evidence.

**Score: 7/10 FAIL (unchanged build, same bytes as pass 2).**

**Top 3 fixes (from pass 2):**
1. Shorten every dock post to butt `Dock_Deck` bottom (clears 0.0104 m³ each) and move `Shore_Rock_2` off `Dock_Deck` (0.0126 m³).
2. Separate the tripod and pot (0.0441 m³) so they touch, not intersect.
3. Root-cause why `apply3.py` did not change the exported GLB (same bytes) before the next pass.

## Loop re-check: farm-the-orchard (fix pass 3, 93caab8)

- **Date:** 2026-12-17. **Branch:** `model/farm-the-orchard` head `93caab8` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** UV fit only (`apply3.py`); **GLB blob `ceec437b9c` is byte-identical to pass 2 (`6d4e1a5`, 1,154,808 B) — the UV fix did NOT take effect in the build.**
- **Gates (unchanged):** pass-2 state holds — UV closed (max 1.74x), atlas min pass, bounds pass; same file as pass 2.
- **Still open (unchanged):** `Silo_Ladder` x `Silo_Body` 0.200 m³, tractor wheels x body 0.036–0.0567 each, shed is a solid box; no render/evidence.

**Score: 7/10 FAIL (unchanged build, same bytes as pass 2).**

**Top 3 fixes (from pass 2):**
1. Move `Silo_Ladder` off `Silo_Body` (0.200 m³) onto rail brackets 30 mm clear of the silo wall.
2. Move the tractor wheels outboard to touch the body sides (clears 0.036–0.0567 m³ each).
3. Root-cause why `apply3.py` did not change the exported GLB (same bytes) before the next pass.

## Loop re-check: storage-units-the-lockers (fix pass 3, 96b19c6)

- **Date:** 2026-12-17. **Branch:** `model/storage-units-the-lockers` head `96b19c6` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** UV fit only (`apply3.py`); **GLB blob `86856c3efa` is byte-identical to pass 2 (`dd4d1d1`, 689,220 B) — the UV fix did NOT take effect in the build.**
- **Gates (unchanged):** pass-2 PASS state holds — UV closed (max 1.62x), atlas min pass, bounds pass, overlaps 0; same file as pass 2.
- **Open:** none — same file as the pass-2 8/10 PASS; still no render/evidence for this head.

**Score: 8/10 PASS (unchanged build, same bytes as pass 2).**

## Loop re-check: library-the-archive (fix pass 3, 48fc7de)

- **Date:** 2026-12-17. **Branch:** `model/library-the-archive` head `48fc7de` (runner, \"fix pass 3: audit round 2 fixes\"). **Fix scope:** UV fit only (`apply3.py`); **GLB blob `6b41537805` is byte-identical to pass 2 (`cb30f8c`, 936,448 B) — the UV fix did NOT take effect in the build.**
- **Gates (unchanged):** pass-2 state holds — UV closed (max 1.36x), atlas min pass, bounds pass; same file as pass 2.
- **Still open (unchanged):** `Pediment` x `Plaque` 0.0252 m³, `Roof_Vent` x `Roof` 0.024 m³, `Ramp_Post` x `Ramp_Slab` 0.0098 m³ each; no render/evidence.

**Score: 7/10 FAIL (unchanged build, same bytes as pass 2).**

**Top 3 fixes (from pass 2):**
1. Move `Pediment` x `Plaque` to touch only (clears 0.0252 m³) and seat `Roof_Vent` on the `Roof` top (clears 0.024 m³).
2. Shorten `Ramp_Post` tops to butt `Ramp_Slab` (clears 0.0098 m³ each).
3. Root-cause why `apply3.py` did not change the exported GLB (same bytes) before the next pass.

## Loop re-check: country-church (fix pass 3, d7364f9)

- **Date:** 2026-12-17. **Branch:** `model/country-church` head `d7364f9` (coder commit \"fix pass 3 code for country-church\" on top of pass-2 build `1713415`). **GLB blob `2d6b6dd21a` is byte-identical to pass 2 (`1713415`, 910,668 B) — the UV fix was not built.**
- **Gates (unchanged):** manifest still stale 910,684 vs GLB 910,668 (pass 2 state); atlas min 39.69 with 21,729 px < 40 (0 px < 30); same file as pass 2.
- **Still open (unchanged):** `Kudzu_Front` x `Window_NegX_1` 0.0396 m³; manifest bytes 910,684 → 910,668; atlas luma floor 40 not met; no render/evidence.

**Score: 6/10 FAIL (unchanged build, same bytes as pass 2).**

**Top 3 fixes (from pass 2):**
1. Set `models/manifest.json` country-church `bytes` 910,684 → 910,668.
2. Raise the atlas luma floor to ≥40 (min 39.69; 21,729 px < 40) and re-run `paint_atlas.py`.
3. Move `Kudzu_Front` off `Window_NegX_1` (0.0396 m³); then run the pass-3 build so the UV fit reaches the GLB.

## Region polish: ROOF — town-hall (head 64479c7)

- **Date:** 2026-12-17. **Region:** ROOF only. **Built head:** `64479c7` (GLB 3356 paint tris, 2 draws, 2 materials, atlas 1024 px).
- **Roof parts:** `Cornice` (20×0.4×12, 240 tris, dentil notches), `Roof_Flat` (19.2×0.2×11.2, 120 tris, one flat slab, one colour #56606A), `Portico_Roof` (7×0.4×1.2, 180 tris, convex gable pediment), `Notice_Board` on roof (60 tris, not roof). Roof = 540 paint tris of 3,356.
- **Wavy cause in this region:** `paint_roof_flat` ends with 2 `t.hatch(...)` bands (8 + 10 diagonal strokes) + 2 `t.blobs(...)` + `t.wear(...)`; `paint_cornice` has 3 hatch bands (7 + 12 + 8) + 2 blobs; `paint_portico_roof` has 3 hatch bands (8 + 8 + 8) + 2 blobs. The 19.2×11.2 m roof maps one 160 px tile, so those diagonal hatch strokes read as large wavy streaks. Geometry is one flat slab with no seams, coping lip, drains or vents as shape.
- **What is good:** dentil ring notches on `Cornice`; convex gable `Portico_Roof`; painted tar-paper seam grid (4 columns × 3 rows) and puddles are the right idea but are paint only.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Roof_Flat`: add real shape — 12 raised tar-paper seam strips (0.06 m wide, 8 mm high) on the 4×3 grid, a 0.15 m wide × 0.10 m high gravel-stop lip around the roof edge, 2 roof drains (0.15 m square, 20 mm recess) and 1 vent stack (0.25 m dia, 0.45 m tall); remove both `t.hatch` bands and both `t.blobs` from `paint_roof_flat`; paint 3 crisp value bands + hard seam lines + gravel dots ≤ 0.05 m.
2. `Cornice`: remove the 3 `t.hatch` bands and 2 `t.blobs` from `paint_cornice`; add a gutter lip along front and back (0.12 m wide, 0.08 m deep) and 2 downspouts (0.08 m dia) at the front corners.
3. `Portico_Roof`: remove the 3 `t.hatch` bands and 2 `t.blobs` from `paint_portico_roof`; add 3 standing-seam ribs (0.03 m wide, 10 mm high) on the gable face and a ridge cap strip (0.10 m wide, 15 mm high).

## Region polish: ROOF — sports-complex-the-diamond (head 594ea69)

- **Date:** 2026-12-17. **Region:** ROOF only. **Built head:** `594ea69` (5,226 paint tris, 2 draws, 2 materials, atlas 1024 px, GLB 939,248 B).
- **Roof parts:** `Bleacher_Canopy` (12.4×0.2×3.6, 170 tris, flat slab), `Dugout_L_Roof` and `Dugout_R_Roof` (2.4×0.2×5, 200 tris each, flat slabs), `Bleacher_Post_1..4` (40 tris each). Roof = 730 paint tris of 5,226.
- **Wavy cause in this region:** `paint_corrugated` (used by `_corr_canopy` ribs=16 and `_corr_roof` ribs=10) ends with 2 `t.hatch(...)` bands (12 + 6 diagonal strokes) + `t.wear(...)`, and adds 12 long rust streaks. The 12.4×3.6 m canopy maps one 192 px tile, so 16 painted ribs are 0.78 m apart and the hatch strokes read as waves. Geometry is a flat 0.2 m slab with no ribs, ridge cap, gutter or fascia as shape.
- **What is good:** ribbed corrugated paint with light/dark rib alternation and rust drips is the right palette; posts and dugout walls are separate parts.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Bleacher_Canopy`: add real corrugation — 24 raised ribs (0.04 m wide, 12 mm high, 0.52 m pitch) on the top face, a 0.10 m wide × 15 mm high eave cap along the front edge, and a gutter lip (0.10 m wide, 0.08 m deep); remove both `t.hatch` bands from `paint_corrugated` and cut the 12 rust streaks to 6 short drips at seams.
2. `Dugout_L_Roof`/`Dugout_R_Roof`: add 10 raised standing-seam ribs (0.03 m wide, 10 mm high) along the 5 m run + a 0.10 m fascia strip on the front edge; remove `t.hatch` ×2 and `t.wear` from `paint_corrugated`; paint 3 crisp value bands.
3. `Bleacher_Post_1..4`: add 4 downspouts (0.06 m dia) at the canopy corners and 2 knee braces (0.08×0.08×0.6 m) from posts to canopy underside; keep roof tris ≤ 1,230.

## Region polish: ROOF — bank-the-vault (head dc64d91)

- **Date:** 2026-12-17. **Region:** ROOF only. **Built head:** `dc64d91` (3,960 paint tris, 2 draws, 2 materials, atlas 1024 px, GLB 705,780 B).
- **Roof parts:** `Roof` (11×0.9×8.2, 520 tris, hip roof, 65 rings), `Chimney_L`/`Chimney_R` (0.8×5.6×0.8, 140 tris each), `Canopy` (4.2×0.35×7, 320 tris, 40 rings, timber fascia paint), `Canopy_Column_1/2` (90 tris each). Roof = 1,300 paint tris of 3,960.
- **Wavy cause in this region:** `paint_roof` ends with 2 `t.hatch(...)` bands (14 + 6 diagonal strokes) + `t.wear`; `paint_canopy` has 2 hatch bands (12 + 6) + wear; `paint_chimney` has 2 hatch bands. The 11×8.2 m roof maps one 256 px tile, so the hatch strokes read as waves over the slopes. Standing seams, hip lines, ridge band and rust bloom are paint only — no raised seam, ridge cap, gutter or fascia geometry.
- **What is good:** hip roof has real ring geometry (520 tris); painted standing seams + hip lines + rust bloom at seams are the right detail language.

**ROOF score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. `Roof`: add raised standing seams as geometry — 12 ribs (0.03 m wide, 12 mm high) down each slope + a ridge cap (0.12 m wide, 20 mm high) along the ridge; remove both `t.hatch` bands from `paint_roof` (lines 286–287); keep rust as 6 short drips at seams.
2. `Canopy`: add 8 raised seam ribs (0.03 m wide, 10 mm high) across the 4.2 m width + a 0.10 m gutter lip on the outer edge; remove both `t.hatch` bands from `paint_canopy` (lines 359–360); add 2 downspouts (0.06 m dia) at the outer corners.
3. `Chimney_L`/`Chimney_R`: remove both `t.hatch` bands from `paint_chimney`; add a stone cap slab (0.95×0.08×0.95) and 2 clay pots (0.18 m dia, 0.30 m tall) on top; shorten the shafts to y 4.6..5.6.

## Region polish: ROOF — school-gym-the-gym (head 22663da)

- **Date:** 2026-12-17. **Region:** ROOF only. **Built head:** `22663da` (4,654 paint tris, 2 draws, 2 materials, atlas 1024 px, GLB 819,208 B).
- **Roof parts:** `Roof` (8.9×1.7×19.2, 640 tris, arched barrel roof), `Gable_Vent` (1×0.8×0.14, 70 tris). Roof = 710 paint tris of 4,654.
- **Wavy cause in this region:** `paint_roof` ends with 2 `t.hatch(...)` bands (14 + 6 diagonal strokes) + `t.wear`; `paint_vent` has 2 hatch bands (6 + 4) + wear. The 19.2 m barrel maps one tile, so hatch strokes read as waves along the roof. Seams and rust streaks are paint only; no raised seam, fascia, gutter or drain geometry.
- **What is good:** barrel arch has real ring geometry (640 tris); painted seam lines + rust streaks fit the palette.

**ROOF score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. `Roof`: add raised standing seams — 16 ribs (0.03 m wide, 12 mm high) across the 19.2 m barrel + 2 end fascia strips (0.12 m wide, 0.10 m high) at z ±9.6 + a gutter lip along both eaves; remove both `t.hatch` bands from `paint_roof` (lines 296–297) and `t.wear`; keep 6 short rust drips at seams.
2. `Gable_Vent`: remove both `t.hatch` bands from `paint_vent` (lines 660–661); add 5 real louver slats (0.9×0.05×0.04 m, 0.10 m pitch, tilted 30°) in front of a dark panel recessed 30 mm.
3. Add 2 roof scuppers (0.15 m square, 20 mm recess) at the low eaves and 2 downspouts (0.06 m dia) at the corners; keep roof tris ≤ 1,160.

## Region polish: ROOF — country-church (head d7364f9)

- **Date:** 2026-12-17. **Region:** ROOF only. **Built head:** `d7364f9` (GLB same as pass-2 build `1713415`, 5,620 paint tris / cap 6,000, 2 draws, 2 materials, atlas 1024 px, GLB 910,668 B).
- **Roof parts:** `CountryChurch_Roof` (11×3×17, 700 tris, steep gable prism + convex 10-gon gable ends), `CountryChurch_Steeple_Base` (3.2×3.6×3.2, 260 tris), `CountryChurch_Steeple_Belfry` (2.6×1.4×2.6, 240 tris), `CountryChurch_Steeple_Spire` (1.8×0.9×1.8, 140 tris), `CountryChurch_Steeple_Cross` (36 tris). Roof = 1,376 paint tris of 5,620.
- **Wavy cause in this region:** `paint_roof` ends with 3 `t.hatch(...)` bands + 3 `t.blobs(...)` + `t.wear`; `paint_spire` has 3 hatch bands + 3 blobs + wear; `paint_belfry` has 5 `t.hatch` calls + wear. The 17 m gable maps one 256 px tile, so hatch strokes read as waves over the roof. No raised seam, ridge cap, gutter or real louver slat geometry.
- **What is good:** steep gable + 10-gon gable ends, full steeple stack (base, belfry, spire, cross) with real geometry; palette fits.

**ROOF score: 6/10 FAIL.**

**Top 3 fixes (exact):**
1. `CountryChurch_Roof`: remove the 3 `t.hatch` bands and 3 `t.blobs` from `paint_roof`; add 10 raised standing-seam ribs (0.03 m wide, 12 mm high) down each slope + a ridge cap (0.12 m wide, 20 mm high) — about 180 tris (only 380 tris of budget headroom).
2. `CountryChurch_Steeple_Spire`: remove the 3 `t.hatch` bands and 3 `t.blobs` from `paint_spire`; add 8 raised ribs (0.025 m wide, 10 mm high) on the spire faces + a 0.10 m eave collar at the belfry top.
3. `CountryChurch_Steeple_Belfry`: remove the 5 `t.hatch` calls and `t.wear` from `paint_belfry`; add 4 real louver slats per face (0.9×0.05×0.04 m, 0.12 m pitch) over a dark panel recessed 30 mm; keep total paint tris ≤ 6,000.

## Region polish: ROOF — survivor-camp (3154467)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Tower_Roof` (2.8×0.75×2.8, 240 tris, pyramid prism), `Trader_Canopy` (3.0×0.15×1.4, 140 tris, flat slab). Roof = 380 paint tris of 3,064.
- **Wavy cause in this region:** `paint_tower_roof` has 2 `t.hatch` + 2 `t.blobs` + `t.wear`; `paint_canopy` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`. No raised seam, ridge cap, eave lip or gutter geometry.
- **What is good:** pyramid tower roof shape and separate trader canopy; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Tower_Roof`: remove 2 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_tower_roof`; add 4 raised hip ribs (0.03 m wide, 10 mm high) + a 0.10 m ridge cap (15 mm high) + a 0.08 m eave lip.
2. `Trader_Canopy`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_canopy`; add 4 raised seam ribs (0.03 m wide, 10 mm high) + a front gutter lip (0.08 m wide, 0.06 m deep) + 2 timber brackets (0.08×0.08×0.5 m).
3. Add 2 downspouts (0.05 m dia) at the tower base corners; paint 3 crisp value bands + hard seam lines on both tiles.

## Region polish: ROOF — farmhouse (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Roof` (13×2.5×9.4, 640 tris, gable prism), `Chimney` (0.9×8.5×0.9, 180 tris), `Porch_Roof` (13×0.2×2.2, 260 tris). Roof = 1,080 paint tris of 3,832.
- **Wavy cause in this region:** `paint_roof` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`; `paint_chimney` has 2 `t.hatch` + 5 `t.blobs` + `t.wear`; `paint_porch_roof` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`. No raised seam, ridge cap, gutter or chimney cap geometry.
- **What is good:** gable roof with ring geometry (640 tris), separate chimney and porch roof; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Roof`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_roof`; add 12 raised standing seams (0.03 m wide, 12 mm high) + ridge cap (0.12 m wide, 20 mm high) + gutter lip along both eaves (0.10 m wide, 0.08 m deep).
2. `Chimney`: remove 2 `t.hatch`, 5 `t.blobs` and `t.wear` from `paint_chimney`; add a stone cap slab (1.05×0.08×1.05) + 2 clay pots (0.18 m dia, 0.30 m tall).
3. `Porch_Roof`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_porch_roof`; add 8 raised seam ribs (0.03 m wide, 10 mm high) + a 0.10 m fascia strip on the front edge; keep roof tris ≤ 1,400.

## Region polish: ROOF — lake-the-shallows (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Tarp_Canopy` (3.0×0.12×2.2, 200 tris, flat tarp slab). Roof = 200 paint tris of 4,651.
- **Wavy cause in this region:** `paint_tarp` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`. The 3 m tarp maps one tile, so hatch strokes read as waves. No sag ridge, hem lip or grommet geometry.
- **What is good:** tarp canopy is a separate part with its own tile; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Tarp_Canopy`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_tarp`; paint 3 crisp value bands + hard fold lines + small stitch dots ≤ 0.03 m.
2. `Tarp_Canopy`: add 3 sag ridges (0.04 m wide, 15 mm high) across the 3 m span + a 0.08 m hem lip around the edge.
3. Add 4 corner grommets (0.04 m dia, 10 mm high) + 2 guy ropes (0.02 m dia) to the posts; keep roof tris ≤ 420.

## Region polish: ROOF — farm-the-orchard (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Barn_Roof` (12.8×2.2×8.8, 500 tris, gable prism), `Silo_Cap` (3.4×0.7×3.4, 170 tris, cone), `Shed_Roof` (5.6×0.2×4.4, 230 tris, flat slab). Roof = 900 paint tris of 5,996 (cap 6,000 — only 4 tris headroom).
- **Wavy cause in this region:** `Barn_Roof` and `Shed_Roof` use `_rust_roof`, which has 3 `t.hatch` + 2 `t.blobs` + `t.wear`; `paint_silo_cap` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`. No raised seam, ridge cap, eave lip or gutter geometry.
- **What is good:** gable barn roof, cone silo cap and separate shed roof; rust palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `_rust_roof` (used by `Barn_Roof` and `Shed_Roof`): remove 3 `t.hatch`, 2 `t.blobs` and `t.wear`; paint 3 crisp value bands + hard seam lines + 6 short rust drips at seams (0 tris).
2. `Barn_Roof`/`Shed_Roof`: free about 200 tris by cutting ring count, then add 10 raised seam ribs (0.03 m wide, 12 mm high) + a ridge cap (0.12 m wide, 20 mm high) on the barn and 6 ribs + 0.10 m fascia on the shed.
3. `Silo_Cap`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_silo_cap`; add 8 raised ribs (0.025 m wide, 10 mm high) + a 0.08 m eave lip; keep total paint tris ≤ 6,000.

## Region polish: ROOF — storage-units-the-lockers (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Block_Roof` (17×1.34×5.8, 620 tris, gable prism), `Roof_Vent_1..4` (0.6×0.4×0.6, 44 tris each). Roof = 796 paint tris of 3,610.
- **Wavy cause in this region:** `paint_block_roof` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`; `paint_vent` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`. The 17 m roof maps one tile, so hatch strokes read as waves. No raised seam, ridge cap or fascia geometry.
- **What is good:** gable roof with real ring geometry; 4 separate roof vents give real top break-up; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Block_Roof`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_block_roof`; paint 3 crisp value bands + hard seam lines + small gravel dots ≤ 0.05 m.
2. `Block_Roof`: add 12 raised standing seams (0.03 m wide, 12 mm high) + ridge cap (0.12 m wide, 20 mm high) + gutter lip along both eaves (0.10 m wide, 0.08 m deep).
3. `Roof_Vent_1..4`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_vent`; add a 0.70×0.05×0.70 cap plate on each vent + 2 downspouts (0.06 m dia) at the front corners; keep roof tris ≤ 1,150.

## Region polish: ROOF — library-the-archive (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Roof` (14.6×1.8×10.2, 620 tris, gable prism), `Roof_Vent` (1.2×0.4×1.0, 60 tris). Roof = 680 paint tris of 5,096.
- **Wavy cause in this region:** `paint_roof` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`; `paint_roof_vent` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`. The 14.6 m roof maps one tile, so hatch strokes read as waves. No raised seam, ridge cap, eave lip or gutter geometry.
- **What is good:** sage-green roof with real ring geometry; separate ridge vent part; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Roof`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_roof`; paint 3 crisp value bands + hard seam lines.
2. `Roof`: add 12 raised standing seams (0.03 m wide, 12 mm high) + ridge cap (0.12 m wide, 20 mm high) + gutter lip along both eaves (0.10 m wide, 0.08 m deep).
3. `Roof_Vent`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_roof_vent`; add louver slats as geometry (5 slats, 0.9×0.05×0.04 m, 0.10 m pitch) over a dark panel; add 2 downspouts (0.06 m dia) at the front corners; keep roof tris ≤ 1,100.

## Region polish: ROOF — cemetery-the-stones (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Chapel_Roof` (4.8×1.4×4.2, 380 tris, gable prism) and tree top `Oak_Canopy` (7.6×4.4×7.0, 620 tris, not a built roof). Chapel roof = 380 paint tris of 5,806.
- **Wavy cause in this region:** `paint_chapel_roof` has 2 `t.hatch` + `t.wear` (no blobs); `paint_canopy` (oak tree) has 3 `t.hatch` + 4 `t.blobs` + `t.wear`. No raised seam, ridge cap or eave lip on the chapel roof.
- **What is good:** chapel roof has real gable ring geometry; small tile scale suits the 4.8 m roof; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Chapel_Roof`: remove 2 `t.hatch` and `t.wear` from `paint_chapel_roof`; paint 3 crisp value bands + hard seam lines + 6 short rust drips at seams.
2. `Chapel_Roof`: add 8 raised standing seams (0.03 m wide, 12 mm high) + ridge cap (0.10 m wide, 18 mm high) + gutter lip along both eaves (0.08 m wide, 0.06 m deep) + a small cross finial (0.12×0.4×0.12 m) on the ridge.
3. `Oak_Canopy`: remove 3 `t.hatch`, 4 `t.blobs` and `t.wear` from `paint_canopy`; paint 3 crisp value bands + hard leaf-cluster edges; add 3 raised branch ridges (0.10 m dia) on top; keep roof tris ≤ 700.

## Region polish: ROOF — bridge-broken-span (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Top region:** bridge has no roof; scored the top region = `Pier_Cap` (2.6×0.4×4.8, 100 tris) and the deck top.
- **Wavy cause in this region:** `paint_cap` has 2 `t.hatch` + 1 `t.blobs` + `t.wear`. No raised cap lip, expansion joint or drain geometry.
- **What is good:** separate `Pier_Cap` part on the pier; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Pier_Cap`: remove 2 `t.hatch`, 1 `t.blobs` and `t.wear` from `paint_cap`; paint 3 crisp value bands + hard joint lines + small aggregate dots ≤ 0.04 m.
2. `Pier_Cap`: add a 0.10 m drip lip (30 mm overhang, 60 mm deep) around all 4 edges + 2 expansion joints (20 mm wide, 8 mm deep grooves) across the 4.8 m length.
3. Add 2 bridge drains (0.10 m square, 15 mm recess) at the low edge of the deck; keep roof tris ≤ 250.

## Region polish: ROOF — beacon-tower (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Top region:** ruined beacon tower has no built roof; scored the top region = `Tarp_Canopy` (2.0×0.1×1.8, 180 tris, flat tarp slab) and `Top_Light` (0.18×0.2×0.18, 60 tris).
- **Wavy cause in this region:** `paint_tarp` has 2 `t.hatch` + `t.wear`; `paint_top_light` has 2 `t.hatch` + `t.wear`. No sag ridge, hem lip or lamp cage geometry.
- **What is good:** separate tarp canopy and top light parts; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Tarp_Canopy`: remove 2 `t.hatch` and `t.wear` from `paint_tarp`; paint 3 crisp value bands + hard fold lines + stitch dots ≤ 0.03 m.
2. `Tarp_Canopy`: add 3 sag ridges (0.04 m wide, 15 mm high) + 0.08 m hem lip around the edge + 4 corner grommets (0.04 m dia).
3. `Top_Light`: remove 2 `t.hatch` and `t.wear` from `paint_top_light`; add a 4-bar lamp cage (0.03 m square bars, 60 tris) around the light; keep top tris ≤ 420.

## Region polish: ROOF — redrock-fuel (head)

- **Date:** 2026-12-17. **Region:** ROOF only.
- **Roof parts:** `Canopy` (18×0.1×11, 220 tris, flat slab), `Canopy_Fascia` (18.4×0.65×11.4, 300 tris), `Canopy_Cap` (18.2×0.1×11.2, 80 tris), `Kiosk_Roof` (5.6×0.5×4.6, 260 tris), `FillCaps` (2.8×0.12×1.0, 100 tris). Roof = 960 paint tris of 4,472.
- **Wavy cause in this region:** `paint_canopy` has 3 `t.hatch` + 4 `t.blobs` + `t.wear`; `paint_canopy_cap` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`; `paint_roof` (kiosk) has 4 `t.hatch` + 6 `t.blobs` + `t.wear`; `paint_fillcaps` has 3 `t.hatch` + 3 `t.blobs` + `t.wear`. The 18×11 m canopy maps one tile, so hatch and blobs read as large waves.
- **What is good:** 4-layer canopy stack (deck, fascia, cap) and separate kiosk roof; red palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Canopy`/`Canopy_Cap`: remove 3 `t.hatch`, 4 `t.blobs` and `t.wear` from `paint_canopy`, and 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_canopy_cap`; paint 3 crisp value bands + hard panel seams at 1.0 m pitch.
2. `Canopy`: add 16 raised panel seams (0.03 m wide, 10 mm high) across the 18 m span + a 0.12 m gutter lip along both long edges + 4 downspouts (0.08 m dia) at the corners.
3. `Kiosk_Roof`: remove 4 `t.hatch`, 6 `t.blobs` and `t.wear` from `paint_roof`; add 6 raised seam ribs (0.03 m wide, 10 mm high) + ridge cap (0.10 m wide, 15 mm high); remove hatch/blobs/wear from `paint_fillcaps`; keep roof tris ≤ 1,500.

## Region polish: ROOF/top — workbench-crafting

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** `Bench_Top` (1.80×0.08×0.85, 108 tris) + `Pegboard` top edge (92 tris).
- **Wavy cause in this region:** `paint_bench_top` has 3 `t.hatch` + 4 `t.blobs` + `t.wear`; `paint_pegboard` has 3 `t.hatch` + `t.wear`. The 1.8 m top maps one tile, so hatch and blobs read as soft waves. No raised lip, plank gap or edge band on the top.
- **What is good:** heavy timber top with 0.08 m thickness and separate pegboard behind it; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Bench_Top`: remove 3 `t.hatch`, 4 `t.blobs` and `t.wear` from `paint_bench_top`; paint 3 crisp value bands + hard plank lines at 0.18 m pitch + 8 nail dots ≤ 0.02 m.
2. `Bench_Top`: add a 0.04 m raised edge lip along the front (10 mm high) + 2 recessed saw-cut grooves (6 mm wide, 4 mm deep) + a 0.30×0.02×0.25 m metal vise plate.
3. `Pegboard`: remove 3 `t.hatch` and `t.wear` from `paint_pegboard`; paint a crisp 0.05 m hole grid + frame trim; keep top tris ≤ 260.

## Region polish: ROOF/top — board-stack

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** `Sheet_A` (1.30×0.384×0.036, 112 tris), `Sheet_B` (1.20×0.324×0.036, 112 tris), `Sheet_Rim_A`/`Sheet_Rim_B` (48 tris each), top plank `Plank_6` (60 tris).
- **Wavy cause in this region:** `paint_plank` has 3 `t.hatch` + 3 `t.blobs` + `t.wear`; `paint_sheet` has 3 `t.hatch` + 4 `t.blobs` + `t.wear`. Hatch and blobs smear over the 1.56 m planks and sheets.
- **What is good:** stacked sheets with raised rim strips and layered planks; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Sheet_A`/`Sheet_B`: remove 3 `t.hatch`, 4 `t.blobs` and `t.wear` from `paint_sheet`; paint 3 crisp value bands + hard edge lines + small bolt dots ≤ 0.02 m.
2. `Sheet_A`/`Sheet_B`: add 4 raised corrugation ribs (0.03 m wide, 10 mm high) on each sheet top + a 0.04 m edge fold lip on the front edge.
3. `Plank_1..6`/`Loose_Board`: remove 3 `t.hatch`, 3 `t.blobs` and `t.wear` from `paint_plank`; paint 3 crisp value bands + hard grain lines ≤ 0.04 m + nail dots; keep top tris ≤ 620.

## Region polish: ROOF/top — wood-crate

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** `Lid_A`, `Lid_B`, `Lid_C` (0.24×0.036×0.65, 40 tris each), `Lid` (top frame), top rails `Rail_T`/`Rail_TF`/`Rail_TB`/`Rail_TL`/`Rail_TR`.
- **Wavy cause in this region:** `paint_lid` has 3 `t.hatch` + `t.wear`; `paint_toprail` has 2 `t.hatch` + `t.wear`. Hatch strokes smear across the 0.24 m lid boards and top rails.
- **What is good:** 3 separate lid boards with real gaps and a full top rail frame; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Lid_A`/`Lid_B`/`Lid_C`: remove 3 `t.hatch` and `t.wear` from `paint_lid`; paint 3 crisp value bands + hard plank lines + 6 nail dots ≤ 0.015 m.
2. `Lid_A`/`Lid_B`/`Lid_C`: deepen lid gaps to 8 mm wide × 6 mm deep grooves + add 2 iron hinge straps (0.05×0.01×0.50 m) across the lids + a 0.04 m raised rim lip (10 mm high) on the front top rail.
3. `Rail_T*`: remove 2 `t.hatch` and `t.wear` from `paint_toprail`; paint 3 crisp value bands; keep top tris ≤ 420.

## Region polish: ROOF/top — tarped-crate

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** `Tarp_Top` (0.964×0.10×0.77, 96 tris), `Tarp_Ridge` (0.24×0.12×0.77, 72 tris), `Tarp_Front` (1.00×0.40×0.03, 80 tris), `Tarp_Hem_F`.
- **Wavy cause in this region:** `paint_tarp_top` has 4 `t.hatch` + 1 `t.blobs` + `t.wear`; `paint_tarp_ridge` has 3 `t.hatch` + 1 `t.blobs` + `t.wear`; `paint_drape` has 3 `t.hatch` + 2 `t.blobs` + `t.wear`; `paint_hem` has 2 `t.hatch` + 1 `t.blobs` + `t.wear`.
- **What is good:** real raised `Tarp_Ridge` over the crate top, front drape and hem as separate parts; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Tarp_Top`/`Tarp_Ridge`: remove 4 `t.hatch`, 1 `t.blobs` and `t.wear` from `paint_tarp_top`, and 3 `t.hatch`, 1 `t.blobs` and `t.wear` from `paint_tarp_ridge`; paint 3 crisp value bands + hard fold lines + grommet dots ≤ 0.015 m.
2. `Tarp_Front`/`Tarp_Hem_F`: remove 3 `t.hatch`, 2 `t.blobs` and `t.wear` from `paint_drape`, and 2 `t.hatch`, 1 `t.blobs` and `t.wear` from `paint_hem`; add 2 more sag ridges (0.04 m wide, 12 mm high) + a 0.05 m raised hem lip.
3. Add 4 grommets (0.03 m dia, 8 mm high) at the tarp corners + 2 tie ropes (0.015 m dia); keep top tris ≤ 420.

## Region polish: ROOF/top — planter-box

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** `Soil` (0.74×0.06×0.44, 64 tris), `Shrub_Top` (0.14×0.10×0.14, 32 tris), lid rails `Lid_F`/`Lid_B` (0.70×0.04×0.06, 40 tris each).
- **Wavy cause in this region:** `paint_soil` has 3 `t.hatch` + 1 `t.blobs` + `t.wear`; `paint_lid` has 3 `t.hatch` + 1 `t.blobs` + `t.wear`. Hatch and blobs smear over the soil and lid rails.
- **What is good:** soil sits in a real recessed box with lid rails and 4 shrubs; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Soil`: remove 3 `t.hatch`, 1 `t.blobs` and `t.wear` from `paint_soil`; paint 3 crisp value bands + small pebble dots ≤ 0.02 m + hard rake lines.
2. `Soil`: add a raised soil mound (30 mm high, 0.60×0.30 m) + 2 drip holes (0.03 m dia, 10 mm recess) near the corners.
3. `Lid_F`/`Lid_B`: remove 3 `t.hatch`, 1 `t.blobs` and `t.wear` from `paint_lid`; paint 3 crisp value bands + hard plank lines; keep top tris ≤ 260.

## Region polish: ROOF/top — floodlight

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** `Mast_Cap` (0.10×0.06×0.10, 44 tris), `Lamp_Visor_L`/`Lamp_Visor_R` (0.24×0.04×0.12, 48 tris each), `Lamp_Case_L`/`Lamp_Case_R` (0.22×0.12×0.14, 56 tris each).
- **Wavy cause in this region:** `paint_tile` adds 2 `t.hatch` + 11 `t.blobs` + 14 `t.wear` to tiles; `cyl_bands` and `box_bands` each add 3 `t.hatch`. The mast cap and lamp visors get smeared tiles.
- **What is good:** real visor hoods over each lamp, separate lamp cases, mast cap and yoke; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Mast_Cap`/`Lamp_Visor_L`/`Lamp_Visor_R`: remove 2 `t.hatch`, 11 `t.blobs` and 14 `t.wear` from `paint_tile`, and 3 `t.hatch` from `cyl_bands`/`box_bands`; paint 3 crisp value bands + hard edge lines + 4 bolt dots ≤ 0.01 m.
2. `Lamp_Visor_L`/`Lamp_Visor_R`: add a 0.03 m rolled front lip (10 mm high) + 2 side ribs (0.02 m wide, 8 mm high) + 2 mounting bolts per visor.
3. `Mast_Cap`: add a 0.14×0.02×0.14 m rain cap plate over the mast + a 0.06 m collar ring below it; keep top tris ≤ 300.

## Region polish: ROOF/top — sandbag-stack

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** top bag layer `Bag_3_1..Bag_3_4` and `Bag_Tie`/`Bag_Tie_L`/`Bag_Tie_R` (12 bags total, `Bag_1_1..Bag_3_4`).
- **Wavy cause in this region:** `paint_bag` has 4 `t.hatch` + 3 `t.blobs` + `t.wear`. Hatch and blobs smear over every bag top.
- **What is good:** 3 staggered layers of separate bags with real tie knots; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Bag_1_1..Bag_3_4`: remove 4 `t.hatch`, 3 `t.blobs` and `t.wear` from `paint_bag`; paint 3 crisp burlap value bands + hard weave lines at 0.015 m pitch + stitch seam line.
2. `Bag_3_1..Bag_3_4`: add a 0.04 m raised top seam ridge along each bag (10 mm high) + 2 pinch creases (0.03 m wide, 8 mm deep).
3. `Bag_Tie*`: add 2 rope tails (0.10×0.02×0.02 m) per top bag + edge binding strips (0.03 m wide, 6 mm high) on the top layer; keep top tris ≤ 500.

## Region polish: ROOF/top — garden-plot

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region:** `Soil` (2.20×0.10×1.00, 120 tris) inside the plot boards.
- **Wavy cause in this region:** `paint_soil` has 3 `t.hatch` + 1 `t.blobs` + `t.wear`; `paint_board` has 3 `t.hatch` + 3 `t.blobs` + `t.wear`. The 2.2 m soil bed maps one tile, so hatch strokes read as waves.
- **What is good:** recessed soil bed with separate boards, stakes and plants; palette fits.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Soil`: remove 3 `t.hatch`, 1 `t.blobs` and `t.wear` from `paint_soil`; paint 3 crisp value bands + small pebble dots ≤ 0.02 m + hard row furrows at 0.25 m pitch.
2. `Soil`: add 4 raised row ridges (0.08 m wide, 25 mm high, 2.0 m long) + a 0.05 m raised bed lip around the soil edge.
3. Plot boards: remove 3 `t.hatch`, 3 `t.blobs` and `t.wear` from `paint_board`; paint 3 crisp value bands + hard plank lines + nail dots; keep top tris ≤ 340.

## Region polish: ROOF/top — raider-night

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region (hat/hood):** `Hood_Crown`, `Hood_Collar`, `Mask_Face`, `Mask_Strap_L`/`Mask_Strap_R`, `Head`.
- **Wavy cause in this region:** `hatch_over` has 2 `t.hatch`; `head_region` has 2 `t.hatch`; `mask_region` has 1 `t.hatch`. No blobs or wear. `hood_crown_region` and `hood_collar_region` are clean (0/0/0).
- **What is good:** hood crown, collar, mask and 2 straps are separate parts; hood tiles are clean.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Hood_Crown`/`Hood_Collar`: remove 2 `t.hatch` from `hatch_over`; paint 3 crisp value bands + hard seam lines + small knit dots ≤ 0.01 m.
2. `Mask_Face`: remove 1 `t.hatch` from `mask_region`; paint 2 crisp lens/goggle bands + hard strap line; keep the dark charcoal luma ≥ 40.
3. `Hood_Crown`/`Hood_Collar`: add a 0.025 m raised hood brim lip (10 mm thick) over the mask + 2 panel seam ridges (8 mm wide, 4 mm high); keep top tris ≤ 420.

## Region polish: ROOF/top — raider-night-b

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region (hat/hood):** `Hood_Crown`, `Hood_Collar`, `Mask_Face`, `Mask_Strap_L`/`Mask_Strap_R`, `Head`.
- **Wavy cause in this region:** `hatch_over` has 2 `t.hatch`; `head_region` has 2 `t.hatch`; `mask_region` has 1 `t.hatch`. No blobs or wear. `hood_crown_region`/`hood_collar_region` are clean (0/0/0).
- **What is good:** separate hood crown, collar, mask and straps; hood tiles are clean; pack roll and flashlight head are separate parts.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Hood_Crown`/`Hood_Collar`: remove 2 `t.hatch` from `hatch_over`; paint 3 crisp value bands + hard seam lines + small knit dots ≤ 0.01 m.
2. `Mask_Face`: remove 1 `t.hatch` from `mask_region`; paint 2 crisp lens/goggle bands + hard strap line; keep the dark charcoal luma ≥ 40.
3. `Hood_Crown`/`Hood_Collar`: add a 0.025 m raised hood brim lip (10 mm thick) + 2 panel seam ridges (8 mm wide, 4 mm high); keep top tris ≤ 440.

## Region polish: ROOF/top — raider-night-c

- **Date:** 2026-12-17. **Region:** ROOF / top only.
- **Top region (hat/hood):** `Hood_Crown`, `Hood_Collar`, `Mask_Face`, `Mask_Strap_L`/`Mask_Strap_R`, `Head`.
- **Wavy cause in this region:** `hatch_over` has 2 `t.hatch`; `head_region` has 2 `t.hatch`; `mask_region` has 1 `t.hatch`. No blobs or wear. `hood_crown_region`/`hood_collar_region` are clean (0/0/0).
- **What is good:** separate hood crown, collar, mask and straps; hood tiles are clean; rifle is separate parts.

**ROOF score: 5/10 FAIL.**

**Top 3 fixes (exact):**
1. `Hood_Crown`/`Hood_Collar`: remove 2 `t.hatch` from `hatch_over`; paint 3 crisp value bands + hard seam lines + small knit dots ≤ 0.01 m.
2. `Mask_Face`: remove 1 `t.hatch` from `mask_region`; paint 2 crisp lens/goggle bands + hard strap line; keep the dark charcoal luma ≥ 40.
3. `Hood_Crown`/`Hood_Collar`: add a 0.025 m raised hood brim lip (10 mm thick) + 2 panel seam ridges (8 mm wide, 4 mm high); keep top tris ≤ 440.

## Region polish: ROOF — sports-complex-the-diamond (9b7cca98) — PASS 8/10

- **Date:** 2026-12-17. **Region:** ROOF only. **Built head:** `9b7cca98b97510399a1e904c3a4634fc191c0837` ("sports-complex-the-diamond roof pass"). **GLB:** 1,029,012 B.
- **Hatch/blob/wear gone:** `paint_corrugated` (also `_corr_canopy`, `_corr_roof`) has 0 `t.hatch`, 0 `t.blobs`, 0 `t.wear`. It now paints 3 crisp value bands (light 0–0.34, mid 0.34–0.68, dark 0.68–1.0), hard seam lines, 3 fastener marks per seam and edge bands. The other tiles still use hatch (ground, dirt, etc.), but those are not ROOF.
- **Geometry in GLB (checked from `Diamond_Paint` vertices and `layout.py`):**
  - `Bleacher_Canopy`: 33 x-rings at 0.39 m pitch with 12 mm alternating rib height (`alt(-6.2, 6.2, 33, 0.012)`, 390 tris). Ridge cap box y 3.50–3.53, z -14.32..-14.08, 12 verts above y 3.505 in GLB. Gutters y 3.30–3.40 at z -16.06..-15.96 and -12.44..-12.34; fascia y 3.20–3.30.
  - `Dugout_L_Roof` / `Dugout_R_Roof`: 41 z-rings with 12 mm ribs (`alt(-1.5, 3.5, 41, 0.012)`, 388 tris each). Ridge cap y 2.60–2.63 at cx±0.12; gutters y 2.34–2.44 at cx±1.18..1.26; fascia y 2.26–2.34.
- **Overlap / wave:** no new visible overlap or coplanar faces. Canopy posts (top 3.30) sit 0.10 m inside the new roof underside (3.20); dugout posts (top 2.40) sit 0.14 m inside the new roof underside (2.26). These are hidden joins inside the closed roof solids, not z-fights. Paint tile is free of smears, so no wave source remains.
- **Gate checks (all PASS):** GLB 1,029,012 B < 1,536,000 B; paint tris 5,822 ≤ 6,000; ink tris 5,822; total 11,644 ≤ 20,000; draws 2 ≤ 3 (Diamond_Paint + Diamond_ink); materials 2; atlas 1024 px, min luma 41 ≥ 40, 0 px under 30; ink max displacement 0.0450 m = 45 mm ≤ 45 mm; `tools/check_model_spec.py` PASS 1/1.
- **Minor note (not a fail):** painted rib bands use 16 ribs (0.78 m pitch) while the geometry seams are at 0.39 m pitch; they do not line up 1:1. Downspouts and knee braces were not added.

**ROOF score: 8/10 PASS.**

## Region polish: ROOF — town-hall (dcc4e9b4) — 8/10 (gate fail: ink)

- **Date:** 2026-12-17. **Region:** ROOF only. **Built head:** `dcc4e9b4c08ef49afa10dd303926c304bb4f0520` (GLB 621,504 B; later walls build `e1caee4a` has the same roof geometry).
- **Clean tiles:** ROOF painters `paint_roof_flat`, `paint_portico_roof`, `paint_cornice` have 0 hatch, 0 blobs, 0 wear. They paint 3 value bands, crisp seam lines, fasteners and dentils. No wave source remains on the roof.
- **Geometry in GLB:** `Roof_Flat` has 33 x-rings over 19.2 m (0.6 m pitch) with 12 mm alternate ribs (`R_ROOF_FLAT`, y 8.188/8.200). Ridge cap box y 8.20–8.28 at z -0.14..0.14; 4 gutter lips y 7.96–8.06; 4 fascia strips y 7.64–7.96. `Portico_Roof` has ridge cap y 3.78–3.86 and gutter lip y 3.38–3.46. GLB shows the cap apex at y 8.28/8.31 and gutter verts at 8.06.
- **Overlap / wave:** no new visible overlap on the roof; trim sits on roof edges.
- **Gate checks:** GLB 621,504 B PASS (< 1.5 MB); paint 4,232 ≤ 6,000 PASS; total 8,464 ≤ 20,000 PASS; draws 2 PASS; atlas 1024 px, min luma 43, 0 px < 30 PASS; spec check PASS. **FAIL: ink max displacement 0.0750 m = 75 mm > 45 mm** (log: `maxdisp=0.0750 clamped=50`).
- **Top fix:** ink shell cap is `2.5 * INK_T` with `INK_T = 0.030` (`layout.py` line 42) → 75 mm. Set `INK_T = 0.018` to cap ink at 45 mm.

## Region polish: DOORS / WINDOWS — town-hall (dcc4e9b4) — 8/10 (gate fail: ink)

- **Date:** 2026-12-17. **Region:** DOORS and WINDOWS only. **Built head:** `dcc4e9b4c08ef49afa10dd303926c304bb4f0520` (GLB 621,504 B).
- **Clean tiles:** `paint_door_l`, `paint_door_r`, `paint_win_front`, `paint_win_side`, `paint_threshold` have 0 hatch, 0 blobs, 0 wear. They paint 3 value bands, crisp panels/muntins and edge lines. No wave source remains on doors or windows.
- **Geometry in GLB:** `Door_Leaf_L`/`Door_Leaf_R` prisms 1.28 × 2.7 × 0.14 at z -5.87 (-5.94..-5.80) with 18 bevel rings; casing jamb/head boxes z -6.02..-5.80, outer x ±1.42, head y 3.40..3.52; handles at -6.00..-5.94. Leaf front sits 80 mm behind casing front. `Win_Front_*` prisms 1.4 × 2.4 × 0.16 at z -5.88 (-5.96..-5.80) with jambs at cx±0.70..0.78, lintel y 5.80..5.94, sill y 3.28..3.40 at z -6.06..-5.80 → glass 60–100 mm behind casing. `Win_Side_*` prisms 0.16 × 2.0 × 1.2 at x ±9.88, casing to ±10.0 → glass 40 mm behind casing. GLB confirms casing z -6.04/-6.06 and frame z -5.96.
- **Overlap:** each door jamb box (x -1.42..-1.30) and head box (y 3.40..3.52) overlap in a 0.12 × 0.12 m corner, with coplanar front faces at z = -6.02. No other overlap. Assemblies sit proud of the wall face (0.20–0.26 m); `Body` has no recess cut.
- **Gate checks:** GLB 621,504 B PASS; paint 4,232 ≤ 6,000 PASS; total 8,464 ≤ 20,000 PASS; draws 2 PASS; atlas 1024 px, min luma 43, 0 px < 30 PASS; spec PASS. **FAIL: ink max displacement 75 mm > 45 mm** (`INK_T = 0.030`, cap = 2.5 × INK_T).
- **Top fixes (exact):**
  1. `Door_Leaf_L` / `Door_Leaf_R` head box: change x span from -1.42..0.00 and 0.00..1.42 to -1.30..0.00 and 0.00..1.30 so the head butts the jamb and does not overlap it (removes 0.12 × 0.12 m coplanar faces at z -6.02 on both doors).
  2. Ink: set `layout.py` `INK_T = 0.018` (cap 45 mm).
  3. Optional: cut a 0.06 m recess in `Body` front/side walls behind each casing, or accept 0.20–0.26 m applied casing.

**DOORS / WINDOWS score: 8/10 on region detail and clean paint; gate FAIL (ink).**

## Region polish: WALLS / TRIM — town-hall (e1caee4a) — 7/10 (gate fail: ink)

- **Date:** 2026-12-17. **Region:** WALLS and TRIM only. **Built head:** `e1caee4ae94df6de5e34fab39b8ddd32cfb6ea69` ("town-hall walls and trim pass build", GLB 642,484 B).
- **Clean tiles:** wall/trim painters `paint_body`, `paint_foundation`, `paint_belt`, `paint_cornice`, `paint_column`, `paint_step`, `paint_rear_stoop` have 0 hatch, 0 blobs, 0 wear. They paint 3 value bands, crisp brick courses/block joints/flutes and fasteners. Dirty tiles left are not walls: `paint_flagpole` and `paint_notice_board` (roof props), `paint_portico_floor` (ground), `paint_sandbags` (props).
- **Geometry in GLB:** corner boards 0.12 × 0.12 m at 4 corners, y 0.60–7.60, 16 mm proud (x 9.696..9.816; GLB shows both 9.800 wall and 9.816 board planes). Plinth band y 0.60–0.76 and eave band y 7.36–7.60, 16 mm proud (z 5.696..5.816; GLB confirms). Column bases/caps 0.36 × 0.36 × 0.16 at y 0.60–0.76 and 3.24–3.40 (GLB col verts x -2.88..-2.52, y 0.6/0.76/3.24/3.4).
- **Overlap:** at each of the 4 corners the corner board box overlaps the plinth box (0.12 × 0.16 m) and the eave box (0.12 × 0.24 m). Their outer faces share the planes x = ±9.816 and z = ±5.816 → 8 coplanar patches per face pair that can z-fight (shimmer at corners).
- **Gate checks:** GLB 642,484 B PASS; paint 4,472 ≤ 6,000 PASS; total 8,944 ≤ 20,000 PASS; draws 2 PASS; atlas 1024 px, min luma 43, 0 px < 30 PASS; spec PASS. **FAIL: ink max displacement 75 mm > 45 mm** (`maxdisp=0.0750 clamped=50`).
- **Top fixes (exact):**
  1. `_wall_extras` (`Body`): stop plinth and eave boxes at the corner boards — change x span -9.816..9.816 to -9.696..9.696 on front/back bands, and z span -5.696..5.696 unchanged on side bands; then bands butt the boards with no shared outer face.
  2. Ink: set `layout.py` `INK_T = 0.018` (cap 45 mm).
  3. Optional: widen corner boards from 0.12 m to 0.16 m so the 16 mm relief reads at game distance.

**WALLS / TRIM score: 7/10 (clean paint and real trim, but corner coplanar overlap; gate FAIL ink).**

## Queue check: survivor-camp ROOF — 65fff3de — 6/10 FAIL

- **Built head:** `65fff3deab0a70d1acfc0f4693c7cf64d4f671ba` (GLB 659,224 B). **Region:** ROOF/top only.
- **Gates PASS:** paint 3,748 ≤ 6,000; total 7,496 ≤ 20,000; draws 2 ≤ 3; GLB 659,224 B < 1.5 MB; atlas 1024 px, min luma 43, 0 px < 30; ink max 0.0450 m = 45 mm; spec PASS.
- **(a) Clean value bands: FAIL.** `paint_canvas` (used by `paint_tent_a` → `Tent_A`, `paint_tent_b` → `Tent_B`) still has 3 `t.hatch`, 5 `t.blobs` and 1 `t.wear`: dirty lines at patch blobs, bottom/top blobs, 3 hatch bands and `t.wear(light, 4, 1.4)`. Roof tiles `paint_tower_roof` and `paint_canopy` are clean (0/0/0).
- **(b) Seam lines: PASS.** Tower roof 5 seam lines per tile; canopy rib lines; canvas panel seams and stitching.
- **(c) Fasteners: PASS.** Tower roof 3 fastener pairs per seam; canopy fasteners; canvas stitch dashes.
- **(d) Raised geometry: PASS (partial).** `Tower_Roof` has 12 gable rings with 12 mm alternate ribs, ridge cap y 6.44–6.50 and 2 gutter/fascia lips y 5.72–5.80 (GLB apex 6.50). `Trader_Canopy` has 18 rings with 12 mm ribs, front/back fascia lips and ridge batten y 2.200–2.225. `Tent_A`/`Tent_B` have 15/13 gable rings with 50/40 mm fold ribs but no ridge cap or seam strips.
- **(e) Reads at phone size: FAIL.** The hatch and blob smears on the two big canvas tents still read as wavy canvas.
- **Top fixes:**
  1. `paint_canvas`: remove the 3 `t.hatch`, 5 `t.blobs` and `t.wear` calls (keep panel seams, hems, patch rectangles, fold lines).
  2. `Tent_A` / `Tent_B`: add raised ridge cap box (0.08 × 0.03 m along z at apex) and 4 raised seam strips 8 mm high per slope.

## Queue check: survivor-camp DOORS / WINDOWS — 65fff3de — 6/10 FAIL

- **Region:** DOORS and WINDOWS only. **Gates PASS** (same model: 659,224 B, 3,748 paint tris, 7,496 total, 2 draws, atlas min 43, ink 45 mm).
- **(a) Clean bands: PASS.** `paint_gate_leaf` and `paint_tower_cabin` are clean (0 hatch / 0 blobs / 0 wear); 3 value bands.
- **(b) Seam lines: PASS.** Gate plank seams (7 bays) + frame lines; cabin board seams and tarp patch lines.
- **(c) Fasteners: PASS.** Gate leaf fasteners and latch plate; cabin casing fasteners.
- **(d) Raised geometry: FAIL for Tower_Cabin.** `Gate_Leaf` has 60 extra tris: stiles x ±1.30..1.40, top/bottom rails y 1.70..1.80 / 0.10..0.20, latch plate (0.55..0.75, 0.86..1.04), all 15 mm proud of the shrunk leaf z -5.855..-5.745. `Tower_Cabin` casings exist (window sill 4.10..5.50 y 4.55..4.62, lintel y 5.18..5.25, jambs x 4.15..4.25 / 5.35..5.45 at z 2.90..2.97; door jambs z 3.75..3.83 / 4.27..4.35, lintel y 5.04..5.10, threshold y 4.35..4.41 at x 3.70..3.75), but there is no door leaf, no recess and no glass pane inside them: the opening is the flat cabin wall tile.
- **(e) Reads at phone size: PASS.**
- **Top fixes:**
  1. `Tower_Cabin`: add recessed window pane x 4.25..5.35, y 4.62..5.18 at z 2.96 (30 mm behind jambs) and a recessed door leaf z 3.83..4.27, y 4.41..5.04 at x 3.735 (5 mm inside the jamb base), or cut 40 mm recesses in the cabin box behind both casings.

## Queue check: survivor-camp WALLS / TRIM — 65fff3de — 6/10 FAIL

- **Region:** WALLS and TRIM only. **Gates PASS** (659,224 B, 3,748 paint tris, 7,496 total, 2 draws, atlas min 43, ink 45 mm).
- **(a) Clean bands: PASS.** `paint_scrap_wall` (`paint_wall_back`, `paint_wall_side`, `paint_wall_front`) and `paint_gate_post` are clean; 3 value bands.
- **(b) Seam lines: PASS.** 16 rib seams + board seams per wall tile; crisp trim lines.
- **(c) Fasteners: PASS.** Fastener marks on ribs and trim.
- **(d) Raised geometry: FAIL.** Corner boards, top cap rails (y 1.82–1.90), base rails (y 0.10–0.20) and trim strips are in `EXTRAS`, but `SHRINK` only trims the wall thickness: corner boards share coplanar faces with the wall box at the wall ends and at the top/bottom. GLB confirms: `Wall_Back` has verts at x ±7.0 for both wall and boards; board top/bottom y 0.10 and 1.90 equal the wall y 0.10/1.90. Coplanar strips: 0.31 × 1.80 m at each wall end (8 ends), plus 0.10 × 0.31 m at the 8 board tops. `Wall_L`/`Wall_R` same at z ±5.80; `Wall_Front_L`/`Wall_Front_R` same at x -6.90 / 6.90 and 1.50.
- **(e) Reads at phone size: PASS.**
- **Top fixes:**
  1. `layout.py` `SHRINK`: shrink the wall boxes in the end axis too so corner boards are 20 mm proud on all faces: `Wall_Back` x -0.04, `Wall_L` and `Wall_R` z -0.04, `Wall_Front_L` and `Wall_Front_R` x -0.04; also shorten wall height by 0.04 (y 1.80 → 1.76) so boards stand 20 mm proud at top and bottom, or set corner board y to 0.10..1.90 while wall y is 0.12..1.88.

## Queue check: survivor-camp GROUND — 65fff3de — 6/10 FAIL

- **Region:** GROUND and pad only. **Gates PASS** (659,224 B, 3,748 paint tris, 7,496 total, 2 draws, atlas min 43, ink 45 mm).
- **(a) Clean bands: PASS.** `paint_pad` is clean (0 hatch / 0 blobs / 0 wear); 3 value bands.
- **(b) Seam lines: PASS.** Crisp apron edges, tarp rectangle seams and 4 apron cross lines.
- **(c) Fasteners: PASS.** Fastener marks on tarp corners and edges.
- **(d) Raised geometry: FAIL.** `EXTRAS` for `Camp_Tarp_Ground` adds 4 edge curbs, a dirt tarp pad field x -5.8..5.8, z -5..5 and gate apron, all with top y = 0.10. The base prism (size y 0.10 at pos y 0.05) also has its top at y = 0.10. GLB shows 1,068 verts at y 0.10. The 11.6 × 10 m pad top is coplanar with the ground top, so it is not raised and will z-fight across the whole pad.
- **(e) Reads at phone size: PASS.**
- **Top fixes:**
  1. `layout.py` `Camp_Tarp_Ground` extras: set the pad field and gate apron boxes to y 0.10..0.12 (20 mm raised above the pad) instead of 0.04..0.10; keep curbs at y 0.00..0.12. Do not change the base prism.

## Queue check: town-hall GROUND — 88cb9ede — FAIL (gate + dirty tile)

- **Built head:** `88cb9ede1409f669f6dab1db11d7902b6047e5ea` (GLB 668,388 B). **Region:** GROUND and pad only.
- **Gates:** paint 4,640 ≤ 6,000 PASS; total 9,280 ≤ 20,000 PASS; draws 2 PASS; GLB 668,388 B PASS; atlas 1024 px, min luma 43, 0 px < 30 PASS; spec PASS. **FAIL: ink max 0.0750 m = 75 mm > 45 mm** (`layout.py` `INK_T = 0.030`, cap `2.5 * INK_T`). The requested `INK_T = 0.018` was not applied.
- **(a) FAIL:** `paint_portico_floor` still has 3 `t.blobs`, `t.hatch` and `t.wear` calls plus `grain_h` (the dirty tile is Portico_Floor). `paint_step` and `paint_rear_stoop` are clean.
- **(b)-(e) PASS:** slab joints, walkway slabs y 0–0.08, joint strips y 0.08–0.095, drain grate y 0.08–0.11, edge band y 0–0.07 and skirt line y 0.46–0.54 are real boxes in `_ground_extras` on `Foundation`; they read cleanly at phone size.
- **Top fixes:** 1. `layout.py` line 43: set `INK_T = 0.018`. 2. `paint_portico_floor`: remove the 3 `t.blobs`, 2 `t.hatch`, `t.wear` and `grain_h`; keep the 4×2 slab grid, joints and the two soft ells.

## Queue check: sports-complex-the-diamond DOORS / WINDOWS — 7ca9e6d8 — PASS 8/10

- **Built head:** `7ca9e6d8` (GLB 1,051,884 B). **Region:** DOORS and WINDOWS only (`Outfield_Gate`, the only door part).
- **Gates PASS:** paint 5,990 ≤ 6,000; total 11,980; draws 2; GLB 1,051,884 B; atlas min luma 40 with 0 px < 30; ink 0.0450 m = 45 mm; spec PASS 1/1.
- **(a) Clean bands PASS:** `paint_gate` has 0 hatch, 0 blobs, 0 wear; 4 clean value bands plus a deep edge band.
- **(b) Seam lines PASS:** frame rails/posts, double-leaf seam, vision panel edges and muntins.
- **(c) Fasteners PASS:** handle, lock and hinge marks.
- **(d) Raised geometry PASS:** `gate_extras` adds 16 raised boxes on `Outfield_Gate` with base leaf shrunk to z 19.56–19.64: frame z 19.60–19.70, center stile, pull handle z 19.64–19.72, lock, inset vision glass z 19.64–19.655, sill/lintel/jambs and 2 hinges. GLB confirms z levels 19.44–19.72 and the 496 extra verts.
- **(e) Reads at phone size PASS.** Minor: frame boxes share thin coplanar strips with leaf edges (0.04 m deep at x ±1.50, y 0.20/2.60); move frame z start to 19.64 or shrink leaf x/y by 0.02 to remove.
- **Score 8/10 PASS.**

## Queue check: country-church ROOF — f930cae2 — FAIL (score 6, gate + dirty cross)

- **Built head:** `f930cae2e4614e9ef1cb86978a9d94da84ca2dd0` (GLB 989,272 B). **Region:** ROOF/top only.
- **Gates:** paint 5,980 ≤ 6,000 PASS; total 11,960 PASS; draws 2 PASS; GLB 989,272 B PASS; atlas 1024, min luma 43, 0 px < 30 PASS. **FAIL: ink max 0.0750 m = 75 mm > 45 mm** (`maxdisp=0.0750 clamped=150`). Spec check FAIL: Done-when boxes use `- [x]` (must be `- [ ]`).
- **(a) FAIL:** `paint_cross` (`Steeple_Cross`) still has 4 `t.hatch` and 1 `t.wear`. `paint_roof`, `paint_clapboard`, `paint_belfry`, `paint_spire` are clean.
- **(b)-(e) PASS:** `R_NAVE`/`R_ROOF` rings give 12 mm raised laps/seams; ridge cap box y 8.60–8.68, x ±0.14, z -8..9 and 2 eave gutters x ±5.44..5.56, y 5.50–5.60, z -8..9 are in the GLB (apex verts at 8.68/8.75). Steeple belfry/spire clean.
- **Top fixes:** 1. `layout.py`: set `INK_T = 0.018`. 2. `paint_cross`: remove the 4 `t.hatch` and `t.wear` lines. 3. Spec Done-when: change `- [x]` to `- [ ]` on all 4 lines.

## Queue check: country-church DOORS / WINDOWS — f930cae2 — FAIL (score 4)

- **Gates:** paint/total/draws/GLB/atlas PASS; **FAIL ink 75 mm**; spec check FAIL (`Door_Leaf_L`, `Door_Leaf_R` fully inside `Nave_Body` AABB; Done-when boxes).
- **(a) Clean bands PASS:** `paint_door` and `paint_threshold` have 0 hatch, 0 blobs, 0 wear.
- **(b), (c) PASS:** pointed-arch leaf seams, panels, threshold joints; fastener marks present.
- **(d) FAIL — doors and frames are hidden inside the nave wall.** GLB: `Nave_Body` front wall plane is at z = -7.75/-7.74 (size 10.16 × 5 × 16.32 at z 0.42 → -7.74..8.58). `Door_Leaf_L`/`Door_Leaf_R` sit at z -7.64..-7.44, 0.10 m behind the wall face. Their `_doors_extras` frames are at z -7.70..-7.50, also behind the wall face. All are buried; the wall occludes them.
- **Top fixes:** 1. In `layout.py` PARTS move `Door_Leaf_L`/`Door_Leaf_R` z from -7.54 to -7.86 (front face -7.96, 0.22 m proud of wall) and `Door_Threshold` z to -7.86; or cut a real 0.25 m deep opening in `Nave_Body` x -1.28..1.28, y 0.60..3.50. 2. `_doors_extras`: move the 4 door-frame boxes to z -7.88..-7.72 so the frame is 0.13 m proud of the wall and the leaf sits 80 mm behind the frame front. 3. `INK_T = 0.018`; 4. spec Done-when `- [ ]` and re-check hidden-part rule.

## Queue check: country-church WALLS / TRIM — f930cae2 — FAIL (score 6)

- **Gates:** paint/total/draws/GLB/atlas PASS; **FAIL ink 75 mm**; spec check FAIL (same Done-when + hidden door issues).
- **(a)-(c) PASS:** `paint_nave`, `paint_clapboard`, `paint_belfry` clean (0/0/0); clapboard laps with 3 value bands, seam lines and fasteners. `paint_kudzu` is dirty (3 hatch, 2 blobs, 1 wear) but kudzu is landscape, not wall.
- **(d) FAIL — wall trim is buried/flush.** GLB: `Nave_Body` covers x ±5.08, z -7.74..8.58. `_walls_extras` front corner boards (-5.08..-4.92, z -7.58..-7.50) and sill band (z -7.62..-7.50) sit 0.12–0.16 m inside the front wall face. Rear corner boards (z 8.50..8.58) are flush inside the rear wall face z 8.58. No trim is proud of the wall.
- **(e) PASS:** clapboard wall reads clean at phone size.
- **Top fixes:** 1. `_walls_extras`: move front corner boards to z -7.90..-7.74 and sill band to z -7.88..-7.74; move rear corner boards to z 8.58..8.74. 2. `INK_T = 0.018`. 3. Optionally clean `paint_kudzu` for the ground/jungle region.

## Queue check: country-church GROUND — f930cae2 — FAIL (score 6)

- **Gates:** paint/total/draws/GLB/atlas PASS; **FAIL ink 75 mm**; spec check FAIL (Done-when boxes).
- **(a)-(c) PASS:** `paint_stone` (Steps_Lower, Steps_Upper, Steps_Landing) clean (0/0/0); 3 value bands, crisp step joints, fastener marks.
- **(d) FAIL — extras are flush or buried.** GLB shows step tops at 0.20/0.42/0.62. `_ground_extras` apron box on `Steps_Lower` is y 0.00–0.05, z -11.0..-10.6, inside the solid step block (y 0..0.20) → invisible. Nosing on `Steps_Upper` (y 0.36–0.42, z -10.22..-10.02) and on `Steps_Landing` (y 0.56–0.62, z -9.22..-9.02) have their top flush with the block top and their front flush with the block front → coplanar, no raised nosing.
- **(e) PASS:** steps read clean at phone size.
- **Top fixes:** 1. `_ground_extras`: move `Steps_Lower` apron to z -11.02..-10.60, y 0.20..0.22 (top 20 mm above step top) or make it a true slab in front of the step at y 0.00..0.06, z -11.30..-11.00. 2. Move `Steps_Upper` nosing to z -10.24..-10.02, y 0.42..0.45 (3 mm proud of the 0.42 top, 20 mm proud of the front) and `Steps_Landing` nosing to z -9.24..-9.02, y 0.62..0.65. 3. `INK_T = 0.018`.

## Queue check: farmhouse ROOF — 21271d1d — PASS 8/10

- **Built head:** `21271d1d59dc8e7839e61e5b968e53afa805f9f0` (GLB 688,036 B). **Region:** ROOF/top only.
- **Gates PASS:** paint 3,904 ≤ 6,000; total 7,808 ≤ 20,000; draws 2; GLB 688,036 B; atlas 1024, min luma 42, 0 px < 30; ink 0.0450 m = 45 mm; spec check PASS 1/1.
- **(a) Clean bands PASS:** `paint_roof`, `paint_porch_roof`, `paint_chimney` have 0 hatch, 0 blobs, 0 wear; 3 value bands.
- **(b) Seams PASS:** `R_ROOF` 32 rings with 40 mm alternate ribs; `R_PORCH_ROOF` 33 rings with 30 mm ribs; crisp seam lines and eave bands.
- **(c) Fasteners PASS.**
- **(d) Raised geometry PASS (main roof) with two flush extras:** `Roof` ridge cap y 8.36–8.50, x ±0.16, z -3.90..5.50 and 2 eave fascia lips x ±6.38..6.50, y 6.00–6.12, z -3.90..5.50 are real raised boxes in the GLB (top verts 8.46/8.50); eave lips reach 74 mm above the eave slope. `Porch_Roof` front/back fascia boxes (y 3.40–3.50, z -5.40..-5.26 and -3.34..-3.20) sit flush inside the porch roof ends (no protrusion). `Chimney` cap box (x 5.44..6.26, y 8.42–8.50, z 1.09..1.91) has its top flush with the chimney top y 8.50 (0.82 × 0.82 m coplanar face).
- **(e) Reads at phone size PASS.**
- **Minor fixes (not blocking):** 1. Move `Chimney` cap to y 8.50–8.60 so it stands 10 cm proud. 2. Move `Porch_Roof` fascia boxes to z -5.46..-5.40 and -3.20..-3.14 with y 3.34–3.48. 3. Ribs are 40 mm; the guideline is 8–20 mm — reduce inset to 0.012–0.020 if budget allows.

## Queue check: farmhouse DOORS / WINDOWS — d84a625a — FAIL (score 6)

- **Built head:** `d84a625a41d3368b371ef13b4400f28ab75b6eba` (GLB 704,700 B). **Region:** DOORS and WINDOWS only.
- **Gates PASS:** paint 4,096 ≤ 6,000; total 8,192 ≤ 20,000; draws 2; GLB 704,700 B; atlas 1024, min luma 42, 0 px < 30; ink 0.0450 m = 45 mm. **Spec check FAIL 0/1:** `Farmhouse_Win_Upper_R is fully inside Farmhouse_House_Body AABB`.
- **(a) FAIL:** `_shutter` is defined twice in `paint_atlas.py` — the clean version at line 587 and an old version at line 614 that wins. The old one still has 3 `t.blobs` and 1 `t.hatch` (lines ~637, 642), and it paints both shutters on every window. `paint_door`, `paint_win_lower`, `paint_win_upper`, `paint_win_side` themselves are clean (0/0/0).
- **(b), (c) PASS:** door panels/frame seams, window sash seams, handle and hinge marks.
- **(d) PASS:** `House_Body` extras give a real door frame (x 0.25..0.37 / 1.23..1.35, y 0.30..2.50, z -3.68..-3.40), window sills/lintels (y 1.30–1.40, 3.00–3.10, 4.00–4.10, 5.50–5.60, z -3.68..-3.40) and side-window sills (x ±5.96..6.20). GLB: wall face z -3.40; door/window fronts z -3.56 (160 mm proud of wall, 120 mm behind frame front); frame z -3.68.
- **(e) FAIL:** louvered shutters still carry blob/hatch smears.
- **Top fixes (exact):**
  1. `paint_atlas.py`: delete the duplicate old `_shutter` definition at line 614 (keep the clean one at line 587). This removes 3 `t.blobs` and 1 `t.hatch` from every window.
  2. Spec hidden-part fix: in `_doors_extras`, attach the door frame boxes to `"Door"` and the window sill/lintel boxes to each window part instead of `"House_Body"`. The body AABB then stays z -3.40..5.00 and windows at z -3.56..-3.40 are no longer inside it.

## Queue check round 2: town-hall ROOF / DOORS / WALLS / GROUND — 296f7001

- **Built head:** `296f7001` (GLB 667,624 B). **Gates for all 4 regions PASS:** paint 4,640 ≤ 6,000; total 9,280 ≤ 20,000; draws 2; GLB 667,624 B < 1.5 MB; atlas 1024, min luma 43, 0 px < 30; ink max 0.0450 m = 45 mm (`INK_T = 0.018`); spec PASS 1/1.

### ROOF — PASS 8/10
- Roof tiles `paint_roof_flat`, `paint_portico_roof`, `paint_cornice` clean (0 hatch / 0 blobs / 0 wear); 3 value bands, seam lines, fasteners. `Roof_Flat` ribs, ridge cap y 8.20–8.28, gutter lips y 7.96–8.06, fascia y 7.64–7.96 and `Portico_Roof` ridge cap/gutter still in GLB. Note: `paint_flagpole` and `paint_notice_board` (roof props) still carry hatch/blobs/wear — clean them if the roof props are judged with the roof.

### DOORS / WINDOWS — PASS 8/10
- `paint_door_l/r`, `paint_win_front`, `paint_win_side`, `paint_threshold` clean. Fix verified in GLB: `Door_Leaf_R` now spans x 0..1.28, outer jamb starts at x 1.30 → 0.02 m clearance, no overlap. Leaf front z -6.00 sits 20 mm behind casing front z -6.02. Front/side windows keep sills, lintels and jambs, glass 40–100 mm behind casings.

### WALLS / TRIM — PASS 8/10
- Wall/trim tiles `paint_body`, `paint_foundation`, `paint_belt`, `paint_cornice`, `paint_column`, `paint_step`, `paint_rear_stoop` clean. Fix verified in GLB: plinth and eave bands now end at x ±9.696 (front/back) and butt the corner boards (x 9.696..9.816, z 5.696..5.816) with no overlapping volume and no shared outer face. Column bases/caps remain.

### GROUND — FAIL 6/10 (round 3)
- Gate fixed (ink 45 mm). Geometry extras on `Foundation` (walkway slabs y 0–0.08, joint strips y 0.08–0.095, drain grate y 0.08–0.11, edge band y 0–0.07, skirt line y 0.46–0.54) are real and clean. **Still dirty:** `paint_portico_floor` has 3 `t.blobs`, `t.hatch` (plus `grain_h` blobs) and `t.wear`; `Portico_Floor` is the main portico paving surface.
- **Top fix:** in `paint_portico_floor` remove the 3 `t.blobs`, the 2 `t.hatch` (via `grain_h`), and `t.wear`; keep the 4×2 slab grid, joint lines, checker slabs and the two worn-path `t.ell` shapes.

## Queue check: farmhouse WALLS / TRIM — ad43cd5c — FAIL (score 6)

- **Built head:** `ad43cd5c` (GLB 704,692 B). **Region:** WALLS and TRIM only.
- **Gates PASS:** paint 4,216 ≤ 6,000; total 8,432 ≤ 20,000; draws 2; GLB 704,692 B; atlas 1024, min luma 42, 0 px < 30; ink 0.0450 m = 45 mm. **Spec check FAIL 0/1:** `Farmhouse_Win_Lower_L`, `Farmhouse_Win_Lower_R`, `Farmhouse_Win_Upper_L`, `Farmhouse_Win_Upper_R` are fully inside `Farmhouse_House_Body` AABB.
- **(a)-(c) PASS:** `paint_body`, `paint_foundation`, `paint_post`, `paint_rail` clean (0 hatch / 0 blobs / 0 wear); 3 value bands, 35 mm clapboard laps, seam lines, fasteners. `paint_kudzu` dirty is landscape, `_shutter` is doors.
- **(d) FAIL — the walls pass grew `House_Body` over its own trim and openings.** `House_Body` is now 12.16 × 5.7 × 8.76 at (0, 3.15, 0.70) → front face z = -3.68, sides x = ±6.08, rear z = 5.08. GLB confirms the front wall plane z = -3.68 spans x -6.08..6.08. The `_walls_extras` corner boards (x ±5.92..6.08, z -3.48..-3.40 front / 5.00..5.08 rear, y 0.60–6.00) and frieze bands (y 5.80–5.96, z -3.52..-3.40 / 5.00..5.08) now sit inside the body or flush with its faces: front corner boards are 0.20–0.28 m behind the front face; rear boards and all side faces are flush/coplanar with the body faces. Front `Door` and 4 front windows (z -3.56..-3.40) are also 0.12 m behind the wall face and hidden.
- **(e) PASS:** the clapboard wall tile reads cleanly at phone size.
- **Top fixes (exact):**
  1. `layout.py`: set `House_Body` size back from (12.16, 5.7, 8.76) to **(11.84, 5.7, 8.40)** and pos z from 0.70 to **0.80** (x ±5.92, z -3.40..5.00). Then corner boards (±5.92..6.08; z -3.48..-3.40 / 5.00..5.08) stand 0.16 m proud on all sides, frieze bands stand 0.12 m proud, door/window fronts z -3.56 are 0.16 m proud of the wall, and `_doors_extras` frames (z -3.68..-3.40) stand 0.28 m proud. This also clears the 4 hidden-part spec errors.

## Queue check: farmhouse GROUND — ad43cd5c — FAIL (score 6)

- **Region:** GROUND and pad only. **Gates PASS** (704,692 B, 4,216 paint tris, 8,432 total, 2 draws, atlas min 42, ink 45 mm). **Spec check FAIL** (same hidden-window issue from `House_Body` size).
- **(a)-(c) PASS:** `paint_foundation`, `paint_porch_deck`, `paint_steps` clean (0/0/0); 3 value bands, crisp deck board joints, fastener marks.
- **(d) FAIL — ground extras are flush or buried.** `Foundation` is 13 × 0.6 × 9.02 at (0, 0.3, 0.99) → front face z -3.52, top y 0.60. Its water-table band in `_ground_extras` (x ±6.50, y 0.50–0.60, z -3.52..-3.40) has its front flush with the foundation face z -3.52 and its top flush with y 0.60, and sits inside the foundation volume. `Porch_Deck` spans y 0..0.30, z -4.96..-3.40; its raised edge board (y 0.20–0.30, z -4.96..-4.86) is flush with deck front z -4.96 and deck top y 0.30. `Porch_Steps` spans x -0.9..2.5, y 0..0.15, z -5.50..-4.90; both side apron pads (x -0.90..-0.40 and 2.00..2.50, y 0.00–0.05, z -5.50..-4.90) are fully inside the step block (top 0.15) → invisible.
- **(e) PASS:** deck, steps and foundation read cleanly at phone size.
- **Top fixes (exact):**
  1. `Foundation` band: set to y 0.46–0.62, z -3.64..-3.52 (0.12 m proud of face, 0.02 m proud of top).
  2. `Porch_Deck` edge board: set to y 0.18–0.32, z -5.04..-4.96 (0.08 m proud of deck front, 0.02 m proud of deck top).
  3. `Porch_Steps` apron pads: move to z -5.62..-5.50 (in front of the step, 0.05 m thick on the ground) and x -1.20..-0.70 / 2.30..2.80, or lift their top to y 0.17 above the 0.15 step.
  4. Fix `House_Body` size to (11.84, 5.7, 8.40) at z 0.80 to clear the spec hidden-window error.

## Queue check round 2: country-church ROOF / DOORS / WALLS / GROUND — ffd59aeb — all PASS 8/10

- **Built head:** `ffd59aeb` (GLB 978,240 B). **Gates PASS for all 4 regions:** paint 5,980 ≤ 6,000; total 11,960 ≤ 20,000; draws 2; GLB 978,240 B; atlas 1024, min luma 43, 0 px < 30; ink 0.0450 m = 45 mm (`INK_T = 0.018`); Done-when boxes `- [ ]`.
- **Tiles:** all dirty tiles cleaned — `paint_cross` and `paint_kudzu` now 0 hatch / 0 blobs / 0 wear. Roof, doors, walls and ground tiles are clean with 3 value bands, seam lines and fasteners.
- **ROOF PASS 8/10:** 12 mm raised laps (`R_NAVE`/`R_ROOF`), ridge cap y 8.60–8.68 and 2 eave gutters x ±5.44..5.56, y 5.50–5.60 in GLB.
- **DOORS PASS 8/10:** `Door_Leaf_L/R` moved to z -7.86 (front -7.96, 0.22 m proud of wall face -7.74); `_doors_extras` frames now z -8.02..-7.74 (0.28 m proud; frame 60 mm in front of leaf front); threshold z -7.945. Window sills/lintels and jambs still proud.
- **WALLS PASS 8/10:** `_walls_extras` front corner boards and sill band now z -7.90..-7.74 (0.16 m proud), rear boards z 8.58..8.74.
- **GROUND PASS 8/10:** `Steps_Lower` tread pad y 0.20–0.22, `Steps_Upper` nosing y 0.42–0.45 z -10.24..-10.02, `Steps_Landing` nosing y 0.62–0.65 z -9.24..-9.02 — all raised and proud; GLB confirms y 0.22/0.45/0.65 and zmin -11.0.
- **Residual spec check FAIL (model-level AABB rule, not a visual defect):** `CountryChurch_Door_Leaf_L/R is fully inside CountryChurch_Nave_Body AABB` because the door-frame boxes are attached to `Nave_Body` and extend its AABB to z -8.02, enclosing the leaves (z -8.02..-7.76). Fix: move the 4 door-frame boxes from `Nave_Body` in `_doors_extras` onto `Door_Leaf_L` / `Door_Leaf_R` (two boxes each: outer jamb + half head + lintel); the body AABB returns to z -7.74..8.58 and the check passes.

## Queue check: town-hall GROUND round 3 — 26955788 — PASS 8/10

- **Gates PASS:** GLB 665,772 B; paint 4,640 ≤ 6,000; total 9,280 ≤ 20,000; draws 2; atlas 1024, min luma 43, 0 px < 30; ink 0.0450 m = 45 mm. Spec check 1/1 PASS.
- **Tiles:** `paint_portico_floor` now clean — 0 hatch, 0 blobs, 0 wear (was 3 blobs + hatch via `grain_h` + wear); 3 value bands, 4x2 slab grid, crisp joint lines. Dirty tiles left on non-ground props (`paint_flagpole`, `paint_notice_board`, `paint_sandbags`) do not affect ground.
- **Geometry:** portico floor bands + raised steps from earlier rounds unchanged and real; reads at iPhone size. **PASS 8/10.**

## Queue check: lake-the-shallows ROOF / DOORS / WALLS / GROUND — 556224c7 — 3 PASS, ground FAIL

- **Built head:** `556224c7` (GLB 947,264 B, 925.1 KB). **Gates PASS:** paint 5,242 ≤ 6,000; total 10,484 ≤ 20,000; draws 2; atlas 1024, min luma 43, 0 px < 30; ink 0.0450 m = 45 mm. 42 parts, 2 materials.
- **ROOF PASS 8/10:** `paint_tent_green`, `paint_tent_rust`, `paint_tarp` clean (no hatch/blobs/wear). `Tent_Green` ridge cap y 2.44–2.50, hem lips x ±, door casing boxes; `Tent_Rust` ridge cap y 2.14–2.20; `Tarp_Canopy` shrunk 0.04 m in y/z with front/back fascia lips and ridge batten proud — all real raised geometry in layout + GLB.
- **DOORS PASS 8/10:** tent door jambs/lintel/sill on `Tent_Green` and `Tent_Rust` stand in front of tent faces (z 0.64–0.76 / 1.24–1.36 vs tent front 0.64 / 1.24); `Supply_Crate` lid rim 4 sides + front latch proud; `paint_crate`, `paint_dock_lantern` clean.
- **WALLS PASS 8/10:** `Tarp_Post_1..4` cap + base cleat boxes, `Fence_Post_1..3` cap + cleat boxes, `Fence_Rail_Top/Low` end collars at x 0.30–0.44 and 6.36–6.50, rail shrunk 0.02 y/z; `paint_tarp_post`, `paint_fence_post`, `paint_fence_rail` clean.
- **GROUND FAIL 6/10 (round 1):** core ground tiles clean (`paint_ground`, `paint_water`, `paint_dock_deck`, `paint_dock_post`), raised extras real (shoreline curb y 0–0.30 z -0.96..-0.86; dock approach pad y 0.28–0.30; campfire pad y 0.28–0.30; water front lip y 0–0.20 z -6.96..-6.86, shore strip y 0.14–0.20, dock apron y 0.14–0.20; dock rim boards x -3.30..-3.22 / -0.78..-0.70, y 0.53–0.71). **FAIL on dirty shoreline/ground props:** helpers `_rock` (3 hatch, 3 blobs, 1 wear), `_reeds` (3, 2, 1), `_lily` (3, 3, 1) and painters `paint_rowboat_hull` (3, 2, 1), `paint_seat` (2, 2, 1), `paint_oar` (3, 2, 1), `paint_fire_ring` (3, 4, 1), `paint_fire_logs` (3, 2, 1), `paint_tripod` (4, 2, 1), `paint_pot` (3, 2, 1), `paint_bench` (3, 3, 1) add hatch, blobs and wear to rowboat, rocks, reeds, campfire, benches and lily pads. Exact fixes in job file.
- **Spec check FAIL:** spec Budget row says ink 5,225 / total 10,450; GLB has ink 5,242 / total 10,484. Update spec Budget line to ink 5,242, total 10,484.

## Queue check round 2: survivor-camp ROOF / DOORS / WALLS / GROUND — 60ea35da — 2 PASS, 2 FAIL

- **Built head:** `60ea35da` (GLB 685,720 B). **Gates PASS:** paint 3,988 ≤ 6,000; total 7,976 ≤ 20,000; draws 2; atlas 1024, min luma 43, 0 px < 30; ink 0.0450 m = 45 mm; spec 1/1 PASS.
- **ROOF PASS 8/10:** `paint_canvas` now clean (0 hatch / 0 blobs / 0 wear); `Tent_A`/`Tent_B` have ridge cap (y 1.87–1.90 / 1.67–1.70) and 8 raised seam strips per tent along z 0.4–3.6 / -3.8..-1.0; `Tower_Roof` ridge cap y 6.44–6.50 + 2 gutter/fascia lips; `Trader_Canopy` front/back fascia + ridge batten y 2.200–2.225.
- **DOORS PASS 8/10:** `Tower_Cabin` now has recessed door leaf (x 3.72–3.76, y 4.41–5.04, z 3.83–4.27) and recessed window pane (x 4.25–5.35, y 4.62–5.18, z 2.92–2.97) inside the casings (jamb x 3.70–3.75 proud of leaf 20 mm; sill/lintel z 2.90–2.97); `Gate_Leaf` frame/latch unchanged; `paint_gate_leaf` and `paint_tower_cabin` clean.
- **WALLS FAIL 6/10 (round 3):** geometry fixed — wall prisms trimmed 0.04 m end axis + height; corner boards x ±6.90..7.00 / z ±5.625..5.975 and y 0.10..1.90 stand 15–20 mm proud of wall faces; caps/base rails/trim strips proud; GLB y 0.10/1.90/1.88 families present; `paint_scrap_wall` + `paint_gate_post` clean. **Dirty tiles in stall trim:** `paint_trader_post` (2 hatch, 2 blobs, 1 wear → `Trader_Post_L/R`) and `paint_counter` (3, 2, 1 → `Trader_Counter`). Fix: clean both painters, keep 3 value bands, crisp seams and fasteners.
- **GROUND FAIL 6/10 (round 3):** geometry fixed — pad field and gate apron top y 0.12 raised 20 mm above ground base top 0.10 (GLB side rings end y 0.100); edge curbs y 0..0.12. **Dirty tiles on ground props:** `paint_tower_platform` (3, 3, 1 → `Tower_Platform`), `paint_fire_ring` (3, 4, 1 → `Campfire_Ring`), `paint_fire_logs` (3, 3, 1 → `Campfire_Logs`), `paint_stash` (5, 3, 1 → `Stash_Crate`). Fix: clean those 4 painters, keep 3 value bands, crisp seams and fasteners.

## Queue check round 2: farmhouse DOORS / WALLS / GROUND — 8c74cacd — 2 PASS, 1 FAIL

- **Built head:** `8c74cacd` (GLB 700,756 B). **Gates PASS:** paint 4,216 ≤ 6,000; total 8,432 ≤ 20,000; draws 2; atlas 1024, min luma 42, 0 px < 30; ink 0.0450 m = 45 mm; spec 1/1 PASS.
- **DOORS PASS 8/10:** duplicate `_shutter` removed (1 definition left); shutters clean. `House_Body` prism now (11.84, 5.4, 8.4) at z 0.80 → front face z -3.40, sides x ±5.92. Door front at z -3.56 (0.16 m proud), frames/lintels z -3.68..-3.40 (0.28 m proud); window frames z -3.56/proud with sills/lintels z -3.68..-3.40; side window frames x ±5.96..±6.20 proud; spec hidden-part errors cleared.
- **WALLS FAIL 6/10 (round 3):** geometry fixed — front corner boards x ±5.92..6.08, z -3.48..-3.40 stand 0.16 m proud at sides and 0.08 m at front; frieze bands y 5.80–5.96, z -3.52..-3.40 stand 0.12 m proud; rear boards z 5.00–5.08; GLB shows z -3.68/-3.56/-3.4 levels. **Dirty tile:** `paint_kudzu` (3 hatch, 4 blobs, 1 wear) on `Kudzu` (wall vine). Fix: remove hatch/blobs/wear from `paint_kudzu`, keep 3 value bands, leaf seams and fasteners.
- **GROUND PASS 8/10:** `Foundation` band y 0.46–0.62, z -3.64..-3.52 (0.12 m proud of foundation face -3.52, 20 mm above top 0.60); `Porch_Deck` edge board y 0.18–0.32, z -5.04..-4.96 (80 mm proud, 20 mm above top 0.30); `Porch_Steps` apron pads y 0.15–0.17, z -5.50..-5.30, x -0.40..0.10 / 1.50..2.00 raised 20 mm on step top; all present in GLB (z -3.64 y 0.46/0.62, z -5.04 y 0.18/0.32, y 0.17). Ground tiles clean.

## Queue check round 3: survivor-camp WALLS / GROUND — 0b1fed51 — walls PASS, ground BLOCKED (3 fails)

- **Built head:** `0b1fed51` (GLB 681,576 B, 665.6 KB). **Gates PASS:** paint 3,988 ≤ 6,000; total 7,976 ≤ 20,000; draws 2; atlas 1024, min luma 41, 0 px < 30; ink 0.0450 m = 45 mm; spec 1/1 PASS.
- **WALLS PASS 8/10:** `paint_trader_post` and `paint_counter` are clean now (0 hatch/blobs/wear in built `paint_atlas.py`); `paint_scrap_wall` and `paint_gate_post` clean. Geometry from round 2 remains: wall prisms trimmed 0.04 m, corner boards/caps/base rails 15–20 mm proud. All wall/stall-trim tiles clean.
- **GROUND BLOCKED (3rd fail, round 3):** **FAIL 6/10 again — fix did not reach the built code.** Commit `c0b45a8` only added `models/fixpass/survivor-camp/apply14_ground_r3.py`; build `0b1fed51` applied only the walls paint change (`paint_atlas.py` ±43 lines). Built `paint_atlas.py` still has the dirty painters: `paint_tower_platform` (lines 540–547: 3 `blobs`, 3 `hatch`, 1 `wear`), `paint_fire_ring` (lines 806–807, 827–833: 4 blobs, 3 hatch, 1 wear), `paint_fire_logs` (lines 869–880: 3 blobs, 3 hatch, 1 wear), `paint_stash` (lines 918, 949, 966: 5 hatch, 3 blobs, 1 wear). Built atlas still shows hatch/blob/wear on `Tower_Platform`, `Campfire_Ring`, `Campfire_Logs`, `Stash_Crate`.
- **Ground geometry is fixed** (pad/apron top y 0.12 above ground base 0.10; curbs y 0..0.12). Only the 4 dirty tiles block PASS. **BLOCKED reason:** 3 fails, and the round-3 fix script was never applied to `models/survivor-camp/build/paint_atlas.py` before the build. To unblock: apply the 4 clean painter replacements directly in `paint_atlas.py` (remove all `t.hatch`/`t.blobs`/`t.wear` in `paint_tower_platform`, `paint_fire_ring`, `paint_fire_logs`, `paint_stash`; keep 3 value bands, crisp seams and fasteners), rebuild, and mark BUILT.

## Queue check: beacon-tower ROOF / DOORS / WALLS / GROUND — a3b604cf — 1 PASS, 3 FAIL

- **Built head:** `a3b604cf` (GLB 711,524 B, 694.8 KB). **Gates PASS:** paint 4,108 ≤ 6,000; total 8,216 ≤ 20,000; draws 2; atlas 1024, min luma 43, 0 px < 30; ink 0.0450 m = 45 mm; spec 1/1 PASS.
- **ROOF FAIL 6/10 (round 2):** `paint_tarp` clean and `Tarp_Canopy` geometry real: canopy top y 4.30, hem lips y 4.30–4.315, 4 seam strips y 4.30–4.312 (GLB confirms y 4.312/4.315); `paint_top_light` clean. **Dirty top-prop tiles:** `paint_mast` (2 hatch, 1 wear), `paint_dish` (2, 1), `paint_yagi` (4, 1 → 4 Yagi parts), `paint_arm` (2, 1 → `Floodlight_Arm`), `paint_head` (3, 1 → `Floodlight_Head`), `paint_solar` (2, 1 → `Solar_Panel`), `paint_flag` (2, 1 → `Flag`). Fix: remove all `t.hatch` and `t.wear` from those 7 painters; keep 3 value bands, crisp seams and fasteners.
- **DOORS PASS 8/10:** `Generator` service door (x 1.15–1.18: posts, rails, recessed leaf x 1.15–1.16, handle) and `Battery_Bank` cabinet door (z 1.36–1.40: posts, rails, recessed leaf 1.385–1.40, handle) are real raised/recessed boxes; GLB confirms x 1.15/1.16/1.165/1.17/1.18 and z 1.33/1.36/1.37/1.385/1.4; `paint_generator`, `paint_battery` clean.
- **WALLS FAIL 6/10 (round 1):** tiles clean (`paint_leg`, `paint_brace`, `paint_deck`, `paint_post`, `paint_rail`, `paint_ladder_rail`, `paint_rung`). **Geometry misses:** (1) leg base/cap collars are x/z ±0.13 around `Leg_FL/FR/BL/BR` whose size is 0.26 → flush with leg faces (no step); make collars ±0.15 (0.30 wide, 20 mm proud each side). (2) `Brace_Front/Back/Left/Right` rail band z -1.26..-1.14 equals brace depth (brace z -1.26..-1.14) → coplanar front/back; make front rail z -1.30..-1.24, back z 1.24..1.30, left x -1.30..-1.24, right x 1.24..1.30. (3) `Deck` fascia boxes (y 3.05–3.15, z ±1.40..±1.42) are inside deck volume (deck y 3.05–3.25, x/z ±1.42) and flush at z ±1.42; move fascia to y 3.07–3.17 and z ±1.42..±1.46 / x ±1.42..±1.46 (40 mm proud). `Rail_Post` caps y 4.25–4.29 are fine.
- **GROUND FAIL 6/10 (round 1):** tiles clean (`paint_footing`, `paint_solar_foot`, `paint_fuel_can`). **Geometry misses:** (1) footing anchor plates y 0.25–0.28 sit inside/flush with footing top 0.28 (footing 0.28 tall at y 0.14) → set plate y 0.28–0.32. (2) `Solar_Foot` mount rails y 0.15–0.19 are buried/flush in solar foot top 0.19 (foot 0.19 tall at y 0.095) → set rail y 0.19–0.23. (3) `Fuel_Can` skids y 0–0.04, z -1.63..-1.57 / -1.43..-1.37 lie inside can footprint (can z -1.65..-1.35, y 0..0.55) → move to z -1.69..-1.65 and -1.35..-1.31 (or z -1.67..-1.63 / -1.37..-1.33) so skids stand proud of can faces; x 1.13–1.57.

## Queue check: redrock-fuel ROOF / DOORS — e6be0085 — both FAIL 6/10

- **Built head:** `e6be0085` (GLB 718,800 B, 702.0 KB). **Gates PASS:** paint 4,556 ≤ 6,000; total 9,112 ≤ 20,000; draws 2; atlas 1024, min luma 42, 0 px < 30; ink max 0.0420 m = 42 mm; spec 1/1 PASS. Only roof and doors are BUILT.
- **ROOF FAIL 6/10 (round 2):** roof tiles clean (`paint_canopy`, `paint_fascia`, `paint_canopy_cap`, `paint_roof` — no hatch/blobs/wear). **Raised geometry misses:** (1) `Canopy_Fascia` (18.4×0.65×11.52 at y 5.175 → y 4.85–5.50, z ±5.76): drip-lip boxes y 4.85–4.93, z ±5.70..±5.76 are inside the fascia and only share its outer faces (flush, no step). Move lips to z ±5.76..±5.82 (and y 4.87–4.97). (2) `Canopy_Cap` (18.2×0.1×11.32 at y 5.55 → y 5.50–5.60, z ±5.66): edge-trim boxes y 5.52–5.60, z ±5.60..±5.66 are flush with cap top 5.60 and side 5.66. Move trim to z ±5.66..±5.72 and y 5.54–5.64. (3) `Kiosk_Roof` (5.6×0.56×4.72 at y 3.28 → y 3.00–3.56, x 6.2–11.8, z ±2.36): ridge cap y 3.50–3.56 sits under the ridge top 3.56 (flush); eave fascia y 3.00–3.10, z ±2.30..±2.36 is inside the roof and flush with gable face 2.36. Set ridge cap to y 3.54–3.62, x 8.92–9.08, z ±2.38; set eave fascia to z ±2.36..±2.42, y 3.00–3.10.
- **DOORS FAIL 6/10 (round 2):** door geometry is real: `Kiosk_DoorHead` y 2.30–2.44, z -2.20..-2.00; `Kiosk_DoorThreshold` y 0.20–0.30, z -2.24..-2.00; `Kiosk_DoorLeaf` beveled z -2.14..-2.00; `Kiosk_WinGlass` z -2.14..-2.00; `Kiosk_SideWin` x 6.36–6.50. **Dirty tiles (hatch/blobs/wear):** `paint_door` (4 hatch, 4 blobs, 1 wear → `Kiosk_DoorLeaf`), `paint_win_front` (5, 2, 1 → `Kiosk_WinGlass`), `paint_win_side` (4, 3, 1 → `Kiosk_SideWin`), `paint_doorhead` (3, 2, 1 → `Kiosk_DoorHead`), `paint_threshold` (3, 2, 1 → `Kiosk_DoorThreshold`). Fix: remove all `t.hatch`/`t.blobs`/`t.wear` from those 5 painters; keep 3 value bands, crisp seams and fasteners.

## Queue check round 4: farmhouse DOORS / WALLS — 13e7d88d — both PASS 8/10

- **Built head:** `13e7d88d` (GLB 690,816 B, 674.6 KB). **Gates PASS:** paint 4,216 ≤ 6,000; total 8,432 ≤ 20,000; draws 2; atlas 1024, min luma 42, 0 px < 30; ink 0.0450 m = 45 mm; spec 1/1 PASS. **All tiles clean** (0 hatch/blobs/wear; `paint_kudzu` cleaned).
- **DOORS PASS 8/10:** `Door` leaf prism x 0.37–1.23, y 0.38–2.38, z -3.56..-3.40 sits 0.16 m proud of wall face -3.40; frame stiles/lintel/sill on `Door` are z -3.68..-3.40 (0.28 m proud of wall), so the leaf is recessed 0.12 m behind the frame front. Front windows: frames/sills z -3.68..-3.40, frames proud; `Win_Side_L/R` prism x ±5.98..±6.18 with rails x ±5.96..±6.20 (20 mm proud, 20 mm wider than window, GLB x -6.20/-6.18/-6.15/-6.01/-5.98/-5.96); shutters single definition, clean. GLB front z -3.68/-3.56/-3.4 confirms.
- **WALLS PASS 8/10:** `House_Body` prism front face z -3.40; corner boards x ±5.92..±6.08, z -3.48..-3.40 (0.16 m proud at sides, 0.08 m at front); frieze bands now x -5.92..5.92 butt against corner boards (GLB frieze ends ±5.92, no coplanar overhang), y 5.80–5.96, z -3.52..-3.40; rear boards z 5.00–5.08. `paint_kudzu` clean now.

## Queue check round 2: beacon-tower ROOF — 8602a71 (branch head; queue named missing c54d8d06) — PASS 8/10

- **Built head:** origin/model/beacon-tower is now `8602a71` ("round 2 roof, walls and ground fixes build", GLB 697,464 B, 681.1 KB); `c54d8d06` is no longer in history. **Gates PASS:** paint 4,108 ≤ 6,000; total 8,216 ≤ 20,000; draws 2; atlas 1024, min luma 41, 0 px < 30; ink 0.0450 m = 45 mm; spec 1/1 PASS.
- **All tiles clean:** dirty-tile scan finds 0 hatch / 0 blobs / 0 wear in every painter — `paint_mast`, `paint_dish`, `paint_yagi`, `paint_arm`, `paint_head`, `paint_solar`, `paint_flag`, `paint_tarp` and `paint_top_light` all clean.
- **Geometry:** `Tarp_Canopy` top y 4.30 with raised hem lips y 4.30–4.315 and 4 seam strips y 4.30–4.312 unchanged. **ROOF PASS 8/10.**
- Note: same build `8602a71` also contains walls round 2 (`4ddb918`: collars ±0.15, brace rails ±1.24..1.30, deck fascia ±1.42..1.46) and ground round 2 (`dc7f359`: anchor plates y 0.28–0.32, solar rails y 0.19–0.23, skids z -1.69..-1.65 / -1.35..-1.31); their queue files were still FAIL at old `a3b604cf` when roof was checked.

## Queue check round 2: beacon-tower WALLS / GROUND — 8602a71 — both PASS 8/10

- **Built head:** `8602a71` (GLB 697,464 B). **Gates PASS:** paint 4,108; total 8,216; draws 2; atlas min 41, 0 px < 30; ink 45 mm; spec 1/1 PASS. All tiles clean.
- **WALLS PASS 8/10:** leg base/cap collars now ±0.15 (0.30 wide vs 0.26 leg; GLB x 1.05/1.35 at y 0.25–0.35 confirms 20 mm proud each side); brace rails moved to z -1.30..-1.24 / 1.24..1.30 and x -1.30..-1.24 / 1.24..1.30 (GLB z -1.30 present; 40 mm proud of brace face ±1.26, no coplanar front); `Deck` fascia now y 3.07–3.17, z ±1.42..±1.46 and x ±1.42..±1.46 (GLB z 1.46 and x 1.46 confirm 40 mm proud of deck edge ±1.42); `Rail_Post` caps y 4.25–4.29 remain.
- **GROUND PASS 8/10:** footing anchor plates now y 0.28–0.32 (GLB y 0.32 on all footings; 40 mm above footing top 0.28); `Solar_Foot` mount rails y 0.19–0.23 (GLB y 0.23; 40 mm above foot top 0.19); `Fuel_Can` skids moved to z -1.69..-1.65 and -1.35..-1.31 (GLB z -1.69/-1.31; 40 mm proud outside can faces z -1.65/-1.35), x 1.13–1.57, y 0–0.04.

## Queue check round 3 retry: survivor-camp GROUND — d2c1bf3e — PASS 8/10 (unblocked)

- **Built head:** `d2c1bf3e` ("ground round 3 clean paint build"; GLB 671,920 B, 656.2 KB). **Gates PASS:** paint 3,988 ≤ 6,000; total 7,976 ≤ 20,000; draws 2; atlas 1024, min luma 41, 0 px < 30; ink 0.0450 m = 45 mm; spec 1/1 PASS.
- **Tiles:** dirty-tile scan finds 0 hatch / 0 blobs / 0 wear in every painter — `paint_tower_platform`, `paint_fire_ring`, `paint_fire_logs`, `paint_stash` are clean now (dc0a669 applied clean paint to the built atlas). 3 value bands, crisp seams and fasteners kept.
- **Geometry:** unchanged from round 2 and real: pad field and gate apron top y 0.12 raised 20 mm above ground base top 0.10; edge curbs y 0..0.12. **GROUND PASS 8/10** — BLOCKED cleared.

## Queue check: redrock-fuel ROOF r2 / DOORS / WALLS / GROUND — 0bcaa07c — all PASS 8/10

- **Built head:** `0bcaa07c` (GLB 754,784 B, 737.1 KB). **Gates PASS:** paint 5,168 ≤ 6,000; total 10,336 ≤ 20,000; draws 2; atlas 1024, min luma 42, 0 px < 30; ink max 0.0420 m = 42 mm; spec 1/1 PASS. **All tiles clean** (0 hatch/blobs/wear in every painter).
- **ROOF PASS 8/10 (round 2):** `Canopy_Fascia` drip lips now y 4.87–4.97, z ±5.76..±5.82 (60 mm proud beyond fascia ±5.76); `Canopy_Cap` edge trim z ±5.66..±5.72 (60 mm proud beyond cap edge, top flush 5.60); `Kiosk_Roof` ridge cap y 3.54–3.62, x 8.92–9.08, z ±2.38 (60 mm above ridge 3.56) and eave fascia z ±2.36..±2.42 (60 mm proud of gable face ±2.36).
- **DOORS PASS 8/10 (round 1):** all 5 tiles clean (`paint_door`, `paint_win_front`, `paint_win_side`, `paint_doorhead`, `paint_threshold`). Hardware is real: `Kiosk_DoorLeaf` handle 10.28–10.36, y 1.15–1.25, z -2.17..-2.14 (30 mm proud of leaf front -2.14) + 2 hinges z -2.16..-2.14; `Kiosk_DoorThreshold` side nosings x 9.45–9.55 / 10.45–10.55, y 0.30–0.33 (30 mm above threshold top 0.30); `Kiosk_DoorHead` end brackets x 9.40–9.48 / 10.52–10.60, z -2.23..-2.20 (30 mm proud of head front -2.20); `Kiosk_WinGlass` sill/lintel x 7.15–8.85, y 1.15–1.20 / 2.40–2.45, z -2.17..-2.00 (30 mm proud, 50 mm wider); `Kiosk_SideWin` rails x 6.33–6.36, y 1.15–1.20 / 2.40–2.45, z -1.25..0.05 (30 mm proud, 50 mm wider).
- **WALLS PASS 8/10 (round 1):** tiles clean. Real trim: `Kiosk_Body` 4 corner boards 6.44–6.56 / 11.44–11.56 × z -2.06..-1.94 / 1.94–2.06, y 0.20–3.00 (60 mm proud on both faces); `Column_*` base/cap collars ±0.19 (30 mm proud each side, y 0.20–0.32 / 4.63–4.75); `Pump_*` caps ±0.37 × ±0.27, y 2.34–2.42 (20 mm proud, 80 mm above pump top); `Pylon_Pole` base collar ±0.19 (40 mm proud); `Pylon_Sign` 4 corner caps x -11.82..-11.70 / -10.30..-10.18, y 3.20–3.32 / 4.68–4.80, z -7.12..-6.88 (20 mm proud all faces).
- **GROUND PASS 8/10 (round 1):** tiles clean. Real extras: `Apron` joint strips x ±(-6/0/6) ±0.06 and z ±2.67 ±0.06, y 0.20–0.24 (40 mm above apron top 0.20); `Island_0/1` end kerbs x ±0.36, y 0.44–0.50, z ±1.38..±1.50 (60 mm above island top 0.44); `Sandbags_A/B` straps y 0.70–0.74 (40 mm above sandbag top 0.70); `FillCaps` edge lips x ±1.32..±1.40, y 0.32–0.38 (60 mm above fillcap top 0.32).

## Queue check: bridge-broken-span ROOF (top parts) — 51d2fc42 — PASS 8/10

- **Built head:** `51d2fc42` (GLB 712,224 B, 695.5 KB). **Gates PASS:** paint 4,354 ≤ 6,000; total 8,708 ≤ 20,000; draws 2; GLB 712,224 B < 1.5 MB; atlas 1024, min luma 40 (floor met), 0 px < 30 (no near-black); ink maxdisp 0.0450 m = 45 mm; spec 1/1 PASS.
- **Region:** top parts only — `Guardrail_Front_Rail`, `Guardrail_Front_Post_1..5`, `Guardrail_Back_Rail`, `Guardrail_Back_Post_1..4`, `Twisted_Guardrail`, `Barricade_Approach`, `Barricade_Collapse`, `Kudzu_Bank_L/R`, `Kudzu_Deck`.
- **(a) Clean value bands PASS:** all roof tiles clean — 0 hatch / 0 blobs / 0 wear in `paint_post`, `paint_rail`, `paint_twisted`, `paint_barricade`, `paint_kudzu`; each uses `bands3` (3 value bands).
- **(b) Seam lines PASS:** post 3 horizontal band seams + base seam; rail steel band lines + 5 vertical post joints; twisted 4 bent seam lines; barricade 4 stripe bands (8 seams) + blank sign panel border on Collapse; kudzu 3 vine lines + leaf outlines.
- **(c) Fastener marks PASS:** rivets on every tile — post 4, rail 3, twisted 3, barricade 6, kudzu 6.
- **(d) Raised geometry PASS:** guardrails are real beams above deck top 7.6 (rail y 7.825–8.175, front z -3.65..-3.45; back z 3.45..3.65); posts y 7.6–8.4 stand 0.225 m above rail top and 0.01 m proud of rail front; `Twisted_Guardrail` x 3.8–6.8 bends across collapse edge; barricades y 7.6–8.6 on deck; `Kudzu_Deck` y 7.6–8.5; `Kudzu_Bank_L/R` on banks. Minor: posts are plain 0.16 m prisms (no modeled bolt heads or cap plates).
- **(e) Reads at iPhone size PASS:** rust/steel/cream stripes and bent rail read clearly. **ROOF PASS 8/10.**

## Queue check: bridge-broken-span DOORS (openings, frames, hardware, broken edges) — 51d2fc42 — PASS 8/10

- **Built head:** `51d2fc42` (GLB 712,224 B). **Gates PASS:** paint 4,354; total 8,708; draws 2; GLB 712,224 B; atlas 1024 min luma 40, 0 px < 30; ink 45 mm; spec PASS.
- **Region:** `East_Stub`, `Fallen_Chunk`, `Rubble_A`, `Rubble_B`, `Deck_Rubble` (bridge has no doors: broken deck ends, fallen chunk and rubble at the gap act as the openings/frames; sign panel on `Barricade_Collapse` was scored in ROOF).
- **(a) Clean value bands PASS:** `paint_stub`, `paint_chunk`, `paint_rubble` use `bands3`; 0 hatch / 0 blobs / 0 wear.
- **(b) Seam lines PASS:** stub 3 horizontal seams + centre-line band + 5 rebar marks; chunk 4 outlined blocks + moss strip seam; rubble 3 band seams + staggered block joints.
- **(c) Fastener marks PASS:** rivets on each tile (stub 6, chunk 6, rubble 6); rebar painted near edges.
- **(d) Raised geometry PASS:** East_Stub x 7.7–12.0, y 7.0–7.6 sits on Abutment_East and matches deck top 7.6; Fallen_Chunk y 0.2–0.8 (0.5 above creek top 0.3); Rubble_A y 0.2–1.1; Rubble_B y 0.2–0.9; Deck_Rubble y 7.6–8.0 added 0.4 m proud on the deck at the break. Minor: Deck_Rubble (x 4.9–6.7, z 0.9–3.5) meets Twisted_Guardrail (x 5.1–6.8, z 2.95–3.85) at the buried rail end; reads as rail fixed in debris. Rebar is paint only.
- **(e) Reads at iPhone size PASS:** broken concrete blocks, rust rebar, moss and stub gap read clearly. **DOORS PASS 8/10.**

## Queue check: bridge-broken-span WALLS (structure, posts, caps) — 51d2fc42 — PASS 8/10

- **Built head:** `51d2fc42` (GLB 712,224 B). **Gates PASS:** paint 4,354; total 8,708; draws 2; GLB 712,224 B; atlas 1024 min luma 40, 0 px < 30; ink 45 mm; spec PASS.
- **Region:** `Deck`, `Pier`, `Pier_Cap`, `Abutment_West`, `Abutment_East` (bridge walls = structural deck, pier, pier cap and abutments).
- **(a) Clean value bands PASS:** `paint_deck`, `paint_pier`, `paint_cap`, `paint_abutment` all use `bands3`; 0 hatch / 0 blobs / 0 wear.
- **(b) Seam lines PASS:** deck 4 horizontal seams + centre-line band + 5 rebar marks; pier and abutments 6 block courses with staggered joints + moss base band; cap 3 horizontal + 3 vertical joints.
- **(c) Fastener marks PASS:** rivets on each tile (deck 6, pier 3, cap 6, abutment 3); rebar painted on deck edge. Minor: rivets on bare concrete read as form-tie marks only.
- **(d) Raised geometry PASS:** Deck raised in build to y 7.0–7.65 (top 0.05 above `East_Stub` top 7.6); `Pier_Cap` y 6.6–7.0, 0.6 m wider (x 0.7–3.3) and deeper (z -2.4..2.4) than `Pier` shaft x 1.3–2.7, z -1.2..1.2 — real raised cap under deck; `Abutment_West` x -12..-8 and `Abutment_East` x 9..12, y 0–7.0 carry deck and stub; `Pier` y 0–7.0 stands in creek slab top 0.3.
- **(e) Reads at iPhone size PASS:** block courses, moss base, deck centre line and gap read clearly. **WALLS PASS 8/10.**

## Queue check: bridge-broken-span GROUND (creek, banks, props) — 51d2fc42 — PASS 8/10

- **Built head:** `51d2fc42` (GLB 712,224 B). **Gates PASS:** paint 4,354; total 8,708; draws 2; GLB 712,224 B; atlas 1024 min luma 40, 0 px < 30; ink 45 mm; spec PASS.
- **Region:** `Creek_Slab`, `Kudzu_Bank_L`, `Kudzu_Bank_R` (`Kudzu_Deck` and other top parts scored in ROOF; rubble and fallen chunk in DOORS; pier and abutments in WALLS).
- **(a) Clean value bands PASS:** `paint_creek` and `paint_kudzu` use `bands3`; 0 hatch / 0 blobs / 0 wear.
- **(b) Seam lines PASS:** creek 4 current lines + mud-bank strips top and bottom with seams; kudzu leaf polygons outlined + 3 vine lines + base seam.
- **(c) Fastener marks PASS:** rivets on both tiles (creek 6, kudzu 6). Minor: rivets on open water read as painted flecks only.
- **(d) Raised geometry PASS:** creek slab y 0–0.3, x -12..12, z -4.5..4.5; `Kudzu_Bank_L` x -6.2..-3.8, y 0.3–1.6, z -4.5..-2.5 raised 0.1 m (was 1.2 tall, now 1.3) on the creek edge; `Kudzu_Bank_R` x 2.2–4.2, y 0.3–1.4, z 2.8–4.4 raised 0.1 m (was 1.0, now 1.1). Both banks are real pent/rect volumes 1.0–1.3 m above water, not flat decals.
- **(e) Reads at iPhone size PASS:** teal current lines, mud edge, moss lumps and green kudzu banks read clearly. **GROUND PASS 8/10.**

## Queue check: farm-the-orchard ROOF — 196217fa — PASS 8/10

- **Built head:** `196217facb082fd1c942374cad2631bd18c8887e` (GLB 990,440 B, 967.2 KB). **Gates PASS:** paint 5,998 ≤ 6,000 (2 tris headroom); total 11,996 ≤ 20,000; draws 2; GLB 990,440 B < 1.5 MB; atlas 1024 min luma 40, 0 px < 30; ink maxdisp 0.0450 m = 45 mm; spec 1/1 PASS.
- **Region:** `Barn_Roof`, `Shed_Roof`, `Silo_Cap` (top parts). `Silo_Ladder` is a wall/accessory part, not scored here.
- **(a) Clean value bands PASS:** `paint_barn_roof`, `paint_shed_roof`, `paint_silo_cap` all use `bands3`; 0 hatch / 0 blobs / 0 wear. Old dirty helpers `_battens`, `_rust_roof`, `_canopy`, `_wheel` remain in `paint_atlas.py` but nothing calls them (dead code; clean up later).
- **(b) Seam lines PASS:** barn roof 7 vertical rib pairs + 2 horizontal seams; shed roof 6 vertical rib pairs + 1 horizontal seam; silo cap 5 vertical dome ribs + 3 horizontal bands.
- **(c) Fastener marks PASS:** rivets on every tile (barn 6, shed 6, silo cap 6); barn roof adds 3 painted rust streak rects.
- **(d) Raised geometry PASS:** `Barn_Roof` raised to y 4.5–6.8 (gable prism 12.8 × 2.3 × 8.8) sits on `Barn_Body` top 4.5 with 0.4 m overhang all round; `Shed_Roof` raised to y 2.9–3.2 (5.6 × 0.3 × 4.4) sits on `Shed_Body` top 2.9 with 0.6 m x and 0.6 m z overhang; `Silo_Cap` y 8.3–9.0 (3.4 wide, 0.7 tall) caps `Silo_Body` top 8.3 with 0.1 m overhang. Minor: no separate ridge cap or fascia trim geometry.
- **(e) Reads at iPhone size PASS:** rust-red corrugated ribs, overhangs and silo dome read clearly. **ROOF PASS 8/10.**

## Queue check: farm-the-orchard DOORS — 196217fa — PASS 8/10

- **Built head:** `196217facb082fd1c942374cad2631bd18c8887e` (GLB 990,440 B). **Gates PASS:** paint 5,998 ≤ 6,000; total 11,996; draws 2; GLB 990,440 B < 1.5 MB; atlas 1024 min luma 40, 0 px < 30; ink 45 mm; spec PASS. Build 196217fa includes the doors script 3dc440d.
- **Region:** `Barn_Door`, `Barn_Win_L`, `Barn_Win_R` (openings, frames, hardware). `Shed_Post_L/R` and fence rails are walls.
- **(a) Clean value bands PASS:** `paint_barn_door` and `paint_barn_win` use `bands3`; 0 hatch / 0 blobs / 0 wear.
- **(b) Seam lines PASS:** door 4 plank joints + 3 horizontal brace lines + X-brace lines; windows dark glass panel with 1.8 px outer frame line, centre mullion (vertical + horizontal) and cream sill border.
- **(c) Fastener marks PASS:** door 4 rivets + iron handle block at centre (0.46–0.54, 0.44–0.56) + X-brace; windows 4 rivets at glass corners.
- **(d) Raised geometry PASS:** door and both windows sit at z -1.60 (depth 0.16 → z -1.68..-1.52) on `Barn_Body` front face z -1.50, so they stand 0.18 m proud (0.02 m embedded); door y 0.3–3.1 meets ground slab top 0.3; windows y 2.9–3.9 at x -8.2 and -0.8 sit on wall face x -10.5..1.5. Minor: X-brace, handle and sash are paint only; no separate hinge or frame bars.
- **(e) Reads at iPhone size PASS:** plank door, X-brace, dark multi-pane loft windows and cream sills read clearly. **DOORS PASS 8/10.**

## Queue check: farm-the-orchard WALLS — 196217fa — PASS 8/10

- **Built head:** `196217facb082fd1c942374cad2631bd18c8887e` (GLB 990,440 B). **Gates PASS:** paint 5,998 ≤ 6,000; total 11,996; draws 2; GLB 990,440 B < 1.5 MB; atlas 1024 min luma 40, 0 px < 30; ink 45 mm; spec PASS. Build includes walls script 13694b5.
- **Region:** `Barn_Body`, `Silo_Body`, `Silo_Ladder`, `Shed_Body`, `Shed_Post_L/R`, `Tree1_Trunk`..`Tree4_Trunk`, `Fence_Post_1..3`, `Fence_Rail_Top/Low`. Canopies, tractor, crates, rows are ground props.
- **(a) Clean value bands PASS:** all 8 wall painters (`paint_barn_body`, `paint_silo_body`, `paint_silo_ladder`, `paint_shed_body`, `paint_trunk`, `paint_shed_post`, `paint_fence_post`, `paint_fence_rail`) use `bands3`; 0 hatch / 0 blobs / 0 wear. Dead old `_battens`/`_post` helpers are unused.
- **(b) Seam lines PASS:** barn 12 batten line pairs + bare base seam + peel top seam; silo 7 rib bands + 3 vertical panel seams + stone base; shed 8 batten pairs + base/top seams; ladder 2 rails + 8 rungs; trunks 5 bark seams + moss base; shed/fence posts 3 band seams + base seam; rails 4 joints + 2 edge lines.
- **(c) Fastener marks PASS:** rivets on every tile (body/silo/ladder/shed/trunk 4–6; posts 4; rails 3).
- **(d) Raised geometry PASS:** `Fence_Post_1..3` moved to z 8.62 (z 8.54–8.70), 0.02 m proud of rails (z 8.52–8.68) and stand y 0.3–1.4 with caps 0.27 above top rail; `Shed_Post_L/R` at z -4.50 (z -4.57..-4.43), 0.17 m in front of `Shed_Body` face -4.40, y 0.3–2.9 under roof; `Silo_Ladder` z 2.85–3.05, 0.05 m proud of silo face 3.0; barn/silo/shed bodies and trunks are real volumes on slab top 0.3. Minor: battens and sill trim are paint only, no corner boards.
- **(e) Reads at iPhone size PASS:** cream boarded walls with single batten lines, red silo base, bark seams and post-and-rail fence read clearly. **WALLS PASS 8/10.**

## Queue check: farm-the-orchard GROUND — 196217fa — PASS 8/10

- **Built head:** `196217facb082fd1c942374cad2631bd18c8887e` (GLB 990,440 B). **Gates PASS:** paint 5,998 ≤ 6,000; total 11,996; draws 2; GLB 990,440 B < 1.5 MB; atlas 1024 min luma 40, 0 px < 30; ink 45 mm; spec PASS. Build includes ground script 60affea.
- **Region:** `Ground_Slab`, `Tree1..4_Canopy`, `Tractor_Body`, `Tractor_Wheel_RL/RR/FL/FR`, `Tractor_Seat`, `Crate_1/2`, `Fruit_Crate_1/2`, `Barrel`, `Pallet_1/2`, `Tilled_Row_1..3`.
- **(a) Clean value bands PASS:** all 13 ground painters (`paint_ground`, `paint_canopy_apples/plain`, `paint_tractor_body`, `paint_wheel_rear/front`, `paint_seat`, `paint_crate`, `paint_fruit_crate`, `paint_barrel`, `paint_pallet`, `paint_tilled_row`) use `bands3`; 0 hatch / 0 blobs / 0 wear. Dead old `_crate`/`_canopy`/`_wheel` helpers are unused.
- **(b) Seam lines PASS:** each tile has crisp seams/joints (ground dirt patches and grass seams, canopy leaf blocks, tractor panel seams, wheel tread lines, crate plank joints, barrel hoop lines, pallet slats, tilled furrows).
- **(c) Fastener marks PASS:** rivets on every ground tile (4–6 per tile).
- **(d) Raised geometry PASS:** tractor body raised to y 0.8–1.8 (1.0 tall, was 0.9) and wheels RL/RR y 0.3–1.5 (1.2 tall, was 1.1), FL/FR y 0.3–1.1, all on slab top 0.3; `Tractor_Seat` y 1.7–2.2 rides on body top 1.8; `Tilled_Row_1..3` y 0.3–0.5 stand 0.2 m proud of ground; `Pallet_2` y 0.46–0.62 stacks on `Pallet_1` top 0.46; `Fruit_Crate_2` y 1.0–1.7 stacks on `Fruit_Crate_1` top 1.0; crates y 0.3–1.1, barrel y 0.3–1.3; canopies on trunks. Minor: no separate wheels-axle or seat-post geometry.
- **(e) Reads at iPhone size PASS:** grass/dirt slab, orange tractor with black wheels, stacked crates, furrow rows and apple canopies read clearly. **GROUND PASS 8/10.**

## Queue check: storage-units-the-lockers DOORS — 501e2f77 — PASS 8/10

- **Built head:** `501e2f772e26c232b0b7dd63d8257c4db084989b` (GLB 594,380 B, 580.5 KB). **Gates PASS:** paint 3,610 ≤ 6,000; total 7,220 ≤ 20,000; draws 2; GLB 594,380 B < 1.5 MB; atlas 1024, min luma 44, 0 px < 40 / < 30; ink maxdisp 0.0450 m = 45 mm; spec 1/1 PASS.
- **Region:** `Door_Rollup_1..5`, `Door_Side`, `Door_Light`, `Gate_Leaf`, `Gate_Padlock`. `Fence_Panel_1/2` are fence walls, scored with walls; roof is critic-B's and not scored here.
- **(a) Clean value bands PASS:** all 9 door tiles use `bands3` (light/mid/dark thirds); 0 hatch / 0 blobs / 0 wear in `paint_rollup_plain`, `paint_rollup_rust`, `paint_door_side`, `paint_door_light`, `paint_gate_leaf`, `paint_padlock`. Dead old `_rollup` helper still calls blobs/hatch/wear but is unused.
- **(b) Seam lines PASS:** roll-ups 8 slat seam pairs + rust bottom band seam (doors 1/2/5) + plate border; side door 5 panel borders + handle outline; light frame + centre mullion; gate diamond mesh lines + edge rail seams; padlock body, brass band and shackle outlines.
- **(c) Fastener marks PASS:** rivets on every tile — roll-ups 6, side door 4, light 4, gate 6, padlock 4.
- **(d) Raised geometry PASS:** `Door_Rollup_1..5` and `Door_Side` z -1.74..-1.62 stand 0.14 m proud of `Block_Body` front z -1.60 (0.02 m embedded); `Door_Light` z -1.78..-1.58 is 0.18 m proud; `Gate_Leaf` x 8.535..8.605 and `Gate_Padlock` x 8.42..8.54 sit 0.115 m proud on the gate face; all are real separate prisms. Minor: frames, tracks, handles and mesh are paint only.
- **(e) Reads at iPhone size PASS:** ribbed green roll-up bays with blank plate and rust bottom (1/2/5), panel side door, warm door light, diamond-mesh gate and brass-band padlock read clearly. **DOORS PASS 8/10.**

## Queue check: storage-units-the-lockers GROUND — 501e2f77 — PASS 8/10

- **Built head:** `501e2f772e26c232b0b7dd63d8257c4db084989b` (GLB 594,380 B, 580.5 KB). **Gates PASS:** paint 3,610 ≤ 6,000; total 7,220 ≤ 20,000; draws 2; GLB 594,380 B < 1.5 MB; atlas 1024, min luma 44, 0 px < 40 / < 30; ink maxdisp 0.0450 m = 45 mm; spec 1/1 PASS.
- **Region:** `Ground_Apron`, `Bollard_1..3` (pad/slab and ground props). `Fence_Post_1..4` and `Fence_Panel_1/2` are fence walls; doors and gate were scored in DOORS; roof is critic-B's.
- **(a) Clean value bands PASS:** `paint_ground` and `paint_bollard` use `bands3`; 0 hatch / 0 blobs / 0 wear. Dead old `_rollup` helper is unused.
- **(b) Seam lines PASS:** apron 3 full-length horizontal joints + 16 staggered vertical joints (4 per course) + 5 outlined weed/gravel patches; bollards 3 horizontal band seams + base band seam.
- **(c) Fastener marks PASS:** apron 6 rivets (corners + mid edges); each bollard 4 rivets (0.20/0.80, 0.30/0.70).
- **(d) Raised geometry PASS:** `Ground_Apron` y 0..0.18, x -9..9, z -4..4 (raised 0.02 m from 0.16 m) with 42-ring ribbed x profile (0.025 m insets every 0.43 m) — real grooved slab; `Bollard_1..3` are real 0.16 × 0.65 × 0.16 m ring-profiled posts y 0.16..0.81 at x -7.8, -1.2, 5.5, z -1.88 (0.20 m in front of `Block_Body` face z -1.60, 0.02 m seated in apron top 0.18). Minor: weed patches and gravel joints are paint only; no separate curb.
- **(e) Reads at iPhone size PASS:** pale gravel slab with dark joint grid, olive weed patches and rust bollards read clearly. **GROUND PASS 8/10.**

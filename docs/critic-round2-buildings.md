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

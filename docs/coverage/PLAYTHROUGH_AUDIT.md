# Playthrough audit — Rogersville Skate World (web build)

Date: 2026-12-14 · Auditor: subagent (read-only; no repo files edited except this report)
Method: repo root served locally (`ThreadingHTTPServer` on 127.0.0.1:8765), Playwright
Chromium, SwiftShader (`--use-angle=swiftshader --enable-unsafe-swiftshader`), phone
viewport 390×844, touch + mobile UA. Early recon passes used deviceScaleFactor 2; the
evidence passes below used DSF 1 (CSS viewport unchanged) to cut SwiftShader cost.
Load gate for every session: Blender GLB response received + scene descendant count
stable for 3 consecutive 1 s polls + title open + all 5 rigs `glb && rider && mixer` +
`riderTemplates` = {A,B,C} + traffic cars > 0. Screenshots are in temp only (see list).

**Session/build caveats (read first).** The harness server restarted mid-audit and the
repo was being edited concurrently by other sessions, so evidence comes from 3 sequential
browser sessions (s1: steps 1–3 + pause/vehicles/rider B; s2: rider C/A, mute, restart,
photo/TOD, spot 1; s3: spots 1–2, game-over, free skate). Between s1 and s2 the build
changed: a Challenges section appeared in the pause panel, `__rsw.state`/`trick` became
exposed, and scene descendants changed 1496 → 39215 (meshes 1019 → 29381, triangles
unchanged ≈1.81M). Console collectors from s1/s2 were lost with those processes; error
counts below are from s3 (the only fully-collected session). SwiftShader fps magnitudes
are emulator-bound; they are recorded, not used as phone predictions.

Load (s2/s3, current build): nav→ready ≈19–32 s wall; 39,215 descendants / 29,381 meshes;
renderer.info ≈2,300–2,400 calls, ≈1.81M triangles/frame at spawn; 12 traffic cars,
8 pedestrians; all rigs GLB with rider+mixer.

## Per-step verdicts

| # | Step | Verdict |
|---|------|---------|
| 1 | Title screen | **PASS** |
| 2 | Play run (20 s drive, ollie, grind, HUD) | **PASS** (issues below) |
| 3 | Vehicle tour keys 2–5 | **PASS** (issues below) |
| 4 | Pause menu / vehicles / riders / mute / restart | **PASS** (issues below) |
| 5 | Photo mode + time-of-day | **PASS** |
| 6 | Photo spots compare | **FAIL** |
| 7 | Game over + restart | **PASS** |
| 8 | Free skate + quit-to-title | **FAIL** (free skate works; no quit path) |

### 1. Title screen — PASS
All buttons visible with correct geometry (390×844): Play · 2:00 run (316×54),
Free skate, Photo spots, Credits; "Best score: 0" displayed. Credits button opens the
Sources panel (readable licence list) and Close dismisses it. Cosmetic: HUD, touch pads
and minimap remain visible (dimmed) behind the title overlay.

### 2. Play run — PASS
- Spawn (2279.6, −3041.2, heading ≈ north): toast, spot hint "5 m to a ledge" (arrow −147°,
  i.e. behind-left), HUD all legible: vehicle name, speed+fps, score, time.
- 20 s nominal wall-drive loop (W intermittent at 4.5–5.2 s and 7.0–7.6 s, steer taps,
  then hint-arrow steering): drove 7.67 m net, v 0.02 → 5.33 m/s (12 mph), HUD clock
  2:00 → 1:55. Wall time stretched well beyond 20 s by slow SwiftShader evaluates/
  screenshots (samples recorded to t≈55 s monotonic incl. stalls).
- Ollie: charged + released while rolling → **"Kickflip! Ollie +199"**, combo x1.
- Grind: **natural, no teleport used** — hint-chasing found a ledge; samples show
  `lift 0.47`, toast "Grind!", score 202 → 239, combo x2. (The `__rsw.player` teleport
  sweep was unnecessary.)
- HUD overlaps (bounding-box audit, parent/child pairs excluded): `#spot-hint` vs
  `#tod-btn` overlap 11×4 px; the bottom `#hint` help line runs underneath the minimap
  box (spawn screenshot, recon pass) so part of the sentence is hidden behind the
  minimap; minimap "N" label is clipped at the canvas edge. Speed/score/time/combo
  themselves never overlapped the minimap or pads.

### 3. Vehicle tour — PASS
Keys 2/3/4/5 switch type immediately (HUD name + `player.type` correct), each driven
5 s wall: bike 1.06 m / 5 mph, sedan 2.04 m / 10 mph, pickup 3.13 m / 14 mph,
SUV 3.53 m / 16 mph (short distances are the SwiftShader slow-motion, see FPS).
- Bike: rider seated correctly, "Wheelie!" toast; framing good.
- Sedan: glasshouse renders washed-out white, rider visible through it; a red traffic
  pickup interpenetrates the sedan's rear-right quarter in the capture (traffic has no
  avoidance vs the player vehicle).
- Pickup: bed cargo (barrel + box) fine; an unexplained yellow plank protrudes from the
  left side at bed height.
- SUV: boxy but clean, rider visible through rear glass, no ground/environment clipping.

### 4. Pause menu — PASS
- Open (P / II) and close (Resume) work; panel is scrollable (Credits below the fold
  until scrolled). Vehicle buttons Skate/Bike/Sedan/Pickup/SUV each click-verified:
  `player.type` changes and exactly that button gets `.on`.
- Rider row exists (Slate/Flannel/Hoodie, built by JS): B, C and A each clicked in the
  pause panel; `__rsw.riderVariant` changed A→B, A→C, C→A, button `.on`/`aria-pressed`
  tracked, and world screenshots show clearly different outfits (B red flannel + boots,
  C navy hoodie + headphones, A yellow shirt + teal cap).
- Restart button: resets to skate at spawn, score 0, clock 2:00.
- Mute: **no mute button exists in any UI** (DOM search empty); `M` toggles with toast
  "Sound off (M)" / "Sound on (M)" — verified in play.
- Pause panel also shows the (new) Challenges list with live values from the run.

### 5. Photo mode + time-of-day — PASS
- `F` enters photo mode: `__rsw.photoMode=true`, body class on, HUD/minimap/pads
  computed `display:none`, only 📷 + "Save shot" remain. Drag-orbit moved the camera
  direction (0.086,−0.168,−0.982) → (−0.311,−0.233,−0.921) with the rider framed
  side-on. `Escape` exits cleanly.
- `T` cycles all four presets; mean luma of captures: Noon 116.83, Golden 80.76,
  Dawn 76.10, Dusk 38.98 — clearly distinct. Dusk is very dark (foreground near-black).

### 6. Photo spots — FAIL
- Spot 1 parks the player exactly at the data coords (1109.9, −899.2, yaw 0) and
  `#cmp-info` names it correctly ("Turner Lindsey south end (Turner Lane) — north up
  Turner Lindsey"). The view shows the road bending at a junction with a small building
  at the left edge — plausible, mostly empty fields/horizon.
- **Blocking bug:** entering compare from the pause menu leaves `#pause-btn` `hidden`
  (`display:none`, verified by probe at both spots) while the toast says "Tap II to
  leave." On a phone (no keyboard) there is then no way out of compare view short of
  reload. Keyboard `P`/`Escape` resume works (verified), touch does not. Entry from
  title/play sets the button visible; entry from pause is the broken path.
  `#cmp-info` is also overlapped by the ☀/📷 corner buttons, hiding part of the text.
- Spot 2 framing is wrong: info says "Turner Lindsey 1205 frontage — south at the 1205
  house and garage", but the capture shows an empty grass field with a few trees and
  tiny houses at the far left edge — the named house/garage is not in frame.

### 7. Game over — PASS
`__rsw.state` is exposed in the current build, so the clock was set via probe
(`state.time = 0.05`, the sanctioned fallback; the earlier build did not expose it and
would have needed a real 2-minute wait). Over screen appeared within 4.1 s wall:
title "Run over", score/best/spots rows and Skate again / Free skate buttons all
correct (0/0/0 by construction of the forced end). "Skate again" restarts a timed run
(clock 2:00, skate at spawn) and driving works after restart (v 1.16 m/s, 3 mph after
3 s wall). Note: nonzero best-score persistence across reload was not demonstrated
(this run scored 0; the save path is code-verified only).

### 8. Free skate — FAIL (partial)
Free skate itself works: from title after reload, HUD clock shows "free",
`state.timed=false`, drove 6 s wall to 5 mph with no clock pressure. **Quit-to-title
does not exist:** the pause panel offers only Resume/Restart/vehicles/rider/Extras/
Photo spots/Credits, and the over screen only Skate again/Free skate (button enumeration
verified). The only way back to title is a page reload.

### 9. Errors + FPS (summary; detail below)
s3 console/page/request: **0 errors, 0 warnings, 0 failed requests, 0 HTTP ≥400**;
2 auto-quality governor log lines. See FPS table — the HUD meter pins at 20 fps during
play because it derives from the dt-clamped (0.05 s) frame delta.

## Issues ranked

### Blocking
1. **Compare-from-pause traps phone users** — `#pause-btn` stays hidden when a photo
   spot is opened from the pause menu; toast instructs "Tap II to leave" but II is
   `display:none`. No touch exit from compare view.
2. **No quit-to-title path anywhere** — pause and over screens have no title/quit
   button; a player can only reload the page to get back to the title screen.

### Major
3. **FPS meter (and governor) read a clamped dt** — `fpsEma` uses `dt=min(0.05, Δt)`,
   so any device slower than 20 fps displays exactly "20 fps" during play regardless
   of the true rate; the auto-quality governor thresholds on the same value.
4. **Photo spot 2 faces the wrong subject** — capture shows open field, not the 1205
   house/garage named in `#cmp-info` (coords park correctly; yaw/framing stale).
5. **Traffic vehicle interpenetration** — red traffic pickup clips through the player
   sedan (`03_car.png`); traffic does not avoid the player vehicle.

### Cosmetic
6. `#cmp-info` text overlapped by the ☀/📷 corner buttons at both spots.
7. Bottom `#hint` help line runs under the minimap; minimap "N" clipped at edge.
8. Dusk preset very dark (luma 39; ground/rider near-black).
9. Title HUD/pads/minimap visible behind title and credits overlays (credits panel
   shows the title's "Free skate" ghosting through).
10. Sedan glasshouse washed white; yellow plank protrudes from pickup's left side;
    stale compare toast faintly visible behind the game-over panel.
11. HUD/pads peek out at the edges of the pause panel (overlay padding).

## FPS readings (SwiftShader — emulator-bound, recorded only)

| Where | HUD meter | True rAF probe (own counter) |
|---|---|---|
| Title (spawn, s3) | 25 fps | — |
| Title (spawn, s2, 5 s window) | 23 fps | 2.71 fps |
| Title (spawn, s1, 3 s window) | 20 fps | 0.3 fps |
| Play spawn, idle (s1) | 20 fps | 0.9 fps |
| Play, driving (s1/s2/s3) | 20–22 fps pinned | ~1–3 fps class |
| Downtown drive end (SUV, s1) | 20 fps (16 mph) | — |

Caveats: the HUD value during play is saturated at 20 by the dt clamp (issue 3), so it
is a lower bound artifact, not a measurement. The rAF-counter probe in headless
Chromium undercounts when frames/screenshots stall the compositor. Frame cost at spawn
is real though: ≈2,400 calls / 1.81M triangles per frame in software rasterization,
which is why wall-clock driving advances game time at roughly 0.03–0.13×. Governor
fired in s3 ("fps 21/22 still <28, shadows off"); pixelRatio stepped 1.5 → 1.0.

## Screenshots (temp; oldest or superseded recon frames omitted)

`C:\Users\Bubs\AppData\Local\Temp\opencode\rsw_audit\shots\`
01_title.png · 01_credits.png · 02_spawn.png · 02_mid_drive.png · 02_after20s.png ·
02_grind_end.png · 03_bike.png · 03_car.png · 03_pickup.png · 03_suv.png ·
04_pause_top.png · 04_pause_bottom.png · 04_riderB_world.png · 04_riderC_world.png ·
04_riderA_world.png · 04_mute_off.png · 04_mute_on.png · 04_after_restart.png ·
05_photo_enter.png · 05_photo_orbit.png · 05_tod_Golden/Dusk/Dawn/Noon.png ·
05_photo_exit.png · 06_spot1.png · 06_spot2.png · 07_over.png · 07_restarted.png ·
08_title_again.png · 08_free_start.png · 08_free_drive.png · 08_free_pause.png

Event logs: `…\rsw_audit\audit_events.jsonl` (s1), `audit2_events.jsonl` (s2),
`audit3_events.jsonl` + `audit_results3.json` (s3). Recon-only frames (recon*.png,
8.5 MB DSF-2 passes) also remain in the same folder.

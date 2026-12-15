# SWARM3 — Camera Feel + Motion Comfort audit

Date: 2026-12-14 · Aspect: chase / drag-orbit / photo / compare cameras, speed-FOV,
look recentre, collision pull-in, menu↔game transitions, phone-portrait FOV
Scope: read-only targeted audit of `web/game.js` (+ `web/photo_spots.js` constants)
via the rogersville-world junction. No browser, no code edits. CLOUD/LIGHT.
Tree audited: junction HEAD `85415a4` (per brief); all line refs `web/game.js`
unless named. Runtime/motion claims are code-traced + arithmetic, **not**
device-measured — §6 is the proof bar that closes that gap.
Sibling lane: `SWARM3_20261214_photomode.md` (photo/compare UX, stamps, save-shot);
this doc owns *motion* — lag, FOV, pull-in, whips, cuts — and cross-refs it.

## 0. Verdict: SOUND SKELETON — PORTRAIT + TRANSITIONS NEED TUNING BEFORE PHONE SIGN-OFF

One camera function (`updateCamera`, `game.js:6560-6673`) drives every mode, is
frame-rate-independent exponential damping (≥20 fps), has no roll/shake, a real
(2.5D) building collision clamp with an inward safety snap, and smooth speed
FOV/pull-back. That skeleton is good. What fails the phone:

- **Portrait is a tunnel.** Vertical FOV never adapts to aspect (`game.js:314-320`),
  so at 390×844 horizontal FOV collapses to **28.7° (car) / 34.6° (skate)** —
  ±2.35 m / ±1.31 m of world visible at the player plane. Landscape phone flips
  to 100–116° hFOV (distortion). Same run, two games.
- **The camera whips with the rider.** Azimuth is heading-locked (`:6579`), so
  grounded turns lag ~8–21° and airborne 360/720 spins (2.9 rad/s, `:6231`) swing
  the camera round with the trick. No spin freeze, no velocity-dir look.
- **Pull-in is a step, not a smooth dolly.** Collision clamp snaps inward instantly
  (`:6643-6648`) and recovers only by lerp; `hitT` stair-steps per building
  corner; camera height is coupled to clamped distance (`:6619`), so a wall
  behind also sinks the eye.
- **Every boundary is a hard cut.** Compare enter/exit/advance, vehicle-switch
  FOV snap, and cross-map `startRun` (safety-snap to a *stale* bearing, §3 R4)
  teleport the view in one frame. Pitch/zoom/yaw state leaks across runs.
- **Auto-recentre fights deliberate look** while rolling (`:6667`, τ≈1.1 s, no
  deadband, no shortest-arc wrap) — after a >180° drag it slowly unwinds the
  long way round while you drive.

No camera-blocking crash path found; `tests/` has **zero** camera assertions
(grep `updateCamera|camLook|camera.fov` → no matches). Desktop landscape:
PASS-ish. Phone portrait: NEEDS TUNING (S-slice §5 is constants-only).

Keep as-is: no-roll Y-up `lookAt` (`:6657`), exp-damp form
`1-exp(-dt·k)` (`:6634-6638, 6662`), outward-recovery-on-lerp asymmetry intent,
compare station exactness (`:6566-6567`), landing dip applied post-step so it
never feeds the orbit math (`:6651-6656`).

## 1. Glossary (6)

| Term | Meaning here |
|---|---|
| Chase lag | Smoothed `camPos` trails `wantPos` by τ≈1/7.5 s ≈133 ms (`:6634`); linear trail ≈ v·τ (car@22 m/s ≈2.9 m), angular trail ≈ ω·τ in turns. Target lags less (k=11, `:6636`). |
| FOV kick | Speed-keyed vertical-FOV widening, exp-damped (rate 4/s): +5° skate / +10° others at `v=maxV` (`:6659-6664`). Signed `v` — no kick in reverse. |
| Dolly-zoom (pull-in) | **Approximation only:** speed pull-back (+16% dist, `:6577`) *and* FOV kick widen together; collision pull-in cuts dist while FOV holds. True Vertigo effect (subject size locked) is absent — subject grows/shrinks with both. |
| Look recentre | `camLook.yaw *= exp(-dt·0.9)` while `v>1` (`:6667`): drag-orbit yaw decays to heading-locked. Pitch/zoom never recentre. |
| Corner-cutting | Cartesian lerp toward a rotating `wantPos` cuts the chord: transient distance shrink + azimuth lag in flick turns (steady-circle shrink is small: factor 1/√(1+(ω/k)²), ≈0.94 skate). |
| Hard cut | One-frame teleport of `camera.position`/FOV/`camReady` snap — no fade, pan, or swoop. Compare, vehicle switch, restarts (§3). |

## 2. Per-mode camera audit

| Mode | How it works (file:line) | Feel/comfort notes |
|---|---|---|
| **Chase (play)** | `dist=VEH.cam·zoom·spdPull` (`:6577-6578`); `h=player.h+camLook.yaw` (`:6579`); `back=dist·(1-pitch·0.3)` (`:6583`); `up=(0.85+allowedBack·(0.2+pitch·0.6))·camH` (`:6619`); `wantPos/wantLook` (`:6621-6627`, look-ahead `min(0.35·dist, 0.45·allowedBack)`); pos k=7.5 / target k=11 (`:6634-6638`); dt clamp 0.05 (`:6905`) | Frame-rate independent ≥20 fps; below 20 fps clamped dt under-steps → lag grows in wall-clock (swimmy on slow phones). Camera Y follows *player* ground (`base`, `:6620`) — never samples terrain at cam XZ: crests clip/float. Reverse keeps heading-based look-ahead (`:6622-6627`): you back *toward* the camera, looming, FOV un-kicked (signed) while pull-back uses \|v\| (`:6577` vs `:6659`) — inconsistent pair. |
| **Drag-orbit overlay** | Shared `camLook{yaw,pitch,zoom}` (`:4083`); drag yaw −0.005 rad/px unbounded, pitch clamp −0.12…0.85 rad (`:4126-4127`); pinch zoom clamp 0.65–1.9 (`:4109`), wheel same (`:4157`); no inertia, no mode gate on canvas handlers (`:4088-4158`) | 100 px thumb flick ≈28° yaw — twitchy but damped by camPos lag. **Yaw never wrapped**: accumulate >π and recentre unwinds the long way (§3 R5). Pitch/zoom persist everywhere (no reset in `setVeh:3930-3964` / `startRun:5795-5861`). Dragging works in pause/title-behind-overlay/compare (mutates ignored state — see photomode G3); pinch-vs-drive on touch is two-thumb only — proof step §6. |
| **Title / menu** | Boot: `placePlayer()` then survival-spawn override, `setVeh('skate')` (`:6972-6980`); loop starts `:6997`; `frame` calls `updateCamera` unconditionally (`:6914`), first frame snaps (`camReady=false`, `:6629-6632`) | Title is a *static chase* behind the spawn — no establishing dolly/orbit/idle sway. Harmless, but menu→game has no reveal move; the “transition” is the overlay removing (`startRun:5836`). |
| **Pause / over** | `update()` non-play zeroes `v` (`:6146-6148`); `updateCamera` still runs (`:6914`) → FOV decays to base (rate 4), pull-back shrinks, camPos converges on the frozen pose; `pauseGame:5966-5976`, `resumeGame:5978-5996` never touch `camReady` | Normal pause→resume: seamless, no jump — good. Side effect: pausing at speed visibly narrows FOV/pulls in behind the panel (mostly hidden). Resume-from-compare snaps (below). |
| **Photo mode (F/📷)** | `setPhotoMode` toggles a body class only (`:5312-5318`); same chase path incl. pull-back, FOV drift, recentre, dip; `saveShot` renders current camera (`:5327-5329`) | Not a camera mode: framing fights speed-FOV drift + recentre while rolling. Full UX in photomode doc G1/G3. Camera-lane fix = freeze-the-dynamics toggle (§5 M). |
| **Compare (C/photo spots)** | Early-return branch (`:6561-6572`): pos = spot + `EYE_HEIGHT_M` 1.65 (`web/photo_spots.js:115`), `lookAt` +10 m fwd, −0.15 drop (≈−0.9°); entry teleports `player` to spot, yaw=0, **FOV snap 75** (`:2804-2814`), saves pose+origin on first entry (`:2785-2789`); exit restores pose, v=0, FOV snap back, `camReady=false` → next chase frame snaps (`:2753-2772, 6629-6632`) | Exactness for photo overlay: excellent. Motion: hard cut in, hard cut per station advance (C re-press, `:2805`), hard cut out. Paused inspection makes it tolerable, not comfortable. Drag/pinch during compare mutate `camLook` but are ignored until exit, when stale pitch/zoom pop the chase height/zoom (only yaw reset, `:2812`). |
| **Build mode** | Same chase; left-drag aims ghost, **orbit only on right-drag** (`:4119-4127`); pinch zoom still live (`:4106-4111`); entered with `v=0`, photo cleared (`:5148-5153`) | Touch build = aim-only orbit (pinch zoom only) — acceptable, but pitch/zoom state carries in/out silently. |
| **Survival** | Identical `updateCamera`; no separate cam (no night/intro camera move in `startSurvivalMode:5864+`) | Intro is HUD-only over the static chase. Same portrait/spin issues apply in raids. |

**Vehicle-switch cut:** `setVeh` snaps `camera.fov=VEH[type].fov` instantly
(`:3959-3960`) while `dist` change (4.2→9.2 m skate→car) swoops via lerp —
mixed snap+swoop reads as a pop-zoom. Base FOVs/cams: skate 68°/4.2 m,
bike 64°/5.1 m, cars 58°/9.2–10.4 m (`:195-223`).

## 3. Top 5 feel/comfort risks

### R1 — Heading-locked camera whips through spins and flick turns (disorientation)
Camera azimuth = `player.h + camLook.yaw` (`:6579`). Grounded turn rates:
skate 2.7 rad/s, bike 1.9, car ≈1.5→1.05 at speed (`:6219-6222`) → first-order
angular lag ω/k ≈ **20° skate / 8° car**, plus transient chord-cutting on
flicks. Airborne: heading spins at 2.9 rad/s for scored 180/360/720s
(`:6226-6232`) and the camera chases the spin — the horizon rotates under a
tracked-but-lagging rider, look-ahead point (`:6627`) rotating with heading.
Predictable player report: “camera swings round when I spin a trick.”
Fix direction: freeze/blend azimuth while airborne (§5 M2); velocity-dir
look-ahead in reverse/spin.

### R2 — Portrait hFOV tunnel (28.7–34.6°) / landscape distortion (100–116°)
`resize()` sets aspect only (`:318-319`); vertical FOV is aspect-blind.
hFOV = 2·atan(tan(v/2)·aspect):

|  | Portrait 390×844 (0.462) | 16:9 (1.78) | Landscape phone (2.16) |
|---|---|---|---|
| Skate 68°→73° kick | 34.6°→37.8° | 100.3°→105.5° | 111.2°→116.0° |
| Bike 64°→74° | 32.2°→38.4° | 96.0°→106.5° | 107.0°→117.0° |
| Car 58°→68° | 28.7°→34.6° | 89.2°→100.3° | 100.4°→111.2° |

At the player plane in portrait you see ±1.31 m (skate@4.2 m) / ±2.35 m
(car@9.2 m) — side streets, grind spots and traffic arrive late, forcing
constant look-turns (which R5 then fights). Rotating the phone pops hFOV by
~65° in one resize frame; mobile URL-bar show/hide fires the same path
(unverified on device — §6). Narrow hFOV also concentrates optic flow at
frame centre during the R1 whips.

### R3 — Collision pull-in steps inward, suction-recovers, and sinks the eye
Plan-view ray vs `town.buildingBB` expanded 0.45 m, min back 0.85 m
(`:6584-6615`): no heights, no trees/poles/traffic, no ground check at cam XZ.
`allowedBack` itself is unsmoothed → per-corner stair-steps as azimuth sweeps;
inward correction is an instant radial snap (`:6643-6648`), outward recovery
waits on the k=7.5 lerp → asymmetric “suck toward the wall, breathe back out”
pulse when reversing/orbiting near facades downtown. Height couples to the
clamped value (`up` from `allowedBack`, `:6619`): pulled-in also means
dropped — at the 0.85 m floor with SUV `camH 0.72` the eye sits ≈0.73 m over
the rider, target fixed at +1.05 m (`:6627`), steep up-angle. The safety snap
scales along the *stale* smoothed offset, so on a fast azimuth flip the
snapped point can still sit inside a neighbouring rect (edge case, traced).

### R4 — Menu/run/compare/vehicle transitions are hard cuts with leaked state
- **Restart/respawn (`startRun:5834-5835`)** calls `placePlayer` but only
  compare-exit resets `camReady` (`:2772`). Cross-map, the stale `camPos` is
  dragged to clamp radius along its *old* offset direction by the safety snap
  (`:6645-6647`) — one-frame jump to the wrong bearing, then lerp whips round.
- **Compare** enter/advance/exit: three one-frame teleports + FOV snap 75↔base
  (`:2813, 2770`) over potentially kilometres.
- **`setVeh`** FOV pop (§2). **Quit-to-title** (`:5998-6016`) never repositions
  the player/camera — title overlays wherever you stopped.
- **Leaked state:** `camLook.pitch/zoom` (and unwrapped yaw) survive vehicle
  switches, restarts, compare round-trips, and runs. Menu→game therefore
  starts from whatever framing the last drag left.

### R5 — Recentre tug-of-war + landing-dip step + low-fps swim
Recentre (`:6667`) starts the instant `v>1` (no speed scaling, no deadband,
no airborne/suspend, no drag-active suspend): holding a sideways scouting
look while rolling gets pulled back at τ≈1.1 s; stop to ≤1 m/s and it freezes
mid-angle; yaw past π unwinds the long way (no wrap, `:4126`). Landing dip is
a *step*: offset jumps to −0.12 m on the first post-land frame then recovers
linearly over 0.25 s (`:5446, 6653-6655`) — a rhythmic bob on repeated hops,
ramped-in sine would be continuous. At <20 fps the dt clamp (`:6905`) halves
effective damp rates in wall-clock, compounding R1 lag exactly on the phones
that struggle most.

## 4. Constants inventory (every feel knob, today inline)

| Knob | Value | Site |
|---|---|---|
| Chase dist / camH / base FOV per vehicle | 4.2–10.4 m / 0.72 SUV·ATV / 58–68° | `game.js:195-223` |
| Speed pull-back | +16% at \|v\|=maxV (abs) | `:6577` |
| Speed FOV kick / damp | +5° skate, +10° else (signed v) / rate 4 s⁻¹ | `:6659-6662` |
| Pos / target damp | k=7.5 / k=11 s⁻¹ | `:6634-6636` |
| Pitch effect on back / up | back ×(1−0.3·pitch); up 0.85+back·(0.2+0.6·pitch) | `:6583, 6619` |
| Look-ahead | 0.35·dist, capped 0.45·allowedBack; target +1.05 m | `:6626-6627` |
| Collision margin / min back | 0.45 m / 0.85 m (all vehicles) | `:6591, 6614` |
| Drag / pinch / wheel | yaw 0.005 rad/px; pitch 0.0032, clamp −0.12…0.85; zoom 0.65–1.9 | `:4109, 4126-4127, 4155-4157` |
| Recentre | rate 0.9 s⁻¹, gate `v>1`, yaw only | `:6667` |
| Landing dip | −0.12 m, 0.25 s, linear, step-in | `:6653-6655` (set `:5446`) |
| Compare | FOV 75 snap; eye 1.65 m; look −0.15 m @10 m | `:2813`; `photo_spots.js:115`; `:6566-6567` |
| dt clamp | 0.05 s (damp/FOV rates are per clamped-dt) | `:6905` |

## 5. Tuning slices (proposed, not implemented — constants first)

### S — constants-only, one file (`updateCamera`/`resize`/`setVeh`/`startRun`)
1. **Portrait compensation (R2):** in `resize()` (`:314-320`) add aspect term —
   `PORTRAIT_FOV_ADD = +12°` when aspect<0.8 (cap vFOV 80), and in
   `updateCamera` `PORTRAIT_DIST_MULT = 1.12` on `dist` when aspect<0.8.
   Store base FOV separately so the speed-kick lerp (`:6661`) still owns the
   damped value. Re-measure hFOV: car portrait 28.7°→≈37° at vFOV 70.
2. **Wrap + soften recentre (R5):** wrap yaw to [−π,π] at `:4126` and in
   `:6667`; `RECENTRE_RATE 0.9→0.45`, gate `v>3` **and** `|yaw|>0.35` deadband,
   suspend while `trick.air>0` or a pointer drag is active.
3. **Clean transitions (R4):** `camReady=false` after `placePlayer()` in
   `startRun` (`:5835` site); reset `camLook` to `{0, 0.12, 1}` there and in
   `setVeh`; delete the FOV *snap* at `:3959` (let `:6661` glide it).
4. **Dip shape (R5):** `-0.12·(t/T)` → `-0.12·sin(π·t/T)` over the existing
   0.25 s (continuous start/end, same code site `:6655`).
5. **Collision floor (R3, partial):** `MIN_BACK = max(0.85, 0.30·V.len)`
   at `:6614` (car 1.47 m vs skate 0.85 m); height floor in `wantPos`:
   `y = max(y, player.z+1.0)` when clamped.

Acceptance: §6 speed/turn runs show no FOV frame-step >2°, no stale-bearing
restart frame, portrait hFOV ≥35° all vehicles, defaults unchanged landscape.

### M — small structural, still one function
6. **Spin-safe azimuth (R1):** while `trick.air>0`, hold the takeoff heading
   for camera azimuth and blend back to `player.h` over 0.3 s after landing
   (one stored `camAirH` + lerp rate const). Look-ahead from velocity vector
   when reversing (`sign(v)<0`) instead of heading (`:6622` site).
7. **Smooth pull-in (R3):** filter `allowedBack` asymmetrically before use —
   instant when shrinking (keep snap), `COLLIDE_OUT_RATE=3.5/s` when growing;
   decouple `up` from `allowedBack` (use unclamped `back` for height, floored).
8. **Compare/photo handoff:** 200 ms CSS fade on compare enter/exit/advance
   (station end-pose stays exact); in photo mode freeze FOV-kick/pull-back/
   recentre/dip updates (`:6658-6667` gate on `photoMode`) so a held frame holds.
9. **Camera ground floor:** `camGroundY = groundHeight(camX,camY)`; clamp
   `wantPos.y ≥ camGroundY+0.45` — kills crest clipping, cheap (DEM sampler
   already used everywhere, e.g. `:6565`).

### L — only if S+M prove insufficient on device
10. Split `updateCamera` into damped channels (position / azimuth-shortest-arc /
    collision-spring / FOV director) with per-vehicle profiles; velocity +
    turn-anticipation look-ahead; shoulder-offset option.
11. Comfort settings persisted (`rsw.camera.v1`): FOV slider, “reduce motion”
    toggle disabling kick/pull-back/dip/recentre, portrait-compensation amount.
12. 3D camera collision (heights/trees/poles) via raycast set; spectate/replay
    orbit for results screen. Gamepad right-stick look.

## 6. Proof bar (scripted speed/turn runs + phone feel check)

**Scripted (headless/desktop OK — determinism, not acceptance):** drive inputs
via keyboard events / `__rsw.camera` (`:268-270`) sampling at rAF: record
`camera.position`, `camera.fov`, and player pose each frame to CSV; assert:
1. **Speed ramp** skate/bike/car 0→maxV straight: FOV settles within ±0.5° of
   base+kick, max frame-to-frame ΔFOV ≤2° @60 fps-equivalent samples, pull-back
   ratio ends 1.16±0.02, no kick in reverse, pull-back-only in reverse.
2. **Turn runs:** sustained 90° flick + full circle at maxV per vehicle:
   report min/max horizontal cam–player distance ratio (baseline first —
   pass bar after S/M: ratio ≥0.80 steady, azimuth lag ≤15°), player in frame
   100% of frames.
3. **Spin run:** charged 360 ollie: record camera azimuth swing vs heading;
   after M6 bar: azimuth excursion ≤45° during air, player visible at landing.
4. **Collision runs:** reverse toward a downtown facade and orbit into a wall
   at Wheeler St: frame-step of cam distance ≤0.3 m/frame on release,
   ≥90% recovery ≤0.5 s after clearing, zero screenshots with camera inside
   a footprint or below terrain at cam XZ.
5. **Transition runs:** restart mid-run cross-map (R key), vehicle switch
   1→3→5, compare enter→advance→exit, quit-to-title→start: first post-cut
   frame has camera behind player within 20° bearing, FOV frame-step ≤2°
   (compare fade excepted), pitch/zoom at defaults after S3.
6. **Low-fps:** throttle to 15 fps (clamped-dt regime): lag vs 60 fps run
   reported, not asserted — if >2×, M-slice must use real-dt for damp rates.

**Phone feel check (the acceptance — 390×844 portrait, real device/Safari):**
7. Timed 2:00 run in portrait, car: downtown slalom at maxV — report hFOV
   tunnel (side obstacles seen in time?), nausea 0–10 before/after.
8. Skate spin session: 5× 180/360 attempts — camera whip noticeable? player lost?
9. One-thumb drive + drag-look simultaneously (gas button + canvas drag):
   does look fight the drive buttons? Pinch zoom while driving?
10. Rotate portrait↔landscape mid-run ×3: hFOV pop tolerated? URL-bar
    collapse during play: any resize pops?
11. Compare round-trip ×3 touch-only: cuts tolerable with fade (M8)?
12. Comfort tally across 7–11: any nausea ≥4/10 or “lost the player” moment
    blocks sign-off regardless of scripted passes. Zero console errors;
    HUD error line clean throughout.

Skipped: live-device run (CLOUD/LIGHT), any feel claim beyond traced
arithmetic, station-coordinate truth (level lane). Risk: `game.js` line
numbers drift fast — re-grep cited symbols before implementing S1–S5.

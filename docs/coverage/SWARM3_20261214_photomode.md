# SWARM3 — Photo Mode + Compare + Photo Tour UX audit

Date: 2026-12-14 · Aspect: F photo mode, C/photo-spots compare, stamp tour, `saveShot`
Scope: read-only code audit via the rogersville-world junction. No browser, no code edits.
Tree audited: junction HEAD `85415a4` (docs-only tip); game code at the `9a35bbd` lineage
(photo landed `ee5a3ee`). Runtime claims below are code-traced, not device-verified —
§5 is the 390×844 proof script that closes that gap.

## 0. Verdict: NEEDS REVISION (phone flow) — mechanics PASS

The three systems work individually and the stamp anti-cheese rule is sound, but on a
phone they read as three unrelated features with contradictory controls:

- **Photo mode (F / 📷)** is a HUD-hide over the chase camera. It does not pause the
  run, free the camera, or offer any framing aid.
- **Compare (C / Photo spots)** is where real framing lives (station-locked eye-height
  camera), yet it has no touch Next/Prev, ignores drag/pinch, and hides its own
  station banner the moment you enter photo mode to take the shot.
- **Photo Tour stamps** are invisible until you trip them: a silent 25 m radius with
  a 12 px arrow as the only en-route cue, a toast that says "press C" on a phone,
  and progress visible only inside Pause.

Desktop/keyboard: PASS-ish (F, C, Esc, P all reachable). Phone 390×844: FAIL on
enter/exit symmetry and stamp discoverability. Touch-target sizes themselves pass
(44–48 px everywhere, §2).

What already works (keep): stamp = own-motion play-mode proximity only, so compare
teleports can never cheese it (`web/game.js:1306-1312`); compare saves/restores the
ride pose and returns to its origin screen (`web/game.js:2753-2775, 5978-5996`);
`saveShot` renders on demand before `toDataURL`, so no `preserveDrawingBuffer` cost
on the phone GPU path (`web/game.js:5325-5329`); targets ≥44 px (`web/game.js:4203`,
`index.html:57-59,91-92`).

## 1. Glossary (6)

| Term | Meaning here |
|---|---|
| Diegetic survey camera | Compare parks the camera at the station's metres/yaw at eye height (1.65 m), as if a photographer stood there (`web/game.js:6561-6567`, `web/photo_spots.js:115`). |
| Photo mode | F/📷: `body.photo-mode` hides HUD overlays; chase camera unchanged (`web/game.js:4184-4194, 5312-5318`). |
| Rule-of-thirds grid | The 3×3 composition overlay photo modes usually show. **Absent** — no grid/level/focal UI exists in `web/game.js`. |
| Stamp | Per-run + lifetime visit credit when the player first comes within 25 m in play mode, non-survival, non-compare (`web/game.js:1284, 1308-1333`). |
| Tour (two layers) | Per-run set feeds the `photoTour` challenge (500 pts, `web/game.js:1265`); lifetime set persists in `rsw.photo.v1` (`web/game.js:1281-1304`). |
| Framing controls | Drag-orbit yaw/pitch + pinch/wheel zoom clamped 0.65–1.9 (`web/game.js:4109, 4126-4127, 4155-4157`). No FOV control; compare locks FOV 75 (`web/game.js:2813`). |

## 2. Current phone flow (traced)

| Step | Touch path today | Keyboard path |
|---|---|---|
| Enter photo | 📷 44 px, top-right below pause (`web/game.js:4203-4208`) — hidden in survival (`index.html:113`) | F (`web/game.js:3993`) |
| Exit photo | Same 📷 toggles (`.on` highlight, `web/game.js:5315`); no labelled Exit, no Escape | F or Esc (`web/game.js:3993, 3998`) |
| Enter compare | Title or Pause panel "Photo spots" 46 px (`index.html:159, 199`; wired `web/game.js:4046-4048`). **No in-play touch button.** | C (`web/game.js:3997`) |
| Next station | Exit (II → resumes play) → II again (Pause) → Photo spots. 3 taps, blind sequential `index++` (`web/game.js:2804-2805`) | C again |
| Exit compare | II (`web/game.js:4073-4076`) → `resumeGame` restores pose, velocity zeroed (`web/game.js:2761, 5984`) | P / Esc-pause (`web/game.js:3999-4001`) |
| Stamp | Ride within 25 m in play; toast + `rsw.photo.v1` save (`web/game.js:1312-1332`) | Same |
| Save shot | "Save shot" 44 px bottom-centre, photo mode only (`web/game.js:4210-4216`) | Same button |

Banner geometry at 390 wide: `#cmp-info` is `top:62px; max-width:82vw` (320 px,
`index.html:52-56`) while 📷 sits at `right:60px; top:62px` and ☀️ at `right:112px`
(`web/game.js:4203-4209`) — the banner runs underneath both corner buttons.

## 3. Top 5 UX gaps

### G1 — Invisible-state trap: photo mode outlives pause, results, and restart (blocker)
`setPhotoMode` only toggles a body class (`web/game.js:5312-5318`); the photo CSS
hides `#pause` and `#over` with `!important` (`web/game.js:4189`). But
`pauseGame` opens Pause (`web/game.js:5972-5973`), `finishRun` opens results
(`web/game.js:6046`), and P toggles pause regardless of photo mode
(`web/game.js:3999-4001`) — none clear photo mode. `startRun` calls only
`leaveCompare()` (`web/game.js:5834`); the sole clearer is build-mode entry
(`web/game.js:5148`). Consequences: (a) timed run expires while framing in photo
mode → results screen opens invisibly, clock dead, only 📷/Save visible;
(b) P in photo mode → invisibly paused; (c) restart from photo mode keeps HUD
hidden into the new run. Photo mode also never pauses play, so the 2:00 clock
drains while composing (`web/game.js:5312-5323` vs compare's pause at `:2791-2798`).

### G2 — Compare is a phone dead-end: no Next/Prev/Exit bar (blocker)
Touch entry exists only on title/pause panels (`index.html:159, 199`). Once in
compare, `#cmp-info` is `pointer-events:none` text (`index.html:52-56`) and the
toast only says "Tap II to leave" (`web/game.js:2823`). Advancing one station on
phone = II (resumes play, pose restored, speed zeroed) → II (pause) → Photo spots.
There is no station picker, no Prev, and wrap-around is the only way back
(`web/game.js:2804-2805`). A first-time phone player cannot discover this; the
in-play hint that mentions C (`index.html:138`, `web/game.js:5853-5854`) is
keyboard vocabulary on a touch-only device.

### G3 — Framing controls are locked where they matter, absent where they work
In compare — the station-framing tool — `updateCamera` returns early with a fixed
eye position/yaw/FOV 75 (`web/game.js:6561-6567, 2813`). Drag/pinch still mutate
`camLook` (`web/game.js:4109, 4126-4127, 4155-4157`) but are ignored until exit,
then stale pitch/zoom roll into the chase camera (only yaw is reset,
`web/game.js:2812`) — silent, confusing. In photo mode the "camera" is the chase
orbit around the player (`web/game.js:6578-6627`) with speed pull-back, speed-FOV
drift (`:6575-6578, 6658-6664`) and yaw auto-recentre while rolling (`:6667`)
actively fighting a held composition. No thirds grid, level, focal-length, or
free-camera offset exists anywhere. Time-of-day (the one light control) is hidden
inside photo mode (`web/game.js:4191`), so you cannot relight a framed shot
without exiting it.

### G4 — Stamp discoverability: invisible 25 m radius, keyboard toast, hidden progress
The radius is a silent constant (`web/game.js:1284, 1312`): no ring, beacon, or
"you are inside/nearly" state in-world. The only en-route cue is the 12 px
`#spot-hint` arrow+distance (`index.html:26-29`, driven `web/game.js:5510-5517`),
which photo mode hides (`web/game.js:4186`) — exactly when the player is looking
at scenery. Stamp toast says "press C to compare" (`web/game.js:1332`) — dead
instruction on phone. Progress is visible only as the Pause challenge row
(`web/game.js:1342-1344, 1378-1394`) and a results trick-log line
(`web/game.js:77-78`); the title panel shows no lifetime n/10 or ★
(`index.html:149-162`). The anti-cheese rule ("compare never stamps") is taught
only by the `#cmp-info` suffix (`web/game.js:2819-2820`) — which photo mode then
hides (`web/game.js:4188`) when you go to capture. Passing at 26 m = silent miss.
Font floors compound it: `#cmp-info` 11 px, `#spot-hint` 12 px (`index.html:27, 55`).

### G5 — `saveShot` exists but is unjoined, unlabelled, and silent on failure
Save appears only in photo mode (`web/game.js:4193-4194, 4210-4216`), so capturing
a compare station first requires toggling photo mode — which hides the station
name/yaw/stamped banner you were matching against (`web/game.js:4188`).
The file is always `rogersville-<tod>.png`: no spot number/name, no timestamp, so
repeat saves collide or get OS-renamed (`web/game.js:5332`). Feedback is the
button relabelling "Saved ✓" for 1.5 s (`web/game.js:5337-5338`) — no toast, no
preview, and no try/catch around render/`toDataURL`/click (`web/game.js:5328-5335`),
so a blocked download fails silently (relevant on iOS Safari, unverified — §5).
Nothing tells the player a shot is a keepsake, not the stamp trigger: stamps are
visit-only by design (`web/game.js:1308-1333`), so "I photographed it, why no
stamp?" is the predictable support question.

Minor (not top-5): in survival the 📷 entry is CSS-hidden (`index.html:113`) and
stamps are excluded by design, yet keyboard F still enters photo mode and the
hide-list omits `#rsw-survival-hud` (`web/survival_hud.js:253`; list at
`web/game.js:4186-4192`) — a dirty "clean" shot. Photo button is emoji-only;
its `aria-label`/`aria-pressed` are correct (`web/game.js:4208, 5316`) but the
label still says "(F)" to a touch/screen-reader user.

## 4. Slices (proposed, not implemented)

### S — one-file fixes, do first
1. **Close the trap (G1):** clear photo mode in `pauseGame`, `finishRun`,
   `startRun`, `quitToTitle` — or refuse P/expiry transitions while
   `body.photo-mode` and force-exit first. Acceptance: timer expiry in photo mode
   shows results; restart starts with HUD visible. ~4 one-line calls.
2. **Compare bar (G2):** 44 px Prev / Next / Exit row pinned bottom while
   `compare.active`, reusing `compareSpot()`/`resumeGame()`; shorten
   `#cmp-info` to `calc(100vw - 176px)` ≤600 px or drop it below the corner
   buttons. Acceptance: title → Photo spots → Next ×2 → Exit, touch-only, ≤3 taps/station.
3. **Copy + floors (G4):** context-aware toast ("tap II, then Photo spots" on
   touch pointers); raise `#cmp-info`/`#spot-hint` to ≥13 px; show lifetime
   `★ n/10 stamped` line on title panel from `photoLife` (already persisted).
4. **Save identity (G5):** filename `rogersville-spot<N>-<tod>-<ts>.png` in
   compare, `rogersville-<tod>-<ts>.png` otherwise; toast the filename; wrap
   `saveShot` in try/catch → toast on failure.

### M — framing you can trust
5. **Thirds overlay + clean reset (G3):** CSS-gradient thirds grid shown only in
   photo mode (canvas-only capture keeps it out of the PNG for free); reset
   `camLook.pitch/zoom` alongside yaw on compare enter/exit (`web/game.js:2812`
   site). Optional: allow bounded drag yaw/pitch around the station anchor in
   compare with a "Reset frame" tap — keeps overlay-match honest.
6. **Tour checklist:** title/pause panel listing 10 stations with lifetime ✓ and
   per-run state, reusing `photoLife.visited` (`web/game.js:1285`) — kills the
   silent-miss problem; pair with an in-world ground ring at unvisited stations.
7. **Photo-mode contract:** pause the run clock in photo mode (mirror compare's
   pause) and keep ☀️ visible inside it, or state plainly on entry that the
   clock/light still run. Owner knob.

### L — only if S+M land and players ask
8. Station picker (list/map jump into compare — stamps stay own-motion-only, so
   no anti-cheese change), free-fly camera offset, save gallery + native share
   sheet, per-station "shoot" brief (`web/photo_spots.js:13` data already exists)
   surfaced in `#cmp-info`.

## 5. 390×844 proof steps (phone Safari / device-width emulation alone is NOT acceptance)

Pre-seed clear state: `localStorage.removeItem('rsw.photo.v1')` (+ `rsw.challenges`).
Viewport 390×844, safe-area respected. Capture screenshots per step.

1. **Title:** read the Photo spots button + lifetime line (S3). Tap Photo spots
   (touch only). Screenshot: `#cmp-info` fully readable, not under 📷/☀️ (G2/G4).
2. **Advance/exit compare (touch only):** Next twice via the compare bar (S2),
   exit; confirm pose restored and run resumable. Old build expectation: 3-tap
   II→II→Photo spots workaround (record it as the bug evidence).
3. **Framing honesty:** in compare, drag + pinch — frame must either move
   (bounded, M5) or visibly not respond with no stale jump on exit. In photo
   mode, drag/pinch must visibly reframe; thirds grid present (M5); ☀️ relight
   without exiting (M7).
4. **Stamp, touch-only:** Free skate; ride to 26 m of spot 1 (no stamp, arrow
   shows distance), then ≤25 m — toast (touch wording), Pause row `1/10`,
   reload page → `rsw.photo.v1.visited` still `[1]`. Ride through another
   station in compare only → no stamp (anti-cheese), banner says why.
5. **Trap regression (G1):** enter photo mode in a timed run, let the clock
   expire → results screen visible. Restart → HUD visible. P during photo
   mode → Pause visible.
6. **Save shot:** at a stamped compare station, Save → file named with spot +
   time-of-day + timestamp (S4), opens in Photos/Downloads; repeat-save does
   not collide; forced failure (downloads blocked) shows the failure toast.
7. **Labels:** VoiceOver/TalkBack announces Photo mode (pressed state), Save,
   Prev/Next/Exit — no "(F)"/"(C)"-only instructions.
8. Zero console errors throughout; HUD error line (`index.html:232-246`) clean.

Skipped: live-device run (CLOUD/LIGHT constraint) and any station-coordinate
accuracy check — spots' yaw/face truth is the level lane's, noted in
`docs/coverage/EXTERNAL_REVIEW_QUEUE.md`. Risk: line numbers drift fast in
`web/game.js`; re-grep the cited symbols before implementing S1–S4.

# Full Playthrough QA Gate #2 (rerun)

Date: 2026-12-14. Runner: Playwright Chromium, SwiftShader
(`--use-angle=swiftshader --enable-unsafe-swiftshader`), viewport 390x844,
`is_mobile` + `has_touch`, iPhone Safari UA. Repo root served on
127.0.0.1:8768-8772. All fps figures below are **SwiftShader software-render
readings, not phone/GPU figures**.

## Snapshot state

- At assignment start: HEAD `c806e1082a7aecbc4b9ad0347ed883bc65a38817`
  ("survival pacing audit…"), dirty: `M web/game.js`, `M web/scavenge.js`
  (diff 112 lines game.js / 6 lines scavenge.js: Photo Tour layer, banded
  survival day lengths, raid S-cap 7, scavenge fill-sort).
- File hashes at that snapshot (sha256[:16]): `web/game.js f410d5b8d133b7c1`,
  `web/scavenge.js 748c36e0c194f8fc`, `index.html 3e6c0d385d0d972f`,
  `web/base.js e47603f986add05a`, `web/photo_spots.js 6c4773d1629a280a`.
- Tree changed during the run (concurrent lanes): HEAD moved
  `c806e10 -> f95db94 -> d8bf284 -> 5802d916` (checkpoint commits);
  `web/game.js f410d5b8… -> 86759ba6c56d581a` between qa2f and qa2g;
  `web/scavenge.js` committed clean. At doc write: HEAD
  `5802d916e95addc53ed03810c453fc02c8c894a7`, dirty `M web/game.js` only
  (100 ins / 15 del). Runs qa2d/qa2f started on `f410…`; qa2g (bike gate,
  scavenge scan) ran on `8675…` = current. Started steps were finished
  per instructions; per-step tree labels below say which evidence is
  current-tree vs reused.

## Evidence runs

Prior attempt (reused where tree state matches): `%TEMP%\opencode\rsw_qa2b`
(full 8-step script, hashes_start game `6776a6ca…` -> hashes_end
`0bf53d4f…`, i.e. pre-Photo-Tour tree for steps 1/3/5/8 regions, error_count 0)
and `%TEMP%\opencode\rsw_qa2c` (targeted gaps on Photo-Tour tree: timed
ollie/manual/expiry, farm/skate/riderE, error_count 0).
Fresh this rerun: `rsw_qa2d` (title PASS + ride-in attempt, died at server
restart), `rsw_qa2f` (browser TargetClosed crash mid-drive, 0 console errors),
`rsw_qa2g` (bike gate + scavenge scan, current tree, 0 errors).

Screenshots: DOM/probe evidence primary; SwiftShader screenshots succeeded
(11-45 s each) except where noted. Key shots:
qa2b `shots/01_title.png, 01_credits.png, 02_minimap_crop.png, 03_*.png (10 veh),
04_pause_*.png, 04_riderA/C.png, 04_emote_*.png, 04_mute_*.png, 05_tod_*.png,
05_photo_*.png, 06_survival_start.png, 06_build_palette.png, 06_after_fence.png,
06_after_campfire.png, 06_gate_toggle.png, 06_death.png, 06_reenter.png,
07_over.png, 07_restarted.png, 08_*.png`; qa2c `shots/c_timed_drive.png,
c_manual_timed.png, c_over_tricklog.png, c_03_farm.png, c_03_skate.png,
c_riderE.png, c_scavenge_mid.png`; qa2d `shots/d_title.png, d_timed_ridein.png`.
Note: qa2b `04_pause_challenges.png` actually shows "Run over" (run timer
expired during step 3 in that script); challenges verified by DOM text instead.

## Per-step verdicts

### 1. Title — PASS (fresh qa2d on f410 + qa2b shot)
All entries visible, >=44px: `Begin · Survival` (324x54), `Skate · 2:00 run`,
`Free skate`, `Photo spots`, `Credits`; Best score shown. Credits panel
contains Kenney City Kit Suburban + Car Kit (CC0) and Quaternius Ultimate
Nature Pack / Simple Nature Pack (CC0), plus USGS/OSM/Census/three.js rows.

### 2. Skate timed run — PASS (supersedes qa2b FAIL; qa2c probe evidence)
- Drive: keyboard W and touch Go both move the skateboard (qa2c touch Go
  v 0 -> 3.39; qa2b W samples). HUD shows veh/speed/score/time/combo.
- Ollie + kickflip: charged ollie with steer -> air seen, toast
  `Kickflip! Ollie +297`, trickLog entry, score 297 (qa2c timed, open road).
- Manual: tail manual engaged (`Tail manual!`, kind tail), released cleanly,
  +13 pts (qa2c). qa2b's step-2 FAIL was a harness flaw (long waits let the
  120 s clock expire; ollie attempted in `over` mode) — not a game defect.
- HUD fps: present (`0 mph · 12 fps` title; 5-19 fps in play) but see M3.
- Minimap: roads/dots/player arrow; street label "Turner Lindsey" + N
  visible in qa2d ride-in shot (qa2b crop at spawn zoom shows no text label).
- Photo Tour: play-mode proximity stamp works — toast
  `Photo spot 1 ✓ (1/10) — press C to compare`, HUD guidance
  `98 m · Photo spot 1 · 0/10` (qa2d shot). Stamp-by-pure-driving not
  isolated (qa2d heading drove into a field; qa2f browser crashed) — the
  stamp check is position-only in play mode, so teleport-assisted and
  ridden arrivals are indistinguishable to it; treat as PASS for
  proximity-stamp behaviour, UNVERIFIED for unaided ride-in specifically.
  Compare-teleport non-stamp: code-verified (`photoTourStampCheck` returns
  early when `compare.active`, survival, or mode != play) but the runtime
  compare-stamp probe died with qa2e/qa2f — UNVERIFIED at runtime.

### 3. Pause — PASS (qa2b + qa2c gaps)
- 12 vehicles clickable (`on` class + rig root visible): skate, bike, car,
  pickup, suv, police, taxi, farm (qa2c), trail, longboard, ebike, atv.
  Driven after resume with dist>0 / v>0 for bike, car, trail, longboard,
  skate; farm/taxi showed dist 0.0 in short SwiftShader taps (slow frames).
- Riders A-E select (variant + aria-pressed): A Slate, B Flannel, C Hoodie,
  D Workwear, E Summer (qa2c).
- Emotes fire: EmoteWave / Point / Victory set emoteName + curAnim.
- Challenges rows listed in pause (First Blood, Kickflip, Shove-it, Grind,
  Manual, Airtime, Traffic Dodge, Top Speed). Current tree adds a
  `photoTour` row ("Photo Tour — all 10 spots", ★ when cosmeticUnlocked) —
  code-verified; runtime row capture died with qa2e.
- Mute toggles, restart returns to play, quit-to-title works (qa2b).

### 4. Photo spots — PASS (qa2b; qa2b FAIL verdict was a script expectation error)
Enter from pause (`#pause [data-cmp]` touch), spot 1/2/10 info + player
teleported to spot coords (spot 1: 1109.9,-899.2 yaw 0; spot 10:
2294.6,-2539.8 yaw 270). C-key advances spot 1 -> 2 -> … -> 10 (does not
exit — qa2b expected C-exit and marked FAIL; spec here is C-advance).
II/touch exit hides cmp-info and restores pre-compare pose (dx,dy,dh < 0.01).
Current tree appends `· ✓ stamped` / `· not stamped — ride here to stamp`
(or `inspection only` in survival) to cmp-info — runtime text on current
tree UNVERIFIED (probe died), code-verified in `compareSpot()`.

### 5. Photo mode + time of day — PASS (qa2b)
F toggles photo mode on/off (body class + `Save shot` button; exit shot
clean). T cycles ToD: Golden luma_mean 103.1 (readable, warm), Dusk 43.0,
Dawn 79.1, Noon 123.7. Golden screenshot readable (signage/trees legible).

### 6. Survival Day 1 — PARTIAL (boot/bike-gate/death PASS; scavenge earn UNVERIFIED; canvas-tap placement FAIL)
- Boot PASS: Day 1, HUD haul (SCRAP/FOOD/WATER/MEDS/FUEL/PARTS 0),
  objective "Pass the Rogersville town sign", needs HEALTH/STAMINA 100,
  HUNGER/THIRST 80; starting inventory wood 10 / cloth 6 / metal 2.
- Vehicle gate PASS (fresh qa2g, current tree): clicking Bicycle on Day 1
  keeps `vehType=skate`, toast `Bicycle unlocks on Day 2 — or reach Town
  Hall today.`
- Scavenge: **earn not proven on any run.** qa2b node extraction returned
  none (`scavenge {}`); qa2g 17-point route scan entrance->strip found
  `loot.nearby()=None` at every point (current tree); qa2c reached the
  `E / USE · Search the crate` prompt at a crate (screenshot) but no
  haul/inventory delta was recorded before that run died. See M2.
- Build: palette opens at US-72 placeholder site; fence + campfire placed
  and gate placed + toggled twice (gateState flips) — but in qa2b step 6
  and step 8 every placement used the `basePlaceAt` probe fallback after
  the canvas touch-tap at (270,420) placed nothing. See M1.
- Persistence across page reload in survival: UNVERIFIED fresh (qa2e died);
  in-session quit/re-enter same day PASS (qa2b); free-skate page-reload
  persistence PASS in step 8 (same base save store).
- Death PASS (qa2b, `state.health=0` probe): same day (Day 1), penalty
  `Lost 1 cloth` (inv cloth 6->5), emptied spots stay empty, best=1,
  "Run day 1 again" re-enters Day 1 at health 100. Quit-to-title PASS.

### 7. Results — PASS (qa2c over screen on Photo-Tour tree + qa2b)
Timer-expiry probe (`state.time=0.05`) opens Run over: Score 310 / Best 310
(qa2c), trick log `Kickflip! Ollie ×1 297 · Tail manual ×1 13 · Photo Tour
1/10`, spots/session target shown. Restart (`Skate again`) returns to play
at 2:00. qa2b zero-trick expiry also PASS (score/best 0, restart works).

### 8. Free skate persistence — PASS (qa2b)
Build at placeholder, probe-place fence (canvas tap failed, see M1),
page reload, re-enter free skate + build: pieces (fence/campfire/gate/
fence) and wallet (wood 7/cloth 5/metal 2) restored exactly.

## Issues ranked

### Blocking
- None confirmed. (Scavenge earn and canvas-tap placement would be
  blocking for a phone player if they fail for real users — both are
  "unproven / probe-only" below, hence Major pending a device retest.)

### Major
- **M1 — Canvas touch-tap does not place build pieces (probe fallback only).**
  Repro (qa2b steps 6+8, survival + free): open build at placeholder,
  select Fence in palette, tap canvas (270,420) -> piece list unchanged;
  only `__rsw.basePlaceAt(x,y)` probe placed. If the ghost follows
  touch-drag rather than tap, phone players may still succeed — needs a
  device/human retest with drag. Evidence: qa2b `place_fence.method`,
  `06_after_fence.png` was probe-placed.
- **M2 — Scavenge earn unproven; route scan finds no node.** qa2g (current
  tree): 17 teleports along entrance->strip line, `nearby()=None` at all;
  qa2b InstancedMesh extraction found 0 nodes; qa2c screenshot shows the
  crate prompt reachable once. Either nodes sit off that line (scan
  misses them) or `nearby()` radius/registration is broken. Retest with
  node coords from `loot.serialize()`/scene dump, then hold E and assert
  haulWeight increases.
- **M3 — HUD fps counter does not match true frame rate (SwiftShader).**
  qa2b true RAF: title 0.5 fps, skate drive 1.6 fps, title-after-reload
  1.0 fps over 6-8 s windows, while HUD line read 12-19 fps. HUD counter
  appears to measure game ticks, not rendered frames, under SwiftShader.
  Label all readings SwiftShader; re-measure on device before any perf claim.

### Cosmetic / notes
- Minimap street labels only visible at some zooms (qa2b spawn crop:
  roads/dots only; qa2d shot: "Turner Lindsey" + N). 
- qa2b `04_pause_challenges.png` mislabelled (shows Run over; DOM used).
- Farm/taxi drive dist 0.0 in short taps (SwiftShader frame starvation,
  not a click failure — rig `on` + rootVis true).
- Timed-run clock expires during long SwiftShader waits (qa2d ride-in:
  120 s run drained while driving at ~2 fps HUD). Harness artefact; on
  device the run is 2:00 of real time as designed.

## FPS readings (all SwiftShader, Chromium, 390x844)

| Where | HUD line | True RAF fps |
|---|---|---|
| Title after load (qa2b) | 14 fps | 0.5 (4 frames / 8 s) |
| Skate drive (qa2b) | 12 fps | 1.62 (13 / 8 s) |
| Title after reload (qa2b) | 13 fps | 1.0 (6 / 6 s) |
| Timed play samples (qa2c) | 5-13 fps | — |
| Ride-in shot (qa2d) | 2 fps @ 12 mph | — |

## Error summary

Console/pageerror/requestfailed/http>=400 errors: **0** across completed
runs (qa2b 0, qa2c 0, qa2d title 0, qa2g 0). Harness losses (not game
errors): qa2d/qa2e killed by server restarts; qa2f Chromium TargetClosed
crash mid-drive (~57 s after teleport, concurrent lanes active); qa2g
first launch aborted on a script typo (fixed, rerun clean).

## Unverified list (needs device or next gate)

1. Unaided ride-in Photo Tour stamp (no teleport assist).
2. Compare-mode stamp suppression at runtime + current cmp-info stamped text.
3. Scavenge earn (haul/inventory delta) — M2.
4. Canvas tap-vs-drag build placement on touch — M1.
5. Survival page-reload persistence (free-skate reload PASS in step 8).
6. Pause `photoTour` challenge row rendering on current tree.
7. Real-device fps / phone Safari performance (all readings SwiftShader).

# SWARM3 — Sustained-load / thermal / battery audit (2026-12-14)

Scope: `web/game.js` (+ `daynight/scavenge/survival_hud/objectives/base/entrance/instancing.js`)
at HEAD `85415a4` (working tree `a2ffe75` checkpoint). Static audit only — no
browser run, no device measurement (cloud/light lane). FPS-meter honesty is the
sibling lane's; this file covers what happens over 10–30 min phone sessions.

## Verdict: **CONCERNS — not proven sustainable on a phone**

Nothing here leaks unboundedly per frame (entity counts are capped, the day/night
and camera code deliberately reuse temporaries), and suspend via
`visibilitychange` exists. But the shipped load profile is "maximum from t=0,
one-way governor, no shedding, menus/paused still render, audio never sleeps":
on a thermally limited phone the expected curve is *heat-up in minutes 1–4 →
governor ratchets to its floor → stays there forever at full simulation cost*.
That is a battery/heat failure mode, not a crash — and only a 10-min on-device
soak (proof bar below) can clear it. Do not call the phone perf done on
short desktop/headless checks.

## Glossary (6)

- **Thermal throttle** — the phone's OS/SoC lowers CPU/GPU clocks when the
  device heats up; sustained frame cost that was fine at minute 1 costs more
  (or drops fps) at minute 10 at the *same* scene.
- **Governor ratchet** — a quality governor that only steps down (pixel ratio →
  shadows off) and never steps back up within a session.
- **GC churn** — short-lived objects allocated per frame, forcing the JS garbage
  collector to run (and occasionally pause) more often the longer you play.
- **Load shedding** — under sustained load, cutting *work* (update rates, entity
  counts, redraws), not just resolution.
- **Suspend/resume cost** — what a hidden tab / locked phone / paused game still
  burns, and the hitch on the first frames back.
- **Soak test** — a timed continuous play session (≥10 min) with periodic
  readings, used to expose drift that a 30-second profile cannot see.

## Per-frame allocation / work inventory (60 fps play unless noted)

| Subsystem | Cadence | Evidence | Alloc / churn per sec (est.) |
|---|---|---|---|
| Player collision `pushOut` (+`pushOutExtra`) | 3 offsets ×2/frame + per enemy | `game.js:6336-6357, 3801-3871` | New `[dx,dy,hit]` array per call ≈360/s player, +≤1080/s swarm; **linear scan over all `town.buildings`** (`3803`) every call — CPU heat every frame |
| Traffic (12 cars) | every frame | `game.js:1786-1899, 1678-1681` | `trafficEdgeDir` returns a fresh 2-array **twice per car per frame** ≈1440/s; `.filter()` alloc only on edge change (`1831`, rare) |
| Pedestrians (8 walkers) | every frame | `game.js:1933-1941, 2032-2050` | `pedPointAt` returns a fresh object per ped per frame ≈480/s; 8 `AnimationMixer.update` |
| Player rig animation | every frame | `game.js:1436-1497, 1153-1163` | Clean: `playClip` early-outs on same clip; `mixer.update(dt)` only. **But runs when paused/title too** (see Risk 2) |
| `updateHud()` | every frame | `game.js:5484-5537` | ~6 `textContent` string writes + `toLocaleString()` + `classList.toggle` + linear scans of `PHOTO_SPOTS`/`grindSpots` per frame; survival HUD inside is correctly throttled to 5 Hz (`5541-5545`) — the main HUD is not |
| `syncHaulToInventory()` | every frame in play | `game.js:6417, 4352-4367`; `scavenge.js:375` | `loot.inventory()` spread-copies `{...inv}` every frame + `Object.keys/entries` + fresh `gain/spend` objects — **even when nothing changed** |
| Minimap | 10 Hz or >5 m moved | `game.js:2169-2174, 2079-2166` | Full canvas redraw (all roads/water/building landmarks in window) up to 10×/s sustained |
| Day/night | every frame | `daynight.js:93-148`; `game.js:6454-6455` | Exemplary: one reused `Vector3` offset, `Color.copy().lerp()` in place, no per-frame allocation. Colour writes happen most frames as progress advances — cheap, fine |
| Camera | every frame | `game.js:6556-6557` | Exemplary: `camPos/camTarget` reused, no scratch vectors |
| Descent of `update()` physics | every frame | `game.js:6145-6553` | Mostly scalars; fresh `offs` array per frame (`6334`), `manual`/`grind` objects only on transitions |
| Audio one-shots | on events (ollie/land/grind/bike ticks) | `game.js:5636-5662, 5776-5789` | `BufferSource+Filter+Gain` (and `Oscillator+Gain`/note) per burst; bike chain tick fires at crank cadence (`5686`). Nodes stop cleanly; churn is bounded but continuous while biking/grinding |
| `rollSound()` | every frame (via `tickUi`, `6917`) | `game.js:5666-5721` | ~8 `setTargetAtTime` timeline events/frame ≈480/s queued forever once audio exists; fresh `{car:[…],…}` literal per frame in cars (`5693`) |
| Swarm (night) | per frame, cap 18, spawn/4.5 s | `game.js:6720-6826` | `makeHollow`: **8 new `BoxGeometry` per spawn** (`6733`); disposed on kill/clear (`6747-6751`) — shared materials correctly kept. Per-frame `pushOut` array per enemy (above) |
| Persistence | event-driven (good) | `game.js:131,1278,1303,4240,4330` | `localStorage.setItem(JSON.stringify(…))` on best/pause/objective/dawn only — **not** per frame. Dawn/day rollover does several writes (`6430-6452`) once per cycle |
| Objectives / scavenge proximity | every frame | `objectives.js:55-91`; `scavenge.js:339-363` | Clean: scalars + 5 m-bucket callback gating; scavenge only repaints on state change |

Entity ceilings (the good news): traffic fixed at 12 (`TRAFFIC_N`, `1626`),
walkers 8 (`PED_N`, `1905`), swarm cap `min(18, 3+day*2)` (`6782`),
`buildSoundLog` capped at 50 (`5728-5729`). No per-frame texture decode or
entity-array growth — textures are `CanvasTexture`/`TextureLoader` at load only
(`284, 2576, 3098, 3241, 3287`). The sustained-load problem is churn + heat,
not unbounded growth (one exception: Risk 5).

## Top 5 long-session risks

1. **One-way governor, no load shedding, no recovery** — `tickGovernor`
   (`game.js:2202-2223`): after 4 s below 28 fps it steps pixelRatio
   `[init→1.5→1.25→1]` then shadows off, and **never steps back up** except on
   vehicle change (`resetGovernor`, `2191-2200`, called at `3932`). Once the
   phone thermally throttles to the floor it stays at the floor — yet keeps
   paying full sim cost: 12 traffic cars, 8 ped mixers, 10 Hz minimap, 60 Hz
   HUD writes. Starting point is also maximal: `powerPreference:
   'high-performance'`, `antialias: true`, PCFSoft shadows 1024², pixelRatio
   1.5 on coarse pointers (`258-261, 300`). Expected symptom: phone hot by
   minute ~5, fps pinned at floor settings with no further relief, battery
   drain unchanged.
2. **Paused/title still renders and animates** — `frame()` (`6903-6920`) runs
   `update()` (early-returns when not `play`, `6146-6149`) but then still calls
   `tickPlayerAnimations` (mixer advances, `1496`), `updateHud`,
   `tickMinimap` and `renderer.render` **every rAF in every mode**. A paused
   phone left face-up burns full GPU rendering the frozen scene behind the
   pause panel indefinitely. This is pure battery with zero gameplay return,
   and it heats the device before the next run even starts.
3. **Audio graph never sleeps; per-frame parameter spam** — persistent loops
   (3 noise chains + engine saw + LFO) are started once (`5596-5622`) and never
   stopped or suspended; `pauseGame`/`visibilitychange` (`5966-5976`,
   `4078-4080`) do not call `ctx.suspend()`. When backgrounded the audio thread
   keeps processing silent loops; when paused-but-visible,
   `rollSound` still queues ~8 `setTargetAtTime` events/frame (`5675-5717`)
   even with all gains at 0. On iOS Safari this class of waste is also the
   known route to eventual audio-thread jank in long sessions.
4. **Collision scan + GC churn compound thermal step-downs** — `pushOut`
   linear-scans every building footprint every call (`3803-3828`) despite a
   spatial `Grid` existing at build time (`3401, 3420` — local to
   `buildWorld`, not retained for runtime). Combined with the per-frame
   array/object churn in the inventory above (≈3–4k short-lived objects/s in
   survival night combat), the cost is not a leak but *heat*: the majority GC
   runs more often exactly when clocks are lowest, producing late-session
   stutter that a fresh-profile never sees.
5. **Slow leaks / resume-state gaps (bounded but unbounded-one)** —
   `state.trickLog` pushes per landed trick (`5392`), cleared only in
   `startRun` (`5811`): a single endless survival session grows it (and the
   end-of-run sort/render at `71-81`) without bound. `swapRiderVariant`
   removes the old skinned rider without disposing its geometry/materials
   (`1183-1185`) — repeated rider swaps leak GPU buffers until reload.
   Suspend/resume: `visibilitychange` pauses (`4078`) and dt/clockDt clamps
   (`6904-6906`) prevent a physics/time jump on return — good — but there is
   **no `pagehide` save** (a killed tab loses haul since the last event-driven
   save) and the resume frame's fps sample (capped 0.5 s → "2 fps", `6909`)
   drags the EMA the governor reads.

## Recommended slices (S ≤ ½ day · M ≤ 2 days · L larger)

- **S1 — Sleep when not playing.** In `pauseGame`/hidden: `audio.ctx.suspend()`;
  in `resumeGame`: existing `initAudio()` resume path suffices. In `frame()`,
  skip `tickPlayerAnimations`/`tickMinimap`/`updateHud` writes and
  `renderer.render` when `state.mode !== 'play'` and the previous frame was
  already presented (track a dirty flag; compare-screen still renders).
  Fixes Risks 2–3 mostly. Owner: gameplay/engine programmer.
- **S2 — Kill the easy churn.** Out-parameter scratch for `pushOut` result and
  `trafficEdgeDir`; hoist `pedPointAt` result into a reused object; gate
  `syncHaulToInventory` on an inventory version counter (scavenge bumps it on
  change); dirty-check `updateHud` text writes and throttle to 10 Hz like the
  survival HUD. Fixes most of Risk 4's allocation half. Owner: engine
  programmer.
- **S3 — Governor learns to recover + shed.** After ≥10 s above 40 fps, step
  pixelRatio/shadows back up one notch (hysteresis prevents oscillation);
  beyond the current floor, shed work instead: minimap 10 Hz→2 Hz, freeze
  mixers for peds >300 m, stagger traffic updates to alternating 30 Hz halves.
  Fixes Risk 1. Owner: engine programmer (budgets: technical-director).
- **M1 — Spatial collision.** Retain the build-time building `Grid` (or rebuild
  an equivalent rect hash at load) and make `pushOut` query only nearby
  footprints; cache `pushOutExtra` bboxes instead of recomputing min/max per
  call (`3840-3846`). Owner: engine programmer.
- **M2 — Pool swarm geometry + cap trickLog.** Share 8 static `BoxGeometry`s
  across Hollows (dispose only on final clear); coalesce `trickLog` into the
  existing buckets or cap at, say, 500 entries. Owner: gameplay programmer.
- **L1 — Session thermal budget.** Probe what's available (Battery API level/
  charging where exposed; no web thermal API on iOS) and adopt an explicit
  "10-min budget": target fps floor the governor defends, with the S3 ladder
  as the mechanism. Treat any per-session unbounded array as a defect. Owner:
  technical-director decides budget; engineer implements.

None of these need new assets or engine changes; all are `web/game.js` (+ tiny
`scavenge.js` version counter) edits.

## Proof bar — 10-minute soak protocol (phone-required)

Run on the **target phone (iOS Safari, portrait)** — desktop/headless numbers
do not satisfy this. All readings logged to a file/note with timestamps;
screenshots of each HUD reading are acceptable evidence.

1. **Cold start, free skate 10 min continuous** moving through downtown →
   Turner Lindsey (mix of dense/sparse). Every 60 s record: fps (HUD),
   pixelRatio step + shadow state (governor log), device warmth (qualitative:
   cool/warm/hot), battery % (Settings → Battery, note %/10 min).
2. **Survival night soak 5 min of that window** (or `--scout-demo`/`--claim-demo`
   style staged night if progression blocks it — label staged honestly):
   record enemy count, fps, and whether stutter grows minute-over-minute.
3. **Pause drain test:** pause, leave phone face-up 3 min. Record battery %
   before/after and warmth. Pass: near-zero drain, device cooling.
4. **Suspend/resume ×3:** lock phone 60 s mid-run, unlock; note first-frame
   hitch, clock continuity (no time jump), audio state (silent correctly,
   resumes on tap).
5. **Memory readings** at 0/5/10 min via WebKit Web Inspector → Memory
   (`performance.memory` is Chromium-only — do not report it as Safari data):
   heap/documents must be flat within noise after minute 2; `renderer.info`
   (geometries/textures) must not grow between minutes 5 and 10.
6. **Pass bar:** (a) fps at minute 10 ≥ 80% of minute-1 fps *at the governor's
   settled settings*, with no new step-downs after minute 5; (b) battery
   ≤ ~8–10% per 10 min active play (report actual; escalate to
   technical-director if higher); (c) pause drain ≈ 0; (d) no monotonic memory
   growth; (e) device warm-not-hot and *cooling* during the pause test.

Until this protocol runs on device, phone performance status stays
**NOT ASSESSED for sustained load** regardless of short-run fps.

---
Skipped: live device/browser measurement (by lane instruction) and the fps-meter
honesty audit itself (sibling lane; governor *consumption* of the EMA is noted
where it affects thermal behaviour). Risk: all per-second allocation estimates
are static-code arithmetic, not profiler counts — treat magnitudes as
order-of-magnitude until the soak's memory readings confirm them.

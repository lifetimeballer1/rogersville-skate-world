# SWARM 2026-12-14 — Audio design audit (synth-only, phone web build)

Scope evidence: targeted grep/read of `web/game.js` (audio block :5570-5793,
raid telegraph :4913-4942, call sites) and `web/base.js` (no audio) in the local
`rogersville-world` mirror — the cloud repo path was permission-blocked in this
harness, so mirror≈cloud identity is **unverified**. No Blender/browser/device
test, no audio files created, no code edited.

## Verdict

**CONDITIONAL PASS — ship-safe, ears-optional, survival readability not yet sonic.**
The synth-only constraint is fully met: zero audio assets, zero download weight,
iOS-gesture-safe init, and audio can never break a run (all guarded, `audio=null`
fallback; AGENTS: “audio is always optional”). Strengths to keep: one persistent
graph built once on the Play tap (`initAudio`, `startRun`:5802), looped noise
chains managed per-frame by `rollSound` (skate roll, bike tyre + crank-synced
chain ticks, shared saw engine + idle LFO, nearest-car traffic whoosh ≤25 m),
layered one-shots (`noiseBurst` + pitch-drop `thump` + note sequences) for
ollie/land/bail/point/start/pause/end, and extensive build feedback
(place/remove/repair/gate/error, `sound()` :5726+, call sites :4396-4679) with a
headless `buildSoundLog` probe that records invocation even with no device.
Gaps below are enhancements to readability/feel, not blockers — *except* that the
raid telegraph currently has no audio path at all (Gap 1).

Current approach, precisely: one generated 1 s white-noise `AudioBuffer`
(`Math.random`, :5593-95) looped through biquad filters; one sawtooth engine
oscillator + lowpass + 9 Hz sine LFO; a few triangle/saw one-shot oscillators.
No `.ogg/.mp3/.wav`, no `new Audio()` in `web/` (grep: none). Everything sums
mono into one master `GainNode` = 1.0 → destination. No compressor, limiter,
analyser, panner, or ducking (grep: none). Mute = keyboard **M** only
(:3992, :5629-32); no touch mute button found in `web/`.

## Glossary (7)

- **Diegetic / non-diegetic** — diegetic sound exists in the world (skate roll,
  engine); non-diegetic is added for the player only (raid warning earcon,
  UI `start`/`point` notes).
- **Soundscape** — the whole layered result at a moment: loops + one-shots +
  ambience, as heard in a place/state; here currently only vehicle/traffic loops.
- **Ducking** — briefly lowering background layers (traffic/ambience) under a
  priority sound (raid sting, bail) so it cuts through; absent here (one master).
- **Loudness (LUFS/RMS)** — perceived level measured e.g. LUFS (BS.1770) / RMS;
  “RTFS” is not a standard loudness unit — there is no analyser/meter in code,
  so no level is currently proven on any device.
- **Synthesis (oscillator/noise vs sample)** — generating sound live
  (oscillator waveforms + filtered generated noise, as here) vs playing a recorded
  file (sample); synthesis costs 0 KB of assets, samples cost download weight.
- **Spatialization / panning** — placing a sound left/right (and ideally
  distance/HRTF) to match its world position; here traffic is mono-centred,
  distance-only gain.
- **Earcon** — a short learned sonic icon (note pattern/timbre) meaning one
  event, e.g. `build-error` saw pair vs `build-repair` rising pair.

## Top 5 audio gaps

1. **Raid telegraph is visual-only (highest value).** Golden (day-progress ≥0.5)
   and Dusk (≥0.75) warnings in `raidTelegraphTick` (:4915-42) and the resolution
   in `resolveRaidNight` (:4909-10) call only `raidSay()` — DOM banner/objective
   text. No `sound()` call, no sting. A player watching the road (the normal
   case on a phone) can miss “Tonight: N raiders… Repair or run.” Raiders are
   abstracted (no actors in E1), so a non-diegetic earcon is the one channel
   that can escalate urgency eyes-off; right now the two warnings are sonically
   identical to nothing at all.
2. **Day/night soundscape is flat.** `web/daynight.js` has zero audio; `rollSound`
   takes no time-of-day input. Noon, midnight, and a raid night sound the same
   (skate noise + traffic). No wind/crickets/dawn shift, no transition cue, so
   night stakes and stealth/readability get no sonic support.
3. **Skate SFX: roll is one-trick, grind is a blip.** Roll = single bandpass
   noise by speed only (:5674-76) — no surface (asphalt/grass/dirt/indoor),
   push cadence, or rattle variation. `sound('grind')` is a 0.18 s burst + two
   notes at entry only (:5750-51, call sites :6262/:6380); a long grind/manual
   then plays *silence* — no loop, no speed/combo pitch, and the follow-up
   landing is the generic `land`. Duration of the trick is inaudible.
4. **Build feedback: complete coverage, weak material identity.** Every path
   fires (place/remove/repair/gate/error + affordability refusals), but all
   share one grammar (bandpass noise + thump + generic notes at similar level
   :5752-72): fence vs workbench vs campfire sound alike, so confirmation is
   success-vs-error only, not *what* you placed, eyes-off. The saw `build-error`
   at master 1.0 may also be harsh on a phone speaker with no limiting.
5. **Mix, space, and phone control.** (a) No ducking/compressor/limiter,
   master fixed at 1.0: loops (~0.14 skate + ~0.15 engine + ~0.14 traffic) plus
   a 0.3-peak bail sum can clip/harsh. (b) No panning: a traffic pass-by swells
   but never crosses left→right (`StereoPannerNode` absent). (c) Mute is
   keyboard-M only with no persisted preference (`muted=false` on load) — on
   the primary phone target the player must use hardware volume. (d) Nothing
   meters loudness, so (a) is currently unverifiable except by ear on device.

## Prioritized slices (all synth-only, 0 new asset bytes)

**S — small, do first**
- **S1 Raid earcons:** add `raid-golden` (two rising notes), `raid-dusk`
  (faster/higher urgency), `raid-hit` sting to the existing `notes` table;
  call from `raidTelegraphTick` crossings and `resolveRaidNight`. ~20 lines.
- **S2 Touch mute:** ≥44 px HUD button wired to existing `toggleMute()` +
  persist `muted` (localStorage), keep M. Silences the phone-control gap.
- **S3 Safe master:** one `DynamicsCompressor` (gentle ratio, fast-ish attack)
  between master and destination, master ≈0.9. Protects phone speakers from
  summed peaks; verify no pumping on engine idle.
- **S4 Grind loop:** persistent bandpass-noise chain (same `loopNoise` pattern
  as skate) at ~2400 Hz, gain ∝ grind speed while `grind`/manual active;
  keep the entry tick. Turns Gap 3’s silence into duration feedback.
- **S5 Night ambience bed:** one persistent filtered-noise loop (wind) +
  sparse synth cricket chirps (short high sine pulses, scheduled in
  `rollSound`), gain driven by day-progress, ≤~0.03 so it sits under skate.

**M — medium**
- **M1 Manual ducking:** split master into amb/traffic vs hero (raid/bail/
  build-error) gains; on hero one-shots, duck the amb side ×0.4 for ~300 ms
  via `setTargetAtTime`. Pairs with S3.
- **M2 Traffic panning:** `StereoPannerNode` on the traffic chain, pan from
  signed relative bearing of the nearest car; left→right pass-bys become
  locateable.
- **M3 Material/surface timbre:** build-place filter freq/Q and skate-roll
  bandpass centre/gain vary by piece type (wood/stone/metal) and ground
  surface if that data is reachable at the call site (verify plumbing first).
- **M4 Combo pitch ladder:** scale `point`/`grind` note freqs by combo
  (capped, e.g. ×(1+0.06·combo)) so x8 is *heard* rising.

**L — large / only if pillars demand**
- **L1 Zoned adaptive soundscape:** downtown traffic density vs rural
  birds/wind by area; interior muffle via a toggleable global lowpass.
  Needs zone/surface data plumbing; watch phone CPU (persistent nodes only).
- **L2 Loudness QA harness:** `AnalyserNode` + RMS logging per kind (extend
  the `buildSoundLog` pattern) with internal targets (hero peaks below
  clipping, loops well under heroes), checked on a real phone speaker.
- **L3 Synth music layer — explicitly deferred:** generated pads/arpeggios
  risk annoyance and CPU for no proven pillar need; samples remain excluded
  by the phone-weight constraint regardless.

## Proof bar — what the user must hear on a phone

On the phone browser, speaker (not headphones), after the Play tap, eyes-off
where stated:
- Start earcon (520/660/880) within ~0.3 s, clean, no blast; roll noise rises
  with speed and stops in air, grind, pause, and on vehicle switch (no stuck
  loops, no console errors — audio stays optional per AGENTS).
- Ollie pop ≠ land thud ≠ bail distinguishable blind; grind now *sounds for
  its whole duration* and pitch/level tracks speed (after S4/M4).
- Raid night (day ≥4): golden warning is a distinct two-note earcon audible
  over rolling/traffic, dusk warning is audibly more urgent, resolution has
  its own sting — player can state the threat without looking at the banner.
- Build: place/remove/repair/gate/error each identifiable blind; after M3,
  wood vs stone vs metal place timbres differ.
- Night stopped still: ambience bed/crickets audible; dawn audibly recedes.
  Traffic pass-by swells and (after M2) crosses left→right on stereo audio.
- Bail + engine + traffic together: no harsh clipping/distortion on the
  phone speaker; tapping mute silences everything in <100 ms and it stays
  muted across a restart (after S2).
- Invocation logs (`buildSoundLog`) are *not* proof of audibility — only the
  device listen above is. This audit did not perform it (cloud/light scope).

Skipped/not checked: device listening, loudness measurement, surface/zone
data availability for M3/L1, cloud-repo identity vs this mirror.
Risk: adding a compressor/ducking (S3/M1) without the phone listen in the
proof bar could pump or bury quiet loops — verify on device before calling
any slice done.

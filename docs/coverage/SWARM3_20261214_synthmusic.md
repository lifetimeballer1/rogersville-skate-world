# SWARM3 2026-12-14 — Generative synth music feasibility (design only)

Scope: junction `rogersville-world` only, HEAD `93fc92e` (boss batch1,
master compressor landed). Design only — no code edited, no browser/device
run. Synth-only, zero asset bytes, no copyrighted melodies: every pitch
below is generated live from oscillators/noise already in the graph.
This is the approval gate the audioset lane deferred to
(`SWARM3_20261214_audioset.md`: "No Music slider — there is no music
source", L-slice "then and only then a `musicGain` bus").

## Verdict: FEASIBLE with conditions — approve S now, M conditional, L deferred

- **S (night wind-harmonics bed, below) is approved for implementation**
  when the audio lane next opens `web/game.js`. It reuses the already-specced
  S5 night-ambience design, adds two chord-tuned resonant noise harmonics,
  needs no slider of its own, and cannot be mistaken for a song.
- **M (day/night pad)** is feasible cheaply (continuous gliding
  oscillators, no scheduler) but must not land before the audioset S slice
  (buses + `rsw.audio.v1` persistence). The first pitched music must ship
  in the same change as its own `music` bus + Music slider — music with
  only the master mute as its off switch is not acceptable.
- **L (generative melody/arpeggio)** is technically easy and product-wise
  the riskiest layer (loop recognition, masking, fatigue). Deferred until
  M passes the 10-minute device listen in §6. Nothing in M requires it.

The hard constraint is not CPU (small, §3) — it is **fatigue**: a 10-minute
session plays a 64 s chord cycle ~9 times on a phone speaker under a fast
compressor. Every parameter below is chosen to be boring in the literal
sense: slow, low, midrange, no melody, no beat.

## Glossary (6)

- **Bed** — a continuous, low-level background sound layer with no
  events in it (wind, a held chord). The unit this design ships; a bed
  that stops being noticed is working.
- **Pad voice** — one persistent oscillator holding one chord tone.
  Voices are created once in `initAudio` and never re-created, matching
  the existing loop/engine pattern (`game.js:5600-5624`).
- **Glide** — a chord change made by gliding oscillator frequencies
  (`setTargetAtTime`, tau ≈1.2 s) instead of stopping/starting notes.
  No envelope clicks, no note onsets to schedule, no churn.
- **Pedal** — one voice that holds the root (D) through every chord of
  a cycle. The pedal voice does not glide; the other three do.
- **Chord-safe voicing** — a chord built only from root/3rd/5th/9th of
  the key's diatonic set, voiced inside 220–440 Hz, so any glide between
  consecutive chords passes through consonant intermediate pitches and
  no voice ever plays a pitch outside the key.
- **Governor notch** — one step of the auto-quality governor
  (`game.js:2177-2224`: pixelRatio down, then shadows off at sustained
  fpsEma <28). Music voices are dropped at a notch, never added.

(Ducking, bus, headroom: as defined in the audioset doc glossary.)

## 1. Current audio graph audit [C] (line refs at `93fc92e`)

| # | Fact | Evidence |
|---|---|---|
| 1 | Gesture-gated, built once: `initAudio()` on the Play tap (`startRun` :5806), resumes if suspended; failure → `audio = null`, game continues. No context can exist before a user gesture — **title-screen music is therefore impossible under the iOS rule the code already obeys** | `game.js:5572`, `:5583-5631`, catch `:5628-5630` |
| 2 | **Compressor now landed** (the audioset audit at `80d325f` predates it): master gain → `DynamicsCompressor` (threshold −18, knee 24, ratio 8, attack 0.003, release 0.24) → destination. A continuous pad feeds this compressor permanently — pumping risk R3 | `:5592-5596` |
| 3 | Still exactly one bus. Loops, engine, `noiseBurst`, `thump`, and note one-shots all connect straight to `master`. No `musicGain`, no World/Effects split, no AnalyserNode | `:5606`, `:5622`, `:5649`, `:5664`, `:5789` |
| 4 | Persistent sources reusable as-is: 1 s white-noise buffer shared by skate/bike/traffic `loopNoise` chains; one saw engine + 9 Hz LFO. All gain-managed per frame in `rollSound`, gated `state.mode==='play' && ctx.state==='running'` — pause/over/interruption silence everything automatically. Any bed must enter through this same gate | `:5597-5624`, `rollSound` `:5670-5725`, gate `:5674` |
| 5 | One-shot vocabulary already exists and must stay on top: `noiseBurst`/`thump`/`sound(kind)` earcons (ollie/land/bail/grind, build-*, start/pause/end), frequencies 70–1320 Hz, peaks 0.05–0.3 | `:5640-5797` |
| 6 | Mute is still keyboard-only, ephemeral, and restores a hardcoded 1.0: `muted=false` every load, **M** only, ramp tau 0.03. No touch button, no persistence, no slider — audioset §2/§5 S-slice not yet in code. Unfixed restore-to-1.0 (`:5635`) is a prerequisite for any always-on bed | `:5573`, `:5633-5637`, key `:3992`-area |
| 7 | No music, no ambience bed, no wind in code today (grep zero hits for `music`, `ambGain`, `cricket`, `chirp` in `web/`). The S5 night bed in `SWARM2_20261214_audio_impl.md:211-268` is specced, not landed | grep `web/game.js` |
| 8 | Day/night input for a bed already exists and is audio-free by design: `survival.night.getProgress()` 0=dawn … 1=night (`web/daynight.js:162`), written every survival frame (`game.js:6465`). Outside survival it stays at the 0.25 noon default (`daynight.js:71`), so "day" parameters apply to timed/free runs with no new plumbing | `daynight.js:1-11,71,162`; `game.js:6465` |
| 9 | Mode signals for intensity are already in scope in `rollSound`: `state.mode`, `state.survival`, `state.timed`, `buildMode`/`photoMode` flags (photo never in timed/survival, `:4221`), `player.type/v`, `trick.air`, `grind`, and survival swarm state (`swarm.active`, `enemies.length`, `:5558-5561`) | as cited |
| 10 | Governor steps only pixelRatio then shadows (`:2203-2224`), resets on vehicle change (`resetGovernor` `:2192`). It knows nothing about audio; a music-voice drop hooks `govStep`/`govShadowOff` read-only | `:2177-2224` |
| 11 | Captions today are DOM text independent of audio (toasts, raid banner); there is no caption system and no `aria-live` in `web/`. Music carries no information, so it must never acquire a caption (see §4) | audioset §3; grep zero `aria-live` |
| 12 | Synth-only invariant holds: generated noise + oscillators only, no media files, no `new Audio()` | `:5597-5624`, `:5765-5793` |

## 2. Feasibility per approach [T]

| Approach | What it is | Verdict | Why |
|---|---|---|---|
| **A. Wind-harmonics bed** | Existing S5 wind loop (looped noise → lowpass 380 Hz) + 1–2 extra `loopNoise` bandpass chains tuned to chord root/fifth harmonics (Q≈8–14), gains 0.005–0.012, slow gain wander. No pitched oscillator, no melody | **Feasible — ship as S** | Reuses the exact `loopNoise` factory (`:5600-5608`); zero new patterns, zero scheduler, reads as night air with a faint tonal halo. Night/survival only, so its blast radius is one mode |
| **B. Gliding pad** | 4 persistent oscillators (1 pedal + 3 chord voices), triangle/sine, one shared lowpass, frequencies glided chord-to-chord via `setTargetAtTime`. 64 s cycle | **Feasible — ship as M, gated** | Same create-once/manage-per-frame pattern as engine; chord advance is one clock check per `rollSound` call. CPU is render-thread oscillator cost only (§3). Gated on audioset buses/slider (§5) |
| **C. Generative pluck melody** | Scheduled short triangle notes from a pentatonic set, seeded RNG walk, lookahead scheduler | **Deferred to L** | Needs a scheduler (timer + `ctx.currentTime` lookahead), per-note node churn, and is the layer most likely to be recognised as "the same tune again" by minute 5 and to mask earcons. Nothing in A/B needs it |
| **D. Arpeggio/percussion sequencer** | Stepped 8ths/16ths, noise hats, kick from `thump` | **Reject for now** | A beat fights the game's own rhythm (roll/grind/engine), maximises fatigue and compressor pumping, and implies a music-first product the game is not. Revisit only if M passes and L is pulled |
| **E. Offline-rendered loop** | `OfflineAudioContext` render a 64 s loop at boot, play as `AudioBufferSourceNode` | **Feasible, not chosen** | Near-zero runtime CPU after render, but inflexible: mode intensity/day-night crossfade need gains anyway, a baked loop is effectively an asset (audit/licence surface grows for zero benefit), and seamless-loop defects are hard to fix by ear. B achieves the same with less machinery |
| **F. Noise-only ambience** | More filtered-noise loops (birds day, wind night) with no tonal content | **Feasible, fold into S** | Proven pattern; day birdsong chirps are S5's cricket mirror. Folded into S as the day half of the bed rather than a standalone music claim |

## 3. Proposed bed design (M) with parameter table

**Graph addition** — created once inside `initAudio` beside the engine
(`:5625-5626` object extended), routed to a new `musicGain` inserted
between pad and master (audioset graph, §2 of that doc):

```
pad osc[4] (glided) ─┐
wind/harmonics (S) ───┴→ padLP → musicGain → master → compressor → dest
```

No new context, no new buffers, no scheduler thread. `rollSound` gains
one block: compute intensity scalar (§4 table), advance chord clock,
`setTargetAtTime` the 3 gliding voices + `musicGain`. That is the same
per-frame automation cost class as the 8+ calls `rollSound` already makes.

**Chord-safe cycles (original, generic diatonic sets — no melody):**

- Day (timed/free + survival day): **Dadd9 → Aadd9 → Bm9 → Gadd9**
  (I–V–vi–IV in D), 16 s per chord, pedal D held throughout.
- Night (survival, `night01` → 1): **Dm9 → B♭add9 → Fadd9 → Cadd9**
  (i–VI–III–VII in D minor), pedal D held; the third voice movement is
  the day/night difference. Crossfade is automatic: at dusk the pedal
  stays, the other voices glide to the night set over the same 3.5 s
  glide, driven by `night01` blending target frequencies (§1 #8).

**Parameter table** (starting points for device tuning, not measured values):

| Parameter | Day | Night | Guardrail |
|---|---|---|---|
| Voices | 4 (1 pedal sine + 3 triangle), 220–440 Hz, root/9th/3rd/5th | same count, night set | Nothing below 220 Hz: phone speakers cannot reproduce it, it only feeds the compressor and fights the engine saw (60–220 Hz) |
| Chord duration / cycle | 16 s / 64 s | 16 s / 64 s | Cycle ≥48 s mandatory; 64 s chosen so ~9.4 cycles fit a 10-min session — still the top fatigue risk (R1), mitigated by omission below |
| Cycle variation | Every 3rd cycle, drop the 9th voice gain to 0 (open fifth→root/3rd/5th only) and/or shift top voice +octave | same | Built-in, needs no RNG: `cycleCount % 3` |
| Glide | `setTargetAtTime(freq, t, 1.2)` on 3 voices; pedal untouched | same | Never `linearRamp`/step changes (clicks, R6); never stop/start oscillators |
| Detune / chorus | One voice detuned +5 cents, slow detune LFO 0.07 Hz, depth ±4 cents | depth halved | Wider/faster beating is the classic pad fatigue source (R2); if the listen reports shimmer-annoyance, delete the LFO first |
| Pad lowpass | 1100 Hz | 750 Hz | Keeps pad under skate-roll band (800–2000 Hz BP) and below earcon fundamentals where possible |
| Per-voice gain | pedal 0.014, others 0.010–0.016 | ×0.8 | Summed pad peak ≈0.05 at `musicGain=1`, i.e. under skate roll 0.14 and engine 0.05–0.18 (`:5679`, `:5700`); triangle harmonics are what makes these levels audible on a small speaker — tune by ear, expect ±50 % |
| Slow tremolo | none in M | none | A second periodicity (tremolo over chord cycle) accelerates loop recognition; deliberately omitted |
| Governor notch | `govStep ≥1` or shadows off → top voice gain 0, detune LFO depth 0; restored by existing `resetGovernor` on vehicle change | same | Read-only hook into `:2182-2224` state; music must never be the reason a notch is taken, and must give ground when one is |

**CPU cost vs governor (honest estimate, to be measured in §6):** four
continuous oscillators + one biquad on the audio render thread, plus
≤6 `setTargetAtTime` calls per `rollSound` tick on the main thread.
`rollSound` already does this class of work every frame for 4 chains, so
incremental main-thread cost is small; the render-thread cost is real but
bounded and constant (no allocations after init — the anti-leak property
the `:5576-5582` comment exists to protect). The governor cannot see
audio-thread load, which is exactly why the notch rule above exists:
when JS fps says the device is struggling, music sheds a voice instead
of competing for the thermal budget. Battery/thermal over 10 min is a
§6 check, not a claim.

## 4. Intensity by mode, mute and captions

Intensity scalar multiplies `musicGain` target inside the existing
`play` gate (`:5674`) — paused/title/over are therefore automatically
silent, and no title music is attempted (§1 #1).

| Mode (signal) | Scalar | Rationale |
|---|---|---|
| Timed skate (`state.timed`, not survival) | 0.8 | Shortest exposure (2:00 run); the one mode where music is expected |
| Free skate | 0.65 | Unbounded session length — fatigue budget dominates |
| Survival day (`night01 < 0.5`) | 0.5 | Looping tasks, long exposure; day set may sit under roll noise |
| Survival night, no swarm (`night01 ≥ 0.5`, `!swarm.active`) | 0.45 | Night set + S wind bed carries the mood; pad stays under wind |
| Survival night, swarm active (`swarm.active`, `:5558`) | 0.25 | **Safety:** Hollow approach, raid warnings and bail must cut through; music thins, never swells, under danger |
| Build mode (`buildMode` flag) | 0.2 | Cognitive task; build earcons (`build-*`, `:5756-5776`) must stay unambiguous. Optionally freeze chord clock in build (hold current chord) — decide in §6 listen |
| Photo mode (`photoMode` flag) | 0.0 (fade via gate tau) | Quiet observation; music fading out on entry and back on exit is the honest behaviour. Scalar 0.15 is the fallback if the listen wants continuity |
| Any car/pickup/suv (`player.type`, `:5694`) | ×0.5 additional | Engine saw harmonics occupy the pad's band; halving avoids muddiness (R4) |
| Sustained grind (`grind` non-null) | ×0.4 additional, release tau 0.8 s | The one sustained hero that competes with pad for long stretches; momentary heroes (bail/land) are left to the compressor — ducking them per-hit adds automation churn for inaudible benefit |

**Mute interplay (depends on audioset S, §5):** master mute kills music
with everything else (existing behaviour, preserved). The Music slider
controls only `musicGain`; `muted` remains a separate bool and unmute
restores stored levels (audioset rule 2 — which also fixes §1 #6).
Defaults: Music slider default **0.4** (not 1.0), persisted in the same
`rsw.audio.v1` object as a new `music` field (0–1, step 0.05, per-field
fallback to 0.4). Raising Music above 0 while muted does not unmute
(unlike Master, audioset rule 2) — music is the least essential bus.

**Captions interplay:** music is never captioned. Captions (audioset
M-slice, not yet built) label *events*; `[music]` would be noise on every
screen and a false promise that sound-off players are missing information
(when muted they lose nothing — toasts/banners already carry every
gameplay fact, §1 #11). Music on/off must not change caption behaviour,
and caption pref off must not change music. The one interaction: when
muted or Music/Effects are 0, the audioset readout's `· captions on`
suffix stays as specced there.

## 5. Slices

| Slice | Work | Files |
|---|---|---|
| **S — night wind-harmonics bed (approve now)** | Land S5 as specced (`SWARM2_20261214_audio_impl.md:211-268`, not yet in code, §1 #7): wind `loopNoise('lowpass',380,0.5)` + cricket `chirp()`, driven by `survival.night.getProgress()` at `night01 = clamp((p−0.5)/0.5)`. Add two harmonic chains via the same factory: bandpass at D4 293.7 Hz and A4 440 Hz (Q 10), gains ≤0.010 × `night01`, centres gliding with the night set's root/fifth. Rid `master` for now (gain ceiling 0.035 wind + 0.02 harmonics sits under heroes); reroute to the World bus if audioset S lands first | `web/game.js` only |
| **M — day/night pad + its slider** | Audioset S prerequisite (buses, `rsw.audio.v1`, M-key restore fix, touch mute). Then: 4 pad voices + `padLP` + `musicGain` in `initAudio`; chord clock + glide + intensity scalar in `rollSound`; governor-notch voice drop; `music` field (default 0.4) + Music row in the pause Sound section, arriving in the **same change** as the first pitched note; sustained-grind duck | `web/game.js`, `index.html` |
| **L — melody layer (deferred)** | Seeded pentatonic pluck walk on a lookahead scheduler, intensity from `swarm.enemies.length`/combo; only if M passes §6. Also the place for per-kind splits or an `AnalyserNode` loudness check if the listen shows the single Music fader is insufficient | `web/game.js` |

Explicitly skipped: title/loading music (impossible before gesture,
§1 #1), a beat/sequencer (§2D), offline-rendered loops (§2E), per-voice
UI controls, captioning the bed, any audio asset.

## 6. Top risks (fatigue/annoyance first)

- **R1 Loop recognition / monotony.** 64 s cycle × ~9 in 10 min. Players
  will learn the cycle; by minute 6 the pad is a known loop, not a bed.
  Mitigations in §3 (3rd-cycle omission, no tremolo, low level) reduce
  but do not eliminate this. This is the pass/fail axis of §7 — if the
  10-min listen fails, the fix is longer cycle (96–128 s) or lower
  default, not more layers.
- **R2 Pure-tone beating and whistle.** Detuned triangles beating at
  0.07 Hz, or any voice drifting near a phone-speaker resonance, reads
  as irritation within minutes, faster at headphone volume. Detune
  caps in §3; first knob to delete on complaint is the chorus LFO.
- **R3 Compressor pumping.** The pad is always on; ratio 8 / release
  0.24 (`:5595`) means pad + engine can duck the roll noise and earcons
  audibly ("breathing"). MusicGain default 0.4 and the ≈0.05 summed-peak
  ceiling are the guardrails; §7 bail+engine+pad stack check is mandatory.
- **R4 Masking safety cues.** Survival-night pad under swarm/raid audio,
  or pad under the engine saw in cars (§4 scalars), can bury the one
  sound the player is listening for. Scalars 0.25 / ×0.5 are starting
  points to verify by ear with eyes off the screen.
- **R5 Music with no off switch.** If M lands before audioset S, the
  only silence is master mute (kills feedback players need) or the
  hardware switch. Sequencing in §5 exists to prevent this; treat it as
  a blocker, not a preference.
- **R6 Glide defects.** Step/linear frequency changes click; exponential
  `setTargetAtTime` on near-equal frequencies can zipper. §7 dusk-
  transition check listens specifically at day→night glide moments.
- **R7 Thermal/battery competition.** Constant render-thread load on a
  device already notching the governor shortens sessions. The notch
  voice-drop (§3) is mitigation, not measurement — §7 records it.
- **R8 Originality (low risk).** I–V–vi–IV / i–VI–III–VII chord loops
  with no melody, no rhythm, and add9 voicings are generic harmonic
  furniture, not a recognisable composition; synth-only generation
  keeps zero asset/licence surface. L's random melody is where accidental
  resemblance risk would enter — another reason it is deferred.

## 7. Proof bar — device listen protocol (owner's Safari phone)

Headless checks are supporting evidence only; acceptance is this listen.
Speaker first (the fatiguing case), headphones as a second pass. Portrait,
master 100 %, Music at default unless a step says otherwise. Annoyance
score 0–10 recorded at each marked time; **pass = median ≤3 at 10 min, no
step requires raising volume to hear cues, no clicks/pumping reported.**

1. **Day, timed skate (2:00):** pad enters under the `start` earcon
   without a level jump; bail/grind still cut through; no pumping on
   bail+roll stacks (R3).
2. **Day, free skate — the 10-minute endurance listen:** continuous
   play, eyes on game; annoyance at 2 / 5 / 10 min; note the moment
   (if any) the chord cycle becomes consciously recognisable (R1) and
   whether the 3rd-cycle omission is perceptible ([supporting] headless:
   pad voice gains readable via `audio` object state).
3. **Survival dusk transition:** stand still from golden → dusk → night;
   S wind + harmonics fade in, pad glides day→night set with no clicks
   (R6); at dawn the reverse, bed gone by `night01 < 0.1`, silent in a
   timed run at every point.
4. **Survival night, swarm active:** eyes off screen — Hollow presence,
   raid banner/toast cues, and bail all audible over the thinned pad
   (R4); swarm ends → pad returns over ~2 s, no swell/step.
5. **Build mode:** place/remove/repair/error earcons unambiguous at
   scalar 0.2; decide hold-vs-advance chord clock from this listen.
6. **Photo mode:** pad fades to silence on entry, returns on exit; no
   stuck pad after pause/resume, vehicle switch, or quit-to-title
   (existing anti-leak property, `:5576-5582`).
7. **Car/pickup/suv:** pad-vs-engine muddiness A/B at ×0.5 vs ×1.0
   scalar (R4); engine idle LFO putt not modulated audibly by pad beating.
8. **Governor/thermal:** 10-min free-skate session on the device;
   record governor steps encountered (console `[rsw] auto-quality` lines,
   `:2216-2222`) and device warmth; pad voice-drop at a notch must be
   inaudible as an event (a voice simply thins) and restore on vehicle
   change via `resetGovernor` (R7).
9. **Controls (M-slice only):** Music 0 → pad gone, wind/roll/earcons
   remain; Music restored at value, not full; **M**/master mute kills
   all; muted + full loop → every cue still readable as text (captions
   contract, §4); corrupt `rsw.audio.v1` → `music` defaults 0.4, no throw.
10. **Interruptions:** app switch mid-pad, return, resume via Play path
   (`:5584`); no stuck or doubled pad, no blast on unmute past stored
   level (§1 #6 fix verified in passing).

Skipped/not checked: any browser run (design-only scope), loudness
measurement in LUFS, headphone-specific EQ, whether L is ever pulled.
Risk if unverified: R1–R4 are only decidable by ear on the device —
every number in §3 is a starting point for that listen, not a result.

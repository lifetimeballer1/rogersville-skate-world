# SWARM3 2026-12-14 — Night bed implementation spec (wind + harmonics + chirps)

Scope: junction `rogersville-world` only, HEAD `93fc92e` (boss batch1:
master compressor landed). **Spec only — no code edited, no browser/device
run.** Synth-only, zero assets: every sound below is generated live from the
existing shared noise buffer and short sine oscillators.

Merges two approved prior slices into one diff-ready design:

- `SWARM3_20261214_synthmusic.md` **S** — night wind-harmonics bed (§2A, §5):
  wind loop + two chord-tuned resonant bandpass noise chains, no pitched
  oscillator, no melody.
- `SWARM2_20261214_audio_impl.md` **S5** (§211-268) — wind loop + sparse
  cricket `chirp()`, driven by `survival.night.getProgress()`, silent
  outside survival/night.

## Verdict: APPROVE S as S1→S2→S3 below, with four corrections to the S5 snippet

1. **Triple gate is mandatory, progress alone is not sufficient** (new
   finding, §1 #6): the bed block must require
   `play && state.survival && survival.night`, not just read
   `getProgress()`. Quit paths never reset night progress, so a stale
   night value (~0.9) would otherwise leak the bed into the next timed run.
2. **Chirp helper uses 1 oscillator per event, not 3** (S5 created one osc
   per pulse). One sine osc with three gain pulses: same sound, ⅓ the churn.
3. **Chirp interval scales with progress** (S5 used a flat random interval):
   mean interval 2.4 s at dusk-entry → 0.7 s at deep night, jittered.
4. **Swarm duck + chirp suppression + mute gate** (absent in S5): while
   `survival.swarm.active`, bed gains ×0.6 and no chirps spawn (raid/Hollow
   cues must cut through, synthmusic §4 R4); while `muted`, no chirp nodes
   are spawned at all (§3).

Everything else follows S5/synthmusic-S as approved. One file touched
(`web/game.js`), no `daynight.js` edit (it is audio-free by design,
`daynight.js:8-11`), no `index.html` edit (mute stays M-key, §3).

## Glossary (6)

- **Bed** — a continuous, low-level background layer with no events in it
  (this spec's wind + harmonics). A bed that stops being noticed is working.
- **`night01`** — scalar 0→1 mapping night progress to bed intensity:
  `clamp((p − 0.5) / 0.5, 0, 1)` where `p = survival.night.getProgress()`
  (0 dawn, 0.25 noon, 0.5 golden, 0.75 dusk, 1 night;
  `daynight.js:3,162`). 0 before golden, 0.5 at the dusk key, 1.0 only at
  the instant p hits 1.0 before the dawn wrap.
- **`loopNoise` chain** — one persistent looped source from the existing
  factory (`game.js:5600-5608`): shared 1 s white-noise buffer → one
  biquad filter → one gain → `master`. Created once in `initAudio`,
  gain/frequency-managed per frame in `rollSound`, never re-created.
- **Chirp** — one short synthesized pulse-train event (3 sine pulses,
  ~0.2 s). Species-less: no species is modelled, named, or sampled; the
  base frequency is randomised per event (§2). It reads as "night insect"
  by placement and rhythm only.
- **Wander** — slow sinusoidal gain/frequency drift computed from an
  accumulated clock (`ambT`) in `rollSound`, so no extra LFO oscillator
  nodes exist. Prevents the resonant harmonics from sitting on one fixed
  whistle pitch (§2, R2).
- **Pump** — audible gain breathing caused by the master compressor
  reacting to the summed signal (§4, R3). The bed is kept low specifically
  so it cannot drive the compressor by itself.

## 1. Current-state audit at `93fc92e` [C]

| # | Fact | Evidence |
|---|---|---|
| 1 | Audio graph built once on the Play tap (`initAudio`, iOS-gesture-safe), failure → `audio = null`, game continues. Audio can never exist before a gesture, so no title-screen bed is possible or attempted | `game.js:5572`, `:5583-5631`, call `:5806` |
| 2 | **Compressor landed (batch1):** `master → DynamicsCompressor → destination`, threshold −18 dB, knee 24, ratio 8, attack 0.003, release 0.24. Every loop/one-shot routes through `master` pre-compressor | `:5592-5596` (comp params `:5595`) |
| 3 | One shared 1 s white-noise buffer feeds all `loopNoise` chains; chains connect `g.connect(master)` inside the factory. The bed reuses this factory unchanged — no new buffer, no new pattern | `:5597-5608` |
| 4 | Persistent sources today: 3 buffer loops (skate BP, bike LP, traffic BP) + engine saw osc + 9 Hz LFO sine = **5 continuous sources, 2 oscillators** | `:5609-5624` |
| 5 | `rollSound(dt)` runs per frame from `tickUi` (`:5569`), self-gates on `play = state.mode==='play' && ctx.state==='running'` (`:5674`). Pause/title/over silence every chain automatically — the bed inherits this gate for free | `:5668-5674` |
| 6 | **Stale-progress leak (new):** `survival.night` progress is written only in survival (`:6465`, reset to 0 at survival start `:5892`). `stopSurvivalMode()` (`:5958-5968`) restores the *visual* noon via `applyTimeOfDay('Noon')` but **never resets night progress**. Quitting survival at night leaves `getProgress() ≈ 0.9` indefinitely. Outside survival it also stays at the 0.25 noon default only until the first survival session. ⇒ progress alone cannot be the bed's on/off signal; `state.survival` must be in the gate | `:5892`, `:5958-5968`, `:6464-6465`; `daynight.js:71,162` |
| 7 | Phase boundaries are nearest-key (`daynight.js:83-91`): phase reads **Dusk from p ≥ 0.625**, Night only at p = 1. `SWARM_NIGHT_AT = 0.8` (`:106`) is the raid/swarm trigger, not an audio boundary. Survival day length is 120–240 s (`:98-105`), so p 0.75→1.0 (dusk→night) is the last ~30–60 s of each cycle, then p wraps 1→0 at dawn (`:6436-6465`) | as cited |
| 8 | Build mode freezes the cycle clock (`:6430`): p, hence `night01`, holds steady in build; the bed will hold its level there (chirps continue — listen step 11 checks build earcons stay clear) | `:6429-6434` |
| 9 | Mute is M-key only, ephemeral, master-gain based, restores hardcoded 1.0 on unmute: `muted=false` per load, `toggleMute` tau 0.03 (`:5573`, `:5633-5637`, key `:3993`). No touch mute button, no persistence — audioset slice not landed. The bed inherits all of this (§3) | as cited |
| 10 | No bed exists in code today (grep zero hits for `ambGain`/`chirp`/`cricket` in `web/`). S5 and synthmusic-S are both specced-not-landed; this doc supersedes their snippets with the corrections in the verdict | grep `web/game.js` |

## 2. Design

### Graph addition (inside `initAudio`, beside the existing chains)

```
existing shared buffer ─┬→ skate/bike/traffic (unchanged)
                        ├→ wind:  BufferSource → lowpass 380 Hz Q0.5 → gain 0 ────┐
                        ├→ harm1: BufferSource → bandpass D4 293.66 Hz Q8 → gain 0 ┤
                        └→ harm2: BufferSource → bandpass A4 440.00 Hz Q8 → gain 0 ┘
chirp osc (transient, ≤1 alive) → gain env →──────────────────────────────────────┴→ master → compressor → destination
```

Three new `loopNoise` calls from the existing factory — zero new patterns,
zero new buffers, zero persistent oscillators added.

### Chirp helper (species-less synth chirps)

One sine oscillator per chirp event. Three pulses on one gain envelope:
onsets at +0 / +0.07 / +0.14 s, each 0.008 s attack to `peak`, exponential
decay to 0.0001 by +0.04 s; oscillator stops at +0.20 s. Base frequency is
randomised per event, 3900 + `Math.random()`·500 Hz (3.9–4.4 kHz band) —
no species pattern, no pan, no filter (a pure sine at 4 kHz is what small
speakers reproduce best; the wind/harmonics below are headphone-range, R5).
Peak = `0.014 × night01` captured at spawn time (≤0.014 absolute, −37 dBFS
amplitude — deliberately faint, under every hero sound).

### Scheduler (in `rollSound`, rates by progress)

`cricketT` counts down by `dt` only while eligible; eligible =
`play && state.survival && !muted && !swarmOn && night01 > 0.25`
(night01 > 0.25 ⇔ p > 0.625 ⇔ phase-name Dusk). On fire: spawn one chirp,
then `cricketT = mean × (0.6 + Math.random() × 0.8)` where
`mean = 2.4 − 1.7 × clamp((night01 − 0.25)/0.75)`:

| p (phase) | night01 | Mean chirp interval | Actual interval range |
|---|---|---|---|
| 0.625 (dusk entry) | 0.25 | 2.4 s | 1.4–3.4 s |
| 0.75 (Dusk key) | 0.50 | ~1.8 s | 1.1–2.6 s |
| ≥0.8, no swarm | ≥0.6 | ≤1.4 s | 0.8–2.0 s |
| 1.0 (Night key) | 1.0 | 0.7 s | 0.4–1.0 s |

When ineligible, `cricketT` is clamped to ≤0.12 s so the next dusk fires
within ~0.1 s instead of inheriting a stale countdown (and never a burst:
one `if`, not a `while`, spawns at most one chirp per frame).

### Parameter table (starting points for the device listen, not measured values)

| Parameter | Value | Notes / guardrail |
|---|---|---|
| Wind filter | `loopNoise('lowpass', 380, 0.5)`, runtime freq `280 + night01·220` Hz (280→500), tau 0.5 | Centre rises only 220 Hz across the whole night — a brighter bed must never become a hiss bed (R1). If hissy on headphones: cap at 380 and gain 0.025 (fallback in §5) |
| Wind gain | `night01 × 0.035 × bedMul × w1`, tau 0.4 → peak 0.035 | Well under skate roll 0.14 (`:5679`) and engine 0.05–0.18 (`:5700`); bed alone stays below the −18 dB compressor threshold (R3) |
| harm1 (root) | `loopNoise('bandpass', 293.66, 8)` (D4), gain `night01 × 0.010 × bedMul × w2`, tau 0.8; freq wander ±1.5 %, period ~57 s (`sin(ambT·0.11)`), tau 0.5 | Q8 cap (synthmusic §2A range 8–14; 8 chosen to avoid whistle, R2). Fixed centre for S — chord-cycle gliding is the deferred pad slice (synthmusic M), not this bed |
| harm2 (fifth) | `loopNoise('bandpass', 440, 8)` (A4), gain `night01 × 0.008 × bedMul × w1`, tau 0.8; freq wander ±1.5 %, period ~70 s (`sin(ambT·0.09 + 2.1)`) | Root/fifth only; ≤0.010/0.008 ceilings per synthmusic-S |
| Wander `w1/w2` | `0.85 + 0.15·sin(ambT·0.37)` (~17 s) / `0.85 + 0.15·sin(ambT·0.23 + 1.7)` (~27 s) | Decorrelated periods so the two harmonics never swell together; ±15 % depth only — deeper wander reads as pumping |
| `ambT` clock | advances by `dt` only while `play && state.survival` | Wander phase is already moving when dusk arrives; frozen in pause/build-pause, which is inaudible at these depths |
| `bedMul` (swarm duck) | 0.6 while `survival.swarm.active`, else 1.0 | One multiplier on wind+harmonics; chirps fully suppressed while swarm-on (§1 #8, R4) |
| Chirp peak / band | `0.014 × night01`; 3.9–4.4 kHz randomised per event | Species-less (§Glossary); peak sits under grind scrape 0.06+ (`:5755`) |
| Chirp interval | table above (2.4 s → 0.7 s mean, jitter ×0.6–1.4) | Rate-by-progress as specced; swarm/mute/day all suppress |
| Routing | all three chains + chirp → `master` (pre-compressor), via existing factory / `audio.master` | No bed bus, no slider in S (synthmusic gate: pitched music needs its bus; this bed is noise, rides master mute). If the audioset bus slice lands first, reroute is a factory-connect change, not a bed change |

### Gain envelopes at the crossings

`night01 = clamp((p − 0.5)/0.5, 0, 1)`; every gain is a `setTargetAtTime`
to its `night01`-scaled target, so all crossings are exponential approaches,
never steps (no clicks by construction):

| Crossing | p | night01 | Wind gain / LP | Harm gains | Chirps |
|---|---|---|---|---|---|
| Dawn → noon → golden | 0 → 0.5 | 0 | 0 / 280 Hz | 0 | off (gate) |
| Golden→dusk ramp (anticipation) | 0.5 → 0.625 | 0 → 0.25 | 0 → 0.009 / 280→335 Hz, tau 0.4 | 0 → 0.0025/0.002, tau 0.8 | still off |
| Dusk phase begins | 0.625 | 0.25 | 0.009 | 0.0025 / 0.002 | **arm**: first chirp ≤0.12 s later, then ~1.4–3.4 s apart |
| Dusk key | 0.75 | 0.50 | 0.018 / 390 Hz | 0.005 / 0.004 | ~1.1–2.6 s apart, peak 0.007 |
| Swarm night (`SWARM_NIGHT_AT`) | ≥0.8 | ≥0.6 | ≤0.021 × **bedMul 0.6** ≈ 0.013 | ×0.6 ducked | **suppressed** while swarm active |
| Night key (deep, no swarm) | →1.0 | →1.0 | 0.035 / 500 Hz | 0.010 / 0.008 | 0.4–1.0 s apart, peak 0.014 |
| **Dawn wrap** 1→0 (`:6436-6465`) | 1→0 in one frame | 1→0 in one frame | target 0, tau 0.4 ⇒ ~95 % gone in ~1.2 s | target 0, tau 0.8 ⇒ ~95 % in ~2.4 s | spawns stop same frame; in-flight chirp tails ≤0.2 s |
| Survival start (`setProgress(0)`, `:5892`) | 0 | 0 | same as dawn wrap | same | off |
| Pause / title / over / quit (`play` false or `state.survival` false) | any (incl. stale) | forced 0 by gate | target 0, same taus | same | off |

Note the honest asymmetry: because a survival "day" is one sweep
120–240 s ending *at* night, there is no long full-night plateau — night01
reaches 1.0 only at the wrap instant. The audible deep-night stretch is
p 0.85–1.0 (~18–36 s). The envelope above is tuned for that reality; a
future "hold at night" cycle mode would need the ramp re-based, not just
re-triggered.

## 3. Mute behaviour

- **Master mute kills the bed with everything else.** Bed chains and chirps
  route to `master` (pre-compressor), and `toggleMute` (`:5633-5637`) sets
  master gain 0 with tau 0.03 — wind, harmonics, and any in-flight chirp
  (≤0.2 s tail) all silence within ~0.1 s. No bed-specific mute code needed.
- **Bed gains keep tracking while muted.** `rollSound` continues to
  `setTargetAtTime` the bed gains every frame (they are inaudible
  downstream of the muted master). Unmuting therefore returns the bed at
  the *current* night level with no swell, no stale-gain blast — except
  the inherited master restore-to-1.0 (`:5635`, hardcoded; the audioset
  persistence fix is a prerequisite for any always-on bed and is **not**
  fixed by this slice — flagged, not smuggled in).
- **Chirp spawns are gated on `!muted`** (the one bed-specific addition):
  spawning oscillators into a muted master wastes nodes for zero audibility.
  `cricketT` clamp-to-0.12 while ineligible (§2) means unmuting at night
  resumes chirps within ~0.1 s, no burst.
- **Suspended context:** `play` requires `ctx.state==='running'` (`:5674`),
  so an interrupted (suspended) context silences the bed exactly like every
  other chain; resume goes through the existing `initAudio` path (`:5585`).
- Mute remains **M-key only** (`:3993`); there is no touch mute button in
  code today (audioset slice). This spec does not add one.

## 4. Compressor interaction (batch1, `:5594-5596`)

Chain: `master → comp(thresh −18 dB, knee 24, ratio 8, attack 0.003,
release 0.24) → destination`. The bed is permanently upstream of this comp.

- **Bed alone cannot pump it.** Threshold −18 dBFS = 0.126 amplitude.
  Worst-case bed sum: wind 0.035 + harm1 0.010 + harm2 0.008 + chirp peak
  0.014 ≈ 0.067 linear — and filtered-noise RMS is well below those peaks.
  The bed by itself stays under threshold; it only ever *adds* to heroes.
- **Bed + hero stacking is the real risk (R3).** At full night, bed
  (~0.05 RMS-class) + engine (0.05–0.18) or bail (0.26 thump + 0.3 noise,
  `:5751-5753`) sum past threshold; ratio 8 with 3 ms attack will duck the
  bed and roll noise under the hero, release 0.24 s breathes. That is the
  compressor doing its job — the listen (step 9) checks it does not read
  as pumping on roll/traffic loops, which are the long-duration sounds
  most likely to be audibly ducked.
- **No ducking automation in S.** No sidechain exists in the graph and none
  is added; the swarm `bedMul` duck (§2) is a mode gate, not compressor
  ducking. If step 9 reports pumping, the fix order is: lower wind gain
  (0.035→0.025) → lower harm gains → only then touch comp settings (batch1
  values are boss-tuned; do not re-tune inside this slice).

## 5. CPU budget (oscillator/source count)

| Source class | Today | + Night bed (S1+S2+S3) | Delta |
|---|---|---|---|
| Persistent `BufferSource` loops | 3 (skate/bike/traffic) | +3 (wind, harm1, harm2) | 6 total, all the same cheap class (1 biquad + 1 gain each) |
| Persistent oscillators | 2 (engine saw, LFO sine) | **+0** | Wander is arithmetic in `rollSound`, not LFO nodes |
| Persistent biquads / gains | 4 / 5 | +3 / +3 | Constant render-thread cost after init; no per-frame allocation (anti-leak property `:5576-5582`) |
| Transient chirp oscillators | 0 | ≤1 alive at a time (0.20 s life, min interval 0.42 s ⇒ **no overlap possible**) | ≤~2.4 spawns/s worst case (deep night, no swarm); typical <1/s; same one-shot pattern as `thump`/`noiseBurst` (`:5640-5666`) |
| Per-frame automation | ~10 `setTargetAtTime` in `rollSound` | +6 (3 gains, 3 freqs) + 4 sin evals | Same cost class as existing chains; negligible vs. the traffic-loop body |

Total continuous sources 5 → 8. The governor cannot see audio-thread load
(synthmusic R7): if a governor notch is taken during the listen (step 10),
the mitigation is to zero the two harmonic gains (S2 rollback), not to add
an audio hook in S.

## 6. Top risks

- **R1 — Hiss fatigue (top risk).** A continuous white-noise loop through a
  280–500 Hz lowpass is, on headphones, a faint fan/hiss bed under *every*
  other sound for the whole night segment, every night, forever. The 1 s
  loop period may also be learnable. This is the pass/fail axis: if the
  10-min listen (step 10) rates it annoying, apply fallbacks in order —
  wind gain 0.035→0.025, LP cap 500→380 Hz, harmonics off (S2 rollback) —
  before considering abandoning the bed. Never raise gain to make it
  "more present": presence is the failure mode.
- **R2 — Harmonic whistle / beating.** Q8 bandpass noise at 294/440 Hz with
  ±1.5 % wander can sit on a phone/headphone resonance as a faint whistle;
  two wander periods beating against engine/roll bands can shimmy. Caps in
  §2 (Q8, ≤0.010, ±15 % gain wander) are the mitigation; first knob on
  complaint is harm gain → 0, second is Q 8→5.
- **R3 — Compressor pumping.** §4. Bed+engine/bail stacking ducks roll and
  traffic audibly ("breathing") at ratio 8 / release 0.24. Guardrails:
  bed-sum ceiling ≈0.067, no comp re-tune in this slice.
- **R4 — Masking safety cues.** Deep-night bed peaks exactly when the swarm
  is active (p ≥ 0.8). Mitigated by `bedMul` 0.6 duck + chirp suppression
  during swarm (§2) — but the duck factors are starting points; step 5
  (eyes-off Hollow/raid cues) is mandatory, and if cues are buried the fix
  is bedMul 0.6→0.3, not louder cues.
- **R5 — Inaudible-on-speaker asymmetry.** Phone speakers reproduce little
  below ~500 Hz: wind (LP ≤500) and both harmonics (294/440 Hz) may be
  nearly silent on the owner's phone speaker while clearly audible on
  headphones — leaving only sourceless 4 kHz chirps on speaker. Accepted
  by design (do not chase speaker loudness; that is R1 on headphones).
  The listen must record speaker and headphone verdicts separately.
- **R6 — Stale-progress leak (the §1 #6 bug class).** Any future refactor
  that drops the `state.survival` term from the gate reintroduces bed
  audio in timed/free runs after a night quit. Step 1 is a standing
  regression check for exactly this.
- **R7 — Dawn-wrap discontinuity.** p wraps 1→0 in one frame; only the
  `setTargetAtTime` taus (0.4/0.8 s) soften it. If step 6 hears a cut
  rather than a fade, lengthen taus (0.6/1.2) — do not add wrap-detection
  code for a one-frame glitch.
- **R8 — Chirp monotony/annoyance.** Pure sines at 3.9–4.4 kHz sit at peak
  ear sensitivity; a regular ~1 s rhythm at deep night can become a drip
  torture. Jitter (§2) and the 0.014 peak cap are the mitigations; step 10
  scores it. If annoying, widen interval mean (2.4→3.2 s base) before
  touching peak.

## 7. Slice order (each slice independently listen-gated and revertible)

| Slice | Work | Listen gate before next slice |
|---|---|---|
| **S1 — wind loop + gate/envelope** | State vars + wind chain in `initAudio` + bed block in `rollSound` with `night01`/triple gate/`bedMul`/taus, harm+chirp gains hard-zero (scope the block so S2/S3 are pure additions) | Steps 1, 2, 3, 6, 7, 8. Must prove: silent in timed/free/day, faint wind by dusk, clean dawn fade, no leak after night quit |
| **S2 — harmonics + wander** | harm1/harm2 chains + wander terms in the S1 block | Steps 3, 4, 10 (headphone pass mandatory for R2). Rollback = zero the two harm gains |
| **S3 — chirp helper + scheduler** | `chirp()` after `thump()` (`:5666`) + `cricketT` scheduler in the bed block, incl. swarm/mute gates | Steps 4, 5, 9, 10, 11. Rollback = delete scheduler block; helper becomes dead code, remove with it |

File scope all slices: `web/game.js` only. Hunks are sequential and
non-overlapping (anchors in §8), so no slice depends on unlanded work from
another lane. If the audioset bus slice lands between S1 and S3, the bed
reroutes with the factory's single `master` connect — no bed-code change.

Explicitly skipped: day bed/birdsong (synthmusic F folded out of S — this
spec is night-only), pitched pad/melody (synthmusic M/L, gated on audioset
buses + slider), title music (impossible pre-gesture), bed slider or touch
mute (audioset territory), captions for the bed (it carries no information;
synthmusic §4), audio assets of any kind.

## 8. Diff snippets (NOT applied — for the patcher, anchors at `93fc92e`)

```diff
--- web/game.js (module state, after :5574 bikePhase line)
  let bikePhase = 0, bikeTick = 0; // crank radians accumulated for chain clicks
+let cricketT = 0; // s until next chirp (rollSound scheduler)
+let ambT = 0;     // wander clock for the night bed (play+survival only)

--- web/game.js (initAudio, after :5611 trafBP line, before engine comment)
      const [trafBP, trafGain] = loopNoise('bandpass', 700, 0.6);
+    // Night bed: wind LP + root/fifth resonant harmonics (S1/S2), gains 0 at init.
+    const [ambLP, ambGain] = loopNoise('lowpass', 380, 0.5);
+    const [harm1BP, harm1Gain] = loopNoise('bandpass', 293.66, 8);
+    const [harm2BP, harm2Gain] = loopNoise('bandpass', 440, 8);

--- web/game.js (audio object :5625-5626)
      audio = { ctx, master, buffer, skateBP, skateGain, bikeGain, trafBP, trafGain,
+              ambLP, ambGain, harm1BP, harm1Gain, harm2BP, harm2Gain,
                engine, engineLP, engineGain, lfoGain };

--- web/game.js (chirp helper, after thump() ends :5666, before rollSound comment :5668)
+// Sparse night chirp: 3 sine pulses in 0.2 s, species-less (random 3.9-4.4 kHz).
+function chirp(at, peak) {
+  const ctx = audio.ctx;
+  const osc = ctx.createOscillator(), g = ctx.createGain();
+  osc.type = 'sine'; osc.frequency.value = 3900 + Math.random() * 500;
+  g.gain.setValueAtTime(0.0001, at);
+  for (let i = 0; i < 3; i++) {
+    const s = at + i * 0.07;
+    g.gain.exponentialRampToValueAtTime(peak, s + 0.008);
+    g.gain.exponentialRampToValueAtTime(0.0001, s + 0.04);
+  }
+  osc.connect(g); g.connect(audio.master);
+  osc.start(at); osc.stop(at + 0.2);
+}
+
--- web/game.js (rollSound, after traffic block :5721, before catch :5722)
      audio.trafGain.gain.setTargetAtTime(tGain, t, 0.12);
      audio.trafBP.frequency.setTargetAtTime(tFreq, t, 0.15);
+    // Night bed: wind + harmonics + chirps. Triple gate: play (pause/title/
+    // over silent) + state.survival (night progress goes stale on quit -
+    // stopSurvivalMode never resets it) + progress ramp. Swarm ducks it.
+    const nightP = (play && state.survival && survival && survival.night)
+      ? survival.night.getProgress() : 0.25;
+    const night01 = clamp((nightP - 0.5) / 0.5, 0, 1);
+    const swarmOn = !!(survival && survival.swarm && survival.swarm.active);
+    const bedMul = swarmOn ? 0.6 : 1;
+    if (play && state.survival) ambT += dt || 0;
+    const w1 = 0.85 + 0.15 * Math.sin(ambT * 0.37);
+    const w2 = 0.85 + 0.15 * Math.sin(ambT * 0.23 + 1.7);
+    audio.ambGain.gain.setTargetAtTime(night01 * 0.035 * bedMul * w1, t, 0.4);
+    audio.ambLP.frequency.setTargetAtTime(280 + night01 * 220, t, 0.5);
+    audio.harm1Gain.gain.setTargetAtTime(night01 * 0.01 * bedMul * w2, t, 0.8);
+    audio.harm1BP.frequency.setTargetAtTime(293.66 * (1 + 0.015 * Math.sin(ambT * 0.11)), t, 0.5);
+    audio.harm2Gain.gain.setTargetAtTime(night01 * 0.008 * bedMul * w1, t, 0.8);
+    audio.harm2BP.frequency.setTargetAtTime(440 * (1 + 0.015 * Math.sin(ambT * 0.09 + 2.1)), t, 0.5);
+    cricketT -= dt || 0;
+    if (play && state.survival && !muted && !swarmOn && night01 > 0.25 && cricketT <= 0) {
+      chirp(t, 0.014 * night01);
+      const mean = 2.4 - 1.7 * clamp((night01 - 0.25) / 0.75, 0, 1);
+      cricketT = mean * (0.6 + Math.random() * 0.8);
+    } else if (cricketT < 0.12) cricketT = 0.12;
    } catch (e) {
```

Patcher notes: `clamp` is already in scope in `rollSound` (`:5679`);
`state`, `survival`, `muted` are module-scope (`:107`, `survival` via
`initSurvival :6906`, `:5573`). The whole bed block sits inside
`rollSound`'s existing try/catch (`:5672-5724`), so any failure silences
the bed only. For S1-only landing, commit the initAudio + audio-object +
wind lines and the block with harm/chirp lines omitted; S2/S3 then add
their lines without touching S1's.

## 9. Device listen proof steps (owner's phone; headless is not proof)

Speaker pass first (the fatiguing/inaudible case, R5), headphones second.
Record an annoyance score 0–10 per marked step. **Pass = median ≤3 at
10 min, no step requires raising volume to hear cues, no clicks/pumping/
whistle reported.** `buildSoundLog` does not cover bed kinds, so invocation
logs prove nothing here — only the ear counts (SWARM2 §combined).

1. **Leak regression (R6):** after a survival night quit-to-title, start a
   timed 2:00 run and a free skate; cycle the TOD button (T). Eyes closed:
   **zero** wind, zero chirps, at every time of day. Then survival noon
   (p < 0.5), standing still: silent.
2. **Dusk entry:** survival, stand still golden→dusk. Faint wind rises from
   golden (≤0.009 — should be barely there); first chirp within ~0.5 s of
   the Dusk phase label, then sparse (~1 per 2 s). Note actual chirp rate
   vs. the §2 table.
3. **Headphone harmonic check (S2, R2):** deep dusk, headphones: faint
   tonal halo under the wind, no whistle, no audible swell periods.
   Speaker pass same moment: record what of wind/harmonics survives (R5) —
   chirps expected to dominate.
4. **Deep night, no swarm:** chirps ~1/s max, peak faint; wind steady under
   roll/engine sounds; no loop-seam tick every ~1 s (R1 seam check).
5. **Swarm active, eyes off screen (R4):** chirps stop, bed audibly ducks;
   Hollow approach, raid banner/toast cues, bail all readable over bed.
   Swarm ends → bed returns over ~1 s, no step/swell.
6. **Dawn wrap (R7):** play through the 1→0 wrap standing still: bed fades
   (not cuts) within ~1–2.5 s, chirps stop instantly, no click. Repeat via
   survival restart (`setProgress(0)` path).
7. **Pause/quit/resume:** pause at full night → silence within ~1 s; resume
   → bed returns smoothly (tau 0.4), no blast. Quit-to-title at night →
   silence; start timed run → still silent (step 1 again).
8. **Mute (M):** at full night, M → master silence within ~0.1 s including
   any in-flight chirp; M again → bed returns at current night level, no
   swell past it. (Restore-to-1.0 is inherited known behaviour, §3.)
9. **Compressor stack (R3):** full night + car (engine + traffic) + bail:
   heroes cut through; roll/traffic loops are not audibly ducked/breathing
   under the bed when heroes stop. Any pumping → §4 fix order (wind gain
   first), never comp settings first.
10. **10-minute endurance:** continuous survival play through dusk→night→
    dawn (~2 cycles), speaker; annoyance at 2 / 5 / 10 min; note the moment
    (if any) the chirp rhythm or wind loop becomes consciously recognisable
    (R1/R8), device warmth, any governor notch (`[rsw] auto-quality` console
    lines). Headphone repeat of the night segment for hiss/whistle verdict.
11. **Build mode at night:** p frozen in build (`:6430`); bed holds steady,
    `build-*` earcons (place/remove/repair/error) unambiguous over it;
    chirps continuing in build are acceptable only if they don't mask these.
12. **Vehicle switch / interruption:** switch skate→bike→car at night —
    bed level unchanged, no doubled loops (existing anti-leak property,
    `:5576-5582`); app-switch away and back mid-night → resume via Play
    path, bed returns once, at night level.

Supporting headless checks for the patcher (cheap, not acceptance):
`node --check` equivalent syntax pass on `web/game.js` (ES module, imports
`:23`), no console errors on Play tap, `audio.ambGain` etc. exist after
`initAudio`, mute toggle still flips master. Run applicable existing suites
per repo instructions after landing; note `buildSoundLog` coverage gap
above means no headless test can pass/fail the bed itself.

Skipped/not checked: any browser/device run (cloud/light scope), LUFS
loudness measurement, headphone-specific EQ, day bed, pad/melody layers,
bed slider/touch mute (audioset slice), whether harm centres should ever
glide with a chord cycle (synthmusic M territory).

Risk if unverified: R1–R5 and R8 are only decidable by ear on the device —
every number in §2 is a starting point for that listen, not a result. The
one finding that is code-proven today is R6: without the triple gate, the
bed as originally specced in S5 leaks into timed runs after a night quit.

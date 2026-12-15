# SWARM3 2026-12-14 — Audio settings surface design (proposal only)

Scope: junction `rogersville-world` only, HEAD `80d325f` (verified
`git rev-parse --short HEAD`). Design only — no code edited, no browser/device
run, synth-only, zero new audio assets. Inputs integrated, not re-specced:
audio lane touch-mute + safe-master (`SWARM_20261214_audio.md` S2/S3,
patch-ready in `SWARM2_20261214_audio_impl.md`), settings lane presets +
pause-panel placement (`SWARM3_20261214_settings.md` Option B), accessibility
touch-mute/cue findings (`SWARM3_20261214_access.md` §5, S5, M11).

## Verdict: CONCERNS — approve the S slice below; three conflicts resolved here first

Design: **Master + Effects(feedback) + World buses, one `rsw.audio.v1`
persistence key, pause-panel "Sound" section plus the S2 HUD mute button.
No Music slider — there is no music source to control.** The surface is
small because today the whole game is one master gain with a keyboard-only,
non-persisted mute. Three things must not ship naively: (1) unmute currently
restores a hardcoded `1.0` (`game.js:5631`), which would blast past any
saved volume and past the S3 compressor headroom; (2) three persistence keys
now compete (`rsw.muted` specced by audio_impl S2, `rsw.settings.v1` specced
by the settings lane, and this doc's `rsw.audio.v1`) — resolved below by
ownership, audio key wins over the legacy mute key; (3) sliders set in pause
cannot be heard for the World bus until resume (loops are gated to play
mode), so the panel must say so instead of looking broken. None of the
prior S2/S3 audio_impl diffs are in code at `80d325f` (grep: zero hits in
`web/` for `rsw.muted`, `#mute-btn`, `MASTER_ON`, `DynamicsCompressor`) —
this slice bundles or follows them, it does not assume them.

## Glossary (6)

- **Bus / channel** — a named `GainNode` stage collecting a family of sources
  (all loops, all one-shots) so one fader controls the family. Today there
  is only the master bus. Routing a source to a bus = changing which gain
  its chain connects into.
- **Ducking** — automatically lowering a background bus under a priority
  sound. Internal automation, never a user fader; here it would multiply
  the World bus under hero one-shots (audio lane M1, not yet built).
- **Headroom** — deliberate level kept below 0 dBFS so summed peaks do not
  clip. The S3 compressor design sets internal master ≈0.9 for this reason;
  a "100%" UI slider maps to that, not to gain 1.0.
- **Earcon** — a short learned sonic icon for one event (`start`, `bail`,
  `build-error` note patterns, `game.js:5761-5773`).
- **Caption (not subtitle)** — a text label for a non-speech sound
  (`[Bail]`, `[Raid warning]`). The game has no speech, so "subtitles"
  would be a false promise; captions are the honest equivalent.
- **Persisted preference** — a `localStorage` value read at boot and applied
  before first use, surviving reloads; house pattern is try/catch so
  Safari private mode degrades to session-only (`game.js:934-942`).

## 1. Current audio-control audit [C] (line refs at `80d325f`)

| # | Fact | Evidence |
|---|---|---|
| 1 | Init is gesture-gated and built once: `initAudio()` creates the graph on the Play tap (`startRun`) and re-resumes on resume; `ctx` created only there so iOS allows it; any failure → `audio = null`, game continues | `game.js:5574-5576`, `:5581-5588`, `:5802`, `:5980`, catch `:5624-5626` |
| 2 | Exactly one bus: one master `GainNode` → destination at `muted ? 0 : 1`. Everything sums there — loops (:5602), engine (:5618), `noiseBurst` (:5645), `thump` (:5660), note one-shots (:5785). No compressor, panner, analyser, or sub-buses (grep zero) | `:5590-5592` |
| 3 | Sources: persistent loops skate/bike/traffic + shared saw engine with 9 Hz idle LFO, all gain-managed per frame in `rollSound`, gated to `mode==='play' && ctx.state==='running'` — so pause/over/interruption silences loops automatically | loops `:5605-5620`, `rollSound` `:5666-5721`, gate `:5670` |
| 4 | One-shots: `sound(kind)` — ollie/land/bail/grind bursts + thumps, `point/start/pause/end`, build place/remove/repair/gate/error; guarded no-op when `!audio`; `build-*` kinds logged for headless probes even with no device | `:5726-5793`, log `:5727-5731` |
| 5 | Toggle is keyboard-only and ephemeral: `muted = false` hardcoded every load; `toggleMute()` flips, ramps master to 0/1 (tau 0.03), toasts. Key **M** only (`:3992`). No touch button in `index.html`, no sound row in the pause panel (`:166-204`), no `rsw.*` audio key (grep zero) | `:5571`, `:5629-5633`, `:3992` |
| 6 | Toggle before init is structurally safe (guarded `if (audio)`, toast still shows) — so a persisted load placed at `:5571` would apply at first `initAudio` with no new paths | `:5631-5632`, `:5591` |
| 7 | Interruption: leaving the app pauses the run (`visibilitychange` → `pauseGame`), which silences loops via the `:5670` gate; a suspended ctx is only resumed via `initAudio` paths (`:5584`, `:5623`). No gain/persistence handling exists | `:4078-4080`, `:5972-5975` |
| 8 | Visual equivalents today are DOM text, independent of audio: `toast()` (`:5369-5373`, also the mute feedback itself), raid `raidSay()` banner+toast (`:4746-4753`). No captions, no `aria-live` anywhere in `web/` | as cited; access audit §5 |
| 9 | House persistence pattern to reuse: `rsw.rider` load/save, try/catch, private-mode-safe, validated on read | `:934-942` |
| 10 | Synth-only invariant holds: generated noise buffer + oscillators only; no `new Audio()`, no media files in `web/` (grep zero) | `:5593-5595`, `:5610-5620` |

Gap this design closes: on the primary phone target the only silence is the
hardware switch, the choice is forgotten on reload, and there is no way to
quiet the world loops while keeping raid/build/trick feedback (or vice versa).

## 2. Proposed settings surface [T]

**Placement (two touch points, one writer):**

- **Pause panel, new "Sound" section** beside the settings lane's "Display &
  look" section (`index.html:166-204`; panel buttons are already 46 px,
  `:91`). Pause is the right primary surface: thumbs are free, and sliders
  there cannot fight riding inputs. Title screen stays clean.
- **HUD quick-mute button** `#mute-btn` (audio_impl S2): 48×48 px,
  top-right directly under `#pause-btn` (`index.html:57-59`), `aria-pressed`,
  🔊/🔇. It is the only control reachable mid-ride and pre-Play (a persisted
  mute set on title applies silently at first `initAudio`, `:5591`). Its
  collision with `#hud-combo` (`index.html:31-34`) is a phone-proof check
  (§4), not a reason to drop it.

**Controls:**

| Control (user label) | Values / default | Applies |
|---|---|---|
| Sound on/off (toggle button, panel + HUD + **M** all call it) | On by default unless persisted muted | Live, ramp tau 0.03 as today |
| Master | Range 0–100 %, step 5, default 100 % | Live; internal gain = value × 0.9 (S3 headroom) |
| Effects — trick/build/raid/UI one-shots | Range 0–100 %, step 5, default 100 % | Live |
| World — roll/engine/traffic/(future grind, ambience) loops | Range 0–100 %, step 5, default 100 % | Live in play; in pause the readout notes "check on Resume" (gate `:5670`) |
| Extra sound captions | On/Off, default **On** | Next cue; see §3 |
| Music | **No row** | No music source exists (audit #10). A slider would lie. The bus + slider arrive together if/when a synth-music slice is ever approved (audio lane L3, currently deferred) |
| Readout line | `Sound on · Master 80% · Effects 100% · World 50% · Captions on` | Mirrors settings-lane effective-state line; syncs from the single writer |

Row height ≥48 px including the range thumb (Safari's default thumb is
small — verified on phone, §4; fallback is segmented steppers, M-slice).

**Bus graph** (routing changes at exactly the audit-#2 connect sites):

```
one-shot gains (noiseBurst/thump/notes ── bike-tick exception ──┐
                                                                ├→ effectsGain ─┐
loopNoise chains + engineGain ──────────────────────────────────┴→ worldGain ───┤
                                                                              masterGain → compressor(S3) → destination
```
`loopNoise` (`:5602`) and engine output (`:5618`) connect to `worldGain`;
`noiseBurst`/`thump`/notes (`:5645/:5660/:5785`) default to `effectsGain`,
with the bike chain-tick call (`:5686`, inside `rollSound`) passing
`worldGain` explicitly — one optional destination parameter, honest routing
instead of a kind-name heuristic. Effective level per bus =
stored pref × (future ducking) ; master effective =
`muted ? 0 : master × 0.9`. Ducking, when built, multiplies without ever
writing the stored pref.

**Interaction rules (the contract):**

1. One writer, e.g. `setAudioPref(patch)`: updates state, applies gains if
   `audio` exists, persists, syncs HUD icon + panel readout + `aria-pressed`.
   **M**, HUD button, and panel all call it — extends `toggleMute` (`:5629`)
   instead of adding parallel toggles.
2. **Muted ≠ Master 0.** `muted` is its own stored bool; unmute restores the
   stored master level. This deletes the hardcoded restore-to-1.0 at
   `:5631` (risk R1). Raising the Master slider above 0 while muted unmutes;
   sliding to 0 leaves `muted` false but the icon shows 🔇 while level is 0.
3. Changes before init (`audio === null`, e.g. HUD mute on title) update
   state + persistence only and apply at `initAudio` (`:5591` reads prefs,
   not a ternary). Sliders never create a context — the Play-tap invariant
   (`:5574-5576`) is untouched.
4. Live-apply on range `input`; persist on `change` (release) and on every
   toggle/slider-set. On Master/Effects release, if unmuted and `audio`
   exists, one existing `sound('point')` plays as an ear-check preview —
   World deliberately has none in pause (see table note).
5. Corrupt/private-mode storage → per-field defaults, session-only, never
   throws and never blocks boot (house pattern `:934-942`).

## 3. Persistence schema + accessibility contract

**Key: `rsw.audio.v1`** — owned by audio, separate from the settings lane's
`rsw.settings.v1` (quality/shadows/PR/sensitivity). Separate keys mean
independent rollback (resetting sound never resets display) and either lane
can land first without JSON merge contention in the shared pause panel.

```json
{"v":1,"muted":false,"master":0.8,"effects":1,"world":0.5,"captions":true}
```

| Rule | Detail |
|---|---|
| Fields | `muted` bool; `master/effects/world` numbers 0–1 (UI step 0.05, stored rounded 2 dp); `captions` bool |
| Load | Read synchronously at module state (`:5571` site), before any `initAudio`. Unknown fields ignored; wrong-typed/out-of-range field → its default only, other fields kept; `v` ≠ 1 → same per-field fallback |
| Legacy | `rsw.muted` (`'1'/'0'`, specced in audio_impl S2 but **not in code** at `80d325f`): if `rsw.audio.v1` is absent and the legacy key exists, seed `muted` from it once; thereafter `rsw.audio.v1` wins. No mirror-writing (single writer, one key) |
| Save | try/catch `setItem`; private mode = in-memory for the session, defaults next visit, no HUD error |
| Reset | None in S — defaults are full-on and the mute toggle is always reachable |

**Accessibility contract:**

1. Audio prefs never gate DOM text. Toasts (`:5369`), the raid banner
   (`:4746`), and build-refusal reasons render identically at Master 0,
   Effects 0, or muted — they already do (`sound()` no-ops without audio,
   `:5732`); this slice must not regress that.
2. `captions=true` (default) is what *keeps* that guarantee visible: when
   muted or Effects = 0, the readout appends `· captions on` (informational,
   no nagging modal). Setting captions off disables only the new caption
   chips (M-slice), **never** existing toasts/banners — product guardrail,
   stated on the row help text as "Extra sound captions".
3. Caption chips (M-slice, coordinated with access M11): hero kinds only
   (`bail`, raid crossings — where the banner already is the caption, no
   duplicate — `build-error` already toasts its reason, so no chip), static
   text, no flash, bottom-centre above the pads, `pointer-events:none`,
   ≥12 px (access font floor), container `aria-live="polite"` throttled to
   ≥1 s per kind. S-slice ships the stored pref + readout; chips land in M.

## 4. Top risks

- **R1 Restore blast.** Current unmute restores gain 1.0 (`:5631`). Shipping
  sliders without rule 2 lets a saved 30 % master leap to full on unmute,
  and defeats S3's 0.9 headroom. The S slice is blocked on this fix.
- **R2 Double attenuation confusion.** UI 100 % intentionally maps to
  internal 0.9 (comp headroom). If S3 lands without the mapping named in
  code + readout, levels read ~1 dB low and get "fixed" by removing the
  headroom. S3's pumping risk (release 0.24 s) is inherited unchanged.
- **R3 Key/panel contention.** Three keys, two lanes editing the same pause
  panel (`index.html:166-204`) and wiring near `game.js:4073`. Serialize:
  audio lane owns the Sound section + `rsw.audio.v1`; settings lane owns
  Display & look + `rsw.settings.v1`; legacy `rsw.muted` read-only seed.
- **R4 HUD collision.** `#mute-btn` under `#pause-btn` may overlap
  `#hud-combo`/score (`index.html:31-34`, `:23`) or lose to overlay z-index
  8 (`:77`) on title/pause. Screenshot proof required before calling done.
- **R5 Silent-in-pause illusion.** World slider moves do nothing audible in
  pause (gate `:5670`); without the readout note it reads as broken. Same
  if the ctx is suspended after interruption (`:5584` resume paths only).
- **R6 Range-thumb target.** Native Safari range thumbs are <44 px. If the
  phone proof fails ergonomics, fall back to segmented steppers (M) rather
  than shipping an unusable fader.

## 5. Slices

| Slice | Work | Files |
|---|---|---|
| **S — surface + buses + persistence** | Load/save `rsw.audio.v1` (+ legacy seed) at `:5571`; `effectsGain/worldGain` inserted at the §2 connect sites (bike-tick routes world); master mapping `muted ? 0 : master×0.9` with S3 compressor (bundle if not landed); single-writer `setAudioPref` replacing `toggleMute` body, **M**/HUD/panel synced; pause Sound section (toggle, 3 ranges, captions toggle storing pref, readout); `#mute-btn` 48 px; preview `point` on release | `web/game.js`, `index.html` |
| **M — captions + ergonomics** | Caption chips + `aria-live` hero-only hook (access M11 coordination); segmented-stepper fallback if range thumbs fail §4; title-screen Sound row only if pre-run demand is proven | `web/game.js`, `index.html` |
| **L — music + loudness** | Synth music source (audio lane L3, deferred by that lane) → then and only then a `musicGain` bus, Music slider, and `music` field in the same schema. Per-kind splits (engine vs roll) and an `AnalyserNode` loudness harness only if phone proof shows the World split insufficient | `web/game.js` |

Explicitly skipped: OS/hardware volume (WebAudio cannot control it — the
panel says "in-game sound"), per-sound sliders, a Reset-sound button,
ducking as a user control (it stays automatic, audio lane M1).

## 6. Phone proof steps (owner's Safari phone, speaker, portrait)

Headless checks are supporting evidence only; acceptance is the device pass.

1. **Cold load:** Play → `start` earcon clean, no blast; HUD mute visible,
   not overlapping score/combo (screenshot); pause → Sound readout
   `Master 100% · Effects 100% · World 100%`.
2. **Mute memory:** set Master 50 %; tap HUD mute mid-roll → silence
   <100 ms, icon 🔇; reload page cold, Play → still muted/silent; unmute →
   returns at **50 %**, not full blast (R1 regression). Desktop **M** syncs
   icon/readout.
3. **Channel isolation:** World 0 → roll/engine/traffic gone, ollie/land/
   build sounds remain. Effects 0 → one-shots gone (incl. bail), roll
   remains. Each confirmed by ear on speaker, eyes off where stated.
4. **Persistence edges:** values survive reload; corrupt `rsw.audio.v1`
   (desktop devtools, supporting check) → defaults, no throw/no HUD error;
   private-mode session → works in-session, defaults next visit.
5. **Accessibility:** muted + captions on → bail, build refusal, and raid
   banner/toast all readable (full muted loop); captions off → existing
   toasts/banner unchanged (chips, when M lands, are the only thing gone).
6. **Pre-init:** tap HUD mute on title (no sound should ever start), Play →
   silent; move World slider in pause → readout says check on Resume, and
   on resume the new level is heard; no stuck loops after pause/resume or
   vehicle switch; no console errors surfaced in HUD (`index.html:239`).
7. **Peak safety (carried from S3):** Master 100 % + bail + engine +
   traffic pass-by together on speaker — no crackle/clipping; quiet roll
   at low speed still audible under the compressor.

Skipped/not checked: any browser or device run (design-only scope),
loudness measurement, overlay z-index computation beyond the §6 screenshot,
and whether `rsw.settings.v1` lands before or after this slice (the schema
is independent either way). Risk if unverified: R4 overlap and R6 thumb
ergonomics are only decidable on the phone in steps 1–3.

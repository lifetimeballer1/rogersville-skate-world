# SWARM2 2026-12-14 — Audio S-slices: patch-ready spec (NOT applied)

Scope: junction `rogersville-world` only (spawner-stated HEAD `9a35bbd`); line
refs verified by targeted read of `web/game.js`, `web/daynight.js`, `index.html`
on 2026-12-14. Implements S1–S5 from `docs/coverage/SWARM_20261214_audio.md`.
Synth-only, 0 new asset bytes, no new files. **Diffs below are spec only — no
code was edited.**

Shared facts the patch relies on:

- One master graph: `initAudio()` `game.js:5581-5627` builds `master` gain →
  `ctx.destination` (:5590-92); every loop/one-shot connects to `audio.master`
  (`loopNoise` :5602, `noiseBurst` :5645, `thump` :5660, notes :5785). Anything
  inserted between master and destination (S3) covers all of them.
- `loopNoise(type,freq,q)` (:5596-5604) returns `[filter, gain]`, gain starts 0,
  source already started. New persistent loops = one call + gain management in
  `rollSound(dt)` (:5666-5721), which is try/catch-wrapped and early-returns
  when `!audio` (:5667) — audio stays optional per AGENTS.
- `rollSound` is called from `tickUi` (:5567); its `play` gate (:5670) is
  `state.mode==='play' && ctx.state==='running'`, so paused/over silences all
  loops automatically.
- Warning flags reset at dawn (:6435-36) and on startRun (:5921-22), so S1
  earcons fire once per crossing with no extra bookkeeping.

Apply order (avoids hunk collisions): **S3 → S1 → S2 → S4+S5 together**
(S4/S5 share the `initAudio` loop-construction hunk and the end of `rollSound`).

---

## S1 — Raid earcons at golden/dusk crossings + resolution sting

Notes table `sound()` :5761-73, call sites in `raidTelegraphTick` :4915-42 and
`resolveRaidNight` :4862-4912. Pitches kept ≥349 Hz (phone speakers are weak
below ~500 Hz; triangle at 147-196 Hz would barely render).

```diff
--- web/game.js (sound(), notes table ~:5760-73)
-    const saw = kind === 'bail' || kind === 'build-error';
+    const saw = kind === 'bail' || kind === 'build-error' || kind === 'raid-hit';
     const notes = {
       ...
       'build-error': [[138, 0.11], [104, 0.15]],
+      'raid-golden': [[587, 0.10], [880, 0.14]],
+      'raid-dusk': [[880, 0.09], [880, 0.09], [1175, 0.18]],
+      'raid-hit': [[349, 0.12], [233, 0.20]],
     }[kind];
```

```diff
--- web/game.js (raidTelegraphTick golden block, after :4921 raidSay)
     raidSay(text, 4.5);
+    sound('raid-golden');
     raidObjectiveHold = text;
--- web/game.js (raidTelegraphTick dusk block, after :4938 raidSay)
     raidSay(text, 4.5);
+    sound('raid-dusk');
     raidObjectiveHold = text;
--- web/game.js (resolveRaidNight, after :4910 raidSay; success path only —
    early returns at :4863/:4896 precede it, so failed/no-base calls stay silent)
   raidSay(msg, state.survival ? 6 : 3.5);
+  sound('raid-hit');
   return report;
```

Notes: `sound()` no-ops when `!audio` (:5732), so pre-Play/debug calls are safe.
`resolveRaidNight` also fires from probe (:5241), death (:6104), nightfall
(:6166, :6459) — the sting on all is intended; the dev probe sting is harmless.
Raid kinds are not `build-*`, so they do not enter `buildSoundLog` (:5727) —
no headless proof exists for S1; device listen only.

**Risk:** golden vs dusk confused if roll/traffic masks the 3rd note; `raid-hit`
saw at gain 0.09 through S3 compressor is fine, without S3 it is the harshest
one-shot in the game. **Phone proof:** survival run to day ≥4 (or probe), phone
speaker, rolling at speed with a car passing: eyes off banner — golden = two
rising notes, dusk = three higher/faster, resolution = low saw sting; player
can name which phase fired without looking.

## S2 — Touch mute button (≥44 px) + persisted mute

Existing pattern to mirror: `#pause-btn` CSS `index.html:57-59` (48×48px),
wiring `if (pauseBtn) pauseBtn.addEventListener(...)` `game.js:4073-76`,
localStorage try/catch `loadRiderVariant` `game.js:935-942` (keys `rsw.*`).

```diff
--- index.html (CSS after :59)
+  #mute-btn { position: fixed; top: calc(10px + env(safe-area-inset-top, 0px));
+    left: calc(12px + env(safe-area-inset-left, 0px)); width: 48px; height: 48px;
+    border-radius: 24px; font-size: 20px; z-index: 30; }
--- index.html (body, after #pause-btn :137)
 <button id="pause-btn" hidden aria-label="Pause">II</button>
+<button id="mute-btn" aria-label="Toggle sound" aria-pressed="false">🔊</button>
```

```diff
--- web/game.js (element refs, after :35)
 const pauseBtn = document.getElementById('pause-btn');
+const muteBtn = document.getElementById('mute-btn');
--- web/game.js (after :5571 let muted = false;)
-let muted = false;
+let muted = false;
+try { muted = localStorage.getItem('rsw.muted') === '1'; } catch (e) { /* private mode */ }
--- web/game.js (toggleMute :5629-33, rewritten)
 function toggleMute() {
   muted = !muted;
-  if (audio) try { audio.master.gain.setTargetAtTime(muted ? 0 : 1, audio.ctx.currentTime, 0.03); } catch (e) {}
+  if (audio) try { audio.master.gain.setTargetAtTime(muted ? 0 : MASTER_ON, audio.ctx.currentTime, 0.03); } catch (e) {}
+  try { localStorage.setItem('rsw.muted', muted ? '1' : '0'); } catch (e) { /* private mode: choice does not persist */ }
+  if (muteBtn) { muteBtn.textContent = muted ? '🔇' : '🔊'; muteBtn.setAttribute('aria-pressed', String(muted)); }
   try { toast(muted ? 'Sound off (M)' : 'Sound on (M)', 1.2); } catch (e) {}
 }
--- web/game.js (wiring, after pauseBtn wiring :4073-76)
+if (muteBtn) {
+  muteBtn.textContent = muted ? '🔇' : '🔊';
+  muteBtn.setAttribute('aria-pressed', String(muted));
+  muteBtn.addEventListener('click', toggleMute);
+}
```

`MASTER_ON` is defined by S3 (`const MASTER_ON = 0.9;` near :5571) — S2/S3 must
land together or use literal `0.9` in both places; do not leave `toggleMute`
restoring 1.0. `initAudio` already honors initial `muted` (:5591), so a
persisted mute is silent from the first Play tap with no change there (beyond
S3's value). Optional one-liner: add `'#mute-btn'` to the photo-mode hide list
at :4190 so screenshots stay clean. Deliberately **not** mirroring
`pauseBtn.hidden` toggling (8+ sites: :2801, :5839, :5974, :5988, :5995, :6014,
:6047, :6086, :6127) — always-visible top-left avoids touching all of them.
Keyboard M (:3992) unchanged; button and M share `toggleMute()` so icon, toast,
and persistence stay in sync. Touch: `click` works for taps; the button is
outside `#pad`'s `pointer-events:none` subtree, and canvas drag-look does not
cover it (same as `#pause-btn`/`#use-btn` today).

**Risk:** title/pause `.overlay` stacking — if an overlay's z-index beats 30,
the button is covered on title/pause screens (in-play it is visible and usable;
audio cannot start before Play anyway, and persisted state applies at
`initAudio`). Patcher: confirm against `.overlay` z-index in `index.html` CSS
— not read here. **Phone proof:** tap mute mid-roll → all sound gone <100 ms
(ramp tau 0.03 at :5631), icon flips to 🔇; restart the run (and reload page) →
still 🔇 and silent after Play; tap again → sound returns. Repeat with M key
on desktop to confirm sync.

## S3 — Master compressor (phone-speaker safety)

```diff
--- web/game.js (near :5571)
 let muted = false;
+const MASTER_ON = 0.9; // headroom under the compressor; toggleMute restores this, not 1.0
--- web/game.js (initAudio :5590-92)
     const master = ctx.createGain();
-    master.gain.value = muted ? 0 : 1;
-    master.connect(ctx.destination);
+    master.gain.value = muted ? 0 : MASTER_ON;
+    const comp = ctx.createDynamicsCompressor();
+    comp.threshold.value = -18; comp.knee.value = 18; comp.ratio.value = 6;
+    comp.attack.value = 0.004; comp.release.value = 0.24;
+    master.connect(comp); comp.connect(ctx.destination);
--- web/game.js (audio object :5621-22)
     audio = { ctx, master, buffer, skateBP, skateGain, bikeGain, trafBP, trafGain,
-              engine, engineLP, engineGain, lfoGain };
+              engine, engineLP, engineGain, lfoGain, comp };
```

`toggleMute` change is in the S2 hunk above (restore `MASTER_ON`). No other
site touches master gain (grep-confirmed: only :5591 and :5631).

**Risk:** pumping on the 9 Hz engine-idle LFO (:5615-19) or traffic swells
making quiet loops duck audibly; release 0.24 s is the mitigation — if pumping
is heard, raise release before lowering ratio. **Phone proof:** bail + engine
at full throttle + nearest-car pass-by simultaneously on speaker: no crackle/
harsh clipping; engine idle putt still even (no swell-swell); roll at low speed
still audible (compressor threshold not swallowing quiet loops).

## S4 — Persistent grind loop (duration feedback)

Entry tick unchanged: `sound('grind')` noise burst :5750-51 + notes :5763 at
both call sites — grind entry (:6380) **and manual entry (:6262, which reuses
the 'grind' kind; do not key the loop off it)**. The loop keys off the `grind`
object only, which `rollSound` already reads (`skateOn` excludes `grind`
:5674, so roll and grind-loop never double). `grind` is nulled on exit
(:6399), bail, restart, and vehicle switch (:3939, :5414, :5817, :6001, :6022)
— the gain gate below silences it in all paths with no extra cleanup. Manuals
need no loop: `skateOn` does not exclude `manual`, so roll already sounds
through a manual.

```diff
--- web/game.js (initAudio, after :5607 trafBP line — shared hunk with S5)
     const [, bikeGain] = loopNoise('lowpass', 900, 0.7);
     const [trafBP, trafGain] = loopNoise('bandpass', 700, 0.6);
+    const [grindBP, grindGain] = loopNoise('bandpass', 2400, 2);
--- web/game.js (audio object :5621-22)
     audio = { ctx, master, buffer, skateBP, skateGain, bikeGain, trafBP, trafGain,
-              engine, engineLP, engineGain, lfoGain };
+              engine, engineLP, engineGain, lfoGain, comp, grindBP, grindGain, ambLP, ambGain };
--- web/game.js (rollSound, after traffic block :5716-17)
     audio.trafGain.gain.setTargetAtTime(tGain, t, 0.12);
     audio.trafBP.frequency.setTargetAtTime(tFreq, t, 0.15);
+    // Grind loop: bandpass noise for the whole trick, gain/centre by speed.
+    const grindOn = play && !!grind;
+    const g01 = clamp(Math.abs(v) / 8, 0, 1);
+    audio.grindGain.gain.setTargetAtTime(grindOn ? 0.03 + g01 * 0.09 : 0, t, 0.05);
+    audio.grindBP.frequency.setTargetAtTime(1800 + g01 * 1400, t, 0.08);
```

**Risk:** stuck loop if a future path nulls `grind` outside `rollSound`'s view —
impossible today (same module variable), and pause/idle already gate via
`play`. Frequency swing 1800→3200 Hz could whistle on phone speakers at low
speed — floor gain 0.03 keeps it present but check. **Phone proof:** ollie onto
a ledge and hold a long grind: scrape sounds continuously, rises in pitch/level
with speed, stops cleanly at ledge end and on bail (no tail, no stuck noise in
pause or after vehicle switch).

## S5 — Night ambience bed (wind) + sparse crickets

`web/daynight.js` has no audio (by design, :8-11 "does not read input or the
clock") — keep it that way; drive the bed from `game.js` via the existing
`survival.night.getProgress()` (`daynight.js:162`; set every frame at
`game.js:6455`). Outside survival the progress stays at the 0.25 noon default
(`daynight.js:71`), so `night01` is 0 and the bed is silent in timed/free runs.

```diff
--- web/game.js (module state, after :5572 bikePhase line)
 let bikePhase = 0, bikeTick = 0; // crank radians accumulated for chain clicks
+let cricketT = 0; // seconds until the next cricket chirp (rollSound)
--- web/game.js (initAudio, after :5607 trafBP line — same hunk as S4)
     const [trafBP, trafGain] = loopNoise('bandpass', 700, 0.6);
     const [grindBP, grindGain] = loopNoise('bandpass', 2400, 2);
+    const [ambLP, ambGain] = loopNoise('lowpass', 380, 0.5);
--- web/game.js (chirp helper, after thump() ends :5662, before rollSound comment :5664)
+// Sparse cricket chirp: three short sine pulses ~4.2 kHz (synth, no sample).
+function chirp(at, peak) {
+  const ctx = audio.ctx;
+  for (let i = 0; i < 3; i++) {
+    const osc = ctx.createOscillator(), g = ctx.createGain();
+    osc.type = 'sine'; osc.frequency.value = 4200 + Math.random() * 300;
+    const s = at + i * 0.07;
+    g.gain.setValueAtTime(0.0001, s);
+    g.gain.exponentialRampToValueAtTime(peak, s + 0.008);
+    g.gain.exponentialRampToValueAtTime(0.0001, s + 0.04);
+    osc.connect(g); g.connect(audio.master);
+    osc.start(s); osc.stop(s + 0.06);
+  }
+}
--- web/game.js (rollSound, after the S4 grind block)
+    // Night bed: wind loop + crickets ramp in from golden (0.5) to night (1).
+    const p01 = (survival && survival.night && survival.night.getProgress)
+      ? survival.night.getProgress() : 0.25;
+    const night01 = clamp((p01 - 0.5) / 0.5, 0, 1);
+    audio.ambGain.gain.setTargetAtTime(play ? night01 * 0.035 : 0, t, 0.4);
+    audio.ambLP.frequency.setTargetAtTime(280 + night01 * 220, t, 0.5);
+    cricketT -= dt || 0;
+    if (play && night01 > 0.25 && cricketT <= 0) {
+      chirp(t, 0.014 * night01);
+      cricketT = 0.4 + Math.random() * 1.6;
+    }
```

`clamp` is already in scope in `rollSound` (used :5675+). Chirp node churn is
≤3 short oscillators per ~0.4-2 s — same one-shot pattern as existing notes
(:5777-88), negligible CPU. Gain ceiling 0.035 sits well under skate roll
(0.14) so it never masks heroes; with S3 below it in the chain it is also
protected from summing peaks.

**Risk:** wind loop reading as hiss/fan noise on a phone speaker (lowpass 380
mitigates; if hissy, drop centre to ~300 and gain to 0.025); crickets at
4.2 kHz may be near-inaudible on small speakers or annoying at full gain —
peak 0.014 is deliberately faint, tune by ear only. **Phone proof:** survival,
stand still at night (progress ≥0.75) on speaker: faint wind + occasional
chirps audible under silence; at dawn (progress <0.5) both fade out within
~1 s; in a timed 2:00 run neither appears at all.

---

## Combined verification (after patch lands)

1. Headless sanity (cheap, not proof of audibility): no console errors on
   Play tap → `startRun` (:5802) → `initAudio`; `audio.comp` exists; mute
   toggle flips `muted`, icon, and `rsw.muted`.
2. Phone-speaker pass per slice above — eyes-off where stated. `buildSoundLog`
   does **not** cover raid/grind/ambience kinds, so invocation logs prove
   nothing here; only the device listen counts.
3. Regression spots: start earcon still clean (:5765), roll stops in air /
   pause / vehicle switch, M key still works and syncs with the button,
   no stuck grind/ambience loop after quit-to-title.

Skipped/not checked: any device listening (cloud/light scope), `.overlay`
z-index vs 30 (S2), `node --check`/headless run (no shell here; patcher should
syntax-check `web/game.js` — note it is an ES module with imports, :23), and
cloud-repo identity vs this junction mirror. Risk if unverified: S3 pumping and
S5 hiss are only detectable on the phone speaker in the proof steps above.

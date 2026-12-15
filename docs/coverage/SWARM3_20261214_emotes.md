# SWARM3 — Emote system audit + design (Wave / Point / Victory)

Date: 2026-12-14 · Aspect: emotes in pause (triggers, per-rig/vehicle playback,
silent failures, spam/cooldown, survival appropriateness, photo-mode posing)
Scope: read-only code audit via the rogersville-world junction. No browser, no
code edits. Tree audited: junction HEAD `93fc92e` (game code). Rider clip
inventory/durations parsed from the GLB JSON of all five `assets/player/*.glb`
files. Runtime claims are code-traced plus the prior headless probe record
(`docs/coverage/PLAYTHROUGH_QA2.md:88`); §5 is the proof bar that closes the
device gap. The earlier pause lane flagged the silent-failure issue
(`SWARM3_20261214_pause.md:129-146,227-228,250-251`) — re-verified here at
current line numbers.

## 0. Verdict: mechanics PASS, UX NEEDS REVISION

The playback core is sound and unusually tidy for a cosmetic system: a
dt-driven mixer override with coherent cancellation, exact clip-duration
timers, and full clip parity across all five rider variants and all twelve
vehicle types. What is missing is everything around the core — failure
feedback, spam/speed gates, vehicle/survival appropriateness, and any
photo-mode posing surface. No gameplay effect exists to exploit (emotes are
pure animation), so every gap below is comprehension/feel, not balance.

What already works (keep):

- One shared path for manual and auto emotes: `startEmote` → `playClip` →
  `rig.emoteT` hold in `tickPlayerAnimations` (`web/game.js:1417-1426,1440-1451`).
- Cancellation is coherent: drive keys/pad cancel (`:3978,:4019`), trick states
  (manual/grind/air/bail/ollie) cancel in-tick (`:1444`), bail/restart/`setVeh`
  clear all rigs (`:3956,:5424,:5823`).
- Timers are dt-driven, not wall-clock (`:1410-1412`), so they never jump on a
  hitch — though they do drain behind pause (G5).
- All 5 rider GLBs (A Slate … E Summer) contain identical animation lists
  including `EmoteWave` (2.0 s), `Point` (1.0 s), `Victory` (1.5 s) — verified
  by parsing each file; durations exactly match `EMOTE_DUR` (`:1417`).
- Auto-`Victory` on challenge completion queues correctly for the first clean
  grounded frame instead of interrupting a trick (`:1361-1364,:1452-1456`).

## 1. Glossary (6)

| Term | Meaning here |
|---|---|
| Emote | One of three rider clips — `EmoteWave` (button "Wave"), `Point`, `Victory` — played as a temporary override of normal locomotion animation. |
| Rig / mixer / action | Per-vehicle-type player rig `rigs[type]`; its `THREE.AnimationMixer` + `actions[name]` map built from the rider GLB (`web/game.js:978-984,1099-1109`). Procedural fallback rigs have neither. |
| Clip parity | All five rider variants carry the same 12 clips, so availability never depends on variant **A–E** today (parsed, §0). |
| Resume-first | Pause-menu emote tap calls `resumeGame()` before `startEmote()` (`web/game.js:4042-4045`) — the phone path in, since pause is the only emote surface. No `resume` then emote mid-ride equivalent on touch. |
| `pendingVictory` | Boolean queue set when a challenge completes mid-trick; fires `Victory` on the first clean grounded frame (`web/game.js:1355-1364,1452-1456`). |
| Photo pose (proposed) | Holding an emote's frame still inside photo mode for `saveShot`. **Does not exist** — photo mode is HUD-hide only (`web/game.js:5314-5320`). See G4/M1. |

## 2. Emote inventory per rig / mode

Availability is a property of the **rider** GLB, not the vehicle: every GLB rig
clones the same rider template into a type-specific offset
(`buildGlbRider`, `web/game.js:966-985,1099-1106`; offsets `:888-906`). All
three clips therefore exist on every type whenever a rider GLB loaded:

| Rig category (`rigCat`, `:229-233`) | Types | Emotes available | Stop/speed/seated notes |
|---|---|---|---|
| skate | skate, longboard | Wave, Point, Victory | Standing clips on deck; plays at any roll speed (no `v` gate). |
| bike | bike, ebike | Wave, Point, Victory | Standing clips at saddle offset; feet/hands leave cranks/bars while `BikePedal` is overridden. |
| car | car, police, taxi, atv | Wave, Point, Victory | Same on-foot clips at seat offset — code acknowledges the absurdity for Victory (`:1415-1416`) but applies it to all three, unlabelled in UI. |
| pickup | pickup, farm | Wave, Point, Victory | As car. |
| suv | suv, trail | Wave, Point, Victory | As car. |
| _any_ type, procedural fallback | all 12 | **none** | `makeRig` returns no mixer/actions (`:846`); GLB rig without a rider likewise (`:1096-1106`). `startEmote` returns false (`:1420`). |

Triggers:

| Trigger | Emotes | Where | Notes |
|---|---|---|---|
| Pause buttons | Wave / Point / Victory | `index.html:193-195`; handler `web/game.js:4041-4045` | Resume-first; return value ignored (G1). No heading, no `aria-pressed`/disabled state. |
| Keyboard `V` | Wave only | `web/game.js:3996` | Fires in every mode; silently dead outside `play` (does **not** resume from pause, unlike the buttons). Point/Victory have no keyboard path. |
| Challenge completion (auto) | Victory | `web/game.js:1361-1364` → tick `:1452-1456` | Once per challenge per run (`chalDone` guard `:1355`); queued if mid-trick. |
| Headless probe | any | `window.__rsw.startEmote` (`:1431`) | How QA2 forced/visual-verified emotes (`PLAYTHROUGH_QA2.md:88`). |
| Gamepad / in-play touch row | — | — | None. Touch drivers (`[data-k]`, `:4018-4025`) only cancel. |

Mode matrix (`startEmote` gate is only `state.mode==='play' && !manual &&
!grind && !air && !bail`, `:1421`):

| Mode | Manual emotes | Auto-Victory | Notes |
|---|---|---|---|
| Timed 2:00 (`play`) | ✓ (V = Wave; pause buttons all) | ✓ | Clock keeps running during Wave at speed — costless pose, no penalty. |
| Free skate (`play`) | ✓ | ✓ | Same. |
| Survival (`play`) | ✓ — no survival gate anywhere in `startEmote` | ✓ — challenges reset/run in survival too | Tonal clash is a design call, not a bug (G3). Photo button hidden in survival (`index.html:113`) but emote row is not. |
| Paused | Buttons resume-then-play ✓; `V` dead | queued state frozen* | *But the emote timer itself drains behind pause (G5). |
| Title / over / compare | ✗ (compare sets `paused`, `:2793-2807`) | ✗ | Silent for `V`. |
| Build mode (inside play) | ✓ (no build gate) | ✓ | `v=0` in build; harmless posing surface nobody asked for. |
| Photo mode (inside play) | Keyboard `V` only; pause/pad UI CSS-hidden (`:4187-4193`) | ✓ | No pose-hold (G4). |

## 3. Top 5 gaps

### G1 — Silent failure on every refusal path (pause lane flag, re-verified)

`startEmote` returns `false` for five distinct reasons — no rig/mixer, missing
clip, not in `play`, manual/grind/air/bail (`web/game.js:1420-1421`) — and
**both callers ignore it**: the pause handler discards the return
(`:4042-4044`) and the `V` handler doesn't check it (`:3996`). The pause lane
(`SWARM3_20261214_pause.md:134-138`) named this; it is unchanged at
`93fc92e`, and the resume-first pattern makes it worse than a dead button: a
phone player who pauses mid-air, taps Wave, is silently resumed into the air
with no pose and no explanation. The buttons are also never disabled
pre-flight — contrast rider-variant buttons, disabled when their GLB failed
(`:1210-1211`) — even though rider loads fail silently by design
(`.catch(() => {})`, `:1121-1126`) leaving procedural rigs with no mixer
(`:846,:1096`). `V` in pause/title/over is the same silent dead key on desktop.
Fix is S1.

### G2 — No cooldown: same-emote spam extends forever; switching is free

There is no cooldown field anywhere. Re-starting the *same* emote is a
one-two punch: `playClip` no-ops when `currentAnim === name` (`:1156`, so the
clip never restarts) while `startEmote` still resets `emoteT` to full duration
(`:1424`), and every clip is `LoopRepeat, Infinity` (`:982`). Tapping `V`
every <2 s therefore waves **forever** at zero cost; alternating Wave/Point/
Victory interrupts instantly with a 0.15 s crossfade (`:1160-1162`) and resets
the timer each time. No other system gets priority — an auto-Victory can be
stomped the same frame. Cosmetic only, but "spam Wave while rolling" is the
first thing a player discovers, and it makes the duration table meaningless.

### G3 — No speed, vehicle, or survival appropriateness gate

`startEmote` checks trick state but never `player.v` and never vehicle
category (`:1421`): full-speed car/bike/skate emotes all play standing clips
at their seat/saddle/deck offsets (§2). The code owns this for Victory —
"plays on the current rig as-is, even in a car (no transform invented for the
absurd cases)" (`:1415-1416`) — but the UI never labels it, and the same
absurdity applies to Wave/Point. On the bike the rider's feet leave the
cranks while the bike rolls on; on skate the push/glide loop is replaced by
a frozen-tier pose at 8 m/s. Nothing breaks mechanically (emote is
animation-only; air/manual/grind/bail are correctly excluded), so this is a
feel/taste gate, not an exploit fix — but it needs an owner decision, and
survival (above) is the sharpest instance: a challenge-completion Victory
dance during the night swarm is tonally wrong even if harmless.

### G4 — Photo-mode posing use: the hook doesn't exist (but it's cheap)

Photo mode is a body-class HUD-hide (`web/game.js:5314-5320,4187-4193`); play,
the clock, and `tickPlayerAnimations` all continue. The emote surface is
exactly what photo mode hides: pause panel (display:none) and the touch pad,
leaving only desktop `V` — and even then the pose is a moving clip, so
`saveShot` (`:5329-5341`, renders on demand) captures a lucky frame, not a
chosen one. There is no hold/freeze, no scrub, and paired with the chase
camera there is no "stop, wave, shoot" flow on the primary phone target. The
good news: `startEmote` already works inside photo mode (mode stays `play`),
and the emote branch in the tick is a single early-return
(`:1443-1450`) — freezing `emoteT` decrement + mixer advance while
`photoMode` is a few lines (M1). This is the highest-value design addition:
emotes are the only pose system the game has, and photo mode is where poses
matter.

### G5 — Timer drains behind pause; duration duplication; two latent losses

- **Pause drain:** `frame()` calls `tickPlayerAnimations(dt)` unconditionally
  (`:6923`), and the emote branch decrements `emoteT` with no mode gate
  (`:1447`). Pausing mid-emote burns the remainder behind the overlay —
  directly against the stated intent ("never jumps or double-fires across a
  pause", `:1411-1412`). Code-traced; visual impact is minor (emote simply
  ends), but the comment promises the opposite.
- **Duplicated durations:** `EMOTE_DUR` (`:1417`) hand-copies the GLB clip
  lengths (verified identical today: 2.0/1.0/1.5 s). A Blender retime silently
  truncates (timer shorter) or loops (`LoopRepeat`, timer longer) with no
  signal. Duration should come from `action.getClip().duration`.
- **`pendingVictory` loss:** the queue flag is cleared *before* the attempt
  (`:1454-1455`); if `startEmote` then fails (procedural rig, race with bail)
  the celebration is silently dropped rather than re-queued.
- **Rider-swap blackout (latent):** `swapRiderVariant` replays the previous
  clip on the new mixer but leaves `emoteT` untouched (`:1179-1196`); if a
  future variant lacked the emote clip, `currentAnim` stays null and the
  emote branch holds an empty mixer until the timer expires
  (`:1443-1449`). All A–E variants have parity today, so this is a tripwire
  for the next rider GLB, not a live bug.
- **No tests:** `tests/` and `web/*_test.html` contain zero emote references;
  the only runtime evidence is the QA2 probe (`PLAYTHROUGH_QA2.md:88`).

Minor: no Emote heading in the pause row (`index.html:192-196`, rider/
challenges rows have JS h2s); pending-Victory check omits the `input.ollie`
cancel the emote branch has (`:1444` vs `:1452-1453`) — a one-frame flash at
worst; `emoteName` is written (`:1423`) but only read by probes.

## 4. Slices (proposed, not implemented)

### S — small, do first (game.js + index.html only)

1. **Failure feedback (G1):** make `startEmote` optionally report a reason
   (return code or set `rig.emoteFail`) and toast it at both call sites —
   e.g. "Wave needs solid ground — land first", "No rider loaded for emotes".
   Disable `[data-emote]` buttons when the current rig has no mixer/clip,
   mirroring `updateRiderButtons` (`:1210-1211`); sync in `setVeh`/init.
   Give `V` the buttons' resume-first behaviour so desktop/phone agree.
2. **Anti-spam (G2):** if the same emote is already active, don't reset
   `emoteT` (skip the `:1424` reset when `rig.emoteName === name &&
   rig.emoteT > 0`) — one condition kills infinite extension. Optional:
   0.75 s lockout between *different* emotes, dt-accumulated on the rig
   (same pattern as `emoteT`, no wall clock).
3. **Cheap appropriateness gate (G3, owner knob):** require near-stop
   (`player.v < 0.5`) for car-category and bike-category emotes; leave skate
   free at grounded speed (rolling poses are skate culture). Reasons flow
   through S1's toast. Survival: suppress auto-Victory only
   (`:1361` gate on `!state.survival`), keep manual emotes — smallest tonal
   fix, fully reversible.
4. **Photo emote row v0 (G4):** three 44 px buttons visible only in
   `body.photo-mode`, above the Save button, wired through the existing
   `[data-emote]` handler (`:4041-4045` picks them up by selector; mode is
   already `play`). Phone parity with desktop `V` at zero new logic.
5. **Heading + labels:** static `Emote` h2 over the row (`index.html:192`),
   `aria-label`s naming the clip/vehicle behaviour ("Wave (standing — best
   stopped)" once S3 lands).

### M — coherent pass

6. **Photo pose-hold (G4, the hook):** in the tick emote branch
   (`:1443-1450`), while `photoMode` is on, freeze both the timer and the
   mixer after a short settle (e.g. hold from 0.5 s into the clip): skip
   `emoteT -= dt` and `mixer.update(dt)` — the skeleton simply keeps its last
   evaluated pose, `saveShot` renders it deterministically. Clear the hold
   on photo exit, any drive input (existing cancel paths), or a second tap
   of the same emote button (toggle). Design decision for the owner: hold
   automatically in photo mode, or explicit "Hold pose" tap — auto-hold is
   simpler and matches "enter photo = compose".
7. **Duration from clip (G5):** set emote timers from
   `rig.actions[name].getClip().duration` in `startEmote`, delete the
   `EMOTE_DUR` duplication; set the three emote actions to `LoopOnce` at
   build (`:980-984`) so a mismatched timer holds the end frame visibly
   instead of looping silently.
8. **Pause-drain fix (G5):** gate the emote decrement (and ideally the whole
   tick) on `state.mode === 'play'`. Coordinate with the bail lane: the same
   gate freezes `bailT/ollieT/idleT` behind pause — decide once, for all
   animation timers, not per-feature.
9. **`pendingVictory` retry:** only clear the flag when `startEmote` returns
   true (`:1454-1456`); add `input.ollie` to its guard for symmetry with
   `:1444`.

### L — only if S+M land and players ask

10. **Per-category emote clips:** seated Wave/Point (CarDrive-based) and a
    one-hand bike wave that keeps feet on cranks, authored in Blender into
    all rider GLBs; `startEmote` picks clip by `rigCat`. This is the real
    fix for G3's car absurdity — S3 is the stopgap. Cost is asset work, not
    code.
11. **Photo studio on the same hook:** pose scrub (set `action.time`
    directly while held), emote name + spot in the `saveShot` filename
    (`:5334`), share-sheet export. All hang off M6's hold state.
12. **Keyboard parity:** `V` cycles Wave → Point → Victory on successive
    presses *after* expiry (must compose with S2's no-reset rule); ped
    wave-back reactions need new ped clips — park unless asked.

## 5. Proof bar (phone-verifiable; headless alone is not acceptance)

Pre-seed: any rider variant; viewport 390×844. Zero console errors and a clean
HUD error line (`index.html:232-246`) throughout.

1. **Matrix (headless probe, `__rsw.startEmote`):** for a sample type per
   category (skate, bike, car, pickup, suv + atv) × 3 emotes: assert
   `emoteName`/`currentAnim` set and `emoteT > 0`; screenshot mid-clip each.
   Force procedural fallback (block rider GLBs): all three return false **and**
   show the S1 toast; pause buttons disabled.
2. **Guard matrix:** attempt each emote in manual, grind, air, bail, paused
   (via `V`), title, over, compare → no pose, correct reason toast each;
   grounded-pause → tap Wave (touch) → resumes *and* waves.
3. **Spam (S2):** tap `V` every 0.5 s for 6 s → Wave still ends at its 2 s
   duration from first trigger (timer not extended); switch emotes → lockout
   honoured if implemented.
4. **Speed/vehicle (S3):** car and bike at speed → refused with toast; at stop
   → plays. Skate rolling → plays (accepted evidence screenshot per category,
   so the "absurdity" is a chosen, labelled look — or the gate is tightened).
5. **Survival:** night, challenge completes → no auto-Victory (if S3 taken);
   manual Wave still available and documented as intentional.
6. **Photo pose (S4+M6, touch-only):** stopped on skate → enter photo mode →
   tap Wave in the photo row → pose holds: two `saveShot`s 2 s apart are
   frame-identical; exit photo → locomotion/emote timer resume cleanly, no
   stuck pose, no stuck mixer. Desktop `V` parity spot-check.
7. **Pause drain (M8, if taken):** start Wave, pause 4 s, resume → remaining
   emote time plays (screenshot before/after), matching the `:1411` intent.
8. **Duration parity (M7):** script asserts `EMOTE_DUR`/clip durations equal
   for all five rider GLBs (or the dict is gone and the assert targets
   `getClip().duration`); deliberately retime one clip in a scratch GLB →
   emote follows the clip, no silent loop/truncation.

Skipped: live-device run (CLOUD/LIGHT constraint) and visual quality judgement
of the clips themselves (Blender lane's). Risk: line numbers in `web/game.js`
drift fast — re-grep `startEmote|EMOTE_DUR|data-emote` before implementing.

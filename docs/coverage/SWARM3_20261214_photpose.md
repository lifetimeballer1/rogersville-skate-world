# SWARM3 — Photo pose emote implementation spec (M6 pose-hold, diff-ready)

Date: 2026-12-14 · Aspect: freeze emote in photo mode, photo emote row,
spam/cooldown (G2), speed/survival gates (G3), silent-failure feedback (G1)
Scope: spec only — no code edits, no browser. Tree: junction HEAD `93fc92e`
(verified). Builds on `SWARM3_20261214_emotes.md` (G1–G5, S1–S5, M6–M9);
this doc refines that lane's M6 into an implementable diff. All snippets are
NOT applied. Line refs are `web/game.js` unless noted.

## 0. Verdict: GO — small, but three naive implementations fail silently

The hook is exactly where the emotes lane put it: the emote branch in
`tickPlayerAnimations` is one early-return (`:1443-1450`), `startEmote`
already works inside photo mode (mode stays `play`, `:1421`), and `saveShot`
renders on demand from the last evaluated skeleton (`:5329-5331`) — it never
calls `mixer.update`, so a frozen mixer is captured deterministically with no
`preserveDrawingBuffer` change. No asset or engine work.

What makes a naive version wrong:

1. **Failure toasts are invisible in photo mode.** `toast()` (`:5371-5375`)
   writes `#toast`, which photo CSS forces `display:none` (`:4188`). The G1
   fix must use a photo-visible channel, not plain `toast()` (§3.3).
2. **Four cancel sites bypass `cancelEmote()`.** Direct `emoteT = 0` writes at
   `:3956` (setVeh), `:5424` (bail), `:5823` (startRun reset) plus the tick's
   own trick-cancel (`:1444-1445`) never call `cancelEmote` (`:1427-1430`).
   A `poseHold` flag cleared only in `cancelEmote` sticks forever.
3. **A JS-created photo row misses the existing binding.** The `[data-emote]`
   handler binds at `:4041`; `saveBtn` is created at `:4211-4217`, *after*
   it. A row built next to `saveBtn` needs its own bind (or a factored
   handler) — `querySelectorAll` at `:4041` will never see it (§3.1).

## 1. Glossary (6)

| Term | Meaning here |
|---|---|
| poseHold | New per-rig boolean: emote timer + mixer frozen while `photoMode` is on. Does not exist today. |
| Settle | Delay after emote start before the hold engages, so the freeze lands on a readable pose, not the 0.15 s crossfade (`:1160-1162`). Per-emote constant, §3.2. |
| emoteAge / emoteT | `emoteAge` (new): dt seconds since the active emote started. `emoteT` (existing `:1424`): dt seconds remaining. Age accumulates whether or not photo mode is on. |
| Reason code | New string on the rig (`emoteFail`) set by `startEmote` on every `false` return, so call sites can say *why* (G1). Probe API keeps returning boolean. |
| Photo row | Three `data-emote` buttons + status line, visible only in `body.photo-mode`; the touch entry point (today's phone path is pause-only, and `#pause` is hidden in photo mode, `:4190`). |
| Render-on-demand | `saveShot` calls `renderer.render` then `toDataURL` (`:5330-5331`). Captures whatever skeleton the mixer last evaluated — the property the hold exploits. |

## 2. Current audit (emote × photo, at `93fc92e`)

| Fact | Evidence |
|---|---|
| Emote core | `startEmote` `:1418-1426` (gates: rig/mixer/clip `:1420`; `play` + `!manual/grind/air/bailT` `:1421`); timers `EMOTE_DUR` `:1417` = 2.0/1.5/1.0 s; clips `LoopRepeat, Infinity` `:982` |
| Tick hold to replace | `:1443-1450`: trick-cancel `:1444-1445`, else `emoteT -= dt; mixer.update(dt); return` `:1447-1449`. Skipping both lines freezes the skeleton (all other `mixer.update` sites are locomotion/bail `:1463,:1497` — unreachable while this branch returns — and peds `:2042`, a different mixer) |
| Loop is unconditional | `frame()` calls `tickPlayerAnimations(dt)` every frame (`:6923`) with no mode gate — emoteT also drains behind pause (emotes G5). Photo freeze does not fix that; pause from photo exits photo first (`:5971` via `clearTransientOverlays`), see §3.2 |
| Photo mode is HUD-hide only | `setPhotoMode` `:5314-5320` toggles body class + `#save-shot-btn` (`:4194-4195`); play/clock/`update()` continue. `#pause`, `#pad`, `#toast` all hidden (`:4187-4193`) — the existing emote surface is exactly what disappears |
| Photo emote entry today | Desktop `V` → Wave only (`:3996`), and the headless probe `__rsw.startEmote` (`:1431`). No touch path. No Point/Victory key path |
| saveShot | `:5329-5341`: synchronous `renderer.render` + `toDataURL('image/png')`, filename is TOD-only (`:5334`), sets `__rsw.lastShotLength` (`:5338`). Not exposed on `__rsw`; harness must click the button or a seam is added (§5) |
| Spam (G2) | No cooldown anywhere. Same-name re-tap: `playClip` no-ops (`:1156`) but `startEmote` resets `emoteT` (`:1424`) → infinite Wave via `V` every <2 s. Switching emotes is free |
| Gates today (G3) | `startEmote` never reads `player.v`, vehicle category, `state.survival`, or `buildMode`. Standing clips play seated at speed (acknowledged `:1415-1416`). Note survival already hides `#photo-btn` (`index.html:113`) but the `F` key (`:3994`) is *not* survival-gated (unlike `T`, `:3995`) |
| Auto-Victory (G4-adjacent) | Challenge completion tries `startEmote('Victory')` immediately, queues `pendingVictory` on failure (`:1361-1364`); tick fires it on the first clean grounded frame (`:1452-1456`), clearing the flag *before* the attempt (`:1454`). Nothing excludes photo mode — an unrequested Victory would start (and under this spec, freeze) mid-shoot |
| Cancel paths | `cancelEmote()` `:1427-1430` called from drive keys `:3978` and pad `:4019`; direct `emoteT=0` at `:3956,:5424,:5823` (see §0.2). `swapRiderVariant` (`:1179-1196`) preserves `emoteT` and restores `action.time` (`:1194`) on the new mixer — a held pose transfers correctly if `poseHold`/`emoteAge` are left alone |
| Categories | `player.type` is the category (`:3935`, `rigCat` `:229-233`): skate / bike / car / pickup / suv. Speed gate keys off `player.type !== 'skate'` |

## 3. Spec per gap

### 3.1 Entry points: the photo row (G4 surface)

Build the row in JS next to `saveBtn` (`:4211-4217`) — the `.html` alternative
fails because the pause panel is `display:none` in photo mode (`:4190`) and
`saveBtn`'s precedent is JS-created. Two ordering requirements:

- Factor the `:4041-4046` handler into `bindEmoteBtn(b)` and call it for the
  new buttons (the `:4041` query runs before `:4217` creates them).
- Row visibility via `photoStyle` (`:4186-4196`): append
  `#photo-emote-row{display:none} body.photo-mode #photo-emote-row{display:flex}`
  plus `body.survival-mode #photo-emote-row{display:none!important}` (defense
  in depth behind §3.4's entry gate). Layout mirrors `saveBtn`: fixed,
  centered, `bottom: calc(82px + env(safe-area-inset-bottom,0px))` (above the
  26 px/44 px save button), buttons `min-width:84px;height:44px` (phone
  target). Status line (`#photo-emote-msg`, `aria-live="polite"`) sits above
  the row, fixed height so layout never shifts between saves.

```js
// NOT APPLIED — after saveBtn creation (~:4217), inside the same creation block:
const photoRow = document.createElement('div');
photoRow.id = 'photo-emote-row';
photoRow.style.cssText = 'position:fixed;left:50%;bottom:calc(82px + env(safe-area-inset-bottom,0px));' +
  'transform:translateX(-50%);gap:8px;z-index:9;';
for (const [name, label] of [['EmoteWave','Wave'], ['Point','Point'], ['Victory','Victory']]) {
  const b = document.createElement('button');
  b.dataset.emote = name; b.textContent = label; b.className = 'photo-emote-btn';
  b.style.cssText = 'min-width:84px;height:44px;padding:0 12px;font-size:15px;';
  b.setAttribute('aria-label', label + ' (photo pose)');
  photoRow.appendChild(b); bindEmoteBtn(b); // factored from :4041 — see §0.3
}
document.body.appendChild(photoRow);
```

`bindEmoteBtn` keeps today's resume-first behaviour (`:4043`) — a no-op in
photo mode (`state.mode === 'play'`) — and gains the G1 feedback (§3.3).
Desktop parity: `V` (`:3996`) already reaches Wave in photo mode; it inherits
toggle-release (§3.2) for free.

Disabled sync: extend the `updateRiderButtons` pattern (`:1205-1211`) with
`syncEmoteButtons()` — `[data-emote]` buttons (pause row *and* photo row)
disabled when the current rig lacks mixer/clip for that name; call from
`setVeh` (`:3955` loop area) and rider-load completion (`:1149,:1200` call
sites). Today pause emote buttons are never disabled (emotes G1).

### 3.2 Freeze / resume semantics (M6 core)

New per-rig fields, initialised lazily like `ollieT` (`:1468` pattern is
avoided — set them in `startEmote`/`cancelEmote` so no constructor change):

```js
const POSE_SETTLE = { EmoteWave: 0.5, Point: 0.45, Victory: 0.6 }; // s; verify per clip, §5
```

Tick branch replacement for `:1443-1450` (NOT APPLIED):

```js
if (rig.emoteT > 0) {
  if (manual || grind || trick.air > 0.0001 || rig.bailT > 0 || input.ollie) {
    rig.emoteT = 0; rig.poseHold = false; rig.emoteAge = 0;
  } else if (photoMode && (rig.emoteAge || 0) >= (POSE_SETTLE[rig.emoteName] ?? 0.5)) {
    if (!rig.poseHold) { rig.poseHold = true; syncPhotoEmoteMsg('Pose held — Save shot'); }
    return; // frozen: no timer drain, no mixer advance; skeleton keeps last pose
  } else {
    rig.poseHold = false;
    rig.emoteAge = (rig.emoteAge || 0) + dt;
    rig.emoteT -= dt;
    rig.mixer.update(dt);
    return;
  }
}
```

Semantics, exhaustively:

- **Engage.** Only in the tick, only when `photoMode && emoteAge >= settle`.
  Entering photo mode mid-emote freezes on the next tick if age already
  exceeds settle (one `dt` of advance) — intended. `setPhotoMode(true)` never
  touches the mixer.
- **Hold.** Both decrements skipped; branch still returns, so locomotion
  `playClip` + final `mixer.update(dt)` (`:1495-1497`) stay unreachable.
  `saveShot` (`:5330`) renders the held skeleton identically on every call.
- **Resume.** `setPhotoMode(false)` clears `poseHold` on the current rig
  (one loop over `rigs` is safer — 3 lines, do that). `emoteT` is *not*
  reset: the frozen remainder plays out, then locomotion resumes via the
  normal fall-through. `action.time` was never advanced, so motion continues
  from the held frame. Pause-from-photo reaches the same path:
  `pauseGame → clearTransientOverlays → setPhotoMode(false)` (`:5971,5976`).
  (Pre-existing pause-drain of `emoteT` behind the overlay is emotes G5/M8 —
  out of scope here; do not claim the hold fixes it.)
- **Toggle-release.** Tapping the *same* emote while held releases the hold
  only (`poseHold = false`; age/timer/action untouched) — handled at the top
  of `startEmote` before the spam guard (§3.4), so the button, `V`, and the
  probe all share it.
- **Switch while held.** A different emote goes through normal `startEmote`:
  `playClip` crossfade (`:1160-1162`), `emoteAge = 0`, `poseHold = false`,
  fresh `emoteT`; re-settles and re-freezes. This is the pose-shopping flow.
- **Cancel.** Every exit from an emote must clear `poseHold` + `emoteAge`:
  tick trick-cancel (snippet above); `cancelEmote()` (`:1427-1430`, covers
  drive keys `:3978` / pad `:4019`); and the three direct-write sites
  (`:3956,:5424,:5823` — append `poseHold = false; emoteAge = 0;` to each
  existing statement). Missing any one sticks the rig frozen (§0.2).
- **Rider swap.** Leave fields untouched: `swapRiderVariant` restores
  `action.time` on the new mixer (`:1194`), so the held frame carries over.
  (If a future variant lacked the clip, `currentAnim` stays null per
  `:1171-1172` and the hold simply freezes a rest pose until exit — logged
  risk, §4.)
- **Auto-Victory.** Add `&& !photoMode` to the pendingVictory condition
  (`:1452`) *without* clearing the flag — queued Victory fires after photo
  exit on the first clean grounded frame. Manual photo emotes unaffected.
  Also gate the immediate attempt at `:1361` with `!photoMode` so completion
  during a shoot queues instead of starting-then-freezing.

`photoMode` is `let` at `:4183`, after the tick's definition (`:1437`) —
safe because `frame()` only runs after full init; probes calling
`startEmote` pre-init would TDZ, and already would today via `state` reads.
No change needed, but do not call `setPhotoMode` during module init.

### 3.3 Silent failures → reason codes + photo-visible feedback (G1)

`startEmote` sets `rig.emoteFail` before every `return false`:

```js
// NOT APPLIED — shape only; keep boolean return for probe compatibility (:1431)
function startEmote(name) {
  const rig = rigs[player.vehType || player.type];
  const fail = code => { if (rig) rig.emoteFail = code; return false; };
  if (!rig || !rig.mixer || !rig.actions || !rig.actions[name]) return fail('noRider');
  if (state.mode !== 'play') return fail('notPlaying');
  if (manual || grind || trick.air > 0.0001 || rig.bailT > 0 || input.ollie) return fail('trick');
  if (buildMode) return fail('buildMode');
  if (player.type !== 'skate' && Math.abs(player.v) >= 0.5) return fail('moving');
  if (rig.emoteT > 0 && rig.emoteCd > 0 && !photoMode) return fail('cooldown');
  // ...toggle-release + same-name guard (§3.4), then existing success path,
  // setting rig.emoteAge = 0; rig.poseHold = false; rig.emoteCd = 0.75;
}
```

Call sites (`:4042-4045` handler, `:3996` `V`): on `false`, map the reason to
one short line. Outside photo mode use `toast()` (`:5371`). **Inside photo
mode `#toast` is `display:none` (`:4188`) — write the line to
`#photo-emote-msg` instead** (DOM only; never appears in the PNG, §2). Lines:
`noRider` "No rider loaded for emotes", `trick` "Land first — finish the
trick", `moving` "Stop first", `buildMode` "Exit build mode first",
`cooldown` "Wait a beat", `notPlaying` "Start a run first". Successful photo
taps set the msg to the emote name + "…" and to "Pose held — Save shot" when
the hold engages (§3.2 snippet). `V` also gains resume-first parity with the
buttons (if `paused`, `resumeGame()` first) so desktop/phone agree — except
it can never fire from photo-pause (photo exits on pause, `:5971`).

### 3.4 Spam/cooldown (G2) + per-mode gates (G3)

In `startEmote`, in this order (after the §3.3 gates):

1. **Toggle-release:** `if (photoMode && rig.poseHold && rig.emoteName === name)
   { rig.poseHold = false; return true; }`
2. **Same-name guard:** `if (rig.emoteT > 0 && rig.emoteName === name)
   return rig.currentAnim === name;` — no `emoteT` reset (`:1424` becomes
   unreachable for re-taps), killing infinite extension. In photo mode while
   still settling this is a no-op tap (pose continues to the hold).
3. **Cross-emote cooldown:** `rig.emoteCd = 0.75` on success, decremented by
   `dt` at the top of `tickPlayerAnimations` (must tick even at `emoteT == 0`).
   Enforced only when `!photoMode` — posing means switching Wave→Point→
   Victory freely. Alternating every ≥0.75 s can still chain forever; that
   is cosmetic and accepted (owner knob: raise to taste).

Per-mode gate table (proposed end state; ✓ = plays, ✗ = refused w/ reason):

| Mode / state | Pause buttons | Photo row / `V` | Auto-Victory | Hold engages |
|---|---|---|---|---|
| Timed play, grounded | ✓ | ✓ (photo after `F`/📷) | ✓ `:1361` | ✓ in photo |
| Free skate | ✓ | ✓ | ✓ | ✓ in photo |
| Survival | ✓ manual | ✗ photo entry denied (`togglePhotoMode` `:5322`: add `state.survival` check → toast "Photo unavailable in survival"; aligns `index.html:113`, closes the ungated-`F` bypass `:3994`) | ✗ suppress at `:1361` (`!state.survival`; score path already returns `:1310`, this covers probe `chalSet`) | n/a |
| Paused | resume-first ✓ (`:4043`) | `V` resume-first ✓ (new) | queued | ✗ (pause exits photo `:5971`) |
| Title / over / compare | ✗ `notPlaying` (resume returns to origin `:5996`, then gate fires) | ✗ `notPlaying` | ✗ | ✗ |
| Build mode (in play) | ✗ `buildMode` | ✗ (entry already denied `:5323`) | ✓* | ✗ |
| Photo mode, skate, rolling | — (hidden) | ✓ rolling allowed (pose freezes, world moves — §4) | queued till exit | ✓ |
| Photo mode, bike/car/pickup/suv | — | ✗ `moving` unless `\|v\| < 0.5` | queued till exit | ✓ once stopped |

\* Build mode has `v = 0` and no tricks in flight; leaving auto-Victory alone
is the minimal-diff choice. Flip it with the same `buildMode` gate if the
owner prefers quiet building.

Optional same-slice (emotes M7, 2 lines): `emoteT` from
`rig.actions[name].getClip().duration || EMOTE_DUR[name]` instead of the
hand-copied table (`:1417,:1424`). Not required for the hold; settle values
in §3.2 must then be re-checked against retimed clips.

## 4. Top risks

1. **Stuck pose (highest).** Any missed clear site (§0.2, §3.2 cancel list)
   leaves `poseHold` true with `emoteT` possibly 0 — the tick branch requires
   `emoteT > 0`, so locomotion resumes; but `poseHold` true + a *new* emote
   via probe that skips `startEmote`'s reset freezes instantly. Mitigation:
   clear in all five sites in the same diff; proof §5 exercises each path.
2. **Toast-in-photo trap.** A G1 fix that only calls `toast()` passes desktop
   QA and stays silent on the phone photo flow (`:4188`). The status line is
   mandatory, not polish.
3. **Pose identity ≠ frame identity.** The hold freezes only the rider mixer.
   Traffic, peds (own mixer `:2042`), and a rolling skate exempt (§3.4) keep
   the world — and the chase camera (`:6924`) — moving. Two saves 2 s apart
   are pixel-identical only in a stopped, untouched-frame fixture (§5).
4. **Settle constants are unverified.** `{0.5, 0.45, 0.6}` s are starting
   values; nobody has eyeballed the frozen frame per clip. If e.g. Point's
   peak is at 0.8 s, the hold catches a mid-gesture. Proof step 1 screenshots
   each held pose; adjusting the table is data, not redesign. A scrub control
   (set `action.time` while held) is the L-slice answer, §6.
5. **Handler binding order (§0.3).** Forgetting `bindEmoteBtn` for the JS row
   ships dead photo buttons that pass a casual glance. Proof taps them.
6. **Cooldown vs toggle precedence.** If the same-name guard (§3.4.2) runs
   before toggle-release (§3.4.1), the release tap is swallowed and the pose
   can never be released from the row. Order is specified; proof covers it.
7. **Rider-swap during hold** with a future clip-missing variant: frozen rest
   pose until exit (§3.2). Latent, parity holds today (emotes §0).

## 5. Proof bar (identical-frame double-save pose test)

Headless probe (supporting) + phone-viewport pass (acceptance). Zero console
errors and a clean HUD error line throughout. Test seams to add in the same
diff (1 line each): `window.__rsw.emoteState = () => { const r = rigs[...];
return { name: r?.emoteName, emoteT: r?.emoteT, emoteAge: r?.emoteAge,
poseHold: !!r?.poseHold, actionTime: r?.actions?.[r.emoteName]?.time }; }`
and `window.__rsw.saveShot = saveShot;` (harness stubs the anchor click to
capture the dataURL instead of downloading).

Fixture: 390×844, rider GLB loaded, stopped skate in an open spot, TOD Noon,
traffic/peds cleared or out of frame, camera untouched after framing.

1. **Hold + identical frames.** Enter photo (`__rsw.photoMode === true`),
   tap photo-row Wave (DOM click, no keyboard). Wait settle + 0.3 s; assert
   `poseHold === true`. Sample `emoteState` at +0 s and +2 s: `emoteT`,
   `emoteAge`, `actionTime` all unchanged. `saveShot` twice, 2 s apart:
   **dataURLs byte-identical**. Screenshot the held frame for each of
   Wave/Point/Victory (settle constants accepted or adjusted per §4.4).
2. **Release paths** (each from a fresh hold): second tap same emote →
   `poseHold false`, remainder plays to expiry, locomotion clip resumes;
   drive key (`cancelEmote` `:3978`) → `emoteT 0`, pose cleared; exit photo
   (Escape/`setPhotoMode(false)`) → `emoteT` at exit equals value at hold,
   then decreases; pause from photo → photo off, hold cleared (`:5971`).
3. **Switch while held.** Wave held → tap Point → `emoteName` changes,
   re-settles, re-freezes; double-save identical again.
4. **Gate matrix.** Procedural rig (block rider GLBs): all taps refuse
   `noRider`, status line shows it in photo, buttons disabled. Bike/car at
   5 m/s → `moving`; stopped → plays. Manual/grind/air/bail → `trick`.
   Survival → photo entry denied, `chalSet` completion queues no Victory.
   Challenge completes *during* photo with no emote active → no Victory
   until exit, then fires once.
5. **Spam.** `V` every 0.5 s × 12 outside photo: Wave ends 2 s after the
   *first* tap. Alternate Wave/Point faster than 0.75 s: second refused
   `cooldown`. In photo: same-name tap while settling does not restart
   timing; while held it releases (step 2).

Then repeat steps 1–2 by touch only at 390×844 (rows ≥44 px, no hover). The
headless run alone is not acceptance (repo phone rule). Not run here:
CLOUD/LIGHT constraint — no browser was opened for this spec.

## 6. Slice order

1. **S-a (prereq):** reason codes + status feedback + `syncEmoteButtons` +
   factored `bindEmoteBtn` (§3.1, §3.3) — lands G1 without photo changes.
2. **S-b:** spam guard + cooldown + toggle-release precedence (§3.4) and the
   speed/survival/build gates + gate table (§3.4). Pure `startEmote`/call-site
   logic; probe-verifiable via `__rsw.startEmote`.
3. **M6 (this spec's core):** `poseHold`/`emoteAge` tick branch, settle table,
   `setPhotoMode` release loop, five cancel-site clears, `!photoMode` on
   pendingVictory (`:1452`) and immediate Victory (`:1361`), photo row
   creation/bind, probe seams. Proof §5.1–5.3.
4. **L (only if asked):** pose scrub (`action.time` ± while held — replaces
   settle guessing), emote name in `saveShot` filename (`:5334`),
   per-category seated/bike clips (emotes L10), share-sheet export.

Skipped: live-device run and per-clip visual timing judgement (proof §5
owns both). Risk carried: `web/game.js` line numbers drift fast in this
tree — re-grep `startEmote|POSE_SETTLE|data-emote|setPhotoMode` before
implementing.

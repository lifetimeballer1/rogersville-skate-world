# SWARM3 — Mobile accessibility audit (390×844 touch)

> **Superseded in part (2026-12-22, Wave D).** The HUD font floor (≥11 px),
> overlay stacking/tap-to-dismiss, car-family dead-control removal and ≥44 px
> target check are now covered by `docs/coverage/PHONE_AUDIT_20261222.md`,
> `tests/js/touch_hud_v3_test.mjs` and the headless touch smoke
> (`tests/js/touch_smoke.mjs`). Items still open from this Dec 14 audit
> (contrast over the 3D scene, zoom lock, reduced-motion, remapping) are listed
> in the new audit.

Date: 2026-12-14 · Repo HEAD noted by boss: game code `9a35bbd` (docs-only swarm on top)
Scope: shipped page + game HUD/menus/build UI. Static audit only — no browser run, no code edits.
Path note: task said `web/index.html`; that file does not exist. The shipped page is root
`index.html` (loads `web/game.js` at `index.html:285`). Build ghost lives in `web/base.js`,
survival HUD in `web/survival_hud.js` (imported `web/game.js:22,27`) — both in scope as build UI.

## Verdict: CONDITIONAL FAIL at 390×844 — core controls pass, readability + non-color cues do not

Passes worth keeping (do not regress): touch pads 60/70px with 8px gaps (`index.html:60-72`),
pause 48px (`index.html:57-59`), menu buttons 46/54px (`index.html:91-94`), build palette
buttons `min-height:44px` (`web/game.js:5061`), corner buttons 44px (`web/game.js:4203`),
safe-area insets + `100dvh` panel cap (`index.html:14-16,80-81`), multi-pointer pad input
(`web/game.js:4017-4024`), and near-solid menu panels pass contrast easily (computed below).
Failure is concentrated in: 8.5–12px HUD text, color-only validity, unbacked text over the 3D
scene, zoom lock + zero reduced-motion handling, and no touch path for mute/remap/one-thumb play.

## Glossary (≤6)

- **WCAG contrast** — luminance ratio text:background; AA needs ≥4.5:1 normal text, ≥3:1 large (≥18pt, or ≥14pt bold).
- **Target size** — tap target box; project bar is ≥44px (WCAG 2.5.8 AA floor is 24px; 44px is Apple HIG/AAA).
- **Non-color cue** — a second signal beside color: shape, icon, text label, position, pattern (WCAG 1.4.1).
- **Reduced motion** — OS `prefers-reduced-motion` honored: no gratuitous animation, damped camera moves (WCAG 2.3.3/2.2.2 spirit).
- **Color-only validity** — valid/invalid shown solely as green/red with no persistent text/shape/pattern.
- **One-thumb play** — full loop (steer + throttle + camera + USE) completable holding the phone in one hand.

## Top 5 barriers

### 1. 8.5–12px text carries gameplay-critical state
- Survival haul labels **8.5px** (`web/survival_hud.js:78-81`), needs labels **9.5px** + values 10px
  (`web/survival_hud.js:100-114`), day/phase 11px (`:54-66`), error line 11px (`:154-159`);
  phone query shrinks objective to 11.5px (`:166`). At 390px these are below comfortable reading
  size for anyone, not just low-vision users.
- Minimap landmark labels **9px**, "N" 10px on a 150px canvas (`web/game.js:2138,2164`) — decorative
  at phone width, and color-coded dots (cyan=ledge `:2120`, orange=cars `:2127`) have no legend.
- Balance meter text 11px with a **110×8px track and 4px needle** (`web/game.js:2436-2440`):
  the danger zone (±25–35°) is the last ~16px of travel; needle position + degree readout
  (`:5498-5500`) are good non-color cues, but the geometry is too small to act on mid-trick.
- Credit line 10px at `opacity:.65` (`index.html:44-47`); its Credits button padding hack
  (`index.html:49-51`) yields ~40px hit height — under the 44px bar the comment claims.

### 2. Color-only validity (build ghost is the worst case)
- Ghost is pure red/green: `v.ok ? 0x33ff66 : 0xff4444`, opacity 0.45 (`web/base.js:255,568`).
  Partial mitigation exists — validation reason toasts on change (`web/base.js:569-575` →
  `web/game.js:5228`) — but it is transient (1.7–3s), appears at screen top while the player's
  eye/finger is on the ghost, and vanishes while still aiming. Red/green is the deuteranopia
  worst pair. No shape, pattern, icon, or persistent label distinguishes the states.
- Palette unaffordable = `opacity:.45` only (`web/game.js:5000,5120`), armed = background tint
  only (`:5122`). `aria-pressed`/`aria-disabled` are set (`:5116-5121`) so screen readers are
  served; sighted players get dimming, which also dims the cost text they need to read.
- Balance needle amber→red past 25° (`web/game.js:5499`) and low-clock red (`index.html:25`,
  `web/survival_hud.js:62`) are color-only *changes*, though needle position/degree text and
  ticking seconds respectively provide secondary cues. Counter-example already in-tree:
  save state uses ✓/✗ + text, not color alone (`web/game.js:4235-4236`). Copy that pattern.

### 3. Zoom locked out + reduced motion ignored entirely
- Viewport `maximum-scale=1,user-scalable=no` (`index.html:5`) disables the low-vision user's
  one universal remedy (pinch-zoom the page). This is a straight WCAG 1.4.4 problem.
- **Zero** `prefers-reduced-motion` handling anywhere in `web/` (grep: no hits). Transitions run
  regardless: spot arrow `.12s`, toast/hint `.25–.8s` (`index.html:28,38,43`), survival fills
  `.18s`/intro fade `.45s` (`web/survival_hud.js:110,130,144`). Camera drag is 1:1 thumb-coupled
  (`web/game.js:4126-4127`) with pinch zoom (`:4109`) — the vestibular-unfriendly case.
  (Positive: no camera shake or flashing found.)

### 4. Unbacked HUD text fails contrast over the bright 3D scene
Computed WCAG ratios (relative luminance): menu panels pass easily (#a9b4be on panel ≈ **7.3:1**
even composited over white; body #f6f3ec ≈ 17:1). But HUD text sits directly on sky/road with
only a text-shadow (`index.html:14-19,31-34`):
- #f6f3ec on noon-fog #fff2dc ≈ **1.0–1.4:1**; amber combo #ffbe46 ≈ **1.1–1.5:1**;
  low-time #ff8a72 on #9db2bd ≈ **1.0:1** (2.1:1 at best). All fail 4.5:1 outdoors at noon —
  exactly the phone-in-sunlight case.
- Survival panels at `rgba(12,16,20,.58)` (`web/survival_hud.js:43`) composite to ≈#727777 over
  white: haul labels #aeb9c2 ≈ **2.3:1** (fail), body text ≈4.1:1 (fail for small text).
- `text-shadow` helps legibility at edges but is not a contrast pass and must not be counted as one.

### 5. Two-thumb play, no remapping, mute is keyboard-only
- Steering cluster bottom-left, Go/Brake/Ollie bottom-right (`index.html:140-143`): riding needs
  both thumbs; a manual additionally needs Brake held + Left/Right trim (`web/game.js:6192,6221,6254`).
  Camera look is canvas-drag (`web/game.js:4088,4126`), a third simultaneous input. No latch,
  auto-roll, side-swap, or pad-move option. Build mode at least zeroes input and hides pads
  (`web/game.js:4999,5151`) — one-thumb build is possible, one-thumb *riding* is not.
- Controls are hardcoded (`KEYS`, `web/game.js:3967-3974`; single-letter shortcuts `:3978-4011`);
  there is no remap UI and no persisted bindings. Camera has no keyboard alternative at all.
- Mute exists only as key **M** (`web/game.js:3992,5629-5632`); the pause menu (`index.html:166-204`)
  has **no sound toggle**. On a phone the only mute is the hardware switch. Sound-off playability
  is otherwise good: tricks/build errors/raid warnings all have text equivalents (toast
  `web/game.js:5369-5373`, raid banner `:4737-4752`), and audio failure is guarded (`:5581-5627`) —
  the gap is purely "cannot choose silence on touch."
- Secondary: toasts/banners have no `aria-live`/`role` (`index.html:35-38`, `web/game.js:4737`),
  overlays have no dialog semantics/focus management, and no `:focus-visible` style exists anywhere.

## Fixes ranked by effort

### S — small (single-file, <1 session each)
1. **Font floor 12px** in `survival_hud.js` haul labels/needs/error + minimap labels 9→12px
   (or drop landmark labels under 600px width and keep dots). Balance track 110×8 → ≥160×14,
   needle 4→6px, add end ticks + "!" marker past ±25° (`web/game.js:2436-2440,5499`).
2. **Persistent placement chip**: reuse the already-emitted validate reason (`web/base.js:572-574`)
   as a fixed line in the palette ("✓ Ready" / "✗ Can't place: <reason>") — text + ✓/✗ already
   the house pattern at `web/game.js:4235`. Palette unaffordable: append "· need more" text
   instead of opacity-only (`web/game.js:5000,5120`).
3. **Ghost shape cue**: invalid ghost gets wireframe/edges or an ✕ sprite + dashed outline;
   valid stays solid (`web/base.js:255,568`). Must read in grayscale.
4. **Backing scrims**: give #hud/#hud-combo/#hint/#credit a `rgba(10,14,18,.55)` background
   (survival panels already attempt this at `.58` — raise to ≥.75) (`index.html:14-47`,
   `web/survival_hud.js:43`).
5. **Touch mute button** in pause menu calling existing `toggleMute()` (`web/game.js:5629`),
   label flips Sound on/off with `aria-pressed`. ~10 lines.
6. **Unlock zoom**: drop `maximum-scale/user-scalable=no` (`index.html:5`); canvas already
   `preventDefault`s pad/canvas gestures (`web/game.js:4018,4088`), verify in Safari.
7. **Reduced-motion CSS**: `@media (prefers-reduced-motion: reduce)` zeroing the transitions in
   `index.html:28-43` + `survival_hud.js:110-144`; JS `matchMedia` constant halving drag
   sensitivity (`web/game.js:4126-4127`) is still S.
8. **`:focus-visible` outline** for all buttons (one CSS rule); credits hit-height to a true 44px.

### M — medium (1–2 sessions, new UI surface or cross-file)
9. **Pad layout options**: left/right swap + "auto-roll" latch for Go (frees right thumb for
   Ollie/camera), persisted in localStorage; manual then needs only trim thumb.
10. **HUD text-size toggle** (100/125/150%) scaling survival HUD + minimap label sizes,
    persisted; settings slice already designs pause-menu placement
    (see `SWARM3_20261214_settings.md`).
11. **Live-region announcements**: `aria-live="polite"` on toast + raid banner, throttled to
    actionable events only (build refusal, raid, save failure) — not per-frame HUD values.
    Overlay `role="dialog"` + focus-to-first-button on open, return focus on close.
12. **Keyboard camera** (arrows-with-modifier or IJKL look) reusing `camLook` constants.

### L — large (new system)
13. **Full control remapping** with persisted bindings replacing hardcoded `KEYS`
    (`web/game.js:3967-4011`), including touch-pad drag-to-move/resize and per-side assignment.
14. **Screen-reader verbosity mode**: spoken/board summary of score, time, needs, objectives
    on demand — a deliberate design slice, not a patch. Needs owner ruling on scope.

## Proof bar per slice (implementer's, at 390×844)

This audit is static; none of the below was run. A slice is done only when its bar is met on the
owner's phone (Safari portrait), cold load, screenshots saved under `shots/`:

- **S1–S2 (text/chip)**: DOM dump (`getBoundingClientRect`/computed style) shows no gameplay text
  <12px; grayscale screenshot of invalid placement still reads "✗ Can't place…" without color.
- **S3 (ghost shape)**: valid vs invalid ghost screenshots distinguishable at 50% zoom and in
  deuteranopia simulation; tap-to-place refusal reason visible in frame while aiming.
- **S4 (contrast)**: recomputed ratios ≥4.5:1 for every text/background pair incl. worst-case
  composite over noon sky; noon + dusk screenshots readable at arm's length.
- **S5 (touch mute)**: pause menu mute tap silences audio (device volume meter flat) and label
  reads "Sound off"; state survives pause↔resume. Sound-off full loop: reach build + raid
  banner with audio muted, all cues readable.
- **S6 (zoom)**: page pinch-zoom works outside canvas gestures; pads still multi-touch correctly.
- **S7 (reduced motion)**: OS "Reduce Motion" on → computed transition durations 0s, intro fade
  instant, drag sensitivity measurably damped; off → unchanged behavior.
- **M9 (one-thumb)**: recorded one-hand run: auto-roll + steer + one ollie + camera check without
  second hand; manual held and trimmed with one thumb.
- **M11 (live regions)**: VoiceOver/TalkBack announces build refusal + raid warning once each,
  no per-second chatter during normal riding.
- **L13 (remap)**: remap Move→other thumb cluster, restart, screenshot of bindings screen,
  reload → bindings persist; defaults restore works.

Skipped: live-device verification (static audit per cloud/light scope) and any check of
`web/*_test.html` harnesses (not shipped). Risk: contrast numbers assume worst-case bright
backgrounds; typical shaded-street backings will be better than the noon-sky worst case.

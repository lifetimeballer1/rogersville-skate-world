# SWARM3 2026-12-14 — build-mode keyboard + focus flows audit

Scope: junction `rogersville-world` only, HEAD `93fc92e` (verified:
`git rev-parse --short HEAD` → `93fc92e boss batch1…`; grep of `docs/coverage/`
for `93fc92e`). Cloud/light: no browser, no code edits. Targeted reads only:
`web/game.js` input/focus code + `index.html`. Companion, not replacement:
`SWARM3_20261214_buildentry.md` owns validate-then-resume ordering; this doc
owns the *input surface* (what each key/focus path can reach). Line refs are
HEAD `93fc92e` anchors — re-grep by symbol when patching.

## Verdict

**FAIL for keyboard-only build; PASS (with one hazard) for touch build.**
Touch has a complete loop: enter → drag/hover-aim → tap-place → palette
buttons (§2). Keyboard has exactly one build key — unguarded **B**
(`web/game.js:3997`) — and *no keyboard path at all* for aiming the ghost,
placing, selecting, or (except via Tab-to-button) rotate/remove/repair.
Worse, the keys that exist fight the mode: ride keys (WASD/arrows/Space/E)
stay live while building (`:3978, :6213, :6296, :6426` — no `buildMode` gate
in movement; touch pad is hidden instead, `:5001`), Esc/P exit build only as
a side effect of pausing (`:4000–4002` → `:5972`), and **no keydown handler
checks `e.repeat`**, so holding B/F/P/C machine-guns toggles (each B-repeat
exit archives + rebuilds colliders, `:5166–5167`). Focus is unmanaged
end-to-end: zero `.focus()`/`tabindex`/`:focus-visible` in either file
(grep-verified), palette opens with focus left wherever it was, closes with
focus dropped to `body`, and a tapped palette button keeps focus so a later
Space (BT-keyboard-on-phone case) re-clicks Rotate/Remove on keyup while
also registering ollie. The buildentry S1 spec (validate-then-resume +
refusal channels) is a prerequisite: several proof rows below only become
testable once B refuses cleanly.

## Glossary (6)

1. **Key repeat** — auto-repeat `keydown` events while a key is held
   (`e.repeat`); no handler in `game.js` reads it (only listener `:3977`).
2. **Ghost cursor** — the keyboard equivalent of pointer aim
   (`aimGroundPoint` `:5193`); does not exist today — aim is pointer-only.
3. **Focusable-but-inert** — a real `<button>` in Tab order whose activation
   does nothing (touch pads: click has no handler, only `pointerdown` `:4018`).
4. **Focus residue** — focus left on a tapped/activated button after the
   mode changes, so Space/Enter later re-fires that button (`:4014` keyup is
   not `preventDefault`ed, `:3978` keydown is).
5. **Esc stack** — the intended unwind order photo → build → compare →
   credits → pause; today only the photo rung is explicit (`:3999`).
6. **Mode-visible channel** — feedback actually painted in the current mode
   (buildentry §3.3); applies to focus announcements too (`#toast` has no
   `role=status`, `index.html:135`).

## Key-path inventory (HEAD `93fc92e`, verified)

### The one keydown listener (`web/game.js:3977–4013`, keyup `:4014–4016`)

| Key | Line | Guard | In build mode |
|---|---|---|---|
| Arrows/WASD/Space/E (`KEYS`) | `:3978` | none (sets `input`, `preventDefault`) | **Still drives/ollies/uses** — movement `:6213–6222`, ollie `:6296`, loot-use `:6426` have no `buildMode` gate; only touch pad is hidden (`:5001`) |
| `1–5`, Shift+`1–7`, rider keys | `:3979–3992` | none | Vehicle/rider swaps still fire while building |
| `M` mute / `F` photo / `T` time / `V` emote | `:3993–3996` | `F` refuses in build (`:5323`); `T` survival-gated; others none | `V` starts emote mid-build; `M` fine |
| **`B` build toggle** | `:3997` | **none — every mode, incl. title/over/loading/compare/photo** | Toggles exit (`:5170`); entry wart owned by buildentry |
| `C` compare | `:3998` | refuses in build (`:2783` toast) ✓ precedent for B | Repeat-hold advances stations (`:2806` per press) |
| `Esc` / `P` | `:3999–4003` | Esc+photo exits photo only (else-if) ✓; no build/compare/credits rung | Falls to pause toggle → `pauseGame` exits build as side effect (`:5972`) — ends *paused*, not clean-exit-to-play |
| `R` restart | `:4004–4008` | mode ∈ play/paused/over | Fires mid-build (restart from build) |
| `Enter` title/over start | `:4009–4012` | mode-gated | No-op in play/build except focused-button click (see §3 G2) |

`keyup` (`:4014`) clears `KEYS` only. No `blur` listener zeroes input —
visibilitychange pause (`:4079–4081`) covers tab-hide via `zeroInput`
(`:5973`), desktop window-blur with visible window does not.

### Pointer paths (the *only* place/select path)

| Action | Path | file:line |
|---|---|---|
| Hover-aim ghost | mouse move, no button (`pointerType==='mouse'`, 0 active pointers) | `:4114–4117` |
| Drag-aim ghost | 1-pointer drag, non-right button; right-drag orbits | `:4120–4126` |
| Place | tap ≤350 ms, ≤10 px (`dx²+dy²≤100`), ghost armed → `basePlaceAt` | `:4132–4137`, `:4396` |
| Select piece | tap with no ghost → `base.selectAt` (+ `refreshPalette`) | `:4138–4144` |
| Gate open/close | 2nd tap on same selected gate | `:4141–4142`, `:4630` |
| Pinch cancels pending tap | 2nd pointer down | `:4091–4099` |

Keyboard equivalent of every row above: **none**.

### Palette buttons (`web/game.js:5005–5096`, container `:5007–5013`)

DOM/focus order when open: `build-btn` (corner, `:5005`) → palette:
Switch site (`:5024–5029`) → Repair (`:5050–5055`) → 8 piece buttons
(`:5059–5079`) → Rotate / Remove / Gate (`:5083–5096`). All are real
`<button type=button>` (except `pauseBuildBtn` `:5128`, no `type`), ≥44 px,
so Tab+Enter reaches each — that is the *entire* keyboard build vocabulary.

Aria today: piece buttons — text label+cost (`:5071`), icon `aria-hidden`
(`:5068`), `aria-pressed` = armed (`:5123`), `aria-disabled` = unaffordable
(`:5122`, opacity only `:5002`, still clickable/focusable — click explains
via toast+sound `:5073`, defensible). Repair — `aria-disabled` (`:5118`),
hp/cost in text (`:5115–5117`). Gaps: container has no `role=group`/
`aria-label`; `invLine`/`siteLine`/`saveLineEl` updates (`:5100–5103`) have
no `aria-live`; Rotate/Remove/Gate carry no disabled state when nothing is
selected (Remove silently sounds error, `:4431`); Gate state is text-only
(`:5106` — acceptable, name changes); `buildBtn` (cornerButton `:4198–4207`)
gets `aria-label "Build mode (B)"` (`:5005`) but **never `aria-pressed`**
(unlike `photoBtn` `:5318`); `#toast` has no `role=status` (`index.html:135`)
so place/refusal toasts are silent to screen readers. Overlays
(`index.html:73–78, 149, 166, 206, 220`) have no `role=dialog`/`aria-modal`.

### Esc stack today (`:3999–4002` + callees)

| Rung | Esc behaviour | file:line |
|---|---|---|
| Photo | exits photo only; else-if blocks same-press pause ✓ | `:3999`, `:5314` |
| Build | *no rung* — pause toggle; `pauseGame→clearTransientOverlays` exits build en route | `:4000–4002`, `:5970–5974`, `:5976` |
| Compare | *no rung* — `mode` was forced `'paused'` on entry, so Esc resumes → `leaveCompare` → origin title/over/play | `:2792–2799`, `:5993–6006` |
| Credits | *no rung* — Esc toggles pause/resume **under** the open credits overlay; close is button-only | `index.html:277–283` |
| Pause | resume | `:4002` |
| Title/over/loading | no-op (mode checks) ✓ | `:4001–4002` |

`P` differs from Esc at rung 1: `P` in photo skips photo-exit and pauses
directly (`:4000` else-if is Esc-photo only; `pauseGame` clears photo
`:5971`). Mutual-exclusion guards that *do* exist: F-in-build (`:5323`),
C-in-build (`:2783`), build-closes-photo-on-entry (`:5150`).

### Focus facts (grep-verified, both files)

- `.focus(` / `activeElement` / `.blur(` / `tabindex` / `:focus-visible` /
  `outline`: **0 matches** in `web/game.js` and `index.html`. No author
  `:focus` style → focus ring is whatever the UA draws (absent/thin on iOS
  Safari for tapped buttons even with a BT keyboard attached).
- `enterBuildMode` (`:5151–5158`) moves no focus; `exitBuildMode`
  (`:5160–5168`) restores none — a focused palette button becomes
  `display:none` (palette `:5168`, build-mode pad `:5001`) and focus falls
  to `body`. Canvas has no `tabindex` (`index.html:127`), so post-close
  keyboard input works only because the listener is on `window`.
- Closed overlays/palette are `display:none` → correctly out of Tab order;
  open-pause panel buttons are tabbable in DOM order before the palette.
- `user-scalable=no, maximum-scale=1` (`index.html:5`) blocks pinch zoom —
  a low-vision keyboard/zoom edge, noted not owned here.

## Top 5 gaps

**G1 — No keyboard place/select/aim (parity hole).** Keyboard can open
build (B) and Tab to Rotate/Remove/Repair, but ghost aim/placement/selection
are pointer-only (`:4114, :4120, :4132`). A keyboard-only player can enter
build and do literally nothing to the layout. Fix needs a ghost cursor
(arrows move an aim point — but arrows are ride keys today, G3 — so cursor
keys must be claimed only while `buildMode`, with ride input suppressed).

**G2 — Key repeat + focus residue make Space/B dangerous.** No `e.repeat`
check anywhere: hold B ⇒ toggle spam with archive/collider rebuild per
exit (`:5166–5167`); hold F/P/C ⇒ photo/pause/station spam (`:3994, :4000,
:3998→:2806`); hold R ⇒ restart spam (`:4004`). Separately, clicking (tap)
a palette button leaves it focused; window `keydown` Space sets
`input.ollie` + `preventDefault` (`:3978`) but the *keyup* button
activation is not prevented (`:4014`), so Space after tapping Rotate/
Remove re-fires it. Phone+BT-keyboard is the sharp edge: tap Remove, press
Space expecting ollie, piece is removed again.

**G3 — Ride keys live inside build mode (touch/keyboard asymmetry).**
Touch pad hidden (`:5001`), but WASD/arrows/Space/E/digits all keep
working (`:3978–3992`); movement code has no `buildMode` gate
(`:6213–6222, :6296`). Keyboard player drives away from the ghost/site
mid-build; survival clock is frozen (`:6430`) so this is free movement,
not a watchdog. Also `R` restart and `V` emote fire mid-build.

**G4 — Esc stack has one rung.** Build (side-effect exit into pause),
compare (works only via forced-paused semantics), and credits (Esc acts
underneath it) have no explicit rung (`:3999–4002`, components above).
Esc in build should clean-exit to play (archive path `:5160`), second Esc
pauses; Esc should close credits before toggling pause. `P`≠`Esc` in photo
is the same class of bug.

**G5 — Focus/announcement vacuum.** No focus move on palette open/close,
no `:focus-visible` author ring, no `aria-pressed` on `buildBtn`, no
`aria-live` on toast/inventory/site lines, no dialog semantics on
overlays. Screen-reader and keyboard-focus users get silence where touch
users get toasts (`#toast` `index.html:135`) and the armed-button tint
(`:5124`).

## Slices

**S (hours) — make today's keys safe; no new cursor.**
1. `if (e.repeat) return` at top of toggle keys B/F/P/C/R/M/digits (keep
   `KEYS` held-key setting, which is repeat-safe). One line + keyup Space
   `preventDefault` when target is a button (kills G2 residue re-fire).
2. Buildentry S1 lands first (validate-then-resume + refusals) — B guard
   is theirs; this doc does not re-spec it.
3. Explicit Esc rungs: `buildMode → exitBuildMode` (to play) before
   photo/pause branches; credits-open → close credits (needs a hook from
   `index.html:277–283` into `game.js`, e.g. `window.__rsw.creditsOpen()`
   or move close into game.js). P mirrors Esc.
4. Suppress ride input while `buildMode`: gate `:3978` KEYS handling (or
   zero in `update`) — one condition, restores touch parity (G3).
5. `buildBtn` `aria-pressed` mirror in enter/exit (`:5151/:5162`, cf.
   `:5318`); `#toast` `role=status aria-live=polite` (`index.html:135`);
   one `:focus-visible` rule for `button` in `index.html` CSS + palette
   buttons inherit. Reuse `.on`/armed styling conventions already present.
6. Focus hygiene: on palette open focus first palette button; on close
   refocus `buildBtn` (or canvas-wrapper). ~10 lines at `:5157/:5168`.

**M (1–2 days) — keyboard ghost cursor (closes G1).**
Claim arrows/WASD *only* while `buildMode` to step the ghost aim (reuse
`aimGroundPoint` inverse — needs a world→aim setter beside
`base.setGhostWorld`, `:4116`); `Enter`/`Space` place-or-select at cursor
(decide vs `basePlaceAt` `:4396` tap semantics incl. gate double-tap
`:4141`); `Q`/`E`-free rotate key — **not R** (restart `:4004`), propose
`,`/`.` or `Tab`-palette only and document; `Delete` remove-selected.
Announce cursor cell + validity via existing toast/`aria-live` line.
Must keep pointer hover/drag paths byte-compatible (same setters).

**L (multi-day, only if a11y is a release goal) — full focus system.**
Dialog semantics + focus trap for pause/title/over/credits overlays,
focus return to invoker, roving tabindex in palette grid, `aria-live`
inventory/save lines (`:5014–5023`), remove `user-scalable=no`
(`index.html:5`) after layout-verifying zoom at 390×844. Bundle with the
overlays/freeze lanes, do not build standalone.

## Proof bar

Static (grey lane, no browser): grep shows `e.repeat` guard, Esc build
rung before `:3999` branch, `aria-pressed` writes on `buildBtn`,
`:focus-visible` rule present, zero remaining unguarded toggle keys in
`:3977–4013`. Dynamic (implementing lane, probe + phone 390×844):
- K1 hold B 2 s ⇒ exactly one toggle (no archive spam; `__rsw.buildMode()`
  stable `:5233`).
- K2 tap Rotate (focus residue), press+release Space ×3 in build ⇒ no
  extra rotate (`rotateGhost` call count), no ollie input while building.
- K3 arrows/WASD in build ⇒ `input.*` untouched, player position frozen;
  same keys ride again immediately after exit.
- K4 Esc in build ⇒ palettes closes, mode stays `play`, layout archived;
  second Esc pauses. Esc with credits open ⇒ credits closes, mode
  unchanged. Esc vs P in photo ⇒ identical outcome.
- K5 (M slice) keyboard-only: B → cursor-place a fence → rotate → select →
  remove, inventory delta matches pointer path (`:4396–4418` charge/
  refund), zero pointer events in probe log.
- K6 Tab walk with BT keyboard on phone: focus ring visible on every stop
  incl. palette grid; open/close returns focus to `buildBtn`; SR/toast
  live region announces place + refusal text.
- Regression: buildentry R1–R12 rows still pass; touch tap-place
  (`:4132`) timings unchanged; `python -m pytest tests -q` green.

*Skipped/not checked (light pass): no browser/phone run; `web/base.js`
keyboard surface out of scope per brief (aim setters cited at call sites
only); iOS Safari BT-keyboard focus-ring behaviour asserted from absence
of author `:focus-visible`, not device-tested. Risk the owner must know:
S4 (suppress ride keys in build) and S3 (Esc clean-exit) are behaviour
changes — muscle memory `Esc = pause` in build changes to `Esc = exit
build`; either can be vetoed without weakening the repeat/focus fixes.*

# SWARM3 2026-12-14 — build-keys S-slice implementation spec (lane S)

Scope: junction `rogersville-world` only. Spawned at game HEAD `93fc92e`
(verified by grep of `docs/coverage/` + `git rev-parse`); **boss batch2a
landed mid-audit** (`726782d boss batch2a: … validate-first build entry +
night-close A-strict …`) — this spec is re-anchored at `726782d` and all
line refs are `726782d` refs. Line numbers already drifted once during
this audit (keydown listener 3977→3994, survival block +64): **apply by
symbol, never by line number** (§5). Cloud/light: no browser, no code
edits — every snippet below is **not applied**. Companion docs:
`SWARM3_20261214_buildkeys.md` (input-surface audit, G1–G5) owns the M/L
slices; `SWARM3_20261214_buildentry.md` owns validate-then-resume (landed
in batch2a, see §5). This doc owns only the diff-ready S slice: `e.repeat`
guard, Esc rungs incl. build exit, ride-key suppression in build mode,
aria/focus basics on the palette.

## Verdict

**SPEC READY — one S slice, ~35 changed lines in `web/game.js` + 2 lines
in `index.html`, landable now that batch2a has settled.** Today the build
keyboard is unsafe in four ways: (1) no handler checks `e.repeat`, so
holding B machine-guns toggles (each exit archives + rebuilds colliders);
(2) ride keys stay live inside build mode — only the touch pad is hidden,
keyboard WASD/arrows/Space/E and digit/rider swaps all fire; (3) Esc has
exactly one rung (photo, `:4016`) — in build it pauses (build exits only
as a `pauseGame` side effect), in compare it works only via forced-paused
semantics, and under open credits it toggles pause *underneath* the
overlay; (4) `buildBtn` never gets `aria-pressed` (unlike `photoBtn`),
`#toast` is not a live region, and there is zero focus management
(`.focus(`/`:focus-visible`/`tabindex`: 0 matches in `web/game.js` +
`index.html`). Keyboard-only build remains impossible after this slice
(no ghost cursor — M slice, buildkeys.md); S makes today's keys safe and
the palette operable by Tab+Enter.

## Glossary (6)

1. **Ride keys** — the `KEYS` map (`web/game.js:3985–3992`: arrows/WASD →
   `left/right/gas/brake`, Space → `ollie`, E → `use`) plus the digit
   swaps (`1–5` vehicles `:3996–4000`, Shift+digits `:4002–4006`, `6–0`
   riders via `RIDER_KEYS` `:4007–4009`).
2. **Key repeat** — auto-repeat `keydown` events while a key is held
   (`e.repeat`); no handler in `game.js` reads it today (grep: 0 hits;
   the only `.repeat` matches are three.js texture repeats).
3. **Esc ladder** — the unwind order credits → photo → build → compare →
   pause/resume; today only the photo rung is explicit (`:4016`).
4. **Refusal / commit block** — in `enterBuildMode` (batch2a,
   `:5162–5187`): the validation refusals (`:5167–5176`) change no state;
   the commit block (`buildMode = true` `:5179` → `paletteEl.style.display
   = ''` `:5185`) runs only on success. Aria/focus writes belong in the
   commit block only (§3-D/E).
5. **Focus residue** — focus left on a tapped/activated button after the
   mode changes, so a later Space/Enter re-fires that button. Today's
   instance: a tapped palette button keeps focus (`keyup` `:4031` has no
   `preventDefault`); palette close drops focus to `body`.
6. **Mode-visible channel** — feedback painted in the mode the player is
   still in after a refusal (buildentry §3.3): `#toast` in play, the
   in-panel `#pause-build-hint` (`aria-live=polite`, set at `:5150`) in
   pause. Slices D/E must not break either channel.

## 1. Keydown handler audit (HEAD `726782d`, verified)

The only keyboard listener is `window.addEventListener('keydown', …)` at
`web/game.js:3994–4030` (+ `keyup` `:4031–4033`). It is a flat sequence
of one-line `if`s — no wrapper, no `e.repeat`, no `buildMode` gate
anywhere in it. Row disposition = what this S slice does with the row.

| Key(s) | Line | Today | S-slice disposition |
|---|---|---|---|
| Arrows/WASD/Space/E (`KEYS`) | `:3995` | Sets `input`, `cancelEmote()`, `preventDefault()` — **all live in build mode** | Suppress `input`+`cancelEmote` in build, **keep `preventDefault`** (§3-B1) |
| `1–5` vehicles | `:3996–4000` | `setVeh()` fires in build (rig/trick reset, `:3931` symbol `setVeh`) | `&& !buildMode` per line (§3-B2) |
| Shift+`1–7` extra vehicles | `:4002–4006` | fires in build | `if (e.shiftKey && !buildMode)` (§3-B2) |
| `6–0` rider variants | `:4007–4009` | `swapRiderVariant()` fires in build | `&& !buildMode` in loop (§3-B2) |
| `M` mute | `:4010` | global, harmless | Unchanged; repeat guard (below) stops toggle spam |
| `F` photo | `:4011` | Refuses in build already (`togglePhotoMode` `:5350–5353`) ✓ precedent | Unchanged; repeat guard stops refusal-toast spam |
| `T` time | `:4012` | survival-gated; cycles time mid-build in free skate | Unchanged (cosmetic, out of scope) |
| `V` emote | `:4013` | `startEmote` fires mid-build (its resume-first wart is its own lane) | Unchanged, flagged §4-risk 6 |
| **`B` build toggle** | `:4014` | **Unguarded, every mode**; hold = toggle spam, each exit archives (`exitBuildMode` `:5194–5195`) | Repeat guard only; entry validation is batch2a's (landed) |
| `C` compare | `:4015` | Refuses in build already (`compareSpot` `:2798–2800`) ✓ | Unchanged; repeat guard stops station-advance spam (`compare.index+=1`) |
| `Esc` / `P` | `:4016–4020` | Esc+photo exits photo only (else-if ✓); else pause/resume. No build/compare/credits rung | **Replaced by Esc ladder** (§3-C), P diverges intentionally |
| `R` restart | `:4021–4025` | Fires mid-build (`startRun` clears build via `clearTransientOverlays`) | Unchanged in S (boss may add `&& !buildMode` — 1-word veto, §4) |
| `Enter` title/over | `:4026–4029` | mode-gated ✓; in play/build it's the native focused-button activation | Unchanged — S relies on it (palette activation = Enter, §3-E4) |
| `keyup` | `:4031–4033` | Clears `KEYS` only; no Space `preventDefault` | +1 line: Space in build (§3-E4) |

Repeat guard placement interacts with row 1: it must sit **after** the
`KEYS` line and **before** the digit lines — repeats still re-run the
`KEYS` line (idempotent `input=true` + `preventDefault`), and every
toggle below (`1–7`, rider, M/F/T/V/B/C, Esc/P, R, Enter) fires exactly
once per physical press. There are no other `keydown` listeners in
`web/game.js` (grep: one hit). No gamepad API exists in the file (grep:
0 hits for `gamepad`), so the keyboard handler is the only ride-input
path besides touch.

Touch parity today: the pad is hidden in build by the injected
`buildStyle` (`body.build-mode #pad { display:none !important; }`,
`:5019`), and the `[data-k]` pointer handlers (`:4035–4042`) /
`useBtn` (`:4044–4052`) are unreachable while hidden — keyboard is the
asymmetric path S closes.

### Esc stack today (`:4016–4020` + callees)

| Rung | Esc behaviour today | file:line |
|---|---|---|
| Credits | **No rung** — Esc toggles pause/resume under the open overlay; close is button-only (inline script toggles `.open`) | `index.html:220, 277–283`; `game.js` has zero credits refs (grep) |
| Photo | Exits photo only; else-if blocks same-press pause ✓ | `:4016`, `setPhotoMode` `:5342` |
| Build | *No rung* — falls to pause toggle; `pauseGame → clearTransientOverlays` exits build en route, ending **paused** | `:4017–4019`, `:6005–6006`, `:6001` |
| Compare | *No rung* — `compareSpot` forced `mode='paused'` on entry, so Esc → `resumeGame` → origin routing (title/over screens re-open, else play + pose restore) | `compareSpot` `:2809–2816`, `resumeGame` `:6017–6035`, `leaveCompare` symbol |
| Pause | resume / play→pause | `:4018–4019` |

`P` ≠ `Esc` today at the photo rung: P in photo pauses directly
(`pauseGame` clears photo, `:6000`). Build/photo/compare are mutually
exclusive in practice — `enterBuildMode` commit exits photo
(`setPhotoMode(false)` in commit block), `togglePhotoMode` refuses in
build (`:5351`), `compareSpot` refuses in build (`:2800`) — so rung
order among photo/build/compare is defensive; credits is the only rung
reachable stacked on top of another mode (footer `credits-btn` in play/
build, `credits-btn-pause` over pause; `index.html:147, 160, 201`).

### Palette aria/focus facts (grep-verified)

- Piece buttons: `aria-pressed` = armed (`refreshPalette` `:5141`),
  `aria-disabled` = unaffordable (`:5140`, opacity via `buildStyle`
  `:5020`) but still clickable — click explains via toast (`:5091`),
  deliberate, **preserve** (§3-D4). Icon `aria-hidden` (`:5086`).
- `buildBtn` (cornerButton `:5023`, helper sets `aria-label` only):
  **never `aria-pressed`** — unlike `photoBtn` (`setPhotoMode` `:5346`,
  the pattern to mirror). `pauseBuildBtn` (`:5146–5148`) has no
  `type="button"` (inert today — no `<form>` ancestor; optional
  micro-fix §3-D5).
- Container `paletteEl` (`:5025–5031`): no `role`/`aria-label`.
  `invLine`/`siteLine` (`:5118–5121` writes): no `aria-live` — S leaves
  them (announcing every `refreshPalette` = chatter; toasts cover
  place/refusal, §3-D4).
- `#toast` (`index.html:135`): no `role=status`/`aria-live` — place and
  refusal toasts are silent to screen readers. Precedent for the fix
  style: batch2a's `pauseBuildHint.setAttribute('aria-live', 'polite')`
  (`:5150`, JS-side `setAttribute`, not HTML attrs).
- Focus: `.focus(`/`activeElement`/`:focus-visible`/`outline`/
  `tabindex` = **0 matches** in `web/game.js` + `index.html`.
  `enterBuildMode` commit moves no focus; `exitBuildMode` restores none
  — a focused palette button becomes `display:none` (`:5196`) and focus
  falls to `body`. Canvas has no `tabindex` (`index.html:127`); window
  listener keeps keys working regardless.

## 2. Repeat-guard pattern (existing code style)

There is **no existing `e.repeat` pattern** in the codebase to copy
(grep: 0 hits in `web/game.js`). The handler's house style is the flat
one-line `if` sequence at `:3995–4029`, and early returns are the house
style inside named functions (`enterBuildMode` `:5163`, `exitBuildMode`
`:5189`). The S pattern is therefore one guard line inside the handler:

```js
window.addEventListener('keydown', e => {
  if (KEYS[e.key]) { if (!buildMode) { input[KEYS[e.key]] = true; cancelEmote(); } e.preventDefault(); }
  if (e.repeat) return; // held-key auto-repeat must not re-fire the toggles below
  if (e.key === '1') setVeh('skate');
  …
```

Rejected alternatives: per-key `!e.repeat &&` on ~10 branches (churn +
the two multi-line blocks — shift-vehicles, rider loop, R — are exactly
the ones a missed edit leaves spammy); guard *above* the `KEYS` line
(repeats would skip `preventDefault`, letting held Space/arrows scroll
or arm focused-button activation). One subtlety to keep: because the
guard sits below `KEYS`, a ride key held *through* a build exit re-sets
`input` on its next repeat — accepted, proof K2 asserts it (§4-risk 4).

## 3. Spec per fix (snippets NOT applied)

### A. Repeat guard — 1 line (symbol: `window.addEventListener('keydown'`)

Insert `if (e.repeat) return;` immediately after the `KEYS` line
(currently `web/game.js:3995`), before the `1–5` lines. Covers digits,
shift-vehicles, rider loop, M/F/T/V/B/C, the Esc/P block, R, Enter.
Held Esc also stops skipping ladder rungs (K1).

### B. Ride-key suppression in build mode (symbols: `KEYS`, `setVeh`, `RIDER_KEYS`)

**B1 — `KEYS` line** (suppress input, keep `preventDefault` so Space/
arrows in build don't scroll or arm button activation):

```js
  if (KEYS[e.key]) { if (!buildMode) { input[KEYS[e.key]] = true; cancelEmote(); } e.preventDefault(); }
```

**B2 — swaps**: append `&& !buildMode` to the five digit lines
(`if (e.key === '1' && !buildMode) setVeh('skate');` …), change the
shift block to `if (e.shiftKey && !buildMode) {`, and the rider loop
guard to `if (!buildMode && e.key === RIDER_KEYS[rk])`.

Handler-side gating (not `update()`-side) is deliberate: one place
covers every `input.*` consumer (accel/steer/ollie in `update`, loot
`input.use`, audio/rig readers) and matches how entry already zeroes
input (`zeroInput()` in the commit block and in `exitBuildMode` — the
gate is what stops held-key repeats from re-setting it). It does **not**
freeze physics: grade roll in `update()` still acts on a slope in build
(enter sets `player.v = 0` once) — pre-existing (touch build had the
same roll), out of scope; proof K2 is worded flat-ground accordingly.

### C. Esc ladder incl. build exit (symbol: the `Escape && photoMode` block)

Replace the current Esc/P block (`web/game.js:4016–4020`) with:

```js
  if (e.key === 'Escape' || e.key === 'p' || e.key === 'P') {
    const creditsEl = document.getElementById('credits');
    if (creditsEl && creditsEl.classList.contains('open')) creditsEl.classList.remove('open');
    else if (e.key === 'Escape' && photoMode) setPhotoMode(false);
    else if (e.key === 'Escape' && buildMode) exitBuildMode();
    else if (e.key === 'Escape' && compare.active) resumeGame();
    else if (state.mode === 'play') pauseGame();
    else if (state.mode === 'paused') resumeGame();
  }
```

Semantics, rung by rung:

1. **Credits** (both Esc and P): credits is a z-8 `.overlay` modal
   (`index.html:73–78, 220`) owned by the inline script (`:277–283`);
   `game.js` has no handle on it, so the rung reads/writes its `.open`
   class directly at handler time — no new cross-script API in S.
   Closing consumes the press: credits-over-pause Esc closes credits
   and stays paused (never resumes underneath); credits-over-build Esc
   closes credits and stays building.
2. **Photo** (Esc only): unchanged rung, now explicit in the chain.
3. **Build** (Esc only): `exitBuildMode()` by symbol — clean exit to
   play (mode untouched, archive + collider rebuild inside
   `exitBuildMode`), **not** `pauseGame`. This is the one deliberate
   behaviour change: Esc-in-build used to pause; now Esc exits build,
   second Esc pauses. P-in-build still pauses via
   `pauseGame → clearTransientOverlays → exitBuildMode`.
4. **Compare** (Esc only): `resumeGame()`, **not** `leaveCompare()`
   directly — `resumeGame` owns the origin routing (title/over screens
   re-open; else play) and calls `leaveCompare` (pose restore) itself.
   Direct `leaveCompare` would strand `mode='paused'` with no screen.
5. **Pause/resume**: unchanged.

P divergence is intentional and documented here so QA doesn't "fix" it:
P = pause intent (credits rung still applies first — a modal on top
consumes either key); Esc = unwind one layer. Boss may veto P-mirroring
either way without touching rungs 1–2/5.

### D. Aria basics on the palette

**D1 — `buildBtn` pressed state mirrors `photoBtn`** (pattern:
`photoBtn.setAttribute('aria-pressed', …)` in `setPhotoMode` `:5346`;
do not modify the shared `cornerButton` helper). Three writes, all
symbol-anchored:

```js
// at creation (symbol: const buildBtn = cornerButton(...)), after style.display = 'none':
buildBtn.setAttribute('aria-pressed', 'false');
// in enterBuildMode commit block, immediately after `buildMode = true;`:
buildBtn.setAttribute('aria-pressed', 'true');
// in exitBuildMode, immediately after `buildMode = false;`:
buildBtn.setAttribute('aria-pressed', 'false');
```

Placement is the safety property: after `buildMode = true` means every
batch2a refusal (`:5167–5176` — off-site, loading, night) leaves
`aria-pressed` false; inside `exitBuildMode` means the single write
covers B-toggle, Esc rung, pause/quit/finish (`clearTransientOverlays`),
and the night auto-exit (`exitBuildMode()` at the `day01` crossing).

**D2 — palette container grouping** (symbol: `const paletteEl`, after
`paletteEl.id = 'build-palette';`):

```js
paletteEl.setAttribute('role', 'group');
paletteEl.setAttribute('aria-label', 'Build palette');
```

Explicitly **not** `role="dialog"`/`aria-modal`: the palette is
non-modal — play continues behind it and pointer aim (hover/drag at the
`buildTap` symbols) runs concurrently. Dialog semantics would lie.

**D3 — toast live region** (precedent: `pauseBuildHint.setAttribute(
'aria-live', 'polite')` `:5150`; JS-side, so no `index.html` edit):

```js
{ const toastEl = document.getElementById('toast');
  if (toastEl) { toastEl.setAttribute('role', 'status'); toastEl.setAttribute('aria-live', 'polite'); } }
```

Placed beside the `buildBtn`/`paletteEl` creation block. Accepted cost:
`role=status` also announces ride toasts (e.g. `Wheelie!`) — polite
(not assertive) keeps it background chatter; splitting regions is an
M-slice refinement (§4-risk 5).

**D4 — deliberately unchanged**: piece `aria-disabled` stays clickable
(click explains unaffordability); Rotate/Remove get no disabled state
until M; `invLine`/`siteLine` get no `aria-live` (would announce every
`refreshPalette`).

**D5 (optional micro-fix, boss may drop)**: `pauseBuildBtn.type =
'button';` beside its creation (`:5146`), matching every other created
button. Inert today (no form ancestor).

### E. Focus basics

**E1 — visible focus ring** (`index.html`, after `button.on` `:72`;
`--accent` is defined at `:9`):

```css
  button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
```

One rule covers palette buttons (no inline `outline` today), `buildBtn`,
and all panel buttons. `:focus-visible` (not `:focus`) so touch taps
don't get a sticky ring while Tab/BT-keyboard stops do. No existing
author `outline` rule conflicts (grep: 0).

**E2 — focus on open** (in `enterBuildMode` commit block, **after**
`paletteEl.style.display = '';`):

```js
  siteSwitchBtn.focus();
```

`siteSwitchBtn` is the first focusable in DOM order (`buildPalette`
appends `siteLine` (div), then `siteSwitchBtn`, then lines/repair/grid/
row — `:5062–5063` symbols), and `buildPalette()` already ran above in
the commit block, so the button exists and is visible. After
`display=''` matters: focusing a `display:none` subtree is a no-op in
some engines. Never on refusal — the write lives below every refusal
return (§3-D1 placement argument).

**E3 — focus restore on close** (in `exitBuildMode`, after
`paletteEl.style.display = 'none';`):

```js
  if (paletteEl.contains(document.activeElement)) buildBtn.focus();
```

The `contains` guard: pointer-tap-B exits already have focus on
`buildBtn` (no steal needed); pause/quit/night exits run while
`refreshBuildBtn` may hide `buildBtn` (`show` = play ∧ ¬timed ∧ ¬photo ∧
atBase) — `focus()` on a hidden button is a harmless no-op falling back
to `body`. Esc/B exits from keyboard land back on the invoker.

**E4 — Space keyup guard in build** (symbol: `keyup` listener `:4031`):

```js
window.addEventListener('keyup', e => {
  if (KEYS[e.key]) input[KEYS[e.key]] = false;
  if (e.key === ' ' && buildMode) e.preventDefault();
});
```

In build mode Space is a suppressed ride key on both edges (B1 blocks
the `input.ollie` set on keydown; this blocks native button activation
on keyup from focus residue). Palette activation in build is therefore
**Enter** (native on the focused button) or pointer — documented
behaviour, asserted by K6. Outside build mode, unchanged: global
Space-on-focused-button residue is an L-slice focus-system problem.

### Out of scope for S (recorded so the diff stays minimal)

Keyboard ghost cursor / place-by-keyboard (buildkeys M); dialog
semantics + focus trap on overlays; roving tabindex in the palette
grid; Rotate/Remove disabled states; `invLine`/`siteLine` live regions;
`user-scalable=no` (`index.html:5`); R-restart and V-emote mid-build
(audit rows above — each is a 1-word `&& !buildMode` boss veto, not S
defaults); freezing grade-roll physics in build.

## 4. Top risks

1. **Anchor drift / concurrent boss edits — already happened once.**
   HEAD moved `93fc92e → 726782d` mid-audit and every `game.js` line
   after the insertion points shifted. Apply by grepping the symbols
   named in §3 (`window.addEventListener('keydown'`, `KEYS`,
   `buildMode = true`, `buildMode = false`,
   `paletteEl.style.display`, `const paletteEl`, `const buildBtn`,
   `button.on` in `index.html`) and re-verifying each hunk in situ.
   Highest-collision hunks are D1/E2/E3 inside `enterBuildMode`/
   `exitBuildMode` — exactly where batch2a just worked.
2. **Esc-in-build behaviour change** (exit-to-play instead of pause).
   Muscle memory and any probe script pressing Esc-in-build expecting
   pause break loudly; P remains the pause path in build. Boss veto
   point: drop rung 3 only — rungs 1/2/4/5 and all other fixes stand.
3. **Credits-above-photo edge**: `photoStyle` hides `#credits` under
   `body.photo-mode`, so credits opened then photo entered (F is
   unguarded vs credits) leaves an invisible `.open` credits; first Esc
   closes the invisible overlay, second Esc exits photo. Predictable
   ladder, but surprising — K3 asserts it so it reads as spec, not bug.
   (Credits-above-build/pause, the reachable visible cases, are why
   credits is rung 1.)
4. **Held-key resume on build exit**: a ride key physically held through
   exit re-sets `input` on its next repeat keydown (the repeat guard
   sits below `KEYS` by design, §2) — the player accelerates/ollies
   without a fresh press. Also: held Space through entry leaves
   `ollieWas` transitions to `update()`; charge only starts post-exit
   while still held. Accepted; K2 asserts the behaviour explicitly.
5. **Live-region chatter**: D3 announces every `toast()` (trick/manual
   toasts included) to screen readers. Polite priority accepted for S;
   if a SR playthrough proves unusable, split a palette-only live line
   in M instead of removing D3.
6. **V-emote and R-restart still fire mid-build** (audit rows). Not ride
   keys, not S scope — but a keyboard player can restart a run out of
   the palette today. If boss wants them gated, it's `&& !buildMode`
   on two lines in the same hunk as B2; recorded here so the omission
   is a decision, not an oversight.
7. **Touch-open focus side effects**: E2's `siteSwitchBtn.focus()` on a
   tap-entered open may scroll the `overflow-y:auto` palette
   (`max-height:48vh`, `:5028`) on some mobile engines, and
   `:focus-visible` heuristics differ on iOS Safari with a BT keyboard.
   K6 checks palette `scrollTop` unchanged on tap-open and ring
   visibility on Tab stops; if scroll bites, fall back to
   `siteSwitchBtn.focus({ preventScroll: true })` (one-word diff).
8. **Refusal-focus coupling**: if an implementer places D1/E2 in
   `toggleBuildMode` or above the validation returns (the shape
   batch2a just removed), a refused B (night/paused/loading) flips
   `aria-pressed` and steals focus into a hidden palette. K5's refusal
   row is the guard; placement after `buildMode = true` is mandatory.

## 5. Slice order vs buildentry S1

**Buildentry S1 has already landed** (boss batch2a, `726782d`):
`enterBuildMode` is validate-before-resume with the
`#pause-build-hint` refusal channel and the night-close refusal
(`SWARM3_20261214_buildentry.md` §3.1/§3.2, implemented). The ordering
question that spec raised is therefore settled by events — buildkeys S
applies **on top**, in two landable pieces:

- **S-K1 (handler-only, zero overlap with `enterBuildMode`)** — Fix A
  (repeat guard), Fix B (ride suppression), Fix C (Esc ladder), Fix E4
  (keyup Space). All inside the `keydown`/`keyup` listener symbols.
  This piece would have been safe to land even before batch2a.
- **S-K2 (enter/exit-adjacent)** — Fix D (aria writes) + E1/E2/E3
  (focus-visible CSS, open/close focus). Lands after batch2a (done),
  anchored to the `buildMode = true/false` assignments and the two
  `paletteEl.style.display` writes — never to line numbers. Had K2
  landed *before* batch2a, its writes would have sat inside the old
  resume-first `enterBuildMode` and fired on refusals; that hazard is
  now structurally gone and K5 keeps it gone.

If a future boss batch touches `enterBuildMode` again, re-grep the four
anchor symbols above before applying K2 — this audit is itself the
cautionary example (HEAD moved under it).

Deferred after S: **M** = keyboard ghost cursor (claims arrows/WASD
*only* in build — requires B's suppression to stay, then re-claims them
for aim; Enter/Space place-or-select semantics vs `basePlaceAt` tap
path). **L** = full focus system (dialog semantics/trap, focus return
to invoker on overlays, palette live lines, zoom policy) bundled with
the overlays/freeze lanes.

## 6. Proof bar — K1–K6 adapted to S

Static (grey lane, no browser): grep shows exactly one `e.repeat` guard
below the `KEYS` line; `!buildMode` gates on `KEYS` input-set, all five
digit lines, the shift block, and the rider loop; Esc ladder order in
source is credits → photo → build → compare → pause; `aria-pressed`
writes on `buildBtn` at init + enter-commit + exit (3 sites, none in a
refusal path); `role=group`/`aria-label` on `paletteEl`; `role=status`
+ `aria-live=polite` writes for `#toast`; one `button:focus-visible`
rule in `index.html`; `.focus(` at exactly 2 sites (open-commit, close-
guard). Regression: `python -m pytest tests -q` green; touch tap-place
timings and pointer aim paths byte-unchanged (no pointer code touched).

Dynamic (implementing lane, probe + phone 390×844):

- **K1 repeat**: hold B 2 s → exactly one toggle (`__rsw.buildMode()`
  symbol `:5261` stable, palette display flips once, no repeated
  archive). Hold Esc 2 s in build → exits build once, **not** paused
  (first repeat must not skip to the pause rung). Hold C in play →
  compare advances exactly one station; hold F → photo toggles once.
- **K2 ride suppression**: in build, press/hold W/A/S/D/arrows/Space/E,
  digits `1–5`, Shift+`1`, and `6` (rider) → no `input.*` effect:
  heading unchanged, no ollie charge/pop, `__rsw.vehType` and rider
  variant unchanged, loot-use not triggered; on flat ground player
  position unchanged (slope grade-roll exempt, §3-B). Exit build →
  fresh presses ride immediately; a key held through exit resumes on
  repeat (risk 4, asserted not apologised for). Touch regression: pad
  still hidden in build, `[data-k]` handlers untouched.
- **K3 Esc ladder**: build → Esc closes palette, `mode` stays `play`,
  layout archived (exit path ran); second Esc pauses. Photo → Esc
  exits photo, still `play`; second Esc pauses. Compare origin-title →
  Esc returns to title screen; origin-play → Esc restores saved pose
  (`leaveCompare`) in `play`. Credits over pause → Esc closes credits,
  **still paused with panel open**; second Esc resumes. Credits over
  build → Esc closes credits, still `buildMode` true; second Esc exits
  build. Photo+hidden-credits edge (risk 3): two Esc presses unwind
  credits-then-photo, no pause until third.
- **K4 P divergence (intentional)**: P in build → pauses (build exited
  via `clearTransientOverlays`, palette hidden). P in photo → pauses,
  photo cleared. P with credits open → credits closes, mode unchanged,
  no pause/resume that press. (If boss vetoes divergence, this row
  flips to "P mirrors Esc" and rungs 2–4 gain `|| e.key === 'p' || …`.)
- **K5 aria/focus open-close-refusal**: enter build → `buildBtn`
  `aria-pressed="true"`, `paletteEl` role/aria-label present,
  `document.activeElement === siteSwitchBtn`, `:focus-visible` outline
  computed on Tab-focused palette buttons. Esc-exit → `aria-pressed=
  "false"`, `activeElement === buildBtn`. **Refusal** (survival
  off-site B; night B; paused B): `aria-pressed` stays `"false"`,
  focus not moved into palette, palette stays `display:none`, batch2a
  refusal channels unchanged (in-panel hint / night toast) — and the
  hint is announced via its existing `aria-live`.
- **K6 phone + BT keyboard**: Tab walk reaches every palette button
  (≥44 px, ring visible each stop); Enter arms a piece (`aria-pressed`
  flips in `refreshPalette`); tapped Rotate (focus residue) + Space ×3
  in build → no extra rotate, no ollie; place a piece by pointer →
  toast text present in the live region; tap-open does not scroll the
  palette (`scrollTop` unchanged, risk 7). No console errors at
  390×844 portrait.

*Skipped/not checked (light pass): no browser/phone run; `index.html`
lines re-grepped at `726782d` but the inline credits script's behaviour
asserted from source, not executed; gamepad absence asserted by grep
of `web/game.js` only (other `web/*.js` modules not audited for input
paths). Risk the owner must know: K3's build rung and K4's P divergence
are the two deliberate behaviour changes — Esc-in-build no longer
pauses, and P-in-build still does. Either can be vetoed independently
without weakening the repeat-guard, ride-suppression, or aria/focus
fixes.*

# SWARM3 — #cmp-info overlap fix spec (390×844 portrait)

Date: 2026-12-14 · Junction `rogersville-world` only · Game HEAD `93fc92e`
(verified by grep: `.git/refs/heads/feat/rogersville-skate-world:1` =
`93fc92e5f54d5e9cdf5550c7e4f4492dac8aa24f`). Cloud/light lane: **spec only —
no browser run, no code edits.** Baseline: `SWARM3_20261214_stationbase.md`
(captures pre-re-aim-fix; this spec is the caption half of its proof bar).

## Verdict

**FAIL (visual) at HEAD `93fc92e` — DOM pass, pixels fail; fix spec below is
ready for a patcher, no data/geometry change needed.** `#cmp-info` text is
complete at every station (`stationbase.md:50-51,53-60`) but its tail —
exactly the stamp suffix — runs underneath the ☀️/📷 corner buttons at
390 px (`stationbase.md:50-51,107-109`). The fix is one CSS block moved
below the corner-button row, the stamp suffix put on its own line, and the
`II` exit glyph swapped to `✕` while comparing. All gaps below are computed
at 390×844, safe-area insets = 0 (every `calc()` carries its inset, so gaps
are inset-invariant).

## Glossary (5)

| Term | Meaning here |
|---|---|
| Corner row | The 44 px round buttons at `top:62px` right side: ☀️ tod-btn, 📷 photo-btn (🔨 build-btn same row, §audit) |
| Stamp suffix | Tail of the caption: `✓ stamped` / `not stamped — ride here to stamp` / survival `inspection only` |
| Compare mode | `compareSpot()` inspection: camera parked at a station, run paused, caption shown (`web/game.js:2781-2825`) |
| Shrink-to-fit | Fixed div with only `left` set sizes to its text up to `max-width` — the caption's current behaviour |
| Proof bar | The re-shot station captures + bbox asserts in §Proof bar |

## Current layout audit (HEAD `93fc92e`, file:line)

### The caption itself

| Fact | Evidence |
|---|---|
| CSS: `position:fixed; left:12px; top:62px; max-width:82vw; padding:5px 9px; font-size:11px; line-height:1.35; display:none; pointer-events:none`, no `z-index`, no `box-sizing` | `index.html:52-56` |
| DOM: `<div id="cmp-info"></div>` after `#toast`, before `#pause-btn` | `index.html:136-137` |
| Text built as one `textContent` string: `Photo spot N · name · yaw Y — face · <suffix>`; suffix from `photoLife.visited` (stamped) or survival | `web/game.js:2816-2822` |
| Shown on every `compareSpot()` entry (`display:block`), hidden only in `leaveCompare()`; sole `compare.active=false` assignment is `leaveCompare` | `web/game.js:2822`, `2754-2775,2756` |
| Worst-case text is station #3: 145 chars total (110-char main + 32-char suffix) | `web/photo_spots.js:27-36` (generated file, header `:1-2`); suffix string `web/game.js:2820-2821` |

### Why it overlaps at 390 px (computed rects, y from top, safe-area 0)

| Element | Rect at 390×844 | Source |
|---|---|---|
| `#cmp-info` (longest text) | x 12 → **350** (content `82vw`=319.8 + 18 padding, content-box), y **62** → ~105 | `index.html:52-56` |
| ☀️ `#tod-btn` | x **234**–278, y 62–106 (`right:112`, 44×44, z 7) | `web/game.js:4204,4210` |
| 📷 `#photo-btn` | x **286**–330, y 62–106 (`right:60`, 44×44, z 7) | `web/game.js:4204,4209` |
| `#pause-btn` `II` | x 330–378, y 10–58 (48×48) | `index.html:57-59,137` |
| 🔨 `#build-btn` | x 182–226, y 62–106 (`right:164`) — **not** in the compare cluster today: default `display:none` (`web/game.js:5006`), shown only when `mode==='play'` (`web/game.js:5177`, refreshed `:5537`); compare forces `paused` (`web/game.js:2792-2798`). The fix clears its row anyway | `web/game.js:5005,5177` |

Same `top:62px` as the caption + caption right edge 350 > tod left 234 →
the caption's last ~116 px (worst station) slides under both round buttons,
which win stacking (z 7 vs caption auto, appended later). Clearing the row
*sideways* at `top:62` would cap content at 196 px (234 − 8 gap − 12 left −
18 padding) → worst station wraps to ~6 lines. Clearing it *downwards*
costs one row (see §Fix). Vertical neighbours already clear: pause row ends
y 58 (4 px above caption top), `#hud` ends ~y 48 (`index.html:14-19`, right
edge inset 68 px for pause), `#spot-hint` at `top:46` centre
(`index.html:26-29`), `#hud-combo` `top:78` right inset 68 (`index.html:31-34`).

### Bottom cluster — why a bottom caption is rejected (brief asked for bottom-offset vs pads)

| Element | Rect at 390×844 | Source |
|---|---|---|
| `#pad` buttons (60 px, `.big` 70 px) | y **742**–812 (102–32 px from bottom: container `bottom:16` + `padding-bottom:16`); left group x 12–140, right group x 162–378 (22 px centre gap) | `index.html:60-71,140-143` |
| `#minimap` | x 230–380, y **590**–740 (`bottom:104`, 150×150, z 6) | `web/game.js:2059-2061` |
| `#hint` | bottom edge 118 from bottom (y 726), phone rule `right:168px` → x 12–222, multi-line upward | `index.html:39-43,121-123` |
| `#credit` | y ~824–837 (`bottom:4`) | `index.html:44-47` |

A full-width bottom card (`bottom:176px`, above hint) would sit at
y ~577–668 and **overlap the minimap** (x ≥230). A bottom-left card capped
before the minimap (`right:168px`, mirroring `#hint`) is ≤210 px wide →
worst station ≈5–6 lines ≈107 px tall, parked in the hint/minimap band.
Either bottom placement is worse than below-the-corner-row at top. The
pads also stay live during compare (tap Go/Brake/Left/Right exits via
`web/game.js:6191`), so the bottom band is a control surface, not free
caption space. **Decision: keep the top anchor, move it from 62 px to
114 px** — the "drop it below the corner buttons" option already named in
`SWARM3_20261214_photomode.md:142-143`.

### Exit affordance today

- Sole touch exit is `#pause-btn`: shown on compare entry (`web/game.js:2800-2802`),
  click → `resumeGame()` → `leaveCompare()` restores pose (`web/game.js:4074-4077,5988-6006,2754-2771`).
  48 px target (`index.html:57-59`) — size is fine, meaning is not: glyph `II` + `aria-label="Pause"` (`index.html:137`).
- The only textual teaching is a 3 s toast, `Tap II to leave.` (`web/game.js:2824`), at `top:26%` (`index.html:35-38`). After 3 s the caption itself says nothing about exiting, and its suffix — the teaching line — is the part hidden under ☀️/📷.
- Caption is `pointer-events:none` (`index.html:56`): no tap target in the card; ✕ must stay on the pause button.
- Survival exception: `body.survival-mode` hides `#hud/#spot-hint/#photo-btn/#tod-btn` (`index.html:110-113`), so the overlap is **non-survival only**; survival suffix is `inspection only` (`web/game.js:2820`).
- Photo mode hides the caption by design (`web/game.js:4189`) — unchanged by this spec.

## Fix spec (exact values; NOT applied)

### 1. CSS — replace `index.html:52-56`

```css
  #cmp-info { position: fixed; z-index: 6; box-sizing: border-box;
    left: calc(12px + env(safe-area-inset-left, 0px));
    top: calc(114px + env(safe-area-inset-top, 0px));
    max-width: calc(100vw - 24px - env(safe-area-inset-left, 0px) - env(safe-area-inset-right, 0px));
    color: #0d1b24; background: rgba(255,255,255,.92); border-radius: 9px;
    padding: 8px 10px; font-size: 12.5px; line-height: 1.45; font-weight: 700;
    display: none; box-shadow: 0 1px 4px rgba(0,0,0,.4); pointer-events: none; }
  #cmp-info .cmp-stamp { display: block; margin-top: 3px; color: #7c4d00; }
  #cmp-info .cmp-stamp.ok { color: #14532d; }
```

Resulting geometry at 390×844: total width ≤366 (right edge ≤378, 12 px
right margin), content width 346; `top:114` = corner-row bottom (106) + 8 px
gap — also clears pause (ends 58) by 56 and spot-hint (~64) by ~50.
`box-sizing:border-box` makes the cap include padding (today's content-box
is what let 82vw + 18 px padding reach x 350). `z-index:6` keeps the card
below overlays (z 8, `index.html:77`) and corner buttons (z 7) and above
canvas/auto HUD — buttons must always win a collision, never the reverse.
Shrink-to-fit is preserved (only `left` set), so short stations keep a
short card on desktop too. Worst station #3: main ≈3 lines + stamp line =
4 × 18.1 + 19 ≈ **91 px tall, bottom edge ≈205** — see toast risk (§Risks 1).

### 2. JS — stamp suffix on its own line, strings unchanged (`web/game.js:2816-2824`)

Replace the `textContent` build with two spans via DOM (no `innerHTML`;
spot fields are internal constants, `web/photo_spots.js:1-3`, but keep it
that way):

```js
  const info = document.getElementById('cmp-info');
  if (info) {
    const stamped = !state.survival && photoLife.visited.includes(spot.n);
    const main = document.createElement('span');
    main.textContent = 'Photo spot ' + spot.n + ' · ' + spot.name +
      ' · yaw ' + spot.yaw + ' — ' + spot.face;
    const stamp = document.createElement('span');
    stamp.className = 'cmp-stamp' + (stamped ? ' ok' : '');
    stamp.textContent = state.survival ? 'inspection only'
      : stamped ? '✓ stamped' : 'not stamped — ride here to stamp';
    info.replaceChildren(main, stamp);
    info.style.display = 'block';
  }
  toast('Photo spot ' + spot.n + ': ' + spot.face + '. Tap ✕ to leave.', 3.0);
```

The suffix can no longer be split across lines or slide under a button:
it is a block line, dark amber (`#7c4d00`) unstamped / dark green
(`#14532d`) stamped, at the raised 12.5 px floor (today 11 px,
`index.html:55`). No test pins the old single-string shape (grep of
`tests/` for `cmp-info`/`not stamped`: no matches).

### 3. JS — exit glyph `II` → `✕` while comparing (restore in the sole funnel)

In `compareSpot()` after `pauseBtn.hidden = false;` (`web/game.js:2802`):

```js
  pauseBtn.textContent = '✕';
  pauseBtn.setAttribute('aria-label', 'Exit photo spots');
```

In `leaveCompare()` after the caption hide (`web/game.js:2774-2775`):

```js
  if (pauseBtn) {
    pauseBtn.textContent = 'II';
    pauseBtn.setAttribute('aria-label', 'Pause');
  }
```

`leaveCompare()` is the only exit path — resume (`web/game.js:5994`),
restart (`web/game.js:5838`), quit-to-title (`web/game.js:6013`) all funnel
through it, and it holds the only `compare.active = false` (`web/game.js:2756`).
Restore there, nowhere else; do not touch the existing `hidden` toggling in
callers. The 48 px round button at top-right (ends y 58) never intersects
the caption (starts y 114), so the exit stays visible for the whole compare
session, not just the 3 s toast.

### Explicitly unchanged

Suffix wording, spot data, yaw/eye, station advance (`C` / `[data-cmp]`,
`web/game.js:3998,4047-4049`), photo-mode hide-list (`web/game.js:4189`),
`pointer-events:none`, and all bottom-cluster CSS (pads/minimap/hint).

## Top risks

1. **Toast transient (worst station only).** `#toast` is centred at
   `top:26%` ≈ y 219 (`index.html:35-38`); station #3's caption bottom
   ≈205 and its 3-line toast top ≈189 → overlap for the first 3 s on #3
   only. Both are `pointer-events:none` display text; the caption is fully
   readable after the toast fades. Proof captures must include a ≥3.5 s
   frame (§Proof) so this is documented, not mistaken for the bug.
2. **Forgotten glyph restore.** If the patcher restores `II` in
   `resumeGame` only, restart/quit exits leave `✕` on the play-mode pause
   button (wrong affordance in normal play). Mitigated by spec: restore in
   `leaveCompare()` only; proof checks play HUD after *restart-from-compare*.
3. **z-index or `box-sizing` dropped in patching.** Either silently
   re-creates an overlap that DOM-text checks cannot see (textContent was
   already "complete" at baseline). Proof must assert rects/screenshots,
   not text.
4. **Safe-area / landscape unproven.** Gaps are inset-invariant by
   construction (both rows use the same `env()` term), but only portrait
   390×844 is in the proof bar; landscape phones and notch devices are
   declared, not verified.
5. **Stamped-state screenshot needs a real stamp.** Compare alone never
   stamps (suffix reads `photoLife.visited`, `web/game.js:2821`), so the
   green `✓ stamped` line can only be captured after an own-motion ride-in
   (method proven in `SWARM2_20261214_qasuite.md:35`, spot 1). If the proof
   lane skips the ride-in, the `.ok` style is unverified — say so in its doc.

## Proof bar (patcher re-shoots the stationbase captures)

Same method as `stationbase.md:20-41` (one server, headless Chromium,
390×844, touch, fresh context, title → Photo spots tap to enter, `[data-cmp]`
advance — button hidden while comparing). Zero console/page errors required
(baseline was 0/0).

1. **All 10 stations** (not just #1/#3/#7/#8/#9/#10): screenshot at ≥3.5 s
   after entry (toast faded) + DOM rect assert per station:
   `#cmp-info` rect `top ≥114`, `right ≤378`, and **empty intersection**
   with `#pause-btn`, `#tod-btn`, `#photo-btn` rects; `.cmp-stamp` rect
   fully inside viewport. This is the re-aim lane's bar item 1
   (`SWARM3_20261214_reaim.md:312-313`) made mechanical.
2. **Suffix legible:** fresh state → `not stamped — ride here to stamp` on
   its own line under ☀️/📷 row at #3/#8/#9/#10; survival compare →
   `inspection only`. Stamped variant only via prior ride-in (Risk 5).
3. **Exit visible + works:** `✕` glyph/aria-label in every compare shot;
   touch-tap it → caption `display:none`, pre-compare pose restored
   (dx/dy/dh < 0.01, the qa-suite tolerance), play HUD shows `II` again;
   repeat exit via restart-from-compare (Risk 2).
4. **Regressions:** photo-mode still hides caption (`web/game.js:4189`);
   pads/minimap/hint pixels unchanged at bottom; one desktop-width shot
   (supporting evidence only) that the card shrink-to-fits.
5. **Diff hygiene:** only `index.html` (#cmp-info block) + the three
   `web/game.js` hunks above; `git status` clean on all other files;
   existing test suites green per repo AGENTS.md. Phone Safari on device
   remains the acceptance if the boss wants it — headless is supporting.

Skipped this lane (by brief): browser captures, any code edit, landscape
and on-device checks. Risk the boss must know: the 3 s toast still grazes
station #3's caption bottom — accepted transient above, not part of this fix.

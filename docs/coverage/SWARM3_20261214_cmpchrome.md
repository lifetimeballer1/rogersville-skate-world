# SWARM3 — Compare chrome completion spec (bar + caption + ✕ funnel)

Date: 2026-12-14 · Junction `rogersville-world` only · Game HEAD `726782d`
(verified: `git rev-parse --short HEAD` = `726782d`, "boss batch2a…").
**Spec only — no browser, no code edits; all snippets NOT applied.**
Lanes inherited: `SWARM3_20261214_cmpinfo.md` (caption/✕, written at
`93fc92e`) and `SWARM3_20261214_photomode.md` G2/S2 (written at `85415a4`).
Every line ref below was re-grepped at `726782d`; two inherited claims are
corrected in §Audit notes.

## Verdict

**FAIL (phone compare flow) at HEAD — spec below completes the chrome in
3 hunks (`index.html`, `web/game.js` ×4) with no data/camera change.**
Today compare on a 390 px phone is a dead-end with a buried caption:
entry only from title/pause panels or the `C` key, advance only by
blind sequential `C` (or exit→pause→re-enter), sole touch exit is a
48 px button still labelled `II`/`Pause`, and the caption's stamp
suffix slides under the ☀️/📷 corner row. The fix imports the cmpinfo
lane verbatim (caption `top:114px`, stamp on its own line, `II→✕`
restored in the sole `leaveCompare()` funnel), adds a bottom compare
bar (`‹ Prev` · stamp status · `Next ›` · `✕`) shown by a
`body.cmp-mode` class toggled only in `compareSpot()`/`leaveCompare()`,
extracts `showStationAt()` so Prev wraps without touching the saved
ride pose or F3 origin, and adds `Shift+C` keyboard parity. F3 origin
routing (`title`/`over` screens restored by `resumeGame`) is preserved
by construction: the bar exit calls `resumeGame()`, never
`leaveCompare()` directly.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Compare | `compareSpot()` inspection: camera parked at a station (eye 1.65 m, FOV 75), run forced paused, caption + (new) bar shown |
| Sole funnel | `leaveCompare()` (`web/game.js:2771-2793`): the only `compare.active=false` site; every exit path (resume, restart, quit) passes through it |
| F3 origin | `compare.origin` = `state.mode` at first entry (`play`/`paused`/`title`/`over`); `resumeGame` captures it *before* `leaveCompare()` clears it and reopens title/over screens |
| cmp-mode class | New `body.cmp-mode`: shows the compare bar, hides `#pad`/`#hint`; added on entry, removed only in `leaveCompare()` (same body-class pattern as `photo-mode`/`survival-mode`/`build-mode`) |
| Station pos | 0-based index into `PHOTO_SPOTS` (n=1…10 in file order, `web/photo_spots.js:3-114`); current pos derived via `indexOf(compare.spot)`, never from `spot.n` arithmetic alone |
| Proof bar | §Proof: 10-station touch traverse at 390×844 with rect/DOM asserts per station |

## Current compare chrome audit (HEAD `726782d`, file:line)

### Entry / exit / advance today

| Path | Evidence |
|---|---|
| Touch entry: title `[data-cmp]` (`index.html:159`) + pause panel (`index.html:199`) → `compareSpot()` | `web/game.js:4064-4066` |
| Keyboard entry/advance: `C` → `compareSpot()` (refused only in `loading`/build, toast) | `web/game.js:4015`, `:2799-2800` |
| **No in-play touch entry** (must `II`→pause→Photo spots) | photomode lane G2; no other `[data-cmp]` in `index.html` |
| First entry only: save ride pose + `origin=state.mode`; force `play`/`title`/`over`→`paused` (over screen closed) | `web/game.js:2803-2816` |
| Show `#pause-btn` on every entry (was hidden from pause — QA audit fix) | `web/game.js:2817-2819`; btn `index.html:57-59,137` (48×48, `II`, `aria-label="Pause"`) |
| Advance: `spot = PHOTO_SPOTS[index % len]; index+=1` — monotonic counter, no Prev concept | `web/game.js:2822-2823`; state init `:2766` |
| Teleport player to spot, yaw, FOV 75 snap | `web/game.js:2826-2832`; camera branch `:6620-6632` |
| Sole touch exit: `#pause-btn` click → paused→`resumeGame()` → `leaveCompare()` restores pose/v=0/FOV/`camReady`, hides caption | `web/game.js:4091-4094`, `:6017-6035`, `:2771-2793` |
| Other funnel callers: `startRun` (5866, before `placePlayer` 5867), `quitToTitle` (6042), `resumeGame` (6023) | all restore via the same funnel |
| Keyboard exit: `P`/`Esc` (paused→`resumeGame`), `Esc` exits photo first if on | `web/game.js:4016-4020` |
| Teaching: one 3 s toast `Tap II to leave.` at `top:26%` | `web/game.js:2841`; `index.html:35-38` |

### Caption + corner row (cmpinfo lane, still true at HEAD)

| Element | Rect at 390×844 (safe-area 0) | Source |
|---|---|---|
| `#cmp-info` | x 12→350, y 62→~105 (worst station #3, 145 chars) | `index.html:52-56`; text built `web/game.js:2835-2838` |
| ☀️ `#tod-btn` / 📷 `#photo-btn` | y 62–106, x 234–278 / 286–330 (44×44, z 7) | `web/game.js:4215-4227` |
| `#pause-btn` | x 330–378, y 10–58 | `index.html:57-59` |
| `#minimap` | x 230–380, y 590–740 (`bottom:104`, 150×150, z 6, `pointer-events:none`) | `web/game.js:2055-2061` |
| `#pad` | y 742–812 (60/70 px buttons) | `index.html:60-71,140-143` |
| `#hint` / `#credit` | hint bottom edge y 726; credit y ~824–837 | `index.html:39-47,121-123` |

Caption shares `top:62px` with the corner row and its right edge (350)
passes the tod button's left edge (234): the stamp suffix — the only
in-caption teaching — is the part hidden. Caption is
`pointer-events:none` (`index.html:56`), so it can never host controls.

### Audit notes — inherited claims corrected at HEAD

1. **Pads do NOT exit compare.** cmpinfo lane §Bottom claimed a pad tap
   exits via the input check. At HEAD that check (`web/game.js:6220`)
   sits *after* the `if (state.mode !== 'play') return;` gate
   (`:6185-6188`), and compare always forces `paused` (`:2809-2815`) —
   so pad taps during compare only set (and on release clear) inert
   `input` flags. Consequence for this spec: hiding `#pad` in compare
   loses no working exit, and no pad-exit behaviour is promised.
2. **Photomode G1 trap is already mitigated** (not this spec's scope):
   `clearTransientOverlays()` (`:5998-6003`, clears photo/build/input)
   is now called by `pauseGame`/`finishRun`/`startRun`/`quitToTitle`.
   The remaining photomode interplay for compare is only the hide-list
   (§Spec 5).
3. **No test pins any of this:** grep of `tests/` for `compare` — zero
   matches; `compare.index` is referenced only at `:2822-2823` and is
   not exposed on `window.__rsw`. Normalising it is invisible externally.
4. Stamp rule untouched and sound: own-motion play-mode only
   (`web/game.js:1309-1314`); compare frames never stamp. Bar/caption
   stamp text is read-only display of `photoLife.visited` (`:2838`).

## Spec (exact values; NOT applied)

### 1. CSS — caption fix (import cmpinfo §1 verbatim) + compare bar

Replace `index.html:52-56` with the cmpinfo block (top 114 = corner-row
bottom 106 + 8 gap; `border-box` caps total width at `100vw−24`):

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

Add after it (before `#pause-btn`, `index.html:57`). **Layout at
390×844, safe-area 0: bar x 12–378, y 760–812** — bottom edge aligns
with the pad buttons' bottoms (`bottom:16` + `padding-bottom:16`,
`index.html:60-64`) but 20 px clear of the minimap (ends y 740),
34 px clear of `#hint`'s bottom edge (726), ≥12 px above `#credit`
(~824). The pads occupy y 742–812, so the bar *replaces* that band
while comparing (pads are inert then — Audit note 1):

```css
  #cmp-bar { position: fixed; z-index: 7;
    left: calc(12px + env(safe-area-inset-left, 0px));
    right: calc(12px + env(safe-area-inset-right, 0px));
    bottom: calc(32px + env(safe-area-inset-bottom, 0px));
    height: 52px; display: none; gap: 8px; }
  body.cmp-mode #cmp-bar { display: flex; }
  body.cmp-mode #pad, body.cmp-mode #hint { display: none; }
  #cmp-bar button { height: 52px; font-size: 15px; }
  #cmp-bar button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  #cmp-prev, #cmp-next { width: 68px; flex: none; }
  #cmp-exit { width: 52px; flex: none; font-size: 18px;
    background: rgba(255,190,70,.9); color: #201a10; border-color: rgba(255,190,70,.9); }
  #cmp-status { flex: 1; min-width: 0; display: flex; align-items: center;
    justify-content: center; padding: 0 8px; border-radius: 12px;
    background: rgba(14,18,22,.72); font-size: 13px; font-weight: 700;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
```

Bar arithmetic at 390 px: 68+68+52 buttons + 3×8 gaps = 212, status
gets 154 px — `10 / 10 · not stamped` (21 chars ≈145 px at 13 px)
fits on one line; ellipsis is the safety net, caption carries the
full sentence regardless. All targets ≥52 px tall (≥44 floor ✓).
Full-width-by-design (no max-width cap): phone-first per repo rules;
desktop mouse travel between Prev/Next is accepted (supporting shot
only in Proof). z 7 matches corner buttons, stays under overlays
(z 8, `index.html:77`) and `#save-shot-btn` (z 9, `web/game.js:4233`).

### 2. DOM — bar markup after `#cmp-info` (`index.html:136`)

```html
<div id="cmp-bar" role="group" aria-label="Photo spots compare">
  <button id="cmp-prev" aria-label="Previous photo spot">&lsaquo; Prev</button>
  <span id="cmp-status" aria-live="polite"></span>
  <button id="cmp-next" aria-label="Next photo spot">Next &rsaquo;</button>
  <button id="cmp-exit" aria-label="Exit photo spots">&#10005;</button>
</div>
```

`display:none` by default (CSS above) — visibility is purely the
`body.cmp-mode` class, so there is no second show/hide code path to
desynchronise.

### 3. JS — `II→✕` swap + `cmp-mode` class, restored in the sole funnel

In `compareSpot()` entry block, after `pauseBtn.hidden = false;`
(`web/game.js:2819`) — cmpinfo §3 verbatim, plus the class add:

```js
  pauseBtn.textContent = '\u2715';
  pauseBtn.setAttribute('aria-label', 'Exit photo spots');
  document.body.classList.add('cmp-mode');
```

In `leaveCompare()`, after the caption hide (`web/game.js:2791-2792`)
— the *only* restore site (resume 6023, restart 5866, quit 6042 all
funnel here; sole `compare.active=false` at `:2773`):

```js
  document.body.classList.remove('cmp-mode');
  if (pauseBtn) {
    pauseBtn.textContent = 'II';
    pauseBtn.setAttribute('aria-label', 'Pause');
  }
```

Do not touch callers' existing `pauseBtn.hidden` toggling
(`:5871,6013,6027,6034,6053`). The bar `✕` duplicates the pause-btn
`✕` deliberately (thumb-bottom primary, corner secondary); both call
the same exit (§5), so they cannot diverge.

### 4. JS — `showStationAt()` extraction (Prev without breaking entry)

Replace the pick/teleport/caption tail of `compareSpot()`
(`web/game.js:2822-2841`) with a pos-based helper. Invariant kept:
outside the helper, `compare.index` = *next fresh-entry position*
(today's post-increment meaning, normalised mod len). The entry guard
(save pose / origin / force-paused / screens / class) stays in
`compareSpot()` and runs **only when `!compare.active`** — advancing
must never overwrite `saved`/`origin`:

```js
function showStationAt(pos) {
  const len = PHOTO_SPOTS.length;
  pos = ((pos % len) + len) % len;
  const spot = PHOTO_SPOTS[pos];
  compare.index = (pos + 1) % len;   // next fresh entry continues after this station
  compare.active = true;
  compare.spot = spot;
  player.x = spot.x;
  player.y = spot.y;
  player.h = spot.yaw * Math.PI / 180;
  player.v = 0;
  camLook.yaw = 0;
  camera.fov = 75;
  camera.updateProjectionMatrix();
  const stamped = !state.survival && photoLife.visited.includes(spot.n);
  const info = document.getElementById('cmp-info');
  if (info) {
    const main = document.createElement('span');
    main.textContent = 'Photo spot ' + spot.n + ' \u00b7 ' + spot.name +
      ' \u00b7 yaw ' + spot.yaw + ' \u2014 ' + spot.face;
    const stamp = document.createElement('span');
    stamp.className = 'cmp-stamp' + (stamped ? ' ok' : '');
    stamp.textContent = state.survival ? 'inspection only'
      : stamped ? '\u2713 stamped' : 'not stamped \u2014 ride here to stamp';
    info.replaceChildren(main, stamp);
    info.style.display = 'block';
  }
  const status = document.getElementById('cmp-status');
  if (status) status.textContent = spot.n + ' / ' + len + ' \u00b7 ' +
    (state.survival ? 'inspection' : stamped ? '\u2713 stamped' : 'not stamped');
  toast('Photo spot ' + spot.n + ': ' + spot.face + '. \u2039 \u203a stations, \u2715 to exit.', 3.0);
}

function compareStep(delta) {
  if (!compare.active || buildMode || state.mode === 'loading') return;
  showStationAt(PHOTO_SPOTS.indexOf(compare.spot) + delta);
}
```

And the tail of `compareSpot()` becomes one line in both branches
(entry block above unchanged, `web/game.js:2803-2821` verbatim):

```js
  showStationAt(compare.index); // fresh entry: index is next pos; C-repeat: index already advanced
```

Semantics check vs today: fresh entry spot1 (`index` 0→show 0, index
becomes 1 ✓); `C` again → show 1 ✓; exit after station 10 → index
wraps to 0, re-entry shows station 1 (today: `10 % 10` = 0 ✓ same);
Prev from station 1 → `indexOf` 0 − 1 → wrapped pos 9 = station 10 ✓.
Caption and bar status share the one `stamped` computation — they
cannot disagree. Toast is glyph-based (device-neutral); full
device-aware verb copy stays the copy lane's (`SWARM3_20261214_copy.md`).

### 5. JS — bar wiring, keyboard parity, photo-mode hide-list

Wiring next to the pause-btn handler (`web/game.js:4091-4094`):

```js
document.getElementById('cmp-prev').addEventListener('click', () => compareStep(-1));
document.getElementById('cmp-next').addEventListener('click', () => compareStep(1));
// Exit via resumeGame ONLY: it captures compare.origin (F3, :6022) BEFORE
// leaveCompare() clears it (:2774). Calling leaveCompare() here would
// strand title/over origins in play mode.
document.getElementById('cmp-exit').addEventListener('click', () => resumeGame());
```

Keyboard parity — one branch before the plain-`C` handler
(`web/game.js:4015`); arrows deliberately NOT bound (they are ride
inputs `:3986-3989`, and binding them risks latched steer on resume):

```js
  if ((e.key === 'c' || e.key === 'C') && e.shiftKey && compare.active) compareStep(-1);
  else if (e.key === 'c' || e.key === 'C') compareSpot();
```

Parity table after the patch: Next = bar `Next ›` / `C` (existing);
Prev = bar `‹ Prev` / `Shift+C` (new; inactive `Shift+C` falls through
to entry, same as today); Exit = bar `✕` / pause-btn `✕` / `P` / `Esc`
(all → `resumeGame`, existing `:4017-4019` ladder); photo capture =
`F`/📷 (existing). CapsLock `C` has no `shiftKey`, so it advances —
correct.

Photo-mode: append `'body.photo-mode #cmp-bar,'` to the hide-list
string (`web/game.js:4204-4210`). Mandatory, not cosmetic: in photo
mode `#save-shot-btn` sits at `bottom:26px`, h 44 → y 774–818,
centred x ≈143–247 (`:4228-4233`) — squarely inside the bar's band.
With the bar hidden, photo-in-compare keeps today's contract:
caption/bar/pause-`✕` all hidden, 📷 (or `F`/`Esc`) exits photo mode
and the bar returns; a second `Esc` then exits compare via the
existing ladder (`:4016-4019`).

### Explicitly unchanged

F3 origin capture/routing (`:6020-6031`), saved-pose restore,
`startRun` restore-then-respawn order (`:5866-5867`), stamp rule
(`:1309-1314`), spot data/yaw/eye/FOV, camera branch (`:6620-6632`),
minimap, `saveShot`, entry buttons. **Deferred (named, not specced):**
an in-play touch entry button (still `II`→pause→Photo spots from
play) — one extra HUD button, separate slice if the boss wants it.

## Top risks

1. **Exit wired to `leaveCompare()` instead of `resumeGame()` breaks
   F3.** `leaveCompare` clears `origin` (`:2774`); `resumeGame` reads
   it first (`:6022`). A direct call strands title/over entries in
   stealth play. Mitigated by spec §5 comment + Proof steps 3–4 assert
   both origins.
2. **`cmp-mode` class toggled in callers instead of the funnel.**
   If `resumeGame`/`startRun` remove it but `quitToTitle` doesn't (or
   vice versa), pads/hint/bar stick hidden in play. Sole add/remove in
   `compareSpot`/`leaveCompare` only; Proof covers restart + quit exits.
3. **`showStationAt` extraction moves the entry guard into the
   helper.** Advancing would then overwrite `saved` with a station
   pose and exit restores the wrong place. Guard stays in
   `compareSpot` under `if (!compare.active)`; Proof exits after
   Next×3 and asserts the *original* ride pose (dx,dy,dh < 0.01).
4. **Bar omitted from the photo-mode hide-list** → bar and
   `#save-shot-btn` overlap (y 774–818) and the "clean" capture UI is
   dirty. One string append (`:4204-4210`); Proof step 7.
5. **Double `✕` diverges for assistive tech:** two tab stops with the
   same label. Accepted (both funnel identically); labels are
   identical by design so either stop is truthful.
6. **Stations 3 toast graze (inherited from cmpinfo Risk 1):** caption
   bottom ≈205 vs 3-line toast top ≈189 at `top:26%` — transient 3 s
   overlap on station #3 only, both `pointer-events:none`. Proof
   captures at ≥3.5 s post-tap.
7. **`Shift+C` layout variance** (non-US layouts, some mobile
   keyboards): Prev has no keyboard path there, but the bar button
   always works; `C`/`Esc`/`P` parity is unaffected. Declared, not verified.

## Slice order (for the patcher)

1. **S1 — caption + funnel glyph/class:** `index.html:52-56` CSS swap,
   bar CSS/DOM (§1–2, bar still inert-safe: class exists but nothing
   adds it yet — actually add class add/remove in this slice so the
   CSS is live), cmpinfo two-span caption, `II↔✕` swap in funnel.
   Independently shippable; compare behaves as today + readable caption.
2. **S2 — navigation:** `showStationAt`/`compareStep` extraction (§4)
   + bar wiring (§5 first hunk). Prev/Next live on touch.
3. **S3 — parity + photo:** `Shift+C` branch + photo hide-list append.
4. **S4 — proof:** §Proof traverse; fix only what it shows.

Each slice is one revertable diff; `git status` must stay clean
outside `index.html` + `web/game.js` (+ this doc).

## Proof bar (patcher runs; 10-station traverse, phone size)

Method: one server, headless Chromium 390×844 touch, fresh context
(`localStorage` cleared incl. `rsw.photo.v1`), title → **Photo spots**
tap to enter (today's only touch entry). Zero console/page errors
required; HUD error line (`index.html:232-246`) clean throughout.
Screenshot each station ≥3.5 s after the last tap (toast faded).

1. **Traverse:** tap `Next ›` ×9 → stations 2…10 in order; assert per
   station: status text `n / 10 · …` matches caption stamp suffix
   state; `#cmp-info` rect `top ≥114`, `right ≤378`, empty
   intersection with `#pause-btn`/`#tod-btn`/`#photo-btn`;
   `#cmp-bar` rect y 760–812 (±safe-area), x 12–378, empty
   intersection with `#minimap` (bottom ≥740+20 gap) and `#credit`;
   `#pad`/`#hint` computed `display:none`. Then `Next ›` wraps 10→1;
   `‹ Prev` wraps 1→10, again →9. Status `aria-live` announces each change.
2. **Pose safety:** from free skate at a known pose, enter compare,
   Next ×3, exit via bar `✕` → origin `play`: mode `play`, pose
   restored to the *pre-compare* pose (dx,dy,dh < 0.01), `#pause-btn`
   shows `II`/`Pause`, `body.cmp-mode` absent, pads visible.
3. **F3 origins:** enter from title → bar `✕` → title screen open,
   pause-btn hidden, glyph `II` in DOM. Enter from pause panel →
   bar `✕` → lands in play (origin `paused` path, `:6032`). Enter
   from game-over → bar `✕` → over screen reopened.
4. **Top `✕` regression:** exit via pause-btn `✕` behaves identically
   (steps 2–3 spot-checks); restart-from-compare via `R` respawns
   (funnel via `startRun:5866`) with `II` restored and bar gone.
5. **Keyboard parity:** `C` advances, `Shift+C` goes back, `P` exits;
   `F` in compare → bar+caption+pause-btn hidden, `#save-shot-btn`
   alone at bottom, `Esc` restores bar, second `Esc` exits to origin.
6. **Stamp states:** fresh profile → every station `not stamped` in
   both caption line and bar; own-motion ride-in at spot 1 (qa-suite
   method) → `✓ stamped` green in both; survival compare →
   `inspection only` / `inspection`, bar still navigable.
7. **Desktop supporting shot** (1280 px, not acceptance): caption
   shrink-fits, bar spans full width, no overlap with minimap.
8. **Diff hygiene:** only `index.html` + `web/game.js` hunks per
   §Spec; repo test suites green per AGENTS.md. On-device phone
   Safari remains the acceptance if the boss wants it — headless is
   supporting evidence only.

Skipped this lane (by brief): browser captures, any code edit,
landscape/on-device verification, in-play entry button. Risk the
boss must know: the bar hides the touch pads during compare — proved
inert at HEAD (Audit note 1), so nothing working is lost, but
anyone expecting pad-to-exit from older notes will see a behaviour
change (pads gone, `✕` exits instead).

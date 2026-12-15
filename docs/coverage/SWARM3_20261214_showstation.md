# SWARM3 — `showStationAt()` extraction guard spec

Date: 2026-12-14 · Junction `rogersville-world` only · Game HEAD `726782d`
(verified: `git rev-parse --short HEAD` = `726782d`). **Spec only — no
browser, no code edits; all snippets NOT applied.**
Axis: the cmpadvance lane narrowed to one question — under what contract
may `compareSpot()`'s display tail (`web/game.js:2822-2841`) become a
reusable `showStationAt(pos)` helper (for Prev / bar Next) without
breaking today's advance? Parent lanes: `SWARM3_20261214_cmpadvance.md`
(state audit + T1–T11), `SWARM3_20261214_cmpchrome.md` §4–5 (helper +
bar + `Shift+C` as one lump — this doc splits it, see §Slice order).

## Verdict

**PASS at HEAD today; CONDITIONAL GO for the extraction, in S→M→L order.**
Today's advance is safe *solely* because the save block runs only under
`if (!compare.active)` (`web/game.js:2803-2808`): re-pressing `C`
(`:4015`) re-enters `compareSpot()`, skips the save, and only the display
tail re-runs. The extraction preserves that iff three things hold by
construction: (1) the `!compare.active` guard — and the whole entry
block — **stays in `compareSpot()`**; `showStationAt(pos)` mutates
display state only (§Spec contract, forbidden-write list); (2) pos is
normalised with true modulo — bare JS `%` makes Prev from station 1
yield `PHOTO_SPOTS[-1] === undefined` and crash; (3) `Shift+C` is a new
branch *before* plain `C` — at HEAD `Shift+C` advances (`e.key==='C'`,
`:4015`), it is not Prev. **NO-GO:** applying cmpchrome §4/§5 as a single
hunk, or moving the `:2803-2808` block into the helper "for tidiness"
(that one move overwrites `saved`/`origin` on every step — Risk 1).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Display tail | `web/game.js:2822-2841`: pick spot, `active/spot` set, player teleport, FOV snap, caption, toast — the only part safe to extract |
| Entry block | `web/game.js:2799-2821`: refusals, `!active` save, force-paused, screens — stays in `compareSpot()`, never enters the helper |
| Saved pose / F3 origin | `compare.saved` (`:2804`) / `compare.origin` (`:2807`), written on first entry only; `resumeGame()` reads origin *before* `leaveCompare()` clears it (`:6022-6023`) |
| Station pos | 0-based index into `PHOTO_SPOTS` (len 10, `web/photo_spots.js:3-114`); current pos = `PHOTO_SPOTS.indexOf(compare.spot)`, never `spot.n-1` arithmetic |
| Next-index invariant | Outside the helper, `compare.index` = pos the next fresh entry will show; helper sets `index=(pos+1)%len` on an already-normalised pos |
| Prev | Step −1 (new): bar `‹` / `Shift+C` via `compareStep(-1)`; does not exist at HEAD |

## Guard audit (HEAD `726782d`, file:line, grep/read-verified)

| Guard / site | Evidence |
|---|---|
| State init | `const compare = {active:false, index:0, spot:PHOTO_SPOTS[0], saved:null, origin:null}` — `web/game.js:2766` |
| Refusals before any mutation: `loading` return; `buildMode` toast+return | `:2799-2800` |
| **Load-bearing guard:** save pose (fresh object, not a player alias) + origin, first entry only | `:2803-2808` (`saved` `:2804`, `origin` `:2807`) — comment at `:2801-2802` states the intent |
| Force-paused (`play`/`title`/`over`→`paused`, over-screen closed) | `:2809-2816` |
| Pause-btn shown + title/pause screens closed, every entry (idempotent on advance) | `:2817-2821` |
| Advance arithmetic (today): `spot = PHOTO_SPOTS[index % len]; index += 1` (unbounded counter) | `:2822-2823` |
| Display tail mutations: `active`, `spot`, player `x/y/h/v=0`, `camLook.yaw=0`, FOV 75 | `:2824-2832` |
| Caption (stamp suffix read-only: `photoLife.visited.includes(spot.n)`; survival → `inspection only`) + toast | `:2833-2841` (suffix `:2837-2838`) |
| Sole funnel `leaveCompare()`: only `compare.active=false` (`:2773`, grep-verified); clears `origin` (`:2774`), restores pose, nulls `saved` (`:2781`); never touches `index`/`spot` | `:2771-2793` |
| `resumeGame()` captures `cmpOrigin` **before** the funnel, reopens title/over, else `mode='play'` | `:6022-6034` |
| Stamp writes gated `mode==='play' && !survival && !compare.active`, one/frame, persist `rsw.photo.v1` | `:1310` gate; writes `:1314-1334`; save `:1303-1305` |
| Camera while comparing derefs `compare.spot` only (`spot.yaw/x/y`) | `:6620-6626` |
| Build entry excludes compare-pause (`fromPaused` requires `!compare.active`) | `:5165` |
| Keyboard today: `c`/`C` (incl. `Shift+C`, CapsLock) → `compareSpot()`; handler has **no `e.repeat` read anywhere in `game.js`** (grep `web/`: only three.js `.repeat` texture props) | `:4015`; handler `:3994-4030` |
| Touch advance/entry: `[data-cmp]` → `compareSpot()` | `:4064-4066` |
| `showStationAt` / `compareStep` at HEAD | **zero hits** in `web/` (grep-verified) — helper does not exist yet |

## Spec (diff-ready, NOT applied)

### S-slice core — helper signature + `compareSpot()` tail

Extract `:2822-2841` **verbatim** (HEAD caption form, single
`textContent`; the two-span/status caption is L-slice cmpchrome
territory). Only the pick/index lines change: unbounded `index % len`
+ `index += 1` becomes normalised-pos + `index=(pos+1)%len`.

```js
// Display-only: pos may be any integer (any sign/magnitude); normalised here.
// NEVER writes compare.saved/origin, state.mode, screens, or stamp state (contract below).
function showStationAt(pos) {
  const len = PHOTO_SPOTS.length;
  pos = ((pos % len) + len) % len;
  const spot = PHOTO_SPOTS[pos];
  compare.index = (pos + 1) % len;   // next fresh entry continues AFTER this station
  compare.active = true;
  compare.spot = spot;
  player.x = spot.x;
  player.y = spot.y;
  player.h = spot.yaw * Math.PI / 180;
  player.v = 0;
  camLook.yaw = 0;
  camera.fov = 75;
  camera.updateProjectionMatrix();
  const info = document.getElementById('cmp-info');
  if (info) {
    info.textContent = 'Photo spot ' + spot.n + ' \u00b7 ' + spot.name +
      ' \u00b7 yaw ' + spot.yaw + ' \u2014 ' + spot.face + ' \u00b7 ' +
      (state.survival ? 'inspection only'
        : photoLife.visited.includes(spot.n) ? '\u2713 stamped' : 'not stamped \u2014 ride here to stamp');
    info.style.display = 'block';
  }
  toast('Photo spot ' + spot.n + ': ' + spot.face + '. Tap II to leave.', 3.0);
}
```

`compareSpot()` keeps `:2799-2821` **byte-identical** (refusals, the
`!compare.active` save block `:2803-2808`, force-paused, screens) and
its tail `:2822-2841` collapses to one line. Passing the raw counter
works because the helper normalises first (legacy `index=10` → pos 0):

```js
  showStationAt(compare.index); // fresh entry: index is next pos; C-repeat: already advanced
```

### Display-only contract (the patcher diff-checks against this)

| | Writes |
|---|---|
| **Allowed (exhaustive)** | `compare.index`, `compare.active=true`, `compare.spot`, `player.x/y/h`, `player.v=0`, `camLook.yaw=0`, `camera.fov` + `updateProjectionMatrix()`, `#cmp-info` text/display, `toast()` |
| **Forbidden (zero occurrences in helper body)** | `compare.saved`, `compare.origin`, `state.mode`, any screen/`pauseBtn`/`document.body.classList` toggle (incl. cmpchrome's `body.cmp-mode` — entry-only, see §Slice order), `photoLife`/`photoRunVisited` writes, calls to `photoTourStampCheck()`/`savePhotoTour()`/`leaveCompare()`/`resumeGame()`, rig root, `camReady`, `camLook.pitch/zoom` |
| **Preconditions (unchecked by design)** | `PHOTO_SPOTS.length > 0` (10 at HEAD, `photo_spots.js:3-114`; a `len===0` guard would be new behaviour — HEAD crashes identically via `index % 0 = NaN`); caller supplies guards/mode handling (below). Return value: none — callers read `compare.spot` |

Static gate every slice: grep the helper body for the forbidden list —
`saved`/`origin`/`state.mode`/`leaveCompare`/`classList` must be absent
(the `photoLife.visited.includes` *read* at `:2838` is allowed).

### M-slice — `compareStep(delta)` owns the guards the helper lacks

```js
function compareStep(delta) {           // delta ±1 by convention; helper tolerates any int
  if (!compare.active || buildMode || state.mode === 'loading') return;
  showStationAt(PHOTO_SPOTS.indexOf(compare.spot) + delta);
}
```

The helper alone has **no** `loading`/`buildMode` refusal and no mode
handling — by design. `compareStep` is the guard owner for every
non-`compareSpot` caller (bar buttons in L, keyboard Prev in M). Pos
derives from `indexOf(compare.spot)` (reorder-robust), never `spot.n-1`.

### Prev-index math (normalise inside the helper, index = pos+1)

| Case | Bare `%` (crash) | Normalised `((pos%len)+len)%len` → `index=(pos+1)%len` |
|---|---|---|
| Prev at n=1: pos 0 − 1 | JS `-1 % 10 = -1` → `PHOTO_SPOTS[-1] === undefined` → throw at `spot.n` (`:2835`) / `spot.x` (`:2826`), and `compare.spot=undefined` poisons the camera branch per-frame (`:6621-6626`) | pos 9 (n=10), `index=0` |
| Next at n=10: pos 9 + 1 | 0 ✓ | pos 0 (n=1), `index=1` |
| Fresh entry, `index=0` | pos 0 ✓ | pos 0, `index=1` ✓ same |
| Exit after n=10, re-enter | `10 % 10 = 0` ✓ (unbounded counter) | `index=0` → n=1 ✓ same visible result |
| Exit after Prev-to-n=10, re-enter | n/a (no Prev) | `index=0` → n=1 (not n=10 repeat — holds only because `index=pos+1`, never `pos`) |

### M-slice — `Shift+C` ordering + repeat (nested form, one branch)

Replace the single line `if (e.key === 'c' || e.key === 'C') compareSpot();`
(`:4015`) with a nested block. Two ordering traps this form kills:
(a) a flat `else if` *without* the `compare.active` test swallows
inactive `Shift+C` into a no-op `compareStep` and loses entry;
(b) a repeat guard on the Shift branch alone lets a held `Shift+C`
repeat fall through to plain-`C` and *advance*.

```js
  if (e.key === 'c' || e.key === 'C') {
    if (e.repeat) { /* held key: exactly one step per physical press */ }
    else if (e.shiftKey && compare.active) compareStep(-1);
    else compareSpot();   // inactive Shift+C = entry, same visible result as HEAD today
  }
```

| Input | HEAD `726782d` | After M |
|---|---|---|
| `C` / CapsLock `C` (`shiftKey=false`) | advance | advance ✓ |
| `Shift+C` while active | advance | Prev (consumed by branch 2; in `buildMode`/`loading` `compareStep` no-ops silently — never falls through to `compareSpot`'s toast) |
| `Shift+C` while inactive | entry | entry via `compareSpot()` ✓ |
| Held `C` / `Shift+C` | spins advance (no `e.repeat` read) | **exactly one step** — intentional M change, desktop-only; touch taps unaffected. Self-contained: do not depend on the separate buildkeysfix global-guard lane landing first (if it lands later, this guard is redundant-but-harmless) |

Arrows stay unbound (ride inputs `:3986-3989`); bar Prev (L) is the
always-works path — keyboard parity is best-effort on non-US layouts.

## Top 5 risks

1. **Guard migration (load-bearing):** moving `:2803-2808` into the
   helper makes every Prev/Next overwrite `saved` with the current
   station pose and `origin` with `'paused'` — exit strands the player
   at the last station *and* title/over entries stealth-resume into
   play (`:6032`). Diff-check: helper body contains zero
   `saved`/`origin` writes (§Spec static gate).
2. **Negative-modulo Prev crash at pos 0:** bare `%` → `undefined` spot;
   the throw lands after `compare.spot` is poisoned, so `updateCamera`
   (`:6621-6626`) throws every frame until exit. Normalisation must be
   *inside* the helper (single site), and T1/T4 must exercise 1→10.
3. **Direct-call guard bypass:** the helper has no refusals by design;
   any future caller besides `compareSpot()`/`compareStep()` that calls
   it during `loading`/`buildMode` teleports inside build with a
   corrupted save. `compareStep` is the only sanctioned step entry.
4. **`Shift+C` fallthroughs:** flat else-if without `compare.active`
   swallows inactive entry; repeat guard on one branch only turns held
   `Shift+C` into advance. The nested form above is the spec — do not
   "simplify" it into two flat branches without re-proving T11.
5. **Off-by-one `index=pos`:** repeats the exited station on re-entry
   (invisible within one session; only T6/T7 catch it). Equally, pos
   from `spot.n-1` instead of `indexOf(compare.spot)` silently breaks
   if `web/photo_spots.js` order ever changes.

## Slice order vs cmpchrome

cmpchrome §4–5 bundles helper + step + keyboard + bar/caption/class in
one lump. **Split it; do not apply verbatim.** This doc owns the JS
core; cmpchrome keeps DOM/CSS/caption/bar furniture.

| Slice | Contents | Depends on |
|---|---|---|
| **S** | `showStationAt()` verbatim extraction (above) + one-line `compareSpot()` tail. No Prev, no bar, no `Shift+C`. Behaviour-identical to HEAD | — |
| **M** | `compareStep(delta)` + nested `Shift+C`/repeat block at `:4015`. No DOM | S |
| **L** | cmpchrome remainder: bar DOM/CSS, two-span caption + `#cmp-status` sharing one `stamped` read *inside the helper*, `body.cmp-mode` add in `compareSpot()` entry block / remove **only** in `leaveCompare()` (never in helper), bar wiring (`‹/›`→`compareStep`, `✕`→`resumeGame()` only), photo-mode hide-list append | M |

L is the risk window: its caption edit touches the helper body — re-run
the forbidden-write static gate at L, not just S/M. Diff hygiene all
slices: `web/game.js` (+ `index.html` in L) only; F3 capture order
(`:6022-6023`), stamp gate (`:1310`), `startRun` restore-then-respawn
order unchanged.

## Proof bar (T1–T11 adapted; patcher runs, phone 390×844 headless Chromium)

Method: fresh context (`localStorage` cleared incl. `rsw.photo.v1`),
zero console/page errors, HUD error line clean. Pose asserts dx,dy,dh
< 0.01 vs the **pre-compare** pose. Screenshot each station ≥3.5 s after
the last tap. Static gate (§Spec forbidden-write grep) passes per slice
*before* any traverse. S proves the C-only subset (T1/T2/T6 C-steps);
M adds Prev rows; L adds bar/caption rows. Fail any row → slice stops.

| # | Entry | Sequence | Exit | Must hold |
|---|---|---|---|---|
| T1 | title (`index.html:159` / `[data-cmp]`) | Next ×9 → n=2…10; Next → wraps n=1; Prev → wraps n=10 (pos0 crash check); Prev → n=9 | bar ✕ (L) / II → title reopens, pause-btn hidden | I2/I3: F3 return after 11 steps; pose = pre-compare title pose; caption n matches status (L) |
| T2 | play (`C` key) known pose | `C`×3, `Shift+C`×1 | `P` → play | I1: pose restored exactly; sequence +1+1+1−1 lands back |
| T3 | paused (pause panel `[data-cmp]`) | Next ×2 | II ✕ → play | origin `'paused'` default branch (`:6032`); screens closed |
| T4 | over (finish a run) | Prev ×1 (wrap if at n=1) | `Esc`/✕ → over reopens | I2 over-origin; no stealth play |
| T5 | play | Next ×3 | `R` restart → respawn, not station pose | funnel restore-then-`placePlayer` intact |
| T6 | any | exit after n=10, re-enter | — | I3: fresh entry shows n=1 (not n=10 repeat, not n=2 skip) |
| T7 | any | exit after Prev-to-n=10, re-enter | — | I3: fresh entry shows n=1 (`index` normalised 0) |
| T8 | loading / buildMode | attempt `C`, `Shift+C`, bar steps if reachable | — | Refused/no-op, zero state change (pose/`origin`/`index` untouched); inactive `Shift+C` in build hits `compareSpot` refusal, never enters |
| T9 | fresh profile | traverse all 10 → all `not stamped`; ride-in stamp at n=1 (own-motion) → re-enter → `✓ stamped` in caption **and** status (L) | — | I6: advance/step never stamps; suffix read-only |
| T10 | survival | traverse + Prev wrap | exit → play (survival) | suffix `inspection only`; `rsw.photo.v1` byte-unchanged |
| T11 | desktop keyboard | `C` advance, `Shift+C` Prev, CapsLock `C` advances, inactive `Shift+C` = entry, **held `C` and held `Shift+C` = exactly one step each** | `Esc`×2 (photo-mode first if on) → origin | Parity per §M table; held-key = intentional M change vs HEAD spin |

Skipped this lane (by brief): browser captures, any code edit,
on-device verification. Risk the boss must know: at HEAD the helper
does not exist — this spec pins the contract that makes the extraction
safe; verdict becomes unconditional PASS only when the S diff passes
the forbidden-write grep and T1–T11 pass per slice.

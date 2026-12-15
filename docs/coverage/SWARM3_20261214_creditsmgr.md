# SWARM3 2026-12-14 — credits overlay manager: Esc + focus behavior spec (lane S)

Scope: junction `rogersville-world` only. Game HEAD `726782d` (verified:
`git rev-parse --short HEAD` → `726782d boss batch2a …`). CLOUD/LIGHT:
no browser, no code edits — every snippet below is **not applied**.
Inputs: `SWARM3_20261214_buildkeys.md` G4 (credits has no Esc rung,
`:110`) and `SWARM3_20261214_buildkeysfix.md` §3-C rung 1 (credits
first, direct `.open` class read/write from `game.js`). This doc owns
the credits side buildkeysfix deferred: who opens/closes it, where
focus goes, and whether the generated content on screen is accurate.
Apply by symbol, never by line number (buildkeysfix §4-risk 1).

## Verdict

**SPEC READY — one small S slice (`index.html` inline module +
~3 lines in `web/game.js`), but content FAIL.**
Today credits is reachable and readable (3 openers, 9 used sources
rendered) yet unmanaged: Esc/P act **underneath** it
(`web/game.js:4016–4020` has no credits rung; the only close path is
the Close button, `index.html:282–283`), focus is never moved or
restored (zero `.focus(`/`activeElement`/`tabindex`/`:focus-visible`
in either file — grep-verified at `726782d`), and `Enter` on the
title screen starts a run *under* an open credits overlay
(`:4026–4029`, unguarded vs credits). Generation is mechanically in
sync — `CREDITS.md` + `web/credits.js` match `data/sources.json`
(17/17 titles, `used` flags identical, checked by script) — but the
*content* is stale: `hard_rules[0]` still bans even viewing Google
Street View (`data/sources.json:6`), superseded by the owner decision
2026-12-13 in `AGENTS.md` (view locally reference-only, never ship).
Regenerating reproduces the stale text faithfully; the fix is a
boss-owned `sources.json` edit, not a code slice (§4).

## Glossary (6)

1. **Credits overlay** — `#credits`, a `.overlay` div (`index.html:220`)
   holding the generated Sources/Rules lists (`:225,227`) + one Close
   button (`:228`). Distinct from `#credit`, the 10px footer line
   (`:147`) that hosts one opener.
2. **Invoker** — the button that opened credits: `#credits-btn`
   (footer, play/build), `#credits-btn-title` (title), or
   `#credits-btn-pause` (pause). Focus must return here on close.
3. **Beneath stack** — the modes credits can sit on top of: title,
   paused, play, build, photo (hidden, §2), compare. Closing credits
   must leave the beneath mode untouched.
4. **Consumed press** — an Esc/P press eaten by the credits rung: it
   closes credits and does nothing else that press (buildkeysfix
   §3-C semantics, preserved here).
5. **Used filter** — the screen shows only `used:true` rows
   (`index.html:262`); `CREDITS.md` lists all rows
   (`scripts/generate_credits.py:44`). 9 of 17 shown today.
6. **Focus residue** — focus left on an activated button so a later
   Space/Enter re-fires it (buildkeysfix glossary 5). For credits:
   Close keeps focus after being clicked/tapped; palette-style
   `keyup` Space has no `preventDefault` guard (`web/game.js:4031`).

## 1. Credits-path audit (HEAD `726782d`, verified)

### Structure — one overlay, three openers, one close

| Element | file:line | Fact |
|---|---|---|
| Overlay + panel | `index.html:73–78, 220–230` | `.overlay{display:none}` / `.overlay.open{display:flex}`, `z-index:8`, `inset:0`. Panel `max-height:calc(100dvh−32px);overflow:auto` (`:80–85`). No `role`/`aria-modal`/`aria-label`/`id` on the `h1`. |
| Footer opener | `index.html:147, 49–51` | `#credits-btn` inside `#credit` (10px line, button hit-area ≥44px via padding/margin). Reachable in play/build only — title/over/pause overlays (`z:8`, earlier DOM) cover it; `body.photo-mode` hides `#credit` (`game.js:4205`). |
| Title opener | `index.html:160` | Row with Photo spots (`:158–161`). |
| Pause opener | `index.html:201` | Full-width row under the extras row. No opener on `#over` (`:206–218`), none in compare. |
| List render | `index.html:256–276` | Inline module imports `{CREDITS, HARD_RULES}` from `./web/credits.js`; skips `!c.used` (`:262`); `strong.title + span.lic` per row (`:263–270`); rules verbatim (`:272–276`). Runs once at load — regen needs a reload, never live-updates. |
| Open wiring | `index.html:277–281` | Loop over the 3 ids: `click → credits.classList.add('open')`. No invoker recorded, no focus move, no scroll reset. |
| Close wiring | `index.html:282–283` | `#credits-close` click → `classList.remove('open')`. **The only close path in the app.** No backdrop click (no listener on the overlay div), no Esc, no `game.js` handle. |
| `game.js` refs | `web/game.js:4205, 4208` | Only `photoStyle` hiding `#credit`/`#credits` under `body.photo-mode`. Zero credits open/close/state code (grep). |

Stacking: all four overlays share `.overlay` (`z:8`); DOM order
title (`:149`) < pause (`:166`) < over (`:206`) < credits (`:220`)
means open credits always paints above title/pause/over. Palette is
`z:7` (`game.js:5029`), `#use-btn` `z:7` (`index.html:118`) — both
under open credits. Close button is 46px (`:91–92`) ✓ touch target.

### Esc/P today, per beneath mode (the bug, row by row)

Listener: `web/game.js:3994–4030`; Esc block `:4016–4020`:
Esc+photo exits photo; else Esc/P → `pauseGame()` if `play`,
`resumeGame()` if `paused`, else nothing. No `e.repeat` guard.

| Beneath | Esc today | file:line | Harm |
|---|---|---|---|
| Title (`#credits-btn-title`) | No-op (`mode==='title'` hits neither branch) | `:4017–4019` | Dead key; only Close works. Harmless but undiscoverable. |
| Paused (`#credits-btn-pause`) | **`resumeGame()` underneath** — pause panel closes behind still-open credits; game resumes under the overlay | `:4019, 6017–6035` | Worst case: player is suddenly playing with credits covering the screen. |
| Play (footer) | **`pauseGame()` underneath** — `clearTransientOverlays` (`:5998–6003`) runs, credits stays open over the new pause panel | `:4018, 6005–6015` | Stack inversion: credits-over-pause nobody asked for; next Esc resumes underneath again. |
| Build (footer) | `pauseGame()` → exits build underneath (`:6001`), ends paused under credits | `:4018, 6005–6006` | Esc-in-build pauses (buildkeysfix rung 3 changes this to clean exit — credits rung must still win first). |
| Photo (footer, then F) | Credits **invisible**: `body.photo-mode #credits{display:none!important}` (`:4208`) beats `.open` | `:4202–4213, 5350–5353` | `.open` persists hidden; first Esc exits photo (`:4016`) and credits pops back visible over play. F is unguarded vs credits (`togglePhotoMode:5351` refuses only in build). |
| Compare (no opener; footer reachable — no overlay open in compare, `pauseScreen`/`titleScreen` removed `:2820–2821`) | `resumeGame()` underneath → `leaveCompare()` + origin routing (`:6022–6030`) under credits | `:4019, 2798–2842` | Pose/screen restore happens behind the modal. |
| Over | Unreachable (no opener; footer covered by `#over`) | `index.html:206–218` | n/a today; ladder rung 1 still covers it if an opener is ever added. |

`P` = Esc in every row except photo (P-in-photo pauses via
`pauseGame`, buildkeysfix §1). Holding Esc machine-guns these
underneath toggles (no `e.repeat` check anywhere — buildkeysfix
Fix A). **None of this is fixed at HEAD.**

Two more underneath leaks the Esc ladder alone does not close:

- **`Enter` under title-credits starts a run.** `:4026–4029` fires on
  `mode==='title'|'over'` regardless of credits. If focus sits on
  Close (or body), Enter both clicks Close (native) *and* runs
  `startRun` — credits closes over a just-started run, or stays open
  over loading→play. Same shape on `#over` if credits ever opens there.
- **`R` under pause-credits restarts.** `:4021–4025` accepts
  `paused`; credits-over-pause + R = `startRun` underneath.

### Focus today

Grep-verified zero: `.focus(`, `activeElement`, `.blur(`, `tabindex`,
`:focus-visible`, author `outline`, `role="dialog"`/`aria-modal` in
`web/game.js` + `index.html`. Consequences for credits specifically:

- Open (tap/click/keyboard-activating the invoker): focus stays on
  the invoker, now **behind** the `z:8` overlay. Tab walks the
  beneath panel (title/pause buttons) while credits is modal — Tab
  from the invoker can land on Resume/Begin invisibly.
- Close via Close button: Close had focus (click) → overlay becomes
  `display:none` → focus drops to `body`. Invoker never refocused.
  Subsequent Space is a fresh ollie press (fine), but keyboard/SR
  users lose their place every credits visit.
- Reopen: panel `scrollTop` persists (DOM retained; lists never
  rebuilt) — a player who scrolled to Rules reopens mid-list.
- Screen reader: no dialog semantics/announcement on open; the
  `h1` "Sources" (`index.html:222`) is the only heading cue.

### Generated-content accuracy (mechanically synced, semantically stale)

Verified by script against HEAD files:

- **Sync PASS.** `data/sources.json`: 17 sources, `updated:2026-12-12`
  (`:3`). All 17 titles present in both `CREDITS.md` and
  `web/credits.js`; `used` flags identical JSON↔JS (9 true / 8 false,
  in order). Generator: `scripts/generate_credits.py:28–78` writes
  MD (all rows, `:44–51`) + JS (flag carried, `:56–67`).
  `python scripts/generate_credits.py` + `git diff --exit-code` is
  the drift check — **no test guards it**: `tests/test_world_data.py:18,52`
  only parses `sources.json` and checks source ids. CI town-data
  regen commits credits back (ci lane, `SWARM3_20261214_ci.md:58`),
  so shipped drift is unlikely; local drift is undetected.
- **Screen (9 shown):** USGS 3DEP lidar, OpenStreetMap, US Census
  TIGERweb, Kenney City Kit Suburban + Car Kit, Quaternius Ultimate
  Nature, three.js r169, build-time Arial font, Kenney City Kit
  Suburban (a/b/c), Quaternius Simple Nature Tree2.
- **Stale hard rule (player-facing).** `sources.json:6` =
  `credits.js:109` = `CREDITS.md:12`: *"No Google Maps, Street View
  or Earth, in any form: no screenshots, downloads, tracing, … or
  'just checking'."* `AGENTS.md` (owner decision 2026-12-13) now
  permits local Street View **viewing** reference-only, banning only
  shipped imagery. The screen overstates the ban; a player reading
  Rules gets the pre-2026-12-13 policy. Regen cannot fix this —
  `hard_rules` is authored data (`generate_credits.py:42,73` copies
  verbatim). The generated MD intro (`generate_credits.py:35–37` →
  `CREDITS.md:6–8`, *"No Google … imagery is used anywhere in this
  repository"*) is true for shipped assets but now inaccurate
  repo-wide (gitignored audit thumbnails + history are documented
  exceptions in `AGENTS.md`).
- **`used:false` underclaims vs prose.** Author's own photos
  (`sources.json:21`): hidden on screen, yet the title panel tells
  the player the town is "OSM, USGS lidar, Census and the local's
  photos" (`index.html:162`) and MD intro credits "the author's own
  photographs" (`CREDITS.md:6–7`). NAIP (`:50`) likewise hidden
  while `AGENTS.md` lists it as an allowed source and its own
  `terms` field describes measurement use (`:48`). Public-domain /
  own-work licences → no legal exposure, pure accuracy. The
  `used` semantics are ambiguous (in-shipped-textures vs
  informed-the-build); boss must define before flipping any flag.
- **Near-duplicate rows.** Kenney ×2 (`sources.json:102,158`) and
  Quaternius ×2 (`:111,167`) all `used:true` (or default-true —
  rows without a `used` field default true in generator `:64` and
  screen `index.html:262` reads the JS flag). Screen lists both
  variants back-to-back-ish. Not wrong; noisy. Dedup/merge is a
  `sources.json` edit, then regen.
- **`updated` field stale.** `2026-12-12` (`:3`) vs rows fetched
  2026-12-14 (`:163,172`) → `CREDITS.md:139` footer predates its own
  contents. Generator copies the field verbatim (`:52`) — bump it in
  the same boss edit as the hard-rule fix.
- Footer line (`index.html:147`) hardcodes "map data © OpenStreetMap
  contributors (ODbL) · USGS lidar · Census" — consistent with the
  shown set today; it is hand-written HTML, **not** generated, and
  will drift silently if the used set changes. Note, don't
  generate-from-js in S.

## 2. Spec (snippets NOT applied)

Design principles: (a) credits is a **non-pausing modal layer** —
opening it never changes `state.mode`, `buildMode`, `photoMode`, or
compare state (matches today's beneath-stack behavior and
buildkeysfix §3-C rung-1 semantics); (b) **one close path** — every
close (button, Esc, P) goes through a single `closeCredits()` that
also restores focus, so a future path cannot skip restore;
(c) focus lands on the panel's only focusable element, Close.

### C1 — Centralize open/close in the inline module (symbol: `index.html` credits wiring `:277–283`)

Replace the loop + lone close listener with invoker-recording
functions, and expose them for `game.js`:

```js
  const credits = document.getElementById('credits');
  const creditsPanel = credits.querySelector('.panel');
  const creditsClose = document.getElementById('credits-close');
  let creditsInvoker = null;
  function openCredits(b) {
    creditsInvoker = b || null;
    creditsPanel.scrollTop = 0;
    credits.classList.add('open');
    creditsClose.focus({ preventScroll: true });
  }
  function closeCredits() {
    if (!credits.classList.contains('open')) return;
    credits.classList.remove('open');
    const t = creditsInvoker; creditsInvoker = null;
    if (t && t.isConnected) t.focus({ preventScroll: true });
  }
  for (const id of ['credits-btn', 'credits-btn-title', 'credits-btn-pause']) {
    const b = document.getElementById(id);
    if (b) b.addEventListener('click', () => openCredits(b));
  }
  creditsClose.addEventListener('click', closeCredits);
  window.__rswCredits = { open: openCredits, close: closeCredits,
    isOpen: () => credits.classList.contains('open') };
```

Why `window.__rswCredits` and not a `game.js` import: the inline
module (`index.html:256`) and `web/game.js` (`:285`) are separate
modules with no shared import edge today; `window.__rsw` is the
established probe/global pattern (`game.js:271`). The inline module
loads first (earlier deferred module), so the handle exists before
any keydown can fire. This **supersedes buildkeysfix §3-C rung 1's
direct `classList.remove`** — same consumed-press semantics, plus
focus restore, which the direct write cannot do. If buildkeysfix
lands first, C1 replaces its two rung lines; if C1 lands first,
buildkeysfix's rung is written against `__rswCredits` directly (§3).

`focus({preventScroll:true})` on open: touch-tap open must not jump
the page/panel (buildkeysfix §4-risk 7, same hedge). Close focus
was already on Close in the click path; in the Esc path Close may
not have focus — `closeCredits` deliberately does **not** blur it
first: removing `.open` hides it and removing focus is automatic;
restoring to the invoker then sets the final target. Order matters:
remove class first, then focus invoker (focusing into a
still-`display:flex` panel then hiding it would drop focus to body
and race).

Invoker validity: `t.isConnected` is the only guard needed in S.
Hidden-invoker cases (photo edge below) make `focus()` a harmless
no-op falling back to `body` — do **not** add visibility heuristics;
`offsetParent` is `null` for fixed-position ancestors in some
engines and would false-negative the footer button.

### C2 — Esc/P rung 1 calls the manager (symbol: `keydown` Escape block, `web/game.js:4016–4020`)

```js
  if (e.key === 'Escape' || e.key === 'p' || e.key === 'P') {
    if (window.__rswCredits && window.__rswCredits.isOpen()) window.__rswCredits.close();
    else if (e.key === 'Escape' && photoMode) setPhotoMode(false);
    else if (e.key === 'Escape' && buildMode) exitBuildMode();
    else if (e.key === 'Escape' && compare.active) resumeGame();
    else if (state.mode === 'play') pauseGame();
    else if (state.mode === 'paused') resumeGame();
  }
```

Semantics preserved
from buildkeysfix §3-C: the press is consumed whichever key;
credits-over-pause Esc closes credits and **stays paused**;
credits-over-build Esc closes credits and **stays building**;
credits-over-title Esc closes credits and stays on title (today's
dead key becomes useful). P divergence from buildkeysfix (P pauses
in build/photo, Esc unwinds) is unchanged below rung 1.

Placement precondition: buildkeysfix Fix A (`if (e.repeat) return;`
after the `KEYS` line, `:3995`) must land in the same patch — without
it, held Esc closes credits then machine-guns the next rungs under
the repeat stream. C2 without Fix A is a half-fix; land together.

### C3 — Gate Enter-start (and R) while credits is open (symbols: `:4021–4029`)

```js
  const creditsOpen = !!(window.__rswCredits && window.__rswCredits.isOpen());
  if ((e.key === 'r' || e.key === 'R') && !creditsOpen) { …existing… }
  if (e.key === 'Enter' && !creditsOpen && (state.mode === 'title' || state.mode === 'over')) { …existing… }
```

Enter is **mandatory**: with C1 focusing Close on open, an Enter
press natively clicks Close (keydown activation) *and* would
`startRun` — double action. C3 makes Enter-under-credits = Close
only. R is the same class (restart underneath a modal); one-word
guard, recommend including, boss may veto to keep the diff to
Enter-only. Note the `keyup` Space residue: Space on focused Close
clicks it on keyup (`:4031` only clears `KEYS`); after close, focus
is on the invoker — a *second* Space press would re-click the
invoker (reopen credits from pause/title). That is native button
behavior, not residue: focus restore makes Space-after-close
reopen-from-same-button, which is predictable. The dangerous
variant (Space re-firing Close after close) cannot happen because
Close is hidden unfocused. No keyup change in this slice.

### C4 — Dialog semantics + Tab containment (symbols: `#credits` div `:220`; `keydown` handler)

```html
<div id="credits" class="overlay" role="dialog" aria-modal="true" aria-label="Sources and licences">
```

One attribute line, beside the existing class. `aria-label` (not
`aria-labelledby`): the `h1` has no `id`; adding one is fine but is
extra churn for zero SR gain over the label.

Tab containment, one branch at the top of the credits check in the
`keydown` handler (before the Esc block):

```js
  if (e.key === 'Tab' && window.__rswCredits && window.__rswCredits.isOpen()) {
    e.preventDefault();
    document.getElementById('credits-close').focus({ preventScroll: true });
  }
```

Honest-modal minimum: with exactly one focusable element, trapping
Tab = keep focus on Close. Without it, `aria-modal="true"` lies
(focus escapes to Resume/Begin behind the overlay, §1). With it,
no full trap machinery, no `inert` on beneath panels (L slice,
buildkeysfix §3 out-of-scope list). Shift+Tab behaves identically —
correct for a one-button dialog.

Explicitly **not** in C4: backdrop-click close. The panel nearly
fills a 390px phone (`index.html:75–85` padding math); a backdrop
tap target is a ~16px strip — accidental-close bait, and phone
players already mis-tap there aiming. Revisit only with the L
focus-system slice.

### C5 — Photo-hidden edge comes free (no new code)

Under `body.photo-mode`, `#credits` is `display:none!important`
(`game.js:4208`) but `.open` persists. With C1/C2: credits opened
from the footer, then F enters photo (footer `#credit` also hidden,
`:4205`, so the opener cannot be double-tapped — only the
open-then-F path exists). First Esc: `isOpen()` is true
(class-based, display-independent) → `closeCredits()` removes
`.open`, focus restore hits the hidden footer button → no-op →
`body`. **Second Esc exits photo** — same two-press unwind
buildkeysfix §4-risk 3 already asserts (K3 row). Spec keeps it:
predictable ladder, asserted in proof CR4, not "fixed" by making
`togglePhotoMode` refuse under credits (that would change F
behavior boss didn't ask for; one-line veto available).

### C6 — Content fix is a data edit, not this slice (boss-owned)

Separate, optional, landable any time before/after C1–C5:

1. Edit `data/sources.json`: rewrite `hard_rules[0]` to the
   2026-12-13 policy (viewing allowed reference-only; no Google
   imagery shipped/committed) — exact wording is the boss's, this
   spec does not author policy text. Bump `updated` (`:3`).
2. Decide `used` semantics for `user_photos` (`:21`) and `naip`
   (`:50`); flip flags only if the semantics say the screen should
   claim them.
3. Optionally merge the duplicate Kenney/Quaternius rows.
4. Run `python scripts/generate_credits.py`; commit
   `data/sources.json` + `CREDITS.md` + `web/credits.js` together.
   Never hand-edit the two generated files (`AGENTS.md`).

C1–C5 must not touch `hard_rules` strings or `used` flags — the
Esc/focus slice stays reviewable as behavior-only.

### Out of scope (recorded)

Pausing the run while credits is open over play (§4-risk 2);
backdrop close; removing the footer line's hardcoded attribution
(`index.html:147`); generating the footer from `credits.js`;
live-reloading credits content without page reload; pause-on-open
from title (title is already inert — `state.mode==='title'`
freezes updates via the `mode!=='play'` gate at `game.js:6185`).

## 3. Slice order vs buildkeysfix

buildkeysfix lands as **S-K1** (repeat guard, ride suppression, Esc
ladder, keyup Space — all inside the `keydown`/`keyup` symbols) then
**S-K2** (palette aria writes + E1 `:focus-visible` CSS + E2/E3
focus). Creditsmgr C1–C5 is a sibling slice with exactly two touch
points on S-K1 and one on S-K2:

- **With S-K1 (same patch, one review):** Fix A repeat guard, the
  Esc block (C2 replaces buildkeysfix rung 1's 2 lines), C3 Enter/R
  guards (adjacent lines `:4021–4029`), C4 Tab branch. All inside
  the one `keydown` listener — splitting them would mean touching
  the same hunk twice.
- **With or before S-K2:** C1 (`index.html` inline module) and the
  `role="dialog"` attribute line. Independent of palette code;
  order vs S-K2 is free. C4's Tab branch depends only on C1's
  `isOpen`, not on `:focus-visible`. E1's one CSS rule
  (`button:focus-visible`, buildkeysfix §3-E1, after `button.on`
  `index.html:72`) automatically styles `#credits-close` — do not
  add a credits-specific focus rule.
- **Any time after, boss-owned:** C6 content regen.

If S-K1 has already landed with the direct-classList rung when C1 is
applied, the C1+C2 delta is: inline module refactor + swap 2 lines
in the rung to `__rswCredits.close()` + focus restore appears.
Grep-proof converges either way (§5). **Do not land C2 before Fix A**
(held-Esc rung-skipping, §2-C2).

Deferred after S: **L** (shared with buildkeysfix L) — beneath-panel
`inert`, focus return on title/pause/over open (§title doc),
backdrop close, `--accent` dialog styling. Credits paid its L dues
early only via the 1-branch Tab containment (C4).

## 4. Top risks

1. **Enter/R underneath (§1) — the sharpest hole today.**
   `startRun` under an open modal looks like a hang/crash to the
   player ("credits ate my run"). C3 closes Enter (mandatory) and R
   (recommended). Without C3, C1 makes it *more* likely: focusing
   Close guarantees Enter reaches both the button and `:4026`.
   K-proof CR3 asserts neither fires while credits is open.
2. **Credits over play does not pause.** Footer opener in play
   leaves `state.mode==='play'`: the 2:00 clock, survival night
   arrival (`exitBuildMode` at `day01` crossing, `game.js:6495`),
   and enemy ticks all continue behind the reading panel; a timed
   run can `finishRun` (`:6057`) underneath, opening `#over` behind
   credits. Pre-existing behavior, preserved deliberately (C-spec
   principle (a)) — but it is the next bug a player will report.
   Fixing it (pause-on-open from play, resume-on-close only if we
   paused) is a boss decision bundled with the overlays/freeze
   lane, **not** smuggled into this slice. Owner must know.
3. **Two scripts, one class.** `index.html` inline module and
   `game.js` both touch `.open` after C2 (open in C1, close via
   `__rswCredits`). Drift risk: a future `game.js` edit reintroduces
   a direct `classList.remove('open')` and silently drops focus
   restore. Guard: grep proof (§5) requires exactly 2 class-write
   sites (add in `openCredits`, remove in `closeCredits`); any new
   site fails review. `window.__rswCredits` unset (inline module
   failed to load — e.g. `credits.js` 404) → C2/C3/C4 guards all
   no-op and Esc falls through to today's underneath behavior:
   degraded, never worse. The page already surfaces module-load
   failure via the HUD error handler (`index.html:232–247`).
4. **Photo-hidden focus restore.** Credits-under-photo close
   targets the hidden footer button (C5): `focus()` no-ops, focus
   lands on `body`, next Esc exits photo. Acceptable and asserted
   (CR4) — but a keyboard player in photo mode loses focus place
   once. Do not "fix" with visibility checks (§2-C1 rationale).
5. **Tab containment vs BT-keyboard expectations.** C4 makes Tab a
   no-op-with-refocus inside credits. On a one-button dialog that
   is correct, but a player Tabbing *expecting* to reach the
   beneath Resume button will feel stuck — Esc/Close is one press
   away and the SR announces the dialog label (C4). If device
   testing shows confusion, drop `aria-modal` + C4 together
   (semantics and trap must stay paired) rather than keeping the
   dishonest attribute.
6. **Stale policy on screen ships until C6.** C1–C5 improve
   navigation to content that currently misstates the Google
   policy (§1). Functionally out of scope, reputationally real:
   the credits screen is the one place a player/auditor reads the
   rules. Boss may want C6 sequenced *before* C1 lands so the
   improved path leads to current text. Either order is safe;
   the coupling is editorial, not technical.
7. **Anchor drift.** HEAD moved once during buildkeysfix's audit
   (93fc92e→726782d) and `game.js` lines after the handler shifted.
   Apply C2–C4 by grepping `addEventListener('keydown'`,
   `e.key === 'Escape'`, `state.mode === 'title'`; C1 by
   `credits-btn` / `credits-close` in `index.html`. The inline
   module has no other writers expected.

## 5. Proof bar

Static (grey lane, no browser): grep shows exactly one
`window.__rswCredits` assignment (inline module); `classList.add('open')`
/ `remove('open')` on `#credits` at exactly 2 sites (C1 functions);
Esc block order credits → photo → build → compare → pause with
rung 1 calling `__rswCredits.close()`; `!creditsOpen` (or equivalent)
on both `:4021` R and `:4026` Enter branches; one `Tab` branch
guarded by credits-open; `role="dialog"` + `aria-modal` on
`#credits`; `.focus(` at exactly 3 sites (open, close-restore, Tab
branch) — plus buildkeysfix's 2 palette sites if S-K2 has landed
(5 total, no more). `python -m pytest tests -q` green. If C6 lands:
`python scripts/generate_credits.py` + `git diff --exit-code --
CREDITS.md web/credits.js` clean, and screen row count == `used:true`
count in `data/sources.json`.

Dynamic (implementing lane, probe + phone 390×844):

- **CR1 open/restore from each origin:** title → Credits →
  `activeElement === #credits-close`, panel `scrollTop===0`;
  Esc → credits gone, title panel visible, `activeElement ===
  #credits-btn-title`. Repeat from pause (`#credits-btn-pause`,
  still paused after) and from footer in play (`#credits-btn`,
  still `mode==='play'`, clock was running — risk 2 asserted).
- **CR2 consumed press:** credits-over-pause Esc → credits closed,
  **still paused** (panel open, no resume sound/state change);
  second Esc resumes. Credits-over-build Esc → closed, still
  `buildMode`; second Esc exits build (buildkeysfix rung 3).
  Credits-over-title Esc → closed, title unchanged. `P` mirrors
  Esc on rung 1 in all three.
- **CR3 no underneath leaks:** credits-over-title + Enter → credits
  closes (native Close activation), **no run started**
  (`state.mode` still `title`). Credits-over-pause + R → no
  restart (score/state unchanged), credits still open. Credits +
  Space on Close → closes once; Space again → invoker re-activated
  (native), nothing else fires.
- **CR4 photo edge:** footer-Credits → F photo → credits invisible,
  `.open` present → Esc #1 removes `.open`, still photo; Esc #2
  exits photo to play; Esc #3 pauses. No press reaches pause early.
- **CR5 Tab containment:** credits open + Tab ×3 (and Shift+Tab) →
  focus stays on `#credits-close` each time, ring visible when
  S-K2's `:focus-visible` rule is in; Esc exits the trap.
- **CR6 repeat + phone:** hold Esc 2s over pause-credits → credits
  closes once, still paused (no skip to resume). Tap-open on phone
  → panel does not scroll page (`preventScroll`), Close ≥46px
  reachable one-handed, reopen after scrolling to Rules → back at
  Sources top. No console errors at 390×844.

Regression: buildkeysfix K1–K6 rows unaffected except K3/K4
credits rows (which this spec strengthens: restore target asserted).
Touch pad, palette tap-place timings byte-unchanged (no pointer
code touched). Title/pause openers still work with `game.js` probe
(`__rsw` untouched).

*Skipped/not checked (light pass): no browser/phone run; screen
wording asserted from source, row counts from script over HEAD
files; `web/base.js` keyboard surface not audited (no credits refs
there per grep of `web/`); iOS Safari `focus({preventScroll})` and
BT-keyboard Tab behavior asserted from the single-button structure,
not device-tested. Risk the owner must know: credits over play
still runs the world underneath (risk 2) — this slice makes the
overlay escapable and focus-correct, it does not pause the game;
and the on-screen rules text stays stale until boss runs the C6
data edit + regen.*

# SWARM3 buildstyle — buildStyle EXTENSION (Phase A) implementation spec (2026-12-14, HEAD `33ca7a0`)

Scope: junction `rogersville-world` only; verified this pass (`git log` HEAD
was `52dbde2` with boss batch4 in `git diff web/game.js` at audit time;
batch4 landed as `33ca7a0` mid-pass — file content/line numbers re-verified
identical post-commit).
Static grep/read of `index.html`, `web/game.js`, `web/survival_hud.js`.
Cloud/light: no browser, **no code edits** — all snippets are the diff-ready
spec, NOT applied. This extracts/re-anchors the Phase A lane from
`SWARM3_20261214_hudlayout.md` §2 (which was anchored pre-batch4; build-region
lines have since shifted ≈+19) and adds the post-batch4 skyhoist verification
and the M1 two-bar correction (§4).

## Verdict

**GO Phase A (~15 lines, 3 spots). Not landed in `33ca7a0`:** the
`buildStyle` string still hides only `#pad` (`web/game.js:5058-5062`), there
is no `introDismiss` in `web/` (grep: zero hits), and `.sh-haul` still sits
at `right:12px` burying `#pause-btn` (`web/survival_hud.js:71-76`). In every
survival build session `.sh-needs` paints over the palette's bottom rows and
`.sh-prompt` over its mid-grid, both tap-transparent (blind taps); `#use-btn`
stays live and steals low-right canvas taps. Urgency changed since hudlayout
was written: **skyhoist has already landed in batch4** (§6), so its dawn-flush
intro-at-build-site + re-entry window (dawnz T3) is reachable in the working
tree today — Phase A must land before batch4 is called done, not after it.

## Glossary (6)

| Term | Meaning |
|---|---|
| Blind tap | Tap hits the interactive element *under* a `pointer-events:none` panel painting over it — visible target ≠ hit target |
| `buildStyle` | JS-appended `<style>` in `web/game.js:5058-5062` carrying `body.build-mode` rules; this spec extends it |
| `body.build-mode` | Class on `<body>` for the whole build session (add `web/game.js:5222`, remove `:5233`) — the spec's single switch |
| `introDismiss` | New survival-HUD API (dawnz S2): clears intro timers + `sh-on`/`sh-fade`; explicit build entry = player done reading |
| Pending dawn | Skyhoist's captured `{day, lines}` (`web/game.js:6534`): dawn committed in build, intro/toast/consume deferred to first non-build play frame (`:6553-6559`) |
| M1 strip / Phase B | UX palette replacement (chip strip + Place/Rotate/Cancel); Phase B = the build-hide adjustments that must land in the same slice as M1 (§4) |

## 1. Current build-mode CSS audit (file:line, @390×844)

Current `buildStyle` — the entire build-mode stylesheet today:

```js
// web/game.js:5058-5062
const buildStyle = document.createElement('style');
buildStyle.textContent =
  'body.build-mode #pad { display: none !important; }' +
  '#build-palette button[aria-disabled="true"] { opacity: .45; }';
document.head.appendChild(buildStyle);
```

Everything else already hidden in survival or photo mode, for reference:
survival hides `#hud/#hud-combo/#spot-hint/#hint/#minimap/#photo-btn/#tod-btn`
(`index.html:110-113`) and shows `#use-btn` (`index.html:119`,
`body.survival-mode #use-btn{display:block}`); photo mode hides
`#hint/#credit/#minimap/#pad/#build-palette` etc. (`web/game.js:4241-4252`) —
the precedent pattern Phase A copies into `buildStyle`.

Panel rects (CSS arithmetic, safe-area-inset = 0 baseline; survival panels
come from the ≤520px media block in `web/survival_hud.js:160-171` unless
noted; root is `pointer-events:none` at `:34-40` and no child re-enables it,
so every overlap below is a blind tap, never a blocked tap):

| Panel | Rect @390×844 (current) | Defined | In build today |
|---|---|---|---|
| `.sh-clock` | x12–≈126, y10–≈80 | `survival_hud.js:49-53,161` | Benign: canvas only under it. Keep |
| `.sh-haul` | x≈246–378 (right:12), y10–≈82 | `survival_hud.js:71-76,163` | **Buries `#pause-btn`** x330–378 y10–58 (`index.html:57-59`): glyph illegible, tap still pauses. All survival play, not just build |
| `.sh-objective` | x43–347 (78vw), y92–134 (2-line clamp) | `survival_hud.js:86-94,166` (top 92 ≤520px; 96 above) | Bottom edge overlaps `#build-btn` x182–226 y62–106 (`web/game.js:5064`, corner geo `:4254-4264`) |
| `.sh-needs` | x12–204 (172+pad), y661–740 (bottom:104, 4×15 rows+pad) | `survival_hud.js:95-99,167` | **Over palette bottom ≈192×79**: lower grid row + Rotate/Remove/Gate (`web/game.js:5140-5155`) |
| `.sh-prompt` | centred, ≈x100–290 (text-dependent), y≈596–626 (bottom:218) | `survival_hud.js:119-125,169` | **Over palette mid-grid** (x≤226 part) near a node; `prompt()` has no buildMode check |
| `.sh-intro` | inset:0 scrim; panel ≈354 wide centred, worst y≈207–637 | `survival_hud.js:133-146` | Paints over palette + canvas when flushed/shown; taps place underneath |
| `.sh-error` | centred, y≈808–834 (bottom:10) | `survival_hud.js:154-159` | Clear of current palette (ends 740); collides with M1 strip — Phase B |
| `#build-palette` | x10–226, bottom:104 → y335–740 max (max-h 48vh=405, content usually less, scrolls), border-box | `web/game.js:5066-5072` | Opaque .92; shares bottom:104/left:10 anchor with needs **by construction** |
| `#use-btn` | x274–378, y694–740 (104×46, bottom:104) | `index.html:115-119` | **Live in build** (only `#pad` hides): low-right canvas taps hit Use/search instead of aiming place |
| `#minimap` | x230–380, y590–740 (150×150, bottom:104, z6, pe none) | `web/game.js:2070-2077` | Survival: already hidden (`index.html:112`). Free build: live, shares aim band with palette |
| `#credit` | text y≈827–840; button hit area ≥44px via negative margins | `index.html:44-51` | Button stays tappable in build's thumb zone; container pe none, button pe auto (`:49`) |
| `#hint` | bottom:118, x12–222 (≤600px right:168), y≈677–726 | `index.html:39-43,121-123` | Survival: already hidden (`index.html:111`). Free build: live under palette |
| `#toast` (global) | centred, survival top:172 (centre) → y≈155–190 | `index.html:35-38,114` | Keep: carries build refusals/repairs; clear of shifted objective (ends 154) |
| `.sh-toast` (survival) | centred top:30% → y≈223–283 | `survival_hud.js:126-132` | Keep: clears palette top (≈335+) |
| `#raid-banner` | x16–375 (92vw), y210–≈247, z30, pe none | `web/game.js:4798-4805` | Keep: skyhoist telegraph-in-build is by design; clears palette/strip |

## 2. Phase A spec (per rule, diff-ready — NOT applied)

### 2.1 `buildStyle` extension — hides + objective shift (`web/game.js:5058-5062`)

```diff
 const buildStyle = document.createElement('style');
 buildStyle.textContent =
   'body.build-mode #pad { display: none !important; }' +
+  'body.build-mode #rsw-survival-hud .sh-needs,' +
+  'body.build-mode #rsw-survival-hud .sh-prompt { display: none !important; }' +
+  'body.build-mode #use-btn, body.build-mode #credit,' +
+  'body.build-mode #hint, body.build-mode #minimap { display: none !important; }' +
+  'body.build-mode #rsw-survival-hud .sh-objective { top: calc(112px + env(safe-area-inset-top,0px)) !important; }' +
   '#build-palette button[aria-disabled="true"] { opacity: .45; }';
 document.head.appendChild(buildStyle);
```

Resulting string (for the applier — keep the `#pad` line byte-identical as
the diff anchor; one rule per concatenated segment, single quotes):

```js
buildStyle.textContent =
  'body.build-mode #pad { display: none !important; }' +
  'body.build-mode #rsw-survival-hud .sh-needs,' +
  'body.build-mode #rsw-survival-hud .sh-prompt { display: none !important; }' +
  'body.build-mode #use-btn, body.build-mode #credit,' +
  'body.build-mode #hint, body.build-mode #minimap { display: none !important; }' +
  'body.build-mode #rsw-survival-hud .sh-objective { top: calc(112px + env(safe-area-inset-top,0px)) !important; }' +
  '#build-palette button[aria-disabled="true"] { opacity: .45; }';
```

Per-rule rationale:

- **`.sh-needs` + `.sh-prompt` hide** (dawnz S3): kills both blind-tap paints
  over the palette. `!important` is load-bearing for prompt:
  `.sh-prompt.sh-on{display:block}` (`survival_hud.js:125`) is class-toggled
  at runtime; specificity alone ((1,2,1) vs (1,2,0)) would also win, but
  `!important` makes it order-independent. Hiding prompt also honestly
  covers search-in-build on phone, whose Use button is hidden next (risk 2).
- **`#use-btn` hide** (UX M3): canvas owns touches in build. `!important`
  beats `body.survival-mode #use-btn{display:block}` (`index.html:119`) at
  equal specificity (1,1,1) vs (1,1,1) — sheet order alone would be fragile.
- **`#credit` hide**: `display:none` on the container kills the button's
  44px negative-margin hit area with it (`index.html:49-51`); thumb-zone
  declutter in build. **Not** `#credits` (the overlay) — different element.
- **`#hint` / `#minimap` hide**: inert in survival (already
  `display:none !important`, `index.html:111-112`), active and required in
  free-skate build where both are live over the aim band. Cheap one-liners
  that make the rule set mode-uniform — keep both.
- **`.sh-objective` top 92→112** (shift, not hide): desktop base is 96
  (`survival_hud.js:87`), ≤520px is 92 (`:166`); the build rule sets 112px
  (+safe-area) at all widths. Post-shift band y112–154: clears `#build-btn`
  (ends 106) by 6px and global `#toast` (centre 172, starts ≈155) — tight
  but non-overlapping; if a 2-line toast + 2-line objective crowd in the
  proof screenshot, the fallback is top:116, not hiding the objective —
  the raid telegraph ("repair or run", hudlayout §1) must stay readable
  during build, which skyhoist's hoist made newly relevant.

### 2.2 Haul offset — `right:60px` (survival-wide, NOT in buildStyle)

In `web/survival_hud.js`, after the `.sh-haul` rule (`:71-76`), before the
media block (`:160`):

```diff
+#rsw-survival-hud .sh-haul { right: calc(60px + env(safe-area-inset-right, 0px)); }
```

Scoped in the shipped diff as
`body.survival-mode #rsw-survival-hud .sh-haul {…}` (body class toggled at
`web/game.js:5875` / removed `:6089`; the root only displays in survival
anyway via `.sh-on`, `:41` — the class keeps intent explicit and raises
specificity to (1,1,1) over the base (1,1,0), so it wins regardless of the
media block at `:163`, which sets grid/padding but not `right`).

Scope decision (boss-confirmable): this is **survival-wide** (field + build),
because the pause burial happens in all survival play, not just build. If
the boss wants build-only, the same declaration moves into `buildStyle` as
`body.build-mode #rsw-survival-hud .sh-haul { right: calc(60px + …) !important; }`
— one line, either home; do not ship both.

Result @390×844: haul right edge 378→330, i.e. x≈198–330 — exactly at
`#pause-btn`'s left edge (330), glyph fully visible. Residual: haul's
bottom-left corner (x198–226, y62–82) overlaps `#build-btn`'s top-left
(x182–226, y62–106) by ≈28×20px; haul is tap-transparent (root pe none,
`:36`) so the button works — visual mud only, verify in proof cell 2.
Haul width ≈120–132px is estimated from grid minima (3 × minmax(30px,auto)
+ gaps + padding, `:163`); exact rect comes from the cell-1 screenshot.

### 2.3 `introDismiss()` — API + gated call site

**API, `web/survival_hud.js`:** add `introDismiss() {}` to the stub
(`:207-212`, next to `intro() {}`, so the no-DOM/preload path is a safe
no-op), and the real implementation beside `api.intro` (after `:448`):

```js
    api.introDismiss = function introDismiss() {
      if (!mounted) return;
      for (const id of introTimers) {
        window.clearTimeout(id);
        timers.delete(id);
      }
      introTimers = [];
      intro.classList.remove('sh-on');
      introPanel.classList.remove('sh-fade');
    };
```

Timer clearing mirrors `api.intro`'s own reset (`:434-438`); removing
`sh-on` + `sh-fade` mirrors the natural expiry (`:443-447`). Idempotent and
safe when no intro is showing (empty array, absent classes) — every build
entry can call it unconditionally behind the survival guard.

**Hook, `web/game.js` `enterBuildMode` (`:5204-5229`):** call it after
**every** refusal gate and after the commit-sequence side effects,
immediately before `buildMode = true`:

```diff
   if (state.mode === 'paused') resumeGame();
   if (photoMode) setPhotoMode(false);
+  if (state.survival && survival && survival.hud) survival.hud.introDismiss();
   buildMode = true;
```

Gate order in the current function (all must pass before the dismiss line):

| # | Gate | Lines | On refusal |
|---|---|---|---|
| 0 | Already building | `:5205` `if (buildMode) return;` | silent no-op (dismiss unreachable) |
| 1 | Validate-first: mode is `play` or paused-non-compare, and buildable here (survival site polygon / free-skate untimed) | `:5207-5214` | toast, or `#pause-build-hint` text if paused (`:5211`, id set `:5191`); **no resume** (validate-before-resume, batch2a/buildentry) |
| 2 | Base data ready | `:5215` `if (!base \|\| !baseReady)` | "still loading" toast |
| 3 | **Night-close (batch2a A-strict)** | `:5216-5218` `night.getProgress() >= SWARM_NIGHT_AT` | "Night is here — building closed until dawn" toast + error sound |
| — | Commit side effects | `:5219` `resumeGame()`, `:5220` photo exit | — |
| ★ | **`introDismiss()` (new)** | between `:5220` and `:5221` | — |
| — | Commit | `:5221` `buildMode = true`, `:5222` body class, `:5225-5228` base.enter/palette | — |

Placement is load-bearing: dismissing on a *refused* entry (wrong site,
still loading, night) would eat a dawn/start intro the player is actively
reading — and in the non-build dawn path the report is already consumed
from the store (`web/game.js:6541-6544`), so it could never re-show. Entry
commit = player done reading. The free-skate path skips via the
`state.survival` guard; the stub (`survival_hud.js:211`) covers a HUD that
failed to initialise.

### 2.4 Keep unchanged in build

Clock (time-to-nightfall drives build planning), `.sh-toast` (top:30%,
clears palette), global `#toast` (refusals/repairs — clear of shifted
objective), `#raid-banner` (z30 telegraph, clears palette), `#build-btn`
(the exit affordance — never hide it), `#pad` hide (already shipped),
`.sh-error` (clear of current palette; Phase B handles M1).

## 3. Top risks

1. **Skyhoist Hunk E missing in `33ca7a0` (found this pass — fix with Phase A).**
   `pendingDawn = null` reset in the `startSurvivalMode` flag cluster
   (`web/game.js:5995-5998`) is absent. Quit-to-title with a pending dawn,
   re-enter survival, first build-exit flushes a stale `DAY N` intro/toast.
   One line in the same batch4 tidy: `pendingDawn = null;` after `:5998`.
2. **Health invisible during build (Phase A only).** Hiding needs removes
   health/thirst warnings while building. Bounded today: no combat runs in
   build and nightfall force-exits at 0.8 (`web/game.js:6560-6561`). Phase B
   (needs restored above the strip) is the remedy — do not ship Phase A
   without naming this tradeoff to the boss.
3. **Search-in-build on phone.** Hiding `#use-btn` + prompt in build blocks
   phone scavenge-while-building (desktop E key unaffected — and note the
   prompt callback itself has no buildMode check, so E-search in build
   still *works* on desktop while its prompt is hidden; harmless, flagged).
   If the boss wants search-in-build, §2.1's use/prompt hides must be
   revisited — undecided upstream (`dawnbuild.md` #8).
4. **`introDismiss` eats an unread report.** A fat-finger hammer tap during
   the 6s dawn/start intro dismisses a card whose report was already
   consumed (`web/game.js:6543`). Accepted in dawnz S2 (explicit entry =
   done reading); the boss alternative is refuse-entry-with-toast for ≤6s —
   worse UX. The gate-order placement (§2.3) eliminates the worse variant
   (dismiss on refused entry) — proof cell 4 asserts both halves.
5. **Haul-shift corner mud + width estimate.** Shifted haul overlaps
   build-btn's top-left ≈28×20px (tap-transparent, visual only) and the
   overlap grows at 360px wide. Screenshot must confirm it's negligible at
   390×844; exact haul width (±10px estimate) also comes from cell 1.
6. **Append-order fragility remains for kept panels.** Phase A rules win by
   specificity + `!important`, but clock/haul/toast paint order vs
   palette/corner buttons still rests on `initSurvival` appending the HUD
   root (`survival_hud.js:321`) after the palette (`web/game.js:5072`), all
   at z7 (`survival_hud.js:35`, `index.html:118`, `web/game.js:4261/5070`).
   Any overlap Phase A didn't eliminate flips silently if init order
   changes. Closed properly only by the overlays token-scale slice (§5).

## 4. M1 strip compatibility (Phase B — same slice as M1, not this spec)

**Correction to hudlayout §3:** hudlayout assumed a unified one-row strip
(x10–380, y778–834). The landed M1 spec (`SWARM2_20261214_ux_m1.md` §3) is
two bars: piece strip y718–774 + placebar y782–834 (both x10–380, bottom-anchored).
Phase A rules are strip-agnostic except where noted; Phase B must re-rect
against whichever geometry actually lands:

| Panel | vs unified strip (y778–834) | vs two-bar M1 (y718–874→834) | Phase B action |
|---|---|---|---|
| `.sh-needs` (hidden in A) y661–740 | 38px clear above strip | **Overlaps strip top by 22px** (x12–204 × y718–740) | Unified: restore (delete from hide list). Two-bar: restore only with a shift (`bottom: calc(126px + safe)` → ends y718) or shrink — do **not** blind-restore |
| `.sh-prompt` y596–626 | Clear | Clear | **Stay hidden** in build both phases (Use hidden; prompt has no action in build) |
| `.sh-error` y808–834 | Inside strip | Inside placebar | Shift in build: `bottom: calc(76px + safe)` (unified) or `bottom: calc(130px + safe)` (two-bar) — add to `buildStyle` with the strip slice |
| `.sh-objective` y112–154 (shifted) | Clear | Clear | No change |
| `.sh-haul` x198–330 (shifted) | Clear | Clear | No change |
| `#use-btn/#credit/#hint/#minimap` | Collide / under strip | Collide / under placebar | Stay hidden in build (Phase A rules carry over unchanged) |
| `#credit` specifically | Under strip | Under placebar (bottom:4) | Stay hidden — required, not cosmetic (M1 §3 note) |

Z-tier note: keep any strip at z7 until the overlays token scale lands —
z8 would tie the modals (`.overlay` z8, `index.html:73-78`) with the strip
appended later in DOM, painting it over pause/title panels. With Phase A/B
rects no survival panel overlaps the strip, so the z7 tie is harmless in
build; the token-scale slice removes the append-order dependence globally.

## 5. Slice order

| Order | Slice | Relationship |
|---|---|---|
| **0. Skyhoist (batch4, `33ca7a0`)** | Hunks A–D landed (verified §6); **Hunk E (1-line reset) missing** | Already committed — do not re-apply. Add the E line with Phase A |
| **1. Phase A (this spec)** | `buildStyle` hides + objective shift, haul offset, `introDismiss` + gated call site (~15 lines, no schema) | **Prerequisite for calling batch4 done.** Skyhoist's flush shows the intro at the build site with the hammer visible; re-entry within 6s reopens the palette under it (dawnz T3). Land Phase A in the same batch, never ship skyhoist alone |
| **2. M1 strip + Phase B** | Palette → strip (+placebar); restore/shift needs, shift error, keep use/prompt/credit/minimap hides (§4) | Phase B must land **in the same slice** as the strip. Landing M1 without Phase B leaves needs hidden (acceptable interim) and error inside the strip rect (not acceptable) |
| **3. Overlays token scale** | `--z-*` tiers; strip/palette above survival chrome, modals above all | After M1: removes the z7 append-order dependence (risk 6). Not a prerequisite for 0–2 |

## 6. Skyhoist verification (batch4, this pass)

`git diff web/game.js` from `52dbde2`, confirmed identical in committed
`33ca7a0`, against `SWARM3_20261214_skyhoist.md` §2 hunks A–E:

| Hunk | Spec | Batch4 state | Lines |
|---|---|---|---|
| A | `pendingDawn` decl | ✅ landed (variant: `{day, lines}` only, no `hadReport`) | `web/game.js:4767` |
| B | Dawn deferral + `refreshPalette()` | ✅ landed, integrated with dawnorder S0 (save-first commit `:6512`, capture `:6533-6534`, non-build intro+toast `:6536-6539`, consume gated `!buildMode` `:6541-6544`, `refreshPalette()` `:6527`) | `:6527-6544` |
| C | `flushPendingDawnUi()` helper at clock-block end | ⚠️ variant: inline flush, no helper, placed before the build split — gated `pendingDawn && !buildMode && state.mode==='play'` (`:6553`), intro+toast+consume (`:6554-6558`). Functionally equivalent; unconditional `saveSurvivalStore({lastReport:null})` at flush is harmless | `:6553-6559` |
| D | Hoist `setProgress` + `raidTelegraphTick` above split | ✅ landed verbatim after `day01`; resolve/`night.update`/camp/swarm remain else-only | `:6550-6552, 6560+` |
| E | `pendingDawn = null` at run start | ❌ **missing** | cluster at `:5995-5998` has no reset |

Net: skyhoist A–D (+ S0) are in the working tree; only E is outstanding.
Phase A is **not** in batch4 (buildStyle/introDismiss/haul untouched).

## 7. Proof bar — 6-cell screenshots + elementFromPoint (boss/browser turn)

Hooks: `__rsw.toggleBuild()` / `__rsw.buildMode()`
(`web/game.js:5304` / `:5303`), `__rsw.setSurvivalDay(n)` (`:5320`),
`__rsw.survivalStore()` (`:5318`), `__rsw.survival.cycle` assignment via
`__rsw.survival` (`:7024`), `__rsw.survivalDay` (`:5317`). Page screenshots
(DOM inclusive — canvas captures cannot see this bug class), 390×844 Safari
primary; desktop supporting only.

| # | Cell | GREEN |
|---|---|---|
| 1 | Survival field, pre-build | Haul clear of pause glyph (right edge ≈330, `getBoundingClientRect`); pause tap toggles pause first-try |
| 2 | **Survival build (Phase A headline)** | Palette Rotate/Remove/Gate row fully legible — no needs/prompt paint over it; objective y≈112–154 clear of build-btn and toast; use-btn/credit/minimap absent; haul clear of pause (corner mud ≈28×20px acceptable); wallet line matches inventory |
| 3 | Dawn flush + re-entry (skyhoist, now reachable) | Exit build → intro once; tap hammer/B within 6s → intro `sh-on` absent same frame, palette legible; canvas tap places visibly, wallet −cost once; re-exit → intro does not re-show, store `lastReport===null` |
| 4 | Start intro × build entry + refused entry | Entering build during the start intro dismisses it same frame (no placement under card); **refused** entry (away from site / night-close ≥0.8) does **not** dismiss it — intro still `sh-on`, game not stealth-resumed |
| 5 | Blind-tap probe (mechanical) | `elementFromPoint(100,700)` (needs' old rect) returns a palette button, not `.sh-prompt`/`.sh-needs`; `elementFromPoint(326,717)` (use-btn's old rect) returns canvas; `elementFromPoint(305,665)` (minimap) returns canvas; computed `display:none` for all §2.1 hidden selectors while `body.build-mode`, and all restored on exit; objective `getBoundingClientRect().top ≈ 112` |
| 6 | M1 strip (after slice 2, Phase B) | Strip/placebar rects per landed M1 geometry; needs visible above strip (or shifted per §4 two-bar row) readable; forced `.sh-error` paints above strip, not inside it; aim point (195,600) hit-tests to canvas |

**RED today (pre-fix, working tree):** cell 2 shows needs merged over
palette bottom rows with Rotate/Gate half-buried; cell 3 re-entry leaves
intro over palette; cell 5's first point returns the button *under* a
visible translucent panel.

**Regression cells:** (a) non-build dawn byte-identical (intro same frame,
toast, consume); (b) field search prompt still shows near a node outside
build, `#use-btn` present in field; (c) free-skate build: minimap/hint
hidden, pad hidden, palette legible; (d) pause during build still exits
build (`clearTransientOverlays`) and needs/prompt return on resume-to-field;
(e) night-close refusal in build entry does not dismiss intro or unpause
(cell 4 covers); (f) quit-to-title with pending dawn → re-enter: no stale
flush (Hunk E, risk 1).

Skipped / not checked: no browser run (cloud/light brief) — rects are CSS
arithmetic at 390×844 with safe-area 0; haul width ±10px estimated, hint/credit
heights approximate, exact values need cells 1–2; `base.js` ghost internals;
photo-mode × buildMode beyond the existing entry exit (`web/game.js:5220`);
360px Android width (noted risk 5, secondary to the 390px phone target);
whether skyhoist C-variant inline flush has any double-flush path (needs the
cell-3 browser pass, not static reading).

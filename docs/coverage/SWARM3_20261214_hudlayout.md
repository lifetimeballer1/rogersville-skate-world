# SWARM3 hudlayout — survival HUD panels vs build palette layout fix spec (2026-12-14, HEAD `52dbde2`)

Scope: junction `rogersville-world` only; HEAD verified this pass
(`git rev-parse --short` = `52dbde2`). Static grep/read of `index.html`,
`web/survival_hud.js`, `web/game.js`. Cloud/light: no browser, **no code
edits** — diff snippets below are the spec, NOT applied. Inputs:
`SWARM3_20261214_dawnz.md` §4-S (needs/prompt hide, haul offset,
`introDismiss`), `SWARM3_20261214_ux.md` S1/M1/M3 (strip + action bar +
hide use-btn), `SWARM3_20261214_overlays.md` §3.3/§4 (z7 tie),
`SWARM3_20261214_skyhoist.md` hunks A–E (pending-dawn flush).

## Verdict

**FAIL today, GO Phase A below.** At `52dbde2` nothing landed from dawnz
S: `body.build-mode` still hides only `#pad` (`game.js:5039`), so in every
survival build session `.sh-needs` paints over the palette's bottom rows
and `.sh-prompt` over its mid-grid, both tap-transparent (blind taps);
the intro card can still coincide with an open palette (probe today,
reachable the moment skyhoist lands its flush); haul buries the pause
glyph in all survival play. Phase A (~15 lines, 3 files spots) closes
all three with `body.build-mode` rules + one haul offset + one
`introDismiss()` call. M1's strip then makes Phase B possible (needs
returns above the strip) — Phase A must not be described as the M1 fix.

## Glossary (6)

| Term | Meaning |
|---|---|
| Blind tap | Tap lands on the interactive element *under* a `pointer-events:none` panel that paints over it — visible target ≠ hit target |
| Z7 tie | `#use-btn`, corner buttons, `#build-palette`, survival root all `z-index:7`; paint order = append order, not intent |
| `body.build-mode` | Class on `<body>` for the whole build session (`game.js:5200` add / `:5211` remove) — the spec's single switch |
| `introDismiss` | New HUD API (dawnz S2): clears intro timers + `sh-on/sh-fade`; explicit build-entry = player done reading |
| M1 strip | UX-proposed palette replacement: one-row chip bar + fixed Place/Rotate/Cancel segment, ~56px tall at the bottom (not shipped) |
| Pending dawn | Skyhoist's captured `{day, lines, hadReport}`: dawn committed in build, intro/toast/consume deferred to build-exit |

## 1. Panel rect audit @390×844 (computed, safe-area-inset = 0 baseline)

Method: CSS arithmetic from the cited lines; default `box-sizing:
content-box` unless a rule sets `border-box` (palette does,
`game.js:5050`). iPhone safe-area shifts top/bottom anchors together in
pairs, so overlap conclusions hold; Safari's shorter visible height
scrolls the current palette but does not move bottom-anchored panels
relative to each other. Haul width is estimated (±10px): 3 cols ×
~33px content + 2×7 gaps + 16 padding ≈ 132px.

| Panel | Rect (x, y) | Defined | Pointer-events | In build today |
|---|---|---|---|---|
| `.sh-clock` | x12–124, y10–78 (min-w92+pad20; 11+27+13 text +15 pad) | `survival_hud.js:49-53,161` | none (root `:36`, no child re-enables) | Benign: canvas only under it |
| `.sh-haul` | x≈246–378, y10–≈80 (2 grid rows) | `:71-76,163` | none | **Buries `#pause-btn`** x330–378 y10–58 (`index.html:57-59`, pe auto): glyph illegible, tap still pauses |
| `.sh-objective` | x43–347 (78vw), y92–134 (2-line clamp) | `:86-94,166` | none | Bottom 14px strip over `#build-btn` x182–226 y62–106 (`game.js:4235-4244`) |
| `.sh-needs` | x12–202 (172+18 pad), y663–740 (4×15 rows+17 pad; bottom:104) | `:95-99,167` | none | **Over palette bottom ≈190×77**: lower grid row + Rotate/Remove/Gate (`game.js:5095-5134`) |
| `.sh-prompt` | x≈100–290 (nowrap text), y597–626 (bottom:218, h≈29) | `:119-125,169` | none | **Over palette mid-grid** (x≤226 part) whenever near a node; callback has no buildMode check (`game.js:6950`) |
| `.sh-toast` (survival) | centred top:30%, y≈223–283 | `:126-132` | none | Benign: clears current palette top (≈360) and M1 strip |
| `.sh-intro` | inset:0 scrim; panel ≈354 wide, centred, height unbounded (≤9 report lines, `game.js:6505`) → worst ≈y207–637 | `:133-146` | none | **Dawn defect**: paints over palette + canvas; taps place/arm underneath |
| `.sh-error` | centred bottom:10, y≈808–834 | `:154-159` | none | Clear of current palette (ends y740); collides with M1 strip (y778–834) — Phase B |
| `#build-palette` (current) | x10–226, bottom:104 → y335–740 max-h 48vh=405 (content ≈380 → top ≈360), `border-box` | `game.js:5045-5051` | auto (default) | Opaque `.92`; shares bottom:104/left:10 anchor with needs **by construction** |
| `#use-btn` | x274–378, y694–740 (104×46, bottom:104) | `index.html:115-119` | auto, z7 | **Live in build** (survival shows it; only `#pad` hides): low-right canvas taps hit Use/search instead of aiming place |
| `#toast` (global, survival) | centred, top:172 → y172–≈210 | `index.html:35-38,114` | none (`:37`) | Keep: carries build refusals/repairs; under root z7 so intro dims it |
| `#raid-banner` | x16–375 (92vw), y210–≈247 | `game.js:4777-4784` | none (`:4783`), z30 | Keep: skyhoist telegraph-in-build is by design; clears palette/strip |
| `#minimap` | x230–380, y590–740 (150×150, bottom:104) | `game.js:2055-2062` | none (`:2060`), z6 | Survival: hidden (`index:112`). Free build: live, shares aim band with palette |
| `#credit` / `#hint` | credit y≈820–840 (button hit area ≥44 via negative margins, `index:49-51`); hint bottom:118 | `index.html:39-51` | none container / **auto button** | Credit button stays tappable in build's thumb zone; hint is survival-hidden already, live in free build under palette |
| Corner buttons | build x182–226, tod x234–278, photo x286–330, all y62–106 | `game.js:4235-4247` | auto, z7 | Photo/tod survival-hidden (`index:113`); build-btn is the exit affordance — keep |

Pointer-events summary: the survival root declares `none`
(`survival_hud.js:36`) and **no child re-enables it** — every row above
with "none" is tap-transparent, so every overlap with an `auto` element
is a blind tap, not a blocked tap. Conversely nothing in the root can
*block* a canvas placement: `elementFromPoint` at any needs/prompt/
intro point returns the palette button or canvas underneath.

## 2. Layout spec — Phase A (current palette, land first)

Switch = `body.build-mode` (already toggled at `game.js:5200/5211`).
Rules live in the existing `buildStyle` string (`game.js:5037-5041`,
head-appended at module eval); specificity `(1,2,1)` beats the HUD's
own `(1,1,0)`/`(1,2,0)` rules regardless of the z7 append order.
`!important` mirrors the existing `#pad` rule (`:5039`) and covers
class-toggled displays (`.sh-prompt.sh-on`, `:125`).

### 2.1 Hide in build (diff-ready, NOT applied)

In `game.js:5037-5041`, extend `buildStyle.textContent`:

```diff
   'body.build-mode #pad { display: none !important; }' +
+  'body.build-mode #rsw-survival-hud .sh-needs,' +
+  'body.build-mode #rsw-survival-hud .sh-prompt { display: none !important; }' +
+  'body.build-mode #use-btn, body.build-mode #credit,' +
+  'body.build-mode #hint, body.build-mode #minimap { display: none !important; }' +
+  'body.build-mode #rsw-survival-hud .sh-objective { top: calc(112px + env(safe-area-inset-top,0px)) !important; }' +
   '#build-palette button[aria-disabled="true"] { opacity: .45; }';
```

Per-rule rationale: needs+prompt = dawnz S3 (blind-tap fix; prompt
hidden also honestly covers search-in-build, whose Use button is now
hidden too — see risk 2). `#use-btn` = UX M3 (canvas owns touches in
build). `#credit` = thumb-zone declutter; `display:none` on the
container kills the button's 44px negative-margin hit area with it.
`#hint`/`#minimap` = UX S1 (free-build aim band; inert in survival,
already hidden). Objective **shifts**, not hides: top:92→112 puts its
y92–134 band at y112–154, clear of build-btn (ends 106) and of global
toast (172) — the raid telegraph ("repair or run") stays readable
during build, which skyhoist's hoist makes newly relevant.

### 2.2 Haul offset (survival-wide, not build-only)

In `survival_hud.js` CSS string (after the `.sh-haul` rule, `:71-76`):

```diff
+#rsw-survival-hud .sh-haul { right: calc(60px + env(safe-area-inset-right, 0px)); }
```
wrapped as `body.survival-mode #rsw-survival-hud .sh-haul {…}` (root
only shows in survival anyway; the body class keeps intent explicit).
Result: haul x≈198–330 — right edge exactly at pause-btn's left edge
(330), glyph fully visible. Residual: haul's bottom-left corner
(x198–226, y62–80) overlaps build-btn's top-left; haul is
tap-transparent so the button works, and the mud is ~28×18px —
accepted, verify in screenshot (proof cell 2). Tradeoff named: at
360px wide the overlap grows (~28px); 390px is the primary target.

### 2.3 `introDismiss` on build-enter (dawnz S2, placement refined)

In `survival_hud.js`: add `introDismiss() {}` to the stub API
(`:207-212`), and the real implementation beside `intro`
(`:425-448`): clear `introTimers` (timeout + `timers.delete`, mirror
`:434-438`), `intro.classList.remove('sh-on')`,
`introPanel.classList.remove('sh-fade')`, `introTimers = []`.

In `game.js` `enterBuildMode`, call it **after every refusal gate**
(validate `:5187`, loading `:5193`, nightfall `:5194-5196`) and after
`resumeGame()`/photo-exit, immediately before `buildMode = true`
(`:5199`):

```diff
   if (state.mode === 'paused') resumeGame();
   if (photoMode) setPhotoMode(false);
+  if (state.survival && survival && survival.hud) survival.hud.introDismiss();
   buildMode = true;
```

Placement is load-bearing: dawnz specified "before `buildMode = true`"
without the gate qualifier — dismissing on a *refused* entry (wrong
site / night / still loading) would eat the dawn or start intro the
player is actively reading, with the report already consumed
(`game.js:6507-6510`). Entry-commit = player done reading; the flushed
report does not re-show on next exit (skyhoist P2 asserts this).

### 2.4 Keep unchanged in build

Clock (time-to-nightfall drives build planning; no interactive
overlap), survival toast (top:30%, clear of palette), global `#toast`
(top:172, clear of shifted objective), raid banner (z30 telegraph,
clear of palette top ≈360), corner build-btn (exit affordance),
`#pad` hide (already shipped).

## 3. Phase B — interaction with the M1 strip (when UX M1 lands)

Assumed M1 geometry (UX S1+M1 unified into **one** row so the strip and
the Place/Rotate/Cancel bar don't stack into two bottom bars): fixed
`left:10; right:10; bottom:calc(10px + safe-area); height:56px`, z7;
inside it, a horizontally-scrolling chip cluster on the left and a
fixed right segment Place/Rotate/Cancel (each ≥48px, ≈150px total).
Rect @390×844: **x10–380, y778–834**. Against the Phase-A spec:

| Panel | vs strip y778–834 | Phase B action |
|---|---|---|
| `.sh-needs` (hidden in A) | y663–740 — 38px clear above strip, x12–202 | **Restore**: delete `.sh-needs` from the build hide list in the same slice that lands the strip. Health/hunger visible during build again — the Phase-A tradeoff ends here |
| `.sh-prompt` | y597–626 — clear of strip, but centred over the aim area | **Stay hidden** in build both phases (Use is hidden; prompt text has no action in build) |
| `.sh-error` | y808–834 — **inside strip rect** | Shift in build: `bottom: calc(76px + env(safe-area-inset-bottom,0px))` (56 strip + 10 + 10 gap) → y≈742–768, above strip, below restored needs' old band — add to `buildStyle` with the strip slice |
| `.sh-objective` (shifted y112–154) | clear | No change |
| `.sh-haul` (shifted, x198–330) | clear | No change |
| `#use-btn`, `#credit`, `#hint`, `#minimap` | would collide with strip/aim band | Stay hidden in build |
| Aim point (195,600) (UX M1 proof point) | Clear of strip (778) and of restored needs (x≤202, y≥663 — point is above needs) | Canvas tap/drag reaches it for the first time |

Z-tier note: keep the strip at z7 until the overlays token scale (M)
lands — giving it z8 would tie the modals (`index.html:77`) with the
strip appended *later* in DOM, painting it over pause/title panels.
With Phase A/B rects, no survival panel overlaps the strip, so the z7
tie is harmless in build; the token-scale slice (§5) removes the
append-order dependence globally.

## 4. Top risks

1. **Health invisible during build (Phase A only).** Needs hidden =
   no health/thirst warning while building. Bounded today: no combat
   runs in build and nightfall force-exits at 0.8 (`game.js:6515`).
   Phase B (needs above strip) is the remedy — do not ship Phase A
   without naming this tradeoff to the boss.
2. **Search-in-build on phone.** Hiding `#use-btn` + prompt in build
   blocks phone scavenge-while-building (desktop E key unaffected).
   Whether search-in-build is intended is still undecided
   (`dawnbuild.md` #8); this spec makes build mode honest either way —
   exit build to search — but flag it: if the boss wants
   search-in-build, §2.1's use/prompt hides must be revisited.
3. **`introDismiss` eats an unread report.** A fat-finger hammer tap
   during the 6s dawn/start intro dismisses a card whose report was
   already consumed from the store (`game.js:6509`). Accepted in dawnz
   S2 (explicit entry = done reading); the boss alternative is
   refuse-entry-with-toast for ≤6s — worse UX, pick dismiss unless
   boss rules read-first. The gate-order placement (§2.3) eliminates
   the worse variant (dismiss on *refused* entry).
4. **Haul-shift corner mud.** Shifted haul overlaps build-btn's
   top-left ~28×18px (tap-transparent, visual only) and grows at 360px.
   Screenshot must confirm it's negligible at 390×844; if not, the
   fallback is objective-style top shift for build-btn — not haul.
5. **Append-order fragility remains for kept panels.** Phase A rules
   win by specificity, but clock/haul/toast paint order vs palette/
   corner buttons still rests on `initSurvival` appending the root
   after the palette (`game.js:5051` vs `survival_hud.js:321`, async
   town load). Any overlap Phase A didn't eliminate (risk 4) flips
   silently if init order changes. Closed properly only by the
   overlays token-scale M slice.

## 5. Slice order vs skyhoist / M1 / overlays

| Order | Slice | Relationship |
|---|---|---|
| **1. Phase A (this spec)** | buildStyle hides + objective shift, haul offset, `introDismiss` + gated call site (~15 lines, no schema) | **Prerequisite for skyhoist.** Dawnz T3: skyhoist's flush shows the intro at the build site with the hammer visible; re-entry within 6s reopens the palette under it. Without `introDismiss`, skyhoist converts a probe-only defect into a reachable one — land Phase A first or same batch, never skyhoist alone |
| **2. Skyhoist hunks A–E** | pending-dawn deferral + `setProgress`/telegraph hoist (`skyhoist.md` §2) | Independent of Phase A textually (different regions); functionally requires slice 1's dismiss for its flush window. Either order *within one batch* is fine if both land before either is called done |
| **3. UX M1 strip** (S1+M1) | Replace palette with 56px strip; Place/Rotate/Cancel fixed segment | After 1–2: Phase B (§3) must land **in the same slice** — restore needs, shift error, keep use/prompt/credit/minimap hides. Landing M1 without Phase B leaves needs hidden (acceptable interim) and error inside the strip rect (not acceptable) |
| **4. Overlays token M** | `--z-*` tiers; strip/palette above survival chrome, modals above all | After M1: removes the z7 append-order dependence (risk 5) and lets the build hide rules simplify to tier effects. Not a prerequisite for 1–3 |

## 6. Proof bar — build-mode screenshots (boss/browser turn)

Hooks: `__rsw.toggleBuild()` / `__rsw.buildMode()` (`game.js:5281-5282`),
`__rsw.survival.cycle` assignment (`:6980`), `__rsw.setSurvivalDay`
(`:5298`), `__rsw.survivalStore()` (`:5296`). Page screenshots (DOM
inclusive — canvas captures cannot see this bug class), 390×844 Safari
primary; desktop supporting only.

| # | Cell | GREEN |
|---|---|---|
| 1 | Survival field, pre-build | Haul clear of pause glyph (offset landed); pause tap toggles pause first-try |
| 2 | **Survival build (Phase A headline)** | Palette Rotate/Remove/Gate row fully legible — no needs/prompt paint over it; objective clear of build-btn; use-btn/credit absent; haul clear of pause; wallet line matches |
| 3 | Dawn flush + re-entry (with skyhoist) | Exit build → intro once; tap hammer/B within 6s → intro `sh-on` absent same frame, palette legible; canvas tap places visibly, wallet −cost once; re-exit → intro does not re-show |
| 4 | Start intro × build entry (probe) | Entering build during the start intro dismisses it same frame (no placement under card); refused entry (away from site) does **not** dismiss it |
| 5 | Blind-tap probe (mechanical) | `elementFromPoint` at needs' old rect (100,700) and prompt's old rect (195,611) returns palette button / canvas respectively — and no translucent panel paints there in the screenshot |
| 6 | M1 strip (after slice 3) | Strip x10–380 y778–834, Place/Rotate/Cancel ≥48px; needs restored above strip with 38px gap readable; error forced (break HUD init in probe) paints above strip, not inside it; aim point (195,600) hit-tests to canvas |

**RED today (pre-fix):** cell 2 shows needs merged over palette bottom
rows with Rotate/Gate half-buried; cell 3 re-entry leaves intro over
palette (probe path); cell 5's points return palette buttons under
visible translucent panels.

**Regression cells:** (a) non-build dawn byte-identical (intro same
frame, toast, consume); (b) field search prompt still shows near a node
outside build, and `#use-btn` present in field; (c) free-skate build:
minimap/hint hidden, pad hidden, palette legible; (d) pause during
build still exits build (`clearTransientOverlays`, `game.js:6018`) and
needs/prompt return on resume-to-field.

Skipped / not checked: no browser run (cloud/light brief) — rects are
CSS arithmetic at 390×844 with safe-area 0; haul width ±10px estimated
from font metrics, exact value needs the cell-1 screenshot;
`base.js` ghost internals; photo-mode × buildMode interaction beyond
the existing entry exit (`game.js:5198`); 360px Android width (noted
risk 4, secondary to the 390px phone target).

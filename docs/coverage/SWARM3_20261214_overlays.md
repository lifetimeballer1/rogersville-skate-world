# SWARM3 — Overlay stack & z-order (visual layering only)

Repo: `rogersville-world` junction @ `80d325f` · Static CSS/DOM audit of
`index.html` + `web/*.js` (no browser, no code edits in this lane).
State-flag ownership is the `modes` lane's; this lane covers only what
paints on top of what, and what gets buried.

## 0. Verdict: NEEDS REVISION — happy paths sequenced right, ties accidental

The stack has exactly six literal z values — `6, 7, 8, 9, 30` plus `auto`
for most of the skate HUD — hard-coded in three files, with no token
scale and no single owner. It works on the paths the authors sequenced
by hand (close-the-overlay-before-you-toast: `compareSpot` game.js:2802-03
before its toast :2823; resume-first emotes :4042; build-from-pause
resumes before its refusal toast :5142→5145; `pauseGame`/`finishRun`
exit build mode :5967/:6020). It fails at the intersections nobody
sequenced: photo-mode × pause/result, any toast × any open overlay,
survival-build palette × survival needs panel (same z, same anchor),
and raid banner × pause/result panels (inverted: banner over modal).

## 1. Glossary (6)

- **Stacking context** — a positioned element with a z-index (or
  transform/backdrop-filter) that traps its children's z-indexes inside
  itself. The survival HUD root is one: no child can ever escape its z-7.
- **Z-order** — paint order among stacking contexts in the same parent.
  Higher paints later (on top); `auto` positioned elements sit in DOM
  order at the auto level, below any positive z-index sibling context.
- **Tie-break** — at equal z-index, later DOM order paints on top.
  Half this game's layering is tie-breaks, not decisions.
- **Overlay (modal)** — the `.overlay` class: fixed inset-0, dimmed
  backdrop, one centred panel. Title/pause/over/credits are all this.
- **Buried UI** — painted underneath another layer (dimmed behind a
  `.58` backdrop or covered by an opaque panel), distinct from
  `display:none`. A toast under an overlay is buried, not hidden.
- **Token scale** — named z tiers (`--z-hud`, `--z-modal`, `--z-alert`)
  instead of bare literals, so a new layer's rank is a choice, not a
  number someone typed near other numbers.

## 2. Layer inventory

### 2a. The stack, bottom → top

| Tier | Layers | Where defined | Notes |
|---|---|---|---|
| canvas / `auto` | `#c` canvas; skate HUD cluster `#hud` (+ `#manual-meter` inside it), `#hud-combo`, `#spot-hint`, `#toast`, `#hint`, `#credit`, `#cmp-info`, `#pause-btn`, `#pad` | index.html:13,14-64,127-143 | No z-index anywhere → DOM order decides. Mostly `pointer-events:none`; interactive exceptions `#pad .grp`, `#pause-btn`, `#credit button`. |
| `z:6` | `#minimap` | game.js:2058-61 | Only layer at 6. `pointer-events:none`. |
| `z:7` (tie cluster) | `#use-btn`; corner buttons `#photo-btn`/`#tod-btn`/`#build-btn`; `#build-palette`; `#rsw-survival-hud` root | index:118; game:4203-04,5009; survival_hud:35 | Five unrelated layers share 7; paint order = append order. Static `#use-btn` first, survival root appended last (`initSurvival` game:6859 → survival_hud:321). |
| `z:8` (modal tier) | `.overlay` ×4: `#title` (open at boot), `#pause`, `#over`, `#credits` | index:73-78; DOM 149/166/206/220 | Same z → DOM-last (`#credits`) wins ties. Panel is a normal child, inherits the tier. |
| `z:9` | `#save-shot-btn` | game:4214-15 | Visible only under `body.photo-mode` (game:4193-94), where overlays are `display:none !important` — its rank above modal is currently unreachable. |
| `z:30` | `#raid-banner`; survival-HUD constructor-fallback error | game:4743; survival_hud:473-76 | Above modal. Banner is `pointer-events:none`; the fallback error exists only if HUD construction throws. |

Children trapped in contexts worth naming: everything inside
`#rsw-survival-hud` (clock, haul, objective, needs, prompt, toast,
intro card, error line — survival_hud:49-159) caps at root z-7 no
matter what; `#manual-meter` caps inside `#hud` (auto). Correct-pattern
injections that inherit their panel's tier instead of fighting it:
trick log into the over-panel (game:54-62), pause-menu metrics
(game:1220-39,1381-1403), challenges rows, `#pause-build-btn`
(game:5126-32).

### 2b. Mode-driven visibility (paint, not state)

- **Skate:** survival root `display:none` until `hud.show()`
  (survival_hud:35,41; game:5925). Minimap, combo, spot-hint live.
- **Survival:** `body.survival-mode` kills skate HUD, combo, spot-hint,
  hint, minimap, photo/tod buttons with `!important` (index:110-13),
  retargets `#toast` to top:172px (:114), reveals `#use-btn` (:119).
  Not hidden: `#pad`, `#pause-btn`, `#credit`, `#cmp-info`, `#toast`.
- **Photo:** `body.photo-mode` hides 17 selectors incl. all four
  overlays (game:4186-92). Not in the list: `#rsw-survival-hud`,
  `#raid-banner`, `#use-btn`, `#photo-btn` (deliberate exit affordance),
  `#save-shot-btn` (inverted: shown only here).
- **Build:** `body.build-mode` hides only `#pad` (game:4999). Palette
  shows via inline `display` (game:5155/5166), buttons via
  `refreshBuildBtn` (:5173-84).

## 3. Top 5 buried-UI risks

### 1. Photo-mode hides the overlays it can still be combined with (over-inclusive list)

`setPhotoMode` (game:5312-18) is never called by `pauseGame`
(:5966-76) or `finishRun` (:6018-50), unlike `enterBuildMode` which
exits photo first (:5148) and `togglePhotoMode` which refuses over
build (:5321). Consequences, all static-traceable: pressing **P** in
photo (`body.photo-mode #pause {display:none !important}` :4189)
pauses invisibly; a phone `visibilitychange` auto-pause (:4079)
during photo does the same on app-switch; a timed run expiring in
photo opens `#over` invisibly (:6046). Recovery exists (photo button
is *not* hidden; Escape exits photo :3998 — note Escape prefers photo
over pause) but nothing on screen says "paused / run over". The same
list under-includes in survival: survival HUD root, raid banner and
`#use-btn` all stay painted in "clean" photo shots (live view only —
`saveShot` captures the canvas alone, game:5328-29, so saved PNGs are
clean while the player's screen is not).

### 2. Toasts and the global error line paint under every modal (and the error line is `display:none` in survival)

`#toast` has no z-index (index:35-38); `.overlay` is z-8 (:77) and
later in DOM. `toast()` (game:5369-73) only sets opacity — any toast
fired while title/pause/over/credits is open renders dimmed under the
`.58` backdrop/panel: e.g. keyboard **T** time-of-day while paused
(handler :3994 doesn't guard `paused`; toast :5305), mute toggles,
vehicle-refusal feedback (pause lane already flagged this). Worse,
the boot error shim writes into `#hud-veh` inside `#hud`
(index:232-47) — under the z-8 title at boot, and in survival `#hud`
is `display:none !important` (index:110-13), so the "every failure
says so in the HUD" promise (index:233) is void in exactly the
survival+title states. Buried ≠ invisible for toast (it peeks, dimmed,
outside the panel), but the survival error line is genuinely gone.

### 3. Survival build palette and needs panel: same tier, same anchor

`#build-palette` is fixed bottom:104px/left:10px, width:216px, z-7,
opaque (game:5007-09). `.sh-needs` is absolute bottom:108px/left:12px,
width:196px inside the z-7 survival root (survival_hud:96-98). Both
show simultaneously in survival build-at-base (the palette's main
case, game:5139,5174). Equal z → DOM order decides: survival root is
appended at `initSurvival` after the palette's top-level append, so
the translucent needs panel paints *over* the palette's top-left
corner; flip the init order and the opaque palette buries needs
instead. Either way one panel visually merges into the other; clicks
still reach the palette (needs inherits `pointer-events:none`), so
it reads as mud, not as a clean refusal. The centred `.sh-prompt`
(survival_hud:119-24, bottom:232px) also crosses the palette's upper
region on a 390px phone (palette max-height:48vh from bottom:104px).
The index comment at :105-09 shows the toast slot was hand-cleared
of the palette; the needs/prompt slots were not.

### 4. Inverted top layer: raid banner (z-30) floats over modal panels

`#raid-banner` (game:4739-43, top:210px, width:min(92vw,560px)) outranks
every overlay. `raidSay` (:4746-53) fires it mid-play on purpose —
stack reads objective → toast(172px) → banner(210px), comment :4732-36
— but nothing hides it on pause/result: `pauseGame` doesn't touch it,
and `finishSurvivalDeath` deliberately leaves a resolved raid's banner
up *over* the over-panel (:6108, "the banner speaks for itself").
`pointer-events:none` keeps panel buttons clickable, but banner text
at top:210px sits across the centred panel's upper body on phones —
the modal's heading/stats are the buried party here. The z-30 survival
fallback error (survival_hud:473-76) has the same rank with no
coordination; today they don't overlap (top:210px vs bottom:10px),
which is luck, not design.

### 5. No token scale: the z-7 tie cluster and credits-over-modal are DOM-order accidents

Five layers share z-7 (§2a) and four share z-8; every tie resolves by
append order, which is scattered across three files and two load
paths (static HTML, module top-level, `initSurvival`). Concrete
exposures: credits-over-pause works only because `#credits` is DOM-last
(index:220) *and* its close handler merely removes `open`, revealing
the still-open panel beneath (:282-83) — any future code that opens
another overlay after credits buries credits with no error. In
survival, `#build-btn` (top:62px, right:164px, game:5003) renders
beside the haul panel (top:10px, right:12px, survival_hud:71-76) whose
phone-width footprint reaches roughly the same x-band — adjacent at
best, colliding at worst (needs screenshot proof, §5). And
`#save-shot-btn` at z-9 reads as "above modal" but is unreachable
there (§2a), so the numbers currently communicate a hierarchy the
CSS doesn't enforce.

## 4. Slices (proposed, not implemented)

### S — one-file-ish, do first

- **Photo guards:** call `setPhotoMode(false)` at the top of
  `pauseGame`/`finishRun`, mirroring `enterBuildMode` (game:5148);
  add `#rsw-survival-hud, #raid-banner, #use-btn` to the photo hide
  list (:4186-92). ~5 lines, kills risk 1 both directions.
- **Build-mode needs rule:** extend `body.build-mode` CSS
  (game:4999) with the palette's survival sibling, e.g.
  `body.build-mode #rsw-survival-hud .sh-needs, … .sh-prompt
  {display:none}` — one line mirroring the existing `#pad` rule,
  kills risk 3 without moving either panel.
- **Toast tier decision:** give `#toast` an explicit tier. Cheapest
  honest option: `z-index:9` (modal+1, pointer-none already) so
  pause-context feedback reads over the dim; accept it covering the
  panel's top-centre briefly, or route pause-context messages to a
  new in-panel status line. Either is a decision §5 screenshots must
  ratify — do not silently pick.

### M — one owner for the scale

- **Token scale:** `:root` tiers in index.html (`--z-minimap:6;
  --z-hud:7; --z-modal:8; --z-modal-top:9; --z-alert:30` — or a
  10-based ladder if room to grow), consumed by the JS inline styles
  via `var()` (cornerButton, palette, minimap, banner, survival root,
  save button) instead of literals. Assign *distinct* tiers inside
  today's z-7 cluster per §3.3/§3.5 findings (e.g. palette above
  survival chrome, corner buttons below haul) so paint order stops
  depending on append order.
- **Credits tier:** `#credits` gets `--z-modal-top` explicitly;
  document "close reveals the panel beneath" as the contract.
- **Banner vs modal rule:** raid banner drops to modal-tier-minus
  while any overlay is open (or `pauseGame`/`finishRun` hide it like
  `finishSurvival` already does, game:6067) — pick one, encode it in
  the token, note the deliberate death-path exception (:6108) if kept.

### L — only if S+M land

- **Layer container + escape hatch:** mount all dynamic layers under
  one explicitly-ordered container; split the survival root so its
  intro/alert children can rank above modal while its chrome stays
  at hud tier (today the root context caps everything, §1).
- **Static gate:** a script that parses the three files and fails on
  any new literal `z-index` not drawn from the token set, and on any
  new fixed/inset-0 layer without a declared tier.

## 5. Proof bar — mode screenshot matrix (not run in this lane)

Static audit only: every paint claim above is CSS-spec inference
(positioned + z-index + DOM order), no browser was opened. Before any
slice is called done, capture **page screenshots** (DOM-inclusive —
canvas `toDataURL` shots cannot see this bug class, game:5328) at
390×844 (phone, primary) and 1280×800, for:

| # | State | Must show (topmost → readable) |
|---|---|---|
| 1 | Title (boot, incl. injected boot error) | Title panel; error text readable *in* the panel or above dim — not behind it |
| 2 | Skate timed play | HUD, combo, minimap, corner buttons, pad; toast slot clear |
| 3 | Paused (skate + survival) | Pause panel only; T/mute/refusal feedback visible or in-panel; no raid banner across panel text |
| 4 | Credits over title, credits over pause | Credits on top by tier; Close reveals the right panel beneath |
| 5 | Survival play | Survival chrome; no skate HUD remnants; `#use-btn` clear of prompt |
| 6 | Survival build at base | Palette fully legible, needs/prompt not merged into it; save-state line visible (game:5016-19) |
| 7 | Survival raid night | Banner under toast slot, no overlap with objective/clock/haul |
| 8 | Photo × skate / × survival | Only scene + save button + photo button; no survival chrome, banner, or use-btn |
| 9 | Photo → P, photo → app-switch, photo → timer expiry | Pause/result panel actually visible on return (risk 1 regression cells) |
| 10 | Result (skate + survival death, raid-resolved) | Over panel readable; banner-over-panel only if the §4 exception is kept, and then not covering heading/buttons |

Pass = each cell's expected top layer is the one painted on top, no
two opaque panels occupy the same anchor, and no feedback text
(toast/error/banner) is dimmed-under-modal or covering modal text.

# SWARM3 dawnz — dawn intro z-order + pointer-transparency audit (2026-12-14, HEAD `726782d`)

Scope: junction `rogersville-world` only; HEAD verified this pass
(`git rev-parse --short` = `726782d`). Static grep/read of `index.html`,
`web/survival_hud.js`, `web/game.js`, `web/scavenge.js`. Cloud/light: no
browser, **no code edits**. Inputs: `SWARM3_20261214_dawnbuild.md` #7 (the
seed finding), `SWARM3_20261214_skyhoist.md` (deferred-to-exit flush spec,
hunks A–E), `SWARM3_20261214_overlays.md` §2–3 (line numbers there are an
older HEAD; re-verified below at `726782d`), `SWARM3_20261214_notify.md`
(funnel not landed — `raidSay` still double-renders, `game.js:4772`).

## Verdict

**Conditional FAIL.** The dawn-frame defect is real but latent: at
`726782d` dawn-in-build is clock-unreachable (forced exit at `day01 ≥ 0.8`,
`game.js:6495`, ≥24 s before wrap — `dawnbuild.md` proof), so the intro
over the palette today needs a probe jump or a future reachability change.
But the root cause — survival root `z-index:7; pointer-events:none` tied
with the palette at z7 and appended last, so every HUD child paints over
interactive elements it cannot block — is **live in two other forms**:
the needs/prompt panels paint over palette buttons in *every* survival
build session, and the skyhoist flush as spec'd re-opens the hole via
build re-entry during the flushed intro. Skyhoist hunks A–E fix the
dawn frame; they do not fix intro×build coexistence. S below closes both.

## Glossary (6)

| Term | Meaning |
|---|---|
| Blind tap | A tap whose visible target differs from its hit target: the topmost painted element is `pointer-events:none`, so the event reaches the interactive element underneath |
| Z7 tie | Five unrelated layers share `z-index:7` (`#use-btn`, corner buttons, `#build-palette`, survival root); paint order = DOM/append order, not intent |
| Pending dawn | Skyhoist's captured `{day, lines, hadReport}`: dawn committed in build, intro/toast/consume deferred to build-exit (`skyhoist.md` §2.2–2.3) |
| Stacking-context trap | The survival root is a z7 stacking context (`survival_hud.js:34-36`): no child z-index can ever lift intro/toast/needs over a z8 overlay or a z7 sibling appended later |
| Modal scrim | The alternative intro design: `.sh-intro` with `pointer-events:auto` (or detached at z9+), absorbing all taps for the card's 6 s — blocks blind taps by blocking taps |
| Dawn commit | The ungated wrap block `game.js:6465-6492`: day++, refill, flag reset, report intro+consume (`:6483-6490`), dawn toast |

## 1. Stacking audit (HEAD `726782d`, bottom → top)

### 1.1 Tier table

| Tier | Elements | Defined | Pointer-events | Notes |
|---|---|---|---|---|
| auto | canvas; `#hud`+`#manual-meter`; `#toast`; `#hint`; `#credit`; `#cmp-info`; `#pause-btn`; `#pad` | `index.html:13-64`; `game.js:2452-2459` | none, except `#pad .grp` auto (`index:65`), `#credit button` auto (`:49`), `#pause-btn` default auto | Survival hides `#hud/#hint` etc. (`index:110-113`); `#toast/#pad/#credit/#pause-btn` stay live |
| z6 | `#minimap` | `game.js:2055-2062` | none (`:2060`) | `display:none` in survival (`index:112`) |
| z7 tie | `#use-btn` (static DOM) → `#photo-btn/#tod-btn/#build-btn` (append `:4223/:5023`) → `#build-palette` (append `:5031`) → `#rsw-survival-hud` root (append last) | `index:115-119`; `game.js:4221-4222`, `:5027-5031`; `survival_hud.js:35` | auto (buttons/palette) vs **none (whole root)** | Photo/tod hidden in survival (`index:110-113`). Root appended by `initSurvival()` `game.js:6918,7029` → `survival_hud.js:321`, after the palette's top-level append — root wins the tie. Flip init order and the opaque palette buries needs instead: order is load-bearing, untested |
| z8 | `.overlay` ×4 (title/pause/over/credits) | `index:73-78` (DOM `:149,166,206,220`) | auto (default) | Modal tier: above all z7 incl. intro/palette. Timers under it keep burning (§3 T9) |
| z9 | `#save-shot-btn` | `game.js:4228-4234` | auto | Visible only in photo mode, which hides overlays+palette (`:4204-4210`) — rank unreachable |
| z30 | `#raid-banner`; survival fallback error | `game.js:4759-4764`; `survival_hud.js:472-476` | none (`:4763`, `:475`) | Above modal: banner text paints over pause/result panels (visual only). Fallback exists only if HUD construction throws |

Inside the root (one stacking context, DOM order = paint order,
`survival_hud.js:320`): clock → haul → objective → needs → prompt →
toast → **intro** → error. Intro therefore paints over needs/prompt/
toast; error (bottom:10px, `:154-159`, shown via `fail()` `:240-244`)
paints over intro but stays trapped at root z7.

### 1.2 Pointer-events inventory — survival-visible elements at 390×844

Root declares `pointer-events:none` (`survival_hud.js:36`) and **no child
re-enables it** (grep: the only other declaration in the file is the z30
fallback, `:475`). Every child below is transparent; whatever interactive
element sits under its paint rect receives the tap.

| Element | Anchor @390px | Paints over (interactive) | Class |
|---|---|---|---|
| `.sh-intro` inset:0 + panel max-w:430 (`:133-145`) | Full screen dim `.22`; panel centred, ~354 wide, height grows unbounded with report lines (max ~9 lines, `game.js:4939-4944`) → roughly y207–637 worst case | Canvas placement area + palette grid (T1/T2) | **Dawn defect** |
| `.sh-needs` 172px, bottom:104 (`:95-99,167`) | x12–184, y≈652–740 | Palette bottom rows: lower grid row + Rotate/Remove/Gate (`game.js:5107-5113`) | **Live every build (T5)** |
| `.sh-prompt` bottom:218, centred nowrap (`:119-124,169`) | y≈592–626, x≈100–290 when shown | Palette mid-grid (x≤226 part); canvas aim (x>226) | Live in build when near a node (T6) |
| `.sh-haul` top-right (`:71-76,163`) | x≈246–378, y10–≈83 | `#pause-btn` (x330–378, y10–58, `index:57-59`) almost exactly | Live blind pause (T7) |
| `.sh-objective` top:92, w:78vw (`:86-94,166`) | x43–347, y92–≈134 | `#build-btn` bottom strip (y92–106 of its 62–106 box, `game.js:4221`) | Minor (T7) |
| `.sh-clock` top-left (`:49-53,161`) | x12–≈124, y10–≈78 | Canvas aim only | Benign |
| `.sh-toast` top:30% (`:126-132`) | y≈223–283 centred | Canvas; palette top edge only if palette short | Benign (dawn toast `:6491` lands here) |
| `.sh-error` bottom:10 (`:154-159`) | y≈800+, centred | `#pad`/`#credit` zone (palette ends y740) | Benign |
| `#raid-banner` top:210, w:min(92vw,560) (`game.js:4760-4763`) | x16–374, y210–≈270 | Intro panel top (long reports), objective/toast band, overlay panel heads; palette top (≈360) not reached at 844 | Visual bury + tap-through (T8) |
| `#toast` (global) survival top:172 (`index:35-38,114`) | y172–≈210 | Canvas; sits *under* root z7, so intro scrim dims it during cards | Benign/muddy |

Palette geometry for reference: fixed left:10, bottom:104, width:216,
`max-height:48vh`, `overflow-y:auto` (`game.js:5027-5030`); content
(site switch 44 + lines + repair 44 + 4-row grid + Rotate/Remove/Gate
row, `:5040-5114`) ≈380px tall → top ≈y360 at 844, scrolling on shorter
viewports. Needs (bottom:104, left:12) and palette (bottom:104, left:10)
share the same anchor by construction — the overlap is not incidental.

## 2. Blind-tap scenario traces

Canvas hit path shared by T1–T4: `pointerdown` on canvas records
`buildTap` iff `buildMode` (`game.js:4115`); `pointerup` within 10px /
350ms places or selects (`:4149-4164` → `basePlaceAt` `:4154`, wallet
charged `:4428` after revalidation `:4415`); drags aim the ghost
(`:4137-4141`). The root never appears as target, so `elementFromPoint`
at any intro/panel/needs point returns canvas or the palette button
underneath — that is the mechanical proof, no browser needed.

- **T1 — Dawn-in-build canvas placement (latent).** Probe-enter build,
  arm a piece, jump `cycle` to wrap (`dawnbuild.md` §4): dawn commit
  shows intro (`:6485`) and consumes the report same-frame (`:6488-6489`).
  Tap canvas inside the panel footprint → placement fires under the
  damage report being read; wallet charged, report gone from store.
  Clock-unreachable today (`:6495` exit precedes wrap); live the moment
  reachability changes.
- **T2 — Dawn-in-build palette activation (latent).** Same window, tap
  where the panel covers a grid button → click arms that ghost
  (`:5090-5094`), or fires Rotate/Remove/Gate/Repair/Switch
  (`:5047,5073,5111-5113`) invisibly. Refusal toasts go to global
  `#toast` (z-auto, under the root) at y172 — muddy under the intro scrim.
- **T3 — Re-entry during flushed intro (new hole in skyhoist as spec'd).**
  Post-skyhoist: exit build → `flushPendingDawnUi()` shows the 6s intro
  while the player still stands at the site, hammer button visible
  (y62–106, clear of the panel). Re-entering build within 6s (hammer or
  B) reopens the palette **under the still-on intro** → T1/T2 recur.
  Skyhoist P2 tests re-exit not re-showing the report; it never taps
  during the flushed window. Deferral moves the coincidence, entry
  re-creates it.
- **T4 — Start intro × build entry (probe/teleport only today).**
  `startSurvivalMode` intro (`:5975/5977`, 5–6s); entering build inside
  the window (spawn is at the entrance, so legit play can't reach a site
  in time) reproduces T1/T2. Same fix as T3.
- **T5 — Needs over palette (live, no dawn needed).** Every survival
  build session: needs panel (translucent, root-on-top) covers the
  palette's bottom-left ≈172×88px. Taps there fire Rotate/Remove/Gate
  or lower-grid buttons through the health/stamina bars; conversely a
  tap meant for the canvas at that screen spot hits the palette (auto)
  instead. Two-sided confusion, persistent.
- **T6 — Prompt over palette (live).** Search prompt shows in build
  (callback `game.js:6930`, no buildMode check in `scavenge.js`) across
  the palette mid-grid; taps fire the button under the prompt text.
- **T7 — Haul over pause, objective over build-btn (live, minor).**
  Pause glyph buried under haul numbers but tap still toggles pause
  (`:4091-4094`) — reads as flakiness, and a second tap lands on the
  z8 pause overlay (safe direction). Build-btn loses its bottom ~14px
  strip to the objective band; top 30px still workable.
- **T8 — Banner over intro/modal (live visual, tap-through).** Banner
  (z30) crosses the intro panel top on long reports and pause/result
  panel heads; `pauseGame` never hides it (`:6005-6015`) and its timer
  burns under pause (`:4771`). Enter build within a telegraph's 4.5s
  (`:4941,4958`) and banner text sits over the build canvas-aim area.
  Post-skyhoist hoist (§2.4 there) makes banner-in-build routine —
  acknowledged there as intent; it remains tap-through.
- **T9 — Pause during intro (safe direction, UX loss).** Overlay z8
  blocks all taps (no blind placement), but intro timers burn buried
  (`survival_hud.js:441-447`); resume after 6s and the consumed report
  (`:6488-6489` / start-path `:5971-5972`) is unrecoverable.

## 3. Top risks

1. **Live palette bury (T5/T6).** Not latent, not dawn-gated: needs and
   prompt paint over palette buttons in every survival build at 390px,
   taps pass through. This is the same root cause as the dawn defect
   with none of the reachability excuses.
2. **Skyhoist flush re-entry hole (T3).** Landing hunks A–E alone
   converts a latent probe-only defect into a reachable one: flushed
   intro + hammer at the same site. Must land with the enter-build
   guard (S2) or not at all.
3. **Consume-before-read compounds T1/T2.** `lastReport` cleared
   store+memory the frame the intro shows (`:6488-6489`); a blind spend
   under it cannot be undone by re-reading. Skyhoist deferral fixes the
   timing in build; T3/T4 remain exposed until S2.
4. **Banner inversion (T8).** z30 over modal + intro, double-rendered
   via global toast (`:4772`, notify lane's S deletes), timer burns
   paused. Post-hoist it also becomes a build-mode surface.
5. **Append-order fragility.** The whole z7 order rests on
   `initSurvival` running after palette creation (async town load,
   `game.js:7029`). Any refactor moving HUD creation earlier silently
   flips needs/palette/intro paint with no test to catch it.

## 4. Slices

**S — skyhoist + two guards (~35 lines, no schema).**
- **S1:** Skyhoist hunks A–E verbatim (`skyhoist.md` §2): capture
  pending dawn in build, flush intro/toast/consume at first non-build
  play frame (palette already `display:none`, `:5196`), dawn
  `refreshPalette()`, `setProgress`+telegraph hoist. Kills T1/T2
  dawn-frame.
- **S2 (new, closes T3/T4):** dismiss-on-enter. Add `hud.introDismiss()`
  (clear `introTimers`, remove `sh-on/sh-fade`; `survival_hud.js:425-448`
  area, ~8 lines) and call it in `enterBuildMode()` before
  `buildMode = true` (`game.js:5179`), only when survival HUD is up.
  Explicit build entry = player done reading; report was already
  consumed at flush, so no double-show. (Refusing entry with a toast
  for ≤6s is the boss alternative — worse UX, pick dismiss unless boss
  wants read-first.)
- **S3 (closes T5/T6, 1–2 lines):** extend `buildStyle`
  (`game.js:5019`) — `body.build-mode #rsw-survival-hud .sh-needs,
  body.build-mode #rsw-survival-hud .sh-prompt {display:none}`.
  Tradeoff named: health/hunger invisible during build (no combat runs
  in build today; nightfall force-exits by 0.8) and search prompt
  hidden while searching-in-build stays allowed (`dawnbuild.md` #8,
  intent still undecided — hiding the prompt there is honest either
  way). Specificity beats the HUD's own style regardless of append order.
- **S4 (opportunistic, 1 line):** haul offset in survival mode so the
  pause glyph shows: `body.survival-mode #rsw-survival-hud .sh-haul
  {right:calc(60px + env(safe-area-inset-right,0px))}` in
  `survival_hud.js` CSS. Closes T7's haul half; objective/build-btn
  strip left for M.

**M — tiers + intro semantics (after notify funnel lands its slot work).**
Token scale (`--z-*` in `index.html:9`, consumed by JS inline styles):
chrome (survival root) below palette below corner/use buttons below
modal below alert. Palette-above-root makes S3's hide unnecessary
(needs then paints under the opaque palette — effectively hidden in
build, but by tier not by append order). Freeze intro timers while
`buildMode` or any `.overlay.open` (tick-driven, like notify's freeze)
so T9 stops burning cards under pause. Banner drops to alert≤modal+1
with hide-on-pause (or notify P1 slot). Add `introDismiss` to the
`__rsw` probe surface for the proof below.

**L — only on product decision.**
Modal-scrim intro (Design B): detach `.sh-intro` to body at z9,
`pointer-events:auto`, panel `max-height:82dvh; overflow:auto` (fixes
unbounded height too). Guarantees no blind tap ever, at the cost of
no drag-look/pause-tap during the 6s card in field play. Needs boss
call; S+M make it unnecessary. Static z-literal gate (parse the three
files, fail on undeclared tiers) per `overlays.md` §4-L.

## 5. Proof bar (boss/browser turn — dawn-exit tap test)

Hooks: `__rsw.toggleBuild()` (`:5262`), `__rsw.buildMode()` (`:5261`),
`__rsw.survival.cycle` assignment (`:6960`), `__rsw.setSurvivalDay` /
`runRaidNow` / `survivalStore()` (`:5271,5276,5278`), wallet via
`#build-palette` invLine text (`:5118`).

**Dawn-exit tap test (the headline).** Survival at site, report seeded
(`setSurvivalDay(4)` → `runRaidNow()`), build entered, fence armed,
wallet recorded:
1. Jump `cycle = dayLengthFor(4) − 0.3` → dawn commits. **GREEN (S1):**
   still building, palette visible, intro `sh-on` absent,
   `survivalStore().lastReport` intact, `invLine` == wallet.
2. Tap canvas centre (inside where the intro panel would paint) →
   placement fires *visibly*: piece count +1, wallet −cost, `invLine`
   updates. Tap a palette button (e.g. garden_plot) → arms visibly
   (`aria-pressed`, `:5141`). These are intentional now — no intro
   covers either.
3. `toggleBuild()` exit → intro appears once with captured `DAY N`
   title (≤1 frame delay), toast once, store consumed after.
4. During flushed intro: tap canvas → camera drag only, **no**
   placement (buildMode false). Tap hammer/B to re-enter → intro
   dismissed same frame (S2), palette fully visible; tap canvas →
   placement visible, wallet consistent. Exit again → intro does
   **not** re-show.
5. Screenshot 390×844 at steps 1, 3, 4: palette buttons legible with
   no needs/prompt merged over them (S3), haul clear of pause glyph (S4).

**Pre-fix RED (today):** step 1 shows intro `sh-on` over palette with
`elementFromPoint(panelCentre)` returning canvas/palette button (not
the intro), `lastReport === null` same frame; step 2's tap places while
the panel covers the tap point — wallet drops with the report unread.
Step 4's re-entry has no dismiss today (probe-only path, T4).

**Regression cells:** (a) non-build dawn byte-identical (intro same
frame, consume, toast); (b) survival build at 390px: Rotate/Remove/Gate
row fully readable, no needs/prompt paint over palette; (c) pause during
intro → resume: card state per M freeze or accepted burn (screenshot
either way, no blind tap possible under z8); (d) telegraph in build
(post-hoist): banner readable once (after notify S dedupe), palette
buttons under its band still hit-test to themselves.

Skipped / not checked: no browser run (cloud/light brief) — all paint
claims are CSS-spec inference from positioned+z+DOM order; exact pixel
rects are arithmetic at 390×844 (Safari's shorter visible height makes
the palette scroll and shifts the panel centre, but every anchor above
is fixed-px so overlap conclusions hold); `base.js` ghost internals
beyond the named hooks; photo-mode×survival reachability; server/phone
performance of the S additions (DOM writes only on mode changes).

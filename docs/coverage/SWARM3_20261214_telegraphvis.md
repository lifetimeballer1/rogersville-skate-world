# SWARM3 2026-12-14 — Raid telegraph visibility across modes audit

> Cloud/light lane: static audit only — **no browser run, no code edits**.
> Via junction `rogersville-world`, game HEAD `52dbde2` (verified this pass:
> `git rev-parse --short HEAD` → `52dbde2`). Inputs: raidpreempt lane edge
> cases E2/E3/E7/E8 (`SWARM3_20261214_raidpreempt.md:153-166`), raidflow
> telegraph telemetry at p=0.5/0.75 (`SWARM3_20261214_raidflow.md:69,71`),
> toastq surface inventory (`SWARM3_20261214_toastq.md:40-50`). This doc owns
> only **which surfaces paint, hide, burn, or leak in each mode** at the
> dusk (`p=0.75`) telegraph moment. Line refs are HEAD `52dbde2` unless noted.

## Verdict: CONDITIONAL — reliable only in plain survival play

The telegraph has three surfaces (banner + `#toast` duplicate + objective
hold). In ordinary survival play all three paint. In every other mode at
least one surface hides, burns, or leaks — and the mode the player is most
likely to be in at dusk, **build mode, suppresses the telegraph entirely**
(the tick is gated out of the build branch, `game.js:6514-6518`) and then
compresses both telegraphs + resolution into one unreadable frame at the
forced `p≥0.8` exit. Pause burns the 4.5 s banner timer under the z8 panel
while the banner (z30) paints over the panel's buttons. Photo and compare
leak the banner/objective into views designed to hide HUDs — visibility
there is accidental, not designed, and asymmetric between keyboard and
touch. Ship-blocking only for the build-at-dusk case; the rest are
S-slice fixes in existing CSS/timer code.

## Glossary (6)

- **Telegraph** — the Golden (`p≥0.5`, `game.js:4957-4964`) and Dusk
  (`p≥0.75`, `:4965-4981`) warnings: `raidSay(text, 4.5)` plus an objective
  hold. Resolution line (`:4949-4950`, 6 s) uses the same channel.
- **Banner** — `#raid-banner`, inline-styled `position:fixed; top:210px;
  z-index:30; pointer-events:none` (`:4777-4784`); shown/hidden by
  `raidSay`'s `setTimeout` (`:4786-4793`), which also fires the duplicate
  `toast(text, secs)` (`:4792`).
- **Objective hold** — telegraph text parked in `raidObjectiveHold`
  (`:4962,4979`), re-asserted every 200 ms by `updateSurvivalHud`
  (`:5607`) into the survival HUD objective slot; cleared only at dawn
  wrap (`:6496`) and run start (`:5975`) — never flipped at resolution.
- **Mode** — `state.mode` (`loading→title→play↔paused→over`, `:90`) plus
  three overlapping flags that are *not* modes: `buildMode`, `photoMode`
  (body class), `compare.active` (which itself forces `mode='paused'`).
  Visibility rules key off different switches, which is the root problem.
- **Burn** — a surface's timer expiring while the surface is hidden,
  covered, or off-attention, so the message is gone when the player
  returns. Banner burns on wall-clock `setTimeout`; `#toast` burns on
  `tickUi` (`:5612-5616`), which `frame` calls unconditionally
  (`:6998`, dt capped at `:6986`) — **including under pause** (corrects
  raidpreempt E7's "toast timer freezes": it does not at HEAD).
- **Leak** — a surface remaining visible in a mode whose contract is
  "no HUD" (photo) or "inspection only" (compare).

## Per-mode visibility matrix (survival raid night, dusk p=0.75)

Canonical geometry (390×844): objective top ~92 px, 2-line clamp
(`survival_hud.js:94`, phone width `:166`); `#toast` top 172 px in survival
(`index.html:114`); banner top 210 px (`game.js:4780`); palette
`bottom:104px; width:216px; max-height:48vh; z-index:7` (`:5047-5050`),
top edge ≈335 px at full height; overlays z8 (`index.html:73-78`); survival
HUD root z7 (`survival_hud.js:35`), `display:none` unless `.sh-on` (`:41`).

| Mode | Banner (z30) | `#toast` dup | Objective hold (surv. HUD z7) | Clock / tick at crossing | Verdict at dusk |
|---|---|---|---|---|---|
| **Survival play** (baseline) | Paints, 4.5 s (`:4978`) | Paints, duplicate (`:4792`) | Paints, persists to dawn (`:5607`) | Runs; tick fires (`:6518`) | ✅ Visible — but triple-rendered; long dusk list truncates in the 2-line objective (`survival_hud.js:94`) |
| **Paused** (`pauseScreen.open`, z8) | **Paints over the pause panel** (z30 > z8), opaque, `pointer-events:none` — covers panel top/buttons visually while taps pass through invisibly | Dimmed under z8 overlay (no z-index, `index.html:35-38`) | Dimmed under z8 overlay, not hidden | **Frozen**: `update()` early-returns `:6205`; a crossing cannot fire while paused | ⚠️ Entry: `pauseGame` first exits build+photo (`:6018-6023,6025-6035`), clock stays frozen, tick fires on resume frame. Dwell: banner+toast **burn** (above) — resume after >4.5 s finds only the dimmed-then-restored objective. No re-show, no badge (raidpreempt badge unshipped) |
| **Photo** (`body.photo-mode`, F key `:4031`) | **Leaks** — `#raid-banner` absent from the hide list (`:4224-4230`) | Hidden (`#toast` in list `:4225`) | **Leaks** — `#rsw-survival-hud` absent from the hide list; clock/needs/haul/`sh-toast` all remain | **Runs** (`mode` stays `play`); crossing fires normally, banner burns 4.5 s in view | ⚠️ Keyboard-F in survival: banner+objective visible (telegraph survives photo *by accident*), but framing view is obstructed and the saved PNG is canvas-only (`:5378-5379`) so the banner never reaches the shot. Touch in survival: photo button is survival-hidden (`index.html:113`) — **unreachable**. In skate, HUD root is never shown, so photo-telegraph = banner leak only (telegraphs are survival-gated `:4956`) |
| **Build** (`buildMode`, palette z7) | **Never fires** — tick gated to the non-build branch (`:6516-6518`); a pre-entry dusk banner keeps burning wall-clock above the palette (no geometric overlap: banner ~210 px vs palette top ≈335 px) | Same: pre-entry toast burns via `tickUi`; no new fire | Shows step text, not a hold — hold is `''` until the tick runs (`:5607` fallthrough) | **Clock runs** (`cycle += cycleDt` unconditional `:6483`, batch2a), but telegraph/resolution/night freeze; entry refused at `p≥0.8` (`:5194-5195`) | ❌ **Missed telegraph.** Crossings at 0.5/0.75 pass silently under the palette (palette also covers `.sh-needs`, same bottom-left corner, z7-vs-z7 DOM-later wins). At `p≥0.8` build force-exits (`:6515`, no toast `:5208-5217`), next frame fires Golden+Dusk+Resolution in one tick — banner text overwritten twice same-frame (`:4961→:4978→:4950`), neither telegraph ever readable. Last-chance window is the full 0.75→0.8 gap **with no warning at all** |
| **Compare** (`compare.active`, forces `paused`) | **Leaks** — paints over the inspection view; entry does not hide it (`:2805-2849`) | Paints at 172 px under `cmp-info` (top 62 px, `index.html:52-56`); entry toast fires 3 s (`:2848`) then burns | Visible (no overlay open: `pauseScreen` is closed `:2828`, HUD root untouched) — stacks under `cmp-info`/banner at top 62/92/210 px | **Frozen** (`mode='paused'` `:2817`); crossing cannot fire during compare | ⚠️ Pre-entry telegraph burns unseen while the player aligns a photo spot (banner is in-frame but off-attention at the exact alignment moment). Exit-resume (`:6037-6055`) restores pose; no banner re-fire. Edge: compare entered *from photo* leaves `photoMode` on — CSS then hides `cmp-info` and `#pause-btn` (`:4226-4228`), so the exit affordance is invisible; build refusal in compare writes to the hidden `pauseBuildHint` (`:5189`) — silent |
| **Title / Over / death** (context row) | Death at `p≥0.75`: resolution fires first (`:6162-6164`), banner **kept** over the over-screen (`:6167`) | Dimmed under z8 | **Gone** — `hud.hide()` at death/finish/stop (`:6168,6128,6009`); root `display:none`, `aria-hidden=true` (`survival_hud.js:334`) | Frozen (not `play`) | ⚠️ Banner-over-death-panel is the one deliberate exception (toastq Risk 3 notes dropping it); the persistent objective fallback is removed at exactly the moment the transient is loudest |

Survival HUD hidden-in-which-modes, answered directly: `hud.show()` only
at `startSurvivalMode` (`:5977`); `hud.hide()` only at stop/finish/death
(`:6009,6128,6168`). It is **never** hidden by pause, build, photo, or
compare — pause merely dims it under z8; build covers its needs panel
geometrically; photo/compare leave it fully painted. (Skate/timed modes
never show it; telegraphs cannot fire there — `state.survival` gate
`:4956`, and the timed branch is unreachable in survival, raidflow mode
matrix.)

## Top 5 missed-telegraph risks

1. **Build-at-dusk suppression + same-frame compression (HIGH).**
   The only mode that blocks the verb the telegraph asks for ("repair
   now" ⇒ build palette) is the mode where the telegraph cannot fire.
   Player enters build at `p=0.7` to pre-repair: clock silently crosses
   0.75 (no banner, no hold, objective shows a scavenging step), then at
   0.8 the palette vanishes mid-tap with no toast and Golden+Dusk+
   Resolution land as one overwritten banner. Decision window
   0.75→0.8 = **10.5 s** (D2–D4, 210 s day, `game.js:99-106`) or **6 s**
   (D5+, 120 s) — entirely unannounced inside build. This is worse than
   raidpreempt E3's "fire late": at HEAD's batch2a clock-runs-in-build,
   the window exists but is invisible.
2. **Pause-under-telegraph burn + panel occlusion (MED).** Pause during
   the 4.5 s dwell: banner paints z30 over the z8 pause panel (buttons
   underneath are tappable but visually covered — invisible affordance),
   both timers burn, resume >4.5 s later shows no transient and no
   receipt except the objective hold. Tab-hide auto-pause (`:4117`
   visibilitychange) worsens it: rAF stops (toast timer freezes) but the
   banner `setTimeout` keeps wall-clock burning in the background.
3. **Photo channel split + touch unreachability (MED).** Photo hides
   `#toast` but leaks banner + the entire survival HUD — the duplicate
   disappears, the primary obstruction stays, in direct contradiction of
   the stated intent ("hides every HUD overlay", `:4200`). Touch
   survival players cannot enter photo at all (button survival-hidden);
   keyboard players get a different visibility contract. Any future
   "fix" that adds `#rsw-survival-hud` to the hide list without a timer
   change converts today's accidental visibility into a total miss for
   crossings that fire during photo (clock keeps running).
4. **Compare attention-burn (MED).** Compare freezes the clock (safe)
   but not the dwell: a telegraph fired just before entry burns its
   4.5 s while the player's attention is contractually on photo-spot
   alignment, with `cmp-info` + toast + banner + objective stacked in
   the top 210 px. Compare-from-photo additionally hides its own exit
   button/info via leftover `photo-mode` CSS.
5. **Objective fallback fragility (MED).** The only persistent receipt
   truncates long dusk perimeter lists (2-line clamp, 78 vw phone
   width), is never flipped to the outcome at resolution (stale
   "Repair now" all night — `raidObjectiveHold` has no resolution-site
   write, grep-verified), is removed by `hud.hide()` on death, and has
   no live region (banner has no aria at all; HUD root is
   `aria-hidden=false` while shown `:328` but role-less/non-live, so SR
   gets nothing announced — the only `aria-live` in the area is
   `pauseBuildHint`, `:5170`, for build refusals).

## Slices

### S — hours, existing CSS/timers only

- **S1 Photo list decision (one list, `:4222-4232`).** Add
  `#rsw-survival-hud` so photo is actually clean in survival; *keep*
  `#raid-banner` exempted deliberately **and** freeze its timer while
  `photoMode` (S2) — documented exemption, not leak. Boss call: if clean
  photo outranks warning, hide the banner too and accept S2-freeze +
  objective-on-exit as the receipt. Either way the choice becomes
  explicit in the one list.
- **S2 Banner dwell follows mode, not wall clock.** Replace/augment the
  `setTimeout` hide (`:4791`) with tick-driven dwell (same regime as
  `tickUi`/`messageTimer`, paused when `mode!=='play'` or `photoMode`
  or `compare.active`, remaining-time preserved across pause/resume —
  raidpreempt E7's "no resurrection" rule still applies to *stale*
  text: freeze preserves remaining dwell of a *live* telegraph only).
  Fixes pause-burn, tab-hide burn, compare burn in one mechanism.
- **S3 Hoist the telegraph tick out of the build gate.** Move
  `raidTelegraphTick(day01)` above the build branch (`:6514-6518`) so
  Golden/Dusk fire (banner paints above palette, objective hold sets)
  while the clock runs in build; keep resolution gated to build-exit
  (`:6519-6521` unchanged) so allocation still applies to the layout
  as-built. Add the resolution flip: set `raidObjectiveHold` to the
  outcome summary beside `:4949` (raidflow S1). Kill the silent
  palette vanish: `exitBuildMode` at `p≥0.8` (`:6515`) gets the
  existing refused-entry copy (`:5195`) as a toast.
- **S4 Compare entry hygiene.** `compareSpot` (`:2805`): exit photo
  first (`setPhotoMode(false)`, mirrors build entry `:5198`) so
  `cmp-info`/exit button can't be CSS-hidden; with S2's freeze, banner
  dwell simply waits out the inspection.

### M — days

- **M1 Pause-panel raid receipt.** While paused with a live hold, render
  `raidObjectiveHold` inside the pause panel (polite live region,
  pattern `:5170`) — the receipt pause currently lacks; banner z30
  exemption under overlays dropped to toastq's modal-holding rule
  (P1 paints at z9 slot only, panel buttons never covered).
- **M2 Build-window countdown line.** Palette header (reuse
  `saveLineEl` pattern `:5056-5059`) shows "Night falls — build closes
  in Ns" during `p∈[0.75,0.8)`, from the same `day01` already computed
  at `:6513`. Makes the last-chance window a visible deadline instead
  of a trapdoor. (Composes with raidpreempt Option B badge if the
  quota card ships.)
- **M3 Visibility probe.** `__rsw.visibility()` snapshot (banner
  display/text, toast opacity, objective text, computed display of HUD
  root/palette/`cmp-info`, timer remaining) so the proof bar below is
  one call per mode instead of DOM spelunking per lane.

### L — multi-day

- **L1 Unified notify funnel** (toastq M/L): one tick-driven queue with
  per-mode visibility contract — P1 raid paints in play/build/photo-
  exempt, holds under pause/compare, never duplicates across slots;
  `raidSay`'s inner `toast()` (`:4792`) deleted. This audit's matrix
  becomes the funnel's acceptance table.
- **L2 Mode-matrix regression harness**: scripted 390×844 captures +
  DOM/computed-style asserts for every cell below, run in CI with the
  probe seeds (`forceRaidNight`, `survivalDay`, `raidBanner` `:5292-5294`).

## Proof bar — dusk (p=0.75) in each mode

Harness: one browser context, 390×844, survival Day 4 (`game.js:99-100`,
210 s day), raid night, ≥1 damaged perimeter piece; park at `p=0.74`.
For each cell: enter the mode, advance across 0.75, capture screenshot +
`__rsw.visibility()`/DOM asserts at crossing, at +5 s, and after exiting
the mode. **Pass:** the dusk text is readable (banner visible ≥4.5 s of
*uncovered* dwell, or frozen-and-restored) in every mode, exactly once
per surface class, with no surface painting over pause-panel buttons.

| # | Cell | Assert |
|---|---|---|
| V1 | Survival play (baseline) | Banner `display:block` text = dusk string; objective = same; toast duplicate acknowledged (known, toastq S) |
| V2 | Pause *before* crossing, resume after | No fire while paused (flags false); fires on first frame after resume; banner full dwell |
| V3 | Pause *during* dwell, resume at +6 s | **Fails today**: banner expired, toast expired, banner-over-panel screenshot at pause. Pass = frozen dwell restored on resume, panel buttons never covered |
| V4 | Photo (F key, survival) | Photo CSS state recorded per surface; decide S1 expectation first (exempt-banner vs clean). Screenshot must show no *undocumented* surface. Touch entry noted N/A in survival |
| V5 | Build entered at `p=0.70`, crossing inside build, exit at 0.8 | **Fails today**: no fire in build; at exit exactly one banner text (resolution), Golden/Dusk overwritten. Pass = dusk fired in build (S3), palette-close toast shown, objective flipped to outcome |
| V6 | Build entered *after* dusk fired | Banner dwell survives entry (freeze per S2, not wall-burn); palette top edge does not intersect banner rect (assert bboxes) |
| V7 | Compare entered before crossing; lifted after | No fire during compare; fires after resume. Diagram: `cmp-info` visible, exit button visible (no photo CSS carry-over) |
| V8 | Compare entered *during* dwell | Banner not burned unseen: frozen (S2) or hidden-by-design with objective receipt; alignment view unobstructed after +5 s |
| V9 | Death at `p≥0.75` (context) | Banner-over-over-screen is the documented exception only; objective loss recorded, report persisted |

Acceptance greps at patch time: `raidTelegraphTick` call sites outside
the non-build branch exactly one; hide-list contains
`#rsw-survival-hud`; no `setTimeout` hide remains in `raidSay`; 
`raidObjectiveHold` written at resolution; telegraph copy strings
byte-identical to `:4960,4972-4976`.

Skipped by construction (cloud/light): no browser/device run this pass —
every claim is code/CSS arithmetic from the cited rects and gates, not
measured pixels; tap-vanish/banner-over-button frequencies, SR
announcement behaviour, and the photo-from-compare CSS carry-over are
unverified until V3–V8 run on device. S3 must not ship on this doc alone
without V5.

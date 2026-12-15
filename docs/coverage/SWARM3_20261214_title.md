# SWARM3 2026-12-14 — Title screen + main menu first impression (code audit)

Scope: `index.html` title overlay/panel + `web/game.js` title wiring at HEAD
85415a4 (`startRun`, loading→title transition, best-score persistence, photo-spot
entry/exit, Enter key, credits openers). Code-only audit (CLOUD/LIGHT: no
browser run) — every phone claim is marked **inferred** until the 390×844
proof steps at the end are run on a real phone.

## Verdict: CONCERNS — a complete menu behind a phone-invisible town, with a dead-tap loading state

The title panel is functionally complete: all five entries exist and work
once loaded — Survival (big), Skate · 2:00 run, Free skate, Photo spots,
Credits (`index.html:154-161`; wired `web/game.js:4046-4048,4064-4066`) — and
tap targets pass (46px rows, 54px primary, `index.html:91-94`). But the
first-impression hierarchy is inverted for the primary test device: the
biggest, amber action is Survival, a sandbox the title never explains until
**after** two other buttons (`index.html:157` caption sits below Free skate,
not under its own button); on a 390px phone the panel + 58%-black overlay
(`index.html:73-85`) hide the actual Rogersville behind it almost entirely;
and during load the panel is already open with fully-live-looking buttons
that silently do nothing (`index.html:149` ships `open`; `web/game.js:5796`
returns while `state.mode==='loading'`). A first-time phone player gets the
town's name and a score target in 5 seconds — and almost nothing about how
to move, which mode to pick, or what Photo spots does.

## Glossary (6)

- **2:00 run ("Skate · 2:00 run")** — the timed mode: 120s (`RUN_SECONDS`,
  `web/game.js:92`), score ≥2,500 = session made (`RUN_TARGET`, `:93`;
  labelled `index.html:152,213`).
- **Free skate** — same town/tricks, no clock (`web/game.js:4066,5804-5805`).
- **Survival** — untimed sandbox: scavenge/build, night swarm, own
  day cycle (`web/game.js:94-100,4064,5846`); does not bank trick best
  (`:137-138`). Caption: `index.html:157`.
- **Photo spots** — camera-inspection mode parked at numbered stations
  (`compareSpot`, `web/game.js:2780-2824`); entering teleports, never stamps
  a visit (`:2817-2822`). Not a gallery of saved photos.
- **Best (`rsw.best`)** — lifetime timed-run score only, `localStorage`
  (`web/game.js:120-144`), shown as `title-best` (`index.html:153`).
- **Credits** — the "Sources" panel: generated licence list + rules, not a
  people/team list (`index.html:220-230,256-284`).

## 5-second comprehension audit (first-time phone player, 390×844)

Inferred from layout math (panel = viewport − 32px overlay padding →
~358px wide, ~16px dim strips per side; `index.html:75-85`) — to confirm
in proof step 2.

**Understands in ≤5s:**
- The name/place: "Rogersville Skate World" + "real streets of Rogersville,
  Alabama" (`index.html:151-152`) — town-name mood lands as text, aided by
  the amber favicon/wordmark palette, but *not* as a visible town.
- That scoring has a goal: "score 2,500 in two minutes" (`index.html:152`)
  — if the one dense intro sentence is read to the end.
- That the big amber button is the recommended tap (`index.html:93-94,154`)
  — but that button is Survival, not the skate run the intro describes.

**Does not understand in ≤5s:**
- **Which mode is the lesson.** Three stacked mode buttons with dot-labels
  ("Begin · Survival" / "Skate · 2:00 run" / "Free skate", `index.html:154-156`)
  and Survival's only explanation **below** Free skate (`:157`) — proximity
  reads it as Free skate's caption. Survival's commitment (scavenge/build/
  night swarm, no timer) is only learnable by tapping it.
- **How to move on this phone.** Controls live in the last small paragraph
  (`index.html:162`), mixing keyboard-first text with one trailing phone
  clause; the actual bottom pad buttons are rendered behind the overlay
  dim and are unreachable/not explained (`index.html:60-71,140-143`).
  The usable hint only appears after a run starts (`web/game.js:5849-5856`).
- **What "Best score: 0" means** (`index.html:153`): new player or scored
  zero? Timed-only? Target 2,500 is in the intro, not next to Best.
- **What Photo spots does** (`index.html:159`): equal-weight row button with
  Credits. Its explanation exists only in the pause panel (`index.html:202`).
  Tapping it drops the title, freezes the town, and the only exit cue is a
  toast saying "Tap II to leave" (`web/game.js:2823`) — an icon-only exit
  for a mode the player never asked to enter.
- **Whether tapping works yet** (see Gap 1): no loading state on the panel.

**Returning player (≤5s):** sees Best refreshed on return paths
(`web/game.js:6015,6048,6983`) but unlabelled by mode — a survival/mainly-
free-skate player's `0` reads as "you never scored" even after hours
(survival never banks it, `web/game.js:137-138`).

## Top 5 first-impression gaps

### 1. Title is tappable-looking while loading — taps are silently dead, failure is invisible

- `#title` ships with class `open` (`index.html:149`) before town data
  arrives; `state.mode` starts `'loading'` (`web/game.js:108`) and
  `startRun` returns silently (`web/game.js:5795-5796`). No button is
  `disabled`, no "Loading town…" text exists in the panel — the only
  loading/error text is `#hud-veh` behind the overlay (`index.html:130`;
  failure path `web/game.js:7000-7002`). Best also displays the HTML
  default `0` (`index.html:153`) until `loadBest()` runs at the end of
  load (`web/game.js:6981-6983`).
- A cold-loading phone player taps the big amber button, gets nothing,
  and cannot distinguish "slow" from "broken". This is the first tap the
  game ever receives.
- Fix direction: S-slice below (disabled/labelled-while-loading buttons).

### 2. Primary-action hierarchy sells Survival; the skate run the intro promises is second

- `survive-btn` is `.big` (54px, amber fill — `index.html:93-94,154`);
  `play-btn` "Skate · 2:00 run" is a plain 46px button below it
  (`index.html:155`; wiring `web/game.js:4064-4066`). There is no button
  literally labelled Play. The intro sentence sells ollie/grind scoring
  (`index.html:152`), then the recommended tap starts a scavenge/build/
  swarm sandbox whose caption is detached below Free skate (`:157`).
- Keyboard compounds it: **Enter on title starts Survival**
  (`web/game.js:4008-4010` hardcodes `true,true`), even right after quitting
  a skate run to title (`web/game.js:5998-6016` clears survival mode but
  Enter re-forces it).
- Fitts/progressice-disclosure note: size+colour already shout "primary";
  the copy underneath contradicts it. Either the skate run is primary
  (demote Survival to a normal row with its caption attached) or the intro
  must lead with survival — pick one mental model.

### 3. On a phone the town is not in the first impression at all

- Overlay dims the live scene (`rgba(6,9,12,.58)`, `index.html:77`) and the
  panel is opaque, `width:100%`, `max-width:460px` (`index.html:80-85`).
  At 390px wide that leaves ~16px strips; the crafted "title opens at the
  town entrance" spawn (`web/game.js:6972-6979`) is wasted behind the card.
- The H1 is 22px — identical to Paused/Run over/Sources (`index.html:86`) —
  so there is no wordmark moment; "Rogersville" mood is carried by one
  factual sentence that also crams provenance ("No Google imagery: OSM,
  USGS lidar, Census…", `index.html:162`) into the controls paragraph —
  two audiences (first-time rider vs. provenance checker) in one 11.5px
  block (`index.html:90`).
- Footer `#credit` (10px, 65% opacity, `index.html:44-47`) and the pad
  remain visible around the panel but are covered by the z-8 overlay
  (`index.html:77`) — tappable-looking, unreachable (the panel's own
  Credits button is the working duplicate, `index.html:160,278-281`).

### 4. Photo spots + Credits row: two equal doors to rooms the labels don't describe

- Row buttons are 46px (pass), but "Photo spots" (`index.html:159`) is an
  inspection teleport, not a mode/gallery; entry freezes play, hides the
  title, shows `II` (`web/game.js:2799-2803`), and exit knowledge depends
  on reading a 3s toast (`web/game.js:2823`); resume correctly returns to
  title (`web/game.js:5985-5991`) but nothing on screen says "Back".
  Station info is 11px `#cmp-info` (`index.html:52-56`).
- "Credits" opens a panel headed "Sources" (`index.html:220-222`) — fine
  for licence compliance, wrong mental model for a local tapping to see
  who made the game. No tests cover any title wiring (grep: no
  `title-best/play-btn/survive-btn` in `tests/`).

### 5. No focus/zoom safety net for keyboard, switch, or low-vision entry

- No `autofocus`, no `focus()` on title open, no `:focus-visible` style,
  no `aria-live` for best-score changes (grep: none in `index.html`);
  DOM tab order reaches pad/HUD controls (`index.html:137-143`) before
  the title panel (`:149`) while those controls sit under the overlay.
- Viewport locks zoom (`maximum-scale=1,user-scalable=no`, `index.html:5`)
  while title body text is 11.5-13px (`index.html:89-90`) and the footer
  credit is 10px — small text the user is forbidden to enlarge. (Pad/
  panel tap heights themselves pass ≥44px; the footer Credits hit-area
  trick nets ~40px, `index.html:48-51`, and is unreachable on title
  anyway per Gap 3.)

## Slices

### S — copy/hierarchy/loading honesty (index.html + 2 game.js guards, no new screens)

1. While `mode==='loading'`, disable the three mode buttons and relabel
   the primary ("Loading town…"); enable at `web/game.js:6982`. Show
   load failure inside the panel, not only in `#hud-veh`.
2. Attach Survival's caption directly under `survive-btn`; label Best as
   "Best · 2:00 run" and hide the line (or show "No runs yet") at 0;
   move the 2,500 target next to Best.
3. Make Enter start the timed skate run from title (`web/game.js:4008-4010`
   → `startRun(true,false)`), matching whichever button is primary.
4. Split `index.html:162` into a phone-first control line ("Bottom
   buttons: Go · Ollie · Brake — drag to look") above the keyboard line;
   move provenance to the Credits/Sources panel where it belongs.
5. Add a `:focus-visible` outline and move focus to the primary button
   when the title opens (all three open sites: `6982,6013,5989`).

### M — phone title composition (CSS + entry affordance, still one panel)

1. Title-only presentation class: lighten/remove the centre dim behind
   the wordmark (town entrance visible above the panel), hide `#pad`/
   `#credit`/`#hud` while title is open so nothing looks tappable that
   isn't; larger H1 treatment scoped to `#title` only.
2. Mode rows become labelled choices: each button gets a one-line
   sub-caption (timer/no-timer, goal) inside the button — especially
   Photo spots ("Park at a photo station — inspect the town"), and an
   explicit "Back to title" button while in compare-from-title instead
   of toast-only "Tap II".
3. Best becomes a stat row: `Best (2:00) 1,750 · target 2,500` with a
   thin progress bar (colour + number, not colour alone); survival day/
   haul line shown only when a survival store exists.

### L — first-impression system (needs design pass + playtest)

1. Attract mode behind title: slow entrance camera drift (spawn already
   framed at `web/game.js:6972-6979`) with panel as a bottom sheet on
   portrait phones; mode buttons preview on focus/hover where supported
   (never hover-*only* — tap still starts).
2. First-run 5-second coach: after first Play tap, the existing hint
   (`web/game.js:5849-5856`) gains labelled pad callouts (Go/Ollie) that
   fade after first successful ollie; persisted "seen" flag.
3. Accessibility tier on title: text-size/zoom respect (drop
   `user-scalable=no` or add an in-game text scale), reduced-motion
   option for attract camera, screen-reader order = visual order with a
   focus trap while `#title.open`.

## 390×844 phone proof steps (run before calling any slice done)

1. **Cold-load dead-tap test:** fresh Safari tab, network throttled;
   screenshot at first paint, +2s, +5s. Tap each mode button during
   load; record that nothing happens and no loading copy is visible in
   the panel. Pass after S1: buttons visibly disabled/"Loading town…",
   failure text inside panel if town fetch fails.
2. **Composition measure:** after load, screenshot title at 390×844;
   measure panel height vs viewport (scroll needed?), visible town
   slivers left/right, and whether `#pad`/`#credit` appear tappable.
   Confirm/refute the ~16px-strip inference above.
3. **5-second recall:** 3 first-time phone users, 5s look, screen off —
   ask: where are you, what will you tap first, how do you move, what is
   Photo spots? Pass: ≥2/3 name the skate run as first tap and describe
   bottom-button controls without prompting.
4. **Mode-caption test:** tap Survival's *caption area* expectation —
   ask users "which button survives the night swarm?" before tapping.
   Pass: caption adjacency makes the mapping unambiguous.
5. **Photo spots round-trip:** from title tap Photo spots; time how
   long until the user finds the exit unaided; confirm return lands back
   on title with Best intact. Pass: exit found ≤10s without toast.
6. **Returning-player best:** seed `localStorage rsw.best=1750`, reload;
   confirm title reads mode+target context; play a 2:00 run scoring
   <1,750, quit to title, confirm Best unchanged and labelled.
7. **Keyboard/zoom check (desktop, supporting only):** Tab from fresh
   load — first stop should be the primary title button; Enter should
   start the labelled primary mode, not Survival. Attempt pinch-zoom on
   title text and record behaviour against the accessibility tier.

Skipped: live browser/phone run, other overlays (pause/results covered
by sibling lanes), audio. Risk: line numbers drift if HEAD moves past
85415a4; the pad-focus claim (Gap 5) is inferred from DOM order/CSS,
not observed — proof step 7 settles it.

# SWARM3 2026-12-14 — Pause menu + customization flow (code audit)

Scope: `index.html` pause panel + `web/game.js` pause/vehicle/rider/emote/
mute/challenge wiring at HEAD 85415a4. Code-only audit (CLOUD/LIGHT: no
browser run) — every phone claim below is marked **inferred** until the
proof steps at the end are run on a real 390×844 phone.

## Verdict: CONCERNS — complete inventory, invisible mutations, one phone-dead control

The pause panel now carries the whole customization surface (12 vehicles,
riders A–E, 3 emotes, 9 challenges incl. Photo Tour, mute logic, extras,
photo spots, build, credits) and the underlying swaps are genuinely good:
rider swaps are in-place across all rigs with clip time/timeScale replay,
vehicle identity is carried by `vehType` vs `rigCat`, and challenges
persist. But three flows break the player's mental model on a phone:

1. **Mute is keyboard-only** — there is no mute button anywhere, so the
   primary test device cannot mute at all (and mute doesn't persist).
2. **Vehicle/rider taps mutate state invisibly** — tapping while paused
   applies immediately behind the overlay (governor reset + render
   resize, trick/air/manual/grind/emote cancelled, speed clamped) with
   no preview, no resume, and no undo; emote/photo/build taps *do*
   resume first, so the panel has two opposite tap semantics.
3. **The panel is taller than a phone screen with no scroll cue** —
   Resume scrolls away and Credits/Build sit below the fold; section
   headings exist only for the two JS-built sections.

## Glossary (6)

- **`vehType` / `rigCat`** — `vehType` is the selected vehicle file
  (12 values, `VEH` keys); `rigCat(type)` folds variants to a base
  category (police/taxi/atv→car, farm→pickup, trail→suv,
  longboard→skate, ebike→bike) that drives trick/ollie/camera logic.
- **Governor** — auto-quality: sustained fpsEma <28 for 4 s steps pixel
  ratio down, then shadows off; only steps back up on vehicle change.
- **Stamp** — Photo Tour visit credit: own-motion proximity (≤25 m) to a
  photo spot in play mode; compare-mode teleports never stamp.
- **`chalRun` / `chalBest`** — per-run challenge progress vs lifetime
  best per challenge (localStorage `rsw.challenges`); Photo Tour also
  has a lifetime layer (`rsw.photo.v1`: visited spots + ★ star).
- **Compare origin** — where compare/photo-spots was entered from
  (play/title/over); resume returns there instead of stealth-starting.
- **Emote override** — dt-timed mixer hold (Wave 2 s / Victory 1.5 s /
  Point 1 s) that blocks locomotion selection until it expires or a
  drive/trick input cancels it.

## Pause-flow audit, per section

### Entry / exit spine

- Entry paths: `P`/`Escape` key (`web/game.js:3999-4002`), on-screen
  `II` button 48px (`index.html:57-59,137`; handler `game.js:4073-4076`),
  and auto-pause on `visibilitychange` (`game.js:4078-4080`).
- `pauseGame()` exits build mode, remembers best, syncs First Blood
  score, refreshes challenge rows, opens the panel, hides `II`, plays
  the pause sound (`game.js:5966-5976`). No focus move/trap — keyboard
  and screen-reader users land wherever focus was (**inferred** gap,
  see Top 5.4).
- `resumeGame()` returns to play, except when compare was entered from
  title/over it re-opens that screen (`game.js:5978-5996`).
- Panel is a centred overlay, `max-height: calc(100dvh - 32px)`,
  `overflow:auto`, `overscroll-behavior:contain` (`index.html:73-85`) —
  correct phone skeleton; the failure is discoverability, not containment.

### Resume / Restart / Quit (`index.html:169-171`)

- Resume is the amber 54px `.big` button — good primary hierarchy.
- Restart is one tap to `startRun(state.timed, state.survival)`
  (`game.js:4068`), Quit one tap to `quitToTitle()` (`game.js:4071`,
  `:5998-6016`). **No confirmation on either**, and all three stack
  vertically at the top — a mis-tap during a survival night costs the
  run (best score is remembered at pause entry, `5969`, so lifetime
  best survives; the run itself does not).

### Vehicles — 12 (.static rows, `index.html:172-191`)

- Rows: Skate/Bike · Sedan/Pickup/SUV · Police/Taxi/Farm/Trail ·
  Longboard/E-Bike/ATV = 12, matching `VEH` (`game.js:196-223`) and the
  GLB list (`:863-874`). Buttons are plain labels — no heading, no
  stats (speed/fov exist in `VEH` but are never surfaced).
- Tap handler is bare `setVeh(b.dataset.v)` — **no resume**
  (`game.js:4035-4037`), unlike emotes/photo/build. The selected button
  turns amber (`.on`, `index.html:72`) behind the overlay; the player
  sees nothing change until they manually Resume.
- `setVeh` side effects, all immediate even mid-pause
  (`game.js:3930-3965`): `resetGovernor()` **first** (`:3932`) — restores
  full pixel ratio + shadows and resizes the renderer while paused
  (`:2191-2200`; intended per comments `:1624`, `:2176-2178`, but a
  hitch cost on a struggling phone, and it fires even when re-tapping
  the *current* vehicle); speed clamped to the new `maxV` (`:3937`);
  grind cleared off-skate (`:3939`); manual, rev, pop bonus/kind,
  lift, air, spin, charge, flip, shove, camDip all zeroed
  (`:3940-3953`); every rig's emote/pendingVictory cleared and
  visibility flipped, board rotation reset (`:3954-3958`); camera fov
  set (`:3959-3960`). Browsing vehicles in pause is therefore
  **destructive to any in-flight trick** — there is no "preview"
  reading of a vehicle tap.
- Keyboard parity exists (1–5 base, Shift+1–7 extras, `game.js:3978-3988`)
  but is phone-irrelevant; vehicles have no `aria-pressed` (only the
  class toggle, `:3961-3963`) and no heading — selected state is
  colour-only.
- Survival locking is the one well-handled piece: locked vehicles dim
  to 0.45 opacity with a `title` reason, stay clickable so the tap
  refuses with the unlock-day toast, and the `.on` highlight reverts
  (`game.js:3898-3928`). **But** the refusal toast (`#toast`,
  `index.html:35`, no z-index) renders under the `z-index:8` overlay
  (`index.html:77`) — **inferred**: on survival the player likely sees
  only the highlight reverting, never the reason. Phone-proof step 4.

### Rider — A–E (JS-built, `game.js:1214-1247`)

- Five variants Slate/Flannel/Hoodie/Workwear/Summer (`:924-930`),
  keys 6–0 (`:932`), persisted in `rsw.rider` (`:934-943`). The row is
  injected after the ATV row under an `Rider` h2 — good IA, but it means
  the static HTML alone misdescribes the panel.
- `swapRiderVariant` replaces the rider mesh inside **every** built rig
  in place, replays the previous clip at the same time/timeScale when
  the new variant has it, and preserves bail/ollie/idle timers
  (`game.js:1165-1202`). This is the best-engineered swap in the panel.
- Buttons get `aria-label` with the digit key and `aria-pressed`;
  a variant whose GLB failed to load is disabled rather than broken
  (`:1204-1212`). Exemplary — vehicles should copy this.
- Clicking does **not** resume (`:1229`), so on a phone the swap is
  invisible until Resume — same invisible-mutation class as vehicles,
  minus the destructive side effects. All five names share one flex
  row at 12.5px (`index.html:97`): at 390px wide each button is
  ~58px, so "Workwear" is at wrap/clip risk (**inferred**, proof 5).

### Emotes — Wave / Point / Victory (`index.html:192-196`)

- The only section whose tap **resumes first**, then plays
  (`game.js:4040-4045`) — the right pattern, and the inconsistency
  (vehicles/riders don't) is itself a gap.
- `startEmote` guards: must be in play, not manual/grind/air/bail,
  clip must exist on the current rig (`game.js:1417-1425`). On guard
  failure it returns false and the click handler **ignores it — silent
  no-op, no toast**. A phone player who paused mid-air, tapped Wave,
  got resumed and nothing happened has no explanation.
- Cancellation is coherent: any drive key/pad press cancels
  (`:3977`, `:4018`), trick states cancel in the tick (`:1442-1449`),
  `setVeh` clears all rigs (`:3955`). Victory is on-foot by design and
  plays even inside a car — acknowledged absurdity (`:1414-1415`),
  acceptable if ever labelled.
- Keyboard only has Wave (`V`, `:3995`); Point/Victory are
  pause-menu-only on every device. No row heading, no pressed state
  (momentary action — acceptable).

### Mute — keyboard-only, not persisted

- `toggleMute()` flips master gain 0/1 and toasts "Sound off/on (M)"
  (`game.js:5629-5633`); the only caller is the `M` key (`:3992`).
  There is **no mute button in the pause panel, title, or HUD**
  (corner buttons are photo/time-of-day/build only, `:4208-4209`,
  `:5003`). On the primary phone target, sound cannot be muted at all.
- `muted` is a plain `let` (`:5571`), never written to localStorage —
  every reload unmutes. The toast feedback also sits under the pause
  overlay when toggled from pause via keyboard (**inferred**).

### Challenges incl. Photo Tour row (JS-built, `game.js:1378-1407`)

- Nine read-only `.stat` rows inserted after the Rider row: run value/
  target, ✓ when done, lifetime best, ★ prefix on Photo Tour once the
  lifetime star is earned (`:1337-1346`). Refreshed at pause entry
  (`:5971`) — correct frozen snapshot while paused.
- Photo Tour (`:1265`, target 10, bonus 500): per-run stamps feed the
  challenge and pay via `award()` once per run (`:1321-1327`); lifetime
  `rsw.photo.v1` banks visited spots across runs and earns the ★ star
  (`:1285-1319`). The row conflates three numbers a phone player must
  disentangle unaided: run `x/10`, lifetime *best run* (from
  `chalBest`, `:1353`) — not lifetime unique spots — and the ★.
- **Compare ≠ stamp is undiscoverable from the panel.** The Photo
  spots button teleports the camera and the compare banner does say
  "not stamped — ride here to stamp" (`:2820`), and stamping is
  own-motion-only in play, never compare/survival (`:1308-1309`) — but
  nothing in the pause panel hints that the button it sits next to
  won't advance the challenge row above it. Rows are also not tappable:
  no jump-to-spot, no explainer toast.
- Challenges render identically in survival pause, where Photo Tour can
  never stamp and several targets are skate-centric — context-blind
  (**inferred** confusion, low severity).

### Extras / Photo spots / Credits / Build (`index.html:197-202`)

- Extras toggles rails/ledges visibility + class only, no
  `aria-pressed` (`game.js:4051-4057`), no resume — invisible until
  Resume, same class as vehicles but harmless.
- Photo spots → `compareSpot()` parks the camera at the next station
  (fov 75), closes pause, and shows `II` as the touch exit
  (`game.js:2780-2824`) — the one flow that correctly re-purposes the
  pause button. Compare-from-pause origin handling is handled in
  `resumeGame` (`:5983-5992`).
- Credits opens over pause (later in DOM, same z-index) and closes
  back to the still-open pause panel (`index.html:278-283`) — fine.
- "Build base" is appended at the very **end** of the panel
  (`game.js:5126-5132`), after the small print, and is display-none in
  timed runs / away from base in survival (`:5173-5184`). It resumes
  before entering build (`:5142`) — but on a phone it is the last,
  easiest-to-miss button in a scrolling panel.
- No targeted tests exist for any of this: a grep of `tests/` for
  pause/setVeh/rider/challenge/mute returns zero matches.

## Top 5 gaps

1. **Mute unreachable on phone, state not persisted.**
   `toggleMute` exists (`web/game.js:5629-5633`) but its only caller is
   the `M` key (`:3992`); no button in `index.html:166-204`; `muted`
   never saved (`:5571`). Fix is S-sized (see slices).
2. **Panel taller than 390×844 with no scroll affordance.**
   Content (header + 3 stack buttons + 4 vehicle rows + rider heading/
   row + 9 challenge rows + emote row + extras/photo row + credits +
   small print + build) exceeds `calc(100dvh - 32px)`
   (`index.html:80-85`) by an estimated ~100–200px (**inferred**);
   Resume scrolls off, Credits/Build fall below the fold, and there is
   no fade, shadow, or "scroll" cue. Rider labels at ~58px/button
   (`index.html:97`) risk wrapping.
3. **Vehicle/rider taps are invisible, destructive mutations.**
   `setVeh` (`game.js:3930-3965`) resets the governor + resizes the
   renderer (`:3932`, `:2191-2200`), kills trick/air/manual/grind/
   emote (`:3939-3955`) and clamps speed (`:3937`) — instantly, while
   paused, behind the overlay, with no resume (contrast emotes
   `:4040-4045`). Survival refusal and mute feedback toasts render
   under the overlay (**inferred**, `index.html:35` vs `:77`).
4. **Accessibility/form inconsistency.** Vehicles and Extras lack
   `aria-pressed` (riders have it, `game.js:1208`; `setVeh` toggles
   class only, `:3961-3963`); selected vehicle is colour-only; no
   Vehicle/Emote headings; no focus management in `pauseGame`
   (`:5966-5976`); emote guard failure is silent (`:1417-1425` +
   `:4040-4045` ignoring the return).
5. **Two opposite tap semantics + unguarded destructive actions.**
   Emote/photo/build resume-first; vehicle/rider/extras stay paused —
   the player cannot predict whether a tap previews or commits
   (`game.js:4035-4045`, `:1229`, `:4051-4057`, `:5142`). Restart and
   Quit (`:4068`, `:4071`) have no confirmation despite sitting
   directly under the primary Resume button.

## Slices

### S — one-line-to-one-row fixes (do first)

- Add a Sound on/off button to the pause panel (next to Extras/Photo
  row) calling `toggleMute()`, synced `aria-pressed`/label, and persist
  `muted` to `rsw.muted`, loaded before `initAudio` reads it
  (`game.js:5591`). Fixes Gap 1 entirely.
- `aria-pressed` sync for `[data-v]` in `setVeh`/`syncVehButtons`
  (`game.js:3921-3928`, `:3961-3963`) and for `[data-extra]`
  (`:4051-4057`) — copy the rider pattern (`:1204-1212`).
- Static `Vehicle` and `Emote` h2s in `index.html` (rider/challenges
  already have JS h2s) + a small-print line under Photo Tour:
  "Ride within 25 m to stamp — photo spots (compare) don't stamp."
- Emote failure toast: when `startEmote` returns false from the pause
  click path, toast why ("Wave needs solid ground — land first").
- Scroll cue: bottom fade/shadow on `.panel` or a "more below ▾"
  hint line; cheapest acceptable: `scrollbar-width` already thin —
  add a gradient mask. Also move Build base up beside Extras/Photo
  instead of appending last (`game.js:5126-5132`).

### M — one coherent tap-semantics pass

- Unify: vehicle and rider taps apply **and resume** (matching
  emotes/photo/build) so the swap is immediately visible — or, if
  browse-while-paused is the intent, show the new rig behind a
  translucent panel. Either way pick one model and label it.
- Defer `resetGovernor()` out of the paused path: skip when
  `state.mode==='paused'` and re-tapping the current vehicle; apply
  on resume if the vehicle changed while paused (`game.js:3932`).
- Inline confirm for Restart/Quit (first tap arms "Really restart?",
  second confirms), keeping Resume untouched.
- Challenge rows tappable for context: Photo Tour row → toast with
  remaining lifetime spots + nearest un-stamped spot distance; others
  → one-line how-to. No new mechanics.
- Raising `#toast` above `.overlay` (or routing pause-context toasts
  into the panel) so survival locks and mute confirmations are visible.

### L — owner calls, larger swings

- Pause IA redesign: sticky footer (Resume + Sound always visible),
  sections Ride / Rider & Emotes / Challenges with the panel scrolling
  only the middle; vehicle buttons become cards with `VEH` stats
  (top speed, fov) so the 12-way choice is informed.
- Focus trap + gamepad/keyboard navigation order in `pauseGame`, and
  return-focus to `II` on resume — needs a controller pass, not just
  DOM.
- Merge with the SWARM3 settings surface (quality/shadows/PR cap):
  pause becomes the single customization hub — Sound, Display, Ride,
  Rider, Challenges — instead of settings elsewhere competing for the
  same panel real estate.
- Live preview: pause panel semi-transparent with the rig idling
  behind it (rider/vehicle swaps visible pre-commit), which would
  retire the invisible-mutation class entirely.

## Phone proof steps (390×844, real Safari — not done in this audit)

1. Start any run, tap `II`. Screenshot top of panel: confirm Resume/
   Restart/Quit + all 4 vehicle rows reachable; scroll slowly — note
   exactly where the fold cuts (Challenges? Emotes? Credits? Build?)
   and whether any cue suggests scrolling. Scroll to bottom: Build
   base presence by mode (hidden in timed, shown in free/survival-at-base).
2. All vehicle buttons ≥44px tall, no label clipping; tap each of the
   12 — record: does the panel stay open (expected yes), does `.on`
   move, any visible hitch/freeze on tap (governor resize suspicion —
   watch for a frame drop or flash when tapping the *current* vehicle).
3. Mid-air trick (ollie off a ledge), pause, tap Skateboard/Longboard,
   Resume — confirm the trick/air is dead on landing (expected per
   `game.js:3945-3947`) and note whether that reads as a bug.
4. Survival, Day 1: pause, tap a locked car — can you read *why*
   (toast under overlay check). Dimmed-but-clickable behaviour.
5. Rider row: all five labels fully legible at 390px? Tap each of A–E
   (panel stays open), Resume — rider visibly changed, animation not
   frozen/T-posed on the new variant.
6. Emotes: pause while rolling on flat, tap Wave (expect resume +
   wave); pause mid-air, tap Victory (expect resume + nothing — record
   the silence); in a car, tap Point (record what plays).
7. Sound: confirm there is *no* mute control reachable by touch
   anywhere (pause/title/HUD); reload the page after pressing `M`
   once — confirm sound state did not persist.
8. Challenges: open pause after stamping 2+ photo spots by riding —
   read the Photo Tour row (run x/10 · best · ★) and check it against
   lifetime visited (compare banner `✓ stamped` count). Tap Photo
   spots, advance stations, exit via `II` — confirm row unchanged
   (compare does not stamp) and that nothing in pause warned you.
9. Restart mis-tap drill: from pause, fat-finger Restart's neighbour —
   confirm no confirmation appears and the run resets (score 0,
   clock 2:00). Repeat for Quit → title.
10. Keyboard-only pass (desktop, supporting evidence only): Tab order
    through the open panel (DOM order incl. JS-injected rider/
    challenges), `aria-pressed` announcements for vehicle vs rider,
    Escape/P resume, focus visibility on the amber `.on` states.

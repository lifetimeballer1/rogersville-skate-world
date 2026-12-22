# SWARM3 2026-12-14 — Touch-control ergonomics (index.html pads + web/game.js input)

> **Superseded in part (2026-12-22, Wave D).** The shipped touch HUD is now the
> orb/stick HUD in `web/touch_hud.js` (v3), not the Dec 14 pad. Car-family hides
> Ollie, survival uses contextual orbs with ≥44 px targets, Cycle/Reload only
> show with a gun, and an optional **Cruise** latch frees the right thumb for
> look-drag. Current geometry, targets and the headless touch smoke are in
> `docs/coverage/PHONE_AUDIT_20261222.md`. This file stays as the Dec 14
> baseline; items still open from it (full remap, manual-pop chord) are listed
> in the new audit.

**Verdict: NEEDS REVISION for two-thumb play — basic driving works, signature tricks do not.**
Distinct-button multi-touch is sound (each pad is its own element with its own
pointer handlers, `web/game.js:4017-24`), so steer + Go, or steer + Brake, is a
free two-thumb hold. But the scored moves that define the skate/bike loop —
manual-pop and wheelie-pop — are 3-contact chords (hold Brake/Go + trim steer +
tap/release Ollie) compressed into a right-thumb cluster where Brake, Ollie and
Go sit 8px apart (`index.html:65,70-71,140-42`). On a relaxed two-thumb grip
they cannot be held simultaneously; they need a claw (thumb + index) or they
silently lose the ×2 pop bonus. Cars additionally carry a dead 70px Ollie pad
in the prime thumb position. Survival stacks Use 2px above Ollie/Go
(`index.html:115-19`). Static audit at HEAD `9a35bbd` (spawner-stated); no
browser/device run (CLOUD/LIGHT constraint) — every Safari-capture claim below
is flagged unverified and converted into a proof step in §4.

Geometry at 390×844 portrait (CSS px, `env(safe-area-*)` = 0; a real home-
indicator iPhone shifts the pad up by the inset, spacing unchanged):
pad bottom edge ≈32px from screen bottom (`index.html:60-64`), tops at 92px
(60px L/R/Brake) and 102px (70px Ollie/Go). Left cluster x12–140
(Left c42, Right c110); right cluster x162–378 (Brake c192, Ollie c265, Go
c343); 22px of dead canvas between clusters. Centres: Brake↔Ollie 73px,
Ollie↔Go 78px, Brake↔Go 151px; edge gaps 8px (`index.html:65`).

## Glossary (6)

1. **Chord input** — a move needing ≥3 simultaneous contacts (or one contact
   held while a second on the same thumb must also press). Phone has two
   thumbs in a normal grip; a third contact means a finger claw or a slide.
2. **Thumb zone** — the comfortable arc each thumb sweeps from its rest
   position along the bottom edge. Bottom corners = rest; bottom-centre =
   stretch; mid-screen/top corners = grip-breaking regrip.
3. **Multi-touch ghosting / contact aliasing** — a held input drops, or a
   second contact on the same control, because software keys state to a bare
   boolean instead of counting contacts per pointer. (Hardware ghosting —
   the digitiser dropping a third contact — is a device property; untested
   here, listed in §4 step 7.)
4. **Pointer capture / slide transfer** — when a finger slides off a button
   while still down, does the new button under the finger take over? Without
   explicit capture + hit-testing on move, the answer is browser-dependent.
5. **Dead affordance** — a large, labelled, prime-position control that does
   nothing in the current vehicle/mode. It taxes every neighbouring press
   (Fitts's Law: travel time and mis-hits grow with distance and shrink with
   target separation).
6. **Mode-adaptive pad** — the pad reshapes per vehicle/mode (hide or relabel
   controls that are invalid now). Absent here: one static pad serves skate,
   bike, cars, survival, photo and build modes.

## 1. Input map (touch = shipped pad; keyboard shown for parity)

Categories: `rigCat` (`game.js:228-32,3934`) maps skateoids
{skate,longboard}→skate, {bike,ebike}→bike,
{car,pickup,suv,police,taxi,farm,trail,atv}→car-family. `player.type` is the
category all trick logic keys off.

| Vehicle cat | Action | Touch control | Simultaneous contacts | Two-thumb verdict |
|---|---|---|---|---|
| skate | Roll / push | **Go** hold, x308–378 (`index.html:142`; `game.js:6203`) | R thumb | ✓ rest position |
| skate | Steer / carve | **Left/Right** taps+holds, x12–140 (`:6212,6223-25`) | L thumb | ✓ |
| skate | Tail manual | **Brake** hold >2 m/s (`game.js:6192-93,6204,6258-62`); brake decel suppressed while engaging; L/R trim ×0.35 heading, full pitch trim (`:6221,6269`) | R Brake + L trim taps | ✓ hold, but R thumb must abandon Go (151px travel) to enter |
| skate | Manual-pop ×2 | **Ollie** charge+release *while manual still active* (`:6290-6305`) | **Brake + steer-trim + Ollie = 3** | ✗ same-thumb slide Brake→Ollie releases Brake first → manual exits cleanly (`:6256`), bonus lost; needs claw |
| skate | Ollie / spin / kickflip | Ollie hold-release; steer in air spins rider 2.9 rad/s and flips board 540°/s (`:6226-36`) | L steer + R Ollie (release) | ✓ 2 thumbs; spin/flip share axis (skatefeel lane) |
| skate | Shove-it | **Brake rising edge in air** (`:6239` `input.brake && !brakeWas`) | L steer + R Brake tap mid-air | ~ 2 thumbs, but R thumb travels Go→Brake 151px within ~0.5–1.3s air; overshoot lands on Ollie (starts a charge) |
| bike | Roll / wheelie | **Go** hold >2 m/s = wheelie (`:6193,6254-62`), same trim | R Go + L trim | ✓ hold is the rest button — easier than skate manual |
| bike | Wheelie-pop ×2 | Ollie release while wheelie active (`:6293-6305`) | **Go + trim + Ollie = 3** | ✗ mirror of skate: sliding Go→Ollie drops Go, wheelie exits first, bonus lost |
| bike | Bunny-hop ollie | Ollie charge-release (`:6289-94`) | R Ollie alone (Go released) | ~ speed decays during 0.4s charge; fine |
| bike | Brake / reverse | Brake hold; near standstill (<0.4 m/s) latches reverse to −1.5 m/s (`:6199-6206`) — label still says "Brake" | R Brake | ~ works; reverse undiscoverable from label |
| car-family | Drive / steer | Go hold + L/R steer (`:6203,6212,6216-22`) | L + R | ✓ best case on the pad |
| car-family | Brake / reverse | Brake hold, latches reverse to −3.5 m/s (`:6200-05`) | R Brake (+L steer) | ~ works; no "Rev" affordance |
| car-family | Ollie | **Dead** — `canOllie` false (`:6289`) but 70px Ollie pad still rendered prime-centre (`index.html:142`) | — | ✗ dead affordance; Brake↔Go transitions (151px) must cross it |
| all | Look around | Drag on canvas (`game.js:4088-4128`); auto-recentres yaw only (`:6667`) | a *free* finger on canvas | ✗ no free finger while driving; looking = releasing a pad |
| all | Zoom | Pinch on canvas, 2 pointers (`:4090-4110`) | 2 canvas fingers | ✗ impossible with both thumbs docked on pads |
| all | Pause / resume | 48px `II` top-right (`index.html:57-59`; `game.js:4073-76`) | regrip to top corner | ~ fine at low speed; grip-breaking mid-run |
| all | Vehicle/emote switch | Pause overlay buttons 46/54px (`index.html:166-204`); touch path resumes-then-emotes (`game.js:4038-45`) | paused, one finger | ✓ acceptable (not a mid-run action) |
| survival | Use / scavenge | **Use** hold, x274–378, bottom 104px (`index.html:115-19`; `game.js:4026-34`, loot `:6416`, prompts `:6774-86`) | R Use (+L steer) | ✗ Use+Go or Use+Ollie = same-thumb chord; 2px above Ollie/Go tops (see §2.3) |
| survival | Build mode | 🔨 44px top-right (`game.js:5003`, `cornerButton :4197-4209`); entering hides pad (`:4999`), palette left-bottom 216px (`:5007-11`) | canvas drag aims | ✓ pad conflict solved by hiding — the one mode-adaptive surface |
| photo mode | Exit / save | Pad+HUD hidden (`game.js:4184-94`); 📷/☀️ 44px top-right (`:4208-09`); Save-shot bottom-centre 44px (`:4210-16`) | canvas drag/pinch | ✓ no pad contention; top-corner stretch only |

## 2. Top 5 ergonomic conflicts

### 1. Manual-pop / wheelie-pop is a 3-contact chord on 2 thumbs — the ×2 bonus is claw-only (blocker for the scored loop)
Evidence: layout `index.html:141-42`; entry `game.js:6192-93`; exit-on-release
`:6254-56`; trim `:6269` (and heading ×0.35 `:6221`); pop requires Ollie
release while `manual` is still set to award ×2 `:6302-05`. With a normal
grip: L thumb trims, R thumb holds Brake (skate) — Ollie (73px away, 8px gap)
can only be reached by sliding the same thumb, which releases Brake and exits
the manual *before* the pop, forfeiting the bonus with no error shown. The
left thumb cannot substitute: Brake centre x192 is 52px past the Right
button's right edge, across the 22px dead gap, and the same thumb must keep
tapping L/R trim. Bike mirrors it exactly (Go→Ollie slide). This is the
skatefeel lane's "Brake+trim+Ollie needs fingers" flag, confirmed in layout:
the three buttons are one thumb-tip wide apart (`index.html:71-72` sizes).

### 2. One static right cluster for all vehicles: dead Ollie in cars + blind crossovers in skate/bike
Evidence: pad markup unconditional `index.html:140-43`; `canOllie` gate only
in logic `game.js:6289`; brake suppression/manual entry `:6192-6204`.
Cars: the 70px Ollie (prime centre, highest-frequency thumb real estate) does
nothing, yet every Brake↔Go transition crosses it (151px centre-to-centre).
Skate: entering a manual means travelling Go→Brake across Ollie; mistargeting
by one button starts an ollie charge instead (`:6290-91`) — a mode error, not
a miss. All gaps are 8px (`index.html:65`): below the separation at which two
adjacent targets stop reading as one wide target to a thumb pad. Fitts
cost is paid on the most frequent transitions in the game.

### 3. Survival Use is stacked 2px above Ollie/Go, in the minimap's old seat
Evidence: `#use-btn` `index.html:115-19` (right:12, bottom:104, 104×46,
z7) vs pad tops at bottom ≈102px (`:60-71`). The vertical gap between the
Ollie/Go hit areas and Use is ~2px, x-ranges overlap fully with Go
(x274–378). Approaching Ollie from Go by sliding up hits Use first; holding
Use while rolling (searching on the move) needs Use+Go on one thumb.
Non-survival, the same band is the 150px minimap (`game.js:2058-60`,
bottom:104, right:10): `pointer-events:none` so touches pass, but it visually
reads as part of the button cluster and the thumb heel occludes Go/Ollie
approach. Survival hides the minimap (`index.html:110-13`) so the seat swaps
contents between modes — spatial memory breaks.

### 4. Pad state is a bare boolean per action: no pointer-id refcount, no slide transfer, no clear on pause (browser-dependent, unverified on Safari)
Evidence: `input` booleans `game.js:2401`; pad handlers `:4017-24` (and Use
`:4026-34`) call `preventDefault` + set/clear with no `setPointerCapture`, no
pointerId map, no `lostpointercapture`; keyboard shares the same booleans
`:3967-4015`. Consequences to prove on device (§4.7): (a) finger slides
Go→Ollie or Left→Right without lifting — new button gets no `pointerdown`,
so transfer depends on implicit-capture/leave semantics that differ by
browser; (b) a second finger landing on an already-held button, then the
first lifting, clears the input while a contact remains; (c) `pauseGame()`
(`:5966-76`) never clears `input`, and the pause overlay (z8, `index.html:73-78`)
covers the pad — a `pointerup` delivered to the overlay could leave Gas stuck
on resume. Credit where due: the canvas code already solves this properly —
`activePointers` Map + capture (`game.js:4086-4152`) — the pad just doesn't
use the pattern. Distinct-button multitouch itself is fine by construction.

### 5. Camera and top-corner mode buttons steal the thumbs that are driving
Evidence: drag-look/pinch on canvas `game.js:4088-4128,4090-4110`; yaw
auto-recentre `:6667` (pitch/zoom persist); corner buttons 44px at
top:62px, right 60/112/164px `:4197-4209,5003`; pause 48px `index.html:57-59`.
While L=steer and R=Go/Brake/Ollie are docked, there is no third finger to
drag-look and no two free fingers to pinch — looking around means letting go
of drive or trick inputs mid-line. The 📷/☀️/🔨/II row is in the regrip zone
(top-right), so photo/TOD/build/pause mid-run all cost a grip change. Hint
text (`index.html:138`, title `:162`) only documents keyboard verbs
("Space to ollie"), so a touch player is never told there is no look-while-
driving path, nor that Ollie is hold-charge/release-pop.

Also noted (not top-5): pad is hidden cleanly in photo/build modes
(`game.js:4188,4999`) — proof the mode-adaptive pattern already exists;
`touch-action:none` + `user-scalable=no` (`index.html:5,11`) correctly kills
scroll/zoom interference; labels are words, not colour-only.

## 3. Layout slices S / M / L (proposals — owner decides; no code changed)

### S — CSS + handler hygiene, no mechanic change
- **Hide/relabel dead controls per category:** body class from `setVeh`
  (`game.js:3934` area): car-family hides Ollie and widens Brake↔Go to a
  deliberate ≥24px divider (both may grow); Brake label becomes
  "Brake·Rev" when `canRev` and vehicle is not skate (`:6199`).
- **Use separation:** move `#use-btn` up to bottom ≥120px and/or shrink to a
  44px pill aligned over Go only, restoring ≥16px clear air above the pad
  (`index.html:115-16`); keep it out of the minimap seat in both modes.
- **Pointer-id refcount + capture on pads/Use**, mirroring the canvas
  pattern (`game.js:4086,4099`): per-button `Map<pointerId>` count → boolean;
  `lostpointercapture` cleanup; clear all `input` in `pauseGame` (`:5966`)
  and on `visibilitychange` (`:4078`). Slide-transfer hit-testing can ride
  the same change (see M if it needs tuning).
- **Touch hint copy:** replace keyboard-only hint (`index.html:138`) with
  touch verbs on coarse pointers: "Hold Go · hold-release Ollie · hold
  Brake for manual".

### M — small mechanic/latch changes (needs the §4 proof first)
- **Defuse the manual-pop chord** (pick one, owner call): (a) pop bonus keys
  off manual active at Ollie *press*, so sliding Brake→Ollie still banks ×2;
  (b) Ollie tap while in manual auto-pops (press-edge, no charge needed);
  (c) manual/wheelie becomes a latched toggle (press Brake/Go once) freeing
  the holding thumb. (a) is smallest; (c) also fixes low-speed
  brake-vs-manual mode confusion (`:6192-6204`) but changes keyboard feel —
  gate to touch/coarse pointers if parity matters.
- **Slide transfer with hysteresis:** `pointermove` → `elementFromPoint`
  under captured pointer switches the held pad action; 8px gaps become
  dead-band, not mis-hits. Pairs with S refcount work.
- **Survival search latch:** Use toggles search while near a node (re-press
  or move-off cancels), so loot no longer chords against Go. Needs loot-flow
  owner sign-off (`game.js:6416` interaction).

### L — structural, after S/M phone evidence
- **Per-category clusters:** car-family = left steer pair + right Go/Brake
  pedals (Ollie slot removed); skate = Ollie anchored under R-thumb rest
  with Brake inset above-left (reachable without crossing Ollie); bike =
  Go/Ollie merged charge semantics reviewed. Mirror (left-handed) layout +
  pad scale/position settings — common mobile-racer expectations.
- **Look-while-driving:** dedicated look strip (top-centre drag) or
  heading-biased auto-yaw for cars; until then drag-look remains a
  stop-to-look gesture. Decide with playtest data, not taste.

## 4. 390×844 proof steps (two-thumb scenarios — to run on device/Safari)

Setup: portrait phone browser ~390×844, normal two-thumb grip (**no claw**),
take a screen recording; watch pad `.on` highlight (`index.html:72`), HUD speed,
manual meter, and (desktop-attached only) `window.__rsw.input`
(`game.js:2419`). No result is claimed by this audit — each step is PASS/FAIL
by observation. Run S/M slices against the same steps.

1. **Basic drive (control):** L thumb taps Left/Right, R holds Go 5s, then
   R slides to Brake to a stop. PASS: no dropouts, no Ollie `.on` flashes
   during the Go→Brake slide.
2. **Skate manual-pop chord (conflict 1):** roll >2 m/s; enter manual (hold
   Brake), trim with L taps 2s; then (a) slide R thumb Brake→Ollie and
   release; (b) retry with a deliberate claw. Record: does (a) show
   "Tail manual!" then a plain ollie (bonus lost) vs ×2 pop? PASS for a fix =
   (a) banks the bonus ≥8/10 tries with no index finger.
3. **Bike wheelie-pop mirror:** hold Go to wheelie, trim, slide Go→Ollie,
   release. Same recording; PASS mirrors step 2.
4. **In-air shove-it:** charge-pop an ollie; steer with L in air; tap Brake
   with R mid-air (thumb starts on Go). Count: clean shove-it vs accidental
   Ollie charge on landing vs missed window. 5 tries.
5. **Car dead-pad + reverse:** in Sedan, (a) tap Ollie at speed — confirm
   nothing happens and note the urge; (b) Brake→stop→keep holding for
   reverse, steer in reverse; (c) 10× Brake↔Go transitions, count fingers
   landing on Ollie. PASS for S-fix: zero Ollie landings, reverse found
   without instruction.
6. **Survival Use stack:** approach a scavenge node rolling; try to hold Use
   while still holding Go; then aim for Ollie from Go. Screenshot the
   Use/pad gap at 390 wide. PASS: no accidental Use/Ollie swaps in 10 tries;
   loot completable without stopping (or explicitly documented stop-to-loot).
7. **Slide/refcount torture (conflict 4):** (a) slide L→R without lifting —
   does steer flip? (b) slide Go→Ollie — does charge start? (c) two fingers
   on Go, lift one — does Go stay on? (d) hold Go, tap II to pause, resume —
   is Go stuck on? Record each; any stuck/false-off = FAIL, and note the
   browser (Safari vs Chrome) since capture semantics differ.
8. **Camera steal (conflict 5):** while holding Go+steer, attempt a look-drag
   and a pinch-zoom without lifting either thumb; then tap 📷 mid-run.
   PASS only if a look path exists that costs zero pad-input dropouts;
   otherwise record the regrip as the current cost baseline for the L-slice.

**Limits:** static code+CSS arithmetic only; thumb-zone distances are
heuristic from the 390px geometry, not measured on a hand; Safari implicit
pointer-capture behaviour (steps 7a/b, 2a timing) may rescue or worsen
conflicts 1/4 on device — the steps above, not this doc, settle it.

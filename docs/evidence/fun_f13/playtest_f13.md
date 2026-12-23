# F13 phone UI — browser evidence (390×844 and 360×780)

Branch `f13-phone-ui` (off `cc0f8317`, F12 head), working tree, uncommitted at run time.
Probe: `_f13_probe/` (390×844 `wrap.html` and 360×780 `wrap360.html`, 390×844 `index.html`
copy with the coarse-pointer shim), fresh profile, coarse pointer, **real taps** on
card buttons / pause / options / map / kit / build / tabs; hooks only set the save-state
pre-state (`stageLate`, `stageMid`, `stageSide`, `setPlayerPos`, `pressUse`) and read
state (`layoutAudit`, `cardOpen`, `postGame`). Numbers are in `playtest_state.json`;
the audit per state is in `layout_audit.json`. `#npc-dialogue` cards are measured after
the F13 arranger has run (`.dlg-body` / `.dlg-actions`).

## Card table — 390×844

| card | shot | card rect (x,y w×h) | bottom | body scroll/client | actions | buttons (h px) | all inside | audit |
|---|---|---|---|---|---|---|---|---|
| arrival `DAY 1 · THE QUIET` | `f13_390_arrival.png` | 12,238 366×367 | 606 | 169 = 169 | — | 52, 52 | yes | ok |
| letter `Ruth Bell's letter` | `f13_390_letter.png` | 12,86 366×671 | 758 | 538 = 538 | — | 52 | yes | ok |
| radio `HIGHWAY 72 · TOLL SEAL` (L1) | `f13_390_late_seals.png` | 8,150 306×253 | 403 | 72 = 72 | — | 50 | yes | ok |
| radio `WATERLOO BOUNTY POSTER` (L5) | `f13_390_late_bounty.png` | 8,150 306×288 | 438 | 90 = 90 | — | 50 | yes | ok |
| radio `CYPRESS VAULT · TOLLMEN LEDGER` (Ruth reveal) | `f13_390_ruth_reveal.png` | 8,150 306×271 | 421 | 90 = 90 | — | 50 | yes | ok |
| dialogue `Captured hunter` | `f13_390_hunter.png` | 8,56 374×367 | 423 | 60 = 60 | 4 (`dlg-many`) | 50, 50, 68, 50 | yes | **overlap `el2`×`gb-btn` 33×44** |
| dialogue `Nathan Bell` | `f13_390_nathan.png` | 8,56 374×392 | 448 | 84 = 84 | 4 (`dlg-many`) | 50, 50, 68, 50 | yes | **overlap `el2`×`gb-btn` 33×21.3** |
| dialogue `Rogersville council` | `f13_390_council.png` | 8,56 374×562 | 618 | 233 = 233 | 4 (`dlg-many`) | 50, 68, 50, 50 | yes | ok |
| dialogue `Sam — 1205 doorstep` | `f13_390_sam.png` | 8,56 374×399 | 455 | 109 = 109 | 4 (`dlg-many`) | 50, 50, 50, 50 | yes | ok |
| dialogue `Shepherds at the 1205 gate` (search) | `f13_390_search.png` | 8,56 374×367 | 423 | 60 = 60 | 4 (`dlg-many`) | 50, 68, 50, 50 | yes | **overlap `el2`×`gb-btn` 33×44** |
| dialogue `REDROCK TOLL CHECKPOINT` (L2) | `f13_390_late_checkpoints.png` | 8,56 374×382 | 438 | 84 = 84 | 5 (`dlg-many`) | 50, 50, 50, 58, 58 | yes | **overlap `el2`×`gb-btn` 33×21.3** |
| dialogue `VERNON PIKE · ROADSIDE STOP` | `f13_390_late_pike.png` | 8,56 374×441 | 497 | 134 = 134 | 4 (`dlg-many`) | 68, 50, 50, 50 | yes | ok |
| dialogue `CYPRESS VAULT · TOLLMEN LEDGER` (L6 read) | `f13_390_late_ledger.png` | 8,56 374×279 | 335 | 84 = 84 | 2 | 50, 50 | yes | ok |
| dialogue ledger choice (`Say nothing` / `Walk away`) | `f13_390_ledger_choice.png` | 8,56 374×304 | 360 | 109 = 109 | 2 | 50, 50 | yes | ok |
| dialogue `THE ROAD · RESOLVE` (L6) | `f13_390_late_resolve.png` | 8,56 374×349 | 405 | 60 = 60 | 5 (`dlg-many`) | 50 ×5 | yes | **overlap `el2`×`gb-btn` 33×44** |
| dialogue `LAST STOP · CHALKBOARD` (side board) | `f13_390_side_board.png` | 8,56 374×383 | 439 | 134 = 134 | 3 | 50, 68, 50 | yes | ok |
| radio ending `THE HORNS COME DOWN` | `f13_390_ending.png` | 8,150 374×419 | 569 | 247 = 247 | — | 52 | yes | ok |
| radio epilogue | `f13_390_epilogue.png` | 8,150 374×312 | 462 | 181 = 181 | — | 52 | yes | ok |
| radio credits (`New game` / `Return to the lot`) | `f13_390_credits.png` | 8,150 374×293 | 443 | 148 = 148 | — | 66, 66 | yes | ok |
| mission card `L2 · COMPLETE` (F2 shape) | `f13_390_mission_card.png` | 12,243 366×358 | 601 | 354 = 354 | — | 52, 52 | yes | ok |

Every card fits 390×844 with **no inner scroll** (`scrollHeight == clientHeight`), every
button is ≥ 50 px and inside the viewport. 4- and 5-button cards are `dlg-many`: three
full-width primaries, then a 2-up row (168 px cells, 50–58 px high). The 4-button NPC
cards (`hunter`, `nathan`, `sam`, `search`) and the Pike card place `Walk away` alone in
the left cell of that row.

Not captured at 390: the L3 council-notice radio card (tap `Run the roadblock` on the
checkpoint card did not open a new card in this run; measured at 370×345 in F10). No
`#sh-intro` card was opened.

## Card table — 360×780 (spot checks)

| card | shot | card rect | bottom | body scroll | buttons | audit |
|---|---|---|---|---|---|---|
| arrival | `f13_360_arrival.png` | 12,206 336×367 | 574 | 169 = 169 | 52, 52 | ok |
| `REDROCK TOLL CHECKPOINT` | `f13_360_late_checkpoints.png` | 8,56 344×425 | 481 | 109 = 109 | 50, 68, 50, 58, 58 | ok |
| `THE ROAD · RESOLVE` | `f13_360_late_resolve.png` | 8,56 344×349 | 405 | 60 = 60 | 50 ×5 | **overlap `el2`×`gb-btn` 33×44** |
| radio ending | `f13_360_ending.png` | 8,150 344×386 | 536 | 214 = 214 | 52 | ok |

At 360 the tallest `#npc-dialogue` card (council, 562 at 390) and the tallest radio card
(ending, 419 at 390) clear the viewport; the ending card bottom 536 of 780.

## HUD at 390×844

- **Top band (day)** `f13_390_day.png`: haul 8,8 330×34 (bottom 42) · objective plate 8,50 208×52 (bottom 102) · clock 228,48 154×62 (bottom 110) · week chip 8,154 208×47 (bottom 201) — no intersections, audit ok (checked 14). Pause 346,7 36×36.
- **Top band at 360×780** `f13_360_day.png`: haul 8,8 300×34 · plate 8,50 178×52 · clock 198,48 154×62 · week chip 8,154 178×61 (wraps to two lines) — no intersections, audit ok. Pause at 198…? (pause 36×36 right).
- **Toast** `f13_390_toast.png`: 195×57 at x 98..293, centre 195.5 (viewport centre 195), 15 px, clamp 2 lines (`scrollHeight 114`, `clientHeight 55` = 2 lines + padding); not clipped by the safe width. Left-handed mirrors it (F12).
- **Build mode** `f13_390_build.png`: `#bb-panel` 6,346 378×490 (bottom 836), scroll 488 = 488, 17 buttons visible, 0 covered by `elementFromPoint`, audit ok (21), orbs hidden, body `build-mode bb-panel-open`.
- **Pause** `f13_390_pause.png`: overlay 0,0 390×844, 13 buttons (RESUME 50 px, `Radio` 322×46 @ 29,136, `Options` 322×46 @ 29,186, … `Credits` last). Audit **ok:false** — see finding 4.
- **Options** `f13_390_options.png`: panel 390×844, scroll 844 = 844, 5 option buttons 104×50, Done 330×50. Audit **ok:false** (finding 4).
- **Map** `f13_390_map.png`: sheet `.rm-mapwrap` 13,181 349×240, map 13,181 349×218, close `×` 48×48 @ 329,112; minimap hidden (`vis:false`, z6) while open. Audit **ok:false** (finding 4).
- **Kit** `f13_390_kit.png`: `#fk-overlay` z72 0,0 390×844, `fk-panel` 0,84 390×760, tabs `Traps`/`Beacon` 117×48, `Place Snare/Spike Strip/Tin Alarm` 342×48, close `×` 48×48 @ 329,95. Audit **ok:false** (finding 4).
- **Pause / Options / Map / Kit at 360**: `f13_360_pause.png` (13 buttons, RESUME 302×50, last `Credits` bottom 779), `f13_360_options.png` (panel 360×780, 6 buttons inside, Done 306×50).
- **Touch orbs in survival** (`f13_390_day.png`): stick `#rsw-stick` (div, 110×110 @ 10,512), `#rsw-go` 64×64 @ 316,770, `#rsw-use` 48×48 @ 328,658, `#rsw-crouch` 46×46 @ 330,604, `#rsw-dodge` 46×46 @ 218,716 → **5 control orbs**. `#rsw-cycle` 46×46 @ 106,630 sits on the weapon-strip row (`Board` slot 44×46 @ 10,630). `#rsw-swing`, `#rsw-radio`, `#rsw-ollie`, `#rsw-walk` are hidden. `#rsw-reload` is not shown because no firearm is drawn in this run (not verified live).
- **Lot prompt** `f13_390_lot_prompt.png`: standing on the unclaimed 1205 lot shows `#bb-action` "Claim this lot — 1205 Turner Lindsey white house" at 98,518 195×74; it overlaps `#rsw-stick` by 22.5×74 (area 1666) → audit **ok:false** — see finding 3.
- **Card-open modal** (ending card, 390 and 360): `#rsw-weapon-strip`, `#rsw-touch`, `#use-btn`, `#f12-help-btn`, `#build-btn`, `#rsw-map-btn`, `#rsw-kit-btn`, `#toast`, `#raid-banner`, `.sh-toast`, `.sh-week` all `hidden`; `body.card-open` on. But in the post-game `guide-free-roam` state `#sh-objective`/`#guide-hud` stays **VISIBLE** — finding 2.

## Findings (browser run; source NOT edited here)

1. **FIXED (fix pass, see `fix_pass_f13.md`) — `#gb-btn` / `#noir-btn` were not in `MODAL_HIDE`.** While a dialogue card is open the
   corner buttons (44×44 at x 12, y 118 / 170, z7) stay `display:block` unless they have
   idle-receded. When they are still showing, `layoutAudit()` reports the first card button
   (`el2`) over `gb-btn`: 33×44 (hunter, Search, resolve at 390 and 360) and 33×21.3
   (Nathan, checkpoint at 390; 702–1452 px²) → `ok:false`. The card is on top
   (`elementFromPoint` on the card button returns the button; `hit` is true), and the 94 %
   card background lets the `◐`/`▣` glyphs show through faintly. Root cause:
   `web/f13_phone_ui.js` `MODAL_HIDE` lists `#rsw-map-btn`, `#rsw-kit-btn`, `#build-btn`,
   `#rsw-weapon-strip`… but not `#noir-btn`, `#gb-btn`.
2. **FIXED (fix pass) — post-game ending card: the free-roam guide plate stayed up and was cut by the card.**
   In the `guide-free-roam` state (after `late-done`) the ending card opens with body classes
   `card-open ending-open guide-active guide-free-roam`. `index.html:1021`
   `body.survival-mode #guide-hud.guide-on, body.survival-mode #rsw-survival-hud .sh-objective { … display:flex !important }`
   outranks F13's `body.card-open … { display:none !important }`, so the guide plate
   ("Free roam — the main story stays open / The Tollmen hold the highway… / Eli still
   finishes the ride") is drawn behind the ending card and its third line is cut at the
   card's top edge at **both 390×844 and 360×780** (`f13_390_ending.png`,
   `f13_360_ending.png`). `#pause-btn` (36×36 at 346,7) and the clock (228,48 154×62) are
   not in `MODAL_HIDE` either; they stay visible above the ending card (no overlap, but the
   screen is not "card only").
3. **FIXED (fix pass) — `#bb-action` "Claim this lot" overlapped the stick.** At the unclaimed 1205 lot in
   survival: pill 98,518 195×74 vs `#rsw-stick` 10,512 110×110 → overlap 22.5×74
   (area 1666), `layoutAudit()` `ok:false` (`f13_390_lot_prompt.png`). Real interactive
   overlap; the stick's right edge sits under the pill.
4. **FIXED (fix pass) — `layoutAudit()` did not see occluders.** In Pause, Options, Map and Kit the audit
   flags the covered controls as overlapping the modal/sheet: Pause/Options (z8/…) vs
   `noir-btn`/`gb-btn` and pause buttons (e.g. `options-btn`×`gb-btn` 27×27.8,
   `quit-btn`×`f12-opt-leftHanded` 95×33.1); Map/Kit sheets vs the touch orbs
   (`rsw-stick`×`el14/15` 107×50, `rsw-go`×`el19` 50×48). `elementFromPoint` at those
   points returns the top layer (pause buttons; map `rm-poi-name`/`rm-poi`/`rm-pill`;
   kit `fk-desc`), so the top layer gets the taps and the covered controls are not
   tappable. `f13LayoutAuditNow` (`web/game.js`) filters only by CSS visibility
   (`f13Visible`), not by hit-testing. The `_hooks.md` rule "`layoutAudit()` per state
   `ok:true`" therefore fails in Pause, Options, Map and Kit.
5. **Probe artifact, not a game defect:** `stageLate('checkpoints')` fires the F2
   `L2 · COMPLETE` card; pressing Use while that card was still open opened the checkpoint
   dialogue card underneath it (visible in the first `f13_390_late_checkpoints.png`). The
   checkpoint shot was retaken clean after tapping `Continue`. The `L2 · COMPLETE` card
   itself was kept as `f13_390_mission_card.png` (366×358, 52 px buttons, fits, audit ok).
6. **Faint ghosting:** the dialogue card background is 94 % opaque; the clock (`08:04
   DAY 1 Dawn`) and the corner glyphs show through behind the card (seen on
   `f13_390_late_resolve.png`). Cosmetic.

## Not verified / not done

- Night raid HUD shot: `raidEvent('raider', 2)` produced no banner or raid line in the
  fresh session, so `f13_390_night_raid.png` was not captured; the survival orb set is the
  same in play (5 orbs + Cycle on the strip row) but was not re-measured in a raid.
- 360×780 was spot-checked (arrival, day HUD, checkpoint, resolve, ending, pause, options).
  Letter, the radio cards, hunter/Nathan/council/Sam/search/side cards, build, map and kit
  were not re-shot or re-measured at 360; they share the same CSS and were measured at 390.
- Pause → `Radio` button tap (sheet opens after resume) not re-checked in this run.
- `Run the roadblock` tap on the checkpoint card did not open the council notice card in
  this run; L3 council notice not re-captured (F10: 370×345).
- `#rsw-reload` on the strip row not seen (no firearm drawn).
- Map/Kit row button heights were not tabulated individually (Map POI rows and Kit
  place buttons are 48 px by their rects shown in the shots; only the tab/close sizes are
  in `playtest_state.json`).
- Screen heights other than 390×844 and 360×780; real notch insets; audio; haptics.

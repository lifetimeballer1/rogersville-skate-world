# F11 — endings, epilogue and after: phone-rig evidence (390×844)

Coarse-pointer probe (`_f11_probe/`, deleted), fresh profile per arm, cloud
browser at ~2 fps. Hooks set SAVE STATE only: `setSurvivalDay(22)`,
`setPlayerPos(PIKE_SITE 2190,-2666)`, `stageMid`, `setWanted`,
`stageChoiceLedger`, `stageLate('resolve', …)`, and for the failure arm
`commitCrime({kind:'kill', npcId:'npc-nathan'})` + `inventory.chits = 0` +
`setWanted(5)`. Every beat was played through the real Use path
(`__rsw.pressUse()` → `applyMidLateUse`) and by tapping the real card buttons
(`element.click()` on the page button inside the iframe — Playwright
`frame.click` timed out at this frame rate). No `anywhere:true`.

The common card path per arm: at `PIKE_SITE` → Use → `CYPRESS VAULT · TOLLMEN
LEDGER` → tap `1. Say nothing` (`keep-silent`) → `THE ROAD · RESOLVE` → tap the
arm's button → **ending card** (radio card, `sh-radio-tall`).

State dumps: `endings_state.json` (4 arms), `playtest_state.json` (failure
arm, previews, walker, fit, findings).

## 1. Four divergent endings

| Arm | Staged ledger / extra | Tapped | Ending title | Card (rect, scroll) | WHAT YOU DID = ledger |
|---|---|---|---|---|---|
| confront | 10 ids, `samPath:'heroic'`, `samNameEarned:true` | `keep-silent`, `confront` | **THE HORNS COME DOWN** | 374×567 @ (8,150), bottom 717, `395=395` | 11 items = ledger ids in order (after reload ledger: hide-sam, build-fence, show-brand, talk-sam, pay-toll, pike-contradict, read-notice, read-ledger, tell-nathan, keep-silent, confront-pike) |
| families | `hide-sam, turn-in-sam, run-roadblock, tell-families`, `hideChoice:'turn-in'`, `samPath:'villainous'`, wanted 4 | `keep-silent`, `families` | **THE FAMILIES KNOW** | 374×469 @ (8,150), bottom 619, `296=296` | 5 items = ledger ids in order (hide-sam, turn-in-sam, run-roadblock, keep-silent, tell-families) |
| cut | `send-sam-away, criminal-path, read-bounty, take-cut`, `hideChoice:'send-away'`, wanted 3 | `keep-silent`, `cut` | **A CUT OF THE ROAD** | 374×469 @ (8,150), bottom 619, `296=296` | 5 items = ledger ids in order (send-sam-away, criminal-path, read-bounty, keep-silent, take-cut) |
| leave | `hide-sam, leave-pike, keep-silent`, `hideChoice:'hide'`, `samPath:'absent'` | `keep-silent`, `leave` | **THE ROAD LEFT TO PIKE** | shot only (fit numbers lost, see below) | 3 items = ledger ids in order (hide-sam, keep-silent, leave-pike) |

Screenshots: `f11_ending_confront.png`, `f11_ending_families.png`,
`f11_ending_cut.png`, `f11_ending_leave.png`, and for each arm
`f11_epilogue_<arm>.png`, `f11_credits_<arm>.png` (credits copy is the same in
all four), `f11_after_return_<arm>.png` (confront, families, cut).

### Epilogues (each person's line changes with the choices)

- **confront:** `SAM — Sam Thadberry stays at 1205. He gave his name to Eli and nobody else.` · `NATHAN — Nathan knows what happened to Ruth. He keeps her ledger open.` · `DELLA — Della keeps the Last Stop open and the chalkboard wiped clean.` · `PIKE — Vernon Pike is exposed. He rides out and does not come back.` · `THE LOT — Rogersville is open. The toll is paid and the road is Eli’s. The council stands with Eli. …`
- **families:** `SAM — Sam went with the Shepherds and did not look back.` · `NATHAN — Nathan keeps the wall at 1205 and still listens for Ruth’s call sign.` · `PIKE — Vernon Pike is exposed. He rides out and does not come back.` · `THE LOT — Rogersville keeps one eye on Eli and one on the road. The council stands with Eli. …`
- **cut:** `SAM — Sam left the yard to find his own way.` · `PIKE — Vernon Pike is paid and keeps two men at the stop.` · `THE LOT — Rogersville remembers Eli as the skate that fought the road. The council is cold to Eli. …`
- **leave:** `SAM — Sam keeps his name and his place. The coat tag reads SAMUEL THADBERRY.` · `PIKE — Vernon Pike stays on the Strip with one man and his signs.` · `THE LOT — Rogersville is the same town with the same toll. The yard at 1205 has a fence, a fire, and company.`
- **nathan dead (failure arm):** `NATHAN — Nathan Bell is dead. The transmitter on his wall is silent.`

Epilogue cards: 374×312 bottom 462 (`181=181`) for confront / families /
nathan-dead; 374×296 bottom 446 (`165=165`) for cut; dismiss `Credits` 52 px.
Credits card: 374×293 at (8,150) bottom 443, `148=148`, buttons `Return to the
lot` 66 px and `New game — story only` 66 px. `#rsw-touch` is `display:none`
while the tall cards are on (`body.ending-open`). All measured cards:
`scrollHeight === clientHeight` (no inner scroll), buttons ≥ 50 px.

## 2. After the ending, return to the lot and reload

- Tap `What came next` → epilogue → `Credits` → `Return to the lot`: the queued
  **L6 · COMPLETE** mission card opens (`Later` 52 px / `Continue` 52 px);
  tapped `Continue`; shot `f11_after_return_<arm>.png`.
- `postGame()`: `{active:true, endingId, title, day:22, resolveChoice,
  lastCallPlayed:true, returnedToLot:true}`.
- World state after return (world consequences hook):
  - confront: checkpoint `pass`, roadblock `#7a8b6b`, posters `exposed`
    (2, exposed 2, crew 0), council `warm`, notice `#7a8b6b`.
  - families: checkpoint `watched`, roadblock `#7a1f1a`, posters `exposed`,
    council `warm`, notice `#7a8b6b`.
  - cut: checkpoint `locked`, roadblock `#7a1f1a`, posters `paid` (crew 2),
    council `cold`, notice `#7a1f1a`, side job `Deliver a note: LOCKED — the
    Tollmen watch the road`.
- **Reload** (`page.reload()` → load screen dismissed → `Begin · Survival`),
  arms confront and families: `postGame()` identical including
  `lastCallPlayed:true` and `returnedToLot:true`; `ending().id` and title the
  same; `late === 'late-done'`; ledger and world consequences unchanged; the
  radio card is NOT open (no second ending, no second last call).
  Shots `f11_reload_confront.png`, `f11_reload_families.png`.
  The last call was not heard (cloud browser is silent); it is proven by
  `lastCallPlayed` (false before the ending, true after, true after reload).

## 3. Failure states still reach an ending card

- **Real-tap arm (nathan dead):** pre-state incl. Nathan dead, 0 chits,
  wanted 5 → Use → ledger card ends `…Nathan is gone.` with only
  `1. Say nothing` → resolve card → tap `1. Confront Pike` → ending card
  **THE HORNS COME DOWN** (374×452 bottom 602, `280=280`) with
  `failures: ['nathan-dead']`; epilogue says Nathan is dead in plain words.
  Shots `f11_ending_nathan_dead.png`, `f11_epilogue_nathan_dead.png`.
- **In-page `ending(override)` previews** (on top of that state):
  `noChits` → ending `confront`, failures `['no-chits','nathan-dead']`;
  `councilGone` → failures `['council-gone']`, lot line `The council is gone.
  Rogersville keeps its own books now. …`; `samGone` → failures `['sam-gone']`,
  sam line `Sam is dead. The barn at 1205 stays empty.`, lot line `… a fence,
  a fire, and no Sam.` Each returns a full ending card (7 lines, 5 WHAT YOU
  DID items).
- **Combined-failure walker** (`contactsWalkerAll()`): all 4 resolve choices
  `ok:true, complete:true`, beats `{early, mid, late, ending, ledgerRead}` all
  true, `mismatches: []`, 38 steps, ending card `MAIN STORY COMPLETE · FREE
  ROAM / Main story complete — free roam continues`; failures: 0 chits,
  wanted 5, no letter, 9 dead contacts.

## 4. New game (story only)

Leave arm, credits card: before → `inventory {wood:10, metal:2, cloth:6,
parts:1, food:2, water:2, fuel:1, junk:0, chits:12}`, `postGame` active
`leave`, `late:'late-done'`, ledger 3. Tap `New game — story only`
(`#sh-radio-replay`) → inventory unchanged; `postGame {active:false,
endingId:'', day:1, lastCallPlayed:false, returnedToLot:false}`, `late:'none'`,
`mid:'none'`, ledger 0; radio card closed; world consequences back to defaults
(roadblock `#b5502a`, posters 2, crew 1, notice `#b5502a`, seals 3). Shot
`f11_newgame_after_leave.png`.

## 5. Findings from the browser run (not fixed here — source owned by the parent)

1. **Toast over the ending card.** The L6 toast (`Tollmen hold the highway or
   they do not. Eli still finishes the ride. Main story stays open to the
   end.`) sits on top of the ending card body for a few seconds; in every
   ending shot it covers body lines 2–4. A re-opened ending card with no fresh
   toast has no overlap.
2. **Weapon strip over the tallest ending card.** The confront ending card is
   `(8,150,374,567)`, bottom 717. `#rsw-weapon-strip` (the bottom-left
   `Board` slot) is at `(10,630,44,46)` → 46 px overlap with the OBJECTIVE
   line. `body.ending-open` hides `#rsw-touch`, `#use-btn`, `.sh-prompt` but
   not the weapon strip. Shorter cards (bottom 602–619) do not overlap.
3. **Return to the lot does not put Eli at 1205.** `returnToLot()` calls
   `placePlayer(HOME_SITE.x, HOME_SITE.y)` but `placePlayer()` takes no
   arguments and uses `survival.spawn` → Eli is at `(26,-630)` on the road
   (see `f11_after_return_confront.png`), not at HOME_SITE `(154,-683)`.
4. **Probe artifact, not a game bug:** after reload the HUD clock reads
   `DAY 1` because `setSurvivalDay(22)` only sets the in-memory `survivalDay`;
   the survival store still had day 1. `postGame.day` stays 22.
5. Fit numbers for the leave arm were not recorded: the call carrying them
   failed on a missing hook (`window.__rsw.inventory` is an object, not a
   function) after the credits shot; its three shots exist.

## 6. Not verified in browser

- Audio (cloud browser silent): last call proven by flag only.
- `families` / `cut` / `leave` reload after ending (reload done for confront
  and families only); `cut` and `leave` have no after-return shot pair (cut has
  `f11_after_return_cut.png`; leave did not return because the new-game tap
  ran instead).
- Credits "New game" by a reload afterwards; a full fresh-playthrough reach of
  the ending by hand (the last beat was always played by real Use + taps from
  staged state).
- The other failure arms (no chits / council gone / Sam gone) by real taps;
  only Nathan-dead was tapped live, the others by `ending(override)` preview.

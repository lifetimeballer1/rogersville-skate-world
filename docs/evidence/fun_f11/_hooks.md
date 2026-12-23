# F11 — endings, epilogue and after: phone-rig hooks and run plan (390×844)

Branch `f11-endings` (off `d900bbde`). Source of truth: `web/f11_endings.js`,
`web/game.js` (`showEndingCard`, `showEpilogueCard`, `showCreditsCard`,
`returnToLot`, `newGameStory`, `endgameNow`), `web/survival_hud.js`
(`radioCall({ variant: 'tall' })`, `.sh-radio-tall`, `body.ending-open`),
`index.html` (`body.ending-open` hides `#rsw-touch`, `#use-btn`, `.sh-prompt`),
`tests/js/f11_endings_test.mjs`.

## Probe rig

Same recipe as `docs/evidence/fun_f10/_hooks.md` / `fun_f9/_hooks.md`: copy
`index.html` into `_f11_probe/index.html` as a REAL file (never a symlink),
patch the copy for coarse pointer, `wrap.html` 390×844 iframe, server on 3019
(`cloud_show_dev_server(3019)` if a pv host is needed), fresh profile,
`__rswLoadScreen.dismiss()` after the load screen is gone, click
`#survive-btn`, `__rsw.survival.hud.closeCards()`. Frame = the iframe whose
url matches `_f11_probe/index.html`. Shots via CDP `Page.captureScreenshot`
clip 390×844. Delete `_f11_probe` when done. No probe call uses `anywhere:true`.

Hooks set SAVE STATE only (`stageLate`, `stageChoiceLedger`, `setPlayerPos`,
`setSurvivalDay`, `setWanted`, `commitCrime`); every beat is played with real
`__rsw.pressUse()` + real card button taps (`#npc-dialogue button[data-late-choice]`,
radio `#sh-radio-dismiss`, `#sh-radio-replay`).

## F11 hooks (`window.__rsw`)

- `postGame()` → `{ v:1, active, endingId, title, day, resolveChoice, lastCallPlayed, returnedToLot }`.
  Loaded from `profile.flags.postGame`; saved with every `persistStory()`.
- `ending(override?)` → the full pure ending for the current state (or the
  override): `{ id, key, title, headline, lines[5..8], whatYouDid:[{id,words}],
  epilogue:{sam,nathan,della,pike,lot}, card:{kicker,title,line,lines,whatYouDid,body,objective,dismissLabel},
  epilogueCard:{title,line,body,dismissLabel}, creditsCard:{title,line,body,dismissLabel,newGameLabel},
  failures[], inputs:{resolveChoice, tollPath, samPath, samOutcome, samNameEarned, checkpoint, posters,
  council, wanted, day, ledgerIds, dead:{sam,nathan,della,pike,council}} }`.
  `override` keys: `{ arc, ledger, story, wanted, chits, contactsGone:{'npc-nathan':true,…}, day, checkpoint, posters, council }`.
- `showEnding()` → opens the ending card series for the current state (same as
  the real beat; sets the post-game flag, plays the last call once).
- `showEpilogue()`, `showCredits()` → open the next card directly (for shots if
  a card timed out while the screenshot was being taken).
- `returnToLot()` → close the card, mark `returnedToLot`, put Eli at the 1205
  lot (HOME_SITE 154,-683), toast `Free roam — Rogersville stays as you left it.`
- `newGame()` → resets story state only (story, arc, wanted, choice ledger,
  post-game flag). Inventory, base, storage and world data stay. Returns
  `{ early, mid, late, ledger, postGame }`.
- Existing: `choiceLedger()`, `consequences()`, `worldConsequences()`,
  `midLate()`, `reputation()`, `inventory()`, `survivalState()`, `pressUse()`,
  `toastText()`, `openJournal()`, `closeJournal()`, `contactsWalkerAll()`.

## Card DOM (the tall radio card)

- `#sh-radio-card` (class `sh-on sh-radio-tall`), body has class `ending-open`
  (hides `#rsw-touch`, `#use-btn`, `.sh-prompt`), `#rsw-survival-hud` has `sh-radio-on`.
- `#sh-radio-label` (kicker, e.g. `ENDING · DAY 22`), `#sh-radio-card .sh-radio-line`
  (the ending title, e.g. `THE HORNS COME DOWN`), `.sh-radio-body` (`pre-line`;
  the ending card body is `<headline>\n\n<lines>\n\nWHAT YOU DID\n· …`),
  `#sh-radio-objective` (`OBJECTIVE: Main story complete — free roam continues`),
  `#sh-radio-replay` (hidden unless given; on the credits card it reads
  `New game — story only`), `#sh-radio-dismiss` (`What came next` → `Credits` → `Return to the lot`).
- Measure per card: `getBoundingClientRect()` (expect left 8, width 374, top 150,
  bottom <= 824), `scrollHeight <= clientHeight` (no inner scroll),
  `#sh-radio-dismiss` and `#sh-radio-replay` height >= 50 px,
  `getComputedStyle(document.getElementById('rsw-touch')).display === 'none'`,
  `document.body.classList.contains('ending-open')`.

## Four divergent endings (state setup + the last beat played)

Common setup: fresh profile → `#survive-btn` → `setSurvivalDay(22)` →
`setPlayerPos(PIKE_SITE.x, PIKE_SITE.y)` (PIKE_SITE = 2190,-2666) →
`stageChoiceLedger([...])` → `stageLate('resolve', { ledgerFound:true,
nathanChoice:'keep-silent', resolveChoice:'unset', hideChoice:'hide',
samPath:'heroic' })` → **real Use** (`pressUse()` / tap `#use-btn`) → resolve card
`THE ROAD · RESOLVE` → tap the arm's button → **ending card opens**.

| Arm | `stageChoiceLedger([...])` | extra state | resolve card button |
|---|---|---|---|
| confront | `hide-sam, build-fence, show-brand, talk-sam, pay-toll, pike-contradict, read-notice, read-ledger, tell-nathan, confront-pike` | `samNameEarned:true` | `#npc-dialogue button[data-late-choice="confront"]` (`1. Confront Pike`) |
| families | `hide-sam, turn-in-sam, run-roadblock, tell-families` | `hideChoice:'turn-in'`, `samPath:'villainous'`, `setWanted(4)` | `[data-late-choice="families"]` (`2. Tell the families`) |
| cut | `send-sam-away, criminal-path, read-bounty, take-cut` | `hideChoice:'send-away'`, `setWanted(3)` | `[data-late-choice="cut"]` (`3. Take a cut`) |
| leave | `hide-sam, leave-pike, keep-silent` | — | `[data-late-choice="leave"]` (`4. Leave the road`) |

Expected ending titles: confront `THE HORNS COME DOWN`, families `THE FAMILIES KNOW`,
cut `A CUT OF THE ROAD`, leave `THE ROAD LEFT TO PIKE`. Each arm is a separate
fresh profile (or `newGame()` between arms).

Per arm collect:
1. `f11_ending_<arm>.png` — the ending card (all lines + the WHAT YOU DID list).
   Read `ending()` and `choiceLedger()`; check `ending().whatYouDid` ids and
   words equal the ledger entries in order (state dump `endings.json`).
2. Tap `#sh-radio-dismiss` (`What came next`) → `f11_epilogue_<arm>.png` — the
   epilogue card (SAM / NATHAN / DELLA / PIKE / THE LOT lines); record `epilogue`.
3. Tap `#sh-radio-dismiss` (`Credits`) → `f11_credits.png` — the credits card
   with `New game — story only` and `Return to the lot` (record both button
   heights and the card rect; shot this before tapping anything).
4. Tap `#sh-radio-dismiss` (`Return to the lot`) → wait for the toast →
   `f11_after_return_<arm>.png` (free roam at the 1205 lot, world state shown:
   `worldConsequences()` after return; `postGame().returnedToLot === true`,
   `postGame().active === true`, `postGame().lastCallPlayed === true`).
5. **Reload**: `page.reload()` (or goto the wrap URL again) → wait for
   `__rsw`, dismiss load screen, `#survive-btn`, `closeCards()` → read
   `postGame()`, `midLate().late === 'late-done'`, `choiceLedger()`,
   `worldConsequences()`, `ending().id` (must equal the arm's ending id).
   Shot `f11_reload_<arm>.png` (HUD/world after reload; the Load screen must be
   fully gone). Record `lastCallPlayed` stays `true` after reload (last call
   plays once; audio itself is not audible in the cloud browser — state the
   flag, do not claim you heard it).

Do at least two arms fully (ending → epilogue → credits → return → reload);
all four arms need the ending card shot + epilogue shot + state dump.

## Second run (same save, diverge)

Optional if time allows: from one save, use `newGame()` between arms only if
the "same save" wording needs a shared start — the boss's F11 evidence asks for
four divergent endings reached by state setup plus the last beat; the F10
divergence (same save at M1 and L3) is already proven in
`docs/evidence/fun_f10/`. Keep the ledger/state dump per arm.

## Failure states (no chits, Nathan dead, council gone, Sam gone)

In-page preview (no beat needed): `ending({ contactsGone:{'npc-nathan':true}, chits:0 })`,
`ending({ contactsGone:{'npc-may-doss':true,'npc-curtis-hale':true,'npc-leon-ward':true} })`,
`ending({ arc:{ resolveChoice:'confront', hideChoice:'send-away', searchOutcome:'sent-away' } })`,
plus `contactsWalkerAll()` (all 4 resolve choices `ok`, `beats.ending true`).
Also one real failure beat if cheap: `commitCrime({kind:'kill', npcId:'npc-nathan'}, {day:22, witnessed:true})`,
`chits` to 0 (spend or note), `setWanted(5)` → stage resolve → tap `Confront Pike`
→ ending card appears (`f11_ending_nathan_dead.png`), epilogue says Nathan is
dead in plain words. Record `ending().failures` and the epilogue lines.

## New game (story only)

After an ending + return: read `inventory()` and `base` (`baseBuild().listPieces?`
or `base.claimedSite`/`baseBuild().getClaimedSiteId()`), then `newGame()` → read
again: story/arc/ledger/postGame reset; inventory and base unchanged. Record in
`newgame.json`. Shot optional (`f11_newgame_after.png`).

## Files to write

`docs/evidence/fun_f11/playtest_f11.md` (plain: what was SEEN with exact
text/numbers and shot names; what is test-only), `playtest_state.json` or
`endings.json` (the 4 arms' `ending()` + `choiceLedger()` + `postGame()` before
and after reload), `README.md` index, the shots listed above.

## Notes for the run

- After `Return to the lot` the queued **L6 mission completion card** may open
  (modal `#sh-mission.sh-on`, button `#sh-mission-continue` = "Continue"). Tap
  Continue, then take the free-roam shot. That card is the F2/F8/F9 mission
  card, not part of the ending.
- The ending card times out after 60 s (epilogue 60 s, credits 90 s) and moves
  to the next card by itself. If a card timed out while the screenshot was
  delayed, re-open it with `showEnding()` / `showEpilogue()` / `showCredits()`
  (same models, same state) and say so in the write-up.
- Do not claim audio was heard: the cloud browser is silent. The last call is
  proven by `postGame().lastCallPlayed` (false before, true after the ending,
  stays true after reload) and the `radioVoice(8)` call in `showEndingCard`.

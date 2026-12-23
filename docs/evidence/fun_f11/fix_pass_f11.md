# F11 fix pass — ending card clear of HUD, Return to the lot lands at 1205 (390×844 live re-check)

Findings from the F11 evidence run (`playtest_f11.md` §5): the L6 toast / raid
banner floated over the ending card body, `#rsw-weapon-strip` overlapped the
bottom of the tallest (confront) ending card, and `returnToLot()` called the
argument-less `placePlayer(HOME_SITE.x, HOME_SITE.y)` so Eli landed at (26,−630)
instead of the 1205 lot. (Finding 4 was a probe artifact: `setSurvivalDay` is in
memory only; `postGame.day` stayed 22.)

## What changed
- `web/game.js` `applyMidLateEvent`: the `r.line` banner + HUD toast is skipped
  for `r.event === 'late-done'` (`if (r.line && r.event !== 'late-done')`); the
  ending card carries that line. The L6 mission ledger still uses `r.line`.
- `web/game.js` `clearToastsForEnding()` (called at the top of `showEndingCard`
  before the tall card opens): clears the HUD toast (`survival.hud.toast('')`),
  zeroes `#toast` opacity + `state.messageTimer`, hides `#raid-banner` and
  clears its timer.
- `index.html` `body.ending-open` rule now also hides `#rsw-weapon-strip`,
  `#rsw-survival-hud .sh-needs`, `#toast`, `#raid-banner` and
  `#rsw-survival-hud .sh-toast` while an ending / epilogue / credits card is up.
  On `Return to the lot` the class is removed and the HUD returns.
- `web/game.js` new `placePlayerAt(x, y)` (sets `player.x/y`, `v = 0`,
  `player.z = groundHeight(...)`, `snapChaseCamera()`); `returnToLot()` now
  calls `placePlayerAt(HOME_SITE.x, HOME_SITE.y)`. `placePlayer()` is unchanged
  for its spawn callers.
- Tests: `tests/js/f11_endings_test.mjs` +9 checks (hides strip/needs,
  toast/banner/HUD-toast hidden, `late-done` guard, `clearToastsForEnding`
  contents, call order in `showEndingCard`, `placePlayerAt` body, `returnToLot`
  uses it, no `placePlayer(HOME_SITE.x` caller) → **f11 PASS (217 checks)**;
  smoke `f11-ending-card-fit` extended with the same assertions (51 checks).

## Live re-check (390×844 coarse probe, real Use tap + real card taps)
Fresh profile → `setSurvivalDay(22)`, `setPlayerPos(2190,−2666)`,
`stageChoiceLedger([…10 ids])`, `stageLate('resolve', {ledgerFound:true,
nathanChoice:'keep-silent', resolveChoice:'unset', hideChoice:'hide',
samPath:'heroic', samNameEarned:true})` → real `#use-btn` tap → ledger card →
`1. Say nothing` → resolve card → `1. Confront Pike`.

| card | rect | scroll | buttons | HUD over it |
|---|---|---|---|---|
| ending `ENDING · DAY 22` / `THE HORNS COME DOWN` | 8,150 374×567, bottom 717 | 563 = 563 | `What came next` 52 px | strip `none`, needs `none`, `#toast` `none`, `#raid-banner` `none`, `#sh-toast` `none`, body has `ending-open` |
| epilogue `EPILOGUE · ROGERSVILLE` / `What came next.` | 374×312, bottom 462 | 308 = 308 | `Credits` 52 px | same, all hidden |
| credits `CREDITS` / `Rogersville Skate World` | 374×293, bottom 443 | 289 = 289 | `Return to the lot` 66 px, `New game — story only` 66 px | same, all hidden |
| after `Return to the lot` | — | — | L6 mission card `Continue` tapped | strip `flex`, needs `flex`, body no `ending-open`; toast `Free roam — Rogersville stays as you left it.` shown |

- Player position after `Return to the lot`: **x 154, y −683** (= `HOME_SITE`
  1205 lot; was 26,−630 before the fix).
- `postGame()`: `{active:true, endingId:'confront', title:'THE HORNS COME DOWN',
  day:22, resolveChoice:'confront', lastCallPlayed:true, returnedToLot:true}`.
- `ending().whatYouDid` ids = `choiceLedger()` ids in order (11 items).
- Raid banner text stayed `display:none`; the old line no longer floats.

Shots: `f11_fix_ending_confront.png` (ending card, no overlay),
`f11_fix_after_return_confront.png` (free roam at the 1205 lot).

## Not re-checked live
- The other three ending arms (families, cut, leave) were not re-played this
  pass; they share the same tall card + `ending-open` CSS and the same
  `returnToLot()`. Headless checks cover them.
- The `ending-open` rule is only checked at 390×844; smaller heights were not
  measured.

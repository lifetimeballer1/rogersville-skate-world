# F10 fix pass — radio card fit and probe hook (390×844 live re-check)

Findings from the F10 evidence run (playtest_f10.md §6): the F3/F8 radio card
(ending `MAIN STORY COMPLETE · FREE ROAM`, council notice, Ruth reveal,
bounty, toll seal) scrolled on a 390×844 phone, its dismiss buttons were
46 px, the guide hint chip drew over it, and the `stageLate` probe did not
reset `mainDone`; the `_hooks.md` resolve target was also wrong.

## What changed
- `web/survival_hud.js`: radio card dismiss buttons `min-height: 46px → 50px`
  (base rule). New portrait-phone block `@media (max-width: 520px) and
  (min-height: 700px)`: card `max-height: min(calc(100vh - 535px), 344px)`,
  `gap: 4px; padding: 7px 11px`, label 15 px, line 16.5 px, body 15 px/1.2,
  objective 14.5 px/1.15, and the action row is `position: static` (no
  sticky negative offset, so no hidden 2 px overflow). `radioCall` resets
  `radioCard.scrollTop = 0` on open.
- `index.html`: while a radio card is up (`#rsw-survival-hud.sh-radio-on`)
  the guide hint chip `#guide-hud` and `#hint` are hidden, so hint text
  never draws on top of the card.
- `web/game.js`: `__rsw.stageLate` now sets `mainDone: false` when it stages a
  late beat (re-staging on a `late-done` save works without passing it).
- `docs/evidence/fun_f10/_hooks.md`: resolve Use is at `PIKE_SITE`
  (2190,−2666) once the ledger is read; the ledger read itself is at
  `LEDGER_SITE` (2362,−2532) while no ledger is read.
- Tests: new smoke `f10-radio-cards-fit`; `f8-late-cards-fit` and
  `tests/js/f8_tollmen_test.mjs` now require radio buttons ≥ 50 px;
  `tests/js/f10_choices_test.mjs` adds 9 checks for the phone radio CSS,
  hint hiding, scroll reset and `stageLate` reset (+ `f10 PASS (543 checks)`).

## Live re-check (390×844 coarse probe, real Use + card taps)
| card | how shown | rect | scroll | button | hint |
|---|---|---|---|---|---|
| ending `MAIN STORY COMPLETE · FREE ROAM` | real path: `stageLate('resolve', {ledgerFound:true, nathanChoice:'keep-silent'})` → Use → `Say nothing` → Use → `Confront Pike` | 306×253 at y150, bottom 403 (stick top 512) | 249 = 249, no scroll | `Keep riding` 50 px | guide chip `display:none` |
| council notice `TOWN HALL BOARD · COUNCIL NOTICE` (with warm tone line) | real path: `stageLate('council')` at BOUNTY_SITE → Use | 370×345, bottom 505 | 343 = 343, no scroll | `1. Read the council notice` 50 px, `Walk away` 50 px | — |

Also measured by rendering the exact card texts through `hud.radioCall` on
the same phone frame: ending 253 px, council notice (warm / cold tone)
307 px, toll seal 253 px, bounty 288 px, ledger + Ruth reveal 269 px — all
`scrollHeight === clientHeight`, all buttons 50 px (wrapped 66 px), tallest
bottom 457 px, clear of the stick at 512 px.

Shots: `f10_fix_ending_card.png` (live ending card, full text, button
visible), `f10_fix_council_notice_card.png` (live council notice card, both
buttons visible).

## Not re-checked live
- The other tone strings of the council notice (cold/neutral wrapping): the
  cold variant was measured at the same 307 px by direct render only.
- `stageLate` reset was proven in the page (the council re-stage after the
  ending worked) and in the new headless checks; the old 2 px sticky overflow
  is gone by the static action row.

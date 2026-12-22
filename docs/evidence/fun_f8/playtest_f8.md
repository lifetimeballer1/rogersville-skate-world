# F8 Tollmen — browser evidence at 390×844

Branch `f7-nights-ten-days` working tree (PR #380 merged + F8 fixes; nothing committed by the evidence run).
Probe: `_f8_probe/wrap.html` iframe 390×844 over a copy of `index.html` with a faked coarse pointer (`matchMedia('(pointer:coarse)') === true`), served at `http://localhost:3019` through the preview host. Cloud browser ran at ~2 fps. Fresh profile (`localStorage.clear()`). The probe did **not** use `anywhere: true` (grep: zero occurrences in `web/game.js` and `web/mid_late_arcs.js`).
Every advance below was a real Use tap (`__rsw.pressUse()` at the site) and a real card button tap (`button[data-late-choice]`). `__rsw.stageLate(...)` was used only to set the save state before a beat (it never picks an action). To exercise the no-chits fail-forward the probe set `__rsw.inventory.chits = 0` in page (the L1 reward had given 4 chits).

## L1–L6 walk (seen in the browser)

| Beat | What was on screen / state |
|---|---|
| **L1 seals** | Standing at `HIGHWAY_72_EAST` (2232, −2482) opened the radio card **HIGHWAY 72 · TOLL SEAL** (card rect 306×300 at y 150; buttons: `Got it`). `lateWorld()` → `sealsVisible: 3, roadblock: true, signs: 4`. State `seals → checkpoints`, `sealsSeen: true`, mission plate **L2 Checkpoint and notice**. Seal prop shot: red painted toll seal on the asphalt under the player (`f8_l1_toll_seal_prop.png`). L1 mission card: **L1 · COMPLETE — The Tollmen hold the highway**, reward 4 chits / 1 fuel / 1 parts, `UNLOCKED The Tollmen seal is known`, `NEXT · L2 Face the toll checkpoint at Redrock`, buttons `Later` / `Continue` 161×52 at y 532 (`f8_l1_mission_card.png`). |
| **L2 checkpoint** | Use at `TOLL_CHECKPOINT` (2276, −2691): prompt `Pay the toll — 4 chits` → card **REDROCK TOLL CHECKPOINT** ("The Tollmen hold the road. Pick how to pass."), 370×396 at (10,160), bottom 556, `scrollHeight 394 = clientHeight 394`, 5 buttons 50 px, bottoms 311/369/427/485/543 (`f8_l2_checkpoint_card.png`). Zero-chits fail-forward: tapped `pay` with 0 chits → card stayed open, toast **`No chits. Run the checkpoint or leave.`**, state stayed `checkpoints` (`f8_l2_no_chits_failforward.png`). Tapped `ally` → `late: council`, `tollPath: ally`, card closed; notice prop `notice: true`. L2 mission card: **L2 · COMPLETE — Pay, run, or pick a side**, reward 4 chits / 2 food / 1 water, `UNLOCKED The checkpoint and the council notice`, `NEXT · L3 Face Vernon Pike at the Strip` (`f8_l2_mission_card.png`). |
| **L2 notice / L3 Pike** | The council notice reads at the Town Hall board (observation; `late: council → pike`). Use at `PIKE_SITE` (2190, −2667): prompt `Talk to Vernon Pike at the roadside` → card **VERNON PIKE · ROADSIDE STOP** ("Vernon Pike remembers Eli escaped Waterloo and stayed free. He claims he released him. Contradict him, play along, or leave."), 370×407 at (10,160), bottom 567, `scrollHeight 405 = clientHeight 405`, buttons: `Contradict him` 68 px, `Play along` 50, `Leave — the signs told the story` 50, `Walk away` 50, bottoms 380/438/496/554 (`f8_l3_pike_card.png`). `lateWorld().pikeVisible === true` at the stop. Tapped `contradict` → `late: bounty`, `pikeStance: contradict`. |
| **L4 bounty** | The Pike choice emitted the **WATERLOO BOUNTY POSTER** radio card: "Bull horns down. The brand on Eli's back.", body "Waterloo prison bounty posters carry the bull-horn mark. Wanted heat makes the road harder. The brand is on Eli's back and cannot be dropped.", `OBJECTIVE: Read the Waterloo bounty posters — the brand is the mark`, button `Got it` (306×300 at y 150, bottom 450) (`f8_l4_bounty_card.png`). `posters: 2`. Standing at the board read the poster (`bounty → resolve`, event `resolve`); `lateWorld()` → `posters: 2, ledger: true`. |
| **L5 ledger + Ruth** | Use at `LEDGER_SITE` (2361, −2531): prompt `Read the Tollmen ledger at Cypress Vault` → card **CYPRESS VAULT · TOLLMEN LEDGER** ("Ledger: Ruth Bell died 3 October, before Eli came. Families were charged for letters to the dead: Bell 6, Tate 4, Mercer 5."), 370×269 at (10,160), bottom 429, `scroll 267 = 267`, buttons `Read the Tollmen ledger` 50, `Walk away` 50 (`f8_l5_ledger_open_card.png`). Tapped `read-ledger` → `ledgerFound: true` and the ledger-choice card opens. With no letter handed (`letterHanded` false): prompt ends "The letter never reached Nathan.", only `Say nothing` + `Walk away` (50 px each) (`f8_l5_ledger_choice_no_letter.png`). With the letter handed: both `Tell Nathan about Ruth` and `Say nothing` + `Walk away` (50 px each), card 370×327, bottom 487 (`f8_l5_tell_nathan_card.png`). Tapped `tell-nathan` → `nathanChoice: tell`, `toldNathanRuth: true`, and the resolve card opens (`f8_l5_after_tell_nathan_resolve_card.png`). |
| **L6 resolve** | Use at `PIKE_SITE`: card **THE ROAD · RESOLVE** ("The ledger is out. Pike, the families, a cut, or the road. Eli picks."), 370×396 at (10,160), bottom 556, `scroll 394 = 394`, 5 buttons 50 px (`f8_l6_resolve_card.png`). Tapped `confront` → `late: late-done`, `mainDone: true`, `tollPath: confront`, `resolveChoice: confront`; radio card **MAIN STORY COMPLETE · FREE ROAM** — "The road is yours. / The Tollmen beat is settled. Free roam and the whole sandbox continue. No ending screen locks the save." + `OBJECTIVE: Main story complete — free roam continues`, button `Keep riding` (306×300 at y 150, bottom 450) (`f8_l6_ending_card.png`). Mission plate **L6 The ride goes on**; `body.className` still `rsw-playing` (free roam, no game over). |

## Health at the Pike stop

Stood at `PIKE_SITE` (2190, −2667) for 30 s (1 s waits + `__rsw.stepGame(0.25)` each second), HUD HEALTH row read **100 before, 100 after** (no health lost; the HUD health bar is full in `f8_pike_scene_no_health_lost.png`). The old hazard spot (2180, −2650, fire r 10 / noise r 12) is 18.9 m away; the new site is outside both radii (headless `f8_tollmen_test.mjs` + smoke `f8-no-site-in-hazard`). A separate 30 s sit on the old hazard coordinates was not run in the browser.

## Resolve branches (4) — state dumps in `resolve_branches.json`

| Choice | Ending radio card | `late` / `mainDone` / `resolveChoice` / `tollPath` / `samPath` |
|---|---|---|
| `confront` "1. Confront Pike" | MAIN STORY COMPLETE · FREE ROAM | `late-done` / true / `confront` / `confront` / neutral · shot `f8_l6_ending_card.png` |
| `families` "2. Tell the families" | MAIN STORY COMPLETE · FREE ROAM | `late-done` / true / `families` / unset / neutral · shot `f8_ending_families.png` |
| `cut` "3. Take a cut" | MAIN STORY COMPLETE · FREE ROAM | `late-done` / true / `cut` / `criminal` / `villainous` · shot `f8_ending_cut.png` |
| `leave` "4. Leave the road" | **NONE — BUG** | stays `resolve` / `mainDone:false` / `resolveChoice: unset`; toast **`Not now.`**, card stays open (`f8_resolve_leave_stuck.png`) |

**Issue found (root cause, not fixed here — evidence run owns no source):** `web/mid_late_arcs.js` `applyMidLateChoice` maps the card's `leave` choice id to `'pike-leave'` (the Pike card uses the same id). The `resolve` block only handles `confront-pike`, `tell-families`, `take-cut` (and the test walkers pass `'leave-pike'`), so the resolve card's "4. Leave the road" returns no event and the card answers "Not now.". The headless test uses `leave-pike`, so it passes while the card path is dead. Fix: give the resolve card's leave choice its own id (or an action map per stage) so `leave → leave-pike` in the resolve block; add a check that taps every card choice id through `applyMidLateChoice`.

## Issues found in the browser (not fixed here)

1. **Resolve `leave` branch dead** (above).
2. **Ruth reveal radio card never visible**: tapping `Read the Tollmen ledger` runs `applyMidLateEvent('ledger')` (shows the reveal radio card) and then `openLateChoiceCard()` in the same click; `openLateChoiceCard()` calls `survival.hud.closeRadioCall()`, so the reveal card is closed before it paints (polled every 80 ms — never seen). The Ruth line is readable on the ledger card itself ("Ruth Bell died 3 October, before Eli came…"), so the reveal is still on screen, but not as its own card.
3. **NATHAN · RUTH scene card never visible**: same pattern — tapping `Tell Nathan about Ruth` shows the scene radio card and immediately closes it to open the resolve card. State flips (`toldNathanRuth: true`, `nathanChoice: tell`) and the resolve card opens; the scene line is not seen.
4. **Radio-card dismiss buttons are 44 px high** (`Got it`, `Keep riding`), below the 46 px target used on the choice cards (50 px). Still tappable, but below the F6 palette minimum.
5. L1 seal radio card (`Got it`) and L2 council notice radio card were seen by text/rect only in the run (the L1 seal card's text was read at 390×844: 306×300 at y 150; the council notice card auto-closes when the next stage opens) — no dedicated PNG of those two radio cards.

## Test-only / not seen in the browser

- The L3/L4/L5/L6 mission-complete cards (only L1 and L2 were caught on screen; mission state was recorded for each beat: L2 → L3 → L4 → L5 → L6).
- `run` and `criminal` checkpoint choices (skate-speed gate / wanted heat), `play-along` and `leave` on the Pike card, dead-Nathan and no-letter `tell-nathan` blocking (headless).
- The negative run "stand on the old hazard spot (2180, −2650) for 30 s" (geometry covered by `f8-no-site-in-hazard`; the 30 s at the new PIKE_SITE was run and health stayed 100).
- Arrival sound, audio.

## Files

- `resolve_branches.json` — 4 resolve dumps.
- Shots (390×844): `f8_l1_toll_seal_prop.png` (painted seal on Highway 72), `f8_l1_mission_card.png`, `f8_l2_checkpoint_card.png`, `f8_l2_no_chits_failforward.png`, `f8_l2_mission_card.png`, `f8_l3_pike_card.png`, `f8_pike_scene_no_health_lost.png`, `f8_l4_bounty_card.png`, `f8_l5_ledger_open_card.png`, `f8_l5_ledger_choice_no_letter.png`, `f8_l5_tell_nathan_card.png`, `f8_l5_after_tell_nathan_resolve_card.png`, `f8_l6_resolve_card.png`, `f8_l6_ending_card.png`, `f8_ending_families.png`, `f8_ending_cut.png`, `f8_resolve_leave_stuck.png`.
- `_hooks.md` — hooks and script from the code pass.

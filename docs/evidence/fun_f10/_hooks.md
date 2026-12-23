# F10 — choices, consequences and side missions: phone-rig hooks and run plan (390×844)

Branch `f10-choices` (off `b2e2f1b2`). Source of truth: `web/f10_choices.js`,
`web/game.js`, `web/missions.js`, `data/game/missions.json`, `web/journal_ui.js`.

## Probe rig
Same recipe as `docs/evidence/fun_f9/_hooks.md` / `fun_f8/_hooks.md`: copy
`index.html` into `_f10_probe/index.html` as a REAL file (never a symlink),
patch the copy for coarse pointer, `wrap.html` 390×844 iframe, server on 3019,
fresh profile, `__rswLoadScreen.dismiss()` after ready, click `#survive-btn`,
`__rsw.survival.hud.closeCards()`. Frame = the iframe whose url matches
`_f10_probe/index.html`. Shots via CDP `Page.captureScreenshot` clip 390×844.
Delete `_f10_probe` when done. No probe call uses `anywhere:true`.

The probe may set SAVE STATE only (`stageMid`, `stageLate`, `stageSide`,
`stageChoiceLedger`, `setPlayerPos`, `setSurvivalDay`, `setWanted`,
`commitCrime` to kill contacts). Every beat, card and side job is played by
real `__rsw.pressUse()` + real card button taps (`#npc-dialogue button[data-mid-choice]`,
`[data-late-choice]`, `[data-side-choice]`, radio `Got it`).

## Read hooks (`window.__rsw`)
- `choiceLedger()` → `{ v, entries: [{ id, label, day, payoff:[slot, slot] }] }`
- `consequences()` → `{ checkpoint:{mode,label,line,colour,passToken?}, pikePosters:{mode,posters,crew,label,line},
  pikeCrew:{count,visible,label}, councilTone:{tone,label,line,colour}, samLine:{line,source},
  wantedHeat:{level,came,label,hot}, sideJob:{courierOpen,noteLocked,passToken,label}, rows:[6 × {slot,label,line,colour}] }`
- `worldConsequences()` → the above + `world:{ roadblockColour:'#7a8b1a|#7a8b6b|#b5502a', postersVisible, exposed (0..2),
  crewVisible (0..3), noticeColour, sealsVisible }` — read after `setPlayerPos` + a few seconds so `tickLateWorld` runs.
- `sideJob()` → `{ side:{job,step,choice}, where:'board'|'relay'|'scrap'|'job'|null, board:{chalk,chalkLocked,courierOpen,noteLocked},
  card:{id,name,prompt,choices[]}, effects:{courierOpen,noteLocked,passToken,label}, info:{job,title,ask,step}|null }`
- `journalModel()` → includes `consequences` (6 rows) and `side`; `openJournal()` / `closeJournal()` / `journalOpen()`.
  The sheet scrolls inside `#rsw-journal-body`; sections in order: NOW, LAST BEATS, WHAT CAME BACK, SIDE JOB, SAM, WHAT I CHOSE.
- `contactsWalker(choice)` → combined-failure summary `{ ok, resolveChoice, complete, beats:{early,mid,late,ending,ledgerRead},
  phases:{early,mid,late}, resolveChoiceSet, endingCard, steps, mismatches }`; `contactsWalkerAll()` → 4 summaries.
- `midLate()`, `samState()`, `lateWorld()`, `storyState()`, `reputation()`, `inventory()`, `missions()`, `missionHud()`,
  `pendingMissionCard()` (id of the queued F2 completion card), `survivalState()`, `pressUse()`, `toastText()`.
- Writers (save state only): `stageMid(mid, extra={}, flags={})`, `stageLate(late, extra={}, flags={})`,
  `stageSide(job,step,choice)`, `stageChoiceLedger(ids)`, `setPlayerPos(x,y)`, `setSurvivalDay(n)`,
  `setDayProgress(p)`, `setWanted(n)`, `grantResources({metal:6,cloth:4,chits:N})`, `commitCrime({kind:'kill',npcId}, {day:1, witnessed:true})`.
  Note `stageMid` resets `late:'none'`; `stageLate` sets `mid:'mid-done'`.

## Sites
| what | where | Use label |
|---|---|---|
| Last Stop chalkboard (board: OWH + today’s chalk job) | DELLA_SITE (2289.7, −2567.1), r 6 | `Read the Last Stop chalkboard` |
| Relay courier run | RELAY_SITE (1075, −1103), r 12 | `Relay courier run` |
| Workbench scrap run | HOME_SITE (154, −683), r 8 — only when mid `none` and no mid/late Use there | `Workbench scrap run` |
| Escort road (OWH step) | S_OWH target (1284, −1657), r 18 | `On the Way Home — the escort road` |
| Ridge cache (S_CHALK_1) | GLIMPSE_SITE (420, −980), r 18 | `Chalkboard job — the ridge cache` |
| Hold door (S_CHALK_2) | HOME_SITE (154, −683), r 18 | `Chalkboard job — hold the door at 1205` |
| Note wall (S_CHALK_3) | NATHAN_SITE (2359.7, −2547.1), r 18 | `Chalkboard job — carry the note to Nathan’s wall` |
| Courier step 2 | TOLL_CHECKPOINT (2276, −2690), r 22 | `Courier run — the Redrock checkpoint` |

Side cards use `#npc-dialogue.late-card` (same look as late cards): 50 px
buttons, cap `min(56vh,480px)`; buttons carry `data-side-choice`. Card ids:
board `take-owh` / `take-chalk`; OWH `move-patrol` / `leave-bed` / `drop-job`;
chalk `do-job` / `drop-job`; scrap `hand-in` / `not-yet`; courier `take-packet`,
`ride-pass`, `ride-ditch`. A done job closes the card and opens the F2
completion card (`MISSION · COMPLETE`, reward row, `Continue`/`Later`).

## Run 1 — two runs from the same save, diverge at M1 (hide choice)
Fresh profile → `setSurvivalDay(4)`.
- **Path A (hide + trust):** `stageMid('hide', { hideChoice:'unset' })`, `setPlayerPos(SAM_DOOR)` →
  Use → tap `hide` → `choiceLedger()` has `hide-sam` (payoffs `sam-line`,`side-job`).
  Then `stageMid('kinship', { hideChoice:'hide', samTrust:8, samNameEarned:false, kinshipKnown:false })` →
  Use → tap `talk-sam` → `consequences().samLine = { source:'name', line:'Sam: “Samuel Thadberry.” He said his own name.' }`.
  `openJournal()` → SAM + WHAT CAME BACK + WHAT I CHOSE show; shots `f10_m1a_journal_sam.png`,
  `f10_m1a_journal_choices.png`.
- **Path B (handed over):** same save copy: `stageMid('hide', { hideChoice:'unset' })` → Use → tap `turn-in` →
  `consequences().samLine.source = 'handed-over'`, `councilTone.tone = 'neutral'`; ledger has `turn-in-sam`
  (payoffs `sam-line`,`council-tone`). Shot journal `f10_m1b_journal_sam.png`.
- Checks: `choiceLedger().entries` ids differ; both save `survivalStore().flags.choiceLedger` (reload and read again to prove reload).

## Run 2 — same mid-done save, diverge at L3 (Pike)
Setup both arms: `stageLate('pike', {}, {})` (mid `mid-done`), `setPlayerPos(PIKE_SITE 2190,−2666)`.
- **Arm P (play along):** Use → card `VERNON PIKE · ROADSIDE STOP` → tap `play-along`
  (`[data-late-choice="play-along"]`). Then (read-bounty + ledger story, fast):
  `stageLate('resolve', { ledgerFound:true, nathanChoice:'keep-silent', toldNathanRuth:false })` → the resolve Use
  lives at PIKE_SITE (2190,−2666) once the ledger is read (`midLateTarget`: resolve → ledgerFound ? PIKE_SITE : LEDGER_SITE) → Use → RESOLVE card → tap `cut` (Take a cut).
  Result: `consequences().pikePosters = { mode:'paid', crew:2, posters:true }`, `worldConsequences().world.crewVisible = 2`,
  `pikeCrew.count = 2`, `checkpoint.mode = 'toll'`, journal rows. Shots: Pike site with crew (`f10_l3_p_pike_crew.png`).
- **Arm C (contradict):** Use → tap `contradict` → `resolve` at PIKE_SITE (2190,−2666; the resolve Use moves there once the ledger is read) → tap `confront` (Confront Pike).
  Result: `pikePosters.mode = 'exposed'` (`exposed` strip visible, `crewVisible = 0`), `councilTone.tone = 'warm'`,
  notice board colour `#7a8b6b`, journal `WHAT CAME BACK`. Shots: `f10_l3_c_pike_exposed.png`,
  council notice with tone (`f10_l3_c_council_notice.png`, card body contains the warm council line).
- **Checkpoint pass vs lock (third quick arm from the same pre-L2 save):**
  `stageLate('checkpoints')`, `grantResources({chits: 4})`, at TOLL_CHECKPOINT:
  - tap `pay` on `REDROCK TOLL CHECKPOINT` → `worldConsequences().world.roadblockColour === '#7a8b6b'`, mode `pass`, `passToken true`.
  - other profile/save: tap `criminal` → roadblockColour `'#7a1f1a'`, mode `locked`, `wantedHeat` up.
  Shots `f10_l2_pay_pass.png`, `f10_l2_criminal_lock.png` (stand on the road so the roadblock is in frame).
- **Side job lock/open from a choice:** `setSurvivalDay(3)` (chalk = S_CHALK_3 deliver a note):
  - arm with `run-roadblock` in the ledger → at DELLA_SITE Use → board prompt contains `locked tonight`, `board.chalkLocked true`,
    `sideJob().effects.noteLocked true`. Shot `f10_side_note_locked.png`.
  - arm with `pay-toll` → board prompt `The Relay courier run is open.` and `take-chalk` opens `S_CHALK_3`.
    Shot `f10_side_note_open.png`.
  (`stageChoiceLedger(['run-roadblock'])` / `['pay-toll']` is the quick save-state setter; or make the real L2 tap.)

## Run 3 — side jobs by real Use + card taps
- Board → `take-owh` → close card → at escort (1284,−1657) Use → `move-patrol` → F2 completion card
  (`ON THE WAY HOME` reward 3 chits, outcome title `The patrol turns back`). Shots `f10_side_board.png`,
  `f10_side_owh_card.png`, `f10_side_owh_complete.png`. Repeat the choice with `leave-bed` on the other arm
  (outcome title `A bed at the bar`).
- Chalk rotation: day 1 board lists `Clear a cache` (`S_CHALK_1`) → take → at GLIMPSE_SITE Use → `do-job` → completion card.
  Day 2 lists `Hold a door` (`S_CHALK_2`), day 3 `Deliver a note` (`S_CHALK_3`) — `sideJob().board.chalk` readout per day.
- Scrap run: `grantResources({metal:6, cloth:4})` (charges apply), `stageMid('none')` so 1205 is free, at HOME_SITE →
  Use `Workbench scrap run` → `take-scrap` → card reopens → `hand-in` → completion card (`WORKBENCH · SCRAP RUN`).
  Also show the fail-forward: before granting, take the job and read the card (only `not-yet`, `Not enough yet`).
- Courier run: at RELAY_SITE → Use `Relay courier run` → `take-courier` → card reopens → `take-packet` → closes →
  at TOLL_CHECKPOINT Use `Courier run — the Redrock checkpoint` → `ride-pass` (needs a pass: arm with `pay-toll`) or
  `ride-ditch` (no pass) → completion card (`RELAY · TOLL-RUN COURIER`).

## Run 4 — combined failure in the browser (all contacts dead, 0 chits, no letter, Sam gone, wanted 5)
1. Pure walker in the page: `contactsWalker('confront')` and `contactsWalkerAll()` → save `results` to the state dump
   (`ok true`, `beats` all true, `resolveChoiceSet`). Shot the console value is not needed; the dump is evidence.
2. Real-tap run to the ending on the live game: fresh profile, `setSurvivalDay(15)`,
   `['npc-nathan','npc-della','npc-may-doss','npc-curtis-hale','npc-leon-ward','npc-red-hollis','npc-sam','npc-vernon-pike'].forEach(id => __rsw.commitCrime({kind:'kill', npcId:id}, {day:15, witnessed:true}))`
   → `setWanted(5)` → `inv = __rsw.inventory(); inv.chits = 0` (and `saveInventory` via a real store action; read `inventory().chits === 0`).
   Letter: `storyState().letterHanded` must be false (fresh save) — check `journalModel().active` stays ask-driven.
   `stageMid('hide', { hideChoice:'unset' })` → at 1205 Use → tap `turn-in` (Sam gone) → `stageMid('brothers', { hideChoice:'turn-in', samTaken:true })`
   → three jobs (`job-fence`,`job-wood`,`job-water`) → `stageMid('secret')` → `keep-drawing` → `stageMid('kinship')` → `read-note` (no name).
   Then `stageLate('seals')` → `HIGHWAY_72_EAST` Use (seal card) → `checkpoints` → at TOLL_CHECKPOINT Use → card
   (`pay` fails clean, tap `run`) → `council` → at BOUNTY_MARKER `read-notice` → `pike` (Pike dead → `PIKE_SIGN_CARD`,
   `pike-leave`) → `bounty` `read-bounty` → `resolve` at LEDGER_SITE (2362,−2532) while no ledger is read: `read-ledger` → ledger card with only
   `Say nothing` (no letter/dead Nathan) → `resolve` → `confront` → `MAIN STORY COMPLETE · FREE ROAM` card
   (`#sh-radio-card` / `LATE_DONE_CARD`). Shots: `f10_combined_ledger_card.png`, `f10_combined_ending_card.png`.
   Record `midLate()` (late `late-done`, mainDone true), `choiceLedger()`, `journalModel().consequences`.

## Shots to collect (`docs/evidence/fun_f10/`)
`f10_m1a_sam_journal.png`, `f10_m1b_sam_journal.png`, `f10_journal_what_came_back.png`, `f10_journal_what_i_chose.png`,
`f10_seal_prop.png` (optional), `f10_l2_pay_pass.png`, `f10_l2_criminal_lock.png`, `f10_l3_p_crew.png`,
`f10_l3_c_exposed.png`, `f10_l3_c_council_notice.png`, `f10_side_board.png`, `f10_side_note_locked.png`,
`f10_side_note_open.png`, `f10_side_owh_card.png`, `f10_side_owh_complete.png`, `f10_side_chalk_complete.png`,
`f10_side_scrap_card.png`, `f10_side_scrap_complete.png`, `f10_side_courier_card.png`, `f10_side_courier_complete.png`,
`f10_combined_ledger_card.png`, `f10_combined_ending_card.png`.

## State dump (`docs/evidence/fun_f10/state_dump.json`)
Per arm: `ledger` (entries), `consequences` (six hooks + rows), `world` (colours/counts), `side` (job/step/card id),
`journal` (sections seen), `midLate`, `survivalState().health`, and per side job `pendingMissionCard` + chits before/after.
Combined-failure: `contactsWalkerAll()` + the real-tap ending state.

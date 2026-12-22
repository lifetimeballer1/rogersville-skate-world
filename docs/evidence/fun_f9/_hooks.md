# F9 Sam arc — phone-rig hooks and run plan (390×844)

Branch `f9-sam-arc` (off e63ce610). Source of truth: `web/mid_late_arcs.js`,
`web/story_actors.js`, `web/game.js`, `data/game/missions.json`.

## Probe rig
Use the same probe recipe as `docs/evidence/fun_f8/_hooks.md` (copy `index.html`
into `_f9_probe/index.html` as a REAL file, never a symlink; patch the copy for
coarse pointer; `wrap.html` 390×844 iframe; server on 3019; fresh profile; click
`#survive-btn`; wait for the load screen to be gone). Frame = the iframe whose
url matches `_f9_probe/index.html`. Shots via CDP `Page.captureScreenshot` clip
390×844. Delete `_f9_probe` when done. Nothing in the probe uses `anywhere`.

## What the probe may set (save state only) and what it must play for real
- `window.__rsw.stageMid(mid, extra = {}, flags = {})` — sets `early: 'early-done'`
  and the mid state (`mid`, plus any state fields in `extra`, e.g.
  `{ hideChoice: 'hide', hideDay: 12 }`). It also resets `late: 'none'` and `mainDone: false` so a path can be re-staged on the same save. It does NOT move a beat; every beat is
  then played through the real Use + card path at 1205.
- `window.__rsw.setPlayerPos(x, y)` — move Eli. Sites:
  - `GLIMPSE_SITE` = (420, -980) — ridge (M1 glimpse)
  - `HOME_SITE` = (154, -683) — 1205 steps; the Use target for every mid stage
    other than glimpse; `SAM_GATE` = (157.5, -678) works too.
  - `SAM_DOOR_SITE` = (154.8, -683); `SAM_YARD_SITE` = (156.5, -681.5);
    `SAM_BARN_SITE` = (138.2, -685.2) (the metal barn beside 1205).
- `window.__rsw.pressUse()` or tap `#use-btn` — opens the Sam card
  (`#npc-dialogue.open`), title + prompt + numbered buttons (`data-mid-choice`
  = choice id; text is `"1. <label>"`, …) + `Walk away`.
- Tap the real card button (`document.querySelector('#npc-dialogue button[data-mid-choice="<id>"]').click()`).
  A choice with no effect yet keeps the card open and toasts the reason
  (e.g. low-trust `talk-sam`: "Sam keeps his own counsel…").
- `window.__rsw.closeNpcDialogue?.()` — only to dismiss the "Walk away" state.

## Read state (all from `window.__rsw`)
- `samState()` → `{ mid, trust, outcome, presence:{visible,where,clip}, where, visible,
  pos:{x,y} (world metres, from earlySam), anchor, clip (current anim name),
  probes, yardPieces, yardJobs[], hideChoice, samTaken, nameEarned, kinshipKnown,
  prisonSecret, journal:{active,trustLine,lastLine,coatTag,room,outcome,nameEarned} }`
- `midLate()` → full arc state (`mid, samTrust, hideChoice, defenseChoice,
  samProbes, yardPieces, yardJobs, searchOutcome, samTaken, brandChoice,
  kinshipKnown, prisonSecret, samNameEarned, late, …`).
- `midTrust()` → the trust number (state dump only; never in the HUD).
- `samJournal()` → the journal-only words (trust band, last line, coat tag, room).
- `journalModel()` → full journal model incl. `sam`; `openJournal()` / `closeJournal()`
  open the real sheet (Pause → Journal); the sheet has a `SAM` section.
- `survival.nightRaid` etc. are NOT needed for F9.

## Sam anchors per stage (hide path) — for screenshots
| mid stage | Sam where | anchor | clip |
|---|---|---|---|
| glimpse | ridge | GLIMPSE_SITE ±loop | Walk |
| sneak | ridge | GLIMPSE_SITE ±loop | Walk |
| hide | door | SAM_DOOR_SITE | ListenNod / TalkGesture while card open |
| defend (M2) | fence line | SAM_YARD_SITE loop | RepairTech / Walk |
| search (M3) | barn (hidden) | SAM_BARN_SITE | ListenNod |
| brothers (M4) | fence line | SAM_YARD_SITE loop | RepairTech / Walk |
| secret (M5) | yard | SAM_YARD_SITE | Idle / TalkGesture |
| kinship (M6) | door | SAM_DOOR_SITE | Idle / TalkGesture |
| mid-done | barn | SAM_BARN_SITE | Idle |
Sam is hidden when handed in, sent away, taken or dead. He never moves toward
the player. Three Shepherds stand at `SAM_GATE` during `search`.

## Card ids / labels per beat (what to tap)
- hide: `hide` "1. Hide Sam inside 1205" · `turn-in` "2. Hand Sam to the Shepherds" · `send-away` "3. Send Sam away"
- defend (hidden): `fences` "1. Place fence pieces in the 1205 ditch" · `torches` "2. Place torch pieces by the yard" · `skip-defense` "3. Skip the defenses"; (Sam gone) only `skip-defense` "1. Wait out the nights alone".
  Picking `fences`/`torches` places real base pieces at 1205 and adds the placed count to the yard counter (`yardPieces`). Trust: +1 for the first defense type, +1 for the second.
- search (hidden): `defend-sam` "1. Stand at the gate — fight for Sam" · `send-sam-away` "2. Send Sam away with them watching" · `hand-over` "3. Hand Sam over at the gate". The hide roll: score = yardPieces + defense bonus (fences or torches +1, both +2) + (trust ≥ 3 ? 1 : 0) ≥ 3 = win. Win → Sam stays hidden (trust +2); lose → Sam is taken (trust −1). The F2 mission M3 reward also grants +1 trust.
  Handed-in: only `hand-over`. Taken: only `see-evidence`.
- brothers: the card lists the remaining jobs (ids `job-fence`, `job-wood`, `job-water`): "1. Mend the fence line" / "2. Split wood for the stove" / "3. Haul water to the barn" (or "… alone" when Sam is gone). Three jobs → secret. Trust +1 per job only when Sam is hidden.
- secret: hidden → `show-brand` "1. Show Sam the brand" (trust +2) · `hide-brand` "2. Keep the jacket on"; gone → `keep-drawing` "1. Keep the drawing".
- kinship: hidden, trust ≥ 6 → `talk-sam` "1. Ask Sam for his name" (trust +1, name earned, → mid-done) · `read-note` "2. Read the coat tag" (→ mid-done, no name). Hidden, trust < 6 → `talk-sam` keeps the card open ("Sam keeps his own counsel…") · `read-note` closes with the coat tag. Gone → only `read-note`.
- Every stage change fires the F2 mission completion card (`M<n> · COMPLETE`, reward row, `NEXT · M<n+1>`, buttons `Continue` / `Later`, 50 px) and the HUD plate reads M1..M6.

## Trust checkpoints (state dump per step)
Trust starts 0. Hide+trust path: `hide` 2 → `fences` (+1) 3 → `torches` (+1) 4 → fight win +2 = 6 → M3 reward +1 = 7 → `job-fence` 8 → `job-wood` 9 → `job-water` 10 → `show-brand` 11 → `talk-sam` 12 (name earned). Record `samState().trust` after each tap.
Handed-over path: `turn-in` −4 → M3 reward +1... (search hand-over −3) → jobs +0 → `keep-drawing` → `read-note`: name never earned.
Sent-away path: `send-away` −1 → `skip-defense` → `hand-over` −1 → jobs +0 → `keep-drawing` → `read-note`.
Taken path (extra): `hide` → `skip-defense` → two nights (`forceSearch` or two day ticks) → `defend-sam` loses → `samTaken: true`, outcome `taken`, then jobs → `keep-drawing` → `read-note`.

## The three required runs (fresh profile per run, or stage back with stageMid)
Each run starts at `stageMid('glimpse', {}, {})`, then plays every beat with real Use + card taps:
1. **hide + trust**: stand (420,-980) → Use at ridge → `see-evidence`/continue (glimpse→sneak is automatic on the near-site Use) → walk to 1205 (154,-683) → Use (sneak→hide) → Use → card `hide` → Use → card `fences` → Use → card `torches` → night probes: set the day forward (`stageMid` is not needed; the real `tickMidLateStory` increments on a day change — in the probe call the real `advance`? simplest: wait for two day ticks with `setDayProgress` or call the real Use with the stage at defend and let `forceSearch` come from two days; if too slow, use the F7/F8 day hooks `__rsw.setDayProgress(0.99)` twice) → Use → card `defend-sam` (win) → jobs ×3 → `show-brand` → `talk-sam` → `mid-done`.
   Shots: Sam on the ridge (`f9_m1_sam_ridge.png`), Sam at the door + hide card (`f9_m1_door_card.png`), fence line + defend card (`f9_m2_fence_card.png`), search: Shepherds at the gate + Sam in the barn (`f9_m3_search.png`), a yard job card (`f9_m4_yard_job_card.png`), brand card (`f9_m5_brand_card.png`), kinship card + name line (`f9_m6_kinship_card.png`), HUD plate and a mission completion card (`f9_m1_complete_card.png`), journal SAM section (`f9_journal_sam.png`), end shot at mid-done (`f9_hide_trust_mid_done.png`).
2. **handed over**: `stageMid('hide', { hideDay: 12 }, {})` → at 1205 Use → `turn-in` → Use → `skip-defense` → wait two nights → Use → `hand-over` → jobs ×3 → `keep-drawing` → `read-note` → `mid-done`. Shots: search with Sam gone (`f9_handed_search.png`), end (`f9_handed_mid_done.png`).
3. **sent away**: `stageMid('hide', { hideDay: 12 }, {})` → `send-away` → `skip-defense` → two nights → Use → `hand-over` → jobs ×3 → `keep-drawing` → `read-note` → `mid-done`. Shots: (`f9_sent_search.png`), end (`f9_sent_mid_done.png`).

For each run write `trust` after every tap and a full `midLate()` dump at the end into `docs/evidence/fun_f9/state_dump.json` (keyed by path). Also record at each card: title, button labels + rects (all inside 390×844, height ≥ 46 px), and `#npc-dialogue` scrollHeight vs clientHeight (must be equal: no scrolling).

## What to check in the live page (adversarial)
- Sam's `samState().pos` stays on his anchor (ridge/door/barn/yard) while the player moves far away — he never follows.
- The HUD objective and cards never show a trust number; the journal `SAM` section shows words only.
- No `anywhere: true` is used by the probe.

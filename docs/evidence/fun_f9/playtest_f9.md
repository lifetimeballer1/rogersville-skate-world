# F9 — Sam arc phone-rig playtest (390×844)

Branch `f9-sam-arc` (off `e63ce610`). Browser: cloud browser, 390×844 iframe,
coarse-pointer copy of `index.html` in a temporary `_f9_probe/` (deleted after
the run). Probe set save state only (`stageMid`, `setPlayerPos`,
`setSurvivalDay`). Every beat was played through the real Use action and real
card button taps. No `anywhere: true` was used.

Raw numbers per step: `state_dump.json`. Hooks: `_hooks.md`.

## What was seen

### Path 1 — hide + trust (M1 → M6 → mid-done)
- **M1 glimpse/sneak — ridge**: `stageMid('glimpse')` at the ridge (420, −980) + Use → `sneak`. Sam on the ridge at (418.27, −980.69), anchor (420, −980), clip `Walk`, visible. HUD: `Find the boy who looks like Eli` / `Follow the small tracks toward 1205 — 400 m`. Shot `f9_m1_sam_ridge.png`.
- **M1 hide — 1205 door**: walk to 1205 → `hide`. Sam at the door (154.8, −683), clip `ListenNod`, visible. Card `Sam — 1205 doorstep` (370×389 at y 160, scroll 387 = 387; buttons 50/50/50 px + `Walk away` 50 px). Shot `f9_m1_door_card.png`.
- Tap `1. Hide Sam inside 1205` → `defend`, **trust 2**. HUD plate: `Hold 1205 a few nights — fences, torches, or neither`.
- **M2 defend — fence line**: Sam at the fence loop (156.53, −681.52), clip `Walk`, visible. Card `Sam — 1205 yard` (`Night 0 · yard pieces 0`, buttons 68/50/50 + Walk away 50, scroll 380 = 380). Shot `f9_m2_fence_card.png`.
  - Tap `fences` → **trust 3**, `yardPieces 6` (real fence pieces placed at 1205).
  - Tap `torches` → **trust 4**, `yardPieces 10`, defense `both`.
  - Day rolled 1 → 3 (setSurvivalDay); the search arrived through the two-day fallback; `probes` read 0 there (the day rolled onto a held tick; real probe counting is shown in paths 2 and 3).
- **M3 search**: Shepherds at the 1205 gate; Sam hidden in the barn at (138.2, −685.2), clip `ListenNod`, visible. HUD: `Settle the Shepherd search for the boy — 6 m`. Shot `f9_m3_search.png`. Card `Shepherds at the 1205 gate` (370×356, scroll 354 = 354, buttons 50/68/50 + Walk away 50). Shot `f9_m3_search_card.png`.
  - Tap `Stand at the gate — fight for Sam` → hide roll won (`searchOutcome: 'fight-win'`), Sam stays hidden, **trust 7** (4 + 2 fight + 1 M3 reward), `brothers`.
- **M4 brothers — three yard jobs**: card `Sam — the fence line` (`Jobs done: 0 of 3`, buttons 50/50/50 + Walk away 50, scroll 362 = 362). Shot `f9_m4_yard_job_card.png`.
  - `job-fence` → trust 8; `job-wood` → trust 9; `job-water` → **trust 10** (cap), `secret`.
- **M5 brand**: card `Sam — the brand` (`Show Sam the brand` / `Keep the jacket on`, 50 px, scroll 304 = 304). Shot `f9_m5_brand_card.png`. Tap `show-brand` → `kinship`, trust stays 10 (cap; +2 clamped), `prisonSecret: true`, `brandChoice: 'show'`.
- **M6 kinship**: Sam at the door (154.8, −683), clip `Idle`. Card `Sam — the yard` (`Ask Sam for his name` / `Read the coat tag`, 50 px, scroll 278 = 278). Shot `f9_m6_kinship_card.png`. Tap `talk-sam` → `mid-done`, **nameEarned: true**, `kinshipKnown: true`, `prisonSecret: true`, outcome `hidden`. Shot `f9_hide_trust_mid_done.png`.
- **Journal** (`f9_journal_sam.png`): NOW `Skate Highway 72 and read the toll seals`; LAST BEATS `Kinship` (4 chits · 4 wood · 2 food · Kinship: Samuel Thadberry), `The brand` (3 chits · 2 cloth · Sam keeps the prison secret), `Brothers, working` (3 chits · 4 wood · 1 food · The yard work is done); **SAM** section: `Sam trusts Eli.` / `Sam: “Samuel Thadberry.” He said his own name.` / `Coat tag inside Sam’s coat: SAMUEL THADBERRY.` / `Sam’s room is the barn: a bedroll, a tin cup, a coat on a nail. Not Eli’s room.` Words only, no number.

### Path 2 — handed over (clean staging on the same save)
- `hide` at the door, Sam (154.8, −683) `ListenNod`. Tap `turn-in` → `defend`, **trust −4**, outcome `handed-in`, Sam not visible.
- Defend card `1205 — the yard` has only `Wait out the nights alone`; tap `skip-defense`.
- `setSurvivalDay(2)` → **probes 1**; `setSurvivalDay(3)` → **probes 2 → search** (real nightly probes drove the search).
- Search card `Shepherds at the 1205 gate` shows only `1. Close the gate on the Shepherds` (50 px, scroll 220 = 220). Shot `f9_handed_search.png`. Tap → `brothers`, trust −4.
- Brothers card `1205 — the yard work` — labels end `alone` (scroll 362 = 362); three jobs → `secret` (trust stays −4).
- `keep-drawing` (`Sam’s coat — the drawing`) → `kinship`; `read-note` (`1205 — the coat tag`) → `mid-done`, trust −4, `nameEarned: false`, `kinshipKnown: true`, `prisonSecret: true`, outcome `handed-in`. Shot `f9_handed_mid_done.png`.
- Note: on this reused save M1–M5 were already completed, so the M3 +1 trust reward did not pay again (one grant per mission, as designed). On the fresh profile (path 3) it paid: −1 → 0.

### Path 3 — sent away (fresh profile)
- `stageMid('hide', {hideDay: 12})`: Sam at the door (154.8, −683) `ListenNod`, trust 0.
- Tap `send-away` → `defend`, **trust −1**, outcome `sent-away`, Sam not visible; `skip-defense` (card `1205 — the yard`).
- Day rolls after closing the M1 mission card → **probes 2 → search**; shot `f9_sent_search.png`.
- `hand-over` → `brothers` (**trust 0**: −1 + M3 reward +1); three jobs alone → `secret`; `keep-drawing` → `kinship`; `read-note` → `mid-done`, trust 0, `nameEarned: false`, `kinshipKnown: true`, `prisonSecret: true`, outcome `sent-away`.

### Adversarial checks in the live page
- **Sam never follows**: at `brothers` Sam sat at (156.59, −681.56). Player moved to (120, −660) → Sam (157.0, −681.84); player moved to (100, −640) → Sam (157.54, −682.19). He stays on his fixed fence loop around SAM_YARD_SITE.
- **Low-trust kinship** (`f9_m6_low_trust.png`): `stageMid('kinship', { hideChoice: 'hide', samTrust: 2 })`. Card prompt: `Sam: “They said my brother died. You have his face.” Sam keeps his own counsel. He does not say his name yet.` Buttons: `1. Ask Sam — he keeps his own counsel` (68 px), `2. Read the coat tag` (50 px), `Walk away` (50 px), scroll 322 = 322. Tap `talk-sam`: card stays open, state stays `kinship`, toast `Sam keeps his own counsel. He does not say his name yet. Read the coat tag.`, `nameEarned: false`. Tap `read-note` → `mid-done`, `nameEarned: false`, `kinshipKnown: true`; journal: `Sam watches from the barn door.` / `Sam: “I stay my own.”` / coat tag / barn room.
- **No trust number in the HUD**: plates seen: `Find the boy who looks like Eli`, `Hold 1205 a few nights — fences, torches, or neither`, `Settle the Shepherd search for the boy — 6 m`. Trust words appear only in the journal SAM section.
- **Clips seen**: ridge `Walk`; door `ListenNod`; fence `Walk`; barn `ListenNod`; yard/kinship `Idle`.
- **Cards fit**: all six cards 370 px wide at y 160, height 280–389 px, `scrollHeight == clientHeight` on every one; buttons 50 px (two long labels wrap to 68 px); `Walk away` 50 px.

## Bugs the browser run caught (fixed, re-checked)
1. `stageMid` kept a previous `late` stage, so re-staging on a used save gave the late Use label. The hook now resets `late: 'none'` and `mainDone: false`; re-checked live (brand → kinship clean).
2. `samNameEarned` / `searchOutcome` from an earlier playthrough stayed set after a later hide choice. `hide-sam`, `turn-in-sam` and `send-sam-away` now reset both; re-checked in the clean handed-over and fresh-profile sent-away runs.
3. The late arc could open while the mid arc was not done (`action: 'see-evidence'` with `earlyDone`). The late arc now opens only at `mid-done`; covered in `f9_sam_test.mjs`.

## Not seen in the browser / test-only
- Mission **completion cards** as PNG: none captured. The F2 completion ran (journal LAST BEATS carry the M4/M5/M6 reward lines and the M1–M6 mission cards were observed open during the run, e.g. they held the sim until `Close`, measured when probes did not tick), but no clean PNG exists. Completion cards are covered by `fun_smoke_test` / `f9_sam_test`.
- End PNG for the sent-away run: the call hit the 100 s cap after the last tap; the end state was read (mid-done, trust 0, sent-away, nameEarned false) but `f9_sent_mid_done.png` was not written.
- `kinship` clip while the card is open (`TalkGesture`): sampled `Idle` before the card; `TalkGesture` is asserted in the unit test.
- A `RepairTech` still frame: Sam was always mid-loop (`Walk`) when sampled at the fence line; `RepairTech` for the standing fence clip is asserted in the unit test.
- Taken (fight-lose) path and the dead-Sam path in the browser: unit tests only (`f9_sam_test.mjs`, slice 4 walker).
- Audio: none.

# F7 fix pass — browser proof (390×844, 2026-12-22)

Branch `f7-nights-ten-days` working tree (same PR #406). Rig: Freebuff cloud VM, headless Chromium at 390×844 (`_f7_probe/wrap.html` iframe, removed after the run), probe copy of `index.html` with a faked coarse pointer (`matchMedia('(pointer: coarse)')` → true), served at `http://localhost:3019`, about 2 fps.

Setup: claimed 1205, placed a campfire at (160, −684) (60 hp, wood 10 → 5), a barricade piece at (161, −685) (45 hp, wood 5 → 3), and barricaded the house front door to tier 1 (70–100 hp) through the real Build palette button `#bb-house-barricade` (probe top-up `grantResources({ wood: 4 })`; the 4-wood charge is real).

Note on the first pass: the first screenshots showed the load screen ("TAP TO START") over the game. They were discarded. After a reload the load screen was dismissed with `__rswLoadScreen.dismiss()` (`ready gone`) and the game was visible; all shots below are from the retake.

## 1. Shepherd lit → rides off at the house door, door takes no damage — PASS

The barricade piece was rubbled first (`applyDamage(…, 999)`) so the **house front door** was the only intact barrier. `armShepherdNight(10)` → `raidEvent('shepherd', 10)`:

- Start: kind `shepherd`, wave 4, target `door` (house opening index 100000, **Front door 70/100**).
- At the door: Shepherd actors `attacking` at (154.05, −682.72); HUD line **`Shepherds at your Front door (70/100)`**; banner `Shepherds ride the ridge — 4 Shepherds test the yard.` Shot `f7_fix_shepherd_lit_at_house_door.png`.
- Next ticks: banner on screen **`The Shepherd sees the firelight at 1205 and rides off.`**; actors `leaving` (the two at the door are gone from the yard, the two still walking from the ridge remain); **Front door 70/100 → 70/100, 0 damage**. Shot `f7_fix_shepherd_lit_rides_off.png`.

The player stood at (147, −695) so the Shepherds went for the door (in an earlier pass, standing in the yard at (156, −680) made them spot and hunt the player). The house is off-camera from that stand point; the HUD front-line label and the banner are what the shots show. State in `fix_pass_state.json` → `proof_1_shepherd_lit_house_door`.

Before the fix (F7 evidence run) the light check sat after `opts.applyDamage`, so a lit-yard Shepherd landed a hit (door 100 → 88). Now the check runs at the top of `hitBarrier`, before any damage, for a base piece or a house opening alike.

## 2. Night-3 silhouette line on the live HUD — PASS

Day 3, night progress 0.865 → the beat fires; the HUD card `.sh-intro.sh-on` (rect 0, 0, 390×844, opacity 1) reads **`NIGHT 3 · 1205`** / `The radio spits static. Something is standing outside the front door — still, watching. It does not knock.` The bottom banner shows the same line (with the Hallow lead). Shot `f7_fix_night3_hud_line.png` (DAY 3, Night, 21:23). State in `fix_pass_state.json` → `proof_2_night3_hud_line`.

## 3. Live raid, player kill, kills > 0 in state and dawn report — PASS (state + report text); dawn-card PNG not captured

Day 4, `raidEvent('raider', 4)`: one raider, target house front door. It stopped at the door and went `attacking` at (154.05, −683.28), hp 65/65. The player swung with **`__rsw.playerSwing()`** (the real swing; the request is the one the game builds in `weapons.js performHit`) while standing 1.25 m around the raider: **hp 65 → 31 → 0 in 12 swings**.

- `nightRaid.state()` after the kill: `{ phase: 'done', active: false, kills: 1, actors: [] }`.
- `nightRaid.getReport()`: `{ reason: 'slain', day: 4, kills: 1, lines: ['Held: you drove the raiders off — 1 down.', 'Broke: nothing.', 'Cost: nothing stolen.'] }`.
- Real dawn after `setDayProgress(0.9995)`: the game's own dawn card was seen in the live DOM as `.sh-intro.sh-on` reading `DAY 5 · DAWN REPORT / Held: you drove the raiders off — 1 down. / Damaged: Front door 97/100 / Cost: 3 hp off 1 piece, nothing stolen. / Weather wear: barricades lost a little HP. / Banked: 6 wood · 2 metal · 8 cloth · 1 junk.`
- **No screenshot of that card**: it shows for 6 s and the day crossed 0–25 s after the progress jump (uneven on the cloud browser, 2 fps and 1–3 s per probe call), so the card faded before a capture landed. The earlier kill-run screenshots had the load screen over them and were deleted. State in `fix_pass_state.json` → `proof_3_live_raid_kill`.

## Test-only / not seen in the browser

- The Shepherd rode off after the first bump-attempt at the door; the **unlit** control (Shepherd keeps hitting) is covered by `f7_nights_test.mjs`.
- Arrival sound, the fence stop in the browser (F6 evidence + headless test), audio.
- The dawn-card screenshot for the kill report (above).

## Files

- `f7_fix_shepherd_lit_at_house_door.png` — HUD `Shepherds at your Front door (70/100)`, raid banner, night 10.
- `f7_fix_shepherd_lit_rides_off.png` — banner `The Shepherd sees the firelight at 1205 and rides off.`, HUD still 70/100.
- `f7_fix_night3_hud_line.png` — `NIGHT 3 · 1205` card with the line on screen, 390×844.
- `fix_pass_state.json` — raw numbers for all three proofs.

# F6 base building and holding the yard — browser evidence

Date: 2026-12-22. Build: F6 branch working tree. Host: Freebuff cloud VM, headless Chromium at 390×844 (`_f6_probe/wrap.html` iframe, removed before commit), served at `http://localhost:3019` through the preview host.
The probe page fakes a coarse pointer (`matchMedia('(pointer: coarse)')` returns true) so the game boots as `PHONE_BOOT` and skips the baked ground grid `web/ground.bin` — the exact F6 P1 condition. `matchMedia('(pointer: coarse)').matches` read `true` inside the game frame.
Cloud browser ran at about 2–3 fps. Raid steps were advanced with `__rsw.stepGame(0.1)` (the real frame update).

## P1 — phone ground fix (first result)

| Check | Result |
|---|---|
| Coarse pointer boot (`PHONE_BOOT`), no baked grid | `matchMedia('(pointer: coarse)').matches === true` |
| Place a campfire on the 1205 lot | `basePlaceAt(160, -684)` → `{ok: true}`; wallet wood 10 → 5; piece `campfire hp 60 cell [6.5, 3]` |
| Place a fence on the 1205 lot | first tries answered `blueprint-locked` (the fence blueprint is a real pickup). Took it through the real Use button at the 1295 grey house (`Take Fence + gate blueprint` → `Blueprint learned: fence gate`). Then `basePlaceAt` accepted 6 fences and 1 gate (`{ok: true}`), no `no-ground` at any point |
| Old behaviour | In the F5 probe the same coarse boot answered `no-ground` for every base placement. It did not happen once here |

Shot: `f6_p1_phone_coarse_fence_campfire.png` (campfire standing on the lot under coarse boot).

## Phone build session at 390×844

- Entered through the real lot pill (`#bb-action`, "Claim this lot 1205 …") which opens the palette (`#bb-panel`).
- Measured boxes (getBoundingClientRect, 390×844): panel x 6, y 436, w 378, h 400, bottom 836, right 384 → fits the screen; `#bb-done` 64×46 at (299, 447), inside the viewport and outside the scroll body; tabs 170×46; fence tile 86×131; arrows 46×46; Rotate 52×46; Place 95×46; Undo 64×44 (below the 46 px minimum — see Issues).
- Palette tiles show icon, name, cost and one role line. Observed text: Fence "4 wood · Stops them"; Gate "6 wood + 2 metal · You pass, they do not"; Campfire "5 wood · Light — they fear it"; Bedroll "4 cloth · Sleep to dawn"; Stash "6 wood · Keeps your haul safe"; Barricade "2 wood · Stops the front door"; Floor "Floor — house base"; Wall "Wall — slows them"; Door "Slows them"; Roof "Roof — closes the house"; Workbench / Beacon / Water Collector / Garden Plot / Board Rack show "Locked · blueprint" with their roles.
- Selected fence: `#bb-role` = "Stops them", `#bb-status` = "Fence ready — tap Place (4 wood)", Place lit.
- Built, via the palette ghost + `basePlaceAt` (real placement path, charged to the wallet): 6 fences (80 hp each) along x 160–161, 1 gate (120 hp) at (161, −683), 1 campfire (60 hp), 1 barricade piece (45 hp) at (161, −685). Closed with a real `#bb-done` tap (`isOpen false`, `buildMode false`).
- Wallet top-ups used to afford the full yard: `grantResources({wood: 20, metal: 6})` then `{wood: 24, metal: 8}` after the starting kit and the campfire. The charges themselves are real (fence 4 wood each, gate 6 wood + 2 metal, campfire 5 wood, barricade 2 wood; e.g. 5 fences took wood 24 → 4).
- Shots: `f6_palette_open.png`, `f6_palette_fence_selected.png`, `f6_yard_6_fences.png`.

### Yard status line — bug found in the browser, fixed, re-checked

First pass: `#sh-yard` existed, the player was on the claimed lot (`playerAtClaimedLot() === true`, 9 pieces), but the line stayed empty. Cause in `web/game.js` `updateSurvivalHud`: it called `base.playerAtClaimedLot()` on the base system, but `playerAtClaimedLot` lives on the build controller (`baseBuildUi`).

Fixed (`baseBuildUi.playerAtClaimedLot()`), then re-checked in the same probe (coarse boot, 9 pieces: 6 fences, gate, campfire, barricade): `#sh-yard` read `YARD · 6 fences · 1 light · door open`, `display: block`, on the lot; after moving to (400, −900) it read `""` (hidden, `:empty`). `f6-yard-status` smoke check and the F6 unit test assert that exact call. Shot `f6_palette_roles_above_fold.png` (taken in the re-check with the palette open over the yard).

## Repair loop (real taps)

- Scripted breach: `__rsw.applyDamage(fenceIndex, 999)` → `{ok: true, hp: 0, destroyed: true}` on fence index 4.
- Pill appeared: `#bb-repair-all` on, text `Repair Fence · rubble 2 wood + 1 metal` (cost shown in the same pill). `baseRepairAllInfo()` → `{count: 1, cost: {wood: 2, metal: 1}, label: 'Fence', rubble: true}`.
- Tapped the pill: fence hp 0 → 80 (all 6 fences 80 again), wallet wood 17 → 15, metal 14 → 13, pill hidden after.
- Second repair after the fence raid: pill read `Repair Fence 2 wood + 1 metal` (damaged, not rubble), tap → 80 hp, wallet −2 wood −1 metal.
- Shots: `f6_breach_rubble_repair_pill.png`, `f6_after_repair.png`.

## Night-4 raid (walking raid, `__rsw.raidEvent('start')` → `nightRaid.start(4, {wave: 4})`)

**At the fence (seen).** Fence index 2 was damaged to 18 hp so it was the weakest intact barrier (barricade 45). Raid started: day 4, wave 4, target `fence`, target index 2. With `stepGame(0.1)` the first raider walked to the outside face and stopped: actor state `attacking` at (160.94, −688.65); the fence footprint is centred (160, −688), half-width 1.0, half-depth 0.15, so the raider stopped 0.5 m outside the fence line and did not pass it. Fence hp 18 → 15 → 12 across hits (3 per hit, damage log amount 6 over two hits). Shot `f6_raid4_at_fence.png` shows the raider at the fence line with the `Repair Fence · 2 wood + 1 metal` pill up.
`nightRaid.atDawn()` report: `reason: 'held'`, damaged `[Fence, hp 12/80, amount 6]`, lines:
- `Damaged: Fence 12/80`
- `Raiders hit Fence (Tier 1) for 6 hp. (now 12/80).`
- `They left at dawn. You held the base.`
So the dawn report lists the damaged piece and leads with the new `Damaged:` line.

**At the barricade (NOT captured).** First start returned `false` because the leaving raiders from the fence raid were still active. Second start returned `true`, but the raid ended without touching the barricade (barricade stayed 45/45, no breach; the player stood in the yard at (156, −680) where raiders can spot and hunt the player). Then the cloud browser's CDP connection dropped during a long `stepGame` loop (100 s tool limit) and could not be reconnected, so the barricade-stop shot was not taken. The barricade piece is a `BARRIER_TYPES` target and the fence stop shows the same pathing/stop logic; barricade stop is test-only.

## Not reached in the browser — test-only

- **Pause-panel move-base button** hidden rule (`#move-base-btn` on the home lot): not checked in the browser (CDP dropped). Covered by `f6-move-base-pause` and the F6 unit test.
- **Toll choice label** (`Pay the toll — 4 chits` / `Run the roadblock — toll 4 chits`, objective `pay 4 chits`): test-only.
- **E8/E1 two-step Build pulse** (barricade then light, once per step): test-only.
- **Dawn report card on screen**: the report object and lines were read from `atDawn()`, the rendered card was not screenshotted.
- **Piece roles on floor/wall/door/roof tiles**: read from the palette DOM text, not screenshotted (shot shows the Camp tab).

## Issues found here — all three fixed, then re-checked

1. `updateSurvivalHud` asked `base.playerAtClaimedLot` (undefined) instead of `baseBuildUi.playerAtClaimedLot`; the yard line was dead. Fixed; re-checked in the browser (see above) and pinned in `f6-yard-status` + `f6_base_yard_test.mjs`.
2. Selected-piece role and status lines sat under the house-openings box inside `#bb-scroll` (below the fold at 390×844). Fixed: `scrollBody.append(head, stockEl, tabsEl, tilesEl, roleEl, statusEl, houseBox, …)`. Re-check in the browser: status line at y 695, role line at y 693, both inside the panel (panel y 436, bottom 836).
3. `#bb-undo` measured 44 px high. Fixed to 46 px; re-check in the browser: Undo 64×46 at (227, 447); Done 64×46 at (299, 447); tabs 170×46; tile 86×108; panel 378×400 at y 436, bottom 836 (fits 390×844).

Re-check dump: `recheck_after_fix.json` (coarse true, 9 pieces, yard text, palette boxes, yard empty off the lot).

## Files

- `playtest_state.json` — raw dumps: coarse flag, P1 placement results, wallet, palette boxes, tiles, yard attempt, breach/repair, raid fence states and report.
- `recheck_after_fix.json` — raw dump of the post-fix re-check (yard line on/off the lot, palette boxes with Undo 46 px and role/status above the fold).
- Shots: `f6_p1_phone_coarse_fence_campfire.png`, `f6_palette_open.png`, `f6_palette_fence_selected.png`, `f6_yard_6_fences.png`, `f6_palette_roles_above_fold.png`, `f6_breach_rubble_repair_pill.png`, `f6_after_repair.png`, `f6_raid4_at_fence.png`.

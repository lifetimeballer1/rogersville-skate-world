# F7 nights, raids and the ten days — browser evidence

Date: 2026-12-22. Branch `f7-nights-ten-days` (working tree, already tested by the coder: pytest 195 passed / 1 skipped, smoke 35 of 36 with the known fail, `f7 PASS (93 checks)`).
Host: Freebuff cloud VM, headless Chromium, game in a 390×844 iframe (`_f7_probe/wrap.html`, deleted before commit) served at `http://localhost:3019`. The probe copy of `index.html` fakes a coarse pointer (`matchMedia('(pointer: coarse)').matches === true`) and neutralises the `(pointer:fine)` rule. Cloud browser ran at ~2 fps.
The real game loop did not advance `nightRaid` actors during CDP waits (a walking actor did not move in 2.5 s of real time), so scenes were stepped with the raid module's own `__rsw.survival.nightRaid.update(0.2)` loop, same call the game loop makes. Base pieces were placed through `base.enter()` + `basePlaceAt` (real charges): barricade piece (2 wood) at (161, −685), campfire (5 wood) at (160, −684); the house front door was barricaded through the House tab (`#bb-house-barricade`): `front_door` tier 0 → tier 1, 100/100 hp. A `grantResources({wood: 4})` top-up was used before the house barricade (wallet 3 → 7 wood). Fences were blueprint-locked on the fresh profile, so no fence was built in this run (F6 proved the fence stop; F7 proves the barricade stop).

## Night 1 — one slow Hallow bumps the barricade and leaves (D1)

- Dusk line, pure hook `__rsw.duskWarning(1, flags)` (one action each):
  - no barricade, no light: `Dusk — one slow Hallow will bump the barricade tonight. Barricade the front door.`
  - barricaded, no light: `Dusk — one slow Hallow will bump the barricade tonight. Light the yard: one campfire.`
  - both: `Dusk — one slow Hallow will bump the barricade tonight. Stay in or sleep — the yard is ready.`
  - NOT seen on the HUD in this run: at a fresh E1 story stage the story plate kept `Broken “help” — outskirts. Ride out or wait` and the toast was stale (`Exited base building`). The live `#sh-objective`/toast dusk line is test-only until the story stage is past E1.
- Shot `f7_night1_dusk_warning.png` (day-1 yard at dusk with the HUD).
- `__rsw.nightKindFor(1)` → `hallow`. `__rsw.raidEvent('hallow', 1)` started: `wave: 1, kind: 'hallow', targetType: 'barricade', targetIndex: 0, targetHp: 45/45`; one actor `kind: 'hallow'` walked from (173.89, −665.49) to (161.76, −684.35) and stopped outside the barricade at (161, −685). HUD line: `Night 1 — the Hallow bumps your Barricade (45/45)`. Shot `f7_night1_hallow_at_barricade.png`.
- Two bumps: Barricade 45 → 39 hp (amount 6), the Hallow left on its own (`phase: done`, `active: false`, actors []). Report: `reason: 'held'`, `kills: 0`, lines: `Held: the hallow left at dawn.` / `Damaged: Barricade 39/45` / `Cost: 6 hp off 1 piece, nothing stolen.` `__rsw.bankLine()` → `Banked: 7 wood · 2 metal · 6 cloth.`
- Dawn report card on screen: NOT captured (the dawn transition was not triggered by `setDayProgress(0.97)` + `stepGame` here); the report object and lines are recorded. Shot `f7_night1_dawn_report.png` is the yard after the Hallow left.
- **Fresh-player note, night 1:** one slow figure walks to your barricade, bumps it twice and is gone at dawn. Nothing chases you, nothing is stolen; the worst case is 6 hp off the barricade, so a brand-new player with the day-1 barricade is never at risk.

## Night 3 — door silhouette beat

- `__rsw.nightKindFor(3)` → `hallow`; dusk hook: `Dusk — the Hollow are close tonight. Stay in or sleep.`
- The scripted night-3 beat did not surface in the live toast/objective in this run (toast stayed `Exited base building`, objective stayed on the E1 plate); the silhouette figure itself was not confirmed in the screenshot. Beat text is test-only (`NIGHT3_EVENT_LINE`, `NIGHT3_GONE_LINE`, `NIGHT3_WAKE_LINE`). Shot `f7_night3_door_silhouette.png`.
- **Fresh-player note, night 3:** the dusk line says the Hollow are close; stay in or sleep. The scare is a still silhouette at the front door, not a fight.

## Night 4 — raider raid, barricade stop, breach, repair, dawn report

- `__rsw.nightKindFor(4)` → `raider`; dusk hook: `Dusk — 1 raider tonight. Stay in or sleep — the yard is ready.`
- `__rsw.raidEvent('raider', 4)`: `wave: 1, kind: 'raider', targetType: 'barricade', targetHp: 39/45`. The raider walked from (176.46, −696.31) and stopped at the outside face of the barricade at (161.65, −685.81): state `attacking`, HUD `Night raid — raiders hitting Barricade (39/45)`. Shot `f7_night4_raid_at_barricade.png`.
- Hits: barricade 39 → 36 → 33 → 30 → 27 → 24 → 21 → 18 → … → 0 (3 hp per hit). At 0 hp: `breached: true`, `phase: leaving`, HUD `Raiders are leaving after breaking in.`; shot `f7_night4_breach_rubble.png`.
- Report: `reason: 'breach'`, `kills: 0`, `damaged: [{Barricade, amount 39, hp 0/45, destroyed}]`, lines: `Held: no — the Barricade broke.` / `Damaged: Barricade rubble (0/45)` / `Cost: 39 hp off 1 piece, nothing stolen.`
- First pass the raider wound up while the player stood in the yard and the run went to the `over` state (`Held:` pill and HUD hidden). After a reload the saved base came back in `play` mode with the barricade at 0 hp and the front door at 88/100: the repair pill read `Repair Barricade · rubble` / `1 wood + 1 metal` (shown), one tap → barricade 0 → 45 hp, wallet wood 7 → 6, metal 2 → 1, pill hidden after. Shot `f7_night4_after_repair.png`.
- Player kills: `kills` is in `state()` and the report; in this run the raider was not killed (`kills: 0` on both reports) — killing a raider in the browser was not attempted; kill counting is test-only.
- **Fresh-player note, night 4:** one raider walks straight at the barricade and hits it 3 hp at a time. The HUD names the piece and its hp; if it breaks you see rubble and the leaving line, and one tap on `Repair Barricade · rubble` (1 wood + 1 metal) puts it back to 45 hp.

## Scripted night 10 — Shepherd deadline night and homestead card (D2)

- `__rsw.armShepherdNight(10)` → `deadlineNight() === 10`, `nightKindFor(10) === 'shepherd'`. Dusk hook: `Dusk — Shepherds ride the ridge tonight. Stay in or sleep — the yard is ready.` Shot `f7_night10_shepherd_dusk.png`.
- `__rsw.raidEvent('shepherd', 10)`: `wave: 4, kind: 'shepherd', targetType: 'door'` (house front door barricade tier 1, 100/100 hp); actor kinds `shepherd`; HUD `Shepherds at your Front door (100/100)`. They stopped at the front door at (154.05, −683.28) and hit it: front door 100 → 88 hp over 140 updates; `leaveIfLit` (leaving when the campfire is lit) was NOT observed in the browser — they kept attacking with the campfire at 60 hp. Shot `f7_night10_shepherd_at_yard.png`.
- Day 10 homestead: `__rsw.homestead()` → `{day: 10, flag: false, card: {show: true, title: 'DAY 10 · HOMESTEAD', lines: [...]}}`. `__rsw.showHomestead()` put the card on screen (`.sh-intro.sh-on`, `display: flex`): `DAY 10 · HOMESTEAD` / `Ten days at 1205. The lights are on and the yard is yours.` / `The nights keep coming at the same table — the lights stay on.` / `Free roam continues. The story ending is still your story ending.` After: `flag: true`, `card.show: false` (shown once), `mode: 'play'` — free roam continues, no game-over screen. Shot `f7_night10_homestead_card.png`. The flag persisted across the reload (`homestead().flag === true` before the second show).
- **Fresh-player note, night 10:** at dawn the card tells you that you made it ten days, the nights keep the same table, and free roam goes on; the story ending is still yours. The Shepherd night reads as a heavier raid at the front door, with the same hold/repair/dawn-report loop.

## Not seen in the browser — test-only

- Live HUD dusk warning at night 1 and night 3 (story plate held the E1 line at this save's story stage); dusk text was read through `__rsw.duskWarning`.
- Dawn report card rendered on screen (report objects and lines were read from `getReport()`; the `DAY 10 · HOMESTEAD` card was seen on screen).
- Night 3 silhouette figure.
- Player kill count in a night raid (kills stayed 0; covered by `f7_nights_test.mjs`).
- Shepherd `leaveIfLit` (kept hitting the front door with the campfire lit).
- Arrival sound (cue id `raid-warn` on `raid:start`; not audible headless).
- Fence stop in this run (fences blueprint-locked; F6 evidence + `f7-barricade-stops` test cover fence and barricade).

## Files

- `playtest_state.json` — raw dumps (setup, house barricade, night 1 dusk/Hallow/report, night 3, night 4 start/at-barricade/breach/repair, night 10 dusk/Shepherd/homestead).
- Shots: `f7_night1_dusk_warning.png`, `f7_night1_hallow_at_barricade.png`, `f7_night1_dawn_report.png`, `f7_night3_door_silhouette.png`, `f7_night4_raid_at_barricade.png`, `f7_night4_breach_rubble.png`, `f7_night4_after_repair.png`, `f7_night10_shepherd_dusk.png`, `f7_night10_shepherd_at_yard.png`, `f7_night10_homestead_card.png`.

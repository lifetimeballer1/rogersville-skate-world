# F7 browser hooks (for the evidence run at 390x844)

All hooks are on `window.__rsw` inside the game frame. Steps assume a fresh profile, claimed 1205 base with a barricade piece (or house barricade via the House tab) and a campfire, then close build mode.

## Clock / day
- `__rsw.setSurvivalDay(n)` — set the day number (e.g. 1, 3, 4, 10).
- `__rsw.setDayProgress(p)` — jump the day clock: 0.5 = golden hour, 0.75 = dusk, 0.8 = nightfall (raid auto-start), 0.86 = night-3 beat. Returns p.
- `__rsw.stepGame(0.1)` — one frame update (loop it in-page).
- `__rsw.dayLengthFor(day)` — 600/660/720/780/840.
- `__rsw.nightProfile(day)` — ramp row; night 1: label 'one slow Hallow', raidCount 1, hollowCap 0.

## Night kinds / scenes
- `__rsw.nightKindFor(day[, deadlineNight])` → 'hallow' | 'raider' | 'shepherd'.
- `__rsw.raidEvent('hallow'[, day])` → starts the night-1 Hallow bump scene (one passive Hallow, 3 hp x 2 bumps, leaves on its own, saves a held report). Use `__rsw.raidEvent('hallow', 1)`.
- `__rsw.raidEvent('shepherd'[, day])` → starts the deadline-night Shepherd scene (stops at fence/barricade; if the yard has an intact campfire/torch it leaves after one bump: `isYardLit`).
- `__rsw.raidEvent('raider'[, day])` / `__rsw.raidEvent('night'[, day])` → normal night plan (raider on day 4+).
- `__rsw.armShepherdNight(day)` → sets storyState.hunterDeadline = day, clears weekExpired; then `__rsw.deadlineNight()` returns that day and `nightKindFor(day)` is 'shepherd'. To see the `week-expired` card: `__rsw.advanceEarly`? not exposed — instead set `__rsw.storyState` via the normal story beat or read the card logic in story_state `advanceEarlyStory` (test-only). The dusk line on that day still reads "Shepherds ride the ridge tonight".
- `__rsw.duskWarning(day[, {barricaded, lit}])` → expected dusk line text (names ONE action).
- `__rsw.raidEvent('stop')` → cancel is not exposed; raids end by atDawn or when the actors leave.

## Raid state / report
- `__rsw.survival.nightRaid.state()` → `{active, phase, day, wave, kind, targetIndex, targetType, targetHp, targetMaxHp, breached, kills, reportSaved, report, actors:[{index, state, kind, x, y, hp, dist, anim}]}`.
- `__rsw.survival.nightRaid.getReport()` → saved report `{reason, day, damaged:[{type,label,amount,hp,maxHp,destroyed}], kills, stolen, lines:[Held…, Damaged…/Broke: nothing., Cost…, Banked…]}`.
- `__rsw.survival.nightRaid.atDawn()` → finalize report as held and return it.
- `__rsw.survival.nightRaid.hudLine()` → the front-line line shown in `#sh-raid` / toast.
- Arrival cue: `buildSfx.play('raid-warn')` on `raid:start` (logged in `playtest_state.json` as sound id, not audible headless).

## Breach + repair
- `__rsw.applyDamage(pieceIndex, amount)` → damage a base piece (hp 0 = rubble). House opening index >= 100000 uses house barricade.
- Repair: stand on the lot; `#bb-repair-all` shows `Repair <Piece> · rubble <cost>` (one tap) or inside build panel `#bb-repair` on the selected piece.
- Storage banked line: `__rsw.bankLine()` → e.g. `Banked: 12 wood · 4 metal.` (dawn report appends it).

## Day 10 homestead
- `__rsw.setSurvivalDay(10)` → `__rsw.homestead()` → `{day, flag, card:{show,title:'DAY 10 · HOMESTEAD',lines}}`.
- `__rsw.showHomestead()` → shows the intro card (`#rsw-intro` / HUD intro) and sets the persisted flag `survivalProfile.flags.homesteadCard`.
- Natural path: set day 10 and run to dawn (`__rsw.setDayProgress(0.999)` then `stepGame` a few frames with clockDt large, e.g. `__rsw.stepGame(0.1, 30)`), dawn block calls `showHomesteadCard()` once when day >= 10 and the flag is unset.

## Dusk / evening text readout
- `__rsw.objectiveText()` → current `#sh-objective` text (raid nights hold the dusk/golden line).
- `__rsw.toastText()` → last `#toast` text.

## Known facts for the evidence notes
- Night 1 dusk line (no barricade): "Dusk — one slow Hallow will bump the barricade tonight. Barricade the front door." (with barricade, no campfire: "... Light the yard: one campfire."; both: "... Stay in or sleep — the yard is ready.").
- Raider night 4: plan from `nightSpawnPlan(4, {ramp})` → `{kind:'raider', wave:1}`; dusk line "Dusk — 1 raider tonight. …".
- Dawn report lines (3, +1 banked): `Held: …`, `Damaged: …` or `Broke: nothing.`, `Cost: …`, `Banked: …`.
- Smoke/pytest: `python3 -m pytest tests -q` → 195 passed, 1 skipped; `node tests/js/fun_smoke_test.mjs` → 36 checks: 35 pass, 1 known fail (`late-use-no-choice`); `node tests/js/f7_nights_test.mjs` → f7 PASS (93 checks).

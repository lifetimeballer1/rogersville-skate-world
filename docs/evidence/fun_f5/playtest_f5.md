# F5 loot, haul and economy — playtest evidence

Date: 2026-12-22. Branch `f5-loot-economy` off `f4-combat-feel` (`5ed674fe`). Build: working tree of this branch.
Host: Freebuff cloud VM, headless Chromium at 390×844 (`_f5_probe/wrap.html` iframe, removed before commit), served at `http://localhost:3019`.

## Seen in the browser (real frames, real Use taps)

| Item | What was seen | Shot |
|---|---|---|
| Quiet place before tapping | `Search the container · QUIET 10 m · find metal, wood, cloth`; noise ring visible, radius 10 m, colour 0x7A8B6B (sage). After search: wood 5, cloth 1 → haul panel `HAUL 6 · AT RISK 6` | `f5_place_quiet_container.png`, `f5_after_quiet_search.png` |
| Quiet place (shed) | `Search the Roadside toolbox · QUIET 12 m · find metal, wood, cloth`; ring radius 12 m sage | `f5_place_quiet_shed.png` |
| Very loud place before tapping | `Search the store cache · VERY LOUD 18 m · find metal, wood, cloth`; ring radius 18 m, colour 0xB35C3E (rust). After search: wood 10, cloth 2 → `HAUL 12 · AT RISK 12` | `f5_place_veryloud_store.png`, `f5_after_store_search.png` |
| Haul panel next to the clock | `#sh-haul-risk` reads `HAUL 0 · AT RISK 0` at start and `HAUL n · AT RISK n` after every search; clear of the story plate (top centre) and the health bar (bottom left) at 390×844 | `f5_haul_panel.png` |
| Stash + banked flash | Home cupboard search (`QUIET 8 m`, ring 8 m sage) → 13 items → Use prompt `Stash haul` → tap → `#sh-haul-bank` text `BANKED +13`, class `sh-on` → haul panel back to `HAUL 0 · AT RISK 0` | `f5_stash_banked.png` |
| Fresh-save build (no guide followed) | Fresh profile, no guide steps tapped. Claimed 1205 (`turner-1205-white-house`), placed a stash (6 wood) and a campfire (5 wood) at the lot: wallet 10 wood / 2 metal → 7 wood / 6 metal after the probe top-up (see below), pieces `stash hp 80`, `campfire hp 60` | `f5_fresh_stash_door_light.png` |

Loot numbers from the browser run (real rolls, not the sim): container wood 5 cloth 1; store wood 5 cloth 1; shed metal 1; home cupboard wood 10, metal 1, cloth 2. Cumulative haul at the stash: 13 (wood 10, metal 1, cloth 2).

## Not seen in the browser — test-only or blocked in the cloud probe

- **Loud tier (risk 2) end to end**: the only risk-2 places are house interiors (`access: interior`, behind a locked door, 5 hits). At the house footprint the Use prompt is null because the interior is not open. The loud tier is covered by `f5_loot_economy_test.mjs` (`placeTier` → LOUD, 15 m, 0xC9A46A; `findHint`/`placeTell` line) and by the planned place list (house risk 2 → LOUD 15 m), not by a browser search.
- **Door and workbench placement**: door cells on the 1205 lot returned `floor-edge`/`outside-site`; workbench returned `blueprint-locked` (the workbench blueprint is not owned on this fresh save). So the workbench pack-upgrade prompt `Upgrade pack · 8 chits` and the Field Kit ammo row (`Ammo (×8) — 6 chits`) were **not** seen in the browser. They are covered by the unit test and the smoke checks `f5-price-where-spent` and `f5-reload-from-reserve`.
- **Buying ammo and reloading from the reserve in the browser**: not reached (no workbench, no vendor open). Draw-from-reserve is proven by `tests/js/weapons_test.mjs` and `f5-reload-from-reserve`.
- **Fresh-save economy without any top-up**: the first browser pass used `__rsw.grantResources({ wood: 8, metal: 4, cloth: 8, junk: 2, chits: 8 })` to try to reach the workbench upgrade; the top-up was spent on nothing (no workbench placed). Stash and campfire were paid from the clean starting wallet (10 wood, 2 metal) plus that top-up. The clean proof that the first night is affordable is the simulation (100% with starting kit) plus the unit test; the browser run confirms the prices charged (stash −6 wood, campfire −5 wood) match the table. Door + campfire = 8 wood, 1 metal, inside the starting kit of 10 wood, 2 metal.
- **Audio**: no new sound was added; not checked.
- **Observation outside F5 scope**: with a coarse-pointer boot (`PHONE_BOOT = COARSE_POINTER`) `loadGroundGrid()` is skipped, `sampleGroundGrid` returns NaN and every base placement answers `no-ground` ("No ground height at this spot"). I hit it in the probe until I removed the coarse-pointer override. A real phone may therefore refuse to place base pieces. Not changed here; needs a word.

## Simulation (table numbers)

Script: `scripts/sim_loot_tables.mjs` (300 seeds per day, 6 / 8 / 10 real searches per hour on day 1 / 3 / 7, tilt off, 16 h waking day, place mix from the planner: container 24, shed 18, store 9, wreck 8, house 1). Output: `loot_simulation.txt`, `loot_simulation.json`, `loot_simulation.md`.

Per looting hour (mean):

| Day | Searches/h | wood | metal | cloth | parts | chits (sell value) | ammo |
|---|---|---|---|---|---|---|---|
| 1 | 6 | 4.94 | 5.15 | 3.80 | 1.81 | 42.04 | 0 |
| 3 | 8 | 6.41 | 6.82 | 4.85 | 2.36 | 57.84 | 0 |
| 7 | 10 | 8.23 | 8.57 | 6.40 | 3.14 | 71.11 | 0 |

Rare+ share ~14–15%. Dry hours (no place left to search): 37.5% / 75.0% / 62.5%. Ammo stays 0 because guns and ammo are out of the loot table.
Day-1 affordability of door (3 wood, 1 metal) + campfire (5 wood) = 8 wood, 1 metal: with the starting kit (wood 10, metal 2) **100%**; loot-only 1 h 18.2%; cumulative 55.0% / 82.0% / 95.3% after 2 / 3 / 4 h, 100% after 9 h.
No drop count, price or pity was changed: the curve already passes with the starting kit.

## Checks

- `python3 -m pytest tests -q` → 193 passed, 1 skipped.
- `node tests/js/fun_smoke_test.mjs` → 23 checks: 22 passed, 1 failed (`late-use-no-choice`, the only known failure); `--selftest` OK.
- `node tests/js/f5_loot_economy_test.mjs` → `f5 PASS (12 checks)`.
- `node tests/js/weapons_test.mjs` → PASS (reserve rule).

State dump: `playtest_state.json`.

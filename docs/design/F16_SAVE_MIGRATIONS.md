# F16 — save migration audit (F3 to F15)

One row per flag added to the save from F3 to F15. An old save made before the flag existed must load with the default in the table and keep every other value; no flag is silently dropped or reset. The table is built from `MIGRATION_ROWS` in `web/f16_polish.js`; the test `tests/js/f16_polish_test.mjs` checks each row by name (`test` column) against the real normalize chain (`normalizeAllFlags`, the same functions `web/game.js` runs at load).

Save slots:
- `rsw.survival.v2` — one profile: `flags.story`, `flags.reputation`, `flags.midLate`, `flags.choiceLedger`, `flags.postGame`, `flags.f15`, `flags.blueprints`, `flags.baseHouse`, `flags.buildFeel`, `flags.lockpicks`, `flags.starterCar`, `flags.comfortBuffDay`, `flags.comfort`. Backup `rsw.survival.v2.bak`; copies `rsw.survival.v2.broken` / `rsw.survival.v2.newer` (F16).
- `rsw.guide.v1` — the guided start (v4, taught flags).
- `rsw.options.v1` — the F12 phone options.

| # | Flag | Save slot | Appeared | Old-save default | Test |
|---|---|---|---|---|---|
| 1 | `story.v` | flags.story | F3 (slice 1) | `1` | `f16-mig-story-v` |
| 2 | `story.letterRead` | flags.story | F3 (slice 1) | `false` | `f16-mig-story-letterRead` |
| 3 | `story.arrivalSeen` | flags.story | F3 (slice 2) | `false` | `f16-mig-story-arrivalSeen` |
| 4 | `story.toldNathan` | flags.story | F3 (slice 1) | `"unset"` | `f16-mig-story-toldNathan` |
| 5 | `story.nathanContact` | flags.story | F3 (slice 1) | `"none"` | `f16-mig-story-nathanContact` |
| 6 | `story.samTrust` | flags.story | F3 (slice 1) | `0` | `f16-mig-story-samTrust` |
| 7 | `story.wanted` | flags.story | F3 (slice 1) | `0` | `f16-mig-story-wanted` |
| 8 | `story.early` | flags.story | F3 (slice 1) | `"none"` | `f16-mig-story-early` |
| 9 | `story.helpDay` | flags.story | F3 (slice 2) | `0` | `f16-mig-story-helpDay` |
| 10 | `story.hunterDeadline` | flags.story | F3 (slice 2) | `0` | `f16-mig-story-hunterDeadline` |
| 11 | `story.hallowWatched` | flags.story | F3 (slice 2) | `false` | `f16-mig-story-hallowWatched` |
| 12 | `story.trustNathan` | flags.story | F3 (slice 2) | `0` | `f16-mig-story-trustNathan` |
| 13 | `story.trustDella` | flags.story | F3 (slice 2) | `0` | `f16-mig-story-trustDella` |
| 14 | `story.trustCouncil` | flags.story | F3 (slice 2) | `0` | `f16-mig-story-trustCouncil` |
| 15 | `story.trustHunter` | flags.story | F3 (slice 2) | `0` | `f16-mig-story-trustHunter` |
| 16 | `story.dellaJob` | flags.story | F3 (slice 2) | `"none"` | `f16-mig-story-dellaJob` |
| 17 | `story.nathanReaction` | flags.story | F3 (slice 2) | `"none"` | `f16-mig-story-nathanReaction` |
| 18 | `story.hunterAsk` | flags.story | F3 (slice 3) | `"none"` | `f16-mig-story-hunterAsk` |
| 19 | `story.councilPledge` | flags.story | F3 (slice 3) | `"none"` | `f16-mig-story-councilPledge` |
| 20 | `story.hunterHits` | flags.story | F3 (slice 3) | `0` | `f16-mig-story-hunterHits` |
| 21 | `story.hunterOutcome` | flags.story | F3 (slice 3) | `"none"` | `f16-mig-story-hunterOutcome` |
| 22 | `story.hunterLostDay` | flags.story | F3 (slice 3) | `0` | `f16-mig-story-hunterLostDay` |
| 23 | `story.fallbackLead` | flags.story | F3 (slice 3) | `false` | `f16-mig-story-fallbackLead` |
| 24 | `story.fallbackNoteDay` | flags.story | F3 (slice 3) | `0` | `f16-mig-story-fallbackNoteDay` |
| 25 | `story.fallbackNoteRead` | flags.story | F3 (slice 3) | `false` | `f16-mig-story-fallbackNoteRead` |
| 26 | `story.weekExpired` | flags.story | F3 (slice 3) | `false` | `f16-mig-story-weekExpired` |
| 27 | `story.weekExpiredDay` | flags.story | F3 (slice 3) | `0` | `f16-mig-story-weekExpiredDay` |
| 28 | `story.hallowWatcherSeen` | flags.story | F3 (slice 3) | `false` | `f16-mig-story-hallowWatcherSeen` |
| 29 | `story.letterHanded` | flags.story | F3 (slice 3) | `false` | `f16-mig-story-letterHanded` |
| 30 | `story.sabotageNoteRead` | flags.story | F3 (slice 3) | `false` | `f16-mig-story-sabotageNoteRead` |
| 31 | `story.powerRestored` | flags.story | F3 (slice 3) | `false` | `f16-mig-story-powerRestored` |
| 32 | `story.missionsDone` | flags.story | F3 (slice 3, F2 framework) | `[]` | `f16-mig-story-missionsDone` |
| 33 | `story.ledger` | flags.story | F3 (slice 3, F2 framework) | `[]` | `f16-mig-story-ledger` |
| 34 | `story.rewardLog` | flags.story | F3 (slice 3, F2 framework) | `[]` | `f16-mig-story-rewardLog` |
| 35 | `story.side` | flags.story | F10 | `{"v":1,"job":"none","step":0,"choice":"unset"}` | `f16-mig-story-side` |
| 36 | `midLate.v` | flags.midLate | F9 (save migration) | `2` | `f16-mig-midLate-v` |
| 37 | `midLate.mid` | flags.midLate | F8 (slice 5), re-ordered F9 | `"none"` | `f16-mig-midLate-mid` |
| 38 | `midLate.late` | flags.midLate | F8 (slice 5) | `"none"` | `f16-mig-midLate-late` |
| 39 | `midLate.samTrust` | flags.midLate | F9 | `0` | `f16-mig-midLate-samTrust` |
| 40 | `midLate.samPath` | flags.midLate | F9 | `"unset"` | `f16-mig-midLate-samPath` |
| 41 | `midLate.hideChoice` | flags.midLate | F9 | `"unset"` | `f16-mig-midLate-hideChoice` |
| 42 | `midLate.defenseChoice` | flags.midLate | F9 | `"unset"` | `f16-mig-midLate-defenseChoice` |
| 43 | `midLate.shepherdEscalation` | flags.midLate | F9 | `0` | `f16-mig-midLate-shepherdEscalation` |
| 44 | `midLate.kinshipKnown` | flags.midLate | F9 | `false` | `f16-mig-midLate-kinshipKnown` |
| 45 | `midLate.prisonSecret` | flags.midLate | F9 | `false` | `f16-mig-midLate-prisonSecret` |
| 46 | `midLate.hideDay` | flags.midLate | F9 | `0` | `f16-mig-midLate-hideDay` |
| 47 | `midLate.searchDay` | flags.midLate | F9 | `0` | `f16-mig-midLate-searchDay` |
| 48 | `midLate.samProbes` | flags.midLate | F9 | `0` | `f16-mig-midLate-samProbes` |
| 49 | `midLate.yardPieces` | flags.midLate | F9 | `0` | `f16-mig-midLate-yardPieces` |
| 50 | `midLate.yardJobs` | flags.midLate | F9 | `[]` | `f16-mig-midLate-yardJobs` |
| 51 | `midLate.samTaken` | flags.midLate | F9 | `false` | `f16-mig-midLate-samTaken` |
| 52 | `midLate.samNameEarned` | flags.midLate | F9 | `false` | `f16-mig-midLate-samNameEarned` |
| 53 | `midLate.brandChoice` | flags.midLate | F9 | `"unset"` | `f16-mig-midLate-brandChoice` |
| 54 | `midLate.searchOutcome` | flags.midLate | F9 | `"unset"` | `f16-mig-midLate-searchOutcome` |
| 55 | `midLate.tollPath` | flags.midLate | F8 (slice 5) | `"unset"` | `f16-mig-midLate-tollPath` |
| 56 | `midLate.pikeStance` | flags.midLate | F8 (slice 5) | `"unset"` | `f16-mig-midLate-pikeStance` |
| 57 | `midLate.resolveChoice` | flags.midLate | F8 (slice 5) | `"unset"` | `f16-mig-midLate-resolveChoice` |
| 58 | `midLate.tollPaid` | flags.midLate | F8 (slice 5) | `false` | `f16-mig-midLate-tollPaid` |
| 59 | `midLate.brandSeen` | flags.midLate | F5/F9 | `false` | `f16-mig-midLate-brandSeen` |
| 60 | `midLate.ledgerFound` | flags.midLate | F8 (slice 5) | `false` | `f16-mig-midLate-ledgerFound` |
| 61 | `midLate.ledgerRead` | flags.midLate | F8 (slice 5) | `false` | `f16-mig-midLate-ledgerRead` |
| 62 | `midLate.nathanChoice` | flags.midLate | F8 (slice 5) | `"unset"` | `f16-mig-midLate-nathanChoice` |
| 63 | `midLate.toldNathanRuth` | flags.midLate | F8 (slice 5) | `false` | `f16-mig-midLate-toldNathanRuth` |
| 64 | `midLate.sealsSeen` | flags.midLate | F8 (slice 5) | `false` | `f16-mig-midLate-sealsSeen` |
| 65 | `midLate.samAlive` | flags.midLate | F9 | `true` | `f16-mig-midLate-samAlive` |
| 66 | `midLate.mainDone` | flags.midLate | F8 (slice 5) | `false` | `f16-mig-midLate-mainDone` |
| 67 | `midLate.fallbacks` | flags.midLate | F9 | `[]` | `f16-mig-midLate-fallbacks` |
| 68 | `reputation.wanted` | flags.reputation | F4 | `0` | `f16-mig-reputation-wanted` |
| 69 | `reputation.standing` | flags.reputation | F4 | `50 each` | `f16-mig-reputation-standing` |
| 70 | `blueprints.learned` | flags.blueprints | F5/F6 | `[]` | `f16-mig-blueprints-learned` |
| 71 | `blueprints.taken` | flags.blueprints | F5/F6 | `[]` | `f16-mig-blueprints-taken` |
| 72 | `baseHouse` | flags.baseHouse | F6 | `null (no house)` | `f16-mig-baseHouse` |
| 73 | `buildFeel` | flags.buildFeel | F6 | `null (first hint unseen)` | `f16-mig-buildFeel` |
| 74 | `lockpicks` | flags.lockpicks | F3 (slice 2) | `0` | `f16-mig-lockpicks` |
| 75 | `starterCar` | flags.starterCar | F3 (slice 1) | `default home pose, locked` | `f16-mig-starterCar` |
| 76 | `comfortBuffDay` | flags.comfortBuffDay | F4 | `0` | `f16-mig-comfortBuffDay` |
| 77 | `comfort` | flags.comfort | F4 | `null (no buff)` | `f16-mig-comfort` |
| 78 | `choiceLedger` | flags.choiceLedger | F10 | `empty; rebuilt from arc fields, then kept` | `f16-mig-choiceLedger` |
| 79 | `postGame` | flags.postGame | F11 | `inactive` | `f16-mig-postGame` |
| 80 | `f15.found` | flags.f15 | F15 | `[]` | `f16-mig-f15-found` |
| 81 | `f15.weapons` | flags.f15 | F15 | `[]` | `f16-mig-f15-weapons` |
| 82 | `guide.v` | rsw.guide.v1 | F12 | `4 (old v<4 keeps its step, taught = true)` | `f16-mig-guide-v` |
| 83 | `guide.step` | rsw.guide.v1 | F12 | `kept from the old save` | `f16-mig-guide-step` |
| 84 | `guide.taught.stick|go|use|sneak|dodge|build` | rsw.guide.v1 | F12 | `true for an old save (no re-teach)` | `f16-mig-guide-taught` |
| 85 | `guide.owns` | rsw.guide.v1 | F12 | `false` | `f16-mig-guide-owns` |
| 86 | `guide.armedDay` | rsw.guide.v1 | F12 | `null` | `f16-mig-guide-armedDay` |
| 87 | `guide.homeSiteId` | rsw.guide.v1 | F12 | `null` | `f16-mig-guide-homeSiteId` |
| 88 | `options.v` | rsw.options.v1 | F12 | `1` | `f16-mig-options-v` |
| 89 | `options.leftHanded` | rsw.options.v1 | F12 | `false` | `f16-mig-options-left-handed` |
| 90 | `options.stickSize` | rsw.options.v1 | F12 | `normal` | `f16-mig-options-stick-size` |
| 91 | `options.haptics` | rsw.options.v1 | F12 | `true` | `f16-mig-options-haptics` |
| 92 | `options.reducedMotion` | rsw.options.v1 | F12 | `false` | `f16-mig-options-reduced-motion` |
| 93 | `options.textSize` | rsw.options.v1 | F12 | `normal` | `f16-mig-options-text-size` |

Total rows: 93.

## Corrupt save, future save and reset (F16)

| Case | Load result | Copy kept | Message the player sees |
|---|---|---|---|
| Garbage save (not JSON) or half-written save, no good backup | fresh profile, no throw | `rsw.survival.v2.broken` (and `.bak` when empty) | Save could not be read — a copy was kept and a fresh run started. |
| Damaged main save, good backup | profile from the backup | `.broken` not needed (backup restored) | Main save was damaged; restored the last good backup. |
| Save from a future version, no good backup | fresh profile | `rsw.survival.v2.newer` | Save is from a newer version — a copy was kept and a fresh run started. |
| Save from a future version, good backup | profile from the backup | `.newer` | Save is from a newer version — a copy was kept and the last good backup was restored. |
| Save from an older profile version | fresh profile | `.broken` | Save is from an older format — a copy was kept and a fresh run started. |

The messages are `LOAD_MESSAGES` in `web/f16_polish.js`; `web/game.js` shows them as HUD toasts at Survival start. The main save is never wiped silently: the unreadable blob stays in the main key until the next save, and a copy is kept.

## Reset buttons

Both live in Options (Pause → Options), at the end, away from the five option rows. Two-step: the first tap shows "Tap again"; the second tap within 4 s runs it.

| Button | Id | Keeps | Resets |
|---|---|---|---|
| Reset story only | `#f16-reset-story` | base, inventory, storage, settings, guide, blueprints, starter car | story, arc, wanted, choice ledger, post-game flag, F15 finds |
| Full reset | `#f16-reset-all` | nothing (world data files are never touched) | save, backup, save copies, guide, options, rider choice |

World data files (`data/world/`, `data/game/`) are never touched by either reset. No New Game+ (Jesce's call, stays open).

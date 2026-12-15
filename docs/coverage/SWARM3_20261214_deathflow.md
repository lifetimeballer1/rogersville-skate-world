# SWARM3 — Death / Respawn / Dawn-Report Flow Audit

- **Scope:** survival death loop only (`web/game.js` death/finish/dawn paths,
  `web/survival_hud.js` intro card, `web/scavenge.js` haul reset, `#over` in
  `index.html`). Timed-results lane covered elsewhere; not re-audited here.
- **Code read:** junction HEAD `a2ffe75` (brief said `85415a4` — stale; lines
  below are from the tree as read 2026-12-14, working tree clean for the
  files cited). No browser run; code-level audit only.
- **Method:** traced every `health` write, `finishRun('death')` call, dawn
  increment, and wallet mutation touching the death moment.

## Verdict: B — logic sound, death-moment comprehension fails verification

The B+ death contract is implemented correctly in code: same-day re-enter
with no day advance and no emptied-node clear (`game.js:6095-6106`), exactly
−1 from the largest wallet stock through the save-verified path with
rollback on storage failure (`game.js:4842-4856`), raid resolved on death
only at/after Dusk on a raid night (`game.js:6103-6106`), and the dawn
report persisted in `rsw.survival.v1.lastReport` so it survives reload
(`game.js:4263-4289, 4907`). `finishRun` guards re-entry (`game.js:6019`),
so a bail-to-zero and a same-frame swarm hit cannot double-fire death.

What fails is **presentation at the death moment**: the player cannot see
their wallet, cannot read the raid result that death triggered, is not told
where they respawn or that part of their haul vanishes on re-enter, and
gets the dawn report as a 6-second auto-fading card that is consumed the
moment it is shown. The rules are right; the screens don't prove them.

## Glossary (6)

| Term | Meaning in code |
|---|---|
| **B+ death** | Death penalty variant: lose 1 from largest wallet stock, replay same day (`game.js:4838-4856, 6090-6094`) |
| **Wallet** | Build resources `wood/cloth/metal` in `rsw.inventory.v1` (`game.js:4224-4225`); **not** the survival HUD haul |
| **Haul / banked** | Loot inventory (`scrap/wood/food/water/meds/fuel/parts`, `scavenge.js:41`) plus the running converted count (`game.js:4365-4366, 6112`) |
| **Cycle dawn** | Untimed day boundary in `update()` — seamless, no over-screen (`game.js:6426-6452`) |
| **Dawn report** | Persisted raid-result lines shown once at next dawn/restart (`game.js:4905-4907, 5942-5943, 6444-6446`) |
| **Raid resolve** | One-shot abstract raid (`resolveRaidNight`, `game.js:4862`); fires at nightfall `p>=0.8`, on death `p>=0.75` |

## Death-moment flow map

```
health <= 0 detected
  ├─ update() top check ................ game.js:6177  (post-bail deaths land here next frame)
  └─ swarm hit inline .................. game.js:6823  (immediate, mid-swarm-update)
        │
        ▼ finishRun('death') ........... game.js:6018-6030 (mode='over', v=0, exit build)
        ▼ finishSurvivalDeath() ........ game.js:6095-6129
  1. p = survival.cycle / dayLengthFor(dayNow) .... :6101-6102
  2. if raid night && !resolved && p >= 0.75:
       resolveRaidNight('death') → damage+steal, persist report ... :6103-6106, 4862-4911
       (banner kept, NOT hidden) .................................. :6108
  3. penalty = deathPenaltyFromWallet() → −1 largest stock,
     save-verified, rollback + toast only if save fails ........... :6107, 4842-4856
  4. over-screen: title "Day N — you went down", line with haul +
     penalty bit + optional "The raid came anyway.",
     stats Haul weight / Days survived(=dayNow) / Stops .......... :6113-6124
     again-btn relabelled "Run day N again" (after setOverLabels) . :6114
        │
        ▼ tap again → startRun(timed, survival) ... game.js:4069, 5795
  5. needs reset health/stamina 100, hunger/thirst 80 ............. :5813-5816
  6. placePlayer() → survival.spawn (town sign) ................... :6679-6684
  7. startSurvivalMode(): cycle=0, banked=0, loot.reset() wipes
     unconverted haul, emptied re-applied for same day ............ :5868-5871, 5901-5905
  8. reportDue? same-day death report HELD (reason='death' excluded);
     intro shows DAWN REPORT only if due, else "THE QUIET" ........ :5917-5951
        │
        ▼ next cycle dawn (seamless, mid-play) .... game.js:6426-6452
  9. day+1 persisted, emptied cleared, nodes refilled (haul kept),
     held death/raid report shown once as 6s intro, then consumed . :6430-6451
```

Parallel dawn path: legacy `finishSurvival()` (`game.js:6056-6088`, timer-end)
increments the day and shows the over-screen but **no report** — the report
only appears at the next `startSurvivalMode` (`:5942-5943`). In current
untimed survival `state.timed` is false (`:5804`), so this path is
effectively unreachable in play; the seamless cycle dawn is the live one.

## Top 5 comprehension gaps

### 1. MAJOR — Wallet is invisible at every death moment
The only wallet readout is `invLine` inside the build palette
(`game.js:5012, 5098`), and the palette is `display:none` unless build mode
is active (`game.js:5155, 5166`). `deathPenaltyFromWallet` refreshes that
hidden text (`:4854`) and otherwise only toasts on save failure (`:4851`) —
a successful −1 is silent in-world. The death screen names the resource
("Lost 1 wood.", `game.js:6116-6118`) but shows no before/after totals, and
its three stats are Haul weight / Days survived / Stops (`:6131-6140`) — no
wallet row. The survival HUD haul (`survival_hud.js:267-277`) uses a
different vocabulary (scrap/food/water/meds/fuel/parts), so the player
seeing "Lost 1 wood" cannot cross-check against anything on screen. Same
blindness applies to raid steal (`game.js:4822-4837, 4904`).

### 2. MAJOR — Raid-on-death result is deferred, then hidden behind "THE QUIET"
When death at `p>=0.75` resolves the raid, the damage lines go only to a
6-second banner/toast (`game.js:4909-4910`) racing the death screen, plus
the persisted report. On same-day re-enter the report is deliberately held
(`game.js:5918-5919`) and the intro card shows "DAY N · THE QUIET" instead
(`:5944-5951`) — the player is back in the world with damaged pieces and no
numbers until the *next* cycle dawn (`:6444-6446`), potentially a full
210-240s later or next session. The death line adds only "The raid came
anyway." (`:6120`). Worse, if the resolver fails (base not loaded, or the
D6 save-revert at `game.js:4793-4801`), `resolveRaidNight` returns
`ok:false` with no lines (`:4896`) and the death screen says nothing at
all — failure and "nothing happened" are indistinguishable. Death before
Dusk on a raid night also silently postpones the raid to a nightfall that
is now a full fresh cycle away (`cycle=0` at `:5868`), unmentioned on screen.

### 3. MAJOR — "You banked X weight" overstates what survives re-enter
Death haul = `banked + loot.haulWeight()` (`game.js:6112`), but on re-enter
`banked=0` (`:5869`), `loot.reset()` zeroes the whole loot inventory
(`scavenge.js:400-401`), and the HUD haul is zeroed (`game.js:5931`). Only
already-transferred resources persist — transferable keys (wood/scrap/meds)
auto-convert to the wallet during play (`game.js:4352-4370`), so what is
lost is the unconverted remainder (food/water/fuel/parts). The death
screen never says this split; "banked" reads as kept. Nothing anywhere
states the respawn contract: spawn at the town sign (`game.js:6680-6683`),
needs fully reset (`:5813-5816`), clock back to 06:00. The re-enter intro
("Rogersville town limit, west of town", `:5947`) hints at location but
not at the haul loss.

### 4. MEDIUM — Dawn report is a 6s auto-fade that consumes itself
Both dawn paths show the report via `hud.intro(..., seconds: 6)`
(`game.js:5943, 6446`); the intro card fades at `ms-450` and unmounts at
`ms`, with no tap-to-hold, pause, or reopen (`survival_hud.js:425-448`).
It is then cleared from store+memory (`game.js:5940, 6448-6450`), so a
missed report is gone forever. Lines can run to 50 sanitized entries
(`game.js:4268`) rendered at 13.5px (`survival_hud.js:151-153`) with no
scroll container — on a 390px phone a multi-piece raid is unreadable in
6s, and at seamless cycle dawn the game keeps running underneath while a
competing "Dawn — day N." toast fires (`game.js:6452`). Restart-dawn and
cycle-dawn also duplicate the logic (`:5938-5943` vs `:6444-6451`), so
fixes must land twice.

### 5. MEDIUM — How health died (and fake needs) are illegible
Bail costs −8 health / −15 stamina in survival (`game.js:5410-5412`) but
the toast only says "Bail! combo lost" (`:5417`) — combo is a timed-mode
concept the survival player doesn't care about; the health cost is never
named. Swarm hits toast generically (`:6821`). Hunger/thirst are displayed
as live bars (`game.js:5930`, `survival_hud.js:117-118`) but are never
drained anywhere — only initialized (`game.js:5815-5816`) — so two of four
needs are decoration that reads as imminent threat. The death screen's
"Days survived" stat shows the current day number (`game.js:6123`), i.e.
dying on Day 1 displays "1" survived. Minor related rough edges:
`finishSurvivalDeath` doesn't clear the swarm (frozen Hollow behind the
panel; cleared only on re-enter at `game.js:5870`, unlike
`finishSurvival` at `:6070`), and the again-button label depends on
`finishSurvivalDeath` overwriting `setOverLabels`' text after the call
(`:6113-6114` vs `:6141-6142`) — correct today, brittle to reordering.

## Slices

### S — copy/data fixes, no new screens (death screen only)
1. Wallet before→after in the death line: capture pre-penalty snapshot in
   `finishSurvivalDeath`, render "Wood 10→9 · Cloth 6 · Metal 2" (or the
   single changed stock). Fixes gap 1's verification need.
2. Respawn contract line on the death screen: "Back at the town sign,
   needs restored. Unconverted haul (food/water/fuel/parts) is lost;
   wallet keeps what you converted." + haul split numbers (banked vs
   lost). Fixes gap 3.
3. Raid status line for all three branches: resolved → first ≤3 damage
   lines inline; failed → "Raid damage not saved — reverted."; pending
   (`p<0.75`) → "Raid still coming tonight." Fixes gap 2's silence.
4. Stat fix: "Days survived" = `dayNow - 1` completed days, or relabel
   row to "Day". Fixes gap 5 (stat). Bail toast in survival: append
   "−8 health".

### M — one shared report card + wallet strip
5. Extract a single `showDawnReport(report, {hold:true})` used by both
   dawn paths: scrollable panel (max-height, overflow-y auto), tap/key to
   dismiss, **not** consumed until dismissed (store clear moves to the
   dismiss handler). Replaces the 6s intro for reports; keep the 5s
   "THE QUIET" intro for non-report dawns. Fixes gap 4.
6. Persistent mini-wallet line in the survival HUD (reuse `invLine`
   text format, update in `refreshPalette`), so steal/penalty/spend are
   visible without opening build mode. Fixes gap 1 structurally.

### L — unified day/death ledger
7. One end-of-transition report object persisted alongside `lastReport`
   (damage, stolen, penalty, haul banked/lost, cause of death via a
   `lastHitSource` tag set at `game.js:5411`/`6820`), rendered on the
   over-screen and replayable from pause/title until the next transition.
   Single consumption point, no duplicated dawn logic. Fixes gaps 2/4/5
   permanently; largest change, needs its own spec pass.

## Phone proof steps (390×844, Safari — the acceptance target)

1. **Wallet visibility (gap 1):** Start Survive. Open Build at your site,
   screenshot wallet. Close palette, die by repeated bails (13 × −8).
   PASS when the death screen itself shows wallet before→after with the
   −1 on the largest stock, no palette visit needed.
2. **Haul fate (gap 3):** Before dying, hold known unconverted food/water
   plus some converted wood in wallet. Die, tap "Run day N again".
   PASS when the death screen states what is lost vs kept, and HUD haul
   after re-enter matches that statement (wallet unchanged except −1).
3. **Raid-on-death (gap 2):** On a raid night (day ≥4, every 3rd), let the
   clock pass 21:00 (Dusk, `p>=0.75`), then die. PASS when the death
   screen shows the actual damage/steal lines (not just "raid came
   anyway"), re-enter does not hide unresolved damage behind only
   "THE QUIET" with no pointer to it, and the next dawn report matches.
   Repeat dying *before* Dusk: PASS when screen says raid is still coming.
4. **Dawn report readability (gap 4):** Trigger a multi-piece raid, reach
   cycle dawn mid-ride. PASS when the report stays until tapped, scrolls
   if long, all lines legible at 390px, and after dismissal a reload does
   not resurrect it (and pre-dismissal reload still shows it once).
5. **Cause/needs legibility (gap 5):** Bail in survival. PASS when the
   toast/screen names the health cost; confirm hunger/thirst bars either
   drain or are removed/labelled inert. Death-screen "Days survived"
   reads 0 on a Day-1 death.
6. **Regression:** die with empty wallet (screen: "Wallet empty — no
   penalty", no negative stock); die twice same day (penalty applies per
   death, day/stops/emptied persist); quit to title mid-death-screen and
   re-enter survival (day and held report intact, not double-shown).

---
Skipped: live phone/browser run (code audit only, per brief);
`finishSurvival` timed path reachability beyond the `:5804` guard noted.
Risk: line numbers drift quickly in `game.js` — re-grep the cited symbols
before implementing slices.

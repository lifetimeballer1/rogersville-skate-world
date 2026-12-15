# SWARM3 — Inventory / Haul / Transfer UX (2026-12-14)

Scope: how a phone player sees, understands, and confirms the two stockpiles
— the carried **haul** and the shared build **wallet** — and the automatic
conversion between them. Code-only review at junction HEAD `85415a4` (no
browser run, no code edits). Line refs are `web/game.js`,
`web/survival_hud.js`, `web/scavenge.js`, `data/game/base_pieces.json`,
`index.html`. Builds on `SWARM3_20261214_saves.md` (wallet overwrite risk,
its §Store inventory / risk 1–2); this pass covers the UX angle only.
There is no "village" surface in this game: the wallet is one shared stock
named only in code comments, shown to the player only inside the build
palette.

## Verdict

**NEEDS REVISION — the accounting is correct, the comprehension is not.**
The haul→wallet transfer at `game.js:4350-4380` is a true transfer (grant
1:1, then decrement the haul key, rollback on wallet-save failure), so no
value is created or lost in the happy path. But the player almost never
sees it happen: wood is missing from the haul HUD entirely
(`survival_hud.js:270-271`), scrap/meds are decremented back to 0 in the
same frame they are earned (`game.js:4367-4370`, synced every frame at
`:6416-6417`), searches fire no "found" toast (`scavenge.js:325-336`
returns silently), and the wallet the player earned into is visible only
in the build palette (`game.js:5098`). Three of six HUD haul items
(food/water/fuel/parts, minus scrap/meds) can never be spent, eaten, or
converted — they sit in the HUD implying a survival loop that does not
exist, then vanish on re-enter (`game.js:5871,5931`). Spends are
one-tap with no confirmation and no before/after, and there is no
low-stock warning anywhere.

## Glossary (player-facing words needed — today mostly code words)

| Term | Means | Where it lives |
|---|---|---|
| **Haul** | Items carried from searches this run: scrap, wood, food, water, meds, fuel, parts (`scavenge.js:41,375`) | Survival HUD top-right (`survival_hud.js:71-85,270-278`) — but see Gap 1 |
| **Build wallet** ("inventory" in code) | Shared wood / cloth / metal spent on pieces and repairs, in survival **and** free skate (`game.js:4224-4225,4221-4222`) | Only the palette line `game.js:5098` (`rsw.inventory.v1`) |
| **Conversion / transfer** | Instant, automatic, 1:1: haul wood→wallet wood, scrap→metal, meds→cloth (`game.js:4350,4359-4362`). No reverse direction. Never explained on screen | `syncHaulToInventory game.js:4352-4381` |
| **Banked weight** | Day tally shown at day-end/death = converted gains this run + remaining haul count (`game.js:4365-4366,6074,6112`; `haulWeight` is a plain count, `scavenge.js:376`) | Over screen only (`game.js:6134`) |
| **Emptied (day-locked)** | A searched node stays empty until the day counter advances; the lock persists (`game.js:4380,5901-5902`) | Darkened node mesh only (`scavenge.js:249,294`) |
| **Needs ≠ supplies** | Health/stamina/hunger/thirst bars (`survival_hud.js:95-118`). Hunger/thirst never drain from 80 (`game.js:5815-5816` is their only write) and food/water haul never feeds them | Bottom-left bars |

Resource flow, for the record: crate→wood, fridge→food/water,
toolbox→parts/scrap, duffel→meds, fuelcan→fuel, amount 1–3 by node index
(`scavenge.js:187-197`). Starting wallet is 10 wood / 6 cloth / 2 metal
(`game.js:4225`) — exactly enough for one Gate (`base_pieces.json:8`:
6 wood + 2 metal), which makes early wallet comprehension load-bearing.

## Inventory visibility — audit per screen

| Screen | Wallet (wood/cloth/metal) | Haul | Spend / loss info | Finding |
|---|---|---|---|---|
| **Title** (`index.html:149-164`) | ✗ | ✗ | — | Best score only. Returning player cannot see day, wallet, or emptied state before committing to Survival. |
| **Survival explore HUD** (`survival_hud.js:71-85,267-278`; fed at `game.js:5553`) | ✗ nowhere | 6 slots: SCRAP, FOOD, WATER, MEDS, FUEL, PARTS at 8.5px labels / 14–16px values | — | **Wood slot does not exist.** Scrap/meds read 0 in steady state (converted same-frame), so the panel looks broken or empty. No panel heading ("HAUL" never appears in HUD text). Clock gets a low-time color (`survival_hud.js:62`); stock never does. |
| **Search moment** (hold 1.2s, `scavenge.js:42,351-358`; prompt `scavenge.js:279-281`, Use button `index.html:145`) | ✗ | ✗ no preview of yield | ✗ no "Found…" feedback | Prompt names the container only ("Search the crate"). Ring shows progress, no %. Completing a search is silent: node darkens, nothing says what was found or where it went. Interrupting the hold resets silently (`scavenge.js:359-362`). |
| **Build palette — survival at site** (`game.js:5005-5011`, open only at site `:5139-5145`) | ✓ one line `Wood N · Cloth N · Metal N`, 12.5px (`:5013,5098`) | ✗ (haul hidden behind palette; palette is 216px wide, `max-height:48vh`, scrolls) | Buttons show `label · cost` (`:5063,5069`, costs from `base_pieces.json:4-11`); unaffordable buttons dim to opacity .45 (`:5000,5120`) but stay tappable and only then toast | **The only wallet surface in the game.** No label saying this stock is shared with free skate, no delta since last open, no low-stock tint on the line itself. Repair button is the best surface: cost + hp in its label (`:5113-5115`). Remove button shows no refund preview (`:5092`; refund is hp-scaled, `:4418-4426`). |
| **Build palette — free skate** | ✓ same line/handlers | n/a (no haul) | Same | Same wallet, no hint it is the same stock earned in survival. Timed runs can't build at all (`:5145`) and never show the wallet. |
| **Pause** (`index.html:166-204`; Build-base button appended `game.js:5126-5132`) | ✗ | ✗ | — | Vehicles/emotes/extras only. Player cannot check stock or carried haul before choosing Build, and cannot see hauls are at risk on quit. |
| **Raid banner + dawn report** (`game.js:4737-4753,4898-4910,5942-5943`) | ✗ (amounts named, no balance) | ✗ | Damage lines include per-piece repair cost (`:4901-4902`); "Stolen: N res" names the wallet loss (`:4904`, deducted `game.js:4822-4836`) | Best spend/loss transparency in the game — but transient (6s banner, 6s intro), player must sum repair costs by hand, and no wallet-after total is shown anywhere. |
| **Day-over screen** (`game.js:6076-6083,6131-6143`) | ✗ | Single number: "Haul weight" | — | No breakdown by item, no wallet delta (+N wood/cloth/metal). Player cannot verify conversion happened. (Untimed dawn instead shows only "Dawn — day N" toast, `game.js:6452`.) |
| **Death screen** (`game.js:6113-6124`) | ✗ (loss named) | Single number as above | "Lost 1 <res>" names the largest-stock penalty (`:4842-4855,6116-6118`) | Names the deduction, never the remaining balance. "Same day — emptied spots stay empty" is the one place day-lock is explained in words. |
| **Toasts / save line** (cross-screen) | Only inside palette | ✗ | Insufficient-funds toasts (`game.js:4396,4661,5071`), refund toast 1.7s (`:4442`), repair toast names hp not cost (`:4684`) | Three competing toast slots (survival #toast `index.html:114`, HUD toast `survival_hud.js:405-423`, raid banner). Save state ("Saved ✓ / ✗ Not saved", `game.js:4235,5016-5019`) exists **only** in the palette element — invisible during field play where transfers happen. |

## Top 5 comprehension gaps

### 1. Earning is invisible — converted haul vanishes the same frame it appears — CRITICAL
`createScavenge.complete()` adds the yield (`scavenge.js:327-329`) and
`syncHaulToInventory()` immediately grants it to the wallet and decrements
the haul key (`game.js:4359-4370`) on the same frame (`game.js:6416-6417`
runs loot update then sync back-to-back). The HUD then reads
`loot.inventory()` (`game.js:5553`) *after* the decrement. Combined with
the missing wood slot (`survival_hud.js:270-271` lists scrap/food/water/
meds/fuel/parts only), a crate search changes **no displayed number at
all**, and scrap/meds searches change a number for at most one 200ms HUD
tick (`game.js:5544`). No toast confirms the find. A first-time player
reasonably concludes searching does nothing — this is the core loop's
only reward step, and it is the one step with zero feedback.

### 2. Two inventories, one hidden, and the map between them is never stated — CRITICAL
The wallet appears only at `game.js:5098` inside the palette; the haul
appears only in survival explore. Nothing on any screen states
wood→wood / scrap→metal / meds→cloth (`game.js:4350` is a code comment).
Worse, the labels actively mislead: HUD "SCRAP" becomes palette "Metal",
"MEDS" becomes "Cloth", while toolbox **PARTS** — the most build-sounding
word in the HUD — converts to nothing and can never be spent. A player
holding 6 PARTS and wanting a Gate (needs metal) has no on-screen path
from that fact to "search toolboxes for scrap".

### 3. Food/water (and fuel/parts) imply a survival loop that does not exist, then silently expire — HIGH
Fridge nodes yield food/water (`scavenge.js:191`), displayed permanently
in the HUD, but hunger/thirst are set to 80 at run start
(`game.js:5815-5816`) and never written again — no eating, drinking, or
drain exists in the shipped code. Unconverted haul is wiped by
`loot.reset()` + zeroed HUD on every survival (re)start
(`game.js:5871-5872,5931`): quit-and-re-enter, death re-enter, or a new
day all discard food/water/fuel/parts without a word, while converted
items survive in the wallet. The death screen's "You banked N weight"
(`game.js:6119`) reinforces the false belief that the haul was kept.
Players will hoard fridges and feel robbed on re-enter.

### 4. Spends are one-tap, unconfirmed, and the refusal math is wrong — HIGH
Tapping a palette piece arms it (`game.js:5070-5073`); tapping the ground
places and charges immediately (`game.js:4409-4412`) with no cost recap,
no confirmation, and no spend toast — feedback is a sound and a silently
changed palette line (visible only if the palette is open). Repair is
likewise one tap (`game.js:5053,4677-4678`). Recovery exists (remove
refunds hp-scaled cost, `game.js:4428-4444`) but the refund amount is
never previewed before committing. Refusals make it worse: `missingCost`
prints the **full cost**, not the shortfall (`game.js:4390-4392` —
`v + ' ' + k`), so at 5/6 wood a Gate reads "needs 6 wood, 2 metal"
instead of "needs 1 more wood". On a 390px phone, one fat-finger place
gates a run's whole metal stock (2 at start) behind an undiscoverable
refund. The raid report (`game.js:4901-4902`) proves the game can show
costs clearly — spends just don't reuse that pattern.

### 5. No low-stock or after-change signal; failures and resets are silent in the field — HIGH
Nothing tints, badges, or announces a stock hitting zero or dropping
below the next piece's cost. The wallet line (`game.js:5098`) is plain
text; affordability dimming is opacity-only (`game.js:5000` style,
`aria-disabled` at `:5120` — no visible "can't afford" wording until
tapped). Needs bars have fixed per-key colors with no low threshold
(`survival_hud.js:115-118`); only the clock has a low state
(`survival_hud.js:62`). Wallet *losses* are named only after the fact
(raid steal `game.js:4904`, death penalty `game.js:6116`) with no
remaining balance. The saves audit's overwrite risk lands here as UX:
a corrupt/wrong-version wallet is silently replaced by the starter kit
10/6/2 at load (`game.js:4243-4254`, saves risk 1) — indistinguishable
from a fresh start, no "save damaged" notice. Likewise a failed wallet
save during transfer rolls the grant back silently (`game.js:4371-4375`)
leaving scrap/meds visibly stuck in the haul with no explanation, and
the "✗ Not saved" line that would explain it is inside the hidden
palette (`game.js:5016-5019`). Ignored wallet-save results on
place/remove/repair (`game.js:4410,4439,4678`, saves risk 2) mean the
palette can show a successful charge that reload will undo.

## Slices (proposed, not implemented — owner decisions flagged)

### S — hours, copy/feedback only, no economy change
1. **"Found" toast at conversion.** In `syncHaulToInventory`
   (`game.js:4363-4366`), when gain is granted, one coalesced HUD toast:
   "+2 wood → build stock" / "+1 scrap → +1 metal". Fixes Gap 1's silence
   at the existing sync site; no new state.
2. **Name the two panels.** Add a "CARRIED" heading to the haul panel
   (`survival_hud.js:267-278`) and add the missing WOOD slot, *or* remove
   wood/scrap/meds from the haul display and show only unconverted items
   under "CARRIED" (food/water/fuel/parts) — decide which story is true
   (see Gap 3) before choosing. Extract the wallet line format
   (`game.js:5098`) into a helper and mirror a compact
   "BUILD Wood N · Cloth N · Metal N" strip under the haul panel in
   survival HUD. Fixes Gap 2's hidden wallet.
3. **Shortfall wording.** `missingCost` (`game.js:4390-4392`) → "1 more
   wood (have 5/6)". One function, three call sites benefit.
4. **Low-stock tint.** In `refreshPalette` (`game.js:5096-5124`), color
   any wallet resource that is below the cheapest unaffordable piece —
   or simply 0 — amber/red in `invLine`. Display-only.
5. **Spend toasts.** Place: "Placed Gate −6 wood, −2 metal" (cost already
   in hand at `game.js:4409`); repair: append cost to the existing toast
   (`game.js:4684`). Remove already toasts its refund (`:4442`).

### M — a day or so
6. **Confirm sheet for big spends.** Two-step place for pieces costing
   ≥2 resources or any metal (Gate/Workbench/Water Collector): ghost
   shows "Gate · 6 wood 2 metal · tap again to confirm / spend" before
   charging (`game.js:4394-4416`); same confirm step for Repair and for
   Remove when refund > 0, with the refund previewed in the button label
   using existing `refundOf` (`game.js:4418-4426,5091-5093`).
7. **Day-end/death breakdown.** Over screen (`game.js:6076-6083,6113-6124`):
   replace the single haul-weight number with found-by-item, converted
   deltas, and wallet after ("Wood 4 → 9"). Data is already in hand
   (`banked`, loot inventory, wallet).
8. **Pause summary.** Wallet + haul + day on the pause panel
   (`index.html:166-204`) so Build can be chosen informed; reuse one
   `stockLine()` formatter.
9. **Field save-state chip.** Mirror `noteSaveOutcome` (`game.js:4232-4238`)
   into the survival HUD (one small line under haul) so transfer
   rollbacks and corrupt-wallet resets are explained where they happen;
   at minimum toast "Storage unavailable — haul not banked" on the
   rollback path (`game.js:4371-4375`). Pairs with saves S1/S2/S5.

### L — deliberate
10. **One inventory panel.** A pausable Carried/Build sheet with the
    conversion arrows drawn (scrap→metal etc.), transaction history
    (last N grants/charges/refunds), and day-lock state per node type.
    Replaces the split HUD/palette vocabulary with the glossary above.
11. **Decide food/water for real.** Either wire eating/drinking into
    hunger/thirst (needs drain + low-need warnings — currently cosmetic
    bars) or relabel food/water as salvage-only so the HUD stops
    promising a loop. Owner call; do not ship the current implication.
12. **Low-stock alerts.** Threshold warnings vs. cheapest/next piece
    ("Metal low — Gate needs 2"), raid-night "at risk: N metal" telegraph
    in the existing raid banner pattern (`game.js:4737-4753`).

## 390×844 proof steps (player-path, for the local run — not run here)

Fresh profile / cleared site data (label any seeded state as mechanism
proof, per `SWARM_20261214_qa.md`). Capture each step at 390×844.

1. **Title.** Screenshot. Record: wallet, day, emptied count visible? (Today: none — baseline evidence for Gap 2.)
2. **Survival spawn.** Screenshot haul panel untouched. Record all six values and confirm whether a WOOD slot exists (today: no).
3. **Crate search (unaided).** Ride to a crate, hold Use/tap Use for the 1.2s ring. Screenshot at completion +2s. Pass = a visible delta or toast naming what was found and where it went. (Today: expected fail — no number changes, no toast.)
4. **Toolbox + duffel.** Repeat; after each, open Build at the site and screenshot the wallet line. Pass = player can state scrap→metal and meds→cloth from the screen alone, and PARTS is explained.
5. **Fridge.** Search, note food/water in haul; check hunger/thirst bars before/after. Pass = either bars move, or the UI says food/water are salvage-only. (Today: bars inert.)
6. **Spend.** At the site, arm Gate from the palette (screenshot cost line vs wallet), place it with a ground tap, screenshot palette after. Record whether cost was previewed/confirmed and whether a spend recap appeared. Then Remove it and screenshot the refund toast timing (1.7s) and amount vs hp.
7. **Insufficient.** Drain metal below Gate cost (place Water Collector: cloth 3 + metal 2), tap Gate. Record exact toast text against actual holdings — pass = shortfall amount named ("1 more metal"), fail = full cost repeated.
8. **Pause.** Pause mid-survival; screenshot. Pass = wallet + haul + day readable without entering Build.
9. **Re-enter.** Quit to title, re-enter Survival same day. Screenshot haul + wallet. Pass = every kept/lost item is explained by UI text; today unconverted food/water vanish silently while converted stock persists.
10. **Failure notice (seeded, labelled).** In a throwaway profile, corrupt `rsw.inventory.v1` and reload. Pass = player-facing "save damaged" notice, not a silent starter kit. (Saves lane owns the fix; this step is its UX acceptance.)

Pass bar overall: steps 3–7 are player-path only (no `__rsw` probes);
any probe-assisted repeat must be labelled as mechanism proof.

# Survival Phase E spec — damage, win/lose, economy sinks

Design only; no code changes. Inputs (read-only, 2026-12-14):
`docs/SURVIVAL_SHELL_DESIGN.md` (Phases A–D), `docs/BASE_MODULE_API.md`,
`docs/SURVIVAL_DESIGN.md`, `web/{entrance,scavenge,objectives,daynight,
survival_hud,instancing,base}.js`, `web/game.js`, `data/game/base_pieces.json`,
`data/game/base_sites.json`. Every existing-system claim cites file:line.

**Recommendation in one line:** primary damage source = the **night raid**
already designed shell-side (`SURVIVAL_DESIGN.md:318-336`), delivered in E1 as
an abstracted night event (no raider actors) that allocates damage
perimeter-first through a new base `applyDamage` API. No raid/AI system exists
in code today (grep: zero hits for raid/threat/enemy in `web/`), so E1 must
not invent one — it builds the damage/telegraph/repair contract the shell's
future raiders plug into.

## 1. Verified current state

| System | Exists in code | Gap Phase E must close |
|---|---|---|
| Piece HP | Stored/restored only (`web/base.js:237,396,471`; `BASE_MODULE_API.md:213` "never changed") | Nothing ever lowers hp. Repair shipped shell-side (`web/game.js:4281-4319`) but can never trigger legitimately |
| Repair | Half build cost, ceil/resource, full restore via `serialize()`→mutate→`load()` round-trip (`game.js:4283,4296-4302`); button shows hp (`game.js:4493-98`) | No damage source; no destroyed/rubble state (`base.js:414` resurrects hp≤0 to full on load — §6.7) |
| Day/night | `daynight.js` is visual only; caller owns clock (`daynight.js:8-11`), phases Dawn/Noon/Golden/Dusk/Night at p=0/.25/.5/.75/1 (`daynight.js:3,15-47`); game drives progress from elapsed time (`game.js:5630-31`) | No night *event* hooks to progress; no day counter (`game.js:5216` hardcodes Day 1) |
| Objectives | Pure position chain, one active step (`objectives.js:3-8,55-91`); steps are `{id,text,hint,x,y,radius}` only (`objectives.js:26-33`); Day‑1 steps sign/strip/hall (`game.js:5905-13`) | Cannot express "build a fence"; completion only toasts (`game.js:5924-28`), run continues to timer |
| Scavenge | 10 route nodes (`game.js:5891-97`), 1.2 s search (`scavenge.js:42,345-52`), haul kinds wood/food/water/meds/fuel/parts/scrap (`scavenge.js:41,181-91`); `serialize/load` exist (`scavenge.js:371-93`) but are **never called** by game.js | Haul is run-scoped (§3 persistence matrix) |
| Needs/death | health/stamina drain on bail (`game.js:4770-72`), grind stamina (`game.js:5384`); hunger/thirst set/displayed only (`game.js:5160-61,4898-99`), never drain; health≤0 → `finishRun()` (`game.js:5388`) | Timer-death and health-death are indistinguishable; no respawn, no backpack loss (§3) |
| Run end | Timer 0 → `finishRun()` (`game.js:5377-80`) → `finishSurvival()` (`game.js:5321-39`): haul weight + stops/3, Day label, "Run day 1 again" (`game.js:5351-52`) | No day advance, no win/lose distinction beyond stops≥3 (`game.js:5326`) |
| Base in survival | **Build mode refuses survival**: entry gate `game.js:4520`, button visibility `game.js:4548,4553` | The product loop (haul → build at base, `SURVIVAL_DESIGN.md:98-102`) is currently impossible inside a survival run — Phase E's load-bearing change |
| Colliders | Shell rebuilds `town.buildings` tail from footprints, skips walk-through types and open gates (`game.js:4177-4212`); no hp check | Destroyed pieces must stop colliding (§2.5) |

## 2. Threat / damage source

### 2.1 Options (grounded in existing systems)

| # | Source | Evidence for | Against / cost |
|---|---|---|---|
| A | **Night raid (abstracted)** — shell-owned event at nightfall, perimeter-first allocation | Fully designed, shell workspace owns it: first raid night 4 (`SURVIVAL_DESIGN.md:101,202,320`), 3 raiders MVP (`:322`), gate-first targeting (`:324`), stash steal (`:325`), defense score telegraph (`:331-32`), dawn report (`:333`), heat→raid size (`:334-36`), repair sink 5–10 scrap/raid (`:174`). Piece HP/costs already match (`base_pieces.json:7-8` fence 80 / gate 120 = design `:257-58`) | Raider actors/AI don't exist; must not be duplicated by base lane. E1 therefore abstracts actors away |
| B | Day/night exposure decay (hp/min at Dusk/Night) | Clock+phases exist (`daynight.js:15-47`; `game.js:5630-31`); zero new systems; gives daily repair pressure | Contradicts design: weather damage is out of scope (`SURVIVAL_DESIGN.md:539`), heat is the only decay (`:335`); punishes pieces the player can't repair because build is banned in survival (`game.js:4520`). Rejected as *primary* |
| C | Scavenge-radius noise events (searching draws a hazard that later hits base) | Search channel + prompt exist (`scavenge.js:333-57`); design has search noise ring + heat (`SURVIVAL_DESIGN.md:128-29,315-16`) | No noise/heat state in code; route nodes sit along the entrance ride (`game.js:5891-97`), base sits at the strip (`base_sites.json:9-12`) — a long, invented causal chain. Fold into raid *size* (heat) in E2, not a separate source |
| D | Roaming hazards (traffic/pedestrian actors) | Pedestrians still tick in survival (`game.js:5646`); traffic is explicitly hidden in survival (`game.js:5639-44`) | No enemy actors, no targeting; re-enabling traffic as a damage source fights the deliberate survival carve-out. Rejected |

**Decision: A.** E1 ships the damage *contract*; the shell workspace's future
raider AI (`SURVIVAL_DESIGN.md:507`, Phase 3 "Night threats") becomes a second
caller of the same `applyDamage` allocation, not a competing system.

### 2.2 Allocation rule (per raid event, evaluated at nightfall)

Strength `S` = raid tier (E1: night‑4 tier = 3 raiders, `SURVIVAL_DESIGN.md:322`;
E2 scales by heat/day). Shell resolves, in order:

1. **Closed gate present** (shell gate state `game.js:4137-54`, keyed per site):
   gate takes the gate share below; each fence adjacent-in-list takes chip share.
2. **Gate open or no gate or gate destroyed:** perimeter fence(s) take breach
   share instead; if any fence is destroyed, remaining share spills to stash.
3. **Interior (only if perimeter breached/open):** stash, then workbench, then
   water_collector take collateral shares; campfire/bedroll/garden_plot take
   chip share only.
4. **Stash steal (gate open/breached only):** shell removes 2 units from the
   player's largest build-wallet stock (inventory `game.js:3995`), floored at 0 —
   the abstract form of "steal one item every 1.5 s" (`SURVIVAL_DESIGN.md:325`).
   E1 steal is capped at wallet contents; never below 0.
5. Defense reduces *damage*, not chance (`SURVIVAL_DESIGN.md:335-36`): each
   intact fence/gate on the perimeter cuts interior shares by 25%, floor 0.

### 2.3 Rates (hp lost per raid event, S=3, if targeted; scale = ×S/3, rounded)

HP/costs from `data/game/base_pieces.json:4-11`; repair = ceil(half cost),
`game.js:4283` (right column computed, not new tuning).

| Piece | hp | dmg/event | Events to destroy (unrepaired) | Repair (half cost) |
|---|---|---|---|---|
| gate | 120 | **45** | 3 (120→75→30→gone) | 3 wood · 1 metal |
| fence | 80 | **30** (chip 10 when gate absorbs) | 3 | 2 wood |
| stash | 80 | **25** (interior only) + steal §2.2.4 | 4 | 3 wood |
| workbench | 100 | **20** (interior only) | 5 | 4 wood · 2 metal |
| water_collector | 70 | **15** (interior only) | 5 | 2 cloth · 1 metal |
| campfire | 60 | 10 (chip) | 6 | 3 wood |
| garden_plot | 50 | 10 (chip) | 5 | 2 wood |
| bedroll | 40 | 5 (chip) | 8 | 2 cloth |

Tuning intent: one raid never destroys a maintained perimeter; three
unrepaired raids breach it. Repairing one gate+fence cycle costs 5 wood · 1
metal ≈ 1.5 days of perfect Day‑1 hauling (§4) — the sink bites without a wipe
("No total wipe", `SURVIVAL_DESIGN.md:333`).

### 2.4 Telegraphs & repair window (all player-visible, existing HUD surfaces)

Progress thresholds use existing phase keys (`daynight.js:35-46`):
Golden p=0.5, Dusk p=0.75, Night p=1.0. Game already computes progress each
frame (`game.js:5630-31`); E1 adds threshold crossings there — shell side.

| When | Telegraph | Surface (existing) |
|---|---|---|
| Golden (p≥0.5), raid night only | "Tonight: 3 raiders, strength 90. Repair or run." (design `SURVIVAL_DESIGN.md:331`) | `hud.toast` (`survival_hud.js:400-18`) + objective line (`survival_hud.js:386-91`) |
| Dusk (p≥0.75) | "Night falls soon — gate closed? Fence hp 50/80." per damaged perimeter piece; objective switches to repair reminder | objective + toast; repair button already shows `hp x/max` (`game.js:4496`) |
| Nightfall (p=1 / timer 0) | Damage resolves; **dawn report** next start: damage list, stolen goods, repair cost (design `:333`) | `hud.intro` card (`survival_hud.js:420-43`) at next `startSurvivalMode` |
| Any damaged piece | Marker ring over worst piece when entering build mode (pattern: scavenge progress ring `scavenge.js:255-66`); ≤1 extra draw call | New shell visual, gate-panel precedent (`game.js:4222-42`) |

**Repair window:** Dusk telegraph → nightfall is the in-day window
(p 0.75→1.0 = 60 s of the 240 s Day‑1 clock, `game.js:90`). Because build is
currently banned in survival (`game.js:4520`), E1 also requires the minimal
lift: **build mode allowed in survival only while inside the active site
polygon** (shell already has site polygons + gate state, `game.js:4155-73`).
Outside the site in survival, Build button stays hidden (existing gates
`game.js:4548,4553` gain a site-proximity condition). The dawn-after window is
the next morning's untimed site time (E3); pieces stay damaged (not destroyed
by timeout) until repaired or breached again.

### 2.5 Destroyed pieces (hp≤0)

- `base.js:414` currently maps hp≤0 → full hp on load (silent resurrection) —
  **must fix** (§6.7): clamp to 0, keep piece as rubble.
- Rubble: walk-through (no collider rect — extend walk-through skip at
  `game.js:4194`), rendered at reduced height or omitted from merged mesh
  (`base.js:288-303` currently ignores hp) — shell-side panel precedent
  (`game.js:4222-42`) or module `rebuildMeshes` skip; owner picks in E1.
- Repair from rubble = existing half-cost full restore (`game.js:4281-4319`
  already restores max hp regardless of current hp, so rubble repair works
  unmodified once selection can target it). Design agrees: "destroyed piece
  becomes rubble with a half-cost repair" (`SURVIVAL_DESIGN.md:326`).

### 2.6 Damage mechanism (no round-trip hack in new code)

Repair uses `serialize()`→mutate→`load()` (`game.js:4296-4302`) because the
module has no hp setter. E1 adds the additive module extension (precedent:
`selectSite`, `base.js:633-49` — "Additive only — save shape unchanged"):

```js
// base.js [BASE lane, owner sign-off]
base.applyDamage(index, amount) -> {ok, index, hp, destroyed, type}
base.setPieceHp(index, hp)       // clamped 0..maxHp; saves; emits onMessage
```

Shell raid resolver [SHELL lane] calls it, then `rebuildBaseColliders()`
(`game.js:4177`) so breach/gate state updates in the same frame. Save-shape
unchanged (`{type,cell,rot,hp}`, `base.js:392-98`); `BASE_VERSION` stays 1.

## 3. Win / lose loop

### 3.1 What ends a day (current → Phase E)

| End condition | Current code | Phase E spec |
|---|---|---|
| Timer 0 | `finishRun()` (`game.js:5377-80`) | Day resolved: if raid night, damage §2.2 applies; dawn report queued |
| Health 0 | Same `finishRun()` (`game.js:5388`), indistinguishable | Death banner distinct from timer end; consequences §3.2 |
| Objectives complete | Toast only (`game.js:5924-28`); run continues | Day "won" flag for the result screen; run still ends at timer/health (no early exit in E) |
| Quit to title | `quitToTitle()` hides loot/HUD (`game.js:5269-87`) | Unchanged; raid telegraph state clears, damage already applied persists |

Day progression: add shell key `rsw.survival.v1` `{day, bestHaul, lastReport}`
next to existing keys (`rsw.best game.js:106`, `rsw.inventory.v1 game.js:3994`),
same try/catch pattern (`game.js:4013-25`). `startSurvivalMode` reads day
(hardcoded 1 today, `game.js:5216`), `hud.setDay(day)` (`survival_hud.js:343-47`),
day length: Day 1 = 240 s, later days = 120 s (design intent already in
`game.js:87-90`, unimplemented — the `day01` formula at `game.js:5630` must use
the per-day length, not the constant). Finish increments day **only** on
timer-end (survived the night) or death (§3.2); quit-to-title does not advance.

### 3.2 Death consequences (owner decision E-D2, §5)

Design text conflicts with itself (§6.4); E3 implements the recommended column:

| Event | Lose | Keep |
|---|---|---|
| Day timer ends, chain incomplete | Unconverted haul beyond wallet conversion (§4) | Base, wallet, day+1 |
| Death (health 0) in run | Carried haul (loot inventory resets — already `game.js:5208`), −1 food-equivalent from wallet (floor 0), wake at base next start (spawn = site centre when a site is active, else entrance `entrance.js:285`) | Base pieces (incl. damage), wallet otherwise, day+1 |
| Base overrun (all perimeter destroyed on a raid night) | Half of wallet, one survivor-equivalent penalty deferred (no survivors in code yet) | Non-perimeter pieces, day+1, rebuild path |
| Campaign loss (design: overrun on night 10, `SURVIVAL_DESIGN.md:228`) | Save ends (confirm-clear pattern) | — (E3 spec only; 10-day campaign is post-E scope) |

Win: design campaign win is Beacon + survive night 10 (`SURVIVAL_DESIGN.md:215-19`).
Phase E delivers the *day* win (chain complete at timer end → "Town Hall
reached" already exists, `game.js:5328`) plus the persisted day counter the
campaign needs; beacon/win-screen is explicitly out of E scope (owner E-D5).

### 3.3 Persistence matrix (D2 verified read-only)

D2 (persist base+inventory across run end, `SURVIVAL_SHELL_DESIGN.md:224-25`)
holds for exactly two stores. Verified run-end paths (`finishRun game.js:5289`,
`finishSurvival game.js:5321`, `quitToTitle game.js:5269`) clear **none** of:

| Store | Persists across run end? | Evidence |
|---|---|---|
| Base layout `rsw.base.v1` | ✅ | `base.js:17,399-408` save on every change; load `base.js:418-55`; boot restore `game.js:4626-44` |
| Site archives `rsw.base.sites.v1` / gates `rsw.base.gates.v1` | ✅ | `game.js:4132-33,4138-48,4155-73` |
| Build wallet `rsw.inventory.v1` {wood,cloth,metal} | ✅ | `game.js:3994-95,4009-25`; run-end paths never reset it |
| Scavenge haul (food/water/fuel/parts/scrap) | ❌ | `loot.reset()` at every survival start (`game.js:5208`); `scavenge.serialize` (`scavenge.js:371-75`) never called; only wood/scrap/meds survive **via conversion** `game.js:4040-53` (§4) |
| Day / objectives / needs | ❌ | Day hardcoded 1 (`game.js:5216`); objectives pure, no storage (`objectives.js:3`); needs reset (`game.js:5158-61`) |

So D2 is true for base+wallet, false for haul/day/needs. E3 closes the last
two rows; haul-food/water persistence (the design's longer-term
`rsw.save.v1`, `SURVIVAL_DESIGN.md:438-55`) is **not** assumed — E3 keeps the
current split and says so in the dawn report.

### 3.4 Objectives → base goals

`objectives.js` steps are position-only (`objectives.js:26-33`) and the module
"never reads the game" (`objectives.js:3-4`) — extension must stay
caller-fed. Minimal additive change [SHELL lane]:
`update(dt, player, ctx)` gains optional `ctx` (e.g. `{pieces:[...]}` from
`base.listPieces()`, `base.js:651`); a step may carry
`check: 'built:fence>=2'`-style predicate evaluated shell-side in game.js and
passed as a boolean map — module storage/shape of steps unchanged except the
optional predicate field in `normalize` (`objectives.js:16-36`).
`finishSurvival`'s hardcoded `stops >= 3` (`game.js:5326`) becomes
`objectives.progress() >= 1` (`objectives.js:101-04`, currently unused).

Proposed chain extension (Day 2+, after E1 damage exists):

| Step | Predicate | Teaches |
|---|---|---|
| Reach the strip (existing) | position (`game.js:5908-10`) | ride in |
| Claim/enter the site | position at site centre (`base_sites.json:9`) | base exists |
| Build fence ×2 | `built:fence>=2` on active site | perimeter before night 4 |
| Close a gate / build stash | `built:gate>=1`, `built:stash>=1` | §2.2 targeting rules |
| Repair a damaged piece | `repaired:any` event flag from shell | §2.4 window |

## 4. Economy sinks

Faucets today (computed from code, perfect Day‑1 clear):
10 nodes (`game.js:5895`), amount `1+(i%3)` = 1–3 (`scavenge.js:182`),
kinds cycle crate→fridge→toolbox→duffel→fuelcan (`scavenge.js:169`).
Full clear yields: scrap 3, wood 3, food 1, water 2, meds 4, fuel 3, parts 3.
Only wood→wood, scrap→metal, meds→cloth convert to the build wallet,
1:1, as a copy (`game.js:4037-53`): **+3 wood · +4 cloth · +3 metal per
perfect day**, on top of starting kit 10/6/2 (`game.js:3995`). Build costs:
`base_pieces.json:4-11` (e.g. gate 6w2m, workbench 8w4m).

| Sink | Rate | Source / status |
|---|---|---|
| Build (existing) | per piece, `base_pieces.json:4-11` | Live (`game.js:4067-89`) |
| Raid repair (E1) | gate 3w1m; fence 2w; stash 3w; workbench 4w2m; collector 2c1m (ceil-half, `game.js:4283`) | Live formula, dead until E1 damage |
| Stash steal (E1) | 2 wallet units, largest stock, raid nights only | New (§2.2.4) |
| Death penalty (E3) | −1 food-equivalent wallet unit (floor 0) + unconverted haul | Design `:223-24` adapted to wallet (§3.3) |
| Maintenance decay (E2, optional) | **Not recommended as hp decay** — contradicts "weather damage out of scope" (`SURVIVAL_DESIGN.md:539`) and the Phase‑D note (`game.js:4273-76`). If owner wants a daily sink, prefer: campfire upkeep 1 wood/day at day-end, waived if campfire destroyed/list empty | Owner E-D3 |

Balance check: one S=3 raid's expected repair bill (gate 45 + 1 fence chip 10,
repaired) ≈ 3w1m + 2w = **5 wood · 1 metal every raid night (every 3rd night
from night 4**, `SURVIVAL_DESIGN.md:320`) vs perfect-day faucet 3w·4c·3m.
Hauling every day ≈ repair bill every ~2 days of perfect runs — meaningful
past Day 1 without a death spiral, and imperfect runs (fewer nodes searched)
feel it sooner. E2 tunes S by heat (design `:334-36`): searching/noise raises
heat, heat decays 5/day; loud haul days ⇒ bigger next raid ⇒ bigger repair
bill. That coupling is the long-term sink; no new resource needed.

## 5. Phased plan

Side key: **[SHELL]** = other workspace owns `web/game.js` + survival modules
(`entrance/scavenge/objectives/daynight/survival_hud/instancing`, listed
`SURVIVAL_DESIGN.md:38-39`). **[BASE]** = this lane owns `web/base.js` +
`data/game/base_*.json` + `BASE_MODULE_API.md`. `game.js` edits are [SHELL]
even where they wrap base calls (Phases A–D precedent, `game.js:3990-92`).

### E1 — Damage source + telegraphs (abstract raid, no actors)

- Files: [BASE] `web/base.js` — `applyDamage`/`setPieceHp` additive API (§2.6),
  hp≤0 clamp fix in `normalizePiece` (`base.js:414`), rubble skip in
  `rebuildMeshes` (`base.js:288-303`); `docs/BASE_MODULE_API.md` — document.
  [SHELL] `web/game.js` — raid resolver at nightfall (§2.2–2.3 rates as a
  small const table), Golden/Dusk telegraphs at progress crossings
  (`game.js:5630-31`), build-in-survival-at-site lift (§2.4, gates
  `game.js:4520,4548`), rubble collider skip (`game.js:4194`), damage marker.
  [SHELL] `web/survival_hud.js` — none required (toast/objective/intro exist).
- Proof: headless probe (pattern `window.__rsw`, `game.js:4614-25`): force
  raid night, assert gate hp 120→75, `serialize()` shows 75, reload keeps 75
  (not resurrected), repair via existing button restores 120 and charges
  3w1m once; destroyed fence deals no collider (`baseColliders` count drops);
  Dusk toast text present in HUD DOM; 0 console errors at 390×844.
- Owner decisions: E-D1 raid cadence in E1 (every night as dev slice vs
  night‑4 gate — recommend **night‑4 gate with probe override**, §3.1 day
  counter lands in E3, so E1 ships behind `__rsw.forceRaidNight`).

### E2 — Decay/repair balance + objectives wiring

- Files: [SHELL] `web/game.js` — heat state (search adds, day-end −5,
  `SURVIVAL_DESIGN.md:334-36`), raid strength scaling table, `built:`/`repaired:`
  predicates feeding objectives (§3.4), Day‑2 step list built via `setSteps`
  (`objectives.js:112-17`); `web/objectives.js` — optional predicate field in
  `normalize` + `ctx` param (`objectives.js:16-36,55`); [BASE] none expected
  (rates live shell-side, matching `repairCostOf` precedent `game.js:4281-85`).
- Proof: headless — place 2 fences via probe ⇒ step 3 completes without
  position movement; damage a piece ⇒ repair step completes on repair;
  heat 0 vs 20 ⇒ raid dmg differs by table; full-clear haul (§4) affords
  exactly one gate+fence repair, not two.
- Owner decisions: E-D3 maintenance sink yes/no (§4); E-D4 heat gain per
  search (design noise ring 25 m `SURVIVAL_DESIGN.md:128` has no code twin —
  propose +2/search, decay 5/day).

### E3 — Win/lose + persistence polish

- Files: [SHELL] `web/game.js` — `rsw.survival.v1` day counter (§3.1, §3.3),
  per-day length + `day01` fix (`game.js:5630`), death-with-cause
  (`finishRun(reason)`, splitting `game.js:5379` vs `5388`), dawn report via
  `hud.intro` (`survival_hud.js:420-43`), death/overrun penalties (§3.2),
  spawn-at-site on death; `web/survival_hud.js` — none required.
  [BASE] none.
- Proof: headless — finish Day 1 ⇒ reload ⇒ HUD Day 2, clock 2:00, base +
  wallet intact, haul food/water gone (documented §3.3); health-0 path shows
  death banner (not "Day 1 ends"); quit-to-title mid-day does not advance day;
  night‑4 raid now fires without probe override.
- Owner decisions: E-D2 death column (§3.2 vs design's two conflicting texts);
  E-D5 campaign win scope (beacon = post‑E, confirm); E-D6 whether
  food/water/fuel/parts ever persist (design `rsw.save.v1` `SURVIVAL_DESIGN.md:438-55`
  vs keeping today's wallet-only split).

## 6. Contradictions flagged

1. **Stale "does not exist" claims:** `SURVIVAL_SHELL_DESIGN.md:4-6` and
   `BASE_MODULE_API.md:3-4` say `docs/SURVIVAL_DESIGN.md` doesn't exist; it
   does (same date), and shipped repair code already cites it
   (`game.js:4276-77`). Phase E treats `SURVIVAL_DESIGN.md` as authoritative
   for raid/win/lose intent.
2. **Build ban vs product loop:** shell design Phase A made build free-skate
   only (`SURVIVAL_SHELL_DESIGN.md:25-27,41`; implemented `game.js:4520,4548`),
   but the survival design's day has an untimed base phase
   (`SURVIVAL_DESIGN.md:98-102`) and the owner brief makes survival the
   product. E1's site-scoped lift (§2.4) deliberately narrows the Phase‑A rule.
3. **D2 scope:** "base + inventory persist" (`SURVIVAL_SHELL_DESIGN.md:180-81`)
   is verified only for base/wallet; haul and day state reset every run (§3.3).
4. **Design-internal death conflict:** health‑0 at base = "death, save ends"
   (`SURVIVAL_DESIGN.md:225`) vs raid-section "wake at bedroll, lose carried
   loot" (`:329-30`); and 0:00 collapse keeps 50% loot / −15 hp (`:107-09`) vs
   shipped `finishSurvival` banking full haul (`game.js:5330-31`). E‑D2 picks.
5. **Colliders:** design says never append base rects to `town.buildings`
   (`SURVIVAL_DESIGN.md:282-83`); shipped code does exactly that as a rebuilt
   tail (`game.js:4126-30,4177-4212`) and works. Phase E extends the shipped
   mechanism; the design sentence is stale.
6. **Repair verb:** design says hold‑E repair and 50% remove refunds
   (`SURVIVAL_DESIGN.md:277,327-28`); shipped code is a Repair button at
   half cost (`game.js:4281-4319`) and **full** remove refunds
   (`game.js:4099`, decision D5). E2 balance uses shipped numbers.
7. **hp≤0 resurrection:** `base.js:414` turns destroyed pieces full-hp on
   load. Any E1 damage work must fix this first or destroyed state cannot
   persist — listed as an E1 [BASE] item, not a footnote.
8. **Phase D deferral moot:** shell §5 deferred decay pending "a module tick
   or `load(serialize())` round-trips" (`SURVIVAL_SHELL_DESIGN.md:213-15`);
   repair proved round-trips work (`game.js:4296-4302`), and §2.6 removes
   even that need.

## Owner decisions (consolidated)

- **E‑D1** E1 raid cadence: night‑4 gate + probe override (recommended) vs nightly.
- **E‑D2** Death/overrun consequences column (§3.2) — resolves §6.4.
- **E‑D3** Daily maintenance sink: none (recommended; raid repairs suffice) vs campfire upkeep (§4).
- **E‑D4** Heat gain/decay numbers (§5 E2).
- **E‑D5** Campaign win (Beacon/night‑10) post‑E — confirm E ends at day‑win + counter.
- **E‑D6** Haul persistence beyond wallet (food/water/fuel/parts) — `rsw.save.v1` unification or keep split (§3.3).

## Non-goals for Phase E

Raider actors/AI, melee combat, survivors/trade, weather, beacon campaign
screen, multi-site content beyond the shipped placeholder/survey sites
(`base_sites.json:1-92`, all `conf` estimated/survey-estimated — none is
`measured`, so site choice stays an open owner call per
`SURVIVAL_DESIGN.md:14`), instancing changes (draw budget unchanged:
base ≤5 merged calls `base.js:57-59,669-70`, scavenge ≤6 `scavenge.js:402-04`).

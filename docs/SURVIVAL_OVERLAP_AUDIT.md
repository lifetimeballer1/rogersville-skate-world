# Survival systems overlap audit — base economy vs live shell

READ-ONLY audit, 2026-12-14. Sources read in full: `web/base.js`,
`web/entrance.js`, `web/scavenge.js`, `web/objectives.js`, `web/daynight.js`,
`web/survival_hud.js`, `web/instancing.js`, `docs/BASE_MODULE_API.md`,
`docs/SURVIVAL_SHELL_DESIGN.md`, `docs/SURVIVAL_PHASE_E_SPEC.md`; skimmed
`web/game.js` survival/base seams + `web/*_test.html` harnesses.
Line numbers are current working-tree `web/game.js` / `web/base.js`.
Owners: **shell** = `web/game.js` + survival modules lane; **base** =
`web/base.js` lane; **either** = boss picks. No code changed.

**Counts: 21 findings — HIGH 4 · MEDIUM 9 · LOW 8.**

## Top conflicts (detail in §1–§5)

1. **HIGH — haul→wallet copy conversion is farmable by quit/restart.**
   `syncHaulToInventory` copies deltas live (`game.js:4042-4054`); quitting
   to title keeps the wallet, and the next survival start refills nodes
   (`loot.reset()` `game.js:5426`, baseline reset `:5427`) — repeatable
   free +3 wood/+4 cloth/+3 metal per loop, no day advance needed.
2. **HIGH — every base-module message is invisible in survival.**
   `base.onMessage` routes to game `toast()` (`game.js:4809-4812`), but
   `body.survival-mode #toast {display:none}` (`index.html:107`) hides it.
   Placement refusals, storage failures, and repair errors are silent
   exactly in the E1 at-site build/repair window.
3. **HIGH — death is indistinguishable from timer end, and the raid never
   fires organically.** Health 0 and timer 0 share `finishRun` paths
   (`game.js:5626` vs `:5613-5617`, same `finishSurvival` text `:5554-5572`);
   the raid needs `survivalDay >= 4` (`:4348-4350`) but nothing ever
   increments/persists the day (in-memory var `:4336`, probe bridge
   `:4827-4831`), so normal play never reaches a raid night.

---

## 1. Inventory: haul (scavenge) vs build wallet

Stores today: haul `scavenge.js:41,175-191` (scrap/wood/food/water/meds/
fuel/parts, run-scoped, `reset()` at every survival start `game.js:5426`);
wallet `rsw.inventory.v1` {wood,cloth,metal} (`game.js:3994-3995,4009-4025`,
persistent). Conversion: **copy semantics** — `HAUL_TO_BUILD`
wood→wood, scrap→metal, meds→cloth 1:1 on positive deltas, live per frame
(`game.js:4040-4054`, called `:5866`).

### H1 — HIGH · Quit/restart re-farms converted haul
- Lines: copy conversion `game.js:4037-4054`; reset+rebaseline at start
  `game.js:5426-5427`; `quitToTitle` never touches wallet or haul baseline
  `game.js:5502-5520`; wallet persists `game.js:4010`.
- Scenario: search convertible nodes (perfect day = +3 wood/+4 cloth/
  +3 metal), quit to title before nightfall, start survival again — nodes
  refilled, wallet kept the grants. Loop forever; day never advances (H4).
- Reconcile (**shell**): convert at `finishSurvival` only (transfer: zero
  the converted haul kinds), or persist searched-node state across
  restarts within a day. E3's dawn-report model implies finish-time.

### M1 — MEDIUM · Copy conversion double-counts in HUD and result screen
- Lines: haul untouched by conversion `game.js:4038-4039` ("A copy, not a
  transfer"); HUD shows haul `game.js:5118` via `survival_hud.js:270-271`;
  finish screen `haulWeight()` `game.js:5558,5563-5565`.
- Scenario: HUD shows scrap 3 while build palette already banked metal +3;
  finish screen "banked N weight" counts the same goods twice.
- Reconcile (**shell**): transfer semantics on convert (decrement haul),
  or label HUD/palette as separate stores. Ties to H1 fix.

### M2 — MEDIUM · Four dead currencies + display-only needs
- Lines: haul kinds `scavenge.js:41,181-191`; no sinks in `game.js` for
  food/water/fuel/parts (grep: only HUD display `:5118`); hunger/thirst set
  once (`game.js:5378-5379`) and displayed (`:5116-5117`), never drained.
- Scenario: perfect day yields food 1/water 2/fuel 3/parts 3 (9 of 19
  weight) that buy nothing and satisfy nothing; hunger/thirst bars never move.
- Reconcile (**either/design**): give food/water a needs drain + eat/drink
  sink, fuel→campfire upkeep, parts→repair discount — or cut the kinds.

### M4 — MEDIUM · Private-mode placements are free in-session
- Lines: D6 gate `game.js:4076-4086` (storage failure during place → not
  charged); module saves before ok and keeps piece in memory
  `base.js:473-477`; removal path symmetric no-refund `game.js:4094-4097`.
- Scenario: in Safari private mode every save fails, so building at a site
  charges nothing all session (pieces vanish on reload, wallet untouched);
  the inverse (paid piece, failed save) can never be charged twice.
- Reconcile (**either**): accepted D6 asymmetry per
  `SURVIVAL_SHELL_DESIGN.md:147-148` — flag as known-accepted or charge on
  verified wallet save only (current code already does the latter for the
  wallet; the leak is the in-memory piece).

### M7 — MEDIUM · Cross-mode wallet/pre-build bypass
- Lines: build allowed in untimed free skate (`game.js:4723-4724`);
  wallet+pieces persist across modes (`game.js:3994-3995`, boot load
  `game.js:4844-4863`); conversion only ticks in survival (`:5864-5866`).
- Scenario: spend the starting kit (10/6/2) building at the site in free
  skate with zero survival risk, then start Day 1 with a finished base —
  or the reverse, arriving in free skate with a survival-farmed wallet.
- Reconcile (**either/design**): D2 already blesses persistence across
  runs; decide explicitly whether free-skate building is in-scope for the
  product loop or gated to survival-at-site only.

### Run-end/death store matrix (verified, matches E-spec §3.3)

| Store | Survives run end? | Evidence |
|---|---|---|
| Base layout `rsw.base.v1` | yes | `base.js:399-408,420-457`; boot restore `game.js:4844-4863` |
| Gate/site archives | yes (in memory always; storage best-effort) | `game.js:4138-4173` |
| Wallet `rsw.inventory.v1` | yes | `game.js:4009-4025`; no run-end path resets it |
| Haul | **no** | `loot.reset()` `game.js:5426` (converted kinds already copied to wallet live) |
| Day / objectives / needs | **no** | day in-memory `game.js:4336`; objectives reset `:5429`; needs reset `:5376-5379` |

### H3 — HIGH · Death path = timer path (no raid, no penalty, same screen)
- Lines: timer→raid+finish `game.js:5610-5618`; health→finish only
  `game.js:5626`; shared `finishSurvival` `game.js:5554-5572`.
- Scenario: player dies at health 0 mid-afternoon — no raid resolves, no
  steal, result still reads "Day 1 ends / banked N weight", and live
  conversions already banked to the wallet. Design death texts
  (`SURVIVAL_DESIGN.md` raid/death sections; conflict noted in
  `SURVIVAL_PHASE_E_SPEC.md §6.4`) have no code twin.
- Reconcile (**shell**, E3 per spec §3.2): split `finishRun(reason)`,
  distinct death banner + wallet/haul consequences.

## 2. Objectives vs base

Objectives today are pure position steps (`objectives.js:26-33` whitelist;
chain sign→strip→hall at `game.js:6144-6152`), ticked only in survival
(`game.js:5867`), reset at survival start (`:5429`). **No step references
built pieces, sites, or repairs** — `normalize()` would drop any such field
(`objectives.js:26-33`).

### L7 — LOW · Two "home" anchors 14 m apart: Town Hall step vs survey site
- Lines: hall step (2318,−2568, r24) `game.js:6150-6152`; survey-downtown-edge
  site centre (2306,−2572) `data/game/base_sites.json`; claim flow
  `game.js:4544-4547` (walk-to-claim) + palette cycle button `:4561-4572`.
- Scenario: E2's proposed "claim the site" step would land inside the
  existing hall radius, completing two steps at one spot; flavour text says
  Town Hall while the buildable site is the adjacent survey polygon.
- Reconcile (**either/design**): pick one anchor per site; when adding
  build predicates, key the claim step to the site polygon, not the hall point.

### L6 — LOW · Win check hardcoded to 3 steps
- Lines: `stops >= 3` `game.js:5559` vs unused `objectives.progress()`
  `objectives.js:101-104`.
- Scenario: E2 adds steps (build fence etc.) → finish screen still wins at
  stepIndex 3 mid-chain.
- Reconcile (**shell**): `progress() >= 1` (already spec'd, E-spec §3.4).

Cross-mode cheating answer: objectives cannot complete in free skate (tick
guarded by `state.survival`, `game.js:5864-5867`), and no built-piece
predicate exists to cheat yet — but free-skate pre-building (M7) means a
future `built:fence>=2` step (E-spec §3.4) would complete on Day 1 from
free-skate work unless predicates also require in-survival placement.

## 3. Day/night vs raid-to-be (E1 already landed shell-side)

Current machinery: `daynight.js` is visual-only (`setProgress`/`getPhase`,
no callbacks, `:8-11,127-167`); game drives progress from the survival
clock (`game.js:5868-5869`), telegraphs at p≥0.5/0.75 (`:4493-4519`), raid
auto-resolves once at timer 0 (`:5613-5615`, `raidAutoResolved` reset
`:5436`). Damage/steal are D6 save-gated round-trips
(`game.js:4357-4435`) — the base module still has **no** `applyDamage` API
(spec §2.6 proposed one; shell shipped its own, `game.js:4412-4417`).

### H4 — HIGH · Day counter inert → raid unreachable in organic play
- Lines: `survivalDay` var `game.js:4336`; probe bridge `:4827-4831`;
  `raidDayNow()` `:4344-4346`; `isRaidNight()` day≥4 `:4348-4350`; HUD day
  set from it `:5442`. No increment site exists (grep).
- Scenario: every reload restarts at Day 1; telegraphs, damage, steal, and
  dawn report only ever fire via `__rsw.forceRaidNight` probes.
- Reconcile (**shell**, E3): persist `rsw.survival.v1` {day,...} per
  E-spec §3.1; increment on timer-end/death only.

### L1 — LOW · `resolveRaidNight` has no internal once-guard
- Lines: resolver `game.js:4441-4490` (no guard inside); auto path guards
  at `:5613-5614`; probe wrapper sets the flag `:4824`, but direct
  `__rsw.resolveRaidNight()` (`:4823`) bypasses it.
- Scenario: double probe/console call = double damage + double steal.
- Reconcile (**shell**): guard inside the resolver (or accept probe-only).

### L2 — LOW · Dusk objective hold never clears mid-day
- Lines: `raidObjectiveHold` set `:4499,4516`, consumed `:5120`, cleared
  only at next start `:5439`.
- Scenario: after Golden, HUD objective is frozen on the telegraph text
  even if the player repairs/closes the gate and wants the step text back.
- Reconcile (**shell**): clear hold on successful repair/gate-close, or
  expire at nightfall resolve.

### L4 — LOW · Two sun drivers on the same lights (latent fight)
- Lines: `applyTimeOfDay` writes sun/hemi/fog/sky/exposure
  `game.js:4866-4885`; `daynight.js:93-125` writes the same objects
  (shared refs captured at `game.js:6129`).
- Scenario: today mode-gating prevents a same-frame fight (T blocked in
  survival `:3764`; daynight ticks only in survival `:5869-5871`;
  `stopSurvivalMode` force-Noon `:5472`), but any future free-skate
  day-cycle call would double-drive the lights.
- Reconcile (**either**): pick one driver per mode explicitly; daynight
  module constructor write (`daynight.js:158`) also stomps a pre-chosen TOD.

### L5 — LOW · Heat system exists only in design text
- Lines: design heat→raid size, decay 5/day (`SURVIVAL_DESIGN.md:316,320,334-335`);
  code: no heat state (grep `heat` in `game.js` hits only the `:4276`
  comment); raid strength constant `RAID_S = 3` (`game.js:4342`).
- Scenario: loud scavenging has no night consequence; E2's heat-scaled
  repair sink is unstarted, so the only sink is fixed-rate raid repair.
- Reconcile (**shell/design**, E2): implement heat per E-spec §5/E-D4 or
  amend the design to drop it. Decay note: piece hp has no decay either
  (raid-only damage, `game.js:4274-4281` comment) — consistent with the
  design's "weather damage out of scope" as recorded in E-spec §4.

## 4. HUD conflicts

### H2 — HIGH · Base messages invisible in survival (toast CSS-hidden)
- Lines: base→`toast()` `game.js:4809-4812`; `body.survival-mode #toast`
  hidden `index.html:107`; module contract `BASE_MODULE_API.md:6-7`
  ("must display every onMessage"); raid path correctly uses
  `survival.hud.toast` `game.js:4488`.
- Scenario: at-site in survival, tap place on a slope → nothing on screen;
  storage failure → no "not charged" explanation; repair errors silent.
- Reconcile (**shell**): route `base.onMessage` to `survival.hud.toast`
  when `state.survival`, else `toast()` (mirror `:4488`).

### M5 — MEDIUM · Survival needs panel sits on the build palette
- Lines: needs panel bottom-left `survival_hud.js:95-99` (bottom 108px,
  width 196px, root z 7 `:35`, pointer-events none `:36`); palette
  bottom-left `game.js:4584-4587` (bottom 104px, width 216px, z 7).
- Scenario: survival + build mode (the E1 repair window): the needs panel
  paints over the palette's top rows (later DOM wins at equal z); buttons
  stay clickable through the none-pointer root but are visually covered.
- Reconcile (**shell**): `body.build-mode` shifts/hides the needs panel,
  or raise palette z-index above 7.

### M6 — MEDIUM · Wood haul invisible in survival HUD
- Lines: HUD haul keys scrap/food/water/meds/fuel/parts
  `survival_hud.js:270-271`; scavenge emits wood `scavenge.js:41,184`;
  `setHaul(loot.inventory())` `game.js:5118` (wood silently dropped).
- Scenario: player searches a crate, wood +2 converts to wallet unseen;
  the only wood readout is inside the build palette (`game.js:4675`),
  unreachable mid-ride.
- Reconcile (**shell**): add a WOOD cell (grid is 3×2 — would drop a dead
  key per M2) or show wallet wood/cloth/metal in the haul panel.

### M9 — MEDIUM · Scavenge channel ticks while building
- Lines: survival tick has no buildMode guard `game.js:5864-5872`
  (`loot.update(dt, player, input.use)` `:5865`); `zeroInput()` on enter
  (`:4730`) only clears flags at that instant — a held E keydown after
  entering re-sets `input.use`.
- Scenario: a loot node within 2.5 m of the at-site build spot (route ends
  at the strip, `game.js:6130-6136`) completes its 1.2 s search
  (`scavenge.js:345-352`) and sync-grants wallet resources mid-build,
  behind the palette.
- Reconcile (**shell**): skip `loot.update`/objectives tick while
  `buildMode`, or zero `input.use` per frame in build mode.

Visibility rules otherwise clean: survival HUD shows only in survival
(`game.js:5441,5468,5555`), build button follows
`!timed || survivalBuildHere()` (`:4752-4767`), photo/compare refuse while
building (`:2616`, `:4900`), pads hidden by `body.build-mode` (`:4576`).

## 5. Save-key audit (`web/*.js`, grep `rsw.` + `localStorage`)

| Key | Writer(s) | Reader(s) | Guarded? | Verdict |
|---|---|---|---|---|
| `rsw.best` | `game.js:115` | `game.js:106` | yes both (`:104-119`) | clean |
| `rsw.rider` | `game.js:925` | `game.js:920` | yes (`:918-926`) | clean |
| `rsw.challenges` | `game.js:1261` | `game.js:1256` | yes (`:1254-1262`) | clean |
| `rsw.inventory.v1` | `game.js:4010` | `game.js:4015` | yes, but see M10 | version-overwrite risk |
| `rsw.base.v1` | `base.js:402` (via `save()`) | `base.js:425`; boot peek `game.js:4851` | yes | clean; strict version refuse (`base.js:436-442`) |
| `rsw.base.sites.v1` | `game.js:4163` | `game.js:4157` | yes (swallowed) | silent-fail → M8 |
| `rsw.base.gates.v1` | `game.js:4139` | `game.js:4144` | yes | unversioned, shape-tolerant, prunes stale keys (`:4204-4210`) |
| `rsw.survival.v1` | — | — | — | **does not exist yet** (E3-planned; day is probe-bridge only, H4) |
| `rsw.save.v1` (design) | — | — | — | design-only (`SURVIVAL_DESIGN.md`); no code |

No key collisions: each key has exactly one writer family; `rsw.base.v1`
is written only by the module (`base.js:399-408`) and read-only peeked by
the shell boot (`game.js:4851`). All reads are try/catch-wrapped, so
Safari private mode degrades to in-memory play everywhere (sets throw →
caught; gets return null). Unversioned keys are tolerant by construction.

### M10 — MEDIUM · Inventory version mismatch silently overwrites wallet
- Lines: `loadInventory` `game.js:4013-4025` — version ≠ 1 falls through to
  `saveInventory()` with the starting kit, overwriting the stored blob.
- Scenario: a future wallet v2 (or corrupt JSON that parses) boots as
  10/6/2 and destroys the saved wallet on first save — unlike base.js's
  refuse-and-keep pattern (`base.js:436-439`).
- Reconcile (**shell**): on parseable-but-wrong-version, keep stored value
  untouched (or migrate) instead of overwriting; mirror base.js refusal.

### M8 — MEDIUM · Site switch loses old layout if archive save fails
- Lines: `saveSiteArchives` swallows errors `game.js:4162-4164`;
  `switchSite` archives then `selectSite` clears pieces
  (`game.js:4531,4548-4554`; `base.js:641-651` clears without saving);
  empty payload then `base.save()` writes the new site's empty layout to
  `rsw.base.v1`.
- Scenario: private mode/quota → archive write fails silently → switch
  site → old site's layout exists only until reload, then gone.
- Reconcile (**shell**): check archive-save result before `selectSite`;
  abort switch with the existing "still loading" toast pattern on failure.

### L3 — LOW · Rotating a gate silently resets its open state
- Lines: gate key includes rot `game.js:4137`; prune-on-rebuild
  `game.js:4204-4210`; rotate path `game.js:4268-4273`.
- Scenario: open gate + rotate → key changes → new key defaults closed,
  old key pruned; player finds the gate shut with no message.
- Reconcile (**shell**): carry open state across rotation in
  `baseRotateSelected` when the piece is a gate.

### L8 — LOW · Dead persistence code + probe-only cheat surface
- Lines: `scavenge.serialize/load` `scavenge.js:371-393` never called by
  `game.js` (only `loot.reset()` `:5426`); `window.__rsw` exposes
  `grantResources`, `applyDamage`, `resolveRaidNight`, `setSurvivalDay`,
  `forceRaidNight` (`game.js:4822-4835`).
- Scenario: haul persistence was designed but unwired (enabler for H1);
  any console user can grant/damage/set day — acceptable for the
  established headless-probe pattern, but these bypass every guard above.
- Reconcile (**either**): wire or delete scavenge persistence with the H1
  fix; gate probe cheats behind the same `?probe` convention if the boss
  wants shipped builds clean.

## Verified-clean seams (no action)

- **Module isolation:** `base.js` owns no DOM/inventory/storage-key
  knowledge beyond its own key (`base.js:17,399-408`); caller-funded
  `sampleGround`/`getPlayerPos` (`game.js:4805-4807` grid-only adapter).
- **Deduct/refund on return values**, not messages, with storage-failure
  counters gating charge/refund/repair/raid (`game.js:4031-4036,4076-4086,
  4094-4097,4302-4310,4392-4399`) — no charge-for-unsaved-piece paths
  (modulo M4's in-session free piece).
- **Collider tail rebuild by array identity** (`game.js:4177-4213`):
  survives `town.buildings` replacement, never duplicates; rubble and
  open gates correctly skipped (`:4195-4196`); gate state keyed by
  type|cell|rot, stable across index shifts (`:4137,4204-4210`).
- **Site boot re-select** before `load()` (`game.js:4847-4859`) and
  archive-before-switch ordering (`:4531`) — correct except M8's
  silent-save-failure case.
- **Instancing** is map-only and opt-in (`?inst=1`, `game.js:2206-2217`);
  base/scavenge/entrance groups live outside `map` and are never
  collapsed; `restoreInstancing` unused but harmless.
- **Entrance colliders** ride `extraColliders` (`game.js:6170`), separate
  from the base tail; no spatial overlap with any `base_sites.json` site.
- **Raid auto-resolve once-guard + D6 revert-all** (`game.js:5613-5615`,
  `4367-4400`); steal capped at held stock and save-verified
  (`:4421-4435`); damage never resurrects on reload (hp clamp 0,
  `base.js:414-417`).
- **Day/night single-driver in survival:** progress derives from
  `state.time` (`game.js:5868`), rotation of drivers is mode-gated (L4 is
  latent only); telegraphs reset per start (`:5436-5439`).
- **Build-mode pointer precedence + guards:** pads zeroed/hidden
  (`game.js:4576,4730`), photo/compare refuse while building
  (`:2616,4900`), pause/run-end/quit all exit build first
  (`:5476,5524,5503`).
- **Private-mode degradation:** every storage access in `web/` is
  try/catch-wrapped (§5 table); failures surface via toasts/notes except
  the H2 survival-toast hole.

# SWARM3 20261214 — Vehicle + rider progression

Sources read 2026-12-14 via junction (game HEAD `9a35bbd`): `web/game.js`
(vehicles `:196-223`, riders `:922-943`, pause rider/challenge/emote builders
`:1204-1460`, T6 gate `:3875-3928`, best/challenge/photo stores `:120-144`,
`:1252-1407`), `index.html` pause panel `:166-204`,
`docs/OBJECTIVES_DAYGATING_SPEC.md`, `docs/PHOTO_CHALLENGE_SPEC.md`,
`docs/SURVIVAL_PACING_AUDIT.md`. Cloud/light only; no code changed.
**Code governs; the brief's "paint" is not in code** (§Verdict).

## Verdict

**FAIL as a progression/reward system; PASS as a survival pacing gate.**
Survival day-gating (`SURVIVAL_VEH_UNLOCK_DAY`, `game.js:3884-3890`) is a
difficulty ramp, not an earnable reward: timed/free are never locked
(`survivalVehBlock` returns null outside survival, `:3899`), so the fastest
vehicle is available in the first minute of Free skate and Survival unlocks
grant zero exclusivity. Is survival gating enough reward? **No** — it is
the *price* of the Day-2/5 clock shrink (240 s → 210 s → 120 s,
`:98-105`), and the Day-7/8 gates (pickup/SUV) pay no band change at all.
What do free/timed players earn? Only three lifetime banks — best score,
per-challenge bests, photo-tour stamps + the ★ flag (§Map). There is no
cosmetics currency, no sink, and no vehicle paint in the shipped pause
(vehicle rows + rider row + emote row only, `index.html:172-196`); the
brief's "customization/paint" is preference-swapping, not progression.

## Glossary (6)

- **Day gate:** survival-only refusal until the persisted store day (`rsw.survival.v1`) reaches a vehicle's unlock day.
- **Category:** one of 5 functional rigs (skate/bike/car/pickup/suv); the other 7 vehicles are same-stat variants.
- **Session score:** run-local points (`award`, `game.js:5388`); resets every run, spendable on nothing.
- **Lifetime bank:** a persisted max/stamp store (`rsw.best`, `rsw.challenges`, `rsw.photo.v1`) — grows, never spends.
- **Cosmetic unlock:** a persisted flag that makes an existing cosmetic selectable; today only the ★ marker exists.
- **Sink:** a destination that permanently removes earned currency; this system has none.

## Unlock-vs-earn map per mode

Survival cumulative clock = flawless full days only (death = same-day
re-enter, no advance, `game.js:6060-6066`): bike 240 s, car-family 870 s
(14.5 min), pickup 1110 s (18.5 min), SUV 1230 s (20.5 min).

| Asset | Survival | Timed (2:00) | Free skate | Persisted earn |
|---|---|---|---|---|
| Skate / Longboard (D1) | always | open | open | — (longboard = skate stats verbatim, `:217`) |
| Bike / E-Bike (D2) | D2, or D1 on completed objective chain (`or-complete`, `:3897,3903-3906`; chain banked in `objIndex`) | open | open | day advance only |
| Sedan / Police / Taxi / ATV (D5) | D5 (day-only) | open | open | day advance only |
| Pickup / Farm (D7) | D7 | open | open | day advance only |
| SUV / Trail (D8) | D8 | open | open | day advance only |
| Riders A–E (Slate…Summer, `:924-930`) | open | open | open | choice only (`rsw.rider`, `:936`); button disabled only if GLB failed (`:1210`) |
| Emotes Wave/Point/Victory (`index.html:193-195`) | open | open | open | — (Victory also auto-fires on challenge completion, `:1360`) |
| Vehicle paint | **does not exist** | **does not exist** | **does not exist** | — (`Paint` class `:2449` builds world geometry, not player cars) |
| Challenges ×9 (`:1256-1266`) | score suppressed in survival HUD paths | 250–500 bonus ×combo, once/run each | same, no clock pressure | `rsw.challenges` lifetime best per id |
| Photo Tour (10 stations, 25 m) | never stamps (`:1309`) | stamps bank; 500/run if 10/10 in one timed run | stamps bank; 10/10 in one run feasible | `rsw.photo.v1`: visited, tourRuns, `cosmeticUnlocked` ★ (`:1285,1316`) |
| Best score | excluded (`:138`) | `rsw.best` if beaten | **same `rsw.best` store — untimed runs inflate the timed record** | max-only |

Functional spread inside the "12": police/taxi copy sedan params verbatim,
farm = pickup, trail = SUV (`:207-215`); only ebike (12 vs 11 m/s) and ATV
(18 m/s, car-category turn) differ at all. Unlocking Police+Taxi+ATV on
Day 5 is one reward presented as three.

## Top 5 gaps

1. **All-open modes erase the survival reward.** Free/timed players get
   every vehicle, rider, and emote in minute one (`:3883,3899`); survival
   players "earn" what others never had to. A gate only motivates if the
   gated thing is scarce somewhere the player cares about.
2. **7 of 12 unlocks are reskins.** Variants copy base stats verbatim
   (`:207-215`), so the D5/D7/D8 ceremonies mostly unlock a paint job the
   game doesn't otherwise sell — reward dilution at exactly the late-game
   moments that should feel biggest. SUV (maxV 20) is *slower* than the
   sedan (22) it "unlocks" after.
3. **Riders/emotes are preference, not progression.** Any rider swaps in
   place at any time (`swapRiderVariant` checks only template load,
   `:1173`); all three emotes sit in pause for free. Persisted `rsw.rider`
   stores a choice, not an achievement — nothing to earn, max out, or show off.
4. **Faucet with no sink (and a conflated faucet).** Challenge bonuses pay
   session score (250–500 ×combo, `:1356,5388`), which resets and buys
   nothing; lifetime banks only ever grow. Worse, free skate writes the
   same `rsw.best` as the 2:00 timed run (`:137-144` has no timed check),
   so the one prestige number is farmable untimed forever.
5. **Day gates pay attendance, not mastery — and misalign late.** Day
   advances on dawn regardless of haul
   (`finishSurvival` sets day+1 unconditionally, `:6063-6066`), so
   wait-out-the-clock is a legal degenerate path to every gate; meanwhile
   pickup D7/SUV D8 arrive inside the same 120 s band as the D5 car — no
   new capability, no new time, nothing to celebrate.

## Recommended slices (owner picks; S first)

- **S — make the ★ spendable-visible + de-conflate best (1 slice).**
  (a) Lifetime 10/10 photo completion (`cosmeticUnlocked`, already earned
  at `:1316`) unlocks one visible paint — "Photo Tourist" gold trim applied
  to all vehicles from pause; A–E riders stay free (no retraction of a free
  cosmetic). (b) Split `rsw.best` into timed/free keys so the timed record
  is prestige again. (c) Persist vehicle choice (`rsw.veh`, mirror of
  `rsw.rider`) so the pause swap survives reload — survival gate still
  falls back to skate when locked (`:5911`). No new currency, no new sink
  question: one binary unlock, earned once.
- **M — cosmetics currency "★ Stamps" (the real earn loop).** Faucets from
  *existing* first-time events only (no repeat-farm): photo station first
  lifetime stamp = 1★ (10 total), challenge first lifetime completion =
  1★ (9), survival day-gate = bike 2★ / car 3★ / pickup 2★ / SUV 3★ (10).
  Premium paint set (8 swatches) priced 3★ common / 8★ hero (the S-slice
  gold trim free via ★ flag); rider trims 5★. Lifetime earnable ≈29★ buys
  the full catalog — then the faucet stops, which is fine *only if* the
  catalog is declared finite. **Sink honesty:** a finite catalog is not a
  recurring sink; post-cap players earn nothing. If a perpetual sink is
  wanted, name it (seasonal swatch drops / weekly challenge restock) before
  shipping M — do not approve M without that answer.
- **L — mastery ranks per category (cross-mode prestige).** Per-category
  mastery (distance + trick/challenge completions while in that category)
  ranks 1–5, unlocks paint tiers + emote finishers; free/timed/survival all
  feed the same `rsw.profile.v1` (migrating `rsw.best`/`rsw.rider`/
  `rsw.challenges`/`rsw.photo.v1`). This reframes day gates as onboarding
  pacing (keep them) and mastery as the actual reward — solving gap 1
  without locking free players out of content they already have.

## Proof bar

- Gate matrix headless: days 1/2/4/5/6/7/8 × 12 vehicles — survival
  refusal copy + button dim (`aria-disabled`) at each boundary, incl.
  bike D1 accepted only with `objIndex` complete; free + timed accept all
  12 at any "day". Death same-day re-enter and quit-replay-day never
  advance or regress the active vehicle.
- Rider/emote proof: A–E swap only gated by GLB load failure; emote guards
  (no manual/grind/air/bail, `:1420`) unchanged; reload preserves rider
  (and, post-S, vehicle + ★ paint).
- Earn proof: timed vs free best written to separate keys (post-S);
  photo stamps bank in timed/free, zero in survival, reload-safe
  (`rsw.photo.v1`); challenge bonus pays once per run, best persists.
- Degenerate check: idle-to-dawn survival run reaches D2 — if shipped as
  legal, document it as the designed floor; if not, gate day advance on
  haul/objective progress and re-prove.
- Phone 390×844: pause vehicle/rider/emote/paint rows ≥44 px targets,
  all-open and survival-dimmed states legible; zero console errors.

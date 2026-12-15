# SWARM3 2026-12-14 — Raid direction / threat indicator (bearing to the threatened base)

> Cloud/light design audit only: no browser, device, or code edits. Source read
> via junction `midnight-manor/rogersville-world/` at HEAD `80d325f` + uncommitted
> boss batch1 (sun/drag/fps/inventory/overlays) — all raid symbols below
> re-verified by grep/read at current lines. Targeted reads: raid state,
> telegraphs, resolver (`web/game.js:4694-4944,5543-5562,6425-6472`),
> `web/survival_hud.js`, `web/base.js` piece/site coords, `index.html` survival
> CSS. Siblings: `SWARM3_20261214_blips.md` (raid has no actors to plot),
> `SWARM3_20261214_raidflow.md` (telegraph numbers untranslated, no forecast,
> stale hold), `SWARM3_20261214_compass.md` (strip designed, **not yet built**).

## Verdict: FEASIBLE WITHOUT INVENTING ACTORS — but the bearing points home, not at raiders

Everything needed already exists in state: cadence + strength are pure
functions of day (`raidStrength` `web/game.js:4716-4719`, `isRaidNight`
`:4724-4727`), the damage allocation is deterministic and replayable read-only
(`:4864-4894`), pieces have world coords via `base.footprint()` cx/cy
(`web/base.js:345-357`), and the objective line already re-asserts raid text
every 200 ms (`web/game.js:5559`). So threat translation, next-raid countdown,
and a bearing token are **text/presentation over existing state — S slice, no
new save fields, no new actors**.

Two honest limits shape the whole design:

1. **There is no raider position, origin, or approach direction to draw**
   ("no raider actors in E1", `web/game.js:4696`). The only real bearing is
   *player → the base piece the resolver will hit* (or did hit). The marker
   must be labelled "your gate/base that way", never "raiders coming from NE" —
   that copy would invent an enemy axis the simulation does not have.
2. **No compass strip exists yet, and survival hides the current heading
   cues** (`#spot-hint`, `#minimap` display:none, `index.html:110-113`). So
   the compass-edge marker is conditional on the compass lane shipping; the
   S slice ships the same bearing as an 8-wind + distance token in the
   existing objective line, which already owns raid text all night.

## Glossary (6)

- **Threatened asset (anchor)** — world point of the primary piece the raid
  allocation hits first: closed intact gate, else first intact fence, else
  first forecast interior piece (`web/game.js:4868-4894`, list order, not
  nearest). The bearing target; frozen at each telegraph.
- **Forecast** — a read-only replay of the allocation against live pieces
  (gate state, hp, perimeter count) yielding predicted `-hp`, hp-after, and
  repair-cost total. Valid only until the player edits the base.
- **S** — `raidStrength(day) = min(7, 3+floor((day-4)/2))` (`:4718`). On
  actual raid nights (4, 7, 10, 13…) S is only **3, 4, 6, 7** — S=5 never
  lands on a raid night.
- **Cycle countdown** — seconds of *day-cycle* time to resolution at p=0.8
  (`(0.8-p)·dayLengthFor(day)`), not wall time: build mode freezes the cycle
  (`:6430`), so it pauses while building.
- **Breach anchor (post-raid)** — footprint of `report.damaged[0]` (first
  applied entry = primary branch piece, order preserved `:4762-4782`).
  Re-derivable after reload from the persisted report (`:4907-4909`).
- **At-base suppression** — bearing blanked when the player is inside the
  site polygon or <20 m from the anchor; `atan2` to your own feet is noise.

## Current telegraph-state audit (verified at current lines)

| State / surface | Where | What exists | Gap for an indicator |
|---|---|---|---|
| Day + day length | `raidDayNow` `:4720-4723`; `dayLengthFor` `:101-105` (240/210/120 s) | Pure functions; day01 = cycle/len `:5549,6464` | Nothing counts down to next raid (`isRaidNight` never queried for display) |
| Cadence | `isRaidNight` `:4724-4727`: day ≥4, `(d-4)%3===0`, plus `forceRaidNight` probe | Next-raid day is trivial arithmetic | Probe override must be special-cased or tests screenshot as "Day 4" |
| Strength S | `raidStrength` `:4716-4719`; scaled dmg `raidScaled` `:4733` = round(amt·S/3) | S table exists in code only | Telegraph prints raw `S` and `30·S` (`:4922`) — units that never reappear |
| Golden telegraph | `raidTelegraphTick` `:4917-4925` at p≥0.5 | `"Tonight: S raiders, strength 30S. Repair or run."` + objective hold | No forecast hp, no repair total, no bearing, no time-to-hit |
| Dusk telegraph | `:4927-4942` at p≥0.75 | Damaged perimeter hp list, or gate open/closed status | List-only; decision window p0.75→0.8 = 10.5 s on Day 4 (210 s day, `:102-104`); no anchor |
| Objective hold | `raidObjectiveHold` `:4709`, set `:4924,4941`, re-asserted `:5559`, cleared at dawn `:6447` | Persistent raid slot in HUD — a ready-made home for bearing+threat text | Never updated at resolution (raidflow gap 1); text is frozen at telegraph time |
| Banner channel | `raidBannerEl` `:4739-4746` (top 210 px), `raidSay` `:4748-4754` (+ duplicate `toast()`) | Dedicated raid channel, 4.5 s telegraphs | Expires; after that only the stale hold remains |
| Resolver allocation | `resolveRaidNight` `:4864-4894`: closed gate absorbs 45·S/3 + fence chip 10·S/3; else first fence breach 30·S/3 (overflow→stash `:4882,4887`) + interior × `max(0,1-0.25·intactPerim)` | Fully deterministic from `base.listPieces()` (`:4866`) — replayable as forecast | `firstOf` = list order (`:4868`), **not** nearest piece and not an approach side |
| Report | lines built `:4900-4906`, persisted `:4907-4909`; applied entries `{index,type,label,amount,hp,maxHp,destroyed}` `:4782` | Post-raid anchor + outcome re-derivable from `damaged[0]` after reload | Anchor coords not stored — must re-derive via `base.footprint` (`web/base.js:350-352`) from index+cell |
| Resolution / flags | p≥0.8 `:6467-6470`; flags `:4706-4709`, reset at dawn `:6444-6447` and on (re)entry `:5924-5927` | Single resolution point; re-entry restores `raidAutoResolved` from stored report day (`:5924`) | Anchor snapshot must hook resolution + death path (p≥0.75 death resolves, raidflow) + re-entry re-derivation |
| Piece coords | `listPieces()` `{...p, cell, index}` (`web/base.js:673`); `footprint()` returns `cx,cy` centre (`:351-352`); site polygon `getSite()` `:654` | Bearing/distance/inside-polygon all computable today | No code currently reads piece world positions for HUD purposes |
| Heading math | spot arrow rel-bearing `atan2(dx,dy)-player.h` (`web/game.js:5528`); absolute bearing = same atan2 un-normalised | Proven sign convention to reuse for cardinal token | Compass lane owns the strip; raid marker must inherit its centre choice (travel vs view azimuth) or it mirrors |

**"Nearest threatened site" — answered: only one site is ever threatened.**
The resolver reads the *active* site's pieces only (`:4866`); other sites are
archived layouts (`switchSite` `:4952+`) that cannot be damaged tonight.
Computing nearest-across-sites would fabricate threat. Spec therefore uses
the active site's forecast primary piece; multi-site threat is L-only, gated
on the resolver ever targeting non-active sites.

**S translation table (raid nights only; gate hp 120 per `:4714` comment):**

| Day | S | Word | Closed-gate forecast | Open/no-gate breach |
|---|---|---|---|---|
| 4 | 3 | Expected raid | gate −45 → 75/120, fence −10 | fence −30 |
| 7 | 4 | Heavy raid | gate −60 → 60/120, fence −13 | fence −40 |
| 10 | 6 | Severe raid | gate −90 → 30/120, fence −20 | fence −60 |
| 13+ | 7 | Severe raid | gate −105 → 15/120, fence −23 | fence −70 |

Damage is `round(amount·S/3)` (`:4733`); hp-after must be computed from
*current* hp (a half-repaired gate can fall at any S) — the word follows S,
the numbers follow the forecast.

## Indicator spec

### S — text token in existing HUD (ships without compass; recommended first)

No new panel, no new row, no save change. Two insertions:

1. **Clock panel day line (countdown, all day).** `setDay` text gains a
   suffix (`web/survival_hud.js:346`): non-raid day → `DAY 5 · RAID D7`;
   raid day unresolved → `DAY 4 · RAID TONIGHT`; raid day resolved →
   `DAY 4 · RAID D7`. Next day = smallest d ≥ max(4, today(+1 if resolved))
   with `(d-4)%3===0`; if `forceRaidNight` is set, suffix reads
   `RAID TONIGHT (test)` — never passes a probe off as earned.
2. **Objective hold text (Golden → dawn)** becomes a two-line, ≤~95-char
   string (objective is 78vw ≈ 304 px, 11.5 px, 2-line clamp at 390 px,
   `web/survival_hud.js:94,166`):
   - Pre-raid: `Base NE · 84 m — Heavy raid tonight` /
     `Gate −60 → 60/120 · repair 4 wood · hits in 1:24`
   - Post-raid (flip at resolution, fixing raidflow gap 1 in passing):
     `Raid hit your gate — NE · 84 m` / `Gate −60 · repair now`
   - Priority order inside the clamp: bearing token > threat word >
     hp-after > repair cost > countdown. Cardinal = 8-wind of absolute
     bearing `atan2(anchor−player)`; distance = straight-line metres
     (same caveat as spot arrow — bearing, not route).
   - **Suppression:** no base pieces / empty forecast → no bearing token
     ("No base to raid — tonight is quiet"); <20 m or inside site polygon
     → `At base —` prefix, no cardinal (degenerate atan2).
   - Anchor frozen at Golden, **recomputed at Dusk** (gate may have been
     opened/repaired between), frozen again at resolution from
     `damaged[0]`. Never recomputed per frame — avoids jitter and
     forecast/resolution mismatch. Bearing distance/cardinal refresh at
     the existing 5 Hz `updateSurvivalHud` cadence (`:5546`) from the
     frozen anchor coords (a few stored numbers, no save field).
   - Countdown = cycle-seconds to p=0.8 formatted `M:SS`
     (`dayClockText(0.8)` = 21:36 currently — compute, don't hardcode).
     Labelled by context ("hits in…"), implicitly cycle-time; see Risk 1.

Forecast implementation note: replay `:4869-4894` read-only (same
`firstOf`, closed-gate check, perimeter factor, spill) but return entries
instead of applying. Repair total = sum of `repairCostOf(type)` over
forecast pieces (same helper the report uses, `:4903`).

### M — compass-edge marker (only on the compass lane's strip)

- Glyph: filled diamond in raid-banner red-orange (`#e08a5a` family,
  `:4743`) at the anchor's **absolute** bearing; `84 m` in 8 px under it
  only when |rel| ≤ 55° (compass spec's label rule). Edge-clamped with
  outward chevron beyond the strip window — behind-you must never blank.
- Priority: below the objective/base diamond, above cardinals and photo
  marker (suppressed in survival anyway). Colour+shape, never colour alone.
- Centre azimuth **inherits the strip's choice** (travel heading in compass
  S, view azimuth in compass M) — the raid marker is just another absolute
  bearing; computing it against `player.h` onto a view-centred strip would
  mirror it while orbited.
- Gates: survival only (telegraph gate `:4918`), hidden in photo/title/
  pause/build overlays per compass mode table; suppressed <20 m / no anchor
  exactly as S. Post-resolution the same glyph turns hollow (outline only)
  = "already hit here" vs filled = "will hit here".
- Never a second strip: if compass hasn't shipped, M does not build one —
  S token remains the bearing.

### During-night spatial link (the gap raidflow named)

After p=0.8 the base is inert and invisible from across town. The M marker
(filled→hollow flip) plus S's post-raid objective line are the link: player
scavenging in town sees "Raid hit your gate — SW · 140 m" persistently
(until dawn clears hold `:6447`), and the compass diamond gives the ride-home
axis. No new actors, no map unhide required (minimap stays hidden in
survival, `index.html:112` — this design deliberately does not reopen the
blips lane's survival-minimap question).

### 390 px real-estate budget

| Slot | Current | Raid indicator cost |
|---|---|---|
| Clock panel (`survival_hud.js:49-53,161`) | top-left, ≥92 px wide, ends ~y82 | +~38 px text on day line (`· RAID D7`) — panel widens toward centre; haul panel (~117 px) still leaves a gap at 390 px. No new row, no height change |
| Objective (`:86-94,166`) | top 92 px, 78vw, 2-line clamp | Reuses the slot raid text already occupies all night — **zero new vertical space**; the win is better text, not more text |
| `#toast` survival (`index.html:114`) | top 172 px | Unchanged; banner duplicates already collide here (raidflow) — indicator must not add a third channel |
| Raid banner (`web/game.js:4742`) | top 210 px, `min(92vw,560px)` | Unchanged in S; M marker is on the strip, not the banner |
| Compass strip (future, compass doc) | planned top 88 px survival, objective shifts +26 px | Raid marker rides inside it; its crowding proof (compass step 8) must include a raid-hold capture |

Explicitly **not** proposed: a persistent raid panel, a minimap raid dot
(minimap hidden in survival; piece has no meaningful 150 px/700 m position),
or any screen-edge arrow outside the compass strip (would duplicate the
lane and fight `#spot-hint`'s hidden-in-survival slot).

## Top risks

1. **Forecast drift + cycle-time honesty.** Forecast is only true if the
   base is untouched after Dusk; repairs/gate toggles invalidate it (hence
   freeze-at-telegraph + "if gate stays closed" arithmetic from current hp).
   Countdown pauses in build mode (`:6430`) — a wall-clock promise would lie;
   cycle-seconds are the honest unit, but the player may still read `1:24`
   as real time. Mitigation: none in S beyond wording; M could show clock
   time (`hits 21:36`) instead of a duration.
2. **Bearing-to-base misread as enemy direction.** The anchor is *your*
   piece; `firstOf` order (`:4868`) is arbitrary (build order), so the
   cardinal can point at a back fence that has nothing to do with approach.
   Copy must say "base/gate", and the glyph must never use raider/sword
   iconography implying an origin. This is the design's main truthfulness risk.
3. **Probe contamination.** `forceRaidNight` (`:4726,5249`) and
   `__rsw.runRaidNow()` (`:5243`) make any day a raid night; countdown and
   "Day 4" language must label forced state or QA screenshots will be
   misread as progression. Also Golden/Dusk flags reset on re-entry
   (`:5925-5926`) while `raidAutoResolved` persists (`:5924`) — post-raid
   anchor re-derivation must key off the stored report, not the flags.
4. **Forecast/resolver divergence.** A hand-copied replay will drift from
   `:4869-4894` (factor floor, fence→stash spill only when fence dies
   (`:4882`), steal eligibility). Wrong forecast is worse than none.
   S accepts a duplicated replay **only** with the equality probe below;
   M extracts one shared planner used by both paths.
5. **Compass dependency + mirror flip.** M is blocked on the compass lane;
   its centre-azimuth choice and the atan2 sign conventions (compass doc
   Risk 2) apply unchanged. Shipping a raid-only strip in advance would
   create two strips to reconcile. S-first ordering removes the block.
6. **Empty-base and at-base degenerate states.** No pieces → resolver
   produces "no base pieces hit" (`:4901`); anchor must suppress, not point
   at site-polygon centroid (that would invent a target). Inside-polygon
   bearing is atan2 noise — suppression threshold is part of the spec, not
   polish. Survival vehicle/day tiers also change `dayLengthFor` (`:101-105`),
   so countdown must recompute from current len, not cache at dawn.

## Slices

**S — translation + countdown + bearing token (text only, hours).**
Clock day-line suffix; forecast replay (read-only); anchor snapshot vars
(frozen at Golden/Dusk/resolution, post-raid re-derived from stored
`damaged[0]` on re-entry); objective-hold text rewrite pre/post raid;
suppression rules. No compass, no new DOM, no save fields. Gate: forecast
equality probe (below) passes on seeded bases.

**M — compass marker + shared planner (days; blocked on compass lane S/M).**
Raid diamond on the strip (filled pre-raid → hollow post-raid, edge-clamped,
inherits centre azimuth); extract allocation planner so forecast and
resolver share one implementation (kills Risk 4 permanently); optional
clock-time ("hits 21:36") replacing/augmenting cycle countdown.

**L — only if raids become physical.**
Multi-site threat (resolver targets archived sites → nearest forecast anchor
across sites, per-site words); raider actors with real spawn positions →
true approach bearing gets its **own** glyph distinct from the base anchor;
defendable window (raidflow L1). None of these may be faked earlier.

## Proof bar (390×844 phone, Safari — after S, then M; not run in this lane)

Probes available today: `__rsw.forceRaidNight`, `__rsw.setSurvivalDay`
(`:5250-5253`), `__rsw.runRaidNow()`, `__rsw.lastRaidReport()`,
`__rsw.raidBanner()` (`:5242-5246`).

1. **Forecast equality (S gate, desktop probe acceptable):** seed four
   bases — closed gate+fence+stash; gate open; no gate, 4 perimeter pieces
   (factor 0); fence at 10 hp (spill case). `forecastRaid()` entries must
   equal `resolveRaidNight` applied amounts piece-for-piece. Any mismatch
   blocks S1.
2. **Translation comprehension:** Day 4 and Day 7 (via `setSurvivalDay`,
   earned cadence — not forced), closed gate, player across town. At
   Golden, without pausing, player states: expected gate hp-after, repair
   cost, and time-to-hit. PASS = all three match the forecast numbers;
   today only "strength 90" is available (raidflow proof 1).
3. **Bearing truth (mirror test):** anchor east of player → token reads
   `E`; north → `N`; south → `S`. In M: on the compass strip the diamond
   sits right-of-centre facing north for an east base. Any swap = sign
   flip, stop. Screenshot with minimap visible in skate for cross-check.
4. **Countdown + next-raid:** Day 5 clock reads `DAY 5 · RAID D7`;
   Day 4 pre-Golden reads `RAID TONIGHT`; after forced probe,
   `(test)` suffix present. Countdown at Golden on Day 4 ≈ 63 cycle-s
   (0.3×210); entering build mode freezes it (documented behaviour, Risk 1).
5. **Suppression:** no-base save → no bearing token, quiet-night text;
   stand inside polygon / <20 m → `At base —`, no cardinal; reload
   post-raid same day → hollow/post-raid line reappears from stored report.
6. **Gate-edit invalidation:** Golden with gate closed, then open the gate,
   reach Dusk → forecast + anchor recompute (fence breach line, fence
   anchor). PASS = Dusk text differs from Golden; FAIL = stale numbers.
7. **Crowding capture (390 px):** full top stack at Dusk hold — clock
   (with raid suffix) clear of haul, objective 2 lines fully visible
   (no clamp truncation of repair cost), toast/banner readable below.
   Any truncation → shorten format strings before shipping, do not grow
   the clamp silently (compass lane owns the objective shift).
8. **Language audit:** grep shipped raid strings — no "raiders from",
   "incoming from", or direction-of-attack copy anywhere. Bearing copy
   names the base/piece only.
9. **Perf sanity (M):** marker is transform-only on the strip's frame
   path; S token writes at the existing 5 Hz HUD cadence (`:5546`);
   fps governor must not step down during a raid night ride-home.

*Skipped/not checked (light pass): no night played on device; gate hp 120
taken from the `:4714` design comment, not re-derived from piece data;
`repairCostOf` totals not computed here (helper verified at `:4903` use
site only); forecast replay described from `:4869-4894` — S1 probe is the
verification, this doc is not.*

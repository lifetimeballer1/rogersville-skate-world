# SWARM3 2026-12-14 — Hollow vs base pieces: damage design

Scope via junction only, cloud/light: read-only audit of Hollow↔piece
interaction in `web/game.js` + `web/base.js` at HEAD `93fc92e` (verified this
pass: `git rev-parse --short HEAD` = `93fc92e boss batch1…`). No code edited,
no browser/phone run. Companions: `SWARM3_20261214_piecehp.md` (abstract raid
model, hp table) and `SWARM3_20261214_repairflow.md` (dawn repair, build-freeze).
This lane owns only the question those two defer: should physical Hollow ever
damage pieces, at what rate, and what does that do to the night-defense loop?

## Verdict

**NO-GO for naive wiring; GO for one bounded chew slice.** Hollow today never
damage pieces (`web/game.js:6813–6835` — they move, collide, and hit only the
player), and the per-hit contract `applyDamage` (`:4815–4820`) has zero
callers (grep `web/`: definition + `__rsw` probe export `:5241` only). That
emptiness is currently a feature: the abstract raid already resolves at the
exact moment the swarm starts (`:6467` vs `:6782`, both `day01 ≥ 0.8`), so
any physical chew added on raid nights double-counts one threat as two
separate hp bills (worked in §3). Wire chew **only** as: perimeter-only
(fence + closed gate), blocked-contact-only, `2 hp / 1.2 s` per Hollow with
effective attackers capped at 2 per piece, batched at 1 Hz through the
existing `applyBaseDamage`, **non-raid nights only**, shipped together with
(a) damage markers and (b) closing the build-freeze at night. Player defense
in v1 is the existing one-hit swing + pre-dusk repair — not mid-night repair
(§4C explains why instant/channel repair degenerates). Raid-night numbers
(S=3/4/6/7) stay exactly as shipped in this slice.

## Glossary (6)

1. **Chew** — proposed physical damage: a Hollow pressed against a colliding
   perimeter piece while trying to reach the player deals hp damage at a
   fixed rate, instead of sliding along it forever.
2. **Blocked/stuck** — Hollow intended move toward the player but `pushOut`
   returned hit (`:6819–6820`) and net progress to player ≈ 0. The only
   honest contact signal available without pathfinding.
3. **Abstract raid** — dawn-table damage in `resolveRaidNight` (`:4864–4913`),
   type-keyed via `firstOf` (`:4868`), resolved at `day01 ≥ 0.8` on raid
   nights (`:6467–6469`). No actors.
4. **Perimeter piece** — fence or gate (`base_pieces.json:7–8`, hp 80/120).
   The only types proposed chewable; interior types stay abstract-only.
5. **Build-freeze** — `if (!buildMode)` (`:6430`) wraps cycle advance,
   telegraphs, raid resolution and `swarm.update` (`:6464–6472`): opening
   the palette stops the nightclock entirely.
6. **Double-dip** — charging the player both the abstract raid hit and
   physical chew for the same night/threat, at hp prices tuned for either
   one alone.

## 1. Current interaction audit (HEAD `93fc92e`, verified)

| Surface | file:line | Finding |
|---|---|---|
| Hollow seek | `game.js:6812–6821` | Straight-line seek at `2.6+min(1.2, day·0.12)` m/s (2.72 Day 1 → 3.8 Day 10+). Move then `pushOut(e.x,e.y,0.45)`; if hit, position is corrected and the Hollow simply tries again next frame. No stuck state, no attack state toward the blocker. |
| Hollow → player | `game.js:6827–6834` | Only damage output: contact `d < 1.35`, per-Hollow `hitCd` 1.2 s, −10 player hp. This 1.2 s cadence is the only precedent rate in the swarm. |
| Hollow → piece | — (absent) | No `applyBaseDamage`/`applyDamage` call anywhere in `createSwarm` (`:6730–6838`). Grep `web/` for `applyDamage(`: definition `:4815` + probe export `:5241` only — zero gameplay callers. |
| Player → Hollow | `game.js:6795–6810` | USE swing kills nearest Hollow within 2.4 m in one hit; Hollow have no hp field (`{group,x,y,hitCd,phase}` `:6779`). Defense is already one-tap lethal — relevant to §4C loop pricing. |
| Spawn / cap | `game.js:6767–6794` | Ring 24–38 m around player, push-out of colliders on spawn (`:6774`), trickle every 4.5 s to cap `min(18, 3+2·day)` (Day 1: 5, Day 4: 11, Day 8+: 18). Active `day01 ≥ SWARM_NIGHT_AT = 0.8` (`:106,6782`). |
| Colliders | `game.js:4535–4546` | Base tail of `town.buildings/buildingBB` rebuilt from `base.footprint()`; skips walkthrough types (`BASE_WALKTHROUGH` `:4474`), hp≤0 (`:4538`), open gates (`:4539`). Same rects block player and Hollow identically. |
| Collider identity | `game.js:3802–3831,4542–4545` | `pushOut` returns anonymous `[dx,dy,hit]` over *all* town buildings; base tail entries are bare point arrays pushed at `:4543` with no piece index retained. **There is no existing way to ask “which piece blocked this Hollow?”** — the mapping must be built (parallel tail-index array, or footprint-distance lookup over `base.listPieces()`). |
| Abstract raid | `game.js:4711,4716–4733,4864–4913` | `RAID_DMG {gate:45, fence:30, fenceChip:10, stash:25, workbench:20, collector:15, campfire:10, garden:10, bedroll:5}` scaled `round(amt·S/3)`, S on raid nights (4/7/10/13…) = 3/4/6/7. Closed intact gate absorbs gate+chip, nothing interior (`:4873–4875`); else breach path (`:4876–4896`). |
| Raid timing | `game.js:6467–6472` | Resolution fires the first tick `day01 ≥ 0.8` on a raid night — the same threshold that activates the swarm (`:6782`). Abstract damage lands *before* any Hollow physically arrives (travel 6–12 s, §3). |
| Damage write path | `game.js:4760–4820` | `applyBaseDamage` aggregates per index (`:4762–4767`), then full `serialize→mutate→load→save-verify→rebuildBaseColliders` round-trip per call (`:4771–4804`); failure reverts all. Correct for 1 dawn hit; at Hollow cadence (≤18 actors × 1/1.2 s ≈ 15 calls/s) it is save-thrash by construction. Batching is mandatory, not an optimization. |
| Module hp | `base.js:237,410–437,493` | Pieces `{type,cell,rot,hp}`; hp clamped `0..maxHp` on load (`:436`); no setter, no damage function in module. Max hp/cost: `data/game/base_pieces.json:4–11` (fence 80 hp/4w, gate 120 hp/6w2m). |
| Partial damage visibility | `base.js:306–333` | Only hp≤0 renders differently (rubble squash). A fence chewed to 20/80 looks identical to full until rubble — chew without markers (repairflow S2) is invisible damage. |
| Repair access | `game.js:4655–4688,5055` | Repair is palette/build-mode only, one selected piece, instant full restore, flat `ceil(C/2)` (`:4650–4654`). No night-safe repair verb exists outside build-freeze. |
| Tests | `tests/` (grep) | 0 matches for `applyDamage|applyBaseDamage|resolveRaidNight|Hollow|swarm`. No pin exists for either model. |

Consequences today (all `seen` in code): a closed fence is physically
immortal against Hollow yet abstractly chip-destroyed behind a closed gate
(`:4875`); a 1-hp fence blocks Hollow forever, a 0-hp fence lets them walk
through (`:4538`); Hollow that spawn inside walkthrough/rubble footprints
stay there (no collider to push out, `:6774`).

## 2. Timing frame every option must price against

- Night (swarm) window = last 20% of the day (`:106`): Day 1 `240 s → 48 s`,
  Days 2–4 `210 s → 42 s`, Day 5+ `120 s → 24 s` (`:98–105`).
- Travel from spawn ring to a player at base: 24–38 m at 3.08 m/s (Day 4) =
  7.8–12.3 s; at 3.8 m/s (Day 10+) = 6.3–10.0 s.
- **Usable contact window, first wave: ≈14–18 s on Day 5+ nights, ≈30 s on
  Day 1.** Later trickle spawns (4.5 s) get less. Any chew rate must be
  judged against ~15 s of contact, not the full night.

## 3. Design options with worked numbers

Damage-per-hit `r` is priced on the swarm's only precedent cadence, 1 hit /
1.2 s / Hollow (`:6828–6829`). Time-to-rubble from full hp, continuous
contact, N attackers on one piece (`TTK = hp·1.2/(r·N)`), computed this pass:

| r (hp/1.2 s) | Fence 80 hp: N1/N2/N3 | Gate 120 hp: N1/N2/N3 | Reading |
|---|---|---|---|
| 1 | 96 / 48 / 32 s | 144 / 72 / 48 s | Never breaches within a night window. Telegraph-only. |
| **2 (recommended)** | **48 / 24 / 16 s** | **72 / 36 / 24 s** | Pair nearly breaches a fence over a full late night; solo never does. |
| 5 | 19.2 / 9.6 / 6.4 s | 28.8 / 14.4 / 9.6 s | Pair breaches inside one contact window. Base is a timer, not a wall. |
| 10 (copy player-hit `−10` `:6830`) | 9.6 / 4.8 / 3.2 s | 14.4 / 7.2 / 4.8 s | Naive wiring number. Fence/gate are tissue; also 15 saves/s. Reject. |

At r=2 over a representative 15 s contact: solo −25 hp, pair −50, trio −75.
So an unattended starter fence (80 hp) survives one night at 30/80 vs a pair,
dies on the second unattended night; a gate (120 hp) survives solo/pair
nights with damage to repair. That is the intended v1 feel: **chew is a
repair bill and a dawn deadline, not a same-night breach** — unless the
player ignores it across nights or more Hollow stack (capped, see risks).

### Option A — Perimeter chew-through (recommended, bounded)

Hollow that are blocked/stuck (§Glossary 2) against a fence or closed gate
accumulate chew into a per-piece pending-damage map; flush at 1 Hz via the
existing batched `applyBaseDamage` (`:4760`) — never per-hit `applyDamage`.
Effective attackers capped at 2 per piece (extra Hollow deal 0 to that piece;
they still mill and threaten the player if a breach opens). Interior types
never chewable in v1. Open gate / rubble / walkthrough: no collider, no chew
(they're already passable).

Starter-base worked night (Day 5+, non-raid, player AFK inside, pair on one
fence segment, 15 s contact): fence 80 → 30/80. Repairflow-S1 cost of that
damage: fence missing 0.625 → `min(ceil(4·0.625),2) = 2w` (the flat cap).
Solo: 80 → 55/80, missing 0.31 → 2w. Gate solo 15 s: 120 → 95/120, S1 =
2w·1m. Nightly upkeep is real but capped at flat half-cost per piece — the
existing economy already prices it; no new currency needed.

### Option B — Gate-focused attacks

Hollow preferentially path to the gate (e.g. target nearest closed gate
within some range, else nearest perimeter). Physically this fights the
straight-line seek (`:6813–6821`): Hollow spawn on a ring around the
*player*, so most contact is with whatever segment lies between spawn and
player — usually fence, not gate. Forcing gate focus needs steering
path-to-gate logic the swarm deliberately doesn't have, and it makes fence
lines pure decoration. **Reject as targeting rule; keep as emergent
outcome:** a player who camps behind their gate gets gate chew, exactly as
abstract closed-gate absorb already assumes. One refinement worth keeping
from B: chew only ever applies to the piece actually blocking the Hollow —
never a type-table allocation — so geometry, not `firstOf`, picks the victim.

### Option C — Player-defense repair loop (night repair vs build-freeze)

Today the only safe repair is inside build mode, where build-freeze
(`:6430`) stops clock, raid and swarm together — an exploit already, and
the reason naive chew + existing repair = “open palette, night paused,
heal free.” Three sub-options priced:

- **C1 Instant repair at night (outside build).** Degenerate: full restore
  per tap (`:4667`) vs pair chew 3.33 dps at r=2 — player taps repair every
  ~24 s for 2w and never loses a fence, while Hollow outside the fence
  cannot reach the player through it. Defense collapses to wallet size.
  Reject for v1.
- **C2 Channel repair at night** (e.g. +5 hp/s standing channel, USE edge,
  clock running — repairflow M3 shape). Channels at 5 hp/s out-heal a
  2-attacker chew (3.33 dps) and exactly match the 3-attacker cap (5.0 dps)
  *if capped*, but the same USE button is the swing (`:6795`): channelling
  means not killing, and not killing means attackers persist all night.
  Viable only with per-hp resource drain and interruption rules — a design
  slice of its own, not a chew add-on. Defer to L.
- **C3 No night repair in v1 (recommended companion).** Defense = swing
  Hollow (1-hit, `:6803–6810`), be home before dusk, repair pre-night/dawn.
  Requires closing the freeze loophole (§5 S2) so “no night repair” isn't
  bypassed by pausing the night. Dawn repair panel (repairflow lane) is the
  intended post-night verb.

### Balance vs abstract raid (S=3/4/6/7) — why chew is non-raid-nights only

Abstract closed-gate hits: gate −45/−60/−90/−105 and fence chip
−10/−13/−20/−23 at S=3/4/6/7 (`raidScaled` `:4733`; verified arithmetic).
Abstract resolves at p=0.8 *before* Hollow arrive (§1). If chew also ran
that night at r=2, pair, 15 s contact:

| Raid night | Gate after abstract | + pair chew 15 s | Outcome |
|---|---|---|---|
| Day 4, S=3 | 120−45 = 75 | −50 → 25 | Survives, badly hurt |
| Day 7, S=4 | 120−60 = 60 | −50 → 10 | One more good gust from rubble |
| Day 10, S=6 | 120−90 = 30 | −50 → **rubble mid-night** | Hollow walk in; player hit at contact while dawn report still says “gate absorbed, no steal” |
| Day 13+, S=7 | 120−105 = 15 | −50 → **rubble at ~4 s contact** | Same incoherence, faster |

The Day-10/13 rows are the double-dip made visible: abstract says the
closed gate ate the raid; physics says the gate is gone and the interior
shares/steal that were suppressed (`:4873–4875`) never happened. Non-raid
nights avoid this entirely while giving every night a physical perimeter
meaning. If a future lane wants chew on raid nights too, the honest merge
is replacing the abstract gate/fence shares with physical chew outcomes —
a rebalance of `RAID_DMG`, not an addition to it (L slice).

## 4. Top risks

1. **Save-thrash if wired per-hit.** `applyDamage` → full round-trip per
   call (`:4815–4816,4771–4803`). At swarm cadence that's up to ~15
   save-verified loads/s plus collider rebuilds (`:4804`). The 1 Hz batch
   flush is load-bearing; a “simple” per-hit hookup will hitch on phone
   Safari exactly when Hollow count peaks (Day 8+, cap 18 `:6792`).
2. **Pile-up without separation.** Hollow have no pairwise separation; all
   seek the player, so many can stack on one segment. Without the
   2-attackers-per-piece cap, Day-8+ TTK for a fence at r=2 with, say, 6
   stacked = 8 s. The cap (and its “extra Hollow deal 0” oddity) must be
   surfaced in proof, not hidden.
3. **Invisible damage.** Partial hp renders identical to full
   (`base.js:310–333`). Chew shipped before damage markers (repairflow S2)
   means players learn their fence is at 30/80 only from the dawn report —
   or from it collapsing. Marker slice is a prerequisite, not polish.
4. **Build-freeze bypass remains live regardless of chew.** Any slice that
   doesn't close night freeze leaves “enter build at p=0.79, night never
   comes” as the dominant defense strategy (`:6430,6464–6472`), shedding
   zero light on chew balance. Chew playtests without the S2 guard measure
   the exploit, not the design.
5. **Nightly repair economy unpriced.** r=2 pair chew ≈ 2w fence / 2w·1m
   gate repair per unattended night (S1 capped). Whether faucet income
   sustains nightly chew + raid-night bills together was not audited in
   this lane (repairflow/baseprog own faucet); if it doesn't, chew reads
   as unavoidable base rot on non-raid nights. Price check is a proof-bar
   item, owned jointly with the repair lane.
6. **Identity mapping is new surface.** `pushOut` is anonymous (§1);
   tail-index mapping must survive `town.buildings` wholesale replacement
   (`mergeBlenderCollision` precedent `:4470–4473`) and site archives.
   Wrong mapping = wrong piece chewed, or chew on a town building. The
   footprint-distance fallback (nearest colliding perimeter piece to the
   Hollow) avoids touching `pushOut`, at O(pieces) per stuck Hollow —
   bounded by the 64-piece base cap.

## 5. S / M / L slices

### S — small (hours; ship together or not at all)

- **S1 Preconditions:** damage markers (repairflow S2: markers rebuilt in
  `rebuildBaseColliders`, `game.js:4555`) + dawn repair panel or at minimum
  S1 pro-rata costs (repairflow S1/M2) so chew damage is visible and
  priceable the morning after.
- **S2 Close night build-freeze:** refuse `enterBuildMode()` at
  `day01 ≥ 0.75` in survival (toast existing dusk telegraph `:4927–4938`
  copy), OR run clock+swarm inside build mode at night. Refusal is the
  smaller change; dawn panel gives a non-build repair verb so refusal
  doesn't soft-lock. Boss picks one; chew must not ship with neither.
- **S3 Chew core (Option A):** stuck detection in swarm update
  (`:6813–6821` — push hit + ~0 progress over 1 s while `d > 0.9`); victim
  = nearest colliding fence/closed-gate footprint; accumulate
  `{index: amount}` at 2 hp per 1.2 s per Hollow, max 2 effective attackers
  per piece; flush via `applyBaseDamage` at 1 Hz and on rubble; **skip
  entirely on `isRaidNight()`** (`:4724–4727`). Dawn report appends
  `Hollow chewed <label> −N hp` lines in the existing format (`:4902–4904`).
  Delete or repurpose the callerless `applyDamage` contract comment
  (`:4812–4814`) so the next lane doesn't wire it per-hit.

### M — medium (days)

- **M1 Night channel repair (C2), priced:** standing 2 s/channel at night,
  pro-rata cost per completed chunk, swing-interrupts-channel, arbitration
  swing > loot > repair (repairflow M3). Re-price against capped chew
  (5 hp/s channel vs 3.33 dps pair) with faucet numbers from baseprog lane.
- **M2 Stuck-Hollow slide:** when a piece is capped (2 attackers), excess
  Hollow slide along the perimeter (tangential bias) instead of stacking —
  uses the existing push-out geometry, no pathfinding. Improves both chew
  distribution and the known separation gap (AI lane S8).
- **M3 Raid-night merge design:** replace (not stack with) abstract
  gate/fence shares by physical chew outcomes on raid nights; re-derive
  `RAID_DMG` perimeter rows so S=3/4/6/7 totals land near today's
  −45/−60/−90/−105 gate equivalents under a *defended* player, and decide
  interior/steal eligibility when the gate falls mid-night.

### L — large

- **L1 Interior chew + routing:** Hollow chew stash/workbench/collector
  when blocked by them en route to the player; needs the separation +
  footprint-collision work (AI lane) so “blocked by interior” is reachable
  state, not spawn-inside accidents. Re-derives piecehp interior rows.
- **L2 Piece tiers/materials:** chew rate × material factor (metal gate
  slower), tiered hp in `base.js:436` clamp; every TTK cell in §3 re-derived.
- **L3 Actor raiders:** if abstract raiders ever become actors, they call
  the same batched chew path with their own rate — the M3 merge decision
  determines whether `resolveRaidNight` survives as a fallback or is deleted.

## 6. Proof bar

Headless/probe first (deterministic, seeded), phone last — desktop passes
are supporting evidence, never acceptance (house rule).

- **Rate table (exact):** seeded fence 80/80, 1 stuck Hollow, flushes at
  1 Hz for 15 sim-s → 55/80 (±1 flush quantum); 2 Hollow → 30/80; 3 Hollow
  → 30/80 (cap pin — third adds 0). Gate 120: solo 15 s → 95/120.
- **No double-dip pin:** raid night (Day 4 forced), closed gate, Hollow
  stuck on fence all night → dawn report equals today's abstract-only
  numbers (gate 75/120, first fence 70/80, no chew lines); same setup on
  Day 5 (non-raid) → chew lines present, no abstract lines.
- **Breach emergence:** fence chewed to 0 → collider gone same flush
  (`:4538`), Hollow walks through next step, interior pieces take no chew
  damage while Hollow path to player is unblocked.
- **Save discipline:** storage-write counter during 15 s of 2-Hollow chew
  ≤ 15 flushes (1 Hz), not ~25 per-hit round-trips; forced storage failure
  mid-chew → snapshot revert, wallet unchanged, today's contract
  (`:4795–4803`).
- **Freeze guard:** enter build at p≥0.75 → refused toast (or, if boss
  chose clock-runs-in-build: clock/swarm advance with palette open and
  Hollow can damage player). Either way, night cannot be paused by palette.
- **Visibility:** chewed fence shows marker before rubble; dawn panel
  total matches S1 cost of actual missing hp.
- **Phone (Safari portrait, real save):** Day 5+ non-raid night, player
  AFK inside starter perimeter, pair left on fence → dawn report shows
  fence ≈30/80 after ~15 s contact and repair bill 2w; no frame hitch at
  cap-18 swarm on Day 8+.

*Skipped/not checked (light pass): no browser/phone run, no live chew
reproduced; TTK/contact arithmetic executed this pass, geometry of
repair-channel-vs-Hollow-reach (1.35 m `:6828` through a 0.3 m fence,
`base_pieces.json:7`) is asserted from rects, not measured in-game; faucet
solvency for nightly chew is repairflow/baseprog territory and flagged as
risk 5, not re-audited here. Risk the owner must know: shipping S3 without
S1/S2 re-creates the two known degeneracies — invisible damage and the
freeze exploit — now attached to a live damage source.*

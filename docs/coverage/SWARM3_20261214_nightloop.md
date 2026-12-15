# SWARM3 2026-12-14 — Night / Hollow loop audit (design)

Scope, light/cloud only: targeted grep/read of `web/game.js` (survival clock
L94–106, raid L4692–4942, HUD L5541–5560, cycle/dawn L6415–6463, swarm
L6717–6828), `web/daynight.js` (full), `web/base.js` campfire (L71–83), plus
the prior SWARM `ai` and `audio` reports. Game HEAD `9a35bbd` as supplied, not
re-verified. No browser/Blender/phone run; no code edited. All slices below
reuse existing meshes/materials/synth — **zero new assets**.

## Verdict

**The night loop exists as a timer, not as a designed arc — CONDITIONAL.**
The pieces are all present and individually sound: a readable 5-key sky
(dawn→night, fog closing 110/750 at Night, `daynight.js:43–47`), a raid with a
genuine two-step telegraph (Golden 0.5 / Dusk 0.75, `game.js:4915–4941`), a
physical Hollow swarm (ring spawn, straight-line chase, 10 dmg/1.2 s contact,
one-hit kill inside 2.4 m, L6771–6825), and a dawn that refills loot, advances
the day/vehicle unlocks, and shows the raid report once (L6426–6452). What is
missing is everything between "dusk" and "dawn" that would make night a
*loop* instead of a *deadline*: the Hollow get no telegraph at all, spawn
pressure is flat (and mathematically unreachable at the Day-5+ tier), raid and
Hollow fire on the **same frame** (both at `day01 >= 0.8`, L6457/L6772), there
is no beacon or safe-light mechanic (campfire is unlit boxes, `base.js:71`),
entering build mode freezes the night outright (L6419–6420), and dawn pays
off by silently evaporating the swarm with no tally. Fix the telegraph and
pressure curve (S-slices) and night becomes shippable; the beacon is the
medium-term identity decision.

## Glossary (6)

1. **Spawn director** — the rule-set deciding *when, where, and how many*
   enemies appear, and when they stop. Here: absent as a named system; the
   job is implicitly done by one `spawnT` timer + cap in `createSwarm.update`.
2. **Pressure curve** — intended tension over the night (enemy count × speed
   × proximity as a function of night progress). Here: a step at 0.8, then a
   plateau; scaling exists across *days*, none *within* a night.
3. **Telegraph** — an advance, readable warning that a threat is coming,
   early enough to act on. Raid has two; Hollow has none.
4. **Dusk crossing** — the 0.75→0.8 window (Dusk key to swarm start) where
   the player should shift from day verbs (scavenge/build) to night verbs
   (repair/hold/flee). Currently a dead zone with no Hollow cue.
5. **Beacon** — a persistent light that marks safety and/or repels night
   threats; the defender's answer to a dark map. Not implemented (no light
   object anywhere in game code; only the moon-directional at Night).
6. **Dawn payoff** — what the player visibly gains for surviving, at the
   moment of sunrise. Here: loot refill + day increment + raid report lines;
   no Hollow-specific reward or tally.

## Minute-by-minute night tension audit

Canonical timeline = Day 1 (240 s, `dayLengthFor` L101–105; clock keys
L6831: 0=06:00, 0.25=12:00, 0.5=18:00, 0.75=21:00, 1=24:00). Phases are the
*nearest-key* label (`daynight.js:83–91`), so the HUD still reads "Dusk"
until p=0.875. Assumes the player is **not** in build mode (build mode
freezes clock + swarm, L6419 — see Gap 4). Tension 0=flat … 5=peak.

| Elapsed | p / clock | Phase label | What fires | Tension |
|---|---|---|---|---|
| 0:00–1:00 | 0–0.25 / 06:00–12:00 | Dawn→Noon | Scavenge/build window. Swarm gated off (`day01 < 0.8` clears, L6772). No warnings of any kind. | 0 — pure prep; correct for minute 1 |
| 1:00–2:00 | 0.25–0.5 / 12:00–18:00 | Noon→Golden | At p=0.5 **raid nights only**: "Tonight: N raiders, strength 30·N. Repair or run." + objective hold (L4917–4923). Nights 1–3 and non-raid days: nothing. | 0 (or 2 on raid nights) — first night teaches the player night is harmless |
| 2:00–3:00 | 0.5–0.75 / 18:00–21:00 | Golden→Dusk | At p=0.75 **raid nights only**: damaged-perimeter list or gate open/closed + "Repair now." (L4925–4940). Fog begins closing (Dusk 140/900). Hollow: still nothing. | 0 (or 3 on raid nights) — the dusk crossing exists only for raids |
| 3:00–3:12 | 0.75–0.8 / 21:00–21:48 | Dusk | **Dead zone.** Sky darkens toward Night, no Hollow cue, no HUD change; raid banner (if any) has already expired (4.5 s). Player has no signal to stop scavenging. | 1 — dread by lighting only; 12 s (Day 1) of pure ambiguity |
| 3:12 | 0.8 / ~21:48 | Dusk (label lags) | ⚡ **Both systems fire the same frame:** Hollow activate — toast "Night — the Hollow are coming." (L6780), first spawn immediate, then every 4.5 s (L6784); **and** on raid nights the abstract raid resolves instantly (L6457–6459). HUD objective: raid hold text masks the Hollow count (L5557 precedence). | 5 spike — maximum information + maximum threat simultaneously |
| 3:12–4:00 | 0.8–1.0 / 21:48–24:00 | Dusk→Night (0.875) | Swarm ramps only by accumulation: cap `min(18, 3+2·day)` (Day 1 = 5, reached ~3:34), speed flat `2.6+min(1.2, 0.12·day)`. Killed Hollow respawn to cap on the same 4.5 s tick — there is no wave structure, no lull, no climax; the last 26 s equal the first. Fog at Night 110/750; red eyes are unlit-basic, readable. | 4 plateau — constant, not rising; falls only if the player keeps killing faster than 1/4.5 s |
| 4:00 | 1.0→0 wrap | Dawn | Day++, loot nodes refill (haul kept), raid flags reset, dawn report intro ×6 s if a raid resolved, toast "Dawn — day N." (L6426–6452). Surviving Hollow are disposed silently (`clear()`, L6750) — no kills tally, no "you held" beat. | 0 snap — relief is a UI toast, not an event |

**Tier compression breaks the curve.** Days 2–4 (210 s): night = last 42 s.
Day 5+ (120 s, car tier): night = last **24 s**, but the spawn tick needs
~4.5 s × (cap 13 − 1) ≈ 54 s to reach cap — **the cap is unreachable**;
≈6 Hollow ever appear. The Day-5+ player, supposedly strongest, gets the
*weakest* night. Pressure is a function of day-length arithmetic, not of
intent — the signature symptom of a missing spawn director.

**Raid vs Hollow, as the player experiences them:** Hollow = physical,
every night, spawn around *you*, attack *your health*, killable in one tap.
Raid = abstract, every 3rd night from Day 4 (`isRaidNight`, L4722–4724),
damages *your base* from a table (L4709), telegraphed twice in advance.
That is a clean distinction on paper — and the game erases it by resolving
the raid at the exact instant the Hollow start (sandbox path), while the
timed path resolves it at p=1/nightfall instead (L6162–6166): two different
rules for the same event depending on mode. Distinct verbs, fused moment,
masked HUD: the player cannot form a priority ("fight the Hollow *or*
save the gate?") because both demands arrive together, one of them already
resolved before it can be fought.

## Top 5 gaps

1. **Hollow have no telegraph; the dusk crossing is empty.** Raid warns at
   0.5 and 0.75 with actionable detail; Hollow warn at 0.8 with a toast
   *after* spawning begins, and the HUD phase label still says "Dusk" for
   the first 0.075 of the night (nearest-key lag, `daynight.js:83–91`).
   First-night players get zero warning of any kind. Audio compounds it:
   per SWARM audio, the raid telegraph is visual-only (no earcon), the
   night soundscape is flat, Hollow hit reuses `bail` and kill reuses
   `build-gate` (L6799/L6822) — night is readable only by looking at a
   phone in fog.
2. **No spawn director, no pressure curve.** One 4.5 s timer to a day-based
   cap, then a plateau; speed/count never vary *within* a night; spawn ring
   is unseeded `Math.random` 24–38 m with no LOS/building check (L6758–6765);
   enemies seek the identical point with no separation, so pressure reads as
   one stacked body (SWARM ai #1/#4). Day-5+ cap is unreachable in 24 s
   (above). There is nothing to tune — no director = no knobs.
3. **Raid and Hollow fire simultaneously at p=0.8 (sandbox).** Two threats,
   one frame, HUD objective precedence hides the Hollow count while the
   raid hold is active (L5557). The abstract/instant nature of the raid
   means the "big" night moment is experienced as a banner while the
   fightable threat is already on top of the player. Timed mode resolves
   the raid at a different time (nightfall), so the rule itself is unstable.
4. **No beacon, and the base barely matters at night.** Campfire = 6 stone
   boxes + logs + cone, no light, no radius, walkthrough piece
   (`base.js:71–83`; `BASE_WALKTHROUGH` L4472). Hollow collision is
   `pushOut` (town buildings) only — base footprints are not consulted, so
   the "a closed gate or fence stops them" comment (L6719) is unverified
   (SWARM ai #3). Meanwhile entering build mode pauses clock **and** swarm
   (L6419–6420): the optimal night strategy may be "open build menu and
   wait," which deletes the loop entirely. Defense has no verb.
5. **Dawn payoff is administrative, not earned.** Loot refill + day counter
   + raid report (raid nights only) + toast. No Hollow kill tally (kills
   exist only as transient 1.2 s toasts, L6798), no survived-night bonus,
   living Hollow evaporate without a beat at wrap, and audio has no dawn
   cue (SWARM audio #2). The loop's closing beat — the reason to fight
   through 0.8–1.0 — is missing, so night reads as interruption, not climax.

## Slices (no new assets — reuse meshes, materials, synth, HUD)

### S — small (numbers + reuse, hours)

- **S1 Hollow telegraph:** at p≥0.75 on *every* night, fire the existing
  raid-banner/toast channel: "Hollow at dark — hold or run." (raid nights
  keep their separate, stronger text). Costs one flag next to
  `raidDuskWarned`. Zero assets.
- **S2 Within-night pressure curve:** scale spawn interval and effective
  cap by `night01 = (day01−0.8)/0.2` — e.g. interval 6 s→3 s, cap ramps
  40%→100%. Pure arithmetic in `swarm.update`; also fixes Day-5+
  reachability by deriving interval from `dayLengthFor` (guarantee cap is
  reachable ≥20 s before dawn). Directly answers Gap 2.
- **S3 Dawn tally:** count swarm kills in `createSwarm` (the splice at
  L6797 is the hook) and append "Hollow down: N" to the existing dawn
  `hud.intro` lines (L6446) — raid report or not. Reuses the dawn beat
  infrastructure; makes payoff visible.
- **S4 Hollow separation:** pairwise push-apart for n≤18 (SWARM ai S-fix),
  inside the same loop; converts the stack into readable surrounding
  pressure. No new data.
- **S5 Night earcons (synth only, from SWARM audio S1/S5):** `raid-golden`,
  `raid-dusk`, `raid-hit` notes in the existing `notes` table + a soft
  spawn-proximity tick and dawn chime. ~tens of lines, 0 bytes of assets;
  makes Gap 1's telegraph eyes-free.

### M — medium (days, needs a design decision from the boss first)

- **M1 Beacon campfire:** give the existing campfire piece a pooled
  `PointLight` (one shared light repositioned to the nearest lit campfire)
  + emissive-orange material swap after dark, and a spawn/seek radius:
  Hollow do not spawn inside ~10 m of a lit campfire and slow inside ~6 m.
  Decision needed: is light safety, or just visibility? Light budget must
  be phone-proven (one dynamic light, no shadows).
- **M2 De-fuse raid and Hollow:** stagger the two triggers — Hollow at
  0.8, raid resolution at 0.9 (raid-night banner text adjusted) — and give
  the HUD concurrent display ("3 Hollow · raid at dark" instead of the
  masking precedence at L5557). Decision needed: unify with the timed
  path's nightfall resolution (L6162) so one rule exists.
- **M3 Real spawn director (lite):** wave budget over the night —
  trickle (0.8–0.85) → surge (0.85–0.95) → lull before dawn; spawn points
  biased behind buildings (ring angle rejected if `pushOut`/LOS says
  visible-and-close); seeded RNG (mulberry32) so nights are testable.
  Still boxes, still ≤18.
- **M4 Build-mode night rule:** building may pause the *clock* but not the
  swarm already spawned — or cap build-pause at night. Closes the
  degenerate stall (Gap 4) with a one-line gate change + HUD note.

### L — large (only if night becomes a pillar)

- **L1 Raid actors** replacing the abstract resolver (the L4694 contract
  anticipates them): raiders with roles/states (SWARM ai L9), so raid vs
  Hollow becomes fightable-vs-fightable with distinct silhouettes.
- **L2 Adaptive director:** night budget scales with player kills/health/
  base value (rubber-banding done openly), persistent per-night contracts
  ("hold the gate until dawn: reward X") turning dawn payoff into a goal.
- **L3 Beacon network:** multiple lit safe-points (campfires, streetlights
  as emissive swaps) with coverage rules driving spawn geography — a
  light-based territory game on the existing map. Needs M1 proven first.

## Phone proof bar (what "night loop works" must look like on device)

Supporting headless checks via existing `__rsw` probes (seeded where S/M
lands): `night_telegraph_before_spawn` (warning fires at 0.75, first spawn
≥60 s-equivalent later on Day 1), `night_pressure_rises` (alive-count at
night01=0.9 > at 0.3 on a passive player), `night_cap_reachable_day5`
(cap reached before dawn at 120 s tier), `raid_hollow_stagger` (triggers
≥0.05 apart, both HUD lines visible), `dawn_tally` (kill count appears in
dawn intro once, not twice after reload), `buildmode_no_stall` (clock
state after M4). Then the device gate — **phone Safari, portrait, speaker
on, real thumb**, which is the acceptance, not headless:

- Full Day-1 cycle played one-handed: at ~21:00 the player can *state*
  "Hollow coming, then dark" without looking away from the road (S1+S5);
  first Hollow is **seen** (red eyes through fog) before contact, never
  damages from off-screen at spawn.
- Raid night (Day 4, forced if needed): golden and dusk warnings are
  distinguishable by ear + banner; the player can point at the two
  threats and say which is the Hollow and which is the raid (M2).
- Night fight: tap-to-swing (existing `input.use`) registers inside 2.4 m
  with ≥44 px targets, separation reads as Pincer not stack (S4), and
  `fpsEma` never steps the governor down during peak swarm at the same
  spot vs daytime (Δfps ≤2, per SWARM ai phone gate).
- Beacon (after M1): lit campfire visibly pools light on the phone screen,
  Hollow visibly respect its radius, and standing in it feels safe —
  judged by the boss on device, not by light-count in code.
- Dawn: tally + report readable at arm's length in one glance, loot refill
  obvious, and the player can answer "what did surviving the night get
  me?" (S3). Mute reachable by touch (SWARM audio S2) if sound is off.

*Skipped/not checked (light pass): no night was played, no spawn/Hollow
behaviour reproduced on device, build-mode stall and fence-blocking are
code-read only, timed-mode nightfall path read but not audited minute by
minute. Risk: S2/M3 tuning numbers above are starting points for playtest,
not proven fun — the pressure curve must be felt on the phone before any
director work is declared done.*
